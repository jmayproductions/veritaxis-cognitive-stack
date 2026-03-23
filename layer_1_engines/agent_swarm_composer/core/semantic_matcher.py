"""
Semantic Matcher — dense embedding similarity for agent ↔ query matching.

Model: all-MiniLM-L6-v2
  - 22M parameters, 384-dim embeddings
  - ~80MB download (cached by sentence-transformers after first use)
  - ~10ms per query on CPU after warm-up

Embeddings are L2-normalized on creation, so dot product = cosine similarity.
All agent texts are batch-encoded on first call and cached — subsequent queries
against the same agent pool hit the cache with no model inference.

Falls back to TF-IDF cosine when sentence-transformers is not installed.
"""
from __future__ import annotations

import math
import re
from collections import defaultdict
from typing import Dict, List, Optional, Tuple


class SemanticMatcher:
    """
    Semantic similarity engine with lazy model loading and embedding cache.

    Usage:
        matcher = SemanticMatcher()
        score = matcher.similarity("extract pricing tiers", "pricing strategy extractor agent")
        ranked = matcher.rank("build SaaS engine", [agent_text_1, agent_text_2, ...])
    """

    DEFAULT_MODEL = "all-MiniLM-L6-v2"

    def __init__(self, model_name: str = DEFAULT_MODEL) -> None:
        self._model_name = model_name
        self._model = None
        self._cache: Dict[str, "np.ndarray"] = {}
        self._available: Optional[bool] = None
        # TF-IDF fallback state
        self._tfidf_idf: Optional[Dict[str, float]] = None
        self._tfidf_corpus: List[str] = []

    # ── Availability ──────────────────────────────────────────────────────────

    def is_available(self) -> bool:
        """True if sentence-transformers + numpy are installed."""
        if self._available is None:
            try:
                import sentence_transformers  # noqa: F401
                import numpy  # noqa: F401
                self._available = True
            except ImportError:
                self._available = False
        return self._available

    # ── Core API ──────────────────────────────────────────────────────────────

    def similarity(self, text_a: str, text_b: str) -> float:
        """
        Cosine similarity between two texts.

        Returns a value in [0.0, 1.0]:
          ≥ 0.8 → highly similar
          0.5 – 0.8 → related
          0.3 – 0.5 → loosely related
          < 0.3 → unrelated
        """
        if self.is_available():
            return self._semantic_sim(text_a, text_b)
        return self._tfidf_sim(text_a, text_b)

    def rank(
        self,
        query: str,
        candidates: List[str],
    ) -> List[Tuple[str, float]]:
        """
        Rank candidate texts by similarity to query.

        Returns [(text, score), ...] sorted by score descending.
        """
        if not candidates:
            return []
        if self.is_available():
            return self._semantic_rank(query, candidates)
        return self._tfidf_rank(query, candidates)

    def warm_up(self, texts: List[str]) -> None:
        """
        Pre-encode a list of texts into the cache.

        Call this once with all agent texts before running queries.
        Amortizes model load time and batch-encodes everything in one pass.
        """
        if not texts:
            return
        if self.is_available():
            uncached = [t for t in texts if t not in self._cache]
            if uncached:
                self._batch_encode(uncached)
        else:
            # Warm up TF-IDF IDF table with the corpus
            self._build_idf(texts)

    def clear_cache(self) -> None:
        self._cache.clear()
        self._tfidf_idf = None
        self._tfidf_corpus = []

    @property
    def cache_size(self) -> int:
        return len(self._cache)

    @property
    def backend(self) -> str:
        return "sentence-transformers" if self.is_available() else "tfidf"

    # ── Sentence-transformers backend ─────────────────────────────────────────

    def _load_model(self) -> None:
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self._model_name)

    def _encode(self, text: str) -> "np.ndarray":
        if text not in self._cache:
            self._load_model()
            vec = self._model.encode(
                text,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            self._cache[text] = vec
        return self._cache[text]

    def _batch_encode(self, texts: List[str]) -> "np.ndarray":
        self._load_model()
        import numpy as np
        vecs = self._model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
            batch_size=32,
        )
        for text, vec in zip(texts, vecs):
            self._cache[text] = vec
        return np.stack(vecs)

    def _semantic_sim(self, a: str, b: str) -> float:
        import numpy as np
        ea = self._encode(a)
        eb = self._encode(b)
        raw = float(np.dot(ea, eb))
        return max(0.0, min(1.0, raw))

    def _semantic_rank(
        self, query: str, candidates: List[str]
    ) -> List[Tuple[str, float]]:
        import numpy as np
        q_emb = self._encode(query)
        # Batch-encode any uncached candidates
        uncached = [c for c in candidates if c not in self._cache]
        if uncached:
            self._batch_encode(uncached)
        c_embs = np.stack([self._cache[c] for c in candidates])
        scores = (c_embs @ q_emb).tolist()
        ranked = [
            (c, max(0.0, min(1.0, s)))
            for c, s in zip(candidates, scores)
        ]
        return sorted(ranked, key=lambda x: x[1], reverse=True)

    # ── TF-IDF fallback backend ───────────────────────────────────────────────

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return re.findall(r"\b[a-z]{2,}\b", text.lower())

    def _build_idf(self, corpus: List[str]) -> None:
        """Compute IDF weights over a corpus."""
        N = len(corpus)
        df: Dict[str, int] = defaultdict(int)
        for doc in corpus:
            for term in set(self._tokenize(doc)):
                df[term] += 1
        self._tfidf_idf = {
            term: math.log((N + 1) / (count + 1)) + 1.0
            for term, count in df.items()
        }
        self._tfidf_corpus = corpus

    def _tfidf_vector(self, text: str) -> Dict[str, float]:
        tokens = self._tokenize(text)
        tf: Dict[str, int] = defaultdict(int)
        for t in tokens:
            tf[t] += 1
        idf = self._tfidf_idf or {}
        vec = {
            t: (count / len(tokens)) * idf.get(t, 1.0)
            for t, count in tf.items()
        }
        # L2 normalize
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def _cosine(self, va: Dict[str, float], vb: Dict[str, float]) -> float:
        common = set(va) & set(vb)
        return sum(va[t] * vb[t] for t in common)

    def _tfidf_sim(self, a: str, b: str) -> float:
        if not self._tfidf_idf:
            self._build_idf([a, b])
        va = self._tfidf_vector(a)
        vb = self._tfidf_vector(b)
        return round(max(0.0, min(1.0, self._cosine(va, vb))), 4)

    def _tfidf_rank(
        self, query: str, candidates: List[str]
    ) -> List[Tuple[str, float]]:
        if not self._tfidf_idf:
            self._build_idf(candidates + [query])
        qv = self._tfidf_vector(query)
        scored = [
            (c, round(max(0.0, min(1.0, self._cosine(qv, self._tfidf_vector(c)))), 4))
            for c in candidates
        ]
        return sorted(scored, key=lambda x: x[1], reverse=True)
