"""
GWSG-1.0 — Global War Simulation Grid: 5 Core Simulation Engines
=================================================================

ENGINE 1: ConflictTriggerEngine
    TS = (Tension × 0.30) + (Resource × 0.20) + (Ideology × 0.15)
       + (WCR Imbalance × 0.20) + (Instability × 0.15)

ENGINE 2: EscalationEngine
    ER = (Aggression × 0.30) + (WCR Confidence × 0.25)
       + (Ally Involvement × 0.20) - (Economic Interdependence × 0.25)

ENGINE 3: OutcomeEngine
    VS = (WCR × 0.30) + (Military × 0.25) + (Geography × 0.20)
       + (Allied Support × 0.15) + (Sustainability × 0.10)

ENGINE 4: AllianceCascadeEngine
    AS > 80 → auto-involvement
    treaty  → forced involvement
    proxy_overlap → indirect involvement

ENGINE 5: PressurePointEngine
    DI = (Severity × 0.40) + (Proxy Reach × 0.30) + (Narrative × 0.30)
"""

from typing import Dict, List, Optional

from .models import (
    NodeProfile, EdgeRelationship, ActiveConflict, CascadeEvent,
    TriggerResult, EscalationResult, OutcomeProbability, DestabilizationResult,
    ConflictStage, RelationType, StabilityStatus,
)

# Escalation stage ordering
STAGE_ORDER = [
    ConflictStage.NARRATIVE_WAR,
    ConflictStage.ECONOMIC_WAR,
    ConflictStage.PROXY_CONFLICT,
    ConflictStage.LIMITED_DIRECT,
    ConflictStage.FULL_WAR,
]

STAGE_TO_LEVEL = {s: i + 1 for i, s in enumerate(STAGE_ORDER)}


# ============================================================================
# ENGINE 1: CONFLICT TRIGGER DETECTOR
# ============================================================================

class ConflictTriggerEngine:
    """
    Detects when conflict between two nations is likely to ignite.

    Trigger Thresholds:
        TS < 40  → Stable
        40-60    → Cold conflict
        60-80    → Proxy conflict
        80+      → Direct conflict likely
    """

    def calculate_trigger_score(
        self,
        node_a: NodeProfile,
        node_b: NodeProfile,
        edge: EdgeRelationship,
    ) -> TriggerResult:
        """
        Calculate conflict trigger score for a nation pair.

        Args:
            node_a: First country node
            node_b: Second country node
            edge: Relationship between them

        Returns:
            TriggerResult with TS and component breakdown
        """
        # Component 1: Tension (30%)
        tension = edge.tension_score
        tension_contrib = tension * 0.30

        # Component 2: Resource Competition (20%)
        resource_comp = self._calc_resource_competition(node_a, node_b, edge)
        resource_contrib = resource_comp * 0.20

        # Component 3: Ideological Clash (15%)
        # Ideology is -100 to 100; max diff = 200; normalize to 0-100
        ideo = min(100.0, abs(node_a.ideology_score - node_b.ideology_score) / 2.0)
        ideo_contrib = ideo * 0.15

        # Component 4: WCR Imbalance (20%)
        # Large power gap → emboldened stronger or panicked weaker → triggers conflict
        wcr_imbalance = abs(node_a.wcr_score - node_b.wcr_score)
        wcr_contrib = wcr_imbalance * 0.20

        # Component 5: Internal Instability (15%)
        # Unstable nations are more prone to conflict
        instability = (node_a.instability_score() + node_b.instability_score()) / 2.0
        instab_contrib = instability * 0.15

        ts = min(100.0, tension_contrib + resource_contrib + ideo_contrib
                 + wcr_contrib + instab_contrib)

        # Classify
        if ts < 40:
            status = StabilityStatus.STABLE
        elif ts < 60:
            status = StabilityStatus.COLD_CONFLICT
        elif ts < 80:
            status = StabilityStatus.PROXY_CONFLICT
        else:
            status = StabilityStatus.DIRECT_CONFLICT

        return TriggerResult(
            country_a=node_a.country_name,
            country_b=node_b.country_name,
            trigger_score=ts,
            stability_status=status,
            tension_contribution=tension_contrib,
            resource_contribution=resource_contrib,
            ideological_contribution=ideo_contrib,
            wcr_imbalance_contribution=wcr_contrib,
            instability_contribution=instab_contrib,
            is_triggered=(ts >= 60),
        )

    def _calc_resource_competition(
        self,
        node_a: NodeProfile,
        node_b: NodeProfile,
        edge: EdgeRelationship,
    ) -> float:
        """Derive resource competition from tension + strategic factors."""
        base = edge.tension_score

        # Proxy wars are often resource-driven
        if edge.proxy_overlap:
            base *= 1.2

        # Historical conflicts amplify resource tension
        if edge.historical_conflicts > 2:
            base *= 1.1

        # Nuclear standoff raises the stakes
        if edge.has_nuclear_standoff:
            base *= 1.05

        # Mutual allies actually trade resources, dampening competition
        if edge.is_allied() and edge.economic_dependency > 60:
            base *= 0.7

        return min(100.0, base)


# ============================================================================
# ENGINE 2: ESCALATION LADDER
# ============================================================================

class EscalationEngine:
    """
    Determines how an active conflict evolves through 5 stages.

    Conflict stages:
        1. Narrative War
        2. Economic War
        3. Proxy Conflict
        4. Limited Direct Conflict
        5. Full War
    """

    def calculate_escalation(
        self,
        active_conflict: ActiveConflict,
        node_a: NodeProfile,
        node_b: NodeProfile,
        edge: EdgeRelationship,
    ) -> EscalationResult:
        """
        Calculate escalation rate and whether the conflict moves to next stage.

        Args:
            active_conflict: The conflict being evaluated
            node_a: First country
            node_b: Second country
            edge: Relationship between them

        Returns:
            EscalationResult with ER and stage determination
        """
        # Component 1: Aggression Bias (30%)
        # Use the more aggressive actor
        aggression = max(node_a.aggression_bias, node_b.aggression_bias)
        aggression_contrib = aggression * 0.30

        # Component 2: WCR Confidence (25%)
        # High WCR = believes it will win = escalates
        wcr_confidence = max(node_a.wcr_score, node_b.wcr_score)
        wcr_contrib = wcr_confidence * 0.25

        # Component 3: Ally Involvement (20%)
        # Each participating ally adds ~15 points to escalation pressure
        cascade_count = len(active_conflict.cascade_events)
        ally_involvement = min(100.0, cascade_count * 15.0)
        ally_contrib = ally_involvement * 0.20

        # Component 4: Economic Interdependence (25%) — DAMPENER
        economic_inter = edge.economic_dependency
        eco_dampener = economic_inter * 0.25

        # ER = aggression + wcr + allies - economic_brake
        er = aggression_contrib + wcr_contrib + ally_contrib - eco_dampener
        er = max(0.0, min(100.0, er))

        # Nuclear deterrent supresses escalation to full war
        if node_a.nuclear_capable and node_b.nuclear_capable:
            if active_conflict.current_stage == ConflictStage.LIMITED_DIRECT:
                er *= 0.60  # MAD reduces escalation to full war significantly

        # Determine stage movement (ER > 55 causes escalation)
        current_idx = STAGE_ORDER.index(active_conflict.current_stage)
        can_escalate = er > 55 and current_idx < len(STAGE_ORDER) - 1
        next_stage = STAGE_ORDER[current_idx + 1] if can_escalate else None

        return EscalationResult(
            conflict_pair=active_conflict.pair,
            escalation_rate=er,
            current_stage=active_conflict.current_stage,
            aggression_contribution=aggression_contrib,
            wcr_contribution=wcr_contrib,
            ally_contribution=ally_contrib,
            economic_dampener=eco_dampener,
            can_escalate=can_escalate,
            next_stage=next_stage,
        )


# ============================================================================
# ENGINE 3: OUTCOME PROBABILITY ENGINE
# ============================================================================

class OutcomeEngine:
    """
    Calculates probabilistic war outcomes — who wins, who stalemates.

    Formula (per nation):
        VS = (WCR × 0.30) + (Military Capability × 0.25)
           + (Geographic Advantage × 0.20) + (Allied Support × 0.15)
           + (Sustainability × 0.10)
    """

    def calculate_victory_probability(
        self,
        node_a: NodeProfile,
        node_b: NodeProfile,
        edge: EdgeRelationship,
        cascade_events: Optional[List[CascadeEvent]] = None,
    ) -> OutcomeProbability:
        """
        Calculate % chance of victory, stalemate, loss for a conflict.

        Args:
            node_a: First country
            node_b: Second country
            edge: Relationship between them
            cascade_events: Allied nations that have joined

        Returns:
            OutcomeProbability with % breakdown
        """
        # Allied support from cascade events
        allied_support_a = 40.0
        allied_support_b = 40.0

        if cascade_events:
            for event in cascade_events:
                if event.ally_of == node_a.country_name:
                    boost = min(40.0, event.force_level * 0.25)
                    allied_support_a = min(100.0, allied_support_a + boost)
                elif event.ally_of == node_b.country_name:
                    boost = min(40.0, event.force_level * 0.25)
                    allied_support_b = min(100.0, allied_support_b + boost)

        # Geographic advantage
        geo_a = (node_a.gpi_defense * 0.55 + node_a.gpi_offense * 0.45)
        geo_b = (node_b.gpi_defense * 0.55 + node_b.gpi_offense * 0.45)

        if geo_a > geo_b + 10:
            geo_advantage = node_a.country_name
        elif geo_b > geo_a + 10:
            geo_advantage = node_b.country_name
        else:
            geo_advantage = "even"

        # Victory Score formula
        vs_a = (
            node_a.wcr_score * 0.30
            + node_a.military_capability * 0.25
            + geo_a * 0.20
            + allied_support_a * 0.15
            + node_a.sustainability_score * 0.10
        )
        vs_b = (
            node_b.wcr_score * 0.30
            + node_b.military_capability * 0.25
            + geo_b * 0.20
            + allied_support_b * 0.15
            + node_b.sustainability_score * 0.10
        )

        # Stalemate base — higher when both nuclear, when VS close
        nuclear_both = node_a.nuclear_capable and node_b.nuclear_capable
        stalemate_base = 20.0 if nuclear_both else 10.0
        if abs(vs_a - vs_b) < 10:
            stalemate_base += 10.0  # Very close match → more stalemate

        # Normalize remaining % between A and B
        available = max(0.0, 100.0 - stalemate_base)
        total = vs_a + vs_b
        if total == 0:
            a_pct = b_pct = available / 2
        else:
            a_pct = (vs_a / total) * available
            b_pct = (vs_b / total) * available

        # Dominant factor
        wcr_diff = node_a.wcr_score - node_b.wcr_score
        if abs(wcr_diff) > 20:
            dominant_factor = "WCR Dominance"
        elif abs(node_a.military_capability - node_b.military_capability) > 20:
            dominant_factor = "Military Capability"
        elif geo_advantage != "even":
            dominant_factor = "Geographic Advantage"
        else:
            dominant_factor = "Balanced Confrontation"

        sustainable = node_a.sustainability_score > 50 or node_b.sustainability_score > 50

        return OutcomeProbability(
            country_a=node_a.country_name,
            country_b=node_b.country_name,
            country_a_victory=round(a_pct, 1),
            stalemate=round(stalemate_base, 1),
            country_b_victory=round(b_pct, 1),
            dominant_factor=dominant_factor,
            wcr_differential=wcr_diff,
            geographic_advantage=geo_advantage,
            sustainable=sustainable,
        )


# ============================================================================
# ENGINE 4: ALLIANCE CASCADE ENGINE
# ============================================================================

class AllianceCascadeEngine:
    """
    Spreads conflict across the relationship graph by pulling in allies.

    Logic:
        AS > 80 → auto-involvement (aligned nation with high WCR)
        treaty_binding → forced involvement for all treaty nations
        proxy_overlap → indirect involvement in proxy ring
    """

    def find_cascade(
        self,
        active_conflict: ActiveConflict,
        all_nodes: Dict[str, NodeProfile],
        all_edges: Dict[str, EdgeRelationship],
    ) -> List[CascadeEvent]:
        """
        Find which nations get pulled into an active conflict.

        Args:
            active_conflict: The conflict to cascade from
            all_nodes: All country nodes in the grid
            all_edges: All relationship edges in the grid

        Returns:
            List of CascadeEvents representing pulled-in nations
        """
        events = []
        combatants = {active_conflict.country_a, active_conflict.country_b}
        origin = active_conflict.pair
        already_cascaded = set()

        for nation_name, nation_node in all_nodes.items():
            if nation_name in combatants:
                continue

            for combatant in [active_conflict.country_a, active_conflict.country_b]:
                edge_key = f"{nation_name}|{combatant}"
                edge_key_rev = f"{combatant}|{nation_name}"
                edge = all_edges.get(edge_key) or all_edges.get(edge_key_rev)

                if not edge:
                    continue

                # Avoid duplicate cascade events per nation
                cascade_key = f"{nation_name}:{combatant}"
                if cascade_key in already_cascaded:
                    continue

                # Rule 1: AS > 80 → auto-involvement (allied + high WCR)
                if edge.is_allied() and nation_node.wcr_score > 80:
                    events.append(CascadeEvent(
                        origin_conflict=origin,
                        triggered_nation=nation_name,
                        involvement_type="auto",
                        ally_of=combatant,
                        cascade_depth=1,
                        force_level=nation_node.wcr_score,
                    ))
                    already_cascaded.add(cascade_key)

                # Rule 2: Treaty binding → forced involvement
                elif edge.treaty_binding:
                    events.append(CascadeEvent(
                        origin_conflict=origin,
                        triggered_nation=nation_name,
                        involvement_type="treaty",
                        ally_of=combatant,
                        cascade_depth=1,
                        force_level=nation_node.wcr_score * 0.85,
                    ))
                    already_cascaded.add(cascade_key)

                # Rule 3: Proxy overlap → indirect involvement
                elif (edge.proxy_overlap
                      and active_conflict.trigger_score > 60
                      and cascade_key not in already_cascaded):
                    events.append(CascadeEvent(
                        origin_conflict=origin,
                        triggered_nation=nation_name,
                        involvement_type="proxy",
                        ally_of=combatant,
                        cascade_depth=2,
                        force_level=nation_node.proxy_network_score,
                    ))
                    already_cascaded.add(cascade_key)

        return events


# ============================================================================
# ENGINE 5: PRESSURE POINT EXPLOITER
# ============================================================================

class PressurePointEngine:
    """
    Simulates covert destabilization: cyber, economic choke, internal sabotage.

    Formula:
        DI = (Pressure Point Severity × 0.40)
           + (Proxy Reach × 0.30)
           + (Narrative Warfare Strength × 0.30)
    """

    def calculate_destabilization_impact(
        self,
        attacker: NodeProfile,
        target: NodeProfile,
        edge: EdgeRelationship,
    ) -> DestabilizationResult:
        """
        Calculate destabilization impact of attacker against target.

        Args:
            attacker: The nation conducting covert operations
            target: The nation being destabilized
            edge: Relationship (economic leverage = amplifier)

        Returns:
            DestabilizationResult with DI and stability delta
        """
        # Pressure Point Severity (40%)
        # Severity = target's internal instability + economic leverage over target
        economic_leverage = edge.economic_dependency if edge.is_hostile() else 0.0
        severity = (target.instability_score() * 0.65 + economic_leverage * 0.35)
        severity_contrib = severity * 0.40

        # Proxy Reach (30%)
        proxy_reach = attacker.proxy_network_score
        proxy_contrib = proxy_reach * 0.30

        # Narrative Warfare Strength (30%)
        narrative_strength = attacker.narrative_strength
        narrative_contrib = narrative_strength * 0.30

        di = min(100.0, severity_contrib + proxy_contrib + narrative_contrib)

        # Convert to stability delta (DI → stability loss, scaled down)
        # Max real-world covert impact: ~-15 stability per tick
        stability_delta = -(di / 100.0) * 15.0

        return DestabilizationResult(
            attacker=attacker.country_name,
            target=target.country_name,
            destabilization_impact=round(di, 1),
            severity_contribution=round(severity_contrib, 1),
            proxy_contribution=round(proxy_contrib, 1),
            narrative_contribution=round(narrative_contrib, 1),
            stability_delta=round(stability_delta, 2),
        )


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def determine_initial_stage(trigger_score: float) -> ConflictStage:
    """Map trigger score to starting conflict stage."""
    if trigger_score < 55:
        return ConflictStage.NARRATIVE_WAR
    elif trigger_score < 65:
        return ConflictStage.ECONOMIC_WAR
    elif trigger_score < 80:
        return ConflictStage.PROXY_CONFLICT
    else:
        return ConflictStage.LIMITED_DIRECT


def label_conflict_type(trigger_score: float) -> str:
    """Human-readable conflict type label from TS."""
    if trigger_score < 55:
        return "Narrative War"
    elif trigger_score < 65:
        return "Economic War"
    elif trigger_score < 80:
        return "Proxy Conflict"
    else:
        return "Limited Direct Conflict"
