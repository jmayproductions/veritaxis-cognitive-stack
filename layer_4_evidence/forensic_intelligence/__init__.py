"""
Forensic Intelligence Suite (FIS) — M-205..M-214
Evidence-layer forensic toolkit from epstein_extract corpus.

Importable classes:
    EntityRegistry          — pseudonymous entity ID management (salt-hashed names)
    EntityRecord            — entity record with type + aliases
    EntityType              — enum: VICTIM / PERPETRATOR / ASSOCIATE / UNKNOWN
    ClassificationResult    — victim/perpetrator classification output
    AnalysisCoordinator     — multi-agent parallel document analysis coordinator
    DocumentTask            — prioritized document analysis task
    AgentFinding            — structured finding from agent analysis

Standalone scripts (not importable — require evidence.db):
    build_knowledge_graph.py
    populate_evidence_db.py
    pqg_00..05_*.py (6-phase prosecutorial query graph)
    redaction_detector*.py
    transcribe_media.py
    person_search.py / name_search.py
"""
from __future__ import annotations

import sys as _sys
import os as _os

_PIPELINE_DIR = _os.path.join(
    _os.path.dirname(__file__),
    "..", "..",
    "epstein_extract", "Epstein-research-data-main", "tools", "pipeline"
)
_sys.path.insert(0, _os.path.abspath(_PIPELINE_DIR))

from entity_registry import EntityRegistry, EntityRecord, EntityType
from victim_classifier import ClassificationResult
from agent_coordinator import AnalysisCoordinator, DocumentTask, AgentFinding, AnalysisStatus, Priority

__all__ = [
    "EntityRegistry",
    "EntityRecord",
    "EntityType",
    "ClassificationResult",
    "AnalysisCoordinator",
    "DocumentTask",
    "AgentFinding",
    "AnalysisStatus",
    "Priority",
]
