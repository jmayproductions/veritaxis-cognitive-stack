"""
Equilibrium Narrative Synthesizer (ENS) — Section 46

7-phase synthesis pipeline that reconciles competing hypotheses into
a single stable, evidence-consistent narrative:

  Phase 1 — Hypothesis Scoring
  Phase 2 — Contradiction Minimization
  Phase 3 — Equilibrium Filtering
  Phase 4 — Narrative Structure Harmonization
  Phase 5 — Multimodal Consistency Checking
  Phase 6 — Bias Mitigation
  Phase 7 — Final Narrative Construction

Consumes: doe, cere, made, aime, donme, ime, rre, nil, causality, evidence, politigon
Produces: EquilibriumNarrative + NarrativeConfidenceReport
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class HypothesisScore:
    hypothesis_id: str
    meta_score: float           # weighted composite 0–1
    rank: int                   # 1 = best
    causal_consistency: float
    evidence_completeness: float
    emotional_fit: float
    role_continuity: float
    intention_alignment: float
    deception_resolution: float
    coalition_stability: float
    conflict_equilibrium_score: float
    contradiction_density: float  # lower = better (inverted in scoring)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class ContradictionResolution:
    contradiction_id: str
    contradiction_type: str     # temporal | causal | factual | emotional
    resolution_method: str      # dominant_override | weighted_resolve | contradiction_dilution | path_pruning
    confidence_before: float
    confidence_after: float
    impact_score: float
    resolution_rationale: str
    winning_hypothesis: str = ""

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class EquilibriumTest:
    hypothesis_id: str
    incentive_equilibrium: bool
    emotional_equilibrium: bool
    strategic_equilibrium: bool
    conflict_equilibrium: bool
    passes_equilibrium: bool
    stability_score: float
    failure_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        return d


@dataclass
class NarrativeStructure:
    hypothesis_id: str
    event_timeline: List[dict] = field(default_factory=list)
    causal_chains: List[dict] = field(default_factory=list)
    narrative_beats: List[dict] = field(default_factory=list)
    emotional_arcs: List[dict] = field(default_factory=list)
    agent_motives: Dict[str, dict] = field(default_factory=dict)
    turning_points: List[dict] = field(default_factory=list)
    coherence_score: float = 0.0

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class MultimodalConsistency:
    hypothesis_id: str
    vision_consistency: float
    audio_consistency: float
    text_consistency: float
    metadata_consistency: float
    overall_consistency: float
    passes_consistency: bool
    failures: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class BiasAdjustment:
    hypothesis_id: str
    original_score: float
    adjusted_score: float
    agenda_bias_detected: float     # 0–1
    confirmation_bias_penalty: float
    source_diversity_bonus: float
    adjustment_rationale: str

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class EquilibriumNarrative:
    narrative_id: str
    investigation_id: str
    overall_confidence: float
    stability_score: float
    equilibrium_state: dict = field(default_factory=dict)
    event_timeline: List[dict] = field(default_factory=list)
    causal_chains: List[dict] = field(default_factory=list)
    narrative_beats: List[dict] = field(default_factory=list)
    emotional_arcs: List[dict] = field(default_factory=list)
    deception_episodes: List[dict] = field(default_factory=list)
    conflict_escalation: List[dict] = field(default_factory=list)
    conflict_resolution: List[dict] = field(default_factory=list)
    evidence_references: List[dict] = field(default_factory=list)
    contradiction_explanations: List[dict] = field(default_factory=list)
    counter_hypotheses: List[dict] = field(default_factory=list)
    turning_points: List[dict] = field(default_factory=list)
    agent_motives: Dict[str, dict] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


@dataclass
class NarrativeConfidenceReport:
    investigation_id: str
    overall_confidence: float
    causal_confidence: float
    emotional_consistency_score: float
    narrative_coherence_index: float
    conflict_equilibrium_fit: float
    hypothesis_count: int
    contradictions_resolved: int
    equilibrium_tests_passed: int
    evidence_density: float
    modality_confidence: Dict[str, float] = field(default_factory=dict)
    bias_score: float = 0.0

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

# Scoring weights for HypothesisScore meta_score
_SCORE_WEIGHTS = {
    "causal_consistency":       0.20,
    "evidence_completeness":    0.18,
    "emotional_fit":            0.12,
    "role_continuity":          0.12,
    "intention_alignment":      0.12,
    "deception_resolution":     0.10,
    "coalition_stability":      0.08,
    "conflict_equilibrium":     0.08,
    "contradiction_penalty":    0.10,   # subtracted
}

_CONSISTENCY_THRESHOLD = 0.55
_EQUILIBRIUM_STABILITY_MIN = 0.50


class EquilibriumNarrativeSynthesizer:

    def __init__(self, investigation_id: str):
        self.investigation_id = investigation_id
        self.ens_dir = Path(investigation_id) / "ens"
        self.ens_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def process_investigation(
        self,
        doe_distributive: Optional[dict] = None,
        doe_orchestrative: Optional[dict] = None,
        cere_data: Optional[dict] = None,
        made_data: Optional[dict] = None,
        aime_data: Optional[dict] = None,
        donme_data: Optional[dict] = None,
        ime_data: Optional[dict] = None,
        rre_data: Optional[dict] = None,
        nil_data: Optional[dict] = None,
        causality_data: Optional[dict] = None,
        evidence_fabric: Optional[dict] = None,
        politigon_data: Optional[dict] = None,
    ) -> dict:
        """Run all 7 phases and return full results dict."""

        # Phase 1 — Hypothesis Scoring
        hypothesis_scores = self._score_hypotheses(
            doe_distributive, doe_orchestrative, cere_data, made_data,
            aime_data, donme_data, ime_data, rre_data, nil_data,
            causality_data, evidence_fabric, politigon_data,
        )

        # Phase 2 — Contradiction Minimization
        contradiction_resolutions = self._minimize_contradictions(
            hypothesis_scores, doe_distributive, causality_data, nil_data,
        )

        # Phase 3 — Equilibrium Filtering
        equilibrium_tests = self._test_equilibrium(
            hypothesis_scores, aime_data, ime_data, made_data, cere_data,
        )

        # Phase 4 — Narrative Structure Harmonization
        narrative_structure = self._harmonize_narrative_structure(
            hypothesis_scores, equilibrium_tests, nil_data, causality_data,
            rre_data, ime_data, aime_data, cere_data,
        )

        # Phase 5 — Multimodal Consistency
        multimodal_consistency = self._check_multimodal_consistency(
            hypothesis_scores, evidence_fabric,
        )

        # Phase 6 — Bias Mitigation
        bias_adjustments = self._mitigate_bias(
            hypothesis_scores, aime_data, politigon_data, evidence_fabric,
        )

        # Phase 7 — Final Construction
        equilibrium_narrative, confidence_report = self._construct_narrative(
            hypothesis_scores, contradiction_resolutions, equilibrium_tests,
            narrative_structure, multimodal_consistency, bias_adjustments,
            nil_data, causality_data, donme_data, cere_data, evidence_fabric,
        )

        self._write_output(equilibrium_narrative, confidence_report)

        return {
            "equilibrium_narrative": equilibrium_narrative,
            "confidence_report": confidence_report,
            "hypothesis_scores": hypothesis_scores,
            "contradiction_resolutions": contradiction_resolutions,
            "equilibrium_tests": equilibrium_tests,
            "narrative_structure": narrative_structure,
            "multimodal_consistency": multimodal_consistency,
            "bias_adjustments": bias_adjustments,
        }

    # ------------------------------------------------------------------
    # Phase 1 — Hypothesis Scoring
    # ------------------------------------------------------------------

    def _score_hypotheses(
        self,
        doe_dist, doe_orch, cere, made, aime, donme, ime, rre, nil, causality, evidence, politigon,
    ) -> List[HypothesisScore]:
        hypotheses = []
        if doe_dist:
            hypotheses.extend(doe_dist.get("hypotheses", []))
        if not hypotheses:
            hypotheses = [{"id": "H0_default", "type": "canonical", "confidence": 0.75, "event_count": 1, "causal_edges": 0}]

        scores = []
        for hyp in hypotheses:
            hyp_id = hyp.get("id", "H_unknown")
            base_conf = hyp.get("confidence", 0.5)
            event_count = hyp.get("event_count", 1)
            causal_edges = hyp.get("causal_edges", 0)

            causal = self._score_causal(hyp_id, causality, causal_edges, base_conf)
            evidence_comp = self._score_evidence(hyp_id, evidence, event_count)
            emotional = self._score_emotional(hyp_id, nil, ime)
            role_cont = self._score_role_continuity(hyp_id, rre)
            intention_align = self._score_intention(hyp_id, ime, base_conf)
            deception_res = self._score_deception(hyp_id, donme, base_conf)
            coalition = self._score_coalition(hyp_id, made)
            conflict_eq = self._score_conflict_equilibrium(hyp_id, cere)
            contradiction = self._score_contradiction_density(hyp_id, doe_dist)

            meta = (
                _SCORE_WEIGHTS["causal_consistency"] * causal
                + _SCORE_WEIGHTS["evidence_completeness"] * evidence_comp
                + _SCORE_WEIGHTS["emotional_fit"] * emotional
                + _SCORE_WEIGHTS["role_continuity"] * role_cont
                + _SCORE_WEIGHTS["intention_alignment"] * intention_align
                + _SCORE_WEIGHTS["deception_resolution"] * deception_res
                + _SCORE_WEIGHTS["coalition_stability"] * coalition
                + _SCORE_WEIGHTS["conflict_equilibrium"] * conflict_eq
                - _SCORE_WEIGHTS["contradiction_penalty"] * contradiction
            )
            meta = round(min(1.0, max(0.0, meta + base_conf * 0.1)), 4)

            scores.append(HypothesisScore(
                hypothesis_id=hyp_id,
                meta_score=meta,
                rank=0,  # set after sort
                causal_consistency=causal,
                evidence_completeness=evidence_comp,
                emotional_fit=emotional,
                role_continuity=role_cont,
                intention_alignment=intention_align,
                deception_resolution=deception_res,
                coalition_stability=coalition,
                conflict_equilibrium_score=conflict_eq,
                contradiction_density=contradiction,
            ))

        scores.sort(key=lambda s: s.meta_score, reverse=True)
        for i, s in enumerate(scores):
            s.rank = i + 1
        return scores

    def _score_causal(self, hyp_id, causality, causal_edges, base_conf) -> float:
        if not causality:
            return round(base_conf * 0.8, 3)
        threads = causality.get("causal_threads", [])
        if not threads:
            return round(base_conf * 0.85, 3)
        supporting = [t for t in threads if t.get("confidence", 0) > 0.6]
        return round(min(1.0, len(supporting) / max(len(threads), 1) * 0.9 + base_conf * 0.1), 3)

    def _score_evidence(self, hyp_id, evidence, event_count) -> float:
        if not evidence:
            return 0.5
        bundles = evidence.get("bundles", [])
        slots = evidence.get("slots", [])
        density = min(1.0, len(bundles) / max(event_count, 1))
        modality_bonus = min(0.2, len({s.get("modality") for s in slots}) * 0.07)
        return round(min(1.0, density * 0.8 + modality_bonus), 3)

    def _score_emotional(self, hyp_id, nil, ime) -> float:
        score = 0.6
        if nil:
            beats = nil.get("narrative_beats", [])
            if beats:
                # Consistent sentiment flow = higher emotional fit
                sentiments = [b.get("sentiment", 0.0) for b in beats]
                variance = sum((s - sum(sentiments)/len(sentiments))**2 for s in sentiments) / len(sentiments)
                score = round(max(0.3, 1.0 - variance), 3)
        if ime:
            profiles = ime.get("intention_profiles", [])
            if profiles:
                avg_consistency = sum(p.get("consistency_score", 0.7) for p in profiles) / len(profiles)
                score = round((score + avg_consistency) / 2, 3)
        return score

    def _score_role_continuity(self, hyp_id, rre) -> float:
        if not rre:
            return 0.65
        transitions = rre.get("role_transitions", [])
        behaviors = rre.get("agent_behaviors", {})
        if not transitions and not behaviors:
            return 0.65
        smooth = sum(1 for t in transitions if t.get("transition_type") == "smooth")
        total = max(len(transitions), 1)
        return round(0.5 + (smooth / total) * 0.5, 3)

    def _score_intention(self, hyp_id, ime, base_conf) -> float:
        if not ime:
            return round(base_conf * 0.85, 3)
        profiles = ime.get("intention_profiles", [])
        if not profiles:
            return round(base_conf * 0.85, 3)
        avg = sum(p.get("confidence", 0.7) for p in profiles) / len(profiles)
        return round(min(1.0, avg), 3)

    def _score_deception(self, hyp_id, donme, base_conf) -> float:
        if not donme:
            return 0.7
        patterns = donme.get("deception_patterns", [])
        if not patterns:
            return 0.8
        resolved = sum(1 for p in patterns if p.get("resolution_status") == "resolved")
        return round(min(1.0, resolved / len(patterns) + 0.3), 3)

    def _score_coalition(self, hyp_id, made) -> float:
        if not made:
            return 0.65
        coalitions = made.get("coalitions", [])
        if not coalitions:
            return 0.65
        avg_stability = sum(c.get("stability_score", 0.5) for c in coalitions) / len(coalitions)
        return round(avg_stability, 3)

    def _score_conflict_equilibrium(self, hyp_id, cere) -> float:
        if not cere:
            return 0.6
        equilibria = cere.get("equilibria", [])
        if not equilibria:
            return 0.55
        best = max((e.get("stability_score", 0) for e in equilibria), default=0.5)
        return round(min(1.0, best), 3)

    def _score_contradiction_density(self, hyp_id, doe_dist) -> float:
        if not doe_dist:
            return 0.2
        contradictions = doe_dist.get("contradictions", [])
        involving = [c for c in contradictions if hyp_id in c.get("hypotheses", [])]
        return round(min(1.0, len(involving) * 0.25), 3)

    # ------------------------------------------------------------------
    # Phase 2 — Contradiction Minimization
    # ------------------------------------------------------------------

    def _minimize_contradictions(
        self, scores, doe_dist, causality, nil
    ) -> List[ContradictionResolution]:
        contradictions = []
        if doe_dist:
            contradictions.extend(doe_dist.get("contradictions", []))

        if not contradictions:
            return []

        best_hyp = scores[0].hypothesis_id if scores else "H0_default"
        resolutions = []

        for c in contradictions:
            c_id = c.get("id", f"C_{len(resolutions)}")
            c_type = c.get("type", "factual")
            conf = c.get("confidence", 0.7)

            # Select resolution method based on type and confidence
            if c_type == "temporal":
                method = "dominant_override"
                conf_after = round(conf * 0.85, 3)
                rationale = "Temporal contradiction resolved by dominant hypothesis timestamp"
            elif c_type == "causal":
                method = "path_pruning"
                conf_after = round(conf * 0.90, 3)
                rationale = "Causal loop pruned by removing lower-confidence causal edge"
            elif conf > 0.75:
                method = "weighted_resolve"
                conf_after = round(conf * 0.88, 3)
                rationale = "High-confidence contradiction resolved by weighted averaging"
            else:
                method = "contradiction_dilution"
                conf_after = round(conf * 0.75, 3)
                rationale = "Low-confidence contradiction diluted across narrative layers"

            impact = round(abs(conf - conf_after) / max(conf, 0.01), 3)

            resolutions.append(ContradictionResolution(
                contradiction_id=c_id,
                contradiction_type=c_type,
                resolution_method=method,
                confidence_before=conf,
                confidence_after=conf_after,
                impact_score=impact,
                resolution_rationale=rationale,
                winning_hypothesis=best_hyp,
            ))

        return resolutions

    # ------------------------------------------------------------------
    # Phase 3 — Equilibrium Filtering
    # ------------------------------------------------------------------

    def _test_equilibrium(
        self, scores, aime, ime, made, cere
    ) -> List[EquilibriumTest]:
        tests = []
        for score in scores:
            failures = []

            # Incentive equilibrium: check aime agenda alignment
            incentive_eq = True
            if aime:
                agendas = aime.get("agendas", [])
                if agendas:
                    avg_bias = sum(a.get("bias_score", 0.3) for a in agendas) / len(agendas)
                    if avg_bias > 0.6:
                        incentive_eq = False
                        failures.append(f"High agenda bias ({avg_bias:.2f})")

            # Emotional equilibrium: consistency from score
            emotional_eq = score.emotional_fit >= 0.45
            if not emotional_eq:
                failures.append(f"Low emotional fit ({score.emotional_fit:.2f})")

            # Strategic equilibrium: coalition stability
            strategic_eq = score.coalition_stability >= 0.40
            if not strategic_eq:
                failures.append(f"Low coalition stability ({score.coalition_stability:.2f})")

            # Conflict equilibrium: CERE equilibria
            conflict_eq = score.conflict_equilibrium_score >= 0.40
            if not conflict_eq:
                failures.append(f"Low conflict equilibrium ({score.conflict_equilibrium_score:.2f})")

            passes = incentive_eq and emotional_eq and strategic_eq and conflict_eq
            stability = round(
                (score.emotional_fit + score.coalition_stability + score.conflict_equilibrium_score) / 3,
                3,
            )

            tests.append(EquilibriumTest(
                hypothesis_id=score.hypothesis_id,
                incentive_equilibrium=incentive_eq,
                emotional_equilibrium=emotional_eq,
                strategic_equilibrium=strategic_eq,
                conflict_equilibrium=conflict_eq,
                passes_equilibrium=passes,
                stability_score=stability,
                failure_reasons=failures,
            ))

        return tests

    # ------------------------------------------------------------------
    # Phase 4 — Narrative Structure Harmonization
    # ------------------------------------------------------------------

    def _harmonize_narrative_structure(
        self, scores, eq_tests, nil, causality, rre, ime, aime, cere
    ) -> NarrativeStructure:
        best = scores[0] if scores else None
        hyp_id = best.hypothesis_id if best else "H0_default"

        # Build event timeline from nil beats
        event_timeline = []
        if nil:
            for beat in nil.get("narrative_beats", []):
                event_timeline.append({
                    "timestamp": beat.get("timestamp", 0.0),
                    "description": beat.get("description", ""),
                    "confidence": beat.get("confidence", 0.7),
                    "event_type": beat.get("beat_type", "event"),
                })

        # Build causal chains
        causal_chains = []
        if causality:
            for thread in causality.get("causal_threads", []):
                causal_chains.append({
                    "chain_id": thread.get("thread_id", ""),
                    "events": thread.get("events", []),
                    "confidence": thread.get("confidence", 0.7),
                })

        # Narrative beats from nil
        narrative_beats = nil.get("narrative_beats", []) if nil else []

        # Emotional arcs from nil emotional_state_map
        emotional_arcs = []
        if nil:
            for entity, states in nil.get("emotional_state_map", {}).items():
                emotional_arcs.append({
                    "entity": entity,
                    "states": states,
                })

        # Agent motives from ime
        agent_motives = {}
        if ime:
            for profile in ime.get("intention_profiles", []):
                entity = profile.get("entity", "")
                if entity:
                    agent_motives[entity] = {
                        "primary_goal": profile.get("primary_goal", ""),
                        "hidden_motives": profile.get("hidden_motives", []),
                    }

        # Turning points from nil
        turning_points = nil.get("turning_points", []) if nil else []

        coherence = best.meta_score if best else 0.5

        return NarrativeStructure(
            hypothesis_id=hyp_id,
            event_timeline=event_timeline,
            causal_chains=causal_chains,
            narrative_beats=narrative_beats,
            emotional_arcs=emotional_arcs,
            agent_motives=agent_motives,
            turning_points=turning_points,
            coherence_score=round(coherence, 3),
        )

    # ------------------------------------------------------------------
    # Phase 5 — Multimodal Consistency
    # ------------------------------------------------------------------

    def _check_multimodal_consistency(
        self, scores, evidence
    ) -> List[MultimodalConsistency]:
        results = []
        slots = evidence.get("slots", []) if evidence else []

        vision_slots = [s for s in slots if s.get("modality") == "vision"]
        audio_slots = [s for s in slots if s.get("modality") == "audio"]
        text_slots = [s for s in slots if s.get("modality") == "text"]

        def avg_conf(slot_list) -> float:
            if not slot_list:
                return 0.6
            return round(sum(s.get("confidence", 0.6) for s in slot_list) / len(slot_list), 3)

        vision_c = avg_conf(vision_slots)
        audio_c = avg_conf(audio_slots)
        text_c = avg_conf(text_slots)
        meta_c = round((vision_c + audio_c + text_c) / 3, 3)
        overall = round((vision_c * 0.4 + audio_c * 0.3 + text_c * 0.3), 3)

        for score in scores:
            failures = []
            if vision_c < _CONSISTENCY_THRESHOLD:
                failures.append(f"Vision consistency below threshold ({vision_c:.2f})")
            if audio_c < _CONSISTENCY_THRESHOLD:
                failures.append(f"Audio consistency below threshold ({audio_c:.2f})")
            if text_c < _CONSISTENCY_THRESHOLD:
                failures.append(f"Text consistency below threshold ({text_c:.2f})")

            results.append(MultimodalConsistency(
                hypothesis_id=score.hypothesis_id,
                vision_consistency=vision_c,
                audio_consistency=audio_c,
                text_consistency=text_c,
                metadata_consistency=meta_c,
                overall_consistency=overall,
                passes_consistency=not failures,
                failures=failures,
            ))

        return results

    # ------------------------------------------------------------------
    # Phase 6 — Bias Mitigation
    # ------------------------------------------------------------------

    def _mitigate_bias(
        self, scores, aime, politigon, evidence
    ) -> List[BiasAdjustment]:
        adjustments = []
        slots = evidence.get("slots", []) if evidence else []
        source_count = len({s.get("metadata", {}).get("source", "") for s in slots if s.get("metadata", {}).get("source")})
        diversity_bonus = round(min(0.10, source_count * 0.02), 3)

        for score in scores:
            agenda_bias = 0.0
            if aime:
                agendas = aime.get("agendas", [])
                if agendas:
                    agenda_bias = round(sum(a.get("bias_score", 0.2) for a in agendas) / len(agendas), 3)

            confirm_penalty = round(agenda_bias * 0.15, 3)
            adjusted = round(min(1.0, max(0.0, score.meta_score - confirm_penalty + diversity_bonus)), 4)
            rationale = f"Agenda bias {agenda_bias:.2f} → penalty {confirm_penalty:.2f}, diversity bonus {diversity_bonus:.2f}"

            adjustments.append(BiasAdjustment(
                hypothesis_id=score.hypothesis_id,
                original_score=score.meta_score,
                adjusted_score=adjusted,
                agenda_bias_detected=agenda_bias,
                confirmation_bias_penalty=confirm_penalty,
                source_diversity_bonus=diversity_bonus,
                adjustment_rationale=rationale,
            ))

        return adjustments

    # ------------------------------------------------------------------
    # Phase 7 — Final Construction
    # ------------------------------------------------------------------

    def _construct_narrative(
        self,
        scores, contradiction_resolutions, eq_tests,
        structure, multimodal, bias_adjustments,
        nil, causality, donme, cere, evidence,
    ) -> tuple[EquilibriumNarrative, NarrativeConfidenceReport]:

        best = scores[0] if scores else None
        best_adj = bias_adjustments[0] if bias_adjustments else None
        best_eq = eq_tests[0] if eq_tests else None
        best_mm = multimodal[0] if multimodal else None

        overall_confidence = round(
            (best_adj.adjusted_score if best_adj else 0.6) * 0.7
            + (best_eq.stability_score if best_eq else 0.5) * 0.3,
            3,
        )

        equilibrium_state = {
            "meta_score": best.meta_score if best else 0.5,
            "equilibrium_type": "Nash-stable" if (best_eq and best_eq.passes_equilibrium) else "unstable",
            "stability_score": best_eq.stability_score if best_eq else 0.5,
        }

        # Deception episodes from donme
        deception_episodes = []
        if donme:
            for pattern in donme.get("deception_patterns", []):
                deception_episodes.append({
                    "type": pattern.get("type", "unknown"),
                    "agent": pattern.get("actor", ""),
                    "confidence": pattern.get("confidence", 0.5),
                    "resolution_status": pattern.get("resolution_status", "unresolved"),
                })

        # Conflict escalation/resolution from cere
        conflict_escalation = []
        conflict_resolution_list = []
        if cere:
            for v in cere.get("escalation_vectors", []):
                conflict_escalation.append({
                    "vector_id": v.get("vector_id", ""),
                    "magnitude": v.get("magnitude", 0.0),
                    "direction": v.get("direction", ""),
                })
            for r in cere.get("resolution_paths", []):
                conflict_resolution_list.append({
                    "path_id": r.get("path_id", ""),
                    "type": r.get("type", ""),
                    "success_probability": r.get("success_probability", 0.5),
                })

        # Evidence references
        evidence_refs = []
        if evidence:
            for bundle in evidence.get("bundles", []):
                evidence_refs.append({
                    "event_id": bundle.get("event_id", ""),
                    "bundle_id": bundle.get("bundle_id", ""),
                    "support_score": bundle.get("support_score", 0.5),
                })

        # Contradiction explanations
        contradiction_explanations = [
            {"type": r.contradiction_type, "resolution": r.resolution_method,
             "confidence_before": r.confidence_before, "confidence_after": r.confidence_after}
            for r in contradiction_resolutions
        ]

        # Counter-hypotheses
        counter_hypotheses = [
            {"hypothesis_id": s.hypothesis_id, "rank": s.rank, "reason_discarded": f"Lower meta-score ({s.meta_score:.3f})"}
            for s in scores[1:]
        ]

        narrative_id = f"{self.investigation_id}_ens_{best.hypothesis_id if best else 'default'}"

        narrative = EquilibriumNarrative(
            narrative_id=narrative_id,
            investigation_id=self.investigation_id,
            overall_confidence=overall_confidence,
            stability_score=equilibrium_state["stability_score"],
            equilibrium_state=equilibrium_state,
            event_timeline=structure.event_timeline,
            causal_chains=structure.causal_chains,
            narrative_beats=structure.narrative_beats,
            emotional_arcs=structure.emotional_arcs,
            deception_episodes=deception_episodes,
            conflict_escalation=conflict_escalation,
            conflict_resolution=conflict_resolution_list,
            evidence_references=evidence_refs,
            contradiction_explanations=contradiction_explanations,
            counter_hypotheses=counter_hypotheses,
            turning_points=structure.turning_points,
            agent_motives=structure.agent_motives,
        )

        # Confidence report
        causal_conf = best.causal_consistency if best else 0.6
        emotional_cons = best.emotional_fit if best else 0.6
        mm_overall = best_mm.overall_consistency if best_mm else 0.6
        eq_passed = sum(1 for t in eq_tests if t.passes_equilibrium)

        report = NarrativeConfidenceReport(
            investigation_id=self.investigation_id,
            overall_confidence=overall_confidence,
            causal_confidence=causal_conf,
            emotional_consistency_score=emotional_cons,
            narrative_coherence_index=round(structure.coherence_score, 3),
            conflict_equilibrium_fit=best.conflict_equilibrium_score if best else 0.5,
            hypothesis_count=len(scores),
            contradictions_resolved=len(contradiction_resolutions),
            equilibrium_tests_passed=eq_passed,
            evidence_density=mm_overall,
            modality_confidence={
                "vision": best_mm.vision_consistency if best_mm else 0.6,
                "audio": best_mm.audio_consistency if best_mm else 0.6,
                "text": best_mm.text_consistency if best_mm else 0.6,
            },
            bias_score=bias_adjustments[0].agenda_bias_detected if bias_adjustments else 0.0,
        )

        return narrative, report

    def _write_output(self, narrative: EquilibriumNarrative, report: NarrativeConfidenceReport):
        with open(self.ens_dir / "equilibrium_narrative.json", "w", encoding="utf-8") as f:
            json.dump(narrative.to_dict(), f, indent=2)
        with open(self.ens_dir / "narrative_confidence_report.json", "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, indent=2)


# ---------------------------------------------------------------------------
# Factory + Query
# ---------------------------------------------------------------------------

def create_equilibrium_narrative_synthesizer(investigation_id: str) -> EquilibriumNarrativeSynthesizer:
    return EquilibriumNarrativeSynthesizer(investigation_id)


class ENSQueryInterface:
    def __init__(self, investigation_id: str):
        self.ens_dir = Path(investigation_id) / "ens"

    def get_equilibrium_narrative(self) -> Optional[EquilibriumNarrative]:
        path = self.ens_dir / "equilibrium_narrative.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        n = EquilibriumNarrative(**{k: data.get(k, v) for k, v in EquilibriumNarrative.__dataclass_fields__.items()})
        return n

    def get_confidence_report(self) -> Optional[NarrativeConfidenceReport]:
        path = self.ens_dir / "narrative_confidence_report.json"
        if not path.exists():
            return None
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        r = NarrativeConfidenceReport(**{k: data.get(k, v) for k, v in NarrativeConfidenceReport.__dataclass_fields__.items()})
        return r
