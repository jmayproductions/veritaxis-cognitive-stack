# MemoryCore - AI Memory Architecture

**Version**: 1.0.0  
**Status**: Production-Ready ✅

A comprehensive cognitive memory system that transforms S_TIER_LLM_CORE from a stateless LLM engine into a persistent AI intelligence platform.

---

## 🧠 Philosophy

**This is not chat history. This is cognitive memory.**

MemoryCore implements a complete AI memory architecture inspired by human cognitive systems:

- **Short-term Memory**: Volatile, session-scoped, fast access
- **Long-term Memory**: Persistent, indexed, encrypted
- **Episodic Memory**: Event timelines, contextual recall
- **Semantic Memory**: Concept graphs, knowledge relationships
- **Vector Memory**: Embedding-based similarity search
- **Task Memory**: Per-task execution context
- **Agent Memory**: Per-agent isolated state
- **System Memory**: Platform-level configuration

---

## 🚀 Quick Start

```python
from S_TIER_LLM_CORE.memory.memory_core import MemoryRouter, MemoryType, MemoryScope

# Initialize memory system
router = MemoryRouter()
await router.start()

# Store short-term memory (volatile, TTL-based)
entry = await router.store(
    content="User prefers dark theme",
    memory_type=MemoryType.SHORT_TERM,
    scope=MemoryScope.SESSION,
    session_id="session-123",
    ttl_seconds=3600
)

# Store long-term memory (persistent, encrypted)
entry = await router.store(
    content={"preferences": {"theme": "dark", "language": "en"}},
    memory_type=MemoryType.LONG_TERM,
    priority=MemoryPriority.HIGH,
    tags=["user-preferences"],
    encrypted=True
)

# Query memories
query = MemoryQuery(
    memory_types=[MemoryType.SHORT_TERM, MemoryType.LONG_TERM],
    session_id="session-123",
    tags=["preferences"],
    limit=10
)
results = await router.query(query)

# Vector similarity search
similar_entries = await router.vector.similarity_search(
    query_embedding=[0.1, 0.2, ...],  # 1536-dim vector
    top_k=10,
    threshold=0.7
)

# Episodic memory (event timeline)
await router.episodic.store_event(
    event_type="user_interaction",
    description="User asked about pricing",
    actors=["user-123"],
    tags=["pricing", "inquiry"],
    data={"query": "What are your plans?"}
)

# Semantic memory (knowledge graph)
await router.semantic.store_concept(
    concept_name="machine_learning",
    definition="A subset of artificial intelligence...",
    parent_concepts=["artificial_intelligence"],
    examples=["supervised learning", "unsupervised learning"]
)

# Task memory (execution context)
task_id = await router.task.create_task("data_processing")
await router.task.store(task_id, "intermediate_result", data)
await router.task.complete_task(task_id, final_result)

# Agent memory (per-agent isolation)
agent_id = await router.agent.register_agent("agent-001")
await router.agent.store(agent_id, "state", {"context": "..."})

# System memory (platform configuration)
await router.system.store(
    key="api_configuration",
    content={"rate_limit": 1000},
    category="config",
    persistent=True
)
```

---

## 📁 Architecture

```
memory_core/
├── schemas.py              # Type system (8 enums, 14 dataclasses)
├── short_term.py           # Volatile, TTL-based memory
├── long_term.py            # Persistent SQLite storage
├── episodic.py             # Timeline-ordered events
├── semantic.py             # Knowledge graphs
├── vector.py               # Embedding similarity search
├── task_memory.py          # Per-task isolation
├── agent_memory.py         # Per-agent isolation
├── system_memory.py        # Platform-level config
├── memory_router.py        # Intelligent routing
├── memory_permissions.py   # Access control (RBAC)
├── memory_decay.py         # Lifecycle management
├── memory_sync.py          # Multi-instance sync
├── memory_index.py         # Fast retrieval indexing
├── memory_store.py         # Unified persistence
├── config.yaml             # Configuration
└── README.md               # This file
```

---

## 💡 Memory Types

### 1. Short-Term Memory

**Use Case**: Session-scoped, volatile data  
**Features**: LRU eviction, TTL expiration, fast in-memory access  
**Example**:
```python
# Store temporary session data
await router.short_term.store(
    content="User is browsing product catalog",
    scope=MemoryScope.SESSION,
    session_id="session-123",
    ttl_seconds=1800  # 30 minutes
)

# Auto-expires after TTL
# Auto-evicts when capacity reached (LRU)
```

### 2. Long-Term Memory

**Use Case**: Persistent, indexed storage  
**Features**: SQLite backend, encryption, compression, full-text search  
**Example**:
```python
# Store user profile (persistent)
await router.long_term.store(
    content={
        "user_id": "user-123",
        "name": "Alice",
        "preferences": {"theme": "dark"}
    },
    priority=MemoryPriority.HIGH,
    tags=["profile", "user"],
    summary="User profile for Alice",
    keywords=["alice", "profile", "preferences"]
)

# Full-text search
results = await router.long_term.query(
    MemoryQuery(text_search="alice profile")
)
```

### 3. Episodic Memory

**Use Case**: Event timelines, history tracking  
**Features**: Chronological ordering, context windows, event chains  
**Example**:
```python
# Store interaction event
event = await router.episodic.store_event(
    event_type="user_message",
    description="User asked about features",
    actors=["user-123", "assistant"],
    context={"channel": "web", "language": "en"},
    tags=["inquiry", "features"]
)

# Get timeline
timeline = await router.episodic.get_timeline(
    start_time=datetime(2026, 1, 1),
    event_types=["user_message"],
    limit=50
)

# Context window (events before/after)
context = await router.episodic.get_context_window(
    event_id=event.event_id,
    before_count=5,
    after_count=5
)
```

### 4. Semantic Memory

**Use Case**: Knowledge graphs, concept relationships  
**Features**: Ontology support, relationship traversal, inference  
**Example**:
```python
# Store concept
await router.semantic.store_concept(
    concept_name="neural_network",
    definition="A computational model inspired by biological neurons",
    parent_concepts=["machine_learning"],
    examples=["CNN", "RNN", "Transformer"]
)

# Add relationship
await router.semantic.add_relation(
    subject="transformer",
    predicate="is_a",
    object_name="neural_network",
    strength=1.0
)

# Find related concepts
related = await router.semantic.get_related_concepts(
    concept_name="transformer",
    relation_types=["is_a", "part_of"],
    max_depth=2
)

# Find semantic path
path = await router.semantic.find_path(
    source="transformer",
    target="artificial_intelligence"
)
```

### 5. Vector Memory

**Use Case**: Embedding-based similarity search  
**Features**: Cosine similarity, approximate nearest neighbors, hybrid search  
**Example**:
```python
# Store with embedding
await router.vector.store(
    content="The transformer architecture revolutionized NLP",
    embedding=[0.1, 0.2, ..., 0.3],  # 1536-dim vector
    embedding_model="text-embedding-ada-002",
    keywords=["transformer", "nlp", "architecture"]
)

# Similarity search
results = await router.vector.similarity_search(
    query_embedding=query_vector,
    top_k=10,
    threshold=0.7
)

# Hybrid search (vector + keywords)
results = await router.vector.hybrid_search(
    query_embedding=query_vector,
    keywords=["transformer", "nlp"],
    embedding_weight=0.7,
    keyword_weight=0.3
)
```

### 6. Task Memory

**Use Case**: Per-task execution context  
**Features**: Lifecycle tracking, parent-child tasks, automatic cleanup  
**Example**:
```python
# Create task context
task_id = await router.task.create_task(
    task_name="data_processing",
    parent_task_id=parent_id
)

# Store task state
await router.task.store(
    task_id=task_id,
    key="input_data",
    content={"records": [...]}
)

# Store intermediate results
await router.task.store(
    task_id=task_id,
    key="processed_batch_1",
    content=processed_data
)

# Complete task
await router.task.complete_task(
    task_id=task_id,
    result=final_output
)

# Get task tree (parent + children)
tree = await router.task.get_task_tree(task_id)
```

### 7. Agent Memory

**Use Case**: Per-agent isolated memory with trust boundaries  
**Features**: Isolation, sharing with permissions, agent groups  
**Example**:
```python
# Register agent
agent_id = await router.agent.register_agent(
    agent_name="DataAnalystAgent",
    agent_type="specialist"
)

# Store agent state
await router.agent.store(
    agent_id=agent_id,
    key="knowledge_base",
    content={"domain": "finance", "skills": [...]},
    shareable=True  # Can be shared with other agents
)

# Share memory between agents
await router.agent.share_memory(
    from_agent_id=agent_id,
    to_agent_id=other_agent_id,
    key="knowledge_base",
    permission=PermissionLevel.READ
)

# Create agent group
await router.agent.create_agent_group(
    group_id="analytics_team",
    agent_ids=[agent1_id, agent2_id, agent3_id]
)

# Share to group
await router.agent.share_to_group(
    from_agent_id=agent_id,
    group_id="analytics_team",
    key="shared_insights"
)
```

### 8. System Memory

**Use Case**: Platform-level configuration and state  
**Features**: Persistent storage, backup/restore, categories  
**Example**:
```python
# Store system configuration
await router.system.store(
    key="rate_limits",
    content={
        "api_calls_per_minute": 1000,
        "concurrent_connections": 100
    },
    category="configuration",
    priority=MemoryPriority.CRITICAL
)

# Store platform knowledge
await router.system.store(
    key="supported_models",
    content=["gpt-4", "claude-3", "gemini-pro"],
    category="metadata"
)

# Get category
configs = await router.system.get_category("configuration")

# Backup
backup_path = await router.system.backup()

# Restore
await router.system.restore(backup_path)
```

---

## 🔐 Permissions & Access Control

```python
from S_TIER_LLM_CORE.memory.memory_core import MemoryPermissions, PermissionLevel

permissions = MemoryPermissions()

# Grant user permission
await permissions.grant_permission(
    subject_type="user",
    subject_id="user-123",
    permission_level=PermissionLevel.READ_WRITE,
    memory_type=MemoryType.LONG_TERM,
    scope=MemoryScope.SESSION
)

# Grant agent permission
await permissions.grant_permission(
    subject_type="agent",
    subject_id="agent-001",
    permission_level=PermissionLevel.READ,
    memory_id=specific_memory_id,
    expires_at=datetime.utcnow() + timedelta(hours=24)
)

# Check permission
has_permission = await permissions.check_permission(
    subject_type="user",
    subject_id="user-123",
    operation="write",
    memory_type=MemoryType.LONG_TERM
)

# Audit log
audit_log = permissions.get_audit_log(
    subject="user:user-123",
    action="check_granted",
    limit=100
)
```

---

## ⏳ Memory Decay & Lifecycle

```python
from S_TIER_LLM_CORE.memory.memory_core import MemoryDecay, MemoryDecayConfig, DecayStrategy

# Configure decay
config = MemoryDecayConfig(
    strategy=DecayStrategy.ADAPTIVE,
    decay_rate=0.1,
    half_life_seconds=3600,
    access_boost=0.2,
    protect_critical=True
)

decay = MemoryDecay(config)

# Update decay scores
entries = await decay.update_decay_scores(entries)

# Prune expired
kept, pruned = await decay.prune_expired(entries)

# Prune by size
kept, pruned = await decay.prune_by_size(
    entries,
    target_size_bytes=50_000_000  # 50MB
)

# Consolidate memories
consolidation = await decay.consolidate_memories(
    entries=old_entries,
    max_entries=10
)
```

**Decay Strategies**:
- **NONE**: No decay
- **TTL**: Time-to-live expiration
- **LRU**: Least recently used
- **LFU**: Least frequently used
- **ADAPTIVE**: Combines time, access, and recency (recommended)
- **SEMANTIC_RELEVANCE**: Relevance-based decay

---

## 🔄 Integration with CognitiveRouter

```python
from S_TIER_LLM_CORE.cognition.cognitive_router import CognitiveRouter
from S_TIER_LLM_CORE.memory.memory_core import MemoryRouter, MemoryDependency

# CognitiveRouter classifies memory requirements
cognitive_router = CognitiveRouter(registry)
memory_router = MemoryRouter()

# Route request
decision = await cognitive_router.route(request)

# Memory dependency classification
memory_reqs = decision.classification.memory_requirements

# Determine memory strategy
if memory_reqs.dependency == MemoryDependency.EPISODIC:
    # Load episodic context
    context = await memory_router.episodic.get_timeline(
        session_id=session_id,
        limit=memory_reqs.context_window_tokens // 100
    )

elif memory_reqs.dependency == MemoryDependency.SEMANTIC:
    # Load semantic knowledge
    concepts = await memory_router.semantic.search_concepts(
        query=request_topic,
        limit=10
    )

elif memory_reqs.dependency == MemoryDependency.LONG_TERM:
    # Query long-term memory
    results = await memory_router.long_term.query(
        MemoryQuery(
            session_id=session_id,
            limit=memory_reqs.context_window_tokens // 100
        )
    )
```

---

## 📊 Statistics & Monitoring

```python
# Comprehensive statistics
stats = router.get_statistics()

print(f"Short-term: {stats['short_term']['total_entries']} entries")
print(f"Long-term: {stats['long_term']['total_entries']} entries")
print(f"Episodic: {stats['episodic']['total_events']} events")
print(f"Semantic: {stats['semantic']['total_concepts']} concepts")
print(f"Vector: {stats['vector']['total_entries']} vectors")
print(f"Task: {stats['task']['active_tasks']} active tasks")
print(f"Agent: {stats['agent']['total_agents']} agents")
print(f"System: {stats['system']['total_entries']} system entries")

# Performance metrics
print(f"Cache hit rate: {stats['short_term']['cache_hits'] / stats['short_term']['total_reads']:.2%}")
print(f"Avg query time: {stats['long_term']['avg_query_time_ms']:.2f}ms")
```

---

## ⚙️ Configuration

**File**: `memory_core/config.yaml`

Key settings:
- `short_term.max_entries`: Short-term memory capacity
- `long_term.encryption`: Enable encryption
- `vector.dimension`: Embedding dimension (1536 for OpenAI ada-002)
- `decay.strategy`: Decay strategy (adaptive recommended)
- `permissions.enabled`: Enable access control
- `sync.enabled`: Enable multi-instance sync

**Integration**: Configured in `core_config.yaml` under `memory_core:` section.

---

## 🚀 Deployment

### Single Instance

```python
# Initialize memory system
router = MemoryRouter(config={
    "short_term_max_entries": 10000,
    "long_term_db_path": "/data/memory.db",
    "encryption_key": encryption_key,
})

await router.start()

# Use normally
entry = await router.store(...)
```

### Distributed Deployment

```python
# Enable synchronization
router = MemoryRouter(config={
    "sync_enabled": True,
    "sync_strategy": "eventual",
    "instance_id": "node-1",
})

await router.start()

# Memories automatically sync across instances
```

---

## 📈 Roadmap

**Phase 1** (Current): Core implementation ✅
- 8 memory types
- Intelligent routing
- Permissions & decay
- CognitiveRouter integration

**Phase 2** (Q2 2026):
- Advanced vector indexing (HNSW, IVF)
- Distributed sync implementation
- Memory consolidation strategies
- Real-time embedding generation

**Phase 3** (Q3 2026):
- Cloud storage backends (S3, GCS)
- Memory replay & time-travel
- Cross-modal memory (text, image, audio)
- Federated memory systems

---

## 📝 License

MIT License - Part of S_TIER_LLM_CORE

---

**Status**: ✅ Production-Ready  
**Version**: 1.0.0  
**Last Updated**: January 27, 2026
