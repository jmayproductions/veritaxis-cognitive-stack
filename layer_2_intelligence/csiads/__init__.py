"""
CSIADS — Crowd Signal Intelligence & Authenticity Detection System.
Stack position 25 | Crowd Intelligence Report (CIR).

Public API:
    CSIADSSystem().load() → CSIADSSystem
"""
from __future__ import annotations

from typing import Dict, List

from .agents import (
    AuthenticityAgent, BotAgent, HypothesisAgent,
    IngestAgent, SentimentAgent, ThemeAgent, TrollAgent,
)
from .data_loader import build_registry
from .models import CommentArchetype, CSIADSRegistry, Platform
from .scoring_engine import CSIADSEngine


class CSIADSSystem:
    """
    Facade for the CSIADS module.

    Usage::

        system = CSIADSSystem().load()
        print(system.veritaxis_entry())
        print(system.report())
    """

    def __init__(self) -> None:
        self._registry: CSIADSRegistry | None = None
        self._engine:   CSIADSEngine | None   = None
        self._agents:   Dict                   = {}

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self) -> "CSIADSSystem":
        self._registry = build_registry()
        self._engine   = CSIADSEngine(self._registry)
        self._agents   = {
            "ingest":        IngestAgent(self._registry),
            "authenticity":  AuthenticityAgent(self._registry),
            "troll":         TrollAgent(self._registry),
            "bot":           BotAgent(self._registry),
            "sentiment":     SentimentAgent(self._registry),
            "theme":         ThemeAgent(self._registry),
            "hypothesis":    HypothesisAgent(self._registry),
        }
        return self

    # ── Public API ────────────────────────────────────────────────────────────

    def report(self) -> Dict:
        self._require_loaded()
        return self._engine.generate_csiads_report()

    def agents(self) -> Dict:
        self._require_loaded()
        return self._agents

    def run_agents(self) -> Dict[str, Dict]:
        self._require_loaded()
        return {name: agent.run() for name, agent in self._agents.items()}

    def by_platform(self, platform: Platform) -> List[str]:
        self._require_loaded()
        return self._engine.by_platform(platform)

    def by_archetype(self, archetype: CommentArchetype) -> List[str]:
        self._require_loaded()
        return self._engine.by_archetype(archetype)

    def system_as_avg(self) -> float:
        self._require_loaded()
        return self._engine.system_as_avg()

    def veritaxis_entry(self) -> Dict:
        self._require_loaded()
        return self._engine.veritaxis_entry()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _require_loaded(self) -> None:
        if self._registry is None:
            raise RuntimeError("CSIADSSystem must be loaded first: call .load()")
