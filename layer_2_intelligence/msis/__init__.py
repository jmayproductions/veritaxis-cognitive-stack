"""
MSIS — MediaSphere Intelligence System
Layer 2 Intelligence Module

Public facade: MSISSystem

Exposes:
  .load(verbose)              — populate registry from seed data + run all agents
  .engine                     — MSISEngine for direct score queries
  .agents                     — dict of all 9 agent instances
  .rank_by_mic()              — (topic, mic) sorted descending
  .influence_map()            — InfluenceEdge list
  .coherent_clusters()        — NCI COHERENT or SYNCHRONIZED cluster ids
  .synchronized_clusters()    — NCI SYNCHRONIZED cluster ids (threshold=80)
  .strongly_aligned_outlets() — NAS ≥ threshold outlet keys
  .high_mic_topics()          — MIC ≥ threshold topics
  .low_credibility_claims()   — CEW ≤ threshold claim ids
  .mean_mic()                 — float
  .highest_mic()              — (topic, mic)
  .audit()                    — AuditReport
  .summary()                  — full stats dict
  .to_veritaxis_registry_entry() — Veritaxis metadata dict
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .models import MSISRegistry
from .data_loader import populate_msis_registry
from .scoring_engine import MSISEngine, InfluenceEdge
from .agents import (
    IngestAgent,
    ClaimExtractionAgent,
    SourceProfilerAgent,
    NarrativeClusterAgent,
    IntentModelAgent,
    NetworkFlowAgent,
    AffiliationAgent,
    ScoringAgent,
    AuditAgent,
)
from .agents.audit_agent import AuditReport


class MSISSystem:
    """
    MediaSphere Intelligence System — unified facade.

    Typical usage::

        m = MSISSystem()
        m.load(verbose=True)

        print(m.rank_by_mic())
        print(m.influence_map())
        audit = m.audit()
        print(audit.summary())
        meta = m.to_veritaxis_registry_entry()
    """

    MODULE_ID      = "msis"
    MODULE_VERSION = "1.0.0"

    def __init__(self) -> None:
        self.registry: MSISRegistry = MSISRegistry()
        self.engine:   Optional[MSISEngine] = None
        self._agents:  Optional[Dict[str, object]] = None
        self._loaded   = False

    # ── Lifecycle ──────────────────────────────────────────────────────────

    def load(self, verbose: bool = False) -> "MSISSystem":
        """
        Populate registry from seed data, instantiate all agents, run pipeline.
        Safe to call multiple times — idempotent after first call.
        """
        if self._loaded:
            return self

        # 1. Seed registry
        self.registry = populate_msis_registry()

        # 2. Instantiate agents
        self._agents = {
            "ingest":             IngestAgent(self.registry),
            "claim_extraction":   ClaimExtractionAgent(self.registry),
            "source_profiler":    SourceProfilerAgent(self.registry),
            "narrative_cluster":  NarrativeClusterAgent(self.registry),
            "intent_model":       IntentModelAgent(self.registry),
            "network_flow":       NetworkFlowAgent(self.registry),
            "affiliation":        AffiliationAgent(self.registry),
            "scoring":            ScoringAgent(self.registry),
            "audit":              AuditAgent(self.registry),
        }

        # 3. Run pipeline
        ingest_result    = self._agents["ingest"].run()
        extract_result   = self._agents["claim_extraction"].run()
        profiler_reports = self._agents["source_profiler"].run()
        cluster_reports  = self._agents["narrative_cluster"].run()
        intent_reports   = self._agents["intent_model"].run()
        flow_reports     = self._agents["network_flow"].run()
        affil_reports    = self._agents["affiliation"].run()
        scoring_report   = self._agents["scoring"].run()

        # 4. Build scoring engine
        self.engine = MSISEngine(self.registry)

        if verbose:
            reg = self.registry
            print(f"[MSIS] Loaded: {len(reg.outlets)} outlets | "
                  f"{len(reg.signals)} signals | {len(reg.claims)} claims | "
                  f"{len(reg.clusters)} clusters")
            print(f"[MSIS] NCI scores: {len(reg.nci_scores)} | "
                  f"NAS: {len(reg.nas_scores)} | CEW: {len(reg.cew_scores)} | "
                  f"MIC: {len(reg.mic_scores)}")
            print(f"[MSIS] Scoring alerts: {len(scoring_report.alerts)}")

        self._loaded = True
        return self

    # ── Agent Access ───────────────────────────────────────────────────────

    @property
    def agents(self) -> Dict[str, object]:
        self._require_loaded()
        return self._agents  # type: ignore[return-value]

    def _require_loaded(self) -> None:
        if not self._loaded:
            raise RuntimeError("Call MSISSystem.load() before querying.")

    # ── Score Queries (delegate to engine) ────────────────────────────────

    def rank_by_mic(self) -> List[Tuple[str, float]]:
        self._require_loaded()
        return self.engine.rank_by_mic()  # type: ignore[union-attr]

    def influence_map(self) -> List[InfluenceEdge]:
        self._require_loaded()
        return self.engine.compute_influence_map()  # type: ignore[union-attr]

    def coherent_clusters(self) -> List[str]:
        self._require_loaded()
        return [s.cluster_id for s in self.engine.coherent_and_above()]  # type: ignore[union-attr]

    def synchronized_clusters(self, threshold: float = 80.0) -> List[str]:
        self._require_loaded()
        return [s.cluster_id for s in self.engine.synchronized_narratives(threshold)]  # type: ignore[union-attr]

    def strongly_aligned_outlets(self, threshold: float = 80.0) -> List[str]:
        self._require_loaded()
        return [s.source_id for s in self.engine.strongly_aligned_sources(threshold)]  # type: ignore[union-attr]

    def high_mic_topics(self, threshold: float = 55.0) -> List[str]:
        self._require_loaded()
        return [s.topic for s in self.engine.high_cognitive_impact_topics(threshold)]  # type: ignore[union-attr]

    def low_credibility_claims(self, threshold: float = 50.0) -> List[str]:
        self._require_loaded()
        return [s.claim_id for s in self.engine.low_credibility_claims(threshold)]  # type: ignore[union-attr]

    def mean_mic(self) -> float:
        self._require_loaded()
        return self.engine.mean_mic()  # type: ignore[union-attr]

    def highest_mic(self) -> Optional[Tuple[str, float]]:
        self._require_loaded()
        return self.engine.highest_mic()  # type: ignore[union-attr]

    def nci(self, cluster_id: str):
        self._require_loaded()
        return self.engine.compute_nci(cluster_id)  # type: ignore[union-attr]

    def nas(self, key: str):
        self._require_loaded()
        return self.engine.compute_nas(key)  # type: ignore[union-attr]

    def cew(self, claim_id: str):
        self._require_loaded()
        return self.engine.compute_cew(claim_id)  # type: ignore[union-attr]

    def mic(self, topic: str):
        self._require_loaded()
        return self.engine.compute_mic(topic)  # type: ignore[union-attr]

    # ── Agent Pipeline Reports ────────────────────────────────────────────

    def audit(self) -> AuditReport:
        self._require_loaded()
        return self._agents["audit"].run()  # type: ignore[index]

    def flow_report(self):
        self._require_loaded()
        return self._agents["network_flow"].run()  # type: ignore[index]

    def affiliation_report(self):
        self._require_loaded()
        return self._agents["affiliation"].run()  # type: ignore[index]

    def scoring_report(self):
        self._require_loaded()
        return self._agents["scoring"].run()  # type: ignore[index]

    def source_profiles(self):
        self._require_loaded()
        return self._agents["source_profiler"].run()  # type: ignore[index]

    # ── Composite Summary ─────────────────────────────────────────────────

    def summary(self) -> dict:
        self._require_loaded()
        engine_summary = self.engine.summary()  # type: ignore[union-attr]
        audit_report   = self.audit()
        return {
            **engine_summary,
            "audit": audit_report.summary(),
            "module_id": self.MODULE_ID,
            "version":   self.MODULE_VERSION,
        }

    # ── Veritaxis Registry Entry ──────────────────────────────────────────

    def to_veritaxis_registry_entry(self) -> dict:
        self._require_loaded()
        reg    = self.registry
        engine = self.engine

        ranked_mic = engine.rank_by_mic()  # type: ignore[union-attr]
        inf_map    = engine.compute_influence_map()  # type: ignore[union-attr]
        audit      = self.audit()

        return {
            "module_id":   self.MODULE_ID,
            "module_name": "MediaSphere Intelligence System",
            "version":     self.MODULE_VERSION,
            "layer":       "layer_2_intelligence",
            "spec_items":  [f"MSIS-{i:03d}" for i in range(1, 16)],
            "agents": {
                name: agent.describe()  # type: ignore[union-attr]
                for name, agent in self._agents.items()  # type: ignore[union-attr]
            },
            "stats": {
                "outlets":          len(reg.outlets),
                "signals":          len(reg.signals),
                "claims":           len(reg.claims),
                "clusters":         len(reg.clusters),
                "nci_scores":       len(reg.nci_scores),
                "nas_scores":       len(reg.nas_scores),
                "cew_scores":       len(reg.cew_scores),
                "mic_scores":       len(reg.mic_scores),
                "influence_edges":  len(inf_map),
                "audit_findings":   len(audit.findings),
                "data_gaps":        len(audit.data_gaps),
                "overall_confidence": audit.overall_confidence,
            },
            "top_mic_topic":    ranked_mic[0] if ranked_mic else None,
            "mean_mic":         engine.mean_mic(),  # type: ignore[union-attr]
            "coherent_clusters":      self.coherent_clusters(),
            "synchronized_clusters":  self.synchronized_clusters(),
            "strongly_aligned_outlets": self.strongly_aligned_outlets(),
            "integration_targets": [
                "ceks",        # historical baseline cross-reference
                "geofin",      # financial network overlay (FAM ↔ BCI)
                "wfls",        # labour flow context
                "msc",         # soft colonialism narrative comparison
                "fallax_core", # fallacy detection on extracted claims
            ],
            "algorithms": {
                "SPAV":  "5D source alignment vector with EMA drift detection",
                "NCI":   "(MessageSimilarity + TimingSynchronicity + SourceAlignment + AmplificationIntensity) / 4",
                "ILM":   "Multilabel probabilistic intent classifier P(intent|signal)",
                "ANFE":  "CascadeDepth + Breadth + Velocity + InfluencerCentrality + CrossPlatformTransfer",
                "FAM":   "OwnershipConcentration(HHI) + AdDependency + DonorExposure",
                "NAS":   "(ContentAlignment + HistoricalConsistency + AffiliationCorrelation) / 3",
                "CEW":   "Bayesian: EP*0.25 + CQ*0.20 + CC*0.15 + HA*0.25 + CH*0.15",
                "MIC":   "NCI*0.25 + NAS*0.20 + CEW*0.20 + ILM_mobilize*0.20 + ANFE_centrality*0.15",
            },
        }


__all__ = ["MSISSystem"]
