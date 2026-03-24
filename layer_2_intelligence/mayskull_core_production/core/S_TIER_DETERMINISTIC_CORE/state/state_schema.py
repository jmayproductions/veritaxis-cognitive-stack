# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Schema
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type, Union
from enum import Enum


class FieldType(str, Enum):
    """State field types."""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    OBJECT = "object"
    ARRAY = "array"
    ANY = "any"


@dataclass
class StateField:
    """Definition of a state field."""
    name: str
    field_type: FieldType
    required: bool = False
    default: Any = None
    description: str = ""
    validators: List[str] = field(default_factory=list)
    nested_schema: Optional[StateSchema] = None
    array_item_type: Optional[FieldType] = None


@dataclass
class StateSchema:
    """
    Schema for deterministic state validation.
    
    Defines:
    - Field structure
    - Type requirements
    - Validation rules
    - Default values
    """
    
    name: str
    version: str
    fields: Dict[str, StateField] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_field(
        self,
        name: str,
        field_type: FieldType,
        required: bool = False,
        default: Any = None,
        description: str = "",
    ) -> StateField:
        """Add a field to the schema."""
        state_field = StateField(
            name=name,
            field_type=field_type,
            required=required,
            default=default,
            description=description,
        )
        self.fields[name] = state_field
        return state_field
    
    def add_nested_field(
        self,
        name: str,
        nested_schema: StateSchema,
        required: bool = False,
    ) -> StateField:
        """Add a nested object field."""
        state_field = StateField(
            name=name,
            field_type=FieldType.OBJECT,
            required=required,
            nested_schema=nested_schema,
        )
        self.fields[name] = state_field
        return state_field
    
    def add_array_field(
        self,
        name: str,
        item_type: FieldType,
        required: bool = False,
        default: Optional[List] = None,
    ) -> StateField:
        """Add an array field."""
        state_field = StateField(
            name=name,
            field_type=FieldType.ARRAY,
            required=required,
            default=default or [],
            array_item_type=item_type,
        )
        self.fields[name] = state_field
        return state_field
    
    def get_field(self, name: str) -> Optional[StateField]:
        """Get a field by name."""
        return self.fields.get(name)
    
    def get_required_fields(self) -> List[StateField]:
        """Get all required fields."""
        return [f for f in self.fields.values() if f.required]
    
    def validate(self, data: Dict[str, Any]) -> List[str]:
        """Validate data against schema."""
        errors = []
        
        # Check required fields
        for field_name, state_field in self.fields.items():
            if state_field.required and field_name not in data:
                errors.append(f"Missing required field: {field_name}")
        
        # Check types
        for key, value in data.items():
            if key in self.fields:
                state_field = self.fields[key]
                type_error = self._check_type(value, state_field)
                if type_error:
                    errors.append(type_error)
        
        return errors
    
    def _check_type(self, value: Any, state_field: StateField) -> Optional[str]:
        """Check if value matches expected type."""
        if value is None:
            if state_field.required:
                return f"Field {state_field.name} cannot be None"
            return None
        
        expected = state_field.field_type
        
        if expected == FieldType.STRING and not isinstance(value, str):
            return f"Field {state_field.name} expected string, got {type(value).__name__}"
        elif expected == FieldType.INTEGER and not isinstance(value, int):
            return f"Field {state_field.name} expected integer, got {type(value).__name__}"
        elif expected == FieldType.FLOAT and not isinstance(value, (int, float)):
            return f"Field {state_field.name} expected float, got {type(value).__name__}"
        elif expected == FieldType.BOOLEAN and not isinstance(value, bool):
            return f"Field {state_field.name} expected boolean, got {type(value).__name__}"
        elif expected == FieldType.OBJECT and not isinstance(value, dict):
            return f"Field {state_field.name} expected object, got {type(value).__name__}"
        elif expected == FieldType.ARRAY and not isinstance(value, list):
            return f"Field {state_field.name} expected array, got {type(value).__name__}"
        
        return None
    
    def apply_defaults(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply default values to data."""
        result = data.copy()
        
        for field_name, state_field in self.fields.items():
            if field_name not in result and state_field.default is not None:
                result[field_name] = state_field.default
        
        return result
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert schema to dictionary."""
        return {
            "name": self.name,
            "version": self.version,
            "fields": {
                name: {
                    "type": f.field_type.value,
                    "required": f.required,
                    "default": f.default,
                    "description": f.description,
                }
                for name, f in self.fields.items()
            },
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> StateSchema:
        """Create schema from dictionary."""
        schema = cls(
            name=data["name"],
            version=data["version"],
            metadata=data.get("metadata", {}),
        )
        
        for name, field_data in data.get("fields", {}).items():
            schema.add_field(
                name=name,
                field_type=FieldType(field_data["type"]),
                required=field_data.get("required", False),
                default=field_data.get("default"),
                description=field_data.get("description", ""),
            )
        
        return schema


# Pre-defined schemas
def create_execution_state_schema() -> StateSchema:
    """Create schema for execution state."""
    schema = StateSchema(name="execution_state", version="1.0.0")
    schema.add_field("execution_id", FieldType.STRING, required=True)
    schema.add_field("status", FieldType.STRING, required=True)
    schema.add_field("input", FieldType.ANY)
    schema.add_field("output", FieldType.ANY)
    schema.add_field("error", FieldType.STRING)
    schema.add_field("started_at", FieldType.STRING)
    schema.add_field("completed_at", FieldType.STRING)
    return schema


def create_agent_state_schema() -> StateSchema:
    """Create schema for agent state."""
    schema = StateSchema(name="agent_state", version="1.0.0")
    schema.add_field("agent_id", FieldType.STRING, required=True)
    schema.add_field("agent_type", FieldType.STRING, required=True)
    schema.add_field("status", FieldType.STRING, required=True)
    schema.add_field("configuration", FieldType.OBJECT)
    schema.add_field("memory", FieldType.OBJECT)
    return schema
