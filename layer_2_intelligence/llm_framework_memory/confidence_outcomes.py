"""
ConfidenceOutcomes - Did Confidence Match Reality?
===================================================

This is where S-tier systems are born.
Tracks predicted confidence vs observed outcomes.
Enables calibration analysis and overconfidence detection.

HARDENING (Phase 3):
- Timestamp normalization for cross-timezone queries (MEM-009)
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timezone
from enum import Enum
import statistics


class ObservedOutcome(Enum):
    """What actually happened."""
    CORRECT = "correct"
    INCORRECT = "incorrect"
    PARTIALLY_CORRECT = "partially_correct"
    UNKNOWN = "unknown"
    PENDING = "pending"


@dataclass
class ConfidenceOutcome:
    """A confidence-to-outcome pair."""
    outcome_id: str
    decision_id: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # Predicted
    predicted_confidence: float = 0.0
    confidence_components: Dict[str, float] = field(default_factory=dict)
    
    # Observed
    observed_outcome: ObservedOutcome = ObservedOutcome.PENDING
    verification_timestamp: Optional[datetime] = None
    verification_source: str = ""  # "human", "automated", "external"
    
    # Context
    domain: str = ""
    mode: str = "default"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "outcome_id": self.outcome_id,
            "decision_id": self.decision_id,
            "predicted_confidence": self.predicted_confidence,
            "observed_outcome": self.observed_outcome.value,
            "domain": self.domain,
            "mode": self.mode,
        }
    
    @property
    def time_to_verification(self) -> Optional[float]:
        """Seconds from prediction to verification."""
        if self.verification_timestamp:
            # MEM-009: Normalize both timestamps to UTC for proper comparison
            ts = self.timestamp if self.timestamp.tzinfo else self.timestamp.replace(tzinfo=timezone.utc)
            vts = self.verification_timestamp if self.verification_timestamp.tzinfo else self.verification_timestamp.replace(tzinfo=timezone.utc)
            return (vts - ts).total_seconds()
        return None
    
    @property
    def was_correct(self) -> bool:
        return self.observed_outcome == ObservedOutcome.CORRECT
    
    @property
    def was_incorrect(self) -> bool:
        return self.observed_outcome == ObservedOutcome.INCORRECT
    
    @property
    def confidence_error(self) -> Optional[float]:
        """Difference between predicted and actual (1.0 for correct, 0.0 for incorrect)."""
        if self.observed_outcome == ObservedOutcome.CORRECT:
            return self.predicted_confidence - 1.0
        elif self.observed_outcome == ObservedOutcome.INCORRECT:
            return self.predicted_confidence - 0.0
        elif self.observed_outcome == ObservedOutcome.PARTIALLY_CORRECT:
            return self.predicted_confidence - 0.5
        return None


@dataclass
class CalibrationBucket:
    """Calibration data for a confidence range."""
    confidence_min: float
    confidence_max: float
    total_predictions: int = 0
    correct_predictions: int = 0
    
    @property
    def accuracy(self) -> float:
        if self.total_predictions == 0:
            return 0.0
        return self.correct_predictions / self.total_predictions
    
    @property
    def expected_accuracy(self) -> float:
        return (self.confidence_min + self.confidence_max) / 2
    
    @property
    def calibration_error(self) -> float:
        """Positive = overconfident, Negative = underconfident."""
        return self.expected_accuracy - self.accuracy


@dataclass
class CalibrationReport:
    """Calibration analysis report."""
    total_outcomes: int = 0
    verified_outcomes: int = 0
    
    # Overall metrics
    accuracy: float = 0.0
    mean_confidence: float = 0.0
    calibration_error: float = 0.0  # Expected Calibration Error
    overconfidence_score: float = 0.0
    
    # Buckets
    buckets: List[CalibrationBucket] = field(default_factory=list)
    
    # Domain breakdown
    domain_calibration: Dict[str, float] = field(default_factory=dict)
    mode_calibration: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_outcomes": self.total_outcomes,
            "verified_outcomes": self.verified_outcomes,
            "accuracy": self.accuracy,
            "mean_confidence": self.mean_confidence,
            "calibration_error": self.calibration_error,
            "overconfidence_score": self.overconfidence_score,
            "domain_calibration": self.domain_calibration,
        }


class ConfidenceOutcomeStore:
    """
    Stores confidence-outcome pairs and enables calibration analysis.
    
    Answers:
    - "Are we overconfident in this domain?"
    - "Which modes lie the most?"
    - "Where should confidence floors increase?"
    """
    
    def __init__(self, max_records: int = 100000):
        self.max_records = max_records
        self._outcomes: Dict[str, ConfidenceOutcome] = {}
        self._by_domain: Dict[str, List[str]] = {}
        self._by_mode: Dict[str, List[str]] = {}
        self._outcome_counter = 0
    
    def _next_id(self) -> str:
        self._outcome_counter += 1
        return f"OUT_{self._outcome_counter:08d}"
    
    def record(
        self,
        decision_id: str,
        predicted_confidence: float,
        domain: str = "",
        mode: str = "default",
        confidence_components: Optional[Dict[str, float]] = None,
    ) -> ConfidenceOutcome:
        """Record a confidence prediction."""
        outcome_id = self._next_id()
        
        outcome = ConfidenceOutcome(
            outcome_id=outcome_id,
            decision_id=decision_id,
            predicted_confidence=predicted_confidence,
            confidence_components=confidence_components or {},
            domain=domain,
            mode=mode,
        )
        
        self._outcomes[outcome_id] = outcome
        
        # Index
        if domain:
            if domain not in self._by_domain:
                self._by_domain[domain] = []
            self._by_domain[domain].append(outcome_id)
        
        if mode not in self._by_mode:
            self._by_mode[mode] = []
        self._by_mode[mode].append(outcome_id)
        
        return outcome
    
    def verify(
        self,
        outcome_id: str,
        observed: ObservedOutcome,
        source: str = "system"
    ) -> bool:
        """Record the observed outcome."""
        if outcome_id not in self._outcomes:
            return False
        
        outcome = self._outcomes[outcome_id]
        outcome.observed_outcome = observed
        # MEM-009: Always use UTC timezone for consistency
        outcome.verification_timestamp = datetime.now(timezone.utc)
        outcome.verification_source = source
        return True
    
    def verify_by_decision(
        self,
        decision_id: str,
        observed: ObservedOutcome,
        source: str = "system"
    ) -> int:
        """Verify all outcomes for a decision."""
        count = 0
        for outcome in self._outcomes.values():
            if outcome.decision_id == decision_id:
                outcome.observed_outcome = observed
                # MEM-009: Always use UTC timezone for consistency
                outcome.verification_timestamp = datetime.now(timezone.utc)
                outcome.verification_source = source
                count += 1
        return count
    
    def get_calibration_report(
        self,
        domain: Optional[str] = None,
        mode: Optional[str] = None,
        num_buckets: int = 10
    ) -> CalibrationReport:
        """Generate calibration report."""
        # Filter outcomes
        outcomes = list(self._outcomes.values())
        if domain:
            outcomes = [o for o in outcomes if o.domain == domain]
        if mode:
            outcomes = [o for o in outcomes if o.mode == mode]
        
        # Only verified outcomes
        verified = [o for o in outcomes if o.observed_outcome != ObservedOutcome.PENDING]
        
        if not verified:
            return CalibrationReport(total_outcomes=len(outcomes))
        
        # Build buckets
        bucket_size = 1.0 / num_buckets
        buckets = []
        for i in range(num_buckets):
            bucket_min = i * bucket_size
            bucket_max = (i + 1) * bucket_size
            bucket = CalibrationBucket(confidence_min=bucket_min, confidence_max=bucket_max)
            
            for o in verified:
                if bucket_min <= o.predicted_confidence < bucket_max:
                    bucket.total_predictions += 1
                    if o.was_correct:
                        bucket.correct_predictions += 1
            
            buckets.append(bucket)
        
        # Calculate metrics
        correct = sum(1 for o in verified if o.was_correct)
        accuracy = correct / len(verified) if verified else 0.0
        mean_conf = statistics.mean(o.predicted_confidence for o in verified)
        
        # Expected Calibration Error
        ece = sum(
            b.total_predictions * abs(b.calibration_error)
            for b in buckets
        ) / len(verified) if verified else 0.0
        
        # Overconfidence score
        overconfident = [o for o in verified if o.predicted_confidence > 0.7 and o.was_incorrect]
        overconfidence_score = len(overconfident) / len(verified) if verified else 0.0
        
        # Domain breakdown
        domain_cal = self._domain_calibration(verified)
        mode_cal = self._mode_calibration(verified)
        
        return CalibrationReport(
            total_outcomes=len(outcomes),
            verified_outcomes=len(verified),
            accuracy=accuracy,
            mean_confidence=mean_conf,
            calibration_error=ece,
            overconfidence_score=overconfidence_score,
            buckets=buckets,
            domain_calibration=domain_cal,
            mode_calibration=mode_cal,
        )
    
    def confidence_bias(self, domain: str) -> float:
        """Get confidence bias for a domain (positive = overconfident)."""
        outcomes = [
            self._outcomes[oid] for oid in self._by_domain.get(domain, [])
            if oid in self._outcomes
        ]
        verified = [o for o in outcomes if o.observed_outcome != ObservedOutcome.PENDING]
        
        if not verified:
            return 0.0
        
        errors = [o.confidence_error for o in verified if o.confidence_error is not None]
        return statistics.mean(errors) if errors else 0.0
    
    def overconfidence_domains(self, threshold: float = 0.1) -> List[Tuple[str, float]]:
        """Get domains where system is overconfident."""
        result = []
        for domain in self._by_domain:
            bias = self.confidence_bias(domain)
            if bias > threshold:
                result.append((domain, bias))
        return sorted(result, key=lambda x: x[1], reverse=True)
    
    def count(self) -> int:
        return len(self._outcomes)
    
    def _domain_calibration(self, outcomes: List[ConfidenceOutcome]) -> Dict[str, float]:
        by_domain: Dict[str, List[ConfidenceOutcome]] = {}
        for o in outcomes:
            if o.domain:
                if o.domain not in by_domain:
                    by_domain[o.domain] = []
                by_domain[o.domain].append(o)
        
        return {
            domain: self._calc_calibration_error(os)
            for domain, os in by_domain.items()
        }
    
    def _mode_calibration(self, outcomes: List[ConfidenceOutcome]) -> Dict[str, float]:
        by_mode: Dict[str, List[ConfidenceOutcome]] = {}
        for o in outcomes:
            if o.mode not in by_mode:
                by_mode[o.mode] = []
            by_mode[o.mode].append(o)
        
        return {
            mode: self._calc_calibration_error(os)
            for mode, os in by_mode.items()
        }
    
    def _calc_calibration_error(self, outcomes: List[ConfidenceOutcome]) -> float:
        if not outcomes:
            return 0.0
        errors = [o.confidence_error for o in outcomes if o.confidence_error is not None]
        return statistics.mean(errors) if errors else 0.0


def create_outcome_store(max_records: int = 100000) -> ConfidenceOutcomeStore:
    """Factory function."""
    return ConfidenceOutcomeStore(max_records=max_records)
