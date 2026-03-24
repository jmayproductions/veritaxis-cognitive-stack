# MemoryCore - Quick Start Guide

**Get started with MemoryCore in 5 minutes**

---

## Installation

MemoryCore is already integrated into S_TIER_LLM_CORE. No additional installation needed.

```python
from S_TIER_LLM_CORE.memory import MemoryRouter
```

---

## Basic Usage

### 1. Initialize the Router

```python
import asyncio
from S_TIER_LLM_CORE.memory import MemoryRouter, MemoryType, MemoryScope

async def main():
    # Create router (automatically initializes all 8 memory types)
    router = MemoryRouter()
    await router.start()
    
    # Your code here...
    
    await router.stop()

asyncio.run(main())
```

### 2. Store Memory (Automatic Routing)

The router automatically determines the right memory type:

```python
# Automatic routing to SHORT_TERM (session-scoped)
entry = await router.store(
    content="User prefers dark theme",
    scope=MemoryScope.SESSION,
    session_id="session-123"
)

print(f"Stored: {entry.metadata.memory_id}")
```

### 3. Retrieve Memory

```python
# Retrieve by ID
retrieved = await router.retrieve(entry.metadata.memory_id)
print(f"Content: {retrieved.content}")
```

### 4. Query Memories

```python
from S_TIER_LLM_CORE.memory import MemoryQuery

# Query by tags
results = await router.query(
    MemoryQuery(
        tags=["preference"],
        limit=10
    )
)

for entry in results.entries:
    print(f"- {entry.content}")
```

---

## Common Patterns

### Pattern 1: Session Data (Temporary)

```python
# Store temporary session state
await router.store(
    content={"cart_items": ["item1", "item2"], "total": 49.99},
    memory_type=MemoryType.SHORT_TERM,
    scope=MemoryScope.SESSION,
    session_id="user-session-789",
    ttl_seconds=1800  # 30 minutes
)
```

### Pattern 2: User Profile (Persistent)

```python
# Store permanent user data
await router.store(
    content={
        "user_id": "user-123",
        "name": "Alice",
        "email": "alice@example.com",
        "preferences": {"theme": "dark", "language": "en"}
    },
    memory_type=MemoryType.LONG_TERM,
    priority=MemoryPriority.HIGH,
    tags=["user", "profile"]
)
```

### Pattern 3: Event Timeline

```python
# Store event sequence
await router.episodic.store_event(
    event_type="user_action",
    description="User clicked checkout button",
    actors=["user-123"],
    context={"page": "/cart", "items": 3},
    tags=["checkout", "conversion"]
)

# Get recent events
timeline = await router.episodic.get_timeline(
    actors=["user-123"],
    limit=10
)
```

### Pattern 4: Knowledge Graph

```python
# Build knowledge
await router.semantic.store_concept(
    concept_name="machine_learning",
    definition="Learning from data without explicit programming",
    parent_concepts=["artificial_intelligence"]
)

# Query relationships
related = await router.semantic.get_related_concepts(
    concept_name="machine_learning",
    max_depth=2
)
```

### Pattern 5: Similarity Search

```python
# Store with embedding
await router.store(
    content="Python tutorial for beginners",
    embedding=[0.1, 0.2, ...],  # 1536-dim vector
    embedding_model="text-embedding-ada-002",
    memory_type=MemoryType.VECTOR
)

# Search similar
results = await router.vector.similarity_search(
    query_embedding=[0.15, 0.18, ...],
    top_k=5,
    threshold=0.7
)
```

### Pattern 6: Task Context

```python
# Create task
task_id = await router.task.create_task("data_processing")

# Store task data
await router.task.store(
    task_id=task_id,
    key="config",
    content={"batch_size": 100, "timeout": 300}
)

# Complete task
await router.task.complete_task(
    task_id,
    result={"processed": 1000, "success": True}
)
```

### Pattern 7: Agent Isolation

```python
# Register agent
agent_id = await router.agent.register_agent("DataAnalyst")

# Store agent-specific data
await router.agent.store(
    agent_id=agent_id,
    key="findings",
    content={"insights": ["Revenue up 15%"], "confidence": 0.92},
    shareable=True
)

# Share with another agent
await router.agent.share_memory(
    from_agent_id=agent_id,
    to_agent_id=other_agent_id,
    key="findings"
)
```

### Pattern 8: System Configuration

```python
# Store platform config
await router.system.store(
    key="feature_flags",
    content={"vector_search": True, "multi_agent": True},
    category="configuration",
    priority=MemoryPriority.CRITICAL
)

# Backup configuration
backup_path = await router.system.backup()
```

---

## Statistics & Monitoring

```python
# Get comprehensive stats
stats = router.get_statistics()

print(f"Short-term entries: {stats['short_term']['total_entries']}")
print(f"Long-term size: {stats['long_term']['total_size_bytes']} bytes")
print(f"Episodic events: {stats['episodic']['total_events']}")
print(f"Vector dimension: {stats['vector']['dimension']}")
print(f"Active tasks: {stats['task']['active_tasks']}")
print(f"Total agents: {stats['agent']['total_agents']}")
```

---

## Memory Decay & Lifecycle

```python
from S_TIER_LLM_CORE.memory import MemoryDecay, MemoryDecayConfig, DecayStrategy

# Configure decay
config = MemoryDecayConfig(
    strategy=DecayStrategy.ADAPTIVE,
    decay_rate=0.1,
    half_life_seconds=3600,
    protect_critical=True
)

decay = MemoryDecay(config)

# Update decay scores (typically done periodically)
entries = await router.short_term.query(MemoryQuery(limit=1000))
scored_entries = await decay.update_decay_scores(entries.entries)

# Prune expired memories
pruned = await decay.prune_expired(scored_entries, threshold=0.3)
print(f"Pruned {len(pruned)} low-scoring memories")
```

---

## Permissions & Access Control

```python
from S_TIER_LLM_CORE.memory import MemoryPermissions, PermissionLevel

permissions = MemoryPermissions()

# Grant user permission
await permissions.grant_permission(
    subject_type="user",
    subject_id="user-123",
    permission_level=PermissionLevel.READ_WRITE,
    memory_type=MemoryType.LONG_TERM,
    granted_by="admin"
)

# Check permission
can_write = await permissions.check_permission(
    subject_type="user",
    subject_id="user-123",
    operation="write",
    memory_type=MemoryType.LONG_TERM
)

# Get audit log
audit = permissions.get_audit_log(limit=100)
for entry in audit:
    print(f"{entry['timestamp']}: {entry['operation']} by {entry['subject_id']}")
```

---

## Configuration

### Default Configuration (core_config.yaml)

```yaml
memory_core:
  enabled: true
  mode: hybrid  # memory-only | persistent-only | hybrid
  
  short_term:
    max_entries: 10000
    ttl_seconds: 3600
  
  long_term:
    backend: hybrid
    encryption: true
    compression: true
  
  vector:
    dimension: 1536
    similarity_threshold: 0.7
  
  decay:
    strategy: adaptive
    protect_critical: true
```

### Custom Configuration

```python
from S_TIER_LLM_CORE.memory.memory_core import (
    ShortTermMemory,
    LongTermMemory,
    VectorMemory
)

# Custom short-term (smaller cache)
short_term = ShortTermMemory(
    max_entries=1000,
    default_ttl_seconds=600  # 10 minutes
)

# Custom long-term (custom DB path)
long_term = LongTermMemory(
    db_path="/data/custom_memory.db",
    enable_encryption=True
)

# Custom vector (different dimension)
vector = VectorMemory(
    dimension=768,  # bert-base dimension
    max_entries=50000
)
```

---

## CognitiveRouter Integration

```python
from S_TIER_LLM_CORE.cognitive.cognitive_router import CognitiveRouter
from S_TIER_LLM_CORE.memory import MemoryRouter

cognitive = CognitiveRouter()
memory = MemoryRouter()

# Classify task
classification = cognitive.classify_task(
    prompt="Summarize the last 5 user interactions"
)

# Store based on classification
if classification.memory_requirements.dependency_tracking:
    # Needs episodic memory
    await memory.episodic.store_event(
        event_type="task_classified",
        description=f"Task: {classification.primary_pattern.value}",
        data=classification.to_dict()
    )

if classification.memory_requirements.context_window_tokens > 1000:
    # Needs long-term memory
    await memory.store(
        content={"task": "summarize", "context": "large"},
        memory_type=MemoryType.LONG_TERM,
        priority=MemoryPriority.HIGH
    )
```

---

## Troubleshooting

### Issue: Memory not persisting

**Solution**: Check that long-term memory is enabled and DB path is writable.

```python
# Verify long-term memory
stats = router.long_term.get_statistics()
print(f"DB path: {stats.get('db_path')}")
print(f"Entries: {stats['total_entries']}")
```

### Issue: Vector search not finding results

**Solution**: Check embedding dimension matches and threshold isn't too high.

```python
stats = router.vector.get_statistics()
print(f"Dimension: {stats['dimension']}")  # Must match your embeddings
print(f"Entries: {stats['total_entries']}")  # Need entries first
```

### Issue: Short-term memory evicting too fast

**Solution**: Increase max_entries or TTL.

```python
router.short_term.max_entries = 20000  # Increase capacity
router.short_term.default_ttl_seconds = 7200  # 2 hours
```

### Issue: Decay pruning too aggressively

**Solution**: Adjust decay strategy or protect more priorities.

```python
config = MemoryDecayConfig(
    strategy=DecayStrategy.LRU,  # Less aggressive than ADAPTIVE
    protect_critical=True,
    protect_high=True  # Also protect HIGH priority
)
```

---

## Best Practices

### 1. **Use the Right Memory Type**
- Short-term: Session data, temporary state
- Long-term: User profiles, configuration, historical data
- Episodic: Event sequences, timelines, audit trails
- Semantic: Knowledge graphs, ontologies, relationships
- Vector: Similarity search, recommendations, semantic search
- Task: Execution context, parent-child workflows
- Agent: Multi-agent systems, isolated workspaces
- System: Platform configuration, feature flags

### 2. **Set Appropriate Priorities**
- CRITICAL: System configuration, security data
- HIGH: User profiles, important business data
- MEDIUM: Session state, temporary workflows (default)
- LOW: Cached data, transient state

### 3. **Use Tags for Organization**
```python
await router.store(
    content=data,
    tags=["user", "profile", "v2"],  # Easy querying
    categories=["users", "profiles"]  # Logical grouping
)
```

### 4. **Monitor Statistics Regularly**
```python
stats = router.get_statistics()
# Check for memory pressure, eviction rates, etc.
```

### 5. **Clean Up Old Data**
```python
# Periodic cleanup
decay = MemoryDecay(config)
entries = await router.short_term.query(MemoryQuery(limit=10000))
scored = await decay.update_decay_scores(entries.entries)
pruned = await decay.prune_expired(scored, threshold=0.3)
```

### 6. **Use Permissions for Security**
```python
# Always grant minimum necessary permissions
await permissions.grant_permission(
    subject_type="user",
    subject_id=user_id,
    permission_level=PermissionLevel.READ,  # Read-only by default
    memory_type=MemoryType.LONG_TERM
)
```

---

## Next Steps

1. **Read the Full Documentation**
   - See [README.md](README.md) for comprehensive guide
   - Review [VALIDATION_REPORT.md](VALIDATION_REPORT.md) for implementation details

2. **Run Examples**
   ```bash
   python example_usage.py
   ```

3. **Run Tests**
   ```bash
   python -m pytest test_memory_core.py -v
   ```

4. **Integrate with Your Application**
   ```python
   from S_TIER_LLM_CORE.memory import MemoryRouter
   
   # Initialize once at startup
   memory = MemoryRouter()
   await memory.start()
   
   # Use throughout application
   # ...
   
   # Cleanup on shutdown
   await memory.stop()
   ```

5. **Configure for Production**
   - Edit `core_config.yaml` to tune settings
   - Enable distributed sync if needed
   - Set up monitoring and alerts
   - Configure backups

---

## Support

**Documentation**: [README.md](README.md)  
**Examples**: [example_usage.py](example_usage.py)  
**Tests**: [test_memory_core.py](test_memory_core.py)  
**Validation**: [VALIDATION_REPORT.md](VALIDATION_REPORT.md)

**Philosophy**: *"This is not chat history. This is cognitive memory."*

---

**Quick Start Version**: 1.0.0  
**Last Updated**: 2025-01-XX  
**Status**: ✅ Ready for Production
