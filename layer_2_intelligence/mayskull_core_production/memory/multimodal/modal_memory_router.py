# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Multimodal Memory Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Modal Memory Router

Routes memory operations based on modality type to specialized memory backends.
Handles:
- Modality detection and classification
- Routing to appropriate memory store (image/audio/video/text)
- Cross-modal memory association
- Unified query interface across all modalities
- Memory access control and permissions

Architecture:
    ModalMemoryRouter
        ├── ImageMemory (visual embeddings)
        ├── AudioMemory (audio features + transcripts)
        ├── VideoMemory (temporal frame sequences)
        └── TextMemory (existing MemoryCore text storage)

Example:
    router = ModalMemoryRouter(config=memory_config)
    
    # Store multimodal input
    memory_id = router.store(
        modality=ModalityType.IMAGE,
        content=image_data,
        embedding=clip_embedding,
        metadata={"source": "webcam", "timestamp": ...}
    )
    
    # Cross-modal retrieval
    results = router.retrieve(
        query_embedding=text_embedding,
        target_modalities=[ModalityType.IMAGE, ModalityType.VIDEO],
        top_k=10
    )
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set, Union
from enum import Enum
from uuid import UUID, uuid4
from datetime import datetime
import numpy as np
import logging

from mayskull.multimodal.modality import ModalityType, ModalityCapability
from mayskull.multimodal.schemas import (
    ModalEmbedding,
    MultimodalInput,
    ModalityMetadata,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Memory Entry Schema
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ModalMemoryEntry:
    """
    Unified memory entry for multimodal content.
    
    Stores:
    - Original content reference (file path, data blob, URL)
    - Embedding vector for similarity search
    - Modality metadata (type, source, quality)
    - Temporal information (when stored, when accessed)
    - Cross-modal associations (linked entries)
    """
    
    memory_id: UUID
    modality: ModalityType
    embedding: ModalEmbedding
    content_reference: Any  # File path, URL, or inline data
    metadata: ModalityMetadata
    
    # Temporal tracking
    stored_at: datetime
    accessed_at: datetime
    access_count: int = 0
    
    # Cross-modal associations
    associated_memories: List[UUID] = field(default_factory=list)
    association_strengths: Dict[UUID, float] = field(default_factory=dict)
    
    # Memory management
    importance_score: float = 0.5  # 0.0-1.0, affects retention
    decay_rate: float = 0.1  # How fast memory fades
    last_decay_update: Optional[datetime] = None
    
    # Access control
    owner_id: Optional[str] = None
    access_level: str = "private"  # private, shared, public
    tags: Set[str] = field(default_factory=set)
    
    def update_access(self) -> None:
        """Update access tracking."""
        self.accessed_at = datetime.now()
        self.access_count += 1
    
    def add_association(self, other_id: UUID, strength: float = 0.5) -> None:
        """Link this memory to another."""
        if other_id not in self.associated_memories:
            self.associated_memories.append(other_id)
        self.association_strengths[other_id] = strength
    
    def compute_relevance(self, query_embedding: ModalEmbedding) -> float:
        """
        Compute relevance score for this memory given a query.
        
        Combines:
        - Embedding similarity (cosine)
        - Recency (recent memories boosted)
        - Importance score
        - Access frequency
        """
        # Base similarity
        similarity = self.embedding.similarity(query_embedding)
        
        # Recency boost (exponential decay)
        age_seconds = (datetime.now() - self.stored_at).total_seconds()
        recency_factor = np.exp(-age_seconds / 86400)  # 1-day half-life
        
        # Weighted combination
        relevance = (
            0.6 * similarity +
            0.2 * recency_factor +
            0.15 * self.importance_score +
            0.05 * min(self.access_count / 100, 1.0)
        )
        
        return float(relevance)


@dataclass
class ModalMemoryQuery:
    """Query specification for multimodal memory retrieval."""
    
    query_embedding: Optional[ModalEmbedding] = None
    query_text: Optional[str] = None
    query_modality: Optional[ModalityType] = None
    
    # Target modalities to search
    target_modalities: List[ModalityType] = field(default_factory=list)
    
    # Filters
    tags: Set[str] = field(default_factory=set)
    owner_id: Optional[str] = None
    min_importance: float = 0.0
    max_age_seconds: Optional[float] = None
    
    # Retrieval parameters
    top_k: int = 10
    similarity_threshold: float = 0.5
    include_associations: bool = True
    
    # Cross-modal settings
    enable_cross_modal: bool = True
    cross_modal_weight: float = 0.3  # Weight for cross-modal matches


@dataclass
class ModalMemoryResult:
    """Result from multimodal memory retrieval."""
    
    entries: List[ModalMemoryEntry]
    relevance_scores: List[float]
    total_results: int
    query_time_ms: float
    
    # Cross-modal associations found
    cross_modal_matches: Dict[ModalityType, List[ModalMemoryEntry]] = field(default_factory=dict)


# ═══════════════════════════════════════════════════════════════════════════════
# Memory Backend Interface
# ═══════════════════════════════════════════════════════════════════════════════

class ModalMemoryBackend:
    """
    Abstract base for modality-specific memory backends.
    
    Each backend (Image/Audio/Video) implements:
    - store(entry) → UUID
    - retrieve(query) → List[ModalMemoryEntry]
    - delete(memory_id) → bool
    - update(memory_id, updates) → bool
    """
    
    def __init__(self, modality: ModalityType):
        self.modality = modality
        self.storage: Dict[UUID, ModalMemoryEntry] = {}
        self._index_dirty = True
        
    def store(self, entry: ModalMemoryEntry) -> UUID:
        """Store a memory entry."""
        if entry.modality != self.modality:
            raise ValueError(
                f"Backend for {self.modality} cannot store {entry.modality}"
            )
        
        self.storage[entry.memory_id] = entry
        self._index_dirty = True
        logger.debug(f"Stored {self.modality} memory: {entry.memory_id}")
        return entry.memory_id
    
    def retrieve(
        self,
        query: ModalMemoryQuery
    ) -> List[tuple[ModalMemoryEntry, float]]:
        """
        Retrieve memories matching query.
        
        Returns list of (entry, relevance_score) tuples.
        """
        if not query.query_embedding:
            return []
        
        results = []
        for entry in self.storage.values():
            # Apply filters
            if query.tags and not query.tags.intersection(entry.tags):
                continue
            if query.owner_id and entry.owner_id != query.owner_id:
                continue
            if entry.importance_score < query.min_importance:
                continue
            if query.max_age_seconds:
                age = (datetime.now() - entry.stored_at).total_seconds()
                if age > query.max_age_seconds:
                    continue
            
            # Compute relevance
            relevance = entry.compute_relevance(query.query_embedding)
            
            if relevance >= query.similarity_threshold:
                results.append((entry, relevance))
        
        # Sort by relevance
        results.sort(key=lambda x: x[1], reverse=True)
        
        return results[:query.top_k]
    
    def delete(self, memory_id: UUID) -> bool:
        """Delete a memory entry."""
        if memory_id in self.storage:
            del self.storage[memory_id]
            self._index_dirty = True
            return True
        return False
    
    def update(self, memory_id: UUID, updates: Dict[str, Any]) -> bool:
        """Update memory entry fields."""
        if memory_id not in self.storage:
            return False
        
        entry = self.storage[memory_id]
        for key, value in updates.items():
            if hasattr(entry, key):
                setattr(entry, key, value)
        
        return True
    
    def get(self, memory_id: UUID) -> Optional[ModalMemoryEntry]:
        """Get a specific memory by ID."""
        entry = self.storage.get(memory_id)
        if entry:
            entry.update_access()
        return entry
    
    def count(self) -> int:
        """Get total number of memories stored."""
        return len(self.storage)
    
    def clear(self) -> None:
        """Clear all memories (use with caution!)."""
        self.storage.clear()
        self._index_dirty = True


# ═══════════════════════════════════════════════════════════════════════════════
# Modal Memory Router
# ═══════════════════════════════════════════════════════════════════════════════

class ModalMemoryRouter:
    """
    Central router for multimodal memory operations.
    
    Routes storage/retrieval to appropriate modality-specific backends:
    - ImageMemory for visual content
    - AudioMemory for audio/speech
    - VideoMemory for temporal video
    - TextMemory (existing MemoryCore) for text
    
    Provides:
    - Unified API across all modalities
    - Cross-modal association discovery
    - Multimodal query support
    - Memory access control
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Initialize backends (lazy import to avoid circular deps)
        self.backends: Dict[ModalityType, ModalMemoryBackend] = {}
        
        # Cross-modal association tracking
        self.cross_modal_index: Dict[UUID, Set[UUID]] = {}
        
        # Statistics
        self.total_stores = 0
        self.total_retrievals = 0
        
        logger.info("ModalMemoryRouter initialized")
    
    def register_backend(
        self,
        modality: ModalityType,
        backend: ModalMemoryBackend
    ) -> None:
        """Register a modality-specific backend."""
        self.backends[modality] = backend
        logger.info(f"Registered backend for {modality}")
    
    def store(
        self,
        modality: ModalityType,
        content: Any,
        embedding: ModalEmbedding,
        metadata: Optional[ModalityMetadata] = None,
        **kwargs
    ) -> UUID:
        """
        Store multimodal content in appropriate backend.
        
        Args:
            modality: Type of content (IMAGE, AUDIO, VIDEO, TEXT)
            content: Actual content (image data, audio array, etc.)
            embedding: Vector embedding for similarity search
            metadata: Optional metadata about the content
            **kwargs: Additional fields for ModalMemoryEntry
        
        Returns:
            UUID of stored memory entry
        """
        if modality not in self.backends:
            raise ValueError(
                f"No backend registered for modality: {modality}. "
                f"Available: {list(self.backends.keys())}"
            )
        
        # Create memory entry
        memory_id = uuid4()
        entry = ModalMemoryEntry(
            memory_id=memory_id,
            modality=modality,
            embedding=embedding,
            content_reference=content,
            metadata=metadata or ModalityMetadata(
                modality_type=modality,
                format="unknown",
                size_bytes=0
            ),
            stored_at=datetime.now(),
            accessed_at=datetime.now(),
            **kwargs
        )
        
        # Store in backend
        backend = self.backends[modality]
        stored_id = backend.store(entry)
        
        self.total_stores += 1
        logger.debug(
            f"Stored {modality} memory {stored_id} "
            f"(total: {self.total_stores})"
        )
        
        return stored_id
    
    def retrieve(
        self,
        query: ModalMemoryQuery
    ) -> ModalMemoryResult:
        """
        Retrieve memories matching query across modalities.
        
        Supports:
        - Single-modality search
        - Cross-modal search (e.g., text query → images)
        - Multi-target search (search multiple modality types)
        """
        start_time = datetime.now()
        
        # Determine target modalities
        target_modalities = query.target_modalities or list(self.backends.keys())
        
        all_results = []
        cross_modal_results = {}
        
        # Query each target modality
        for modality in target_modalities:
            if modality not in self.backends:
                continue
            
            backend = self.backends[modality]
            results = backend.retrieve(query)
            
            # Track by modality for cross-modal analysis
            if results:
                cross_modal_results[modality] = [r[0] for r in results]
                all_results.extend(results)
        
        # Sort all results by relevance
        all_results.sort(key=lambda x: x[1], reverse=True)
        
        # Extract top-k
        top_results = all_results[:query.top_k]
        entries = [r[0] for r in top_results]
        scores = [r[1] for r in top_results]
        
        # Expand with associations if requested
        if query.include_associations:
            entries = self._expand_associations(entries)
        
        query_time = (datetime.now() - start_time).total_seconds() * 1000
        self.total_retrievals += 1
        
        result = ModalMemoryResult(
            entries=entries,
            relevance_scores=scores,
            total_results=len(all_results),
            query_time_ms=query_time,
            cross_modal_matches=cross_modal_results
        )
        
        logger.debug(
            f"Retrieved {len(entries)} memories in {query_time:.2f}ms "
            f"(total retrievals: {self.total_retrievals})"
        )
        
        return result
    
    def _expand_associations(
        self,
        entries: List[ModalMemoryEntry]
    ) -> List[ModalMemoryEntry]:
        """Expand results to include associated memories."""
        expanded = list(entries)
        seen_ids = {e.memory_id for e in entries}
        
        for entry in entries:
            for assoc_id in entry.associated_memories:
                if assoc_id in seen_ids:
                    continue
                
                # Find associated memory
                assoc_entry = self.get(assoc_id)
                if assoc_entry:
                    expanded.append(assoc_entry)
                    seen_ids.add(assoc_id)
        
        return expanded
    
    def get(self, memory_id: UUID) -> Optional[ModalMemoryEntry]:
        """Get a specific memory by ID (searches all backends)."""
        for backend in self.backends.values():
            entry = backend.get(memory_id)
            if entry:
                return entry
        return None
    
    def delete(self, memory_id: UUID) -> bool:
        """Delete a memory from appropriate backend."""
        for backend in self.backends.values():
            if backend.delete(memory_id):
                # Clean up cross-modal associations
                if memory_id in self.cross_modal_index:
                    del self.cross_modal_index[memory_id]
                return True
        return False
    
    def associate(
        self,
        memory_id_1: UUID,
        memory_id_2: UUID,
        strength: float = 0.5
    ) -> bool:
        """Create bidirectional association between two memories."""
        entry1 = self.get(memory_id_1)
        entry2 = self.get(memory_id_2)
        
        if not (entry1 and entry2):
            return False
        
        # Create bidirectional links
        entry1.add_association(memory_id_2, strength)
        entry2.add_association(memory_id_1, strength)
        
        # Update cross-modal index
        if memory_id_1 not in self.cross_modal_index:
            self.cross_modal_index[memory_id_1] = set()
        if memory_id_2 not in self.cross_modal_index:
            self.cross_modal_index[memory_id_2] = set()
        
        self.cross_modal_index[memory_id_1].add(memory_id_2)
        self.cross_modal_index[memory_id_2].add(memory_id_1)
        
        logger.debug(
            f"Associated {memory_id_1} ↔ {memory_id_2} "
            f"(strength: {strength:.2f})"
        )
        
        return True
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics across all backends."""
        stats = {
            "total_stores": self.total_stores,
            "total_retrievals": self.total_retrievals,
            "backends": {},
            "cross_modal_associations": len(self.cross_modal_index)
        }
        
        for modality, backend in self.backends.items():
            stats["backends"][modality.value] = {
                "count": backend.count(),
                "type": type(backend).__name__
            }
        
        return stats
    
    def clear_all(self) -> None:
        """Clear all memories from all backends (DANGEROUS!)."""
        for backend in self.backends.values():
            backend.clear()
        self.cross_modal_index.clear()
        self.total_stores = 0
        self.total_retrievals = 0
        logger.warning("Cleared all multimodal memories")
