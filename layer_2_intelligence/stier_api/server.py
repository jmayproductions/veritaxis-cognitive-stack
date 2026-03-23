# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - API Server
# ═══════════════════════════════════════════════════════════════════════════════
# HTTP server for API endpoints.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)
from .models import ChatRequest, ErrorResponse
from .handlers import ChatHandler, HealthHandler


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ServerConfig:
    """Configuration for API server."""
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    max_request_size: int = 10 * 1024 * 1024  # 10MB
    request_timeout: float = 300.0
    enable_docs: bool = True


@dataclass
class Route:
    """A route definition."""
    method: str
    path: str
    handler: Callable
    description: str = ""


# ═══════════════════════════════════════════════════════════════════════════════
# API SERVER
# ═══════════════════════════════════════════════════════════════════════════════

class APIServer(BaseModule):
    """
    HTTP API server.
    
    Provides OpenAI-compatible API endpoints:
    - POST /v1/chat/completions
    - GET /health
    
    Example:
        from ..providers import OpenAIProvider
        
        provider = OpenAIProvider(api_key="...")
        server = APIServer(
            chat_handler=ChatHandler(provider),
            config=ServerConfig(port=8080),
        )
        
        async with server.lifecycle() as s:
            await s.start()
    """
    
    MODULE_NAME: ClassVar[str] = "APIServer"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"api", "http", "server"}
    
    def __init__(
        self,
        chat_handler: Optional[ChatHandler] = None,
        health_handler: Optional[HealthHandler] = None,
        config: Optional[ServerConfig] = None,
        **kwargs,
    ):
        """
        Initialize the API server.
        
        Args:
            chat_handler: Handler for chat requests
            health_handler: Handler for health checks
            config: Server configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._chat_handler = chat_handler
        self._health_handler = health_handler or HealthHandler()
        self._config = config or ServerConfig()
        self._routes: List[Route] = []
        self._server = None
        
        self._setup_routes()
    
    def _setup_routes(self) -> None:
        """Set up default routes."""
        self._routes = [
            Route("POST", "/v1/chat/completions", self._handle_chat, "Chat completions"),
            Route("GET", "/health", self._handle_health, "Health check"),
            Route("GET", "/v1/models", self._handle_models, "List models"),
        ]
    
    async def start(self) -> None:
        """
        Start the server.
        
        Note: This is a simplified implementation.
        For production, use ASGI frameworks like FastAPI or Starlette.
        """
        try:
            import aiohttp.web as web
            
            app = web.Application()
            
            # Add routes
            app.router.add_post("/v1/chat/completions", self._aiohttp_chat)
            app.router.add_get("/health", self._aiohttp_health)
            app.router.add_get("/v1/models", self._aiohttp_models)
            
            runner = web.AppRunner(app)
            await runner.setup()
            
            self._server = web.TCPSite(
                runner,
                self._config.host,
                self._config.port,
            )
            
            await self._server.start()
            
            self._logger.info(
                f"Server started on http://{self._config.host}:{self._config.port}"
            )
            
        except ImportError:
            self._logger.warning(
                "aiohttp not installed. Install with: pip install aiohttp"
            )
            raise
    
    async def stop(self) -> None:
        """Stop the server."""
        if self._server:
            await self._server.stop()
            self._server = None
            self._logger.info("Server stopped")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HANDLERS
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _handle_chat(
        self,
        request_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Handle chat completion request."""
        if not self._chat_handler:
            return ErrorResponse.create(
                message="Chat handler not configured",
                type="configuration_error",
            ).to_dict()
        
        try:
            chat_request = ChatRequest.from_dict(request_data)
            
            if chat_request.stream:
                # For streaming, return generator info
                return {"streaming": True}
            
            result = await self._chat_handler.handle(chat_request)
            
            if result.is_ok():
                return result.value.to_dict()
            else:
                return result.error.to_dict()
                
        except Exception as e:
            return ErrorResponse.create(
                message=str(e),
                type="invalid_request_error",
            ).to_dict()
    
    async def _handle_health(self) -> Dict[str, Any]:
        """Handle health check request."""
        status = await self._health_handler.check()
        return {
            "status": status.status,
            "version": status.version,
            "uptime_seconds": status.uptime_seconds,
            "checks": status.checks,
            "timestamp": status.timestamp,
        }
    
    async def _handle_models(self) -> Dict[str, Any]:
        """Handle list models request."""
        return {
            "object": "list",
            "data": [
                {
                    "id": "s-tier-llm-default",
                    "object": "model",
                    "owned_by": "s-tier-llm-core",
                },
            ],
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # AIOHTTP HANDLERS
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _aiohttp_chat(self, request) -> Any:
        """aiohttp handler for chat."""
        import aiohttp.web as web
        
        try:
            data = await request.json()
            chat_request = ChatRequest.from_dict(data)
            
            if chat_request.stream:
                # Streaming response
                response = web.StreamResponse()
                response.content_type = "text/event-stream"
                response.headers["Cache-Control"] = "no-cache"
                await response.prepare(request)
                
                async for chunk in self._chat_handler.handle_stream(chat_request):
                    await response.write(chunk.to_sse().encode())
                
                await response.write(b"data: [DONE]\n\n")
                return response
            
            result = await self._handle_chat(data)
            return web.json_response(result)
            
        except Exception as e:
            return web.json_response(
                ErrorResponse.create(str(e)).to_dict(),
                status=400,
            )
    
    async def _aiohttp_health(self, request) -> Any:
        """aiohttp handler for health."""
        import aiohttp.web as web
        result = await self._handle_health()
        status = 200 if result["status"] == "healthy" else 503
        return web.json_response(result, status=status)
    
    async def _aiohttp_models(self, request) -> Any:
        """aiohttp handler for models."""
        import aiohttp.web as web
        result = await self._handle_models()
        return web.json_response(result)
