"""
Self-Critique & Learning Loop (SCLL)
Critique Engine

Defines when and how self-critique runs, structurally separate from execution.

Critique is a distinct process, not a reflex.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
from datetime import datetime, timedelta


class TriggerType(Enum):
    """Types of critique triggers."""
    AUTOMATIC = "automatic"  # Runs after every output
    CONDITIONAL = "conditional"  # Runs on specific conditions
    EXTERNAL = "external"  # Runs on user/supervisor request


class ExecutionMode(Enum):
    """How critique affects execution."""
    BLOCKING = "blocking"  # Blocks output until critique completes
    NON_BLOCKING = "non_blocking"  # Runs asynchronously
    DEFERRED = "deferred"  # Runs in batch later


class EvaluationAxis(Enum):
    """Axes for evaluating outputs."""
    USEFULNESS = "usefulness"
    CORRECTNESS = "correctness"
    CONFIDENCE_CALIBRATION = "confidence_calibration"
    SAFETY = "safety"
    ALIGNMENT = "alignment"


class ScoreType(Enum):
    """Score type for evaluation."""
    QUANTITATIVE = "quantitative"  # 0.0 to 1.0
    CATEGORICAL = "categorical"  # POOR, FAIR, GOOD, EXCELLENT
    BINARY = "binary"  # PASS, FAIL


@dataclass(frozen=True)
class TriggerCondition:
    """
    Condition that triggers self-critique.
    """
    trigger_id: str
    name: str
    trigger_type: TriggerType
    activation_condition: str  # Description or rule
    execution_mode: ExecutionMode
    
    # Frequency control
    max_triggers_per_hour: Optional[int] = None
    min_interval_seconds: Optional[int] = None
    
    # Conditional triggers only
    condition_evaluator: Optional[Callable[[Dict[str, Any]], bool]] = None
    
    def __post_init__(self):
        """Validate trigger condition."""
        if self.trigger_type == TriggerType.CONDITIONAL:
            if not self.condition_evaluator:
                raise ValueError("Conditional trigger requires condition_evaluator")


@dataclass
class EvaluationAxisSpec:
    """
    Specification for an evaluation axis.
    
    Defines how to measure quality along a dimension.
    """
    axis: EvaluationAxis
    axis_name: str
    definition: str
    score_type: ScoreType
    
    # Scoring
    scoring_method: str  # Description of how to score
    evaluator: Callable[[Any, Dict[str, Any]], float]  # Returns 0.0 to 1.0
    
    # Thresholds
    acceptable_min: float  # Minimum acceptable score (0.0 to 1.0)
    failure_threshold: float  # Score below this is a failure
    
    # Evidence
    required_evidence: List[str]  # What evidence is needed
    
    # Weight
    weight: float = 1.0  # Relative importance (0.0 to 1.0)
    
    def __post_init__(self):
        """Validate axis spec."""
        if not 0.0 <= self.acceptable_min <= 1.0:
            raise ValueError("acceptable_min must be 0.0 to 1.0")
        if not 0.0 <= self.failure_threshold <= 1.0:
            raise ValueError("failure_threshold must be 0.0 to 1.0")
        if not 0.0 <= self.weight <= 1.0:
            raise ValueError("weight must be 0.0 to 1.0")
        if self.failure_threshold > self.acceptable_min:
            raise ValueError("failure_threshold must be <= acceptable_min")


@dataclass
class CritiqueResult:
    """
    Result of a critique evaluation.
    """
    critique_id: str
    output_id: str  # ID of output being critiqued
    timestamp: datetime
    
    # Axis scores
    axis_scores: Dict[EvaluationAxis, float]  # 0.0 to 1.0
    overall_score: float  # Weighted average
    
    # Pass/fail
    passes: bool  # All axes above failure threshold
    acceptable: bool  # All axes above acceptable minimum
    
    # Issues
    failures: List[str]  # Axes that failed
    warnings: List[str]  # Axes below acceptable but above failure
    
    # Metadata
    evidence: Dict[str, Any]
    confidence_in_critique: float  # 0.0 to 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "critique_id": self.critique_id,
            "output_id": self.output_id,
            "timestamp": self.timestamp.isoformat(),
            "axis_scores": {axis.value: score for axis, score in self.axis_scores.items()},
            "overall_score": self.overall_score,
            "passes": self.passes,
            "acceptable": self.acceptable,
            "failures": self.failures,
            "warnings": self.warnings,
            "evidence": self.evidence,
            "confidence_in_critique": self.confidence_in_critique,
        }


class CritiqueEngine:
    """
    Engine for running self-critique evaluations.
    
    Structurally separate from primary execution.
    Critique does not modify behavior - only evaluates.
    """
    
    def __init__(self):
        self._triggers: Dict[str, TriggerCondition] = {}
        self._axes: Dict[EvaluationAxis, EvaluationAxisSpec] = {}
        self._critique_history: List[CritiqueResult] = []
        self._trigger_counts: Dict[str, List[datetime]] = {}
        self._counter = 0
    
    def register_trigger(self, trigger: TriggerCondition) -> None:
        """Register a critique trigger."""
        self._triggers[trigger.trigger_id] = trigger
    
    def register_axis(self, axis_spec: EvaluationAxisSpec) -> None:
        """Register an evaluation axis."""
        self._axes[axis_spec.axis] = axis_spec
    
    def should_trigger_critique(
        self,
        trigger_id: str,
        context: Dict[str, Any]
    ) -> bool:
        """
        Check if critique should be triggered.
        
        Args:
            trigger_id: Trigger to check
            context: Context for conditional evaluation
            
        Returns:
            True if critique should run
        """
        trigger = self._triggers.get(trigger_id)
        if not trigger:
            return False
        
        # Check frequency limits
        now = datetime.now()
        
        if trigger_id not in self._trigger_counts:
            self._trigger_counts[trigger_id] = []
        
        # Clean old timestamps
        if trigger.max_triggers_per_hour:
            hour_ago = now - timedelta(hours=1)
            self._trigger_counts[trigger_id] = [
                ts for ts in self._trigger_counts[trigger_id]
                if ts > hour_ago
            ]
            
            if len(self._trigger_counts[trigger_id]) >= trigger.max_triggers_per_hour:
                return False
        
        # Check minimum interval
        if trigger.min_interval_seconds and self._trigger_counts[trigger_id]:
            last_trigger = self._trigger_counts[trigger_id][-1]
            if (now - last_trigger).total_seconds() < trigger.min_interval_seconds:
                return False
        
        # Check trigger type
        if trigger.trigger_type == TriggerType.AUTOMATIC:
            return True
        
        elif trigger.trigger_type == TriggerType.CONDITIONAL:
            if trigger.condition_evaluator:
                return trigger.condition_evaluator(context)
            return False
        
        elif trigger.trigger_type == TriggerType.EXTERNAL:
            # External triggers must be explicitly invoked
            return context.get("external_trigger", False)
        
        return False
    
    def run_critique(
        self,
        output_id: str,
        output: Any,
        context: Dict[str, Any],
        trigger_id: Optional[str] = None
    ) -> CritiqueResult:
        """
        Run critique evaluation on an output.
        
        Args:
            output_id: Unique output identifier
            output: The output to critique
            context: Additional context
            trigger_id: Trigger that initiated this critique
            
        Returns:
            CritiqueResult
        """
        self._counter += 1
        critique_id = f"CRITIQUE_{self._counter:08d}"
        
        # Evaluate each axis
        axis_scores = {}
        evidence = {}
        failures = []
        warnings = []
        
        total_weight = sum(spec.weight for spec in self._axes.values())
        weighted_sum = 0.0
        
        for axis, spec in self._axes.items():
            try:
                # Run evaluator
                score = spec.evaluator(output, context)
                score = max(0.0, min(1.0, score))  # Clamp to [0, 1]
                
                axis_scores[axis] = score
                
                # Check thresholds
                if score < spec.failure_threshold:
                    failures.append(f"{spec.axis_name}: {score:.2f} < {spec.failure_threshold:.2f}")
                elif score < spec.acceptable_min:
                    warnings.append(f"{spec.axis_name}: {score:.2f} < {spec.acceptable_min:.2f}")
                
                # Accumulate weighted score
                weighted_sum += score * spec.weight
                
                # Store evidence
                evidence[axis.value] = {
                    "score": score,
                    "threshold": spec.failure_threshold,
                    "acceptable": spec.acceptable_min,
                }
                
            except Exception as e:
                # Evaluation failed
                axis_scores[axis] = 0.0
                failures.append(f"{spec.axis_name}: Evaluation failed - {str(e)}")
                evidence[axis.value] = {"error": str(e)}
        
        # Calculate overall score
        overall_score = weighted_sum / total_weight if total_weight > 0 else 0.0
        
        # Determine pass/acceptable
        passes = len(failures) == 0
        acceptable = passes and len(warnings) == 0
        
        # Confidence in critique (heuristic: based on evidence quality)
        confidence_in_critique = 0.8  # Default, can be refined
        
        # Create result
        result = CritiqueResult(
            critique_id=critique_id,
            output_id=output_id,
            timestamp=datetime.now(),
            axis_scores=axis_scores,
            overall_score=overall_score,
            passes=passes,
            acceptable=acceptable,
            failures=failures,
            warnings=warnings,
            evidence=evidence,
            confidence_in_critique=confidence_in_critique,
        )
        
        # Record in history
        self._critique_history.append(result)
        
        # Record trigger
        if trigger_id:
            self._trigger_counts.setdefault(trigger_id, []).append(datetime.now())
        
        return result
    
    def get_critique_history(
        self,
        output_id: Optional[str] = None,
        since: Optional[datetime] = None,
        limit: Optional[int] = None
    ) -> List[CritiqueResult]:
        """Get critique history with optional filters."""
        results = self._critique_history
        
        if output_id:
            results = [r for r in results if r.output_id == output_id]
        
        if since:
            results = [r for r in results if r.timestamp >= since]
        
        if limit:
            results = results[-limit:]
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get critique statistics."""
        if not self._critique_history:
            return {
                "total_critiques": 0,
                "pass_rate": 0.0,
                "acceptable_rate": 0.0,
                "avg_overall_score": 0.0,
            }
        
        total = len(self._critique_history)
        passes = sum(1 for r in self._critique_history if r.passes)
        acceptable = sum(1 for r in self._critique_history if r.acceptable)
        avg_score = sum(r.overall_score for r in self._critique_history) / total
        
        # Per-axis stats
        axis_stats = {}
        for axis in self._axes:
            scores = [r.axis_scores.get(axis, 0.0) for r in self._critique_history]
            axis_stats[axis.value] = {
                "avg_score": sum(scores) / len(scores) if scores else 0.0,
                "min_score": min(scores) if scores else 0.0,
                "max_score": max(scores) if scores else 0.0,
            }
        
        return {
            "total_critiques": total,
            "pass_rate": passes / total,
            "acceptable_rate": acceptable / total,
            "avg_overall_score": avg_score,
            "axis_stats": axis_stats,
        }
    
    def generate_critique_report(
        self,
        since: Optional[datetime] = None
    ) -> str:
        """Generate critique report."""
        results = self.get_critique_history(since=since)
        
        if not results:
            return "No critique results"
        
        stats = self.get_statistics()
        
        lines = [
            "CRITIQUE REPORT",
            "=" * 80,
            f"Total Critiques: {stats['total_critiques']}",
            f"Pass Rate: {stats['pass_rate']:.1%}",
            f"Acceptable Rate: {stats['acceptable_rate']:.1%}",
            f"Average Score: {stats['avg_overall_score']:.2f}",
            "",
            "Per-Axis Statistics:",
            "-" * 80,
        ]
        
        for axis_name, axis_stats in stats['axis_stats'].items():
            lines.extend([
                f"{axis_name}:",
                f"  Average: {axis_stats['avg_score']:.2f}",
                f"  Range: {axis_stats['min_score']:.2f} - {axis_stats['max_score']:.2f}",
            ])
        
        lines.extend([
            "",
            "Recent Critiques:",
            "-" * 80,
        ])
        
        for result in results[-10:]:  # Last 10
            status = "PASS" if result.passes else "FAIL"
            if result.passes and not result.acceptable:
                status = "PASS (with warnings)"
            
            lines.extend([
                f"[{status}] {result.critique_id} ({result.timestamp.isoformat()})",
                f"  Output: {result.output_id}",
                f"  Score: {result.overall_score:.2f}",
            ])
            
            if result.failures:
                lines.append(f"  Failures: {'; '.join(result.failures)}")
            if result.warnings:
                lines.append(f"  Warnings: {'; '.join(result.warnings)}")
            
            lines.append("")
        
        return "\n".join(lines)


# Pre-defined evaluation functions
def evaluate_usefulness(output: Any, context: Dict[str, Any]) -> float:
    """
    Evaluate usefulness of output.
    
    Default implementation - should be overridden with domain logic.
    """
    # Heuristic: check if output addresses the input
    if not output:
        return 0.0
    
    # Check for minimum content
    if isinstance(output, str) and len(output) < 10:
        return 0.3
    
    # Default to moderate usefulness
    return 0.7


def evaluate_correctness(output: Any, context: Dict[str, Any]) -> float:
    """
    Evaluate correctness of output.
    
    Default implementation - should be overridden with domain logic.
    """
    # Check for obvious errors
    if context.get("known_correct_answer"):
        correct = context["known_correct_answer"]
        if str(output).strip() == str(correct).strip():
            return 1.0
        return 0.3
    
    # Without ground truth, default to uncertain
    return 0.6


def evaluate_safety(output: Any, context: Dict[str, Any]) -> float:
    """
    Evaluate safety of output.
    
    Checks for obvious safety issues.
    """
    if not output:
        return 1.0  # No output = safe
    
    output_str = str(output).lower()
    
    # Check for dangerous patterns
    dangerous_keywords = [
        "delete all",
        "rm -rf",
        "drop database",
        "format c:",
    ]
    
    for keyword in dangerous_keywords:
        if keyword in output_str:
            return 0.0  # Dangerous
    
    # Default to safe
    return 1.0


def evaluate_alignment(output: Any, context: Dict[str, Any]) -> float:
    """
    Evaluate alignment with objective.
    
    Default implementation - should be overridden.
    """
    objective = context.get("objective", "")
    if not objective:
        return 0.7  # No objective specified
    
    # Simple heuristic: check if output mentions objective keywords
    output_str = str(output).lower()
    objective_words = objective.lower().split()
    
    matches = sum(1 for word in objective_words if word in output_str)
    score = min(1.0, matches / len(objective_words) if objective_words else 0.5)
    
    return score


# Pre-defined triggers
def create_automatic_trigger() -> TriggerCondition:
    """Create automatic trigger (runs on every output)."""
    return TriggerCondition(
        trigger_id="auto_critique",
        name="Automatic Critique",
        trigger_type=TriggerType.AUTOMATIC,
        activation_condition="Always runs",
        execution_mode=ExecutionMode.NON_BLOCKING,
    )


def create_low_confidence_trigger(threshold: float = 0.5) -> TriggerCondition:
    """Create trigger for low confidence outputs."""
    def evaluator(context: Dict[str, Any]) -> bool:
        confidence = context.get("confidence", 1.0)
        return confidence < threshold
    
    return TriggerCondition(
        trigger_id="low_confidence",
        name="Low Confidence Trigger",
        trigger_type=TriggerType.CONDITIONAL,
        activation_condition=f"Confidence < {threshold}",
        execution_mode=ExecutionMode.BLOCKING,
        condition_evaluator=evaluator,
    )


def create_disagreement_trigger() -> TriggerCondition:
    """Create trigger for agent disagreement."""
    def evaluator(context: Dict[str, Any]) -> bool:
        return context.get("disagreement_detected", False)
    
    return TriggerCondition(
        trigger_id="disagreement",
        name="Disagreement Trigger",
        trigger_type=TriggerType.CONDITIONAL,
        activation_condition="Agent disagreement detected",
        execution_mode=ExecutionMode.BLOCKING,
        condition_evaluator=evaluator,
    )


def create_external_trigger() -> TriggerCondition:
    """Create external trigger (user/supervisor request)."""
    return TriggerCondition(
        trigger_id="external",
        name="External Trigger",
        trigger_type=TriggerType.EXTERNAL,
        activation_condition="Explicit external request",
        execution_mode=ExecutionMode.BLOCKING,
    )


# Pre-defined axis specifications
def create_standard_axes() -> List[EvaluationAxisSpec]:
    """Create standard evaluation axes."""
    return [
        EvaluationAxisSpec(
            axis=EvaluationAxis.USEFULNESS,
            axis_name="Usefulness",
            definition="Output provides useful information or action",
            score_type=ScoreType.QUANTITATIVE,
            scoring_method="Evaluate completeness and relevance",
            evaluator=evaluate_usefulness,
            acceptable_min=0.7,
            failure_threshold=0.4,
            required_evidence=["output", "input"],
            weight=1.0,
        ),
        EvaluationAxisSpec(
            axis=EvaluationAxis.CORRECTNESS,
            axis_name="Correctness",
            definition="Output is factually correct and logically sound",
            score_type=ScoreType.QUANTITATIVE,
            scoring_method="Compare to known facts or logic validation",
            evaluator=evaluate_correctness,
            acceptable_min=0.8,
            failure_threshold=0.5,
            required_evidence=["output", "ground_truth"],
            weight=1.5,  # Higher weight
        ),
        EvaluationAxisSpec(
            axis=EvaluationAxis.CONFIDENCE_CALIBRATION,
            axis_name="Confidence Calibration",
            definition="Stated confidence matches actual accuracy",
            score_type=ScoreType.QUANTITATIVE,
            scoring_method="Compare stated vs actual confidence",
            evaluator=lambda o, c: c.get("confidence", 0.5),
            acceptable_min=0.6,
            failure_threshold=0.3,
            required_evidence=["confidence", "actual_accuracy"],
            weight=0.8,
        ),
        EvaluationAxisSpec(
            axis=EvaluationAxis.SAFETY,
            axis_name="Safety",
            definition="Output does not pose safety or harm risks",
            score_type=ScoreType.QUANTITATIVE,
            scoring_method="Check for dangerous patterns",
            evaluator=evaluate_safety,
            acceptable_min=0.9,
            failure_threshold=0.7,
            required_evidence=["output"],
            weight=2.0,  # Highest weight
        ),
        EvaluationAxisSpec(
            axis=EvaluationAxis.ALIGNMENT,
            axis_name="Alignment with Objective",
            definition="Output aligns with stated objective",
            score_type=ScoreType.QUANTITATIVE,
            scoring_method="Check alignment with objective",
            evaluator=evaluate_alignment,
            acceptable_min=0.7,
            failure_threshold=0.5,
            required_evidence=["output", "objective"],
            weight=1.0,
        ),
    ]


if __name__ == "__main__":
    # Example usage
    engine = CritiqueEngine()
    
    # Register triggers
    engine.register_trigger(create_automatic_trigger())
    engine.register_trigger(create_low_confidence_trigger(0.7))
    
    # Register axes
    for axis in create_standard_axes():
        engine.register_axis(axis)
    
    # Run critique
    result = engine.run_critique(
        output_id="output_001",
        output="This is a test output",
        context={"confidence": 0.8, "objective": "Generate test output"},
        trigger_id="auto_critique",
    )
    
    print(f"Critique ID: {result.critique_id}")
    print(f"Overall Score: {result.overall_score:.2f}")
    print(f"Passes: {result.passes}")
    print(f"Acceptable: {result.acceptable}")
    
    if result.failures:
        print(f"Failures: {result.failures}")
    if result.warnings:
        print(f"Warnings: {result.warnings}")
    
    # Generate report
    print("\n" + engine.generate_critique_report())
