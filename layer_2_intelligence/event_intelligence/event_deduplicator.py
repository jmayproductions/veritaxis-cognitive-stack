"""
Event Deduplicator
==================

Deduplicates extracted events using embedding similarity
so the same real-world event reported by 14 outlets becomes
one canonical event with 14 source references.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
import numpy as np

logger = logging.getLogger("veritaxis.events.dedup")

try:
    from sentence_transformers import SentenceTransformer
    SBERT_AVAILABLE = True
except ImportError:
    SBERT_AVAILABLE = False

from core.event_intelligence.event_extractor import RawEvent


@dataclass
class CanonicalEvent:
    """A deduplicated real-world event."""
    canonical_id: str
    event_type: str
    description: str
    actors: List[str]
    location: str
    date: Optional[datetime]
    source_count: int
    sources: List[str]
    raw_event_ids: List[str]
    confidence: float
    metadata: Dict[str, Any] = field(default_factory=dict)


class EventDeduplicator:
    """
    Merges duplicate event mentions into canonical events
    using embedding similarity.
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        similarity_threshold: float = 0.80,
    ):
        self.threshold = similarity_threshold
        self._embedder: Optional[Any] = None
        self._canonical: List[CanonicalEvent] = []
        self._canonical_embeddings: Optional[np.ndarray] = None

        if SBERT_AVAILABLE:
            try:
                self._embedder = SentenceTransformer(model_name)
                logger.info(f"EventDeduplicator loaded: {model_name}")
            except Exception as exc:
                logger.error(f"Embedder load failed: {exc}")

    def deduplicate(self, events: List[RawEvent]) -> List[CanonicalEvent]:
        """Process a batch of raw events, merging duplicates."""
        if not self._embedder:
            # No embedder — treat each as unique
            return [self._raw_to_canonical(e) for e in events]

        texts = [e.description for e in events]
        embeddings = self._embedder.encode(texts, convert_to_numpy=True)

        for event, emb in zip(events, embeddings):
            matched = self._find_match(emb)
            if matched is not None:
                self._merge(matched, event)
            else:
                canon = self._raw_to_canonical(event)
                self._canonical.append(canon)
                # Update canonical embeddings
                if self._canonical_embeddings is None:
                    self._canonical_embeddings = emb.reshape(1, -1)
                else:
                    self._canonical_embeddings = np.vstack([self._canonical_embeddings, emb])

        logger.info(f"Dedup: {len(events)} raw → {len(self._canonical)} canonical events")
        return list(self._canonical)

    def get_events(self) -> List[CanonicalEvent]:
        return list(self._canonical)

    def search(self, query: str, top_n: int = 5) -> List[CanonicalEvent]:
        if not self._embedder or not self._canonical:
            return []
        q_emb = self._embedder.encode(query, convert_to_numpy=True)
        sims = np.dot(self._canonical_embeddings, q_emb) / (
            np.linalg.norm(self._canonical_embeddings, axis=1) * np.linalg.norm(q_emb) + 1e-9
        )
        top_idx = np.argsort(sims)[::-1][:top_n]
        return [self._canonical[i] for i in top_idx if sims[i] > 0.3]

    # ------------------------------------------------------------------

    def _find_match(self, embedding: np.ndarray) -> Optional[int]:
        if self._canonical_embeddings is None or len(self._canonical_embeddings) == 0:
            return None
        sims = np.dot(self._canonical_embeddings, embedding) / (
            np.linalg.norm(self._canonical_embeddings, axis=1) * np.linalg.norm(embedding) + 1e-9
        )
        best_idx = int(np.argmax(sims))
        if sims[best_idx] >= self.threshold:
            return best_idx
        return None

    def _merge(self, idx: int, event: RawEvent) -> None:
        canon = self._canonical[idx]
        canon.source_count += 1
        if event.source_name and event.source_name not in canon.sources:
            canon.sources.append(event.source_name)
        canon.raw_event_ids.append(event.event_id)
        for actor in event.actors:
            if actor not in canon.actors:
                canon.actors.append(actor)
        canon.confidence = min(canon.confidence + 0.05, 0.99)

    def _raw_to_canonical(self, event: RawEvent) -> CanonicalEvent:
        return CanonicalEvent(
            canonical_id=f"ev-{event.event_id}",
            event_type=event.event_type,
            description=event.description,
            actors=list(event.actors),
            location=event.location,
            date=event.parsed_date,
            source_count=1,
            sources=[event.source_name] if event.source_name else [],
            raw_event_ids=[event.event_id],
            confidence=event.confidence,
        )
