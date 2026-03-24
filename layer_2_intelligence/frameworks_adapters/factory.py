"""
Integration Factory
===================

Factory functions for creating fully-integrated agents.

Provides:
- create_hardened_agent: Production-ready agent with all safety features
- create_full_stack_agent: Agent with complete addon integration
- IntegrationConfig: Unified configuration
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union
from enum import Enum
import asyncio


class StackLevel(Enum):
    """Integration stack levels."""
    MINIMAL = "minimal"  # Just the agent
    STANDARD = "standard"  # + critique + degradation
    ENHANCED = "enhanced"  # + thinking + learning
    FULL = "full"  # All addons
    PRODUCTION = "production"  # Full + hardening


@dataclass
class IntegrationConfig:
    """Unified configuration for all integrations."""
    
    # Stack level (overrides individual flags if set)
    stack_level: StackLevel = StackLevel.STANDARD
    
    # Individual feature flags
    enable_thinking: bool = False
    enable_critique: bool = True
    enable_degradation: bool = True
    enable_learning: bool = False
    enable_decisions: bool = False
    
    # Thinking config
    thinking_types: List[str] = field(default_factory=lambda: ["critical", "systems"])
    
    # Critique config
    critique_all_outputs: bool = True
    regenerate_on_failure: bool = True
    
    # Degradation config
    max_failures_before_degradation: int = 5
    enable_caching: bool = True
    
    # Learning config
    auto_run_learning_cycles: bool = True
    
    # Decision config
    require_explicit_allow: bool = False
    enable_audit_trail: bool = True
    
    def __post_init__(self):
        """Apply stack level defaults."""
        if self.stack_level == StackLevel.MINIMAL:
            self.enable_thinking = False
            self.enable_critique = False
            self.enable_degradation = False
            self.enable_learning = False
            self.enable_decisions = False
        elif self.stack_level == StackLevel.STANDARD:
            self.enable_thinking = False
            self.enable_critique = True
            self.enable_degradation = True
            self.enable_learning = False
            self.enable_decisions = False
        elif self.stack_level == StackLevel.ENHANCED:
            self.enable_thinking = True
            self.enable_critique = True
            self.enable_degradation = True
            self.enable_learning = True
            self.enable_decisions = False
        elif self.stack_level in (StackLevel.FULL, StackLevel.PRODUCTION):
            self.enable_thinking = True
            self.enable_critique = True
            self.enable_degradation = True
            self.enable_learning = True
            self.enable_decisions = True


class IntegratedAgent:
    """
    Agent with multiple integrations applied.
    
    Layers are applied in order:
    1. Base agent
    2. Decision governance (if enabled)
    3. Degradation handling (if enabled)
    4. Critique (if enabled)
    5. Thinking (if enabled)
    6. Learning (if enabled)
    """
    
    def __init__(
        self,
        base_agent: Any,
        config: IntegrationConfig,
        adapters: Dict[str, Any],
    ):
        self._base_agent = base_agent
        self._config = config
        self._adapters = adapters
        self._wrapped_agent = base_agent
        
        # Apply integrations in order
        self._apply_integrations()
    
    def _apply_integrations(self):
        """Apply all configured integrations."""
        agent = self._base_agent
        
        # Decision layer (innermost - checks before any action)
        if self._config.enable_decisions and "decision" in self._adapters:
            agent = self._adapters["decision"].wrap(agent)
        
        # Degradation layer
        if self._config.enable_degradation and "degradation" in self._adapters:
            agent = self._adapters["degradation"].wrap(agent)
        
        # Critique layer
        if self._config.enable_critique and "critique" in self._adapters:
            agent = self._adapters["critique"].wrap(agent)
        
        # Thinking layer
        if self._config.enable_thinking and "thinking" in self._adapters:
            agent = self._adapters["thinking"].wrap(agent)
        
        # Learning layer (outermost - observes all interactions)
        if self._config.enable_learning and "learning" in self._adapters:
            agent = self._adapters["learning"].wrap(agent)
        
        self._wrapped_agent = agent
    
    async def chat(self, message: str, **kwargs) -> str:
        """Chat through all integration layers."""
        if asyncio.iscoroutinefunction(self._wrapped_agent.chat):
            return await self._wrapped_agent.chat(message, **kwargs)
        return self._wrapped_agent.chat(message, **kwargs)
    
    async def execute_task(self, task: str, **kwargs) -> Any:
        """Execute task through all integration layers."""
        if hasattr(self._wrapped_agent, 'execute_task'):
            if asyncio.iscoroutinefunction(self._wrapped_agent.execute_task):
                return await self._wrapped_agent.execute_task(task, **kwargs)
            return self._wrapped_agent.execute_task(task, **kwargs)
        raise AttributeError("Agent does not support execute_task")
    
    def get_adapter(self, name: str) -> Optional[Any]:
        """Get a specific adapter for direct access."""
        return self._adapters.get(name)
    
    def __getattr__(self, name: str) -> Any:
        """Proxy to wrapped agent."""
        return getattr(self._wrapped_agent, name)


def create_hardened_agent(
    agent: Any,
    enable_degradation: bool = True,
    enable_critique: bool = True,
    enable_decisions: bool = False,
) -> IntegratedAgent:
    """
    Create a production-hardened agent.
    
    Includes:
    - Graceful degradation
    - Output critique
    - Optional decision governance
    
    Args:
        agent: The base agent to harden
        enable_degradation: Enable graceful degradation
        enable_critique: Enable self-critique
        enable_decisions: Enable decision governance
        
    Returns:
        IntegratedAgent with hardening applied
        
    Example:
        from S_TIER_LLM_CORE import ChatAgent, OpenAIProvider
        from integrations import create_hardened_agent
        
        provider = OpenAIProvider(api_key="...")
        agent = ChatAgent(provider)
        
        hardened = create_hardened_agent(agent)
        response = await hardened.chat("Hello!")
    """
    from .critique_adapter import CritiqueAdapter, CritiqueConfig
    from .degradation_adapter import DegradationAdapter, DegradationConfig
    from .decision_adapter import DecisionAdapter, DecisionConfig
    
    config = IntegrationConfig(
        stack_level=StackLevel.STANDARD,
        enable_degradation=enable_degradation,
        enable_critique=enable_critique,
        enable_decisions=enable_decisions,
    )
    
    adapters = {}
    
    if enable_critique:
        adapters["critique"] = CritiqueAdapter(CritiqueConfig())
    
    if enable_degradation:
        adapters["degradation"] = DegradationAdapter(DegradationConfig())
    
    if enable_decisions:
        adapters["decision"] = DecisionAdapter(DecisionConfig())
    
    return IntegratedAgent(agent, config, adapters)


def create_full_stack_agent(
    agent: Any,
    config: Optional[IntegrationConfig] = None,
    thinking_types: Optional[List[str]] = None,
) -> IntegratedAgent:
    """
    Create a fully-integrated agent with all addons.
    
    Includes:
    - Thinking enhancement
    - Self-critique
    - Graceful degradation
    - Learning loop
    - Decision governance
    
    Args:
        agent: The base agent
        config: Full integration config (optional)
        thinking_types: Thinking types to use
        
    Returns:
        IntegratedAgent with full stack
        
    Example:
        from S_TIER_LLM_CORE import TaskAgent, OpenAIProvider
        from integrations import create_full_stack_agent
        
        provider = OpenAIProvider(api_key="...")
        agent = TaskAgent(provider)
        
        full_agent = create_full_stack_agent(
            agent,
            thinking_types=["quantum", "critical", "systems"]
        )
        
        result = await full_agent.execute_task("Complex task")
        
        # Access individual adapters
        learning = full_agent.get_adapter("learning")
        report = learning.get_report()
    """
    from .thinking_adapter import ThinkingAgentAdapter, ThinkingConfig
    from .critique_adapter import CritiqueAdapter, CritiqueConfig
    from .degradation_adapter import DegradationAdapter, DegradationConfig
    from .learning_adapter import LearningLoopAdapter, LearningConfig
    from .decision_adapter import DecisionAdapter, DecisionConfig
    
    if config is None:
        config = IntegrationConfig(stack_level=StackLevel.FULL)
    
    if thinking_types:
        config.thinking_types = thinking_types
    
    adapters = {}
    
    # Create all adapters
    if config.enable_thinking:
        adapters["thinking"] = ThinkingAgentAdapter(ThinkingConfig(
            thinking_types=config.thinking_types,
        ))
    
    if config.enable_critique:
        adapters["critique"] = CritiqueAdapter(CritiqueConfig(
            critique_all_outputs=config.critique_all_outputs,
            regenerate_on_failure=config.regenerate_on_failure,
        ))
    
    if config.enable_degradation:
        adapters["degradation"] = DegradationAdapter(DegradationConfig(
            max_failures_before_degradation=config.max_failures_before_degradation,
        ))
    
    if config.enable_learning:
        adapters["learning"] = LearningLoopAdapter(LearningConfig(
            auto_run_cycles=config.auto_run_learning_cycles,
        ))
    
    if config.enable_decisions:
        adapters["decision"] = DecisionAdapter(DecisionConfig(
            require_explicit_allow=config.require_explicit_allow,
            enable_audit_trail=config.enable_audit_trail,
        ))
    
    return IntegratedAgent(agent, config, adapters)
