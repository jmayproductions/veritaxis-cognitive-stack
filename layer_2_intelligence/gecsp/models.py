"""
GECSP v1.0 — Data Models
=========================
Event, ImpactState, CascadeEdge, CascadeResult + supporting enums.

These are the core primitives of the Global Event Cascade & Shock Propagation System.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class EventType(str, Enum):
    FINANCIAL    = "financial"
    MILITARY     = "military"
    POLITICAL    = "political"
    NARRATIVE    = "narrative"
    SUPPLY_CHAIN = "supply_chain"


class DomainType(str, Enum):
    FINANCE      = "finance"
    MEDIA        = "media"
    SUPPLY_CHAIN = "supply_chain"
    MILITARY     = "military"
    POLITICAL    = "political"
    ENERGY       = "energy"
    TECHNOLOGY   = "technology"


class NodeStatus(str, Enum):
    STABLE   = "stable"
    STRESSED = "stressed"
    CRITICAL = "critical"
    FAILING  = "failing"


def classify_status(shock: float) -> NodeStatus:
    """Map shock_received (0-100) to a NodeStatus."""
    if shock < 20.0:
        return NodeStatus.STABLE
    elif shock < 50.0:
        return NodeStatus.STRESSED
    elif shock < 75.0:
        return NodeStatus.CRITICAL
    else:
        return NodeStatus.FAILING


# ---------------------------------------------------------------------------
# Event
# ---------------------------------------------------------------------------

@dataclass
class Event:
    """
    A real-world event that seeds a cascade through the global network.

    magnitude        — 0-100 raw intensity
    scope            — 0-100 geographic/systemic breadth (local → global)
    duration         — expected number of propagation steps before it fades
    affected_domains — domain types most directly exposed
    origin_entity    — TPINS entity_id where the shock originates
    origin_country   — ISO code or name of origin nation
    """
    id:               str
    name:             str
    type:             EventType
    origin_entity:    str
    origin_country:   str
    timestamp:        datetime

    magnitude:        float              = 50.0
    scope:            float              = 50.0
    duration:         float              = 10.0
    affected_domains: List[DomainType]  = field(default_factory=list)
    description:      str               = ""
    metadata:         Dict[str, Any]    = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id":               self.id,
            "name":             self.name,
            "type":             self.type.value,
            "origin_entity":    self.origin_entity,
            "origin_country":   self.origin_country,
            "timestamp":        self.timestamp.isoformat(),
            "magnitude":        self.magnitude,
            "scope":            self.scope,
            "duration":         self.duration,
            "affected_domains": [d.value for d in self.affected_domains],
            "description":      self.description,
            "metadata":         self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Event":
        return cls(
            id=d["id"],
            name=d["name"],
            type=EventType(d["type"]),
            origin_entity=d["origin_entity"],
            origin_country=d.get("origin_country", ""),
            timestamp=datetime.fromisoformat(d.get("timestamp", datetime.utcnow().isoformat())),
            magnitude=float(d.get("magnitude", 50.0)),
            scope=float(d.get("scope", 50.0)),
            duration=float(d.get("duration", 10.0)),
            affected_domains=[DomainType(x) for x in d.get("affected_domains", [])],
            description=d.get("description", ""),
            metadata=d.get("metadata", {}),
        )


# ---------------------------------------------------------------------------
# ImpactState
# ---------------------------------------------------------------------------

@dataclass
class ImpactState:
    """
    Per-entity state during and after a cascade event.

    exposure       — 0-1: how connected/close to the origin this entity is
    dependency     — 0-1: how much it relies on the systems the event disrupts
    resilience     — 0-1: capacity to absorb shocks without critical damage
    shock_received — 0-100: accumulated shock intensity (driven by propagation)
    recovery_rate  — 0-1: fraction of shock_received shed per time step
    status         — categorical status derived from shock_received
    """
    entity_id:      str
    exposure:       float      = 0.0
    dependency:     float      = 0.5
    resilience:     float      = 0.5
    shock_received: float      = 0.0
    recovery_rate:  float      = 0.1
    status:         NodeStatus = NodeStatus.STABLE

    def compute_sis(self, event_magnitude: float) -> float:
        """
        Shock Intensity Score.
        SIS = EventMagnitude × Exposure × Dependency × (1 - Resilience)
        Returns 0-100.
        """
        return max(0.0, min(100.0,
            event_magnitude * self.exposure * self.dependency * (1.0 - self.resilience)
        ))

    def apply_recovery(self) -> None:
        """Shed recovery_rate fraction of accumulated shock each step."""
        self.shock_received = max(0.0, self.shock_received * (1.0 - self.recovery_rate))
        self.status = classify_status(self.shock_received)

    def to_dict(self) -> dict:
        return {
            "entity_id":      self.entity_id,
            "exposure":       round(self.exposure, 4),
            "dependency":     round(self.dependency, 4),
            "resilience":     round(self.resilience, 4),
            "shock_received": round(self.shock_received, 4),
            "recovery_rate":  round(self.recovery_rate, 4),
            "status":         self.status.value,
        }


# ---------------------------------------------------------------------------
# CascadeEdge
# ---------------------------------------------------------------------------

@dataclass
class CascadeEdge:
    """
    Directed transmission channel between two entities.

    transmission_strength — fraction of shock that passes through (0-1)
    delay                 — steps before transmission begins
    decay_factor          — per-step attenuation (0-1; higher = faster decay)
    """
    source_id:             str
    target_id:             str
    transmission_strength: float = 0.5
    delay:                 float = 0.0
    decay_factor:          float = 0.15

    def to_dict(self) -> dict:
        return {
            "source_id":             self.source_id,
            "target_id":             self.target_id,
            "transmission_strength": round(self.transmission_strength, 4),
            "delay":                 self.delay,
            "decay_factor":          self.decay_factor,
        }


# ---------------------------------------------------------------------------
# CascadeResult
# ---------------------------------------------------------------------------

@dataclass
class CascadeResult:
    """
    Full output of a propagate_event() run.

    timeline           — per-step snapshots
    final_states       — ImpactState for every entity at end of simulation
    entity_names       — id→name lookup (so report needs no graph reference)
    entity_countries   — id→country lookup
    cascade_depth      — number of propagation layers before frontier died
    peak_impact_step   — step with highest number of affected entities
    propagation_velocity — avg newly-affected entities per step (PV)
    total_affected     — entities that received shock ≥ impact_threshold
    system_fragility   — average SFS across all entities (0-100)
    """
    event:                Event
    timeline:             List[Dict[str, Any]]
    final_states:         Dict[str, ImpactState]
    entity_names:         Dict[str, str]
    entity_countries:     Dict[str, str]
    cascade_depth:        int
    peak_impact_step:     int
    propagation_velocity: float
    total_affected:       int
    system_fragility:     float

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def rank_affected_entities(self, n: int = 10) -> List[Tuple[str, str, float, str]]:
        """Return (entity_id, name, shock_received, status) sorted by shock desc."""
        impacted = [
            (eid, self.entity_names.get(eid, eid),
             s.shock_received, s.status.value)
            for eid, s in self.final_states.items()
            if s.shock_received > 0
        ]
        return sorted(impacted, key=lambda x: x[2], reverse=True)[:n]

    def rank_affected_countries(self, n: int = 10) -> List[Tuple[str, float, int]]:
        """Return (country, peak_shock, entity_count) sorted by peak_shock desc."""
        country_data: Dict[str, List[float]] = {}
        for eid, state in self.final_states.items():
            if state.shock_received <= 0:
                continue
            country = self.entity_countries.get(eid, "unknown")
            country_data.setdefault(country, []).append(state.shock_received)
        result = [
            (c, max(shocks), len(shocks))
            for c, shocks in country_data.items()
        ]
        return sorted(result, key=lambda x: x[1], reverse=True)[:n]

    def status_breakdown(self) -> Dict[str, int]:
        counts: Dict[str, int] = {s.value: 0 for s in NodeStatus}
        for state in self.final_states.values():
            counts[state.status.value] += 1
        return counts

    # ------------------------------------------------------------------
    # Cascade Report
    # ------------------------------------------------------------------

    def cascade_report(self) -> str:
        W = 62
        sep = "=" * W
        thin = "-" * W
        lines = [
            "",
            sep,
            "  GECSP v1.0 — CASCADE REPORT",
            sep,
            "  ORIGIN EVENT",
            thin,
            f"  Name:      {self.event.name}",
            f"  Type:      {self.event.type.value.upper()}",
            f"  Origin:    {self.entity_names.get(self.event.origin_entity, self.event.origin_entity)}"
            f" / {self.event.origin_country}",
            f"  Magnitude: {self.event.magnitude:.1f} / 100",
            f"  Scope:     {self.event.scope:.1f} / 100",
            f"  Time:      {self.event.timestamp.strftime('%Y-%m-%d %H:%M')}",
            "",
            "  CASCADE METRICS",
            thin,
            f"  Total Affected:      {self.total_affected} entities",
            f"  Cascade Depth:       {self.cascade_depth} layers",
            f"  Peak Impact:         Step {self.peak_impact_step}",
            f"  Propagation Velocity:{self.propagation_velocity:.2f} entities/step",
            f"  System Fragility:    {self.system_fragility:.1f} / 100",
        ]

        ranked = self.rank_affected_entities(10)
        if ranked:
            lines += ["", "  IMPACTED ENTITIES (top 10 by shock)", thin]
            for i, (eid, name, shock, status) in enumerate(ranked, 1):
                country = self.entity_countries.get(eid, "?")
                lines.append(f"  {i:2}. {name:<28} shock:{shock:5.1f}  [{status.upper()}]  {country}")

        ranked_c = self.rank_affected_countries(10)
        if ranked_c:
            lines += ["", "  IMPACTED COUNTRIES (top 10)", thin]
            for country, peak, count in ranked_c:
                lines.append(f"  {country:<20} peak:{peak:5.1f}   entities:{count}")

        if self.timeline:
            lines += ["", "  PROPAGATION TIMELINE", thin]
            for step_data in self.timeline:
                t = step_data["step"]
                new_n = step_data["newly_affected_count"]
                total = step_data["total_affected"]
                lines.append(f"  Step {t:2}: +{new_n:3} newly affected  ({total:3} total impacted)")

        sb = self.status_breakdown()
        lines += [
            "",
            "  STATUS BREAKDOWN",
            thin,
            f"  Stable:   {sb.get('stable', 0):4}",
            f"  Stressed: {sb.get('stressed', 0):4}",
            f"  Critical: {sb.get('critical', 0):4}",
            f"  Failing:  {sb.get('failing', 0):4}",
            sep,
        ]
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "event":                self.event.to_dict(),
            "cascade_depth":        self.cascade_depth,
            "peak_impact_step":     self.peak_impact_step,
            "propagation_velocity": round(self.propagation_velocity, 4),
            "total_affected":       self.total_affected,
            "system_fragility":     round(self.system_fragility, 4),
            "final_states":         {eid: s.to_dict() for eid, s in self.final_states.items()},
            "timeline":             self.timeline,
            "entity_names":         self.entity_names,
            "entity_countries":     self.entity_countries,
        }
