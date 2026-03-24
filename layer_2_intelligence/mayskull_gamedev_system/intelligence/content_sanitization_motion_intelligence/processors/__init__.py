"""
Processors for Module #156

4 transformation processors.
"""

from .rhythmic_intensity_mapper import RhythmicIntensityMapper
from .cultural_motion_normalizer import CulturalMotionNormalizer
from .prompt_injection_defense import PromptInjectionDefense
from .contradiction_resolver import ContradictionResolver

__all__ = [
    "RhythmicIntensityMapper",
    "CulturalMotionNormalizer",
    "PromptInjectionDefense",
    "ContradictionResolver"
]
