"""
OSINT Algorithms Package
========================

Advanced algorithmic capabilities for OSINT automation.
Based on "Automating Open Source Intelligence - Algorithms for OSINT"

Modules:
- named_entity_resolution: Cross-platform identity matching with probabilistic scoring
- cyberattack_attribution: Indirect attribution via code fingerprinting and TTP profiling
- record_linkage: Multi-database re-identification and privacy analysis
- graph_community_detection: Community detection algorithms (Louvain, label propagation)
- geospatial_reasoning: Fuzzy spatial logic and location inference
- anomaly_detection: LOF, isolation forests, DBSCAN outlier detection
- web_crawler: Recursive crawling with API integration
- ml_pipeline: Unified machine learning pipeline for OSINT

Usage:
    from core.intelligence.osint.algorithms import NamedEntityResolver
    
    resolver = NamedEntityResolver()
    matches = await resolver.resolve_entity(
        name="John Smith",
        sources=["twitter", "linkedin", "facebook"]
    )
"""

from __future__ import annotations

__all__ = [
    "NamedEntityResolver",
    "CyberattackAttributor",
    "RecordLinker",
]

# Import main classes when submodules are created
try:
    from .named_entity_resolution import NamedEntityResolver
except ImportError:
    pass

try:
    from .cyberattack_attribution import CyberattackAttributor
except ImportError:
    pass

try:
    from .record_linkage import RecordLinker
except ImportError:
    pass
