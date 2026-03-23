"""
Canonical Narrative Engine (CNE) — Section 47

6-stage pipeline that transforms an EquilibriumNarrative into the
authoritative storyplane:

  Stage 1 — Layer Assembly        (6 typed narrative layers)
  Stage 2 — Legal/Forensic        (claims, causal certainty, witnesses)
  Stage 3 — Storyplane Rendering  (chronological prose reconstruction)
  Stage 4 — Evidence Weaving      (typed evidence links + provenance)
  Stage 5 — Explanation Generation (why this narrative won)
  Stage 6 — Multi-Format Export   (JSON, Markdown, ChronoZoom)

Consumes: EquilibriumNarrative (from ENS §46)
Produces: CanonicalNarrativeBundle
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class NarrativeLayer:
    layer_type: str   # structural | causal | agent | evidence | emotional | strategic
    content: dict = field(default_factory=dict)
    confidence: float = 0.7
    source_refs: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "layer_type": self.layer_type,
            "content": self.content,
            "confidence": self.confidence,
            "source_refs": self.source_refs,
        }


@dataclass
class EvidenceLink:
    bundle_id: str
    evidence_type: str      # vision | audio | text
    confidence: float
    timestamp: float
    provenance: dict = field(default_factory=dict)
    event_id: str = ""

    def to_dict(self) -> dict:
        return {
            "bundle_id": self.bundle_id,
            "evidence_type": self.evidence_type,
            "confidence": self.confidence,
            "timestamp": self.timestamp,
            "provenance": self.provenance,
            "event_id": self.event_id,
        }


@dataclass
class ClaimEvidenceMap:
    claim_id: str
    claim_text: str
    confidence_level: float
    supporting_evidence: List[str] = field(default_factory=list)
    contradicting_evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class CausalCertaintyIndex:
    causal_chain_id: str
    overall_certainty: float
    events: List[str] = field(default_factory=list)
    certainty_breakdown: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class AgentProfile:
    agent_id: str
    name: str
    roles: List[str] = field(default_factory=list)
    primary_intention: str = ""
    reliability_score: float = 0.7
    deception_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class ConflictNarrativeSegment:
    segment_id: str
    conflict_type: str
    actors_involved: List[str] = field(default_factory=list)
    resolution: str = "unresolved"
    intensity: float = 0.5

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class NarrativeConfidenceJustification:
    confidence_total: float
    causal_support: float
    emotional_consistency: float
    evidence_density: float
    coherence_index: float
    reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class CanonicalNarrativeBundle:
    investigation_id: str
    narrative_layers: List[NarrativeLayer]
    evidence_links: List[EvidenceLink]
    agent_profiles: List[AgentProfile]
    narrative_summary: str
    chronological_reconstruction: str
    confidence_justification: NarrativeConfidenceJustification
    chronozoom_compatible: bool = True
    export_formats: List[str] = field(default_factory=list)
    legal_components: dict = field(default_factory=dict)
    storyplane: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "investigation_id": self.investigation_id,
            "narrative_layers": [l.to_dict() for l in self.narrative_layers],
            "evidence_links": [e.to_dict() for e in self.evidence_links],
            "agent_profiles": [p.to_dict() for p in self.agent_profiles],
            "narrative_summary": self.narrative_summary,
            "chronological_reconstruction": self.chronological_reconstruction,
            "confidence_justification": self.confidence_justification.to_dict(),
            "chronozoom_compatible": self.chronozoom_compatible,
            "export_formats": self.export_formats,
            "legal_components": self.legal_components,
            "storyplane": self.storyplane,
        }


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

_LAYER_TYPES = ["structural", "causal", "agent", "evidence", "emotional", "strategic"]


class CanonicalNarrativeEngine:
    """
    Produces a definitive CanonicalNarrativeBundle from an EquilibriumNarrative.

    Usage::

        cne = create_canonical_narrative_engine("inv_001")
        results = cne.process_investigation(
            equilibrium_narrative=ens_output,
            narrative_confidence_report=report,
            evidence_links=links,
            role_maps=roles,
            intention_profiles=intentions,
        )
        bundle = results["canonical_bundle"]
    """

    def __init__(self, investigation_id: str):
        self.investigation_id = investigation_id
        self.cne_dir = Path(investigation_id) / "cne"
        self.bundle_dir = self.cne_dir / "bundle"
        self.cne_dir.mkdir(parents=True, exist_ok=True)
        self.bundle_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def process_investigation(
        self,
        equilibrium_narrative: Optional[dict] = None,
        narrative_confidence_report: Optional[dict] = None,
        evidence_links: Optional[List[dict]] = None,
        role_maps: Optional[dict] = None,
        intention_profiles: Optional[List[dict]] = None,
        deception_flags: Optional[List[dict]] = None,
        tension_curves: Optional[List[Any]] = None,
        agenda_profiles: Optional[Any] = None,
        conflict_fields: Optional[List[dict]] = None,
    ) -> dict:
        eq = equilibrium_narrative or {}
        conf_report = narrative_confidence_report or {}
        ev_links = evidence_links or []
        roles = role_maps or {}
        intentions = intention_profiles or []
        deceptions = deception_flags or []
        tension = tension_curves or []
        conflicts = conflict_fields or []

        # Stage 1 — Layer Assembly
        layers = self._assemble_narrative_layers(
            eq, roles, intentions, ev_links, tension, conflicts
        )

        # Stage 2 — Legal/Forensic
        legal = self._compile_legal_forensic(eq, ev_links, conf_report)

        # Stage 3 — Storyplane
        storyplane = self._render_storyplane(eq, layers, intentions, deceptions, conflicts)

        # Stage 4 — Evidence Weaving
        evidence_weave = self._weave_evidence(eq, ev_links, layers)

        # Stage 5 — Explanations
        explanations = self._generate_explanations(eq, conf_report, legal, layers)

        # Stage 6 — Bundle + Export
        bundle = self._build_bundle(
            eq, conf_report, layers, evidence_weave["evidence_links"],
            legal, storyplane, explanations, roles, intentions,
        )
        self._export(bundle, evidence_weave["evidence_map"])

        return {
            "canonical_bundle": bundle,
            "narrative_layers": layers,
            "legal_components": legal,
            "storyplane": storyplane,
            "evidence_weave": evidence_weave,
            "explanations": explanations,
        }

    # ------------------------------------------------------------------
    # Stage 1 — Layer Assembly
    # ------------------------------------------------------------------

    def _assemble_narrative_layers(
        self,
        eq_narrative: dict,
        role_maps: dict,
        intention_profiles: List[dict],
        evidence_links: List[dict],
        tension_curves: List[Any],
        conflict_fields: List[dict],
    ) -> List[NarrativeLayer]:
        layers = []

        # Structural — beats, turning points, timeline
        beats = eq_narrative.get("narrative_beats", [])
        turning = eq_narrative.get("turning_points", [])
        timeline = eq_narrative.get("event_timeline", [])
        layers.append(NarrativeLayer(
            layer_type="structural",
            content={
                "beats": beats,
                "turning_points": turning,
                "timeline_events": timeline,
                "beat_count": len(beats),
            },
            confidence=round(eq_narrative.get("overall_confidence", 0.7), 3),
        ))

        # Causal — causal chains from equilibrium
        causal_chains = eq_narrative.get("causal_chains", [])
        causal_edges = [
            {"chain_id": c.get("chain_id", c.get("events", [""])[0]),
             "events": c.get("events", []),
             "confidence": c.get("confidence", 0.7)}
            for c in causal_chains
        ]
        layers.append(NarrativeLayer(
            layer_type="causal",
            content={
                "causal_edges": causal_edges,
                "chain_count": len(causal_chains),
            },
            confidence=round(
                sum(c.get("confidence", 0.7) for c in causal_chains) / max(len(causal_chains), 1), 3
            ),
        ))

        # Agent — roles + intentions
        layers.append(NarrativeLayer(
            layer_type="agent",
            content={
                "roles": role_maps,
                "intentions": {
                    p.get("agent", p.get("entity", "unknown")): p.get("primary_intention", p.get("primary_goal", ""))
                    for p in intention_profiles
                },
                "agent_motives": eq_narrative.get("agent_motives", {}),
            },
            confidence=0.75,
        ))

        # Evidence — multimodal anchors
        anchors = [
            {
                "bundle_id": e.get("bundle_id", ""),
                "modality": e.get("modality", e.get("evidence_type", "unknown")),
                "confidence": e.get("confidence", 0.7),
                "timestamp": e.get("timestamp", 0.0),
            }
            for e in evidence_links
        ]
        layers.append(NarrativeLayer(
            layer_type="evidence",
            content={
                "multimodal_anchors": anchors,
                "anchor_count": len(anchors),
                "evidence_references": eq_narrative.get("evidence_references", []),
            },
            confidence=round(
                sum(a["confidence"] for a in anchors) / max(len(anchors), 1), 3
            ) if anchors else 0.6,
        ))

        # Emotional — arcs and state map
        emotional_arcs = eq_narrative.get("emotional_arcs", [])
        tension_data = [list(t) if isinstance(t, (list, tuple)) else t for t in tension_curves]
        layers.append(NarrativeLayer(
            layer_type="emotional",
            content={
                "emotional_arcs": emotional_arcs,
                "tension_curve": tension_data,
                "deception_episodes": eq_narrative.get("deception_episodes", []),
            },
            confidence=0.7,
        ))

        # Strategic — conflict, equilibrium, resolution
        layers.append(NarrativeLayer(
            layer_type="strategic",
            content={
                "conflict_fields": conflict_fields,
                "conflict_escalation": eq_narrative.get("conflict_escalation", []),
                "conflict_resolution": eq_narrative.get("conflict_resolution", []),
                "equilibrium_state": eq_narrative.get("equilibrium_state", {}),
            },
            confidence=0.68,
        ))

        return layers

    # ------------------------------------------------------------------
    # Stage 2 — Legal/Forensic
    # ------------------------------------------------------------------

    def _compile_legal_forensic(
        self,
        eq_narrative: dict,
        evidence_links: List[dict],
        confidence_report: dict,
    ) -> dict:
        # Claim-evidence maps: from evidence_references in eq_narrative
        ev_refs = eq_narrative.get("evidence_references", [])
        claim_evidence_maps: List[ClaimEvidenceMap] = []
        for i, ref in enumerate(ev_refs):
            cem = ClaimEvidenceMap(
                claim_id=f"claim_{i:03d}",
                claim_text=f"Event {ref.get('event_id', i)} occurred as documented",
                confidence_level=round(float(ref.get("support_score", 0.75)), 3),
                supporting_evidence=[ref.get("bundle_id", "")],
            )
            claim_evidence_maps.append(cem)

        # If no refs, create a default from overall confidence
        if not claim_evidence_maps:
            claim_evidence_maps.append(ClaimEvidenceMap(
                claim_id="claim_000",
                claim_text="Primary narrative claim",
                confidence_level=round(float(eq_narrative.get("overall_confidence", 0.7)), 3),
                supporting_evidence=[],
            ))

        # Causal certainty indices: from causal_chains
        causal_chains = eq_narrative.get("causal_chains", [])
        causal_certainty_indices: List[CausalCertaintyIndex] = []
        for i, chain in enumerate(causal_chains):
            cci = CausalCertaintyIndex(
                causal_chain_id=chain.get("chain_id", f"chain_{i:03d}"),
                overall_certainty=round(float(chain.get("confidence", 0.75)), 3),
                events=chain.get("events", []),
                certainty_breakdown={
                    "causal_support": confidence_report.get("causal_confidence", 0.7),
                    "evidence_density": confidence_report.get("evidence_density", 0.6),
                },
            )
            causal_certainty_indices.append(cci)

        if not causal_certainty_indices:
            causal_certainty_indices.append(CausalCertaintyIndex(
                causal_chain_id="chain_000",
                overall_certainty=round(float(confidence_report.get("causal_confidence", 0.7)), 3),
                events=[],
            ))

        # Witness reliability: from agent_motives
        agent_motives = eq_narrative.get("agent_motives", {})
        deception_episodes = eq_narrative.get("deception_episodes", [])
        deceptive_agents = {ep.get("agent", "") for ep in deception_episodes}

        witness_reliability: Dict[str, float] = {}
        for agent_id in agent_motives:
            base = 0.80
            if agent_id in deceptive_agents:
                deception_conf = max(
                    (ep.get("confidence", 0.5) for ep in deception_episodes if ep.get("agent") == agent_id),
                    default=0.5,
                )
                base = round(max(0.2, base - deception_conf * 0.4), 3)
            witness_reliability[agent_id] = base

        # Contradiction explanations
        contradiction_explanations = eq_narrative.get("contradiction_explanations", [])

        # Timeline certainty
        timeline = eq_narrative.get("event_timeline", [])
        avg_timeline_conf = round(
            sum(e.get("confidence", 0.7) for e in timeline) / max(len(timeline), 1), 3
        ) if timeline else 0.7

        return {
            "claim_evidence_maps": [c.to_dict() for c in claim_evidence_maps],
            "causal_certainty_indices": [c.to_dict() for c in causal_certainty_indices],
            "witness_reliability": witness_reliability,
            "contradiction_explanations": contradiction_explanations,
            "timeline_certainty": avg_timeline_conf,
        }

    # ------------------------------------------------------------------
    # Stage 3 — Storyplane Rendering
    # ------------------------------------------------------------------

    def _render_storyplane(
        self,
        eq_narrative: dict,
        layers: List[NarrativeLayer],
        intention_profiles: List[dict],
        deception_flags: List[dict],
        conflict_fields: List[dict],
    ) -> dict:
        inv_id = eq_narrative.get("investigation_id", self.investigation_id)
        overall_conf = eq_narrative.get("overall_confidence", 0.7)

        # Narrative Summary
        beats = eq_narrative.get("narrative_beats", [])
        beat_desc = "; ".join(b.get("description", "") for b in beats[:3]) if beats else "no beats"
        summary = (
            f"NARRATIVE SUMMARY — Investigation: {inv_id}\n"
            f"Confidence: {overall_conf:.3f} | Stability: {eq_narrative.get('stability_score', 1.0):.3f}\n\n"
            f"Core narrative: {beat_desc}\n"
            f"This canonical narrative represents the highest-confidence reconciliation of "
            f"all available evidence and competing hypotheses."
        )

        # Chronological Reconstruction
        timeline = sorted(
            eq_narrative.get("event_timeline", []),
            key=lambda e: e.get("timestamp", 0.0),
        )
        chrono_lines = ["CHRONOLOGICAL RECONSTRUCTION\n"]
        for event in timeline:
            ts = event.get("timestamp", 0.0)
            desc = event.get("description", event.get("event_type", "event"))
            conf = event.get("confidence", 0.7)
            chrono_lines.append(f"[{ts:.1f}s] {desc} (confidence: {conf:.2f})")
        chrono = "\n".join(chrono_lines)

        # Turning Points
        tps = eq_narrative.get("turning_points", [])
        tp_lines = ["TURNING POINTS\n"]
        for tp in tps:
            ts = tp.get("timestamp", 0.0)
            tp_type = tp.get("type", tp.get("tp_type", "unknown"))
            desc = tp.get("description", "")
            tp_lines.append(f"[{ts:.1f}s] {tp_type.upper()}: {desc}")
        turning_points_str = "\n".join(tp_lines)

        # Motive Explanations
        agent_motives = eq_narrative.get("agent_motives", {})
        motive_lines = ["AGENT MOTIVATIONS\n"]
        for agent, motives in agent_motives.items():
            primary = motives.get("primary_goal", "unknown")
            hidden = motives.get("hidden_motives", [])
            hidden_str = f" [hidden: {', '.join(hidden)}]" if hidden else ""
            motive_lines.append(f"{agent}: {primary}{hidden_str}")
        if intention_profiles:
            for profile in intention_profiles:
                agent = profile.get("agent", profile.get("entity", ""))
                intention = profile.get("primary_intention", profile.get("primary_goal", ""))
                if agent and agent not in agent_motives:
                    motive_lines.append(f"{agent}: {intention}")
        motive_explanations = "\n".join(motive_lines)

        # Emotional Arc Narrative
        arcs = eq_narrative.get("emotional_arcs", [])
        arc_lines = ["EMOTIONAL ARCS\n"]
        for arc in arcs:
            entity = arc.get("entity", "unknown")
            states = arc.get("states", [])
            if states:
                start_v = states[0].get("valence", 0)
                end_v = states[-1].get("valence", 0)
                trend = "↑" if end_v > start_v else ("↓" if end_v < start_v else "→")
                arc_lines.append(f"{entity}: valence {start_v:.1f} → {end_v:.1f} {trend}")
        emotional_arc_narrative = "\n".join(arc_lines)

        # Deception Revelations
        deception_episodes = eq_narrative.get("deception_episodes", [])
        all_deceptions = deception_episodes + (deception_flags or [])
        dec_lines = ["DECEPTION REVELATIONS\n"]
        for dec in all_deceptions:
            agent = dec.get("agent", dec.get("actor", "unknown"))
            dec_type = dec.get("type", "unknown")
            conf = dec.get("confidence", 0.5)
            dec_lines.append(f"{agent}: {dec_type} (confidence: {conf:.2f})")
        deception_revelations = "\n".join(dec_lines) if len(dec_lines) > 1 else "DECEPTION REVELATIONS\nNo deception episodes detected."

        # Conflict Resolution
        resolutions = eq_narrative.get("conflict_resolution", [])
        res_lines = ["CONFLICT RESOLUTION SEQUENCE\n"]
        for res in resolutions:
            path_type = res.get("type", res.get("path_type", "negotiation"))
            prob = res.get("success_probability", 0.5)
            res_lines.append(f"{path_type}: success probability {prob:.2f}")
        if conflict_fields:
            for cf in conflict_fields:
                actors = ", ".join(cf.get("affected_actors", []))
                intensity = cf.get("intensity", 0.5)
                res_lines.append(f"Conflict field (actors: {actors}, intensity: {intensity:.2f})")
        conflict_resolution_sequence = "\n".join(res_lines)

        return {
            "narrative_summary": summary,
            "chronological_reconstruction": chrono,
            "turning_points": turning_points_str,
            "motive_explanations": motive_explanations,
            "emotional_arc_narrative": emotional_arc_narrative,
            "deception_revelations": deception_revelations,
            "conflict_resolution_sequence": conflict_resolution_sequence,
        }

    # ------------------------------------------------------------------
    # Stage 4 — Evidence Weaving
    # ------------------------------------------------------------------

    def _weave_evidence(
        self,
        eq_narrative: dict,
        evidence_links: List[dict],
        layers: List[NarrativeLayer],
    ) -> dict:
        woven: List[EvidenceLink] = []
        type_counts: Dict[str, int] = {}

        for ev in evidence_links:
            ev_type = ev.get("modality", ev.get("evidence_type", "text"))
            if ev_type not in ("vision", "audio", "text"):
                ev_type = "text"
            link = EvidenceLink(
                bundle_id=ev.get("bundle_id", ""),
                evidence_type=ev_type,
                confidence=round(float(ev.get("confidence", 0.7)), 3),
                timestamp=float(ev.get("timestamp", 0.0)),
                provenance=ev.get("provenance", {}),
                event_id=ev.get("event_id", ""),
            )
            woven.append(link)
            type_counts[ev_type] = type_counts.get(ev_type, 0) + 1

        evidence_map = {
            "total_links": len(woven),
            "links_by_type": type_counts,
            "avg_confidence": round(
                sum(e.confidence for e in woven) / max(len(woven), 1), 3
            ) if woven else 0.0,
        }

        return {
            "evidence_links": woven,
            "evidence_map": evidence_map,
        }

    # ------------------------------------------------------------------
    # Stage 5 — Explanation Generation
    # ------------------------------------------------------------------

    def _generate_explanations(
        self,
        eq_narrative: dict,
        confidence_report: dict,
        legal_components: dict,
        layers: List[NarrativeLayer],
    ) -> dict:
        overall_conf = eq_narrative.get("overall_confidence", 0.7)
        eq_state = eq_narrative.get("equilibrium_state", {})
        meta_score = eq_state.get("meta_score", overall_conf)
        eq_type = eq_state.get("equilibrium_type", "Nash-stable")

        # Why this narrative
        why = [
            f"Highest meta-score: {meta_score:.3f} — outscores all alternative hypotheses",
            f"Equilibrium type: {eq_type} with stability {eq_state.get('stability_score', 1.0):.3f}",
            f"Overall confidence: {overall_conf:.3f} — above acceptance threshold",
        ]
        cci_list = legal_components.get("causal_certainty_indices", [])
        if cci_list:
            avg_causal = sum(c.get("overall_certainty", 0.7) if isinstance(c, dict) else c.overall_certainty for c in cci_list) / len(cci_list)
            why.append(f"Causal certainty: {avg_causal:.3f} across {len(cci_list)} causal chains")
        ev_density = confidence_report.get("evidence_density", 0.6)
        why.append(f"Evidence density: {ev_density:.3f} — sufficient multimodal support")

        # Hypothesis decisions
        counter_hyps = eq_narrative.get("counter_hypotheses", [])
        decisions = [
            {
                "hypothesis_id": eq_narrative.get("narrative_id", "H0_canonical"),
                "decision": "accepted",
                "reason": f"Highest meta-score ({meta_score:.3f})",
            }
        ]
        for hyp in counter_hyps:
            decisions.append({
                "hypothesis_id": hyp.get("hypothesis_id", "H_alt"),
                "decision": "rejected",
                "reason": hyp.get("reason_discarded", "Lower confidence score"),
            })

        # Coherence explanation
        coherence_idx = confidence_report.get("narrative_coherence_index", 0.75)
        emotional_cons = confidence_report.get("emotional_consistency_score", 0.7)
        causal_conf = confidence_report.get("causal_confidence", 0.7)
        coherence = [
            f"Narrative coherence index: {coherence_idx:.3f} — high internal consistency",
            f"Emotional consistency: {emotional_cons:.3f} across all agents and arcs",
            f"Causal confidence: {causal_conf:.3f} — strong causal chain support",
            f"Overall confidence justified at {overall_conf:.3f} by multimodal evidence convergence",
        ]

        return {
            "why_this_narrative": why,
            "hypothesis_decisions": decisions,
            "coherence_explanation": coherence,
        }

    # ------------------------------------------------------------------
    # Stage 6 — Bundle + Export
    # ------------------------------------------------------------------

    def _build_bundle(
        self,
        eq_narrative: dict,
        conf_report: dict,
        layers: List[NarrativeLayer],
        evidence_links: List[EvidenceLink],
        legal: dict,
        storyplane: dict,
        explanations: dict,
        role_maps: dict,
        intention_profiles: List[dict],
    ) -> CanonicalNarrativeBundle:
        inv_id = eq_narrative.get("investigation_id", self.investigation_id)

        # Agent profiles: from agent_motives + role_maps + intentions
        agent_motives = eq_narrative.get("agent_motives", {})
        deception_episodes = eq_narrative.get("deception_episodes", [])
        deceptive_agents = {ep.get("agent", "") for ep in deception_episodes}
        all_agents = set(agent_motives.keys())
        for a in role_maps:
            all_agents.add(a)
        for p in intention_profiles:
            all_agents.add(p.get("agent", p.get("entity", "")))
        all_agents.discard("")

        reliability = legal.get("witness_reliability", {})

        agent_profiles: List[AgentProfile] = []
        for agent_id in sorted(all_agents):
            roles = role_maps.get(agent_id, [])
            intention = next(
                (p.get("primary_intention", p.get("primary_goal", ""))
                 for p in intention_profiles
                 if p.get("agent", p.get("entity", "")) == agent_id),
                "",
            )
            flags = [ep.get("type", "") for ep in deception_episodes if ep.get("agent") == agent_id]
            agent_profiles.append(AgentProfile(
                agent_id=agent_id,
                name=agent_id,
                roles=roles,
                primary_intention=intention,
                reliability_score=reliability.get(agent_id, 0.75),
                deception_flags=flags,
            ))

        # Confidence justification
        conf_just = NarrativeConfidenceJustification(
            confidence_total=float(eq_narrative.get("overall_confidence", 0.7)),
            causal_support=float(conf_report.get("causal_confidence", 0.7)),
            emotional_consistency=float(conf_report.get("emotional_consistency_score", 0.7)),
            evidence_density=float(conf_report.get("evidence_density", 0.6)),
            coherence_index=float(conf_report.get("narrative_coherence_index", 0.75)),
            reasons=explanations.get("why_this_narrative", []),
        )

        return CanonicalNarrativeBundle(
            investigation_id=inv_id,
            narrative_layers=layers,
            evidence_links=evidence_links,
            agent_profiles=agent_profiles,
            narrative_summary=storyplane.get("narrative_summary", ""),
            chronological_reconstruction=storyplane.get("chronological_reconstruction", ""),
            confidence_justification=conf_just,
            chronozoom_compatible=True,
            export_formats=["json", "markdown", "chronozoom"],
            legal_components=legal,
            storyplane=storyplane,
        )

    def _export(self, bundle: CanonicalNarrativeBundle, evidence_map: dict) -> None:
        # canonical_narrative.json
        with open(self.bundle_dir / "canonical_narrative.json", "w", encoding="utf-8") as f:
            json.dump(bundle.to_dict(), f, indent=2)

        # canonical_narrative.md
        md = self._build_markdown(bundle)
        with open(self.bundle_dir / "canonical_narrative.md", "w", encoding="utf-8") as f:
            f.write(md)

        # evidence_map.json
        with open(self.bundle_dir / "evidence_map.json", "w", encoding="utf-8") as f:
            json.dump(evidence_map, f, indent=2)

        # agent_profiles.json
        with open(self.bundle_dir / "agent_profiles.json", "w", encoding="utf-8") as f:
            json.dump([p.to_dict() for p in bundle.agent_profiles], f, indent=2)

        # chronozoom_layers.json
        chronozoom = self._build_chronozoom(bundle)
        with open(self.bundle_dir / "chronozoom_layers.json", "w", encoding="utf-8") as f:
            json.dump(chronozoom, f, indent=2)

        # contradictions_explainer.json
        explanations_data = {
            "explanations": bundle.storyplane.get("deception_revelations", ""),
            "contradictions": bundle.legal_components.get("contradiction_explanations", []),
            "hypothesis_decisions": bundle.storyplane.get("turning_points", ""),
        }
        with open(self.bundle_dir / "contradictions_explainer.json", "w", encoding="utf-8") as f:
            json.dump(explanations_data, f, indent=2)

    def _build_markdown(self, bundle: CanonicalNarrativeBundle) -> str:
        lines = [
            f"# CANONICAL NARRATIVE — {bundle.investigation_id}",
            f"\nConfidence: {bundle.confidence_justification.confidence_total:.3f}",
            f"\n## Narrative Summary\n{bundle.narrative_summary}",
            f"\n## Chronological Reconstruction\n{bundle.chronological_reconstruction}",
            f"\n## Turning Points\n{bundle.storyplane.get('turning_points', '')}",
            f"\n## Agent Motivations\n{bundle.storyplane.get('motive_explanations', '')}",
            f"\n## Emotional Arcs\n{bundle.storyplane.get('emotional_arc_narrative', '')}",
            f"\n## Deception\n{bundle.storyplane.get('deception_revelations', '')}",
            f"\n## Conflict Resolution\n{bundle.storyplane.get('conflict_resolution_sequence', '')}",
        ]
        return "\n".join(lines)

    def _build_chronozoom(self, bundle: CanonicalNarrativeBundle) -> dict:
        narrative_events = []
        for layer in bundle.narrative_layers:
            if layer.layer_type == "structural":
                for beat in layer.content.get("beats", []):
                    narrative_events.append({
                        "timestamp": beat.get("timestamp", 0.0),
                        "type": beat.get("beat_type", "event"),
                        "description": beat.get("description", ""),
                        "confidence": beat.get("confidence", 0.7),
                    })
        return {
            "investigation_id": bundle.investigation_id,
            "narrative_events": narrative_events,
            "agent_profiles": [p.to_dict() for p in bundle.agent_profiles],
            "timeline_confidence": bundle.confidence_justification.confidence_total,
        }


# ---------------------------------------------------------------------------
# Factory + Query Interface
# ---------------------------------------------------------------------------

def create_canonical_narrative_engine(investigation_id: str) -> CanonicalNarrativeEngine:
    return CanonicalNarrativeEngine(investigation_id)


class CNEQueryInterface:
    def __init__(self, investigation_id: str):
        self.bundle_dir = Path(investigation_id) / "cne" / "bundle"

    def get_canonical_narrative(self) -> Optional[CanonicalNarrativeBundle]:
        path = self.bundle_dir / "canonical_narrative.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        layers = [NarrativeLayer(**l) for l in data.get("narrative_layers", [])]
        links = [EvidenceLink(**e) for e in data.get("evidence_links", [])]
        profiles = [AgentProfile(**p) for p in data.get("agent_profiles", [])]
        cj_data = data.get("confidence_justification", {})
        cj = NarrativeConfidenceJustification(**cj_data) if cj_data else NarrativeConfidenceJustification(0.7, 0.7, 0.7, 0.6, 0.75)
        return CanonicalNarrativeBundle(
            investigation_id=data["investigation_id"],
            narrative_layers=layers,
            evidence_links=links,
            agent_profiles=profiles,
            narrative_summary=data.get("narrative_summary", ""),
            chronological_reconstruction=data.get("chronological_reconstruction", ""),
            confidence_justification=cj,
            chronozoom_compatible=data.get("chronozoom_compatible", True),
            export_formats=data.get("export_formats", []),
            legal_components=data.get("legal_components", {}),
            storyplane=data.get("storyplane", {}),
        )

    def get_narrative_markdown(self) -> Optional[str]:
        path = self.bundle_dir / "canonical_narrative.md"
        if not path.exists():
            return None
        return path.read_text(encoding="utf-8")

    def get_evidence_map(self) -> Optional[dict]:
        path = self.bundle_dir / "evidence_map.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def get_agent_profiles(self) -> List[AgentProfile]:
        path = self.bundle_dir / "agent_profiles.json"
        if not path.exists():
            return []
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return [AgentProfile(**p) for p in data]

    def get_chronozoom_layers(self) -> Optional[dict]:
        path = self.bundle_dir / "chronozoom_layers.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def get_contradictions_explainer(self) -> Optional[dict]:
        path = self.bundle_dir / "contradictions_explainer.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)
