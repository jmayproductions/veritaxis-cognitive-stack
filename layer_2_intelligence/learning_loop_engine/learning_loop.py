"""
Learning Loop Engine
====================

Orchestrates the complete learning cycle.

Flow:
1. Collect feedback
2. Evaluate confidence
3. Detect errors
4. Update rules
5. Learn and improve
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json
import logging
from pathlib import Path

try:
    from .feedback_collector import FeedbackCollector, Feedback, FeedbackType
    from .confidence_evaluator import ConfidenceEvaluator, ConfidenceScore
    from .error_detector import ErrorDetector, Error, ErrorType
    from .rule_updater import RuleUpdater, Rule, RuleStatus
except ImportError:
    from feedback_collector import FeedbackCollector, Feedback, FeedbackType
    from confidence_evaluator import ConfidenceEvaluator, ConfidenceScore
    from error_detector import ErrorDetector, Error, ErrorType
    from rule_updater import RuleUpdater, Rule, RuleStatus

logger = logging.getLogger(__name__)


@dataclass
class LearningCycle:
    """
    Single learning cycle.
    
    Attributes:
        cycle_id: Unique ID
        start_time: When started
        end_time: When completed
        feedbacks_processed: Number of feedbacks
        errors_detected: Number of errors
        rules_updated: Number of rules updated
        improvement_metrics: Improvement data
    """
    cycle_id: str
    start_time: str
    end_time: Optional[str] = None
    feedbacks_processed: int = 0
    errors_detected: int = 0
    rules_updated: int = 0
    improvement_metrics: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "cycle_id": self.cycle_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "feedbacks_processed": self.feedbacks_processed,
            "errors_detected": self.errors_detected,
            "rules_updated": self.rules_updated,
            "improvement_metrics": self.improvement_metrics
        }


@dataclass
class LearningMetrics:
    """
    Overall learning metrics.
    
    Attributes:
        cycles_completed: Total cycles
        total_feedbacks: Total feedback items
        total_errors: Total errors detected
        total_rules_updated: Total rule updates
        average_satisfaction: Average satisfaction rate
        error_reduction_rate: How much errors decreased
        confidence_improvement: How much confidence improved
        last_updated: Last update time
    """
    cycles_completed: int = 0
    total_feedbacks: int = 0
    total_errors: int = 0
    total_rules_updated: int = 0
    average_satisfaction: float = 0.0
    error_reduction_rate: float = 0.0
    confidence_improvement: float = 0.0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "cycles_completed": self.cycles_completed,
            "total_feedbacks": self.total_feedbacks,
            "total_errors": self.total_errors,
            "total_rules_updated": self.total_rules_updated,
            "average_satisfaction": self.average_satisfaction,
            "error_reduction_rate": self.error_reduction_rate,
            "confidence_improvement": self.confidence_improvement,
            "last_updated": self.last_updated
        }


@dataclass
class ImprovementReport:
    """
    Report on improvements made.
    
    Attributes:
        report_id: Unique ID
        period_start: Start of reporting period
        period_end: End of reporting period
        metrics: Improvement metrics
        top_improvements: Best improvements
        remaining_issues: Issues still present
        recommendations: Suggested next steps
    """
    report_id: str
    period_start: str
    period_end: str
    metrics: LearningMetrics
    top_improvements: List[str] = field(default_factory=list)
    remaining_issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "report_id": self.report_id,
            "period_start": self.period_start,
            "period_end": self.period_end,
            "metrics": self.metrics.to_dict(),
            "top_improvements": self.top_improvements,
            "remaining_issues": self.remaining_issues,
            "recommendations": self.recommendations
        }


class LearningLoop:
    """
    Complete learning loop system.
    
    Orchestrates feedback collection, confidence evaluation,
    error detection, and rule updates to continuously improve.
    
    Example:
        # Initialize with all components
        loop = LearningLoop(
            feedback_collector=FeedbackCollector(),
            confidence_evaluator=ConfidenceEvaluator(),
            error_detector=ErrorDetector(),
            rule_updater=RuleUpdater()
        )
        
        # Process an output
        output_id = "output_123"
        output_text = "Summer sale starts next week!"
        
        # Add feedback
        loop.add_feedback(
            output_id=output_id,
            feedback_type=FeedbackType.USEFUL,
            rating=5
        )
        
        # Evaluate confidence
        loop.evaluate_confidence(
            output_id=output_id,
            score=0.9
        )
        
        # Check for errors
        loop.detect_errors(
            output_id=output_id,
            output=output_text,
            expected="Summer sale starts June 1"
        )
        
        # Run learning cycle
        cycle = loop.run_cycle()
        
        # Get report
        report = loop.generate_report()
    """
    
    def __init__(
        self,
        feedback_collector: Optional[FeedbackCollector] = None,
        confidence_evaluator: Optional[ConfidenceEvaluator] = None,
        error_detector: Optional[ErrorDetector] = None,
        rule_updater: Optional[RuleUpdater] = None,
        auto_update_threshold: float = 0.6,
        storage_path: Optional[str] = None
    ):
        """
        Initialize learning loop.
        
        Args:
            feedback_collector: Feedback collector instance
            confidence_evaluator: Confidence evaluator instance
            error_detector: Error detector instance
            rule_updater: Rule updater instance
            auto_update_threshold: Threshold for auto-updating rules
            storage_path: Path to store learning data
        """
        self.feedback_collector = feedback_collector or FeedbackCollector()
        self.confidence_evaluator = confidence_evaluator or ConfidenceEvaluator()
        self.error_detector = error_detector or ErrorDetector()
        self.rule_updater = rule_updater or RuleUpdater()
        
        self.auto_update_threshold = auto_update_threshold
        self.storage_path = Path(storage_path) if storage_path else None
        
        self.cycles: List[LearningCycle] = []
        self.metrics = LearningMetrics()
        
        # Load existing data
        if self.storage_path and self.storage_path.exists():
            self.load()
        
        logger.info("[OK] Initialized LearningLoop")
    
    def add_feedback(
        self,
        output_id: str,
        feedback_type: FeedbackType,
        rating: int,
        comment: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Feedback:
        """
        Add feedback for an output.
        
        Args:
            output_id: ID of output
            feedback_type: Type of feedback
            rating: Rating 0-5
            comment: Optional comment
            user_id: Optional user ID
            
        Returns:
            Feedback object
        """
        return self.feedback_collector.add_feedback(
            output_id=output_id,
            feedback_type=feedback_type,
            rating=rating,
            comment=comment,
            user_id=user_id
        )
    
    def evaluate_confidence(
        self,
        output_id: str,
        score: float,
        reasoning: Optional[str] = None
    ) -> ConfidenceScore:
        """
        Evaluate confidence for an output.
        
        Args:
            output_id: ID of output
            score: Confidence score 0-1
            reasoning: Optional reasoning
            
        Returns:
            ConfidenceScore object
        """
        return self.confidence_evaluator.evaluate(
            output_id=output_id,
            score=score,
            reasoning=reasoning
        )
    
    def detect_errors(
        self,
        output_id: str,
        output: str,
        expected: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> List[Error]:
        """
        Detect errors in an output.
        
        Args:
            output_id: ID of output
            output: Output text
            expected: Expected output (if known)
            context: Optional context
            
        Returns:
            List of detected errors
        """
        return self.error_detector.detect(
            output_id=output_id,
            output=output,
            expected=expected,
            context=context
        )
    
    def run_cycle(
        self,
        since: Optional[str] = None,
        auto_update: bool = True
    ) -> LearningCycle:
        """
        Run a complete learning cycle.
        
        Args:
            since: Process data since this timestamp
            auto_update: Whether to auto-update underperforming rules
            
        Returns:
            LearningCycle object
            
        Example:
            cycle = loop.run_cycle()
            
            print(f"Processed {cycle.feedbacks_processed} feedbacks")
            print(f"Detected {cycle.errors_detected} errors")
            print(f"Updated {cycle.rules_updated} rules")
        """
        cycle_id = f"cycle_{len(self.cycles) + 1}"
        cycle = LearningCycle(
            cycle_id=cycle_id,
            start_time=datetime.now().isoformat()
        )
        
        logger.info(f"[OK] Starting learning cycle: {cycle_id}")
        
        # 1. Analyze feedback
        feedback_metrics = self.feedback_collector.get_metrics()
        cycle.feedbacks_processed = feedback_metrics.total_feedback
        
        # 2. Check confidence calibration
        calibration = self.confidence_evaluator.get_calibration_metrics()
        
        # 3. Analyze errors
        error_patterns = self.error_detector.get_error_patterns()
        cycle.errors_detected = len(self.error_detector.errors)
        
        # 4. Update rules if needed
        if auto_update:
            underperforming = self.rule_updater.get_underperforming_rules(
                threshold=self.auto_update_threshold
            )
            
            for rule in underperforming:
                # Generate improvement suggestion
                suggestion = self._generate_rule_improvement(
                    rule=rule,
                    feedback_metrics=feedback_metrics,
                    error_patterns=error_patterns
                )
                
                if suggestion:
                    self.rule_updater.update_rule(
                        rule_id=rule.rule_id,
                        new_rule_text=suggestion,
                        reason=f"Auto-update: Performance below {self.auto_update_threshold:.1%}"
                    )
                    cycle.rules_updated += 1
        
        # Calculate improvement metrics
        cycle.improvement_metrics = {
            "satisfaction_rate": feedback_metrics.satisfaction_rate,
            "calibration_error": calibration.calibration_error if calibration else 0.0,
            "error_rate": self.error_detector.get_error_rate()
        }
        
        cycle.end_time = datetime.now().isoformat()
        self.cycles.append(cycle)
        
        # Update overall metrics
        self._update_metrics()
        
        logger.info(
            f"[OK] Completed cycle {cycle_id}: "
            f"{cycle.feedbacks_processed} feedbacks, "
            f"{cycle.errors_detected} errors, "
            f"{cycle.rules_updated} rules updated"
        )
        
        # Auto-save
        if self.storage_path:
            self.save()
        
        return cycle
    
    def _generate_rule_improvement(
        self,
        rule: Rule,
        feedback_metrics: Any,
        error_patterns: List[Any]
    ) -> Optional[str]:
        """
        Generate improvement suggestion for a rule.
        
        This is a basic implementation - can be enhanced with ML.
        
        Args:
            rule: Rule to improve
            feedback_metrics: Current feedback metrics
            error_patterns: Detected error patterns
            
        Returns:
            Suggested new rule text, or None
        """
        # Basic heuristic improvements
        improvements = []
        
        if feedback_metrics.satisfaction_rate < 0.6:
            improvements.append("Add user satisfaction check")
        
        if rule.performance.average_confidence < 0.7:
            improvements.append("Add confidence threshold")
        
        # Check for related errors
        related_errors = [
            p for p in error_patterns
            if any(tag in rule.tags for tag in ["accuracy", "quality"])
        ]
        
        if related_errors:
            improvements.append("Add error prevention logic")
        
        if improvements:
            # Simple concatenation - can be made smarter
            return f"{rule.rule_text} [{', '.join(improvements)}]"
        
        return None
    
    def _update_metrics(self) -> None:
        """Update overall learning metrics."""
        self.metrics.cycles_completed = len(self.cycles)
        
        if self.cycles:
            self.metrics.total_feedbacks = sum(c.feedbacks_processed for c in self.cycles)
            self.metrics.total_errors = sum(c.errors_detected for c in self.cycles)
            self.metrics.total_rules_updated = sum(c.rules_updated for c in self.cycles)
            
            # Calculate trends
            if len(self.cycles) >= 2:
                recent = self.cycles[-5:]  # Last 5 cycles
                older = self.cycles[-10:-5] if len(self.cycles) >= 10 else self.cycles[:-5]
                
                if recent and older:
                    recent_error_rate = sum(c.errors_detected for c in recent) / len(recent)
                    older_error_rate = sum(c.errors_detected for c in older) / len(older)
                    
                    if older_error_rate > 0:
                        self.metrics.error_reduction_rate = (
                            (older_error_rate - recent_error_rate) / older_error_rate
                        )
        
        feedback_metrics = self.feedback_collector.get_metrics()
        self.metrics.average_satisfaction = feedback_metrics.satisfaction_rate
        
        self.metrics.last_updated = datetime.now().isoformat()
    
    def generate_report(
        self,
        period_days: int = 7
    ) -> ImprovementReport:
        """
        Generate improvement report.
        
        Args:
            period_days: Report period in days
            
        Returns:
            ImprovementReport object
            
        Example:
            report = loop.generate_report(period_days=30)
            
            print("Top Improvements:")
            for improvement in report.top_improvements:
                print(f"  - {improvement}")
                
            print("\\nRemaining Issues:")
            for issue in report.remaining_issues:
                print(f"  - {issue}")
        """
        period_start = (datetime.now() - timedelta(days=period_days)).isoformat()
        period_end = datetime.now().isoformat()
        
        report = ImprovementReport(
            report_id=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            period_start=period_start,
            period_end=period_end,
            metrics=self.metrics
        )
        
        # Identify top improvements
        top_rules = self.rule_updater.get_top_rules(top_n=5)
        for rule in top_rules:
            report.top_improvements.append(
                f"{rule.name}: {rule.performance.success_rate:.1%} success rate"
            )
        
        # Identify remaining issues
        underperforming = self.rule_updater.get_underperforming_rules()
        for rule in underperforming[:5]:
            report.remaining_issues.append(
                f"{rule.name}: {rule.performance.success_rate:.1%} success rate (needs work)"
            )
        
        # Add common errors as issues
        common_errors = self.error_detector.get_common_errors(top_n=3)
        for error_type, count in common_errors:
            report.remaining_issues.append(
                f"{error_type.value}: {count} occurrences"
            )
        
        # Generate recommendations
        if self.metrics.average_satisfaction < 0.7:
            report.recommendations.append(
                "Satisfaction is low - review user feedback and adjust rules"
            )
        
        if underperforming:
            report.recommendations.append(
                f"Update {len(underperforming)} underperforming rules"
            )
        
        if self.metrics.error_reduction_rate < 0:
            report.recommendations.append(
                "Errors increasing - review error patterns and add preventive rules"
            )
        
        overconfident = self.confidence_evaluator.get_overconfident_predictions()
        if len(overconfident) > 10:
            report.recommendations.append(
                f"System is overconfident ({len(overconfident)} cases) - adjust confidence scoring"
            )
        
        logger.info(f"[OK] Generated report: {report.report_id}")
        
        return report
    
    def save(self, filepath: Optional[str] = None) -> None:
        """Save learning loop data."""
        path = Path(filepath) if filepath else self.storage_path
        
        if not path:
            raise ValueError("No storage path specified")
        
        path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "cycles": [c.to_dict() for c in self.cycles],
            "metrics": self.metrics.to_dict(),
            "saved_at": datetime.now().isoformat()
        }
        
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"[OK] Saved learning loop data to {path}")
    
    def load(self, filepath: Optional[str] = None) -> None:
        """Load learning loop data."""
        path = Path(filepath) if filepath else self.storage_path
        
        if not path or not path.exists():
            logger.warning(f"[WARN] Learning loop data not found: {path}")
            return
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        # Restore cycles
        self.cycles = [
            LearningCycle(
                cycle_id=c["cycle_id"],
                start_time=c["start_time"],
                end_time=c.get("end_time"),
                feedbacks_processed=c.get("feedbacks_processed", 0),
                errors_detected=c.get("errors_detected", 0),
                rules_updated=c.get("rules_updated", 0),
                improvement_metrics=c.get("improvement_metrics", {})
            )
            for c in data.get("cycles", [])
        ]
        
        # Restore metrics
        m = data.get("metrics", {})
        self.metrics = LearningMetrics(
            cycles_completed=m.get("cycles_completed", 0),
            total_feedbacks=m.get("total_feedbacks", 0),
            total_errors=m.get("total_errors", 0),
            total_rules_updated=m.get("total_rules_updated", 0),
            average_satisfaction=m.get("average_satisfaction", 0.0),
            error_reduction_rate=m.get("error_reduction_rate", 0.0),
            confidence_improvement=m.get("confidence_improvement", 0.0),
            last_updated=m.get("last_updated", datetime.now().isoformat())
        )
        
        logger.info(f"[OK] Loaded {len(self.cycles)} cycles from {path}")
