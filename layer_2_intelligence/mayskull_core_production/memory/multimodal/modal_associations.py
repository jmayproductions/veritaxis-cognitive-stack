# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Cross-Modal Associations
# ═══════════════════════════════════════════════════════════════════════════════

"""
Cross-Modal Association Engine

Discovers and manages associations between different modality types.

Features:
- Automatic association discovery via embedding similarity
- Bidirectional association tracking
- Association strength scoring
- Temporal co-occurrence tracking
- Semantic relationship inference
- Association pruning and consolidation

Association Types:
- IMAGE ↔ TEXT: Image captions, descriptions
- AUDIO ↔ TEXT: Transcriptions, descriptions
- VIDEO ↔ AUDIO: Synchronized audio tracks
- VIDEO ↔ TEXT: Video captions, summaries
- IMAGE ↔ AUDIO: Audio descriptions of images
- MULTIMODAL: Complex multi-way associations

Example:
    associator = CrossModalAssociator(router=memory_router)
    
    # Discover associations automatically
    associations = associator.discover_associations(
        source_id=image_memory_id,
        target_modalities=[ModalityType.TEXT, ModalityType.AUDIO],
        threshold=0.7
    )
    
    # Create explicit association
    associator.create_association(
        source_id=video_id,
        target_id=audio_id,
        association_type="synchronized_audio",
        strength=1.0
    )
    
    # Get all associations for a memory
    related = associator.get_associations(memory_id)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from uuid import UUID, uuid4
from datetime import datetime
from enum import Enum
import logging

from mayskull.multimodal.modality import ModalityType
from mayskull.multimodal.schemas import ModalEmbedding

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Association Types
# ═══════════════════════════════════════════════════════════════════════════════

class AssociationType(Enum):
    """Types of cross-modal associations."""
    
    # Image associations
    IMAGE_CAPTION = "image_caption"  # Image + text description
    IMAGE_DESCRIPTION = "image_description"  # Image + detailed text
    IMAGE_AUDIO_DESCRIPTION = "image_audio_description"  # Image + audio desc
    
    # Audio associations
    AUDIO_TRANSCRIPTION = "audio_transcription"  # Audio + text transcript
    AUDIO_DESCRIPTION = "audio_description"  # Audio + text description
    
    # Video associations
    VIDEO_CAPTION = "video_caption"  # Video + text caption
    VIDEO_AUDIO = "video_audio"  # Video + synchronized audio
    VIDEO_SUMMARY = "video_summary"  # Video + text summary
    VIDEO_KEYFRAME = "video_keyframe"  # Video + extracted image frames
    
    # Semantic associations
    SEMANTIC_SIMILARITY = "semantic_similarity"  # General semantic match
    CO_OCCURRENCE = "co_occurrence"  # Appeared together in context
    TEMPORAL_SEQUENCE = "temporal_sequence"  # Sequential in time
    CAUSAL_RELATION = "causal_relation"  # One caused the other
    
    # Manual/user-defined
    USER_DEFINED = "user_defined"  # Custom association


@dataclass
class Association:
    """Represents a cross-modal association between two memories."""
    
    association_id: UUID
    source_id: UUID
    source_modality: ModalityType
    target_id: UUID
    target_modality: ModalityType
    
    # Association properties
    association_type: AssociationType
    strength: float  # 0.0-1.0, confidence in association
    
    # Temporal information
    created_at: datetime
    last_accessed: datetime
    access_count: int = 0
    
    # Context
    context: Optional[str] = None  # Why/how they're associated
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Directionality
    is_bidirectional: bool = True
    
    def update_access(self) -> None:
        """Update access tracking."""
        self.last_accessed = datetime.now()
        self.access_count += 1
    
    def decay_strength(self, decay_rate: float = 0.01) -> None:
        """Decay association strength over time (if not accessed)."""
        age_hours = (datetime.now() - self.last_accessed).total_seconds() / 3600
        decay = age_hours * decay_rate
        self.strength = max(0.0, self.strength - decay)


# ═══════════════════════════════════════════════════════════════════════════════
# Cross-Modal Associator
# ═══════════════════════════════════════════════════════════════════════════════

class CrossModalAssociator:
    """
    Manages cross-modal associations between multimodal memories.
    
    Discovers and tracks relationships between different modality types
    to enable rich multimodal reasoning and retrieval.
    """
    
    def __init__(self, memory_router=None, config: Optional[Dict[str, Any]] = None):
        self.memory_router = memory_router  # ModalMemoryRouter instance
        self.config = config or {}
        
        # Association storage
        self.associations: Dict[UUID, Association] = {}
        
        # Bidirectional index for fast lookup
        self.source_index: Dict[UUID, Set[UUID]] = {}  # source_id → assoc_ids
        self.target_index: Dict[UUID, Set[UUID]] = {}  # target_id → assoc_ids
        
        # Type-specific indices
        self.type_index: Dict[AssociationType, Set[UUID]] = {}
        
        # Modality pair index
        self.modality_pair_index: Dict[
            Tuple[ModalityType, ModalityType], Set[UUID]
        ] = {}
        
        # Configuration
        self.auto_discovery_threshold = self.config.get(
            "auto_discovery_threshold", 0.7
        )
        self.enable_decay = self.config.get("enable_decay", False)
        self.decay_rate = self.config.get("decay_rate", 0.01)
        
        logger.info("CrossModalAssociator initialized")
    
    def create_association(
        self,
        source_id: UUID,
        target_id: UUID,
        association_type: AssociationType,
        strength: float = 1.0,
        context: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        is_bidirectional: bool = True,
    ) -> UUID:
        """
        Create explicit association between two memories.
        
        Args:
            source_id: Source memory UUID
            target_id: Target memory UUID
            association_type: Type of association
            strength: Association strength (0.0-1.0)
            context: Context description
            metadata: Additional metadata
            is_bidirectional: If True, create reverse association too
        
        Returns:
            UUID of created association
        """
        # Get modality types from router
        source_modality = None
        target_modality = None
        
        if self.memory_router:
            source_entry = self.memory_router.get(source_id)
            target_entry = self.memory_router.get(target_id)
            
            if source_entry:
                source_modality = source_entry.modality
            if target_entry:
                target_modality = target_entry.modality
        
        # Create association
        association_id = uuid4()
        association = Association(
            association_id=association_id,
            source_id=source_id,
            source_modality=source_modality or ModalityType.TEXT,
            target_id=target_id,
            target_modality=target_modality or ModalityType.TEXT,
            association_type=association_type,
            strength=strength,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            context=context,
            metadata=metadata or {},
            is_bidirectional=is_bidirectional,
        )
        
        # Store association
        self.associations[association_id] = association
        
        # Index
        self._index_association(association)
        
        # Create reverse association if bidirectional
        if is_bidirectional:
            reverse_id = uuid4()
            reverse_assoc = Association(
                association_id=reverse_id,
                source_id=target_id,
                source_modality=target_modality or ModalityType.TEXT,
                target_id=source_id,
                target_modality=source_modality or ModalityType.TEXT,
                association_type=association_type,
                strength=strength,
                created_at=datetime.now(),
                last_accessed=datetime.now(),
                context=context,
                metadata=metadata or {},
                is_bidirectional=True,
            )
            self.associations[reverse_id] = reverse_assoc
            self._index_association(reverse_assoc)
        
        # Update memory router if available
        if self.memory_router:
            self.memory_router.associate(source_id, target_id, strength)
        
        logger.debug(
            f"Created association: {source_modality} → {target_modality} "
            f"(type: {association_type.value}, strength: {strength:.2f})"
        )
        
        return association_id
    
    def _index_association(self, association: Association) -> None:
        """Index association for fast lookup."""
        assoc_id = association.association_id
        
        # Source index
        if association.source_id not in self.source_index:
            self.source_index[association.source_id] = set()
        self.source_index[association.source_id].add(assoc_id)
        
        # Target index
        if association.target_id not in self.target_index:
            self.target_index[association.target_id] = set()
        self.target_index[association.target_id].add(assoc_id)
        
        # Type index
        if association.association_type not in self.type_index:
            self.type_index[association.association_type] = set()
        self.type_index[association.association_type].add(assoc_id)
        
        # Modality pair index
        modal_pair = (association.source_modality, association.target_modality)
        if modal_pair not in self.modality_pair_index:
            self.modality_pair_index[modal_pair] = set()
        self.modality_pair_index[modal_pair].add(assoc_id)
    
    def discover_associations(
        self,
        source_id: UUID,
        target_modalities: Optional[List[ModalityType]] = None,
        threshold: Optional[float] = None,
        top_k: int = 5,
    ) -> List[Association]:
        """
        Automatically discover associations based on embedding similarity.
        
        Args:
            source_id: Source memory to find associations for
            target_modalities: Modalities to search (None = all)
            threshold: Similarity threshold (default from config)
            top_k: Maximum associations to create
        
        Returns:
            List of newly created associations
        """
        if not self.memory_router:
            logger.warning("Cannot discover associations without memory router")
            return []
        
        threshold = threshold or self.auto_discovery_threshold
        
        # Get source memory
        source_entry = self.memory_router.get(source_id)
        if not source_entry:
            return []
        
        # Prepare query
        from .modal_memory_router import ModalMemoryQuery
        
        query = ModalMemoryQuery(
            query_embedding=source_entry.embedding,
            target_modalities=target_modalities or [],
            top_k=top_k,
            similarity_threshold=threshold,
            include_associations=False,
        )
        
        # Retrieve similar memories
        result = self.memory_router.retrieve(query)
        
        # Create associations
        new_associations = []
        
        for entry, score in zip(result.entries, result.relevance_scores):
            # Skip self-association
            if entry.memory_id == source_id:
                continue
            
            # Check if association already exists
            if self._association_exists(source_id, entry.memory_id):
                continue
            
            # Determine association type
            assoc_type = self._infer_association_type(
                source_entry.modality,
                entry.modality
            )
            
            # Create association
            assoc_id = self.create_association(
                source_id=source_id,
                target_id=entry.memory_id,
                association_type=assoc_type,
                strength=score,
                context="Auto-discovered via embedding similarity",
                is_bidirectional=True,
            )
            
            association = self.associations[assoc_id]
            new_associations.append(association)
        
        logger.info(
            f"Discovered {len(new_associations)} associations for {source_id}"
        )
        
        return new_associations
    
    def _association_exists(self, source_id: UUID, target_id: UUID) -> bool:
        """Check if association already exists between two memories."""
        if source_id not in self.source_index:
            return False
        
        for assoc_id in self.source_index[source_id]:
            association = self.associations[assoc_id]
            if association.target_id == target_id:
                return True
        
        return False
    
    def _infer_association_type(
        self,
        source_modality: ModalityType,
        target_modality: ModalityType
    ) -> AssociationType:
        """Infer association type from modality pair."""
        # Image + Text
        if source_modality == ModalityType.IMAGE and target_modality == ModalityType.TEXT:
            return AssociationType.IMAGE_CAPTION
        
        # Audio + Text
        if source_modality == ModalityType.AUDIO and target_modality == ModalityType.TEXT:
            return AssociationType.AUDIO_TRANSCRIPTION
        
        # Video + Text
        if source_modality == ModalityType.VIDEO and target_modality == ModalityType.TEXT:
            return AssociationType.VIDEO_CAPTION
        
        # Video + Audio
        if source_modality == ModalityType.VIDEO and target_modality == ModalityType.AUDIO:
            return AssociationType.VIDEO_AUDIO
        
        # Video + Image
        if source_modality == ModalityType.VIDEO and target_modality == ModalityType.IMAGE:
            return AssociationType.VIDEO_KEYFRAME
        
        # Default
        return AssociationType.SEMANTIC_SIMILARITY
    
    def get_associations(
        self,
        memory_id: UUID,
        association_type: Optional[AssociationType] = None,
        target_modality: Optional[ModalityType] = None,
    ) -> List[Association]:
        """
        Get all associations for a memory.
        
        Args:
            memory_id: Memory to get associations for
            association_type: Filter by type
            target_modality: Filter by target modality
        
        Returns:
            List of associations
        """
        assoc_ids = self.source_index.get(memory_id, set())
        associations = [self.associations[aid] for aid in assoc_ids]
        
        # Apply filters
        if association_type:
            associations = [
                a for a in associations
                if a.association_type == association_type
            ]
        
        if target_modality:
            associations = [
                a for a in associations
                if a.target_modality == target_modality
            ]
        
        # Update access tracking
        for association in associations:
            association.update_access()
        
        # Sort by strength
        associations.sort(key=lambda a: a.strength, reverse=True)
        
        return associations
    
    def get_associated_memories(
        self,
        memory_id: UUID,
        target_modality: Optional[ModalityType] = None,
    ) -> List[UUID]:
        """
        Get IDs of memories associated with given memory.
        
        Args:
            memory_id: Source memory
            target_modality: Filter by modality
        
        Returns:
            List of associated memory UUIDs
        """
        associations = self.get_associations(memory_id, target_modality=target_modality)
        return [a.target_id for a in associations]
    
    def remove_association(self, association_id: UUID) -> bool:
        """Remove an association."""
        if association_id not in self.associations:
            return False
        
        association = self.associations[association_id]
        
        # Remove from indices
        if association.source_id in self.source_index:
            self.source_index[association.source_id].discard(association_id)
        
        if association.target_id in self.target_index:
            self.target_index[association.target_id].discard(association_id)
        
        if association.association_type in self.type_index:
            self.type_index[association.association_type].discard(association_id)
        
        modal_pair = (association.source_modality, association.target_modality)
        if modal_pair in self.modality_pair_index:
            self.modality_pair_index[modal_pair].discard(association_id)
        
        # Remove from storage
        del self.associations[association_id]
        
        return True
    
    def prune_weak_associations(self, min_strength: float = 0.3) -> int:
        """Remove associations below strength threshold."""
        to_remove = [
            aid for aid, assoc in self.associations.items()
            if assoc.strength < min_strength
        ]
        
        for aid in to_remove:
            self.remove_association(aid)
        
        logger.info(f"Pruned {len(to_remove)} weak associations")
        return len(to_remove)
    
    def decay_associations(self) -> None:
        """Apply time-based decay to all associations."""
        if not self.enable_decay:
            return
        
        for association in self.associations.values():
            association.decay_strength(self.decay_rate)
        
        # Optionally prune very weak associations
        self.prune_weak_associations(min_strength=0.1)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get association statistics."""
        stats = {
            "total_associations": len(self.associations),
            "by_type": {},
            "by_modality_pair": {},
        }
        
        # Count by type
        for assoc_type, assoc_ids in self.type_index.items():
            stats["by_type"][assoc_type.value] = len(assoc_ids)
        
        # Count by modality pair
        for modal_pair, assoc_ids in self.modality_pair_index.items():
            source_mod, target_mod = modal_pair
            key = f"{source_mod.value} → {target_mod.value}"
            stats["by_modality_pair"][key] = len(assoc_ids)
        
        # Average strength
        if self.associations:
            avg_strength = sum(
                a.strength for a in self.associations.values()
            ) / len(self.associations)
            stats["avg_strength"] = avg_strength
        else:
            stats["avg_strength"] = 0.0
        
        return stats
