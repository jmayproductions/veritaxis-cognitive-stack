"""
GECSP v1.0 — Agent Layer
=========================
Eight agents that together drive the full cascade analysis pipeline:

  EventIngestAgent  — raw dict → validated Event objects
  ExposureAgent     — pre-compute entity exposures via BFS through TPINS graph
  DependencyAgent   — inject UNPS economic/supply data into engine
  PropagationAgent  — run cascade simulation, return CascadeResult
  ImpactAgent       — compute SIS and classify node status post-cascade
  FragilityAgent    — rank entities by Systemic Fragility Score (SFS)
  ScenarioAgent     — sweep magnitude / origin, compare outcomes
  InsightAgent      — generate human-readable cascade report + key findings
"""

from __future__ import annotations

import copy
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

from .models import (
    CascadeResult,
    DomainType,
    Event,
    EventType,
    ImpactState,
    NodeStatus,
)
from .engine import PropagationEngine

if TYPE_CHECKING:
    from layer_2_intelligence.tpins.graph import TPINSGraph


# ---------------------------------------------------------------------------
# Scenario dataclass (used by ScenarioAgent)
# ---------------------------------------------------------------------------

@dataclass
class Scenario:
    """A single scenario run with its full CascadeResult."""
    label:  str
    event:  Event
    result: CascadeResult

    def to_dict(self) -> dict:
        return {
            "label":                self.label,
            "event_name":           self.event.name,
            "magnitude":            self.event.magnitude,
            "origin_entity":        self.event.origin_entity,
            "total_affected":       self.result.total_affected,
            "cascade_depth":        self.result.cascade_depth,
            "propagation_velocity": round(self.result.propagation_velocity, 3),
            "peak_impact_step":     self.result.peak_impact_step,
            "system_fragility":     round(self.result.system_fragility, 2),
        }


# ---------------------------------------------------------------------------
# EventIngestAgent
# ---------------------------------------------------------------------------

class EventIngestAgent:
    """
    Converts raw event records (dicts) into typed Event objects.

    Required dict keys: name, type, origin_entity, origin_country
    Optional:  magnitude, scope, duration, affected_domains, description,
               metadata, id, timestamp
    """

    def __init__(self) -> None:
        self._errors: List[str] = []

    def ingest(self, record: Dict[str, Any]) -> Event:
        """Parse a single event record. Raises ValueError on bad input."""
        name = record.get("name", "")
        if not name:
            raise ValueError("Event record missing 'name'")

        raw_type = record.get("type", "financial")
        try:
            event_type = EventType(raw_type.lower())
        except ValueError:
            raise ValueError(f"Unknown event type: {raw_type!r}")

        origin_entity  = record.get("origin_entity", "")
        origin_country = record.get("origin_country", "")
        if not origin_entity:
            raise ValueError(f"Event '{name}' missing 'origin_entity'")

        raw_ts = record.get("timestamp")
        timestamp = (
            datetime.fromisoformat(raw_ts) if isinstance(raw_ts, str)
            else (raw_ts if isinstance(raw_ts, datetime) else datetime.utcnow())
        )

        raw_domains = record.get("affected_domains", [])
        domains: List[DomainType] = []
        for d in raw_domains:
            try:
                domains.append(DomainType(d.lower()))
            except ValueError:
                self._errors.append(f"Unknown domain '{d}' — skipped")

        event = Event(
            id=record.get("id", str(uuid.uuid4())),
            name=name,
            type=event_type,
            origin_entity=origin_entity,
            origin_country=origin_country,
            timestamp=timestamp,
            magnitude=float(record.get("magnitude", 50.0)),
            scope=float(record.get("scope", 50.0)),
            duration=float(record.get("duration", 10.0)),
            affected_domains=domains,
            description=record.get("description", ""),
            metadata=record.get("metadata", {}),
        )
        return event

    def ingest_batch(self, records: List[Dict[str, Any]]) -> List[Event]:
        """Parse multiple records, collecting errors on failures."""
        events = []
        for i, rec in enumerate(records):
            try:
                events.append(self.ingest(rec))
            except ValueError as exc:
                self._errors.append(f"Record {i}: {exc}")
        return events

    @property
    def errors(self) -> List[str]:
        return list(self._errors)


# ---------------------------------------------------------------------------
# ExposureAgent
# ---------------------------------------------------------------------------

class ExposureAgent:
    """
    Pre-computes entity exposures for a given event via BFS through
    the TPINS cascade topology.

    Injects exposures into the engine's base states so they are available
    for subsequent SFS and fragility computations.
    """

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine

    def compute(self, event: Event) -> Dict[str, float]:
        """
        BFS from event.origin_entity → exposure for every reachable entity.
        Updates engine's base_states in-place.
        Returns exposure dict {entity_id → 0-1}.
        """
        exposures = self._engine.compute_exposures(event)
        for eid, exp in exposures.items():
            if eid in self._engine._base_states:
                self._engine._base_states[eid].exposure = max(
                    self._engine._base_states[eid].exposure, exp
                )
        return exposures

    def report(self, exposures: Dict[str, float], top_n: int = 10) -> str:
        """Format top-N exposure report."""
        ranked = sorted(exposures.items(), key=lambda x: x[1], reverse=True)[:top_n]
        graph  = self._engine._graph
        lines  = ["Exposure Report (top {:d}):".format(top_n)]
        for eid, exp in ranked:
            ent  = graph._entities.get(eid)
            name = ent.name if ent else eid
            lines.append(f"  {name:<35} exposure: {exp:.4f}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# DependencyAgent
# ---------------------------------------------------------------------------

class DependencyAgent:
    """
    Injects economic dependency and resilience data from UNPS into the engine.

    Can also accept a raw dict map: {entity_id: {"dependency": float, "resilience": float}}.
    """

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine

    def load_from_entity_map(
        self, entity_map: Dict[str, Dict[str, float]]
    ) -> int:
        """
        Load {entity_id: {"dependency": float, "resilience": float}}.
        Returns number of entities updated.
        """
        valid: Dict[str, Dict[str, float]] = {}
        for eid, data in entity_map.items():
            if "dependency" in data or "resilience" in data:
                valid[eid] = {
                    "dependency": float(data.get("dependency", 0.5)),
                    "resilience": float(data.get("resilience", 0.5)),
                }
        self._engine.load_unps(valid)
        return len(valid)

    def load_from_unps_profiles(self, profiles: Any) -> None:
        """
        Load from UNPS NationProfile objects keyed by country name.
        Delegates to engine.load_unps_profiles().
        """
        self._engine.load_unps_profiles(profiles)

    def summary(self) -> str:
        """Show entities with high dependency after loading."""
        high = [
            (eid, d["dependency"])
            for eid, d in self._engine._unps_data.items()
            if d.get("dependency", 0) > 0.6
        ]
        high.sort(key=lambda x: x[1], reverse=True)
        lines = [f"DependencyAgent — {len(self._engine._unps_data)} entities loaded"]
        for eid, dep in high[:10]:
            ent  = self._engine._graph._entities.get(eid)
            name = ent.name if ent else eid
            lines.append(f"  {name:<35} dependency: {dep:.3f}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# PropagationAgent
# ---------------------------------------------------------------------------

class PropagationAgent:
    """Runs the full cascade simulation for a given event."""

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine
        self._last_result: Optional[CascadeResult] = None

    def run(
        self,
        event:            Event,
        time_steps:       int   = 10,
        impact_threshold: float = 2.0,
        pp_threshold:     float = 0.04,
    ) -> CascadeResult:
        result = self._engine.propagate_event(
            event=event,
            time_steps=time_steps,
            impact_threshold=impact_threshold,
            pp_threshold=pp_threshold,
        )
        self._last_result = result
        return result

    @property
    def last_result(self) -> Optional[CascadeResult]:
        return self._last_result


# ---------------------------------------------------------------------------
# ImpactAgent
# ---------------------------------------------------------------------------

class ImpactAgent:
    """
    Post-cascade analysis: computes SIS for each affected entity and
    produces a structured impact report.
    """

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine

    def analyze(
        self, result: CascadeResult, impact_threshold: float = 2.0
    ) -> Dict[str, Any]:
        """
        Returns structured impact data:
        {
            "affected_entities": [{id, name, sis, shock, status, country}],
            "status_breakdown":  {stable, stressed, critical, failing},
            "peak_impact_step":  int,
            "total_affected":    int,
        }
        """
        event = result.event
        affected = []
        for eid, state in result.final_states.items():
            if state.shock_received < impact_threshold:
                continue
            sis = state.compute_sis(event.magnitude)
            affected.append({
                "entity_id": eid,
                "name":      result.entity_names.get(eid, eid),
                "country":   result.entity_countries.get(eid, "?"),
                "sis":       round(sis, 3),
                "shock":     round(state.shock_received, 3),
                "status":    state.status.value,
            })

        affected.sort(key=lambda x: x["shock"], reverse=True)

        return {
            "event_name":       event.name,
            "affected_entities": affected,
            "status_breakdown":  result.status_breakdown(),
            "peak_impact_step":  result.peak_impact_step,
            "total_affected":    result.total_affected,
        }

    def format_report(self, analysis: Dict[str, Any]) -> str:
        lines = [
            f"ImpactAgent Report — {analysis['event_name']}",
            f"  Total affected: {analysis['total_affected']}",
            f"  Peak impact step: {analysis['peak_impact_step']}",
            "",
            "  Affected entities (by shock):",
        ]
        for e in analysis["affected_entities"][:15]:
            lines.append(
                f"    {e['name']:<30} SIS:{e['sis']:5.1f}  shock:{e['shock']:5.1f}  [{e['status'].upper()}]"
            )
        sb = analysis["status_breakdown"]
        lines += [
            "",
            f"  Stable:{sb.get('stable',0)}  Stressed:{sb.get('stressed',0)}"
            f"  Critical:{sb.get('critical',0)}  Failing:{sb.get('failing',0)}",
        ]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# FragilityAgent
# ---------------------------------------------------------------------------

class FragilityAgent:
    """Identifies and ranks entities by Systemic Fragility Score (SFS)."""

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine

    def find_weak_nodes(self, threshold: float = 40.0) -> List[Tuple[str, str, float]]:
        """
        Return [(entity_id, name, sfs)] above threshold, sorted desc.
        """
        raw = self._engine.get_fragile_entities(threshold)
        result = []
        for eid, sfs in raw:
            ent  = self._engine._graph._entities.get(eid)
            name = ent.name if ent else eid
            result.append((eid, name, sfs))
        return result

    def format_report(self, threshold: float = 40.0) -> str:
        nodes = self.find_weak_nodes(threshold)
        lines = [f"FragilityAgent — entities with SFS ≥ {threshold}:"]
        if not nodes:
            lines.append("  (none found above threshold)")
        for eid, name, sfs in nodes[:20]:
            ent     = self._engine._graph._entities.get(eid)
            country = ent.country if ent else "?"
            lines.append(f"  {name:<35} SFS: {sfs:5.1f}  [{country}]")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# ScenarioAgent
# ---------------------------------------------------------------------------

class ScenarioAgent:
    """
    Runs multiple cascade simulations varying event parameters and
    compares outcomes.
    """

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine

    def run_magnitude_sweep(
        self,
        base_event:       Event,
        magnitudes:       List[float] = (25.0, 50.0, 75.0, 100.0),
        time_steps:       int         = 10,
        impact_threshold: float       = 2.0,
    ) -> List[Scenario]:
        """Run same event at different magnitudes, return list of Scenarios."""
        scenarios = []
        for mag in magnitudes:
            ev = copy.copy(base_event)
            ev.magnitude = float(mag)
            ev.id        = str(uuid.uuid4())  # unique id per run
            result = self._engine.propagate_event(
                ev, time_steps=time_steps, impact_threshold=impact_threshold
            )
            scenarios.append(Scenario(label=f"mag_{int(mag)}", event=ev, result=result))
        return scenarios

    def run_origin_sweep(
        self,
        base_event:        Event,
        alternative_origins: List[str],
        time_steps:        int   = 10,
        impact_threshold:  float = 2.0,
    ) -> List[Scenario]:
        """Run same event from different origin entity IDs."""
        scenarios = []
        for origin_id in alternative_origins:
            ev = copy.copy(base_event)
            ev.origin_entity = origin_id
            ev.id            = str(uuid.uuid4())
            result = self._engine.propagate_event(
                ev, time_steps=time_steps, impact_threshold=impact_threshold
            )
            name = self._engine._graph._entities.get(origin_id)
            label = f"origin_{name.name if name else origin_id}"
            scenarios.append(Scenario(label=label, event=ev, result=result))
        return scenarios

    def comparison_table(self, scenarios: List[Scenario]) -> str:
        """Format a comparison table across scenarios."""
        header = f"{'Scenario':<20} {'Magnitude':>9} {'Affected':>8} {'Depth':>5} {'Vel':>6} {'SFS':>6}"
        sep    = "-" * len(header)
        lines  = ["\nScenario Comparison", sep, header, sep]
        for sc in scenarios:
            r = sc.result
            lines.append(
                f"{sc.label:<20} {sc.event.magnitude:>9.1f} {r.total_affected:>8}"
                f" {r.cascade_depth:>5} {r.propagation_velocity:>6.2f} {r.system_fragility:>6.1f}"
            )
        lines.append(sep)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# InsightAgent
# ---------------------------------------------------------------------------

class InsightAgent:
    """
    Produces the full cascade report and synthesises key findings:
    - Who gets hit and how hard
    - How fast the shock spreads
    - Which countries bear the brunt
    - Whether the system will recover
    """

    def __init__(self, engine: PropagationEngine) -> None:
        self._engine = engine

    def generate_report(self, result: CascadeResult) -> str:
        """Full formatted cascade report from a CascadeResult."""
        return result.cascade_report()

    def key_findings(self, result: CascadeResult, top_n: int = 5) -> str:
        """
        Three-paragraph summary:
        1. Origin + severity
        2. Top victims + cascade speed
        3. Recovery outlook
        """
        event   = result.event
        top_ent = result.rank_affected_entities(top_n)
        top_ctr = result.rank_affected_countries(3)

        # Severity label
        if event.magnitude >= 75:
            severity = "catastrophic"
        elif event.magnitude >= 50:
            severity = "severe"
        elif event.magnitude >= 25:
            severity = "moderate"
        else:
            severity = "minor"

        worst_names = ", ".join(
            result.entity_names.get(eid, eid) for eid, *_ in top_ent[:3]
        ) or "none"
        worst_countries = ", ".join(c for c, *_ in top_ctr) or "none"

        avg_shock = (
            sum(s.shock_received for s in result.final_states.values()) /
            max(len(result.final_states), 1)
        )
        recovery_hint = (
            "rapid" if avg_shock < 20
            else "prolonged" if avg_shock > 60
            else "moderate"
        )

        findings = [
            f"ORIGIN: A {severity} {event.type.value} shock originating from "
            f"{result.entity_names.get(event.origin_entity, event.origin_entity)}"
            f" ({event.origin_country}) at magnitude {event.magnitude:.0f}/100.",

            f"SPREAD: {result.total_affected} entities impacted across "
            f"{len(set(result.entity_countries.values()))} countries over "
            f"{result.cascade_depth} cascade layers "
            f"(velocity {result.propagation_velocity:.2f} entities/step). "
            f"Hardest hit: {worst_names}. "
            f"Worst-affected countries: {worst_countries}.",

            f"RECOVERY: Average system shock {avg_shock:.1f}/100. "
            f"Recovery trajectory is expected to be {recovery_hint} "
            f"(system fragility index: {result.system_fragility:.1f}/100).",
        ]
        return "\n\n".join(findings)
