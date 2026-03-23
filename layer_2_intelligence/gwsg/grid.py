"""
GWSG-1.0 — Global War Simulation Grid: NetworkX Graph + Simulation Loop
========================================================================

GWSGGrid   — NetworkX-backed world graph (nations = nodes, relations = edges)
SimulationLoop — 7-step tick engine that runs the simulation forward
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .models import (
    NodeProfile, EdgeRelationship, ActiveConflict, SimulationState,
    SimulationTick, CascadeEvent, HeatLevel, ConflictStage,
)
from .engine import (
    ConflictTriggerEngine, EscalationEngine, OutcomeEngine,
    AllianceCascadeEngine, PressurePointEngine,
    determine_initial_stage, label_conflict_type, STAGE_ORDER, STAGE_TO_LEVEL,
)

try:
    import networkx as nx
    _NX_AVAILABLE = True
except ImportError:
    nx = None
    _NX_AVAILABLE = False


# ============================================================================
# GWSG GRID — NetworkX World Graph
# ============================================================================

class GWSGGrid:
    """
    NetworkX-backed simulation grid.

    Nations are directed-graph nodes with NodeProfile data attached.
    Relationships are directed edges with EdgeRelationship data attached.
    SimulationState is kept in sync for engine access.
    """

    def __init__(self):
        if _NX_AVAILABLE:
            self.graph: Optional[object] = nx.DiGraph()
        else:
            self.graph = None  # Fallback: use state.edges dict only

        self.state = SimulationState()

    # ------------------------------------------------------------------
    # World building
    # ------------------------------------------------------------------

    def add_nation(self, node: NodeProfile) -> None:
        """Add a country node to the simulation grid."""
        self.state.add_node(node)
        if self.graph is not None:
            self.graph.add_node(
                node.country_name,
                wcr=node.wcr_score,
                stability=node.current_stability,
                heat=node.heat_level().value,
            )

    def add_relationship(self, edge: EdgeRelationship) -> None:
        """
        Add a directed relationship edge between two nations.

        Edges are stored bidirectionally so get_edge(a,b) == get_edge(b,a).
        """
        self.state.add_edge(edge)
        if self.graph is not None:
            self.graph.add_edge(
                edge.country_a,
                edge.country_b,
                tension=edge.tension_score,
                relation=edge.relation_type.value,
                proxy=edge.proxy_overlap,
            )

    def get_node(self, name: str) -> Optional[NodeProfile]:
        """Retrieve a nation node by name."""
        return self.state.nodes.get(name)

    def get_edge(self, country_a: str, country_b: str) -> Optional[EdgeRelationship]:
        """Retrieve edge (either direction)."""
        return self.state.get_edge(country_a, country_b)

    # ------------------------------------------------------------------
    # Analysis
    # ------------------------------------------------------------------

    def get_tension_hotspots(self, top_n: int = 10) -> List[Tuple[str, float]]:
        """
        Return top N nation pairs by raw tension score.

        Returns:
            List of (pair_key, tension_score) sorted descending
        """
        scored = []
        for key, edge in self.state.edges.items():
            scored.append((f"{edge.country_a} vs {edge.country_b}", edge.tension_score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_n]

    def get_heat_map(self) -> Dict[str, str]:
        """Return country → heat level string (green/yellow/red)."""
        return {
            name: node.heat_level().value
            for name, node in self.state.nodes.items()
        }

    def get_stability_map(self) -> Dict[str, float]:
        """Return country → current stability score."""
        return {name: node.current_stability for name, node in self.state.nodes.items()}

    def get_nx_graph(self):
        """Return raw NetworkX graph (None if networkx unavailable)."""
        return self.graph

    def nation_count(self) -> int:
        return len(self.state.nodes)

    def edge_count(self) -> int:
        return len(self.state.edges)

    def sync_graph_attributes(self) -> None:
        """Push updated stability/heat values back into networkx node attrs."""
        if self.graph is None:
            return
        for name, node in self.state.nodes.items():
            if self.graph.has_node(name):
                self.graph.nodes[name]["stability"] = node.current_stability
                self.graph.nodes[name]["heat"] = node.heat_level().value
                self.graph.nodes[name]["wcr"] = node.wcr_score


# ============================================================================
# SIMULATION LOOP — 7-Step Tick Engine
# ============================================================================

class SimulationLoop:
    """
    Runs the GWSG simulation tick-by-tick.

    Each tick:
      Step 1 — Advance state counter
      Step 2 — Scan all edges → TriggerResults
      Step 3 — Activate new conflicts (TS >= 60)
      Step 4 — Run EscalationEngine on all active conflicts
      Step 5 — Recalculate OutcomeEngine victory odds
      Step 6 — Run AllianceCascadeEngine + PressurePointEngine
      Step 7 — Apply stability deltas, update global map
    """

    def __init__(self, grid: GWSGGrid):
        self.grid = grid

        # Engines
        self.trigger_engine = ConflictTriggerEngine()
        self.escalation_engine = EscalationEngine()
        self.outcome_engine = OutcomeEngine()
        self.cascade_engine = AllianceCascadeEngine()
        self.pressure_engine = PressurePointEngine()

        # Late import to avoid circular dep
        from .agents import StrategicInsightAgent
        self.insight_agent = StrategicInsightAgent()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def tick(self) -> SimulationTick:
        """Advance the simulation by one tick and return state snapshot."""
        state = self.grid.state

        # ── STEP 1: Advance tick counter ─────────────────────────────────
        state.current_tick += 1
        tick_num = state.current_tick

        new_conflicts: List[str] = []
        resolved_conflicts: List[str] = []
        all_cascade_events: List[CascadeEvent] = []

        # ── STEP 2: Scan all pairs for trigger conditions ─────────────────
        trigger_results = []
        for a, b, edge in state.get_all_pairs():
            node_a = state.nodes.get(a)
            node_b = state.nodes.get(b)
            if node_a and node_b:
                result = self.trigger_engine.calculate_trigger_score(node_a, node_b, edge)
                trigger_results.append(result)

        # ── STEP 3: Activate new conflicts ────────────────────────────────
        active_pair_keys = set()
        for c in state.active_conflicts:
            active_pair_keys.add(f"{c.country_a}|{c.country_b}")
            active_pair_keys.add(f"{c.country_b}|{c.country_a}")

        for trig in trigger_results:
            if not trig.is_triggered:
                continue
            pk = f"{trig.country_a}|{trig.country_b}"
            if pk in active_pair_keys:
                continue  # Already active

            node_a = state.nodes.get(trig.country_a)
            node_b = state.nodes.get(trig.country_b)
            edge = state.get_edge(trig.country_a, trig.country_b)
            if not (node_a and node_b and edge):
                continue

            initial_stage = determine_initial_stage(trig.trigger_score)
            outcome = self.outcome_engine.calculate_victory_probability(node_a, node_b, edge)

            conflict = ActiveConflict(
                country_a=trig.country_a,
                country_b=trig.country_b,
                conflict_type=label_conflict_type(trig.trigger_score),
                trigger_score=trig.trigger_score,
                escalation_level=STAGE_TO_LEVEL[initial_stage],
                current_stage=initial_stage,
                victory_odds=outcome.to_dict(),
                started_tick=tick_num,
            )
            state.active_conflicts.append(conflict)
            new_conflicts.append(conflict.pair)
            active_pair_keys.add(pk)
            active_pair_keys.add(f"{trig.country_b}|{trig.country_a}")

        # ── STEP 4: Escalation engine pass ───────────────────────────────
        for conflict in state.active_conflicts:
            node_a = state.nodes.get(conflict.country_a)
            node_b = state.nodes.get(conflict.country_b)
            edge = state.get_edge(conflict.country_a, conflict.country_b)
            if not (node_a and node_b and edge):
                continue

            esc = self.escalation_engine.calculate_escalation(conflict, node_a, node_b, edge)
            if esc.can_escalate and esc.next_stage:
                conflict.current_stage = esc.next_stage
                conflict.escalation_level = STAGE_TO_LEVEL[esc.next_stage]

            conflict.duration_ticks += 1

        # ── STEP 5: Recalculate victory odds ─────────────────────────────
        for conflict in state.active_conflicts:
            node_a = state.nodes.get(conflict.country_a)
            node_b = state.nodes.get(conflict.country_b)
            edge = state.get_edge(conflict.country_a, conflict.country_b)
            if not (node_a and node_b and edge):
                continue

            outcome = self.outcome_engine.calculate_victory_probability(
                node_a, node_b, edge,
                cascade_events=conflict.cascade_events,
            )
            conflict.victory_odds = outcome.to_dict()

        # ── STEP 6: Alliance cascade + pressure point passes ─────────────
        for conflict in state.active_conflicts:
            cascade = self.cascade_engine.find_cascade(
                conflict, state.nodes, state.edges
            )
            conflict.cascade_events = cascade
            all_cascade_events.extend(cascade)

        # Pressure point: apply destabilization for hostile pairs
        for edge in state.edges.values():
            if not edge.is_hostile():
                continue
            attacker = state.nodes.get(edge.country_a)
            target = state.nodes.get(edge.country_b)
            if attacker and target:
                result = self.pressure_engine.calculate_destabilization_impact(
                    attacker, target, edge
                )
                # Apply a small fraction of DI each tick (max -3/tick from pressure)
                delta = -(result.destabilization_impact / 100.0) * 3.0
                target.apply_stability_delta(delta)

        # ── STEP 7: Update stability for combatants; recalculate global ───
        combatant_names = set()
        for conflict in state.active_conflicts:
            combatant_names.add(conflict.country_a)
            combatant_names.add(conflict.country_b)

        for name in combatant_names:
            node = state.nodes.get(name)
            if node:
                # Active conflict drains stability each tick
                node.apply_stability_delta(-2.0)

        state.recalculate_global_stability()

        # Sync NetworkX attributes
        self.grid.sync_graph_attributes()

        # ── Build SimulationTick snapshot ─────────────────────────────────
        stability_map = {n: nd.current_stability for n, nd in state.nodes.items()}
        heat_map = {n: nd.heat_level() for n, nd in state.nodes.items()}
        insights = self.insight_agent.generate_insights(state)

        sim_tick = SimulationTick(
            tick=tick_num,
            active_conflicts=list(state.active_conflicts),
            stability_map=stability_map,
            heat_map=heat_map,
            insights=insights,
            cascade_events=all_cascade_events,
            new_conflicts=new_conflicts,
            resolved_conflicts=resolved_conflicts,
            global_stability=state.global_stability,
        )
        state.history.append(sim_tick)
        return sim_tick

    def run(self, n_ticks: int) -> List[SimulationTick]:
        """Run N ticks and return list of tick snapshots."""
        ticks = []
        for _ in range(n_ticks):
            ticks.append(self.tick())
        return ticks

    # ------------------------------------------------------------------
    # Output views
    # ------------------------------------------------------------------

    def get_heat_map(self) -> Dict[str, str]:
        return self.grid.get_heat_map()

    def get_conflict_panel(self) -> List[dict]:
        return [c.to_dict() for c in self.grid.state.active_conflicts]

    def get_cascade_view(self) -> List[dict]:
        events = []
        for conflict in self.grid.state.active_conflicts:
            for evt in conflict.cascade_events:
                events.append({
                    "origin": evt.origin_conflict,
                    "triggered_nation": evt.triggered_nation,
                    "involvement": evt.involvement_type,
                    "ally_of": evt.ally_of,
                    "depth": evt.cascade_depth,
                    "force_level": round(evt.force_level, 1),
                })
        return events

    def get_strategic_insights(self) -> List[str]:
        return self.insight_agent.generate_insights(self.grid.state)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _determine_stage(self, trigger_score: float) -> ConflictStage:
        return determine_initial_stage(trigger_score)

    def _label_conflict(self, trigger_score: float) -> str:
        return label_conflict_type(trigger_score)

    def _stage_to_level(self, stage: ConflictStage) -> int:
        return STAGE_TO_LEVEL.get(stage, 1)
