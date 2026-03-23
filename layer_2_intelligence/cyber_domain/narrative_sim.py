"""
Blockchain-Style Narrative Simulation
=======================================
Three simulation frameworks from cyberwar.md:

SimChain   — misinformation propagation on a trust-weighted node network
TruthChain — counter-narrative injection and verification spreading
EdgeNarrativeMesh — real-time narrative conflict between competing claims

No external dependencies. Pure Python simulation engine.
"""

from __future__ import annotations

import math
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


# ── Core data structures ──────────────────────────────────────────────────────

@dataclass
class NarrativeNode:
    """
    A node in the narrative network — could be a media outlet, person,
    social account, or institution.
    """
    node_id: str
    name: str = ""
    trust_score: float = 0.5       # 0-1: how credible this node is perceived
    reach: float = 0.5             # 0-1: audience size proxy
    susceptibility: float = 0.5   # 0-1: how easily this node adopts narratives
    is_bot: bool = False
    connections: List[str] = field(default_factory=list)  # other node_ids


@dataclass
class NarrativeClaim:
    """A narrative or counter-narrative to be propagated."""
    claim_id: str
    content: str = ""
    veracity: float = 0.5          # 0-1: truth value (1=true, 0=false)
    virality_coefficient: float = 0.5  # 0-1: inherent shareability
    origin_node: str = ""
    claim_type: str = "narrative"  # "narrative" | "counter" | "correction"


@dataclass
class PropagationResult:
    """Output of a simulation run."""
    claim_id: str
    steps: int = 0
    nodes_reached: int = 0
    adoption_rate: float = 0.0     # fraction of nodes that adopted the narrative
    final_belief_map: Dict[str, float] = field(default_factory=dict)  # node → belief (0-1)
    peak_spread_step: int = 0
    suppression_events: int = 0
    counter_narrative_impact: float = 0.0

    def to_dict(self) -> dict:
        return {
            "claim_id": self.claim_id,
            "steps": self.steps,
            "nodes_reached": self.nodes_reached,
            "adoption_rate": round(self.adoption_rate, 3),
            "peak_spread_step": self.peak_spread_step,
            "suppression_events": self.suppression_events,
            "counter_narrative_impact": round(self.counter_narrative_impact, 3),
        }


# ── SimChain ──────────────────────────────────────────────────────────────────

class SimChain:
    """
    Misinformation propagation simulator.

    Models how a false/biased narrative spreads through a trust-weighted
    network. Each step, nodes evaluate received claims against their own
    trust threshold and decide whether to adopt and re-share.

    Inspired by: Ukrainian disinfo monitoring (UA Crisis Media Center),
    EU DisinfoLab findings, Renée DiResta / Stanford Internet Observatory work.
    """

    def propagate(
        self,
        nodes: Dict[str, NarrativeNode],
        adjacency: Dict[str, List[str]],
        claim: NarrativeClaim,
        steps: int = 20,
        suppression_threshold: float = 0.9,  # trust score above which nodes suppress
    ) -> PropagationResult:
        """
        Run SimChain propagation.

        Args:
            nodes: All network nodes.
            adjacency: node_id → [neighbor_ids].
            claim: The narrative to propagate.
            steps: Max simulation steps.
            suppression_threshold: Nodes with trust > threshold actively suppress falsehoods.
        """
        belief: Dict[str, float] = {nid: 0.0 for nid in nodes}
        # Seed the origin node
        if claim.origin_node in belief:
            belief[claim.origin_node] = 1.0

        suppression_events = 0
        peak_spread = 0
        peak_step = 0

        for step in range(steps):
            new_belief = dict(belief)
            spread_this_step = 0

            for nid, node in nodes.items():
                if belief[nid] > 0.5:
                    # This node believes — try to spread to neighbors
                    for nb_id in adjacency.get(nid, []):
                        nb = nodes.get(nb_id)
                        if not nb:
                            continue

                        # Suppressor: high-trust nodes counter the claim
                        if nb.trust_score > suppression_threshold and claim.veracity < 0.4:
                            suppression_events += 1
                            new_belief[nb_id] = max(0.0, new_belief[nb_id] - 0.2)
                            continue

                        # Adoption probability
                        p_adopt = (
                            claim.virality_coefficient *
                            nb.susceptibility *
                            (1.0 - nb.trust_score * (1.0 - claim.veracity)) *
                            node.reach
                        )
                        if node.is_bot:
                            p_adopt = min(1.0, p_adopt * 1.5)

                        delta = p_adopt * (1.0 - new_belief[nb_id])
                        new_belief[nb_id] = min(1.0, new_belief[nb_id] + delta)
                        if delta > 0.05:
                            spread_this_step += 1

            belief = new_belief
            if spread_this_step > peak_spread:
                peak_spread = spread_this_step
                peak_step = step

            # Early termination if no significant spread
            if spread_this_step == 0 and step > 3:
                break

        nodes_reached = sum(1 for v in belief.values() if v > 0.3)
        adoption_rate = nodes_reached / len(nodes) if nodes else 0.0

        return PropagationResult(
            claim_id=claim.claim_id,
            steps=step + 1,
            nodes_reached=nodes_reached,
            adoption_rate=adoption_rate,
            final_belief_map={k: round(v, 3) for k, v in belief.items()},
            peak_spread_step=peak_step,
            suppression_events=suppression_events,
        )


# ── TruthChain ────────────────────────────────────────────────────────────────

class TruthChain:
    """
    Counter-narrative and verification spreading simulator.

    Models how a high-veracity correction spreads through the same network
    after a SimChain misinformation run, measuring its effectiveness.
    """

    def inject_counter(
        self,
        nodes: Dict[str, NarrativeNode],
        adjacency: Dict[str, List[str]],
        counter_claim: NarrativeClaim,
        prior_belief_map: Dict[str, float],
        steps: int = 20,
        authority_nodes: Optional[List[str]] = None,
    ) -> PropagationResult:
        """
        Inject a counter-narrative and measure belief revision.

        Args:
            nodes: Network nodes.
            adjacency: node_id → [neighbor_ids].
            counter_claim: The correction (should have high veracity).
            prior_belief_map: Existing belief distribution from SimChain run.
            steps: Max simulation steps.
            authority_nodes: If set, these nodes start with belief=1.0 and
                             have 2x reach for the counter-narrative.
        """
        counter_belief: Dict[str, float] = {nid: 0.0 for nid in nodes}
        authority_nodes = authority_nodes or []

        # Seed authority nodes
        for nid in authority_nodes:
            if nid in counter_belief:
                counter_belief[nid] = 1.0

        if counter_claim.origin_node in counter_belief:
            counter_belief[counter_claim.origin_node] = 1.0

        total_prior_belief = sum(prior_belief_map.values())
        initial_disinfo_reach = sum(1 for v in prior_belief_map.values() if v > 0.3)

        for step in range(steps):
            new_cb = dict(counter_belief)

            for nid, node in nodes.items():
                if counter_belief[nid] > 0.5:
                    reach_mult = 2.0 if nid in authority_nodes else 1.0
                    for nb_id in adjacency.get(nid, []):
                        nb = nodes.get(nb_id)
                        if not nb:
                            continue
                        # Counter-narrative effectiveness reduced where prior belief is high
                        prior = prior_belief_map.get(nb_id, 0.0)
                        resistance = prior * (1.0 - counter_claim.veracity)
                        p_correct = (
                            counter_claim.virality_coefficient *
                            counter_claim.veracity *
                            nb.trust_score *
                            reach_mult *
                            (1.0 - resistance)
                        )
                        delta = p_correct * (1.0 - new_cb[nb_id])
                        new_cb[nb_id] = min(1.0, new_cb[nb_id] + delta)

            counter_belief = new_cb
            if all(v > 0.8 for v in counter_belief.values()):
                break

        nodes_corrected = sum(1 for v in counter_belief.values() if v > 0.3)
        adoption_rate = nodes_corrected / len(nodes) if nodes else 0.0
        # Impact = fraction of previously misled nodes now corrected
        counter_impact = (nodes_corrected / max(initial_disinfo_reach, 1))

        return PropagationResult(
            claim_id=counter_claim.claim_id,
            steps=step + 1,
            nodes_reached=nodes_corrected,
            adoption_rate=adoption_rate,
            final_belief_map={k: round(v, 3) for k, v in counter_belief.items()},
            counter_narrative_impact=round(counter_impact, 3),
        )


# ── EdgeNarrativeMesh ─────────────────────────────────────────────────────────

@dataclass
class MeshConflictResult:
    """Result of competing narrative simulation."""
    narrative_a_id: str
    narrative_b_id: str
    steps: int = 0
    final_a_dominance: float = 0.0   # 0-1: fraction of network believing A
    final_b_dominance: float = 0.0
    winner: str = ""                  # "A", "B", or "contested"
    contested_nodes: List[str] = field(default_factory=list)
    a_belief_map: Dict[str, float] = field(default_factory=dict)
    b_belief_map: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "narrative_a": self.narrative_a_id,
            "narrative_b": self.narrative_b_id,
            "steps": self.steps,
            "a_dominance": round(self.final_a_dominance, 3),
            "b_dominance": round(self.final_b_dominance, 3),
            "winner": self.winner,
            "contested_node_count": len(self.contested_nodes),
        }


class EdgeNarrativeMesh:
    """
    Real-time competing narrative simulation.

    Two claims (A and B) propagate simultaneously through the same network.
    Nodes can hold partial beliefs in both — belief in A suppresses belief in B
    proportionally. Models narrative warfare (e.g., Hamas-is-ISIS framing vs.
    resistance-movement framing competing on the same social graph).
    """

    def simulate_conflict(
        self,
        nodes: Dict[str, NarrativeNode],
        adjacency: Dict[str, List[str]],
        claim_a: NarrativeClaim,
        claim_b: NarrativeClaim,
        steps: int = 30,
        conflict_weight: float = 0.5,  # how much A-belief suppresses B and vice versa
    ) -> MeshConflictResult:
        """
        Run competing narrative simulation.

        Args:
            conflict_weight: 0 = independent propagation; 1 = zero-sum (believing A fully blocks B).
        """
        belief_a: Dict[str, float] = {nid: 0.0 for nid in nodes}
        belief_b: Dict[str, float] = {nid: 0.0 for nid in nodes}

        # Seed origins
        if claim_a.origin_node in belief_a:
            belief_a[claim_a.origin_node] = 1.0
        if claim_b.origin_node in belief_b:
            belief_b[claim_b.origin_node] = 1.0

        for step in range(steps):
            new_a = dict(belief_a)
            new_b = dict(belief_b)

            for nid, node in nodes.items():
                a_curr = belief_a[nid]
                b_curr = belief_b[nid]

                for nb_id in adjacency.get(nid, []):
                    nb = nodes.get(nb_id)
                    if not nb:
                        continue

                    # A spreads
                    if a_curr > 0.3:
                        p_a = (claim_a.virality_coefficient * nb.susceptibility *
                               node.reach * (1.0 - conflict_weight * belief_b[nb_id]))
                        new_a[nb_id] = min(1.0, new_a[nb_id] + p_a * (1.0 - new_a[nb_id]))

                    # B spreads
                    if b_curr > 0.3:
                        p_b = (claim_b.virality_coefficient * nb.susceptibility *
                               node.reach * (1.0 - conflict_weight * belief_a[nb_id]))
                        new_b[nb_id] = min(1.0, new_b[nb_id] + p_b * (1.0 - new_b[nb_id]))

            # Normalize: where A+B > 1, scale down proportionally
            for nid in nodes:
                total = new_a[nid] + new_b[nid]
                if total > 1.0:
                    new_a[nid] /= total
                    new_b[nid] /= total

            belief_a = new_a
            belief_b = new_b

        # Determine winner
        dom_a = sum(1 for v in belief_a.values() if v > 0.5) / max(len(nodes), 1)
        dom_b = sum(1 for v in belief_b.values() if v > 0.5) / max(len(nodes), 1)

        contested = [
            nid for nid in nodes
            if abs(belief_a[nid] - belief_b[nid]) < 0.2 and
            (belief_a[nid] + belief_b[nid]) > 0.3
        ]

        if dom_a > dom_b + 0.1:
            winner = "A"
        elif dom_b > dom_a + 0.1:
            winner = "B"
        else:
            winner = "contested"

        return MeshConflictResult(
            narrative_a_id=claim_a.claim_id,
            narrative_b_id=claim_b.claim_id,
            steps=steps,
            final_a_dominance=round(dom_a, 3),
            final_b_dominance=round(dom_b, 3),
            winner=winner,
            contested_nodes=contested,
            a_belief_map={k: round(v, 3) for k, v in belief_a.items()},
            b_belief_map={k: round(v, 3) for k, v in belief_b.items()},
        )


# ── Convenience factory ───────────────────────────────────────────────────────

class NarrativeSim:
    """
    Unified entry point for all three simulation frameworks.
    """

    def __init__(self):
        self.simchain = SimChain()
        self.truthchain = TruthChain()
        self.mesh = EdgeNarrativeMesh()

    def propagate(self, nodes, adjacency, claim, steps=20, **kwargs) -> PropagationResult:
        return self.simchain.propagate(nodes, adjacency, claim, steps, **kwargs)

    def counter(self, nodes, adjacency, counter_claim, prior_belief_map,
                steps=20, **kwargs) -> PropagationResult:
        return self.truthchain.inject_counter(
            nodes, adjacency, counter_claim, prior_belief_map, steps, **kwargs
        )

    def conflict(self, nodes, adjacency, claim_a, claim_b,
                 steps=30, **kwargs) -> MeshConflictResult:
        return self.mesh.simulate_conflict(nodes, adjacency, claim_a, claim_b, steps, **kwargs)
