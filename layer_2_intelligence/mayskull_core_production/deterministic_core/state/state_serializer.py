# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Serializer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import base64
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable
from enum import Enum


class SerializationFormat(str, Enum):
    """Supported serialization formats."""
    JSON = "json"
    COMPACT_JSON = "compact_json"
    BASE64 = "base64"


class StateSerializer:
    """
    Serializes state for storage and transmission.
    
    Provides:
    - Deterministic serialization
    - Multiple formats
    - Custom type handlers
    - Compression support
    """
    
    def __init__(self, format: SerializationFormat = SerializationFormat.JSON):
        self._format = format
        self._type_handlers: Dict[str, Callable] = {}
        self._register_default_handlers()
    
    def _register_default_handlers(self) -> None:
        """Register handlers for common types."""
        self._type_handlers["datetime"] = lambda v: v.isoformat()
        self._type_handlers["date"] = lambda v: v.isoformat()
        self._type_handlers["bytes"] = lambda v: base64.b64encode(v).decode()
        self._type_handlers["set"] = lambda v: sorted(list(v))
        self._type_handlers["frozenset"] = lambda v: sorted(list(v))
    
    def register_handler(
        self,
        type_name: str,
        handler: Callable[[Any], Any],
    ) -> None:
        """Register a custom type handler."""
        self._type_handlers[type_name] = handler
    
    def serialize(
        self,
        data: Any,
        format: Optional[SerializationFormat] = None,
    ) -> str:
        """
        Serialize data to string.
        
        Args:
            data: Data to serialize
            format: Optional format override
            
        Returns:
            Serialized string
        """
        fmt = format or self._format
        
        # Convert to serializable form
        serializable = self._make_serializable(data)
        
        if fmt == SerializationFormat.JSON:
            return json.dumps(serializable, indent=2, sort_keys=True, default=str)
        elif fmt == SerializationFormat.COMPACT_JSON:
            return json.dumps(serializable, separators=(',', ':'), sort_keys=True, default=str)
        elif fmt == SerializationFormat.BASE64:
            json_str = json.dumps(serializable, sort_keys=True, default=str)
            return base64.b64encode(json_str.encode()).decode()
        else:
            return json.dumps(serializable, sort_keys=True, default=str)
    
    def _make_serializable(self, obj: Any) -> Any:
        """Convert object to JSON-serializable form."""
        if obj is None:
            return None
        
        # Check type handlers
        type_name = type(obj).__name__
        if type_name in self._type_handlers:
            return self._type_handlers[type_name](obj)
        
        # Handle primitives
        if isinstance(obj, (str, int, float, bool)):
            return obj
        
        # Handle lists
        if isinstance(obj, (list, tuple)):
            return [self._make_serializable(item) for item in obj]
        
        # Handle dicts
        if isinstance(obj, dict):
            return {
                str(k): self._make_serializable(v)
                for k, v in sorted(obj.items(), key=lambda x: str(x[0]))
            }
        
        # Handle objects with to_dict
        if hasattr(obj, 'to_dict'):
            return self._make_serializable(obj.to_dict())
        
        # Handle objects with __dict__
        if hasattr(obj, '__dict__'):
            return self._make_serializable(obj.__dict__)
        
        # Fallback to string
        return str(obj)
    
    def serialize_execution(
        self,
        execution_data: Dict[str, Any],
    ) -> str:
        """Serialize execution state."""
        return self.serialize(execution_data)
    
    def serialize_snapshot(
        self,
        snapshot: Any,
    ) -> str:
        """Serialize a snapshot."""
        if hasattr(snapshot, '__dict__'):
            return self.serialize(snapshot.__dict__)
        return self.serialize(snapshot)
    
    def serialize_with_metadata(
        self,
        data: Any,
        metadata: Dict[str, Any],
    ) -> str:
        """Serialize data with metadata envelope."""
        envelope = {
            "metadata": {
                "serialized_at": datetime.now().isoformat(),
                "format": self._format.value,
                **metadata,
            },
            "data": self._make_serializable(data),
        }
        return self.serialize(envelope)
    
    def compute_hash(self, data: Any) -> str:
        """Compute deterministic hash of data."""
        import hashlib
        
        serialized = self.serialize(data, SerializationFormat.COMPACT_JSON)
        return hashlib.sha256(serialized.encode()).hexdigest()
    
    def set_format(self, format: SerializationFormat) -> None:
        """Set default serialization format."""
        self._format = format
    
    @property
    def format(self) -> SerializationFormat:
        """Current serialization format."""
        return self._format
