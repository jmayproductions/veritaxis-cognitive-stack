"""
Self-Critique & Learning Loop (SCLL)
Confidence Calibrator

Calibrates confidence scores to match actual performance.

Confidence is an output, not a feeling. It can be wrong and must be corrected.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import math


class ConfidenceSignal(Enum):
    """Signals that contribute to confidence assessment."""
    MODEL_SELF_ASSESSMENT = "model_self_assessment"  # Model's own confidence
    CONSISTENCY_CHECK = "consistency_check"  # Multiple runs consistency
    CROSS_AGENT_AGREEMENT = "cross_agent_agreement"  # Agreement across agents
    HISTORICAL_ACCURACY = "historical_accuracy"  # Past performance
    USER_CORRECTION = "user_correction"  # User feedback


class CalibrationDirection(Enum):
    """Direction of confidence adjustment."""
    INCREASE = "increase"
    DECREASE = "decrease"
    MAINTAIN = "maintain"


@dataclass
class ConfidenceInput:
    """Input signal for confidence assessment."""
    signal_type: ConfidenceSignal
    value: float  # 0.0 to 1.0
    weight: float  # Importance weight
    evidence: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CalibrationRule:
    """Rule for confidence adjustment."""
    rule_id: str
    name: str
    description: str
    
    # Trigger conditions
    trigger: Callable[[Dict[str, Any]], bool]
    
    # Adjustment logic
    adjustment_calculator: Callable[[float, Dict[str, Any]], float]
    
    # Bounds
    min_adjustment: float = -0.5  # Max decrease
    max_adjustment: float = 0.5  # Max increase
    
    # Metadata
    priority: int = 0  # Higher = applied first
    enabled: bool = True


@dataclass
class ConfidenceAssessment:
    """Assessment of confidence level."""
    assessment_id: str
    output_id: str
    
    # Confidence scores
    raw_confidence: float  # Uncalibrated
    calibrated_confidence: float  # Calibrated
    
    # Signals used
    signals: List[ConfidenceInput]
    
    # Adjustments applied
    adjustments: List[Dict[str, Any]]
    
    # Reliability
    reliability_score: float  # How reliable is this confidence estimate
    uncertainty_factors: List[str]
    
    # Metadata
    assessed_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "assessment_id": self.assessment_id,
            "output_id": self.output_id,
            "raw_confidence": self.raw_confidence,
            "calibrated_confidence": self.calibrated_confidence,
            "adjustment": self.calibrated_confidence - self.raw_confidence,
            "reliability_score": self.reliability_score,
            "uncertainty_factors": self.uncertainty_factors,
            "signals_count": len(self.signals),
            "adjustments_count": len(self.adjustments),
            "assessed_at": self.assessed_at.isoformat(),
        }


@dataclass
class CalibrationHistory:
    """Historical confidence calibration data."""
    output_id: str
    predicted_confidence: float
    actual_correctness: bool
    error_magnitude: Optional[float] = None  # For regression tasks
    timestamp: datetime = field(default_factory=datetime.now)


class ConfidenceCalibrator:
    """
    Calibrates confidence scores to match actual performance.
    
    Uses multiple signals and historical data to adjust confidence.
    """
    
    def __init__(self):
        self._rules: List[CalibrationRule] = []
        self._assessments: List[ConfidenceAssessment] = []
        self._history: List[CalibrationHistory] = []
        self._counter = 0
        
        # Signal weights (default)
        self._signal_weights = {
            ConfidenceSignal.MODEL_SELF_ASSESSMENT: 0.3,
            ConfidenceSignal.CONSISTENCY_CHECK: 0.25,
            ConfidenceSignal.CROSS_AGENT_AGREEMENT: 0.2,
            ConfidenceSignal.HISTORICAL_ACCURACY: 0.15,
            ConfidenceSignal.USER_CORRECTION: 0.1,
        }
        
        # Register default rules
        self._register_default_rules()
    
    def _register_default_rules(self) -> None:
        """Register default calibration rules."""
        # Rule 1: Penalize overconfidence
        self.register_rule(CalibrationRule(
            rule_id="penalize_overconfidence",
            name="Penalize Historical Overconfidence",
            description="Reduce confidence if historically overconfident",
            trigger=lambda ctx: ctx.get("overconfidence_rate", 0) > 0.3,
            adjustment_calculator=lambda conf, ctx: -0.2 * ctx.get("overconfidence_rate", 0),
            min_adjustment=-0.3,
            max_adjustment=0.0,
            priority=10,
        ))
        
        # Rule 2: Boost underconfidence
        self.register_rule(CalibrationRule(
            rule_id="boost_underconfidence",
            name="Boost Historical Underconfidence",
            description="Increase confidence if historically underconfident",
            trigger=lambda ctx: ctx.get("underconfidence_rate", 0) > 0.3,
            adjustment_calculator=lambda conf, ctx: 0.15 * ctx.get("underconfidence_rate", 0),
            min_adjustment=0.0,
            max_adjustment=0.25,
            priority=10,
        ))
        
        # Rule 3: High variance penalty
        self.register_rule(CalibrationRule(
            rule_id="high_variance_penalty",
            name="Penalize High Variance",
            description="Reduce confidence if predictions are inconsistent",
            trigger=lambda ctx: ctx.get("prediction_variance", 0) > 0.2,
            adjustment_calculator=lambda conf, ctx: -0.3 * ctx.get("prediction_variance", 0),
            min_adjustment=-0.2,
            max_adjustment=0.0,
            priority=8,
        ))
        
        # Rule 4: Cross-agent agreement boost
        self.register_rule(CalibrationRule(
            rule_id="agreement_boost",
            name="Boost on Agreement",
            description="Increase confidence when multiple agents agree",
            trigger=lambda ctx: ctx.get("agent_agreement", 0) > 0.8,
            adjustment_calculator=lambda conf, ctx: 0.1 * (ctx.get("agent_agreement", 0) - 0.8),
            min_adjustment=0.0,
            max_adjustment=0.15,
            priority=5,
        ))
        
        # Rule 5: Novelty penalty
        self.register_rule(CalibrationRule(
            rule_id="novelty_penalty",
            name="Penalize Novel Situations",
            description="Reduce confidence in novel situations",
            trigger=lambda ctx: ctx.get("is_novel", False),
            adjustment_calculator=lambda conf, ctx: -0.15,
            min_adjustment=-0.2,
            max_adjustment=0.0,
            priority=7,
        ))
        
        # Rule 6: User correction weight
        self.register_rule(CalibrationRule(
            rule_id="user_correction_weight",
            name="Weight User Corrections",
            description="Adjust based on user correction frequency",
            trigger=lambda ctx: ctx.get("user_correction_rate", 0) > 0.1,
            adjustment_calculator=lambda conf, ctx: -0.4 * ctx.get("user_correction_rate", 0),
            min_adjustment=-0.3,
            max_adjustment=0.0,
            priority=9,
        ))
    
    def register_rule(self, rule: CalibrationRule) -> None:
        """Register a calibration rule."""
        self._rules.append(rule)
        # Sort by priority (descending)
        self._rules.sort(key=lambda r: r.priority, reverse=True)
    
    def set_signal_weight(self, signal: ConfidenceSignal, weight: float) -> None:
        """Set weight for a confidence signal."""
        if not 0.0 <= weight <= 1.0:
            raise ValueError("Weight must be between 0 and 1")
        self._signal_weights[signal] = weight
    
    def assess_confidence(
        self,
        output_id: str,
        raw_confidence: float,
        signals: List[ConfidenceInput],
        context: Optional[Dict[str, Any]] = None
    ) -> ConfidenceAssessment:
        """
        Assess and calibrate confidence for an output.
        
        Args:
            output_id: Output identifier
            raw_confidence: Uncalibrated confidence (0-1)
            signals: List of confidence signals
            context: Additional context for calibration
            
        Returns:
            Calibrated confidence assessment
        """
        if context is None:
            context = {}
        
        # Start with raw confidence
        calibrated = raw_confidence
        adjustments = []
        
        # Aggregate signals
        signal_values = {}
        for signal in signals:
            if signal.signal_type not in signal_values:
                signal_values[signal.signal_type] = []
            signal_values[signal.signal_type].append(signal.value)
        
        # Calculate weighted signal contribution
        context["signals"] = signal_values
        
        # Add historical context
        historical_ctx = self._get_historical_context()
        context.update(historical_ctx)
        
        # Apply calibration rules
        for rule in self._rules:
            if not rule.enabled:
                continue
            
            try:
                # Check if rule applies
                if rule.trigger(context):
                    # Calculate adjustment
                    adjustment = rule.adjustment_calculator(calibrated, context)
                    
                    # Bound adjustment
                    adjustment = max(rule.min_adjustment, min(rule.max_adjustment, adjustment))
                    
                    # Apply adjustment
                    calibrated += adjustment
                    
                    # Ensure confidence stays in [0, 1]
                    calibrated = max(0.0, min(1.0, calibrated))
                    
                    adjustments.append({
                        "rule_id": rule.rule_id,
                        "rule_name": rule.name,
                        "adjustment": adjustment,
                        "confidence_after": calibrated,
                    })
            
            except Exception as e:
                print(f"Error applying rule {rule.rule_id}: {e}")
        
        # Calculate reliability score
        reliability_score = self._calculate_reliability(signals, context)
        
        # Identify uncertainty factors
        uncertainty_factors = self._identify_uncertainty_factors(context)
        
        # Create assessment
        self._counter += 1
        assessment = ConfidenceAssessment(
            assessment_id=f"CONF_{self._counter:08d}",
            output_id=output_id,
            raw_confidence=raw_confidence,
            calibrated_confidence=calibrated,
            signals=signals,
            adjustments=adjustments,
            reliability_score=reliability_score,
            uncertainty_factors=uncertainty_factors,
        )
        
        self._assessments.append(assessment)
        
        return assessment
    
    def _get_historical_context(self) -> Dict[str, Any]:
        """Get context from historical calibration data."""
        if not self._history:
            return {}
        
        # Calculate overconfidence rate
        overconfident = sum(
            1 for h in self._history 
            if h.predicted_confidence > 0.7 and not h.actual_correctness
        )
        overconfidence_rate = overconfident / len(self._history)
        
        # Calculate underconfidence rate
        underconfident = sum(
            1 for h in self._history
            if h.predicted_confidence < 0.5 and h.actual_correctness
        )
        underconfidence_rate = underconfident / len(self._history)
        
        # Calculate accuracy by confidence bucket
        bucket_accuracy = {}
        buckets = [(0.0, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 0.9), (0.9, 1.0)]
        
        for low, high in buckets:
            bucket_items = [
                h for h in self._history 
                if low <= h.predicted_confidence < high
            ]
            if bucket_items:
                accuracy = sum(1 for h in bucket_items if h.actual_correctness) / len(bucket_items)
                bucket_accuracy[f"{low}-{high}"] = accuracy
        
        return {
            "overconfidence_rate": overconfidence_rate,
            "underconfidence_rate": underconfidence_rate,
            "bucket_accuracy": bucket_accuracy,
            "history_size": len(self._history),
        }
    
    def _calculate_reliability(
        self,
        signals: List[ConfidenceInput],
        context: Dict[str, Any]
    ) -> float:
        """Calculate reliability of confidence assessment."""
        if not signals:
            return 0.3  # Low reliability without signals
        
        # Factors that increase reliability
        reliability = 0.5  # Base
        
        # More signals = more reliable
        signal_bonus = min(0.2, len(signals) * 0.05)
        reliability += signal_bonus
        
        # Historical data increases reliability
        if context.get("history_size", 0) > 10:
            history_bonus = min(0.15, context["history_size"] / 1000)
            reliability += history_bonus
        
        # Low variance increases reliability
        variance = context.get("prediction_variance", 0.5)
        variance_bonus = (1.0 - variance) * 0.15
        reliability += variance_bonus
        
        return min(1.0, reliability)
    
    def _identify_uncertainty_factors(self, context: Dict[str, Any]) -> List[str]:
        """Identify factors that increase uncertainty."""
        factors = []
        
        if context.get("is_novel", False):
            factors.append("Novel situation")
        
        if context.get("prediction_variance", 0) > 0.3:
            factors.append("High prediction variance")
        
        if context.get("history_size", 0) < 5:
            factors.append("Limited historical data")
        
        if context.get("agent_agreement", 1.0) < 0.6:
            factors.append("Low agent agreement")
        
        if context.get("user_correction_rate", 0) > 0.2:
            factors.append("Frequent user corrections")
        
        return factors
    
    def record_outcome(
        self,
        output_id: str,
        predicted_confidence: float,
        actual_correctness: bool,
        error_magnitude: Optional[float] = None
    ) -> None:
        """
        Record actual outcome for calibration learning.
        
        Args:
            output_id: Output identifier
            predicted_confidence: Confidence that was predicted
            actual_correctness: Whether output was actually correct
            error_magnitude: For regression, magnitude of error
        """
        self._history.append(CalibrationHistory(
            output_id=output_id,
            predicted_confidence=predicted_confidence,
            actual_correctness=actual_correctness,
            error_magnitude=error_magnitude,
        ))
    
    def get_calibration_curve(self, num_buckets: int = 10) -> Dict[str, Any]:
        """
        Get calibration curve data.
        
        Perfect calibration: predicted confidence matches actual accuracy.
        
        Returns:
            Dictionary with bucket data
        """
        if not self._history:
            return {"error": "No historical data"}
        
        # Create buckets
        buckets = defaultdict(list)
        bucket_size = 1.0 / num_buckets
        
        for hist in self._history:
            bucket = min(int(hist.predicted_confidence / bucket_size), num_buckets - 1)
            buckets[bucket].append(hist.actual_correctness)
        
        # Calculate accuracy per bucket
        curve_data = []
        for i in range(num_buckets):
            if i in buckets:
                accuracy = sum(buckets[i]) / len(buckets[i])
                count = len(buckets[i])
            else:
                accuracy = None
                count = 0
            
            curve_data.append({
                "bucket": i,
                "predicted_confidence": (i + 0.5) * bucket_size,
                "actual_accuracy": accuracy,
                "count": count,
            })
        
        # Calculate calibration error (mean absolute error)
        calibration_error = 0.0
        total_items = 0
        
        for data in curve_data:
            if data["actual_accuracy"] is not None:
                error = abs(data["predicted_confidence"] - data["actual_accuracy"])
                calibration_error += error * data["count"]
                total_items += data["count"]
        
        if total_items > 0:
            calibration_error /= total_items
        
        return {
            "curve": curve_data,
            "calibration_error": calibration_error,
            "is_well_calibrated": calibration_error < 0.1,
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get calibration statistics."""
        if not self._assessments:
            return {"total_assessments": 0}
        
        # Average adjustments
        adjustments = [
            a.calibrated_confidence - a.raw_confidence 
            for a in self._assessments
        ]
        
        avg_adjustment = sum(adjustments) / len(adjustments)
        
        # Count by direction
        increases = sum(1 for adj in adjustments if adj > 0.05)
        decreases = sum(1 for adj in adjustments if adj < -0.05)
        maintains = len(adjustments) - increases - decreases
        
        # Average reliability
        avg_reliability = sum(a.reliability_score for a in self._assessments) / len(self._assessments)
        
        return {
            "total_assessments": len(self._assessments),
            "average_adjustment": avg_adjustment,
            "adjustments_increasing": increases,
            "adjustments_decreasing": decreases,
            "adjustments_maintaining": maintains,
            "average_reliability": avg_reliability,
            "history_size": len(self._history),
        }
    
    def generate_calibration_report(self) -> str:
        """Generate calibration report."""
        stats = self.get_statistics()
        
        lines = [
            "CONFIDENCE CALIBRATION REPORT",
            "=" * 80,
            f"Total Assessments: {stats.get('total_assessments', 0)}",
            f"Historical Outcomes: {stats.get('history_size', 0)}",
            "",
            "Adjustment Statistics:",
            f"  Average Adjustment: {stats.get('average_adjustment', 0):+.3f}",
            f"  Increases: {stats.get('adjustments_increasing', 0)}",
            f"  Decreases: {stats.get('adjustments_decreasing', 0)}",
            f"  Maintained: {stats.get('adjustments_maintaining', 0)}",
            "",
            f"Average Reliability: {stats.get('average_reliability', 0):.2f}",
        ]
        
        # Calibration curve
        if self._history:
            curve = self.get_calibration_curve()
            lines.extend([
                "",
                "Calibration Curve:",
                f"  Calibration Error: {curve['calibration_error']:.3f}",
                f"  Well Calibrated: {'Yes' if curve['is_well_calibrated'] else 'No'}",
            ])
        
        # Recent assessments
        if self._assessments:
            lines.extend([
                "",
                "Recent Assessments:",
                "-" * 80,
            ])
            
            for assessment in self._assessments[-5:]:
                adjustment = assessment.calibrated_confidence - assessment.raw_confidence
                lines.extend([
                    f"{assessment.assessment_id}:",
                    f"  Raw: {assessment.raw_confidence:.2f} → Calibrated: {assessment.calibrated_confidence:.2f} ({adjustment:+.2f})",
                    f"  Reliability: {assessment.reliability_score:.2f}",
                    f"  Adjustments Applied: {len(assessment.adjustments)}",
                ])
                
                if assessment.uncertainty_factors:
                    lines.append(f"  Uncertainty: {', '.join(assessment.uncertainty_factors)}")
                
                lines.append("")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    calibrator = ConfidenceCalibrator()
    
    # Create confidence signals
    signals = [
        ConfidenceInput(
            signal_type=ConfidenceSignal.MODEL_SELF_ASSESSMENT,
            value=0.85,
            weight=0.3,
            evidence="Model internal confidence",
        ),
        ConfidenceInput(
            signal_type=ConfidenceSignal.CONSISTENCY_CHECK,
            value=0.75,
            weight=0.25,
            evidence="3 runs with 75% agreement",
        ),
    ]
    
    # Assess confidence
    assessment = calibrator.assess_confidence(
        output_id="output_001",
        raw_confidence=0.85,
        signals=signals,
        context={
            "is_novel": True,
            "prediction_variance": 0.15,
        }
    )
    
    print(f"Raw Confidence: {assessment.raw_confidence:.2f}")
    print(f"Calibrated Confidence: {assessment.calibrated_confidence:.2f}")
    print(f"Adjustment: {assessment.calibrated_confidence - assessment.raw_confidence:+.2f}")
    print(f"Reliability: {assessment.reliability_score:.2f}")
    
    if assessment.adjustments:
        print("\nAdjustments Applied:")
        for adj in assessment.adjustments:
            print(f"  - {adj['rule_name']}: {adj['adjustment']:+.2f}")
    
    # Record some outcomes for calibration learning
    calibrator.record_outcome("output_001", 0.85, False)  # Was wrong
    calibrator.record_outcome("output_002", 0.65, True)   # Was right
    calibrator.record_outcome("output_003", 0.90, False)  # Was wrong
    
    # Generate report
    print("\n" + calibrator.generate_calibration_report())
