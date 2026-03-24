"""
Module Protocol - Structural type definition for framework modules

Provides a Protocol-based type for modules that enables:
- Duck typing with static type checking
- No inheritance requirement (unlike ABC)
- Better IDE autocomplete and type hints
- Clearer contract definitions
- Compatibility with both BaseModule subclasses and external modules

This is the enforcement-level type contract that replaces implicit expectations.
"""

from typing import Protocol, Dict, Any, runtime_checkable


@runtime_checkable
class Module(Protocol):
    """
    Structural type protocol for framework modules.
    
    Any class implementing these methods is a valid Module,
    regardless of inheritance. This enables:
    
    1. Duck typing with type safety
    2. Third-party modules without BaseModule inheritance
    3. Static type checking (mypy, pylance)
    4. Better IDE support
    
    Required Methods:
    - execute(): Main execution entry point
    - get_input_schema(): Input contract definition
    - get_output_schema(): Output contract definition
    - validate_input(): Input validation (raises on invalid)
    
    Example:
        ```python
        # No inheritance required - structural compatibility
        class MyModule:
            def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
                return {"result": "success"}
            
            def get_input_schema(self) -> Dict[str, Any]:
                return {"type": "object", "properties": {...}}
            
            def get_output_schema(self) -> Dict[str, Any]:
                return {"type": "object", "properties": {...}}
            
            def validate_input(self, data: Dict[str, Any]) -> None:
                if "required_field" not in data:
                    raise ValueError("Missing required_field")
        
        # Type checker confirms MyModule is a valid Module
        def process_module(module: Module) -> None:
            result = module.execute({"input": "data"})
        
        process_module(MyModule())  # ✓ Type safe
        ```
    
    Benefits over ABC:
    - No inheritance coupling
    - Third-party compatibility
    - Structural subtyping (Python 3.8+)
    - Runtime type checking with @runtime_checkable
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the module's main logic.
        
        Args:
            input_data: Input data conforming to input schema
            
        Returns:
            Output data conforming to output schema
            
        Raises:
            InputValidationError: If input validation fails
            OutputSchemaViolationError: If output violates schema
        """
        ...
    
    def get_input_schema(self) -> Dict[str, Any]:
        """
        Define the JSON Schema for expected input.
        
        Returns:
            JSON Schema dictionary (draft-07 compatible)
            
        Example:
            ```python
            {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "model": {"type": "string"}
                },
                "required": ["text"]
            }
            ```
        """
        ...
    
    def get_output_schema(self) -> Dict[str, Any]:
        """
        Define the JSON Schema for expected output.
        
        Returns:
            JSON Schema dictionary (draft-07 compatible)
            
        Example:
            ```python
            {
                "type": "object",
                "properties": {
                    "result": {"type": "string"},
                    "confidence": {"type": "number"}
                },
                "required": ["result"]
            }
            ```
        """
        ...
    
    def validate_input(self, data: Dict[str, Any]) -> None:
        """
        Validate input data against schema.
        
        Args:
            data: Input data to validate
            
        Raises:
            InputValidationError: If validation fails
            ValueError: If validation fails (for compatibility)
            
        Note: This method should RAISE on invalid input, not return bool.
        Returning bool creates ignorable validation (anti-pattern).
        """
        ...


@runtime_checkable
class AsyncModule(Protocol):
    """
    Async variant of Module protocol for async-first modules.
    
    Same contract as Module but with async execute().
    Use when module has I/O-bound operations (API calls, DB queries).
    """
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute module logic asynchronously."""
        ...
    
    def get_input_schema(self) -> Dict[str, Any]:
        """Define input schema."""
        ...
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema."""
        ...
    
    def validate_input(self, data: Dict[str, Any]) -> None:
        """Validate input (raises on invalid)."""
        ...


# Type aliases for convenience
SyncModule = Module
ModuleProtocol = Module  # Alias for backwards compatibility


def is_valid_module(obj: Any) -> bool:
    """
    Runtime check if object implements Module protocol.
    
    Args:
        obj: Object to check
        
    Returns:
        True if obj implements Module protocol
        
    Example:
        ```python
        from core.module_protocol import is_valid_module
        
        class CustomModule:
            def execute(self, input_data): return {}
            def get_input_schema(self): return {}
            def get_output_schema(self): return {}
            def validate_input(self, data): pass
        
        assert is_valid_module(CustomModule())  # True
        assert not is_valid_module(object())     # False
        ```
    """
    return isinstance(obj, Module)


def is_valid_async_module(obj: Any) -> bool:
    """
    Runtime check if object implements AsyncModule protocol.
    
    Args:
        obj: Object to check
        
    Returns:
        True if obj implements AsyncModule protocol
    """
    return isinstance(obj, AsyncModule)
