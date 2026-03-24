# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Deserializer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import base64
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable, Type
from enum import Enum

from .state_serializer import SerializationFormat


class StateDeserializer:
    """
    Deserializes state from storage and transmission.
    
    Provides:
    - Format detection
    - Type reconstruction
    - Validation during deserialization
    """
    
    def __init__(self):
        self._type_reconstructors: Dict[str, Callable] = {}
        self._register_default_reconstructors()
    
    def _register_default_reconstructors(self) -> None:
        """Register default type reconstructors."""
        self._type_reconstructors["datetime"] = lambda v: datetime.fromisoformat(v)
        self._type_reconstructors["date"] = lambda v: datetime.fromisoformat(v).date()
        self._type_reconstructors["bytes"] = lambda v: base64.b64decode(v)
    
    def register_reconstructor(
        self,
        type_name: str,
        reconstructor: Callable[[Any], Any],
    ) -> None:
        """Register a type reconstructor."""
        self._type_reconstructors[type_name] = reconstructor
    
    def deserialize(
        self,
        data: str,
        format: Optional[SerializationFormat] = None,
    ) -> Any:
        """
        Deserialize string to data.
        
        Args:
            data: Serialized string
            format: Optional format hint
            
        Returns:
            Deserialized data
        """
        fmt = format or self._detect_format(data)
        
        if fmt == SerializationFormat.BASE64:
            try:
                decoded = base64.b64decode(data).decode()
                return json.loads(decoded)
            except Exception:
                return json.loads(data)
        else:
            return json.loads(data)
    
    def _detect_format(self, data: str) -> SerializationFormat:
        """Auto-detect serialization format."""
        data = data.strip()
        
        # Check if it looks like JSON
        if data.startswith('{') or data.startswith('['):
            return SerializationFormat.JSON
        
        # Check if it looks like base64
        try:
            decoded = base64.b64decode(data)
            if decoded.startswith(b'{') or decoded.startswith(b'['):
                return SerializationFormat.BASE64
        except Exception:
            pass
        
        return SerializationFormat.JSON
    
    def deserialize_to_type(
        self,
        data: str,
        target_type: Type,
        format: Optional[SerializationFormat] = None,
    ) -> Any:
        """Deserialize to a specific type."""
        raw = self.deserialize(data, format)
        
        # If it's a dataclass
        if hasattr(target_type, '__dataclass_fields__'):
            return target_type(**raw)
        
        # If it has a from_dict method
        if hasattr(target_type, 'from_dict'):
            return target_type.from_dict(raw)
        
        # Otherwise return raw
        return raw
    
    def deserialize_with_reconstruction(
        self,
        data: str,
        type_hints: Dict[str, str],
        format: Optional[SerializationFormat] = None,
    ) -> Any:
        """
        Deserialize with type reconstruction.
        
        Args:
            data: Serialized string
            type_hints: Map of field names to type names
            format: Optional format hint
            
        Returns:
            Deserialized data with reconstructed types
        """
        raw = self.deserialize(data, format)
        return self._reconstruct_types(raw, type_hints)
    
    def _reconstruct_types(
        self,
        data: Any,
        type_hints: Dict[str, str],
    ) -> Any:
        """Recursively reconstruct types."""
        if isinstance(data, dict):
            result = {}
            for key, value in data.items():
                if key in type_hints:
                    type_name = type_hints[key]
                    if type_name in self._type_reconstructors:
                        result[key] = self._type_reconstructors[type_name](value)
                    else:
                        result[key] = value
                elif isinstance(value, (dict, list)):
                    result[key] = self._reconstruct_types(value, type_hints)
                else:
                    result[key] = value
            return result
        elif isinstance(data, list):
            return [self._reconstruct_types(item, type_hints) for item in data]
        else:
            return data
    
    def deserialize_envelope(
        self,
        data: str,
        format: Optional[SerializationFormat] = None,
    ) -> tuple[Dict[str, Any], Any]:
        """
        Deserialize data with metadata envelope.
        
        Returns:
            Tuple of (metadata, data)
        """
        raw = self.deserialize(data, format)
        
        if isinstance(raw, dict) and "metadata" in raw and "data" in raw:
            return raw["metadata"], raw["data"]
        
        return {}, raw
    
    def validate_and_deserialize(
        self,
        data: str,
        validator: Optional[Callable[[Any], bool]] = None,
        format: Optional[SerializationFormat] = None,
    ) -> tuple[bool, Any, Optional[str]]:
        """
        Deserialize with validation.
        
        Returns:
            Tuple of (valid, data, error_message)
        """
        try:
            result = self.deserialize(data, format)
            
            if validator:
                if validator(result):
                    return True, result, None
                else:
                    return False, result, "Validation failed"
            
            return True, result, None
            
        except json.JSONDecodeError as e:
            return False, None, f"JSON decode error: {str(e)}"
        except Exception as e:
            return False, None, str(e)
    
    def safe_deserialize(
        self,
        data: str,
        default: Any = None,
        format: Optional[SerializationFormat] = None,
    ) -> Any:
        """Safely deserialize with fallback."""
        try:
            return self.deserialize(data, format)
        except Exception:
            return default
