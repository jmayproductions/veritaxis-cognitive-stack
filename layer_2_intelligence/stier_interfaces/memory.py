"""
Memory Interfaces - Protocol Definitions
==========================================

Defines protocols (interfaces) for memory systems and storage.

These protocols enable:
- Type-safe contracts for memory implementations
- Multiple storage backends (in-memory, vector DB, graph DB)
- Conversation history management
- Persistence and retrieval strategies
- Memory consolidation and summarization

Protocols defined:
1. IMemoryStore - Base memory storage interface
2. IVectorMemory - Vector-based semantic memory
3. IConversationMemory - Conversation history management
4. IMemoryPersistence - Persistence and serialization

Usage:
    from S_TIER_LLM_CORE.interfaces import IMemoryStore
    
    class MyMemoryStore:
        def store(self, key: str, value: Any, metadata: dict) -> str:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    store: IMemoryStore = MyMemoryStore()
"""

from typing import Protocol, Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

class MemoryType(Enum):
    """Memory type classification"""
    SHORT_TERM = "short_term"      # Working memory, recent context
    LONG_TERM = "long_term"        # Persistent facts, learned knowledge
    EPISODIC = "episodic"          # Specific events, conversations
    SEMANTIC = "semantic"          # Factual knowledge, concepts
    PROCEDURAL = "procedural"      # Skills, how-to knowledge


class ImportanceLevel(Enum):
    """Importance/priority of memory"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    TRIVIAL = "trivial"


class RetrievalStrategy(Enum):
    """Strategy for memory retrieval"""
    RECENCY = "recency"            # Most recent first
    FREQUENCY = "frequency"        # Most accessed first
    IMPORTANCE = "importance"      # Highest importance first
    RELEVANCE = "relevance"        # Semantic similarity
    HYBRID = "hybrid"              # Combined scoring


@dataclass
class MemoryEntry:
    """Single memory entry"""
    entry_id: str
    content: str
    memory_type: MemoryType
    importance: ImportanceLevel
    timestamp: datetime
    access_count: int
    last_accessed: datetime
    metadata: Dict[str, Any]


@dataclass
class ConversationTurn:
    """Single turn in conversation"""
    turn_id: str
    role: str                      # user, assistant, system, tool
    content: str
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class ConversationSummary:
    """Summary of conversation history"""
    summary_id: str
    conversation_id: str
    summary_text: str
    turn_range: Tuple[int, int]    # (start_turn, end_turn)
    created_at: datetime
    metadata: Dict[str, Any]


@dataclass
class VectorSearchResult:
    """Result from vector similarity search"""
    entry_id: str
    content: str
    score: float                   # Similarity score (0.0 to 1.0)
    distance: float                # Vector distance
    metadata: Dict[str, Any]


@dataclass
class MemoryStats:
    """Statistics about memory store"""
    total_entries: int
    entries_by_type: Dict[MemoryType, int]
    entries_by_importance: Dict[ImportanceLevel, int]
    total_size_bytes: int
    oldest_entry: Optional[datetime]
    newest_entry: Optional[datetime]
    most_accessed_entry: Optional[str]


# ═══════════════════════════════════════════════════════════════════════════
# Base Memory Store Interface
# ═══════════════════════════════════════════════════════════════════════════

class IMemoryStore(Protocol):
    """
    Base protocol for memory storage systems.
    
    All memory implementations should conform to this interface.
    Provides standard methods for storing, retrieving, updating, and deleting memories.
    """
    
    def store(
        self,
        content: str,
        memory_type: MemoryType,
        importance: ImportanceLevel = ImportanceLevel.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Store a new memory entry.
        
        Args:
            content: Memory content to store
            memory_type: Type classification of memory
            importance: Importance/priority level
            metadata: Additional metadata
        
        Returns:
            Unique entry ID
        """
        ...
    
    def retrieve(
        self,
        entry_id: str,
    ) -> Optional[MemoryEntry]:
        """
        Retrieve a memory entry by ID.
        
        Args:
            entry_id: Unique entry identifier
        
        Returns:
            Memory entry or None if not found
        """
        ...
    
    def search(
        self,
        query: str,
        memory_type: Optional[MemoryType] = None,
        importance_min: Optional[ImportanceLevel] = None,
        limit: int = 10,
        strategy: RetrievalStrategy = RetrievalStrategy.RELEVANCE,
    ) -> List[MemoryEntry]:
        """
        Search for relevant memories.
        
        Args:
            query: Search query
            memory_type: Filter by memory type
            importance_min: Minimum importance level
            limit: Maximum results to return
            strategy: Retrieval strategy to use
        
        Returns:
            List of matching memory entries
        """
        ...
    
    def update(
        self,
        entry_id: str,
        content: Optional[str] = None,
        importance: Optional[ImportanceLevel] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Update an existing memory entry.
        
        Args:
            entry_id: Entry to update
            content: New content (if updating)
            importance: New importance level (if updating)
            metadata: Metadata to merge/replace
        
        Returns:
            True if updated, False if not found
        """
        ...
    
    def delete(
        self,
        entry_id: str,
    ) -> bool:
        """
        Delete a memory entry.
        
        Args:
            entry_id: Entry to delete
        
        Returns:
            True if deleted, False if not found
        """
        ...
    
    def get_stats(self) -> MemoryStats:
        """Get statistics about memory store"""
        ...
    
    def clear(
        self,
        memory_type: Optional[MemoryType] = None,
        older_than: Optional[datetime] = None,
    ) -> int:
        """
        Clear memories matching criteria.
        
        Args:
            memory_type: Only clear this type (all if None)
            older_than: Only clear entries older than this
        
        Returns:
            Number of entries cleared
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Vector Memory Interface
# ═══════════════════════════════════════════════════════════════════════════

class IVectorMemory(Protocol):
    """
    Protocol for vector-based semantic memory.
    
    Stores memories with vector embeddings for similarity search.
    Useful for semantic retrieval and context augmentation.
    """
    
    def add_with_embedding(
        self,
        content: str,
        embedding: List[float],
        memory_type: MemoryType,
        importance: ImportanceLevel = ImportanceLevel.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Add memory with pre-computed embedding.
        
        Args:
            content: Memory content
            embedding: Vector embedding
            memory_type: Memory type
            importance: Importance level
            metadata: Additional metadata
        
        Returns:
            Entry ID
        """
        ...
    
    def add_and_embed(
        self,
        content: str,
        memory_type: MemoryType,
        importance: ImportanceLevel = ImportanceLevel.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Add memory and compute embedding automatically.
        
        Args:
            content: Memory content
            memory_type: Memory type
            importance: Importance level
            metadata: Additional metadata
        
        Returns:
            Entry ID
        """
        ...
    
    def similarity_search(
        self,
        query: str,
        top_k: int = 10,
        memory_type: Optional[MemoryType] = None,
        importance_min: Optional[ImportanceLevel] = None,
        min_score: float = 0.0,
    ) -> List[VectorSearchResult]:
        """
        Search by semantic similarity.
        
        Args:
            query: Search query
            top_k: Number of results to return
            memory_type: Filter by memory type
            importance_min: Minimum importance level
            min_score: Minimum similarity score
        
        Returns:
            List of search results with scores
        """
        ...
    
    def similarity_search_by_vector(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        memory_type: Optional[MemoryType] = None,
    ) -> List[VectorSearchResult]:
        """
        Search by pre-computed query vector.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results
            memory_type: Filter by type
        
        Returns:
            Search results
        """
        ...
    
    def get_embedding(
        self,
        entry_id: str,
    ) -> Optional[List[float]]:
        """
        Get embedding vector for a memory entry.
        
        Args:
            entry_id: Entry ID
        
        Returns:
            Embedding vector or None
        """
        ...
    
    def update_embeddings(
        self,
        entry_ids: Optional[List[str]] = None,
    ) -> int:
        """
        Recompute embeddings for entries.
        
        Args:
            entry_ids: Specific entries to update (all if None)
        
        Returns:
            Number of embeddings updated
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Conversation Memory Interface
# ═══════════════════════════════════════════════════════════════════════════

class IConversationMemory(Protocol):
    """
    Protocol for conversation history management.
    
    Stores and retrieves conversation turns with context management,
    summarization, and token budget control.
    """
    
    def add_turn(
        self,
        role: str,
        content: str,
        conversation_id: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Add a conversation turn.
        
        Args:
            role: Role (user, assistant, system, tool)
            content: Turn content
            conversation_id: Conversation identifier
            metadata: Additional metadata
        
        Returns:
            Turn ID
        """
        ...
    
    def get_conversation(
        self,
        conversation_id: str,
        max_turns: Optional[int] = None,
        include_system: bool = True,
    ) -> List[ConversationTurn]:
        """
        Get conversation history.
        
        Args:
            conversation_id: Conversation to retrieve
            max_turns: Maximum turns to return (most recent if limited)
            include_system: Whether to include system messages
        
        Returns:
            List of conversation turns
        """
        ...
    
    def get_context_window(
        self,
        conversation_id: str,
        max_tokens: int,
        strategy: str = "recent",  # recent, important, sliding
    ) -> List[ConversationTurn]:
        """
        Get conversation turns within token budget.
        
        Args:
            conversation_id: Conversation ID
            max_tokens: Maximum token budget
            strategy: Selection strategy
        
        Returns:
            Turns that fit within budget
        """
        ...
    
    def summarize_conversation(
        self,
        conversation_id: str,
        turn_range: Optional[Tuple[int, int]] = None,
    ) -> ConversationSummary:
        """
        Create summary of conversation.
        
        Args:
            conversation_id: Conversation to summarize
            turn_range: Range of turns to summarize (all if None)
        
        Returns:
            Conversation summary
        """
        ...
    
    def get_summaries(
        self,
        conversation_id: str,
    ) -> List[ConversationSummary]:
        """
        Get all summaries for a conversation.
        
        Args:
            conversation_id: Conversation ID
        
        Returns:
            List of summaries
        """
        ...
    
    def clear_conversation(
        self,
        conversation_id: str,
        keep_summaries: bool = True,
    ) -> int:
        """
        Clear conversation turns.
        
        Args:
            conversation_id: Conversation to clear
            keep_summaries: Whether to preserve summaries
        
        Returns:
            Number of turns cleared
        """
        ...
    
    def list_conversations(
        self,
        active_only: bool = False,
        min_turns: int = 0,
    ) -> List[str]:
        """
        List conversation IDs.
        
        Args:
            active_only: Only conversations with recent activity
            min_turns: Minimum number of turns
        
        Returns:
            List of conversation IDs
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Memory Persistence Interface
# ═══════════════════════════════════════════════════════════════════════════

class IMemoryPersistence(Protocol):
    """
    Protocol for memory persistence and serialization.
    
    Handles saving/loading memory to/from persistent storage,
    backups, and data migration.
    """
    
    def save(
        self,
        filepath: str,
        memory_types: Optional[List[MemoryType]] = None,
        compress: bool = True,
    ) -> int:
        """
        Save memories to file.
        
        Args:
            filepath: Path to save to
            memory_types: Specific types to save (all if None)
            compress: Whether to compress data
        
        Returns:
            Number of entries saved
        """
        ...
    
    def load(
        self,
        filepath: str,
        merge: bool = False,
        overwrite_on_conflict: bool = False,
    ) -> int:
        """
        Load memories from file.
        
        Args:
            filepath: Path to load from
            merge: Merge with existing (vs replace)
            overwrite_on_conflict: How to handle ID conflicts
        
        Returns:
            Number of entries loaded
        """
        ...
    
    def export_to_dict(
        self,
        memory_types: Optional[List[MemoryType]] = None,
    ) -> Dict[str, Any]:
        """
        Export memories to dictionary.
        
        Args:
            memory_types: Specific types to export
        
        Returns:
            Dictionary representation
        """
        ...
    
    def import_from_dict(
        self,
        data: Dict[str, Any],
        merge: bool = False,
    ) -> int:
        """
        Import memories from dictionary.
        
        Args:
            data: Dictionary to import
            merge: Merge with existing
        
        Returns:
            Number of entries imported
        """
        ...
    
    def create_backup(
        self,
        backup_dir: str,
    ) -> str:
        """
        Create timestamped backup.
        
        Args:
            backup_dir: Directory for backups
        
        Returns:
            Path to backup file
        """
        ...
    
    def restore_backup(
        self,
        backup_path: str,
    ) -> int:
        """
        Restore from backup.
        
        Args:
            backup_path: Path to backup file
        
        Returns:
            Number of entries restored
        """
        ...
    
    def list_backups(
        self,
        backup_dir: str,
    ) -> List[Dict[str, Any]]:
        """
        List available backups.
        
        Args:
            backup_dir: Backup directory
        
        Returns:
            List of backup metadata
        """
        ...


__all__ = [
    # Enums
    "MemoryType",
    "ImportanceLevel",
    "RetrievalStrategy",
    # Data structures
    "MemoryEntry",
    "ConversationTurn",
    "ConversationSummary",
    "VectorSearchResult",
    "MemoryStats",
    # Protocols
    "IMemoryStore",
    "IVectorMemory",
    "IConversationMemory",
    "IMemoryPersistence",
]
