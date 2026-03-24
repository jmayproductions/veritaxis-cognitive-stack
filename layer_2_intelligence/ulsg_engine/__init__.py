"""
ULSG Package
Universal Logic System Generator v2.0 + UMIS™ Integration
"""

import sys
from pathlib import Path

# Ensure core modules can be imported
_module_dir = Path(__file__).parent
if str(_module_dir) not in sys.path:
    sys.path.insert(0, str(_module_dir))

# Core ULSG components
from universal_logic_system_generator.core.compiler import ULSGCompiler, CompiledSystem
from universal_logic_system_generator.phases import (
    DocumentIngestionPhase,
    LogicCompilationPhase,
    AssumptionAnalysisPhase,
    GraphAssemblyPhase,
    AlgorithmDefinitionPhase
)

# UMIS™ components
from universal_logic_system_generator.core.advanced_ingestion import (
    AdvancedIngestionEngine,
    IngestedDocument,
    FileType,
    Domain
)
from universal_logic_system_generator.core.google_docs_exporter import (
    GoogleDocsExporter,
    PromptBlockGenerator,
    TemplateStyle
)
from universal_logic_system_generator.core.visualization import (
    VisualizationGenerator,
    MermaidExporter,
    ChartJSExporter,
    VisualizationType
)
from universal_logic_system_generator.core.umis_integration import (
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

