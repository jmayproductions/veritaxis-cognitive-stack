"""
UPACCS — Universal Provenance, Audit & Chain-of-Custody System.
Stack position 23 | Verifiable Intelligence Dossier (VID).

Public API:
    UPACCSSystem().load() → UPACCSSystem
"""
from __future__ import annotations

from typing import Dict, List

from .agents import (
    AuditAgent,
    IngestProvenanceAgent,
    LineageBuilderAgent,
    ReplayAgent,
    RemediationAgent,
    SignatureAgent,
)
from .data_loader import build_registry
from .models import ArtifactType, UPACCSRegistry
from .scoring_engine import UPACCSEngine


class UPACCSSystem:
    """
    Facade for the UPACCS module.

    Usage::

        system = UPACCSSystem().load()
        print(system.veritaxis_entry())
        print(system.report())
    """

    def __init__(self) -> None:
        self._registry: UPACCSRegistry | None = None
        self._engine:   UPACCSEngine | None   = None
        self._agents:   Dict                   = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> "UPACCSSystem":
        self._registry = build_registry()
        self._engine   = UPACCSEngine(self._registry)
        self._agents   = {
            "ingest":      IngestProvenanceAgent(self._registry),
            "lineage":     LineageBuilderAgent(self._registry),
            "signature":   SignatureAgent(self._registry),
            "replay":      ReplayAgent(self._registry),
            "audit":       AuditAgent(self._registry),
            "remediation": RemediationAgent(self._registry),
        }
        return self

    # ── Public API ────────────────────────────────────────────────────────────

    def report(self) -> Dict:
        self._require_loaded()
        return self._engine.generate_upaccs_report()

    def agents(self) -> Dict:
        self._require_loaded()
        return self._agents

    def run_agents(self) -> Dict[str, Dict]:
        self._require_loaded()
        return {name: agent.run() for name, agent in self._agents.items()}

    def by_artifact_type(self, artifact_type: ArtifactType) -> List[str]:
        self._require_loaded()
        return self._engine.by_artifact_type(artifact_type)

    def system_trust_score(self) -> float:
        self._require_loaded()
        return self._engine.system_trust_score()

    def veritaxis_entry(self) -> Dict:
        self._require_loaded()
        return self._engine.veritaxis_entry()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _require_loaded(self) -> None:
        if self._registry is None:
            raise RuntimeError("Call .load() first")
