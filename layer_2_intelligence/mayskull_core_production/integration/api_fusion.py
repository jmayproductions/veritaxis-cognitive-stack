"""
MaySkull API Fusion v1.0.0 - Unified API management
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Callable
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class APIType(Enum):
    REST = "rest"
    GRPC = "grpc"
    GRAPHQL = "graphql"
    WEBSOCKET = "websocket"
    INTERNAL = "internal"

@dataclass
class APIEndpoint:
    endpoint_id: UUID
    name: str
    path: str
    method: str
    api_type: APIType
    handler: Optional[Callable] = None
    auth_required: bool = True
    rate_limit: int = 100
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class APIRoute:
    route_id: UUID
    source_endpoint: UUID
    target_endpoint: UUID
    transform: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

class APIFusion:
    """Unified API gateway across all MaySkull systems"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._endpoints: Dict[UUID, APIEndpoint] = {}
        self._endpoints_by_path: Dict[str, UUID] = {}
        self._routes: Dict[UUID, APIRoute] = {}
        self._middleware: List[Callable] = []
        logger.info("MaySkull APIFusion initialized")
    
    def register_endpoint(self, name: str, path: str, method: str = "GET", 
                         api_type: APIType = APIType.REST, handler: Optional[Callable] = None,
                         auth_required: bool = True, rate_limit: int = 100) -> APIEndpoint:
        with self._lock:
            endpoint = APIEndpoint(
                endpoint_id=uuid4(), name=name, path=path, method=method,
                api_type=api_type, handler=handler, auth_required=auth_required, rate_limit=rate_limit
            )
            self._endpoints[endpoint.endpoint_id] = endpoint
            self._endpoints_by_path[f"{method}:{path}"] = endpoint.endpoint_id
            logger.debug(f"Registered API endpoint: {method} {path}")
            return endpoint
    
    def get_endpoint(self, path: str, method: str = "GET") -> Optional[APIEndpoint]:
        with self._lock:
            endpoint_id = self._endpoints_by_path.get(f"{method}:{path}")
            return self._endpoints.get(endpoint_id) if endpoint_id else None
    
    def create_route(self, source_id: UUID, target_id: UUID, transform: Optional[Callable] = None) -> APIRoute:
        with self._lock:
            route = APIRoute(route_id=uuid4(), source_endpoint=source_id, target_endpoint=target_id, transform=transform)
            self._routes[route.route_id] = route
            return route
    
    def add_middleware(self, middleware: Callable) -> None:
        with self._lock:
            self._middleware.append(middleware)
    
    async def dispatch(self, path: str, method: str, request: Any) -> Any:
        endpoint = self.get_endpoint(path, method)
        if not endpoint:
            raise ValueError(f"Endpoint not found: {method} {path}")
        
        # Apply middleware
        for mw in self._middleware:
            request = await mw(request) if hasattr(mw, '__await__') else mw(request)
        
        # Execute handler
        if endpoint.handler:
            result = endpoint.handler(request)
            if hasattr(result, '__await__'):
                result = await result
            return result
        return None
    
    def discover_endpoints(self, module: Any) -> List[APIEndpoint]:
        """Discover API endpoints from a module"""
        endpoints = []
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if callable(attr) and hasattr(attr, '_api_endpoint'):
                meta = attr._api_endpoint
                endpoint = self.register_endpoint(
                    name=meta.get('name', attr_name),
                    path=meta.get('path', f"/{attr_name}"),
                    method=meta.get('method', 'GET'),
                    handler=attr
                )
                endpoints.append(endpoint)
        return endpoints
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_endpoints": len(self._endpoints),
                "total_routes": len(self._routes),
                "total_middleware": len(self._middleware),
                "endpoints_by_type": {}
            }
