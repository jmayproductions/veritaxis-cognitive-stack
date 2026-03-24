"""
Self-Correction Engine

Automated error detection and correction with feedback loops.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class CorrectionStrategy(Enum):
    """Correction strategies"""
    REGENERATE = "regenerate"
    REFINE = "refine"
    FILTER = "filter"
    FALLBACK = "fallback"
    AUGMENT = "augment"
    REROUTE = "reroute"


class RetryPolicy(Enum):
    """Retry policies"""
    IMMEDIATE = "immediate"
    EXPONENTIAL_BACKOFF = "exponential_backoff"
    FIXED_DELAY = "fixed_delay"
    NO_RETRY = "no_retry"


@dataclass
class CorrectionResult:
    """Result of correction attempt"""
    correction_id: str
    original_content: str
    corrected_content: str
    strategy_used: CorrectionStrategy
    success: bool
    improvement_score: float = 0.0
    iterations: int = 1
    error_message: str = ""
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class FeedbackLoop:
    """Feedback loop for iterative improvement"""
    loop_id: str
    target_metric: str
    current_value: float
    target_value: float
    iterations: int = 0
    max_iterations: int = 5
    converged: bool = False
    history: List[float] = field(default_factory=list)
    
    def update(self, new_value: float) -> bool:
        """Update feedback loop with new value"""
        self.history.append(new_value)
        self.current_value = new_value
        self.iterations += 1
        
        # Check convergence
        if new_value >= self.target_value:
            self.converged = True
            return True
        
        # Check max iterations
        if self.iterations >= self.max_iterations:
            return True
        
        return False
    
    @property
    def improvement_rate(self) -> float:
        """Calculate improvement rate"""
        if len(self.history) < 2:
            return 0.0
        
        initial = self.history[0]
        current = self.history[-1]
        
        if initial == 0:
            return 0.0
        
        return (current - initial) / initial


class ErrorHandler:
    """
    Error detection and handling.
    
    Features:
    - Error type classification
    - Severity assessment
    - Recovery strategies
    - Error logging
    """
    
    def __init__(self):
        self.error_log: List[Dict[str, Any]] = []
        self.error_counts: Dict[str, int] = {}
    
    def detect_error(
        self,
        content: str,
        validation_results: List[Any]
    ) -> Optional[Dict[str, Any]]:
        """Detect errors from validation results"""
        errors = []
        
        for result in validation_results:
            if not result.passed:
                error = {
                    'type': result.validation_type.value,
                    'severity': result.severity.value,
                    'message': result.message,
                    'details': result.details
                }
                errors.append(error)
        
        if not errors:
            return None
        
        # Classify error
        error_type = errors[0]['type']
        severity = max(errors, key=lambda e: self._severity_value(e['severity']))['severity']
        
        error_info = {
            'error_type': error_type,
            'severity': severity,
            'error_count': len(errors),
            'errors': errors,
            'content': content[:200],  # Store snippet
            'timestamp': datetime.now()
        }
        
        # Log error
        self.error_log.append(error_info)
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1
        
        return error_info
    
    def _severity_value(self, severity: str) -> int:
        """Convert severity to numeric value"""
        severity_map = {
            'info': 1,
            'warning': 2,
            'error': 3,
            'critical': 4,
            'blocking': 5
        }
        return severity_map.get(severity.lower(), 0)
    
    def suggest_correction_strategy(
        self,
        error_info: Dict[str, Any]
    ) -> CorrectionStrategy:
        """Suggest correction strategy based on error type"""
        error_type = error_info['error_type']
        severity = error_info['severity']
        
        # Strategy selection logic
        if error_type in ['hallucination', 'accuracy']:
            return CorrectionStrategy.REGENERATE
        elif error_type in ['relevance', 'grounding']:
            return CorrectionStrategy.AUGMENT
        elif error_type == 'quality':
            return CorrectionStrategy.REFINE
        elif severity == 'critical':
            return CorrectionStrategy.FALLBACK
        else:
            return CorrectionStrategy.FILTER
    
    def get_error_statistics(self) -> Dict[str, Any]:
        """Get error statistics"""
        total_errors = len(self.error_log)
        
        by_severity = {}
        for error in self.error_log:
            severity = error['severity']
            by_severity[severity] = by_severity.get(severity, 0) + 1
        
        return {
            'total_errors': total_errors,
            'unique_error_types': len(self.error_counts),
            'by_type': self.error_counts,
            'by_severity': by_severity,
            'recent_errors': self.error_log[-10:]  # Last 10 errors
        }


class SelfCorrectionEngine:
    """
    Self-correction system with feedback loops.
    
    Features:
    - Automatic error detection
    - Multiple correction strategies
    - Iterative improvement
    - Convergence tracking
    - Retry policies
    """
    
    def __init__(
        self,
        max_iterations: int = 3,
        min_improvement: float = 0.1
    ):
        self.max_iterations = max_iterations
        self.min_improvement = min_improvement
        
        self.error_handler = ErrorHandler()
        self.correction_history: List[CorrectionResult] = []
        self.feedback_loops: Dict[str, FeedbackLoop] = {}
        
        self.stats = {
            'total_corrections': 0,
            'successful_corrections': 0,
            'failed_corrections': 0,
            'by_strategy': {},
            'average_iterations': 0.0
        }
    
    def correct(
        self,
        content: str,
        validation_results: List[Any],
        corrector: Optional[Callable] = None,
        strategy: Optional[CorrectionStrategy] = None
    ) -> CorrectionResult:
        """Attempt to correct errors in content"""
        # Detect errors
        error_info = self.error_handler.detect_error(content, validation_results)
        
        if not error_info:
            # No errors - return original
            return CorrectionResult(
                correction_id=f"corr_{len(self.correction_history)}",
                original_content=content,
                corrected_content=content,
                strategy_used=CorrectionStrategy.FILTER,
                success=True,
                improvement_score=1.0
            )
        
        # Determine strategy
        if not strategy:
            strategy = self.error_handler.suggest_correction_strategy(error_info)
        
        # Apply correction
        corrected_content = content
        success = False
        
        if corrector:
            try:
                corrected_content = corrector(content, error_info, strategy)
                success = True
            except Exception as e:
                corrected_content = content
                success = False
        else:
            # Default correction - just filter
            corrected_content = content
            success = True
        
        # Create result
        result = CorrectionResult(
            correction_id=f"corr_{len(self.correction_history)}",
            original_content=content,
            corrected_content=corrected_content,
            strategy_used=strategy,
            success=success
        )
        
        # Update stats
        self.stats['total_corrections'] += 1
        if success:
            self.stats['successful_corrections'] += 1
        else:
            self.stats['failed_corrections'] += 1
        
        strategy_key = strategy.value
        self.stats['by_strategy'][strategy_key] = \
            self.stats['by_strategy'].get(strategy_key, 0) + 1
        
        self.correction_history.append(result)
        
        return result
    
    def iterative_correction(
        self,
        initial_content: str,
        validator: Callable,
        corrector: Callable,
        target_score: float = 0.8
    ) -> CorrectionResult:
        """Iteratively correct until target met or max iterations"""
        content = initial_content
        iterations = 0
        
        # Create feedback loop
        loop = FeedbackLoop(
            loop_id=f"loop_{len(self.feedback_loops)}",
            target_metric="validation_score",
            current_value=0.0,
            target_value=target_score,
            max_iterations=self.max_iterations
        )
        
        while iterations < self.max_iterations:
            # Validate
            validation_results = validator(content)
            
            # Calculate score
            passed_count = sum(1 for r in validation_results if r.passed)
            score = passed_count / len(validation_results) if validation_results else 0.0
            
            # Update feedback loop
            converged = loop.update(score)
            
            if converged:
                break
            
            # Correct
            correction_result = self.correct(
                content,
                validation_results,
                corrector
            )
            
            content = correction_result.corrected_content
            iterations += 1
        
        # Store feedback loop
        self.feedback_loops[loop.loop_id] = loop
        
        # Create final result
        result = CorrectionResult(
            correction_id=f"iter_corr_{len(self.correction_history)}",
            original_content=initial_content,
            corrected_content=content,
            strategy_used=CorrectionStrategy.REFINE,
            success=loop.converged,
            improvement_score=loop.improvement_rate,
            iterations=iterations
        )
        
        self.correction_history.append(result)
        
        # Update average iterations
        total_iterations = sum(
            r.iterations for r in self.correction_history if r.iterations > 0
        )
        self.stats['average_iterations'] = total_iterations / len(self.correction_history)
        
        return result
    
    def apply_retry_policy(
        self,
        operation: Callable,
        policy: RetryPolicy,
        max_retries: int = 3
    ) -> Any:
        """Apply retry policy to operation"""
        import time
        
        retries = 0
        delay = 1.0
        
        while retries <= max_retries:
            try:
                result = operation()
                return result
            except Exception as e:
                retries += 1
                
                if retries > max_retries or policy == RetryPolicy.NO_RETRY:
                    raise e
                
                # Apply delay based on policy
                if policy == RetryPolicy.IMMEDIATE:
                    continue
                elif policy == RetryPolicy.EXPONENTIAL_BACKOFF:
                    time.sleep(delay)
                    delay *= 2
                elif policy == RetryPolicy.FIXED_DELAY:
                    time.sleep(1.0)
        
        raise Exception(f"Operation failed after {max_retries} retries")
    
    def get_correction_stats(self) -> Dict[str, Any]:
        """Get correction statistics"""
        return {
            **self.stats,
            'feedback_loops': len(self.feedback_loops),
            'error_stats': self.error_handler.get_error_statistics(),
            'recent_corrections': [
                {
                    'correction_id': r.correction_id,
                    'strategy': r.strategy_used.value,
                    'success': r.success,
                    'iterations': r.iterations
                }
                for r in self.correction_history[-10:]
            ]
        }
    
    def get_convergence_report(self) -> Dict[str, Any]:
        """Get convergence report for feedback loops"""
        total_loops = len(self.feedback_loops)
        converged_loops = sum(1 for loop in self.feedback_loops.values() if loop.converged)
        
        return {
            'total_loops': total_loops,
            'converged_loops': converged_loops,
            'convergence_rate': converged_loops / total_loops if total_loops > 0 else 0.0,
            'average_iterations': sum(
                loop.iterations for loop in self.feedback_loops.values()
            ) / total_loops if total_loops > 0 else 0.0,
            'loops': [
                {
                    'loop_id': loop.loop_id,
                    'converged': loop.converged,
                    'iterations': loop.iterations,
                    'improvement_rate': loop.improvement_rate,
                    'current_value': loop.current_value,
                    'target_value': loop.target_value
                }
                for loop in self.feedback_loops.values()
            ]
        }
