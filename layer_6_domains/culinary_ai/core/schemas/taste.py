"""
YES_CHEF Core Schemas - Taste & Palate Data
Canonical data structures for taste profiling, calibration, and preferences.
"""

from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional


class TasteAxis(Enum):
    """Enumeration of all measurable taste dimensions in the system."""
    ACID = "acid"
    SWEET = "sweet"
    SALT = "salt"
    HEAT = "heat"
    UMAMI = "umami"
    FAT = "fat"
    BITTER = "bitter"
    AROMATIC_INTENSITY = "aromatic_intensity"
    FUNK = "funk"
    TEXTURE_CONTRAST = "texture_contrast"


@dataclass
class TasteAxisValue:
    """A single axis measurement with preference and tolerance bounds."""
    axis: TasteAxis
    preference_score: int  # 0-10
    tolerance_min: int     # 0-10, must be <= preference_score
    tolerance_max: int     # 0-10, must be >= preference_score
    
    def __post_init__(self):
        """Validate constraints."""
        if not (0 <= self.preference_score <= 10):
            raise ValueError(f"preference_score must be 0-10, got {self.preference_score}")
        if not (0 <= self.tolerance_min <= 10):
            raise ValueError(f"tolerance_min must be 0-10, got {self.tolerance_min}")
        if not (0 <= self.tolerance_max <= 10):
            raise ValueError(f"tolerance_max must be 0-10, got {self.tolerance_max}")
        if self.tolerance_min > self.preference_score:
            raise ValueError(f"tolerance_min ({self.tolerance_min}) cannot exceed preference_score ({self.preference_score})")
        if self.tolerance_max < self.preference_score:
            raise ValueError(f"tolerance_max ({self.tolerance_max}) cannot be less than preference_score ({self.preference_score})")


@dataclass
class ToleranceBand:
    """The acceptable range around a preference score."""
    axis: TasteAxis
    min: int  # 0-10
    max: int  # 0-10, must be >= min
    
    @property
    def width(self) -> int:
        """Calculated as max - min."""
        return self.max - self.min
    
    def __post_init__(self):
        """Validate constraints."""
        if not (0 <= self.min <= 10):
            raise ValueError(f"min must be 0-10, got {self.min}")
        if not (0 <= self.max <= 10):
            raise ValueError(f"max must be 0-10, got {self.max}")
        if self.max < self.min:
            raise ValueError(f"max ({self.max}) cannot be less than min ({self.min})")


@dataclass
class TasteVector:
    """Complete taste profile across all 10 axes."""
    axes: List[TasteAxisValue]
    calibration_timestamp: datetime
    
    @property
    def profile_completeness(self) -> float:
        """Ratio of calibrated axes to total axes (should be 1.0)."""
        return len(self.axes) / len(TasteAxis)
    
    def __post_init__(self):
        """Validate that all axes are present exactly once."""
        if len(self.axes) != len(TasteAxis):
            raise ValueError(f"Must have exactly {len(TasteAxis)} axes, got {len(self.axes)}")
        
        axis_set = {axis_val.axis for axis_val in self.axes}
        if len(axis_set) != len(TasteAxis):
            raise ValueError("Each TasteAxis enum value must appear exactly once")
    
    def get_axis_value(self, axis: TasteAxis) -> Optional[TasteAxisValue]:
        """Get value for specific axis."""
        for axis_val in self.axes:
            if axis_val.axis == axis:
                return axis_val
        return None


@dataclass
class CalibrationQuestion:
    """A single forced-choice question for palate calibration."""
    question_id: str
    prompt: str
    question_type: str  # "forced_choice" or "rating_scale"
    options: List[str]
    target_axis: TasteAxis
    scoring_map: Dict[str, float]  # Maps each option to a score contribution
    
    def __post_init__(self):
        """Validate question structure."""
        if self.question_type not in ["forced_choice", "rating_scale"]:
            raise ValueError(f"Invalid question_type: {self.question_type}")
        if not (2 <= len(self.options) <= 5):
            raise ValueError(f"Must have 2-5 options, got {len(self.options)}")


@dataclass
class CalibrationResponse:
    """User's answer to a calibration question."""
    question_id: str
    selected_option: str
    response_timestamp: datetime


@dataclass
class PreferenceEvent:
    """A logged change to user taste preferences."""
    event_id: str
    user_id: str
    event_type: str  # "calibration", "manual_adjustment", "inferred_refinement"
    axis_changes: List[Dict[str, any]]  # [{axis, old_value, new_value}]
    timestamp: datetime
    
    def __post_init__(self):
        """Validate event type."""
        valid_types = ["calibration", "manual_adjustment", "inferred_refinement"]
        if self.event_type not in valid_types:
            raise ValueError(f"event_type must be one of {valid_types}")


@dataclass
class PalateProfile:
    """Complete user taste profile with history and interpretation context."""
    user_id: str
    taste_vector: TasteVector
    tolerance_bands: List[ToleranceBand]
    created_at: datetime
    last_calibration: datetime
    calibration_history: List[PreferenceEvent] = field(default_factory=list)
    stale_threshold_days: int = 90
    
    def __post_init__(self):
        """Validate profile structure."""
        if len(self.tolerance_bands) != len(TasteAxis):
            raise ValueError(f"Must have exactly {len(TasteAxis)} tolerance bands")
    
    def is_stale(self) -> bool:
        """Check if profile needs recalibration."""
        days_since_calibration = (datetime.now() - self.last_calibration).days
        return days_since_calibration > self.stale_threshold_days
