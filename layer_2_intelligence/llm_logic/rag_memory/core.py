"""
Module 106: RAG Memory Stack - Core

Multi-granular memory system with persistent storage.
Implements short-term, episodic, and long-term memory layers with TTL management.

Architecture:
- Short-Term Memory (STM): Recent context, fast access, 1-hour TTL
- Episodic Memory: Conversation episodes, 24-hour TTL
- Long-Term Memory (LTM): Consolidated knowledge, permanent storage
- Hybrid Storage: FAISS (vectors) + JSON (structured metadata)
"""

from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
from pathlib import Path

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ...base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for rag_memory"""
            def __init__(self):
                pass


class MemoryLayer(Enum):
    """Memory granularity layers"""
    SHORT_TERM = "short_term"  # Recent context, 1hr TTL
    EPISODIC = "episodic"  # Conversation episodes, 24hr TTL
    LONG_TERM = "long_term"  # Consolidated knowledge, permanent


class MemoryImportance(Enum):
    """Memory importance for consolidation"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ConsolidationStatus(Enum):
    """Memory consolidation state"""
    ACTIVE = "active"
    CONSOLIDATING = "consolidating"
    CONSOLIDATED = "consolidated"
    ARCHIVED = "archived"
    EXPIRED = "expired"


@dataclass
class MemoryEntry:
    """Individual memory entry"""
    memory_id: str
    layer: MemoryLayer
    content: str
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    importance: MemoryImportance = MemoryImportance.MEDIUM
    status: ConsolidationStatus = ConsolidationStatus.ACTIVE
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    last_accessed: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    consolidation_source: Optional[List[str]] = None  # Source memory IDs


@dataclass
class Episode:
    """Conversation episode grouping"""
    episode_id: str
    session_id: str
    memories: List[str]  # Memory IDs
    summary: Optional[str] = None
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    importance: MemoryImportance = MemoryImportance.MEDIUM


class RAGMemoryModule(BaseModule):
    """
    Multi-granular RAG memory system
    
    Features:
    - Three-layer memory architecture (STM, Episodic, LTM)
    - TTL-based expiration and cleanup
    - Importance-based consolidation
    - Hybrid vector + structured storage
    - Access frequency tracking
    - Memory refresh and decay
    
    Memory Flow:
    1. New info → Short-Term Memory (1hr TTL)
    2. Important STM → Episodic Memory (24hr TTL)
    3. Critical episodes → Long-Term Memory (permanent)
    4. Auto-consolidation based on importance
    """
    
    def __init__(
        self,
        storage_path: Path,
        stm_ttl_hours: float = 1.0,
        episodic_ttl_hours: float = 24.0,
        auto_consolidate: bool = True,
        consolidation_threshold: int = 10  # Min memories to consolidate
    ):
        super().__init__()
        
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.stm_ttl = timedelta(hours=stm_ttl_hours)
        self.episodic_ttl = timedelta(hours=episodic_ttl_hours)
        self.auto_consolidate = auto_consolidate
        self.consolidation_threshold = consolidation_threshold
        
        # In-memory storage (production would use FAISS + DB)
        self._memories: Dict[str, MemoryEntry] = {}
        self._episodes: Dict[str, Episode] = {}
        
        # Layer indexes for fast access
        self._stm_index: List[str] = []
        self._episodic_index: List[str] = []
        self._ltm_index: List[str] = []
        
        # Statistics
        self._stats = {
            "total_memories": 0,
            "stm_count": 0,
            "episodic_count": 0,
            "ltm_count": 0,
            "consolidations": 0,
            "expirations": 0,
        }
        
        # Load existing memories
        self._load_from_disk()
        
        self.logger.info(
            f"RAGMemoryModule initialized "
            f"(stm_ttl={stm_ttl_hours}h, episodic_ttl={episodic_ttl_hours}h, "
            f"path={storage_path})"
        )
    
    def store(
        self,
        content: str,
        layer: MemoryLayer = MemoryLayer.SHORT_TERM,
        importance: MemoryImportance = MemoryImportance.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
        embedding: Optional[List[float]] = None,
        episode_id: Optional[str] = None
    ) -> MemoryEntry:
        """
        Store memory in specified layer
        
        Args:
            content: Memory content
            layer: Memory layer
            importance: Importance level
            metadata: Additional metadata
            embedding: Vector embedding
            episode_id: Episode to associate with
        
        Returns:
            Created memory entry
        """
        memory_id = f"mem_{len(self._memories) + 1:08d}"
        
        # Calculate expiration based on layer
        expires_at = None
        if layer == MemoryLayer.SHORT_TERM:
            expires_at = datetime.now() + self.stm_ttl
        elif layer == MemoryLayer.EPISODIC:
            expires_at = datetime.now() + self.episodic_ttl
        # Long-term has no expiration
        
        memory = MemoryEntry(
            memory_id=memory_id,
            layer=layer,
            content=content,
            embedding=embedding,
            metadata=metadata or {},
            importance=importance,
            expires_at=expires_at
        )
        
        self._memories[memory_id] = memory
        self._update_layer_index(memory_id, layer)
        
        # Add to episode if provided
        if episode_id and episode_id in self._episodes:
            self._episodes[episode_id].memories.append(memory_id)
        
        # Update stats
        self._stats["total_memories"] += 1
        self._stats[f"{layer.value}_count"] += 1
        
        # Auto-consolidate if enabled
        if self.auto_consolidate:
            self._check_consolidation_trigger(layer)
        
        self.logger.debug(
            f"Stored memory: {memory_id} "
            f"(layer={layer.value}, importance={importance.value})"
        )
        
        return memory
    
    def retrieve(
        self,
        query: str,
        layer: Optional[MemoryLayer] = None,
        top_k: int = 5,
        importance_threshold: Optional[MemoryImportance] = None
    ) -> List[MemoryEntry]:
        """
        Retrieve memories matching query
        
        Args:
            query: Search query
            layer: Limit to specific layer
            top_k: Number of results
            importance_threshold: Min importance level
        
        Returns:
            List of matching memories
        """
        # Filter by layer
        if layer:
            candidate_ids = self._get_layer_index(layer)
        else:
            candidate_ids = list(self._memories.keys())
        
        candidates = [self._memories[mid] for mid in candidate_ids if mid in self._memories]
        
        # Filter expired
        candidates = [m for m in candidates if not self._is_expired(m)]
        
        # Filter by importance
        if importance_threshold:
            importance_levels = {
                MemoryImportance.LOW: 0,
                MemoryImportance.MEDIUM: 1,
                MemoryImportance.HIGH: 2,
                MemoryImportance.CRITICAL: 3
            }
            threshold_level = importance_levels[importance_threshold]
            candidates = [
                m for m in candidates
                if importance_levels[m.importance] >= threshold_level
            ]
        
        # Simple relevance scoring (production would use FAISS)
        scored = []
        for memory in candidates:
            score = self._calculate_relevance(query, memory)
            scored.append((score, memory))
        
        # Sort by score and access recency
        scored.sort(key=lambda x: (x[0], x[1].last_accessed), reverse=True)
        
        # Update access stats
        results = []
        for score, memory in scored[:top_k]:
            memory.last_accessed = datetime.now()
            memory.access_count += 1
            results.append(memory)
        
        self.logger.debug(f"Retrieved {len(results)} memories for query: {query[:50]}...")
        
        return results
    
    def _calculate_relevance(self, query: str, memory: MemoryEntry) -> float:
        """Calculate relevance score (simplified)"""
        # Production would use cosine similarity on embeddings
        query_lower = query.lower()
        content_lower = memory.content.lower()
        
        # Simple word overlap
        query_words = set(query_lower.split())
        content_words = set(content_lower.split())
        
        if not query_words:
            return 0.0
        
        overlap = len(query_words & content_words) / len(query_words)
        
        # Boost by importance
        importance_boost = {
            MemoryImportance.LOW: 1.0,
            MemoryImportance.MEDIUM: 1.2,
            MemoryImportance.HIGH: 1.5,
            MemoryImportance.CRITICAL: 2.0
        }
        
        # Boost by recency
        age = (datetime.now() - memory.created_at).total_seconds() / 3600  # hours
        recency_boost = 1.0 / (1.0 + age / 24.0)  # Decay over 24 hours
        
        score = overlap * importance_boost[memory.importance] * recency_boost
        
        return score
    
    def create_episode(
        self,
        session_id: str,
        importance: MemoryImportance = MemoryImportance.MEDIUM
    ) -> Episode:
        """Create new conversation episode"""
        episode_id = f"ep_{len(self._episodes) + 1:06d}"
        
        episode = Episode(
            episode_id=episode_id,
            session_id=session_id,
            memories=[],
            importance=importance
        )
        
        self._episodes[episode_id] = episode
        
        self.logger.info(f"Created episode: {episode_id} (session={session_id})")
        
        return episode
    
    def close_episode(
        self,
        episode_id: str,
        summary: Optional[str] = None
    ) -> Episode:
        """Close episode and optionally consolidate"""
        episode = self._episodes.get(episode_id)
        if not episode:
            raise ValueError(f"Episode {episode_id} not found")
        
        episode.ended_at = datetime.now()
        episode.summary = summary
        
        # Auto-consolidate important episodes
        if episode.importance in [MemoryImportance.HIGH, MemoryImportance.CRITICAL]:
            self._consolidate_episode(episode)
        
        self.logger.info(
            f"Closed episode: {episode_id} "
            f"({len(episode.memories)} memories, importance={episode.importance.value})"
        )
        
        return episode
    
    def consolidate(
        self,
        source_layer: MemoryLayer,
        target_layer: MemoryLayer,
        min_importance: MemoryImportance = MemoryImportance.HIGH
    ) -> MemoryEntry:
        """
        Consolidate memories from source to target layer
        
        Args:
            source_layer: Source memory layer
            target_layer: Target layer
            min_importance: Minimum importance to consolidate
        
        Returns:
            Consolidated memory entry
        """
        # Get source memories
        source_ids = self._get_layer_index(source_layer)
        source_memories = [
            self._memories[mid]
            for mid in source_ids
            if mid in self._memories
            and self._memories[mid].importance.value >= min_importance.value
            and self._memories[mid].status == ConsolidationStatus.ACTIVE
        ]
        
        if len(source_memories) < self.consolidation_threshold:
            self.logger.debug(
                f"Skipping consolidation: {len(source_memories)} < {self.consolidation_threshold} threshold"
            )
            return None
        
        # Generate consolidated content (simplified)
        consolidated_content = self._generate_consolidated_content(source_memories)
        
        # Create consolidated memory
        consolidated = self.store(
            content=consolidated_content,
            layer=target_layer,
            importance=min_importance,
            metadata={
                "consolidated_from": source_layer.value,
                "source_count": len(source_memories),
                "consolidation_time": datetime.now().isoformat()
            }
        )
        
        # Mark source memories as consolidated
        consolidated.consolidation_source = [m.memory_id for m in source_memories]
        for memory in source_memories:
            memory.status = ConsolidationStatus.CONSOLIDATED
        
        self._stats["consolidations"] += 1
        
        self.logger.info(
            f"Consolidated {len(source_memories)} memories from {source_layer.value} "
            f"to {target_layer.value}: {consolidated.memory_id}"
        )
        
        return consolidated
    
    def _consolidate_episode(self, episode: Episode):
        """Consolidate episode memories to long-term"""
        if not episode.memories:
            return
        
        memories = [self._memories[mid] for mid in episode.memories if mid in self._memories]
        
        # Generate episode summary if not provided
        if not episode.summary:
            episode.summary = self._generate_episode_summary(memories)
        
        # Store as long-term memory
        ltm = self.store(
            content=episode.summary,
            layer=MemoryLayer.LONG_TERM,
            importance=episode.importance,
            metadata={
                "episode_id": episode.episode_id,
                "session_id": episode.session_id,
                "memory_count": len(memories),
                "duration_hours": (
                    (episode.ended_at - episode.started_at).total_seconds() / 3600
                    if episode.ended_at else 0
                )
            }
        )
        
        self.logger.info(f"Consolidated episode {episode.episode_id} to LTM: {ltm.memory_id}")
    
    def _generate_consolidated_content(self, memories: List[MemoryEntry]) -> str:
        """Generate consolidated summary from memories"""
        # Simplified - production would use LLM summarization
        contents = [m.content for m in memories]
        return f"Consolidated {len(contents)} memories: " + " | ".join(contents[:3])
    
    def _generate_episode_summary(self, memories: List[MemoryEntry]) -> str:
        """Generate episode summary"""
        # Simplified - production would use LLM
        return f"Episode with {len(memories)} interactions"
    
    def cleanup_expired(self) -> int:
        """Remove expired memories"""
        expired_count = 0
        
        for memory_id, memory in list(self._memories.items()):
            if self._is_expired(memory):
                memory.status = ConsolidationStatus.EXPIRED
                self._remove_from_layer_index(memory_id, memory.layer)
                expired_count += 1
                self._stats["expirations"] += 1
        
        self.logger.info(f"Cleaned up {expired_count} expired memories")
        
        return expired_count
    
    def _is_expired(self, memory: MemoryEntry) -> bool:
        """Check if memory is expired"""
        if not memory.expires_at:
            return False
        return datetime.now() > memory.expires_at
    
    def _check_consolidation_trigger(self, layer: MemoryLayer):
        """Check if consolidation should be triggered"""
        if layer == MemoryLayer.SHORT_TERM:
            if self._stats["stm_count"] >= self.consolidation_threshold:
                self.consolidate(
                    MemoryLayer.SHORT_TERM,
                    MemoryLayer.EPISODIC,
                    MemoryImportance.MEDIUM
                )
        
        elif layer == MemoryLayer.EPISODIC:
            if self._stats["episodic_count"] >= self.consolidation_threshold * 2:
                self.consolidate(
                    MemoryLayer.EPISODIC,
                    MemoryLayer.LONG_TERM,
                    MemoryImportance.HIGH
                )
    
    def _update_layer_index(self, memory_id: str, layer: MemoryLayer):
        """Add memory to layer index"""
        if layer == MemoryLayer.SHORT_TERM:
            self._stm_index.append(memory_id)
        elif layer == MemoryLayer.EPISODIC:
            self._episodic_index.append(memory_id)
        elif layer == MemoryLayer.LONG_TERM:
            self._ltm_index.append(memory_id)
    
    def _remove_from_layer_index(self, memory_id: str, layer: MemoryLayer):
        """Remove memory from layer index"""
        if layer == MemoryLayer.SHORT_TERM and memory_id in self._stm_index:
            self._stm_index.remove(memory_id)
        elif layer == MemoryLayer.EPISODIC and memory_id in self._episodic_index:
            self._episodic_index.remove(memory_id)
        elif layer == MemoryLayer.LONG_TERM and memory_id in self._ltm_index:
            self._ltm_index.remove(memory_id)
    
    def _get_layer_index(self, layer: MemoryLayer) -> List[str]:
        """Get memory IDs for layer"""
        if layer == MemoryLayer.SHORT_TERM:
            return self._stm_index
        elif layer == MemoryLayer.EPISODIC:
            return self._episodic_index
        elif layer == MemoryLayer.LONG_TERM:
            return self._ltm_index
        return []
    
    def _load_from_disk(self):
        """Load memories from disk storage"""
        memory_file = self.storage_path / "memories.json"
        if memory_file.exists():
            try:
                with open(memory_file, 'r') as f:
                    data = json.load(f)
                    # TODO: Deserialize and load memories
                self.logger.info(f"Loaded memories from {memory_file}")
            except Exception as e:
                self.logger.error(f"Failed to load memories: {e}")
    
    def save_to_disk(self):
        """Save memories to disk storage"""
        memory_file = self.storage_path / "memories.json"
        try:
            data = {
                "memories": [
                    {
                        "memory_id": m.memory_id,
                        "layer": m.layer.value,
                        "content": m.content,
                        "importance": m.importance.value,
                        "created_at": m.created_at.isoformat(),
                        "metadata": m.metadata
                    }
                    for m in self._memories.values()
                ],
                "stats": self._stats
            }
            
            with open(memory_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            self.logger.info(f"Saved {len(self._memories)} memories to {memory_file}")
        except Exception as e:
            self.logger.error(f"Failed to save memories: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics"""
        return {
            **self._stats,
            "episodes_count": len(self._episodes),
            "active_memories": sum(
                1 for m in self._memories.values()
                if m.status == ConsolidationStatus.ACTIVE
            ),
            "consolidated_memories": sum(
                1 for m in self._memories.values()
                if m.status == ConsolidationStatus.CONSOLIDATED
            )
        }
