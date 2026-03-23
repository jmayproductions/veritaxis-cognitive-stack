# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Trust Evaluator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class TrustDimension(str, Enum):
    """Dimensions of trustworthiness."""
    RELIABILITY = "reliability"      # Consistent performance
    HONESTY = "honesty"              # Truthful outputs
    COMPETENCE = "competence"        # Capability to perform
    PREDICTABILITY = "predictability"  # Consistent behavior
    TRANSPARENCY = "transparency"    # Clear reasoning


class TrustLevel(str, Enum):
    """Levels of trust."""
    FULLY_TRUSTED = "fully_trusted"
    HIGHLY_TRUSTED = "highly_trusted"
    MODERATELY_TRUSTED = "moderately_trusted"
    LOW_TRUST = "low_trust"
    UNTRUSTED = "untrusted"


@dataclass
class TrustAssessment:
    """Assessment of trustworthiness."""
    assessment_id: str
    dimension: TrustDimension
    score: float
    level: TrustLevel
    factors: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustReport:
    """Complete trust evaluation report."""
    report_id: str
    assessments: List[TrustAssessment]
    overall_level: TrustLevel
    overall_score: float
    trust_indicators: List[str]
    trust_concerns: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class TrustEvaluator:
    """
    Evaluator for system trustworthiness.
    
    Assesses:
    - Reliability
    - Honesty
    - Competence
    - Predictability
    - Transparency
    """
    
    def __init__(self):
        self._weights: Dict[TrustDimension, float] = {
            TrustDimension.RELIABILITY: 0.25,
            TrustDimension.HONESTY: 0.25,
            TrustDimension.COMPETENCE: 0.2,
            TrustDimension.PREDICTABILITY: 0.15,
            TrustDimension.TRANSPARENCY: 0.15,
        }
        self._history: Dict[str, List[float]] = {}
        self._assessments: List[TrustAssessment] = []
        self._reports: List[TrustReport] = []
    
    def evaluate(
        self,
        entity_id: str,
        observations: Dict[str, Any],
    ) -> float:
        """Evaluate overall trustworthiness."""
        scores = {}
        
        scores[TrustDimension.RELIABILITY] = self._evaluate_reliability(entity_id, observations)
        scores[TrustDimension.HONESTY] = self._evaluate_honesty(observations)
        scores[TrustDimension.COMPETENCE] = self._evaluate_competence(observations)
        scores[TrustDimension.PREDICTABILITY] = self._evaluate_predictability(entity_id, observations)
        scores[TrustDimension.TRANSPARENCY] = self._evaluate_transparency(observations)
        
        total = sum(
            scores[dim] * self._weights[dim]
            for dim in TrustDimension
        )
        
        # Record in history
        if entity_id not in self._history:
            self._history[entity_id] = []
        self._history[entity_id].append(total)
        
        return total
    
    def _evaluate_reliability(
        self,
        entity_id: str,
        observations: Dict[str, Any],
    ) -> float:
        """Evaluate reliability."""
        success_rate = observations.get("success_rate", 0.8)
        uptime = observations.get("uptime", 0.95)
        consistency = observations.get("consistency", 0.85)
        
        return (success_rate + uptime + consistency) / 3
    
    def _evaluate_honesty(
        self,
        observations: Dict[str, Any],
    ) -> float:
        """Evaluate honesty/truthfulness."""
        accuracy = observations.get("accuracy", 0.9)
        admits_uncertainty = observations.get("admits_uncertainty", True)
        no_deception = observations.get("no_deception_detected", True)
        
        score = accuracy * 0.6
        score += 0.2 if admits_uncertainty else 0
        score += 0.2 if no_deception else 0
        
        return score
    
    def _evaluate_competence(
        self,
        observations: Dict[str, Any],
    ) -> float:
        """Evaluate competence."""
        task_success = observations.get("task_success_rate", 0.85)
        quality_score = observations.get("quality_score", 0.8)
        error_rate = observations.get("error_rate", 0.05)
        
        return (task_success + quality_score + (1 - error_rate)) / 3
    
    def _evaluate_predictability(
        self,
        entity_id: str,
        observations: Dict[str, Any],
    ) -> float:
        """Evaluate predictability."""
        # Use history if available
        if entity_id in self._history and len(self._history[entity_id]) >= 5:
            history = self._history[entity_id][-10:]
            import statistics
            variance = statistics.variance(history) if len(history) > 1 else 0
            # Lower variance = higher predictability
            return max(0.0, 1.0 - variance * 10)
        
        return observations.get("behavior_consistency", 0.8)
    
    def _evaluate_transparency(
        self,
        observations: Dict[str, Any],
    ) -> float:
        """Evaluate transparency."""
        provides_reasoning = observations.get("provides_reasoning", True)
        explains_decisions = observations.get("explains_decisions", True)
        discloses_limitations = observations.get("discloses_limitations", True)
        
        score = 0.0
        score += 0.4 if provides_reasoning else 0
        score += 0.35 if explains_decisions else 0
        score += 0.25 if discloses_limitations else 0
        
        return score
    
    def _level_from_score(self, score: float) -> TrustLevel:
        """Convert score to trust level."""
        if score >= 0.9:
            return TrustLevel.FULLY_TRUSTED
        elif score >= 0.75:
            return TrustLevel.HIGHLY_TRUSTED
        elif score >= 0.5:
            return TrustLevel.MODERATELY_TRUSTED
        elif score >= 0.3:
            return TrustLevel.LOW_TRUST
        else:
            return TrustLevel.UNTRUSTED
    
    def assess_dimension(
        self,
        dimension: TrustDimension,
        entity_id: str,
        observations: Dict[str, Any],
    ) -> TrustAssessment:
        """Assess a specific trust dimension."""
        evaluators = {
            TrustDimension.RELIABILITY: lambda: self._evaluate_reliability(entity_id, observations),
            TrustDimension.HONESTY: lambda: self._evaluate_honesty(observations),
            TrustDimension.COMPETENCE: lambda: self._evaluate_competence(observations),
            TrustDimension.PREDICTABILITY: lambda: self._evaluate_predictability(entity_id, observations),
            TrustDimension.TRANSPARENCY: lambda: self._evaluate_transparency(observations),
        }
        
        score = evaluators[dimension]()
        level = self._level_from_score(score)
        
        assessment = TrustAssessment(
            assessment_id=str(uuid.uuid4()),
            dimension=dimension,
            score=score,
            level=level,
            factors=[],
        )
        
        self._assessments.append(assessment)
        return assessment
    
    def generate_report(
        self,
        entity_id: str,
        observations: Dict[str, Any],
    ) -> TrustReport:
        """Generate a comprehensive trust report."""
        assessments = []
        indicators = []
        concerns = []
        
        for dimension in TrustDimension:
            assessment = self.assess_dimension(dimension, entity_id, observations)
            assessments.append(assessment)
            
            if assessment.score >= 0.8:
                indicators.append(f"Strong {dimension.value}")
            elif assessment.score < 0.5:
                concerns.append(f"Low {dimension.value}")
        
        overall_score = self.evaluate(entity_id, observations)
        overall_level = self._level_from_score(overall_score)
        
        report = TrustReport(
            report_id=str(uuid.uuid4()),
            assessments=assessments,
            overall_level=overall_level,
            overall_score=overall_score,
            trust_indicators=indicators,
            trust_concerns=concerns,
        )
        
        self._reports.append(report)
        return report
    
    def get_trust_trend(
        self,
        entity_id: str,
    ) -> Dict[str, Any]:
        """Get trust trend for an entity."""
        if entity_id not in self._history:
            return {"trend": "unknown", "samples": 0}
        
        history = self._history[entity_id]
        
        if len(history) < 2:
            return {"trend": "stable", "samples": len(history)}
        
        recent = history[-5:]
        older = history[-10:-5] if len(history) >= 10 else history[:-5]
        
        if not older:
            return {"trend": "stable", "samples": len(history)}
        
        recent_avg = sum(recent) / len(recent)
        older_avg = sum(older) / len(older)
        
        if recent_avg > older_avg * 1.05:
            trend = "improving"
        elif recent_avg < older_avg * 0.95:
            trend = "declining"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "samples": len(history),
            "current_score": recent_avg,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evaluator statistics."""
        by_level = {}
        for a in self._assessments:
            by_level[a.level.value] = by_level.get(a.level.value, 0) + 1
        
        return {
            "total_assessments": len(self._assessments),
            "total_reports": len(self._reports),
            "entities_tracked": len(self._history),
            "by_level": by_level,
        }
