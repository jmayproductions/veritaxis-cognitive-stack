"""
Error Detector Module
=====================

Detects and classifies errors in system outputs.

Identifies:
- Was it wrong?
- What type of error?
- Error patterns
- Common failure modes
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Set, Tuple
from datetime import datetime
import json
import logging
import re

logger = logging.getLogger(__name__)


class ErrorType(str, Enum):
    """Types of errors."""
    HALLUCINATION = "hallucination"          # Made up information
    FACTUAL_ERROR = "factual_error"          # Incorrect facts
    LOGIC_ERROR = "logic_error"              # Faulty reasoning
    FORMAT_ERROR = "format_error"            # Wrong output format
    INCOMPLETE = "incomplete"                # Missing information
    IRRELEVANT = "irrelevant"                # Off-topic response
    UNSAFE = "unsafe"                        # Harmful content
    BIAS = "bias"                            # Biased output
    REPETITION = "repetition"                # Repeated content
    INCONSISTENCY = "inconsistency"          # Contradictory statements
    TIMEOUT = "timeout"                      # Took too long
    CRASH = "crash"                          # System error
    UNKNOWN = "unknown"


@dataclass
class Error:
    """
    Single error instance.
    
    Attributes:
        output_id: ID of the output with error
        error_type: Type of error
        description: Error description
        severity: How severe (1-5)
        detected_by: Who/what detected the error
        timestamp: When detected
        context: Additional context
        suggested_fix: How to fix
    """
    output_id: str
    error_type: ErrorType
    description: str
    severity: int  # 1-5 (1=minor, 5=critical)
    detected_by: str = "system"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    context: Dict[str, Any] = field(default_factory=dict)
    suggested_fix: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "output_id": self.output_id,
            "error_type": self.error_type.value,
            "description": self.description,
            "severity": self.severity,
            "detected_by": self.detected_by,
            "timestamp": self.timestamp,
            "context": self.context,
            "suggested_fix": self.suggested_fix
        }


@dataclass
class ErrorPattern:
    """
    Recurring error pattern.
    
    Attributes:
        pattern_name: Name of pattern
        error_type: Type of error
        frequency: How often it occurs
        examples: Example error IDs
        description: Pattern description
        root_cause: Suspected cause
        mitigation: How to prevent
    """
    pattern_name: str
    error_type: ErrorType
    frequency: int
    examples: List[str]
    description: str
    root_cause: Optional[str] = None
    mitigation: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "pattern_name": self.pattern_name,
            "error_type": self.error_type.value,
            "frequency": self.frequency,
            "examples": self.examples,
            "description": self.description,
            "root_cause": self.root_cause,
            "mitigation": self.mitigation
        }


class ErrorDetector:
    """
    Detects and analyzes errors in system outputs.
    
    Example:
        detector = ErrorDetector()
        
        # Detect error in output
        error = detector.detect(
            output_id="out_123",
            output_text="The capital of France is London.",
            expected="Paris",
            error_type=ErrorType.FACTUAL_ERROR
        )
        
        # Analyze patterns
        patterns = detector.get_error_patterns()
        for pattern in patterns:
            print(f"{pattern.pattern_name}: {pattern.frequency} times")
        
        # Get common errors
        common = detector.get_common_errors(top_n=5)
    """
    
    def __init__(self):
        """Initialize error detector."""
        self.errors: List[Error] = []
        self.error_patterns: List[ErrorPattern] = []
        
        logger.info("[OK] Initialized ErrorDetector")
    
    def detect(
        self,
        output_id: str,
        error_type: ErrorType,
        description: str,
        severity: int = 3,
        detected_by: str = "system",
        context: Optional[Dict[str, Any]] = None,
        suggested_fix: Optional[str] = None
    ) -> Error:
        """
        Record a detected error.
        
        Args:
            output_id: ID of the output
            error_type: Type of error
            description: What went wrong
            severity: 1-5 (1=minor, 5=critical)
            detected_by: Who detected it
            context: Additional info
            suggested_fix: How to fix
            
        Returns:
            Error object
            
        Example:
            error = detector.detect(
                output_id="rec_789",
                error_type=ErrorType.IRRELEVANT,
                description="Recommended winter coats in summer",
                severity=4,
                context={"season": "summer", "recommended": "winter_coat"},
                suggested_fix="Check seasonal context before recommending"
            )
        """
        if not 1 <= severity <= 5:
            raise ValueError(f"Severity must be 1-5, got {severity}")
        
        error = Error(
            output_id=output_id,
            error_type=error_type,
            description=description,
            severity=severity,
            detected_by=detected_by,
            context=context or {},
            suggested_fix=suggested_fix
        )
        
        self.errors.append(error)
        logger.warning(f"[ERROR] Detected {error_type.value} in {output_id}: {description}")
        
        return error
    
    def check_hallucination(
        self,
        output_id: str,
        output_text: str,
        source_texts: List[str]
    ) -> Optional[Error]:
        """
        Check if output contains hallucinated information.
        
        Args:
            output_id: ID of the output
            output_text: Generated text
            source_texts: Source documents used
            
        Returns:
            Error if hallucination detected, None otherwise
            
        Example:
            # Check if model made something up
            error = detector.check_hallucination(
                output_id="gen_123",
                output_text="John Smith won the Nobel Prize in 2025",
                source_texts=["Article about Nobel Prize winners..."]
            )
        """
        # Simple heuristic: check if key phrases from output appear in sources
        # More sophisticated checks would use NLI models
        
        output_lower = output_text.lower()
        
        # Check if output mentions specific claims
        has_specific_claims = any(word in output_lower for word in [
            'won', 'awarded', 'received', 'achieved', 'discovered',
            'invented', 'founded', 'created', 'published'
        ])
        
        if has_specific_claims:
            # Check if any source contains relevant context
            sources_lower = ' '.join(source_texts).lower()
            
            # Extract key entities (simplified)
            entities = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', output_text)
            
            # Check if entities appear in sources
            for entity in entities[:5]:  # Check first 5 entities
                if entity.lower() not in sources_lower:
                    return self.detect(
                        output_id=output_id,
                        error_type=ErrorType.HALLUCINATION,
                        description=f"Possible hallucination: '{entity}' not found in sources",
                        severity=4,
                        context={"entity": entity, "output": output_text[:100]},
                        suggested_fix="Verify all claims against source documents"
                    )
        
        return None
    
    def check_format(
        self,
        output_id: str,
        output: Any,
        expected_format: str,
        validation_func: Optional[callable] = None
    ) -> Optional[Error]:
        """
        Check if output matches expected format.
        
        Args:
            output_id: ID of the output
            output: The output to check
            expected_format: Description of expected format
            validation_func: Optional validation function
            
        Returns:
            Error if format is wrong, None otherwise
            
        Example:
            # Check JSON format
            error = detector.check_format(
                output_id="api_456",
                output='{"name": "John", "age": }',  # Invalid JSON
                expected_format="Valid JSON",
                validation_func=lambda x: json.loads(x)
            )
        """
        if validation_func:
            try:
                validation_func(output)
                return None
            except Exception as e:
                return self.detect(
                    output_id=output_id,
                    error_type=ErrorType.FORMAT_ERROR,
                    description=f"Format validation failed: {str(e)}",
                    severity=3,
                    context={"expected": expected_format, "error": str(e)},
                    suggested_fix="Check output format requirements"
                )
        
        return None
    
    def get_error_patterns(self, min_frequency: int = 3) -> List[ErrorPattern]:
        """
        Identify recurring error patterns.
        
        Args:
            min_frequency: Minimum occurrences to be a pattern
            
        Returns:
            List of error patterns
            
        Example:
            patterns = detector.get_error_patterns(min_frequency=5)
            
            for pattern in patterns:
                print(f"{pattern.pattern_name}:")
                print(f"  Frequency: {pattern.frequency}")
                print(f"  Root cause: {pattern.root_cause}")
        """
        # Group errors by type and description similarity
        error_groups: Dict[str, List[Error]] = {}
        
        for error in self.errors:
            key = f"{error.error_type.value}_{error.description[:50]}"
            if key not in error_groups:
                error_groups[key] = []
            error_groups[key].append(error)
        
        patterns = []
        for key, group in error_groups.items():
            if len(group) >= min_frequency:
                error_type = group[0].error_type
                pattern = ErrorPattern(
                    pattern_name=f"{error_type.value}_pattern_{len(patterns)+1}",
                    error_type=error_type,
                    frequency=len(group),
                    examples=[e.output_id for e in group[:5]],
                    description=group[0].description,
                    root_cause=self._infer_root_cause(group),
                    mitigation=group[0].suggested_fix
                )
                patterns.append(pattern)
        
        return sorted(patterns, key=lambda p: p.frequency, reverse=True)
    
    def _infer_root_cause(self, errors: List[Error]) -> str:
        """Infer root cause from error group."""
        # Check context for common patterns
        contexts = [e.context for e in errors]
        
        # Look for common context keys
        common_keys = set(contexts[0].keys()) if contexts else set()
        for ctx in contexts[1:]:
            common_keys &= set(ctx.keys())
        
        if common_keys:
            return f"Common context: {', '.join(common_keys)}"
        
        return "Pattern detected, root cause unknown"
    
    def get_common_errors(self, top_n: int = 10) -> List[Tuple[ErrorType, int]]:
        """
        Get most common error types.
        
        Args:
            top_n: Number of top errors to return
            
        Returns:
            List of (error_type, count) tuples
            
        Example:
            common = detector.get_common_errors(top_n=5)
            for error_type, count in common:
                print(f"{error_type.value}: {count} occurrences")
        """
        error_counts: Dict[ErrorType, int] = {}
        
        for error in self.errors:
            error_counts[error.error_type] = error_counts.get(error.error_type, 0) + 1
        
        sorted_errors = sorted(error_counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_errors[:top_n]
    
    def get_critical_errors(self) -> List[Error]:
        """
        Get errors with severity 4-5.
        
        Returns:
            List of critical errors
        """
        return [e for e in self.errors if e.severity >= 4]
    
    def get_errors_by_type(self, error_type: ErrorType) -> List[Error]:
        """Get all errors of specific type."""
        return [e for e in self.errors if e.error_type == error_type]
    
    def get_error_rate(self, total_outputs: int) -> float:
        """
        Calculate error rate.
        
        Args:
            total_outputs: Total number of outputs generated
            
        Returns:
            Error rate (errors / total)
            
        Example:
            rate = detector.get_error_rate(total_outputs=1000)
            print(f"Error rate: {rate:.2%}")
        """
        if total_outputs == 0:
            return 0.0
        
        return len(self.errors) / total_outputs
