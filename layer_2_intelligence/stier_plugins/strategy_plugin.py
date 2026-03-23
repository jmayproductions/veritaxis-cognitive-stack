"""
Strategy Plugin Base Class

Base class for reasoning strategy plugins (e.g., Chain-of-Thought, ReAct, Tree-of-Thought).
"""

from typing import Any, Dict, List, Optional
from abc import abstractmethod
import logging

from .base import Plugin
from .types import PluginType, StrategyPluginProtocol

logger = logging.getLogger(__name__)


class StrategyPlugin(Plugin, StrategyPluginProtocol):
    """Base class for reasoning strategy plugins.
    
    Strategy plugins implement different reasoning approaches:
    - Chain-of-Thought
    - ReAct (Reason + Act)
    - Tree-of-Thought
    - Self-Consistency
    - Reflexion
    
    Subclasses must implement:
    - apply(): Apply strategy to a problem/query
    """
    
    def __init__(self, manifest: Optional[Any] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize strategy plugin.
        
        Args:
            manifest: Plugin manifest (can be None for testing)
            config: Plugin configuration dict
        """
        if manifest is None:
            from .base import PluginManifest, PluginType as PT
            manifest = PluginManifest(
                name="test-strategy",
                version="1.0.0",
                author="test",
                description="Test strategy plugin",
                type=PT.STRATEGY,
                entry_point="test:TestStrategy"
            )
        config = config or {}
        super().__init__(manifest, config)
        self._plugin_type = PluginType.STRATEGY
        
        # Strategy-specific config (use private backing field)
        self._strategy_name: str = ""
        self.max_steps: int = 10
        self.temperature: float = 0.7
        self.enable_reflection: bool = False
        
    def validate_config(self) -> None:
        """Validate strategy configuration.
        
        Raises:
            PluginConfigError: If configuration is invalid
        """
        super().validate_config()
        
        # Extract strategy config
        strategy_config = self.config.get('strategy', {})
        
        # Strategy name
        self._strategy_name = strategy_config.get(
            'name',
            self.__class__.__name__
        )
        
        # Max steps
        max_steps = strategy_config.get('max_steps', 10)
        if not isinstance(max_steps, int) or max_steps <= 0:
            raise ValueError(f"max_steps must be positive integer, got: {max_steps}")
        self.max_steps = max_steps
        
        # Temperature
        temperature = strategy_config.get('temperature', 0.7)
        if not isinstance(temperature, (int, float)) or not 0 <= temperature <= 2:
            raise ValueError(f"temperature must be in [0, 2], got: {temperature}")
        self.temperature = float(temperature)
        
        # Enable reflection
        self.enable_reflection = strategy_config.get('enable_reflection', False)
        
        logger.debug(
            f"Strategy config validated: name={self._strategy_name}, "
            f"max_steps={self.max_steps}, temp={self.temperature}, "
            f"reflection={self.enable_reflection}"
        )
    
    @property
    def strategy_name(self) -> str:
        """Get strategy name."""
        return self._strategy_name
    
    @strategy_name.setter
    def strategy_name(self, value: str) -> None:
        """Set strategy name."""
        self._strategy_name = value
    
    @abstractmethod
    def apply(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """Apply reasoning strategy to query.
        
        Args:
            query: Query/problem to reason about
            context: Optional context dict with additional info
            **kwargs: Strategy-specific parameters
            
        Returns:
            Dict with:
            - answer: Final answer/solution
            - steps: List of reasoning steps
            - metadata: Additional metadata (tokens used, time, etc.)
            
        Raises:
            PluginError: If strategy application fails
        """
        pass
    
    def format_prompt(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Format query into strategy-specific prompt.
        
        Optional method for prompt engineering.
        
        Args:
            query: Original query
            context: Optional context
            
        Returns:
            Formatted prompt
        """
        return query
    
    def parse_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into structured output.
        
        Optional method for response parsing.
        
        Args:
            response: Raw LLM response
            
        Returns:
            Parsed response dict
        """
        return {"answer": response}
    
    def validate_step(self, step: Dict[str, Any]) -> bool:
        """Validate a reasoning step.
        
        Optional method for step validation.
        
        Args:
            step: Step dict
            
        Returns:
            True if step is valid
        """
        return True
    
    def should_continue(
        self,
        steps: List[Dict[str, Any]],
        current_result: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Check if reasoning should continue.
        
        Optional method for early stopping.
        
        Args:
            steps: List of steps taken so far
            current_result: Current result (if any)
            
        Returns:
            True if reasoning should continue
        """
        return len(steps) < self.max_steps
    
    def reflect(
        self,
        steps: List[Dict[str, Any]],
        result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Reflect on reasoning process and improve result.
        
        Optional method for self-reflection.
        
        Args:
            steps: List of reasoning steps
            result: Current result
            
        Returns:
            Improved result dict
        """
        return result
    
    def get_strategy_info(self) -> Dict[str, Any]:
        """Get strategy information.
        
        Returns:
            Dict with strategy metadata
        """
        return {
            "name": self.strategy_name,
            "type": "reasoning_strategy",
            "max_steps": self.max_steps,
            "supports_reflection": self.enable_reflection,
        }
