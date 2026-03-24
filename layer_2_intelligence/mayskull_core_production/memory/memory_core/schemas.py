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
    """Memory entry lifecycle status."""
    ACTIVE = "active"                   # Active in memory
    CONSOLIDATING = "consolidating"     # Being consolidated
    CONSOLIDATED = "consolidated"       # Consolidated/archived
    EXPIRED = "expired"                 # Expired/deleted
    ARCHIVED = "archived"               # Long-term storage


class AccessLevel(Enum):
    """Memory access control levels."""
    PRIVATE = "private"         # Only creator can access
    SHARED = "shared"           # Shared with specific users/agents
    SYSTEM = "system"           # System-wide access
    PUBLIC = "public"           # Publicly accessible


class PrivacyLevel(Enum):
    """Privacy level for data handling."""
    PUBLIC = "public"               # No restrictions
    INTERNAL = "internal"           # Internal use only
    CONFIDENTIAL = "confidential"   # Confidential data
    RESTRICTED = "restricted"       # Restricted access
    STRICT = "strict"               # Strict privacy controls
    PII = "pii"                     # Personally identifiable information


# ============================================================================
# MEMORY BUS MESSAGE
# ============================================================================


@dataclass
class MemoryBusMessage:
    """Message format for memory bus communication."""
    
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    message_type: str = "memory_operation"
    operation: str = "store"  # store, retrieve, update, delete
    memory_type: MemoryType = MemoryType.SHORT_TERM
    
    # Payload
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Routing
    source: Optional[str] = None
    destination: Optional[str] = None
    priority: int = 5
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    
    # Response
    requires_ack: bool = False
    correlation_id: Optional[str] = None


# ============================================================================
# MEMORY STATISTICS
# ============================================================================


class ImportanceLevel(Enum):
    """Importance level for memory entries (for stats compatibility)."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    TRIVIAL = "trivial"


@dataclass
class MemoryStats:
    """Statistics about memory store."""
    
    total_entries: int = 0
    entries_by_type: Dict[MemoryType, int] = field(default_factory=dict)
    entries_by_importance: Dict[ImportanceLevel, int] = field(default_factory=dict)
    total_size_bytes: int = 0
    oldest_entry: Optional[datetime] = None
    newest_entry: Optional[datetime] = None
    most_accessed_entry: Optional[str] = None
    
    # Extended stats
    avg_access_count: float = 0.0
    cache_hit_rate: float = 0.0
    memory_pressure: float = 0.0


# Alias for compatibility
MemoryStatistics = MemoryStats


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


class ProcedureType(Enum):
    """Types of procedural memory."""
    WORKFLOW = "workflow"           # Multi-step processes
    STRATEGY = "strategy"           # Decision-making patterns
    BEHAVIOR = "behavior"           # Learned responses
    SKILL = "skill"                 # Acquired capabilities
    HEURISTIC = "heuristic"         # Problem-solving rules


class ProcedureStatus(Enum):
    """Status of a procedure."""
    DRAFT = "draft"                 # Not ready for execution
    ACTIVE = "active"               # Available for execution
    DEPRECATED = "deprecated"       # Replaced by newer version
    ARCHIVED = "archived"           # No longer in use


@dataclass
class ProceduralMemoryEntry:
    """
    A procedural memory entry for learned behaviors and workflows.
    
    Stores procedures, workflows, strategies, and behavioral patterns
    that can be executed and optimized over time.
    """
    
    # Identity
    procedure_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    procedure_type: ProcedureType = ProcedureType.WORKFLOW
    
    # Version control
    version: int = 1
    parent_id: Optional[str] = None  # Previous version
    lineage: List[str] = field(default_factory=list)
    
    # Content
    steps: List[Dict[str, Any]] = field(default_factory=list)
    parameters: Dict[str, Any] = field(default_factory=dict)
    preconditions: List[str] = field(default_factory=list)
    postconditions: List[str] = field(default_factory=list)
    
    # Execution
    executable: bool = True
    executor_type: str = "python"  # python, shell, api, agent
    executor_config: Dict[str, Any] = field(default_factory=dict)
    
    # Statistics
    execution_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    avg_execution_time_ms: float = 0.0
    last_executed_at: Optional[datetime] = None
    
    # Performance
    success_rate: float = 0.0
    performance_score: float = 0.0  # 0-1, computed metric
    
    # Status
    status: ProcedureStatus = ProcedureStatus.ACTIVE
    
    # Access control
    access_level: AccessLevel = AccessLevel.PRIVATE
    owner_id: Optional[str] = None
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Tags and categories
    tags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    
    def update_statistics(self, success: bool, execution_time_ms: float):
        """Update execution statistics after a run."""
        self.execution_count += 1
        if success:
            self.success_count += 1
        else:
            self.failure_count += 1
        
        # Update average execution time
        prev_total = self.avg_execution_time_ms * (self.execution_count - 1)
        self.avg_execution_time_ms = (prev_total + execution_time_ms) / self.execution_count
        
        # Update success rate
        self.success_rate = self.success_count / self.execution_count if self.execution_count > 0 else 0.0
        
        # Update last executed
        self.last_executed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()


# ============================================================================
# CONSOLIDATION STRUCTURES
# ============================================================================


class ConsolidationType(Enum):
    """Types of memory consolidation."""
    PROMOTION = "promotion"           # Move to higher-tier memory
    MERGE = "merge"                   # Combine similar memories
    SUMMARIZE = "summarize"           # Create summary from multiple
    EXTRACT = "extract"               # Extract patterns/knowledge
    ARCHIVE = "archive"               # Move to long-term storage
    PRUNE = "prune"                   # Remove low-value memories


@dataclass
class ConsolidationRule:
    """Rule for memory consolidation."""
    
    rule_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    
    # Source and target
    source_type: MemoryType = MemoryType.SHORT_TERM
    target_type: MemoryType = MemoryType.LONG_TERM
    consolidation_type: ConsolidationType = ConsolidationType.PROMOTION
    
    # Conditions
    min_access_count: int = 1
    min_age_seconds: int = 0
    max_age_seconds: Optional[int] = None
    min_priority: MemoryPriority = MemoryPriority.LOW
    required_tags: List[str] = field(default_factory=list)
    
    # Action
    enabled: bool = True
    priority: int = 5  # Lower = higher priority
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)


# ============================================================================
# REINFORCEMENT STRUCTURES
# ============================================================================


class ReinforcementType(Enum):
    """Types of memory reinforcement."""
    ACCESS = "access"                 # Strengthened by access
    REPLICATION = "replication"       # Strengthened by duplication
    ASSOCIATION = "association"       # Strengthened by relationships
    VALIDATION = "validation"         # Strengthened by validation
    MANUAL = "manual"                 # Explicit strengthening
    DECAY = "decay"                   # Natural weakening over time


@dataclass
class ReinforcementEvent:
    """Event representing memory reinforcement."""
    
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    memory_id: str = ""
    
    # Reinforcement details
    reinforcement_type: ReinforcementType = ReinforcementType.ACCESS
    strength_delta: float = 0.0       # Change in strength (-1 to 1)
    new_strength: float = 1.0         # New strength after reinforcement
    
    # Context
    source: str = "system"            # What triggered the reinforcement
    context: Dict[str, Any] = field(default_factory=dict)
    
    # Related memories (for association reinforcement)
    related_memory_ids: List[str] = field(default_factory=list)
    
    # Timestamp
    timestamp: datetime = field(default_factory=datetime.utcnow)


# ============================================================================
# LINEAGE TRACKING STRUCTURES
# ============================================================================


class LineageOperation(Enum):
    """Types of lineage operations."""
    CREATE = "create"                 # Memory created
    UPDATE = "update"                 # Memory updated
    CONSOLIDATE = "consolidate"       # Memory consolidated
    MERGE = "merge"                   # Memories merged
    SPLIT = "split"                   # Memory split
    DERIVE = "derive"                 # Derived from other memories
    TRANSFORM = "transform"           # Transformed content


@dataclass
class MemoryLineage:
    """Lineage record for memory provenance tracking."""
    
    lineage_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    memory_id: str = ""
    
    # Operation details
    operation: LineageOperation = LineageOperation.CREATE
    operation_details: Dict[str, Any] = field(default_factory=dict)
    
    # Source memories (for derived/merged/consolidated)
    source_memory_ids: List[str] = field(default_factory=list)
    
    # Agent/user context
    actor_id: Optional[str] = None
    actor_type: str = "system"
    
    # Timestamp
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Verification
    content_hash: Optional[str] = None
