"""ESLINS — Elite Signal Leakage & Insider Narrative System."""
from __future__ import annotations
from .models import ESLINSRegistry, SignalCategory, LSSLevel, ECSLevel, PNILevel
from .data_loader import populate_eslins_registry
from .scoring_engine import ESLINSEngine
from .agents import run_all_agents


class ESLINSSystem:
    def __init__(self, registry: ESLINSRegistry, engine: ESLINSEngine):
        self.registry = registry
        self.engine   = engine

    @classmethod
    def load(cls) -> "ESLINSSystem":
        r = ESLINSRegistry()
        populate_eslins_registry(r)
        e = ESLINSEngine(r)
        return cls(r, e)

    # ── Accessors ─────────────────────────────────────────────────────────────

    def event(self, event_id: str):
        return self.registry.events[event_id]

    def lss(self, event_id: str):
        return self.registry.lss_records[event_id]

    def ecs(self, event_id: str):
        return self.registry.ecs_records[event_id]

    def pni(self, event_id: str):
        return self.registry.pni_records[event_id]

    def events_by_category(self, cat: SignalCategory):
        return self.registry.get_by_category(cat)

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_lss(self):
        return self.engine.rank_by_lss()

    def rank_by_ecs(self):
        return self.engine.rank_by_ecs()

    def rank_by_pni(self):
        return self.engine.rank_by_pni()

    # ── Filters ───────────────────────────────────────────────────────────────

    def critical_signals(self):
        return self.engine.critical_signals()

    def high_risk_events(self):
        return self.engine.high_risk_events()

    # ── Reports ───────────────────────────────────────────────────────────────

    def eslins_report(self):
        return self.engine.eslins_report()

    def veritaxis_entry(self):
        return self.engine.veritaxis_entry()

    def validate_all(self):
        return self.engine.validate_all()

    def agent_results(self):
        return run_all_agents(self.registry, self.engine)
