"""
TPINS v1.0 — Data Models
=========================
Entity, Relationship, Flow + supporting enums.

These are the three core primitives of TPINS:
  Entity       → a node in the global power graph
  Relationship → a typed, weighted edge between two entities
  Flow         → a time-stamped movement of capital / narrative / policy / etc.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class NodeType(str, Enum):
    """Canonical entity categories in the TPINS graph."""
    SOVEREIGN              = "sovereign"               # Countries (links to UNPS)
    FINANCIAL              = "financial"               # Banks, hedge funds, central banks, SWFs
    CORPORATE              = "corporate"               # Multinationals, conglomerates, tech platforms
    MEDIA                  = "media"                   # News orgs, social platforms, content networks
    INSTITUTIONAL          = "institutional"           # NGOs, think tanks, universities
    RELIGIOUS_CULTURAL     = "religious_cultural"      # Churches, religious orgs, cultural blocs
    INTELLIGENCE_MILITARY  = "intelligence_military"   # Agencies, alliances, PMCs


class EdgeType(str, Enum):
    """Typed relationships between entities."""
    OWNS         = "owns"
    FUNDS        = "funds"
    INFLUENCES   = "influences"
    CONTROLS     = "controls"
    PARTNERS_WITH = "partners_with"
    DEPENDENT_ON = "dependent_on"
    ALIGNED_WITH = "aligned_with"
    CONFLICT_WITH = "conflict_with"


class FlowType(str, Enum):
    """Movement categories that track influence over time."""
    CAPITAL      = "capital_flow"
    NARRATIVE    = "narrative_flow"
    POLICY       = "policy_flow"
    SUPPLY_CHAIN = "supply_chain_flow"
    INTELLIGENCE = "intelligence_flow"


class EdgeDirection(str, Enum):
    UNIDIRECTIONAL = "A_to_B"
    BIDIRECTIONAL  = "bidirectional"


# ---------------------------------------------------------------------------
# Entity
# ---------------------------------------------------------------------------

@dataclass
class Entity:
    """
    A node in the global power graph.

    id              — stable unique identifier (caller-supplied or auto-generated)
    name            — human-readable label
    type            — NodeType category
    country         — ISO country code or country name (empty for supranational)
    attributes      — arbitrary domain-specific data (sector, AUM, membership, etc.)
    influence_score — 0-100, updated by CentralityAgent / GIS algorithm
    """
    id:               str
    name:             str
    type:             NodeType
    country:          str                  = ""
    attributes:       Dict[str, Any]       = field(default_factory=dict)
    influence_score:  float                = 0.0
    created_at:       datetime             = field(default_factory=datetime.utcnow)
    metadata:         Dict[str, Any]       = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id":              self.id,
            "name":            self.name,
            "type":            self.type.value if isinstance(self.type, NodeType) else self.type,
            "country":         self.country,
            "attributes":      self.attributes,
            "influence_score": round(self.influence_score, 4),
            "created_at":      self.created_at.isoformat(),
            "metadata":        self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Entity":
        return cls(
            id=d["id"],
            name=d["name"],
            type=NodeType(d["type"]),
            country=d.get("country", ""),
            attributes=d.get("attributes", {}),
            influence_score=d.get("influence_score", 0.0),
            created_at=datetime.fromisoformat(d.get("created_at", datetime.utcnow().isoformat())),
            metadata=d.get("metadata", {}),
        )


# ---------------------------------------------------------------------------
# Relationship
# ---------------------------------------------------------------------------

@dataclass
class Relationship:
    """
    A typed, weighted, directed edge between two entities.

    strength       — 0-100 (intensity of the relationship)
    evidence_score — 0-1  (GTRVS-backed confidence in the link)
    """
    source_id:      str
    target_id:      str
    type:           EdgeType
    strength:       float         = 50.0
    direction:      EdgeDirection = EdgeDirection.UNIDIRECTIONAL
    evidence_score: float         = 0.5
    timestamp:      datetime      = field(default_factory=datetime.utcnow)
    metadata:       Dict[str, Any] = field(default_factory=dict)
    edge_id:        str           = field(default_factory=lambda: uuid.uuid4().hex[:12])

    def to_dict(self) -> dict:
        return {
            "edge_id":        self.edge_id,
            "source_id":      self.source_id,
            "target_id":      self.target_id,
            "type":           self.type.value if isinstance(self.type, EdgeType) else self.type,
            "strength":       round(self.strength, 4),
            "direction":      self.direction.value if isinstance(self.direction, EdgeDirection) else self.direction,
            "evidence_score": round(self.evidence_score, 4),
            "timestamp":      self.timestamp.isoformat(),
            "metadata":       self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Relationship":
        return cls(
            source_id=d["source_id"],
            target_id=d["target_id"],
            type=EdgeType(d["type"]),
            strength=float(d.get("strength", 50.0)),
            direction=EdgeDirection(d.get("direction", "A_to_B")),
            evidence_score=float(d.get("evidence_score", 0.5)),
            timestamp=datetime.fromisoformat(d.get("timestamp", datetime.utcnow().isoformat())),
            metadata=d.get("metadata", {}),
            edge_id=d.get("edge_id", uuid.uuid4().hex[:12]),
        )


# ---------------------------------------------------------------------------
# Flow
# ---------------------------------------------------------------------------

@dataclass
class Flow:
    """
    A time-stamped movement of capital, narrative, policy, supply-chain, or
    intelligence between two entities.

    magnitude — absolute quantity (USD billions for capital, impressions for narrative, etc.)
    velocity  — magnitude per day (rate of change)
    """
    source_id:  str
    target_id:  str
    flow_type:  FlowType
    magnitude:  float          = 0.0
    velocity:   float          = 0.0
    timestamp:  datetime       = field(default_factory=datetime.utcnow)
    metadata:   Dict[str, Any] = field(default_factory=dict)
    flow_id:    str            = field(default_factory=lambda: uuid.uuid4().hex[:12])

    def to_dict(self) -> dict:
        return {
            "flow_id":   self.flow_id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "flow_type": self.flow_type.value if isinstance(self.flow_type, FlowType) else self.flow_type,
            "magnitude": round(self.magnitude, 6),
            "velocity":  round(self.velocity, 6),
            "timestamp": self.timestamp.isoformat(),
            "metadata":  self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Flow":
        return cls(
            source_id=d["source_id"],
            target_id=d["target_id"],
            flow_type=FlowType(d["flow_type"]),
            magnitude=float(d.get("magnitude", 0.0)),
            velocity=float(d.get("velocity", 0.0)),
            timestamp=datetime.fromisoformat(d.get("timestamp", datetime.utcnow().isoformat())),
            metadata=d.get("metadata", {}),
            flow_id=d.get("flow_id", uuid.uuid4().hex[:12]),
        )
