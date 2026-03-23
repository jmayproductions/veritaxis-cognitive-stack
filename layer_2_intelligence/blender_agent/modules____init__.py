"""
Blender Agent Modules
=====================

Pluggable capability modules for Blender automation.

Each module provides:
- Specific Blender functionality (scene, materials, animation, etc.)
- Command definitions with inputs/outputs
- Precondition checking
- Failure recovery
"""

# Core modules will be imported dynamically by the registry
# This file serves as the package marker

__all__ = [
    'SceneModule',
    'AssetImportModule',
    'GeometryNodesModule',
    'MaterialModule',
    'RiggingModule',
    'AnimationModule',
    'CameraArrayModule',
    'PixelShaderModule',
    'RenderModule',
    'ExportModule',
    'DatasetCaptureModule',
    'ValidationModule',
    'RecoveryModule',
    'LightingModule',
    'PostProcessModule',
    'MeshUtilsModule',
    'UnrealExportModule',
    'GISTerrainModule',
    'AssetQALintModule',  # QA/validation gatekeeper
    'PixelSynthCaptureModule',  # Pixel-art sprite factory
    'GameEngineValidationAgent',  # Multi-engine pre-export validation
    'ExternalMeshIngestModule',  # Secure mesh ingestion (front door)
]

# Convenience imports for external mesh ingestion
from .external_mesh_ingest_module import (
    ExternalMeshIngestModule,
    ingest_for_pixelsynth,
    ingest_for_game_engine,
    ingest_for_ml_dataset
)

from .external_mesh_ingest_api_hooks import (
    MeshyIngestHook,
    TripoIngestHook,
    KaedimIngestHook,
    GenericAPIIngestHook,
    BatchAPIIngestion,
    ingest_from_meshy,
    ingest_from_tripo,
    ingest_from_kaedim,
    ingest_api_for_pixelsynth
)

from .external_mesh_ingest_schemas import (
    IngestRequest,
    IngestReport,
    SanitizationIssue,
    GeometryStatistics,
    TransformInfo,
    SourceType,
    FileFormat,
    TargetPipeline,
    StrictnessLevel,
    MaterialPolicy,
    NgonPolicy,
    TrustClassification,
    create_pixelsynth_request,
    create_game_engine_request,
    create_ml_dataset_request
)

__all__.extend([
    # Convenience functions
    'ingest_for_pixelsynth',
    'ingest_for_game_engine',
    'ingest_for_ml_dataset',
    'ingest_from_meshy',
    'ingest_from_tripo',
    'ingest_from_kaedim',
    'ingest_api_for_pixelsynth',
    # API hooks
    'MeshyIngestHook',
    'TripoIngestHook',
    'KaedimIngestHook',
    'GenericAPIIngestHook',
    'BatchAPIIngestion',
    # Schemas
    'IngestRequest',
    'IngestReport',
    'SanitizationIssue',
    'GeometryStatistics',
    'TransformInfo',
    'SourceType',
    'FileFormat',
    'TargetPipeline',
    'StrictnessLevel',
    'MaterialPolicy',
    'NgonPolicy',
    'TrustClassification',
    'create_pixelsynth_request',
    'create_game_engine_request',
    'create_ml_dataset_request',
])
