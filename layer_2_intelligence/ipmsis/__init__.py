"""ipmsis/__init__.py — IPMSISSystem facade.

Entry point: `IPMSISSystem.load()` populates the registry, runs all 6 agents,
and exposes a clean API for querying entities, topics, scored records,
rankings, ecosystem comparisons, and the MEIR report.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Union

from .models import (
    IPMSISRegistry,
    MediaEntityRecord, MediaTopicRecord,
    NFSIRecord, VVSRecord, NDIRecord, NCDRecord, OJCSRecord, ISIRecord, SABRecord,
    IndependentArchetype, MainstreamArchetype,
)
from .data_loader import populate_ipmsis_registry
from .scoring_engine import IPMSISEngine
from .agents import run_all_agents

__all__ = ["IPMSISSystem"]


class IPMSISSystem:
    """Independent Press vs Mainstream Media Intelligence System.

    Usage
    -----
    sys = IPMSISSystem.load()
    sys.entity("tucker_carlson")
    sys.ndi("hunter_biden_laptop")
    sys.rank_by_ndi()
    report = sys.meir()
    """

    MODULE_ID = "ipmsis"
    VERSION = "1.0"
    STACK_LAYER = "layer_2_intelligence"

    def __init__(self, registry: IPMSISRegistry, engine: IPMSISEngine, agent_outputs: Dict) -> None:
        self._registry = registry
        self._engine = engine
        self._agents = agent_outputs

    # ── Bootstrap ─────────────────────────────────────────────────────────────

    @classmethod
    def load(cls) -> "IPMSISSystem":
        """Populate registry, run all engines and agents, return ready system."""
        registry = IPMSISRegistry()
        populate_ipmsis_registry(registry)
        engine = IPMSISEngine(registry)
        agents = run_all_agents(registry)
        return cls(registry, engine, agents)

    # ── Entity accessors ──────────────────────────────────────────────────────

    def entity(self, entity_id: str) -> MediaEntityRecord:
        return self._registry.entities[entity_id]

    def independent_entities(self) -> List[MediaEntityRecord]:
        return self._registry.get_independent_entities()

    def mainstream_entities(self) -> List[MediaEntityRecord]:
        return self._registry.get_mainstream_entities()

    def entities_by_archetype(
        self, archetype: Union[IndependentArchetype, MainstreamArchetype, str]
    ) -> List[MediaEntityRecord]:
        arch_val = archetype.value if hasattr(archetype, "value") else archetype
        return [e for e in self._registry.entities.values() if e.archetype == arch_val]

    # ── Topic accessors ───────────────────────────────────────────────────────

    def topic(self, topic_id: str) -> MediaTopicRecord:
        return self._registry.topics[topic_id]

    # ── Per-topic record accessors ────────────────────────────────────────────

    def nfsi(self, topic_id: str) -> NFSIRecord:
        return self._registry.nfsi_records[topic_id]

    def vvs(self, topic_id: str) -> VVSRecord:
        return self._registry.vvs_records[topic_id]

    def ndi(self, topic_id: str) -> NDIRecord:
        return self._registry.ndi_records[topic_id]

    def ncd(self, topic_id: str) -> NCDRecord:
        return self._registry.ncd_records[topic_id]

    def sab(self, topic_id: str) -> SABRecord:
        return self._registry.sab_records[topic_id]

    def nfsi_gap(self, topic_id: str) -> float:
        """independent_nfsi - mainstream_nfsi for a topic."""
        return self._engine.nfsi_gap(topic_id)

    # ── Per-ecosystem record accessors ────────────────────────────────────────

    def ojcs(self, ecosystem: str = "INDEPENDENT") -> OJCSRecord:
        return self._registry.ojcs_records[ecosystem]

    def isi(self, ecosystem: str = "INDEPENDENT") -> ISIRecord:
        return self._registry.isi_records[ecosystem]

    # ── Rankings ──────────────────────────────────────────────────────────────

    def rank_by_ndi(self) -> List[str]:
        return self._engine.rank_by_ndi()

    def rank_by_sab(self) -> List[str]:
        return self._engine.rank_by_sab()

    def rank_by_nfsi_gap(self) -> List[str]:
        return self._engine.rank_by_nfsi_gap()

    # ── Classification helpers ────────────────────────────────────────────────

    def oppositional_topics(self) -> List[str]:
        """Topics where narrative ecosystems are OPPOSITIONAL (NDI > 80)."""
        return self._registry.get_oppositional_topics()

    def high_divergence_topics(self) -> List[str]:
        """Topics with NDI > 50 (HIGH_DIVERGENCE + OPPOSITIONAL)."""
        return self._registry.get_high_ndi_topics()

    def independent_dominant_topics(self) -> List[str]:
        """Topics where independent coverage dominates (SAB ≥ 50)."""
        return self._registry.get_independent_dominant_topics()

    def mainstream_leaning_topics(self) -> List[str]:
        """Topics with negative SAB (mainstream covers more)."""
        return self._registry.get_mainstream_leaning_topics()

    # ── Agent outputs ─────────────────────────────────────────────────────────

    def agent_output(self, agent_key: str) -> Dict:
        return self._agents[agent_key]

    # ── Composite reports ─────────────────────────────────────────────────────

    def ecosystem_comparison(self) -> Dict:
        return self._engine.ecosystem_comparison()

    def meir(self) -> Dict:
        """Media Ecosystem Intelligence Report."""
        return self._engine.meir()

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": self.MODULE_ID,
            "version": self.VERSION,
            "layer": self.STACK_LAYER,
            "full_name": "Independent Press vs Mainstream Media Intelligence System",
            "status": "production",
            "algorithms": 7,
            "algorithm_ids": ["NFSI", "VVS", "NDI", "NCD", "OJCS", "ISI", "SAB"],
            "agents": 6,
            "agent_ids": [
                "independent_tracker",
                "mainstream_tracker",
                "divergence",
                "osint",
                "incentive",
                "balance",
            ],
            "topics": 9,
            "entities": 12,
            "output_format": "MEIR",
            "integration_targets": ["mpss", "msis", "ngids", "bsews", "dcds"],
            "stack_position": 6,
        }

    # ── Registry access (raw) ─────────────────────────────────────────────────

    @property
    def registry(self) -> IPMSISRegistry:
        return self._registry
