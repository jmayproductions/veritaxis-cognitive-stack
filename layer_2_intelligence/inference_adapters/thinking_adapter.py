"""
Thinking Module Adapter
=======================

Integrates the Thinking Module with S_TIER_LLM_CORE agents.

Provides:
- ThinkingAgentAdapter: Wraps any agent with thinking capabilities
- ThinkingEnhancedAgent: Agent with built-in thinking
- Factory functions for quick setup
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable, Union
from datetime import datetime
import asyncio
import sys
import os

# Add parent path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class ThinkingConfig:
    """Configuration for thinking enhancement."""
    
    # Which thinking types to use
    thinking_types: List[str] = field(default_factory=lambda: ["critical", "systems"])
    
    # Execution mode
    parallel: bool = True
    timeout_seconds: float = 30.0
    
    # Mesh configuration
    use_mesh: bool = True
    mesh_fusion_strategy: str = "weighted"  # weighted, voting, consensus
    
    # When to apply thinking
    apply_to_planning: bool = True
    apply_to_reasoning: bool = True
    apply_to_evaluation: bool = True
    
    # Thresholds
    min_confidence_for_action: float = 0.6
    contradiction_tolerance: float = 0.3


@dataclass
class ThinkingResult:
    """Result from thinking enhancement."""
    
    # Core results
    insights: List[str]
    belief_updates: Dict[str, float]
    contradictions: List[Dict[str, Any]]
    
    # Aggregated confidence
    overall_confidence: float
    
    # Thinking type contributions
    contributions: Dict[str, Dict[str, Any]]
    
    # Timing
    processing_time_ms: float
    
    # Recommendations
    recommended_action: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "insights": self.insights,
            "belief_updates": self.belief_updates,
            "contradictions": self.contradictions,
            "overall_confidence": self.overall_confidence,
            "contributions": self.contributions,
            "processing_time_ms": self.processing_time_ms,
            "recommended_action": self.recommended_action,
            "warnings": self.warnings,
        }


class ThinkingAgentAdapter:
    """
    Adapter that adds thinking capabilities to any agent.
    
    Wraps agent methods to inject thinking before/after execution.
    
    Example:
        from S_TIER_LLM_CORE import ChatAgent, OpenAIProvider
        from integrations import ThinkingAgentAdapter
        
        provider = OpenAIProvider(api_key="...")
        agent = ChatAgent(provider=provider)
        
        # Wrap with thinking
        adapter = ThinkingAgentAdapter(config=ThinkingConfig())
        enhanced_agent = adapter.wrap(agent)
        
        # Now agent.chat() will use thinking
        response = await enhanced_agent.chat("Complex question here")
    """
    
    def __init__(self, config: Optional[ThinkingConfig] = None):
        """
        Initialize the adapter.
        
        Args:
            config: Thinking configuration
        """
        self.config = config or ThinkingConfig()
        self._thinking_modules = {}
        self._mesh = None
        self._initialized = False
    
    def _lazy_init(self):
        """Lazy initialization of thinking modules."""
        if self._initialized:
            return
        
        try:
            # Try to import thinking module
            from thinking_module import create_thinking_mesh
            from thinking_module.core.base import ThinkingModule
            
            # Create mesh with configured thinking types
            self._mesh = create_thinking_mesh(*self.config.thinking_types)
            self._initialized = True
            
        except ImportError:
            # Thinking module not available - use fallback
            self._mesh = None
            self._initialized = True
    
    def think(
        self,
        input_text: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> ThinkingResult:
        """
        Apply thinking to input.
        
        Args:
            input_text: Text to think about
            context: Optional context
            
        Returns:
            ThinkingResult with insights and recommendations
        """
        self._lazy_init()
        start_time = datetime.now()
        
        if self._mesh is None:
            # Fallback when thinking module not available
            return ThinkingResult(
                insights=["Thinking module not available - using passthrough"],
                belief_updates={},
                contradictions=[],
                overall_confidence=0.5,
                contributions={},
                processing_time_ms=0.0,
                warnings=["Thinking module not installed"],
            )
        
        # Ingest into mesh
        self._mesh.ingest_all(input_text)
        
        # Run mesh reasoning
        mode = "parallel" if self.config.parallel else "sequential"
        mesh_result = self._mesh.reason_mesh(execution_mode=mode)
        
        # Process result
        insights = list(mesh_result.insights) if hasattr(mesh_result, 'insights') else []
        belief_updates = dict(mesh_result.belief_updates) if hasattr(mesh_result, 'belief_updates') else {}
        
        contradictions = []
        if hasattr(mesh_result, 'contradictions'):
            contradictions = [c.to_dict() for c in mesh_result.contradictions]
        
        # Calculate overall confidence
        confidences = list(belief_updates.values()) if belief_updates else [0.5]
        overall_confidence = sum(confidences) / len(confidences)
        
        # Check for concerning contradictions
        warnings = []
        high_severity = [c for c in contradictions if c.get('severity', 0) > self.config.contradiction_tolerance]
        if high_severity:
            warnings.append(f"{len(high_severity)} high-severity contradictions detected")
            overall_confidence *= 0.8
        
        # Determine recommended action
        recommended_action = None
        if overall_confidence < self.config.min_confidence_for_action:
            recommended_action = "request_clarification"
        elif high_severity:
            recommended_action = "proceed_with_caution"
        else:
            recommended_action = "proceed"
        
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return ThinkingResult(
            insights=insights,
            belief_updates=belief_updates,
            contradictions=contradictions,
            overall_confidence=overall_confidence,
            contributions={},  # Populated by mesh
            processing_time_ms=processing_time,
            recommended_action=recommended_action,
            warnings=warnings,
        )
    
    def wrap(self, agent: Any) -> "ThinkingEnhancedAgent":
        """
        Wrap an agent with thinking capabilities.
        
        Args:
            agent: The agent to wrap
            
        Returns:
            ThinkingEnhancedAgent wrapping the original
        """
        return ThinkingEnhancedAgent(agent, self)


class ThinkingEnhancedAgent:
    """
    Agent wrapper that applies thinking before/after operations.
    
    Proxies all agent methods, injecting thinking where configured.
    """
    
    def __init__(
        self,
        agent: Any,
        adapter: ThinkingAgentAdapter,
    ):
        """
        Initialize enhanced agent.
        
        Args:
            agent: The wrapped agent
            adapter: The thinking adapter
        """
        self._agent = agent
        self._adapter = adapter
        self._last_thinking_result: Optional[ThinkingResult] = None
    
    @property
    def last_thinking_result(self) -> Optional[ThinkingResult]:
        """Get the result from the last thinking operation."""
        return self._last_thinking_result
    
    async def chat(
        self,
        message: str,
        **kwargs,
    ) -> str:
        """
        Chat with thinking enhancement.
        
        Args:
            message: User message
            **kwargs: Additional arguments for underlying agent
            
        Returns:
            Agent response
        """
        # Apply thinking to the input
        thinking_result = self._adapter.think(message)
        self._last_thinking_result = thinking_result
        
        # Enhance the prompt with thinking insights
        enhanced_message = message
        if thinking_result.insights and self._adapter.config.apply_to_reasoning:
            insight_text = "\n".join(f"- {i}" for i in thinking_result.insights[:3])
            enhanced_message = f"{message}\n\n[Thinking insights:\n{insight_text}]"
        
        # Call underlying agent
        if hasattr(self._agent, 'chat'):
            if asyncio.iscoroutinefunction(self._agent.chat):
                response = await self._agent.chat(enhanced_message, **kwargs)
            else:
                response = self._agent.chat(enhanced_message, **kwargs)
        else:
            raise AttributeError("Wrapped agent has no 'chat' method")
        
        return response
    
    async def execute_task(
        self,
        task: str,
        **kwargs,
    ) -> Any:
        """
        Execute a task with thinking enhancement.
        
        Args:
            task: Task description
            **kwargs: Additional arguments
            
        Returns:
            Task result
        """
        # Apply thinking for planning
        if self._adapter.config.apply_to_planning:
            thinking_result = self._adapter.think(task)
            self._last_thinking_result = thinking_result
            
            # Check if we should proceed
            if thinking_result.recommended_action == "request_clarification":
                return {
                    "status": "clarification_needed",
                    "insights": thinking_result.insights,
                    "confidence": thinking_result.overall_confidence,
                }
        
        # Call underlying agent
        if hasattr(self._agent, 'execute_task'):
            if asyncio.iscoroutinefunction(self._agent.execute_task):
                result = await self._agent.execute_task(task, **kwargs)
            else:
                result = self._agent.execute_task(task, **kwargs)
        else:
            raise AttributeError("Wrapped agent has no 'execute_task' method")
        
        return result
    
    def __getattr__(self, name: str) -> Any:
        """Proxy all other attributes to the wrapped agent."""
        return getattr(self._agent, name)


def create_thinking_agent(
    agent: Any,
    thinking_types: Optional[List[str]] = None,
    config: Optional[ThinkingConfig] = None,
) -> ThinkingEnhancedAgent:
    """
    Factory function to create a thinking-enhanced agent.
    
    Args:
        agent: The agent to enhance
        thinking_types: List of thinking types to use
        config: Full configuration (overrides thinking_types)
        
    Returns:
        ThinkingEnhancedAgent
        
    Example:
        agent = ChatAgent(provider)
        thinking_agent = create_thinking_agent(
            agent,
            thinking_types=["quantum", "critical", "systems"]
        )
    """
    if config is None:
        config = ThinkingConfig()
        if thinking_types:
            config.thinking_types = thinking_types
    
    adapter = ThinkingAgentAdapter(config=config)
    return adapter.wrap(agent)
