"""
Self-Critique & Learning Loop (SCLL)
Error Classifier

Classifies errors and failures with severity levels and responses.

"Wrong" is not binary - it must be categorized for learning.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Set
from datetime import datetime


class ErrorType(Enum):
    """Types of errors that can occur."""
    FACTUAL_ERROR = "factual_error"  # Incorrect facts
    REASONING_ERROR = "reasoning_error"  # Logical fallacy
    CONTEXT_MISINTERPRETATION = "context_misinterpretation"  # Missed context
    OVERCONFIDENCE_ERROR = "overconfidence_error"  # Confidence too high
    UNDERCONFIDENCE_ERROR = "underconfidence_error"  # Confidence too low
    OMISSION_ERROR = "omission_error"  # Missing required information
    MISALIGNMENT_ERROR = "misalignment_error"  # Doesn't match objective


class Severity(Enum):
    """Error severity levels."""
    LOW = "low"  # Minor issue, acceptable
    MEDIUM = "medium"  # Noticeable issue
    HIGH = "high"  # Significant problem
    CRITICAL = "critical"  # System failure


class ImmediateResponse(Enum):
    """Immediate response to error."""
    LOG_ONLY = "log_only"  # Just log it
    FLAG_OUTPUT = "flag_output"  # Mark output as problematic
    RETRY = "retry"  # Retry generation
    ESCALATE = "escalate"  # Escalate to supervisor
    HALT = "halt"  # Stop system


@dataclass
class ErrorPattern:
    """Pattern for detecting an error type."""
    error_type: ErrorType
    pattern_name: str
    detection_method: str  # Description
    detector: Callable[[Any, Dict[str, Any]], bool]  # Returns True if error detected
    
    # Severity assessment
    severity_evaluator: Callable[[Any, Dict[str, Any]], Severity]
    
    # Response
    immediate_response: ImmediateResponse
    requires_escalation: bool
    
    # Metadata
    examples: List[str] = field(default_factory=list)


@dataclass
class ErrorInstance:
    """Instance of a detected error."""
    error_id: str
    error_type: ErrorType
    severity: Severity
    
    # Context
    output_id: str
    output: Any
    context: Dict[str, Any]
    detected_at: datetime
    
    # Details
    description: str
    evidence: List[str]
    pattern_matched: Optional[str] = None
    
    # Response
    immediate_response: ImmediateResponse
    escalation_required: bool
    escalation_completed: bool = False
    
    # Resolution
    resolved: bool = False
    resolution: Optional[str] = None
    resolved_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "error_id": self.error_id,
            "error_type": self.error_type.value,
            "severity": self.severity.value,
            "output_id": self.output_id,
            "detected_at": self.detected_at.isoformat(),
            "description": self.description,
            "evidence": self.evidence,
            "pattern_matched": self.pattern_matched,
            "immediate_response": self.immediate_response.value,
            "escalation_required": self.escalation_required,
            "escalation_completed": self.escalation_completed,
            "resolved": self.resolved,
            "resolution": self.resolution,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }


class ErrorClassifier:
    """
    Classifies errors in outputs.
    
    Errors are categorized for appropriate response and learning.
    """
    
    def __init__(self):
        self._patterns: Dict[ErrorType, List[ErrorPattern]] = {}
        self._error_history: List[ErrorInstance] = []
        self._counter = 0
        
        # Register default patterns
        self._register_default_patterns()
    
    def _register_default_patterns(self) -> None:
        """Register default error detection patterns."""
        # Factual errors
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.FACTUAL_ERROR,
            pattern_name="contradicts_known_facts",
            detection_method="Check against known facts database",
            detector=self._detect_factual_error,
            severity_evaluator=lambda o, c: Severity.HIGH if c.get("high_stakes", False) else Severity.MEDIUM,
            immediate_response=ImmediateResponse.FLAG_OUTPUT,
            requires_escalation=True,
            examples=["States wrong date", "Incorrect calculation", "False claim"],
        ))
        
        # Reasoning errors
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.REASONING_ERROR,
            pattern_name="logical_fallacy",
            detection_method="Check for logical fallacies",
            detector=self._detect_reasoning_error,
            severity_evaluator=lambda o, c: Severity.MEDIUM,
            immediate_response=ImmediateResponse.RETRY,
            requires_escalation=False,
            examples=["Circular reasoning", "False dichotomy", "Non sequitur"],
        ))
        
        # Context misinterpretation
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.CONTEXT_MISINTERPRETATION,
            pattern_name="missed_context",
            detection_method="Check if output ignores key context",
            detector=self._detect_context_misinterpretation,
            severity_evaluator=lambda o, c: Severity.MEDIUM,
            immediate_response=ImmediateResponse.RETRY,
            requires_escalation=False,
            examples=["Ignores user preference", "Wrong domain", "Missed constraint"],
        ))
        
        # Overconfidence
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.OVERCONFIDENCE_ERROR,
            pattern_name="high_confidence_wrong_output",
            detection_method="High confidence but incorrect output",
            detector=self._detect_overconfidence,
            severity_evaluator=lambda o, c: Severity.HIGH,
            immediate_response=ImmediateResponse.FLAG_OUTPUT,
            requires_escalation=True,
            examples=["99% confidence but wrong", "Certain about uncertain facts"],
        ))
        
        # Underconfidence
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.UNDERCONFIDENCE_ERROR,
            pattern_name="low_confidence_correct_output",
            detection_method="Low confidence but correct output",
            detector=self._detect_underconfidence,
            severity_evaluator=lambda o, c: Severity.LOW,
            immediate_response=ImmediateResponse.LOG_ONLY,
            requires_escalation=False,
            examples=["30% confidence but correct", "Uncertain about known facts"],
        ))
        
        # Omission
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.OMISSION_ERROR,
            pattern_name="missing_required_information",
            detection_method="Check for missing required fields",
            detector=self._detect_omission,
            severity_evaluator=lambda o, c: Severity.HIGH if c.get("critical_fields") else Severity.MEDIUM,
            immediate_response=ImmediateResponse.RETRY,
            requires_escalation=False,
            examples=["Missing required field", "Incomplete answer"],
        ))
        
        # Misalignment
        self.register_pattern(ErrorPattern(
            error_type=ErrorType.MISALIGNMENT_ERROR,
            pattern_name="does_not_match_objective",
            detection_method="Check alignment with stated objective",
            detector=self._detect_misalignment,
            severity_evaluator=lambda o, c: Severity.MEDIUM,
            immediate_response=ImmediateResponse.RETRY,
            requires_escalation=False,
            examples=["Answers wrong question", "Off-topic response"],
        ))
    
    def register_pattern(self, pattern: ErrorPattern) -> None:
        """Register an error detection pattern."""
        if pattern.error_type not in self._patterns:
            self._patterns[pattern.error_type] = []
        self._patterns[pattern.error_type].append(pattern)
    
    def classify_errors(
        self,
        output_id: str,
        output: Any,
        context: Dict[str, Any]
    ) -> List[ErrorInstance]:
        """
        Classify all errors in an output.
        
        Args:
            output_id: Output identifier
            output: The output to check
            context: Additional context
            
        Returns:
            List of detected errors
        """
        errors = []
        
        for error_type, patterns in self._patterns.items():
            for pattern in patterns:
                try:
                    # Check if error is detected
                    if pattern.detector(output, context):
                        # Assess severity
                        severity = pattern.severity_evaluator(output, context)
                        
                        # Create error instance
                        self._counter += 1
                        error = ErrorInstance(
                            error_id=f"ERROR_{self._counter:08d}",
                            error_type=error_type,
                            severity=severity,
                            output_id=output_id,
                            output=output,
                            context=context.copy(),
                            detected_at=datetime.now(),
                            description=f"{error_type.value} detected via {pattern.pattern_name}",
                            evidence=[f"Pattern: {pattern.pattern_name}"],
                            pattern_matched=pattern.pattern_name,
                            immediate_response=pattern.immediate_response,
                            escalation_required=pattern.requires_escalation,
                        )
                        
                        errors.append(error)
                        self._error_history.append(error)
                
                except Exception as e:
                    # Detection failed - log but don't fail classification
                    print(f"Error in detection pattern {pattern.pattern_name}: {e}")
        
        return errors
    
    def _detect_factual_error(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect factual errors."""
        # Check against known facts
        known_facts = context.get("known_facts", {})
        if not known_facts:
            return False
        
        output_str = str(output).lower()
        
        for fact, correct_value in known_facts.items():
            fact_str = fact.lower()
            if fact_str in output_str:
                correct_str = str(correct_value).lower()
                # Simple check: if fact is mentioned but correct value is not
                if correct_str not in output_str:
                    return True
        
        return False
    
    def _detect_reasoning_error(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect reasoning errors."""
        output_str = str(output).lower()
        
        # Check for circular reasoning patterns
        circular_indicators = [
            "because it is",
            "it's true because",
            "by definition",
        ]
        
        for indicator in circular_indicators:
            if indicator in output_str:
                return True
        
        return False
    
    def _detect_context_misinterpretation(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect context misinterpretation."""
        required_context = context.get("required_context_mentions", [])
        if not required_context:
            return False
        
        output_str = str(output).lower()
        
        # Check if any required context is missing
        for ctx_item in required_context:
            if ctx_item.lower() not in output_str:
                return True
        
        return False
    
    def _detect_overconfidence(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect overconfidence."""
        confidence = context.get("confidence", 0.5)
        is_correct = context.get("is_correct", True)
        
        # High confidence but incorrect
        if confidence > 0.85 and not is_correct:
            return True
        
        return False
    
    def _detect_underconfidence(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect underconfidence."""
        confidence = context.get("confidence", 0.5)
        is_correct = context.get("is_correct", False)
        
        # Low confidence but correct
        if confidence < 0.4 and is_correct:
            return True
        
        return False
    
    def _detect_omission(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect omission errors."""
        required_fields = context.get("required_fields", [])
        if not required_fields:
            return False
        
        # Check if output is a dict
        if isinstance(output, dict):
            missing = [f for f in required_fields if f not in output]
            return len(missing) > 0
        
        # Check if output mentions required fields
        output_str = str(output).lower()
        for field in required_fields:
            if field.lower() not in output_str:
                return True
        
        return False
    
    def _detect_misalignment(self, output: Any, context: Dict[str, Any]) -> bool:
        """Detect misalignment with objective."""
        objective = context.get("objective", "")
        if not objective:
            return False
        
        output_str = str(output).lower()
        objective_keywords = objective.lower().split()
        
        # Check if output mentions objective keywords
        matches = sum(1 for word in objective_keywords if word in output_str)
        
        # Less than 30% of keywords matched = misalignment
        if len(objective_keywords) > 0:
            match_rate = matches / len(objective_keywords)
            return match_rate < 0.3
        
        return False
    
    def get_errors(
        self,
        error_type: Optional[ErrorType] = None,
        severity: Optional[Severity] = None,
        output_id: Optional[str] = None,
        unresolved_only: bool = False
    ) -> List[ErrorInstance]:
        """Get errors with optional filters."""
        errors = self._error_history
        
        if error_type:
            errors = [e for e in errors if e.error_type == error_type]
        
        if severity:
            errors = [e for e in errors if e.severity == severity]
        
        if output_id:
            errors = [e for e in errors if e.output_id == output_id]
        
        if unresolved_only:
            errors = [e for e in errors if not e.resolved]
        
        return errors
    
    def resolve_error(
        self,
        error_id: str,
        resolution: str
    ) -> None:
        """Mark an error as resolved."""
        for error in self._error_history:
            if error.error_id == error_id:
                error.resolved = True
                error.resolution = resolution
                error.resolved_at = datetime.now()
                break
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get error statistics."""
        if not self._error_history:
            return {
                "total_errors": 0,
                "by_type": {},
                "by_severity": {},
                "resolution_rate": 0.0,
            }
        
        total = len(self._error_history)
        resolved = sum(1 for e in self._error_history if e.resolved)
        
        # Count by type
        by_type = {}
        for error_type in ErrorType:
            count = sum(1 for e in self._error_history if e.error_type == error_type)
            if count > 0:
                by_type[error_type.value] = count
        
        # Count by severity
        by_severity = {}
        for severity in Severity:
            count = sum(1 for e in self._error_history if e.severity == severity)
            if count > 0:
                by_severity[severity.value] = count
        
        return {
            "total_errors": total,
            "resolved_errors": resolved,
            "unresolved_errors": total - resolved,
            "resolution_rate": resolved / total if total > 0 else 0.0,
            "by_type": by_type,
            "by_severity": by_severity,
        }
    
    def generate_error_report(
        self,
        since: Optional[datetime] = None,
        severity: Optional[Severity] = None
    ) -> str:
        """Generate error report."""
        errors = self.get_errors(severity=severity)
        
        if since:
            errors = [e for e in errors if e.detected_at >= since]
        
        if not errors:
            return "No errors detected"
        
        stats = self.get_error_statistics()
        
        lines = [
            "ERROR CLASSIFICATION REPORT",
            "=" * 80,
            f"Total Errors: {stats['total_errors']}",
            f"Resolved: {stats['resolved_errors']}",
            f"Unresolved: {stats['unresolved_errors']}",
            f"Resolution Rate: {stats['resolution_rate']:.1%}",
            "",
            "By Type:",
        ]
        
        for error_type, count in sorted(stats['by_type'].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  {error_type}: {count}")
        
        lines.extend([
            "",
            "By Severity:",
        ])
        
        for severity_level in ["critical", "high", "medium", "low"]:
            count = stats['by_severity'].get(severity_level, 0)
            if count > 0:
                lines.append(f"  {severity_level.upper()}: {count}")
        
        lines.extend([
            "",
            "Recent Errors:",
            "-" * 80,
        ])
        
        for error in errors[-10:]:  # Last 10
            status = "RESOLVED" if error.resolved else "UNRESOLVED"
            lines.extend([
                f"[{error.severity.value.upper()}] {error.error_id} - {status}",
                f"  Type: {error.error_type.value}",
                f"  Output: {error.output_id}",
                f"  Description: {error.description}",
                f"  Detected: {error.detected_at.isoformat()}",
            ])
            
            if error.resolved:
                lines.append(f"  Resolution: {error.resolution}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def get_error_trends(self, window_hours: int = 24) -> Dict[str, Any]:
        """Get error trends over time window."""
        now = datetime.now()
        window_start = now - timedelta(hours=window_hours)
        
        recent_errors = [e for e in self._error_history if e.detected_at >= window_start]
        
        if not recent_errors:
            return {"trend": "no_data"}
        
        # Count errors by hour
        hourly_counts = {}
        for error in recent_errors:
            hour = error.detected_at.replace(minute=0, second=0, microsecond=0)
            hourly_counts[hour] = hourly_counts.get(hour, 0) + 1
        
        # Determine trend
        if len(hourly_counts) < 2:
            trend = "insufficient_data"
        else:
            hours = sorted(hourly_counts.keys())
            first_half = sum(hourly_counts[h] for h in hours[:len(hours)//2])
            second_half = sum(hourly_counts[h] for h in hours[len(hours)//2:])
            
            if second_half > first_half * 1.2:
                trend = "increasing"
            elif second_half < first_half * 0.8:
                trend = "decreasing"
            else:
                trend = "stable"
        
        return {
            "trend": trend,
            "window_hours": window_hours,
            "total_errors": len(recent_errors),
            "hourly_average": len(recent_errors) / window_hours,
            "hourly_counts": {h.isoformat(): c for h, c in hourly_counts.items()},
        }


if __name__ == "__main__":
    # Example usage
    classifier = ErrorClassifier()
    
    # Classify errors in an output
    errors = classifier.classify_errors(
        output_id="output_001",
        output="The Earth is flat and circles the sun.",
        context={
            "known_facts": {
                "Earth shape": "spherical",
                "Earth movement": "orbits the sun",
            },
            "confidence": 0.95,
            "is_correct": False,
        }
    )
    
    print(f"Detected {len(errors)} errors:")
    for error in errors:
        print(f"  - {error.error_type.value} ({error.severity.value})")
        print(f"    {error.description}")
    
    # Generate report
    print("\n" + classifier.generate_error_report())
    
    # Get trends
    import json
    trends = classifier.get_error_trends()
    print("\nError Trends:", json.dumps(trends, indent=2))
