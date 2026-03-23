#!/usr/bin/env python3
"""
MemoryCore - Comprehensive Usage Examples
=========================================

Demonstrates all 8 memory types and core features.
"""

import asyncio
from datetime import datetime, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.memory.memory_core import (
    MemoryRouter,
    MemoryType,
    MemoryScope,
    MemoryPriority,
    MemoryQuery,
    MemoryPermissions,
    PermissionLevel,
    MemoryDecay,
    MemoryDecayConfig,
    DecayStrategy,
)


async def example_1_short_term_memory():
    """Example 1: Short-term memory for session data."""
    print("\n" + "=" * 80)
    print("[Example 1] Short-Term Memory - Session Data")
    print("=" * 80)
    
    router = MemoryRouter()
    await router.start()
    
    # Store session preference
    entry = await router.store(
        content="User is browsing electronics category",
        memory_type=MemoryType.SHORT_TERM,
        scope=MemoryScope.SESSION,
        session_id="session-12345",
        ttl_seconds=1800,  # 30 minutes
        tags=["browsing", "user-activity"]
    )
    
    print(f"✓ Stored session data: {entry.metadata.memory_id}")
    print(f"  Scope: {entry.metadata.scope.value}")
    print(f"  TTL: {entry.metadata.ttl_seconds}s")
    print(f"  Expires: {entry.metadata.expires_at}")
    
    # Retrieve
    retrieved = await router.retrieve(entry.metadata.memory_id)
    print(f"\n✓ Retrieved: {retrieved.content}")
    print(f"  Access count: {retrieved.metadata.access_count}")
    
    # Query by session
    results = await router.query(
        MemoryQuery(
            memory_types=[MemoryType.SHORT_TERM],
            session_id="session-12345"
        )
    )
    
    print(f"\n✓ Query results: {results.total_count} entries found")
    print(f"  Execution time: {results.execution_time_ms:.2f}ms")
    
    await router.stop()


async def example_2_long_term_memory():
    """Example 2: Long-term persistent memory."""
    print("\n" + "=" * 80)
    print("[Example 2] Long-Term Memory - Persistent Storage")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Store user profile (persistent)
    entry = await router.store(
        content={
            "user_id": "user-789",
            "name": "Alice Johnson",
            "email": "alice@example.com",
            "preferences": {
                "theme": "dark",
                "language": "en",
                "notifications": True
            },
            "created_at": datetime.utcnow().isoformat()
        },
        memory_type=MemoryType.LONG_TERM,
        priority=MemoryPriority.HIGH,
        tags=["user-profile", "preferences"],
        categories=["users"],
        summary="User profile for Alice Johnson",
        keywords=["alice", "johnson", "profile", "preferences"]
    )
    
    print(f"✓ Stored user profile: {entry.metadata.memory_id}")
    print(f"  Priority: {entry.metadata.priority.value}")
    print(f"  Encrypted: {entry.metadata.encrypted}")
    print(f"  Size: {entry.size_bytes} bytes")
    
    # Full-text search
    search_results = await router.long_term.query(
        MemoryQuery(
            text_search="alice preferences",
            limit=10
        )
    )
    
    print(f"\n✓ Full-text search: {search_results.total_count} matches")
    if search_results.entries:
        print(f"  First result: {search_results.entries[0].summary}")


async def example_3_episodic_memory():
    """Example 3: Episodic memory for event timelines."""
    print("\n" + "=" * 80)
    print("[Example 3] Episodic Memory - Event Timeline")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Store sequence of events
    events = []
    
    # Event 1: User login
    event1 = await router.episodic.store_event(
        event_type="user_login",
        description="User logged in from web browser",
        actors=["user-789"],
        context={"ip": "192.168.1.1", "device": "Chrome/Windows"},
        tags=["authentication", "login"]
    )
    events.append(event1)
    print(f"✓ Event 1: {event1.event_type} at {event1.timestamp}")
    
    await asyncio.sleep(0.1)
    
    # Event 2: Navigation
    event2 = await router.episodic.store_event(
        event_type="navigation",
        description="User navigated to pricing page",
        actors=["user-789"],
        context={"page": "/pricing", "referrer": "/home"},
        tags=["navigation"]
    )
    events.append(event2)
    print(f"✓ Event 2: {event2.event_type} at {event2.timestamp}")
    
    await asyncio.sleep(0.1)
    
    # Event 3: Inquiry
    event3 = await router.episodic.store_event(
        event_type="inquiry",
        description="User asked about enterprise plan",
        actors=["user-789", "support-bot"],
        context={"channel": "chat", "intent": "pricing"},
        tags=["inquiry", "pricing"],
        data={"question": "What's included in enterprise?"}
    )
    events.append(event3)
    print(f"✓ Event 3: {event3.event_type} at {event3.timestamp}")
    
    # Get timeline
    timeline = await router.episodic.get_timeline(
        actors=["user-789"],
        limit=10
    )
    
    print(f"\n✓ Timeline retrieved: {len(timeline)} events")
    for i, event in enumerate(timeline, 1):
        print(f"  {i}. [{event.timestamp.strftime('%H:%M:%S')}] {event.event_type}: {event.description[:50]}")
    
    # Context window
    context = await router.episodic.get_context_window(
        event_id=event2.event_id,
        before_count=1,
        after_count=1
    )
    
    print(f"\n✓ Context window for event 2: {len(context)} events")


async def example_4_semantic_memory():
    """Example 4: Semantic memory for knowledge graphs."""
    print("\n" + "=" * 80)
    print("[Example 4] Semantic Memory - Knowledge Graph")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Build knowledge graph
    # Top level
    await router.semantic.store_concept(
        concept_name="artificial_intelligence",
        definition="Intelligence demonstrated by machines",
        description="Field of computer science focusing on intelligent agents"
    )
    
    # Second level
    await router.semantic.store_concept(
        concept_name="machine_learning",
        definition="Learning from data without explicit programming",
        parent_concepts=["artificial_intelligence"]
    )
    
    await router.semantic.store_concept(
        concept_name="deep_learning",
        definition="Neural networks with multiple layers",
        parent_concepts=["machine_learning"],
        examples=["CNN", "RNN", "Transformer"]
    )
    
    # Third level
    await router.semantic.store_concept(
        concept_name="transformer",
        definition="Attention-based neural architecture",
        parent_concepts=["deep_learning"],
        examples=["BERT", "GPT", "T5"]
    )
    
    print("✓ Built knowledge graph:")
    print("  AI → ML → DL → Transformer")
    
    # Add custom relations
    await router.semantic.add_relation(
        subject="transformer",
        predicate="revolutionized",
        object_name="natural_language_processing",
        strength=0.95
    )
    
    # Get related concepts
    related = await router.semantic.get_related_concepts(
        concept_name="transformer",
        max_depth=2
    )
    
    print(f"\n✓ Related concepts to 'transformer': {len(related)}")
    for concept_name, relation, strength in related[:5]:
        print(f"  - {concept_name} ({relation}, strength: {strength:.2f})")
    
    # Find semantic path
    path = await router.semantic.find_path(
        source="transformer",
        target="artificial_intelligence"
    )
    
    if path:
        print(f"\n✓ Semantic path: {' → '.join(path)}")


async def example_5_vector_memory():
    """Example 5: Vector memory for similarity search."""
    print("\n" + "=" * 80)
    print("[Example 5] Vector Memory - Similarity Search")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Simulated embeddings (in production, use real embeddings)
    import random
    random.seed(42)
    
    def make_embedding(dim=1536):
        return [random.random() for _ in range(dim)]
    
    # Store documents with embeddings
    docs = [
        "The transformer architecture uses self-attention mechanisms",
        "BERT is a bidirectional transformer encoder",
        "GPT models are autoregressive language models",
        "Python is a popular programming language",
        "Machine learning requires large datasets"
    ]
    
    for doc in docs:
        await router.vector.store(
            content=doc,
            embedding=make_embedding(),
            embedding_model="text-embedding-ada-002",
            keywords=doc.lower().split()[:3]
        )
    
    print(f"✓ Stored {len(docs)} documents with embeddings")
    
    # Similarity search
    query_embedding = make_embedding()
    results = await router.vector.similarity_search(
        query_embedding=query_embedding,
        top_k=3,
        threshold=0.0
    )
    
    print(f"\n✓ Similarity search results ({len(results)}):")
    for i, (entry, score) in enumerate(results, 1):
        content_preview = str(entry.content)[:50]
        print(f"  {i}. Score: {score:.3f} | {content_preview}...")
    
    # Hybrid search (vector + keywords)
    hybrid_results = await router.vector.hybrid_search(
        query_embedding=query_embedding,
        keywords=["transformer", "attention"],
        top_k=3,
        embedding_weight=0.7,
        keyword_weight=0.3
    )
    
    print(f"\n✓ Hybrid search results: {len(hybrid_results)} entries")


async def example_6_task_memory():
    """Example 6: Task memory for execution context."""
    print("\n" + "=" * 80)
    print("[Example 6] Task Memory - Execution Context")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Create parent task
    parent_task_id = await router.task.create_task(
        task_name="data_pipeline",
        metadata={"owner": "system", "priority": "high"}
    )
    
    print(f"✓ Created parent task: {parent_task_id}")
    
    # Store parent task data
    await router.task.store(
        task_id=parent_task_id,
        key="config",
        content={"batch_size": 100, "timeout": 300}
    )
    
    # Create child tasks
    child_ids = []
    for i in range(3):
        child_id = await router.task.create_task(
            task_name=f"process_batch_{i+1}",
            parent_task_id=parent_task_id
        )
        child_ids.append(child_id)
        
        # Store batch data
        await router.task.store(
            task_id=child_id,
            key="input",
            content={"batch_number": i+1, "records": list(range(i*100, (i+1)*100))}
        )
        
        # Complete child task
        await router.task.complete_task(
            child_id,
            result={"processed": 100, "success": True}
        )
    
    print(f"✓ Created {len(child_ids)} child tasks")
    
    # Get task tree
    tree = await router.task.get_task_tree(parent_task_id)
    
    print(f"\n✓ Task tree:")
    print(f"  Parent: {tree['task_name']} ({tree['status']})")
    print(f"  Children: {len(tree['children'])}")
    for child in tree['children']:
        print(f"    - {child['task_name']} ({child['status']})")
    
    # Complete parent
    await router.task.complete_task(
        parent_task_id,
        result={"total_processed": 300, "all_successful": True}
    )
    
    print(f"\n✓ Pipeline complete")


async def example_7_agent_memory():
    """Example 7: Agent memory with isolation."""
    print("\n" + "=" * 80)
    print("[Example 7] Agent Memory - Multi-Agent System")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Register agents
    analyst_id = await router.agent.register_agent(
        agent_name="DataAnalyst",
        agent_type="specialist",
        metadata={"domain": "analytics", "capabilities": ["sql", "python"]}
    )
    
    writer_id = await router.agent.register_agent(
        agent_name="ReportWriter",
        agent_type="specialist",
        metadata={"domain": "documentation"}
    )
    
    print(f"✓ Registered agents:")
    print(f"  - DataAnalyst: {analyst_id}")
    print(f"  - ReportWriter: {writer_id}")
    
    # Store analyst's findings
    await router.agent.store(
        agent_id=analyst_id,
        key="analysis_results",
        content={
            "insights": ["Revenue up 15%", "Customer churn down 3%"],
            "data_quality": "high",
            "confidence": 0.92
        },
        shareable=True  # Allow sharing
    )
    
    # Share with writer
    shared = await router.agent.share_memory(
        from_agent_id=analyst_id,
        to_agent_id=writer_id,
        key="analysis_results",
        permission=PermissionLevel.READ
    )
    
    print(f"\n✓ Shared analysis results: {shared}")
    
    # Writer retrieves shared memory
    shared_memory = await router.agent.get_shared_memory(
        agent_id=writer_id,
        from_agent_id=analyst_id,
        key="analysis_results"
    )
    
    if shared_memory:
        print(f"✓ Writer received insights: {len(shared_memory.content['insights'])} items")
    
    # Create agent group
    await router.agent.create_agent_group(
        group_id="analytics_team",
        agent_ids=[analyst_id, writer_id]
    )
    
    print(f"\n✓ Created agent group: analytics_team")


async def example_8_system_memory():
    """Example 8: System memory for platform config."""
    print("\n" + "=" * 80)
    print("[Example 8] System Memory - Platform Configuration")
    print("=" * 80)
    
    router = MemoryRouter()
    
    # Store system configuration
    await router.system.store(
        key="api_rate_limits",
        content={
            "requests_per_minute": 1000,
            "burst_size": 100,
            "concurrent_connections": 50
        },
        category="configuration",
        priority=MemoryPriority.CRITICAL
    )
    
    await router.system.store(
        key="supported_models",
        content=["gpt-4", "claude-3", "gemini-pro", "llama-2"],
        category="metadata"
    )
    
    await router.system.store(
        key="feature_flags",
        content={
            "vector_search": True,
            "semantic_memory": True,
            "multi_agent": True,
            "distributed_sync": False
        },
        category="configuration"
    )
    
    print("✓ Stored system configuration")
    
    # Get category
    configs = await router.system.get_category("configuration")
    
    print(f"\n✓ Configuration entries: {len(configs)}")
    for key in configs.keys():
        print(f"  - {key}")
    
    # Backup
    backup_path = await router.system.backup()
    print(f"\n✓ System backup created: {backup_path}")


async def example_9_permissions():
    """Example 9: Memory permissions and access control."""
    print("\n" + "=" * 80)
    print("[Example 9] Permissions & Access Control")
    print("=" * 80)
    
    permissions = MemoryPermissions()
    
    # Grant user permission
    perm1 = await permissions.grant_permission(
        subject_type="user",
        subject_id="user-123",
        permission_level=PermissionLevel.READ_WRITE,
        memory_type=MemoryType.LONG_TERM,
        scope=MemoryScope.SESSION,
        granted_by="admin"
    )
    
    print(f"✓ Granted permission: {perm1.permission_id}")
    print(f"  Subject: {perm1.subject_type}:{perm1.subject_id}")
    print(f"  Level: {perm1.permission_level.value}")
    
    # Grant agent permission with expiration
    perm2 = await permissions.grant_permission(
        subject_type="agent",
        subject_id="agent-001",
        permission_level=PermissionLevel.READ,
        memory_type=MemoryType.SYSTEM,
        expires_at=datetime.utcnow() + timedelta(hours=24),
        granted_by="system"
    )
    
    print(f"\n✓ Granted temporary permission: {perm2.permission_id}")
    print(f"  Expires: {perm2.expires_at}")
    
    # Check permissions
    has_write = await permissions.check_permission(
        subject_type="user",
        subject_id="user-123",
        operation="write",
        memory_type=MemoryType.LONG_TERM
    )
    
    has_admin = await permissions.check_permission(
        subject_type="user",
        subject_id="user-123",
        operation="admin",
        memory_type=MemoryType.SYSTEM
    )
    
    print(f"\n✓ Permission checks:")
    print(f"  User can write long-term: {has_write}")
    print(f"  User has admin access: {has_admin}")
    
    # Audit log
    audit = permissions.get_audit_log(limit=5)
    print(f"\n✓ Recent audit log: {len(audit)} entries")


async def example_10_memory_decay():
    """Example 10: Memory decay and lifecycle management."""
    print("\n" + "=" * 80)
    print("[Example 10] Memory Decay & Lifecycle")
    print("=" * 80)
    
    # Configure decay
    config = MemoryDecayConfig(
        strategy=DecayStrategy.ADAPTIVE,
        decay_rate=0.1,
        half_life_seconds=3600,
        access_boost=0.2,
        protect_critical=True,
        protect_high=True
    )
    
    decay = MemoryDecay(config)
    
    print(f"✓ Decay configuration:")
    print(f"  Strategy: {config.strategy.value}")
    print(f"  Half-life: {config.half_life_seconds}s")
    print(f"  Protect critical: {config.protect_critical}")
    
    # Create sample entries with different priorities
    from S_TIER_LLM_CORE.memory.memory_core.schemas import MemoryEntry, MemoryMetadata
    
    entries = []
    for i, priority in enumerate([MemoryPriority.CRITICAL, MemoryPriority.HIGH, MemoryPriority.MEDIUM, MemoryPriority.LOW]):
        metadata = MemoryMetadata(
            memory_type=MemoryType.SHORT_TERM,
            scope=MemoryScope.SESSION,
            priority=priority,
            decay_strategy=DecayStrategy.ADAPTIVE,
            created_at=datetime.utcnow() - timedelta(hours=i),
            accessed_at=datetime.utcnow() - timedelta(minutes=30*i),
            access_count=10 - i*2
        )
        entry = MemoryEntry(
            metadata=metadata,
            content=f"Entry {i+1} with {priority.value} priority"
        )
        entries.append(entry)
    
    print(f"\n✓ Created {len(entries)} sample entries")
    
    # Update decay scores
    entries = await decay.update_decay_scores(entries)
    
    print(f"\n✓ Decay scores:")
    for entry in entries:
        print(f"  {entry.metadata.priority.value:12} | Score: {entry.metadata.decay_score:.3f} | Access: {entry.metadata.access_count}x")
    
    # Statistics
    stats = decay.get_statistics()
    print(f"\n✓ Decay statistics:")
    print(f"  Total decayed: {stats['total_decayed']}")
    print(f"  Total pruned: {stats['total_pruned']}")


async def main():
    """Run all examples."""
    print("\n" + "=" * 80)
    print(" " * 25 + "MEMORY CORE - USAGE EXAMPLES")
    print("=" * 80)
    
    examples = [
        example_1_short_term_memory,
        example_2_long_term_memory,
        example_3_episodic_memory,
        example_4_semantic_memory,
        example_5_vector_memory,
        example_6_task_memory,
        example_7_agent_memory,
        example_8_system_memory,
        example_9_permissions,
        example_10_memory_decay,
    ]
    
    for example_func in examples:
        try:
            await example_func()
        except Exception as e:
            print(f"\n✗ Error in {example_func.__name__}: {e}")
    
    print("\n" + "=" * 80)
    print(" " * 30 + "ALL EXAMPLES COMPLETE")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
