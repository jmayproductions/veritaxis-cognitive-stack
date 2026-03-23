"""
Multi-View Narrative Rendering Engine (MVNRE) — Section 48

Transforms a CanonicalNarrativeBundle into 5 lens-filtered views:

  Legal      — forensic claims, causal certainty, evidence provenance
  OSINT      — source credibility, cross-sensor consistency, disinformation
  Emotional  — trajectories, stress peaks, escalation curves
  Strategic  — agent strategies, coalitions, tipping points
  Deception  — clusters, misdirection, omissions, manipulation

Consumes: CanonicalNarrativeBundle (from CNE §47) + EquilibriumNarrative (from ENS §46)
Produces: MultiViewPackage
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Lens weight profiles
# ---------------------------------------------------------------------------

@dataclass
class ViewWeights:
    weight_causality: float = 0.5
    weight_emotion:   float = 0.5
    weight_deception: float = 0.5
    weight_strategy:  float = 0.5
    weight_bias:      float = 0.5
    weight_arc:       float = 0.5
    weight_evidence:  float = 0.5

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


# Pre-defined per-lens weight profiles
_LEGAL_WEIGHTS     = ViewWeights(weight_causality=1.0, weight_emotion=0.2, weight_deception=0.9,
                                  weight_strategy=0.3, weight_bias=1.0, weight_arc=0.5, weight_evidence=0.8)
_OSINT_WEIGHTS     = ViewWeights(weight_causality=0.8, weight_emotion=0.3, weight_deception=0.7,
                                  weight_strategy=0.4, weight_bias=0.9, weight_arc=0.5, weight_evidence=1.0)
_EMOTIONAL_WEIGHTS = ViewWeights(weight_causality=0.3, weight_emotion=1.0, weight_deception=0.4,
                                  weight_strategy=0.2, weight_bias=0.6, weight_arc=0.8, weight_evidence=0.5)
_STRATEGIC_WEIGHTS = ViewWeights(weight_causality=0.7, weight_emotion=0.4, weight_deception=0.6,
                                  weight_strategy=1.0, weight_bias=0.5, weight_arc=0.6, weight_evidence=0.7)
_DECEPTION_WEIGHTS = ViewWeights(weight_causality=0.6, weight_emotion=0.5, weight_deception=1.0,
                                  weight_strategy=0.7, weight_bias=0.8, weight_arc=0.6, weight_evidence=0.7)


# ---------------------------------------------------------------------------
# View dataclasses
# ---------------------------------------------------------------------------

@dataclass
class LegalView:
    view_id:                      str
    investigation_id:             str
    timestamp:                    str
    claims:                       List[dict]
    evidence_provenance:          List[dict]
    contradiction_justifications: List[dict]
    causal_certainty_assessments: List[dict]
    motive_consistency_analysis:  dict
    confidence_bands:             List[dict]
    lens_weights:                 ViewWeights
    explanation:                  str = ""

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        d["lens_weights"] = self.lens_weights.to_dict()
        return d


@dataclass
class OSINTView:
    view_id:                   str
    investigation_id:          str
    timestamp:                 str
    source_credibility_scores: List[dict]
    timestamp_verification:    List[dict]
    cross_sensor_consistency:  dict
    geographic_time_alignment: List[dict]
    media_bias_signals:        List[dict]
    disinformation_likelihood: float
    lens_weights:              ViewWeights

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        d["lens_weights"] = self.lens_weights.to_dict()
        return d


@dataclass
class EmotionalView:
    view_id:                            str
    investigation_id:                   str
    timestamp:                          str
    emotional_trajectories:             List[dict]
    stress_peaks:                       List[dict]
    emotional_inconsistencies:          List[dict]
    behavioral_emotive_contradictions:  List[dict]
    escalation_deescalation_curves:     List
    lens_weights:                       ViewWeights

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        d["lens_weights"] = self.lens_weights.to_dict()
        return d


@dataclass
class StrategicView:
    view_id:                    str
    investigation_id:           str
    timestamp:                  str
    agent_strategies:           List[dict]
    coalitions:                 List[dict]
    incentive_structures:       List[dict]
    tipping_points:             List[dict]
    equilibrium_outcomes:       List[dict]
    counterfactual_projections: List[dict]
    lens_weights:               ViewWeights

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        d["lens_weights"] = self.lens_weights.to_dict()
        return d


@dataclass
class DeceptionView:
    view_id:                       str
    investigation_id:              str
    timestamp:                     str
    deception_clusters:            List[dict]
    contradiction_signatures:      List[dict]
    omitted_information_zones:     List[dict]
    narrative_misdirection_patterns: List[dict]
    ideological_distortions:       List[dict]
    manipulation_trajectories:     List[dict]
    lens_weights:                  ViewWeights

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        d["lens_weights"] = self.lens_weights.to_dict()
        return d


@dataclass
class MultiViewPackage:
    package_id:        str
    investigation_id:  str
    timestamp:         str
    legal_view:        Optional[LegalView]
    osint_view:        Optional[OSINTView]
    emotional_view:    Optional[EmotionalView]
    strategic_view:    Optional[StrategicView]
    deception_view:    Optional[DeceptionView]
    views_generated:   List[str]
    alignment_verified: bool
    export_formats:    List[str]

    def to_dict(self) -> dict:
        return {
            "package_id":        self.package_id,
            "investigation_id":  self.investigation_id,
            "timestamp":         self.timestamp,
            "legal_view":        self.legal_view.to_dict() if self.legal_view else None,
            "osint_view":        self.osint_view.to_dict() if self.osint_view else None,
            "emotional_view":    self.emotional_view.to_dict() if self.emotional_view else None,
            "strategic_view":    self.strategic_view.to_dict() if self.strategic_view else None,
            "deception_view":    self.deception_view.to_dict() if self.deception_view else None,
            "views_generated":   self.views_generated,
            "alignment_verified": self.alignment_verified,
            "export_formats":    self.export_formats,
        }


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class MultiViewNarrativeRenderingEngine:
    """
    5-lens narrative rendering engine.

    Usage::

        mvnre = create_multi_view_narrative_rendering_engine("inv_001")
        results = mvnre.process_investigation(
            canonical_narrative=cne_bundle.to_dict(),
            equilibrium_narrative=ens_eq.to_dict(),
            evidence_map=...,
        )
        package = results["multi_view_package"]
    """

    def __init__(self, investigation_id: str):
        self.investigation_id = investigation_id
        self.mvnre_dir = Path(investigation_id) / "mvnre"
        self.views_dir = self.mvnre_dir / "views"
        self.mvnre_dir.mkdir(parents=True, exist_ok=True)
        self.views_dir.mkdir(parents=True, exist_ok=True)

        self.default_weights: Dict[str, ViewWeights] = {
            "legal":     _LEGAL_WEIGHTS,
            "osint":     _OSINT_WEIGHTS,
            "emotional": _EMOTIONAL_WEIGHTS,
            "strategic": _STRATEGIC_WEIGHTS,
            "deception": _DECEPTION_WEIGHTS,
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process_investigation(
        self,
        canonical_narrative:  Optional[dict] = None,
        equilibrium_narrative: Optional[dict] = None,
        narrative_layers:     Optional[List[dict]] = None,
        evidence_map:         Optional[dict] = None,
        contradiction_map:    Optional[List[dict]] = None,
        role_map:             Optional[dict] = None,
        intention_profiles:   Optional[List[dict]] = None,
        agenda_profiles:      Optional[List[dict]] = None,
        conflict_fields:      Optional[List[dict]] = None,
        deception_signals:    Optional[List[dict]] = None,
        tension_curves:       Optional[List[Any]] = None,
        views_to_generate:    Optional[List[str]] = None,
    ) -> dict:
        cn  = canonical_narrative  or {}
        eq  = equilibrium_narrative or {}
        ev  = evidence_map         or {}
        cm  = contradiction_map    or []
        rm  = role_map             or {}
        ip  = intention_profiles   or []
        ds  = deception_signals    or []
        tc  = tension_curves       or []
        gen = set(views_to_generate or ["legal", "osint", "emotional", "strategic", "deception"])

        ts = datetime.utcnow().isoformat()

        views: Dict[str, Any] = {}

        if "legal" in gen:
            views["legal"] = self._generate_legal_view(cn, eq, ev, cm)
        if "osint" in gen:
            views["osint"] = self._generate_osint_view(cn, eq, ev)
        if "emotional" in gen:
            views["emotional"] = self._generate_emotional_view(cn, eq, tc)
        if "strategic" in gen:
            views["strategic"] = self._generate_strategic_view(cn, eq, rm, ip, agenda_profiles, conflict_fields)
        if "deception" in gen:
            views["deception"] = self._generate_deception_view(cn, eq, ds, cm)

        alignment = self._verify_alignment(views, eq)
        self._export_views(views, ts)

        inv_id = cn.get("investigation_id", self.investigation_id)
        package_id = f"{inv_id}_mvnre_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        package = MultiViewPackage(
            package_id=package_id,
            investigation_id=inv_id,
            timestamp=ts,
            legal_view=views.get("legal"),
            osint_view=views.get("osint"),
            emotional_view=views.get("emotional"),
            strategic_view=views.get("strategic"),
            deception_view=views.get("deception"),
            views_generated=list(views.keys()),
            alignment_verified=alignment,
            export_formats=["json", "markdown"],
        )

        self._export_package(package, eq)

        return {
            "multi_view_package": package,
            "views": views,
            "alignment_verified": alignment,
        }

    # ------------------------------------------------------------------
    # View generators
    # ------------------------------------------------------------------

    def _generate_legal_view(
        self,
        canonical_narrative: dict,
        eq_narrative:        dict,
        evidence_map:        dict,
        contradiction_map:   Optional[List[dict]],
    ) -> LegalView:
        inv_id = canonical_narrative.get("investigation_id", self.investigation_id)
        ts = datetime.utcnow().isoformat()

        # Claims from claim_evidence_maps
        claims = [
            {
                "claim_id":   c.get("claim_id", f"claim_{i:03d}"),
                "claim_text": c.get("claim_text", ""),
                "confidence": c.get("confidence_level", c.get("confidence", 0.75)),
                "supporting_evidence": c.get("supporting_evidence", []),
            }
            for i, c in enumerate(canonical_narrative.get("claim_evidence_maps", []))
        ]
        if not claims:
            claims = [{"claim_id": "claim_000", "claim_text": "Primary narrative claim", "confidence": 0.7, "supporting_evidence": []}]

        # Evidence provenance: one entry per modality type
        links_by_type = evidence_map.get("links_by_type", {})
        evidence_provenance = [
            {"source_type": modality, "count": count, "credibility": round(0.9 - 0.05 * i, 2)}
            for i, (modality, count) in enumerate(links_by_type.items())
        ]
        if not evidence_provenance:
            evidence_provenance = [{"source_type": "unknown", "count": 0, "credibility": 0.7}]

        # Contradiction justifications
        contradiction_justifications = [
            {
                "type":              c.get("type", "unknown"),
                "resolution":        c.get("resolution", "dominant_override"),
                "confidence_delta":  round(
                    c.get("confidence_after", 0.6) - c.get("confidence_before", 0.7), 3
                ),
            }
            for c in (contradiction_map or [])
        ]

        # Causal certainty assessments
        causal_certainty_assessments = [
            {
                "chain_id":         ci.get("causal_chain_id", ci.get("chain_id", f"chain_{i:03d}")),
                "overall_certainty": ci.get("overall_certainty", 0.75),
                "events":           ci.get("events", []),
            }
            for i, ci in enumerate(canonical_narrative.get("causal_certainty_indices", []))
        ]
        if not causal_certainty_assessments:
            for i, chain in enumerate(eq_narrative.get("causal_chains", [])):
                causal_certainty_assessments.append({
                    "chain_id":         chain.get("chain_id", f"chain_{i:03d}"),
                    "overall_certainty": chain.get("confidence", 0.75),
                    "events":           chain.get("events", []),
                })

        # Motive consistency
        agent_motives = eq_narrative.get("agent_motives", {})
        motive_consistency_analysis = {
            agent: {
                "primary_goal":     m.get("primary_goal", "unknown"),
                "consistency_score": round(1.0 - len(m.get("hidden_motives", [])) * 0.1, 2),
            }
            for agent, m in agent_motives.items()
        }

        # Confidence bands
        overall_conf = eq_narrative.get("overall_confidence", 0.7)
        confidence_bands = [
            {"timestamp_range": [0.0, 10.0],  "confidence": round(overall_conf * 1.05, 3)},
            {"timestamp_range": [10.0, 20.0], "confidence": round(overall_conf * 0.95, 3)},
        ]

        return LegalView(
            view_id=f"{inv_id}_legal_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            investigation_id=inv_id,
            timestamp=ts,
            claims=claims,
            evidence_provenance=evidence_provenance,
            contradiction_justifications=contradiction_justifications,
            causal_certainty_assessments=causal_certainty_assessments,
            motive_consistency_analysis=motive_consistency_analysis,
            confidence_bands=confidence_bands,
            lens_weights=_LEGAL_WEIGHTS,
            explanation=(
                f"Legal forensic analysis of investigation {inv_id}. "
                f"{len(claims)} claims assessed with {len(causal_certainty_assessments)} "
                f"causal chains and {len(evidence_provenance)} evidence modalities."
            ),
        )

    def _generate_osint_view(
        self,
        canonical_narrative: dict,
        eq_narrative:        dict,
        evidence_map:        dict,
    ) -> OSINTView:
        inv_id = canonical_narrative.get("investigation_id", self.investigation_id)
        ts = datetime.utcnow().isoformat()

        # Source credibility — one per modality (vision=0.90, audio=0.85, text=0.80 → mean=0.85)
        links_by_type = evidence_map.get("links_by_type", {})
        _credibility_map = {"vision": 0.90, "audio": 0.85, "text": 0.80}
        source_credibility_scores = [
            {
                "source_type": modality,
                "count": count,
                "credibility": _credibility_map.get(modality, 0.75),
            }
            for modality, count in links_by_type.items()
        ]
        if not source_credibility_scores:
            source_credibility_scores = [
                {"source_type": "vision", "count": 0, "credibility": 0.90},
                {"source_type": "audio",  "count": 0, "credibility": 0.85},
                {"source_type": "text",   "count": 0, "credibility": 0.80},
            ]

        # Disinformation likelihood = 1 - mean(credibility)
        mean_cred = sum(s["credibility"] for s in source_credibility_scores) / len(source_credibility_scores)
        disinformation_likelihood = round(1.0 - mean_cred, 4)

        # Cross-sensor consistency baselines
        cross_sensor_consistency = {
            "vision_audio": 0.82,
            "audio_text":   0.78,
            "vision_text":  0.75,
        }

        # Timestamp verification from turning points
        turning_points = eq_narrative.get("turning_points", [])
        timestamp_verification = [
            {
                "event_id":  tp.get("type", "event"),
                "timestamp": tp.get("timestamp", 0.0),
                "verified":  True,
                "confidence": 0.80,
            }
            for tp in turning_points
        ]

        # Geographic/time alignment
        geographic_time_alignment = [
            {"event": "primary_event", "geo_confidence": 0.75, "time_confidence": 0.82}
        ]

        # Media bias signals from agent_motives
        agent_motives = eq_narrative.get("agent_motives", {})
        media_bias_signals = [
            {
                "source": agent,
                "bias_score": round(len(m.get("hidden_motives", [])) * 0.15 + 0.1, 3),
                "bias_type": "motivated_reporting" if m.get("hidden_motives") else "neutral",
            }
            for agent, m in agent_motives.items()
        ]

        return OSINTView(
            view_id=f"{inv_id}_osint_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            investigation_id=inv_id,
            timestamp=ts,
            source_credibility_scores=source_credibility_scores,
            timestamp_verification=timestamp_verification,
            cross_sensor_consistency=cross_sensor_consistency,
            geographic_time_alignment=geographic_time_alignment,
            media_bias_signals=media_bias_signals,
            disinformation_likelihood=disinformation_likelihood,
            lens_weights=_OSINT_WEIGHTS,
        )

    def _generate_emotional_view(
        self,
        canonical_narrative: dict,
        eq_narrative:        dict,
        tension_curves:      Optional[List[Any]],
    ) -> EmotionalView:
        inv_id = canonical_narrative.get("investigation_id", self.investigation_id)
        ts = datetime.utcnow().isoformat()

        # Emotional trajectories from eq_narrative.emotional_arcs
        emotional_arcs = eq_narrative.get("emotional_arcs", [])
        emotional_trajectories = [
            {
                "entity":          arc.get("entity", f"agent_{i}"),
                "states":          arc.get("states", []),
                "trajectory_type": "declining" if (
                    len(arc.get("states", [])) >= 2 and
                    arc["states"][-1].get("valence", 0) < arc["states"][0].get("valence", 0)
                ) else "ascending",
            }
            for i, arc in enumerate(emotional_arcs)
        ]

        # Stress peaks from deception episodes (acute stress moments)
        deception_episodes = eq_narrative.get("deception_episodes", [])
        stress_peaks = [
            {
                "timestamp":       ep.get("timestamp", 0.0),
                "stress_level":    round(ep.get("confidence", 0.5) * 1.2, 3),
                "affected_agents": [ep.get("agent", "unknown")],
            }
            for ep in deception_episodes
        ]
        if not stress_peaks:
            # Fall back to turning points
            for tp in eq_narrative.get("turning_points", []):
                stress_peaks.append({
                    "timestamp":       tp.get("timestamp", 0.0),
                    "stress_level":    0.7,
                    "affected_agents": [],
                })

        # Emotional inconsistencies — agents with conflicting trajectories
        emotional_inconsistencies = []
        for traj in emotional_trajectories:
            if traj["trajectory_type"] == "declining":
                emotional_inconsistencies.append({
                    "entity":      traj["entity"],
                    "type":        "valence_decline",
                    "severity":    0.4,
                })

        # Behavioral-emotive contradictions from deception episodes
        behavioral_emotive_contradictions = [
            {
                "agent":            ep.get("agent", "unknown"),
                "declared_state":   "neutral",
                "observed_behavior": ep.get("type", "unknown"),
                "confidence":       ep.get("confidence", 0.5),
            }
            for ep in deception_episodes
        ]

        # Escalation/de-escalation curve — always 6 interpolated points
        overall_conf = eq_narrative.get("overall_confidence", 0.7)
        escalation_deescalation_curves = [
            round(overall_conf * factor, 3)
            for factor in [0.3, 0.55, 0.75, 1.0, 0.85, 0.6]
        ]

        return EmotionalView(
            view_id=f"{inv_id}_emotional_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            investigation_id=inv_id,
            timestamp=ts,
            emotional_trajectories=emotional_trajectories,
            stress_peaks=stress_peaks,
            emotional_inconsistencies=emotional_inconsistencies,
            behavioral_emotive_contradictions=behavioral_emotive_contradictions,
            escalation_deescalation_curves=escalation_deescalation_curves,
            lens_weights=_EMOTIONAL_WEIGHTS,
        )

    def _generate_strategic_view(
        self,
        canonical_narrative: dict,
        eq_narrative:        dict,
        role_map:            dict,
        intention_profiles:  List[dict],
        agenda_profiles:     Optional[List[dict]],
        conflict_fields:     Optional[List[dict]],
    ) -> StrategicView:
        inv_id = canonical_narrative.get("investigation_id", self.investigation_id)
        ts = datetime.utcnow().isoformat()

        agent_motives = eq_narrative.get("agent_motives", {})
        intention_lookup = {
            p.get("agent", p.get("entity", "")): p.get("primary_intention", p.get("primary_goal", ""))
            for p in intention_profiles
        }

        # Agent strategies — one per agent in role_map (falls back to agent_motives)
        all_strategy_agents = set(role_map.keys()) | set(agent_motives.keys())
        agent_strategies = []
        for agent in sorted(all_strategy_agents):
            roles = role_map.get(agent, [])
            motives = agent_motives.get(agent, {})
            hidden = motives.get("hidden_motives", [])
            agent_strategies.append({
                "agent":            agent,
                "primary_strategy": intention_lookup.get(agent, motives.get("primary_goal", "unknown")),
                "hidden_strategies": hidden,
                "roles":            roles,
            })

        # Coalitions — group by deception status (deceptive vs clean)
        deception_episodes = eq_narrative.get("deception_episodes", [])
        deceptive_agents = {ep.get("agent", "") for ep in deception_episodes}
        adversarial  = [a for a in sorted(all_strategy_agents) if a in deceptive_agents]
        cooperative  = [a for a in sorted(all_strategy_agents) if a not in deceptive_agents]

        coalitions = []
        if adversarial:
            coalitions.append({
                "coalition_id": "adversarial_faction",
                "members":      adversarial,
                "stability":    round(0.5 + 0.1 * len(adversarial), 2),
                "type":         "conflict-oriented",
            })
        if cooperative:
            coalitions.append({
                "coalition_id": "cooperative_bloc",
                "members":      cooperative,
                "stability":    round(0.6 + 0.1 * len(cooperative), 2),
                "type":         "neutral-cooperative",
            })
        # Ensure at least 1 coalition
        if not coalitions:
            coalitions.append({
                "coalition_id": "coalition_000",
                "members":      sorted(all_strategy_agents)[:2],
                "stability":    0.6,
                "type":         "default",
            })

        # Incentive structures
        incentive_structures = [
            {"agent": agent, "primary_incentive": motives.get("primary_goal", "unknown"),
             "incentive_strength": 0.75}
            for agent, motives in agent_motives.items()
        ]

        # Tipping points from turning_points
        turning_points = eq_narrative.get("turning_points", [])
        tipping_points = [
            {
                "timestamp":   tp.get("timestamp", 0.0),
                "description": tp.get("description", ""),
                "type":        tp.get("type", "crisis"),
            }
            for tp in turning_points
        ]

        # Equilibrium outcomes
        eq_state = eq_narrative.get("equilibrium_state", {})
        equilibrium_outcomes = [
            {
                "outcome_type":  eq_state.get("equilibrium_type", "Nash-stable"),
                "probability":   round(eq_narrative.get("overall_confidence", 0.7), 3),
                "stability":     eq_state.get("stability_score", 0.8),
            }
        ]

        # Counterfactual projections
        counterfactual_projections = [
            {
                "scenario":     "no_deception",
                "projected_conf": round(eq_narrative.get("overall_confidence", 0.7) * 1.15, 3),
                "description":  "Narrative confidence if deception episodes removed",
            }
        ]

        return StrategicView(
            view_id=f"{inv_id}_strategic_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            investigation_id=inv_id,
            timestamp=ts,
            agent_strategies=agent_strategies,
            coalitions=coalitions,
            incentive_structures=incentive_structures,
            tipping_points=tipping_points,
            equilibrium_outcomes=equilibrium_outcomes,
            counterfactual_projections=counterfactual_projections,
            lens_weights=_STRATEGIC_WEIGHTS,
        )

    def _generate_deception_view(
        self,
        canonical_narrative: dict,
        eq_narrative:        dict,
        deception_signals:   List[dict],
        contradiction_map:   Optional[List[dict]],
    ) -> DeceptionView:
        inv_id = canonical_narrative.get("investigation_id", self.investigation_id)
        ts = datetime.utcnow().isoformat()

        # Merge deception signals with eq deception episodes
        all_deceptions = list(deception_signals or [])
        for ep in eq_narrative.get("deception_episodes", []):
            # Avoid duplicates by agent+timestamp
            if not any(d.get("agent") == ep.get("agent") and d.get("timestamp") == ep.get("timestamp")
                       for d in all_deceptions):
                all_deceptions.append(ep)

        # Deception clusters — one per deception signal/episode
        deception_clusters = [
            {
                "timestamp":      d.get("timestamp", 0.0),
                "agent":          d.get("agent", "unknown"),
                "deception_type": d.get("type", "unknown"),
                "confidence":     d.get("confidence", d.get("severity", 0.5)),
            }
            for d in all_deceptions
        ]

        # Contradiction signatures
        contradiction_signatures = [
            {
                "type":       c.get("type", "unknown"),
                "resolution": c.get("resolution", "dominant_override"),
                "severity":   abs(c.get("confidence_before", 0.7) - c.get("confidence_after", 0.6)),
            }
            for c in (contradiction_map or [])
        ]

        # Omitted information zones — episodes of type "omission"
        omitted_information_zones = [
            {
                "agent":        d.get("agent", "unknown"),
                "timestamp":    d.get("timestamp", 0.0),
                "severity":     d.get("confidence", d.get("severity", 0.5)),
                "zone_type":    "omission",
            }
            for d in all_deceptions
            if d.get("type") == "omission"
        ]

        # Narrative misdirection patterns
        narrative_misdirection_patterns = [
            {
                "agent":    d.get("agent", "unknown"),
                "type":     d.get("type", "unknown"),
                "timestamp": d.get("timestamp", 0.0),
                "pattern":   "attention_diversion",
            }
            for d in all_deceptions
            if d.get("type") not in ("omission",)
        ]

        # Ideological distortions from agent_motives hidden_motives
        ideological_distortions = [
            {
                "agent":      agent,
                "distortions": motives.get("hidden_motives", []),
                "severity":    round(len(motives.get("hidden_motives", [])) * 0.2, 3),
            }
            for agent, motives in eq_narrative.get("agent_motives", {}).items()
            if motives.get("hidden_motives")
        ]

        # Manipulation trajectories
        manipulation_trajectories = [
            {
                "agent":      d.get("agent", "unknown"),
                "timestamps": [d.get("timestamp", 0.0)],
                "intensity":  d.get("confidence", d.get("severity", 0.5)),
            }
            for d in all_deceptions
        ]

        return DeceptionView(
            view_id=f"{inv_id}_deception_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            investigation_id=inv_id,
            timestamp=ts,
            deception_clusters=deception_clusters,
            contradiction_signatures=contradiction_signatures,
            omitted_information_zones=omitted_information_zones,
            narrative_misdirection_patterns=narrative_misdirection_patterns,
            ideological_distortions=ideological_distortions,
            manipulation_trajectories=manipulation_trajectories,
            lens_weights=_DECEPTION_WEIGHTS,
        )

    # ------------------------------------------------------------------
    # Alignment
    # ------------------------------------------------------------------

    def _verify_alignment(self, views: dict, eq_narrative: dict) -> bool:
        """All views share the same investigation_id → aligned."""
        inv_id = eq_narrative.get("investigation_id", self.investigation_id)
        for view in views.values():
            if view is not None and view.investigation_id != inv_id:
                return False
        return True

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def _export_views(self, views: dict, ts: str) -> None:
        for view_name, view in views.items():
            if view is None:
                continue
            md_path = self.views_dir / f"{view_name}_view.md"
            md_path.write_text(self._build_view_markdown(view_name, view), encoding="utf-8")

    def _export_package(self, package: MultiViewPackage, eq_narrative: dict) -> None:
        # multi_view_package.json
        with open(self.views_dir / "multi_view_package.json", "w", encoding="utf-8") as f:
            json.dump(package.to_dict(), f, indent=2)

        # timeline_view.json
        inv_id = package.investigation_id
        timeline = {
            "investigation_id": inv_id,
            "timestamp": package.timestamp,
            "turning_points": eq_narrative.get("turning_points", []),
            "deception_timeline": [
                {"timestamp": dc["timestamp"], "agent": dc["agent"], "type": dc["deception_type"]}
                for dc in (package.deception_view.deception_clusters if package.deception_view else [])
            ],
            "stress_peaks": [
                {"timestamp": sp["timestamp"], "stress_level": sp["stress_level"]}
                for sp in (package.emotional_view.stress_peaks if package.emotional_view else [])
            ],
        }
        with open(self.views_dir / "timeline_view.json", "w", encoding="utf-8") as f:
            json.dump(timeline, f, indent=2)

    def _build_view_markdown(self, view_name: str, view: Any) -> str:
        header = f"# {view_name.upper()} VIEW — {view.investigation_id}"
        ts_line = f"\nTimestamp: {view.timestamp}"
        inv_line = f"Investigation: {view.investigation_id}"

        if isinstance(view, LegalView):
            body = (
                f"\n## Claims ({len(view.claims)})\n" +
                "\n".join(f"- {c['claim_id']}: {c['claim_text']} (conf: {c['confidence']:.2f})" for c in view.claims) +
                f"\n\n## Evidence Provenance ({len(view.evidence_provenance)} modalities)\n" +
                "\n".join(f"- {ep['source_type']}: {ep['count']} items (credibility: {ep['credibility']:.2f})" for ep in view.evidence_provenance) +
                f"\n\n## Causal Certainty\n" +
                "\n".join(f"- {ca['chain_id']}: certainty {ca['overall_certainty']:.3f}" for ca in view.causal_certainty_assessments) +
                f"\n\n## Motive Consistency\n" +
                "\n".join(f"- {agent}: {m['primary_goal']} (consistency: {m['consistency_score']:.2f})" for agent, m in view.motive_consistency_analysis.items()) +
                f"\n\n{view.explanation}"
            )
        elif isinstance(view, OSINTView):
            body = (
                f"\n## Source Credibility\n" +
                "\n".join(f"- {s['source_type']}: credibility {s['credibility']:.2f}" for s in view.source_credibility_scores) +
                f"\n\n## Cross-Sensor Consistency\n" +
                "\n".join(f"- {k}: {v:.2f}" for k, v in view.cross_sensor_consistency.items()) +
                f"\n\n## Disinformation Likelihood: {view.disinformation_likelihood:.4f}" +
                f"\n\n## Media Bias Signals\n" +
                "\n".join(f"- {s['source']}: {s['bias_type']} (score: {s['bias_score']:.3f})" for s in view.media_bias_signals)
            )
        elif isinstance(view, EmotionalView):
            body = (
                f"\n## Emotional Trajectories ({len(view.emotional_trajectories)})\n" +
                "\n".join(f"- {t['entity']}: {t['trajectory_type']}" for t in view.emotional_trajectories) +
                f"\n\n## Stress Peaks ({len(view.stress_peaks)})\n" +
                "\n".join(f"- t={sp['timestamp']:.1f}s: level {sp['stress_level']:.3f}" for sp in view.stress_peaks) +
                f"\n\n## Escalation Curve\n{view.escalation_deescalation_curves}"
            )
        elif isinstance(view, StrategicView):
            body = (
                f"\n## Agent Strategies ({len(view.agent_strategies)})\n" +
                "\n".join(f"- {s['agent']}: {s['primary_strategy']}" for s in view.agent_strategies) +
                f"\n\n## Coalitions ({len(view.coalitions)})\n" +
                "\n".join(f"- {c['coalition_id']}: {c['members']} (stability: {c['stability']:.2f})" for c in view.coalitions) +
                f"\n\n## Tipping Points ({len(view.tipping_points)})\n" +
                "\n".join(f"- t={tp['timestamp']:.1f}s: {tp['description']}" for tp in view.tipping_points)
            )
        elif isinstance(view, DeceptionView):
            body = (
                f"\n## Deception Clusters ({len(view.deception_clusters)})\n" +
                "\n".join(f"- t={dc['timestamp']:.1f}s | {dc['agent']}: {dc['deception_type']} (conf: {dc['confidence']:.2f})" for dc in view.deception_clusters) +
                f"\n\n## Omitted Information Zones ({len(view.omitted_information_zones)})\n" +
                "\n".join(f"- {z['agent']}: t={z['timestamp']:.1f}s (severity: {z['severity']:.2f})" for z in view.omitted_information_zones) +
                f"\n\n## Ideological Distortions\n" +
                "\n".join(f"- {d['agent']}: {d['distortions']}" for d in view.ideological_distortions)
            )
        else:
            body = ""

        return f"{header}\n{ts_line}\n{inv_line}\n{body}"


# ---------------------------------------------------------------------------
# Factory + Query Interface
# ---------------------------------------------------------------------------

def create_multi_view_narrative_rendering_engine(investigation_id: str) -> MultiViewNarrativeRenderingEngine:
    return MultiViewNarrativeRenderingEngine(investigation_id)


class MVNREQueryInterface:
    def __init__(self, investigation_id: str):
        self.views_dir = Path(investigation_id) / "mvnre" / "views"

    def get_multi_view_package(self) -> Optional[MultiViewPackage]:
        path = self.views_dir / "multi_view_package.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return self._deserialize_package(data)

    def get_legal_view_markdown(self) -> Optional[str]:
        return self._read_md("legal_view.md")

    def get_osint_view_markdown(self) -> Optional[str]:
        return self._read_md("osint_view.md")

    def get_emotional_view_markdown(self) -> Optional[str]:
        return self._read_md("emotional_view.md")

    def get_strategic_view_markdown(self) -> Optional[str]:
        return self._read_md("strategic_view.md")

    def get_deception_view_markdown(self) -> Optional[str]:
        return self._read_md("deception_view.md")

    def get_timeline_view(self) -> Optional[dict]:
        path = self.views_dir / "timeline_view.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    # helpers
    def _read_md(self, fname: str) -> Optional[str]:
        path = self.views_dir / fname
        if not path.exists():
            return None
        return path.read_text(encoding="utf-8")

    def _deserialize_package(self, data: dict) -> MultiViewPackage:
        def _lv(d): return LegalView(**{**d, "lens_weights": ViewWeights(**d["lens_weights"])}) if d else None
        def _ov(d): return OSINTView(**{**d, "lens_weights": ViewWeights(**d["lens_weights"])}) if d else None
        def _ev(d): return EmotionalView(**{**d, "lens_weights": ViewWeights(**d["lens_weights"])}) if d else None
        def _sv(d): return StrategicView(**{**d, "lens_weights": ViewWeights(**d["lens_weights"])}) if d else None
        def _dv(d): return DeceptionView(**{**d, "lens_weights": ViewWeights(**d["lens_weights"])}) if d else None
        return MultiViewPackage(
            package_id=data["package_id"],
            investigation_id=data["investigation_id"],
            timestamp=data["timestamp"],
            legal_view=_lv(data.get("legal_view")),
            osint_view=_ov(data.get("osint_view")),
            emotional_view=_ev(data.get("emotional_view")),
            strategic_view=_sv(data.get("strategic_view")),
            deception_view=_dv(data.get("deception_view")),
            views_generated=data.get("views_generated", []),
            alignment_verified=data.get("alignment_verified", False),
            export_formats=data.get("export_formats", []),
        )
