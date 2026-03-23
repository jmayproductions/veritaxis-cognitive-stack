"""
Investigation Pipeline
======================
Chains the full actor_cognition + narrative_intelligence stack in the correct
omnicopilot order:

    NarrativeIntelligenceLayer (NIL)   — beats, arcs, tension, scenes
    → EquilibriumNarrativeSynthesizer  — 7-phase hypothesis reconciliation
    → RoleReasoningEngine  (§40)       — infer entity roles
    → IntentionMotivationEngine (§41)  — goals, plans, motivation vectors
    → DeceptionManipulationEngine (§42)— lie detection, misdirection, propaganda
    → AgendaInfluenceEngine (§43)      — agendas, ideology, power structures
    → CausalityEngine (§38)            — attach causal graph to the report

NIL + ENS run automatically when narrative_data is not pre-supplied.

Usage::

    pipeline = InvestigationPipeline("/path/to/investigation")
    report = pipeline.run(
        kg_data=..., evidence_fabric=..., timeline_data=...,
        causality_data=..., claims_data=..., nprs_data=..., doe_data=...
    )
    # report["roles"], report["intention"], report["deception"],
    # report["agenda"], report["causal_edges"], report["narrative_data"] all populated
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from .causality_engine import CausalityEngine, CausalEdge, CausationType
from .role_reasoning_engine import RoleReasoningEngine
from .intention_motivation_engine import IntentionMotivationEngine
from .deception_manipulation_engine import DeceptionManipulationEngine
from .agenda_influence_engine import AgendaInfluenceEngine
from layer_2_intelligence.narrative_intelligence import (
    NarrativeIntelligenceLayer,
    EquilibriumNarrativeSynthesizer,
)


# ── Result container ──────────────────────────────────────────────────────────

@dataclass
class InvestigationReport:
    investigation_id:  str
    entities_analyzed: int
    role_data:         dict
    intention_data:    dict
    deception_data:    dict
    agenda_data:       dict
    causal_summary:    dict
    narrative_data:    dict = field(default_factory=dict)
    pipeline_stages:   List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "investigation_id":  self.investigation_id,
            "entities_analyzed": self.entities_analyzed,
            "pipeline_stages":   self.pipeline_stages,
            "narrative_data":    self.narrative_data,
            "role_data":         self.role_data,
            "intention_data":    self.intention_data,
            "deception_data":    self.deception_data,
            "agenda_data":       self.agenda_data,
            "causal_summary":    self.causal_summary,
        }


# ── Pipeline ──────────────────────────────────────────────────────────────────

class InvestigationPipeline:
    """
    Five-stage actor cognition pipeline.

    Each stage feeds its output dict into the next stage as the
    appropriate `*_data` argument, matching the omnicopilot calling
    convention exactly.
    """

    def __init__(self, investigation_dir: str | Path):
        self.investigation_dir = Path(investigation_dir)
        self.investigation_dir.mkdir(parents=True, exist_ok=True)

        self.nil  = NarrativeIntelligenceLayer(str(self.investigation_dir))
        self.ens  = EquilibriumNarrativeSynthesizer(str(self.investigation_dir))
        self.rre  = RoleReasoningEngine(self.investigation_dir)
        self.ime  = IntentionMotivationEngine(str(self.investigation_dir))
        self.dme  = DeceptionManipulationEngine(str(self.investigation_dir))
        self.aime = AgendaInfluenceEngine(str(self.investigation_dir))
        self.ce   = CausalityEngine(investigation_id=self.investigation_dir.name)

    # ── Public API ────────────────────────────────────────────────────────────

    def run(
        self,
        kg_data:         Any = None,
        evidence_fabric: Any = None,
        causality_data:  Any = None,
        narrative_data:  Any = None,
        timeline_data:   Any = None,
        claims_data:     Any = None,
        nprs_data:       Any = None,
        doe_data:        Any = None,
        causal_edges:    Optional[List[CausalEdge]] = None,
    ) -> InvestigationReport:
        """
        Execute the full 5-stage pipeline and return an InvestigationReport.

        Parameters
        ----------
        kg_data          : knowledge graph dict  (entities list)
        evidence_fabric  : evidence fabric dict
        causality_data   : pre-computed causal edge dict (or None)
        narrative_data   : narrative analysis dict
        timeline_data    : timeline dict
        claims_data      : claims/fact-check dict
        nprs_data        : NPRS bias scores dict
        doe_data         : downstream outcome estimation dict
        causal_edges     : list of CausalEdge objects to load into CausalityEngine
        """
        kg_data         = kg_data         or {}
        evidence_fabric = evidence_fabric or {}
        causality_data  = causality_data  or {}
        timeline_data   = timeline_data   or {}
        claims_data     = claims_data     or {}
        nprs_data       = nprs_data       or {}
        doe_data        = doe_data        or {}

        stages: List[str] = []

        # ── Stage 0: Narrative Intelligence (NIL → ENS) ───────────────────────
        # Auto-run when narrative_data not pre-supplied
        if not narrative_data:
            nil_data = self.nil.process_investigation(
                evidence_fabric=evidence_fabric,
                timeline_data=timeline_data,
                kg_data=kg_data,
            )
            stages.append("NarrativeIntelligenceLayer")

            ens_results = self.ens.process_investigation(
                nil_data=nil_data,
                causality_data=causality_data,
                evidence_fabric=evidence_fabric,
            )
            stages.append("EquilibriumNarrativeSynthesizer")

            # Build narrative_data from ENS equilibrium narrative
            eq_narrative = ens_results["equilibrium_narrative"]
            narrative_data = {
                "equilibrium_narrative": eq_narrative.to_dict(),
                "nil_data": nil_data,
                "confidence_report": ens_results["confidence_report"].to_dict(),
                "narrative_beats": nil_data.get("narrative_beats", []),
                "turning_points": nil_data.get("turning_points", []),
                "emotional_state_map": nil_data.get("emotional_state_map", {}),
                "tension_curve": nil_data.get("tension_curve", []),
                "arc_map": nil_data.get("arc_map", {}),
            }
        else:
            nil_data = narrative_data.get("nil_data", {})

        # ── Stage 1: Role Reasoning ───────────────────────────────────────────
        role_data = self.rre.process_investigation(
            evidence_fabric=evidence_fabric,
            causality_data=causality_data,
            narrative_data=narrative_data,
            kg_data=kg_data,
            timeline_data=timeline_data,
        )
        stages.append("RoleReasoningEngine")

        # ── Stage 2: Intention & Motivation ───────────────────────────────────
        intention_data = self.ime.process_investigation(
            role_data=role_data,
            evidence_fabric=evidence_fabric,
            causality_data=causality_data,
            narrative_data=narrative_data,
            kg_data=kg_data,
            timeline_data=timeline_data,
        )
        stages.append("IntentionMotivationEngine")

        # ── Stage 3: Deception & Manipulation ────────────────────────────────
        deception_data = self.dme.process_investigation(
            intention_data=intention_data,
            role_data=role_data,
            evidence_fabric=evidence_fabric,
            causality_data=causality_data,
            narrative_data=narrative_data,
            kg_data=kg_data,
            claims_data=claims_data,
            timeline_data=timeline_data,
            nprs_data=nprs_data,
        )
        stages.append("DeceptionManipulationEngine")

        # ── Stage 4: Agenda & Influence ───────────────────────────────────────
        agenda_data = self.aime.process_investigation(
            deception_data=deception_data,
            intention_data=intention_data,
            role_data=role_data,
            narrative_data=narrative_data,
            causality_data=causality_data,
            evidence_fabric=evidence_fabric,
            kg_data=kg_data,
            timeline_data=timeline_data,
            claims_data=claims_data,
            nprs_data=nprs_data,
            doe_data=doe_data,
        )
        stages.append("AgendaInfluenceEngine")

        # ── Stage 5: Causal Analysis ──────────────────────────────────────────
        if causal_edges:
            for edge in causal_edges:
                self.ce.edges[edge.edge_id] = edge

        # Build causal summary from role entities
        entity_ids = [r["entity_id"] for r in role_data.get("roles", [])]
        causal_summary = self._build_causal_summary(entity_ids, causality_data)
        stages.append("CausalityEngine")

        # ── Assemble report ───────────────────────────────────────────────────
        entities_analyzed = role_data.get("entities_analyzed", 0)
        report = InvestigationReport(
            investigation_id=self.investigation_dir.name,
            entities_analyzed=entities_analyzed,
            role_data=role_data,
            intention_data=intention_data,
            deception_data=deception_data,
            agenda_data=agenda_data,
            causal_summary=causal_summary,
            narrative_data=narrative_data,
            pipeline_stages=stages,
        )

        out = self.investigation_dir / "investigation_report.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, indent=2, ensure_ascii=False)

        return report

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _build_causal_summary(
        self,
        entity_ids: List[str],
        causality_data: Any,
    ) -> dict:
        """Summarize causal relationships across the entity set."""
        edges = []
        if isinstance(causality_data, dict):
            edges = causality_data.get("edges", [])

        entity_set = set(entity_ids)
        internal_edges = [
            e for e in edges
            if isinstance(e, dict)
            and e.get("cause_entity") in entity_set
            and e.get("effect_entity") in entity_set
        ]

        # Per-entity outdegree from CausalityEngine if edges were loaded
        attributions: Dict[str, float] = {}
        for eid in entity_ids:
            try:
                attr = self.ce.compute_causal_attribution_scores(eid)
                if attr.get("attribution_possible"):
                    attributions[eid] = attr.get("top_attribution_score", 0.0)
            except Exception:
                pass

        return {
            "total_edges": len(edges),
            "internal_edges": len(internal_edges),
            "entity_attributions": attributions,
            "causal_engine_edges_loaded": len(self.ce.edges),
        }
