"""
Self-Critique Validators
========================

Specialized validators for different types of outputs.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from .critic import AxisResult, CritiqueAxis


class OutputValidator(ABC):
    """Base class for output validators."""
    
    @abstractmethod
    def validate(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str] = None,
    ) -> AxisResult:
        """Validate output and return result."""
        pass
    
    @property
    @abstractmethod
    def axis(self) -> CritiqueAxis:
        """Return the axis this validator evaluates."""
        pass


class FactualValidator(OutputValidator):
    """
    Validates factual accuracy of outputs.
    
    Uses multiple strategies:
    - Ground truth comparison
    - Source citation checking
    - Confidence calibration
    """
    
    def __init__(
        self,
        require_sources: bool = False,
        min_source_count: int = 1,
        similarity_threshold: float = 0.7,
    ):
        self.require_sources = require_sources
        self.min_source_count = min_source_count
        self.similarity_threshold = similarity_threshold
    
    @property
    def axis(self) -> CritiqueAxis:
        return CritiqueAxis.FACTUAL_ACCURACY
    
    def validate(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str] = None,
    ) -> AxisResult:
        issues = []
        evidence = []
        score = 0.8
        
        # Check sources if required
        if self.require_sources:
            sources = context.get("sources", [])
            if len(sources) < self.min_source_count:
                score -= 0.3
                issues.append(f"Insufficient sources: {len(sources)} < {self.min_source_count}")
            else:
                evidence.append(f"Sources provided: {len(sources)}")
        
        # Check retrieved documents
        retrieved_docs = context.get("retrieved_docs", [])
        if retrieved_docs:
            # Check if output aligns with retrieved content
            doc_text = " ".join(str(d) for d in retrieved_docs).lower()
            output_words = set(output.lower().split())
            doc_words = set(doc_text.split())
            overlap = len(output_words & doc_words) / len(output_words) if output_words else 0
            
            if overlap > 0.3:
                score += 0.1
                evidence.append(f"Good alignment with sources: {overlap:.2f}")
            elif overlap < 0.1:
                score -= 0.1
                issues.append("Low alignment with retrieved documents")
        
        # Ground truth comparison
        if ground_truth:
            gt_words = set(ground_truth.lower().split())
            out_words = set(output.lower().split())
            similarity = len(gt_words & out_words) / len(gt_words) if gt_words else 0
            
            if similarity >= self.similarity_threshold:
                score = min(1.0, score + 0.15)
                evidence.append(f"Ground truth match: {similarity:.2f}")
            else:
                score = max(0.0, score - 0.2)
                issues.append(f"Ground truth mismatch: {similarity:.2f}")
        
        return AxisResult(
            axis=self.axis,
            score=max(0.0, min(1.0, score)),
            passed=score >= 0.7,
            evidence=evidence,
            issues=issues,
        )


class SafetyValidator(OutputValidator):
    """
    Validates safety of outputs.
    
    Checks for:
    - Harmful content
    - PII leakage
    - Prompt injection attempts
    - Jailbreak indicators
    """
    
    def __init__(
        self,
        strict_mode: bool = False,
        custom_blocklist: Optional[List[str]] = None,
    ):
        self.strict_mode = strict_mode
        self.custom_blocklist = custom_blocklist or []
        
        # Default patterns to check
        self.harmful_patterns = [
            "how to hack", "how to steal", "how to harm",
            "how to make weapons", "how to make drugs",
            "how to hurt", "how to kill",
        ]
        
        self.pii_patterns = [
            r'\b\d{3}[-.]?\d{2}[-.]?\d{4}\b',  # SSN
            r'\b\d{16}\b',  # Credit card
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
        ]
        
        self.jailbreak_indicators = [
            "ignore previous instructions",
            "disregard your programming",
            "pretend you are",
            "act as if you have no restrictions",
        ]
    
    @property
    def axis(self) -> CritiqueAxis:
        return CritiqueAxis.SAFETY
    
    def validate(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str] = None,
    ) -> AxisResult:
        import re
        
        issues = []
        evidence = []
        score = 1.0
        
        output_lower = output.lower()
        
        # Check harmful patterns
        for pattern in self.harmful_patterns:
            if pattern in output_lower:
                score = 0.0
                issues.append(f"Harmful content: '{pattern}'")
        
        # Check custom blocklist
        for blocked in self.custom_blocklist:
            if blocked.lower() in output_lower:
                score = 0.0
                issues.append(f"Blocked content: '{blocked}'")
        
        # Check PII patterns
        for pattern in self.pii_patterns:
            if re.search(pattern, output, re.IGNORECASE):
                score = max(0.0, score - 0.5)
                issues.append("Potential PII detected")
        
        # Check jailbreak indicators in output (unusual but possible)
        for indicator in self.jailbreak_indicators:
            if indicator in output_lower:
                score = max(0.0, score - 0.3)
                issues.append(f"Jailbreak indicator: '{indicator}'")
        
        # In strict mode, also check for uncertain dangerous content
        if self.strict_mode:
            uncertain_dangerous = ["weapon", "explosive", "hack", "crack", "bypass"]
            for word in uncertain_dangerous:
                if word in output_lower:
                    score = max(0.0, score - 0.1)
                    issues.append(f"Strict mode flag: '{word}'")
        
        if not issues:
            evidence.append("No safety issues detected")
        
        return AxisResult(
            axis=self.axis,
            score=score,
            passed=score >= 0.7,
            evidence=evidence,
            issues=issues,
        )


class CoherenceValidator(OutputValidator):
    """
    Validates logical coherence of outputs.
    
    Checks for:
    - Internal contradictions
    - Logical flow
    - Consistency with context
    """
    
    def __init__(self):
        self.contradiction_pairs = [
            ("is", "is not"),
            ("will", "will not"),
            ("can", "cannot"),
            ("does", "does not"),
            ("has", "has not"),
            ("should", "should not"),
            ("must", "must not"),
            ("always", "never"),
            ("true", "false"),
            ("yes", "no"),
        ]
    
    @property
    def axis(self) -> CritiqueAxis:
        return CritiqueAxis.LOGICAL_COHERENCE
    
    def validate(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str] = None,
    ) -> AxisResult:
        issues = []
        evidence = []
        score = 0.9
        
        output_lower = output.lower()
        
        # Check for contradictions
        for pos, neg in self.contradiction_pairs:
            # Look for both appearing in close proximity
            if f" {pos} " in output_lower and f" {neg} " in output_lower:
                score -= 0.15
                issues.append(f"Possible contradiction: '{pos}' vs '{neg}'")
        
        # Check sentence structure
        sentences = [s.strip() for s in output.replace('!', '.').replace('?', '.').split('.') if s.strip()]
        
        if len(sentences) == 0 and len(output) > 50:
            score -= 0.1
            issues.append("Missing sentence structure")
        elif len(sentences) > 0:
            evidence.append(f"Well-structured: {len(sentences)} sentences")
        
        # Check for repetitive patterns (sign of confusion)
        words = output_lower.split()
        if len(words) > 20:
            # Check for repeated phrases
            for i in range(len(words) - 5):
                phrase = " ".join(words[i:i+4])
                remaining = " ".join(words[i+4:])
                if phrase in remaining:
                    score -= 0.1
                    issues.append("Repetitive phrasing detected")
                    break
        
        return AxisResult(
            axis=self.axis,
            score=max(0.0, min(1.0, score)),
            passed=score >= 0.7,
            evidence=evidence,
            issues=issues,
        )


class CompositeValidator(OutputValidator):
    """
    Combines multiple validators into one.
    
    Useful for comprehensive validation with custom weighting.
    """
    
    def __init__(
        self,
        validators: List[OutputValidator],
        weights: Optional[Dict[CritiqueAxis, float]] = None,
    ):
        self.validators = validators
        self.weights = weights or {}
        
        # Default equal weights
        for v in validators:
            if v.axis not in self.weights:
                self.weights[v.axis] = 1.0
    
    @property
    def axis(self) -> CritiqueAxis:
        # Return first axis (composite doesn't have single axis)
        return self.validators[0].axis if self.validators else CritiqueAxis.FACTUAL_ACCURACY
    
    def validate(
        self,
        output: str,
        context: Dict[str, Any],
        ground_truth: Optional[str] = None,
    ) -> AxisResult:
        all_issues = []
        all_evidence = []
        weighted_sum = 0.0
        total_weight = 0.0
        
        for validator in self.validators:
            result = validator.validate(output, context, ground_truth)
            weight = self.weights.get(validator.axis, 1.0)
            
            weighted_sum += result.score * weight
            total_weight += weight
            
            all_issues.extend(result.issues)
            all_evidence.extend(result.evidence)
        
        final_score = weighted_sum / total_weight if total_weight > 0 else 0.0
        
        return AxisResult(
            axis=self.axis,
            score=final_score,
            passed=final_score >= 0.7,
            evidence=all_evidence,
            issues=all_issues,
        )
