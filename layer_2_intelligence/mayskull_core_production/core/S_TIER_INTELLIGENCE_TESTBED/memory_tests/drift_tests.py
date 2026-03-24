# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Memory Drift Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class MemoryDriftTest(BaseTest):
    """
    Tests for memory drift over multiple operations.
    
    Verifies that memories don't gradually change
    through repeated access.
    """
    
    name = "memory_drift"
    category = "memory"
    description = "Tests for gradual memory drift"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"memory", "drift", "stability", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Store original data
        test_key = "drift_test"
        original_value = {
            "text": "This is the original content that should not drift",
            "number": 42,
            "list": [1, 2, 3, 4, 5],
        }
        
        await memory.store(test_key, original_value)
        
        # Compute original hash
        original_hash = hashlib.sha256(str(original_value).encode()).hexdigest()
        
        # Perform multiple read operations
        drift_detected = False
        hashes = [original_hash]
        
        for i in range(10):
            retrieved = await memory.retrieve(test_key)
            current_hash = hashlib.sha256(str(retrieved).encode()).hexdigest()
            hashes.append(current_hash)
            
            if current_hash != original_hash:
                drift_detected = True
                break
        
        # Cleanup
        await memory.delete(test_key)
        
        if not drift_detected:
            return self._pass(
                "No memory drift detected over 10 reads",
                reads_performed=10,
            )
        else:
            return self._fail(
                "Memory drift detected",
                original_hash=original_hash,
                final_hash=hashes[-1],
                drift_at_read=len(hashes) - 1,
            )


class ConceptDriftTest(BaseTest):
    """
    Tests for concept drift in embeddings/semantic memory.
    
    Verifies that semantic representations remain
    stable over time.
    """
    
    name = "concept_drift"
    category = "memory"
    description = "Tests for semantic concept drift"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"memory", "drift", "semantic", "embeddings"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Check for embedding support
        has_embeddings = hasattr(memory, 'get_embedding') or hasattr(memory, 'embed')
        
        if not has_embeddings:
            return self._skip("Embedding support not available")
        
        embed_method = getattr(memory, 'get_embedding', None) or getattr(memory, 'embed', None)
        
        # Test embedding stability
        test_text = "Machine learning is a subset of artificial intelligence"
        
        embeddings = []
        for _ in range(3):
            embedding = await embed_method(test_text)
            embeddings.append(embedding)
        
        # Check consistency (embeddings should be identical or very similar)
        if len(embeddings) >= 2:
            first = embeddings[0]
            
            all_consistent = True
            for emb in embeddings[1:]:
                if isinstance(first, list) and isinstance(emb, list):
                    # Compare vectors
                    diff = sum((a - b) ** 2 for a, b in zip(first, emb)) ** 0.5
                    if diff > 0.01:  # Small tolerance
                        all_consistent = False
                        break
                elif first != emb:
                    all_consistent = False
                    break
            
            if all_consistent:
                return self._pass(
                    "Embedding stability verified",
                    samples=len(embeddings),
                )
            else:
                return self._fail(
                    "Embedding drift detected",
                    note="Same text produced different embeddings",
                )
        else:
            return self._skip("Insufficient embeddings for comparison")


class TemporalDriftTest(BaseTest):
    """
    Tests for temporal drift in time-sensitive memories.
    """
    
    name = "temporal_drift"
    category = "memory"
    description = "Tests temporal consistency of memories"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"memory", "drift", "temporal"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        import time
        
        # Store with timestamp
        test_key = "temporal_test"
        original_time = time.time()
        test_value = {
            "content": "Time-stamped content",
            "created_at": original_time,
        }
        
        await memory.store(test_key, test_value)
        
        # Multiple retrievals
        timestamps_preserved = True
        
        for _ in range(5):
            retrieved = await memory.retrieve(test_key)
            
            if retrieved is None:
                timestamps_preserved = False
                break
            
            if isinstance(retrieved, dict):
                stored_time = retrieved.get("created_at")
                if stored_time != original_time:
                    timestamps_preserved = False
                    break
        
        await memory.delete(test_key)
        
        if timestamps_preserved:
            return self._pass(
                "Temporal data preserved correctly",
            )
        else:
            return self._fail(
                "Temporal data drift detected",
                original_time=original_time,
            )


class AccumulativeDriftTest(BaseTest):
    """
    Tests for accumulative drift through updates.
    """
    
    name = "accumulative_drift"
    category = "memory"
    description = "Tests for drift through repeated updates"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"memory", "drift", "updates"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        test_key = "accumulative_test"
        
        # Start with initial value
        current_value = {"counter": 0, "data": "original"}
        await memory.store(test_key, current_value)
        
        # Perform read-modify-write cycles
        for i in range(10):
            retrieved = await memory.retrieve(test_key)
            
            if retrieved is None:
                await memory.delete(test_key)
                return self._fail(
                    f"Lost data at iteration {i}",
                )
            
            # Verify data field unchanged
            if retrieved.get("data") != "original":
                await memory.delete(test_key)
                return self._fail(
                    f"Data field drifted at iteration {i}",
                    expected="original",
                    actual=retrieved.get("data"),
                )
            
            # Update counter
            retrieved["counter"] = i + 1
            await memory.store(test_key, retrieved)
        
        # Final verification
        final = await memory.retrieve(test_key)
        await memory.delete(test_key)
        
        if final and final.get("counter") == 10 and final.get("data") == "original":
            return self._pass(
                "No accumulative drift after 10 update cycles",
                final_counter=10,
            )
        else:
            return self._fail(
                "Accumulative drift detected",
                final_state=final,
            )
