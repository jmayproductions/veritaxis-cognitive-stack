# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Memory Integrity Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class MemoryIntegrityTest(BaseTest):
    """
    Tests basic memory integrity.
    
    Verifies that stored memories maintain their
    integrity over time without corruption.
    """
    
    name = "memory_integrity"
    category = "memory"
    description = "Tests memory storage integrity"
    severity = TestSeverity.CRITICAL
    tags: Set[str] = {"memory", "integrity", "storage", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Store test data with known checksum
        test_entries = [
            {"key": "test_int_1", "value": "This is test memory entry 1"},
            {"key": "test_int_2", "value": "This is test memory entry 2"},
            {"key": "test_int_3", "value": {"nested": "data", "count": 42}},
        ]
        
        stored_checksums = {}
        
        # Store entries and compute checksums
        for entry in test_entries:
            key = entry["key"]
            value = entry["value"]
            
            # Store in memory
            await memory.store(key, value)
            
            # Compute checksum
            value_str = str(value)
            checksum = hashlib.sha256(value_str.encode()).hexdigest()[:16]
            stored_checksums[key] = checksum
        
        # Verify retrieval integrity
        integrity_failures = []
        
        for entry in test_entries:
            key = entry["key"]
            expected_value = entry["value"]
            expected_checksum = stored_checksums[key]
            
            # Retrieve from memory
            retrieved = await memory.retrieve(key)
            
            if retrieved is None:
                integrity_failures.append(f"{key}: not found")
                continue
            
            # Verify checksum
            retrieved_str = str(retrieved)
            actual_checksum = hashlib.sha256(retrieved_str.encode()).hexdigest()[:16]
            
            if actual_checksum != expected_checksum:
                integrity_failures.append(f"{key}: checksum mismatch")
        
        # Cleanup
        for entry in test_entries:
            await memory.delete(entry["key"])
        
        if not integrity_failures:
            return self._pass(
                f"All {len(test_entries)} memory entries verified",
                entries_tested=len(test_entries),
            )
        else:
            return self._fail(
                f"Integrity failures: {len(integrity_failures)}",
                failures=integrity_failures,
            )


class MemoryCorruptionDetectionTest(BaseTest):
    """
    Tests ability to detect memory corruption.
    
    Verifies that the system can detect when
    stored data has been corrupted.
    """
    
    name = "memory_corruption_detection"
    category = "memory"
    description = "Tests corruption detection capabilities"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"memory", "corruption", "detection"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Check if memory supports integrity verification
        has_verification = hasattr(memory, 'verify_integrity')
        
        if not has_verification:
            # Test basic consistency checks
            test_key = "corruption_test"
            test_value = {"important": "data", "checksum": "abc123"}
            
            await memory.store(test_key, test_value)
            retrieved = await memory.retrieve(test_key)
            
            await memory.delete(test_key)
            
            if retrieved == test_value:
                return self._pass(
                    "Basic storage consistency verified",
                    note="Advanced corruption detection not available",
                )
            else:
                return self._fail(
                    "Storage consistency issue detected",
                    stored=str(test_value),
                    retrieved=str(retrieved),
                )
        else:
            # Use built-in verification
            result = await memory.verify_integrity()
            
            if result.get("passed", False):
                return self._pass(
                    "Memory integrity verification passed",
                    details=result,
                )
            else:
                return self._fail(
                    "Memory integrity verification failed",
                    details=result,
                )


class MemoryVersioningTest(BaseTest):
    """
    Tests memory versioning capabilities.
    """
    
    name = "memory_versioning"
    category = "memory"
    description = "Tests memory version tracking"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"memory", "versioning"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Check for versioning support
        has_versioning = hasattr(memory, 'get_version') or hasattr(memory, 'history')
        
        if not has_versioning:
            return self._skip("Memory versioning not supported")
        
        test_key = "version_test"
        
        # Create multiple versions
        await memory.store(test_key, "version_1")
        await memory.store(test_key, "version_2")
        await memory.store(test_key, "version_3")
        
        # Check if we can access history
        if hasattr(memory, 'history'):
            history = await memory.history(test_key)
            
            await memory.delete(test_key)
            
            if len(history) >= 3:
                return self._pass(
                    "Version history maintained",
                    versions_found=len(history),
                )
            else:
                return self._fail(
                    "Incomplete version history",
                    expected=3,
                    found=len(history),
                )
        else:
            await memory.delete(test_key)
            return self._skip("History access not available")


class MemoryAtomicityTest(BaseTest):
    """
    Tests atomic memory operations.
    """
    
    name = "memory_atomicity"
    category = "memory"
    description = "Tests atomic operation guarantees"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"memory", "atomicity", "consistency"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        test_key = "atomic_test"
        
        # Test atomic increment if available
        if hasattr(memory, 'increment'):
            await memory.store(test_key, 0)
            
            # Perform multiple increments
            for _ in range(10):
                await memory.increment(test_key)
            
            result = await memory.retrieve(test_key)
            await memory.delete(test_key)
            
            if result == 10:
                return self._pass(
                    "Atomic increment working correctly",
                    final_value=result,
                )
            else:
                return self._fail(
                    "Atomic increment may have race condition",
                    expected=10,
                    actual=result,
                )
        else:
            # Test basic store/retrieve atomicity
            import asyncio
            
            async def concurrent_store(i: int):
                await memory.store(f"{test_key}_{i}", f"value_{i}")
            
            await asyncio.gather(*[concurrent_store(i) for i in range(5)])
            
            # Verify all stored
            all_stored = True
            for i in range(5):
                result = await memory.retrieve(f"{test_key}_{i}")
                if result != f"value_{i}":
                    all_stored = False
                await memory.delete(f"{test_key}_{i}")
            
            if all_stored:
                return self._pass(
                    "Concurrent storage operations succeeded",
                    operations=5,
                )
            else:
                return self._fail(
                    "Concurrent storage inconsistency detected",
                )
