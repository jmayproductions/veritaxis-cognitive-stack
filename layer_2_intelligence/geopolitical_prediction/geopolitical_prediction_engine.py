"""
Geopolitical Prediction Engine (GPE) v1.0
Layer 2 Intelligence — Stack AB: ESE → IAL → DWI → NTS → CFE → ESA → GPE

Spec source: MODULE_REGISTRY.md M-182, veritlogicaddon1.md

Implements MDP/POMDP/Bayesian foreign policy prediction for 15 countries:
  Israel, US, UK, India, Iran, Saudi Arabia, Argentina, Australia, Canada,
  Cuba, France, Mexico, Switzerland, BRICS block, EU block.

Core classes:
  GeopoliticalMDPEngine       — full MDP value iteration per country
  GeopoliticalPOMDPEngine     — POMDP belief-state foreign policy predictor
  BayesianForeignPolicyPredictor — CPT-based Bayesian updating
  CountrySpecificCPT          — conditional probability tables per country
  BRICSBlockMDP, EUBlockMDP   — coalition-level MDPs

Cross-hooks: M-011 geo_pol, M-036 BIE, M-038 GTE, M-037 CRE, M-175 DWI, M-176 IAL
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Actions & States
# ---------------------------------------------------------------------------

class GeopoliticalAction(str, Enum):
    DIPLOMATIC_ENGAGEMENT   = "Diplomatic Engagement"
    ECONOMIC_SANCTIONS      = "Economic Sanctions"
    MILITARY_POSTURE        = "Military Posture"
    PROXY_CONFLICT          = "Proxy Conflict"
    ALLIANCE_STRENGTHENING  = "Alliance Strengthening"
    INTERNAL_CONSOLIDATION  = "Internal Consolidation"
    INFORMATION_WARFARE     = "Information Warfare"
    ECONOMIC_INVESTMENT     = "Economic Investment"
    WITHDRAWAL              = "Strategic Withdrawal"
    CEASEFIRE_NEGOTIATION   = "Ceasefire/Negotiation"


class GeopoliticalState(str, Enum):
    STABLE_ALLIED    = "Stable Allied"
    STABLE_NEUTRAL   = "Stable Neutral"
    STABLE_HOSTILE   = "Stable Hostile"
    UNSTABLE_ALLIED  = "Unstable Allied"
    UNSTABLE_NEUTRAL = "Unstable Neutral"
    UNSTABLE_HOSTILE = "Unstable Hostile"
    CRISIS           = "Crisis"
    COLLAPSE         = "Collapse"


# ---------------------------------------------------------------------------
# MDP Framework
# ---------------------------------------------------------------------------

@dataclass
class MDPPolicy:
    """Optimal policy from MDP value iteration."""
    country_id: str
    state_actions: Dict[str, str]    # state → optimal action
    value_function: Dict[str, float] # state → expected value
    iterations: int


class GeopoliticalMDPEngine:
    """
    Full MDP with value iteration for a geopolitical actor.

    States: GeopoliticalState (8 states)
    Actions: GeopoliticalAction (10 actions)
    Reward function: domain-specific per country profile
    Discount factor: γ = 0.90
    """

    GAMMA = 0.90
    MAX_ITER = 100
    CONVERGENCE_THRESHOLD = 1e-4

    def __init__(self) -> None:
        self._state_space  = [s.value for s in GeopoliticalState]
        self._action_space = [a.value for a in GeopoliticalAction]

    def solve(
        self,
        country_id: str,
        reward_matrix: Dict[str, Dict[str, float]],   # state → action → reward
        transition_matrix: Dict[str, Dict[str, Dict[str, float]]],  # state → action → state' → prob
    ) -> MDPPolicy:
        """Value iteration until convergence."""
        V: Dict[str, float] = {s: 0.0 for s in self._state_space}
        policy: Dict[str, str] = {s: self._action_space[0] for s in self._state_space}

        for iteration in range(self.MAX_ITER):
            delta = 0.0
            for s in self._state_space:
                best_val = float("-inf")
                best_act = self._action_space[0]
                for a in self._action_space:
                    r = reward_matrix.get(s, {}).get(a, 0.0)
                    future = sum(
                        prob * V.get(s_prime, 0.0)
                        for s_prime, prob in
                        transition_matrix.get(s, {}).get(a, {}).items()
                    )
                    val = r + self.GAMMA * future
                    if val > best_val:
                        best_val = val
                        best_act = a
                delta = max(delta, abs(best_val - V[s]))
                V[s] = best_val
                policy[s] = best_act
            if delta < self.CONVERGENCE_THRESHOLD:
                break

        return MDPPolicy(
            country_id=country_id,
            state_actions=policy,
            value_function=V,
            iterations=iteration + 1,
        )

    def _default_reward(self, country_id: str) -> Dict[str, Dict[str, float]]:
        """Generic reward matrix — country-specific subclasses override."""
        base = {}
        for s in self._state_space:
            base[s] = {a: 0.0 for a in self._action_space}
            # Stable states reward engagement
            if "Stable" in s:
                base[s][GeopoliticalAction.DIPLOMATIC_ENGAGEMENT.value] = 3.0
                base[s][GeopoliticalAction.ECONOMIC_INVESTMENT.value]   = 4.0
            # Crisis state rewards ceasefire
            if s == GeopoliticalState.CRISIS.value:
                base[s][GeopoliticalAction.CEASEFIRE_NEGOTIATION.value] = 5.0
                base[s][GeopoliticalAction.MILITARY_POSTURE.value]      = -2.0
            # Hostile states reward alliance building
            if "Hostile" in s:
                base[s][GeopoliticalAction.ALLIANCE_STRENGTHENING.value] = 3.5
                base[s][GeopoliticalAction.ECONOMIC_SANCTIONS.value]     = 2.0
        return base

    def _default_transition(self) -> Dict[str, Dict[str, Dict[str, float]]]:
        """Simplified symmetric transition matrix."""
        T: Dict[str, Dict[str, Dict[str, float]]] = {}
        for s in self._state_space:
            T[s] = {}
            for a in self._action_space:
                # Default: 60% stay, 20% improve, 20% worsen
                T[s][a] = {s: 0.60}
                idx = self._state_space.index(s)
                better = self._state_space[max(0, idx - 1)]
                worse  = self._state_space[min(len(self._state_space) - 1, idx + 1)]
                T[s][a][better] = T[s][a].get(better, 0) + 0.20
                T[s][a][worse]  = T[s][a].get(worse, 0)  + 0.20
        return T

    def solve_default(self, country_id: str) -> MDPPolicy:
        return self.solve(
            country_id,
            self._default_reward(country_id),
            self._default_transition(),
        )


# ---------------------------------------------------------------------------
# POMDP Engine (extends nation_fingerprint POMDP)
# ---------------------------------------------------------------------------

@dataclass
class GeopoliticalPOMDPResult:
    country_id: str
    current_belief: Dict[str, float]   # state → probability
    recommended_action: GeopoliticalAction
    action_confidence: float            # 0-1
    horizon_3_prediction: str          # most likely state in 3 periods


class GeopoliticalPOMDPEngine:
    """
    POMDP-based foreign policy predictor.
    Uses belief propagation from nation_fingerprint POMDPState pattern.
    """

    _DEFAULT_OBSERVATION_MODELS: Dict[str, Dict[str, float]] = {
        "military_escalation": {
            "Stable Neutral": 0.05, "Stable Hostile": 0.20,
            "Unstable Hostile": 0.50, "Crisis": 0.80, "Collapse": 0.60,
            "Stable Allied": 0.02, "Unstable Allied": 0.15, "Unstable Neutral": 0.25,
        },
        "diplomatic_breakthrough": {
            "Stable Allied": 0.80, "Stable Neutral": 0.40,
            "Unstable Allied": 0.50, "Unstable Neutral": 0.25,
            "Stable Hostile": 0.10, "Unstable Hostile": 0.05,
            "Crisis": 0.30, "Collapse": 0.05,
        },
        "economic_deterioration": {
            "Collapse": 0.80, "Crisis": 0.50, "Unstable Hostile": 0.40,
            "Unstable Neutral": 0.30, "Stable Hostile": 0.20,
            "Unstable Allied": 0.20, "Stable Neutral": 0.05, "Stable Allied": 0.02,
        },
    }

    def predict(
        self,
        country_id: str,
        initial_belief: Dict[str, float],
        observation: str,
    ) -> GeopoliticalPOMDPResult:
        obs_model = self._DEFAULT_OBSERVATION_MODELS.get(observation, {
            s: 0.125 for s in initial_belief
        })
        # Bayesian update
        unnorm = {s: obs_model.get(s, 0.1) * p for s, p in initial_belief.items()}
        total = sum(unnorm.values()) or 1.0
        updated_belief = {s: v / total for s, v in unnorm.items()}

        # Best action from belief
        action = self._best_action(updated_belief)
        confidence = max(updated_belief.values())

        # 3-period horizon: propagate belief 3 times with neutral observation
        horizon = dict(updated_belief)
        for _ in range(3):
            horizon = self._propagate(horizon)
        horizon_state = max(horizon, key=horizon.__getitem__)

        return GeopoliticalPOMDPResult(
            country_id=country_id,
            current_belief=updated_belief,
            recommended_action=action,
            action_confidence=confidence,
            horizon_3_prediction=horizon_state,
        )

    def _best_action(self, belief: Dict[str, float]) -> GeopoliticalAction:
        """Select action based on dominant belief state."""
        dominant = max(belief, key=belief.__getitem__)
        action_map = {
            "Stable Allied":    GeopoliticalAction.ECONOMIC_INVESTMENT,
            "Stable Neutral":   GeopoliticalAction.DIPLOMATIC_ENGAGEMENT,
            "Stable Hostile":   GeopoliticalAction.ALLIANCE_STRENGTHENING,
            "Unstable Allied":  GeopoliticalAction.ALLIANCE_STRENGTHENING,
            "Unstable Neutral": GeopoliticalAction.DIPLOMATIC_ENGAGEMENT,
            "Unstable Hostile": GeopoliticalAction.ECONOMIC_SANCTIONS,
            "Crisis":           GeopoliticalAction.CEASEFIRE_NEGOTIATION,
            "Collapse":         GeopoliticalAction.WITHDRAWAL,
        }
        return action_map.get(dominant, GeopoliticalAction.DIPLOMATIC_ENGAGEMENT)

    def _propagate(self, belief: Dict[str, float]) -> Dict[str, float]:
        """One-step neutral belief propagation."""
        states = list(belief.keys())
        new_b: Dict[str, float] = {s: 0.0 for s in states}
        for s, p in belief.items():
            idx = states.index(s)
            new_b[s] += p * 0.70
            if idx > 0:
                new_b[states[idx-1]] += p * 0.15
            if idx < len(states)-1:
                new_b[states[idx+1]] += p * 0.15
        total = sum(new_b.values()) or 1.0
        return {s: v / total for s, v in new_b.items()}


# ---------------------------------------------------------------------------
# Bayesian Foreign Policy Predictor + CPTs
# ---------------------------------------------------------------------------

@dataclass
class CountrySpecificCPT:
    """Conditional Probability Table for a country."""
    country_id: str
    # P(outcome | action, current_state)
    # outcome ∈ {stability_gain, conflict_risk, alliance_gain, economic_gain}
    cpt: Dict[str, Dict[str, Dict[str, float]]]   # action → state → outcome → prob


# Pre-built CPTs for key countries
def _build_default_cpt(country_id: str, hawkish_bias: float = 0.0) -> CountrySpecificCPT:
    """Build generic CPT with optional hawkish bias (0-1)."""
    actions = [a.value for a in GeopoliticalAction]
    states  = [s.value for s in GeopoliticalState]
    outcomes = ["stability_gain", "conflict_risk", "alliance_gain", "economic_gain"]

    cpt: Dict[str, Dict[str, Dict[str, float]]] = {}
    for a in actions:
        cpt[a] = {}
        for s in states:
            # Base probabilities
            base = {
                "stability_gain": 0.25,
                "conflict_risk":  0.25 + hawkish_bias * 0.15,
                "alliance_gain":  0.25,
                "economic_gain":  0.25 - hawkish_bias * 0.15,
            }
            # Action-specific adjustments
            if "Diplomatic" in a:
                base["stability_gain"] += 0.20
                base["conflict_risk"]  -= 0.10
            elif "Military" in a or "Proxy" in a:
                base["conflict_risk"]  += 0.20
                base["stability_gain"] -= 0.10
            elif "Economic" in a:
                base["economic_gain"]  += 0.20
            elif "Alliance" in a:
                base["alliance_gain"]  += 0.20
            # Normalize
            total = sum(base.values()) or 1.0
            cpt[a][s] = {k: max(0.0, v / total) for k, v in base.items()}

    return CountrySpecificCPT(country_id=country_id, cpt=cpt)


COUNTRY_CPTS: Dict[str, CountrySpecificCPT] = {
    "ISRAEL":      _build_default_cpt("ISRAEL",      hawkish_bias=0.7),
    "USA":         _build_default_cpt("USA",          hawkish_bias=0.4),
    "UK":          _build_default_cpt("UK",           hawkish_bias=0.3),
    "INDIA":       _build_default_cpt("INDIA",        hawkish_bias=0.3),
    "IRAN":        _build_default_cpt("IRAN",         hawkish_bias=0.6),
    "SAUDI":       _build_default_cpt("SAUDI",        hawkish_bias=0.5),
    "ARGENTINA":   _build_default_cpt("ARGENTINA",    hawkish_bias=0.1),
    "AUSTRALIA":   _build_default_cpt("AUSTRALIA",    hawkish_bias=0.2),
    "CANADA":      _build_default_cpt("CANADA",       hawkish_bias=0.1),
    "CUBA":        _build_default_cpt("CUBA",         hawkish_bias=0.2),
    "FRANCE":      _build_default_cpt("FRANCE",       hawkish_bias=0.25),
    "MEXICO":      _build_default_cpt("MEXICO",       hawkish_bias=0.15),
    "SWITZERLAND": _build_default_cpt("SWITZERLAND",  hawkish_bias=0.0),
    "BRICS":       _build_default_cpt("BRICS",        hawkish_bias=0.35),
    "EU":          _build_default_cpt("EU",           hawkish_bias=0.15),
}


class BayesianForeignPolicyPredictor:
    """
    Bayesian predictor using country-specific CPTs + sequential Bayesian updating.
    """

    def __init__(self) -> None:
        self._cpts = COUNTRY_CPTS
        # Prior belief over states (uniform)
        self._beliefs: Dict[str, Dict[str, float]] = {}

    def initialize(self, country_id: str, prior: Optional[Dict[str, float]] = None) -> None:
        states = [s.value for s in GeopoliticalState]
        self._beliefs[country_id] = prior or {s: 1.0/len(states) for s in states}

    def update(
        self,
        country_id: str,
        action: GeopoliticalAction,
        observed_outcome: str,
    ) -> Dict[str, float]:
        """Bayesian update: P(state|outcome, action) ∝ P(outcome|action, state) * P(state)"""
        cpt = self._cpts.get(country_id)
        if cpt is None:
            return {}
        prior = self._beliefs.get(country_id, {})
        if not prior:
            self.initialize(country_id)
            prior = self._beliefs[country_id]

        action_cpt = cpt.cpt.get(action.value, {})
        unnorm: Dict[str, float] = {}
        for state, p_state in prior.items():
            likelihood = action_cpt.get(state, {}).get(observed_outcome, 0.1)
            unnorm[state] = likelihood * p_state

        total = sum(unnorm.values()) or 1.0
        posterior = {s: v / total for s, v in unnorm.items()}
        self._beliefs[country_id] = posterior
        return posterior

    def predict_action(
        self,
        country_id: str,
        current_state: GeopoliticalState,
    ) -> Tuple[GeopoliticalAction, float]:
        """
        Given current state and CPT, predict most likely actor action.
        Returns (action, probability).
        """
        cpt = self._cpts.get(country_id)
        if cpt is None:
            return GeopoliticalAction.DIPLOMATIC_ENGAGEMENT, 0.5

        # Best action = one that maximizes P(stability_gain | action, current_state)
        best_action = GeopoliticalAction.DIPLOMATIC_ENGAGEMENT
        best_prob   = 0.0

        for action in GeopoliticalAction:
            p = cpt.cpt.get(action.value, {}).get(
                current_state.value, {}
            ).get("stability_gain", 0.0)
            if p > best_prob:
                best_prob = p
                best_action = action

        return best_action, best_prob


# ---------------------------------------------------------------------------
# Country-specific MDP specialisations
# ---------------------------------------------------------------------------

class IsraelPolicyMDP(GeopoliticalMDPEngine):
    """Israel MDP with hawkish reward adjustment and security-first priorities."""

    def _default_reward(self, country_id: str) -> Dict[str, Dict[str, float]]:
        base = super()._default_reward(country_id)
        for s in base:
            base[s][GeopoliticalAction.MILITARY_POSTURE.value]     += 2.0
            base[s][GeopoliticalAction.INFORMATION_WARFARE.value]  += 1.5
            base[s][GeopoliticalAction.WITHDRAWAL.value]           -= 3.0
        return base


class USPolicyMDP(GeopoliticalMDPEngine):
    """US MDP with alliance-leadership and economic-coercion emphasis."""

    def _default_reward(self, country_id: str) -> Dict[str, Dict[str, float]]:
        base = super()._default_reward(country_id)
        for s in base:
            base[s][GeopoliticalAction.ALLIANCE_STRENGTHENING.value] += 2.5
            base[s][GeopoliticalAction.ECONOMIC_SANCTIONS.value]     += 1.5
            base[s][GeopoliticalAction.PROXY_CONFLICT.value]         += 1.0
        return base


class IranPolicyMDP(GeopoliticalMDPEngine):
    """Iran MDP: proxy conflict preferred, withdrawal costly."""

    def _default_reward(self, country_id: str) -> Dict[str, Dict[str, float]]:
        base = super()._default_reward(country_id)
        for s in base:
            base[s][GeopoliticalAction.PROXY_CONFLICT.value]     += 2.0
            base[s][GeopoliticalAction.INFORMATION_WARFARE.value] += 1.5
            base[s][GeopoliticalAction.WITHDRAWAL.value]         -= 2.5
        return base


# Country MDP registry
COUNTRY_MDP_REGISTRY: Dict[str, type] = {
    "ISRAEL": IsraelPolicyMDP,
    "USA":    USPolicyMDP,
    "IRAN":   IranPolicyMDP,
}


# ---------------------------------------------------------------------------
# Coalition MDPs
# ---------------------------------------------------------------------------

class BRICSBlockMDP(GeopoliticalMDPEngine):
    """BRICS coalition MDP — multipolar emphasis, economic investment priority."""

    def _default_reward(self, country_id: str) -> Dict[str, Dict[str, float]]:
        base = super()._default_reward(country_id)
        for s in base:
            base[s][GeopoliticalAction.ECONOMIC_INVESTMENT.value]    += 3.0
            base[s][GeopoliticalAction.ALLIANCE_STRENGTHENING.value] += 2.0
            base[s][GeopoliticalAction.ECONOMIC_SANCTIONS.value]     -= 2.0
        return base


class EUBlockMDP(GeopoliticalMDPEngine):
    """EU coalition MDP — diplomatic and institutional emphasis."""

    def _default_reward(self, country_id: str) -> Dict[str, Dict[str, float]]:
        base = super()._default_reward(country_id)
        for s in base:
            base[s][GeopoliticalAction.DIPLOMATIC_ENGAGEMENT.value] += 3.0
            base[s][GeopoliticalAction.ECONOMIC_INVESTMENT.value]   += 2.0
            base[s][GeopoliticalAction.MILITARY_POSTURE.value]      -= 1.0
        return base


# ---------------------------------------------------------------------------
# Master GPE orchestrator
# ---------------------------------------------------------------------------

class GeopoliticalPredictionEngine:
    """
    Stack AB GPE stage — coordinates MDP, POMDP, and Bayesian prediction.
    """

    def __init__(self) -> None:
        self.mdp_engine   = GeopoliticalMDPEngine()
        self.pomdp_engine = GeopoliticalPOMDPEngine()
        self.bayesian     = BayesianForeignPolicyPredictor()

    def predict(
        self,
        country_id: str,
        current_state: GeopoliticalState,
        observation: str = "diplomatic_breakthrough",
        initial_belief: Optional[Dict[str, float]] = None,
    ) -> Dict:
        cid = country_id.upper()

        # MDP optimal policy
        MDP_cls = COUNTRY_MDP_REGISTRY.get(cid, GeopoliticalMDPEngine)
        mdp = MDP_cls()
        mdp_policy = mdp.solve_default(cid)

        # POMDP belief update
        default_belief = initial_belief or {s.value: 1.0/8 for s in GeopoliticalState}
        pomdp_result = self.pomdp_engine.predict(cid, default_belief, observation)

        # Bayesian prediction
        self.bayesian.initialize(cid)
        bayes_action, bayes_conf = self.bayesian.predict_action(cid, current_state)

        return {
            "country_id": cid,
            "current_state": current_state.value,
            "mdp_optimal_action": mdp_policy.state_actions.get(current_state.value),
            "mdp_value": mdp_policy.value_function.get(current_state.value, 0.0),
            "pomdp_recommended_action": pomdp_result.recommended_action.value,
            "pomdp_horizon_3": pomdp_result.horizon_3_prediction,
            "bayesian_action": bayes_action.value,
            "bayesian_confidence": bayes_conf,
            "belief_dominant_state": max(
                pomdp_result.current_belief, key=pomdp_result.current_belief.__getitem__
            ),
        }

    @property
    def supported_countries(self) -> List[str]:
        return list(COUNTRY_CPTS.keys())


def create_gpe() -> GeopoliticalPredictionEngine:
    return GeopoliticalPredictionEngine()
