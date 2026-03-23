"""
Scoring Engine — Step 2.

Scores each agent across four dimensions:
  accuracy   (0.35) — output vs ground_truth, or density proxy
  coherence  (0.25) — internal output consistency
  usefulness (0.25) — user feedback or heuristic completeness
  efficiency (0.15) — output density per millisecond

composite = accuracy×0.35 + coherence×0.25 + usefulness×0.25 + efficiency×0.15
"""
from __future__ import annotations

import math
import re
import statistics
from typing import Any, Dict, List, Optional

from ..models import AgentScore, SwarmScore
from .trace_analyzer import TraceAnalysis

_WEAK_THRESHOLD = 0.55


class ScoringEngine:
    """Score agents and the overall swarm from trace analysis."""

    def score(
        self,
        trace: List[Dict[str, Any]],
        analysis: TraceAnalysis,
        ground_truth: Optional[str] = None,
        user_feedback: Optional[Dict[str, Any]] = None,
    ) -> SwarmScore:
        agent_scores: List[AgentScore] = []
        for entry in trace:
            name   = entry.get("agent_name", "unknown")
            output = entry.get("output", {})
            lat    = float(entry.get("latency_ms", 1.0))
            sig    = analysis.quality_signals.get(name, {})

            acc  = self._accuracy(name, output, sig, ground_truth)
            coh  = self._coherence(output, sig)
            use  = self._usefulness(name, output, sig, user_feedback)
            eff  = self._efficiency(sig, lat, analysis)

            comp = round(acc*0.35 + coh*0.25 + use*0.25 + eff*0.15, 4)
            agent_scores.append(AgentScore(
                agent_name=name, accuracy=acc, coherence=coh,
                usefulness=use, efficiency=eff, composite=comp,
                latency_ms=lat,
            ))

        overall = (
            round(statistics.mean(s.composite for s in agent_scores), 4)
            if agent_scores else 0.0
        )
        weak = [s.agent_name for s in agent_scores if s.composite < _WEAK_THRESHOLD]

        return SwarmScore(
            overall=overall,
            agent_scores=agent_scores,
            bottlenecks=analysis.bottlenecks,
            weak_agents=weak,
        )

    # ── Individual dimension scorers ──────────────────────────────────────────

    def _accuracy(
        self,
        name: str,
        output: Dict[str, Any],
        sig: Dict[str, Any],
        ground_truth: Optional[str],
    ) -> float:
        if ground_truth:
            return self._gt_accuracy(output, ground_truth)
        # Density proxy: confidence + rule count signal
        return round(min(1.0, sig.get("output_density", 0.0) * 1.1), 4)

    def _gt_accuracy(self, output: Dict[str, Any], gt: str) -> float:
        """Keyword overlap between output text and ground truth."""
        out_text = str(output).lower()
        gt_tokens = set(re.findall(r"\b[a-z]{3,}\b", gt.lower()))
        if not gt_tokens:
            return 0.5
        hits = sum(1 for t in gt_tokens if t in out_text)
        return round(hits / len(gt_tokens), 4)

    def _coherence(self, output: Dict[str, Any], sig: Dict[str, Any]) -> float:
        """Internal consistency: confidence is calibrated, rules are non-empty."""
        conf  = float(output.get("confidence", 0.0))
        rules = sig.get("rules_fired", [])

        # Overconfidence penalty: confidence 1.0 with empty rules is suspicious
        if conf >= 0.99 and not rules:
            return 0.2
        # Underconfidence penalty: very low confidence is incoherent
        if conf < 0.1:
            return 0.1

        rule_signal = min(1.0, len(rules) / 3.0)   # 3+ rules = full signal
        conf_score  = min(1.0, conf)
        return round((conf_score * 0.6 + rule_signal * 0.4), 4)

    def _usefulness(
        self,
        name: str,
        output: Dict[str, Any],
        sig: Dict[str, Any],
        feedback: Optional[Dict[str, Any]],
    ) -> float:
        # User feedback takes priority
        if feedback:
            if name in feedback:
                return min(1.0, max(0.0, float(feedback[name])))
            global_rating = feedback.get("overall", feedback.get("global"))
            if global_rating is not None:
                return min(1.0, max(0.0, float(global_rating)))

        # Heuristic: output is non-empty, summary is substantive
        summary = str(output.get("output_summary", ""))
        density = sig.get("output_density", 0.0)
        content_score = min(1.0, len(summary) / 80.0)  # 80+ chars = full
        return round((content_score * 0.5 + density * 0.5), 4)

    def _efficiency(
        self,
        sig: Dict[str, Any],
        latency_ms: float,
        analysis: TraceAnalysis,
    ) -> float:
        """Output density per normalised latency unit."""
        density = sig.get("output_density", 0.0)
        if latency_ms <= 0:
            return density

        # Normalise latency against median across the swarm
        all_lats = list(analysis.latency_map.values())
        if not all_lats:
            return density

        median = statistics.median(all_lats) or 1.0
        ratio  = latency_ms / median   # 1.0 = average; <1.0 = fast
        # Fast agent with good output = high efficiency
        eff = density / max(0.5, math.log1p(ratio))
        return round(min(1.0, eff), 4)
