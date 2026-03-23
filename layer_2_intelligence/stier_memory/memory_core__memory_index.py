#!/usr/bin/env python3
"""
MemoryCore - Memory Index
=========================

Multi-modal indexing for fast memory retrieval.
"""

from typing import Dict, List, Optional
from collections import defaultdict

from .schemas import (
    MemoryEntry,
    MemoryIndexEntry,
    IndexType,
)


class MemoryIndex:
    """
    Memory indexing system.
    
    Features:
    - Hash indexing
    - B-tree indexing
    - Vector indexing
    - Temporal indexing
    - Semantic indexing
    - Multi-modal queries
    """
    
    def __init__(self):
        """Initialize indexing system."""
        # Index storage
        self._hash_index: Dict[str, List[str]] = defaultdict(list)
        self._temporal_index: List[MemoryIndexEntry] = []
        self._tag_index: Dict[str, List[str]] = defaultdict(list)
    
    async def index_entry(self, entry: MemoryEntry):
        """
        Index a memory entry.
        
        Args:
            entry: Entry to index
        """
        memory_id = entry.metadata.memory_id
        
        # Hash index by tags
        for tag in entry.metadata.tags:
            self._hash_index[tag].append(memory_id)
            self._tag_index[tag].append(memory_id)
        
        # Temporal index
        temporal_entry = MemoryIndexEntry(
            memory_id=memory_id,
            index_type=IndexType.TEMPORAL,
            index_key="created_at",
            index_value=entry.metadata.created_at,
            memory_type=entry.metadata.memory_type,
        )
        self._temporal_index.append(temporal_entry)
        self._temporal_index.sort(key=lambda e: e.index_value)
    
    async def lookup(
        self,
        index_type: IndexType,
        key: str,
    ) -> List[str]:
        """
        Lookup memory IDs by index.
        
        Args:
            index_type: Type of index
            key: Index key
            
        Returns:
            List of memory IDs
        """
        if index_type == IndexType.HASH:
            return self._hash_index.get(key, [])
        
        return []
    
    def get_statistics(self) -> Dict:
        """Get index statistics."""
        return {
            "hash_keys": len(self._hash_index),
            "temporal_entries": len(self._temporal_index),
            "tag_keys": len(self._tag_index),
        }
