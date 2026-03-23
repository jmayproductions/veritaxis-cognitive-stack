"""
IntentModelAgent — MSIS-011 Agent 5

Responsibilities:
  - Estimate ILM (Intent-Likelihood Matrix) probabilities per signal
  - Produce a distribution over 6 intent classes:
      inform, persuade, mobilize, entertain, commercial, reputation_management
  - Flag signals with dominant PERSUADE or MOBILIZE intent
  - Update registry.ilm_scores

ILM formula (MSIS-006):
  P(intent | signal) — probabilistic multilabel; sums to ~1.0 across classes.
  Rule-based heuristics used for seed data; in production: fine-tuned classifier.

Heuristic signals:
  - Emotive lexicon density    → PERSUADE / MOBILIZE
  - Question density           → MOBILIZE / PERSUADE
  - Data / statistic presence  → INFORM
  - Price / product mention    → COMMERCIAL
  - Self-reference (our/we)    → REPUTATION_MANAGEMENT
  - Entertainment markers      → ENTERTAIN
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import MSISRegistry, ILMScore, IntentClass, Signal


@dataclass
class IntentReport:
    signal_id: str
    dominant_intent: IntentClass
    mobilize_prob: float
    persuade_prob: float
    flags: List[str] = field(default_factory=list)


class IntentModelAgent:
    """
    Agent 5 — Intent-Likelihood Matrix estimation.

    Usage::
        agent = IntentModelAgent(registry)
        reports = agent.run()
    """

    MOBILIZE_THRESHOLD  = 0.25   # above this → HIGH_MOBILIZE flag
    PERSUADE_THRESHOLD  = 0.35   # above this → HIGH_PERSUADE flag
    CONFIDENCE_MINIMUM  = 0.60   # below this → LOW_CONFIDENCE flag

    # Lexicons — weighted keyword sets
    _EMOTIVE = frozenset([
        "invasion", "crisis", "surge", "catastrophe", "threat", "danger",
        "alarming", "urgent", "outrage", "extreme", "radical", "devastating",
        "historic", "unprecedented", "alarmed", "shocking",
    ])
    _DATA_MARKERS = frozenset([
        "%", "percent", "data", "study", "confirms", "record",
        "baseline", "mm", "°c", "celsius", "report", "survey",
    ])
    _COMMERCIAL = frozenset([
        "buy", "sale", "offer", "discount", "price", "product", "subscribe",
        "deal", "stock", "market",
    ])
    _REPUTATION = frozenset(["our", "we", "the administration", "spokesperson"])
    _ENTERTAIN  = frozenset(["hilarious", "funny", "viral", "meme", "celebrity", "entertainment"])

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> List[IntentReport]:
        """
        Estimate ILM for all signals not already scored in registry.ilm_scores.
        Existing scores are re-validated and flagged if needed.
        """
        reports: List[IntentReport] = []

        for sig_id, sig in self.registry.signals.items():
            if sig_id in self.registry.ilm_scores:
                # Already seeded — validate and flag if thresholds exceeded
                score = self.registry.ilm_scores[sig_id]
                flags = self._threshold_flags(sig_id, score.mobilize_prob, score.persuade_prob,
                                               score.confidence)
                reports.append(IntentReport(
                    signal_id       = sig_id,
                    dominant_intent = score.dominant_intent,
                    mobilize_prob   = score.mobilize_prob,
                    persuade_prob   = score.persuade_prob,
                    flags           = flags or ["SEEDED"],
                ))
            else:
                score = self._estimate(sig)
                self.registry.ilm_scores[sig_id] = score
                flags = self._threshold_flags(
                    sig_id, score.mobilize_prob, score.persuade_prob, score.confidence
                )
                reports.append(IntentReport(
                    signal_id       = sig_id,
                    dominant_intent = score.dominant_intent,
                    mobilize_prob   = score.mobilize_prob,
                    persuade_prob   = score.persuade_prob,
                    flags           = flags,
                ))

        return reports

    def describe(self) -> dict:
        return {
            "agent": "IntentModelAgent",
            "role": "MSIS-011 Agent 5 — ILM intent probability estimation",
            "ilm_scores_in_registry": len(self.registry.ilm_scores),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    def _estimate(self, sig: Signal) -> ILMScore:
        """Heuristic ILM estimation from signal content."""
        text   = sig.content_snippet.lower()
        tokens = set(re.findall(r"\b\w+\b", text))

        emotive_hits    = len(tokens & self._EMOTIVE)
        data_hits       = len(tokens & self._DATA_MARKERS)
        commercial_hits = len(tokens & self._COMMERCIAL)
        rep_hits        = len(tokens & self._REPUTATION)
        entertain_hits  = len(tokens & self._ENTERTAIN)
        question_count  = text.count("?")

        # Raw scores (unnormalized)
        raw = {
            IntentClass.INFORM.value:                 max(0.0, data_hits * 0.18),
            IntentClass.PERSUADE.value:               max(0.0, emotive_hits * 0.15),
            IntentClass.MOBILIZE.value:               max(0.0, question_count * 0.12 + emotive_hits * 0.08),
            IntentClass.ENTERTAIN.value:              max(0.0, entertain_hits * 0.20),
            IntentClass.COMMERCIAL.value:             max(0.0, commercial_hits * 0.20),
            IntentClass.REPUTATION_MANAGEMENT.value:  max(0.0, rep_hits * 0.15),
        }

        # Ensure minimum inform probability (all signals carry some information)
        raw[IntentClass.INFORM.value] = max(raw[IntentClass.INFORM.value], 0.10)

        total = sum(raw.values()) or 1.0
        probs = {k: round(v / total, 3) for k, v in raw.items()}

        dominant = max(probs, key=probs.get)  # type: ignore[arg-type]
        dominant_enum = IntentClass(dominant)

        confidence = min(1.0, max(probs.values()) / 0.5)  # rough confidence scaling

        flags: List[str] = []
        if probs[IntentClass.MOBILIZE.value] >= self.MOBILIZE_THRESHOLD:
            flags.append("HIGH_MOBILIZE")
        if probs[IntentClass.PERSUADE.value] >= self.PERSUADE_THRESHOLD:
            flags.append("HIGH_PERSUADE")

        return ILMScore(
            signal_id       = sig.signal_id,
            source_id       = sig.source_id,
            probabilities   = probs,
            dominant_intent = dominant_enum,
            confidence      = round(confidence, 3),
            flags           = flags,
        )

    def _threshold_flags(
        self, sig_id: str, mob: float, per: float, conf: float
    ) -> List[str]:
        flags: List[str] = []
        if mob >= self.MOBILIZE_THRESHOLD:
            flags.append(f"HIGH_MOBILIZE:{sig_id}:{mob:.2f}")
        if per >= self.PERSUADE_THRESHOLD:
            flags.append(f"HIGH_PERSUADE:{sig_id}:{per:.2f}")
        if conf < self.CONFIDENCE_MINIMUM:
            flags.append(f"LOW_CONFIDENCE:{sig_id}:{conf:.2f}")
        return flags
