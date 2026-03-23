"""
Forensic Glass Evidence Analysis
=================================

Complete system for forensic analysis and comparison of glass evidence.

Modules:
- glass_classification: Type and origin classification
- refractive_index: Refractive index measurement and comparison
- fragment_matching: Physical fragment reconstruction
- elemental_analysis: Chemical composition analysis

Usage:
    from core.intelligence.forensics.glass import (
        GlassClassifier,
        RefractiveIndexAnalyzer,
        FragmentMatcher,
        ElementalAnalyzer,
    )
"""

__all__ = [
    # Classification
    "GlassClassifier",
    "GlassType",
    "GlassSample",
    "ClassificationResult",
    
    # Refractive Index
    "RefractiveIndexAnalyzer",
    "RImeasurement",
    "RIComparison",
    
    # Fragment Matching
    "FragmentMatcher",
    "GlassFragment",
    "FragmentMatch",
    
    # Elemental Analysis
    "ElementalAnalyzer",
    "ElementalProfile",
    "ChemicalComparison",
]

# Import when modules are created
try:
    from .glass_classification import (
        GlassClassifier,
        GlassType,
        GlassSample,
        ClassificationResult,
    )
    from .refractive_index import (
        RefractiveIndexAnalyzer,
        RImeasurement,
        RIComparison,
    )
    from .fragment_matching import (
        FragmentMatcher,
        GlassFragment,
        FragmentMatch,
    )
    from .elemental_analysis import (
        ElementalAnalyzer,
        ElementalProfile,
        ChemicalComparison,
    )
except ImportError:
    pass
