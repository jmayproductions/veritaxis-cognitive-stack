"""
Base Module - Foundation class for all LLM Framework modules

Provides the abstract base that all llm_logic modules expect.
This is the adapter layer between llm_logic and LLM_FRAMEWORK.

Note: This class implements the Module protocol (core.module_protocol.Module).
You can use either inheritance (BaseModule) or duck typing (Module protocol).
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import logging
import json

logger = logging.getLogger(__name__)


@dataclass
class ModuleMetadata:
    """Metadata for module identification and versioning"""
    name: str
    version: str = "1.0.0"
    category: str = "llm_logic"
    description: str = ""
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    required_inputs: List[str] = field(default_factory=list)


class BaseModule(ABC):
    """
    Abstract base class for all LLM Framework modules.
    
    Implements: core.module_protocol.Module (structural protocol)
    
    Provides:
    - Standardized initialization
    - Input/output schema definitions (ENFORCED via validation)
    - Execution logging
    - Configuration management
    - Module metadata
    
    All llm_logic modules inherit from this class, but external modules
    can implement the Module protocol without inheritance.
    
    Type Safety:
        - Use `Module` protocol for type hints (enables duck typing)
        - Use `BaseModule` for inheritance (provides implementation)
    """
    
    def __init__(
        self,
        name: str = None,
        version: str = "1.0.0",
        category: str = "llm_logic",
        config: Optional[Dict[str, Any]] = None,
        **kwargs
    ):
        """
        Initialize base module.
        
        Args:
            name: Module name (defaults to class name)
            version: Module version
            category: Module category
            config: Optional configuration dictionary
            **kwargs: Additional arguments (for flexibility)
        """
        # Handle both positional config and keyword config
        if config is None and len(kwargs) == 1 and isinstance(list(kwargs.values())[0], dict):
            config = list(kwargs.values())[0]
        
        self.config = config or {}
        
        # Module identification
        self.name = name or self.__class__.__name__
        self.version = version
        self.category = category
        
        # Module metadata
        self.description = ""
        self.tags: List[str] = []
        self.dependencies: List[str] = []
        self.required_inputs: List[str] = []
        
        # Execution tracking
        self.execution_log: List[Dict[str, Any]] = []
        self.last_execution: Optional[datetime] = None
        self.execution_count: int = 0
        
        # Input/output schemas
        self.input_schema: Dict[str, Any] = {}
        self.output_schema: Dict[str, Any] = {}
        
        # Module state
        self._initialized = True
        self._enabled = True
        
        logger.debug(f"Initialized {self.name} v{self.version}")
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Dict[str, Any]:
        """
        Execute the module's main logic.
        
        Must be implemented by all subclasses.
        
        Returns:
            Dictionary with execution results (validated against output_schema)
        """
        pass
    
    def _validate_output_schema(self, output: Dict[str, Any]) -> None:
        """
        Validate output against declared schema.
        
        Args:
            output: Output dictionary to validate
            
        Raises:
            ValueError: If output does not conform to schema
        """
        schema = self.get_output_schema()
        required_props = schema.get('properties', {}).keys()
        
        if not isinstance(output, dict):
            raise ValueError(
                f"{self.name}: Output must be dict, got {type(output).__name__}"
            )
        
        # Check required properties exist
        for prop in required_props:
            if prop not in output:
                raise ValueError(
                    f"{self.name}: Missing required output property '{prop}'"
                )
    
    def get_output_schema(self) -> Dict[str, Any]:
        """
        Return the expected output schema.
        
        Override in subclasses to define specific output structure.
        
        Returns:
            JSON Schema-like dictionary
        """
        return self.output_schema or {
            "type": "object",
            "properties": {
                "status": {"type": "string"},
                "result": {"type": "object"}
            }
        }
    
    def get_input_schema(self) -> Dict[str, Any]:
        """
        Return the expected input schema.
        
        Returns:
            JSON Schema-like dictionary
        """
        return self.input_schema
    
    def validate_input(self, inputs: Dict[str, Any]) -> None:
        """
        Validate inputs against schema.
        
        Args:
            inputs: Input dictionary to validate
            
        Raises:
            ValueError: If required inputs are missing or invalid
        """
        missing = [req for req in self.required_inputs if req not in inputs]
        if missing:
            raise ValueError(
                f"Missing required inputs for {self.name}: {', '.join(missing)}"
            )
    
    def log_execution(
        self,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        success: bool,
        error: Optional[str] = None,
        duration_ms: float = 0.0
    ) -> None:
        """
        Log execution details.
        
        Args:
            inputs: Input data (sanitized)
            outputs: Output data
            success: Whether execution succeeded
            error: Error message if failed
            duration_ms: Execution duration
        """
        self.last_execution = datetime.now()
        self.execution_count += 1
        
        log_entry = {
            "timestamp": self.last_execution.isoformat(),
            "module": self.name,
            "success": success,
            "duration_ms": duration_ms,
            "error": error
        }
        
        self.execution_log.append(log_entry)
        
        # Keep only last 100 entries
        if len(self.execution_log) > 100:
            self.execution_log = self.execution_log[-100:]
        
        if success:
            logger.debug(f"{self.name} executed successfully in {duration_ms:.2f}ms")
        else:
            logger.error(f"{self.name} failed: {error}")
    
    def format_output(
        self,
        data: Dict[str, Any],
        status: str = "success"
    ) -> Dict[str, Any]:
        """
        Format output in standard structure.
        
        Args:
            data: Output data
            status: Status string
            
        Returns:
            Formatted output dictionary
        """
        return {
            "status": status,
            "module": self.name,
            "version": self.version,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
    
    def get_metadata(self) -> ModuleMetadata:
        """Get module metadata"""
        return ModuleMetadata(
            name=self.name,
            version=self.version,
            category=self.category,
            description=self.description,
            tags=self.tags,
            dependencies=self.dependencies,
            required_inputs=self.required_inputs
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        return {
            "module": self.name,
            "version": self.version,
            "execution_count": self.execution_count,
            "last_execution": self.last_execution.isoformat() if self.last_execution else None,
            "enabled": self._enabled
        }
    
    def enable(self) -> None:
        """Enable the module"""
        self._enabled = True
        logger.info(f"{self.name} enabled")
    
    def disable(self) -> None:
        """Disable the module"""
        self._enabled = False
        logger.info(f"{self.name} disabled")
    
    def is_enabled(self) -> bool:
        """Check if module is enabled"""
        return self._enabled
    
    def __repr__(self) -> str:
        return f"<{self.name} v{self.version} ({self.category})>"
