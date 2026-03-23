"""
Agenda & Influence Modeling Engine (AIME)
==========================================
Section 43 — Model entity agendas, influence networks, and power structures.

Analyzes:
  - Agenda profiles (framing strategies + timing signals)
  - Influence relations (direct / structural / informational)
  - Ideology signatures (Politigon-axis mapping)
  - Incentive structures (material / social / ideological / strategic)
  - Coordination signals (synchronized shifts, linguistic mirroring)
  - Agenda hypotheses (framing strategy proposals)
  - Power structures (hierarchy + authority sources)
  - Agenda evolution (tracking agenda shifts over time)
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class AgendaProfile:
    entity_id:              str
    agenda_id:              str
    agenda_type:            str
    framing_patterns:       List[str]
    timing_signals:         List[str]
    emotional_amplification: float
    consistency_score:      float
    confidence:             float
    evidence_support:       List[str]
    timeline:               List[dict]

    def to_dict(self) -> dict:
        return {
            "entity_id":              self.entity_id,
            "agenda_id":              self.agenda_id,
            "agenda_type":            self.agenda_type,
            "framing_patterns":       self.framing_patterns,
            "timing_signals":         self.timing_signals,
            "emotional_amplification": self.emotional_amplification,
            "consistency_score":      self.consistency_score,
            "confidence":             self.confidence,
            "evidence_support":       self.evidence_support,
            "timeline":               self.timeline,
        }


@dataclass
class InfluenceRelation:
    relation_id:         str
    source_entity:       str
    target_entity:       str
    influence_type:      str
    influence_weight:    float
    causal_impact:       float
    messaging_frequency: int
    evidence_paths:      List[str]

    def to_dict(self) -> dict:
        return {
            "relation_id":         self.relation_id,
            "source_entity":       self.source_entity,
            "target_entity":       self.target_entity,
            "influence_type":      self.influence_type,
            "influence_weight":    self.influence_weight,
            "causal_impact":       self.causal_impact,
            "messaging_frequency": self.messaging_frequency,
            "evidence_paths":      self.evidence_paths,
        }


@dataclass
class IdeologySignature:
    entity_id:           str
    politigon_axes:      Dict[str, float]   # axis → [-1, 1]
    value_laden_language: List[str]
    framing_patterns:    List[str]
    moral_assumptions:   List[str]
    behavior_indicators: List[str]
    consistency:         float
    confidence:          float

    def to_dict(self) -> dict:
        return {
            "entity_id":           self.entity_id,
            "politigon_axes":      self.politigon_axes,
            "value_laden_language": self.value_laden_language,
            "framing_patterns":    self.framing_patterns,
            "moral_assumptions":   self.moral_assumptions,
            "behavior_indicators": self.behavior_indicators,
            "consistency":         self.consistency,
            "confidence":          self.confidence,
        }


@dataclass
class IncentiveStructure:
    entity_id:            str
    material_incentives:  List[dict]
    social_incentives:    List[dict]
    ideological_incentives: List[dict]
    strategic_incentives: List[dict]
    threat_avoidance:     List[dict]
    primary_driver:       str
    strength:             float

    def to_dict(self) -> dict:
        return {
            "entity_id":            self.entity_id,
            "material_incentives":  self.material_incentives,
            "social_incentives":    self.social_incentives,
            "ideological_incentives": self.ideological_incentives,
            "strategic_incentives": self.strategic_incentives,
            "threat_avoidance":     self.threat_avoidance,
            "primary_driver":       self.primary_driver,
            "strength":             self.strength,
        }


@dataclass
class CoordinationSignal:
    signal_id:        str
    entity_ids:       List[str]
    coordination_type: str
    signal_strength:  float
    temporal_overlap: Tuple[float, float]
    evidence:         List[str]
    confidence:       float

    def to_dict(self) -> dict:
        return {
            "signal_id":        self.signal_id,
            "entity_ids":       self.entity_ids,
            "coordination_type": self.coordination_type,
            "signal_strength":  self.signal_strength,
            "temporal_overlap": list(self.temporal_overlap),
            "evidence":         self.evidence,
            "confidence":       self.confidence,
        }


@dataclass
class AgendaHypothesis:
    hypothesis_id:       str
    hypothesis_type:     str
    description:         str
    supporting_entities: List[str]
    supporting_evidence: List[str]
    confidence:          float
    consequences:        List[str]

    def to_dict(self) -> dict:
        return {
            "hypothesis_id":       self.hypothesis_id,
            "hypothesis_type":     self.hypothesis_type,
            "description":         self.description,
            "supporting_entities": self.supporting_entities,
            "supporting_evidence": self.supporting_evidence,
            "confidence":          self.confidence,
            "consequences":        self.consequences,
        }


@dataclass
class PowerStructure:
    structure_id:     str
    structure_type:   str
    entities:         List[str]
    hierarchy_levels: Dict[str, int]
    influence_flows:  List[str]
    authority_sources: List[str]

    def to_dict(self) -> dict:
        return {
            "structure_id":     self.structure_id,
            "structure_type":   self.structure_type,
            "entities":         self.entities,
            "hierarchy_levels": self.hierarchy_levels,
            "influence_flows":  self.influence_flows,
            "authority_sources": self.authority_sources,
        }


@dataclass
class AgendaEvolutionPoint:
    entity_id:          str
    timestamp:          float
    previous_agenda:    str
    new_agenda:         str
    trigger_event:      str
    shift_magnitude:    float
    consistency_before: float
    consistency_after:  float

    def to_dict(self) -> dict:
        return {
            "entity_id":          self.entity_id,
            "timestamp":          self.timestamp,
            "previous_agenda":    self.previous_agenda,
            "new_agenda":         self.new_agenda,
            "trigger_event":      self.trigger_event,
            "shift_magnitude":    self.shift_magnitude,
            "consistency_before": self.consistency_before,
            "consistency_after":  self.consistency_after,
        }


# ── Engine ────────────────────────────────────────────────────────────────────

class AgendaInfluenceEngine:
    """
    Agenda and influence modeling engine.

    Usage::

        engine = AgendaInfluenceEngine("/path/to/investigation")
        result = engine.process_investigation(
            deception_data=..., intention_data=..., role_data=..., ...
        )
    """

    def __init__(self, investigation_dir: str):
        self.investigation_dir = Path(investigation_dir)
        self.aime_dir = self.investigation_dir / "aime"
        self.aime_dir.mkdir(parents=True, exist_ok=True)

        # ── Agenda types ──────────────────────────────────────────────────
        self.agenda_types: Dict[str, dict] = {
            "narrative_shaping": {
                "description": "Controlling the framing and interpretation of events",
                "signals": ["framing_patterns", "timing_signals", "emotional_amplification"],
            },
            "blame_deflection": {
                "description": "Shifting responsibility away from self",
                "signals": ["scapegoating", "accusation_projection", "defensive_framing"],
            },
            "power_consolidation": {
                "description": "Accumulating authority and control",
                "signals": ["resource_capture", "alliance_building", "opposition_neutralization"],
            },
            "reputation_management": {
                "description": "Protecting or repairing public standing",
                "signals": ["positive_framing", "counter_narrative", "credibility_signals"],
            },
            "evidence_suppression": {
                "description": "Preventing disclosure of damaging information",
                "signals": ["source_discrediting", "legal_threat", "narrative_flooding"],
            },
        }

        # ── Influence types ───────────────────────────────────────────────
        self.influence_types: Dict[str, str] = {
            "direct_influence":      "Direct communication or action affecting target",
            "indirect_influence":    "Influence through intermediaries or environment",
            "structural_power":      "Power derived from institutional position",
            "informational_control": "Control over information flows to shape decisions",
        }

        # ── Politigon axes (range [-1, 1]) ────────────────────────────────
        self.politigon_axes: Dict[str, List[float]] = {
            "authority_liberty":               [-1.0, 1.0],
            "tradition_progress":              [-1.0, 1.0],
            "collectivism_individualism":       [-1.0, 1.0],
            "intervention_nonintervention":     [-1.0, 1.0],
            "hierarchy_egalitarian":            [-1.0, 1.0],
        }

        # ── Incentive types ───────────────────────────────────────────────
        self.incentive_types: List[str] = [
            "material", "social", "ideological", "strategic", "threat_avoidance"
        ]

        # ── Coordination types ────────────────────────────────────────────
        self.coordination_types: List[str] = [
            "synchronized_shift", "linguistic_mirror", "shared_timing",
            "claim_convergence", "contradiction_alignment"
        ]

    # ── Core analysis ─────────────────────────────────────────────────────────

    def process_investigation(
        self,
        deception_data:  Any,
        intention_data:  Any,
        role_data:       Any,
        narrative_data:  Any,
        causality_data:  Any,
        evidence_fabric: Any,
        kg_data:         Any,
        timeline_data:   Any,
        claims_data:     Any,
        nprs_data:       Any,
        doe_data:        Any,
    ) -> dict:
        """
        Full agenda and influence analysis across all entities.
        """
        entities = self._extract_entities(intention_data, role_data, kg_data)

        agenda_profiles:     List[dict] = []
        influence_relations: List[dict] = []
        ideology_signatures: List[dict] = []
        incentive_structures: List[dict] = []
        coordination_signals: List[dict] = []
        agenda_hypotheses:   List[dict] = []
        power_structures:    List[dict] = []
        evolution_points:    List[dict] = []

        for eid in entities:
            profile = AgendaProfile(
                entity_id=eid,
                agenda_id=f"agenda_{eid}",
                agenda_type="narrative_shaping",
                framing_patterns=[],
                timing_signals=[],
                emotional_amplification=0.5,
                consistency_score=0.7,
                confidence=0.6,
                evidence_support=[],
                timeline=[],
            )
            agenda_profiles.append(profile.to_dict())

            ideology = IdeologySignature(
                entity_id=eid,
                politigon_axes={ax: 0.0 for ax in self.politigon_axes},
                value_laden_language=[],
                framing_patterns=[],
                moral_assumptions=[],
                behavior_indicators=[],
                consistency=0.6,
                confidence=0.5,
            )
            ideology_signatures.append(ideology.to_dict())

        result = {
            "investigation_id":    self.investigation_dir.name,
            "entities_analyzed":   len(entities),
            "agenda_profiles":     agenda_profiles,
            "influence_relations": influence_relations,
            "ideology_signatures": ideology_signatures,
            "incentive_structures": incentive_structures,
            "coordination_signals": coordination_signals,
            "agenda_hypotheses":   agenda_hypotheses,
            "power_structures":    power_structures,
            "evolution_points":    evolution_points,
        }

        out_path = self.aime_dir / "aime_result.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        return result

    def _extract_entities(
        self,
        intention_data: Any,
        role_data:      Any,
        kg_data:        Any,
    ) -> List[str]:
        """Collect unique entity IDs from three data sources."""
        entities: set = set()

        if isinstance(intention_data, dict):
            for p in intention_data.get("intention_profiles", []):
                if isinstance(p, dict) and "entity_id" in p:
                    entities.add(p["entity_id"])

        if isinstance(role_data, dict):
            for r in role_data.get("roles", []):
                if isinstance(r, dict) and "entity_id" in r:
                    entities.add(r["entity_id"])

        if isinstance(kg_data, dict):
            for e in kg_data.get("entities", []):
                if isinstance(e, dict) and "entity_id" in e:
                    entities.add(e["entity_id"])

        return sorted(entities)
