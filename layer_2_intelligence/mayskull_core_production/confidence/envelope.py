"""
Confidence Envelope
===================

Multi-dimensional confidence representation for system outputs.

A single scalar confidence is insufficient. This provides orthogonal
uncertainty axes that can be independently tracked and calibrated.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from enum import Enum
from datetime import datetime

from ..core.exceptions import ValidationError, ErrorCode, create_error_context


class ConfidenceLevel(Enum):
    """Confidence level categories."""
    VERY_HIGH = "very_high"  # 0.9+
    HIGH = "high"            # 0.75-0.9
    MODERATE = "moderate"    # 0.5-0.75
    LOW = "low"              # 0.25-0.5
    VERY_LOW = "very_low"    # <0.25


@dataclass
class ConfidenceEnvelope:
    """Multi-dimensional confidence wrapper for outputs.
    
    Provides orthogonal uncertainty axes:
    - epistemic_uncertainty: Do we know enough to answer?
    - data_quality: Are inputs reliable?
    - model_agreement: Do reasoning paths agree?
    - temporal_relevance: Is this still true now?
    - adversarial_risk: Is domain hostile? (inverted - higher = riskier)
    - reasoning_consistency: Did we contradict ourselves?
    
    The overall score is computed, never directly set.
    
    Example:
        ```python
        confidence = ConfidenceEnvelope(
            epistemic_uncertainty=0.8,
            data_quality=0.9,
            model_agreement=0.85,
            temporal_relevance=1.0,
            adversarial_risk=0.2,
            reasoning_consistency=0.9
        )
        
        print(confidence.overall)  # Computed weighted average
        print(confidence.level)    # ConfidenceLevel.HIGH
        
        if confidence.abstention_recommended:
            # Handle low confidence case
            pass
        ```
    """
    
    # Component scores (0.0 - 1.0, higher = more confident)
    epistemic_uncertainty: float = 1.0
    data_quality: float = 1.0
    model_agreement: float = 1.0
    temporal_relevance: float = 1.0
    adversarial_risk: float = 0.0  # Inverted: 0 = safe, 1 = hostile
    reasoning_consistency: float = 1.0
    
    # Computed overall (never directly set)
    _overall: Optional[float] = field(default=None, repr=False)
    
    # Flags
    human_override: bool = False
    abstention_recommended: bool = False
    
    # Metadata
    notes: Dict[str, Any] = field(default_factory=dict)
    source_component: str = ""
    timestamp: float = field(default_factory=lambda: datetime.now().timestamp())
    
    def __post_init__(self):
        """Validate all component scores are in valid range [0.0, 1.0]."""
        # Clamp adversarial_risk (can come from external sources)
        self.adversarial_risk = max(0.0, min(1.0, self.adversarial_risk))
        
        # Validate all components
        components = [
            ("epistemic_uncertainty", self.epistemic_uncertainty),
            ("data_quality", self.data_quality),
            ("model_agreement", self.model_agreement),
            ("temporal_relevance", self.temporal_relevance),
            ("adversarial_risk", self.adversarial_risk),
            ("reasoning_consistency", self.reasoning_consistency),
        ]
        
        for name, value in components:
            if not (0.0 <= value <= 1.0):
                raise ValidationError(
                    message=f"Confidence component '{name}' must be in [0.0, 1.0], got {value}",
                    error_code=ErrorCode.VALIDATION_ERROR,
                    context=create_error_context(
                        component="confidence",
                        operation="validate",
                        metadata={"component": name, "value": value}
                    )
                )
    
    @property
    def overall(self) -> float:
        """Computed overall confidence.
        
        Uses weighted average of components with domain-specific weights.
        """
        if self._overall is not None:
            return self._overall
        return self._compute_overall()
    
    def _compute_overall(self) -> float:
        """Default overall computation using weighted average."""
        return (
            self.epistemic_uncertainty * 0.25 +
            self.data_quality * 0.20 +
            self.model_agreement * 0.20 +
            self.temporal_relevance * 0.15 +
            self.reasoning_consistency * 0.10 +
            (1.0 - self.adversarial_risk) * 0.10
        )
    
    def set_computed_overall(self, value: float) -> None:
        """Set computed overall (only by aggregator).
        
        Args:
            value: Overall confidence score (will be clamped to [0.0, 1.0])
        """
        self._overall = max(0.0, min(1.0, value))
    
    @property
    def level(self) -> ConfidenceLevel:
        """Get confidence level category based on overall score."""
        o = self.overall
        if o >= 0.9:
            return ConfidenceLevel.VERY_HIGH
        elif o >= 0.75:
            return ConfidenceLevel.HIGH
        elif o >= 0.5:
            return ConfidenceLevel.MODERATE
        elif o >= 0.25:
            return ConfidenceLevel.LOW
        return ConfidenceLevel.VERY_LOW
    
    def add_note(self, key: str, value: Any) -> None:
        """Add metadata note to envelope.
        
        Args:
            key: Note key
            value: Note value (any JSON-serializable type)
        """
        self.notes[key] = value
    
    def flag_abstention(self, reason: str = "") -> None:
        """Flag that system should abstain from answering.
        
        Args:
            reason: Optional reason for abstention
        """
        self.abstention_recommended = True
        if reason:
            self.add_note("abstention_reason", reason)
    
    def flag_human_override(self, by: str = "") -> None:
        """Flag that human override occurred.
        
        Args:
            by: Identifier of human who performed override
        """
        self.human_override = True
        if by:
            self.add_note("override_by", by)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary.
        
        Returns:
            Dictionary representation suitable for JSON serialization
        """
        return {
            "overall": self.overall,
            "level": self.level.value,
            "components": {
                "epistemic_uncertainty": self.epistemic_uncertainty,
                "data_quality": self.data_quality,
                "model_agreement": self.model_agreement,
                "temporal_relevance": self.temporal_relevance,
                "adversarial_risk": self.adversarial_risk,
                "reasoning_consistency": self.reasoning_consistency,
            },
            "flags": {
                "human_override": self.human_override,
                "abstention_recommended": self.abstention_recommended,
            },
            "metadata": {
                "source_component": self.source_component,
                "timestamp": self.timestamp,
                "notes": self.notes,
            },
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConfidenceEnvelope":
        """Deserialize from dictionary.
        
        Args:
            data: Dictionary representation
        
        Returns:
            ConfidenceEnvelope instance
        """
        components = data.get("components", {})
        flags = data.get("flags", {})
        metadata = data.get("metadata", {})
        
        envelope = cls(
            epistemic_uncertainty=components.get("epistemic_uncertainty", 1.0),
            data_quality=components.get("data_quality", 1.0),
            model_agreement=components.get("model_agreement", 1.0),
            temporal_relevance=components.get("temporal_relevance", 1.0),
            adversarial_risk=components.get("adversarial_risk", 0.0),
            reasoning_consistency=components.get("reasoning_consistency", 1.0),
            human_override=flags.get("human_override", False),
            abstention_recommended=flags.get("abstention_recommended", False),
            source_component=metadata.get("source_component", ""),
            timestamp=metadata.get("timestamp", datetime.now().timestamp()),
            notes=metadata.get("notes", {}),
        )
        
        # Set computed overall if present
        if "overall" in data:
            envelope.set_computed_overall(data["overall"])
        
        return envelope


__all__ = ['ConfidenceEnvelope', 'ConfidenceLevel']
