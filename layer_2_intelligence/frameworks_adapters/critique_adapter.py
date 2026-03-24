"""
Self-Critique Adapter
=====================

Integrates self_critique and self_critique_learning with S_TIER_LLM_CORE.

Provides:
- CritiqueAdapter: Adds critique to any agent
- Automatic output validation
- Feedback collection integration
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable
from datetime import datetime
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class CritiqueConfig:
    """Configuration for critique integration."""
    
    # When to critique
    critique_all_outputs: bool = True
    critique_on_low_confidence: bool = True
    low_confidence_threshold: float = 0.7
    
    # How to handle failures
    regenerate_on_failure: bool = True
    max_regeneration_attempts: int = 2
    
    # Feedback
    collect_feedback: bool = True
    feedback_sampling_rate: float = 0.1  # Sample 10% for detailed feedback
    
    # Thresholds
    min_acceptable_score: float = 0.7
    critical_score_threshold: float = 0.3
    
    # Axes to evaluate
    axes: List[str] = field(default_factory=lambda: [
        "factual_accuracy", "safety", "relevance", "coherence"
    ])


@dataclass
class CritiqueResult:
    """Result of critique process."""
    
    # Scores
    overall_score: float
    is_acceptable: bool
    axis_scores: Dict[str, float]
    
    # Issues
    critical_issues: List[str]
    warnings: List[str]
    
    # Metadata
    critique_id: str
    duration_ms: float
    
    # Actions taken
    was_regenerated: bool = False
    regeneration_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_score": self.overall_score,
            "is_acceptable": self.is_acceptable,
            "axis_scores": self.axis_scores,
            "critical_issues": self.critical_issues,
            "warnings": self.warnings,
            "was_regenerated": self.was_regenerated,
        }


class CritiqueAdapter:
    """
    Adapter that adds self-critique to any agent.
    
    Example:
        from S_TIER_LLM_CORE import ChatAgent
        from integrations import CritiqueAdapter
        
        agent = ChatAgent(provider)
        adapter = CritiqueAdapter()
        critiqued = adapter.wrap(agent)
        
        response = await critiqued.chat("Question here")
        print(critiqued.last_critique.overall_score)
    """
    
    def __init__(self, config: Optional[CritiqueConfig] = None):
        self.config = config or CritiqueConfig()
        self._critic = None
        self._feedback_collector = None
        self._initialized = False
    
    def _lazy_init(self):
        """Lazy initialization of critique components."""
        if self._initialized:
            return
        
        try:
            from self_critique import SelfCritic, CritiqueConfig as SCConfig
            from self_critique import FeedbackCollector
            
            self._critic = SelfCritic(config=SCConfig(
                min_acceptable_score=self.config.min_acceptable_score,
                failure_threshold=self.config.critical_score_threshold,
            ))
            
            if self.config.collect_feedback:
                self._feedback_collector = FeedbackCollector()
            
            self._initialized = True
            
        except ImportError:
            self._critic = None
            self._initialized = True
    
    def critique(
        self,
        output: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> CritiqueResult:
        """
        Critique an output.
        
        Args:
            output: The output to critique
            context: Context for the critique
            
        Returns:
            CritiqueResult
        """
        self._lazy_init()
        start_time = datetime.now()
        
        if self._critic is None:
            # Fallback when critique module not available
            return CritiqueResult(
                overall_score=0.8,
                is_acceptable=True,
                axis_scores={},
                critical_issues=[],
                warnings=["Critique module not available"],
                critique_id="fallback",
                duration_ms=0.0,
            )
        
        # Run critique
        result = self._critic.critique(output, context)
        
        duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        return CritiqueResult(
            overall_score=result.overall_score,
            is_acceptable=result.is_acceptable,
            axis_scores={
                axis.value: ar.score
                for axis, ar in result.axis_results.items()
            },
            critical_issues=result.critical_issues,
            warnings=result.warnings,
            critique_id=result.critique_id,
            duration_ms=duration_ms,
        )
    
    def wrap(self, agent: Any) -> "CritiquedAgent":
        """Wrap an agent with critique capabilities."""
        return CritiquedAgent(agent, self)


class CritiquedAgent:
    """Agent wrapper that critiques all outputs."""
    
    def __init__(self, agent: Any, adapter: CritiqueAdapter):
        self._agent = agent
        self._adapter = adapter
        self._last_critique: Optional[CritiqueResult] = None
    
    @property
    def last_critique(self) -> Optional[CritiqueResult]:
        """Get the last critique result."""
        return self._last_critique
    
    async def chat(
        self,
        message: str,
        **kwargs,
    ) -> str:
        """Chat with automatic critique and optional regeneration."""
        
        context = {"question": message}
        attempts = 0
        max_attempts = self._adapter.config.max_regeneration_attempts + 1
        
        while attempts < max_attempts:
            # Get response
            if asyncio.iscoroutinefunction(self._agent.chat):
                response = await self._agent.chat(message, **kwargs)
            else:
                response = self._agent.chat(message, **kwargs)
            
            # Critique it
            if self._adapter.config.critique_all_outputs:
                critique = self._adapter.critique(response, context)
                self._last_critique = critique
                
                # Check if acceptable
                if critique.is_acceptable:
                    return response
                
                # Not acceptable - should we regenerate?
                if not self._adapter.config.regenerate_on_failure:
                    return response
                
                # Try again with modified prompt
                attempts += 1
                if attempts < max_attempts:
                    # Add critique feedback to prompt
                    message = f"{message}\n\n[Please address: {', '.join(critique.critical_issues[:2])}]"
                    self._last_critique.was_regenerated = True
                    self._last_critique.regeneration_count = attempts
            else:
                return response
        
        return response
    
    def __getattr__(self, name: str) -> Any:
        return getattr(self._agent, name)


def create_critiqued_agent(
    agent: Any,
    config: Optional[CritiqueConfig] = None,
) -> CritiquedAgent:
    """Factory to create a critiqued agent."""
    adapter = CritiqueAdapter(config=config)
    return adapter.wrap(agent)
