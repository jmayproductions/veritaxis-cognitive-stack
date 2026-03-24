"""
Typography Intelligence System

A comprehensive AI-driven typography analysis, recommendation, and generation system.
Leverages the complete Typography Bible knowledge base to provide intelligent
typography solutions for branding, web design, accessibility, and cultural contexts.

Modules:
- typography_advisor: AI advisor for font recommendations
- font_classifier: Automatic font classification and analysis
- responsive_generator: Responsive typography system generator
- branding_consultant: Brand-specific typography consulting
- font_generator: AI-driven custom font generation
- accessibility_validator: WCAG compliance and accessibility checking
- knowledge_base: RAG system for typography queries
- cultural_analyzer: Cross-cultural typography validation
"""

from pathlib import Path

__version__ = "1.0.0"
__author__ = "Typography Intelligence Team"

# Module paths
MODULE_ROOT = Path(__file__).parent
KNOWLEDGE_BASE_PATH = MODULE_ROOT / "knowledge" / "typography_bible.md"

# Export main classes
from .core.typography_engine import TypographyEngine
from .agents.typography_advisor import TypographyAdvisor
from .agents.font_classifier import FontClassifier
from .agents.responsive_generator import ResponsiveGenerator
from .agents.branding_consultant import BrandingConsultant
from .agents.font_generator import FontGenerator
from .agents.accessibility_validator import AccessibilityValidator
from .agents.knowledge_base import TypographyKnowledgeBase
from .agents.cultural_analyzer import CulturalAnalyzer

__all__ = [
    'TypographyEngine',
    'TypographyAdvisor',
    'FontClassifier',
    'ResponsiveGenerator',
    'BrandingConsultant',
    'FontGenerator',
    'AccessibilityValidator',
    'TypographyKnowledgeBase',
    'CulturalAnalyzer',
]
