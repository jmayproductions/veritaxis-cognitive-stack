"""
Schoenberg Compositional Logic System
Extracted from "Fundamentals of Musical Composition"
"""

__version__ = "1.0.0"
__author__ = "Logic System Generator"
__source__ = "Schoenberg, Arnold - Fundamentals of Musical Composition (1967)"

from .theme_development import develop_theme, apply_variation
from .harmonic_analysis import analyze_harmony, suggest_progression
from .form_construction import construct_form, validate_structure

__all__ = [
    'develop_theme',
    'apply_variation',
    'analyze_harmony',
    'suggest_progression',
    'construct_form',
    'validate_structure'
]
