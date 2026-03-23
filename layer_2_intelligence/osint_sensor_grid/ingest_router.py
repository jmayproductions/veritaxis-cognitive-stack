"""
Ingest Router
=============

Receives SensorItem batches from the FeedScheduler, normalises them
into DataIngestEngine-compatible payloads, and pushes them through
the existing Veritaxis ingestion pipeline → ChromaDB embeddings.
"""

import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

logger = logging.getLogger("veritaxis.sensor.ingest_router")

from core.osint_sensor_grid.rss_collector import SensorItem

try:
    from core.data_ingest_engine import (
        DataIngestEngine,
        DataSource,
        SourceType,
        IngestedData,
    )
    INGEST_ENGINE_AVAILABLE = True
except ImportError:
    INGEST_ENGINE_AVAILABLE = False
    logger.warning("DataIngestEngine not importable — routing to ChromaDB directly")

try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.warning("chromadb not installed — vector storage disabled")

try:
    from sentence_transformers import SentenceTransformer
    SBERT_AVAILABLE = True
except ImportError:
    SBERT_AVAILABLE = False
    logger.warning("sentence-transformers not installed — embedding disabled")


# Map collector source types to DataIngestEngine SourceType
_SOURCE_MAP: Dict[str, str] = {
    "rss": "NEWS_ARTICLE",
    "twitter": "TWITTER",
    "telegram": "SOCIAL_MEDIA",
    "reddit": "SOCIAL_MEDIA",
    "youtube": "DOCUMENT",
}


class IngestRouter:
    """
    Routes SensorItems through:
      1. DataIngestEngine (provenance + quality)
      2. Embedding model
      3. ChromaDB vector store
    """

    def __init__(
        self,
        chroma_path: str = "database/osint_vectors",
        collection_name: str = "osint_sensor_items",
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        self.chroma_path = chroma_path
        self.collection_name = collection_name
        self._ingest_engine: Optional[DataIngestEngine] = None
        self._chroma_collection: Optional[Any] = None
        self._embedder: Optional[Any] = None
        self._total_routed: int = 0

        self._init_ingest_engine()
        self._init_vector_store()
        self._init_embedder(embedding_model)
        logger.info("IngestRouter initialised")

    # ------------------------------------------------------------------
    # Initialisation helpers
    # ------------------------------------------------------------------

    def _init_ingest_engine(self) -> None:
        if INGEST_ENGINE_AVAILABLE:
            try:
                self._ingest_engine = DataIngestEngine()
            except Exception as exc:
                logger.warning(f"DataIngestEngine init failed: {exc}")

    def _init_vector_store(self) -> None:
        if CHROMADB_AVAILABLE:
            try:
                client = chromadb.PersistentClient(path=self.chroma_path)
                self._chroma_collection = client.get_or_create_collection(
                    name=self.collection_name,
                    metadata={"description": "OSINT sensor grid items"},
                )
                logger.info(f"ChromaDB collection ready: {self.collection_name}")
            except Exception as exc:
                logger.warning(f"ChromaDB init failed: {exc}")

    def _init_embedder(self, model_name: str) -> None:
        if SBERT_AVAILABLE:
            try:
                self._embedder = SentenceTransformer(model_name)
                logger.info(f"Embedding model loaded: {model_name}")
            except Exception as exc:
                logger.warning(f"Embedder init failed: {exc}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def route_items(self, items: List[SensorItem]) -> Dict[str, Any]:
        """
        Route a batch of SensorItems through ingest → embed → store.
        Returns summary stats.
        """
        ingested = 0
        embedded = 0
        errors = 0

        for item in items:
            try:
                # Step 1: Provenance + ingest
                self._record_provenance(item)

                # Step 2: Embed and store
                if self._embed_and_store(item):
                    embedded += 1

                ingested += 1
            except Exception as exc:
                errors += 1
                logger.error(f"Route error ({item.item_id}): {exc}")

        self._total_routed += ingested
        summary = {
            "batch_size": len(items),
            "ingested": ingested,
            "embedded": embedded,
            "errors": errors,
            "total_routed": self._total_routed,
        }
        logger.info(f"Route batch: {summary}")
        return summary

    def get_stats(self) -> Dict[str, Any]:
        collection_count = 0
        if self._chroma_collection:
            try:
                collection_count = self._chroma_collection.count()
            except Exception:
                pass
        return {
            "total_routed": self._total_routed,
            "vector_count": collection_count,
            "engine_available": self._ingest_engine is not None,
            "embedder_available": self._embedder is not None,
            "chroma_available": self._chroma_collection is not None,
        }

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _record_provenance(self, item: SensorItem) -> None:
        if self._ingest_engine and hasattr(self._ingest_engine, "provenance_ledger"):
            self._ingest_engine.provenance_ledger.add_record(
                source_info=f"{item.source_type}:{item.source_name}",
                content=item.content[:2000],
                metadata={
                    "item_id": item.item_id,
                    "url": item.url,
                    "collected_at": item.collected_at.isoformat(),
                },
            )

    def _embed_and_store(self, item: SensorItem) -> bool:
        if not self._embedder or not self._chroma_collection:
            return False

        text = f"{item.title} {item.content}".strip()
        if not text:
            return False

        embedding = self._embedder.encode(text).tolist()

        self._chroma_collection.upsert(
            ids=[item.item_id],
            embeddings=[embedding],
            documents=[text[:10000]],
            metadatas=[{
                "source_name": item.source_name,
                "source_type": item.source_type,
                "url": item.url,
                "category": item.category,
                "language": item.language,
                "published_at": item.published_at.isoformat() if item.published_at else "",
                "collected_at": item.collected_at.isoformat(),
            }],
        )
        return True
