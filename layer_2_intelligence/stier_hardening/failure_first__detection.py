"""
Failure Detection
=================

Systematic detection of failures using signals and patterns.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

from .taxonomy import TaxonomyEntry, FailureTaxonomy, DEFAULT_TAXONOMY


class SignalType(Enum):
    """Types of failure signals."""
    EXCEPTION = "exception"
    METRIC = "metric"
    PATTERN = "pattern"
    TIMEOUT = "timeout"
    VALIDATION = "validation"


@dataclass
class FailureSignal:
    """A detected signal that may indicate failure."""
    signal_type: SignalType
    name: str
    value: Any
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DetectionResult:
    """Result of failure detection."""
    detected: bool
    failure_name: Optional[str] = None
    taxonomy_entry: Optional[TaxonomyEntry] = None
    signals: List[FailureSignal] = field(default_factory=list)
    confidence: float = 0.0


class FailureDetector:
    """Detects failures based on signals and taxonomy.
    
    Example:
        ```python
        detector = FailureDetector()
        
        signal = FailureSignal(
            signal_type=SignalType.EXCEPTION,
            name="timeout_error",
            value=TimeoutError("Request timed out")
        )
        
        result = detector.detect([signal])
        
        if result.detected:
            print(f"Detected: {result.failure_name}")
            print(f"Severity: {result.taxonomy_entry.severity}")
        ```
    """
    
    def __init__(self, taxonomy: Optional[FailureTaxonomy] = None):
        self.taxonomy = taxonomy or DEFAULT_TAXONOMY
    
    def detect(self, signals: List[FailureSignal]) -> DetectionResult:
        """Detect failures from signals."""
        signal_names = {s.name for s in signals}
        
        # Match signals to taxonomy entries
        for entry in self.taxonomy.entries.values():
            matches = signal_names.intersection(set(entry.detection_signals))
            if matches:
                confidence = len(matches) / len(entry.detection_signals)
                return DetectionResult(
                    detected=True,
                    failure_name=entry.name,
                    taxonomy_entry=entry,
                    signals=signals,
                    confidence=confidence
                )
        
        return DetectionResult(detected=False, signals=signals)


__all__ = ['FailureDetector', 'FailureSignal', 'DetectionResult', 'SignalType']
