"""
Learning Loop Adapter
=====================

Integrates the Learning Loop with S_TIER_LLM_CORE agents.

Provides:
- LearningLoopAdapter: Connects agents to learning systems
- Automatic feedback collection
- Confidence tracking and calibration
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class LearningConfig:
    """Configuration for learning integration."""
    
    # Learning triggers
    learn_from_feedback: bool = True
    learn_from_corrections: bool = True
    learn_from_errors: bool = True
    
    # Confidence tracking
    track_confidence: bool = True
    calibrate_confidence: bool = True
    
    # Error handling
    classify_errors: bool = True
    propose_rule_updates: bool = True
    
    # Cycle settings
    auto_run_cycles: bool = True
    cycle_interval_seconds: int = 3600  # 1 hour


@dataclass
class LearningState:
    """Current state of the learning system."""
    
    feedbacks_collected: int = 0
    corrections_received: int = 0
    errors_detected: int = 0
    rules_updated: int = 0
    
    confidence_accuracy: float = 0.0
    last_cycle_time: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "feedbacks_collected": self.feedbacks_collected,
            "corrections_received": self.corrections_received,
            "errors_detected": self.errors_detected,
            "rules_updated": self.rules_updated,
            "confidence_accuracy": self.confidence_accuracy,
            "last_cycle_time": self.last_cycle_time.isoformat() if self.last_cycle_time else None,
        }


class LearningLoopAdapter:
    """
    Adapter that connects agents to learning loops.
    
    Example:
        from S_TIER_LLM_CORE import ChatAgent
        from integrations import LearningLoopAdapter
        
        agent = ChatAgent(provider)
        adapter = LearningLoopAdapter()
        learning_agent = adapter.wrap(agent)
        
        # Interactions are automatically tracked
        response = await learning_agent.chat("Question")
        
        # Provide feedback
        learning_agent.provide_feedback(helpful=True, rating=5)
        
        # Run learning cycle
        report = learning_agent.run_learning_cycle()
    """
    
    def __init__(self, config: Optional[LearningConfig] = None):
        self.config = config or LearningConfig()
        self._learning_loop = None
        self._state = LearningState()
        self._initialized = False
        self._last_output_id: Optional[str] = None
    
    def _lazy_init(self):
        """Lazy initialization of learning loop."""
        if self._initialized:
            return
        
        try:
            from learning_loop import LearningLoop
            
            self._learning_loop = LearningLoop()
            self._initialized = True
            
        except ImportError:
            self._learning_loop = None
            self._initialized = True
    
    def record_output(
        self,
        output_id: str,
        output: str,
        context: Dict[str, Any],
        confidence: float = 0.8,
    ):
        """Record an output for learning."""
        self._lazy_init()
        self._last_output_id = output_id
        
        if self._learning_loop is None:
            return
        
        # Record confidence
        if self.config.track_confidence:
            self._learning_loop.evaluate_confidence(
                output_id=output_id,
                score=confidence,
                reasoning=f"Context: {context.get('question', 'N/A')}",
            )
    
    def add_feedback(
        self,
        output_id: str,
        helpful: bool,
        rating: Optional[int] = None,
        correction: Optional[str] = None,
    ):
        """Add feedback for an output."""
        self._lazy_init()
        
        if self._learning_loop is None:
            return
        
        from learning_loop import FeedbackType
        
        # Determine feedback type
        if correction:
            feedback_type = FeedbackType.CORRECTION
        elif helpful:
            feedback_type = FeedbackType.USEFUL
        else:
            feedback_type = FeedbackType.NOT_USEFUL
        
        self._learning_loop.add_feedback(
            output_id=output_id,
            feedback_type=feedback_type,
            rating=rating,
            comment=correction,
        )
        
        self._state.feedbacks_collected += 1
        if correction:
            self._state.corrections_received += 1
    
    def detect_errors(
        self,
        output_id: str,
        output: str,
        expected: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Detect errors in an output."""
        self._lazy_init()
        
        if self._learning_loop is None:
            return []
        
        errors = self._learning_loop.detect_errors(
            output_id=output_id,
            output=output,
            expected=expected,
        )
        
        self._state.errors_detected += len(errors)
        
        return [{"type": e.error_type.value, "severity": e.severity.value} for e in errors]
    
    def run_cycle(self) -> Dict[str, Any]:
        """Run a learning cycle."""
        self._lazy_init()
        
        if self._learning_loop is None:
            return {"status": "unavailable", "reason": "Learning loop not installed"}
        
        cycle = self._learning_loop.run_cycle()
        
        self._state.rules_updated += cycle.rules_updated
        self._state.last_cycle_time = datetime.now()
        
        return {
            "feedbacks_processed": cycle.feedbacks_processed,
            "errors_detected": cycle.errors_detected,
            "rules_updated": cycle.rules_updated,
            "improvements": cycle.improvements,
        }
    
    def get_report(self, days: int = 7) -> Dict[str, Any]:
        """Get a learning report."""
        self._lazy_init()
        
        if self._learning_loop is None:
            return {"status": "unavailable"}
        
        report = self._learning_loop.generate_report(period_days=days)
        
        return {
            "top_improvements": report.top_improvements,
            "remaining_issues": report.remaining_issues,
            "recommendations": report.recommendations,
            "state": self._state.to_dict(),
        }
    
    def wrap(self, agent: Any) -> "LearningAgent":
        """Wrap an agent with learning capabilities."""
        return LearningAgent(agent, self)


class LearningAgent:
    """Agent wrapper with learning integration."""
    
    def __init__(self, agent: Any, adapter: LearningLoopAdapter):
        self._agent = agent
        self._adapter = adapter
        self._output_counter = 0
    
    async def chat(self, message: str, **kwargs) -> str:
        """Chat with automatic learning tracking."""
        
        # Generate output ID
        self._output_counter += 1
        output_id = f"out_{datetime.now().strftime('%Y%m%d%H%M%S')}_{self._output_counter:04d}"
        
        # Get response
        if asyncio.iscoroutinefunction(self._agent.chat):
            response = await self._agent.chat(message, **kwargs)
        else:
            response = self._agent.chat(message, **kwargs)
        
        # Record for learning
        self._adapter.record_output(
            output_id=output_id,
            output=response,
            context={"question": message},
        )
        
        return response
    
    def provide_feedback(
        self,
        helpful: bool,
        rating: Optional[int] = None,
        correction: Optional[str] = None,
    ):
        """Provide feedback on the last output."""
        if self._adapter._last_output_id:
            self._adapter.add_feedback(
                output_id=self._adapter._last_output_id,
                helpful=helpful,
                rating=rating,
                correction=correction,
            )
    
    def run_learning_cycle(self) -> Dict[str, Any]:
        """Run a learning cycle."""
        return self._adapter.run_cycle()
    
    def get_learning_report(self, days: int = 7) -> Dict[str, Any]:
        """Get a learning report."""
        return self._adapter.get_report(days)
    
    def __getattr__(self, name: str) -> Any:
        return getattr(self._agent, name)


def create_learning_agent(
    agent: Any,
    config: Optional[LearningConfig] = None,
) -> LearningAgent:
    """Factory to create a learning-enabled agent."""
    adapter = LearningLoopAdapter(config=config)
    return adapter.wrap(agent)
