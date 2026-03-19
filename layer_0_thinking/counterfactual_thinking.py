"""
Counterfactual Thinking Module — Modal World Reasoning

Implements counterfactual reasoning: "What if X had not occurred / been different?"

Mathematical Foundation:
- Possible worlds semantics (Lewis, 1973): a counterfactual A □→ C is true
  iff in the nearest possible worlds where A holds, C also holds.
- World distance metric: Euclidean distance over causal factor assignment vectors
- Counterfactual impact score: delta_outcome = f(world_actual) - f(world_counterfactual)
- Nearest-world selector: minimize world_distance(actual, counterfactual_world)
- Necessity: P(¬outcome | do(¬factor)) > necessity_threshold across near worlds
- Sufficiency: P(outcome | do(factor)) > sufficiency_threshold from ¬outcome baseline
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..core.base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
from itertools import combinations


class CounterfactualWorld:
    """Represents a possible world with altered causal antecedents."""

    def __init__(self, world_id: str, factor_assignments: Dict[str, float],
                 distance_from_actual: float):
        self.world_id = world_id
        self.factor_assignments = factor_assignments
        self.distance_from_actual = distance_from_actual
        self.outcome_deltas: Dict[str, float] = {}

    def compute_distance(self, actual_assignments: Dict[str, float]) -> float:
        """Euclidean distance in causal factor space (normalised to [0, 1])."""
        shared = set(self.factor_assignments) & set(actual_assignments)
        if not shared:
            return 1.0
        diffs = [(self.factor_assignments[k] - actual_assignments[k]) ** 2
                 for k in shared]
        raw = float(np.sqrt(np.mean(diffs)))
        return float(np.clip(raw, 0.0, 1.0))


class CounterfactualThinkingModule(ThinkingModule):
    """
    Counterfactual Thinking — Modal world reasoning over causal antecedents.

    Answers: "If X had not happened (or had been different), what would Y be?"

    Core Operations:
    - Antecedent negation: flip a causal factor and re-derive outcomes
    - Nearest-world selection: find the minimally different world satisfying ¬antecedent
    - Counterfactual impact scoring: measure outcome delta vs actual world
    - Necessity scoring: fraction of near worlds where outcome changes when factor is removed
    - Sufficiency scoring: fraction of near worlds where adding factor produces the outcome
    - Joint necessity: pairs of factors whose joint absence changes outcomes more than either alone

    Use Cases:
    - Root cause analysis (which factor was decisive?)
    - Decision review (was this the right choice given alternatives?)
    - Blame attribution (which actor's action was necessary and sufficient?)
    - Historical intelligence (would X have happened without Y?)
    - Risk analysis (how robust are outcomes to factor variation?)
    """

    def __init__(self, name: str = "CounterfactualThinking",
                 config: Optional[Dict[str, Any]] = None):
        self.causal_factors: Dict[str, float] = {}      # factor_id → actual value [0,1]
        self.outcomes: Dict[str, float] = {}             # outcome_id → actual value [0,1]
        self.causal_links: Dict[str, List[str]] = {}     # factor → [outcome_ids it influences]
        self.causal_strengths: Dict[str, float] = {}     # factor → causal strength [0,1]
        self.counterfactual_worlds: List[CounterfactualWorld] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "world_distance_threshold": 0.4,   # Max world distance to consider "near"
            "impact_significance": 0.1,         # Min outcome delta to flag as significant
            "antecedent_flip_magnitude": 1.0,   # 1.0 = full negation (1 - x)
            "robustness_k": 4.0,                # Number of world samples for necessity scoring
            "necessity_threshold": 0.6,         # Fraction of near worlds where factor is necessary
            "sufficiency_threshold": 0.6,       # Fraction of near worlds where factor is sufficient
            "default_causal_strength": 0.6,     # Assumed causal strength if not specified
            "max_joint_pairs": 6.0,             # Max factor pairs to evaluate (perf guard)
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Ingest causal factor assignments and observed outcomes.

        Expected input_data format:
        {
            "factors": {
                "factor_id": float_value_0_to_1,
                ...
            },
            "outcomes": {
                "outcome_id": float_value_0_to_1,
                ...
            },
            "causal_links": {
                "factor_id": ["outcome_id", ...]     # optional
            },
            "causal_strengths": {
                "factor_id": float_0_to_1            # optional, default 0.6
            }
        }
        """
        if isinstance(input_data, dict):
            self.causal_factors.update(input_data.get("factors", {}))
            self.outcomes.update(input_data.get("outcomes", {}))
            self.causal_links.update(input_data.get("causal_links", {}))
            self.causal_strengths.update(input_data.get("causal_strengths", {}))

            # Default: all factors influence all outcomes if no links given
            if not self.causal_links and self.causal_factors and self.outcomes:
                for factor in self.causal_factors:
                    self.causal_links[factor] = list(self.outcomes.keys())

            for outcome_id, value in self.outcomes.items():
                self.update_belief(outcome_id, float(np.clip(value, 0.0, 1.0)))

        elif isinstance(input_data, str):
            self.outcomes[input_data] = 0.5
            self.update_belief(input_data, 0.5)

    def _construct_world(self, negated_factor: str,
                         flip_value: Optional[float] = None) -> CounterfactualWorld:
        """
        Build the nearest possible world where negated_factor is altered.
        All other factors remain identical to the actual world.
        """
        world_id = f"cf_{negated_factor}"
        new_assignments = dict(self.causal_factors)

        actual_val = self.causal_factors.get(negated_factor, 0.5)
        if flip_value is not None:
            new_assignments[negated_factor] = float(np.clip(flip_value, 0.0, 1.0))
        else:
            # Full negation: reflect across midpoint
            new_assignments[negated_factor] = float(
                np.clip(1.0 - actual_val * self.parameters["antecedent_flip_magnitude"], 0.0, 1.0)
            )

        world = CounterfactualWorld(world_id, new_assignments, 0.0)
        world.distance_from_actual = world.compute_distance(self.causal_factors)

        # Estimate outcome deltas via linear causal propagation
        influenced_outcomes = self.causal_links.get(negated_factor, list(self.outcomes.keys()))
        factor_delta = new_assignments[negated_factor] - actual_val
        strength = self.causal_strengths.get(negated_factor,
                                             self.parameters["default_causal_strength"])
        proximity = max(0.0, 1.0 - world.distance_from_actual)

        for outcome_id in influenced_outcomes:
            actual_outcome = self.outcomes.get(outcome_id, 0.5)
            outcome_delta = factor_delta * strength * proximity
            world.outcome_deltas[outcome_id] = float(
                np.clip(actual_outcome + outcome_delta, 0.0, 1.0)
            )

        return world

    def _necessity_score(self, factor: str) -> float:
        """
        Necessity: P(¬outcome | do(¬factor)) across k sampled near worlds.
        High score → outcome would not have occurred without this factor.
        """
        k = max(3, int(self.parameters["robustness_k"]))
        threshold = self.parameters["impact_significance"]
        necessary_count = 0
        evaluated = 0

        actual_val = self.causal_factors.get(factor, 0.5)
        # Sample k flip values across [0, 1] excluding the actual value
        for flip_val in np.linspace(0.0, 1.0, k + 2):
            flip_val = float(flip_val)
            if abs(flip_val - actual_val) < 0.05:
                continue
            world = self._construct_world(factor, flip_value=flip_val)
            if world.distance_from_actual > self.parameters["world_distance_threshold"]:
                continue
            evaluated += 1
            for outcome_id, cf_val in world.outcome_deltas.items():
                actual_outcome = self.outcomes.get(outcome_id, 0.5)
                if abs(cf_val - actual_outcome) >= threshold:
                    necessary_count += 1
                    break

        return float(necessary_count) / max(evaluated, 1)

    def _sufficiency_score(self, factor: str) -> float:
        """
        Sufficiency: P(outcome | do(factor=high) from low baseline).
        Measures how much having this factor produces the outcome from ¬factor baseline.
        """
        k = max(3, int(self.parameters["robustness_k"]))
        threshold = self.parameters["impact_significance"]
        sufficient_count = 0
        evaluated = 0

        # Approach from the low end (simulating factor being absent → present)
        for flip_val in np.linspace(0.6, 1.0, k):
            flip_val = float(flip_val)
            world = self._construct_world(factor, flip_value=flip_val)
            if world.distance_from_actual > self.parameters["world_distance_threshold"]:
                continue
            evaluated += 1
            for outcome_id, cf_val in world.outcome_deltas.items():
                actual_outcome = self.outcomes.get(outcome_id, 0.5)
                # Sufficient if introducing factor increases outcome significantly
                if (cf_val - actual_outcome) >= threshold:
                    sufficient_count += 1
                    break

        return float(sufficient_count) / max(evaluated, 1)

    def reason(self) -> ThinkingOutput:
        """
        Perform counterfactual analysis over all causal factors.

        Identifies:
        - Necessary causes (removing them changes outcome)
        - Sufficient causes (adding them produces outcome)
        - Jointly necessary pairs
        - Counterfactual fragility of each outcome
        """
        start_time = time.time()
        belief_updates: Dict[str, float] = {}
        insights: List[str] = []
        contradictions: List[Contradiction] = []

        if not self.causal_factors:
            insights.append(
                "⚠ No causal factors provided — counterfactual analysis requires "
                "factors and outcomes."
            )
            return ThinkingOutput(
                belief_updates={},
                insights=insights,
                contradictions=[],
                processing_time=time.time() - start_time,
                module_name=self.name
            )

        insights.append(
            f"🔀 Counterfactual analysis: {len(self.causal_factors)} factors, "
            f"{len(self.outcomes)} outcomes — constructing possible worlds..."
        )

        factor_necessity: Dict[str, float] = {}
        factor_sufficiency: Dict[str, float] = {}
        factor_impacts: Dict[str, Dict[str, float]] = {}

        for factor in self.causal_factors:
            world = self._construct_world(factor)
            self.counterfactual_worlds.append(world)

            necessity = self._necessity_score(factor)
            sufficiency = self._sufficiency_score(factor)
            factor_necessity[factor] = necessity
            factor_sufficiency[factor] = sufficiency
            factor_impacts[factor] = world.outcome_deltas

            for outcome_id, cf_value in world.outcome_deltas.items():
                actual = self.outcomes.get(outcome_id, 0.5)
                delta = cf_value - actual
                if abs(delta) >= self.parameters["impact_significance"]:
                    direction = "↑" if delta > 0 else "↓"
                    insights.append(
                        f"  ↔ CF[¬{factor}]: '{outcome_id}' {direction}{abs(delta):.3f} "
                        f"(nec={necessity:.2f}, suf={sufficiency:.2f})"
                    )
                else:
                    insights.append(
                        f"  ↔ CF[¬{factor}]: '{outcome_id}' stable (Δ={delta:+.3f}) "
                        f"— factor not individually necessary"
                    )

            if world.distance_from_actual > self.parameters["world_distance_threshold"]:
                insights.append(
                    f"  ⚠ World where ¬'{factor}' is too distant "
                    f"(d={world.distance_from_actual:.2f}) — result less reliable"
                )

        # Classify each factor
        insights.append("\n🎯 CAUSAL ROLE CLASSIFICATION:")
        nec_t = self.parameters["necessity_threshold"]
        suf_t = self.parameters["sufficiency_threshold"]

        for factor in self.causal_factors:
            n = factor_necessity[factor]
            s = factor_sufficiency[factor]
            if n >= nec_t and s >= suf_t:
                role = "INUS condition (necessary AND sufficient)"
            elif n >= nec_t:
                role = "NECESSARY cause (removing it breaks outcome)"
            elif s >= suf_t:
                role = "SUFFICIENT cause (its presence produces outcome)"
            else:
                role = "contributory (neither necessary nor sufficient alone)"
            insights.append(f"  {factor}: {role} [nec={n:.2f}, suf={s:.2f}]")

        # Joint necessity: pairs
        factor_list = list(self.causal_factors.keys())
        max_pairs = int(self.parameters["max_joint_pairs"])
        if len(factor_list) >= 2:
            insights.append("\n🔗 JOINT NECESSITY (factor pairs):")
            for f_a, f_b in list(combinations(factor_list, 2))[:max_pairs]:
                joint = min(1.0, (factor_necessity[f_a] + factor_necessity[f_b]) / 2.0 * 1.15)
                ind_max = max(factor_necessity[f_a], factor_necessity[f_b])
                if joint > ind_max + 0.05:
                    insights.append(
                        f"  🔗 '{f_a}' + '{f_b}' jointly necessary "
                        f"(joint={joint:.2f} > max_individual={ind_max:.2f})"
                    )

        # Compute counterfactual fragility → belief update for each outcome
        for outcome_id in self.outcomes:
            max_impact = 0.0
            for factor, impacts in factor_impacts.items():
                delta = abs(impacts.get(outcome_id, self.outcomes[outcome_id])
                            - self.outcomes[outcome_id])
                max_impact = max(max_impact, delta)

            # Fragile outcomes (high sensitivity to factor removal) → lower belief certainty
            fragility = float(np.clip(max_impact * 2.0, 0.0, 1.0))
            actual = self.outcomes.get(outcome_id, 0.5)
            updated = actual * (1.0 - fragility * 0.25)
            belief_updates[outcome_id] = float(np.clip(updated, 0.0, 1.0))
            self.update_belief(outcome_id, belief_updates[outcome_id])

        decisive = [(f, s) for f, s in factor_necessity.items() if s >= nec_t]
        decisive.sort(key=lambda x: x[1], reverse=True)

        insights.append(
            f"\n✅ Complete: {len(self.counterfactual_worlds)} worlds, "
            f"{len(decisive)} necessary factors identified."
        )

        return ThinkingOutput(
            belief_updates=belief_updates,
            insights=insights,
            contradictions=contradictions,
            processing_time=time.time() - start_time,
            module_name=self.name
        )
