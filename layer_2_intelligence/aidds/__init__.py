"""
AIDDS — Adversarial Intelligence & Deception Detection System.
Stack position 24 | Adversarial Truth Intelligence Engine (ATIE).

Public API:
    AIDDSSystem().load() → AIDDSSystem
"""
from __future__ import annotations

from typing import Dict, List

from .agents import (
    DeceptionAgent, DefenseAgent, DetectionAgent,
    IntegrityAgent, MisdirectionAgent, NarrativeAttackAgent,
)
from .data_loader import build_registry
from .models import AdversarialDomain, AIDDSRegistry, DeceptionArchetype
from .scoring_engine import AIDDSEngine


class AIDDSSystem:
    """
    Facade for the AIDDS module.

    Usage::

        system = AIDDSSystem().load()
        print(system.veritaxis_entry())
        print(system.report())
    """

    def __init__(self) -> None:
        self._registry: AIDDSRegistry | None = None
        self._engine:   AIDDSEngine | None   = None
        self._agents:   Dict                  = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> "AIDDSSystem":
        self._registry = build_registry()
        self._engine   = AIDDSEngine(self._registry)
        self._agents   = {
            "deception":         DeceptionAgent(self._registry),
            "misdirection":      MisdirectionAgent(self._registry),
            "narrative_attack":  NarrativeAttackAgent(self._registry),
            "detection":         DetectionAgent(self._registry),
            "defense":           DefenseAgent(self._registry),
            "integrity":         IntegrityAgent(self._registry),
        }
        return self

    # ── Public API ────────────────────────────────────────────────────────────

    def report(self) -> Dict:
        self._require_loaded()
        return self._engine.generate_aidds_report()

    def agents(self) -> Dict:
        self._require_loaded()
        return self._agents

    def run_agents(self) -> Dict[str, Dict]:
        self._require_loaded()
        return {name: agent.run() for name, agent in self._agents.items()}

    def by_domain(self, domain: AdversarialDomain) -> List[str]:
        self._require_loaded()
        return self._engine.by_domain(domain)

    def by_archetype(self, archetype: DeceptionArchetype) -> List[str]:
        self._require_loaded()
        return self._engine.by_archetype(archetype)

    def system_threat_score(self) -> float:
        self._require_loaded()
        return self._engine.system_threat_score()

    def veritaxis_entry(self) -> Dict:
        self._require_loaded()
        return self._engine.veritaxis_entry()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _require_loaded(self) -> None:
        if self._registry is None:
            raise RuntimeError("Call .load() first")
