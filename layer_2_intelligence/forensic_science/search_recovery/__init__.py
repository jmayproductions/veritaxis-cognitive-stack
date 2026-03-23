"""
Forensic Search & Recovery Framework
=====================================

Advanced human remains detection and recovery methodology.

Based on: "Cadaver Dog Handbook: Forensic Training and Tactics for the 
          Recovery of Human Remains" by Andrew Rebmann, Edward David, 
          Marcella H. Sorg (CRC Press, 2000)

Core Expertise Areas:
- Forensic anthropology and taphonomy
- Search planning and execution
- Scent theory and environmental factors
- Evidence preservation at outdoor scenes
- Postmortem processes and decomposition
- Scene mapping and documentation
- Disarticulated remains recovery

Key Concepts:
- Scent cone theory and formation
- Primary/secondary scent pools
- Environmental barriers and scent distribution
- Water-borne scent movement
- Taphonomic processes (decomposition, skeletonization, disarticulation)
- Search strategies (recovery expansion, focused/non-focused speculative)
- Grid search patterns and terrain adaptation

Real-World Applications:
- Homicide investigations (premeditated, unpremeditated, serial)
- Missing person cases (suicide, dementia, accidents)
- Disaster victim recovery
- Mass grave excavation
- Cold case investigations
- Outdoor crime scene processing

Authors' Combined Experience: 60+ years, 1000+ searches
"""

from __future__ import annotations

# Import from scent_theory module
from .scent_theory import (
    ScentCone,
    ScentPool,
    EnvironmentalConditions,
    SearchPlanner,
    SearchType,
    TerrainType,
    ForensicContext,
    WindCondition,
    BarrierType,
    SearchArea,
    SearchPlan,
)

# Import from taphonomy module
from .taphonomy import (
    TaphonomyAnalyzer,
    DecompositionStage,
    DecompositionAnalysis,
    DisarticulationPattern,
    DisarticulationAnalysis,
    ScavengerType,
    ScavengerAnalysis,
    ScavengerActivity,
    EnvironmentalFactor,
    PostmortemIntervalEstimate,
)

# Import from scene_documentation module
from .scene_documentation import (
    SceneDocumentation,
    GPSCoordinate,
    BaselinePoint,
    Baseline,
    EvidenceMarker,
    EvidenceLocation,
    EvidenceType,
    PhotoType,
    PhotographicRecord,
    ChainOfCustodyEntry,
    EvidenceItem,
    MeasurementMethod,
)

__all__ = [
    # Scent Theory & Search Planning
    "ScentCone",
    "ScentPool",
    "EnvironmentalConditions",
    "SearchPlanner",
    "SearchType",
    "TerrainType",
    "ForensicContext",
    "WindCondition",
    "BarrierType",
    "SearchArea",
    "SearchPlan",
    
    # Taphonomy
    "TaphonomyAnalyzer",
    "DecompositionStage",
    "DecompositionAnalysis",
    "DisarticulationPattern",
    "DisarticulationAnalysis",
    "ScavengerType",
    "ScavengerAnalysis",
    "ScavengerActivity",
    "EnvironmentalFactor",
    "PostmortemIntervalEstimate",
    
    # Scene Documentation & Evidence
    "SceneDocumentation",
    "GPSCoordinate",
    "BaselinePoint",
    "Baseline",
    "EvidenceMarker",
    "EvidenceLocation",
    "EvidenceType",
    "PhotoType",
    "PhotographicRecord",
    "ChainOfCustodyEntry",
    "EvidenceItem",
    "MeasurementMethod",
]

# Framework metadata
__version__ = "1.0.0"
__authors__ = "Based on Rebmann, David, Sorg methodology"
__source__ = "Cadaver Dog Handbook (CRC Press, 2000)"

FORENSIC_SEARCH_PRINCIPLES = """
===============================================================================
              FORENSIC SEARCH & RECOVERY PRINCIPLES
===============================================================================

SCENT THEORY FUNDAMENTALS:
1. Decomposition odor forms a scent pool at the source
2. Wind carries scent away forming a scent cone
3. Barriers (terrain, vegetation) create secondary scent pools
4. Water moves scent away from source (surface, groundwater, currents)
5. Variable winds distort scent cone shape and concentration
6. Scent voids occur in certain configurations (hanging bodies, elevation)

ENVIRONMENTAL LIMITATIONS:
- Temperature: Above freezing, below ~90°F optimal
- Wind: Direction and speed affects scent cone
- Terrain: Elevation changes, drainage patterns
- Vegetation: Creates barriers and secondary cones
- Water: Currents carry scent to remote locations
- Soil: Type and drainage affects scent pooling

SEARCH TYPES:
1. Recovery Expansion: Known location, expand to find all remains
2. Focused Speculative: Specific area based on intelligence
3. Non-Focused Speculative: Large area, minimal information

FORENSIC CONTEXTS:
- Unpremeditated homicide: Scene nearby, limited concealment
- Premeditated homicide: Remote location, deliberate concealment
- Serial murders: Multiple sites, pattern analysis
- Suicide: Secluded locations, accessible terrain
- Dementia cases: Wandering patterns, hazard areas

TAPHONOMY (Postmortem Processes):
- Decomposition: Autolysis, putrefaction, skeletonization
- Disarticulation: Joint separation by decomposition/scavengers
- Scavenger modification: Scatter patterns, tooth marks
- Environmental effects: Weather, soil, water, insects

SCENE DOCUMENTATION:
- Baseline establishment and anchor points
- GPS coordinates for all evidence
- Photographic documentation (overall, mid-range, close-up)
- Sketches and measurements
- Evidence markers and mapping
- Chain of custody for all materials

PROFESSIONAL STANDARDS:
- Systematic search patterns
- Evidence preservation protocols
- Interdisciplinary coordination (law enforcement, medical examiner, anthropologist)
- Detailed record keeping
- Court testimony preparation
- Continuing education and certification

===============================================================================
"""

def print_framework_info():
    """Display forensic search framework principles."""
    print(FORENSIC_SEARCH_PRINCIPLES)
