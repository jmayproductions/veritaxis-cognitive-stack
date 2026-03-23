"""dcds/__init__.py — Disaster Capitalism Detection System (DCDS) public facade.

Usage:
    from layer_2_intelligence.dcds import DCDSSystem
    m = DCDSSystem()
    m.load()
    print(m.dcl("911_attacks").dcl_score)       # 76.95
    print(m.rank_by_dcl()[0])                    # ("napoleonic_wars", 81.97)
    print(m.systemic_events())                   # ["napoleonic_wars"]
"""
from __future__ import annotations

from typing import Dict, List, Tuple, Any

from .data_loader import populate_dcds_registry
from .models import (
    DCDSRegistry, EISSRecord, BGIRecord, PEPSRecord, DCLRecord,
    BeneficiaryRecord, ArchetypeRecord, PatternAuditRecord,
    DisasterCapitalismArchetype, DCLLevel,
)
from .scoring_engine import DCDSEngine
from .agents import (
    EventImpactAgent, BeneficiaryAgent, PositioningAgent,
    BlackSwanFusionAgent, NarrativeAuditAgent, DCLScoringAgent,
)


class DCDSSystem:
    """Public API for the Disaster Capitalism Detection System.

    Pipeline:
        event_impact → beneficiary → positioning → black_swan_fusion
        → narrative_audit → dcl_scoring
    """

    def __init__(self) -> None:
        self.registry: DCDSRegistry | None = None
        self.engine: DCDSEngine | None = None
        self.agents: Dict[str, Any] = {}
        self._loaded = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def load(self, verbose: bool = True) -> "DCDSSystem":
        """Seed registry, initialise engines, run agent pipeline."""
        self.registry = populate_dcds_registry()

        # Agent swarm
        agent_order = [
            EventImpactAgent(self.registry),
            BeneficiaryAgent(self.registry),
            PositioningAgent(self.registry),
            BlackSwanFusionAgent(self.registry),
            NarrativeAuditAgent(self.registry),
            DCLScoringAgent(self.registry),
        ]
        for agent in agent_order:
            agent.run()
            self.agents[agent.KEY] = agent

        # Unified engine
        self.engine = DCDSEngine(self.registry)
        self._loaded = True

        if verbose:
            s = self.registry.summary()
            print(f"[DCDS] Loaded: {s['events']} events · {len(self.agents)} agents")
        return self

    def _assert_loaded(self) -> None:
        if not self._loaded:
            raise RuntimeError("DCDSSystem.load() must be called first.")

    # ── Per-event shortcut accessors ──────────────────────────────────────────

    def eiss(self, event_id: str) -> EISSRecord:
        self._assert_loaded()
        return self.engine.eiss.compute_eiss(event_id)

    def bgi(self, event_id: str) -> BGIRecord:
        self._assert_loaded()
        return self.engine.bgi.compute_bgi(event_id)

    def peps(self, event_id: str) -> PEPSRecord:
        self._assert_loaded()
        return self.engine.peps.compute_peps(event_id)

    def dcl(self, event_id: str) -> DCLRecord:
        self._assert_loaded()
        return self.engine.dcl.compute_dcl(event_id)

    def archetype(self, event_id: str) -> ArchetypeRecord:
        self._assert_loaded()
        return self.engine.archetype.classify(event_id)

    def audit(self, event_id: str) -> PatternAuditRecord:
        self._assert_loaded()
        return self.engine.audit.audit(event_id)

    def beneficiary(self, event_id: str) -> BeneficiaryRecord:
        self._assert_loaded()
        return self.registry.beneficiary_records[event_id]

    # ── Rankings & Filters ────────────────────────────────────────────────────

    def rank_by_dcl(self) -> List[Tuple[str, float]]:
        self._assert_loaded()
        return self.engine.dcl.rank_by_dcl()

    def rank_by_eiss(self) -> List[Tuple[str, float]]:
        self._assert_loaded()
        return self.engine.eiss.rank_by_eiss()

    def rank_by_bgi(self) -> List[Tuple[str, float]]:
        self._assert_loaded()
        return self.engine.bgi.rank_by_bgi()

    def rank_by_peps(self) -> List[Tuple[str, float]]:
        self._assert_loaded()
        return self.engine.peps.rank_by_peps()

    def systemic_events(self) -> List[str]:
        self._assert_loaded()
        return self.engine.dcl.systemic_events()

    def elevated_events(self) -> List[str]:
        self._assert_loaded()
        return self.engine.dcl.elevated_events()

    def get_dcl_alerts(self) -> Dict[str, List[str]]:
        self._assert_loaded()
        return self.engine.dcl.get_dcl_alerts()

    def high_impact_events(self, threshold: float = 80.0) -> List[str]:
        self._assert_loaded()
        return self.engine.eiss.high_impact(threshold)

    def extreme_beneficiaries(self, threshold: float = 70.0) -> List[str]:
        self._assert_loaded()
        return self.engine.bgi.extreme_beneficiaries(threshold)

    def high_positioning(self, threshold: float = 60.0) -> List[str]:
        self._assert_loaded()
        return self.engine.peps.high_positioning(threshold)

    def by_archetype(self, archetype: DisasterCapitalismArchetype) -> List[str]:
        self._assert_loaded()
        return self.engine.archetype.by_archetype(archetype)

    def failed_audits(self) -> List[str]:
        self._assert_loaded()
        return self.engine.audit.failed_audits()

    def summary(self) -> Dict:
        self._assert_loaded()
        return self.registry.summary()

    # ── Veritaxis Registry Entry ──────────────────────────────────────────────

    def to_veritaxis_registry_entry(self) -> Dict:
        self._assert_loaded()
        return {
            "module_id": "dcds",
            "name": "Disaster Capitalism Detection System",
            "version": "1.0.0",
            "status": "production",
            "agents": [
                {"key": a.KEY, "function": a.describe()["function"]}
                for a in self.agents.values()
            ],
            "algorithms": ["EISS", "BGI", "PEPS", "DCL", "ArchetypeClassifier",
                           "PatternAuditEngine", "BlackSwanFusion"],
            "integration_targets": [
                "bsews", "ngids", "msis", "mpss", "ceks", "geofin", "msc", "wfls",
            ],
            "dcl_thresholds": {"moderate": 21, "elevated": 51, "systemic": 81},
            "governance": [
                "probabilistic_only",
                "no_causation_claims",
                "corroboration_required",
                "audit_trail_mandatory",
            ],
            "event_types": [et.value for et in
                            __import__("layer_2_intelligence.dcds.models",
                                       fromlist=["EventType"]).EventType],
            "archetypes": [a.value for a in DisasterCapitalismArchetype],
        }
