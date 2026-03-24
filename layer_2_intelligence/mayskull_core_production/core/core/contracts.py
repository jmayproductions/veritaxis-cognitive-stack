"""
mayskull.core - Core Contracts
================================

Contract definitions for inter-component communication.

Provides:
- Input/Output contracts with schema validation
- Service contracts with SLA guarantees
- Contract registry for discovery
- Runtime contract enforcement

Design Philosophy:
- Explicit over implicit
- Fail-fast on violations
- Self-documenting interfaces
- Schema-first design
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Type, TypeVar, Generic, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import json
import hashlib

from .exceptions import ContractViolation, SchemaViolation


T = TypeVar("T")


# ═══════════════════════════════════════════════════════════════════════════════
# BASE CONTRACT
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass
class ContractMetadata:
    """Metadata for contract identification and versioning."""
    
    name: str
    version: str = "1.0.0"
    description: str = ""
    author: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    deprecated: bool = False
    deprecation_message: str = ""
    
    def contract_id(self) -> str:
        """Generate a unique contract ID."""
        content = f"{self.name}:{self.version}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


class Contract(ABC):
    """
    Base class for all contracts.
    
    A contract defines the expected interface between components.
    Contracts are explicit, versioned, and enforced at runtime.
    """
    
    def __init__(self, metadata: ContractMetadata):
        self.metadata = metadata
    
    @abstractmethod
    def validate(self, data: Any) -> bool:
        """
        Validate data against the contract.
        
        Returns True if valid, raises ContractViolation otherwise.
        """
        ...
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Get JSON Schema representation of the contract."""
        ...
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.metadata.name}:{self.metadata.version})"


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMA VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════


class SchemaValidator:
    """
    Simple JSON Schema validator.
    
    Validates data against a subset of JSON Schema.
    For production, use jsonschema library.
    """
    
    def validate(self, data: Any, schema: Dict[str, Any], path: str = "$") -> List[str]:
        """
        Validate data against schema.
        
        Returns list of validation errors (empty if valid).
        """
        errors = []
        
        schema_type = schema.get("type")
        
        # Type validation
        if schema_type:
            if not self._check_type(data, schema_type):
                errors.append(f"{path}: expected type {schema_type}, got {type(data).__name__}")
                return errors  # Stop on type mismatch
        
        # Object validation
        if schema_type == "object":
            if not isinstance(data, dict):
                errors.append(f"{path}: expected object, got {type(data).__name__}")
                return errors
            
            # Required properties
            required = schema.get("required", [])
            for prop in required:
                if prop not in data:
                    errors.append(f"{path}: missing required property '{prop}'")
            
            # Property validation
            properties = schema.get("properties", {})
            for prop, prop_schema in properties.items():
                if prop in data:
                    prop_errors = self.validate(data[prop], prop_schema, f"{path}.{prop}")
                    errors.extend(prop_errors)
            
            # Additional properties
            if not schema.get("additionalProperties", True):
                for prop in data:
                    if prop not in properties:
                        errors.append(f"{path}: unexpected property '{prop}'")
        
        # Array validation
        elif schema_type == "array":
            if not isinstance(data, list):
                errors.append(f"{path}: expected array, got {type(data).__name__}")
                return errors
            
            items_schema = schema.get("items")
            if items_schema:
                for i, item in enumerate(data):
                    item_errors = self.validate(item, items_schema, f"{path}[{i}]")
                    errors.extend(item_errors)
            
            # Length constraints
            min_items = schema.get("minItems")
            max_items = schema.get("maxItems")
            if min_items is not None and len(data) < min_items:
                errors.append(f"{path}: array has {len(data)} items, minimum is {min_items}")
            if max_items is not None and len(data) > max_items:
                errors.append(f"{path}: array has {len(data)} items, maximum is {max_items}")
        
        # String validation
        elif schema_type == "string":
            min_length = schema.get("minLength")
            max_length = schema.get("maxLength")
            if min_length is not None and len(data) < min_length:
                errors.append(f"{path}: string length {len(data)} is less than minimum {min_length}")
            if max_length is not None and len(data) > max_length:
                errors.append(f"{path}: string length {len(data)} exceeds maximum {max_length}")
            
            # Enum validation
            enum = schema.get("enum")
            if enum and data not in enum:
                errors.append(f"{path}: value '{data}' not in enum {enum}")
        
        # Number validation
        elif schema_type in ("number", "integer"):
            minimum = schema.get("minimum")
            maximum = schema.get("maximum")
            if minimum is not None and data < minimum:
                errors.append(f"{path}: value {data} is less than minimum {minimum}")
            if maximum is not None and data > maximum:
                errors.append(f"{path}: value {data} exceeds maximum {maximum}")
        
        return errors
    
    def _check_type(self, data: Any, schema_type: str) -> bool:
        """Check if data matches the schema type."""
        type_map = {
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "array": list,
            "object": dict,
            "null": type(None),
        }
        
        expected = type_map.get(schema_type)
        if expected is None:
            return True  # Unknown type, skip check
        
        return isinstance(data, expected)


# Global validator instance
_validator = SchemaValidator()


# ═══════════════════════════════════════════════════════════════════════════════
# DATA CONTRACTS
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass
class InputContract(Contract):
    """
    Contract for input data validation.
    
    Defines the expected structure and constraints
    for input data to a component.
    """
    
    schema: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not hasattr(self, "metadata"):
            self.metadata = ContractMetadata(name="InputContract")
    
    def validate(self, data: Any) -> bool:
        """Validate input data against schema."""
        errors = _validator.validate(data, self.schema)
        
        if errors:
            raise SchemaViolation(
                message=f"Input validation failed: {'; '.join(errors)}",
                schema=self.schema,
                path=errors[0].split(":")[0] if errors else None,
            )
        
        return True
    
    def get_schema(self) -> Dict[str, Any]:
        """Get the input schema."""
        return self.schema


@dataclass
class OutputContract(Contract):
    """
    Contract for output data validation.
    
    Defines the expected structure and constraints
    for output data from a component.
    """
    
    schema: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not hasattr(self, "metadata"):
            self.metadata = ContractMetadata(name="OutputContract")
    
    def validate(self, data: Any) -> bool:
        """Validate output data against schema."""
        errors = _validator.validate(data, self.schema)
        
        if errors:
            raise SchemaViolation(
                message=f"Output validation failed: {'; '.join(errors)}",
                schema=self.schema,
                path=errors[0].split(":")[0] if errors else None,
            )
        
        return True
    
    def get_schema(self) -> Dict[str, Any]:
        """Get the output schema."""
        return self.schema


# ═══════════════════════════════════════════════════════════════════════════════
# SERVICE CONTRACT
# ═══════════════════════════════════════════════════════════════════════════════


@dataclass
class SLAGuarantee:
    """Service Level Agreement guarantee."""
    
    name: str
    description: str
    
    # Performance targets
    latency_p50_ms: Optional[float] = None
    latency_p99_ms: Optional[float] = None
    availability_percent: float = 99.0
    
    # Rate limits
    requests_per_second: Optional[float] = None
    burst_size: Optional[int] = None
    
    # Timeouts
    timeout_seconds: float = 30.0
    retry_limit: int = 3


@dataclass
class ServiceContract(Contract):
    """
    Contract for service-level agreements.
    
    Defines the expected behavior, performance,
    and guarantees of a service.
    """
    
    # IO contracts
    input_contract: InputContract = field(default_factory=InputContract)
    output_contract: OutputContract = field(default_factory=OutputContract)
    
    # SLA
    sla: SLAGuarantee = field(default_factory=lambda: SLAGuarantee(
        name="default",
        description="Default SLA",
    ))
    
    # Dependencies
    required_capabilities: List[str] = field(default_factory=list)
    optional_capabilities: List[str] = field(default_factory=list)
    
    # Error handling
    retryable_errors: List[str] = field(default_factory=list)
    fatal_errors: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not hasattr(self, "metadata"):
            self.metadata = ContractMetadata(name="ServiceContract")
    
    def validate(self, data: Any) -> bool:
        """Validate service request."""
        return self.input_contract.validate(data)
    
    def validate_response(self, data: Any) -> bool:
        """Validate service response."""
        return self.output_contract.validate(data)
    
    def get_schema(self) -> Dict[str, Any]:
        """Get combined schema."""
        return {
            "input": self.input_contract.get_schema(),
            "output": self.output_contract.get_schema(),
            "sla": {
                "name": self.sla.name,
                "latency_p99_ms": self.sla.latency_p99_ms,
                "availability_percent": self.sla.availability_percent,
                "timeout_seconds": self.sla.timeout_seconds,
            },
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CONTRACT REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════


class ContractRegistry:
    """
    Central registry for contracts.
    
    Enables contract discovery and verification.
    """
    
    _instance: Optional["ContractRegistry"] = None
    
    def __init__(self):
        self._contracts: Dict[str, Contract] = {}
    
    @classmethod
    def get_instance(cls) -> "ContractRegistry":
        """Get singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def register(self, contract: Contract) -> str:
        """
        Register a contract.
        
        Returns the contract ID.
        """
        contract_id = contract.metadata.contract_id()
        self._contracts[contract_id] = contract
        return contract_id
    
    def get(self, contract_id: str) -> Optional[Contract]:
        """Get a contract by ID."""
        return self._contracts.get(contract_id)
    
    def find_by_name(self, name: str) -> List[Contract]:
        """Find contracts by name."""
        return [
            c for c in self._contracts.values()
            if c.metadata.name == name
        ]
    
    def list_all(self) -> List[Contract]:
        """List all registered contracts."""
        return list(self._contracts.values())
    
    def clear(self) -> None:
        """Clear all contracts."""
        self._contracts.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# CONTRACT DECORATORS
# ═══════════════════════════════════════════════════════════════════════════════


def validate_input(contract: InputContract):
    """
    Decorator to validate function input against a contract.
    
    Example:
        @validate_input(InputContract(schema={"type": "object"}))
        def process(data: dict) -> dict:
            return data
    """
    def decorator(fn: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            # Assume first argument is the data to validate
            if args:
                contract.validate(args[0])
            elif "data" in kwargs:
                contract.validate(kwargs["data"])
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def validate_output(contract: OutputContract):
    """
    Decorator to validate function output against a contract.
    
    Example:
        @validate_output(OutputContract(schema={"type": "object"}))
        def process(data: dict) -> dict:
            return data
    """
    def decorator(fn: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            contract.validate(result)
            return result
        return wrapper
    return decorator


def with_contract(service_contract: ServiceContract):
    """
    Decorator to enforce a full service contract.
    
    Validates both input and output.
    
    Example:
        @with_contract(my_service_contract)
        def my_service(request: dict) -> dict:
            return {"status": "ok"}
    """
    def decorator(fn: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            # Validate input
            if args:
                service_contract.validate(args[0])
            elif "request" in kwargs:
                service_contract.validate(kwargs["request"])
            
            # Execute
            result = fn(*args, **kwargs)
            
            # Validate output
            service_contract.validate_response(result)
            
            return result
        return wrapper
    return decorator
