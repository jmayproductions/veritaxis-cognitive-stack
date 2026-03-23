# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - API Models
# ═══════════════════════════════════════════════════════════════════════════════
# Request and response models for API endpoints.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


# ═══════════════════════════════════════════════════════════════════════════════
# REQUEST MODELS
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class MessageInput:
    """A message in the conversation."""
    role: str
    content: str
    name: Optional[str] = None


@dataclass
class ToolInput:
    """A tool available to the model."""
    type: str = "function"
    function: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChatRequest:
    """Chat completion request."""
    messages: List[MessageInput]
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: float = 1.0
    stream: bool = False
    tools: Optional[List[ToolInput]] = None
    tool_choice: Optional[str] = None
    stop: Optional[List[str]] = None
    user: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatRequest':
        """Create from dictionary."""
        messages = [
            MessageInput(**m) for m in data.get("messages", [])
        ]
        tools = None
        if "tools" in data:
            tools = [ToolInput(**t) for t in data["tools"]]
        
        return cls(
            messages=messages,
            model=data.get("model"),
            temperature=data.get("temperature", 0.7),
            max_tokens=data.get("max_tokens"),
            top_p=data.get("top_p", 1.0),
            stream=data.get("stream", False),
            tools=tools,
            tool_choice=data.get("tool_choice"),
            stop=data.get("stop"),
            user=data.get("user"),
            metadata=data.get("metadata", {}),
        )


# ═══════════════════════════════════════════════════════════════════════════════
# RESPONSE MODELS
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class MessageOutput:
    """A message in the response."""
    role: str
    content: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None


@dataclass
class Choice:
    """A completion choice."""
    index: int
    message: MessageOutput
    finish_reason: Optional[str] = None


@dataclass
class UsageInfo:
    """Token usage information."""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class ChatResponse:
    """Chat completion response."""
    id: str
    object: str = "chat.completion"
    created: int = field(default_factory=lambda: int(datetime.utcnow().timestamp()))
    model: str = ""
    choices: List[Choice] = field(default_factory=list)
    usage: Optional[UsageInfo] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        d = {
            "id": self.id,
            "object": self.object,
            "created": self.created,
            "model": self.model,
            "choices": [
                {
                    "index": c.index,
                    "message": {
                        "role": c.message.role,
                        "content": c.message.content,
                    },
                    "finish_reason": c.finish_reason,
                }
                for c in self.choices
            ],
        }
        if self.usage:
            d["usage"] = {
                "prompt_tokens": self.usage.prompt_tokens,
                "completion_tokens": self.usage.completion_tokens,
                "total_tokens": self.usage.total_tokens,
            }
        return d


@dataclass
class DeltaOutput:
    """Delta content for streaming."""
    role: Optional[str] = None
    content: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None


@dataclass
class StreamChoice:
    """A streaming choice."""
    index: int
    delta: DeltaOutput
    finish_reason: Optional[str] = None


@dataclass
class StreamChunk:
    """A streaming chunk."""
    id: str
    object: str = "chat.completion.chunk"
    created: int = field(default_factory=lambda: int(datetime.utcnow().timestamp()))
    model: str = ""
    choices: List[StreamChoice] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "object": self.object,
            "created": self.created,
            "model": self.model,
            "choices": [
                {
                    "index": c.index,
                    "delta": {
                        k: v for k, v in {
                            "role": c.delta.role,
                            "content": c.delta.content,
                            "tool_calls": c.delta.tool_calls,
                        }.items() if v is not None
                    },
                    "finish_reason": c.finish_reason,
                }
                for c in self.choices
            ],
        }
    
    def to_sse(self) -> str:
        """Convert to SSE format."""
        import json
        return f"data: {json.dumps(self.to_dict())}\n\n"


@dataclass
class ErrorResponse:
    """Error response."""
    error: Dict[str, Any]
    
    @classmethod
    def create(
        cls,
        message: str,
        type: str = "invalid_request_error",
        code: Optional[str] = None,
    ) -> 'ErrorResponse':
        """Create an error response."""
        return cls(error={
            "message": message,
            "type": type,
            "code": code,
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {"error": self.error}
