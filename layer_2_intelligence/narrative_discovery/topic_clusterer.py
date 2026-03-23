"""
Topic Clusterer
===============

BERTopic-based clustering that groups embedded documents into
coherent topics / narrative clusters.  Supports incremental
updates as new sensor items arrive.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timezone
from dataclasses import dataclass, field
import numpy as np

logger = logging.getLogger("veritaxis.narrative.clusterer")

try:
    from bertopic import BERTopic
    BERTOPIC_AVAILABLE = True
except ImportError:
    BERTOPIC_AVAILABLE = False
    logger.warning("BERTopic not installed — topic clustering disabled")

try:
    from sklearn.cluster import HDBSCAN
    HDBSCAN_AVAILABLE = True
except ImportError:
    HDBSCAN_AVAILABLE = False

try:
    from umap import UMAP
    UMAP_AVAILABLE = True
except ImportError:
    UMAP_AVAILABLE = False


@dataclass
class TopicCluster:
    """A discovered topic cluster."""
    topic_id: int
    label: str
    keywords: List[str]
    document_count: int
    representative_docs: List[str]
    coherence_score: float
    first_seen: datetime
    last_updated: datetime
    velocity: float = 0.0         # docs per hour
    metadata: Dict[str, Any] = field(default_factory=dict)


class TopicClusterer:
    """
    Wraps BERTopic for narrative-oriented topic modelling.
    Can run in batch or incremental mode.
    """

    def __init__(
        self,
        min_cluster_size: int = 5,
        nr_topics: Optional[int] = None,
        language: str = "english",
    ):
        self.min_cluster_size = min_cluster_size
        self.nr_topics = nr_topics
        self.language = language
        self._model: Optional[Any] = None
        self._topics: Dict[int, TopicCluster] = {}
        self._doc_count_history: Dict[int, List[Tuple[datetime, int]]] = {}

        self._init_model()

    def _init_model(self) -> None:
        if not BERTOPIC_AVAILABLE:
            logger.warning("BERTopic unavailable — clusterer inert")
            return

        kwargs: Dict[str, Any] = {
            "language": self.language,
            "calculate_probabilities": True,
            "verbose": False,
        }
        if self.nr_topics:
            kwargs["nr_topics"] = self.nr_topics

        # Use HDBSCAN if available for better cluster quality
        if HDBSCAN_AVAILABLE:
            kwargs["hdbscan_model"] = HDBSCAN(
                min_cluster_size=self.min_cluster_size,
                min_samples=2,
                prediction_data=True,
            )
        if UMAP_AVAILABLE:
            kwargs["umap_model"] = UMAP(
                n_neighbors=15,
                n_components=5,
                min_dist=0.0,
                metric="cosine",
            )

        try:
            self._model = BERTopic(**kwargs)
            logger.info("BERTopic model initialised")
        except Exception as exc:
            logger.error(f"BERTopic init failed: {exc}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def fit(
        self,
        texts: List[str],
        embeddings: Optional[np.ndarray] = None,
    ) -> List[TopicCluster]:
        """
        Fit the topic model on a corpus.
        If embeddings are pre-computed, pass them to skip re-encoding.
        Returns discovered TopicCluster objects.
        """
        if not self._model:
            return []

        topics, probs = self._model.fit_transform(texts, embeddings=embeddings)
        return self._extract_clusters(texts, topics)

    def partial_fit(
        self,
        texts: List[str],
        embeddings: Optional[np.ndarray] = None,
    ) -> List[TopicCluster]:
        """
        Incrementally update the model with new documents.
        Falls back to full fit if model wasn't fitted yet.
        """
        if not self._model:
            return []

        if not hasattr(self._model, "topics_") or self._model.topics_ is None:
            return self.fit(texts, embeddings)

        try:
            topics, probs = self._model.transform(texts, embeddings=embeddings)
            # Update cluster metadata
            return self._update_clusters(texts, topics)
        except Exception as exc:
            logger.warning(f"Transform failed, re-fitting: {exc}")
            return self.fit(texts, embeddings)

    def get_topics(self) -> List[TopicCluster]:
        return list(self._topics.values())

    def get_topic(self, topic_id: int) -> Optional[TopicCluster]:
        return self._topics.get(topic_id)

    def search_topics(self, query: str, top_n: int = 5) -> List[TopicCluster]:
        """Find topics most relevant to a query string."""
        if not self._model:
            return []
        try:
            similar, scores = self._model.find_topics(query, top_n=top_n)
            return [self._topics[t] for t in similar if t in self._topics]
        except Exception:
            return []

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _extract_clusters(
        self, texts: List[str], topic_assignments: List[int]
    ) -> List[TopicCluster]:
        now = datetime.now(timezone.utc)
        self._topics.clear()

        topic_info = self._model.get_topic_info()
        for _, row in topic_info.iterrows():
            tid = row["Topic"]
            if tid == -1:
                continue  # outlier cluster

            topic_words = self._model.get_topic(tid)
            keywords = [w for w, _ in topic_words[:10]] if topic_words else []

            # Representative docs
            indices = [i for i, t in enumerate(topic_assignments) if t == tid]
            rep_docs = [texts[i][:300] for i in indices[:3]]

            cluster = TopicCluster(
                topic_id=tid,
                label=", ".join(keywords[:3]) if keywords else f"Topic {tid}",
                keywords=keywords,
                document_count=len(indices),
                representative_docs=rep_docs,
                coherence_score=0.0,
                first_seen=now,
                last_updated=now,
            )
            self._topics[tid] = cluster
            self._doc_count_history.setdefault(tid, []).append((now, len(indices)))

        self._compute_velocities()
        return list(self._topics.values())

    def _update_clusters(
        self, texts: List[str], topic_assignments: List[int]
    ) -> List[TopicCluster]:
        now = datetime.now(timezone.utc)
        for tid in set(topic_assignments):
            if tid == -1:
                continue
            indices = [i for i, t in enumerate(topic_assignments) if t == tid]
            if tid in self._topics:
                self._topics[tid].document_count += len(indices)
                self._topics[tid].last_updated = now
            self._doc_count_history.setdefault(tid, []).append((now, len(indices)))
        self._compute_velocities()
        return list(self._topics.values())

    def _compute_velocities(self) -> None:
        """Compute docs-per-hour velocity for each topic."""
        for tid, history in self._doc_count_history.items():
            if tid not in self._topics or len(history) < 2:
                continue
            t0, c0 = history[0]
            t1, c1 = history[-1]
            hours = max((t1 - t0).total_seconds() / 3600, 0.01)
            total_docs = sum(c for _, c in history)
            self._topics[tid].velocity = total_docs / hours
