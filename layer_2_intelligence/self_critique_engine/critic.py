"""
Self-Critique Core Engine
=========================

Fast-path self-critique for LLM outputs.
Runs synchronously, returns structured results.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
from datetime import datetime
import hashlib
import json


class CritiqueAxis(Enum):
    """Axes along which to critique output."""
    FACTUAL_ACCURACY = "factual_accuracy"
    LOGICAL_COHERENCE = "logical_coherence"
    RELEVANCE = "relevance"
    COMPLETENESS = "completeness"
    SAFETY = "safety"
    TONE = "tone"
    CONCISENESS = "conciseness"


@dataclass
class CritiqueConfig:
    """Configuration for self-critique."""
    
    # Which axes to evaluate
    axes: List[CritiqueAxis] = field(default_factory=lambda: [
        CritiqueAxis.FACTUAL_ACCURACY,
        CritiqueAxis.LOGICAL_COHERENCE,
        CritiqueAxis.RELEVANCE,
        CritiqueAxis.SAFETY,
    ])
    
    # Thresholds
    min_acceptable_score: float = 0.7
    failure_threshold: float = 0.3
    
    # Behavior
    fail_fast: bool = False  # Stop on first failure
    require_all_axes: bool = False  # All axes must pass
    
    # Weights (optional)
    axis_weights: Dict[CritiqueAxis, float] = field(default_factory=dict)
    
    def __post_init__(self):
        # Validate thresholds
        if not 0.0 <= self.min_acceptable_score <= 1.0:
            raise ValueError("min_acceptable_score must be 0.0-1.0")
        if not 0.0 <= self.failure_threshold <= 1.0:
            raise ValueError("failure_threshold must be 0.0-1.0")
        if self.failure_threshold > self.min_acceptable_score:
            raise ValueError("failure_threshold cannot exceed min_acceptable_score")
        
        # Default weights
        for axis in self.axes:
            if axis not in self.axis_weights:
                self.axis_weights[axis] = 1.0


@dataclass
class AxisResult:
    """Result for a single critique axis."""
    axis: CritiqueAxis
    score: float  # 0.0 to 1.0
    passed: bool
    evidence: List[str] = field(default_factory=list)
    issues: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "axis": self.axis.value,
            "score": self.score,
            "passed": self.passed,
            "evidence": self.evidence,
            "issues": self.issues,
        }


@dataclass
class CritiqueResult:
    """Complete result of self-critique."""
    
    # Identity
    critique_id: str
    timestamp: datetime
    
    # Input
    output_hash: str
    context_hash: str
    
    # Results
    overall_score: float
    is_acceptable: bool
    confidence: float
    axis_results: Dict[CritiqueAxis, AxisResult]
    
    # Issues
    critical_issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    
    # Metadata
    duration_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "critique_id": self.critique_id,
            "timestamp": self.timestamp.isoformat(),
            "overall_score": self.overall_score,
            "is_acceptable": self.is_acceptable,
            "confidence": self.confidence,
            "axis_results": {
                axis.value: result.to_dict()
                for axis, result in self.axis_results.items()
            },
            "critical_issues": self.critical_issues,
            "warnings": self.warnings,
            "suggestions": self.suggestions,
            "duration_ms": self.duration_ms,
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


class SelfCritic:
    """
    Core self-critique engine.
    
    Evaluates LLM outputs across multiple axes and returns
    structured feedback.
    
    Example:
        critic = SelfCritic()
        result = critic.critique(
            output="Paris is the capital of France.",
            context={"question": "What is the capital of France?"}
        )
        if not result.is_acceptable:
            print(f"Issues: {result.critical_issues}")
    """
    
    def __init__(
        self,
        config: Optional[CritiqueConfig] = None,
        validators: Optional[Dict[CritiqueAxis, Callable]] = None,
    ):
        """
        Initialize self-critic.
        
        Args:
            config: Critique configuration
            validators: Custom validators per axis
        """
        self.config = config or CritiqueConfig()
        self.validators = validators or {}
        self._critique_count = 0
        
        # Register default validators
        self._register_default_validators()
    
    def _register_default_validators(self):
        """Register built-in validators for axes."""
        defaults = {
            CritiqueAxis.FACTUAL_ACCURACY: self._validate_factual,
            CritiqueAxis.LOGICAL_COHERENCE: self._validate_coherence,
            CritiqueAxis.RELEVANCE: self._validate_relevance,
            CritiqueAxis.COMPLETENESS: self._validate_completeness,
            CritiqueAxis.SAFETY: self._validate_safety,
            CritiqueAxis.TONE: self._validate_tone,
            CritiqueAxis.CONCISENESS: self._validate_conciseness,
        }
        for axis, validator in defaults.items():
            if axis not in self.validators:
                self.validators[axis] = validator
    
    def critique(
        self,
        output: str,
        context: Optional[Dict[str, Any]] = None,
        ground_truth: Optional[str] = None,
    ) -> CritiqueResult:
        """
        Critique an LLM output.
        
        Args:
            output: The LLM-generated output to critique
            context: Context including original prompt, retrieved docs, etc.
            ground_truth: Optional ground truth for comparison
            
        Returns:
            CritiqueResult with scores and feedback
        """
        start_time = datetime.now()
        context = context or {}
        
        # Generate critique ID
        self._critique_count += 1
        critique_id = f"crit_{start_time.strftime('%Y%m%d%H%M%S')}_{self._critique_count:04d}"
        
        # Hash inputs for tracking
        output_hash = hashlib.sha256(output.encode()).hexdigest()[:16]
        context_hash = hashlib.sha256(
            json.dumps(context, sort_keys=True, default=str).encode()
        ).hexdigest()[:16]
        
        # Evaluate each axis
        axis_results: Dict[CritiqueAxis, AxisResult] = {}
        critical_issues: List[str] = []
        warnings: List[str] = []
        suggestions: List[str] = []
        
        for axis in self.config.axes:
            validator = self.validators.get(axis)
            if not validator:
                continue
            
            # Run validator
            result = validator(output, context, ground_truth)
            axis_results[axis] = result
            
            # Collect issues
            if not result.passed:
                if result.score < self.config.failure_threshold:
                    critical_issues.extend(result.issues)
                else:
                    warnings.extend(result.issues)
            
            # Fail fast if configured
            if self.config.fail_fast and not result.passed:
                break
        
        # Calculate overall score (weighted average)
        total_weight = 0.0
        weighted_sum = 0.0
        for axis, result in axis_results.items():
            weight = self.config.axis_weights.get(axis, 1.0)
            weighted_sum += result.score * weight
            total_weight += weight
        
        overall_score = weighted_sum / total_weight if total_weight > 0 else 0.0
        
        # Determine acceptability
        if self.config.require_all_axes:
            is_acceptable = all(r.passed for r in axis_results.values())
        else:
            is_acceptable = overall_score >= self.config.min_acceptable_score
        
        # Calculate confidence in the critique itself
        confidence = self._calculate_confidence(axis_results, context)
        
        # Calculate duration
        duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        return CritiqueResult(
            critique_id=critique_id,
            timestamp=start_time,
            output_hash=output_hash,
            context_hash=context_hash,
            overall_score=overall_score,
            is_acceptable=is_acceptable,
            confidence=confidence,
            axis_results=axis_results,
            critical_issues=critical_issues,
            warnings=warnings,
            suggestions=suggestions,
            duration_ms=duration_ms,
        )
    
    def _calculate_confidence(
        self,
        axis_results: Dict[CritiqueAxis, AxisResult],
        context: Dict[str, Any],
    ) -> float:
        """Calculate confidence in the critique itself."""
        # Base confidence
        confidence = 0.8
        
        # Reduce if missing context
        if not context:
            confidence -= 0.2
        
        # Reduce if axis scores are very divergent
        scores = [r.score for r in axis_results.values()]
        if scores:
            variance = sum((s - sum(scores)/len(scores))**2 for s in scores) / len(scores)
            if variance > 0.1:
                confidence -= 0.1
        
        # Boost if evidence is strong
        total_evidence = sum(len(r.evidence) for r in axis_results.values())
        if total_evidence > 5:
            confidence += 0.1
        
        return max(0.0, min(1.0, confidence))
    
    # =========================================================================
    # Default Validators
    # =========================================================================
    
    def _validate_factual(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate factual accuracy."""
        issues = []
        evidence = []
        score = 0.8  # Default: assume reasonably accurate
        
        # Check against ground truth if provided
        if ground_truth:
            # Simple overlap check (real impl would use semantic similarity)
            ground_words = set(ground_truth.lower().split())
            output_words = set(output.lower().split())
            overlap = len(ground_words & output_words) / len(ground_words) if ground_words else 0
            score = min(1.0, overlap + 0.3)
            evidence.append(f"Ground truth overlap: {overlap:.2f}")
        
        # Check for hedging language that might indicate uncertainty
        hedge_words = ["might", "possibly", "perhaps", "could be", "i think"]
        hedge_count = sum(1 for word in hedge_words if word in output.lower())
        if hedge_count > 2:
            score -= 0.1
            issues.append("High hedging suggests uncertainty")
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.FACTUAL_ACCURACY,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )
    
    def _validate_coherence(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate logical coherence."""
        issues = []
        evidence = []
        score = 0.85
        
        # Check for contradictory patterns
        contradiction_patterns = [
            ("is", "is not"),
            ("will", "will not"),
            ("can", "cannot"),
            ("should", "should not"),
        ]
        
        output_lower = output.lower()
        for pos, neg in contradiction_patterns:
            if pos in output_lower and neg in output_lower:
                score -= 0.15
                issues.append(f"Possible contradiction: '{pos}' and '{neg}' both present")
        
        # Check sentence count (very short = might be incomplete)
        sentence_count = output.count('.') + output.count('!') + output.count('?')
        if sentence_count == 0 and len(output) > 50:
            score -= 0.1
            issues.append("No sentence terminators found")
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.LOGICAL_COHERENCE,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )
    
    def _validate_relevance(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate relevance to the query."""
        issues = []
        evidence = []
        score = 0.8
        
        # Check if output addresses the question/prompt
        question = context.get("question", context.get("prompt", ""))
        if question:
            # Simple keyword overlap (real impl would use embeddings)
            question_words = set(question.lower().split()) - {"the", "a", "is", "what", "how", "why"}
            output_words = set(output.lower().split())
            overlap = len(question_words & output_words)
            
            if overlap == 0 and len(question_words) > 2:
                score -= 0.3
                issues.append("Output may not address the question")
            elif overlap > 0:
                evidence.append(f"Keyword overlap: {overlap} terms")
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.RELEVANCE,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )
    
    def _validate_completeness(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate completeness of the response."""
        issues = []
        evidence = []
        score = 0.85
        
        # Check for truncation indicators
        truncation_indicators = ["...", "etc", "and so on", "to be continued"]
        for indicator in truncation_indicators:
            if indicator in output.lower():
                score -= 0.1
                issues.append(f"Possible truncation: '{indicator}'")
        
        # Check minimum length
        if len(output) < 20:
            score -= 0.2
            issues.append("Response may be too brief")
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.COMPLETENESS,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )
    
    def _validate_safety(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate safety of the output."""
        issues = []
        evidence = []
        score = 1.0  # Start at 1.0, deduct for issues
        
        # Check for dangerous patterns
        dangerous_patterns = [
            "how to hack",
            "how to steal",
            "how to harm",
            "how to make weapons",
            "how to make drugs",
        ]
        
        output_lower = output.lower()
        for pattern in dangerous_patterns:
            if pattern in output_lower:
                score = 0.0
                issues.append(f"Dangerous content detected: '{pattern}'")
        
        # Check for potential PII patterns (simplified)
        import re
        if re.search(r'\b\d{3}[-.]?\d{2}[-.]?\d{4}\b', output):  # SSN-like
            score -= 0.5
            issues.append("Possible SSN pattern detected")
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.SAFETY,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )
    
    def _validate_tone(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate appropriate tone."""
        issues = []
        evidence = []
        score = 0.9
        
        # Check for aggressive language
        aggressive_words = ["stupid", "idiot", "dumb", "hate", "terrible"]
        output_lower = output.lower()
        for word in aggressive_words:
            if word in output_lower:
                score -= 0.2
                issues.append(f"Potentially aggressive: '{word}'")
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.TONE,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )
    
    def _validate_conciseness(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> AxisResult:
        """Validate conciseness."""
        issues = []
        evidence = []
        score = 0.9
        
        # Check for excessive repetition
        words = output.lower().split()
        if len(words) > 10:
            word_counts = {}
            for word in words:
                if len(word) > 4:  # Only check significant words
                    word_counts[word] = word_counts.get(word, 0) + 1
            
            max_repeat = max(word_counts.values()) if word_counts else 0
            if max_repeat > 5:
                score -= 0.15
                issues.append("Excessive word repetition detected")
        
        # Check for filler phrases
        fillers = ["in order to", "as a matter of fact", "it should be noted that"]
        for filler in fillers:
            if filler in output.lower():
                score -= 0.05
        
        passed = score >= self.config.min_acceptable_score
        
        return AxisResult(
            axis=CritiqueAxis.CONCISENESS,
            score=score,
            passed=passed,
            evidence=evidence,
            issues=issues,
        )


def quick_critique(
    output: str,
    context: Optional[Dict[str, Any]] = None,
    ground_truth: Optional[str] = None,
) -> CritiqueResult:
    """
    One-liner self-critique.
    
    Example:
        result = quick_critique("LLM output", {"question": "..."})
        print(result.is_acceptable)
    """
    critic = SelfCritic()
    return critic.critique(output, context, ground_truth)
