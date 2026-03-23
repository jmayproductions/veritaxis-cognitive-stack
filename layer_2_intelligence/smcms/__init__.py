"""SMCMS — Social Media Communication Monopoly System facade."""
from __future__ import annotations
from .models import SMCMSRegistry
from .data_loader import populate_smcms_registry
from .scoring_engine import SMCMSEngine
from .agents import build_agents, run_all_agents


class SMCMSSystem:
    def __init__(self, registry: SMCMSRegistry, engine: SMCMSEngine):
        self.registry = registry
        self.engine = engine

    @classmethod
    def load(cls) -> "SMCMSSystem":
        r = SMCMSRegistry()
        populate_smcms_registry(r)
        e = SMCMSEngine(r)
        return cls(r, e)

    def report(self):
        return self.engine.smcms_report()

    def agents(self):
        return build_agents(self.engine)

    def run_agents(self):
        return run_all_agents(self.engine)
