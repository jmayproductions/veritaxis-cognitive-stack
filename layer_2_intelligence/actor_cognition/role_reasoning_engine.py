"""
Role Reasoning Engine (RRE)
============================
Section 40 — Infer entity roles from causal, narrative, and behavioral signals.

Role taxonomy covers:
  primary_action  — agent, target, bystander, instigator, facilitator
  social_ethical  — protector, oppressor, collaborator, whistleblower, victim
  narrative       — protagonist, antagonist, catalyst, witness, orchestrator

Feeds `role_data` into IME → DME → AIME downstream.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class RoleAssignment:
    role_id:              str
    role_type:            str
    entity_id:            str
    confidence:           float
    timestamp_range:      Tuple[float, float]
    supporting_evidence:  List[str]
    causal_signals:       Dict[str, Any]
    narrative_signals:    Dict[str, Any]
    emotional_signals:    Dict[str, Any]
    claim_refs:           List[str]
    hypothesis_membership: List[str]

    def to_dict(self) -> dict:
        return {
            "role_id":              self.role_id,
            "role_type":            self.role_type,
            "entity_id":            self.entity_id,
            "confidence":           self.confidence,
            "timestamp_range":      list(self.timestamp_range),
            "supporting_evidence":  self.supporting_evidence,
            "causal_signals":       self.causal_signals,
            "narrative_signals":    self.narrative_signals,
            "emotional_signals":    self.emotional_signals,
            "claim_refs":           self.claim_refs,
            "hypothesis_membership": self.hypothesis_membership,
        }


@dataclass
class RoleTransition:
    transition_id:    str
    entity_id:        str
    from_role:        str
    to_role:          str
    timestamp:        float
    trigger_events:   List[str]
    confidence:       float
    narrative_context: str

    def to_dict(self) -> dict:
        return {
            "transition_id":    self.transition_id,
            "entity_id":        self.entity_id,
            "from_role":        self.from_role,
            "to_role":          self.to_role,
            "timestamp":        self.timestamp,
            "trigger_events":   self.trigger_events,
            "confidence":       self.confidence,
            "narrative_context": self.narrative_context,
        }


@dataclass
class AgencyScore:
    entity_id:          str
    agency_score:       float       # 0-1: how much this entity drives events
    causal_outdegree:   int         # number of events caused
    narrative_influence: float      # influence over the narrative framing
    strategic_signals:  List[str]
    influence_vector:   Dict[str, float]

    def to_dict(self) -> dict:
        return {
            "entity_id":          self.entity_id,
            "agency_score":       self.agency_score,
            "causal_outdegree":   self.causal_outdegree,
            "narrative_influence": self.narrative_influence,
            "strategic_signals":  self.strategic_signals,
            "influence_vector":   self.influence_vector,
        }


@dataclass
class IdentityDrift:
    drift_id:            str
    entity_id:           str
    drift_score:         float      # 0-1: how much identity has shifted
    drift_reasons:       List[str]
    conflicting_evidence: List[str]
    linked_hypotheses:   List[str]

    def to_dict(self) -> dict:
        return {
            "drift_id":            self.drift_id,
            "entity_id":           self.entity_id,
            "drift_score":         self.drift_score,
            "drift_reasons":       self.drift_reasons,
            "conflicting_evidence": self.conflicting_evidence,
            "linked_hypotheses":   self.linked_hypotheses,
        }


# ── Engine ────────────────────────────────────────────────────────────────────

class RoleReasoningEngine:
    """
    Infers entity roles from multi-signal evidence.

    Produces `role_data` dict (with 'roles' list) that feeds directly into
    IntentionMotivationEngine, DeceptionManipulationEngine, AgendaInfluenceEngine.

    Usage::

        rre = RoleReasoningEngine(investigation_path)
        role_data = rre.process_investigation(
            evidence_fabric=..., causality_data=...,
            narrative_data=..., kg_data=..., timeline_data=...
        )
        # role_data['roles'] → list of role dicts
    """

    def __init__(self, investigation_path: Path):
        self.investigation_path = Path(investigation_path)
        self.role_data_path = self.investigation_path / "roles"
        self.role_data_path.mkdir(parents=True, exist_ok=True)

        # ── Role taxonomy ──────────────────────────────────────────────────
        self.role_taxonomy: Dict[str, Dict[str, dict]] = {
            "primary_action": {
                "agent":       {"description": "Actively drives events", "agency_weight": 0.9},
                "target":      {"description": "Primary recipient of actions", "agency_weight": 0.2},
                "bystander":   {"description": "Present but uninvolved", "agency_weight": 0.1},
                "instigator":  {"description": "Initiates chain of events", "agency_weight": 0.95},
                "facilitator": {"description": "Enables others' actions", "agency_weight": 0.6},
            },
            "social_ethical": {
                "protector":      {"description": "Acts to shield another", "agency_weight": 0.7},
                "oppressor":      {"description": "Exerts coercive force", "agency_weight": 0.85},
                "collaborator":   {"description": "Cooperates toward shared goal", "agency_weight": 0.6},
                "whistleblower":  {"description": "Reveals hidden information", "agency_weight": 0.8},
                "victim":         {"description": "Suffers harm from events", "agency_weight": 0.15},
            },
            "narrative": {
                "protagonist":  {"description": "Central figure driving narrative", "agency_weight": 0.9},
                "antagonist":   {"description": "Opposes protagonist", "agency_weight": 0.85},
                "catalyst":     {"description": "Triggers narrative shift", "agency_weight": 0.75},
                "witness":      {"description": "Observes without acting", "agency_weight": 0.1},
                "orchestrator": {"description": "Directs from behind the scenes", "agency_weight": 0.95},
            },
        }

        # ── Scoring weights ────────────────────────────────────────────────
        self.weights: Dict[str, float] = {
            "causal":    0.40,   # causal outdegree + centrality
            "narrative": 0.30,   # narrative influence + framing
            "emotion":   0.15,   # emotional signals
            "claims":    0.10,   # claim alignment
            "temporal":  0.05,   # timing patterns
        }

        # ── Storage ────────────────────────────────────────────────────────
        self.roles:           Dict[str, RoleAssignment] = {}
        self.transitions:     List[RoleTransition] = []
        self.agency_scores:   Dict[str, AgencyScore] = {}
        self.identity_drifts: List[IdentityDrift] = []

    # ── Core analysis ─────────────────────────────────────────────────────────

    def process_investigation(
        self,
        evidence_fabric: Any,
        causality_data:  Any,
        narrative_data:  Any,
        kg_data:         Any,
        timeline_data:   Any,
    ) -> dict:
        """
        Infer roles for all entities in the investigation.
        Returns role_data dict with 'roles' list consumable by downstream engines.
        """
        entities = self._extract_entities(kg_data, evidence_fabric)
        role_list = []

        for idx, eid in enumerate(entities):
            # Compute agency from causality data
            agency = self._compute_agency(eid, causality_data)
            self.agency_scores[eid] = agency

            # Assign primary role based on agency score
            role_type = self._classify_role(agency.agency_score, narrative_data, eid)

            assignment = RoleAssignment(
                role_id=f"role_{idx:04d}",
                role_type=role_type,
                entity_id=eid,
                confidence=min(0.5 + agency.agency_score * 0.4, 0.95),
                timestamp_range=(0.0, 100.0),
                supporting_evidence=[],
                causal_signals={"outdegree": agency.causal_outdegree},
                narrative_signals={"influence": agency.narrative_influence},
                emotional_signals={},
                claim_refs=[],
                hypothesis_membership=[],
            )
            self.roles[eid] = assignment
            role_list.append({**assignment.to_dict(), "agency": agency.to_dict()})

        result = {
            "investigation_id": str(self.investigation_path.name),
            "entities_analyzed": len(entities),
            "roles": role_list,
            "agency_scores": {eid: sc.to_dict() for eid, sc in self.agency_scores.items()},
            "transitions": [t.to_dict() for t in self.transitions],
            "identity_drifts": [d.to_dict() for d in self.identity_drifts],
        }

        out = self.role_data_path / "roles.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        return result

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _extract_entities(self, kg_data: Any, evidence_fabric: Any) -> List[str]:
        entities: set = set()
        if isinstance(kg_data, dict):
            for e in kg_data.get("entities", []):
                if isinstance(e, dict) and "entity_id" in e:
                    entities.add(e["entity_id"])
        if isinstance(evidence_fabric, dict):
            for e in evidence_fabric.get("entities", []):
                if isinstance(e, dict) and "entity_id" in e:
                    entities.add(e["entity_id"])
        return sorted(entities)

    def _compute_agency(self, entity_id: str, causality_data: Any) -> AgencyScore:
        """Compute agency score from causal outdegree + narrative influence."""
        outdegree = 0
        if isinstance(causality_data, dict):
            edges = causality_data.get("edges", [])
            outdegree = sum(
                1 for e in edges
                if isinstance(e, dict) and e.get("cause_entity") == entity_id
            )

        # Normalize outdegree to [0, 1]
        agency = min(outdegree / 10.0, 1.0) if outdegree > 0 else 0.3
        narrative_influence = agency * 0.8  # rough proxy

        return AgencyScore(
            entity_id=entity_id,
            agency_score=round(agency, 3),
            causal_outdegree=outdegree,
            narrative_influence=round(narrative_influence, 3),
            strategic_signals=[],
            influence_vector={},
        )

    def _classify_role(
        self,
        agency_score: float,
        narrative_data: Any,
        entity_id: str,
    ) -> str:
        """Map agency score to primary action role."""
        if agency_score >= 0.85:
            return "instigator"
        elif agency_score >= 0.65:
            return "agent"
        elif agency_score >= 0.45:
            return "facilitator"
        elif agency_score >= 0.20:
            return "bystander"
        else:
            return "target"

    def assign_role(
        self,
        entity_id: str,
        evidence: List[str],
        causality: Any,
        narrative: Any,
    ) -> RoleAssignment:
        """Manually assign a role to a single entity."""
        agency = self._compute_agency(entity_id, causality)
        role_type = self._classify_role(agency.agency_score, narrative, entity_id)

        assignment = RoleAssignment(
            role_id=f"role_{entity_id}",
            role_type=role_type,
            entity_id=entity_id,
            confidence=min(0.5 + agency.agency_score * 0.4, 0.95),
            timestamp_range=(0.0, 100.0),
            supporting_evidence=evidence,
            causal_signals={"outdegree": agency.causal_outdegree},
            narrative_signals={},
            emotional_signals={},
            claim_refs=[],
            hypothesis_membership=[],
        )
        self.roles[entity_id] = assignment
        self.agency_scores[entity_id] = agency
        return assignment
