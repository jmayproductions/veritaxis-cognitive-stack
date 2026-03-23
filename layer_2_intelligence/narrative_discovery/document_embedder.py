"""
Document Embedder
=================

Embeds documents / sensor items using sentence-transformers for
downstream clustering and similarity search.
"""

import logging
import hashlib
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timezone
from dataclasses import dataclass
import numpy as np

logger = logging.getLogger("veritaxis.narrative.embedder")

try:
    from sentence_transformers import SentenceTransformer
    SBERT_AVAILABLE = True
except ImportError:
    SBERT_AVAILABLE = False
    logger.warning("sentence-transformers not installed — embedder disabled")


@dataclass
class EmbeddedDocument:
    """A document with its embedding vector."""
    doc_id: str
    text: str
    embedding: List[float]
    source: str
    timestamp: Optional[datetime]
    metadata: Dict[str, Any]


class DocumentEmbedder:
    """
    Generates dense vector embeddings for text documents.
    Uses sentence-transformers (e.g., all-MiniLM-L6-v2 for speed,
    or all-mpnet-base-v2 for quality).
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model: Optional[Any] = None
        self._cache: Dict[str, List[float]] = {}

        if SBERT_AVAILABLE:
            try:
                self._model = SentenceTransformer(model_name)
                logger.info(f"DocumentEmbedder loaded: {model_name}")
            except Exception as exc:
                logger.error(f"Failed to load embedding model: {exc}")
        else:
            logger.warning("DocumentEmbedder running without model")

    @property
    def embedding_dim(self) -> int:
        if self._model:
            return self._model.get_sentence_embedding_dimension()
        return 384  # default for MiniLM

    def embed_texts(self, texts: List[str]) -> Optional[np.ndarray]:
        """Embed a batch of raw strings. Returns (n, dim) array."""
        if not self._model:
            logger.error("No embedding model loaded")
            return None
        return self._model.encode(texts, show_progress_bar=False, convert_to_numpy=True)

    def embed_documents(
        self,
        docs: List[Dict[str, Any]],
        text_key: str = "content",
        id_key: str = "item_id",
    ) -> List[EmbeddedDocument]:
        """
        Embed a list of document dicts.
        Returns EmbeddedDocument objects with vectors attached.
        """
        if not self._model:
            return []

        texts = [d.get(text_key, "") for d in docs]
        embeddings = self._model.encode(texts, show_progress_bar=False, convert_to_numpy=True)

        results: List[EmbeddedDocument] = []
        for doc, emb in zip(docs, embeddings):
            doc_id = doc.get(id_key, hashlib.sha256(doc.get(text_key, "").encode()).hexdigest()[:16])
            results.append(EmbeddedDocument(
                doc_id=doc_id,
                text=doc.get(text_key, ""),
                embedding=emb.tolist(),
                source=doc.get("source_name", "unknown"),
                timestamp=doc.get("published_at"),
                metadata={k: v for k, v in doc.items() if k not in (text_key, id_key)},
            ))
        return results

    def similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        """Cosine similarity between two vectors."""
        a = np.array(vec_a)
        b = np.array(vec_b)
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        if denom == 0:
            return 0.0
        return float(np.dot(a, b) / denom)
