"""
Blockchain Narrative Simulation (BNS) v1.0
Layer 2 Intelligence — M-187

Blockchain-inspired immutable narrative tracking and geopolitical simulation.

GeoNarrativeChain — tamper-evident, hash-chained narrative event log.
SimChain — multi-actor geopolitical simulation with branching scenarios.
BlockchainNarrativeSimulator — orchestrator for both systems.

Cross-hooks: M-070 narrative_physics, M-116 civilizational_drift, M-011 geo_pol, M-047 evidence_fabric
"""

from __future__ import annotations

import hashlib
import json
import time
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class NarrativeEventType(str, Enum):
    CLAIM        = "Claim"            # factual or rhetorical assertion
    COUNTER      = "Counter"          # counter-narrative
    AMPLIFICATION = "Amplification"   # narrative spread/boost
    SUPPRESSION  = "Suppression"      # censorship or de-platform
    MUTATION     = "Mutation"         # narrative evolution/drift
    COLLAPSE     = "Collapse"         # narrative invalidation
    ENDORSEMENT  = "Endorsement"      # credibility transfer


class ActorType(str, Enum):
    STATE        = "State"
    MEDIA        = "Media"
    NGO          = "NGO"
    INDIVIDUAL   = "Individual"
    AI_SYSTEM    = "AI System"
    ANONYMOUS    = "Anonymous"


class SimulationOutcome(str, Enum):
    DOMINANT_NARRATIVE  = "Dominant Narrative Established"
    FRAGMENTED          = "Narrative Fragmentation"
    CONTESTED           = "Highly Contested"
    COLLAPSED           = "All Narratives Collapsed"
    CONSENSUS           = "Consensus Achieved"


# ---------------------------------------------------------------------------
# Narrative Block (the chain link)
# ---------------------------------------------------------------------------

@dataclass
class NarrativeBlock:
    """
    Single block in the GeoNarrativeChain.
    Each block contains one narrative event and is linked to the previous
    block via its SHA-256 hash.
    """
    index: int
    timestamp: float
    event_type: NarrativeEventType
    actor_id: str
    actor_type: ActorType
    content_hash: str           # SHA-256 of event content (privacy-preserving)
    content_summary: str        # human-readable summary (max 500 chars)
    credibility_score: float    # 0-1 (source credibility)
    reach_estimate: int         # estimated audience size
    previous_hash: str
    block_hash: str = field(init=False)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.block_hash = self._compute_hash()

    def _compute_hash(self) -> str:
        block_data = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "event_type": self.event_type,
            "actor_id": self.actor_id,
            "content_hash": self.content_hash,
            "credibility_score": self.credibility_score,
            "previous_hash": self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(block_data.encode()).hexdigest()

    def is_valid(self) -> bool:
        return self.block_hash == self._compute_hash()

    @staticmethod
    def content_fingerprint(content: str) -> str:
        return hashlib.sha256(content.encode()).hexdigest()


# ---------------------------------------------------------------------------
# GeoNarrativeChain
# ---------------------------------------------------------------------------

@dataclass
class ChainVerificationResult:
    is_valid: bool
    total_blocks: int
    tampered_blocks: List[int]      # indices of corrupted blocks
    broken_links: List[int]         # indices where hash chain breaks
    chain_integrity_score: float    # 0-1


class GeoNarrativeChain:
    """
    Tamper-evident, append-only narrative event log.

    Provides:
    - Forensic-grade narrative provenance
    - Tamper detection via hash chain verification
    - Actor influence analysis (credibility-weighted reach)
    - Narrative drift detection across the chain
    """

    GENESIS_HASH = "0" * 64

    def __init__(self, chain_id: str = "default") -> None:
        self.chain_id = chain_id
        self._chain: List[NarrativeBlock] = []
        self._actor_reach: Dict[str, int] = {}

    @property
    def length(self) -> int:
        return len(self._chain)

    @property
    def latest_hash(self) -> str:
        return self._chain[-1].block_hash if self._chain else self.GENESIS_HASH

    def append(
        self,
        event_type: NarrativeEventType,
        actor_id: str,
        actor_type: ActorType,
        content: str,
        credibility_score: float = 0.5,
        reach_estimate: int = 1000,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> NarrativeBlock:
        """Add a new narrative event to the chain."""
        idx = len(self._chain)
        block = NarrativeBlock(
            index=idx,
            timestamp=time.time(),
            event_type=event_type,
            actor_id=actor_id,
            actor_type=actor_type,
            content_hash=NarrativeBlock.content_fingerprint(content),
            content_summary=content[:500],
            credibility_score=credibility_score,
            reach_estimate=reach_estimate,
            previous_hash=self.latest_hash,
            metadata=metadata or {},
        )
        self._chain.append(block)
        self._actor_reach[actor_id] = self._actor_reach.get(actor_id, 0) + reach_estimate
        return block

    def verify(self) -> ChainVerificationResult:
        """Full chain integrity verification."""
        tampered: List[int] = []
        broken_links: List[int] = []

        for i, block in enumerate(self._chain):
            if not block.is_valid():
                tampered.append(i)

            if i > 0:
                expected_prev = self._chain[i - 1].block_hash
                if block.previous_hash != expected_prev:
                    broken_links.append(i)

        total = len(self._chain)
        integrity = 1.0 - (len(tampered) + len(broken_links)) / max(1, total * 2)

        return ChainVerificationResult(
            is_valid=len(tampered) == 0 and len(broken_links) == 0,
            total_blocks=total,
            tampered_blocks=tampered,
            broken_links=broken_links,
            chain_integrity_score=round(max(0.0, integrity), 3),
        )

    def actor_influence_ranking(self) -> List[Tuple[str, int, float]]:
        """
        Rank actors by credibility-weighted reach.
        Returns: [(actor_id, raw_reach, credibility_weighted_reach)]
        """
        weighted: Dict[str, float] = {}
        for block in self._chain:
            cwr = block.reach_estimate * block.credibility_score
            weighted[block.actor_id] = weighted.get(block.actor_id, 0.0) + cwr

        result = [
            (aid, self._actor_reach.get(aid, 0), round(cwr, 1))
            for aid, cwr in sorted(weighted.items(), key=lambda x: x[1], reverse=True)
        ]
        return result

    def narrative_drift_index(self) -> float:
        """
        Measures how much the narrative mutates over time.
        Proxy: fraction of MUTATION + COLLAPSE events in total chain.
        """
        if not self._chain:
            return 0.0
        mutation_events = sum(
            1 for b in self._chain
            if b.event_type in (NarrativeEventType.MUTATION, NarrativeEventType.COLLAPSE)
        )
        return round(mutation_events / len(self._chain), 3)

    def credibility_weighted_reach(self) -> float:
        """Total credibility-weighted audience reach across all chain events."""
        if not self._chain:
            return 0.0
        return sum(b.reach_estimate * b.credibility_score for b in self._chain)

    def get_events_by_type(self, event_type: NarrativeEventType) -> List[NarrativeBlock]:
        return [b for b in self._chain if b.event_type == event_type]


# ---------------------------------------------------------------------------
# SimChain — Multi-Actor Geopolitical Simulation
# ---------------------------------------------------------------------------

@dataclass
class SimActor:
    actor_id: str
    actor_type: ActorType
    narrative_strength: float       # 0-10 initial narrative power
    credibility: float              # 0-1
    reach: int                      # base audience size
    agenda: str                     # brief agenda description
    coalition: Optional[str] = None  # coalition membership


@dataclass
class SimStep:
    step: int
    actor_states: Dict[str, float]  # actor_id → current narrative_strength
    dominant_actor: str
    entropy: float                  # narrative diversity (Shannon)
    event_log: List[str]


@dataclass
class SimResult:
    theater: str
    steps_run: int
    final_actor_states: Dict[str, float]
    outcome: SimulationOutcome
    dominant_narrative_actor: Optional[str]
    narrative_entropy_trajectory: List[float]
    coalition_dynamics: Dict[str, float]    # coalition → combined strength
    znie_entropy_boost: float
    esa_deception_modifier: float


class SimChain:
    """
    Multi-actor geopolitical narrative simulation.

    Each step:
      1. Actors emit narrative events (strength × credibility)
      2. Counter-narratives erode opponent strength (c=0.15 erosion)
      3. Amplification boosts allies (a=0.10 coalition bonus)
      4. Suppression events halve target strength
      5. Shannon entropy computed over strength distribution
    """

    EROSION_RATE    = 0.15   # per-step strength erosion from counter-narrative
    COALITION_BONUS = 0.10   # per-step coalition amplification
    SUPPRESSION_HALVING = 0.50

    def simulate(
        self,
        theater: str,
        actors: List[SimActor],
        steps: int = 20,
        random_seed: Optional[int] = None,
    ) -> SimResult:
        import random
        rng = random.Random(random_seed or 42)

        strengths: Dict[str, float] = {a.actor_id: a.narrative_strength for a in actors}
        actor_map: Dict[str, SimActor] = {a.actor_id: a for a in actors}
        entropy_traj: List[float] = []
        step_log: List[SimStep] = []

        for step in range(steps):
            events: List[str] = []

            # Each actor takes action
            for actor in actors:
                aid = actor.actor_id
                if strengths[aid] <= 0:
                    continue

                # Choose action probabilistically based on relative strength
                total_s = sum(strengths.values()) or 1.0
                my_s = strengths[aid] / total_s

                action = rng.choices(
                    ["claim", "counter", "amplify", "suppress"],
                    weights=[0.4, 0.3, 0.2, 0.1],
                )[0]

                if action == "claim":
                    strengths[aid] = min(20.0, strengths[aid] + actor.credibility * 0.5)
                    events.append(f"{aid} emits narrative claim (+{actor.credibility*0.5:.2f})")

                elif action == "counter":
                    # Erode a random opponent
                    opponents = [a for a in actors if a.actor_id != aid and strengths[a.actor_id] > 0]
                    if opponents:
                        target = rng.choice(opponents)
                        erosion = self.EROSION_RATE * actor.credibility
                        strengths[target.actor_id] = max(0.0, strengths[target.actor_id] - erosion)
                        events.append(f"{aid} counters {target.actor_id} (-{erosion:.2f})")

                elif action == "amplify":
                    # Boost coalition members
                    allies = [a for a in actors if a.coalition == actor.coalition and a.actor_id != aid]
                    for ally in allies:
                        strengths[ally.actor_id] = min(20.0, strengths[ally.actor_id] + self.COALITION_BONUS)
                    if allies:
                        events.append(f"{aid} amplifies coalition ({len(allies)} members)")

                elif action == "suppress":
                    # Halve weakest opponent
                    opponents = [a for a in actors if a.actor_id != aid and strengths[a.actor_id] > 0]
                    if opponents:
                        weakest = min(opponents, key=lambda a: strengths[a.actor_id])
                        strengths[weakest.actor_id] *= self.SUPPRESSION_HALVING
                        events.append(f"{aid} suppresses {weakest.actor_id}")

            # Shannon entropy of strength distribution
            s_vals = [v for v in strengths.values() if v > 0]
            total_s = sum(s_vals) or 1.0
            probs = [v / total_s for v in s_vals]
            entropy = -sum(p * (p and __import__('math').log2(p)) for p in probs if p > 0)
            entropy_traj.append(round(entropy, 3))

            dominant = max(strengths, key=lambda k: strengths[k])
            step_log.append(SimStep(
                step=step,
                actor_states={k: round(v, 2) for k, v in strengths.items()},
                dominant_actor=dominant,
                entropy=entropy,
                event_log=events,
            ))

        # Determine outcome
        max_s = max(strengths.values()) if strengths else 0.0
        total_s = sum(strengths.values()) or 1.0
        final_entropy = entropy_traj[-1] if entropy_traj else 0.0
        active = sum(1 for v in strengths.values() if v > 0)

        if active == 0:
            outcome = SimulationOutcome.COLLAPSED
        elif max_s / total_s > 0.6:
            outcome = SimulationOutcome.DOMINANT_NARRATIVE
        elif final_entropy < 0.8:
            outcome = SimulationOutcome.CONSENSUS
        elif final_entropy > 2.5:
            outcome = SimulationOutcome.FRAGMENTED
        else:
            outcome = SimulationOutcome.CONTESTED

        # Coalition dynamics
        coalition_strengths: Dict[str, float] = {}
        for actor in actors:
            if actor.coalition:
                coalition_strengths[actor.coalition] = (
                    coalition_strengths.get(actor.coalition, 0.0) + strengths[actor.actor_id]
                )

        znie_boost = min(0.5, final_entropy / 5.0)
        esa_mod = 0.85 if outcome == SimulationOutcome.FRAGMENTED else 1.0

        return SimResult(
            theater=theater,
            steps_run=steps,
            final_actor_states={k: round(v, 2) for k, v in strengths.items()},
            outcome=outcome,
            dominant_narrative_actor=dominant if outcome == SimulationOutcome.DOMINANT_NARRATIVE else None,
            narrative_entropy_trajectory=entropy_traj,
            coalition_dynamics={k: round(v, 2) for k, v in coalition_strengths.items()},
            znie_entropy_boost=round(znie_boost, 3),
            esa_deception_modifier=esa_mod,
        )


# ---------------------------------------------------------------------------
# Master Orchestrator
# ---------------------------------------------------------------------------

@dataclass
class BNSResult:
    chain: GeoNarrativeChain
    chain_verification: ChainVerificationResult
    sim_result: Optional[SimResult]
    actor_influence_ranking: List[Tuple[str, int, float]]
    narrative_drift_index: float
    credibility_weighted_reach: float
    znie_entropy_boost: float
    esa_deception_modifier: float


class BlockchainNarrativeSimulator:
    """
    Orchestrates GeoNarrativeChain (provenance) + SimChain (simulation).
    Entry point for M-187 BNS.
    """

    def __init__(self, chain_id: str = "default") -> None:
        self.chain = GeoNarrativeChain(chain_id=chain_id)
        self.sim_chain = SimChain()

    def log_event(
        self,
        event_type: NarrativeEventType,
        actor_id: str,
        actor_type: ActorType,
        content: str,
        credibility_score: float = 0.5,
        reach_estimate: int = 1000,
    ) -> NarrativeBlock:
        return self.chain.append(
            event_type=event_type,
            actor_id=actor_id,
            actor_type=actor_type,
            content=content,
            credibility_score=credibility_score,
            reach_estimate=reach_estimate,
        )

    def run_simulation(
        self,
        theater: str,
        actors: List[SimActor],
        steps: int = 20,
    ) -> SimResult:
        return self.sim_chain.simulate(theater, actors, steps)

    def full_analysis(
        self,
        theater: str,
        actors: Optional[List[SimActor]] = None,
        sim_steps: int = 20,
    ) -> BNSResult:
        verification = self.chain.verify()
        influence    = self.chain.actor_influence_ranking()
        drift        = self.chain.narrative_drift_index()
        reach        = self.chain.credibility_weighted_reach()

        sim_result: Optional[SimResult] = None
        if actors:
            sim_result = self.run_simulation(theater, actors, sim_steps)

        znie_boost = max(drift * 0.4, sim_result.znie_entropy_boost if sim_result else 0.0)
        esa_mod    = sim_result.esa_deception_modifier if sim_result else (0.90 if drift > 0.3 else 1.0)

        return BNSResult(
            chain=self.chain,
            chain_verification=verification,
            sim_result=sim_result,
            actor_influence_ranking=influence,
            narrative_drift_index=drift,
            credibility_weighted_reach=round(reach, 1),
            znie_entropy_boost=round(znie_boost, 3),
            esa_deception_modifier=esa_mod,
        )


def create_blockchain_narrative_simulator(chain_id: str = "default") -> BlockchainNarrativeSimulator:
    return BlockchainNarrativeSimulator(chain_id=chain_id)
