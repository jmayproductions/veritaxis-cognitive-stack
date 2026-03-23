"""IOCSS — Information Overload & Cognitive Saturation System."""
from __future__ import annotations
from .models import IOCSSRegistry, InfoContextType, IDLevel, CLLevel, SNRLevel
from .data_loader import populate_iocss_registry
from .scoring_engine import IOCSSEngine
from .agents import run_all_agents


class IOCSSSystem:
    def __init__(self, registry: IOCSSRegistry, engine: IOCSSEngine):
        self.registry = registry
        self.engine   = engine

    @classmethod
    def load(cls) -> "IOCSSSystem":
        r = IOCSSRegistry()
        populate_iocss_registry(r)
        e = IOCSSEngine(r)
        return cls(r, e)

    # ── Accessors ─────────────────────────────────────────────────────────────

    def environment(self, env_id: str):
        return self.registry.environments[env_id]

    def id_rec(self, env_id: str):
        return self.registry.id_records[env_id]

    def cl_rec(self, env_id: str):
        return self.registry.cl_records[env_id]

    def snr_rec(self, env_id: str):
        return self.registry.snr_records[env_id]

    def environments_by_context(self, ct: InfoContextType):
        return self.registry.get_by_context(ct)

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_id(self):
        return self.engine.rank_by_id()

    def rank_by_cl(self):
        return self.engine.rank_by_cl()

    def rank_by_snr(self):
        return self.engine.rank_by_snr()

    # ── Filters ───────────────────────────────────────────────────────────────

    def saturation_environments(self):
        return self.engine.saturation_environments()

    # ── Reports ───────────────────────────────────────────────────────────────

    def iocss_report(self):
        return self.engine.iocss_report()

    def veritaxis_entry(self):
        return self.engine.veritaxis_entry()

    def validate_all(self):
        return self.engine.validate_all()

    def agent_results(self):
        return run_all_agents(self.registry, self.engine)
