"""
Emotional Module for PSYCH_MODULE.

Provides emotion detection, affect analysis,
and emotional regulation support.
"""

from .emotion_detection import (
    EmotionIntensity,
    AffectQuadrant,
    EmotionalProfile,
    EMOTION_LEXICON,
    EmotionAnalyzer,
)

__all__ = [
    "EmotionIntensity",
    "AffectQuadrant",
    "EmotionalProfile",
    "EMOTION_LEXICON",
    "EmotionAnalyzer",
]
