"""CNDFIS — Conspiracy Network Detection & Forensic Integrity System.

Stack Position 21 — the TRUTH ENGINE capstone of the Veritaxis Intelligence Stack.
Final output: Global Forensic Intelligence Engine (GFIE).

Usage::

    from layer_2_intelligence.cndfis import CNDFISSystem

    sys = CNDFISSystem()
    sys.load()
    report = sys.report()
    v_entry = sys.veritaxis_entry()
"""
from __future__ import annotations
from typing import Any, Dict, List

from .models       import CNDFISRegistry, ConspiracyArchetype
from .data_loader  import populate_cndfis_registry
from .scoring_engine import CNDFISEngine
from .agents import (
    ClaimIngestAgent,
    EntityGraphAgent,
    EvidenceAgent,
    MoneyTrailAgent,
    SuppressionAgent,
    AnomalyAgent,
    ProbabilityAgent,
    RedTeamAgent,
)


class CNDFISSystem:
    """Facade: loads data, wires agents, exposes unified API."""

    def __init__(self):
        self._registry = CNDFISRegistry()
        self._engine:  CNDFISEngine | None = None
        self._agents:  Dict[str, Any] = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> "CNDFISSystem":
        """Populate registry and bind engine + agents."""
        populate_cndfis_registry(self._registry)
        self._engine = CNDFISEngine(self._registry)
        self._agents = {
            "claim_ingest":   ClaimIngestAgent(self._registry),
            "entity_graph":   EntityGraphAgent(self._registry),
            "evidence":       EvidenceAgent(self._registry),
            "money_trail":    MoneyTrailAgent(self._registry),
            "suppression":    SuppressionAgent(self._registry),
            "anomaly":        AnomalyAgent(self._registry),
            "probability":    ProbabilityAgent(self._registry),
            "red_team":       RedTeamAgent(self._registry),
        }
        return self

    # ── Public API ────────────────────────────────────────────────────────────

    def report(self) -> Dict[str, Any]:
        """Generate full CNDFIS forensic intelligence report."""
        self._require_loaded()
        return self._engine.generate_cndfis_report()  # type: ignore[union-attr]

    def veritaxis_entry(self) -> Dict[str, Any]:
        """Return Veritaxis stack integration metadata for position 21."""
        self._require_loaded()
        return self._engine.veritaxis_entry()  # type: ignore[union-attr]

    def agents(self) -> Dict[str, Any]:
        """Return all bound agent instances by name."""
        return dict(self._agents)

    def run_agents(self) -> Dict[str, Any]:
        """Run all agents and return their outputs."""
        self._require_loaded()
        return {name: agent.run() for name, agent in self._agents.items()}

    def by_archetype(self, archetype: ConspiracyArchetype) -> List[str]:
        """Return case IDs matching the given archetype (primary or secondary)."""
        self._require_loaded()
        return self._engine.by_archetype(archetype)  # type: ignore[union-attr]

    @property
    def registry(self) -> CNDFISRegistry:
        return self._registry

    # ── Internal ──────────────────────────────────────────────────────────────

    def _require_loaded(self) -> None:
        if self._engine is None:
            raise RuntimeError("Call CNDFISSystem.load() before using the system.")


__all__ = ["CNDFISSystem"]
