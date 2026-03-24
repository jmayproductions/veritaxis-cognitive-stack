"""
ULSG Package
Universal Logic System Generator v2.0 + UMIS™ Integration
"""

import sys
from pathlib import Path

# Note: Module path manipulation removed - imports should use relative paths

# Core ULSG components
from .core.compiler import ULSGCompiler, CompiledSystem
from .phases import (
    DocumentIngestionPhase,
    LogicCompilationPhase,
    AssumptionAnalysisPhase,
    GraphAssemblyPhase,
    AlgorithmDefinitionPhase
)

# UMIS™ components
from .core.advanced_ingestion import (
    AdvancedIngestionEngine,
    IngestedDocument,
    FileType,
    Domain
)
from .core.google_docs_exporter import (
    GoogleDocsExporter,
    PromptBlockGenerator,
    TemplateStyle
)
from .core.visualization import (
    VisualizationGenerator,
    MermaidExporter,
    ChartJSExporter,
    VisualizationType
)
from .core.umis_integration import (
    UMISEngine,
    ingest_and_process,
    batch_ingest_and_process,
    UMISProcessingResult
)

__version__ = "2.0.0"
__status__ = "EXECUTION_LOCKED + UMIS_INTEGRATED"

__all__ = [
    # Core ULSG
    'ULSGCompiler',
    'CompiledSystem',
    'DocumentIngestionPhase',
    'LogicCompilationPhase',
    'AssumptionAnalysisPhase',
    'GraphAssemblyPhase',
    'AlgorithmDefinitionPhase',
    
    # UMIS™ Ingestion
    'AdvancedIngestionEngine',
    'IngestedDocument',
    'FileType',
    'Domain',
    
    # UMIS™ Export
    'GoogleDocsExporter',
    'PromptBlockGenerator',
    'TemplateStyle',
    
    # UMIS™ Visualization
    'VisualizationGenerator',
    'MermaidExporter',
    'ChartJSExporter',
    'VisualizationType',
    
    # UMIS™ Integration
    'UMISEngine',
    'ingest_and_process',
    'batch_ingest_and_process',
    'UMISProcessingResult'
]

