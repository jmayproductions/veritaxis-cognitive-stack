"""
ConfidenceEnvelope - The Trust Contract
========================================

Canonical, system-wide uncertainty object that every output must carry.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from enum import Enum
import sys
from pathlib import Path

# Import exceptions directly without going through core/__init__.py
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))

from exceptions import NormalizationError, RangeViolationError


class ConfidenceLevel(Enum):
    """Confidence level categories."""
    VERY_HIGH = "very_high"  # 0.9+
    HIGH = "high"            # 0.75-0.9
    MODERATE = "moderate"    # 0.5-0.75
    LOW = "low"              # 0.25-0.5
    VERY_LOW = "very_low"    # <0.25


@dataclass
class ConfidenceEnvelope:
    """
    Multi-dimensional confidence object.
    
    Single scalar confidence is a lie. This provides orthogonal uncertainty axes.
    Rule: overall is computed, never directly set.
    
    HARDENING (Phase 1):
    - Validates all components in [0.0, 1.0]
    - Clamps adversarial_risk to [0.0, 1.0]
    - Validates computed overall stays in [0.0, 1.0]
    """
    
    # Component scores (0.0 - 1.0, higher = more confident)
    epistemic_uncertainty: float = 1.0      # Do we know enough to answer?
    data_quality: float = 1.0               # Are inputs reliable?
    model_agreement: float = 1.0            # Do reasoning paths agree?
    temporal_relevance: float = 1.0         # Is this still true now?
    adversarial_risk: float = 0.0           # Is domain hostile? (inverted)
    reasoning_consistency: float = 1.0      # Did we contradict ourselves?
    
    # Computed (never directly set)
    _overall: Optional[float] = field(default=None, repr=False)
    
    # Flags
    human_override: bool = False
    abstention_recommended: bool = False
    
    # Metadata
    notes: Dict[str, Any] = field(default_factory=dict)
    source_node: str = ""
    timestamp: float = 0.0
    
    def __post_init__(self):
        """Validate all component scores are in valid range [0.0, 1.0]."""
        # CRITICAL CONF-002: Clamp adversarial_risk to [0.0, 1.0] FIRST
        # (adversarial_risk can come from external sources and may exceed bounds)
        self.adversarial_risk = max(0.0, min(1.0, self.adversarial_risk))
        
        # CRITICAL CONF-001: Validate all components in [0.0, 1.0]
        components = [
            ("epistemic_uncertainty", self.epistemic_uncertainty),
            ("data_quality", self.data_quality),
            ("model_agreement", self.model_agreement),
            ("temporal_relevance", self.temporal_relevance),
            ("adversarial_risk", self.adversarial_risk),
            ("reasoning_consistency", self.reasoning_consistency),
        ]
        
        for name, value in components:
            if value < 0.0 or value > 1.0:
                raise NormalizationError(
                    message=f"{name} must be in [0.0, 1.0], got {value}",
                    error_code="COMPONENT_OUT_OF_RANGE",
                    module="confidence",
                    context={"component": name, "value": value},
                )
    
    @property
    def overall(self) -> float:
        """Computed overall confidence. Never directly asserted."""
        if self._overall is not None:
            return self._overall
        return self._compute_overall()
    
    def _compute_overall(self) -> float:
        """Default overall computation."""
        return (
            self.epistemic_uncertainty * 0.25 +
            self.data_quality * 0.20 +
            self.model_agreement * 0.20 +
            self.temporal_relevance * 0.15 +
            self.reasoning_consistency * 0.10 +
            (1.0 - self.adversarial_risk) * 0.10
        )
    
    def set_computed_overall(self, value: float) -> None:
        """Set the computed overall (only by aggregator)."""
        self._overall = max(0.0, min(1.0, value))
    
    @property
    def level(self) -> ConfidenceLevel:
        """Get confidence level category."""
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
        """Add a note to the envelope."""
        self.notes[key] = value
    
    def flag_abstention(self, reason: str = "") -> None:
        """Flag that abstention is recommended."""
        self.abstention_recommended = True
        if reason:
            self.add_note("abstention_reason", reason)
    
    def flag_human_override(self, by: str = "") -> None:
        """Flag that human override occurred."""
        self.human_override = True
        if by:
            self.add_note("override_by", by)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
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
            "human_override": self.human_override,
            "abstention_recommended": self.abstention_recommended,
            "notes": self.notes,
            "source_node": self.source_node,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConfidenceEnvelope":
        """Deserialize from dictionary."""
        components = data.get("components", {})
        return cls(
            epistemic_uncertainty=components.get("epistemic_uncertainty", 1.0),
            data_quality=components.get("data_quality", 1.0),
            model_agreement=components.get("model_agreement", 1.0),
            temporal_relevance=components.get("temporal_relevance", 1.0),
            adversarial_risk=components.get("adversarial_risk", 0.0),
            reasoning_consistency=components.get("reasoning_consistency", 1.0),
            human_override=data.get("human_override", False),
            abstention_recommended=data.get("abstention_recommended", False),
            notes=data.get("notes", {}),
            source_node=data.get("source_node", ""),
        )
    
    def merge_with(self, other: "ConfidenceEnvelope") -> "ConfidenceEnvelope":
        """Merge with another envelope (takes minimum of each component)."""
        return ConfidenceEnvelope(
            epistemic_uncertainty=min(self.epistemic_uncertainty, other.epistemic_uncertainty),
            data_quality=min(self.data_quality, other.data_quality),
            model_agreement=min(self.model_agreement, other.model_agreement),
            temporal_relevance=min(self.temporal_relevance, other.temporal_relevance),
            adversarial_risk=max(self.adversarial_risk, other.adversarial_risk),
            reasoning_consistency=min(self.reasoning_consistency, other.reasoning_consistency),
            human_override=self.human_override or other.human_override,
            abstention_recommended=self.abstention_recommended or other.abstention_recommended,
            notes={**self.notes, **other.notes},
        )


def create_envelope(**kwargs) -> ConfidenceEnvelope:
    """Factory function to create a ConfidenceEnvelope."""
    return ConfidenceEnvelope(**kwargs)


def create_high_confidence() -> ConfidenceEnvelope:
    """Create a high-confidence envelope."""
    return ConfidenceEnvelope()


def create_low_confidence(reason: str = "") -> ConfidenceEnvelope:
    """Create a low-confidence envelope."""
    env = ConfidenceEnvelope(
        epistemic_uncertainty=0.3,
        data_quality=0.4,
        model_agreement=0.5,
    )
    if reason:
        env.add_note("low_confidence_reason", reason)
    return env


def create_uncertain(reason: str = "") -> ConfidenceEnvelope:
    """Create an uncertain envelope (recommends abstention)."""
    env = ConfidenceEnvelope(
        epistemic_uncertainty=0.2,
        data_quality=0.3,
        model_agreement=0.3,
    )
    env.flag_abstention(reason or "High uncertainty")
    return env
