"""
Narrative Classifier
====================

Classifies topic clusters into narrative frames using
zero-shot NLI and pattern-based heuristics.

Output categories:
  - Escalation / De-escalation narrative
  - Blame attribution
  - Victimhood framing
  - Whataboutism
  - Conspiracy
  - Legitimacy challenge
  - Historical revisionism
  - Economic coercion framing
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger("veritaxis.narrative.classifier")

try:
    from transformers import pipeline as hf_pipeline
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    logger.warning("transformers not installed — classifier uses heuristics only")


class NarrativeFrame(Enum):
    ESCALATION = "escalation"
    DE_ESCALATION = "de-escalation"
    BLAME_ATTRIBUTION = "blame_attribution"
    VICTIMHOOD = "victimhood"
    WHATABOUTISM = "whataboutism"
    CONSPIRACY = "conspiracy"
    LEGITIMACY_CHALLENGE = "legitimacy_challenge"
    HISTORICAL_REVISIONISM = "historical_revisionism"
    ECONOMIC_COERCION = "economic_coercion"
    HUMANITARIAN = "humanitarian"
    PROPAGANDA = "propaganda"
    NEUTRAL_REPORTING = "neutral_reporting"
    UNKNOWN = "unknown"


@dataclass
class NarrativeClassification:
    """Classification result for a topic cluster."""
    cluster_topic_id: int
    primary_frame: NarrativeFrame
    frame_scores: Dict[str, float]
    confidence: float
    label: str
    actors: List[str]
    keywords: List[str]
    evidence_snippets: List[str]


# Candidate labels for zero-shot classification
_ZS_LABELS = [
    "military escalation or threat of war",
    "peace negotiation or de-escalation",
    "blame attribution against a specific country or leader",
    "victimhood or suffering narrative",
    "whataboutism or deflection",
    "conspiracy theory",
    "challenge to political legitimacy",
    "historical revisionism",
    "economic sanctions or coercion",
    "humanitarian crisis",
    "state propaganda or disinformation",
    "neutral factual reporting",
]

_LABEL_TO_FRAME: Dict[str, NarrativeFrame] = {
    _ZS_LABELS[0]: NarrativeFrame.ESCALATION,
    _ZS_LABELS[1]: NarrativeFrame.DE_ESCALATION,
    _ZS_LABELS[2]: NarrativeFrame.BLAME_ATTRIBUTION,
    _ZS_LABELS[3]: NarrativeFrame.VICTIMHOOD,
    _ZS_LABELS[4]: NarrativeFrame.WHATABOUTISM,
    _ZS_LABELS[5]: NarrativeFrame.CONSPIRACY,
    _ZS_LABELS[6]: NarrativeFrame.LEGITIMACY_CHALLENGE,
    _ZS_LABELS[7]: NarrativeFrame.HISTORICAL_REVISIONISM,
    _ZS_LABELS[8]: NarrativeFrame.ECONOMIC_COERCION,
    _ZS_LABELS[9]: NarrativeFrame.HUMANITARIAN,
    _ZS_LABELS[10]: NarrativeFrame.PROPAGANDA,
    _ZS_LABELS[11]: NarrativeFrame.NEUTRAL_REPORTING,
}


class NarrativeClassifier:
    """
    Classifies clusters into narrative frames using
    zero-shot NLI (facebook/bart-large-mnli).
    """

    def __init__(self, model_name: str = "facebook/bart-large-mnli"):
        self._classifier: Optional[Any] = None

        if HF_AVAILABLE:
            try:
                self._classifier = hf_pipeline(
                    "zero-shot-classification",
                    model=model_name,
                    device=-1,  # CPU; change to 0 for GPU
                )
                logger.info(f"NarrativeClassifier loaded: {model_name}")
            except Exception as exc:
                logger.error(f"Failed to load classifier: {exc}")

    def classify_cluster(
        self,
        representative_texts: List[str],
        keywords: List[str],
        topic_id: int = -1,
    ) -> NarrativeClassification:
        """Classify a topic cluster based on its representative docs."""
        combined = " ".join(representative_texts[:5])[:2000]

        if self._classifier:
            return self._classify_nli(combined, keywords, topic_id)
        return self._classify_heuristic(combined, keywords, topic_id)

    def classify_batch(
        self, clusters: List[Dict[str, Any]]
    ) -> List[NarrativeClassification]:
        """Classify a batch of clusters."""
        results: List[NarrativeClassification] = []
        for c in clusters:
            results.append(self.classify_cluster(
                representative_texts=c.get("representative_docs", []),
                keywords=c.get("keywords", []),
                topic_id=c.get("topic_id", -1),
            ))
        return results

    # ------------------------------------------------------------------
    # NLI-based classification
    # ------------------------------------------------------------------

    def _classify_nli(
        self, text: str, keywords: List[str], topic_id: int
    ) -> NarrativeClassification:
        result = self._classifier(text, _ZS_LABELS, multi_label=True)
        scores = dict(zip(result["labels"], result["scores"]))

        top_label = result["labels"][0]
        top_score = result["scores"][0]
        frame = _LABEL_TO_FRAME.get(top_label, NarrativeFrame.UNKNOWN)

        return NarrativeClassification(
            cluster_topic_id=topic_id,
            primary_frame=frame,
            frame_scores={_LABEL_TO_FRAME.get(l, NarrativeFrame.UNKNOWN).value: s for l, s in scores.items()},
            confidence=top_score,
            label=top_label,
            actors=[],
            keywords=keywords,
            evidence_snippets=[text[:500]],
        )

    # ------------------------------------------------------------------
    # Heuristic fallback
    # ------------------------------------------------------------------

    _KEYWORD_PATTERNS: Dict[NarrativeFrame, List[str]] = {
        NarrativeFrame.ESCALATION: ["escalat", "war", "missile", "attack", "troops", "invasion", "strike"],
        NarrativeFrame.DE_ESCALATION: ["ceasefire", "negotiat", "peace", "diplomacy", "talks", "treaty"],
        NarrativeFrame.BLAME_ATTRIBUTION: ["responsible", "fault", "caused by", "blame", "accused"],
        NarrativeFrame.VICTIMHOOD: ["victim", "suffer", "civilian casualt", "humanitarian"],
        NarrativeFrame.WHATABOUTISM: ["what about", "hypocris", "double standard"],
        NarrativeFrame.CONSPIRACY: ["conspir", "false flag", "cover-up", "secret", "cabal"],
        NarrativeFrame.PROPAGANDA: ["propaganda", "disinform", "fake news", "state media"],
    }

    def _classify_heuristic(
        self, text: str, keywords: List[str], topic_id: int
    ) -> NarrativeClassification:
        text_lower = text.lower()
        kw_lower = " ".join(keywords).lower()
        combined = text_lower + " " + kw_lower

        scores: Dict[str, float] = {}
        for frame, patterns in self._KEYWORD_PATTERNS.items():
            hits = sum(1 for p in patterns if p in combined)
            scores[frame.value] = min(hits / max(len(patterns), 1), 1.0)

        if scores:
            best_frame_val = max(scores, key=scores.get)  # type: ignore[arg-type]
            best_frame = NarrativeFrame(best_frame_val)
            confidence = scores[best_frame_val]
        else:
            best_frame = NarrativeFrame.UNKNOWN
            confidence = 0.0

        return NarrativeClassification(
            cluster_topic_id=topic_id,
            primary_frame=best_frame,
            frame_scores=scores,
            confidence=confidence,
            label=best_frame.value,
            actors=[],
            keywords=keywords,
            evidence_snippets=[text[:500]],
        )
