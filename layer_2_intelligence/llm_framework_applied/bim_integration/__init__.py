"""
Module 102: BIM Integration

Integrates Building Information Modeling (BIM) with QA/QC workflows.
Links defect detections to specific building elements via spatial coordinates.
Tracks BIM model changes and triggers resyncs when geometry updates.

From aidev.md:
- BIM/CAD Integration: Field defects linked to BIM objects (IFC/RVT)
- Spatial binding: X,Y,Z coordinates link QA detections to building elements
- Delta detection: Track model evolution, trigger resyncs
- Visual overlay: Color-coded defect markers on BIM viewer
- Target: >98% binding coverage with clean IFC
- Target: 1-4s BIM sync latency
"""

from .core import (
    BIMIntegrationModule,
    BIMObject,
    QABinding,
    BIMModel,
    SpatialCoordinate,
    BIMFileFormat,
    BIMObjectType,
    ConstructionPhase,
    SyncStatus,
)

from .ifc_parser import (
    IFCParser,
    RVTParser,
    BIMParserFactory,
)

from .delta_engine import (
    BIMDeltaEngine,
    BIMChange,
    DeltaReport,
    ChangeType,
)

from core.intelligence.llm_logic.bim_integration.overlay_system import (
    BIMOverlaySystem,
    OverlayAnnotation,
    OverlayStatus,
    VisualizationFormat,
)

__all__ = [
    # Core
    "BIMIntegrationModule",
    "BIMObject",
    "QABinding",
    "BIMModel",
    "SpatialCoordinate",
    "BIMFileFormat",
    "BIMObjectType",
    "ConstructionPhase",
    "SyncStatus",
    
    # Parsers
    "IFCParser",
    "RVTParser",
    "BIMParserFactory",
    
    # Delta Engine
    "BIMDeltaEngine",
    "BIMChange",
    "DeltaReport",
    "ChangeType",
    
    # Overlay System
    "BIMOverlaySystem",
    "OverlayAnnotation",
    "OverlayStatus",
    "VisualizationFormat",
]
