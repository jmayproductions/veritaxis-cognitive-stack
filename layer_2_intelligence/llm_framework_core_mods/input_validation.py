"""
LLM Framework Input Validation Framework
=========================================

Standardized input validation across all modules.
Provides consistent error handling and validation rules.
"""

from typing import Any, Callable, Optional, Dict, List, Type
from dataclasses import dataclass
import inspect

from .exceptions import (
    InvalidParameterError,
    TypeMismatchError,
    MissingRequiredParameterError,
    RangeViolationError,
    NormalizationError,
    create_validation_error,
    create_range_error,
)


@dataclass
class ValidationRule:
    """A single validation rule for a parameter."""
    
    parameter_name: str
    required: bool = True
    allowed_type: Optional[Type] = None
    allowed_types: Optional[List[Type]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    custom_validator: Optional[Callable[[Any], bool]] = None
    custom_error_message: Optional[str] = None
    description: str = ""


class InputValidator:
    """
    Standardized input validation for framework modules.
    
    Usage:
        validator = InputValidator("runtime")
        validator.add_rule(ValidationRule(
            parameter_name="time_budget_ms",
            required=True,
            allowed_type=int,
            min_value=1,
            description="Time budget must be positive"
        ))
        validator.validate({"time_budget_ms": 5000})
    """
    
    def __init__(self, module_name: str = ""):
        self.module_name = module_name
        self.rules: Dict[str, ValidationRule] = {}
    
    def add_rule(self, rule: ValidationRule) -> "InputValidator":
        """Add a validation rule."""
        self.rules[rule.parameter_name] = rule
        return self
    
    def add_rules(self, rules: List[ValidationRule]) -> "InputValidator":
        """Add multiple validation rules."""
        for rule in rules:
            self.add_rule(rule)
        return self
    
    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate input data against all rules.
        
        Returns the validated data if all checks pass.
        Raises InvalidParameterError if any check fails.
        """
        validated = {}
        
        for param_name, rule in self.rules.items():
            # Check required
            if rule.required and param_name not in data:
                raise MissingRequiredParameterError(
                    message=f"Required parameter missing: {param_name}",
                    error_code="MISSING_REQUIRED",
                    module=self.module_name,
                    context={"parameter": param_name, "description": rule.description},
                )
            
            if param_name not in data:
                continue
            
            value = data[param_name]
            
            # Type checking
            if rule.allowed_type is not None:
                if not isinstance(value, rule.allowed_type):
                    raise TypeMismatchError(
                        message=f"{param_name}: expected {rule.allowed_type.__name__}, got {type(value).__name__}",
                        error_code="TYPE_MISMATCH",
                        module=self.module_name,
                        context={
                            "parameter": param_name,
                            "expected": rule.allowed_type.__name__,
                            "actual": type(value).__name__,
                            "description": rule.description,
                        },
                    )
            
            if rule.allowed_types is not None:
                if not isinstance(value, tuple(rule.allowed_types)):
                    type_names = ", ".join(t.__name__ for t in rule.allowed_types)
                    raise TypeMismatchError(
                        message=f"{param_name}: expected one of [{type_names}], got {type(value).__name__}",
                        error_code="TYPE_MISMATCH",
                        module=self.module_name,
                        context={
                            "parameter": param_name,
                            "expected": type_names,
                            "actual": type(value).__name__,
                            "description": rule.description,
                        },
                    )
            
            # Range checking
            if rule.min_value is not None and value < rule.min_value:
                raise RangeViolationError(
                    message=f"{param_name}: minimum value is {rule.min_value}, got {value}",
                    error_code="RANGE_VIOLATION_MIN",
                    module=self.module_name,
                    context={
                        "parameter": param_name,
                        "min_value": rule.min_value,
                        "actual": value,
                        "description": rule.description,
                    },
                )
            
            if rule.max_value is not None and value > rule.max_value:
                raise RangeViolationError(
                    message=f"{param_name}: maximum value is {rule.max_value}, got {value}",
                    error_code="RANGE_VIOLATION_MAX",
                    module=self.module_name,
                    context={
                        "parameter": param_name,
                        "max_value": rule.max_value,
                        "actual": value,
                        "description": rule.description,
                    },
                )
            
            # Custom validation
            if rule.custom_validator is not None:
                try:
                    if not rule.custom_validator(value):
                        error_msg = rule.custom_error_message or f"Validation failed for {param_name}"
                        raise InvalidParameterError(
                            message=error_msg,
                            error_code="CUSTOM_VALIDATION_FAILED",
                            module=self.module_name,
                            context={"parameter": param_name, "value": value},
                        )
                except Exception as e:
                    if isinstance(e, InvalidParameterError):
                        raise
                    raise InvalidParameterError(
                        message=f"Validation error for {param_name}: {str(e)}",
                        error_code="VALIDATION_ERROR",
                        module=self.module_name,
                        context={"parameter": param_name, "error": str(e)},
                    )
            
            validated[param_name] = value
        
        return validated
    
    def validate_single(
        self,
        parameter_name: str,
        value: Any,
    ) -> Any:
        """Validate a single parameter."""
        if parameter_name not in self.rules:
            raise InvalidParameterError(
                message=f"No validation rule for {parameter_name}",
                error_code="UNKNOWN_PARAMETER",
                module=self.module_name,
                context={"parameter": parameter_name},
            )
        
        return self.validate({parameter_name: value})[parameter_name]


def validate_range(
    parameter_name: str,
    value: float,
    min_value: float,
    max_value: float,
    module: str = "",
) -> float:
    """Convenience function to validate a numeric range."""
    if value < min_value or value > max_value:
        raise create_range_error(
            parameter=parameter_name,
            min_value=min_value,
            max_value=max_value,
            actual=value,
            module=module,
        )
    return value


def validate_positive(
    parameter_name: str,
    value: float,
    module: str = "",
) -> float:
    """Convenience function to validate positive value."""
    if value <= 0:
        raise create_range_error(
            parameter=parameter_name,
            min_value=0.000001,
            max_value=float('inf'),
            actual=value,
            module=module,
        )
    return value


def validate_non_negative(
    parameter_name: str,
    value: float,
    module: str = "",
) -> float:
    """Convenience function to validate non-negative value."""
    if value < 0:
        raise create_range_error(
            parameter=parameter_name,
            min_value=0,
            max_value=float('inf'),
            actual=value,
            module=module,
        )
    return value


def validate_probability(
    parameter_name: str,
    value: float,
    module: str = "",
) -> float:
    """Convenience function to validate probability [0, 1]."""
    if value < 0 or value > 1.0:
        raise create_range_error(
            parameter=parameter_name,
            min_value=0.0,
            max_value=1.0,
            actual=value,
            module=module,
        )
    return value


def validate_type(
    parameter_name: str,
    value: Any,
    expected_type: Type,
    module: str = "",
) -> Any:
    """Convenience function to validate type."""
    if not isinstance(value, expected_type):
        raise TypeMismatchError(
            message=f"{parameter_name}: expected {expected_type.__name__}, got {type(value).__name__}",
            error_code="TYPE_MISMATCH",
            module=module,
            context={
                "parameter": parameter_name,
                "expected": expected_type.__name__,
                "actual": type(value).__name__,
            },
        )
    return value


def validate_not_none(
    parameter_name: str,
    value: Any,
    module: str = "",
) -> Any:
    """Convenience function to validate not None."""
    if value is None:
        raise MissingRequiredParameterError(
            message=f"Parameter cannot be None: {parameter_name}",
            error_code="NULL_NOT_ALLOWED",
            module=module,
            context={"parameter": parameter_name},
        )
    return value
