"""
MemoryQuery - Runtime Access to Memory
=======================================

Memory actively shapes decisions.
Used by runtime, confidence calibration, adversarial triggers.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, TYPE_CHECKING
from datetime import datetime, timedelta

if TYPE_CHECKING:
    from .decision_memory import DecisionMemory
    from .failure_memory import FailureMemory, FailureRecord
    from .confidence_outcomes import ConfidenceOutcomeStore
    from .override_log import OverrideLog
    from .vulnerability_registry import VulnerabilityRegistry, Vulnerability
    from .pattern_extractor import PatternExtractor, Pattern
    from .memory_policy import MemoryPolicy


@dataclass
class MemoryContext:
    """Context from memory for a decision."""
    # Prior failures
    prior_failures: List["FailureRecord"] = field(default_factory=list)
    failure_count: int = 0
    
    # Confidence bias
    confidence_bias: float = 0.0  # + = overconfident, - = underconfident
    recommended_confidence_adjustment: float = 0.0
    
    # Vulnerabilities
    active_vulnerabilities: List["Vulnerability"] = field(default_factory=list)
    vulnerability_adjustment: float = 0.0
    
    # Patterns
    relevant_patterns: List["Pattern"] = field(default_factory=list)
    
    # Override history
    override_rate: float = 0.0  # Rate of human overrides
    
    # Recommendations
    require_human_review: bool = False
    adversarial_recommended: bool = False
    escalation_recommended: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "failure_count": self.failure_count,
            "confidence_bias": self.confidence_bias,
            "recommended_adjustment": self.recommended_confidence_adjustment,
            "active_vulnerabilities": len(self.active_vulnerabilities),
            "relevant_patterns": len(self.relevant_patterns),
            "require_human_review": self.require_human_review,
            "adversarial_recommended": self.adversarial_recommended,
        }
    
    @property
    def total_confidence_adjustment(self) -> float:
        """Total recommended confidence adjustment."""
        return self.recommended_confidence_adjustment + self.vulnerability_adjustment


class MemoryQuery:
    """
    Runtime interface to system memory.
    
    Used by:
    - Runtime (for routing decisions)
    - Confidence calibration
    - Adversarial trigger thresholds
    - Escalation decisions
    """
    
    def __init__(
        self,
        decision_memory: Optional["DecisionMemory"] = None,
        failure_memory: Optional["FailureMemory"] = None,
        outcome_store: Optional["ConfidenceOutcomeStore"] = None,
        override_log: Optional["OverrideLog"] = None,
        vulnerability_registry: Optional["VulnerabilityRegistry"] = None,
        pattern_extractor: Optional["PatternExtractor"] = None,
        memory_policy: Optional["MemoryPolicy"] = None,
    ):
        self.decision_memory = decision_memory
        self.failure_memory = failure_memory
        self.outcome_store = outcome_store
        self.override_log = override_log
        self.vulnerability_registry = vulnerability_registry
        self.pattern_extractor = pattern_extractor
        self.memory_policy = memory_policy
    
    def query(self, domain: str = "", mode: str = "default") -> MemoryContext:
        """Query memory for decision context.
        
        HARDENING (Phase 2):
        - Validates query parameters (MEM-008)
        """
        # MEM-008: Validate parameter types and values
        if not isinstance(domain, str):
            domain = str(domain) if domain is not None else ""
        if not isinstance(mode, str):
            mode = str(mode) if mode is not None else "default"
        
        # MEM-008: Validate mode is in allowed set
        allowed_modes = {"default", "aggressive", "conservative", "debug"}
        if mode not in allowed_modes:
            # Default to safe mode if unknown
            mode = "default"
        
        ctx = MemoryContext()
        
        # Get prior failures
        if self.failure_memory and domain:
            ctx.prior_failures = self.failure_memory.get_by_component(domain, limit=10)
            ctx.failure_count = len(ctx.prior_failures)
        
        # Get confidence bias
        if self.outcome_store and domain:
            ctx.confidence_bias = self.outcome_store.confidence_bias(domain)
            # Recommend adjustment opposite to bias
            ctx.recommended_confidence_adjustment = -ctx.confidence_bias * 0.5
        
        # Get active vulnerabilities
        if self.vulnerability_registry and domain:
            ctx.active_vulnerabilities = self.vulnerability_registry.get_for_domain(domain)
            ctx.vulnerability_adjustment = sum(
                v.confidence_adjustment for v in ctx.active_vulnerabilities
            )
        
        # Get relevant patterns
        if self.pattern_extractor:
            ctx.relevant_patterns = [
                p for p in self.pattern_extractor.get_actionable_patterns()
                if domain in p.affected_domains or mode in p.affected_modes
            ]
        
        # Get override rate
        if self.override_log and domain:
            ctx.override_rate = self.override_log.override_rate(domain, days=30)
        
        # Determine recommendations
        ctx.require_human_review = self._should_require_review(ctx, domain)
        ctx.adversarial_recommended = self._should_recommend_adversarial(ctx, domain)
        ctx.escalation_recommended = self._should_recommend_escalation(ctx, domain)
        
        # Apply policy caps
        if self.memory_policy:
            ctx.recommended_confidence_adjustment = self.memory_policy.validate_adjustment(
                "confidence", ctx.recommended_confidence_adjustment
            )
        
        return ctx
    
    def prior_failures(self, context: Any = None, limit: int = 10) -> List["FailureRecord"]:
        """Get prior failures for context."""
        if not self.failure_memory:
            return []
        
        domain = ""
        if context:
            domain = getattr(context, 'domain', '')
        
        if domain:
            return self.failure_memory.get_by_component(domain, limit=limit)
        return self.failure_memory.get_unresolved(limit=limit)
    
    def confidence_bias(self, domain: str) -> float:
        """Get confidence bias for domain."""
        if not self.outcome_store:
            return 0.0
        return self.outcome_store.confidence_bias(domain)
    
    def vulnerability_adjustment(self, domain: str) -> float:
        """Get confidence adjustment from vulnerabilities."""
        if not self.vulnerability_registry:
            return 0.0
        return self.vulnerability_registry.confidence_adjustment_for(domain=domain)
    
    def similar_decisions(
        self,
        context: Any = None,
        limit: int = 5
    ) -> List:
        """Find similar past decisions."""
        if not self.decision_memory:
            return []
        
        domain = ""
        if context:
            domain = getattr(context, 'domain', '')
        
        if domain:
            return self.decision_memory.get_by_domain(domain, limit=limit)
        return []
    
    def override_history(self, domain: str, limit: int = 10) -> List:
        """Get override history for domain."""
        if not self.override_log:
            return []
        return self.override_log.get_by_domain(domain, limit=limit)
    
    def get_policy_adjustments(self) -> Dict[str, Any]:
        """Get all policy adjustments from patterns."""
        if not self.pattern_extractor:
            return {}
        return self.pattern_extractor.get_policy_adjustments()
    
    def _should_require_review(self, ctx: MemoryContext, domain: str) -> bool:
        """Determine if human review should be required."""
        # High override rate suggests need for review
        if ctx.override_rate > 0.2:
            return True
        
        # Many active vulnerabilities
        if len(ctx.active_vulnerabilities) >= 3:
            return True
        
        # Critical patterns
        for pattern in ctx.relevant_patterns:
            if pattern.policy_adjustment.get("escalation_overrides", {}).get(domain):
                return True
        
        # Policy override
        if self.memory_policy:
            policy = self.memory_policy.get_domain_policy(domain)
            if policy.require_human_review:
                return True
        
        return False
    
    def _should_recommend_adversarial(self, ctx: MemoryContext, domain: str) -> bool:
        """Determine if adversarial testing is recommended."""
        # Overconfidence history
        if ctx.confidence_bias > 0.15:
            return True
        
        # Active vulnerabilities
        if ctx.active_vulnerabilities:
            return True
        
        # Recent failures
        if ctx.failure_count >= 2:
            return True
        
        return False
    
    def _should_recommend_escalation(self, ctx: MemoryContext, domain: str) -> bool:
        """Determine if escalation is recommended."""
        # Many failures
        if ctx.failure_count >= 5:
            return True
        
        # High vulnerability adjustment
        if ctx.vulnerability_adjustment < -0.2:
            return True
        
        return False


def create_memory_query(
    decision_memory: Optional["DecisionMemory"] = None,
    failure_memory: Optional["FailureMemory"] = None,
    outcome_store: Optional["ConfidenceOutcomeStore"] = None,
    override_log: Optional["OverrideLog"] = None,
    vulnerability_registry: Optional["VulnerabilityRegistry"] = None,
    pattern_extractor: Optional["PatternExtractor"] = None,
    memory_policy: Optional["MemoryPolicy"] = None,
) -> MemoryQuery:
    """Factory function."""
    return MemoryQuery(
        decision_memory=decision_memory,
        failure_memory=failure_memory,
        outcome_store=outcome_store,
        override_log=override_log,
        vulnerability_registry=vulnerability_registry,
        pattern_extractor=pattern_extractor,
        memory_policy=memory_policy,
    )
