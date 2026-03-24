"""
Decision Engine Adapter
=======================

Integrates DecisionOS and ITT++ with S_TIER_LLM_CORE agents.

Provides:
- DecisionAdapter: Deterministic decision making for agents
- Audit trails and explainability
- Rule-based decision routing
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class DecisionType(Enum):
    """Types of decisions."""
    ALLOW = "allow"
    DENY = "deny"
    ESCALATE = "escalate"
    DEFER = "defer"
    CONDITIONAL = "conditional"


@dataclass
class DecisionConfig:
    """Configuration for decision integration."""
    
    # Decision behavior
    require_explicit_allow: bool = False
    default_decision: DecisionType = DecisionType.ALLOW
    
    # Audit
    enable_audit_trail: bool = True
    audit_retention_days: int = 90
    
    # Escalation
    auto_escalate_on_conflict: bool = True
    escalation_threshold: float = 0.3  # Confidence below this escalates
    
    # ITT++ integration
    use_itt_engine: bool = True
    itt_rule_file: Optional[str] = None


@dataclass
class Decision:
    """A decision with full audit trail."""
    
    # The decision
    decision_type: DecisionType
    decision_id: str
    
    # Confidence and reasoning
    confidence: float
    reasoning: str
    
    # Rules that contributed
    rules_triggered: List[str]
    signals_used: Dict[str, Any]
    
    # Audit
    audit_hash: str
    timestamp: datetime
    
    # Escalation
    requires_human_review: bool = False
    escalation_reason: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_type": self.decision_type.value,
            "decision_id": self.decision_id,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "rules_triggered": self.rules_triggered,
            "audit_hash": self.audit_hash,
            "requires_human_review": self.requires_human_review,
        }


class DecisionAdapter:
    """
    Adapter that adds deterministic decision making to agents.
    
    Example:
        from S_TIER_LLM_CORE import TaskAgent
        from integrations import DecisionAdapter
        
        agent = TaskAgent(provider)
        adapter = DecisionAdapter()
        decision_agent = adapter.wrap(agent)
        
        # Agent actions are now governed by decisions
        result = await decision_agent.execute_task("Process payment")
        print(decision_agent.last_decision.decision_type)
    """
    
    def __init__(self, config: Optional[DecisionConfig] = None):
        self.config = config or DecisionConfig()
        self._decision_engine = None
        self._itt_engine = None
        self._audit_log: List[Decision] = []
        self._initialized = False
        self._decision_counter = 0
    
    def _lazy_init(self):
        """Lazy initialization of decision engines."""
        if self._initialized:
            return
        
        # Try DecisionOS
        try:
            from decision_operating_system import DecisionEngine, Config
            
            self._decision_engine = DecisionEngine(Config.standard())
        except ImportError:
            self._decision_engine = None
        
        # Try ITT++
        if self.config.use_itt_engine:
            try:
                from if_this_then_that_plus_plus_engine import ITTPlusPlus
                
                self._itt_engine = ITTPlusPlus()
            except ImportError:
                self._itt_engine = None
        
        self._initialized = True
    
    def decide(
        self,
        action: str,
        context: Dict[str, Any],
        signals: Optional[Dict[str, Any]] = None,
    ) -> Decision:
        """
        Make a decision about an action.
        
        Args:
            action: The action being considered
            context: Context for the decision
            signals: Signals for ITT++ evaluation
            
        Returns:
            Decision object
        """
        self._lazy_init()
        
        self._decision_counter += 1
        timestamp = datetime.now()
        decision_id = f"dec_{timestamp.strftime('%Y%m%d%H%M%S')}_{self._decision_counter:04d}"
        
        # Default decision
        decision_type = self.config.default_decision
        confidence = 0.8
        reasoning = "Default decision applied"
        rules_triggered = []
        requires_human = False
        escalation_reason = None
        
        # Try ITT++ first for rule-based decisions
        if self._itt_engine and signals:
            try:
                itt_result = self._itt_engine.evaluate(signals=signals)
                
                if itt_result.decision:
                    decision_type = DecisionType(itt_result.decision.get("type", "allow"))
                    confidence = itt_result.confidence
                    rules_triggered = [r.id for r in itt_result.triggered_rules]
                    reasoning = f"ITT++ decision: {len(rules_triggered)} rules triggered"
            except Exception as e:
                reasoning = f"ITT++ failed: {str(e)}, using fallback"
        
        # Try DecisionOS for complex decisions
        if self._decision_engine and confidence < 0.6:
            try:
                from decision_operating_system import DecisionInput
                
                input_data = DecisionInput(
                    signals=signals or {},
                    rules={"action": action},
                )
                
                dos_result = self._decision_engine.decide(input_data)
                confidence = dos_result.confidence
                reasoning = f"DecisionOS: {dos_result.decision}"
            except Exception as e:
                pass  # Keep previous decision
        
        # Check if escalation needed
        if confidence < self.config.escalation_threshold:
            if self.config.auto_escalate_on_conflict:
                requires_human = True
                escalation_reason = f"Low confidence: {confidence:.2f}"
                decision_type = DecisionType.ESCALATE
        
        # Generate audit hash
        import hashlib
        audit_data = f"{decision_id}:{action}:{decision_type.value}:{confidence}"
        audit_hash = hashlib.sha256(audit_data.encode()).hexdigest()[:16]
        
        decision = Decision(
            decision_type=decision_type,
            decision_id=decision_id,
            confidence=confidence,
            reasoning=reasoning,
            rules_triggered=rules_triggered,
            signals_used=signals or {},
            audit_hash=audit_hash,
            timestamp=timestamp,
            requires_human_review=requires_human,
            escalation_reason=escalation_reason,
        )
        
        # Store in audit log
        if self.config.enable_audit_trail:
            self._audit_log.append(decision)
        
        return decision
    
    def get_audit_log(self, limit: int = 100) -> List[Decision]:
        """Get recent decisions from audit log."""
        return self._audit_log[-limit:]
    
    def wrap(self, agent: Any) -> "DecisionEnhancedAgent":
        """Wrap an agent with decision capabilities."""
        return DecisionEnhancedAgent(agent, self)


class DecisionEnhancedAgent:
    """Agent wrapper with decision governance."""
    
    def __init__(self, agent: Any, adapter: DecisionAdapter):
        self._agent = agent
        self._adapter = adapter
        self._last_decision: Optional[Decision] = None
    
    @property
    def last_decision(self) -> Optional[Decision]:
        """Get the last decision made."""
        return self._last_decision
    
    async def execute_task(
        self,
        task: str,
        signals: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Any:
        """Execute a task with decision governance."""
        
        # Make decision about this task
        context = {"task": task, **kwargs}
        decision = self._adapter.decide(task, context, signals)
        self._last_decision = decision
        
        # Handle based on decision
        if decision.decision_type == DecisionType.DENY:
            return {
                "status": "denied",
                "reason": decision.reasoning,
                "decision": decision.to_dict(),
            }
        
        if decision.decision_type == DecisionType.ESCALATE:
            return {
                "status": "escalated",
                "reason": decision.escalation_reason,
                "decision": decision.to_dict(),
            }
        
        # Execute the task
        if asyncio.iscoroutinefunction(self._agent.execute_task):
            result = await self._agent.execute_task(task, **kwargs)
        else:
            result = self._agent.execute_task(task, **kwargs)
        
        return result
    
    def __getattr__(self, name: str) -> Any:
        return getattr(self._agent, name)


def create_decision_agent(
    agent: Any,
    config: Optional[DecisionConfig] = None,
) -> DecisionEnhancedAgent:
    """Factory to create a decision-governed agent."""
    adapter = DecisionAdapter(config=config)
    return adapter.wrap(agent)
