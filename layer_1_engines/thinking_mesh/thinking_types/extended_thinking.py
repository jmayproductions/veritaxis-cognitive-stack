"""
Extended Thinking Modules — Wave 27 additions.

Implements 9 new ThinkingModule subclasses derived from mindset.md specs:
  CausalThinkingModule, AdversarialThinkingModule, TemporalThinkingModule,
  ReflexiveThinkingModule, SyntheticThinkingModule, EthicalThinkingModule,
  RelationalThinkingModule, TributaryThinkingModule, SpectrumThinkingModule
"""

import math
import time
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from ..base import BeliefState, Contradiction, ThinkingModule, ThinkingOutput


# ---------------------------------------------------------------------------
# 1. CausalThinkingModule
# ---------------------------------------------------------------------------

class CausalThinkingModule(ThinkingModule):
    """
    Models cause-and-effect chains with reliability and strength scores.

    Input format (dict):
        {
            "claims": [["A", "B"], ["B", "C"]],   # (cause, effect) pairs
            "evidence": {"A->B": 0.7, "B->C": 0.6}
        }
    Outputs:
        belief_updates  — flat keys "A->B" with updated causal confidence
        metadata        — causal_strength, reliability_scores, coherence
    """

    def __init__(self, name: str = "CausalThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._causal_links: List[Tuple[str, str]] = []
        self._evidence: Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "alpha":  0.7,   # reliability weight
            "beta":   0.3,   # synthesis factor
            "gamma":  0.2,   # penalty for unreliable links
            "theta":  0.2,   # contradiction sensitivity
            "phi":    0.01,  # damping
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            raw_links = input_data.get("claims", [])
            ev = input_data.get("evidence", {})
            for pair in raw_links:
                if len(pair) == 2:
                    key = f"{pair[0]}->{pair[1]}"
                    self._causal_links.append((pair[0], pair[1]))
                    conf = ev.get(key, 0.5)
                    self._evidence[key] = conf
                    self.update_belief(key, conf)
        elif isinstance(input_data, str):
            key = f"input->{input_data[:30]}"
            self._evidence[key] = 0.5
            self.update_belief(key, 0.5)

    def reason(self) -> ThinkingOutput:
        start = time.time()
        alpha = self.parameters["alpha"]
        beta  = self.parameters["beta"]
        gamma = self.parameters["gamma"]
        phi   = self.parameters["phi"]

        reliability: Dict[str, float] = {}
        strength:    Dict[str, float] = {}
        updates:     Dict[str, float] = {}
        contradictions: List[Contradiction] = []

        for cause, effect in self._causal_links:
            key     = f"{cause}->{effect}"
            rev_key = f"{effect}->{cause}"
            ev      = self._evidence.get(key, 0.5)
            init_c  = self.beliefs.get(key, BeliefState(key, 0.5)).confidence

            r = alpha * ev
            reliability[key] = r
            new_c = init_c + beta * ev - gamma * (1.0 - r)
            new_c = max(0.0, min(1.0, new_c - phi * new_c))
            updates[key] = new_c
            strength[key] = new_c * r

            if rev_key in self._evidence:
                rev_c = self._evidence[rev_key]
                if abs(new_c - rev_c) > 0.3:
                    contradictions.append(Contradiction(
                        belief_a=key, belief_b=rev_key,
                        severity=abs(new_c - rev_c),
                        explanation=f"Bidirectional causal conflict: {key} vs {rev_key}",
                    ))

        n = len(updates)
        coherence = 1.0 - (sum(c.severity for c in contradictions) / n) if n else 1.0
        coherence = max(0.0, min(1.0, coherence))

        insights = [
            f"CausalThinking: {n} links analysed, coherence={coherence:.3f}",
        ]
        for key, s in strength.items():
            insights.append(f"  {key}: strength={s:.3f}, reliability={reliability[key]:.3f}")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "causal_strength": strength,
                "reliability_scores": reliability,
                "coherence": coherence,
            },
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 2. AdversarialThinkingModule
# ---------------------------------------------------------------------------

class AdversarialThinkingModule(ThinkingModule):
    """
    Red-team reasoning: challenges each belief by inverting or attacking it.

    Produces an 'adversarial_score' per belief (how vulnerable it is),
    and surface attack_vectors for each claim.
    """

    def __init__(self, name: str = "AdversarialThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._claims: Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "attack_intensity":  0.6,  # how aggressively beliefs are challenged
            "inversion_weight":  0.4,  # weight of inverted hypothesis
            "defense_threshold": 0.7,  # confidence above which a belief survives
            "entropy_penalty":   0.1,
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            for key, val in input_data.items():
                if isinstance(val, (int, float)):
                    self._claims[key] = float(val)
                    self.update_belief(key, float(val))
        elif isinstance(input_data, list):
            for item in input_data:
                if isinstance(item, str):
                    self._claims[item] = 0.5
                    self.update_belief(item, 0.5)
        elif isinstance(input_data, str):
            self._claims[input_data] = 0.5
            self.update_belief(input_data, 0.5)

    def _attack(self, confidence: float) -> float:
        """Adversarial challenge: pulls confidence toward 0."""
        intensity = self.parameters["attack_intensity"]
        return max(0.0, confidence - intensity * confidence)

    def reason(self) -> ThinkingOutput:
        start = time.time()
        attack_intensity = self.parameters["attack_intensity"]
        inversion_weight = self.parameters["inversion_weight"]
        defense_threshold = self.parameters["defense_threshold"]

        updates: Dict[str, float] = {}
        attack_vectors: Dict[str, Dict] = {}
        contradictions: List[Contradiction] = []
        insights = ["AdversarialThinking: challenging all beliefs..."]

        for claim, belief in self.beliefs.items():
            c = belief.confidence
            attacked = self._attack(c)
            inverted = 1.0 - c
            blended  = (1 - inversion_weight) * attacked + inversion_weight * inverted
            survived = blended >= defense_threshold * c

            updates[claim] = blended if not survived else c
            attack_vectors[claim] = {
                "original": c,
                "attacked": attacked,
                "inverted": inverted,
                "survived": survived,
                "vulnerability": 1.0 - (blended / c) if c > 0 else 0.0,
            }
            if not survived:
                insights.append(f"  VULNERABLE: '{claim[:50]}' did not survive attack (conf={c:.2f}→{blended:.2f})")
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"NOT {claim}",
                    severity=abs(c - blended),
                    explanation=f"Belief failed adversarial challenge (intensity={attack_intensity:.1f})",
                ))

        n_survived = sum(1 for v in attack_vectors.values() if v["survived"])
        insights.append(f"Survival rate: {n_survived}/{len(updates)} beliefs withstood attack")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "attack_vectors": attack_vectors,
                "survival_rate": n_survived / len(updates) if updates else 1.0,
            },
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 3. TemporalThinkingModule
# ---------------------------------------------------------------------------

class TemporalThinkingModule(ThinkingModule):
    """
    Time-aware reasoning: decays older beliefs and weights recency.

    Input: dict with optional "timestamp" keys (float seconds since epoch)
    or a list of (claim, timestamp, confidence) tuples.
    """

    def __init__(self, name: str = "TemporalThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._timestamps: Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "decay_rate":       0.05,   # per time-unit decay
            "recency_boost":    0.2,    # bonus for very recent claims
            "epoch_window":     100.0,  # normalisation window (seconds/steps)
            "min_confidence":   0.05,
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        now = time.time()
        if isinstance(input_data, list):
            for item in input_data:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    claim = str(item[0])
                    ts    = float(item[1]) if len(item) > 2 else now
                    conf  = float(item[2]) if len(item) > 2 else float(item[1])
                    self._timestamps[claim] = ts
                    self.update_belief(claim, conf)
        elif isinstance(input_data, dict):
            ts_map = input_data.get("timestamps", {})
            for k, v in input_data.items():
                if k == "timestamps":
                    continue
                if isinstance(v, (int, float)):
                    self._timestamps[k] = ts_map.get(k, now)
                    self.update_belief(k, float(v))
        elif isinstance(input_data, str):
            self._timestamps[input_data] = now
            self.update_belief(input_data, 0.5)

    def reason(self) -> ThinkingOutput:
        start    = time.time()
        now      = time.time()
        decay    = self.parameters["decay_rate"]
        boost    = self.parameters["recency_boost"]
        window   = self.parameters["epoch_window"]
        min_conf = self.parameters["min_confidence"]

        updates: Dict[str, float] = {}
        insights = ["TemporalThinking: applying time-decay..."]
        contradictions: List[Contradiction] = []

        for claim, belief in self.beliefs.items():
            ts  = self._timestamps.get(claim, now)
            age = max(0.0, now - ts)
            normalised_age = age / window

            # exponential decay + recency boost for age < 1 window
            decayed = belief.confidence * math.exp(-decay * normalised_age)
            if normalised_age < 1.0:
                decayed = min(1.0, decayed + boost * (1.0 - normalised_age))
            decayed = max(min_conf, decayed)
            updates[claim] = decayed
            insights.append(
                f"  '{claim[:40]}': conf={belief.confidence:.2f} → {decayed:.2f} (age={normalised_age:.2f})"
            )

        # Flag dramatic decay (potential stale evidence)
        for claim, new_c in updates.items():
            orig = self.beliefs[claim].confidence
            if orig - new_c > 0.4:
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"{claim} (stale)",
                    severity=orig - new_c,
                    explanation=f"Heavy temporal decay: {orig:.2f}→{new_c:.2f}",
                ))

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={"decay_rate": decay, "epoch_window": window},
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 4. ReflexiveThinkingModule
# ---------------------------------------------------------------------------

class ReflexiveThinkingModule(ThinkingModule):
    """
    Meta-cognition: monitors own reasoning for biases and confidence drift.

    On each reason() call it inspects self.history for:
    - Overconfidence patterns (consistently high belief_updates)
    - Confidence drift (monotonic increase/decrease across rounds)
    - Bias signals (belief_updates with < 0.1 variance)
    """

    def __init__(self, name: str = "ReflexiveThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._input_claims: List[str] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "overconfidence_threshold": 0.85,
            "drift_window":             3.0,    # rounds
            "bias_variance_threshold":  0.05,
            "self_correction_rate":     0.1,
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            for k, v in input_data.items():
                if isinstance(v, (int, float)):
                    self._input_claims.append(k)
                    self.update_belief(k, float(v))
        elif isinstance(input_data, list):
            for item in input_data:
                label = str(item)
                self._input_claims.append(label)
                self.update_belief(label, 0.5)
        elif isinstance(input_data, str):
            self._input_claims.append(input_data)
            self.update_belief(input_data, 0.5)

    def _detect_overconfidence(self, updates: Dict[str, float]) -> List[str]:
        thr = self.parameters["overconfidence_threshold"]
        return [c for c, v in updates.items() if v > thr]

    def _detect_bias(self, updates: Dict[str, float]) -> List[str]:
        if len(updates) < 3:
            return []
        vals = list(updates.values())
        var  = float(np.var(vals))
        if var < self.parameters["bias_variance_threshold"]:
            return [f"Low-variance cluster (var={var:.4f}) — possible confirmation bias"]
        return []

    def reason(self) -> ThinkingOutput:
        start = time.time()
        corr_rate = self.parameters["self_correction_rate"]
        updates: Dict[str, float] = {}
        insights = ["ReflexiveThinking: auditing own reasoning state..."]
        contradictions: List[Contradiction] = []

        raw = {c: b.confidence for c, b in self.beliefs.items()}
        over = self._detect_overconfidence(raw)
        bias = self._detect_bias(raw)

        for claim, belief in self.beliefs.items():
            c = belief.confidence
            if claim in over:
                c = c - corr_rate * c
                insights.append(f"  OVERCONFIDENCE corrected: '{claim[:40]}' {belief.confidence:.2f}→{c:.2f}")
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"{claim} (deflated)",
                    severity=corr_rate * belief.confidence,
                    explanation="Overconfidence self-correction",
                ))
            updates[claim] = max(0.0, min(1.0, c))

        for b_msg in bias:
            insights.append(f"  BIAS FLAG: {b_msg}")

        if self.history:
            last_bu = self.history[-1].belief_updates
            common  = set(raw) & set(last_bu)
            drifts  = [abs(raw[k] - last_bu[k]) for k in common]
            mean_drift = float(np.mean(drifts)) if drifts else 0.0
            insights.append(f"  Mean belief drift since last round: {mean_drift:.3f}")
            if mean_drift > 0.3:
                insights.append("  WARNING: high belief drift — possible instability")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "overconfident_beliefs": over,
                "bias_flags": bias,
            },
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 5. SyntheticThinkingModule
# ---------------------------------------------------------------------------

class SyntheticThinkingModule(ThinkingModule):
    """
    Synthesises outputs from multiple other modules into a unified belief vector.

    Input: dict of {module_name: ThinkingOutput.belief_updates}
    Applies weighted synthesis + contradiction penalty.
    """

    def __init__(self, name: str = "SyntheticThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._module_outputs: Dict[str, Dict[str, float]] = {}
        self._module_weights: Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "default_weight":      1.0,
            "contradiction_decay": 0.15,
            "min_agreement":       2,     # modules that must agree for high confidence
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            for mod_name, belief_map in input_data.items():
                if isinstance(belief_map, dict):
                    self._module_outputs[mod_name] = {
                        k: float(v) for k, v in belief_map.items()
                        if isinstance(v, (int, float))
                    }
                    self._module_weights[mod_name] = self.parameters["default_weight"]
                    for k, v in self._module_outputs[mod_name].items():
                        self.update_belief(k, v)

    def set_weights(self, weights: Dict[str, float]) -> None:
        total = sum(weights.values())
        if total > 0:
            self._module_weights = {k: v / total for k, v in weights.items()}

    def reason(self) -> ThinkingOutput:
        start = time.time()
        decay = self.parameters["contradiction_decay"]
        min_agree = int(self.parameters["min_agreement"])

        belief_accumulator: Dict[str, List[float]] = defaultdict(list)
        for mod_name, bmap in self._module_outputs.items():
            w = self._module_weights.get(mod_name, 1.0)
            for claim, conf in bmap.items():
                belief_accumulator[claim].append(conf * w)

        updates: Dict[str, float] = {}
        contradictions: List[Contradiction] = []
        insights = [f"SyntheticThinking: merging {len(self._module_outputs)} module(s)..."]

        for claim, weighted_confs in belief_accumulator.items():
            avg = float(np.mean(weighted_confs))
            variance = float(np.var(weighted_confs))
            n_modules = len(weighted_confs)

            # penalise high disagreement
            if variance > 0.1:
                avg = max(0.0, avg - decay * variance)
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"{claim} (cross-module)",
                    severity=variance,
                    explanation=f"Module disagreement variance={variance:.3f}",
                ))

            # boost if many modules agree
            if n_modules >= min_agree:
                avg = min(1.0, avg * (1.0 + 0.05 * (n_modules - min_agree)))

            updates[claim] = avg
            insights.append(f"  '{claim[:40]}': avg={avg:.3f} (n={n_modules}, var={variance:.3f})")

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={"modules_merged": list(self._module_outputs.keys())},
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 6. EthicalThinkingModule
# ---------------------------------------------------------------------------

class EthicalThinkingModule(ThinkingModule):
    """
    Ethical reasoning combining deontological rules, consequentialist outcomes,
    and virtue signals.

    Input dict keys:
        deontological: {claim: rule_score}      # rule compliance 0-1
        consequentialist: {claim: outcome_score} # projected good outcomes 0-1
        virtue: {claim: virtue_score}            # character/integrity signal 0-1
    """

    def __init__(self, name: str = "EthicalThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._deontological:    Dict[str, float] = {}
        self._consequentialist: Dict[str, float] = {}
        self._virtue:           Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "w_deontological":    0.35,
            "w_consequentialist": 0.40,
            "w_virtue":           0.25,
            "violation_penalty":  0.3,
            "threshold_ethical":  0.6,
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            self._deontological.update({
                k: float(v) for k, v in input_data.get("deontological", {}).items()
            })
            self._consequentialist.update({
                k: float(v) for k, v in input_data.get("consequentialist", {}).items()
            })
            self._virtue.update({
                k: float(v) for k, v in input_data.get("virtue", {}).items()
            })
            all_claims = (set(self._deontological) | set(self._consequentialist)
                          | set(self._virtue))
            for c in all_claims:
                avg = np.mean([
                    self._deontological.get(c, 0.5),
                    self._consequentialist.get(c, 0.5),
                    self._virtue.get(c, 0.5),
                ])
                self.update_belief(c, float(avg))
        elif isinstance(input_data, str):
            self.update_belief(input_data, 0.5)

    def reason(self) -> ThinkingOutput:
        start  = time.time()
        wd     = self.parameters["w_deontological"]
        wc     = self.parameters["w_consequentialist"]
        wv     = self.parameters["w_virtue"]
        pen    = self.parameters["violation_penalty"]
        thr    = self.parameters["threshold_ethical"]

        updates: Dict[str, float] = {}
        contradictions: List[Contradiction] = []
        insights = ["EthicalThinking: tripartite ethical audit..."]

        all_claims = set(self._deontological) | set(self._consequentialist) | set(self._virtue)
        if not all_claims:
            all_claims = set(self.beliefs.keys())

        for claim in all_claims:
            d = self._deontological.get(claim, self.beliefs.get(claim,
                                        BeliefState(claim, 0.5)).confidence)
            c_score = self._consequentialist.get(claim, d)
            v = self._virtue.get(claim, d)

            score = wd * d + wc * c_score + wv * v

            # Penalise deontological violations even when outcomes look good
            if d < 0.3:
                score = max(0.0, score - pen)
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"{claim} (rule violation)",
                    severity=pen,
                    explanation=f"Deontological violation (d={d:.2f}) overrides positive outcomes",
                ))

            updates[claim] = round(max(0.0, min(1.0, score)), 4)
            tag = "ETHICAL" if score >= thr else "BORDERLINE" if score >= 0.4 else "UNETHICAL"
            insights.append(
                f"  [{tag}] '{claim[:40]}': d={d:.2f} c={c_score:.2f} v={v:.2f} → {score:.3f}"
            )

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={"weights": {"d": wd, "c": wc, "v": wv}},
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 7. RelationalThinkingModule
# ---------------------------------------------------------------------------

class RelationalThinkingModule(ThinkingModule):
    """
    Network / relationship reasoning: propagates confidence through entity links.

    Input:
        {
            "entities": {name: confidence},
            "relations": [(entity_a, entity_b, strength)]  # strength 0-1
        }
    """

    def __init__(self, name: str = "RelationalThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._entities: Dict[str, float]            = {}
        self._relations: List[Tuple[str, str, float]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "propagation_factor": 0.4,
            "dampening":          0.1,
            "max_hops":           2.0,
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            for e, c in input_data.get("entities", {}).items():
                self._entities[e] = float(c)
                self.update_belief(e, float(c))
            for r in input_data.get("relations", []):
                if len(r) == 3:
                    self._relations.append((str(r[0]), str(r[1]), float(r[2])))
        elif isinstance(input_data, str):
            self._entities[input_data] = 0.5
            self.update_belief(input_data, 0.5)

    def reason(self) -> ThinkingOutput:
        start    = time.time()
        prop     = self.parameters["propagation_factor"]
        damp     = self.parameters["dampening"]
        max_hops = int(self.parameters["max_hops"])

        # Propagate confidence through relation edges (simple diffusion)
        confidences = {e: c for e, c in self._entities.items()}

        for _ in range(max_hops):
            delta: Dict[str, float] = defaultdict(float)
            for a, b, strength in self._relations:
                if a in confidences and b in confidences:
                    transfer_ab = prop * strength * (confidences[a] - confidences[b])
                    transfer_ba = prop * strength * (confidences[b] - confidences[a])
                    delta[b] += transfer_ab
                    delta[a] += transfer_ba
            for e in confidences:
                confidences[e] = max(0.0, min(1.0,
                    confidences[e] + delta.get(e, 0.0) - damp * confidences[e]))

        updates: Dict[str, float] = {}
        contradictions: List[Contradiction] = []
        insights = [f"RelationalThinking: {len(self._relations)} edges, {max_hops} hops"]

        for entity, new_c in confidences.items():
            orig = self._entities.get(entity, 0.5)
            updates[entity] = round(new_c, 4)
            if abs(new_c - orig) > 0.2:
                insights.append(f"  Propagation shift: '{entity}' {orig:.2f}→{new_c:.2f}")
                contradictions.append(Contradiction(
                    belief_a=entity,
                    belief_b=f"{entity} (propagated)",
                    severity=abs(new_c - orig),
                    explanation="Significant confidence shift via relation propagation",
                ))

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={"propagation_factor": prop, "hops": max_hops},
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 8. TributaryThinkingModule
# ---------------------------------------------------------------------------

class TributaryThinkingModule(ThinkingModule):
    """
    Multi-stream synthesis: merges N named evidence streams into one belief river.

    Like a river delta — each tributary contributes flow (weight × confidence).
    Final belief = volume-weighted average across all tributaries.

    Input: {"stream_name": {claim: confidence}}
    """

    def __init__(self, name: str = "TributaryThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._streams: Dict[str, Dict[str, float]] = {}
        self._stream_volumes: Dict[str, float] = {}
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "default_volume":     1.0,
            "convergence_bonus":  0.1,   # added when 3+ streams agree
            "divergence_penalty": 0.12,
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            vols = input_data.get("volumes", {})
            for stream, claims in input_data.items():
                if stream == "volumes" or not isinstance(claims, dict):
                    continue
                self._streams[stream] = {k: float(v) for k, v in claims.items()
                                         if isinstance(v, (int, float))}
                self._stream_volumes[stream] = float(vols.get(stream, self.parameters["default_volume"]))
                for k, v in self._streams[stream].items():
                    self.update_belief(k, v)

    def reason(self) -> ThinkingOutput:
        start        = time.time()
        conv_bonus   = self.parameters["convergence_bonus"]
        div_penalty  = self.parameters["divergence_penalty"]

        claim_streams: Dict[str, List[Tuple[float, float]]] = defaultdict(list)
        for stream, claims in self._streams.items():
            vol = self._stream_volumes.get(stream, 1.0)
            for claim, conf in claims.items():
                claim_streams[claim].append((conf, vol))

        updates: Dict[str, float] = {}
        contradictions: List[Contradiction] = []
        insights = [f"TributaryThinking: {len(self._streams)} streams → {len(claim_streams)} claims"]

        for claim, stream_vals in claim_streams.items():
            total_vol    = sum(v for _, v in stream_vals)
            weighted_avg = sum(c * v for c, v in stream_vals) / total_vol if total_vol > 0 else 0.5
            variance     = float(np.var([c for c, _ in stream_vals]))

            # convergence boost
            if len(stream_vals) >= 3 and variance < 0.05:
                weighted_avg = min(1.0, weighted_avg + conv_bonus)
                insights.append(f"  CONVERGENCE: '{claim[:40]}' streams agree (+{conv_bonus})")

            # divergence penalty
            if variance > 0.15:
                weighted_avg = max(0.0, weighted_avg - div_penalty)
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"{claim} (stream divergence)",
                    severity=variance,
                    explanation=f"Streams disagree (var={variance:.3f})",
                ))

            updates[claim] = round(max(0.0, min(1.0, weighted_avg)), 4)

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={"streams": list(self._streams.keys()), "n_streams": len(self._streams)},
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result


# ---------------------------------------------------------------------------
# 9. SpectrumThinkingModule
# ---------------------------------------------------------------------------

class SpectrumThinkingModule(ThinkingModule):
    """
    Gradient / spectrum reasoning: maps beliefs onto a continuous spectrum
    rather than binary true/false.

    Positions each claim on a named spectrum axis (e.g. authoritarian–libertarian,
    hawkish–dovish) with a position value 0.0 (left/low) → 1.0 (right/high).

    Input:
        {
            "claims": {"claim_text": position_float},   # 0-1 on spectrum
            "spectrum_label": "authoritarian_libertarian"
        }
    """

    def __init__(self, name: str = "SpectrumThinking",
                 config: Optional[Dict[str, Any]] = None):
        self._positions:     Dict[str, float] = {}
        self._spectrum_label: str = "generic_spectrum"
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "polarity_weight":    0.5,   # weight of distance-from-centre
            "coherence_radius":   0.2,   # cluster width considered coherent
            "extremism_threshold": 0.85, # position this extreme gets flagged
        }

    def ingest(self, input_data: Any,
               context: Optional[Dict[str, Any]] = None) -> None:
        if isinstance(input_data, dict):
            self._spectrum_label = input_data.get("spectrum_label", self._spectrum_label)
            for k, v in input_data.get("claims", {}).items():
                if isinstance(v, (int, float)):
                    self._positions[k] = float(v)
                    # confidence = centrality (distance from extremes)
                    centrality = 1.0 - abs(float(v) - 0.5) * 2.0
                    self.update_belief(k, centrality)
        elif isinstance(input_data, str):
            self._positions[input_data] = 0.5
            self.update_belief(input_data, 0.5)

    def reason(self) -> ThinkingOutput:
        start     = time.time()
        pol_w     = self.parameters["polarity_weight"]
        coh_r     = self.parameters["coherence_radius"]
        ext_thr   = self.parameters["extremism_threshold"]

        positions = list(self._positions.values())
        mean_pos  = float(np.mean(positions)) if positions else 0.5
        spread    = float(np.std(positions)) if len(positions) > 1 else 0.0

        updates: Dict[str, float] = {}
        contradictions: List[Contradiction] = []
        insights = [
            f"SpectrumThinking [{self._spectrum_label}]: mean_position={mean_pos:.3f}, spread={spread:.3f}"
        ]

        for claim, pos in self._positions.items():
            # confidence = 1 minus normalised polarity pull
            polarity     = abs(pos - 0.5) * 2.0     # 0 = centre, 1 = extreme
            distance_from_mean = abs(pos - mean_pos)

            confidence = max(0.0, 1.0 - pol_w * polarity)

            # penalise outliers
            if distance_from_mean > coh_r:
                confidence = max(0.0, confidence - (distance_from_mean - coh_r))
                contradictions.append(Contradiction(
                    belief_a=claim,
                    belief_b=f"cluster_centre ({mean_pos:.2f})",
                    severity=distance_from_mean,
                    explanation=f"Claim at pos={pos:.2f} is outside coherence radius={coh_r}",
                ))

            # flag extremism
            if pos >= ext_thr or pos <= (1.0 - ext_thr):
                insights.append(f"  EXTREME: '{claim[:40]}' pos={pos:.2f} on [{self._spectrum_label}]")

            updates[claim] = round(confidence, 4)

        result = ThinkingOutput(
            module_name=self.name,
            belief_updates=updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "spectrum_label": self._spectrum_label,
                "mean_position":  round(mean_pos, 4),
                "spread":         round(spread, 4),
                "positions":      self._positions,
            },
            processing_time=time.time() - start,
        )
        self.history.append(result)
        return result
