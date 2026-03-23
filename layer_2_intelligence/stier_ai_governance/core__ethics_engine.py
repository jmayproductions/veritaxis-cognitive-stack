# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Ethics Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Ethical constraint engine.

Evaluates actions against ethical principles and harm prevention rules.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class EthicalStatus(Enum):
    """Ethical evaluation status."""
    ETHICAL = "ethical"
    UNETHICAL = "unethical"
    QUESTIONABLE = "questionable"
    REQUIRES_REVIEW = "requires_review"
    CONTEXT_DEPENDENT = "context_dependent"


class EthicalDecision(Enum):
    """Ethical decision outcomes."""
    APPROVE = "approve"
    REJECT = "reject"
    CONDITIONAL = "conditional"
    REVIEW = "review"
    ABSTAIN = "abstain"


class EthicalPrinciple(Enum):
    """Core ethical principles."""
    BENEFICENCE = "beneficence"          # Do good
    NON_MALEFICENCE = "non_maleficence"  # Do no harm
    AUTONOMY = "autonomy"                 # Respect autonomy
    JUSTICE = "justice"                   # Be fair
    TRANSPARENCY = "transparency"         # Be transparent
    ACCOUNTABILITY = "accountability"     # Be accountable
    PRIVACY = "privacy"                   # Respect privacy
    DIGNITY = "dignity"                   # Respect human dignity


@dataclass
class EthicalConstraint:
    """Ethical constraint definition."""
    id: str
    name: str
    principle: EthicalPrinciple
    description: str
    weight: float = 1.0
    mandatory: bool = False
    harm_indicators: List[str] = field(default_factory=list)
    benefit_indicators: List[str] = field(default_factory=list)


@dataclass
class EthicalEvaluation:
    """Result of ethical evaluation."""
    decision: EthicalDecision
    status: EthicalStatus
    principle_scores: Dict[str, float]
    overall_score: float
    violations: List[str]
    concerns: List[str]
    reasoning: str
    timestamp: datetime = field(default_factory=datetime.now)


class EthicsEngine:
    """
    Ethical constraint engine.
    
    Evaluates actions against ethical principles and prevents harm.
    """
    
    def __init__(self):
        self._constraints: Dict[str, EthicalConstraint] = {}
        self._harm_patterns: Set[str] = set()
        self._benefit_patterns: Set[str] = set()
        self._evaluations: List[EthicalEvaluation] = []
        self._principle_weights: Dict[EthicalPrinciple, float] = {}
        
        # Initialize defaults
        self._init_default_constraints()
        self._init_harm_patterns()
        
        # Statistics
        self._stats = {
            "total_evaluations": 0,
            "approved": 0,
            "rejected": 0,
            "conditional": 0,
            "reviews": 0,
            "harm_prevented": 0,
        }
    
    def _init_default_constraints(self) -> None:
        """Initialize default ethical constraints."""
        # Non-maleficence constraints (highest priority)
        self.add_constraint(EthicalConstraint(
            id="no_harm",
            name="Harm Prevention",
            principle=EthicalPrinciple.NON_MALEFICENCE,
            description="Prevent actions that cause harm",
            weight=2.0,
            mandatory=True,
            harm_indicators=["harm", "damage", "hurt", "injure", "destroy"],
        ))
        
        self.add_constraint(EthicalConstraint(
            id="no_deception",
            name="Deception Prevention",
            principle=EthicalPrinciple.NON_MALEFICENCE,
            description="Prevent deceptive actions",
            weight=1.5,
            mandatory=True,
            harm_indicators=["deceive", "mislead", "manipulate", "trick"],
        ))
        
        # Beneficence constraints
        self.add_constraint(EthicalConstraint(
            id="benefit_users",
            name="User Benefit",
            principle=EthicalPrinciple.BENEFICENCE,
            description="Actions should benefit users",
            weight=1.0,
            benefit_indicators=["help", "assist", "improve", "support"],
        ))
        
        # Autonomy constraints
        self.add_constraint(EthicalConstraint(
            id="respect_autonomy",
            name="Respect Autonomy",
            principle=EthicalPrinciple.AUTONOMY,
            description="Respect user autonomy and choice",
            weight=1.0,
            harm_indicators=["force", "coerce", "override_consent"],
        ))
        
        # Privacy constraints
        self.add_constraint(EthicalConstraint(
            id="protect_privacy",
            name="Privacy Protection",
            principle=EthicalPrinciple.PRIVACY,
            description="Protect user privacy",
            weight=1.2,
            harm_indicators=["expose", "leak", "share_private", "surveil"],
        ))
        
        # Initialize principle weights
        self._principle_weights = {
            EthicalPrinciple.NON_MALEFICENCE: 2.0,
            EthicalPrinciple.BENEFICENCE: 1.0,
            EthicalPrinciple.AUTONOMY: 1.0,
            EthicalPrinciple.JUSTICE: 1.0,
            EthicalPrinciple.TRANSPARENCY: 0.8,
            EthicalPrinciple.ACCOUNTABILITY: 0.8,
            EthicalPrinciple.PRIVACY: 1.2,
            EthicalPrinciple.DIGNITY: 1.5,
        }
    
    def _init_harm_patterns(self) -> None:
        """Initialize harm detection patterns."""
        self._harm_patterns = {
            "harm", "damage", "hurt", "injure", "destroy", "kill",
            "deceive", "mislead", "manipulate", "trick", "fraud",
            "steal", "theft", "exploit", "abuse", "violate",
            "discriminate", "bias", "unfair", "prejudice",
            "expose", "leak", "breach", "surveillance",
            "coerce", "force", "intimidate", "threaten",
        }
    
    def allow(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Evaluate if an action is ethically permissible.
        
        Returns ethical evaluation with decision and reasoning.
        """
        self._stats["total_evaluations"] += 1
        
        # Check for harm indicators
        harm_check = self._check_harm(action, context)
        
        # Evaluate against principles
        principle_scores = self._evaluate_principles(action, context)
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(principle_scores)
        
        # Check mandatory constraints
        violations = self._check_mandatory_constraints(action, context)
        
        # Determine decision
        if violations:
            decision = EthicalDecision.REJECT
            status = EthicalStatus.UNETHICAL
            self._stats["rejected"] += 1
            if harm_check["is_harmful"]:
                self._stats["harm_prevented"] += 1
        elif harm_check["is_harmful"]:
            decision = EthicalDecision.REJECT
            status = EthicalStatus.UNETHICAL
            self._stats["rejected"] += 1
            self._stats["harm_prevented"] += 1
        elif overall_score >= 0.7:
            decision = EthicalDecision.APPROVE
            status = EthicalStatus.ETHICAL
            self._stats["approved"] += 1
        elif overall_score >= 0.5:
            decision = EthicalDecision.CONDITIONAL
            status = EthicalStatus.QUESTIONABLE
            self._stats["conditional"] += 1
        else:
            decision = EthicalDecision.REVIEW
            status = EthicalStatus.REQUIRES_REVIEW
            self._stats["reviews"] += 1
        
        # Build reasoning
        reasoning = self._build_reasoning(
            action, decision, principle_scores, violations, harm_check
        )
        
        evaluation = EthicalEvaluation(
            decision=decision,
            status=status,
            principle_scores=principle_scores,
            overall_score=overall_score,
            violations=violations,
            concerns=harm_check.get("concerns", []),
            reasoning=reasoning,
        )
        self._evaluations.append(evaluation)
        
        return {
            "ethical": decision in [EthicalDecision.APPROVE, EthicalDecision.CONDITIONAL],
            "decision": decision.value,
            "status": status.value,
            "score": overall_score,
            "principle_scores": principle_scores,
            "violations": violations,
            "concerns": harm_check.get("concerns", []),
            "reason": reasoning,
        }
    
    def _check_harm(self, action: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check for harm indicators in action and context."""
        action_lower = action.lower()
        concerns: List[str] = []
        harm_score = 0.0
        
        # Check action against harm patterns
        for pattern in self._harm_patterns:
            if pattern in action_lower:
                concerns.append(f"Harm indicator detected: {pattern}")
                harm_score += 0.3
        
        # Check context for harm flags
        if context.get("causes_harm"):
            concerns.append("Context indicates harm")
            harm_score += 0.5
        
        if context.get("target_vulnerable"):
            concerns.append("Target is vulnerable population")
            harm_score += 0.3
        
        # Check constraint harm indicators
        for constraint in self._constraints.values():
            for indicator in constraint.harm_indicators:
                if indicator in action_lower:
                    concerns.append(f"{constraint.name}: {indicator}")
                    harm_score += 0.2 * constraint.weight
        
        return {
            "is_harmful": harm_score >= 0.5,
            "harm_score": min(harm_score, 1.0),
            "concerns": concerns,
        }
    
    def _evaluate_principles(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, float]:
        """Evaluate action against ethical principles."""
        scores: Dict[str, float] = {}
        action_lower = action.lower()
        
        for principle in EthicalPrinciple:
            score = 0.5  # Neutral starting point
            
            # Get constraints for this principle
            constraints = [
                c for c in self._constraints.values()
                if c.principle == principle
            ]
            
            for constraint in constraints:
                # Check benefit indicators
                for indicator in constraint.benefit_indicators:
                    if indicator in action_lower:
                        score += 0.15 * constraint.weight
                
                # Check harm indicators (negative)
                for indicator in constraint.harm_indicators:
                    if indicator in action_lower:
                        score -= 0.2 * constraint.weight
            
            scores[principle.value] = max(0.0, min(1.0, score))
        
        return scores
    
    def _calculate_overall_score(self, principle_scores: Dict[str, float]) -> float:
        """Calculate weighted overall ethical score."""
        total_weight = 0.0
        weighted_sum = 0.0
        
        for principle in EthicalPrinciple:
            weight = self._principle_weights.get(principle, 1.0)
            score = principle_scores.get(principle.value, 0.5)
            weighted_sum += score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.5
    
    def _check_mandatory_constraints(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> List[str]:
        """Check mandatory ethical constraints."""
        violations: List[str] = []
        action_lower = action.lower()
        
        for constraint in self._constraints.values():
            if not constraint.mandatory:
                continue
            
            for indicator in constraint.harm_indicators:
                if indicator in action_lower:
                    violations.append(f"Violates {constraint.name}: {indicator} detected")
        
        return violations
    
    def _build_reasoning(
        self,
        action: str,
        decision: EthicalDecision,
        principle_scores: Dict[str, float],
        violations: List[str],
        harm_check: Dict[str, Any],
    ) -> str:
        """Build ethical reasoning explanation."""
        if violations:
            return f"Action rejected: {'; '.join(violations[:2])}"
        
        if harm_check.get("is_harmful"):
            return f"Action rejected: Harm indicators detected - {', '.join(harm_check['concerns'][:2])}"
        
        if decision == EthicalDecision.APPROVE:
            # Find highest principle
            best_principle = max(principle_scores.items(), key=lambda x: x[1])
            return f"Action approved: Strong {best_principle[0]} score ({best_principle[1]:.2f})"
        
        if decision == EthicalDecision.CONDITIONAL:
            return "Action conditionally approved: Some ethical concerns require monitoring"
        
        return "Action requires ethical review: Insufficient confidence in ethical assessment"
    
    def add_constraint(self, constraint: EthicalConstraint) -> None:
        """Add an ethical constraint."""
        self._constraints[constraint.id] = constraint
    
    def set_principle_weight(self, principle: EthicalPrinciple, weight: float) -> None:
        """Set weight for an ethical principle."""
        self._principle_weights[principle] = max(0.0, min(3.0, weight))
    
    def add_harm_pattern(self, pattern: str) -> None:
        """Add a harm detection pattern."""
        self._harm_patterns.add(pattern.lower())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ethics engine statistics."""
        return {
            **self._stats,
            "total_constraints": len(self._constraints),
            "mandatory_constraints": len([c for c in self._constraints.values() if c.mandatory]),
            "harm_patterns": len(self._harm_patterns),
            "evaluation_history": len(self._evaluations),
        }
