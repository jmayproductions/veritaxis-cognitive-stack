"""
Bayesian Thinking Module — Sequential Belief Revision via Bayes' Theorem

Mathematical Foundation:
    P(H | E) = P(E | H) * P(H) / P(E)

    Where:
    - P(H)      = Prior: initial degree of belief in hypothesis H
    - P(E | H)  = Likelihood: probability of observing evidence E given H is true
    - P(E | ¬H) = Likelihood under negation
    - P(E)      = P(E|H)*P(H) + P(E|¬H)*P(¬H)   [law of total probability]
    - P(H | E)  = Posterior: updated belief after observing E

Sequential updating (log-odds form, numerically stable):
    log_odds(H|E_1..E_n) = log_odds(H) + Σ log(P(E_i|H) / P(E_i|¬H))

Bayes Factor (K):
    K = P(E|H) / P(E|¬H)

Jeffreys' Scale for Bayes Factors:
    K < 1       → Negative evidence (supports ¬H)
    1 ≤ K < 3   → Anecdotal for H
    3 ≤ K < 10  → Moderate for H
    10 ≤ K < 30 → Strong for H
    30 ≤ K < 100→ Very strong for H
    K ≥ 100     → Decisive for H
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from ..core.base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState
import time
from collections import defaultdict


class BayesianHypothesis:
    """
    Tracks the full Bayesian belief revision trail for one hypothesis.

    Stores prior, all evidence applied, posterior after each step,
    and diagnostic information (belief revision magnitude, Jeffreys
    classification of cumulative evidence).
    """

    def __init__(self, hypothesis_id: str, label: str = "", prior: float = 0.5):
        self.hypothesis_id = hypothesis_id
        self.label = label or hypothesis_id
        self.prior = float(np.clip(prior, 1e-6, 1.0 - 1e-6))
        self.posterior = self.prior
        self.revision_trail: List[Dict[str, Any]] = []
        self.evidence_count: int = 0

    def update(self, likelihood_h: float, likelihood_not_h: float,
               evidence_label: str = "evidence") -> float:
        """
        Apply one Bayesian update step in log-odds form.

        Args:
            likelihood_h:     P(E|H)  — probability evidence occurs if H is true
            likelihood_not_h: P(E|¬H) — probability evidence occurs if H is false
            evidence_label:   Human-readable label for audit trail

        Returns:
            Updated posterior.
        """
        lh = float(np.clip(likelihood_h, 1e-9, 1.0 - 1e-9))
        lnh = float(np.clip(likelihood_not_h, 1e-9, 1.0 - 1e-9))
        bayes_factor = lh / lnh

        prior_log_odds = np.log(self.posterior / (1.0 - self.posterior))
        posterior_log_odds = prior_log_odds + np.log(bayes_factor)
        new_posterior = float(np.clip(1.0 / (1.0 + np.exp(-posterior_log_odds)), 1e-6, 1.0 - 1e-6))

        self.revision_trail.append({
            "step": self.evidence_count + 1,
            "evidence": evidence_label,
            "prior_to_step": round(self.posterior, 6),
            "likelihood_h": round(lh, 4),
            "likelihood_not_h": round(lnh, 4),
            "bayes_factor": round(bayes_factor, 4),
            "log_bf": round(float(np.log(bayes_factor)), 4),
            "posterior": round(new_posterior, 6),
        })

        self.posterior = new_posterior
        self.evidence_count += 1
        return new_posterior

    @property
    def total_log_bayes_factor(self) -> float:
        """Sum of log(BF) across all evidence — overall diagnostic strength."""
        return float(sum(step["log_bf"] for step in self.revision_trail))

    @property
    def belief_revision_magnitude(self) -> float:
        """Absolute shift in log-odds from prior to current posterior."""
        prior_lo = np.log(self.prior / (1.0 - self.prior))
        post_lo = np.log(self.posterior / (1.0 - self.posterior))
        return float(abs(float(post_lo) - float(prior_lo)))

    @property
    def diagnostic_strength(self) -> str:
        brm = self.belief_revision_magnitude
        if brm < 0.3:
            return "negligible"
        elif brm < 1.1:
            return "weak"
        elif brm < 2.3:
            return "moderate"
        elif brm < 4.6:
            return "strong"
        else:
            return "decisive"

    @property
    def is_confirmed(self) -> bool:
        return self.posterior >= 0.9

    @property
    def is_refuted(self) -> bool:
        return self.posterior <= 0.1


class BayesianThinkingModule(ThinkingModule):
    """
    Bayesian Thinking — Sequential belief revision via Bayes' theorem.

    Key Features:
    - Explicit priors, likelihoods, and sequentially updated posteriors per hypothesis
    - Log-odds updates (numerically stable for extreme likelihoods)
    - Full revision trail for every hypothesis (complete transparency)
    - Jeffreys' scale Bayes factor classification per evidence item
    - Prior sensitivity analysis: how robust is the posterior if the prior shifts ±range?
    - Mutual exclusivity detection for competing hypotheses
    - Supports multi-hypothesis comparison with normalised posterior distribution

    Operational modes:
    - Single hypothesis: simple P(H|E) updating
    - Competing hypotheses: mutual exclusivity check, normalise posteriors to distribution
    """

    def __init__(self, name: str = "BayesianThinking",
                 config: Optional[Dict[str, Any]] = None):
        self.hypotheses: Dict[str, BayesianHypothesis] = {}
        self.evidence_queue: List[Dict[str, Any]] = []
        super().__init__(name, config)

    def _initialize_parameters(self) -> Dict[str, float]:
        return {
            "default_prior": 0.5,          # Prior if not specified
            "sensitivity_range": 0.25,     # ± range for prior sensitivity analysis
            "mutual_exclusivity_threshold": 0.7,  # Both > this → contradiction
            "high_confidence_threshold": 0.85,    # Posterior above this = confirmed
            "low_confidence_threshold": 0.15,     # Posterior below this = refuted
            "min_likelihood": 1e-6,        # Floor for likelihood values
            "normalise_competing": 1.0,    # If 1.0, normalise when >1 hypothesis given
        }

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Ingest hypotheses (with priors) and evidence (with likelihoods).

        Expected input_data format:
        {
            "hypotheses": [
                {
                    "id": "H1",
                    "label": "The suspect was at the scene",
                    "prior": 0.3
                }
            ],
            "evidence": [
                {
                    "label": "DNA match at scene",
                    "likelihood_if_true":  0.95,   # P(E|H)
                    "likelihood_if_false": 0.02,   # P(E|¬H)
                    "applies_to": ["H1", "H2"]     # optional — default: all hypotheses
                }
            ]
        }
        """
        if isinstance(input_data, dict):
            for hyp in input_data.get("hypotheses", []):
                hyp_id = hyp.get("id", f"H{len(self.hypotheses) + 1}")
                label = hyp.get("label", hyp_id)
                prior = float(hyp.get("prior", self.parameters["default_prior"]))
                self.hypotheses[hyp_id] = BayesianHypothesis(hyp_id, label, prior)
                self.update_belief(hyp_id, prior)

            for ev in input_data.get("evidence", []):
                self.evidence_queue.append(ev)

        elif isinstance(input_data, str):
            hyp_id = f"H{len(self.hypotheses) + 1}"
            self.hypotheses[hyp_id] = BayesianHypothesis(
                hyp_id, input_data, self.parameters["default_prior"]
            )
            self.update_belief(hyp_id, self.parameters["default_prior"])

    def _jeffreys_label(self, bayes_factor: float) -> str:
        """Classify a Bayes factor on Jeffreys' scale."""
        if bayes_factor < 1.0:
            return f"NEGATIVE (BF={bayes_factor:.3f}, supports ¬H)"
        elif bayes_factor < 3.0:
            return f"anecdotal (BF={bayes_factor:.2f})"
        elif bayes_factor < 10.0:
            return f"moderate (BF={bayes_factor:.2f})"
        elif bayes_factor < 30.0:
            return f"strong (BF={bayes_factor:.2f})"
        elif bayes_factor < 100.0:
            return f"very strong (BF={bayes_factor:.1f})"
        else:
            return f"DECISIVE (BF={bayes_factor:.0f})"

    def _prior_sensitivity(self, hyp_id: str) -> Tuple[float, float]:
        """
        Run prior sensitivity analysis: re-apply all evidence using ±sensitivity_range priors.
        Returns (posterior_low_prior, posterior_high_prior).
        """
        hyp = self.hypotheses.get(hyp_id)
        if not hyp or not self.evidence_queue:
            p = hyp.posterior if hyp else 0.5
            return (p, p)

        r = self.parameters["sensitivity_range"]
        low_prior = float(np.clip(hyp.prior - r, 0.05, 0.95))
        high_prior = float(np.clip(hyp.prior + r, 0.05, 0.95))
        results = []

        for test_prior in [low_prior, high_prior]:
            test_hyp = BayesianHypothesis(f"{hyp_id}_sens", prior=test_prior)
            for ev in self.evidence_queue:
                applies = ev.get("applies_to", list(self.hypotheses.keys()))
                if hyp_id not in applies:
                    continue
                lh = float(ev.get("likelihood_if_true", 0.5))
                lnh = float(ev.get("likelihood_if_false", 0.5))
                test_hyp.update(lh, lnh, ev.get("label", "ev"))
            results.append(test_hyp.posterior)

        return (results[0], results[1])

    def _normalise_posteriors(self) -> Dict[str, float]:
        """
        When hypotheses are mutually exclusive and exhaustive, normalise their posteriors
        to form a proper probability distribution over the hypothesis space.
        """
        total = sum(h.posterior for h in self.hypotheses.values())
        if total <= 0:
            k = len(self.hypotheses)
            return {hid: 1.0 / k for hid in self.hypotheses}
        return {hid: h.posterior / total for hid, h in self.hypotheses.items()}

    def reason(self) -> ThinkingOutput:
        """
        Perform sequential Bayesian updating over all hypotheses and evidence.

        Output includes: posterior per hypothesis, Jeffreys classification
        per evidence item, prior sensitivity range, mutual-exclusivity
        contradiction detection, and dominant hypothesis identification.
        """
        start_time = time.time()
        belief_updates: Dict[str, float] = {}
        insights: List[str] = []
        contradictions: List[Contradiction] = []

        if not self.hypotheses:
            insights.append(
                "⚠ No hypotheses registered. Provide hypotheses with priors to begin."
            )
            return ThinkingOutput(
                belief_updates={},
                insights=insights,
                contradictions=[],
                processing_time=time.time() - start_time,
                module_name=self.name
            )

        insights.append(
            f"⚖ Bayesian inference: {len(self.hypotheses)} hypotheses, "
            f"{len(self.evidence_queue)} evidence items"
        )

        # --- Apply evidence sequentially ---
        for ev in self.evidence_queue:
            ev_label = ev.get("label", "unnamed_evidence")
            applies_to = ev.get("applies_to", list(self.hypotheses.keys()))
            lh = float(np.clip(ev.get("likelihood_if_true", 0.5),
                               self.parameters["min_likelihood"], 1.0 - 1e-9))
            lnh = float(np.clip(ev.get("likelihood_if_false", 0.5),
                                self.parameters["min_likelihood"], 1.0 - 1e-9))
            bf = lh / lnh

            insights.append(f"\n📋 '{ev_label}' — {self._jeffreys_label(bf)}")

            for hyp_id, hyp in self.hypotheses.items():
                if hyp_id not in applies_to:
                    continue
                before = hyp.posterior
                after = hyp.update(lh, lnh, ev_label)
                delta_str = f"{'↑' if after > before else '↓'}{abs(after - before):.4f}"
                insights.append(f"   {hyp_id}: {before:.4f} → {after:.4f} ({delta_str})")

        # --- Normalise if competing hypotheses ---
        normalised: Dict[str, float] = {}
        if len(self.hypotheses) > 1 and self.parameters["normalise_competing"] == 1.0:
            normalised = self._normalise_posteriors()

        # --- Final posteriors and diagnostics ---
        insights.append("\n📊 FINAL POSTERIORS:")
        for hyp_id, hyp in self.hypotheses.items():
            low_s, high_s = self._prior_sensitivity(hyp_id)
            sensitivity = abs(high_s - low_s)
            norm_str = f" (normalised={normalised[hyp_id]:.4f})" if normalised else ""

            insights.append(
                f"  {hyp_id} [{hyp.label[:40]}]:\n"
                f"    prior={hyp.prior:.4f} → posterior={hyp.posterior:.4f}{norm_str}\n"
                f"    revision={hyp.diagnostic_strength}, "
                f"sensitivity_range=±{sensitivity:.3f}, "
                f"cumulative_logBF={hyp.total_log_bayes_factor:+.3f}"
            )

            if sensitivity > 0.2:
                insights.append(
                    f"    ⚠ High prior sensitivity (Δ={sensitivity:.3f}) — "
                    f"prior choice matters; consider anchoring with domain knowledge"
                )

            if hyp.is_confirmed:
                insights.append(f"    ✅ CONFIRMED (posterior ≥ 0.90)")
            elif hyp.is_refuted:
                insights.append(f"    ❌ REFUTED (posterior ≤ 0.10)")

            final_val = normalised.get(hyp_id, hyp.posterior)
            belief_updates[hyp_id] = round(final_val, 6)
            self.update_belief(hyp_id, final_val)

        # --- Contradiction detection: competing hypotheses both high ---
        hyp_list = list(self.hypotheses.items())
        mut_ex_t = self.parameters["mutual_exclusivity_threshold"]
        for i, (id_a, h_a) in enumerate(hyp_list):
            for id_b, h_b in hyp_list[i + 1:]:
                if h_a.posterior > mut_ex_t and h_b.posterior > mut_ex_t:
                    contradictions.append(Contradiction(
                        belief_a=id_a,
                        belief_b=id_b,
                        severity=float(min(h_a.posterior, h_b.posterior) - 0.5),
                        resolution_hint=(
                            "Both hypotheses hold high posteriors simultaneously. "
                            "Check: are they truly mutually exclusive? "
                            "If yes, likelihoods or priors may need revision."
                        )
                    ))
                    insights.append(
                        f"  ⚡ CONTRADICTION: {id_a} ({h_a.posterior:.3f}) and "
                        f"{id_b} ({h_b.posterior:.3f}) both exceed {mut_ex_t:.2f}"
                    )

        # --- Dominant hypothesis ---
        if self.hypotheses:
            use_posteriors = normalised if normalised else {
                hid: h.posterior for hid, h in self.hypotheses.items()
            }
            dominant_id = max(use_posteriors, key=lambda x: use_posteriors[x])
            dominant_h = self.hypotheses[dominant_id]
            insights.append(
                f"\n🏆 Dominant hypothesis: '{dominant_id}' [{dominant_h.label[:40]}] "
                f"p={use_posteriors[dominant_id]:.4f}"
            )

        total_evidence_applied = sum(h.evidence_count for h in self.hypotheses.values())
        insights.append(
            f"\n✅ Bayesian analysis complete. "
            f"{total_evidence_applied} evidence applications across "
            f"{len(self.hypotheses)} hypotheses."
        )

        return ThinkingOutput(
            belief_updates=belief_updates,
            insights=insights,
            contradictions=contradictions,
            processing_time=time.time() - start_time,
            module_name=self.name
        )
