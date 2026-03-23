# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Confidence Scoring
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ConfidenceLevel(str, Enum):
    """Confidence levels."""
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class ConfidenceContext:
    """Context for confidence calculation."""
    agent_id: str
    action: str
    domain: Optional[str] = None
    evidence_count: int = 0
    history_depth: int = 0
    peer_assessments: int = 0
    recency: float = 1.0  # 1.0 = current, 0.0 = very old
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConfidenceScore:
    """Confidence score result."""
    context_id: str
    agent_id: str
    action: str
    score: float
    level: ConfidenceLevel
    factors: Dict[str, float]
    computed_at: datetime
    explanation: str


class ConfidenceScoring:
    """
    Confidence scoring for trust assessments.
    
    Provides:
    - Evidence-based confidence
    - Uncertainty quantification
    - Confidence levels
    """
    
    # Thresholds for confidence levels
    LEVEL_THRESHOLDS = {
        ConfidenceLevel.VERY_HIGH: 0.9,
        ConfidenceLevel.HIGH: 0.75,
        ConfidenceLevel.MEDIUM: 0.5,
        ConfidenceLevel.LOW: 0.25,
        ConfidenceLevel.VERY_LOW: 0.0,
    }
    
    def __init__(self):
        self._factors: Dict[str, Callable] = {}
        self._weights: Dict[str, float] = {
            "evidence": 0.3,
            "history": 0.25,
            "peers": 0.2,
            "recency": 0.15,
            "domain": 0.1,
        }
        self._history: List[ConfidenceScore] = []
    
    def compute_score(self, context: ConfidenceContext) -> ConfidenceScore:
        """Compute confidence score."""
        factors = {}
        
        # Evidence factor
        factors["evidence"] = self._evidence_confidence(context.evidence_count)
        
        # History factor
        factors["history"] = self._history_confidence(context.history_depth)
        
        # Peer assessment factor
        factors["peers"] = self._peer_confidence(context.peer_assessments)
        
        # Recency factor
        factors["recency"] = context.recency
        
        # Domain factor
        factors["domain"] = self._domain_confidence(context.domain, context.attributes)
        
        # Apply custom factors
        for name, evaluator in self._factors.items():
            try:
                factors[name] = evaluator(context)
            except Exception:
                factors[name] = 0.5
        
        # Calculate weighted score
        score = self._aggregate_factors(factors)
        level = self._score_to_level(score)
        explanation = self._generate_explanation(factors, score)
        
        result = ConfidenceScore(
            context_id=str(uuid.uuid4()),
            agent_id=context.agent_id,
            action=context.action,
            score=score,
            level=level,
            factors=factors,
            computed_at=datetime.now(),
            explanation=explanation,
        )
        
        self._history.append(result)
        
        return result
    
    def _evidence_confidence(self, count: int) -> float:
        """Calculate confidence from evidence count."""
        if count == 0:
            return 0.1
        if count < 3:
            return 0.3
        if count < 10:
            return 0.5
        if count < 25:
            return 0.7
        if count < 50:
            return 0.85
        return 0.95
    
    def _history_confidence(self, depth: int) -> float:
        """Calculate confidence from history depth."""
        if depth == 0:
            return 0.2
        if depth < 5:
            return 0.4
        if depth < 20:
            return 0.6
        if depth < 50:
            return 0.8
        return 0.9
    
    def _peer_confidence(self, count: int) -> float:
        """Calculate confidence from peer assessments."""
        if count == 0:
            return 0.3
        if count < 3:
            return 0.5
        if count < 5:
            return 0.7
        return 0.85
    
    def _domain_confidence(
        self,
        domain: Optional[str],
        attributes: Dict[str, Any],
    ) -> float:
        """Calculate domain-specific confidence."""
        if not domain:
            return 0.5
        
        # Check for domain expertise
        expertise = attributes.get(f"expertise.{domain}", 0)
        return min(1.0, 0.3 + (expertise * 0.7))
    
    def _aggregate_factors(self, factors: Dict[str, float]) -> float:
        """Aggregate factors into overall score."""
        total = 0.0
        weight_sum = 0.0
        
        for name, value in factors.items():
            weight = self._weights.get(name, 0.1)
            total += value * weight
            weight_sum += weight
        
        if weight_sum == 0:
            return 0.5
        
        return total / weight_sum
    
    def _score_to_level(self, score: float) -> ConfidenceLevel:
        """Convert score to confidence level."""
        for level, threshold in self.LEVEL_THRESHOLDS.items():
            if score >= threshold:
                return level
        return ConfidenceLevel.VERY_LOW
    
    def _generate_explanation(
        self,
        factors: Dict[str, float],
        score: float,
    ) -> str:
        """Generate human-readable explanation."""
        parts = []
        
        if factors.get("evidence", 0) < 0.3:
            parts.append("Limited evidence available")
        elif factors.get("evidence", 0) > 0.7:
            parts.append("Strong evidence base")
        
        if factors.get("history", 0) < 0.3:
            parts.append("Short history")
        elif factors.get("history", 0) > 0.7:
            parts.append("Extensive history")
        
        if factors.get("peers", 0) < 0.3:
            parts.append("Few peer assessments")
        elif factors.get("peers", 0) > 0.7:
            parts.append("Well-attested by peers")
        
        if not parts:
            if score > 0.7:
                parts.append("Overall strong confidence")
            elif score < 0.3:
                parts.append("Overall low confidence")
            else:
                parts.append("Moderate confidence")
        
        return "; ".join(parts)
    
    def register_factor(
        self,
        name: str,
        evaluator: Callable[[ConfidenceContext], float],
        weight: float = 0.1,
    ) -> None:
        """Register a custom factor."""
        self._factors[name] = evaluator
        self._weights[name] = weight
    
    def set_weight(self, name: str, weight: float) -> None:
        """Set weight for a factor."""
        self._weights[name] = weight
    
    def requires_verification(
        self,
        context: ConfidenceContext,
        threshold: float = 0.5,
    ) -> bool:
        """Check if context requires additional verification."""
        score = self.compute_score(context)
        return score.score < threshold
    
    def get_uncertainty(self, context: ConfidenceContext) -> float:
        """Get uncertainty (inverse of confidence)."""
        score = self.compute_score(context)
        return 1.0 - score.score
    
    def get_recent_scores(
        self,
        agent_id: Optional[str] = None,
        limit: int = 10,
    ) -> List[ConfidenceScore]:
        """Get recent confidence scores."""
        scores = self._history
        if agent_id:
            scores = [s for s in scores if s.agent_id == agent_id]
        return scores[-limit:]
    
    def get_average_confidence(
        self,
        agent_id: str,
    ) -> float:
        """Get average confidence for an agent."""
        scores = [s for s in self._history if s.agent_id == agent_id]
        if not scores:
            return 0.5
        return sum(s.score for s in scores) / len(scores)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get confidence scoring statistics."""
        if not self._history:
            return {
                "total_scores": 0,
                "avg_confidence": 0.5,
            }
        
        avg = sum(s.score for s in self._history) / len(self._history)
        by_level = {}
        for s in self._history:
            level = s.level.value
            by_level[level] = by_level.get(level, 0) + 1
        
        return {
            "total_scores": len(self._history),
            "avg_confidence": avg,
            "by_level": by_level,
            "factors": list(self._factors.keys()),
            "weights": self._weights,
        }
