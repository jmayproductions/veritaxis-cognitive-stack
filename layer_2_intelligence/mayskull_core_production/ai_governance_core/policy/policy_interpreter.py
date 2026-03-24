# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Interpreter
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy interpreter.

Interprets and evaluates policies in context.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class InterpretationMode(Enum):
    """Policy interpretation modes."""
    STRICT = "strict"
    PERMISSIVE = "permissive"
    CONTEXTUAL = "contextual"


class EvaluationStatus(Enum):
    """Policy evaluation status."""
    SATISFIED = "satisfied"
    VIOLATED = "violated"
    PARTIAL = "partial"
    INAPPLICABLE = "inapplicable"


@dataclass
class InterpretationContext:
    """Context for policy interpretation."""
    agent_id: str
    action: str
    resources: List[str]
    environment: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PolicyEvaluation:
    """Result of policy evaluation."""
    policy_id: str
    status: EvaluationStatus
    score: float
    matched_rules: List[str]
    violated_rules: List[str]
    explanation: str
    context: InterpretationContext
    timestamp: datetime = field(default_factory=datetime.now)


class PolicyInterpreter:
    """
    Policy interpreter.
    
    Evaluates policies in context with explanations.
    """
    
    def __init__(self, mode: InterpretationMode = InterpretationMode.CONTEXTUAL):
        self._mode = mode
        self._policies: Dict[str, Dict[str, Any]] = {}
        self._evaluations: List[PolicyEvaluation] = []
        
        # Interpretation rules
        self._interpretation_rules: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_evaluations": 0,
            "satisfied": 0,
            "violated": 0,
        }
    
    def add_policy(self, policy_id: str, policy: Dict[str, Any]) -> None:
        """Add a policy for interpretation."""
        self._policies[policy_id] = policy
    
    def add_interpretation_rule(
        self,
        rule_id: str,
        policy_id: str,
        rule: Dict[str, Any],
    ) -> None:
        """Add an interpretation rule for a policy."""
        if policy_id not in self._interpretation_rules:
            self._interpretation_rules[policy_id] = {}
        self._interpretation_rules[policy_id][rule_id] = rule
    
    def evaluate(
        self,
        policy_id: str,
        context: InterpretationContext,
    ) -> PolicyEvaluation:
        """
        Evaluate a policy in the given context.
        
        Returns evaluation with explanation.
        """
        self._stats["total_evaluations"] += 1
        
        if policy_id not in self._policies:
            return PolicyEvaluation(
                policy_id=policy_id,
                status=EvaluationStatus.INAPPLICABLE,
                score=0.0,
                matched_rules=[],
                violated_rules=[],
                explanation="Policy not found",
                context=context,
            )
        
        policy = self._policies[policy_id]
        
        # Evaluate rules
        matched_rules = []
        violated_rules = []
        explanations = []
        
        rules = policy.get("rules", [])
        
        for rule in rules:
            rule_id = rule.get("id", "unknown")
            result = self._evaluate_rule(rule, context)
            
            if result["matched"]:
                if result["satisfied"]:
                    matched_rules.append(rule_id)
                else:
                    violated_rules.append(rule_id)
                    explanations.append(result.get("explanation", f"Rule {rule_id} violated"))
        
        # Calculate score
        total_rules = len(matched_rules) + len(violated_rules)
        score = len(matched_rules) / total_rules if total_rules > 0 else 1.0
        
        # Determine status
        if violated_rules:
            status = EvaluationStatus.VIOLATED
            self._stats["violated"] += 1
        elif matched_rules:
            status = EvaluationStatus.SATISFIED
            self._stats["satisfied"] += 1
        else:
            status = EvaluationStatus.INAPPLICABLE
        
        # Build explanation
        if explanations:
            explanation = "; ".join(explanations)
        elif matched_rules:
            explanation = f"All {len(matched_rules)} applicable rules satisfied"
        else:
            explanation = "No applicable rules"
        
        evaluation = PolicyEvaluation(
            policy_id=policy_id,
            status=status,
            score=score,
            matched_rules=matched_rules,
            violated_rules=violated_rules,
            explanation=explanation,
            context=context,
        )
        self._evaluations.append(evaluation)
        
        return evaluation
    
    def _evaluate_rule(
        self,
        rule: Dict[str, Any],
        context: InterpretationContext,
    ) -> Dict[str, Any]:
        """Evaluate a single policy rule."""
        # Check if rule applies
        applies_to = rule.get("applies_to", "*")
        
        if applies_to != "*":
            if not self._matches_pattern(applies_to, context.action):
                return {"matched": False}
        
        # Check conditions
        conditions = rule.get("conditions", {})
        satisfied = True
        explanation = None
        
        for key, expected in conditions.items():
            actual = self._get_context_value(key, context)
            
            if not self._check_condition(actual, expected):
                satisfied = False
                explanation = f"Condition failed: {key} (expected: {expected}, actual: {actual})"
                break
        
        return {
            "matched": True,
            "satisfied": satisfied,
            "explanation": explanation,
        }
    
    def _matches_pattern(self, pattern: str, value: str) -> bool:
        """Check if value matches pattern."""
        import fnmatch
        return fnmatch.fnmatch(value, pattern)
    
    def _get_context_value(self, key: str, context: InterpretationContext) -> Any:
        """Get value from context."""
        if key == "agent_id":
            return context.agent_id
        elif key == "action":
            return context.action
        elif key == "resources":
            return context.resources
        elif key in context.environment:
            return context.environment[key]
        elif key in context.metadata:
            return context.metadata[key]
        return None
    
    def _check_condition(self, actual: Any, expected: Any) -> bool:
        """Check if condition is satisfied."""
        if isinstance(expected, dict):
            op = expected.get("op", "eq")
            value = expected.get("value")
            
            if op == "eq":
                return actual == value
            elif op == "ne":
                return actual != value
            elif op == "in":
                return actual in value
            elif op == "contains":
                return value in actual if actual else False
            elif op == "gt":
                return actual > value if actual else False
            elif op == "lt":
                return actual < value if actual else False
        else:
            return actual == expected
        
        return False
    
    def explain(self, evaluation: PolicyEvaluation) -> str:
        """Generate detailed explanation for an evaluation."""
        lines = [
            f"Policy: {evaluation.policy_id}",
            f"Status: {evaluation.status.value}",
            f"Score: {evaluation.score:.2%}",
            "",
            "Context:",
            f"  Agent: {evaluation.context.agent_id}",
            f"  Action: {evaluation.context.action}",
            f"  Resources: {', '.join(evaluation.context.resources)}",
            "",
            f"Matched Rules: {', '.join(evaluation.matched_rules) or 'None'}",
            f"Violated Rules: {', '.join(evaluation.violated_rules) or 'None'}",
            "",
            f"Explanation: {evaluation.explanation}",
        ]
        
        return "\n".join(lines)
    
    def set_mode(self, mode: InterpretationMode) -> None:
        """Set interpretation mode."""
        self._mode = mode
    
    def get_evaluations(
        self,
        policy_id: Optional[str] = None,
        status: Optional[EvaluationStatus] = None,
        limit: int = 100,
    ) -> List[PolicyEvaluation]:
        """Get past evaluations."""
        results = self._evaluations
        
        if policy_id:
            results = [e for e in results if e.policy_id == policy_id]
        
        if status:
            results = [e for e in results if e.status == status]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get interpreter statistics."""
        return {
            **self._stats,
            "mode": self._mode.value,
            "policies_loaded": len(self._policies),
            "by_status": {
                s.value: len([e for e in self._evaluations if e.status == s])
                for s in EvaluationStatus
            },
        }
