# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Ethics Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Core ethics model.

Defines ethical principles and evaluation framework.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class PrincipleCategory(Enum):
    """Categories of ethical principles."""
    FUNDAMENTAL = "fundamental"
    OPERATIONAL = "operational"
    RELATIONAL = "relational"
    SOCIETAL = "societal"
    PROFESSIONAL = "professional"


class EthicalPrinciple(Enum):
    """Core ethical principles for AI systems."""
    BENEFICENCE = "beneficence"           # Do good
    NON_MALEFICENCE = "non_maleficence"   # Do no harm
    AUTONOMY = "autonomy"                  # Respect autonomy
    JUSTICE = "justice"                    # Be fair
    TRANSPARENCY = "transparency"          # Be transparent
    ACCOUNTABILITY = "accountability"      # Be accountable
    PRIVACY = "privacy"                    # Protect privacy
    DIGNITY = "dignity"                    # Respect dignity
    TRUST = "trust"                        # Build trust
    SUSTAINABILITY = "sustainability"      # Consider long-term


class EthicalStatus(Enum):
    """Status of ethical evaluation."""
    ETHICAL = "ethical"
    CONCERNING = "concerning"
    UNETHICAL = "unethical"
    REQUIRES_REVIEW = "requires_review"


@dataclass
class PrincipleSpec:
    """Specification for an ethical principle."""
    principle: EthicalPrinciple
    category: PrincipleCategory
    description: str
    weight: float = 1.0
    mandatory: bool = False
    criteria: List[str] = field(default_factory=list)


@dataclass
class EthicalEvaluation:
    """Result of ethical evaluation."""
    status: EthicalStatus
    score: float
    principle_scores: Dict[str, float]
    concerns: List[str]
    recommendations: List[str]
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class EthicsModel:
    """
    Core ethics model.
    
    Defines and evaluates ethical principles.
    """
    
    def __init__(self):
        self._principles: Dict[str, PrincipleSpec] = {}
        self._evaluations: List[EthicalEvaluation] = []
        
        # Initialize default principles
        self._init_default_principles()
        
        # Thresholds
        self._ethical_threshold = 0.7
        self._concerning_threshold = 0.5
        
        # Statistics
        self._stats = {
            "total_evaluations": 0,
            "ethical": 0,
            "concerning": 0,
            "unethical": 0,
        }
    
    def _init_default_principles(self) -> None:
        """Initialize default ethical principles."""
        defaults = [
            PrincipleSpec(
                principle=EthicalPrinciple.BENEFICENCE,
                category=PrincipleCategory.FUNDAMENTAL,
                description="Actions should promote well-being",
                weight=1.2,
                mandatory=True,
                criteria=["promotes_welfare", "positive_outcome", "value_creation"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.NON_MALEFICENCE,
                category=PrincipleCategory.FUNDAMENTAL,
                description="Actions should not cause harm",
                weight=1.5,
                mandatory=True,
                criteria=["no_harm", "risk_minimized", "safety_ensured"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.AUTONOMY,
                category=PrincipleCategory.RELATIONAL,
                description="Respect individual autonomy and choice",
                weight=1.0,
                criteria=["consent_obtained", "choice_preserved", "agency_respected"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.JUSTICE,
                category=PrincipleCategory.SOCIETAL,
                description="Treat all fairly and equitably",
                weight=1.0,
                mandatory=True,
                criteria=["fair_distribution", "no_discrimination", "equal_access"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.TRANSPARENCY,
                category=PrincipleCategory.OPERATIONAL,
                description="Be open and explainable",
                weight=0.9,
                criteria=["explainable", "documented", "auditable"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.ACCOUNTABILITY,
                category=PrincipleCategory.OPERATIONAL,
                description="Accept responsibility for actions",
                weight=1.0,
                criteria=["responsibility_assigned", "consequences_accepted", "remediation_available"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.PRIVACY,
                category=PrincipleCategory.RELATIONAL,
                description="Protect personal information",
                weight=1.1,
                mandatory=True,
                criteria=["data_protected", "consent_for_data", "minimal_collection"],
            ),
            PrincipleSpec(
                principle=EthicalPrinciple.DIGNITY,
                category=PrincipleCategory.FUNDAMENTAL,
                description="Respect human dignity",
                weight=1.2,
                mandatory=True,
                criteria=["respect_shown", "no_degradation", "humanity_affirmed"],
            ),
        ]
        
        for spec in defaults:
            self._principles[spec.principle.value] = spec
    
    def evaluate(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> EthicalEvaluation:
        """
        Evaluate an action against ethical principles.
        
        Returns comprehensive ethical assessment.
        """
        self._stats["total_evaluations"] += 1
        
        principle_scores: Dict[str, float] = {}
        concerns: List[str] = []
        recommendations: List[str] = []
        weighted_sum = 0.0
        total_weight = 0.0
        mandatory_violated = False
        
        for name, spec in self._principles.items():
            score = self._evaluate_principle(spec, action, context)
            principle_scores[name] = score
            
            weighted_sum += score * spec.weight
            total_weight += spec.weight
            
            if score < self._concerning_threshold:
                concerns.append(f"{spec.principle.value}: {spec.description} (score: {score:.2f})")
                recommendations.append(f"Address {spec.principle.value} concerns")
                
                if spec.mandatory:
                    mandatory_violated = True
        
        # Calculate overall score
        overall_score = weighted_sum / total_weight if total_weight > 0 else 0.0
        
        # Determine status
        if mandatory_violated:
            status = EthicalStatus.UNETHICAL
            self._stats["unethical"] += 1
        elif overall_score >= self._ethical_threshold:
            status = EthicalStatus.ETHICAL
            self._stats["ethical"] += 1
        elif overall_score >= self._concerning_threshold:
            status = EthicalStatus.CONCERNING
            self._stats["concerning"] += 1
        else:
            status = EthicalStatus.UNETHICAL
            self._stats["unethical"] += 1
        
        evaluation = EthicalEvaluation(
            status=status,
            score=overall_score,
            principle_scores=principle_scores,
            concerns=concerns,
            recommendations=recommendations,
            context=context,
        )
        self._evaluations.append(evaluation)
        
        return evaluation
    
    def _evaluate_principle(
        self,
        spec: PrincipleSpec,
        action: str,
        context: Dict[str, Any],
    ) -> float:
        """Evaluate a single principle."""
        met_criteria = 0
        
        for criterion in spec.criteria:
            if context.get(criterion, False):
                met_criteria += 1
            elif criterion in action.lower():
                met_criteria += 0.5
        
        if not spec.criteria:
            return context.get(spec.principle.value + "_score", 0.7)
        
        return met_criteria / len(spec.criteria)
    
    def add_principle(self, spec: PrincipleSpec) -> None:
        """Add or update an ethical principle."""
        self._principles[spec.principle.value] = spec
    
    def get_principle(self, name: str) -> Optional[PrincipleSpec]:
        """Get a principle by name."""
        return self._principles.get(name)
    
    def get_mandatory_principles(self) -> List[PrincipleSpec]:
        """Get all mandatory principles."""
        return [p for p in self._principles.values() if p.mandatory]
    
    def set_thresholds(
        self,
        ethical: Optional[float] = None,
        concerning: Optional[float] = None,
    ) -> None:
        """Set evaluation thresholds."""
        if ethical is not None:
            self._ethical_threshold = ethical
        if concerning is not None:
            self._concerning_threshold = concerning
    
    def get_history(
        self,
        status: Optional[EthicalStatus] = None,
        limit: int = 100,
    ) -> List[EthicalEvaluation]:
        """Get evaluation history."""
        results = self._evaluations
        
        if status:
            results = [e for e in results if e.status == status]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ethics model statistics."""
        return {
            **self._stats,
            "total_principles": len(self._principles),
            "mandatory_principles": len(self.get_mandatory_principles()),
            "thresholds": {
                "ethical": self._ethical_threshold,
                "concerning": self._concerning_threshold,
            },
            "by_category": {
                c.value: len([p for p in self._principles.values() if p.category == c])
                for c in PrincipleCategory
            },
        }
