# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Validator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum

from .state_schema import StateSchema, FieldType


class ValidationLevel(str, Enum):
    """Validation strictness levels."""
    STRICT = "strict"      # All errors fail
    STANDARD = "standard"  # Required fields + types
    LENIENT = "lenient"    # Only required fields


@dataclass
class ValidationError:
    """A validation error."""
    field: str
    message: str
    severity: str = "error"
    value: Any = None


@dataclass
class ValidationResult:
    """Result of validation."""
    valid: bool
    errors: List[ValidationError] = field(default_factory=list)
    warnings: List[ValidationError] = field(default_factory=list)
    validated_at: datetime = field(default_factory=datetime.now)
    
    def add_error(self, field: str, message: str, value: Any = None) -> None:
        """Add a validation error."""
        self.errors.append(ValidationError(
            field=field,
            message=message,
            severity="error",
            value=value,
        ))
        self.valid = False
    
    def add_warning(self, field: str, message: str, value: Any = None) -> None:
        """Add a validation warning."""
        self.warnings.append(ValidationError(
            field=field,
            message=message,
            severity="warning",
            value=value,
        ))


class StateValidator:
    """
    Validates state against schemas and rules.
    
    Provides:
    - Schema validation
    - Custom rule validation
    - Constraint checking
    - Cross-field validation
    """
    
    def __init__(self, level: ValidationLevel = ValidationLevel.STANDARD):
        self._level = level
        self._custom_validators: Dict[str, Callable] = {}
        self._global_validators: List[Callable] = []
    
    def register_validator(
        self,
        field: str,
        validator: Callable[[Any], tuple[bool, str]],
    ) -> None:
        """Register a custom field validator."""
        self._custom_validators[field] = validator
    
    def register_global_validator(
        self,
        validator: Callable[[Dict[str, Any]], tuple[bool, str]],
    ) -> None:
        """Register a global state validator."""
        self._global_validators.append(validator)
    
    def validate(
        self,
        data: Dict[str, Any],
        schema: Optional[StateSchema] = None,
    ) -> ValidationResult:
        """
        Validate state data.
        
        Args:
            data: State data to validate
            schema: Optional schema to validate against
            
        Returns:
            ValidationResult
        """
        result = ValidationResult(valid=True)
        
        # Schema validation
        if schema:
            self._validate_schema(data, schema, result)
        
        # Custom field validators
        for field, validator in self._custom_validators.items():
            if field in data:
                valid, message = validator(data[field])
                if not valid:
                    result.add_error(field, message, data[field])
        
        # Global validators
        for validator in self._global_validators:
            valid, message = validator(data)
            if not valid:
                result.add_error("_global", message)
        
        return result
    
    def _validate_schema(
        self,
        data: Dict[str, Any],
        schema: StateSchema,
        result: ValidationResult,
    ) -> None:
        """Validate against schema."""
        # Check required fields
        for field_name, state_field in schema.fields.items():
            if state_field.required and field_name not in data:
                result.add_error(
                    field_name,
                    f"Required field '{field_name}' is missing",
                )
            elif field_name in data:
                self._validate_field(
                    field_name, data[field_name], state_field, result
                )
        
        # Check for unknown fields (in strict mode)
        if self._level == ValidationLevel.STRICT:
            for key in data.keys():
                if key not in schema.fields:
                    result.add_warning(
                        key,
                        f"Unknown field '{key}' not in schema",
                    )
    
    def _validate_field(
        self,
        name: str,
        value: Any,
        state_field: Any,
        result: ValidationResult,
    ) -> None:
        """Validate a single field."""
        if value is None:
            if state_field.required:
                result.add_error(name, f"Field '{name}' cannot be None")
            return
        
        # Type validation
        expected_type = state_field.field_type
        
        if expected_type == FieldType.STRING:
            if not isinstance(value, str):
                result.add_error(
                    name,
                    f"Expected string, got {type(value).__name__}",
                    value,
                )
        elif expected_type == FieldType.INTEGER:
            if not isinstance(value, int) or isinstance(value, bool):
                result.add_error(
                    name,
                    f"Expected integer, got {type(value).__name__}",
                    value,
                )
        elif expected_type == FieldType.FLOAT:
            if not isinstance(value, (int, float)):
                result.add_error(
                    name,
                    f"Expected float, got {type(value).__name__}",
                    value,
                )
        elif expected_type == FieldType.BOOLEAN:
            if not isinstance(value, bool):
                result.add_error(
                    name,
                    f"Expected boolean, got {type(value).__name__}",
                    value,
                )
        elif expected_type == FieldType.OBJECT:
            if not isinstance(value, dict):
                result.add_error(
                    name,
                    f"Expected object, got {type(value).__name__}",
                    value,
                )
            elif state_field.nested_schema:
                # Validate nested schema
                nested_result = self.validate(value, state_field.nested_schema)
                for error in nested_result.errors:
                    result.add_error(
                        f"{name}.{error.field}",
                        error.message,
                        error.value,
                    )
        elif expected_type == FieldType.ARRAY:
            if not isinstance(value, list):
                result.add_error(
                    name,
                    f"Expected array, got {type(value).__name__}",
                    value,
                )
            elif state_field.array_item_type and self._level == ValidationLevel.STRICT:
                for i, item in enumerate(value):
                    self._validate_array_item(
                        f"{name}[{i}]",
                        item,
                        state_field.array_item_type,
                        result,
                    )
    
    def _validate_array_item(
        self,
        path: str,
        value: Any,
        expected_type: FieldType,
        result: ValidationResult,
    ) -> None:
        """Validate an array item."""
        type_checks = {
            FieldType.STRING: lambda v: isinstance(v, str),
            FieldType.INTEGER: lambda v: isinstance(v, int) and not isinstance(v, bool),
            FieldType.FLOAT: lambda v: isinstance(v, (int, float)),
            FieldType.BOOLEAN: lambda v: isinstance(v, bool),
            FieldType.OBJECT: lambda v: isinstance(v, dict),
            FieldType.ARRAY: lambda v: isinstance(v, list),
        }
        
        check = type_checks.get(expected_type)
        if check and not check(value):
            result.add_error(
                path,
                f"Expected {expected_type.value}, got {type(value).__name__}",
                value,
            )
    
    def validate_hash(
        self,
        data: Dict[str, Any],
        expected_hash: str,
    ) -> ValidationResult:
        """Validate data matches expected hash."""
        import hashlib
        import json
        
        result = ValidationResult(valid=True)
        
        raw = json.dumps(data, sort_keys=True, default=str).encode()
        actual_hash = hashlib.sha256(raw).hexdigest()
        
        if actual_hash != expected_hash:
            result.add_error(
                "_hash",
                f"Hash mismatch: expected {expected_hash[:16]}..., got {actual_hash[:16]}...",
            )
        
        return result
    
    def set_level(self, level: ValidationLevel) -> None:
        """Set validation level."""
        self._level = level
    
    @property
    def level(self) -> ValidationLevel:
        """Current validation level."""
        return self._level
