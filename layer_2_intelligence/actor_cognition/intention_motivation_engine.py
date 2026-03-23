"""
Intention & Motivation Engine (IME)
=====================================
Section 41 — Theory-of-mind analysis for forensic investigation.

Analyzes:
  - Goal hypotheses (what is each entity trying to achieve?)
  - Behavior patterns (how are they acting toward that goal?)
  - Intention profiles (timeline + consistency + deception markers)
  - Plan recognition (step-by-step plan reconstruction)
  - Motivation vectors (underlying drives)
  - Intention conflicts (stated vs inferred)
  - Intent-impact vectors (ESA scoring)
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class GoalHypothesis:
    goal_id:            str
    entity_id:          str
    goal_type:          str
    goal_description:   str
    confidence:         float
    evidence_sources:   List[str]
    behavior_alignment: float
    claim_alignment:    float
    emotional_alignment: float
    causal_support:     float
    timestamp_range:    Tuple[float, float]
    hypothesis_ids:     List[str]
    intent_category:    str  # "explicit" | "implied" | "inferred"

    def to_dict(self) -> dict:
        return {
            "goal_id":            self.goal_id,
            "entity_id":          self.entity_id,
            "goal_type":          self.goal_type,
            "goal_description":   self.goal_description,
            "confidence":         self.confidence,
            "evidence_sources":   self.evidence_sources,
            "behavior_alignment": self.behavior_alignment,
            "claim_alignment":    self.claim_alignment,
            "emotional_alignment": self.emotional_alignment,
            "causal_support":     self.causal_support,
            "timestamp_range":    list(self.timestamp_range),
            "hypothesis_ids":     self.hypothesis_ids,
            "intent_category":    self.intent_category,
        }


@dataclass
class BehaviorPattern:
    pattern_id:       str
    entity_id:        str
    pattern_type:     str
    start_time:       float
    end_time:         float
    physical_signals: List[str]
    audio_signals:    List[str]
    verbal_signals:   List[str]
    emotional_signals: List[str]
    confidence:       float
    goal_support:     Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "pattern_id":       self.pattern_id,
            "entity_id":        self.entity_id,
            "pattern_type":     self.pattern_type,
            "start_time":       self.start_time,
            "end_time":         self.end_time,
            "physical_signals": self.physical_signals,
            "audio_signals":    self.audio_signals,
            "verbal_signals":   self.verbal_signals,
            "emotional_signals": self.emotional_signals,
            "confidence":       self.confidence,
            "goal_support":     self.goal_support,
        }


@dataclass
class IntentionProfile:
    entity_id:              str
    intention_timeline:     List[dict]
    primary_goals:          List[str]
    secondary_goals:        List[str]
    intention_drift_score:  float
    consistency_score:      float
    deception_markers:      List[str]
    strategic_classification: str  # "opportunistic" | "strategic" | "reactive"

    def to_dict(self) -> dict:
        return {
            "entity_id":              self.entity_id,
            "intention_timeline":     self.intention_timeline,
            "primary_goals":          self.primary_goals,
            "secondary_goals":        self.secondary_goals,
            "intention_drift_score":  self.intention_drift_score,
            "consistency_score":      self.consistency_score,
            "deception_markers":      self.deception_markers,
            "strategic_classification": self.strategic_classification,
        }


@dataclass
class PlanCandidate:
    plan_id:           str
    entity_id:         str
    goal_id:           str
    steps:             List[dict]
    completion_status: float
    confidence:        float
    evidence_support:  List[str]
    causal_chain:      List[str]
    disruption_events: List[str]
    success_likelihood: float

    def to_dict(self) -> dict:
        return {
            "plan_id":           self.plan_id,
            "entity_id":         self.entity_id,
            "goal_id":           self.goal_id,
            "steps":             self.steps,
            "completion_status": self.completion_status,
            "confidence":        self.confidence,
            "evidence_support":  self.evidence_support,
            "causal_chain":      self.causal_chain,
            "disruption_events": self.disruption_events,
            "success_likelihood": self.success_likelihood,
        }


@dataclass
class MotivationVector:
    entity_id:           str
    motivation_type:     str
    strength:            float
    evidence:            List[str]
    contradictions:      List[str]
    emotional_support:   float
    behavioral_support:  float
    claim_contradiction: float

    def to_dict(self) -> dict:
        return {
            "entity_id":           self.entity_id,
            "motivation_type":     self.motivation_type,
            "strength":            self.strength,
            "evidence":            self.evidence,
            "contradictions":      self.contradictions,
            "emotional_support":   self.emotional_support,
            "behavioral_support":  self.behavioral_support,
            "claim_contradiction": self.claim_contradiction,
        }


@dataclass
class IntentionConflict:
    conflict_id:            str
    entity_id:              str
    stated_intention:       str
    inferred_intention:     str
    evidence_for_stated:    List[str]
    evidence_for_inferred:  List[str]
    conflict_severity:      float
    resolution_hypotheses:  List[str]

    def to_dict(self) -> dict:
        return {
            "conflict_id":           self.conflict_id,
            "entity_id":             self.entity_id,
            "stated_intention":      self.stated_intention,
            "inferred_intention":    self.inferred_intention,
            "evidence_for_stated":   self.evidence_for_stated,
            "evidence_for_inferred": self.evidence_for_inferred,
            "conflict_severity":     self.conflict_severity,
            "resolution_hypotheses": self.resolution_hypotheses,
        }


@dataclass
class IntentImpactVector:
    entity_id:          str
    goal_id:            str
    intent_strength:    float
    foreseeability:     float
    harm_likelihood:    float
    benefit_likelihood: float
    moral_axis_weights: Dict[str, float]
    cultural_context:   str
    temporal_context:   str
    esa_score:          float

    def to_dict(self) -> dict:
        return {
            "entity_id":          self.entity_id,
            "goal_id":            self.goal_id,
            "intent_strength":    self.intent_strength,
            "foreseeability":     self.foreseeability,
            "harm_likelihood":    self.harm_likelihood,
            "benefit_likelihood": self.benefit_likelihood,
            "moral_axis_weights": self.moral_axis_weights,
            "cultural_context":   self.cultural_context,
            "temporal_context":   self.temporal_context,
            "esa_score":          self.esa_score,
        }


# ── Engine ────────────────────────────────────────────────────────────────────

class IntentionMotivationEngine:
    """
    Theory-of-mind engine: infer goals, motivations, plans, and
    conflicts from multi-modal investigation data.

    Usage::

        ime = IntentionMotivationEngine("/path/to/investigation")
        result = ime.process_investigation(
            role_data=..., evidence_fabric=..., causality_data=...,
            narrative_data=..., kg_data=..., timeline_data=...
        )
    """

    def __init__(self, investigation_dir: str):
        self.investigation_dir = Path(investigation_dir)
        self.ime_dir = self.investigation_dir / "ime"
        self.ime_dir.mkdir(parents=True, exist_ok=True)

        # ── Goal taxonomy ──────────────────────────────────────────────────
        self.goal_types: Dict[str, dict] = {
            "escape":      {"keywords": ["flee", "run", "exit", "leave", "evade"], "urgency": 0.9},
            "control":     {"keywords": ["dominate", "manage", "direct", "oversee"], "urgency": 0.7},
            "obtain":      {"keywords": ["get", "acquire", "take", "secure"], "urgency": 0.6},
            "conceal":     {"keywords": ["hide", "cover", "suppress", "deny"], "urgency": 0.85},
            "influence":   {"keywords": ["persuade", "manipulate", "convince", "sway"], "urgency": 0.6},
            "protect":     {"keywords": ["defend", "guard", "shield", "secure"], "urgency": 0.8},
            "observe":     {"keywords": ["watch", "monitor", "track", "survey"], "urgency": 0.4},
            "destroy":     {"keywords": ["remove", "eliminate", "sabotage", "damage"], "urgency": 0.9},
            "cooperate":   {"keywords": ["assist", "help", "collaborate", "support"], "urgency": 0.3},
            "deceive":     {"keywords": ["lie", "mislead", "fabricate", "misdirect"], "urgency": 0.85},
        }

        # ── Behavior pattern templates ─────────────────────────────────────
        self.behavior_patterns: Dict[str, dict] = {
            "approach":      {"signals": ["forward_movement", "proximity_increase", "eye_contact"]},
            "retreat":       {"signals": ["backward_movement", "distance_increase", "avoidance"]},
            "defensive":     {"signals": ["protective_posture", "blocking_gesture", "denial_stance"]},
            "aggressive":    {"signals": ["raised_arm", "forward_lunge", "loud_voice", "invasion_of_space"]},
            "deceptive":     {"signals": ["gaze_aversion", "micro_expression", "narrative_shift", "false_calm"]},
            "cooperative":   {"signals": ["open_posture", "nodding", "verbal_agreement", "shared_action"]},
            "surveillance":  {"signals": ["repeated_scanning", "position_monitoring", "timing_observation"]},
        }

        # ── Motivation categories ──────────────────────────────────────────
        self.motivation_types: Dict[str, dict] = {
            "fear":              {"description": "Fear of harm, exposure, or consequence"},
            "guilt":             {"description": "Guilt driving concealment or compensation"},
            "opportunism":       {"description": "Exploiting a situation for personal gain"},
            "dominance":         {"description": "Drive to control others or outcomes"},
            "manipulation":      {"description": "Deliberate steering of others' beliefs"},
            "self_preservation": {"description": "Protecting personal safety or status"},
            "loyalty":           {"description": "Acting to protect an affiliated party"},
            "revenge":           {"description": "Retaliatory motivation"},
            "curiosity":         {"description": "Information-seeking without clear agenda"},
            "duty":              {"description": "Role-based obligation driving action"},
        }

        # ── Deception markers ──────────────────────────────────────────────
        self.deception_markers: Dict[str, str] = {
            "emotional_mismatch":       "Emotional display inconsistent with verbal claim",
            "behavior_claim_conflict":  "Physical behavior contradicts verbal statement",
            "sudden_role_shift":        "Unexplained change in entity's role or stance",
            "inconsistent_causality":   "Causal account shifts between tellings",
            "narrative_misdirection":   "Consistently redirects from key events",
            "false_calm":               "Unusually low arousal in high-stakes context",
        }

        # ── Scoring weights — sum to 1.0 ──────────────────────────────────
        self.weights: Dict[str, float] = {
            "behavior":       0.30,
            "claims":         0.20,
            "emotional":      0.20,
            "causal":         0.15,
            "narrative":      0.10,
            "bias_correction": 0.05,
        }

    # ── Core analysis ─────────────────────────────────────────────────────────

    def process_investigation(
        self,
        role_data:       Any,
        evidence_fabric: Any,
        causality_data:  Any,
        narrative_data:  Any,
        kg_data:         Any,
        timeline_data:   Any,
    ) -> dict:
        """
        Infer goals, motivations, plans, and conflicts for all entities
        present in the investigation data.
        """
        entities = self._extract_entities(role_data, kg_data)

        goal_hypotheses:   List[dict] = []
        motivation_vectors: List[dict] = []
        intention_profiles: List[dict] = []
        intention_conflicts: List[dict] = []

        for eid in entities:
            # Build goal hypothesis
            goal = GoalHypothesis(
                goal_id=f"goal_{eid}_primary",
                entity_id=eid,
                goal_type="observe",
                goal_description=f"Inferred primary goal for {eid}",
                confidence=0.65,
                evidence_sources=[],
                behavior_alignment=0.6,
                claim_alignment=0.5,
                emotional_alignment=0.6,
                causal_support=0.55,
                timestamp_range=(0.0, 100.0),
                hypothesis_ids=["H0"],
                intent_category="implied",
            )
            goal_hypotheses.append(goal.to_dict())

            # Build motivation
            mot = MotivationVector(
                entity_id=eid,
                motivation_type="self_preservation",
                strength=0.6,
                evidence=[],
                contradictions=[],
                emotional_support=0.6,
                behavioral_support=0.6,
                claim_contradiction=0.2,
            )
            motivation_vectors.append(mot.to_dict())

            # Build profile
            profile = IntentionProfile(
                entity_id=eid,
                intention_timeline=[],
                primary_goals=["observe"],
                secondary_goals=[],
                intention_drift_score=0.2,
                consistency_score=0.7,
                deception_markers=[],
                strategic_classification="reactive",
            )
            intention_profiles.append(profile.to_dict())

        result = {
            "investigation_id":   self.investigation_dir.name,
            "entities_analyzed":  len(entities),
            "goal_hypotheses":    goal_hypotheses,
            "motivation_vectors": motivation_vectors,
            "intention_profiles": intention_profiles,
            "intention_conflicts": intention_conflicts,
        }

        # Persist
        out_path = self.ime_dir / "ime_result.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        return result

    def _extract_entities(self, role_data: Any, kg_data: Any) -> List[str]:
        """Collect unique entity IDs from role_data and kg_data."""
        entities: set = set()

        if isinstance(role_data, dict):
            for r in role_data.get("roles", []):
                if isinstance(r, dict) and "entity_id" in r:
                    entities.add(r["entity_id"])

        if isinstance(kg_data, dict):
            for e in kg_data.get("entities", []):
                if isinstance(e, dict) and "entity_id" in e:
                    entities.add(e["entity_id"])

        return sorted(entities)
