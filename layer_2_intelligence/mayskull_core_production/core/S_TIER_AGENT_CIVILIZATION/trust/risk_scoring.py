# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Risk Scoring
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class RiskLevel(str, Enum):
    """Risk levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"


class RiskCategory(str, Enum):
    """Risk categories."""
    TRUST = "trust"
    CAPABILITY = "capability"
    BEHAVIORAL = "behavioral"
    OPERATIONAL = "operational"
    SECURITY = "security"


@dataclass
class RiskFactor:
    """A risk factor."""
    factor_id: str
    name: str
    category: RiskCategory
    weight: float
    threshold: float  # Value above which it's concerning
    evaluator: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RiskScore:
    """Risk score result."""
    agent_id: str
    action: str
    overall_score: float
    level: RiskLevel
    category_scores: Dict[RiskCategory, float]
    factor_details: Dict[str, Dict[str, Any]]
    mitigations: List[str]
    computed_at: datetime


class RiskScoring:
    """
    Risk scoring for agent actions.
    
    Provides:
    - Multi-factor risk assessment
    - Risk categorization
    - Mitigation suggestions
    """
    
    # Risk level thresholds
    LEVEL_THRESHOLDS = {
        RiskLevel.CRITICAL: 0.9,
        RiskLevel.HIGH: 0.7,
        RiskLevel.MEDIUM: 0.5,
        RiskLevel.LOW: 0.3,
        RiskLevel.MINIMAL: 0.0,
    }
    
    def __init__(self):
        self._factors: Dict[str, RiskFactor] = {}
        self._by_category: Dict[RiskCategory, List[str]] = {}
        self._evaluators: Dict[str, Callable] = {}
        self._mitigations: Dict[str, List[str]] = {}
        self._history: List[RiskScore] = []
    
    def register_factor(self, factor: RiskFactor) -> None:
        """Register a risk factor."""
        self._factors[factor.factor_id] = factor
        
        if factor.category not in self._by_category:
            self._by_category[factor.category] = []
        self._by_category[factor.category].append(factor.factor_id)
    
    def create_factor(
        self,
        name: str,
        category: RiskCategory,
        weight: float = 1.0,
        threshold: float = 0.5,
    ) -> RiskFactor:
        """Create and register a risk factor."""
        factor = RiskFactor(
            factor_id=str(uuid.uuid4()),
            name=name,
            category=category,
            weight=weight,
            threshold=threshold,
        )
        self.register_factor(factor)
        return factor
    
    def register_evaluator(
        self,
        name: str,
        evaluator: Callable[[str, str, Dict[str, Any]], float],
    ) -> None:
        """Register a factor evaluator."""
        self._evaluators[name] = evaluator
    
    def register_mitigation(
        self,
        factor_id: str,
        mitigations: List[str],
    ) -> None:
        """Register mitigations for a factor."""
        self._mitigations[factor_id] = mitigations
    
    def compute_score(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> RiskScore:
        """Compute risk score."""
        factor_details = {}
        category_scores = {c: 0.0 for c in RiskCategory}
        category_weights = {c: 0.0 for c in RiskCategory}
        mitigations = []
        
        for factor in self._factors.values():
            value = self._evaluate_factor(factor, agent_id, action, context)
            is_concerning = value > factor.threshold
            
            factor_details[factor.name] = {
                "value": value,
                "threshold": factor.threshold,
                "concerning": is_concerning,
                "category": factor.category.value,
            }
            
            category_scores[factor.category] += value * factor.weight
            category_weights[factor.category] += factor.weight
            
            if is_concerning and factor.factor_id in self._mitigations:
                mitigations.extend(self._mitigations[factor.factor_id])
        
        # Normalize category scores
        for category in RiskCategory:
            if category_weights[category] > 0:
                category_scores[category] /= category_weights[category]
        
        # Calculate overall risk
        if sum(category_weights.values()) > 0:
            total_weight = sum(category_weights.values())
            overall = sum(
                category_scores[c] * category_weights[c]
                for c in RiskCategory
            ) / total_weight
        else:
            overall = 0.0
        
        level = self._score_to_level(overall)
        
        result = RiskScore(
            agent_id=agent_id,
            action=action,
            overall_score=overall,
            level=level,
            category_scores=category_scores,
            factor_details=factor_details,
            mitigations=list(set(mitigations)),
            computed_at=datetime.now(),
        )
        
        self._history.append(result)
        
        return result
    
    def _evaluate_factor(
        self,
        factor: RiskFactor,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> float:
        """Evaluate a single risk factor."""
        if factor.evaluator and factor.evaluator in self._evaluators:
            try:
                return self._evaluators[factor.evaluator](agent_id, action, context)
            except Exception:
                pass
        
        # Default: check context for risk indicators
        risk_key = f"risk.{factor.name.lower().replace(' ', '_')}"
        if risk_key in context:
            return float(context[risk_key])
        
        return 0.2  # Low default risk
    
    def _score_to_level(self, score: float) -> RiskLevel:
        """Convert score to risk level."""
        for level, threshold in self.LEVEL_THRESHOLDS.items():
            if score >= threshold:
                return level
        return RiskLevel.MINIMAL
    
    def is_acceptable(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
        max_level: RiskLevel = RiskLevel.MEDIUM,
    ) -> tuple[bool, RiskScore]:
        """Check if risk is acceptable."""
        score = self.compute_score(agent_id, action, context)
        
        level_order = list(RiskLevel)
        max_idx = level_order.index(max_level)
        actual_idx = level_order.index(score.level)
        
        return actual_idx >= max_idx, score
    
    def get_concerning_factors(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Get concerning risk factors."""
        score = self.compute_score(agent_id, action, context)
        
        concerning = []
        for name, details in score.factor_details.items():
            if details["concerning"]:
                concerning.append({
                    "name": name,
                    "value": details["value"],
                    "threshold": details["threshold"],
                    "category": details["category"],
                })
        
        return sorted(concerning, key=lambda x: x["value"], reverse=True)
    
    def get_category_breakdown(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Get detailed breakdown by category."""
        score = self.compute_score(agent_id, action, context)
        
        breakdown = {}
        for category in RiskCategory:
            factor_ids = self._by_category.get(category, [])
            factors = []
            
            for fid in factor_ids:
                factor = self._factors.get(fid)
                if factor and factor.name in score.factor_details:
                    factors.append({
                        "name": factor.name,
                        "weight": factor.weight,
                        "details": score.factor_details[factor.name],
                    })
            
            breakdown[category.value] = {
                "score": score.category_scores[category],
                "factors": factors,
            }
        
        return breakdown
    
    def get_agent_risk_history(
        self,
        agent_id: str,
        limit: int = 10,
    ) -> List[RiskScore]:
        """Get risk history for an agent."""
        agent_scores = [s for s in self._history if s.agent_id == agent_id]
        return agent_scores[-limit:]
    
    def get_average_risk(self, agent_id: str) -> float:
        """Get average risk score for an agent."""
        scores = [s for s in self._history if s.agent_id == agent_id]
        if not scores:
            return 0.0
        return sum(s.overall_score for s in scores) / len(scores)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get risk scoring statistics."""
        if not self._history:
            return {
                "total_assessments": 0,
                "factors": len(self._factors),
            }
        
        avg_risk = sum(s.overall_score for s in self._history) / len(self._history)
        by_level = {}
        for s in self._history:
            level = s.level.value
            by_level[level] = by_level.get(level, 0) + 1
        
        return {
            "total_assessments": len(self._history),
            "factors": len(self._factors),
            "avg_risk": avg_risk,
            "by_level": by_level,
            "categories": list(self._by_category.keys()),
        }
