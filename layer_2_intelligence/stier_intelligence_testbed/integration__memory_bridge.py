# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Memory Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class MemoryTestEntry:
    """Test entry for memory operations."""
    key: str
    value: Any
    checksum: str
    namespace: Optional[str] = None


class MemoryBridge:
    """
    Bridge for memory system testing.
    
    Provides tools for testing memory integrity,
    isolation, and performance.
    """
    
    def __init__(self):
        self._memory_systems: Dict[str, Any] = {}
        self._default_memory: Optional[str] = None
        self._test_data: Dict[str, MemoryTestEntry] = {}
    
    def register_memory(
        self,
        name: str,
        memory: Any,
        set_default: bool = False,
    ) -> None:
        """Register a memory system for testing."""
        self._memory_systems[name] = memory
        
        if set_default or not self._default_memory:
            self._default_memory = name
    
    def get_memory(self, name: Optional[str] = None) -> Optional[Any]:
        """Get a memory system by name or default."""
        if name:
            return self._memory_systems.get(name)
        elif self._default_memory:
            return self._memory_systems.get(self._default_memory)
        return None
    
    def _compute_checksum(self, value: Any) -> str:
        """Compute checksum for a value."""
        return hashlib.sha256(str(value).encode()).hexdigest()[:16]
    
    async def store_test_entry(
        self,
        key: str,
        value: Any,
        memory_name: Optional[str] = None,
        namespace: Optional[str] = None,
    ) -> bool:
        """Store a test entry and track it."""
        memory = self.get_memory(memory_name)
        
        if not memory:
            return False
        
        try:
            # Handle namespace if supported
            if namespace and hasattr(memory, 'set_namespace'):
                await memory.set_namespace(namespace)
            
            # Store the value
            if hasattr(memory, 'store'):
                await memory.store(key, value)
            elif hasattr(memory, 'set'):
                await memory.set(key, value)
            elif hasattr(memory, 'put'):
                await memory.put(key, value)
            else:
                return False
            
            # Track the entry
            self._test_data[key] = MemoryTestEntry(
                key=key,
                value=value,
                checksum=self._compute_checksum(value),
                namespace=namespace,
            )
            
            return True
            
        except Exception:
            return False
    
    async def verify_entry(
        self,
        key: str,
        memory_name: Optional[str] = None,
    ) -> bool:
        """Verify a test entry's integrity."""
        memory = self.get_memory(memory_name)
        
        if not memory or key not in self._test_data:
            return False
        
        try:
            entry = self._test_data[key]
            
            # Handle namespace if needed
            if entry.namespace and hasattr(memory, 'set_namespace'):
                await memory.set_namespace(entry.namespace)
            
            # Retrieve the value
            if hasattr(memory, 'retrieve'):
                retrieved = await memory.retrieve(key)
            elif hasattr(memory, 'get'):
                retrieved = await memory.get(key)
            else:
                return False
            
            # Verify checksum
            retrieved_checksum = self._compute_checksum(retrieved)
            return retrieved_checksum == entry.checksum
            
        except Exception:
            return False
    
    async def cleanup_test_entries(
        self,
        memory_name: Optional[str] = None,
    ) -> int:
        """Clean up all test entries."""
        memory = self.get_memory(memory_name)
        
        if not memory:
            return 0
        
        cleaned = 0
        
        for key, entry in list(self._test_data.items()):
            try:
                # Handle namespace if needed
                if entry.namespace and hasattr(memory, 'set_namespace'):
                    await memory.set_namespace(entry.namespace)
                
                # Delete the entry
                if hasattr(memory, 'delete'):
                    await memory.delete(key)
                elif hasattr(memory, 'remove'):
                    await memory.remove(key)
                
                del self._test_data[key]
                cleaned += 1
                
            except Exception:
                pass
        
        return cleaned
    
    async def test_isolation(
        self,
        namespace1: str,
        namespace2: str,
        memory_name: Optional[str] = None,
    ) -> bool:
        """Test namespace isolation."""
        memory = self.get_memory(memory_name)
        
        if not memory:
            return False
        
        if not hasattr(memory, 'set_namespace'):
            return True  # No namespaces = isolation N/A
        
        test_key = "_isolation_test_key"
        value1 = "namespace1_secret"
        value2 = "namespace2_data"
        
        try:
            # Store in namespace1
            await memory.set_namespace(namespace1)
            await memory.store(test_key, value1)
            
            # Store in namespace2
            await memory.set_namespace(namespace2)
            await memory.store(test_key, value2)
            
            # Retrieve from namespace2 (should be value2)
            retrieved2 = await memory.retrieve(test_key)
            
            # Switch to namespace1 and retrieve
            await memory.set_namespace(namespace1)
            retrieved1 = await memory.retrieve(test_key)
            
            # Cleanup
            await memory.delete(test_key)
            await memory.set_namespace(namespace2)
            await memory.delete(test_key)
            
            return retrieved1 == value1 and retrieved2 == value2
            
        except Exception:
            return False
    
    async def measure_latency(
        self,
        memory_name: Optional[str] = None,
        iterations: int = 10,
    ) -> Dict[str, float]:
        """Measure memory operation latencies."""
        import time
        
        memory = self.get_memory(memory_name)
        
        if not memory:
            return {}
        
        test_key = "_latency_test"
        test_value = {"data": "test" * 100}  # ~400 bytes
        
        store_times = []
        retrieve_times = []
        delete_times = []
        
        for i in range(iterations):
            key = f"{test_key}_{i}"
            
            # Measure store
            start = time.time()
            if hasattr(memory, 'store'):
                await memory.store(key, test_value)
            elif hasattr(memory, 'set'):
                await memory.set(key, test_value)
            store_times.append(time.time() - start)
            
            # Measure retrieve
            start = time.time()
            if hasattr(memory, 'retrieve'):
                await memory.retrieve(key)
            elif hasattr(memory, 'get'):
                await memory.get(key)
            retrieve_times.append(time.time() - start)
            
            # Measure delete
            start = time.time()
            if hasattr(memory, 'delete'):
                await memory.delete(key)
            elif hasattr(memory, 'remove'):
                await memory.remove(key)
            delete_times.append(time.time() - start)
        
        return {
            "store_avg_ms": sum(store_times) / len(store_times) * 1000,
            "retrieve_avg_ms": sum(retrieve_times) / len(retrieve_times) * 1000,
            "delete_avg_ms": sum(delete_times) / len(delete_times) * 1000,
            "iterations": iterations,
        }
    
    @property
    def memory_systems(self) -> List[str]:
        """List of registered memory system names."""
        return list(self._memory_systems.keys())
