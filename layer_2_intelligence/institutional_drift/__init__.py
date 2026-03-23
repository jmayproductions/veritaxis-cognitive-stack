"""
Institutional Justification Drift (IJD) v1.0
Layer 2 Intelligence — M-188
Spec: MODULE_REGISTRY.md M-188, geopol_drift.md
"""

__version__ = "1.0.0"
__module__  = "institutional_drift"
__layer__   = 2

from .institutional_drift_engine import (
    # Master orchestrator
    InstitutionalDriftDetector,
    create_drift_detector,

    # Sub-systems
    DriftTimeline,
    JustificationErosionModel,
    LegitimacyScorer,

    # Models
    JustificationSnapshot,
    LegitimacyReport,
    MultiInstitutionReport,

    # Enums
    DriftPhase,
    InstitutionType,
    DriftSignal,
)
from .drift_corpus_ingester import DriftCorpusIngester, DriftRecord

__all__ = [
    "InstitutionalDriftDetector", "create_drift_detector",
    "DriftTimeline", "JustificationErosionModel", "LegitimacyScorer",
    "JustificationSnapshot", "LegitimacyReport", "MultiInstitutionReport",
    "DriftPhase", "InstitutionType", "DriftSignal",
    # Corpus ingester
    "DriftCorpusIngester", "DriftRecord",
]
