"""
Weight Adjuster — Step 6.

Updates the selection weights used by ASC's CapabilityMapper:
  agent_priority_weight   — boost high performers, penalise chronic failures
  domain_affinity_bias    — domain that produced best results gets higher weight
  historical_success_bias — smoothed running average of composite scores

Weights are bounded to [0.1, 2.0] to prevent runaway reinforcement.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import AgentScore, WeightUpdate

_MIN_WEIGHT = 0.10
_MAX_WEIGHT = 2.00
_LEARN_RATE = 0.15   # how aggressively weights shift each run


class WeightAdjuster:
    """Compute updated selection weights from current agent scores."""

    def adjust(
        self,
        agent_scores: List[AgentScore],
        current_weights: Dict[str, float],
        agent_pool: List[Any],
    ) -> tuple[Dict[str, float], List[WeightUpdate]]:
        """
        Args:
            agent_scores:    scores from ScoringEngine
            current_weights: existing weight dict (agent_name → weight)
            agent_pool:      full pool (for agents not in current trace)

        Returns:
            (updated_weights, list_of_WeightUpdate)
        """
        new_weights = dict(current_weights)
        updates: List[WeightUpdate] = []

        for score in agent_scores:
            name   = score.agent_name
            old_w  = current_weights.get(name, 1.0)

            # Gradient: positive if score > 0.5, negative otherwise
            delta  = _LEARN_RATE * (score.composite - 0.5)
            new_w  = max(_MIN_WEIGHT, min(_MAX_WEIGHT, old_w + delta))
            new_w  = round(new_w, 4)

            if abs(new_w - old_w) > 0.001:
                new_weights[name] = new_w
                updates.append(WeightUpdate(
                    agent_name=name,
                    weight_field="agent_priority_weight",
                    old_value=round(old_w, 4),
                    new_value=new_w,
                    delta=round(new_w - old_w, 4),
                ))

        # Domain affinity: find best-performing domain and note it
        domain_scores: Dict[str, List[float]] = {}
        for a in agent_pool:
            name   = a.get("agent_name", "??") if isinstance(a, dict) else getattr(a, "agent_name", "??")
            domain = a.get("domain", "general") if isinstance(a, dict) else getattr(a, "domain", "general")
            sc = next((s.composite for s in agent_scores if s.agent_name == name), None)
            if sc is not None:
                domain_scores.setdefault(domain, []).append(sc)

        for domain, scores in domain_scores.items():
            avg = sum(scores) / len(scores)
            key = f"domain_affinity::{domain}"
            old = current_weights.get(key, 1.0)
            delta = _LEARN_RATE * (avg - 0.5)
            nw = round(max(_MIN_WEIGHT, min(_MAX_WEIGHT, old + delta)), 4)
            if abs(nw - old) > 0.001:
                new_weights[key] = nw
                updates.append(WeightUpdate(
                    agent_name=f"<domain:{domain}>",
                    weight_field="domain_affinity",
                    old_value=round(old, 4),
                    new_value=nw,
                    delta=round(nw - old, 4),
                ))

        return new_weights, updates
