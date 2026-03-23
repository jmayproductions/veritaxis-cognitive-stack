"""
GWSG-1.0 — Global War Simulation Grid: Analysis Agents
=======================================================

Agents wrap the simulation engines to provide human-readable analysis:
  - TriggerAnalystAgent   — Scan all edges for trigger conditions
  - EscalationMonitorAgent — Track escalation across active conflicts
  - StrategicInsightAgent  — Generate narrative insight feed
  - GWSGOrchestrator       — Coordinate full simulation analysis
"""

from typing import Dict, List, Optional

from .models import (
    NodeProfile, EdgeRelationship, ActiveConflict, SimulationState,
    TriggerResult, EscalationResult, HeatLevel,
)
from .engine import (
    ConflictTriggerEngine, EscalationEngine, OutcomeEngine,
    AllianceCascadeEngine, PressurePointEngine,
)


# ============================================================================
# TRIGGER ANALYST AGENT
# ============================================================================

class TriggerAnalystAgent:
    """
    Scans all nation pairs and identifies conflict trigger conditions.
    
    Generates ranked hotspot list — highest TS pairs first.
    """

    def __init__(self, engine: Optional[ConflictTriggerEngine] = None):
        self.engine = engine or ConflictTriggerEngine()

    def scan_all_pairs(
        self,
        nodes: Dict[str, NodeProfile],
        edges: Dict[str, EdgeRelationship],
    ) -> List[TriggerResult]:
        """
        Evaluate all country pairs for trigger conditions.

        Returns:
            Sorted list of TriggerResults (highest TS first)
        """
        results = []
        seen = set()

        for edge in edges.values():
            pair_key = tuple(sorted([edge.country_a, edge.country_b]))
            if pair_key in seen:
                continue
            seen.add(pair_key)

            node_a = nodes.get(edge.country_a)
            node_b = nodes.get(edge.country_b)
            if not (node_a and node_b):
                continue

            result = self.engine.calculate_trigger_score(node_a, node_b, edge)
            results.append(result)

        results.sort(key=lambda r: r.trigger_score, reverse=True)
        return results

    def get_hotspots(
        self,
        nodes: Dict[str, NodeProfile],
        edges: Dict[str, EdgeRelationship],
        top_n: int = 10,
    ) -> List[TriggerResult]:
        """Return top N highest trigger score pairs."""
        all_results = self.scan_all_pairs(nodes, edges)
        return all_results[:top_n]

    def get_triggered(
        self,
        nodes: Dict[str, NodeProfile],
        edges: Dict[str, EdgeRelationship],
    ) -> List[TriggerResult]:
        """Return only pairs where conflict has been triggered (TS >= 60)."""
        return [r for r in self.scan_all_pairs(nodes, edges) if r.is_triggered]

    def generate_report(
        self,
        nodes: Dict[str, NodeProfile],
        edges: Dict[str, EdgeRelationship],
        top_n: int = 5,
    ) -> str:
        """Generate trigger analysis report."""
        hotspots = self.get_hotspots(nodes, edges, top_n=top_n)

        report = "TRIGGER ANALYST REPORT\n"
        report += "=" * 60 + "\n\n"
        report += f"Pairs evaluated: {len(list(edges.values()))}\n"
        triggered = [r for r in hotspots if r.is_triggered]
        report += f"Conflicts triggered (TS ≥ 60): {len(triggered)}\n\n"

        report += f"TOP {top_n} HOTSPOTS:\n"
        report += "-" * 60 + "\n"
        for r in hotspots:
            status = "🔴" if r.trigger_score >= 80 else ("🟡" if r.trigger_score >= 60 else "🟢")
            report += f"  {status} {r.describe()}\n"
            report += f"      Tension: {r.tension_contribution:.1f} | "
            report += f"Ideology: {r.ideological_contribution:.1f} | "
            report += f"WCR Gap: {r.wcr_imbalance_contribution:.1f}\n"

        return report


# ============================================================================
# ESCALATION MONITOR AGENT
# ============================================================================

class EscalationMonitorAgent:
    """
    Tracks escalation trajectory across all active conflicts.
    
    Flags conflicts about to jump stages.
    """

    def __init__(self, engine: Optional[EscalationEngine] = None):
        self.engine = engine or EscalationEngine()

    def evaluate_all_conflicts(
        self,
        active_conflicts: List[ActiveConflict],
        nodes: Dict[str, NodeProfile],
        edges: Dict[str, EdgeRelationship],
    ) -> List[EscalationResult]:
        """
        Evaluate escalation risk for all active conflicts.

        Returns:
            Sorted list of EscalationResults (highest ER first)
        """
        results = []

        for conflict in active_conflicts:
            node_a = nodes.get(conflict.country_a)
            node_b = nodes.get(conflict.country_b)
            edge = (edges.get(f"{conflict.country_a}|{conflict.country_b}")
                    or edges.get(f"{conflict.country_b}|{conflict.country_a}"))

            if not (node_a and node_b and edge):
                continue

            result = self.engine.calculate_escalation(conflict, node_a, node_b, edge)
            results.append(result)

        results.sort(key=lambda r: r.escalation_rate, reverse=True)
        return results

    def generate_report(
        self,
        active_conflicts: List[ActiveConflict],
        nodes: Dict[str, NodeProfile],
        edges: Dict[str, EdgeRelationship],
    ) -> str:
        """Generate escalation monitoring report."""
        results = self.evaluate_all_conflicts(active_conflicts, nodes, edges)

        report = "ESCALATION MONITOR REPORT\n"
        report += "=" * 60 + "\n\n"
        report += f"Active conflicts tracked: {len(active_conflicts)}\n"
        critical = [r for r in results if r.can_escalate]
        report += f"Conflicts at escalation risk: {len(critical)}\n\n"

        for r in results:
            flag = "⚠️ ESCALATING" if r.can_escalate else "  Stable"
            report += f"  {flag}: {r.conflict_pair}\n"
            report += f"    ER={r.escalation_rate:.1f} | {r.describe()}\n"
            report += f"    Aggression: {r.aggression_contribution:.1f} | "
            report += f"WCR: {r.wcr_contribution:.1f} | "
            report += f"Eco Brake: -{r.economic_dampener:.1f}\n"

        return report


# ============================================================================
# STRATEGIC INSIGHT AGENT
# ============================================================================

class StrategicInsightAgent:
    """
    Generates the strategic insight feed — human-readable intelligence.

    Examples:
      "High WCR imbalance detected between USA and Iran → escalation likely"
      "Proxy saturation increasing in Middle East"
      "Economic interdependence dampening USA-China escalation"
    """

    def generate_insights(self, state: SimulationState) -> List[str]:
        """Generate strategic insights from current simulation state."""
        insights = []
        nodes = state.nodes
        edges = state.edges

        # Insight 1: WCR imbalances
        for edge in edges.values():
            node_a = nodes.get(edge.country_a)
            node_b = nodes.get(edge.country_b)
            if not (node_a and node_b):
                continue
            wcr_diff = abs(node_a.wcr_score - node_b.wcr_score)
            if wcr_diff > 30 and edge.is_hostile():
                stronger = node_a if node_a.wcr_score > node_b.wcr_score else node_b
                weaker = node_b if stronger == node_a else node_a
                insights.append(
                    f"WCR imbalance ({wcr_diff:.0f} gap): {stronger.country_name} "
                    f"outclasses {weaker.country_name} → escalation risk elevated"
                )

        # Insight 2: Proxy saturation
        proxy_by_region: Dict[str, int] = {}
        for conflict in state.active_conflicts:
            region = self._infer_region(conflict.country_a)
            proxy_by_region[region] = proxy_by_region.get(region, 0) + 1
            for event in conflict.cascade_events:
                if event.involvement_type == "proxy":
                    proxy_by_region[region] = proxy_by_region.get(region, 0) + 1
        for region, count in proxy_by_region.items():
            if count >= 3:
                insights.append(f"Proxy saturation increasing in {region} ({count} proxy events)")

        # Insight 3: Economic interdependence dampeners
        for edge in edges.values():
            if edge.economic_dependency > 70 and edge.is_hostile():
                insights.append(
                    f"High economic interdependence ({edge.economic_dependency:.0f}) "
                    f"dampening {edge.country_a}-{edge.country_b} escalation"
                )

        # Insight 4: Nuclear standoff warnings
        for edge in edges.values():
            if edge.has_nuclear_standoff and edge.tension_score > 75:
                insights.append(
                    f"⚠️ NUCLEAR STANDOFF: {edge.country_a} vs {edge.country_b} "
                    f"(tension={edge.tension_score:.0f}) — MAD logic may fail"
                )

        # Insight 5: Unstable states
        for name, node in nodes.items():
            if node.current_stability < 30:
                insights.append(
                    f"⚠️ FRAGILE STATE: {name} stability critical "
                    f"({node.current_stability:.0f}/100) — collapse risk"
                )

        # Insight 6: Alliance cascade warnings
        total_cascade = sum(len(c.cascade_events) for c in state.active_conflicts)
        if total_cascade >= 5:
            insights.append(
                f"🔴 CASCADE ALERT: {total_cascade} nations pulled into active conflicts "
                f"— regional war expanding"
            )

        # Insight 7: Global stability
        if state.global_stability < 40:
            insights.append(
                f"🌍 GLOBAL INSTABILITY: Average stability {state.global_stability:.0f}/100 "
                f"— world order under severe pressure"
            )

        if not insights:
            insights.append("Global situation stable. No critical triggers detected.")

        return insights

    def _infer_region(self, country_name: str) -> str:
        """Simple region inference from known country names."""
        region_map = {
            "usa": "North America", "canada": "North America", "mexico": "North America",
            "china": "East Asia", "japan": "East Asia", "taiwan": "East Asia",
            "north korea": "East Asia", "south korea": "East Asia",
            "russia": "Eurasia", "ukraine": "Eurasia", "belarus": "Eurasia",
            "israel": "Middle East", "iran": "Middle East", "saudi arabia": "Middle East",
            "turkey": "Middle East",
            "germany": "Europe", "france": "Europe", "uk": "Europe",
            "india": "South Asia", "pakistan": "South Asia",
        }
        return region_map.get(country_name.lower(), "Global")


# ============================================================================
# GWSG ORCHESTRATOR
# ============================================================================

class GWSGOrchestrator:
    """
    Coordinates all analysis agents for full GWSG analysis.

    Provides:
      - Full trigger scan across all nodes/edges
      - Cascade analysis for active conflicts
      - Outcome probability for any pair
      - Strategic insight feed
    """

    def __init__(self):
        self.trigger_engine = ConflictTriggerEngine()
        self.escalation_engine = EscalationEngine()
        self.outcome_engine = OutcomeEngine()
        self.cascade_engine = AllianceCascadeEngine()
        self.pressure_engine = PressurePointEngine()

        self.trigger_analyst = TriggerAnalystAgent(self.trigger_engine)
        self.escalation_monitor = EscalationMonitorAgent(self.escalation_engine)
        self.insight_agent = StrategicInsightAgent()

    def full_situation_report(self, state: SimulationState) -> str:
        """
        Generate complete situation report from current state.

        Returns:
            Multi-section intelligence report as string
        """
        report = "=" * 70 + "\n"
        report += f"GWSG GLOBAL SITUATION REPORT — TICK {state.current_tick}\n"
        report += "=" * 70 + "\n\n"

        report += f"Nations in simulation: {len(state.nodes)}\n"
        report += f"Active conflicts:      {len(state.active_conflicts)}\n"
        report += f"Global stability:      {state.global_stability:.1f}/100\n\n"

        # Heat map
        report += "GLOBAL HEAT MAP:\n"
        report += "-" * 60 + "\n"
        for name, node in state.nodes.items():
            heat = node.heat_level()
            symbol = {"green": "🟢", "yellow": "🟡", "red": "🔴"}.get(heat.value, "⚪")
            report += f"  {symbol} {name}: Stability {node.current_stability:.0f} | WCR {node.wcr_score:.0f}\n"
        report += "\n"

        # Trigger scan
        report += self.trigger_analyst.generate_report(state.nodes, state.edges)
        report += "\n"

        # Active conflicts
        if state.active_conflicts:
            report += "ACTIVE CONFLICT PANEL:\n"
            report += "-" * 60 + "\n"
            for conflict in state.active_conflicts:
                report += f"\n  📍 {conflict.pair}\n"
                report += f"     Type:     {conflict.conflict_type}\n"
                report += f"     Stage:    {conflict.current_stage.value}\n"
                report += f"     Trigger:  {conflict.trigger_score:.1f}/100\n"
                odds = conflict.victory_odds
                for k, v in odds.items():
                    report += f"     {k}: {v:.0f}%\n"
                if conflict.cascade_events:
                    report += f"     Cascade:  {len(conflict.cascade_events)} nations involved\n"
            report += "\n"

        # Strategic insights
        insights = self.insight_agent.generate_insights(state)
        report += "STRATEGIC INTELLIGENCE FEED:\n"
        report += "-" * 60 + "\n"
        for insight in insights:
            report += f"  • {insight}\n"

        return report

    def analyze_pair(
        self,
        country_a: str,
        country_b: str,
        state: SimulationState,
    ) -> str:
        """Deep analysis of a specific nation pair."""
        node_a = state.nodes.get(country_a)
        node_b = state.nodes.get(country_b)
        edge = state.get_edge(country_a, country_b)

        if not (node_a and node_b and edge):
            return f"Insufficient data for {country_a} vs {country_b}"

        trigger = self.trigger_engine.calculate_trigger_score(node_a, node_b, edge)
        outcome = self.outcome_engine.calculate_victory_probability(node_a, node_b, edge)

        report = f"PAIR ANALYSIS: {country_a} vs {country_b}\n"
        report += "=" * 60 + "\n\n"
        report += f"Trigger Score:    {trigger.trigger_score:.1f}/100 ({trigger.label()})\n"
        report += f"Tension:          {edge.tension_score:.0f}\n"
        report += f"Relation:         {edge.relation_type.value}\n"
        report += f"Proxy Overlap:    {'YES' if edge.proxy_overlap else 'NO'}\n"
        report += f"Treaty Binding:   {'YES' if edge.treaty_binding else 'NO'}\n\n"
        report += f"Victory Odds:\n"
        for k, v in outcome.to_dict().items():
            report += f"  {k}: {v:.0f}%\n"
        report += f"Dominant Factor:  {outcome.dominant_factor}\n"
        report += f"Geo Advantage:    {outcome.geographic_advantage}\n"

        return report
