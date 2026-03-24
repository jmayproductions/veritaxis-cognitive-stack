# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Schema
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy schema definitions.

Defines structure and validation for policies.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union


class FieldType(Enum):
    """Policy field types."""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    LIST = "list"
    OBJECT = "object"
    ENUM = "enum"
    PATTERN = "pattern"


class ValidationResult(Enum):
    """Schema validation result."""
    VALID = "valid"
    INVALID = "invalid"
    WARNING = "warning"


@dataclass
class PolicyField:
    """Policy field definition."""
    name: str
    field_type: FieldType
    required: bool = True
    default: Any = None
    description: str = ""
    allowed_values: List[Any] = field(default_factory=list)
    pattern: Optional[str] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None


@dataclass
class PolicySchema:
    """
    Policy schema definition.
    
    Defines structure and validation for a policy type.
    """
    id: str
    name: str
    version: str
    fields: List[PolicyField] = field(default_factory=list)
    description: str = ""
    created: datetime = field(default_factory=datetime.now)
    
    def validate(self, policy_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate policy data against schema."""
        errors: List[str] = []
        warnings: List[str] = []
        validated: Dict[str, Any] = {}
        
        for policy_field in self.fields:
            name = policy_field.name
            
            if name not in policy_data:
                if policy_field.required:
                    errors.append(f"Missing required field: {name}")
                elif policy_field.default is not None:
                    validated[name] = policy_field.default
                continue
            
            value = policy_data[name]
            validation = self._validate_field(policy_field, value)
            
            if validation["valid"]:
                validated[name] = value
            else:
                errors.append(validation["error"])
        
        # Check for unknown fields
        known_fields = {f.name for f in self.fields}
        for key in policy_data:
            if key not in known_fields:
                warnings.append(f"Unknown field: {key}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "validated_data": validated if not errors else None,
        }
    
    def _validate_field(self, policy_field: PolicyField, value: Any) -> Dict[str, Any]:
        """Validate a single field."""
        ft = policy_field.field_type
        
        # Type checking
        type_valid = True
        expected_type = None
        
        if ft == FieldType.STRING:
            type_valid = isinstance(value, str)
            expected_type = "string"
        elif ft == FieldType.INTEGER:
            type_valid = isinstance(value, int) and not isinstance(value, bool)
            expected_type = "integer"
        elif ft == FieldType.FLOAT:
            type_valid = isinstance(value, (int, float)) and not isinstance(value, bool)
            expected_type = "float"
        elif ft == FieldType.BOOLEAN:
            type_valid = isinstance(value, bool)
            expected_type = "boolean"
        elif ft == FieldType.LIST:
            type_valid = isinstance(value, list)
            expected_type = "list"
        elif ft == FieldType.OBJECT:
            type_valid = isinstance(value, dict)
            expected_type = "object"
        
        if not type_valid:
            return {
                "valid": False,
                "error": f"Field {policy_field.name}: expected {expected_type}, got {type(value).__name__}",
            }
        
        # Enum validation
        if ft == FieldType.ENUM and policy_field.allowed_values:
            if value not in policy_field.allowed_values:
                return {
                    "valid": False,
                    "error": f"Field {policy_field.name}: value '{value}' not in allowed values",
                }
        
        # Range validation
        if ft in (FieldType.INTEGER, FieldType.FLOAT):
            if policy_field.min_value is not None and value < policy_field.min_value:
                return {
                    "valid": False,
                    "error": f"Field {policy_field.name}: value {value} below minimum {policy_field.min_value}",
                }
            if policy_field.max_value is not None and value > policy_field.max_value:
                return {
                    "valid": False,
                    "error": f"Field {policy_field.name}: value {value} above maximum {policy_field.max_value}",
                }
        
        # Pattern validation
        if ft == FieldType.PATTERN and policy_field.pattern:
            import re
            if not re.match(policy_field.pattern, str(value)):
                return {
                    "valid": False,
                    "error": f"Field {policy_field.name}: value does not match pattern",
                }
        
        return {"valid": True}
    
    def add_field(self, policy_field: PolicyField) -> None:
        """Add a field to the schema."""
        self.fields.append(policy_field)
    
    def get_field(self, name: str) -> Optional[PolicyField]:
        """Get a field by name."""
        for f in self.fields:
            if f.name == name:
                return f
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert schema to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "fields": [
                {
                    "name": f.name,
                    "type": f.field_type.value,
                    "required": f.required,
                    "description": f.description,
                }
                for f in self.fields
            ],
        }
