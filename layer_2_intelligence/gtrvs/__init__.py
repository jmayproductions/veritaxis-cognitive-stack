"""GTRVS — Ground Truth & Reality Verification System.

Stack Position 22 — the final arbitration layer of the Veritaxis Intelligence Stack.
Resolves competing hypotheses into probabilistic ground truth states.
Final output: Total Reality Intelligence Engine (TRIE).

Usage::

    from layer_2_intelligence.gtrvs import GTRVSSystem

    sys = GTRVSSystem()
    sys.load()
    report  = sys.report()
    v_entry = sys.veritaxis_entry()
"""
from __future__ import annotations
from typing import Any, Dict, List

from .models        import GTRVSRegistry, TruthArchetype
from .data_loader   import populate_gtrvs_registry
from .scoring_engine import GTRVSEngine
from .agents import (
    EvidenceArbiterAgent,
    ContradictionAgent,
    StabilityAgent,
    CoordinationAgent,
    TruthFusionAgent,
    UncertaintyAgent,
    VerdictAgent,
)


class GTRVSSystem:
    """Facade: loads claims, wires agents, exposes unified ground-truth API."""

    def __init__(self):
        self._registry = GTRVSRegistry()
        self._engine:  GTRVSEngine | None = None
        self._agents:  Dict[str, Any] = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> "GTRVSSystem":
        """Populate registry and bind engine + all 7 arbitration agents."""
        populate_gtrvs_registry(self._registry)
        self._engine = GTRVSEngine(self._registry)
        self._agents = {
            "evidence_arbiter": EvidenceArbiterAgent(self._registry),
            "contradiction":    ContradictionAgent(self._registry),
            "stability":        StabilityAgent(self._registry),
            "coordination":     CoordinationAgent(self._registry),
            "truth_fusion":     TruthFusionAgent(self._registry),
            "uncertainty":      UncertaintyAgent(self._registry),
            "verdict":          VerdictAgent(self._registry),
        }
        return self

    # ── Public API ────────────────────────────────────────────────────────────

    def report(self) -> Dict[str, Any]:
        """Generate full Ground Truth Intelligence Report (GTIR)."""
        self._require_loaded()
        return self._engine.generate_gtrvs_report()  # type: ignore[union-attr]

    def veritaxis_entry(self) -> Dict[str, Any]:
        """Return Veritaxis stack integration metadata for position 22."""
        self._require_loaded()
        return self._engine.veritaxis_entry()  # type: ignore[union-attr]

    def agents(self) -> Dict[str, Any]:
        """Return all bound agent instances by name."""
        return dict(self._agents)

    def run_agents(self) -> Dict[str, Any]:
        """Run all 7 arbitration agents and return their outputs."""
        self._require_loaded()
        return {name: agent.run() for name, agent in self._agents.items()}

    def by_archetype(self, archetype: TruthArchetype) -> List[str]:
        """Return claim IDs matching the given truth archetype."""
        self._require_loaded()
        return [cid for cid, r in self._registry.gtir_records.items()
                if r.archetype == archetype]

    def system_reality_score(self) -> float:
        """Average GTCS across all claims — the stack's overall truth confidence."""
        self._require_loaded()
        return self._engine.system_reality_score()  # type: ignore[union-attr]

    @property
    def registry(self) -> GTRVSRegistry:
        return self._registry

    # ── Internal ──────────────────────────────────────────────────────────────

    def _require_loaded(self) -> None:
        if self._engine is None:
            raise RuntimeError("Call GTRVSSystem.load() before using the system.")


__all__ = ["GTRVSSystem"]
