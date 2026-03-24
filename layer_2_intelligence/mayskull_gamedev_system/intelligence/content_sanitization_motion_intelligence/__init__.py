"""
Module #156: Content Sanitization & Motion Intelligence System

Unified prompt sanitization engine for NSFW→ToS-compliant transformation,
spell checking, and infographic optimization.
"""

from .engine import ContentSanitizationEngine
from .schemas import (
    ContentSanitizationAnalysis,
    SanitizationMode,
    ContentType,
    RiskLevel,
    MotionIntensity,
    BodyRegion
)

__all__ = [
    "ContentSanitizationEngine",
    "ContentSanitizationAnalysis",
    "SanitizationMode",
    "ContentType",
    "RiskLevel",
    "MotionIntensity",
    "BodyRegion"
]

__version__ = "1.0.0"
__module_id__ = 156
__module_name__ = "Content Sanitization & Motion Intelligence System"
