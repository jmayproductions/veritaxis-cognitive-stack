# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Consensus Rules
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ConsensusThreshold(str, Enum):
    """Consensus thresholds."""
    SIMPLE_MAJORITY = "simple_majority"  # 50%+1
    TWO_THIRDS = "two_thirds"  # 66.7%
    THREE_QUARTERS = "three_quarters"  # 75%
    SUPERMAJORITY = "supermajority"  # 67%
    NEAR_UNANIMOUS = "near_unanimous"  # 90%
    UNANIMOUS = "unanimous"  # 100%


class RuleScope(str, Enum):
    """Scope of consensus rules."""
    GLOBAL = "global"
    DOMAIN = "domain"
    TOPIC = "topic"
    SESSION = "session"


@dataclass
class ConsensusRule:
    """A consensus rule."""
    rule_id: str
    name: str
    threshold: ConsensusThreshold
    scope: RuleScope
    requires_quorum: bool = True
    min_participants: int = 2
    timeout_seconds: Optional[int] = None
    veto_allowed: bool = False
    abstain_counted: bool = False
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RuleEvaluation:
    """Result of rule evaluation."""
    rule_id: str
    context_id: str
    threshold_met: bool
    quorum_met: bool
    participation_met: bool
    overall_pass: bool
    details: Dict[str, Any]
    evaluated_at: datetime = field(default_factory=datetime.now)


class ConsensusRules:
    """
    Consensus rules engine.
    
    Provides:
    - Rule definition
    - Threshold evaluation
    - Rule matching
    """
    
    def __init__(self):
        self._rules: Dict[str, ConsensusRule] = {}
        self._by_scope: Dict[RuleScope, List[str]] = {}
        self._threshold_values: Dict[ConsensusThreshold, float] = {
            ConsensusThreshold.SIMPLE_MAJORITY: 0.501,
            ConsensusThreshold.TWO_THIRDS: 0.667,
            ConsensusThreshold.THREE_QUARTERS: 0.75,
            ConsensusThreshold.SUPERMAJORITY: 0.67,
            ConsensusThreshold.NEAR_UNANIMOUS: 0.90,
            ConsensusThreshold.UNANIMOUS: 1.0,
        }
        self._evaluations: List[RuleEvaluation] = []
    
    def add_rule(self, rule: ConsensusRule) -> None:
        """Add a consensus rule."""
        self._rules[rule.rule_id] = rule
        
        if rule.scope not in self._by_scope:
            self._by_scope[rule.scope] = []
        self._by_scope[rule.scope].append(rule.rule_id)
    
    def create_rule(
        self,
        name: str,
        threshold: ConsensusThreshold,
        scope: RuleScope = RuleScope.GLOBAL,
        requires_quorum: bool = True,
        min_participants: int = 2,
        veto_allowed: bool = False,
    ) -> ConsensusRule:
        """Create and add a rule."""
        rule = ConsensusRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            threshold=threshold,
            scope=scope,
            requires_quorum=requires_quorum,
            min_participants=min_participants,
            veto_allowed=veto_allowed,
        )
        self.add_rule(rule)
        return rule
    
    def get_threshold_value(self, threshold: ConsensusThreshold) -> float:
        """Get numeric value for threshold."""
        return self._threshold_values.get(threshold, 0.5)
    
    def find_applicable_rules(
        self,
        scope: Optional[RuleScope] = None,
    ) -> List[ConsensusRule]:
        """Find applicable rules."""
        if scope:
            rule_ids = self._by_scope.get(scope, [])
            return [
                self._rules[rid] for rid in rule_ids
                if rid in self._rules and self._rules[rid].enabled
            ]
        
        return [r for r in self._rules.values() if r.enabled]
    
    def evaluate(
        self,
        rule_id: str,
        context_id: str,
        yes_count: int,
        no_count: int,
        abstain_count: int,
        total_eligible: int,
        quorum_met: bool,
    ) -> RuleEvaluation:
        """Evaluate consensus against a rule."""
        if rule_id not in self._rules:
            return RuleEvaluation(
                rule_id=rule_id,
                context_id=context_id,
                threshold_met=False,
                quorum_met=False,
                participation_met=False,
                overall_pass=False,
                details={"error": "Rule not found"},
            )
        
        rule = self._rules[rule_id]
        threshold_value = self.get_threshold_value(rule.threshold)
        
        # Calculate participation
        participation = yes_count + no_count
        if rule.abstain_counted:
            participation += abstain_count
        
        participation_met = participation >= rule.min_participants
        
        # Calculate threshold
        if participation == 0:
            threshold_met = False
        else:
            approval_rate = yes_count / participation
            threshold_met = approval_rate >= threshold_value
        
        # Check quorum
        quorum_check = not rule.requires_quorum or quorum_met
        
        # Overall
        overall_pass = threshold_met and participation_met and quorum_check
        
        evaluation = RuleEvaluation(
            rule_id=rule_id,
            context_id=context_id,
            threshold_met=threshold_met,
            quorum_met=quorum_check,
            participation_met=participation_met,
            overall_pass=overall_pass,
            details={
                "yes": yes_count,
                "no": no_count,
                "abstain": abstain_count,
                "total_eligible": total_eligible,
                "threshold_required": threshold_value,
                "approval_rate": yes_count / participation if participation > 0 else 0,
            },
        )
        
        self._evaluations.append(evaluation)
        return evaluation
    
    def check_veto(
        self,
        rule_id: str,
        has_veto: bool,
    ) -> bool:
        """Check if veto blocks consensus."""
        if rule_id not in self._rules:
            return False
        
        rule = self._rules[rule_id]
        return rule.veto_allowed and has_veto
    
    def get_rule(self, rule_id: str) -> Optional[ConsensusRule]:
        """Get a rule by ID."""
        return self._rules.get(rule_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get consensus rules statistics."""
        by_threshold = {}
        by_scope = {}
        
        for rule in self._rules.values():
            by_threshold[rule.threshold.value] = by_threshold.get(rule.threshold.value, 0) + 1
            by_scope[rule.scope.value] = by_scope.get(rule.scope.value, 0) + 1
        
        passed = sum(1 for e in self._evaluations if e.overall_pass)
        
        return {
            "total_rules": len(self._rules),
            "enabled": sum(1 for r in self._rules.values() if r.enabled),
            "evaluations": len(self._evaluations),
            "passed": passed,
            "by_threshold": by_threshold,
            "by_scope": by_scope,
        }
