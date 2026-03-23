"""
Contradiction Metrics
=====================

Tracks contradiction rates across sources by comparing
claims made by one source against the broader corpus.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.credibility.contradictions")

try:
    from transformers import pipeline as hf_pipeline
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False


@dataclass
class ContradictionPair:
    """A detected contradiction between two claims."""
    source_a: str
    source_b: str
    claim_a: str
    claim_b: str
    nli_score: float  # contradiction probability
    topic: str = ""


class ContradictionMetrics:
    """
    Measures contradiction rates using NLI (Natural Language Inference).
    Uses facebook/bart-large-mnli for entailment/contradiction scoring.
    """

    def __init__(self, model_name: str = "facebook/bart-large-mnli"):
        self._nli: Optional[Any] = None
        self._history: Dict[str, List[ContradictionPair]] = {}

        if HF_AVAILABLE:
            try:
                self._nli = hf_pipeline("zero-shot-classification", model=model_name, device=-1)
                logger.info(f"ContradictionMetrics loaded: {model_name}")
            except Exception as exc:
                logger.error(f"NLI model load failed: {exc}")

    def check_contradiction(
        self, claim_a: str, claim_b: str, source_a: str = "", source_b: str = ""
    ) -> float:
        """
        Returns contradiction probability (0.0–1.0) between two claims.
        """
        if not self._nli:
            return 0.0

        result = self._nli(
            claim_a,
            candidate_labels=["entailment", "contradiction", "neutral"],
            hypothesis_template="This statement is {}.",
        )
        # We embed claim_b as context and classify claim_a
        # More practical: use cross-encoding
        combined = f"{claim_a} [SEP] {claim_b}"
        result = self._nli(
            combined,
            candidate_labels=["agreement", "contradiction", "unrelated"],
        )
        scores = dict(zip(result["labels"], result["scores"]))
        contradiction_score = scores.get("contradiction", 0.0)

        if contradiction_score > 0.5:
            pair = ContradictionPair(
                source_a=source_a,
                source_b=source_b,
                claim_a=claim_a[:500],
                claim_b=claim_b[:500],
                nli_score=contradiction_score,
            )
            self._history.setdefault(source_a, []).append(pair)

        return contradiction_score

    def get_contradiction_rate(self, source_name: str) -> float:
        """Fraction of claims by this source that contradict the corpus."""
        pairs = self._history.get(source_name, [])
        if not pairs:
            return 0.0
        contradictions = sum(1 for p in pairs if p.nli_score > 0.5)
        return contradictions / len(pairs)

    def get_pairs(self, source_name: str) -> List[ContradictionPair]:
        return self._history.get(source_name, [])
