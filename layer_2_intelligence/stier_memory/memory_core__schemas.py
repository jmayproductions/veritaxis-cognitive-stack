#!/usr/bin/env python3
"""
MemoryCore - Type System and Schemas
====================================

Comprehensive type definitions for cognitive memory architecture.
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Any, Union
import uuid


# ============================================================================
# ENUMERATIONS
# ============================================================================


class MemoryType(Enum):
    """Types of cognitive memory."""
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    VECTOR = "vector"
    TASK = "task"
    AGENT = "agent"
    SYSTEM = "system"


class MemoryScope(Enum):
    """Memory visibility and access scope."""
    REQUEST = "request"              # Single request only
    SESSION = "session"               # User session
    CONVERSATION = "conversation"     # Conversation thread
    AGENT = "agent"                   # Single agent
    TASK = "task"                     # Task execution
    SYSTEM = "system"                 # Platform-wide
    GLOBAL = "global"                 # Unrestricted


class MemoryPriority(Enum):
    """Memory importance/priority level."""
    CRITICAL = "critical"     # Never decay, always keep
    HIGH = "high"             # Slow decay
    MEDIUM = "medium"         # Normal decay
    LOW = "low"               # Fast decay
    TRANSIENT = "transient"   # Very fast decay


class DecayStrategy(Enum):
    """Memory decay/pruning strategy."""
    NONE = "none"                     # No decay
    TTL = "ttl"                       # Time-to-live
    LRU = "lru"                       # Least recently used
    LFU = "lfu"                       # Least frequently used
    ADAPTIVE = "adaptive"             # Adaptive decay curve
    SEMANTIC_RELEVANCE = "semantic"   # Relevance-based


class IndexType(Enum):
    """Memory indexing methods."""
    HASH = "hash"               # Hash-based lookup
    BTREE = "btree"             # B-tree index
    VECTOR = "vector"           # Vector similarity
    TEMPORAL = "temporal"       # Time-based
    SEMANTIC = "semantic"       # Meaning-based
    GRAPH = "graph"             # Graph relationships


class StorageBackend(Enum):
    """Persistent storage backends."""
    MEMORY = "memory"           # In-memory only
    SQLITE = "sqlite"           # SQLite local
    POSTGRES = "postgres"       # PostgreSQL
    REDIS = "redis"             # Redis cache
    QDRANT = "qdrant"           # Vector DB
    HYBRID = "hybrid"           # Multi-backend


class PermissionLevel(Enum):
    """Memory access permission levels."""
    NONE = "none"               # No access
    READ = "read"               # Read-only
    WRITE = "write"             # Write only
    READ_WRITE = "read_write"   # Full access
    ADMIN = "admin"             # Administrative


class SyncStrategy(Enum):
    """Multi-instance synchronization strategy."""
    NONE = "none"               # No sync
    EVENTUAL = "eventual"       # Eventual consistency
    STRONG = "strong"           # Strong consistency
    BOUNDED = "bounded"         # Bounded staleness


class MemoryStatus(Enum):
    """Memory entry status."""
    ACTIVE = "active"           # Currently active
    CACHED = "cached"           # In cache
    ARCHIVED = "archived"       # Archived but retrievable
    EXPIRED = "expired"         # Past TTL
    DELETED = "deleted"         # Marked for deletion


class AccessLevel(Enum):
    """Memory access level."""
    PUBLIC = "public"           # Publicly accessible
    PRIVATE = "private"         # Private to owner
    RESTRICTED = "restricted"   # Restricted access
    CONFIDENTIAL = "confidential"  # Confidential


class PrivacyLevel(Enum):
    """Privacy sensitivity level."""
    PUBLIC = "public"           # No privacy concerns
    INTERNAL = "internal"       # Internal use only
    CONFIDENTIAL = "confidential"  # Confidential
    SENSITIVE = "sensitive"     # Sensitive data (PII, etc.)
    CRITICAL = "critical"       # Critical sensitive data
    STRICT = "strict"           # Strictest privacy level


# ============================================================================
# CORE DATA STRUCTURES
# ============================================================================


@dataclass
class MemoryMetadata:
    """Metadata for memory entries."""
    
    # Identity
    memory_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    memory_type: MemoryType = MemoryType.SHORT_TERM
    scope: MemoryScope = MemoryScope.SESSION
    priority: MemoryPriority = MemoryPriority.MEDIUM
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    accessed_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    
    # Access tracking
    access_count: int = 0
    modification_count: int = 0
    
    # Context
    creator_id: Optional[str] = None      # User/agent that created
    owner_id: Optional[str] = None        # Owner entity
    session_id: Optional[str] = None
    conversation_id: Optional[str] = None
    task_id: Optional[str] = None
    agent_id: Optional[str] = None
    
    # Classification
    tags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    
    # Storage
    storage_backend: StorageBackend = StorageBackend.MEMORY
    encrypted: bool = False
    compressed: bool = False
    
    # Lifecycle
    decay_strategy: DecayStrategy = DecayStrategy.TTL
    ttl_seconds: Optional[int] = None
    decay_score: float = 1.0  # 1.0 = fresh, 0.0 = fully decayed


@dataclass
class MemoryEntry:
    """A single memory entry."""
    
    # Metadata
    metadata: MemoryMetadata
    
    # Content
    content: Any
    content_type: str = "text"  # text, json, binary, embedding
    
    # Relationships
    parent_id: Optional[str] = None
    related_ids: List[str] = field(default_factory=list)
    
    # Embedding (for vector memory)
    embedding: Optional[List[float]] = None
    embedding_model: Optional[str] = None
    
    # Semantic
    summary: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    concepts: List[str] = field(default_factory=list)
    
    # Size tracking
    size_bytes: int = 0
    
    def __post_init__(self):
        """Calculate size on creation."""
        if isinstance(self.content, str):
            self.size_bytes = len(self.content.encode('utf-8'))
        elif isinstance(self.content, bytes):
            self.size_bytes = len(self.content)
        else:
            # Rough estimate for other types
            import sys
            self.size_bytes = sys.getsizeof(self.content)


@dataclass
class MemoryQuery:
    """Query specification for memory retrieval."""
    
    # Filter criteria
    memory_types: Optional[List[MemoryType]] = None
    scopes: Optional[List[MemoryScope]] = None
    tags: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    
    # Context filters
    session_id: Optional[str] = None
    conversation_id: Optional[str] = None
    task_id: Optional[str] = None
    agent_id: Optional[str] = None
    owner_id: Optional[str] = None
    
    # Time range
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    accessed_after: Optional[datetime] = None
    
    # Content search
    text_search: Optional[str] = None
    keywords: Optional[List[str]] = None
    concepts: Optional[List[str]] = None
    
    # Vector search
    embedding: Optional[List[float]] = None
    similarity_threshold: float = 0.7
    
    # Result options
    limit: int = 100
    offset: int = 0
    sort_by: str = "created_at"  # created_at, accessed_at, relevance
    sort_order: str = "desc"      # asc, desc
    
    # Filters
    min_priority: Optional[MemoryPriority] = None
    exclude_expired: bool = True


@dataclass
class MemoryQueryResult:
    """Result from memory query."""
    
    # Results
    entries: List[MemoryEntry]
    total_count: int
    
    # Query info
    query: MemoryQuery
    execution_time_ms: float
    
    # Pagination
    has_more: bool
    next_offset: Optional[int] = None


@dataclass
class MemoryBusMessage:
    """Message for MemoryBus transport layer."""
    
    # Message identity
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Routing
    message_type: str = "memory_operation"  # memory_operation, event, query, response
    operation: str = "store"  # store, retrieve, update, delete, query
    source: Optional[str] = None  # Sender ID
    target: Optional[str] = None  # Target memory type
    
    # Payload
    payload: Any = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Priority
    priority: int = 5  # 1=highest, 9=lowest
    
    # Response tracking
    expects_response: bool = False
    response_to: Optional[str] = None  # Original message ID if this is a response
    
    # Status
    status: str = "pending"  # pending, processing, completed, failed
    error: Optional[str] = None


@dataclass
class MemoryPermission:
    """Access control for memory."""
    
    # Identity
    permission_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Subject (who has permission)
    subject_type: str = "user"  # user, agent, role, system
    subject_id: str = ""
    
    # Object (what is being accessed)
    memory_id: Optional[str] = None
    memory_type: Optional[MemoryType] = None
    scope: Optional[MemoryScope] = None
    
    # Permission
    permission_level: PermissionLevel = PermissionLevel.READ
    
    # Conditions
    expires_at: Optional[datetime] = None
    ip_whitelist: Optional[List[str]] = None
    time_restrictions: Optional[Dict[str, Any]] = None
    
    # Audit
    granted_by: Optional[str] = None
    granted_at: datetime = field(default_factory=datetime.utcnow)
    revoked: bool = False
    revoked_at: Optional[datetime] = None


@dataclass
class MemoryDecayConfig:
    """Configuration for memory decay."""
    
    strategy: DecayStrategy = DecayStrategy.ADAPTIVE
    
    # TTL settings
    default_ttl_seconds: int = 3600
    min_ttl_seconds: int = 60
    max_ttl_seconds: int = 86400 * 30  # 30 days
    
    # Decay curve parameters
    decay_rate: float = 0.1           # Rate of decay
    half_life_seconds: int = 3600     # Time to 50% decay
    access_boost: float = 0.2         # Boost on access
    
    # Size-based pruning
    max_memory_bytes: int = 1024 * 1024 * 100  # 100MB
    prune_threshold: float = 0.9      # Prune at 90% capacity
    prune_target: float = 0.7         # Prune to 70% capacity
    
    # Priority protection
    protect_critical: bool = True
    protect_high: bool = True


@dataclass
class MemoryIndexEntry:
    """Index entry for fast lookup."""
    
    memory_id: str
    index_type: IndexType
    index_key: str                    # Hash, keyword, etc.
    index_value: Any                  # Actual index value
    memory_type: MemoryType
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MemorySyncState:
    """Synchronization state tracking."""
    
    # Instance identity
    instance_id: str
    instance_location: str            # URL, IP, etc.
    
    # Sync info
    last_sync_at: datetime
    sync_version: int = 0
    sync_strategy: SyncStrategy = SyncStrategy.EVENTUAL
    
    # Conflict tracking
    conflicts: List[Dict[str, Any]] = field(default_factory=list)
    
    # Health
    healthy: bool = True
    last_error: Optional[str] = None


@dataclass
class MemoryStatistics:
    """Memory system statistics."""
    
    # Counts by type
    short_term_count: int = 0
    long_term_count: int = 0
    episodic_count: int = 0
    semantic_count: int = 0
    vector_count: int = 0
    task_count: int = 0
    agent_count: int = 0
    system_count: int = 0
    
    # Total counts
    total_entries: int = 0
    total_size_bytes: int = 0
    
    # Performance
    total_reads: int = 0
    total_writes: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    avg_query_time_ms: float = 0.0
    
    # Lifecycle
    total_decayed: int = 0
    total_pruned: int = 0
    total_expired: int = 0
    
    # Time window
    window_start: datetime = field(default_factory=datetime.utcnow)
    window_end: datetime = field(default_factory=datetime.utcnow)
    
    def cache_hit_rate(self) -> float:
        """Calculate cache hit rate."""
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total > 0 else 0.0


@dataclass
class MemoryStats:
    """Statistics about memory usage and performance."""
    
    # Usage stats
    total_entries: int = 0
    total_size_bytes: int = 0
    
    # By type
    entries_by_type: Dict[str, int] = field(default_factory=dict)
    size_by_type: Dict[str, int] = field(default_factory=dict)
    
    # Access patterns
    total_reads: int = 0
    total_writes: int = 0
    total_deletes: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    
    # Performance
    avg_read_latency_ms: float = 0.0
    avg_write_latency_ms: float = 0.0
    p95_read_latency_ms: float = 0.0
    p95_write_latency_ms: float = 0.0
    
    # Memory health
    eviction_count: int = 0
    consolidation_count: int = 0
    error_count: int = 0
    
    # Timestamp
    snapshot_time: datetime = field(default_factory=datetime.utcnow)
    
    def cache_hit_rate(self) -> float:
        """Calculate cache hit rate."""
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total > 0 else 0.0


@dataclass
class MemoryOperation:
    """Audit trail for memory operations."""
    
    operation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    operation_type: str = ""          # read, write, delete, update
    memory_id: str = ""
    memory_type: MemoryType = MemoryType.SHORT_TERM
    
    # Actor
    actor_id: Optional[str] = None
    actor_type: str = "system"        # user, agent, system
    
    # Details
    details: Dict[str, Any] = field(default_factory=dict)
    
    # Result
    success: bool = True
    error: Optional[str] = None
    
    # Timing
    timestamp: datetime = field(default_factory=datetime.utcnow)
    duration_ms: float = 0.0


@dataclass
class MemoryConsolidation:
    """Memory consolidation/summarization result."""
    
    # Source memories
    source_memory_ids: List[str]
    source_count: int
    
    # Consolidated memory
    consolidated_entry: MemoryEntry
    
    # Metrics
    compression_ratio: float          # Original size / new size
    information_retention: float      # Estimated retention 0-1
    
    # Strategy
    consolidation_strategy: str       # summarization, clustering, etc.
    timestamp: datetime = field(default_factory=datetime.utcnow)


# ============================================================================
# EPISODIC MEMORY STRUCTURES
# ============================================================================


@dataclass
class EpisodicEvent:
    """A single episodic memory event."""
    
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: str = ""              # interaction, decision, error, etc.
    
    # Timeline
    timestamp: datetime = field(default_factory=datetime.utcnow)
    duration_ms: Optional[float] = None
    
    # Context
    context: Dict[str, Any] = field(default_factory=dict)
    actors: List[str] = field(default_factory=list)
    
    # Content
    description: str = ""
    data: Any = None
    
    # Relationships
    previous_event_id: Optional[str] = None
    next_event_id: Optional[str] = None
    related_event_ids: List[str] = field(default_factory=list)
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    importance: MemoryPriority = MemoryPriority.MEDIUM


# ============================================================================
# SEMANTIC MEMORY STRUCTURES
# ============================================================================


@dataclass
class SemanticConcept:
    """A semantic concept in memory."""
    
    concept_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    concept_name: str = ""
    
    # Definition
    definition: str = ""
    description: str = ""
    
    # Relationships
    parent_concepts: List[str] = field(default_factory=list)
    child_concepts: List[str] = field(default_factory=list)
    related_concepts: List[str] = field(default_factory=list)
    
    # Examples
    examples: List[str] = field(default_factory=list)
    
    # Metadata
    confidence: float = 1.0
    source: str = "system"
    created_at: datetime = field(default_factory=datetime.utcnow)
    access_count: int = 0


@dataclass
class SemanticRelation:
    """Relationship between semantic concepts."""
    
    relation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Entities
    subject_id: str = ""
    predicate: str = ""               # is_a, part_of, related_to, etc.
    object_id: str = ""
    
    # Strength
    strength: float = 1.0             # 0-1
    confidence: float = 1.0           # 0-1
    
    # Metadata
    bidirectional: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)


# ============================================================================
# PROCEDURAL MEMORY STRUCTURES
# ============================================================================


@dataclass
class ProceduralMemoryEntry:
    """Entry for procedural memory - learned behaviors and workflows."""
    
    procedure_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    procedure_name: str = ""
    
    # Definition
    description: str = ""
    steps: List[Dict[str, Any]] = field(default_factory=list)
    
    # Execution tracking
    execution_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    avg_duration_ms: float = 0.0
    
    # Metadata
    metadata: MemoryMetadata = field(default_factory=MemoryMetadata)
    tags: List[str] = field(default_factory=list)
    
    # Version tracking
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


class ReinforcementType(Enum):
    """Types of reinforcement learning signals."""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class ConsolidationType(Enum):
    """Types of memory consolidation."""
    SUMMARIZATION = "summarization"
    CLUSTERING = "clustering"
    MERGE = "merge"
    ABSTRACT = "abstract"


# ============================================================================
# ADDITIONAL MEMORY STRUCTURES
# ============================================================================


@dataclass
class MemoryDecayConfig:
    """Configuration for memory decay."""
    strategy: DecayStrategy = DecayStrategy.TTL
    ttl_seconds: Optional[int] = None
    decay_rate: float = 0.1
    min_priority: MemoryPriority = MemoryPriority.LOW


@dataclass
class MemoryIndexEntry:
    """Entry in memory index."""
    memory_id: str
    index_key: str
    index_value: Any
    index_type: IndexType = IndexType.HASH


@dataclass
class MemoryLineage:
    """Tracks memory lineage and provenance."""
    memory_id: str
    parent_ids: List[str] = field(default_factory=list)
    child_ids: List[str] = field(default_factory=list)
    created_from: Optional[str] = None
    operation: str = ""


@dataclass
class MemorySyncState:
    """Synchronization state for distributed memory."""
    memory_id: str
    version: int = 1
    last_sync: datetime = field(default_factory=datetime.utcnow)
    sync_status: str = "synced"


@dataclass
class ReinforcementEvent:
    """Reinforcement learning event."""
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    reinforcement_type: ReinforcementType = ReinforcementType.NEUTRAL
    reward: float = 0.0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConsolidationRule:
    """Rule for memory consolidation."""
    rule_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    consolidation_type: ConsolidationType = ConsolidationType.SUMMARIZATION
    conditions: Dict[str, Any] = field(default_factory=dict)
    priority: int = 5
