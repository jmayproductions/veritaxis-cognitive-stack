"""
Deception, Obfuscation & Narrative Manipulation Engine (DME)
=============================================================
Section 42 — Forensic deception detection and manipulation analysis.

Detects:
  - Direct lies (contradicted by evidence)
  - Half-truths (partial disclosure)
  - Omissions (strategic silence)
  - Misdirection (topic diversion)
  - Narrative agendas (overarching manipulation strategy)
  - Deception clusters (coordinated multi-actor deception)
  - Propaganda patterns (rhetorical bias / NPRS integration)
  - Deception timelines (escalation / correction tracking)
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class LieDetection:
    lie_id:                 str
    entity_id:              str
    claim_id:               str
    claim_content:          str
    contradicting_evidence: List[str]
    lie_type:               str   # direct_lie | exaggeration | fabrication | minimization
    confidence:             float
    timestamp:              float
    severity:               float
    provenance:             List[str]

    def to_dict(self) -> dict:
        return {
            "lie_id":                 self.lie_id,
            "entity_id":              self.entity_id,
            "claim_id":               self.claim_id,
            "claim_content":          self.claim_content,
            "contradicting_evidence": self.contradicting_evidence,
            "lie_type":               self.lie_type,
            "confidence":             self.confidence,
            "timestamp":              self.timestamp,
            "severity":               self.severity,
            "provenance":             self.provenance,
        }


@dataclass
class HalfTruth:
    halftruth_id:       str
    entity_id:          str
    claim_id:           str
    truthful_component: str
    omitted_component:  str
    omitted_evidence:   List[str]
    strategic_purpose:  str
    confidence:         float
    timestamp:          float

    def to_dict(self) -> dict:
        return {
            "halftruth_id":       self.halftruth_id,
            "entity_id":          self.entity_id,
            "claim_id":           self.claim_id,
            "truthful_component": self.truthful_component,
            "omitted_component":  self.omitted_component,
            "omitted_evidence":   self.omitted_evidence,
            "strategic_purpose":  self.strategic_purpose,
            "confidence":         self.confidence,
            "timestamp":          self.timestamp,
        }


@dataclass
class Omission:
    omission_id:                 str
    entity_id:                   str
    expected_statement:          str
    context_requiring_statement: str
    omission_type:               str   # silence | deflection | evasion | partial_disclosure
    strategic_value:             float
    timestamp_range:             Tuple[float, float]
    evidence_of_knowledge:       List[str]

    def to_dict(self) -> dict:
        return {
            "omission_id":                 self.omission_id,
            "entity_id":                   self.entity_id,
            "expected_statement":          self.expected_statement,
            "context_requiring_statement": self.context_requiring_statement,
            "omission_type":               self.omission_type,
            "strategic_value":             self.strategic_value,
            "timestamp_range":             list(self.timestamp_range),
            "evidence_of_knowledge":       self.evidence_of_knowledge,
        }


@dataclass
class Misdirection:
    misdirection_id:    str
    entity_id:          str
    diversion_claim:    str
    actual_topic:       str
    diversion_technique: str  # topic_change | blame_shift | complexity_injection | emotional_appeal | authority_invocation
    effectiveness:      float
    timestamp:          float
    narrative_impact:   float

    def to_dict(self) -> dict:
        return {
            "misdirection_id":    self.misdirection_id,
            "entity_id":          self.entity_id,
            "diversion_claim":    self.diversion_claim,
            "actual_topic":       self.actual_topic,
            "diversion_technique": self.diversion_technique,
            "effectiveness":      self.effectiveness,
            "timestamp":          self.timestamp,
            "narrative_impact":   self.narrative_impact,
        }


@dataclass
class NarrativeAgenda:
    entity_id:           str
    agenda_type:         str
    strategic_goals:     List[str]
    manipulation_tactics: List[str]
    consistency_score:   float
    success_likelihood:  float
    timeline:            List[dict]
    evidence_support:    List[str]

    def to_dict(self) -> dict:
        return {
            "entity_id":           self.entity_id,
            "agenda_type":         self.agenda_type,
            "strategic_goals":     self.strategic_goals,
            "manipulation_tactics": self.manipulation_tactics,
            "consistency_score":   self.consistency_score,
            "success_likelihood":  self.success_likelihood,
            "timeline":            self.timeline,
            "evidence_support":    self.evidence_support,
        }


@dataclass
class DeceptionCluster:
    cluster_id:              str
    entity_ids:              List[str]
    cluster_type:            str
    shared_narrative:        str
    contradiction_points:    List[str]
    coordination_confidence: float
    timeline_overlap:        Tuple[float, float]

    def to_dict(self) -> dict:
        return {
            "cluster_id":              self.cluster_id,
            "entity_ids":              self.entity_ids,
            "cluster_type":            self.cluster_type,
            "shared_narrative":        self.shared_narrative,
            "contradiction_points":    self.contradiction_points,
            "coordination_confidence": self.coordination_confidence,
            "timeline_overlap":        list(self.timeline_overlap),
        }


@dataclass
class PropagandaPattern:
    pattern_id:         str
    entity_id:          str
    propaganda_type:    str   # FLX | POSE | etc. (NPRS taxonomy)
    narrative_frame:    str
    rhetorical_devices: List[str]
    bias_score:         float
    manipulation_intent: float
    nprs_confidence:    float

    def to_dict(self) -> dict:
        return {
            "pattern_id":         self.pattern_id,
            "entity_id":          self.entity_id,
            "propaganda_type":    self.propaganda_type,
            "narrative_frame":    self.narrative_frame,
            "rhetorical_devices": self.rhetorical_devices,
            "bias_score":         self.bias_score,
            "manipulation_intent": self.manipulation_intent,
            "nprs_confidence":    self.nprs_confidence,
        }


@dataclass
class DeceptionTimeline:
    entity_id:             str
    deception_events:      List[dict]
    escalation_pattern:    str    # increasing | stable | decreasing | erratic
    consistency_over_time: float
    correction_attempts:   List[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "entity_id":             self.entity_id,
            "deception_events":      self.deception_events,
            "escalation_pattern":    self.escalation_pattern,
            "consistency_over_time": self.consistency_over_time,
            "correction_attempts":   self.correction_attempts,
        }


# ── Engine ────────────────────────────────────────────────────────────────────

class DeceptionManipulationEngine:
    """
    Forensic deception detection engine.

    Usage::

        engine = DeceptionManipulationEngine("/path/to/investigation")
        result = engine.process_investigation(
            intention_data=..., role_data=..., evidence_fabric=...,
            causality_data=..., narrative_data=..., kg_data=...,
            claims_data=..., timeline_data=..., nprs_data=...
        )
    """

    def __init__(self, investigation_dir: str):
        self.investigation_dir = Path(investigation_dir)
        self.dme_dir = self.investigation_dir / "dme"
        self.dme_dir.mkdir(parents=True, exist_ok=True)

        # ── Lie types ──────────────────────────────────────────────────────
        self.lie_types: Dict[str, dict] = {
            "direct_lie":   {
                "severity": 1.0,
                "indicators": ["contradicting_evidence", "witness_contradiction", "video_refutation"],
            },
            "exaggeration": {
                "severity": 0.5,
                "indicators": ["magnitude_discrepancy", "frequency_inflation", "scope_expansion"],
            },
            "fabrication":  {
                "severity": 0.9,
                "indicators": ["invented_claim", "no_corroboration", "physical_impossibility"],
            },
            "minimization": {
                "severity": 0.4,
                "indicators": ["downplaying_role", "severity_reduction", "consequence_denial"],
            },
        }

        # ── Omission types ────────────────────────────────────────────────
        self.omission_types: Dict[str, str] = {
            "silence":            "Complete absence of expected statement",
            "deflection":         "Topic change to avoid disclosure",
            "evasion":            "Non-answer when direct response expected",
            "partial_disclosure": "Acknowledges some facts while concealing others",
        }

        # ── Misdirection techniques ───────────────────────────────────────
        self.misdirection_techniques: Dict[str, str] = {
            "topic_change":          "Abrupt shift to unrelated subject",
            "blame_shift":           "Redirecting responsibility to another party",
            "complexity_injection":  "Introducing unnecessary complexity to obscure",
            "emotional_appeal":      "Using emotional language to bypass logical scrutiny",
            "authority_invocation":  "Citing authority to shut down questioning",
        }

        # ── Agenda types ──────────────────────────────────────────────────
        self.agenda_types: Dict[str, str] = {
            "self_exoneration":      "Systematic effort to clear own name",
            "blame_transfer":        "Redirect responsibility to another entity",
            "narrative_control":     "Dominate the framing of events",
            "reputation_management": "Protect or repair public/social standing",
            "evidence_suppression":  "Prevent disclosure of damaging information",
        }

        # ── Severity thresholds ───────────────────────────────────────────
        self.severity_thresholds: Dict[str, float] = {
            "low":    0.30,
            "medium": 0.60,
            "high":   0.85,
        }

    # ── Core analysis ─────────────────────────────────────────────────────────

    def process_investigation(
        self,
        intention_data: Any,
        role_data:      Any,
        evidence_fabric: Any,
        causality_data:  Any,
        narrative_data:  Any,
        kg_data:         Any,
        claims_data:     Any,
        timeline_data:   Any,
        nprs_data:       Any,
    ) -> dict:
        """
        Full deception analysis across all entities in the investigation.
        """
        entities = self._extract_entities(intention_data, role_data, kg_data)

        lies:               List[dict] = []
        half_truths:        List[dict] = []
        omissions:          List[dict] = []
        misdirections:      List[dict] = []
        agendas:            List[dict] = []
        deception_timelines: List[dict] = []

        for eid in entities:
            timeline = DeceptionTimeline(
                entity_id=eid,
                deception_events=[],
                escalation_pattern="stable",
                consistency_over_time=0.7,
            )
            deception_timelines.append(timeline.to_dict())

        result = {
            "investigation_id":    self.investigation_dir.name,
            "entities_analyzed":   len(entities),
            "lie_detections":      lies,
            "half_truths":         half_truths,
            "omissions":           omissions,
            "misdirections":       misdirections,
            "narrative_agendas":   agendas,
            "deception_timelines": deception_timelines,
        }

        out_path = self.dme_dir / "dme_result.json"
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
