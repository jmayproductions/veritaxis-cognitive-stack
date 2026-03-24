"""
Tool Plugin Base Class

Base class for tool/function plugins that can be called by agents.
"""

from typing import Any, Dict, List, Optional
from abc import abstractmethod
import logging

from .base import Plugin
from .types import PluginType, ToolPluginProtocol

logger = logging.getLogger(__name__)


class ToolPlugin(Plugin, ToolPluginProtocol):
    """Base class for tool plugins.
    
    Tool plugins provide callable functions for agents:
    - Web search
    - Calculator
    - Database queries
    - File operations
    - API calls
    
    Subclasses must implement:
    - execute(): Execute the tool with given parameters
    - get_schema(): Return tool schema for function calling
    """
    
    def __init__(self, manifest: Optional[Any] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize tool plugin.
        
        Args:
            manifest: Plugin manifest (can be None for testing)
            config: Plugin configuration dict
        """
        # Create dummy manifest if not provided (for testing)
        if manifest is None:
            from .base import PluginManifest, PluginType as PT
            manifest = PluginManifest(
                name="test-tool",
                version="1.0.0",
                author="test",
                description="Test tool plugin",
                type=PT.TOOL,
                entry_point="test:TestTool"
            )
        config = config or {}
        super().__init__(manifest, config)
        self._plugin_type = PluginType.TOOL
        
        # Tool-specific config (use private backing fields)
        self._tool_name: str = ""
        self._tool_description: str = ""
        self.requires_approval: bool = False
        self.timeout: int = 10
        
    def validate_config(self) -> None:
        """Validate tool configuration.
        
        Raises:
            PluginConfigError: If configuration is invalid
        """
        super().validate_config()
        
        # Extract tool config
        tool_config = self.config.get('tool', {})
        
        # Tool name
        self._tool_name = tool_config.get('name', self.__class__.__name__)
        
        # Tool description
        self._tool_description = tool_config.get(
            'description',
            'No description provided'
        )
        
        # Requires approval
        self.requires_approval = tool_config.get('requires_approval', False)
        
        # Timeout
        timeout = tool_config.get('timeout', 10)
        if not isinstance(timeout, int) or timeout <= 0:
            raise ValueError(f"timeout must be positive integer, got: {timeout}")
        self.timeout = timeout
        
        logger.debug(
            f"Tool config validated: name={self._tool_name}, "
            f"approval={self.requires_approval}, timeout={self.timeout}s"
        )
    
    @property
    def tool_name(self) -> str:
        """Get tool name."""
        return self._tool_name
    
    @tool_name.setter
    def tool_name(self, value: str) -> None:
        """Set tool name."""
        self._tool_name = value
    
    @property
    def tool_description(self) -> str:
        """Get tool description."""
        return self._tool_description
    
    @tool_description.setter
    def tool_description(self, value: str) -> None:
        """Set tool description."""
        self._tool_description = value
    
    @abstractmethod
    def execute(self, **kwargs: Any) -> Any:
        """Execute the tool.
        
        Args:
            **kwargs: Tool-specific parameters
            
        Returns:
            Tool execution result (any type)
            
        Raises:
            PluginError: If execution fails
        """
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for function calling.
        
        Returns OpenAI-compatible function schema.
        
        Returns:
            Dict with tool schema including:
            - name: Tool name
            - description: Tool description
            - parameters: JSON Schema for parameters
            
        Example:
            {
                "name": "web_search",
                "description": "Search the web for information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query"
                        }
                    },
                    "required": ["query"]
                }
            }
        """
        pass
    
    def validate_parameters(self, **kwargs: Any) -> None:
        """Validate tool parameters before execution.
        
        Optional method for parameter validation.
        
        Args:
            **kwargs: Parameters to validate
            
        Raises:
            ValueError: If parameters are invalid
        """
        pass
    
    def get_example_usage(self) -> str:
        """Get example usage string.
        
        Optional method for documentation.
        
        Returns:
            Example usage string
        """
        return f"Usage: {self.tool_name}(...)"
    
    def can_execute(self) -> bool:
        """Check if tool can currently execute.
        
        Optional method for runtime availability checks.
        
        Returns:
            True if tool can execute
        """
        return True
    
    def estimate_cost(self, **kwargs: Any) -> float:
        """Estimate execution cost.
        
        Optional method for cost tracking.
        
        Args:
            **kwargs: Execution parameters
            
        Returns:
            Estimated cost in USD
        """
        return 0.0
    
    def _format_result(self, result: Any) -> str:
        """Format result for display.
        
        Args:
            result: Raw result
            
        Returns:
            Formatted result string
        """
        if isinstance(result, str):
            return result
        elif isinstance(result, dict):
            return "\n".join(f"{k}: {v}" for k, v in result.items())
        elif isinstance(result, list):
            return "\n".join(str(item) for item in result)
        else:
            return str(result)
