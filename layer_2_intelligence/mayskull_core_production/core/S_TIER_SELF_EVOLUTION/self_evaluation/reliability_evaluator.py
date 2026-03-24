# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Reliability Evaluator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ReliabilityFactor(str, Enum):
    """Factors affecting reliability."""
    AVAILABILITY = "availability"    # System uptime
    CONSISTENCY = "consistency"      # Output consistency
    DURABILITY = "durability"        # Data persistence
    FAULT_TOLERANCE = "fault_tolerance"  # Error handling
    RECOVERY = "recovery"            # Recovery capability


class ReliabilityGrade(str, Enum):
    """Reliability grades."""
    HIGHLY_RELIABLE = "highly_reliable"  # 99.9%+
    RELIABLE = "reliable"                # 99%+
    ACCEPTABLE = "acceptable"            # 95%+
    MARGINAL = "marginal"                # 90%+
    UNRELIABLE = "unreliable"            # <90%


@dataclass
class ReliabilityScore:
    """A reliability score."""
    score_id: str
    factor: ReliabilityFactor
    value: float
    grade: ReliabilityGrade
    incidents: int
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReliabilityReport:
    """Complete reliability report."""
    report_id: str
    scores: List[ReliabilityScore]
    overall_grade: ReliabilityGrade
    overall_score: float
    mtbf: float  # Mean time between failures
    mttr: float  # Mean time to recovery
    sla_compliance: float
    timestamp: datetime = field(default_factory=datetime.now)


class ReliabilityEvaluator:
    """
    Evaluator for system reliability.
    
    Assesses:
    - Availability
    - Consistency
    - Fault tolerance
    - Recovery capability
    """
    
    def __init__(self):
        self._weights: Dict[ReliabilityFactor, float] = {
            ReliabilityFactor.AVAILABILITY: 0.3,
            ReliabilityFactor.CONSISTENCY: 0.25,
            ReliabilityFactor.DURABILITY: 0.15,
            ReliabilityFactor.FAULT_TOLERANCE: 0.2,
            ReliabilityFactor.RECOVERY: 0.1,
        }
        self._incident_log: List[Dict[str, Any]] = []
        self._scores: List[ReliabilityScore] = []
        self._reports: List[ReliabilityReport] = []
    
    def evaluate(
        self,
        metrics: Dict[ReliabilityFactor, float],
    ) -> float:
        """Evaluate overall reliability."""
        total = 0.0
        weight_sum = 0.0
        
        for factor, value in metrics.items():
            weight = self._weights.get(factor, 0.1)
            total += value * weight
            weight_sum += weight
        
        return total / weight_sum if weight_sum > 0 else 0.0
    
    def _grade_from_score(self, score: float) -> ReliabilityGrade:
        """Convert score to reliability grade."""
        if score >= 0.999:
            return ReliabilityGrade.HIGHLY_RELIABLE
        elif score >= 0.99:
            return ReliabilityGrade.RELIABLE
        elif score >= 0.95:
            return ReliabilityGrade.ACCEPTABLE
        elif score >= 0.9:
            return ReliabilityGrade.MARGINAL
        else:
            return ReliabilityGrade.UNRELIABLE
    
    def score_factor(
        self,
        factor: ReliabilityFactor,
        value: float,
        incidents: int = 0,
    ) -> ReliabilityScore:
        """Score a reliability factor."""
        grade = self._grade_from_score(value)
        
        score = ReliabilityScore(
            score_id=str(uuid.uuid4()),
            factor=factor,
            value=value,
            grade=grade,
            incidents=incidents,
        )
        
        self._scores.append(score)
        return score
    
    def record_incident(
        self,
        incident_type: str,
        severity: str,
        duration_seconds: float,
        affected_factor: ReliabilityFactor,
    ) -> Dict[str, Any]:
        """Record a reliability incident."""
        incident = {
            "incident_id": str(uuid.uuid4()),
            "type": incident_type,
            "severity": severity,
            "duration_seconds": duration_seconds,
            "factor": affected_factor.value,
            "timestamp": datetime.now().isoformat(),
        }
        
        self._incident_log.append(incident)
        return incident
    
    def calculate_mtbf(self) -> float:
        """Calculate Mean Time Between Failures."""
        if len(self._incident_log) < 2:
            return float("inf")
        
        # Sort incidents by timestamp
        sorted_incidents = sorted(
            self._incident_log,
            key=lambda x: x["timestamp"],
        )
        
        # Calculate time between incidents
        total_time = 0.0
        for i in range(1, len(sorted_incidents)):
            t1 = datetime.fromisoformat(sorted_incidents[i-1]["timestamp"])
            t2 = datetime.fromisoformat(sorted_incidents[i]["timestamp"])
            total_time += (t2 - t1).total_seconds()
        
        return total_time / (len(sorted_incidents) - 1) if len(sorted_incidents) > 1 else float("inf")
    
    def calculate_mttr(self) -> float:
        """Calculate Mean Time To Recovery."""
        if not self._incident_log:
            return 0.0
        
        total_duration = sum(i["duration_seconds"] for i in self._incident_log)
        return total_duration / len(self._incident_log)
    
    def calculate_sla_compliance(
        self,
        sla_target: float = 0.99,
    ) -> float:
        """Calculate SLA compliance rate."""
        recent_scores = [s for s in self._scores if s.factor == ReliabilityFactor.AVAILABILITY][-100:]
        
        if not recent_scores:
            return 1.0
        
        compliant = sum(1 for s in recent_scores if s.value >= sla_target)
        return compliant / len(recent_scores)
    
    def generate_report(
        self,
        metrics: Dict[ReliabilityFactor, float],
        incident_counts: Optional[Dict[ReliabilityFactor, int]] = None,
    ) -> ReliabilityReport:
        """Generate a comprehensive reliability report."""
        incident_counts = incident_counts or {}
        scores = []
        
        for factor, value in metrics.items():
            incidents = incident_counts.get(factor, 0)
            score = self.score_factor(factor, value, incidents)
            scores.append(score)
        
        overall_score = self.evaluate(metrics)
        overall_grade = self._grade_from_score(overall_score)
        
        report = ReliabilityReport(
            report_id=str(uuid.uuid4()),
            scores=scores,
            overall_grade=overall_grade,
            overall_score=overall_score,
            mtbf=self.calculate_mtbf(),
            mttr=self.calculate_mttr(),
            sla_compliance=self.calculate_sla_compliance(),
        )
        
        self._reports.append(report)
        return report
    
    def get_reliability_trend(
        self,
        factor: ReliabilityFactor,
        window: int = 20,
    ) -> Dict[str, Any]:
        """Get reliability trend for a factor."""
        factor_scores = [s for s in self._scores if s.factor == factor][-window:]
        
        if not factor_scores:
            return {"trend": "unknown", "samples": 0}
        
        values = [s.value for s in factor_scores]
        
        if len(values) < 2:
            return {"trend": "stable", "samples": len(values)}
        
        first_half = values[:len(values)//2]
        second_half = values[len(values)//2:]
        
        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)
        
        if avg_second > avg_first * 1.01:
            trend = "improving"
        elif avg_second < avg_first * 0.99:
            trend = "degrading"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "samples": len(values),
            "current_avg": avg_second,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evaluator statistics."""
        by_grade = {}
        for s in self._scores:
            by_grade[s.grade.value] = by_grade.get(s.grade.value, 0) + 1
        
        return {
            "total_scores": len(self._scores),
            "total_reports": len(self._reports),
            "total_incidents": len(self._incident_log),
            "mtbf": self.calculate_mtbf(),
            "mttr": self.calculate_mttr(),
            "by_grade": by_grade,
        }
