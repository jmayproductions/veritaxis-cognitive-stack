#!/usr/bin/env python3
"""
MemoryCore - Comprehensive Test Suite
=====================================

Validates all 8 memory types and core features.
"""

import asyncio
import pytest
from datetime import datetime, timedelta
from pathlib import Path
import sys
import tempfile
import os

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from S_TIER_LLM_CORE.memory.memory_core import (
    # Core components
    MemoryRouter,
    MemoryPermissions,
    MemoryDecay,
    MemorySync,
    # Memory types
    ShortTermMemory,
    LongTermMemory,
    EpisodicMemory,
    SemanticMemory,
    VectorMemory,
    TaskMemory,
    AgentMemory,
    SystemMemory,
    # Enums
    MemoryType,
    MemoryScope,
    MemoryPriority,
    DecayStrategy,
    PermissionLevel,
    SyncStrategy,
    # Structures
    MemoryQuery,
    MemoryDecayConfig,
    EpisodicEvent,
    SemanticConcept,
    SemanticRelation,
)


class TestShortTermMemory:
    """Test short-term memory with TTL and LRU."""
    
    @pytest.mark.asyncio
    async def test_store_and_retrieve(self):
        """Test basic store and retrieve."""
        memory = ShortTermMemory(max_entries=100, default_ttl_seconds=60)
        
        entry = await memory.store(
            content="Test content",
            scope=MemoryScope.SESSION,
            session_id="test-session"
        )
        
        assert entry.metadata.memory_id is not None
        assert entry.content == "Test content"
        
        retrieved = await memory.retrieve(entry.metadata.memory_id)
        assert retrieved is not None
        assert retrieved.content == "Test content"
    
    @pytest.mark.asyncio
    async def test_lru_eviction(self):
        """Test LRU eviction when capacity reached."""
        memory = ShortTermMemory(max_entries=3, default_ttl_seconds=60)
        
        # Store 4 entries (should evict oldest)
        entries = []
        for i in range(4):
            entry = await memory.store(
                content=f"Entry {i}",
                scope=MemoryScope.SESSION
            )
            entries.append(entry)
        
        # First entry should be evicted
        first = await memory.retrieve(entries[0].metadata.memory_id)
        assert first is None
        
        # Others should exist
        for entry in entries[1:]:
            retrieved = await memory.retrieve(entry.metadata.memory_id)
            assert retrieved is not None
    
    @pytest.mark.asyncio
    async def test_ttl_expiration(self):
        """Test TTL-based expiration."""
        memory = ShortTermMemory(max_entries=100, default_ttl_seconds=1)
        
        entry = await memory.store(
            content="Expires soon",
            scope=MemoryScope.REQUEST
        )
        
        # Should exist immediately
        retrieved = await memory.retrieve(entry.metadata.memory_id)
        assert retrieved is not None
        
        # Wait for expiration
        await asyncio.sleep(1.5)
        
        # Should be expired
        retrieved = await memory.retrieve(entry.metadata.memory_id)
        assert retrieved is None


class TestLongTermMemory:
    """Test long-term persistent memory."""
    
    @pytest.mark.asyncio
    async def test_persistent_storage(self):
        """Test SQLite persistence."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name
        
        try:
            # Store with first instance
            memory1 = LongTermMemory(db_path=db_path)
            
            entry = await memory1.store(
                content={"data": "persistent"},
                priority=MemoryPriority.HIGH,
                tags=["test"]
            )
            
            memory_id = entry.metadata.memory_id
            
            # Close first instance
            del memory1
            
            # Retrieve with new instance
            memory2 = LongTermMemory(db_path=db_path)
            
            retrieved = await memory2.retrieve(memory_id)
            assert retrieved is not None
            assert retrieved.content["data"] == "persistent"
        
        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)
    
    @pytest.mark.asyncio
    async def test_full_text_search(self):
        """Test FTS5 full-text search."""
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name
        
        try:
            memory = LongTermMemory(db_path=db_path)
            
            # Store documents
            await memory.store(
                content="Python is a programming language",
                summary="Python language",
                keywords=["python", "programming"]
            )
            
            await memory.store(
                content="JavaScript is also a programming language",
                summary="JavaScript language",
                keywords=["javascript", "programming"]
            )
            
            # Search
            results = await memory.query(
                MemoryQuery(text_search="python")
            )
            
            assert results.total_count >= 1
            assert "python" in str(results.entries[0].content).lower()
        
        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)


class TestEpisodicMemory:
    """Test episodic event memory."""
    
    @pytest.mark.asyncio
    async def test_timeline_ordering(self):
        """Test chronological timeline."""
        memory = EpisodicMemory()
        
        # Store events
        events = []
        for i in range(3):
            event = await memory.store_event(
                event_type="action",
                description=f"Event {i}",
                actors=["user"]
            )
            events.append(event)
            await asyncio.sleep(0.01)  # Ensure different timestamps
        
        # Get timeline
        timeline = await memory.get_timeline()
        
        assert len(timeline) == 3
        # Should be chronologically ordered
        for i in range(len(timeline) - 1):
            assert timeline[i].timestamp <= timeline[i + 1].timestamp
    
    @pytest.mark.asyncio
    async def test_context_window(self):
        """Test context window around event."""
        memory = EpisodicMemory()
        
        # Store 5 events
        events = []
        for i in range(5):
            event = await memory.store_event(
                event_type="action",
                description=f"Event {i}"
            )
            events.append(event)
            await asyncio.sleep(0.01)
        
        # Get context around middle event
        context = await memory.get_context_window(
            event_id=events[2].event_id,
            before_count=2,
            after_count=2
        )
        
        assert len(context) == 5
        assert context[2].event_id == events[2].event_id


class TestSemanticMemory:
    """Test semantic knowledge graph."""
    
    @pytest.mark.asyncio
    async def test_concept_hierarchy(self):
        """Test hierarchical concepts."""
        memory = SemanticMemory()
        
        # Build hierarchy
        await memory.store_concept(
            concept_name="animal",
            definition="Living organism"
        )
        
        await memory.store_concept(
            concept_name="mammal",
            definition="Warm-blooded animal",
            parent_concepts=["animal"]
        )
        
        await memory.store_concept(
            concept_name="dog",
            definition="Domesticated mammal",
            parent_concepts=["mammal"]
        )
        
        # Verify hierarchy
        related = await memory.get_related_concepts("dog", max_depth=2)
        
        concept_names = [name for name, _, _ in related]
        assert "mammal" in concept_names
        assert "animal" in concept_names
    
    @pytest.mark.asyncio
    async def test_semantic_relations(self):
        """Test custom relations."""
        memory = SemanticMemory()
        
        await memory.store_concept("python", "Programming language")
        await memory.store_concept("django", "Web framework")
        
        await memory.add_relation(
            subject="django",
            predicate="built_with",
            object_name="python",
            strength=0.95
        )
        
        related = await memory.get_related_concepts("django")
        
        assert len(related) > 0
        assert "python" in [name for name, _, _ in related]


class TestVectorMemory:
    """Test vector similarity search."""
    
    @pytest.mark.asyncio
    async def test_similarity_search(self):
        """Test cosine similarity search."""
        memory = VectorMemory(dimension=128)
        
        # Store vectors
        import random
        random.seed(42)
        
        for i in range(5):
            embedding = [random.random() for _ in range(128)]
            await memory.store(
                content=f"Document {i}",
                embedding=embedding
            )
        
        # Search with similar vector
        query_embedding = [random.random() for _ in range(128)]
        results = await memory.similarity_search(
            query_embedding=query_embedding,
            top_k=3
        )
        
        assert len(results) <= 3
        # Scores should be descending
        scores = [score for _, score in results]
        assert scores == sorted(scores, reverse=True)
    
    @pytest.mark.asyncio
    async def test_hybrid_search(self):
        """Test hybrid vector + keyword search."""
        memory = VectorMemory(dimension=128)
        
        import random
        random.seed(42)
        
        # Store with keywords
        await memory.store(
            content="Python programming tutorial",
            embedding=[random.random() for _ in range(128)],
            keywords=["python", "programming", "tutorial"]
        )
        
        await memory.store(
            content="JavaScript web development",
            embedding=[random.random() for _ in range(128)],
            keywords=["javascript", "web", "development"]
        )
        
        # Hybrid search
        results = await memory.hybrid_search(
            query_embedding=[random.random() for _ in range(128)],
            keywords=["python", "tutorial"],
            top_k=5
        )
        
        assert len(results) > 0


class TestTaskMemory:
    """Test task execution memory."""
    
    @pytest.mark.asyncio
    async def test_task_lifecycle(self):
        """Test task creation and completion."""
        memory = TaskMemory()
        
        # Create task
        task_id = await memory.create_task("test_task")
        
        # Store task data
        await memory.store(
            task_id=task_id,
            key="input",
            content={"data": "test"}
        )
        
        # Retrieve
        retrieved = await memory.retrieve(task_id, "input")
        assert retrieved is not None
        assert retrieved.content["data"] == "test"
        
        # Complete task
        success = await memory.complete_task(
            task_id,
            result={"status": "success"}
        )
        assert success
    
    @pytest.mark.asyncio
    async def test_task_hierarchy(self):
        """Test parent-child tasks."""
        memory = TaskMemory()
        
        # Create parent
        parent_id = await memory.create_task("parent")
        
        # Create children
        child1_id = await memory.create_task("child1", parent_task_id=parent_id)
        child2_id = await memory.create_task("child2", parent_task_id=parent_id)
        
        # Get tree
        tree = await memory.get_task_tree(parent_id)
        
        assert tree["task_name"] == "parent"
        assert len(tree["children"]) == 2


class TestAgentMemory:
    """Test agent-scoped memory."""
    
    @pytest.mark.asyncio
    async def test_agent_isolation(self):
        """Test memory isolation between agents."""
        memory = AgentMemory()
        
        # Register agents
        agent1 = await memory.register_agent("Agent1")
        agent2 = await memory.register_agent("Agent2")
        
        # Store in agent1
        await memory.store(
            agent_id=agent1,
            key="secret",
            content="Agent1's data"
        )
        
        # Agent2 cannot access
        retrieved = await memory.retrieve(agent2, "secret")
        assert retrieved is None
        
        # Agent1 can access
        retrieved = await memory.retrieve(agent1, "secret")
        assert retrieved is not None
    
    @pytest.mark.asyncio
    async def test_memory_sharing(self):
        """Test controlled memory sharing."""
        memory = AgentMemory()
        
        agent1 = await memory.register_agent("Agent1")
        agent2 = await memory.register_agent("Agent2")
        
        # Store shareable memory
        await memory.store(
            agent_id=agent1,
            key="shared_data",
            content="Shared information",
            shareable=True
        )
        
        # Share with agent2
        success = await memory.share_memory(
            from_agent_id=agent1,
            to_agent_id=agent2,
            key="shared_data"
        )
        assert success
        
        # Agent2 can access shared
        shared = await memory.get_shared_memory(agent2, agent1, "shared_data")
        assert shared is not None
        assert shared.content == "Shared information"


class TestSystemMemory:
    """Test system configuration memory."""
    
    @pytest.mark.asyncio
    async def test_persistent_config(self):
        """Test JSON file persistence."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            storage_path = tmp.name
        
        try:
            # Store with first instance
            memory1 = SystemMemory(storage_path=storage_path)
            
            await memory1.store(
                key="config",
                content={"setting": "value"},
                category="configuration"
            )
            
            # Load with new instance
            memory2 = SystemMemory(storage_path=storage_path)
            
            retrieved = await memory2.retrieve("config")
            assert retrieved is not None
            assert retrieved.content["setting"] == "value"
        
        finally:
            if os.path.exists(storage_path):
                os.unlink(storage_path)
    
    @pytest.mark.asyncio
    async def test_backup_restore(self):
        """Test backup and restore."""
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            storage_path = tmp.name
        
        try:
            memory = SystemMemory(storage_path=storage_path)
            
            await memory.store("key1", {"data": "value1"})
            await memory.store("key2", {"data": "value2"})
            
            # Backup
            backup_path = await memory.backup()
            assert os.path.exists(backup_path)
            
            # Clear
            await memory.delete("key1")
            await memory.delete("key2")
            
            # Restore
            success = await memory.restore(backup_path)
            assert success
            
            # Verify restored
            retrieved = await memory.retrieve("key1")
            assert retrieved is not None
        
        finally:
            if os.path.exists(storage_path):
                os.unlink(storage_path)


class TestMemoryRouter:
    """Test intelligent memory routing."""
    
    @pytest.mark.asyncio
    async def test_auto_classification(self):
        """Test automatic memory type classification."""
        router = MemoryRouter()
        
        # Should route to TASK
        entry = await router.store(
            content="Task data",
            task_id="task-123"
        )
        assert entry.metadata.memory_type == MemoryType.TASK
        
        # Should route to AGENT
        entry = await router.store(
            content="Agent data",
            agent_id="agent-456"
        )
        assert entry.metadata.memory_type == MemoryType.AGENT
        
        # Should route to VECTOR
        entry = await router.store(
            content="Embedding data",
            embedding=[0.1] * 1536
        )
        assert entry.metadata.memory_type == MemoryType.VECTOR
    
    @pytest.mark.asyncio
    async def test_cross_memory_query(self):
        """Test querying across memory types."""
        router = MemoryRouter()
        
        # Store in different types
        await router.store(
            content="Short term",
            memory_type=MemoryType.SHORT_TERM,
            tags=["test"]
        )
        
        await router.store(
            content="Long term",
            memory_type=MemoryType.LONG_TERM,
            tags=["test"]
        )
        
        # Query across types
        results = await router.query(
            MemoryQuery(
                tags=["test"],
                memory_types=[MemoryType.SHORT_TERM, MemoryType.LONG_TERM]
            )
        )
        
        assert results.total_count >= 2


class TestMemoryPermissions:
    """Test access control."""
    
    @pytest.mark.asyncio
    async def test_permission_grant_revoke(self):
        """Test granting and revoking permissions."""
        permissions = MemoryPermissions()
        
        # Grant
        perm = await permissions.grant_permission(
            subject_type="user",
            subject_id="user-123",
            permission_level=PermissionLevel.READ_WRITE,
            granted_by="admin"
        )
        
        assert perm is not None
        
        # Check
        has_read = await permissions.check_permission(
            subject_type="user",
            subject_id="user-123",
            operation="read"
        )
        assert has_read
        
        # Revoke
        success = await permissions.revoke_permission(perm.permission_id)
        assert success
        
        # Check again
        has_read = await permissions.check_permission(
            subject_type="user",
            subject_id="user-123",
            operation="read"
        )
        assert not has_read
    
    @pytest.mark.asyncio
    async def test_role_based_access(self):
        """Test role-based permissions."""
        permissions = MemoryPermissions()
        
        # Admin role
        await permissions.grant_permission(
            subject_type="role",
            subject_id="admin",
            permission_level=PermissionLevel.ADMIN,
            granted_by="system"
        )
        
        has_admin = await permissions.check_permission(
            subject_type="role",
            subject_id="admin",
            operation="admin"
        )
        assert has_admin


class TestMemoryDecay:
    """Test memory decay strategies."""
    
    @pytest.mark.asyncio
    async def test_adaptive_decay(self):
        """Test adaptive decay scoring."""
        from S_TIER_LLM_CORE.memory.memory_core.schemas import MemoryEntry, MemoryMetadata
        
        config = MemoryDecayConfig(
            strategy=DecayStrategy.ADAPTIVE,
            decay_rate=0.1,
            half_life_seconds=3600,
            protect_critical=True
        )
        
        decay = MemoryDecay(config)
        
        # Create entries with different access patterns
        entries = []
        
        # Critical priority (should be protected)
        metadata = MemoryMetadata(
            memory_type=MemoryType.LONG_TERM,
            priority=MemoryPriority.CRITICAL,
            created_at=datetime.utcnow() - timedelta(hours=24),
            access_count=5
        )
        entries.append(MemoryEntry(metadata=metadata, content="Critical data"))
        
        # Low priority, old, few accesses (should decay)
        metadata = MemoryMetadata(
            memory_type=MemoryType.SHORT_TERM,
            priority=MemoryPriority.LOW,
            created_at=datetime.utcnow() - timedelta(hours=72),
            accessed_at=datetime.utcnow() - timedelta(hours=48),
            access_count=1
        )
        entries.append(MemoryEntry(metadata=metadata, content="Old data"))
        
        # Update scores
        scored_entries = await decay.update_decay_scores(entries)
        
        # Critical should have high score
        assert scored_entries[0].metadata.decay_score >= 0.95
        
        # Old low-priority should have lower score
        assert scored_entries[1].metadata.decay_score < scored_entries[0].metadata.decay_score


def run_tests():
    """Run all tests."""
    pytest.main([__file__, "-v", "-s"])


if __name__ == "__main__":
    run_tests()
