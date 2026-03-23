"""CIBFS — Cognitive Influence & Belief Formation System facade."""
from __future__ import annotations
from .models import CIBFSRegistry
from .data_loader import populate_cibfs_registry
from .scoring_engine import CIBFSEngine
from .agents import build_agents, run_all_agents


class CIBFSSystem:
    def __init__(self, registry: CIBFSRegistry, engine: CIBFSEngine):
        self.registry = registry
        self.engine = engine

    @classmethod
    def load(cls) -> "CIBFSSystem":
        r = CIBFSRegistry()
        populate_cibfs_registry(r)
        e = CIBFSEngine(r)
        return cls(r, e)

    def report(self):
        return self.engine.cibfs_report()

    def agents(self):
        return build_agents(self.engine)

    def run_agents(self):
        return run_all_agents(self.engine)