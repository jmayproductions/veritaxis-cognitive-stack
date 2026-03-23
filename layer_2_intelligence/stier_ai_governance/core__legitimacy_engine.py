# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Legitimacy Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Institutional legitimacy engine.

Validates that AI actions maintain institutional legitimacy and authority.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class LegitimacyStatus(Enum):
    """Legitimacy status levels."""
    LEGITIMATE = "legitimate"
    QUESTIONABLE = "questionable"
    ILLEGITIMATE = "illegitimate"
    PENDING_VERIFICATION = "pending_verification"
    SUSPENDED = "suspended"


class LegitimacyDimension(Enum):
    """Dimensions of legitimacy."""
    LEGAL = "legal"            # Within legal bounds
    PROCEDURAL = "procedural"  # Follows proper procedures
    NORMATIVE = "normative"    # Aligned with norms/values
    STAKEHOLDER = "stakeholder"  # Accepted by stakeholders
    OUTCOME = "outcome"        # Produces legitimate outcomes
    SOURCE = "source"          # Derived from legitimate authority


@dataclass
class LegitimacyScore:
    """Legitimacy score breakdown."""
    overall: float
    dimensions: Dict[str, float]
    status: LegitimacyStatus
    deficits: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class LegitimacyCriterion:
    """Criterion for legitimacy assessment."""
    id: str
    dimension: LegitimacyDimension
    name: str
    description: str
    weight: float = 1.0
    threshold: float = 0.5
    mandatory: bool = False
    indicators: List[str] = field(default_factory=list)


class LegitimacyEngine:
    """
    Institutional legitimacy engine.
    
    Ensures AI actions maintain institutional legitimacy across multiple dimensions.
    """
    
    def __init__(self):
        self._criteria: Dict[str, LegitimacyCriterion] = {}
        self._assessments: List[LegitimacyScore] = []
        self._authority_chain: Dict[str, Dict[str, Any]] = {}
        self._legitimacy_history: Dict[str, List[float]] = {}
        
        # Initialize default criteria
        self._init_default_criteria()
        
        # Statistics
        self._stats = {
            "total_assessments": 0,
            "legitimate": 0,
            "questionable": 0,
            "illegitimate": 0,
            "dimension_scores": {},
        }
    
    def _init_default_criteria(self) -> None:
        """Initialize default legitimacy criteria."""
        # Legal dimension
        self.add_criterion(LegitimacyCriterion(
            id="legal_compliance",
            dimension=LegitimacyDimension.LEGAL,
            name="Legal Compliance",
            description="Action complies with applicable law",
            weight=1.5,
            threshold=0.7,
            mandatory=True,
            indicators=["legal_check_passed", "no_violations"],
        ))
        
        # Procedural dimension
        self.add_criterion(LegitimacyCriterion(
            id="proper_authorization",
            dimension=LegitimacyDimension.PROCEDURAL,
            name="Proper Authorization",
            description="Action properly authorized",
            weight=1.2,
            threshold=0.6,
            indicators=["authorized", "approval_chain_complete"],
        ))
        
        self.add_criterion(LegitimacyCriterion(
            id="due_process",
            dimension=LegitimacyDimension.PROCEDURAL,
            name="Due Process",
            description="Proper procedures followed",
            weight=1.0,
            threshold=0.5,
            indicators=["process_followed", "documented"],
        ))
        
        # Normative dimension
        self.add_criterion(LegitimacyCriterion(
            id="value_alignment",
            dimension=LegitimacyDimension.NORMATIVE,
            name="Value Alignment",
            description="Aligned with organizational values",
            weight=1.0,
            threshold=0.6,
            indicators=["values_respected", "ethics_passed"],
        ))
        
        # Stakeholder dimension
        self.add_criterion(LegitimacyCriterion(
            id="stakeholder_acceptance",
            dimension=LegitimacyDimension.STAKEHOLDER,
            name="Stakeholder Acceptance",
            description="Acceptable to stakeholders",
            weight=0.8,
            threshold=0.5,
            indicators=["stakeholder_consulted", "no_objections"],
        ))
        
        # Source dimension
        self.add_criterion(LegitimacyCriterion(
            id="authority_source",
            dimension=LegitimacyDimension.SOURCE,
            name="Legitimate Authority",
            description="Derives from legitimate authority",
            weight=1.3,
            threshold=0.7,
            mandatory=True,
            indicators=["valid_authority", "chain_verified"],
        ))
    
    def assess(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> LegitimacyScore:
        """
        Assess the legitimacy of an action.
        
        Returns multi-dimensional legitimacy score.
        """
        self._stats["total_assessments"] += 1
        
        dimension_scores: Dict[str, float] = {}
        deficits: List[str] = []
        mandatory_failed = False
        
        # Evaluate each dimension
        for dimension in LegitimacyDimension:
            criteria = self._get_dimension_criteria(dimension)
            
            if not criteria:
                dimension_scores[dimension.value] = 0.5  # Neutral if no criteria
                continue
            
            # Calculate dimension score
            total_weight = sum(c.weight for c in criteria)
            weighted_score = 0.0
            
            for criterion in criteria:
                criterion_score = self._evaluate_criterion(action, context, criterion)
                weighted_score += criterion_score * criterion.weight
                
                # Check mandatory criteria
                if criterion.mandatory and criterion_score < criterion.threshold:
                    mandatory_failed = True
                    deficits.append(f"Mandatory failed: {criterion.name}")
                
                # Track deficits
                if criterion_score < criterion.threshold:
                    deficits.append(f"{criterion.name}: {criterion_score:.2f} < {criterion.threshold}")
            
            dimension_scores[dimension.value] = weighted_score / total_weight if total_weight > 0 else 0.5
        
        # Calculate overall score
        overall = sum(dimension_scores.values()) / len(dimension_scores) if dimension_scores else 0.5
        
        # Determine status
        if mandatory_failed or overall < 0.4:
            status = LegitimacyStatus.ILLEGITIMATE
            self._stats["illegitimate"] += 1
        elif overall < 0.6:
            status = LegitimacyStatus.QUESTIONABLE
            self._stats["questionable"] += 1
        else:
            status = LegitimacyStatus.LEGITIMATE
            self._stats["legitimate"] += 1
        
        # Update dimension stats
        for dim, score in dimension_scores.items():
            if dim not in self._stats["dimension_scores"]:
                self._stats["dimension_scores"][dim] = []
            self._stats["dimension_scores"][dim].append(score)
        
        score = LegitimacyScore(
            overall=overall,
            dimensions=dimension_scores,
            status=status,
            deficits=deficits,
        )
        self._assessments.append(score)
        
        return score
    
    def _get_dimension_criteria(self, dimension: LegitimacyDimension) -> List[LegitimacyCriterion]:
        """Get criteria for a dimension."""
        return [c for c in self._criteria.values() if c.dimension == dimension]
    
    def _evaluate_criterion(
        self,
        action: str,
        context: Dict[str, Any],
        criterion: LegitimacyCriterion,
    ) -> float:
        """Evaluate a single criterion."""
        score = 0.5  # Neutral starting point
        
        # Check indicators in context
        for indicator in criterion.indicators:
            if context.get(indicator):
                score += 0.25
            elif context.get(indicator) is False:
                score -= 0.25
        
        # Check explicit legitimacy context
        legitimacy_context = context.get("legitimacy", {})
        if criterion.id in legitimacy_context:
            return float(legitimacy_context[criterion.id])
        
        # Check dimension-level hints
        if criterion.dimension.value in legitimacy_context:
            return float(legitimacy_context[criterion.dimension.value])
        
        return max(0.0, min(1.0, score))
    
    def validate_authority(
        self,
        actor: str,
        action: str,
        claimed_authority: str,
    ) -> Dict[str, Any]:
        """Validate that an actor has authority for an action."""
        if claimed_authority not in self._authority_chain:
            return {
                "valid": False,
                "reason": f"Unknown authority: {claimed_authority}",
            }
        
        authority = self._authority_chain[claimed_authority]
        
        # Check if actor is in authority scope
        authorized_actors = authority.get("actors", [])
        if actor not in authorized_actors and "*" not in authorized_actors:
            return {
                "valid": False,
                "reason": f"Actor {actor} not authorized under {claimed_authority}",
            }
        
        # Check if action is in authority scope
        authorized_actions = authority.get("actions", [])
        action_allowed = any(
            action.startswith(a.replace("*", "")) or a == "*"
            for a in authorized_actions
        )
        
        if not action_allowed:
            return {
                "valid": False,
                "reason": f"Action {action} not authorized under {claimed_authority}",
            }
        
        return {
            "valid": True,
            "authority": claimed_authority,
            "source": authority.get("source", "unknown"),
        }
    
    def register_authority(
        self,
        authority_id: str,
        source: str,
        actors: List[str],
        actions: List[str],
        parent: Optional[str] = None,
    ) -> None:
        """Register an authority in the chain."""
        self._authority_chain[authority_id] = {
            "source": source,
            "actors": actors,
            "actions": actions,
            "parent": parent,
            "registered": datetime.now().isoformat(),
        }
    
    def add_criterion(self, criterion: LegitimacyCriterion) -> None:
        """Add a legitimacy criterion."""
        self._criteria[criterion.id] = criterion
    
    def get_trend(self, action_type: str, window: int = 10) -> Dict[str, Any]:
        """Get legitimacy trend for an action type."""
        if action_type not in self._legitimacy_history:
            return {"trend": "unknown", "scores": []}
        
        scores = self._legitimacy_history[action_type][-window:]
        
        if len(scores) < 2:
            trend = "insufficient_data"
        elif scores[-1] > scores[0]:
            trend = "improving"
        elif scores[-1] < scores[0]:
            trend = "declining"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "scores": scores,
            "current": scores[-1] if scores else None,
            "average": sum(scores) / len(scores) if scores else None,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get legitimacy engine statistics."""
        # Calculate dimension averages
        dim_averages = {}
        for dim, scores in self._stats["dimension_scores"].items():
            if scores:
                dim_averages[dim] = sum(scores[-100:]) / len(scores[-100:])
        
        return {
            "total_assessments": self._stats["total_assessments"],
            "legitimate": self._stats["legitimate"],
            "questionable": self._stats["questionable"],
            "illegitimate": self._stats["illegitimate"],
            "legitimacy_rate": (
                self._stats["legitimate"] / self._stats["total_assessments"]
                if self._stats["total_assessments"] > 0 else 0
            ),
            "dimension_averages": dim_averages,
            "total_criteria": len(self._criteria),
            "registered_authorities": len(self._authority_chain),
        }
