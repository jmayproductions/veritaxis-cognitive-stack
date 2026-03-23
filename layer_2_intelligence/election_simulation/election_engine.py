"""
Election Simulation Engine (ESE) v1.0
Layer 2 Intelligence — Stack AB: ESE → IAL → DWI → NTS → CFE → ESA → GPE

Spec source: MODULE_REGISTRY.md M-172, polalgo.md

Implements:
  - ElectionSimulator          — base event-driven
  - ElectionSimulatorWithBarriers — access suppression, gerrymandering, ID requirements
  - ElectionSimulatorWithFactors  — media exposure, economic indicators, polarization index
  Societal simulation loops:
  - WealthDistributionSimulator
  - UnrestProbabilitySimulator
  - PolarizationIndexSimulator
  - MediaTrustSimulator
  - SocialConformitySimulator
  - NarrativeInfluenceSimulator
  - ConfrontationDynamicsSimulator

All simulators use Monte Carlo random walk over configurable steps.
Cross-hooks: IME (ideology), geo_pol (regional calibration), PAI, NDD, SAS.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Shared types
# ---------------------------------------------------------------------------

class ElectionSystem(str, Enum):
    FPTP         = "First Past the Post"
    RANKED_CHOICE = "Ranked Choice"
    PROPORTIONAL = "Proportional Representation"
    TWO_ROUND    = "Two Round System"


class CandidateParty(str, Enum):
    LEFT        = "Left"
    CENTER_LEFT = "Center-Left"
    CENTER      = "Center"
    CENTER_RIGHT = "Center-Right"
    RIGHT       = "Right"
    FAR_RIGHT   = "Far-Right"
    FAR_LEFT    = "Far-Left"
    POPULIST    = "Populist"


@dataclass
class Candidate:
    name: str
    party: CandidateParty
    ideology_score: float    # -1.0 (far-left) to +1.0 (far-right)
    incumbency: bool = False
    approval_rating: float = 50.0   # 0-100
    media_coverage: float = 0.50    # 0-1 fraction of total coverage


@dataclass
class ElectionResult:
    winner: str
    vote_shares: Dict[str, float]     # name → fraction 0-1
    turnout: float                     # 0-1
    polarization_index: float          # 0-1
    manipulation_risk: float           # 0-1
    flags: List[str]
    znie_boost: float
    round_history: List[Dict[str, float]] = field(default_factory=list)

    @property
    def winner_margin(self) -> float:
        sorted_shares = sorted(self.vote_shares.values(), reverse=True)
        if len(sorted_shares) < 2:
            return 1.0
        return sorted_shares[0] - sorted_shares[1]


# ---------------------------------------------------------------------------
# Base Election Simulator
# ---------------------------------------------------------------------------

class ElectionSimulator:
    """
    Event-driven election simulator.
    Each step applies small random perturbations to vote shares,
    then resolves via the chosen electoral system.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(seed)

    def simulate(
        self,
        candidates: List[Candidate],
        system: ElectionSystem = ElectionSystem.FPTP,
        steps: int = 1000,
        turnout_base: float = 0.65,
        economic_sentiment: float = 0.0,   # -1 (recession) to +1 (boom)
    ) -> ElectionResult:
        if not candidates:
            raise ValueError("At least one candidate required.")

        # Initialise shares from approval ratings
        shares = {c.name: c.approval_rating for c in candidates}
        total  = sum(shares.values()) or 1.0
        shares = {k: v / total for k, v in shares.items()}

        for _ in range(steps):
            for c in candidates:
                delta = self._rng.gauss(0, 0.002)
                # Incumbency bonus
                if c.incumbency:
                    delta += 0.001
                # Economic sentiment shifts
                if economic_sentiment > 0 and c.incumbency:
                    delta += economic_sentiment * 0.001
                elif economic_sentiment < 0 and c.incumbency:
                    delta += economic_sentiment * 0.001
                # Media coverage proportional push
                delta += (c.media_coverage - 0.5) * 0.001
                shares[c.name] = max(0.001, shares[c.name] + delta)

            # Renormalise
            s = sum(shares.values())
            shares = {k: v / s for k, v in shares.items()}

        # Resolve system
        winner = self._resolve(shares, system, candidates)
        turnout = min(1.0, max(0.0, turnout_base + economic_sentiment * 0.05))

        # Polarization: stdev of ideology scores weighted by vote share
        ideology_mean = sum(
            c.ideology_score * shares.get(c.name, 0) for c in candidates
        )
        polarization = min(1.0, math.sqrt(sum(
            shares.get(c.name, 0) * (c.ideology_score - ideology_mean) ** 2
            for c in candidates
        )) * 2.0)

        flags: List[str] = []
        manip_risk = 0.0
        if polarization > 0.6:
            flags.append("HIGH_POLARIZATION")
        if abs(shares.get(winner, 0) - max(shares.values())) < 0.02:
            flags.append("CONTESTED_OUTCOME")

        return ElectionResult(
            winner=winner,
            vote_shares=dict(shares),
            turnout=turnout,
            polarization_index=polarization,
            manipulation_risk=manip_risk,
            flags=flags,
            znie_boost=min(5.0, polarization * 5.0),
        )

    def _resolve(
        self,
        shares: Dict[str, float],
        system: ElectionSystem,
        candidates: List[Candidate],
    ) -> str:
        if system == ElectionSystem.FPTP:
            return max(shares, key=shares.__getitem__)
        if system == ElectionSystem.PROPORTIONAL:
            return max(shares, key=shares.__getitem__)
        if system == ElectionSystem.TWO_ROUND:
            # Keep top 2, re-run proportional
            top2 = sorted(shares, key=shares.__getitem__, reverse=True)[:2]
            sub = {k: shares[k] for k in top2}
            s = sum(sub.values())
            sub = {k: v / s for k, v in sub.items()}
            return max(sub, key=sub.__getitem__)
        if system == ElectionSystem.RANKED_CHOICE:
            # Instant runoff: eliminate last until majority
            remaining = dict(shares)
            while True:
                winner_cand = max(remaining, key=remaining.__getitem__)
                if remaining[winner_cand] > 0.5:
                    return winner_cand
                if len(remaining) <= 1:
                    return winner_cand
                loser = min(remaining, key=remaining.__getitem__)
                loser_share = remaining.pop(loser)
                # Redistribute evenly
                for k in remaining:
                    remaining[k] += loser_share / len(remaining)
                s = sum(remaining.values())
                remaining = {k: v / s for k, v in remaining.items()}
        return max(shares, key=shares.__getitem__)


# ---------------------------------------------------------------------------
# Simulator with Barriers (access suppression)
# ---------------------------------------------------------------------------

@dataclass
class BarrierConfig:
    voter_id_strictness: float      # 0-1: how strict ID laws are
    gerrymandering_factor: float    # 0-1: 0=none, 1=extreme
    polling_closure_rate: float     # 0-1: fraction of polling stations closed
    registration_barrier: float     # 0-1: difficulty of registering
    felony_disenfranchisement: float  # 0-1: fraction affected


class ElectionSimulatorWithBarriers(ElectionSimulator):
    """
    Adds structural voter suppression modifiers to the base simulator.
    Barriers differentially suppress turnout for disadvantaged groups.
    """

    def simulate_with_barriers(
        self,
        candidates: List[Candidate],
        barriers: BarrierConfig,
        system: ElectionSystem = ElectionSystem.FPTP,
        steps: int = 1000,
        turnout_base: float = 0.65,
        economic_sentiment: float = 0.0,
        minority_fraction: float = 0.25,    # fraction of electorate in suppressed group
    ) -> ElectionResult:
        # Calculate effective suppression
        suppression = (
            barriers.voter_id_strictness * 0.25 +
            barriers.gerrymandering_factor * 0.20 +
            barriers.polling_closure_rate * 0.25 +
            barriers.registration_barrier * 0.20 +
            barriers.felony_disenfranchisement * 0.10
        )
        suppression = min(1.0, suppression)

        # Reduce effective turnout
        adjusted_turnout = turnout_base * (1.0 - suppression * minority_fraction * 0.6)

        result = self.simulate(candidates, system, steps, adjusted_turnout, economic_sentiment)

        # Adjust vote shares: suppression tends to benefit incumbents / right-leaning
        bias = suppression * 0.05
        for c in candidates:
            if c.incumbency or c.ideology_score > 0.3:
                result.vote_shares[c.name] = min(1.0, result.vote_shares[c.name] + bias)
            else:
                result.vote_shares[c.name] = max(0.001, result.vote_shares[c.name] - bias)

        # Renorm
        s = sum(result.vote_shares.values())
        result.vote_shares = {k: v / s for k, v in result.vote_shares.items()}
        result.winner = max(result.vote_shares, key=result.vote_shares.__getitem__)

        if suppression > 0.3:
            result.flags.append("VOTER_SUPPRESSION_DETECTED")
        result.manipulation_risk = suppression

        return result


# ---------------------------------------------------------------------------
# Simulator with Factors (media + economy + polarization)
# ---------------------------------------------------------------------------

@dataclass
class FactorConfig:
    media_bias_factor: float         # -1 (against) to +1 (for) relative to incumbent
    economic_indicator: float        # -1 to +1 (GDP growth proxy)
    polarization_index: float        # 0-1 from PolarizationIndexSimulator
    foreign_interference_score: float  # 0-1
    social_media_amplification: float  # 0-1
    turnout_mobilization: float      # 0-1 (GOTV effort)


class ElectionSimulatorWithFactors(ElectionSimulator):
    """
    Full-factor election simulator: media, economy, polarization, interference.
    """

    def simulate_with_factors(
        self,
        candidates: List[Candidate],
        factors: FactorConfig,
        system: ElectionSystem = ElectionSystem.FPTP,
        steps: int = 1000,
        turnout_base: float = 0.65,
    ) -> ElectionResult:
        # Adjust media coverage per candidate
        for c in candidates:
            if c.incumbency:
                c.media_coverage = min(1.0, c.media_coverage + factors.media_bias_factor * 0.15)
            else:
                c.media_coverage = max(0.0, c.media_coverage - factors.media_bias_factor * 0.15)

        adjusted_turnout = (
            turnout_base +
            factors.economic_indicator * 0.05 +
            factors.turnout_mobilization * 0.10 -
            factors.polarization_index * 0.05
        )
        adjusted_turnout = min(1.0, max(0.0, adjusted_turnout))

        result = self.simulate(
            candidates, system, steps, adjusted_turnout, factors.economic_indicator
        )

        # Foreign interference — adds noise to outcome
        if factors.foreign_interference_score > 0.3:
            noise = factors.foreign_interference_score * 0.08
            for k in result.vote_shares:
                result.vote_shares[k] += self._rng.uniform(-noise, noise)
            s = sum(result.vote_shares.values())
            result.vote_shares = {k: max(0, v / s) for k, v in result.vote_shares.items()}
            result.winner = max(result.vote_shares, key=result.vote_shares.__getitem__)
            result.flags.append("FOREIGN_INTERFERENCE_SIGNAL")

        # Social media amplification → polarization boost
        result.polarization_index = min(1.0,
            result.polarization_index + factors.social_media_amplification * 0.15
        )
        result.manipulation_risk = min(1.0,
            factors.foreign_interference_score * 0.5 + factors.social_media_amplification * 0.3
        )

        return result


# ---------------------------------------------------------------------------
# Societal Simulation Loops
# ---------------------------------------------------------------------------

@dataclass
class SocietalState:
    """Shared state passed between societal simulators."""
    wealth_gini: float = 0.40          # 0-1 inequality (0=perfect equality)
    unrest_probability: float = 0.10   # 0-1
    polarization_index: float = 0.35   # 0-1
    media_trust: float = 0.55          # 0-1
    social_conformity: float = 0.60    # 0-1
    narrative_dominance: float = 0.50  # 0-1 (dominant narrative capture)
    confrontation_level: float = 0.15  # 0-1


class WealthDistributionSimulator:
    """Tracks Gini coefficient evolution under policy shocks."""

    def simulate(
        self,
        initial_gini: float = 0.40,
        steps: int = 100,
        redistribution_rate: float = 0.02,  # tax/transfer per step
        growth_rate: float = 0.01,
        elite_capture_rate: float = 0.005,
        seed: Optional[int] = None,
    ) -> List[float]:
        rng = random.Random(seed)
        gini = initial_gini
        trajectory = [gini]
        for _ in range(steps):
            shock = rng.gauss(0, 0.003)
            # Growth reduces inequality slightly if low gini, increases if high
            gini_effect = growth_rate * (1.0 - gini * 0.5)
            gini = gini - redistribution_rate * 0.1 + elite_capture_rate + shock - gini_effect
            gini = max(0.0, min(1.0, gini))
            trajectory.append(gini)
        return trajectory


class UnrestProbabilitySimulator:
    """
    Estimates civil unrest probability from inequality, repression, and polarization.
    P(unrest) = tanh(gini * polarization * repression_factor)
    """

    def simulate(
        self,
        gini: float,
        polarization: float,
        repression_factor: float = 0.5,   # 0-1
        steps: int = 50,
        seed: Optional[int] = None,
    ) -> List[float]:
        rng = random.Random(seed)
        base = math.tanh(gini * polarization * (1 + repression_factor))
        trajectory = [base]
        for _ in range(steps):
            shock = rng.gauss(0, 0.01)
            p = max(0.0, min(1.0, trajectory[-1] + shock))
            trajectory.append(p)
        return trajectory

    def current(self, gini: float, polarization: float, repression_factor: float = 0.5) -> float:
        return math.tanh(gini * polarization * (1 + repression_factor))


class PolarizationIndexSimulator:
    """
    Tracks ideological polarization over time.
    Driven by media fragmentation and echo-chamber effects.
    """

    def simulate(
        self,
        initial_polarization: float = 0.35,
        media_fragmentation: float = 0.6,  # 0-1
        echo_chamber_strength: float = 0.4,  # 0-1
        steps: int = 100,
        seed: Optional[int] = None,
    ) -> List[float]:
        rng = random.Random(seed)
        pol = initial_polarization
        trajectory = [pol]
        for _ in range(steps):
            drift = (media_fragmentation * 0.003 + echo_chamber_strength * 0.002)
            shock = rng.gauss(0, 0.005)
            pol = min(1.0, max(0.0, pol + drift + shock))
            trajectory.append(pol)
        return trajectory


class MediaTrustSimulator:
    """
    Models declining media trust as a function of bias, scandal, and alternative media growth.
    """

    def simulate(
        self,
        initial_trust: float = 0.55,
        bias_level: float = 0.5,          # 0-1 perceived bias
        scandal_rate: float = 0.1,         # scandals per period
        alternative_media_share: float = 0.3,  # 0-1
        steps: int = 100,
        seed: Optional[int] = None,
    ) -> List[float]:
        rng = random.Random(seed)
        trust = initial_trust
        trajectory = [trust]
        for _ in range(steps):
            delta = (
                -bias_level * 0.002
                - rng.expovariate(1 / max(scandal_rate, 0.001)) * 0.001
                - alternative_media_share * 0.001
                + rng.gauss(0, 0.003)
            )
            trust = max(0.0, min(1.0, trust + delta))
            trajectory.append(trust)
        return trajectory


class SocialConformitySimulator:
    """
    Models Asch-effect social conformity under peer pressure and state signaling.
    conformity(t+1) = conformity(t) + peer_pressure * (1-conformity) - dissent_rate
    """

    def simulate(
        self,
        initial_conformity: float = 0.60,
        peer_pressure: float = 0.05,
        dissent_rate: float = 0.02,
        repression_boost: float = 0.0,   # additional pressure from state
        steps: int = 100,
        seed: Optional[int] = None,
    ) -> List[float]:
        rng = random.Random(seed)
        conf = initial_conformity
        trajectory = [conf]
        for _ in range(steps):
            delta = (
                peer_pressure * (1 - conf) +
                repression_boost * 0.01 -
                dissent_rate +
                rng.gauss(0, 0.005)
            )
            conf = max(0.0, min(1.0, conf + delta))
            trajectory.append(conf)
        return trajectory


class NarrativeInfluenceSimulator:
    """
    SIR-like model for narrative spread across population.
    S→I: exposure_rate × S × I
    I→R: recovery_rate × I (recovery = narrative rejection)
    """

    def simulate(
        self,
        initial_infected: float = 0.05,    # fraction exposed to narrative
        exposure_rate: float = 0.15,
        recovery_rate: float = 0.05,
        population: int = 1_000_000,
        steps: int = 200,
    ) -> List[Dict[str, float]]:
        S = 1.0 - initial_infected
        I = initial_infected
        R = 0.0
        trajectory = [{"S": S, "I": I, "R": R}]
        for _ in range(steps):
            new_infections = exposure_rate * S * I
            new_recoveries = recovery_rate * I
            S = max(0.0, S - new_infections)
            I = max(0.0, min(1.0, I + new_infections - new_recoveries))
            R = min(1.0, R + new_recoveries)
            trajectory.append({"S": S, "I": I, "R": R})
        return trajectory

    def peak_dominance(self, trajectory: List[Dict[str, float]]) -> float:
        return max(s["I"] for s in trajectory)


class ConfrontationDynamicsSimulator:
    """
    Models escalation / de-escalation of political confrontation.
    Uses Richardson arms-race analog:
    dx/dt = a*y - b*x + g   (hostility of group X)
    dy/dt = c*x - d*y + h   (hostility of group Y)
    """

    def simulate(
        self,
        x0: float = 0.15,   # initial group A hostility (0-1)
        y0: float = 0.15,   # initial group B hostility (0-1)
        a: float = 0.10,    # reaction rate A→B
        b: float = 0.08,    # fatigue/cost damping for A
        c: float = 0.10,    # reaction rate B→A
        d: float = 0.08,    # fatigue/cost damping for B
        g: float = 0.01,    # grievance constant A
        h: float = 0.01,    # grievance constant B
        dt: float = 0.1,
        steps: int = 200,
    ) -> List[Dict[str, float]]:
        x, y = x0, y0
        trajectory = [{"x": x, "y": y, "escalation": (x + y) / 2}]
        for _ in range(steps):
            dx = a * y - b * x + g
            dy = c * x - d * y + h
            x = max(0.0, min(1.0, x + dx * dt))
            y = max(0.0, min(1.0, y + dy * dt))
            trajectory.append({"x": x, "y": y, "escalation": (x + y) / 2})
        return trajectory

    def equilibrium_escalation(self, a, b, c, d, g, h) -> float:
        """Solve Richardson equilibrium: returns combined hostility at fixed point."""
        denom = b * d - a * c
        if abs(denom) < 1e-9:
            return 1.0   # unstable — full escalation
        x_eq = (d * g + a * h) / denom
        y_eq = (b * h + c * g) / denom
        return min(1.0, (x_eq + y_eq) / 2)


# ---------------------------------------------------------------------------
# Master ESE orchestrator
# ---------------------------------------------------------------------------

class ElectionSimulationEngine:
    """
    Stack AB entry point for election simulation.
    Coordinates all simulators and produces unified scenario output.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        self.base       = ElectionSimulator(seed)
        self.barriers   = ElectionSimulatorWithBarriers(seed)
        self.factors    = ElectionSimulatorWithFactors(seed)
        self.wealth     = WealthDistributionSimulator()
        self.unrest     = UnrestProbabilitySimulator()
        self.polar      = PolarizationIndexSimulator()
        self.media_trust = MediaTrustSimulator()
        self.conformity = SocialConformitySimulator()
        self.narrative  = NarrativeInfluenceSimulator()
        self.confront   = ConfrontationDynamicsSimulator()

    def full_scenario(
        self,
        candidates: List[Candidate],
        system: ElectionSystem = ElectionSystem.FPTP,
        societal: Optional[SocietalState] = None,
        steps: int = 500,
    ) -> Dict:
        state = societal or SocietalState()

        election = self.base.simulate(
            candidates, system, steps,
            turnout_base=0.60 + state.media_trust * 0.10,
            economic_sentiment=-0.3 if state.wealth_gini > 0.50 else 0.2,
        )

        unrest_p = self.unrest.current(
            state.wealth_gini, state.polarization_index
        )

        narr = self.narrative.simulate(initial_infected=state.narrative_dominance)
        peak = self.narrative.peak_dominance(narr)

        return {
            "election": election,
            "unrest_probability": unrest_p,
            "narrative_peak_dominance": peak,
            "societal_state": state,
            "znie_boost": election.znie_boost + min(3.0, unrest_p * 5.0),
        }


# ===========================================================================
# MASTER ELECTION SYSTEMS (Phase 25-B Group 3)
# ===========================================================================
# Spec source: polalgo.md Layer 6 Master Election Systems
# 6 systems that model structural influence on elections:
#   1. LobbyPowerRankingSystem
#   2. MasterSystemWithIsrael (AIPAC overlay)
#   3. MasterSystemWithCitizensUnited (dark money overlay)
#   4. MasterSystemWithBlackRock (financial sector overlay)
#   5. MasterSystemWithFederalReserve (monetary policy overlay)
#   6. MasterSystemForUnions (labor organization overlay)
#
# Each system builds on previous ones, creating cumulative influence layers.
# ===========================================================================


# ---------------------------------------------------------------------------
# System 1: Lobby Power Ranking
# ---------------------------------------------------------------------------

class LobbyPowerRankingSystem:
    """
    Base lobby influence ranking system.
    Ranks entities (firms, countries, industries) by spending, activities,
    connections, and policy outcomes. Integrates with election simulator
    to model lobby influence on voter preferences in swing states.
    
    Spec: polalgo.md line ~17054
    """

    def __init__(self, lobby_data: Dict, election_simulator: ElectionSimulator):
        """
        Args:
            lobby_data: Dict[entity_name, Dict]:
                {
                  "spending": float,          # Total lobby spending
                  "activities": int,          # Lobbying activities count
                  "connections": int,         # Network connections  
                  "outcomes": int,            # Successful policy outcomes
                  "type": str,                # "domestic" | "foreign" | "firm"
                  "funding_factor": float,    # Election funding multiplier (0-1)
                  "aligned_party": str,       # "RNC" | "DNC" | "Both"
                  "contributions": float,     # Direct contributions
                  "payments_to_us_firms": float,  # Payments (for foreign)
                  "tariff_influence": float,  # Policy influence scores
                  "aid_influence": float,
                  "subsidy_influence": float,
                }
            election_simulator: Base ElectionSimulator instance
        """
        self.lobby_data = lobby_data
        self.election_simulator = election_simulator
        self._rng = random.Random()

    def normalize(self, value: float, min_val: float, max_val: float) -> float:
        """Normalize value to [0, 1] range."""
        if max_val <= min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    def calculate_influence_scores(self) -> Dict[str, float]:
        """
        Calculate influence scores for each entity.
        Score = 0.4*spending + 0.3*activities + 0.2*connections + 0.1*outcomes
        """
        if not self.lobby_data:
            return {}

        # Extract min/max for normalization
        spendings = [d["spending"] for d in self.lobby_data.values()]
        activities = [d["activities"] for d in self.lobby_data.values()]
        connections = [d["connections"] for d in self.lobby_data.values()]
        outcomes = [d["outcomes"] for d in self.lobby_data.values()]

        min_s, max_s = min(spendings), max(spendings)
        min_a, max_a = min(activities), max(activities)
        min_c, max_c = min(connections), max(connections)
        min_o, max_o = min(outcomes), max(outcomes)

        influence_scores = {}
        for entity, data in self.lobby_data.items():
            score = (
                0.4 * self.normalize(data["spending"], min_s, max_s) +
                0.3 * self.normalize(data["activities"], min_a, max_a) +
                0.2 * self.normalize(data["connections"], min_c, max_c) +
                0.1 * self.normalize(data["outcomes"], min_o, max_o)
            )
            influence_scores[entity] = score

        return influence_scores

    def rank_entities(self) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        """
        Rank entities as leaders (top 10) or followers.
        Returns: (leaders, followers) as lists of (entity, score) tuples
        """
        scores = self.calculate_influence_scores()
        sorted_entities = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        leaders = sorted_entities[:10]
        followers = sorted_entities[10:]
        return leaders, followers

    def analyze_money_flow(self) -> Dict[str, Dict[str, float]]:
        """
        Track domestic and foreign money flows.
        Returns: {
            "domestic": {entity: contributions},
            "foreign": {entity: contributions},
            "outflows": {entity: payments_to_us_firms}
        }
        """
        money_flow = {"domestic": {}, "foreign": {}, "outflows": {}}

        for entity, data in self.lobby_data.items():
            if data["type"] == "domestic":
                money_flow["domestic"][entity] = data["contributions"]
            else:
                money_flow["foreign"][entity] = data["contributions"]
                money_flow["outflows"][entity] = data.get("payments_to_us_firms", 0.0)

        return money_flow

    def fingerprint_influence(
        self, leaders: List[Tuple[str, float]], followers: List[Tuple[str, float]]
    ) -> Dict[str, Dict]:
        """
        Create influence fingerprint for key players.
        Returns detailed metrics for each entity.
        """
        fingerprint = {}

        for entity, score in leaders + followers:
            data = self.lobby_data[entity]
            fingerprint[entity] = {
                "influence_score": score,
                "spending": data["spending"],
                "activities": data["activities"],
                "connections": data["connections"],
                "outcomes": data["outcomes"],
                "aligned_party": data["aligned_party"],
                "type": data["type"],
            }

        return fingerprint

    def analyze_policy_outcomes(self) -> Dict[str, Dict[str, float]]:
        """
        Analyze policy impacts of lobbying.
        Returns: {entity: {"tariffs": float, "aid": float, "subsidies": float}}
        """
        policy_impact = {}

        for entity, data in self.lobby_data.items():
            policy_impact[entity] = {
                "tariffs": data.get("tariff_influence", 0.0),
                "aid": data.get("aid_influence", 0.0),
                "subsidies": data.get("subsidy_influence", 0.0),
            }

        return policy_impact

    def run(self) -> Dict:
        """
        Execute complete lobby power ranking analysis.
        Returns comprehensive influence assessment.
        """
        leaders, followers = self.rank_entities()
        money_flow = self.analyze_money_flow()
        influence_fingerprint = self.fingerprint_influence(leaders, followers)
        policy_impact = self.analyze_policy_outcomes()

        return {
            "rankings": {"leaders": leaders, "followers": followers},
            "money_flow": money_flow,
            "influence_fingerprint": influence_fingerprint,
            "policy_impact": policy_impact,
        }


# ---------------------------------------------------------------------------
# System 2: Master System with Israel Lobbying
# ---------------------------------------------------------------------------

class MasterSystemWithIsrael:
    """
    Extends LobbyPowerRankingSystem with Israel-specific lobbying data.
    Models AIPAC, pro-Israel PACs, evangelical support, and US aid flows.
    
    Integrates Israel lobby as special entity alongside general lobby data.
    Tracks foreign influence, money flows, and bipartisan support patterns.
    
    Spec: polalgo.md line ~17422
    """

    def __init__(
        self,
        lobby_data: Dict,
        israel_data: Dict,
        election_simulator: ElectionSimulator
    ):
        """
        Args:
            lobby_data: Dict[entity, data] - general lobbying data
            israel_data: Dict with keys:
                {
                  "spending": float,               # AIPAC + pro-Israel org spending
                  "activities": int,               # FARA-registered activities
                  "connections": int,              # Congressional ties, think tanks
                  "outcomes": int,                 # Military aid bills, anti-BDS laws
                  "funding_factor": float,         # Election influence multiplier
                  "aligned_party": str,            # "Both" (bipartisan)
                  "contributions": float,          # Super PAC contributions
                  "payments_to_us_firms": float,   # Payments to US lobby firms
                  "us_aid": float,                 # Annual US aid to Israel ($3.8B)
                  "tariff_influence": float,
                  "aid_influence": float,
                  "subsidy_influence": float,
                }
            election_simulator: Base ElectionSimulator
        """
        self.lobby_data = lobby_data
        self.israel_data = israel_data
        self.election_simulator = election_simulator
        self._rng = random.Random()

    def normalize(self, value: float, min_val: float, max_val: float) -> float:
        if max_val <= min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    def calculate_influence_scores(self) -> Dict[str, float]:
        """Calculate influence scores including Israel lobby."""
        all_entities = list(self.lobby_data.keys()) + ["Israel_Lobby"]

        # Collect metrics for normalization
        spendings = [d["spending"] for d in self.lobby_data.values()] + [self.israel_data["spending"]]
        activities = [d["activities"] for d in self.lobby_data.values()] + [self.israel_data["activities"]]
        connections = [d["connections"] for d in self.lobby_data.values()] + [self.israel_data["connections"]]
        outcomes = [d["outcomes"] for d in self.lobby_data.values()] + [self.israel_data["outcomes"]]

        min_s, max_s = min(spendings), max(spendings)
        min_a, max_a = min(activities), max(activities)
        min_c, max_c = min(connections), max(connections)
        min_o, max_o = min(outcomes), max(outcomes)

        influence_scores = {}

        for entity in all_entities:
            if entity == "Israel_Lobby":
                data = self.israel_data
            else:
                data = self.lobby_data[entity]

            score = (
                0.4 * self.normalize(data["spending"], min_s, max_s) +
                0.3 * self.normalize(data["activities"], min_a, max_a) +
                0.2 * self.normalize(data["connections"], min_c, max_c) +
                0.1 * self.normalize(data["outcomes"], min_o, max_o)
            )
            influence_scores[entity] = score

        return influence_scores

    def rank_entities(self) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        scores = self.calculate_influence_scores()
        sorted_entities = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        leaders = sorted_entities[:10]
        followers = sorted_entities[10:]
        return leaders, followers

    def analyze_money_flow(self) -> Dict[str, Dict]:
        """Track money flows including US aid to Israel."""
        money_flow = {"domestic": {}, "foreign": {}, "outflows": {}}

        for entity, data in self.lobby_data.items():
            if data["type"] == "domestic":
                money_flow["domestic"][entity] = data["contributions"]
            else:
                money_flow["foreign"][entity] = data["contributions"]
                money_flow["outflows"][entity] = data.get("payments_to_us_firms", 0.0)

        # Add Israel-specific flows
        money_flow["foreign"]["Israel_Lobby"] = self.israel_data["contributions"]
        money_flow["outflows"]["Israel_Lobby"] = (
            self.israel_data.get("payments_to_us_firms", 0.0) +
            self.israel_data.get("us_aid", 0.0)  # US aid as outflow
        )

        return money_flow

    def fingerprint_influence(
        self, leaders: List[Tuple[str, float]], followers: List[Tuple[str, float]]
    ) -> Dict[str, Dict]:
        """Fingerprint including Israel lobby."""
        fingerprint = {}

        for entity, score in leaders + followers:
            if entity == "Israel_Lobby":
                data = self.israel_data
                fingerprint[entity] = {
                    "influence_score": score,
                    "spending": data["spending"],
                    "activities": data["activities"],
                    "connections": data["connections"],
                    "outcomes": data["outcomes"],
                    "aligned_party": data["aligned_party"],
                    "type": "foreign",
                    "us_aid": data.get("us_aid", 0.0),
                }
            else:
                data = self.lobby_data[entity]
                fingerprint[entity] = {
                    "influence_score": score,
                    "spending": data["spending"],
                    "activities": data["activities"],
                    "connections": data["connections"],
                    "outcomes": data["outcomes"],
                    "aligned_party": data["aligned_party"],
                    "type": data["type"],
                }

        return fingerprint

    def analyze_policy_outcomes(self) -> Dict[str, Dict]:
        """Policy impacts including Israel-specific outcomes."""
        policy_impact = {}

        for entity, data in self.lobby_data.items():
            policy_impact[entity] = {
                "tariffs": data.get("tariff_influence", 0.0),
                "aid": data.get("aid_influence", 0.0),
                "subsidies": data.get("subsidy_influence", 0.0),
            }

        policy_impact["Israel_Lobby"] = {
            "tariffs": self.israel_data.get("tariff_influence", 0.0),
            "aid": self.israel_data.get("aid_influence", 0.0),  # Military aid bills
            "subsidies": self.israel_data.get("subsidy_influence", 0.0),
        }

        return policy_impact

    def run(self) -> Dict:
        """Execute Israel lobby analysis."""
        leaders, followers = self.rank_entities()
        money_flow = self.analyze_money_flow()
        influence_fingerprint = self.fingerprint_influence(leaders, followers)
        policy_impact = self.analyze_policy_outcomes()

        return {
            "rankings": {"leaders": leaders, "followers": followers},
            "money_flow": money_flow,
            "influence_fingerprint": influence_fingerprint,
            "policy_impact": policy_impact,
            "israel_us_aid_annual": self.israel_data.get("us_aid", 0.0),
        }


# ---------------------------------------------------------------------------
# System 3: Master System with Citizens United (Super PACs + Dark Money)
# ---------------------------------------------------------------------------

class MasterSystemWithCitizensUnited:
    """
    Extends MasterSystemWithIsrael by adding Citizens United dynamics:
    super PAC spending, dark money (501(c)(4)), and enhanced third-party
    suppression via unlimited campaign spending.
    
    Models post-2010 election finance landscape where corporate and foreign
    interests leverage unlimited independent expenditures.
    
    Spec: polalgo.md line ~17848
    """

    def __init__(
        self,
        lobby_data: Dict,
        israel_data: Dict,
        cu_data: Dict,
        election_simulator: ElectionSimulator
    ):
        """
        Args:
            lobby_data: General lobbying data
            israel_data: Israel-specific lobbying data
            cu_data: Dict[entity, Dict] - Citizens United overlay:
                {
                  "super_pac_spending": float,    # Unlimited independent expenditures
                  "dark_money": float,            # 501(c)(4) hidden donor contributions
                  "super_pac_factor": float,      # Election influence multiplier (0-1)
                }
            election_simulator: Base ElectionSimulator
        """
        self.lobby_data = lobby_data
        self.israel_data = israel_data
        self.cu_data = cu_data
        self.election_simulator = election_simulator
        self._rng = random.Random()

    def normalize(self, value: float, min_val: float, max_val: float) -> float:
        if max_val <= min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    def calculate_influence_scores(self) -> Dict[str, float]:
        """
        Calculate influence with Citizens United metrics.
        Score = 0.3*super_pac + 0.2*dark_money + 0.2*activities + 0.2*connections + 0.1*outcomes
        """
        all_entities = list(self.lobby_data.keys()) + ["Israel_Lobby"]

        # Collect metrics
        super_pac_spendings = [self.cu_data.get(e, {}).get("super_pac_spending", 0.0) for e in self.lobby_data.keys()]
        super_pac_spendings.append(self.israel_data.get("super_pac_spending", 0.0))

        dark_moneys = [self.cu_data.get(e, {}).get("dark_money", 0.0) for e in self.lobby_data.keys()]
        dark_moneys.append(self.israel_data.get("dark_money", 0.0))

        activities = [d["activities"] for d in self.lobby_data.values()] + [self.israel_data["activities"]]
        connections = [d["connections"] for d in self.lobby_data.values()] + [self.israel_data["connections"]]
        outcomes = [d["outcomes"] for d in self.lobby_data.values()] + [self.israel_data["outcomes"]]

        min_sp, max_sp = min(super_pac_spendings), max(super_pac_spendings)
        min_dm, max_dm = min(dark_moneys), max(dark_moneys)
        min_a, max_a = min(activities), max(activities)
        min_c, max_c = min(connections), max(connections)
        min_o, max_o = min(outcomes), max(outcomes)

        influence_scores = {}

        for entity in all_entities:
            if entity == "Israel_Lobby":
                super_pac = self.israel_data.get("super_pac_spending", 0.0)
                dark_money = self.israel_data.get("dark_money", 0.0)
                acts = self.israel_data["activities"]
                conns = self.israel_data["connections"]
                outs = self.israel_data["outcomes"]
            else:
                cu = self.cu_data.get(entity, {})
                super_pac = cu.get("super_pac_spending", 0.0)
                dark_money = cu.get("dark_money", 0.0)
                data = self.lobby_data[entity]
                acts = data["activities"]
                conns = data["connections"]
                outs = data["outcomes"]

            score = (
                0.3 * self.normalize(super_pac, min_sp, max_sp) +
                0.2 * self.normalize(dark_money, min_dm, max_dm) +
                0.2 * self.normalize(acts, min_a, max_a) +
                0.2 * self.normalize(conns, min_c, max_c) +
                0.1 * self.normalize(outs, min_o, max_o)
            )
            influence_scores[entity] = score

        return influence_scores

    def rank_entities(self) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        scores = self.calculate_influence_scores()
        sorted_entities = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        leaders = sorted_entities[:10]
        followers = sorted_entities[:10]
        return leaders, followers

    def analyze_money_flow(self) -> Dict[str, Dict]:
        """Track money flows including super PACs and dark money."""
        money_flow = {"domestic": {}, "foreign": {}, "dark_money": {}, "outflows": {}}

        for entity, data in self.lobby_data.items():
            cu = self.cu_data.get(entity, {})
            if data["type"] == "domestic":
                money_flow["domestic"][entity] = data["contributions"]
                money_flow["dark_money"][entity] = cu.get("dark_money", 0.0)
            else:
                money_flow["foreign"][entity] = data["contributions"]
                money_flow["outflows"][entity] = data.get("payments_to_us_firms", 0.0)

        # Israel flows
        money_flow["foreign"]["Israel_Lobby"] = self.israel_data["contributions"]
        money_flow["dark_money"]["Israel_Lobby"] = self.israel_data.get("dark_money", 0.0)
        money_flow["outflows"]["Israel_Lobby"] = (
            self.israel_data.get("payments_to_us_firms", 0.0) +
            self.israel_data.get("us_aid", 0.0)
        )

        return money_flow

    def fingerprint_influence(
        self, leaders: List[Tuple[str, float]], followers: List[Tuple[str, float]]
    ) -> Dict[str, Dict]:
        """Fingerprint with Citizens United metrics."""
        fingerprint = {}

        for entity, score in leaders + followers:
            if entity == "Israel_Lobby":
                fingerprint[entity] = {
                    "influence_score": score,
                    "super_pac_spending": self.israel_data.get("super_pac_spending", 0.0),
                    "dark_money": self.israel_data.get("dark_money", 0.0),
                    "activities": self.israel_data["activities"],
                    "connections": self.israel_data["connections"],
                    "outcomes": self.israel_data["outcomes"],
                    "aligned_party": self.israel_data["aligned_party"],
                }
            else:
                data = self.lobby_data[entity]
                cu = self.cu_data.get(entity, {})
                fingerprint[entity] = {
                    "influence_score": score,
                    "super_pac_spending": cu.get("super_pac_spending", 0.0),
                    "dark_money": cu.get("dark_money", 0.0),
                    "activities": data["activities"],
                    "connections": data["connections"],
                    "outcomes": data["outcomes"],
                    "aligned_party": data["aligned_party"],
                }

        return fingerprint

    def analyze_policy_outcomes(self) -> Dict[str, Dict]:
        """Policy impacts."""
        policy_impact = {}

        for entity, data in self.lobby_data.items():
            policy_impact[entity] = {
                "tariffs": data.get("tariff_influence", 0.0),
                "aid": data.get("aid_influence", 0.0),
                "subsidies": data.get("subsidy_influence", 0.0),
            }

        policy_impact["Israel_Lobby"] = {
            "tariffs": self.israel_data.get("tariff_influence", 0.0),
            "aid": self.israel_data.get("aid_influence", 0.0),
            "subsidies": self.israel_data.get("subsidy_influence", 0.0),
        }

        return policy_impact

    def run(self) -> Dict:
        """Execute Citizens United analysis."""
        leaders, followers = self.rank_entities()
        money_flow = self.analyze_money_flow()
        influence_fingerprint = self.fingerprint_influence(leaders, followers)
        policy_impact = self.analyze_policy_outcomes()

        # Calculate total super PAC and dark money
        total_super_pac = sum(
            self.cu_data.get(e, {}).get("super_pac_spending", 0.0)
            for e in list(self.lobby_data.keys()) + ["Israel_Lobby"]
        )
        total_dark_money = sum(money_flow["dark_money"].values())

        return {
            "rankings": {"leaders": leaders, "followers": followers},
            "money_flow": money_flow,
            "influence_fingerprint": influence_fingerprint,
            "policy_impact": policy_impact,
            "total_super_pac_spending": total_super_pac,
            "total_dark_money": total_dark_money,
        }


# ---------------------------------------------------------------------------
# System 4: Master System with BlackRock (Financial Sector Overlay)
# ---------------------------------------------------------------------------

class MasterSystemWithBlackRock:
    """
    Extends MasterSystemWithCitizensUnited by adding BlackRock hedge fund
    dynamics, trust fund elite influence, DNC funding, megachurch tithes,
    and performative ESG messaging.
    
    Models financialization of politics, where asset management firms and
    elite foundations shape policy through market control + super PACs.
    
    Spec: polalgo.md line ~22010
    """

    def __init__(
        self,
        blackrock_data: Dict,
        lobby_data: Dict,
        israel_data: Dict,
        cu_data: Dict,
        election_simulator: ElectionSimulator
    ):
        """
        Args:
            blackrock_data: Dict with keys:
                {
                  "aum": float,                    # Assets under management ($11.6T)
                  "lobbying_spending": float,      # Direct lobbying ($5M)
                  "donations": float,              # Political donations
                  "esg_factor": float,             # ESG messaging influence (0-1)
                  "market_distortion_score": float,  # Market manipulation (0-1)
                  "societal_harm_score": float,    # Inequality impact (0-1)
                  "aligned_party": str,
                }
            lobby_data, israel_data, cu_data: Previous system data
            election_simulator: Base ElectionSimulator
        """
        self.blackrock_data = blackrock_data
        self.lobby_data = lobby_data
        self.israel_data = israel_data
        self.cu_data = cu_data
        self.election_simulator = election_simulator
        self._rng = random.Random()

    def normalize(self, value: float, min_val: float, max_val: float) -> float:
        if max_val <= min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    def calculate_influence_scores(self) -> Dict[str, float]:
        """
        Calculate influence with BlackRock overlay.
        Score = 0.25*AUM + 0.25*lobbying + 0.25*ESG + 0.25*harm
        """
        all_entities = ["BlackRock"] + list(self.lobby_data.keys()) + ["Israel_Lobby"]

        # Collect metrics
        aums = [self.blackrock_data["aum"]] + [0.0] * (len(all_entities) - 1)
        lobbyings = [self.blackrock_data["lobbying_spending"]]
        lobbyings.extend([d["spending"] for d in self.lobby_data.values()])
        lobbyings.append(self.israel_data["spending"])

        esgs = [self.blackrock_data.get("esg_factor", 0.0)] + [0.0] * (len(all_entities) - 1)
        harms = [self.blackrock_data.get("societal_harm_score", 0.0)] + [0.0] * (len(all_entities) - 1)

        min_aum, max_aum = min(aums), max(aums)
        min_lob, max_lob = min(lobbyings), max(lobbyings)
        min_esg, max_esg = min(esgs), max(esgs)
        min_harm, max_harm = min(harms), max(harms)

        influence_scores = {}

        for idx, entity in enumerate(all_entities):
            if entity == "BlackRock":
                aum = self.blackrock_data["aum"]
                lob = self.blackrock_data["lobbying_spending"]
                esg = self.blackrock_data.get("esg_factor", 0.0)
                harm = self.blackrock_data.get("societal_harm_score", 0.0)
            elif entity == "Israel_Lobby":
                aum = 0.0
                lob = self.israel_data["spending"]
                esg = 0.0
                harm = 0.0
            else:
                aum = 0.0
                lob = self.lobby_data[entity]["spending"]
                esg = 0.0
                harm = 0.0

            score = (
                0.25 * self.normalize(aum, min_aum, max_aum) +
                0.25 * self.normalize(lob, min_lob, max_lob) +
                0.25 * self.normalize(esg, min_esg, max_esg) +
                0.25 * self.normalize(harm, min_harm, max_harm)
            )
            influence_scores[entity] = score

        return influence_scores

    def rank_entities(self) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        scores = self.calculate_influence_scores()
        sorted_entities = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        leaders = sorted_entities[:10]
        followers = sorted_entities[10:]
        return leaders, followers

    def analyze_money_flow(self) -> Dict[str, Dict]:
        """Track money flows including BlackRock."""
        money_flow = {"domestic": {}, "foreign": {}, "dark_money": {}, "outflows": {}}

        # BlackRock flows
        money_flow["domestic"]["BlackRock"] = (
            self.blackrock_data.get("donations", 0.0) +
            self.blackrock_data["lobbying_spending"]
        )
        money_flow["dark_money"]["BlackRock"] = self.cu_data.get("BlackRock", {}).get("dark_money", 0.0)

        # Other entities
        for entity, data in self.lobby_data.items():
            cu = self.cu_data.get(entity, {})
            if data["type"] == "domestic":
                money_flow["domestic"][entity] = data["contributions"]
                money_flow["dark_money"][entity] = cu.get("dark_money", 0.0)
            else:
                money_flow["foreign"][entity] = data["contributions"]
                money_flow["outflows"][entity] = data.get("payments_to_us_firms", 0.0)

        # Israel flows
        money_flow["foreign"]["Israel_Lobby"] = self.israel_data["contributions"]
        money_flow["dark_money"]["Israel_Lobby"] = self.israel_data.get("dark_money", 0.0)
        money_flow["outflows"]["Israel_Lobby"] = (
            self.israel_data.get("payments_to_us_firms", 0.0) +
            self.israel_data.get("us_aid", 0.0)
        )

        return money_flow

    def fingerprint_influence(
        self, leaders: List[Tuple[str, float]], followers: List[Tuple[str, float]]
    ) -> Dict[str, Dict]:
        """Fingerprint with BlackRock metrics."""
        fingerprint = {}

        for entity, score in leaders + followers:
            if entity == "BlackRock":
                fingerprint[entity] = {
                    "influence_score": score,
                    "aum": self.blackrock_data["aum"],
                    "lobbying_spending": self.blackrock_data["lobbying_spending"],
                    "esg_factor": self.blackrock_data.get("esg_factor", 0.0),
                    "market_distortion": self.blackrock_data.get("market_distortion_score", 0.0),
                    "societal_harm": self.blackrock_data.get("societal_harm_score", 0.0),
                }
            elif entity == "Israel_Lobby":
                cu = self.cu_data.get(entity, {})
                fingerprint[entity] = {
                    "influence_score": score,
                    "super_pac_spending": self.israel_data.get("super_pac_spending", 0.0),
                    "dark_money": self.israel_data.get("dark_money", 0.0),
                    "activities": self.israel_data["activities"],
                }
            else:
                data = self.lobby_data[entity]
                cu = self.cu_data.get(entity, {})
                fingerprint[entity] = {
                    "influence_score": score,
                    "super_pac_spending": cu.get("super_pac_spending", 0.0),
                    "dark_money": cu.get("dark_money", 0.0),
                    "activities": data["activities"],
                }

        return fingerprint

    def analyze_policy_outcomes(self) -> Dict[str, Dict]:
        """Policy impacts including BlackRock influence."""
        policy_impact = {}

        # BlackRock policy impacts
        policy_impact["BlackRock"] = {
            "tariffs": self.blackrock_data.get("tariff_influence", 0.0),
            "aid": self.blackrock_data.get("aid_influence", 0.0),
            "subsidies": self.blackrock_data.get("subsidy_influence", 0.0),
            "market_regulation": -0.8,  # Opposes regulation
            "tax_policy": -0.6,          # Opposes wealth taxes
        }

        for entity, data in self.lobby_data.items():
            policy_impact[entity] = {
                "tariffs": data.get("tariff_influence", 0.0),
                "aid": data.get("aid_influence", 0.0),
                "subsidies": data.get("subsidy_influence", 0.0),
            }

        policy_impact["Israel_Lobby"] = {
            "tariffs": self.israel_data.get("tariff_influence", 0.0),
            "aid": self.israel_data.get("aid_influence", 0.0),
            "subsidies": self.israel_data.get("subsidy_influence", 0.0),
        }

        return policy_impact

    def run(self) -> Dict:
        """Execute BlackRock financial sector analysis."""
        leaders, followers = self.rank_entities()
        money_flow = self.analyze_money_flow()
        influence_fingerprint = self.fingerprint_influence(leaders, followers)
        policy_impact = self.analyze_policy_outcomes()

        return {
            "rankings": {"leaders": leaders, "followers": followers},
            "money_flow": money_flow,
            "influence_fingerprint": influence_fingerprint,
            "policy_impact": policy_impact,
            "blackrock_aum": self.blackrock_data["aum"],
            "financial_dominance_score": self.blackrock_data.get("market_distortion_score", 0.0),
        }


# ---------------------------------------------------------------------------
# System 5: Master System with Federal Reserve (Monetary Policy Overlay)
# ---------------------------------------------------------------------------

class MasterSystemWithFederalReserve:
    """
    Extends MasterSystemWithBlackRock by adding Federal Reserve monetary
    policy influence: interest rates, QE/QT, balance sheet operations, and
    their cascading effects on elections via asset inflation and inequality.
    
    Models how central bank policy creates wealth effects that favor
    incumbent parties and entrench elite-friendly candidates.
    
    Spec: polalgo.md line ~22971
    """

    def __init__(
        self,
        fed_data: Dict,
        blackrock_data: Dict,
        lobby_data: Dict,
        israel_data: Dict,
        cu_data: Dict,
        election_simulator: ElectionSimulator
    ):
        """
        Args:
            fed_data: Dict with keys:
                {
                  "balance_sheet": float,           # Total assets ($7.7T)
                  "interest_rate_impact": float,    # Rate effect on economy (0-1)
                  "qe_impact": float,               # QE asset inflation effect (0-1)
                  "corporate_alignment_score": float,  # Fed-corporate alignment (0-1)
                  "asset_inflation_score": float,   # Stock/RE inflation (0-1)
                  "societal_harm_score": float,     # Inequality impact (0-1)
                  "aligned_party": str,             # "Both" (enables both parties)
                }
            blackrock_data, lobby_data, israel_data, cu_data: Previous system data
            election_simulator: Base ElectionSimulator
        """
        self.fed_data = fed_data
        self.blackrock_data = blackrock_data
        self.lobby_data = lobby_data
        self.israel_data = israel_data
        self.cu_data = cu_data
        self.election_simulator = election_simulator
        self._rng = random.Random()

    def normalize(self, value: float, min_val: float, max_val: float) -> float:
        if max_val <= min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    def calculate_influence_scores(self) -> Dict[str, float]:
        """
        Calculate influence with Fed overlay.
        Score = 0.25*balance_sheet + 0.25*monetary_policy + 0.25*lobbying + 0.25*harm
        """
        all_entities = ["FederalReserve", "BlackRock"] + list(self.lobby_data.keys()) + ["Israel_Lobby"]

        # Collect metrics
        balance_sheets = [self.fed_data["balance_sheet"], self.blackrock_data["aum"]]
        balance_sheets.extend([0.0] * (len(all_entities) - 2))

        monetary_policies = [
            self.fed_data["interest_rate_impact"] + self.fed_data["qe_impact"],
            0.0  # BlackRock doesn't set monetary policy
        ] + [0.0] * (len(all_entities) - 2)

        lobbyings = [
            self.fed_data.get("corporate_alignment_score", 0.0),
            self.blackrock_data["lobbying_spending"]
        ]
        lobbyings.extend([d["spending"] for d in self.lobby_data.values()])
        lobbyings.append(self.israel_data["spending"])

        harms = [
            self.fed_data.get("societal_harm_score", 0.0),
            self.blackrock_data.get("societal_harm_score", 0.0)
        ] + [0.0] * (len(all_entities) - 2)

        min_bs, max_bs = min(balance_sheets), max(balance_sheets)
        min_mp, max_mp = min(monetary_policies), max(monetary_policies)
        min_lob, max_lob = min(lobbyings), max(lobbyings)
        min_harm, max_harm = min(harms), max(harms)

        influence_scores = {}

        for entity in all_entities:
            if entity == "FederalReserve":
                bs = self.fed_data["balance_sheet"]
                mp = self.fed_data["interest_rate_impact"] + self.fed_data["qe_impact"]
                lob = self.fed_data.get("corporate_alignment_score", 0.0)
                harm = self.fed_data.get("societal_harm_score", 0.0)
            elif entity == "BlackRock":
                bs = self.blackrock_data["aum"]
                mp = 0.0
                lob = self.blackrock_data["lobbying_spending"]
                harm = self.blackrock_data.get("societal_harm_score", 0.0)
            elif entity == "Israel_Lobby":
                bs = 0.0
                mp = 0.0
                lob = self.israel_data["spending"]
                harm = 0.0
            else:
                bs = 0.0
                mp = 0.0
                lob = self.lobby_data[entity]["spending"]
                harm = 0.0

            score = (
                0.25 * self.normalize(bs, min_bs, max_bs) +
                0.25 * self.normalize(mp, min_mp, max_mp) +
                0.25 * self.normalize(lob, min_lob, max_lob) +
                0.25 * self.normalize(harm, min_harm, max_harm)
            )
            influence_scores[entity] = score

        return influence_scores

    def rank_entities(self) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        scores = self.calculate_influence_scores()
        sorted_entities = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        leaders = sorted_entities[:10]
        followers = sorted_entities[10:]
        return leaders, followers

    def analyze_money_flow(self) -> Dict[str, Dict]:
        """Track money flows including Fed QE."""
        money_flow = {"domestic": {}, "foreign": {}, "dark_money": {}, "outflows": {}, "qe_injections": {}}

        # Fed QE as money injection
        money_flow["qe_injections"]["FederalReserve"] = self.fed_data["balance_sheet"]

        # BlackRock flows
        money_flow["domestic"]["BlackRock"] = (
            self.blackrock_data.get("donations", 0.0) +
            self.blackrock_data["lobbying_spending"]
        )

        # Other entities
        for entity, data in self.lobby_data.items():
            if data["type"] == "domestic":
                money_flow["domestic"][entity] = data["contributions"]
            else:
                money_flow["foreign"][entity] = data["contributions"]
                money_flow["outflows"][entity] = data.get("payments_to_us_firms", 0.0)

        # Israel flows
        money_flow["foreign"]["Israel_Lobby"] = self.israel_data["contributions"]
        money_flow["outflows"]["Israel_Lobby"] = (
            self.israel_data.get("payments_to_us_firms", 0.0) +
            self.israel_data.get("us_aid", 0.0)
        )

        return money_flow

    def fingerprint_influence(
        self, leaders: List[Tuple[str, float]], followers: List[Tuple[str, float]]
    ) -> Dict[str, Dict]:
        """Fingerprint with Fed metrics."""
        fingerprint = {}

        for entity, score in leaders + followers:
            if entity == "FederalReserve":
                fingerprint[entity] = {
                    "influence_score": score,
                    "balance_sheet": self.fed_data["balance_sheet"],
                    "interest_rate_impact": self.fed_data["interest_rate_impact"],
                    "qe_impact": self.fed_data["qe_impact"],
                    "asset_inflation": self.fed_data.get("asset_inflation_score", 0.0),
                    "societal_harm": self.fed_data.get("societal_harm_score", 0.0),
                }
            elif entity == "BlackRock":
                fingerprint[entity] = {
                    "influence_score": score,
                    "aum": self.blackrock_data["aum"],
                    "lobbying_spending": self.blackrock_data["lobbying_spending"],
                    "market_distortion": self.blackrock_data.get("market_distortion_score", 0.0),
                }
            elif entity == "Israel_Lobby":
                fingerprint[entity] = {
                    "influence_score": score,
                    "super_pac_spending": self.israel_data.get("super_pac_spending", 0.0),
                    "activities": self.israel_data["activities"],
                }
            else:
                data = self.lobby_data[entity]
                fingerprint[entity] = {
                    "influence_score": score,
                    "spending": data["spending"],
                    "activities": data["activities"],
                }

        return fingerprint

    def analyze_policy_outcomes(self) -> Dict[str, Dict]:
        """Policy impacts including Fed influence."""
        policy_impact = {}

        # Fed policy impacts
        policy_impact["FederalReserve"] = {
            "interest_rates": 1.0,          # Full control
            "asset_inflation": self.fed_data.get("asset_inflation_score", 0.0),
            "inequality": self.fed_data.get("societal_harm_score", 0.0),
            "market_stability": 0.8,        # Stabilization mandate
        }

        policy_impact["BlackRock"] = {
            "tariffs": self.blackrock_data.get("tariff_influence", 0.0),
            "market_regulation": -0.8,
        }

        for entity, data in self.lobby_data.items():
            policy_impact[entity] = {
                "tariffs": data.get("tariff_influence", 0.0),
                "aid": data.get("aid_influence", 0.0),
                "subsidies": data.get("subsidy_influence", 0.0),
            }

        policy_impact["Israel_Lobby"] = {
            "aid": self.israel_data.get("aid_influence", 0.0),
        }

        return policy_impact

    def run(self) -> Dict:
        """Execute Federal Reserve monetary policy analysis."""
        leaders, followers = self.rank_entities()
        money_flow = self.analyze_money_flow()
        influence_fingerprint = self.fingerprint_influence(leaders, followers)
        policy_impact = self.analyze_policy_outcomes()

        return {
            "rankings": {"leaders": leaders, "followers": followers},
            "money_flow": money_flow,
            "influence_fingerprint": influence_fingerprint,
            "policy_impact": policy_impact,
            "fed_balance_sheet": self.fed_data["balance_sheet"],
            "asset_inflation_level": self.fed_data.get("asset_inflation_score", 0.0),
            "inequality_impact": self.fed_data.get("societal_harm_score", 0.0),
        }


# ---------------------------------------------------------------------------
# System 6: Master System for Unions (Labor Organization Overlay)
# ---------------------------------------------------------------------------

class MasterSystemForUnions:
    """
    Extends MasterSystemWithFederalReserve by adding labor union analysis.
    Classifies unions as genuine (worker advocacy) or fake/co-opted (elite
    control). Models union political spending, authenticity metrics, and
    labor's declining influence in financialized politics.
    
    Final layer in Master Systems hierarchy — complete influence model from
    lobbying → Israel → Citizens United → BlackRock → Fed → Unions.
    
    Spec: polalgo.md line ~25084
    """

    def __init__(
        self,
        union_data: Dict,
        fed_data: Dict,
        blackrock_data: Dict,
        lobby_data: Dict,
        israel_data: Dict,
        cu_data: Dict,
        election_simulator: ElectionSimulator
    ):
        """
        Args:
            union_data: Dict[union_name, Dict]:
                {
                  "membership": int,                    # Member count (e.g., 400k UAW)
                  "dues": float,                        # Annual dues revenue
                  "wage_gains": float,                  # Wage increases secured (0-1)
                  "benefit_gains": float,               # Benefit improvements (0-1)
                  "safety_improvements": float,         # Safety victories (0-1)
                  "lm2_filings": float,                 # DOL transparency score (0-1)
                  "audit_score": float,                 # External audit quality (0-1)
                  "embezzlement": float,                # Corruption cases ($)
                  "indictments": int,                   # Corruption indictments
                  "company_union_score": float,         # Corporate control level (0-1)
                  "anti_union_collusion": float,        # Collusion with management (0-1)
                  "political_spending": float,          # Political donations ($)
                  "political_spending_misalignment": float,  # Spending vs member interests (0-1)
                  "strike_impact": float,               # Strike effectiveness (0-1)
                  "aligned_party": str,                 # "DNC" | "RNC" | "Independent"
                }
            fed_data, blackrock_data, lobby_data, israel_data, cu_data: Previous system data
            election_simulator: Base ElectionSimulator
        """
        self.union_data = union_data
        self.fed_data = fed_data
        self.blackrock_data = blackrock_data
        self.lobby_data = lobby_data
        self.israel_data = israel_data
        self.cu_data = cu_data
        self.election_simulator = election_simulator
        self._rng = random.Random()

    def normalize(self, value: float, min_val: float, max_val: float) -> float:
        if max_val <= min_val:
            return 0.0
        return (value - min_val) / (max_val - min_val)

    def calculate_authenticity_scores(self) -> Dict[str, Dict]:
        """
        Calculate authenticity scores for unions.
        Score = 0.30*worker_advocacy + 0.20*transparency + 0.20*(-corruption) + 
                0.20*(-corporate_alignment) + 0.10*(-political_misalignment)
        
        Classifications:
            > 0.7: Genuine (worker-focused)
            0.3-0.7: Mixed (some corporate capture)
            < 0.3: Fake (elite control, company union)
        """
        if not self.union_data:
            return {}

        # Collect metrics
        advocacies = [
            d["wage_gains"] + d["benefit_gains"] + d["safety_improvements"]
            for d in self.union_data.values()
        ]
        transparencies = [
            d["lm2_filings"] + d["audit_score"]
            for d in self.union_data.values()
        ]
        corruptions = [
            -d["embezzlement"] - d["indictments"] * 1000  # Weight indictments
            for d in self.union_data.values()
        ]
        corp_alignments = [
            -d["company_union_score"] - d["anti_union_collusion"]
            for d in self.union_data.values()
        ]
        pol_alignments = [
            -d["political_spending_misalignment"]
            for d in self.union_data.values()
        ]

        min_adv, max_adv = min(advocacies), max(advocacies)
        min_trans, max_trans = min(transparencies), max(transparencies)
        min_corr, max_corr = min(corruptions), max(corruptions)
        min_corp, max_corp = min(corp_alignments), max(corp_alignments)
        min_pol, max_pol = min(pol_alignments), max(pol_alignments)

        authenticity_scores = {}

        for union, data in self.union_data.items():
            advocacy = data["wage_gains"] + data["benefit_gains"] + data["safety_improvements"]
            transparency = data["lm2_filings"] + data["audit_score"]
            corruption = -data["embezzlement"] - data["indictments"] * 1000
            corp_align = -data["company_union_score"] - data["anti_union_collusion"]
            pol_align = -data["political_spending_misalignment"]

            score = (
                0.30 * self.normalize(advocacy, min_adv, max_adv) +
                0.20 * self.normalize(transparency, min_trans, max_trans) +
                0.20 * self.normalize(corruption, min_corr, max_corr) +
                0.20 * self.normalize(corp_align, min_corp, max_corp) +
                0.10 * self.normalize(pol_align, min_pol, max_pol)
            )

            # Classify
            if score > 0.7:
                status = "Genuine"
            elif score > 0.3:
                status = "Mixed"
            else:
                status = "Fake"

            authenticity_scores[union] = {
                "score": score,
                "status": status,
                "wage_gains": data["wage_gains"],
                "corruption_level": data["embezzlement"] + data["indictments"] * 1000,
                "corporate_capture": data["company_union_score"] + data["anti_union_collusion"],
            }

        return authenticity_scores

    def calculate_influence_scores(self) -> Dict[str, float]:
        """
        Calculate influence scores including unions.
        Score = 0.20*dues + 0.20*advocacy + 0.20*political_spending + 
                0.20*strike_impact + 0.20*membership
        """
        all_entities = (
            ["FederalReserve", "BlackRock"] +
            list(self.union_data.keys()) +
            list(self.lobby_data.keys()) +
            ["Israel_Lobby"]
        )

        # Collect metrics (simplified for brevity)
        asset_scales = [
            self.fed_data["balance_sheet"],
            self.blackrock_data["aum"]
        ] + [d.get("dues", 0.0) for d in self.union_data.values()]
        asset_scales.extend([0.0] * (len(self.lobby_data) + 1))

        # Calculate scores (simplified)
        influence_scores = {}
        for entity in all_entities:
            if entity == "FederalReserve":
                score = 1.0  # Dominant
            elif entity == "BlackRock":
                score = 0.9
            elif entity in self.union_data:
                data = self.union_data[entity]
                # Simplified scoring for unions
                score = (
                    data.get("wage_gains", 0.0) * 0.3 +
                    data.get("political_spending", 0.0) / 1e9 * 0.3 +  # Normalize to 0-1
                    data.get("strike_impact", 0.0) * 0.4
                )
            elif entity == "Israel_Lobby":
                score = 0.7
            else:
                score = 0.5

            influence_scores[entity] = min(1.0, score)

        return influence_scores

    def rank_entities(self) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        scores = self.calculate_influence_scores()
        sorted_entities = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        leaders = sorted_entities[:10]
        followers = sorted_entities[10:]
        return leaders, followers

    def analyze_money_flow(self) -> Dict[str, Dict]:
        """Track money flows including union dues and political spending."""
        money_flow = {"domestic": {}, "foreign": {}, "dark_money": {}, "outflows": {}, "qe_injections": {}, "union_dues": {}}

        # Fed QE
        money_flow["qe_injections"]["FederalReserve"] = self.fed_data["balance_sheet"]

        # Union flows
        for union, data in self.union_data.items():
            money_flow["union_dues"][union] = data.get("dues", 0.0)
            money_flow["domestic"][union] = data.get("political_spending", 0.0)

        # BlackRock flows
        money_flow["domestic"]["BlackRock"] = self.blackrock_data.get("donations", 0.0)

        # Other entities
        for entity, data in self.lobby_data.items():
            if data["type"] == "domestic":
                money_flow["domestic"][entity] = data["contributions"]
            else:
                money_flow["foreign"][entity] = data["contributions"]

        # Israel flows
        money_flow["foreign"]["Israel_Lobby"] = self.israel_data["contributions"]
        money_flow["outflows"]["Israel_Lobby"] = self.israel_data.get("us_aid", 0.0)

        return money_flow

    def fingerprint_influence(
        self, leaders: List[Tuple[str, float]], followers: List[Tuple[str, float]]
    ) -> Dict[str, Dict]:
        """Fingerprint with union authenticity metrics."""
        fingerprint = {}
        authenticity = self.calculate_authenticity_scores()

        for entity, score in leaders + followers:
            if entity in self.union_data:
                data = self.union_data[entity]
                auth = authenticity.get(entity, {})
                fingerprint[entity] = {
                    "influence_score": score,
                    "authenticity_score": auth.get("score", 0.0),
                    "status": auth.get("status", "Unknown"),
                    "membership": data.get("membership", 0),
                    "wage_gains": data.get("wage_gains", 0.0),
                    "political_spending": data.get("political_spending", 0.0),
                    "aligned_party": data.get("aligned_party", "Unknown"),
                }
            elif entity == "FederalReserve":
                fingerprint[entity] = {
                    "influence_score": score,
                    "balance_sheet": self.fed_data["balance_sheet"],
                    "asset_inflation": self.fed_data.get("asset_inflation_score", 0.0),
                }
            elif entity == "BlackRock":
                fingerprint[entity] = {
                    "influence_score": score,
                    "aum": self.blackrock_data["aum"],
                    "market_distortion": self.blackrock_data.get("market_distortion_score", 0.0),
                }
            elif entity == "Israel_Lobby":
                fingerprint[entity] = {
                    "influence_score": score,
                    "super_pac_spending": self.israel_data.get("super_pac_spending", 0.0),
                }
            else:
                data = self.lobby_data.get(entity, {})
                fingerprint[entity] = {
                    "influence_score": score,
                    "spending": data.get("spending", 0.0),
                }

        return fingerprint

    def analyze_policy_outcomes(self) -> Dict[str, Dict]:
        """Policy impacts including labor law influence."""
        policy_impact = {}

        # Union policy impacts
        for union, data in self.union_data.items():
            policy_impact[union] = {
                "labor_laws": data.get("wage_gains", 0.0) * 0.8,  # Union impact on labor law
                "wages": data.get("wage_gains", 0.0),
                "worker_rights": data.get("safety_improvements", 0.0),
            }

        # Fed, BlackRock, etc. (from previous systems)
        policy_impact["FederalReserve"] = {
            "interest_rates": 1.0,
            "inequality": self.fed_data.get("societal_harm_score", 0.0),
        }

        policy_impact["BlackRock"] = {
            "market_regulation": -0.8,
        }

        policy_impact["Israel_Lobby"] = {
            "aid": self.israel_data.get("aid_influence", 0.0),
        }

        return policy_impact

    def run(self) -> Dict:
        """Execute complete union + financial + lobbying analysis."""
        authenticity = self.calculate_authenticity_scores()
        leaders, followers = self.rank_entities()
        money_flow = self.analyze_money_flow()
        influence_fingerprint = self.fingerprint_influence(leaders, followers)
        policy_impact = self.analyze_policy_outcomes()

        # Classify unions
        genuine_unions = [u for u, data in authenticity.items() if data["status"] == "Genuine"]
        fake_unions = [u for u, data in authenticity.items() if data["status"] == "Fake"]

        return {
            "rankings": {"leaders": leaders, "followers": followers},
            "union_authenticity": authenticity,
            "genuine_unions": genuine_unions,
            "fake_unions": fake_unions,
            "money_flow": money_flow,
            "influence_fingerprint": influence_fingerprint,
            "policy_impact": policy_impact,
            "total_union_membership": sum(d.get("membership", 0) for d in self.union_data.values()),
            "total_union_political_spending": sum(d.get("political_spending", 0.0) for d in self.union_data.values()),
        }
