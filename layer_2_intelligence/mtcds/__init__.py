"""MTCDS — Media Trust & Credibility Dynamics System."""
from __future__ import annotations
from .models import MTCDSRegistry, MediaType, TSLevel, CDLevel, AMRLevel
from .data_loader import populate_mtcds_registry
from .scoring_engine import MTCDSEngine
from .agents import run_all_agents


class MTCDSSystem:
    def __init__(self, registry: MTCDSRegistry, engine: MTCDSEngine):
        self.registry = registry
        self.engine   = engine

    @classmethod
    def load(cls) -> "MTCDSSystem":
        r = MTCDSRegistry()
        populate_mtcds_registry(r)
        e = MTCDSEngine(r)
        return cls(r, e)

    # ── Accessors ─────────────────────────────────────────────────────────────

    def entity(self, entity_id: str):
        return self.registry.entities[entity_id]

    def ts(self, entity_id: str):
        return self.registry.ts_records[entity_id]

    def cd(self, entity_id: str):
        return self.registry.cd_records[entity_id]

    def amr(self, entity_id: str):
        return self.registry.amr_records[entity_id]

    def entities_by_type(self, mt: MediaType):
        return self.registry.get_by_media_type(mt)

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_ts(self):
        return self.engine.rank_by_ts()

    def rank_by_cd(self):
        return self.engine.rank_by_cd()

    def rank_by_amr(self):
        return self.engine.rank_by_amr()

    # ── Filters ───────────────────────────────────────────────────────────────

    def credibility_crisis_entities(self):
        return self.engine.credibility_crisis_entities()

    # ── Reports ───────────────────────────────────────────────────────────────

    def mtcds_report(self):
        return self.engine.mtcds_report()

    def veritaxis_entry(self):
        return self.engine.veritaxis_entry()

    def validate_all(self):
        return self.engine.validate_all()

    def agent_results(self):
        return run_all_agents(self.registry, self.engine)
