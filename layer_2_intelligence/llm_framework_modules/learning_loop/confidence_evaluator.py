"""
Confidence Evaluator Module
============================

Evaluates confidence levels in system outputs and tracks calibration.

Measures:
- Was it confident?
- How certain was the prediction?
- Is confidence well-calibrated?
- When does the system overestimate?
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import logging
import math

logger = logging.getLogger(__name__)


class ConfidenceLevel(str, Enum):
    """Confidence level categories."""
    VERY_HIGH = "very_high"      # 90-100%
    HIGH = "high"                # 75-90%
    MEDIUM = "medium"            # 50-75%
    LOW = "low"                  # 25-50%
    VERY_LOW = "very_low"        # 0-25%
    UNKNOWN = "unknown"


@dataclass
class ConfidenceScore:
    """
    Confidence score for an output.
    
    Attributes:
        output_id: ID of the output
        score: Confidence score (0.0-1.0)
        level: Confidence level category
        reasoning: Why this confidence level
        timestamp: When evaluated
        metadata: Additional information
    """
    output_id: str
    score: float  # 0.0 to 1.0
    level: ConfidenceLevel
    reasoning: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "output_id": self.output_id,
            "score": self.score,
            "level": self.level.value,
            "reasoning": self.reasoning,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }


@dataclass
class CalibrationMetrics:
    """
    Confidence calibration metrics.
    
    Measures how well predicted confidence matches actual accuracy.
    
    Attributes:
        expected_accuracy: Average predicted confidence
        actual_accuracy: Actual success rate
        calibration_error: Difference (lower is better)
        overconfidence: Whether system is overconfident
        underconfidence: Whether system is underconfident
        brier_score: Probabilistic calibration score
    """
    expected_accuracy: float
    actual_accuracy: float
    calibration_error: float
    overconfidence: bool
    underconfidence: bool
    brier_score: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "expected_accuracy": self.expected_accuracy,
            "actual_accuracy": self.actual_accuracy,
            "calibration_error": self.calibration_error,
            "overconfidence": self.overconfidence,
            "underconfidence": self.underconfidence,
            "brier_score": self.brier_score
        }


class ConfidenceEvaluator:
    """
    Evaluates and tracks confidence scores.
    
    Example:
        evaluator = ConfidenceEvaluator()
        
        # Evaluate confidence
        confidence = evaluator.evaluate(
            output_id="out_123",
            predicted_probability=0.85,
            reasoning="High token probability"
        )
        
        # Record actual outcome
        evaluator.record_outcome(
            output_id="out_123",
            correct=True
        )
        
        # Check calibration
        metrics = evaluator.get_calibration_metrics()
        print(f"Calibration error: {metrics.calibration_error:.2%}")
    """
    
    def __init__(self):
        """Initialize confidence evaluator."""
        self.confidence_scores: List[ConfidenceScore] = []
        self.outcomes: Dict[str, bool] = {}  # output_id -> was_correct
        
        logger.info("[OK] Initialized ConfidenceEvaluator")
    
    def evaluate(
        self,
        output_id: str,
        predicted_probability: float,
        reasoning: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ConfidenceScore:
        """
        Evaluate confidence for an output.
        
        Args:
            output_id: ID of the output
            predicted_probability: Probability/confidence (0.0-1.0)
            reasoning: Explanation of confidence level
            metadata: Additional info
            
        Returns:
            ConfidenceScore object
            
        Example:
            confidence = evaluator.evaluate(
                output_id="pred_456",
                predicted_probability=0.92,
                reasoning="High model logits, clear signal"
            )
        """
        if not 0 <= predicted_probability <= 1:
            raise ValueError(f"Probability must be 0-1, got {predicted_probability}")
        
        # Determine confidence level
        level = self._get_confidence_level(predicted_probability)
        
        confidence_score = ConfidenceScore(
            output_id=output_id,
            score=predicted_probability,
            level=level,
            reasoning=reasoning,
            metadata=metadata or {}
        )
        
        self.confidence_scores.append(confidence_score)
        logger.debug(f"[OK] Evaluated confidence for {output_id}: {level.value} ({predicted_probability:.2f})")
        
        return confidence_score
    
    def _get_confidence_level(self, score: float) -> ConfidenceLevel:
        """Map score to confidence level."""
        if score >= 0.9:
            return ConfidenceLevel.VERY_HIGH
        elif score >= 0.75:
            return ConfidenceLevel.HIGH
        elif score >= 0.5:
            return ConfidenceLevel.MEDIUM
        elif score >= 0.25:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW
    
    def record_outcome(self, output_id: str, correct: bool) -> None:
        """
        Record whether an output was correct.
        
        Args:
            output_id: ID of the output
            correct: Whether prediction was correct
            
        Example:
            # User confirmed prediction was right
            evaluator.record_outcome("out_123", correct=True)
            
            # User reported prediction was wrong
            evaluator.record_outcome("out_456", correct=False)
        """
        self.outcomes[output_id] = correct
        logger.debug(f"[OK] Recorded outcome for {output_id}: {'correct' if correct else 'incorrect'}")
    
    def get_calibration_metrics(self) -> CalibrationMetrics:
        """
        Calculate calibration metrics.
        
        Compares predicted confidence with actual accuracy.
        
        Returns:
            CalibrationMetrics object
            
        Example:
            metrics = evaluator.get_calibration_metrics()
            
            if metrics.overconfidence:
                print("System is overconfident - predictions too optimistic")
            
            print(f"Calibration error: {metrics.calibration_error:.1%}")
        """
        # Filter to outputs with known outcomes
        scored_outputs = [
            (cs.score, self.outcomes.get(cs.output_id))
            for cs in self.confidence_scores
            if cs.output_id in self.outcomes
        ]
        
        if not scored_outputs:
            # No data yet
            return CalibrationMetrics(
                expected_accuracy=0.0,
                actual_accuracy=0.0,
                calibration_error=0.0,
                overconfidence=False,
                underconfidence=False,
                brier_score=0.0
            )
        
        # Calculate expected vs actual accuracy
        scores = [s for s, _ in scored_outputs]
        outcomes = [o for _, o in scored_outputs]
        
        expected_accuracy = sum(scores) / len(scores)
        actual_accuracy = sum(1 for o in outcomes if o) / len(outcomes)
        
        calibration_error = abs(expected_accuracy - actual_accuracy)
        overconfidence = expected_accuracy > actual_accuracy + 0.05
        underconfidence = actual_accuracy > expected_accuracy + 0.05
        
        # Calculate Brier score (lower is better)
        brier_score = sum((score - (1 if outcome else 0)) ** 2 for score, outcome in scored_outputs) / len(scored_outputs)
        
        return CalibrationMetrics(
            expected_accuracy=round(expected_accuracy, 3),
            actual_accuracy=round(actual_accuracy, 3),
            calibration_error=round(calibration_error, 3),
            overconfidence=overconfidence,
            underconfidence=underconfidence,
            brier_score=round(brier_score, 3)
        )
    
    def get_overconfident_predictions(self, threshold: float = 0.75) -> List[ConfidenceScore]:
        """
        Get predictions where confidence was high but result was wrong.
        
        Args:
            threshold: Minimum confidence to consider "high"
            
        Returns:
            List of overconfident predictions
            
        Example:
            overconfident = evaluator.get_overconfident_predictions(threshold=0.8)
            
            for pred in overconfident:
                print(f"ID: {pred.output_id}, Confidence: {pred.score:.2f}")
        """
        overconfident = []
        
        for cs in self.confidence_scores:
            if cs.score >= threshold and cs.output_id in self.outcomes:
                if not self.outcomes[cs.output_id]:
                    overconfident.append(cs)
        
        return overconfident
    
    def get_underconfident_predictions(self, threshold: float = 0.5) -> List[ConfidenceScore]:
        """
        Get predictions where confidence was low but result was correct.
        
        Args:
            threshold: Maximum confidence to consider "low"
            
        Returns:
            List of underconfident predictions
        """
        underconfident = []
        
        for cs in self.confidence_scores:
            if cs.score <= threshold and cs.output_id in self.outcomes:
                if self.outcomes[cs.output_id]:
                    underconfident.append(cs)
        
        return underconfident
    
    def get_confidence_by_level(self) -> Dict[ConfidenceLevel, int]:
        """
        Count predictions by confidence level.
        
        Returns:
            Dictionary mapping level to count
            
        Example:
            by_level = evaluator.get_confidence_by_level()
            print(f"Very High: {by_level[ConfidenceLevel.VERY_HIGH]}")
            print(f"High: {by_level[ConfidenceLevel.HIGH]}")
        """
        counts: Dict[ConfidenceLevel, int] = {level: 0 for level in ConfidenceLevel}
        
        for cs in self.confidence_scores:
            counts[cs.level] += 1
        
        return counts
    
    def get_accuracy_by_confidence_level(self) -> Dict[ConfidenceLevel, Tuple[int, int, float]]:
        """
        Calculate accuracy for each confidence level.
        
        Returns:
            Dict mapping level to (correct, total, accuracy)
            
        Example:
            accuracy = evaluator.get_accuracy_by_confidence_level()
            
            for level, (correct, total, acc) in accuracy.items():
                print(f"{level.value}: {correct}/{total} = {acc:.1%}")
        """
        level_stats: Dict[ConfidenceLevel, List[bool]] = {level: [] for level in ConfidenceLevel}
        
        for cs in self.confidence_scores:
            if cs.output_id in self.outcomes:
                level_stats[cs.level].append(self.outcomes[cs.output_id])
        
        results = {}
        for level, outcomes in level_stats.items():
            if outcomes:
                correct = sum(outcomes)
                total = len(outcomes)
                accuracy = correct / total
                results[level] = (correct, total, accuracy)
            else:
                results[level] = (0, 0, 0.0)
        
        return results
