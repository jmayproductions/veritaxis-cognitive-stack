"""
Entity Resolver
===============

Deduplicates and merges entities by embedding similarity
so "Vladimir Putin", "Putin", and "Russian President" collapse
into a single canonical node.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
import numpy as np

logger = logging.getLogger("veritaxis.graph.entity_resolver")

try:
    from sentence_transformers import SentenceTransformer
    SBERT_AVAILABLE = True
except ImportError:
    SBERT_AVAILABLE = False

from core.graph_intelligence.entity_extractor import ExtractedEntity, EntityType


@dataclass
class ResolvedEntity:
    """Canonical entity after resolution."""
    canonical_id: str
    canonical_name: str
    entity_type: EntityType
    aliases: List[str] = field(default_factory=list)
    mention_count: int = 1
    source_doc_ids: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class EntityResolver:
    """
    Resolves entity mentions into canonical entities using
    embedding cosine similarity.
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        similarity_threshold: float = 0.82,
    ):
        self.similarity_threshold = similarity_threshold
        self._embedder: Optional[Any] = None
        self._resolved: Dict[str, ResolvedEntity] = {}
        self._name_to_id: Dict[str, str] = {}

        if SBERT_AVAILABLE:
            try:
                self._embedder = SentenceTransformer(model_name)
                logger.info(f"EntityResolver loaded: {model_name}")
            except Exception as exc:
                logger.error(f"Embedder load failed: {exc}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def resolve(self, entities: List[ExtractedEntity]) -> List[ResolvedEntity]:
        """Resolve a batch of extracted entities into canonical form."""
        for ent in entities:
            name_lower = ent.text.strip().lower()

            # Exact match
            if name_lower in self._name_to_id:
                cid = self._name_to_id[name_lower]
                self._resolved[cid].mention_count += 1
                if ent.source_doc_id and ent.source_doc_id not in self._resolved[cid].source_doc_ids:
                    self._resolved[cid].source_doc_ids.append(ent.source_doc_id)
                continue

            # Embedding similarity match
            match = self._find_similar(ent)
            if match:
                match.aliases.append(ent.text)
                match.mention_count += 1
                self._name_to_id[name_lower] = match.canonical_id
                if ent.source_doc_id and ent.source_doc_id not in match.source_doc_ids:
                    match.source_doc_ids.append(ent.source_doc_id)
                continue

            # New entity
            cid = f"ent-{len(self._resolved):06d}"
            resolved = ResolvedEntity(
                canonical_id=cid,
                canonical_name=ent.text.strip(),
                entity_type=ent.entity_type,
                aliases=[],
                mention_count=1,
                source_doc_ids=[ent.source_doc_id] if ent.source_doc_id else [],
            )
            self._resolved[cid] = resolved
            self._name_to_id[name_lower] = cid

        return list(self._resolved.values())

    def get_entity(self, canonical_id: str) -> Optional[ResolvedEntity]:
        return self._resolved.get(canonical_id)

    def search(self, query: str, top_n: int = 5) -> List[ResolvedEntity]:
        """Search for entities by name similarity."""
        query_lower = query.lower()
        scored: List[Tuple[float, ResolvedEntity]] = []
        for ent in self._resolved.values():
            # Simple substring match + alias check
            names = [ent.canonical_name.lower()] + [a.lower() for a in ent.aliases]
            for name in names:
                if query_lower in name or name in query_lower:
                    scored.append((1.0, ent))
                    break
        scored.sort(key=lambda x: x[0], reverse=True)
        return [ent for _, ent in scored[:top_n]]

    def get_all(self) -> List[ResolvedEntity]:
        return list(self._resolved.values())

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _find_similar(self, entity: ExtractedEntity) -> Optional[ResolvedEntity]:
        if not self._embedder or not self._resolved:
            return None

        target_emb = self._embedder.encode(entity.text, convert_to_numpy=True)
        best_score = 0.0
        best_match: Optional[ResolvedEntity] = None

        # Only compare within same entity type for efficiency
        candidates = [
            e for e in self._resolved.values()
            if e.entity_type == entity.entity_type
        ]

        if not candidates:
            return None

        names = [c.canonical_name for c in candidates]
        cand_embs = self._embedder.encode(names, convert_to_numpy=True)

        sims = np.dot(cand_embs, target_emb) / (
            np.linalg.norm(cand_embs, axis=1) * np.linalg.norm(target_emb) + 1e-9
        )

        max_idx = int(np.argmax(sims))
        if sims[max_idx] >= self.similarity_threshold:
            return candidates[max_idx]

        return None
