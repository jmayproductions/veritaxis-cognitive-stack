#!/usr/bin/env python3
"""
MemoryCore - Memory Decay
=========================

Memory lifecycle management with decay, pruning, and consolidation.
"""

import asyncio
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time

from .schemas import (
    MemoryEntry,
    MemoryDecayConfig,
    DecayStrategy,
    MemoryPriority,
    MemoryConsolidation,
)


class MemoryDecay:
    """
    Memory decay and lifecycle management.
    
    Features:
    - TTL-based expiration
    - Adaptive decay curves
    - LRU/LFU eviction
    - Semantic relevance decay
    - Priority protection
    - Memory consolidation
    - Automatic pruning
    """
    
    def __init__(self, config: Optional[MemoryDecayConfig] = None):
        """
        Initialize decay system.
        
        Args:
            config: Decay configuration
        """
        self.config = config or MemoryDecayConfig()
        
        # Statistics
        self._total_decayed = 0
        self._total_pruned = 0
        self._total_consolidated = 0
    
    async def update_decay_scores(
        self,
        entries: List[MemoryEntry],
    ) -> List[MemoryEntry]:
        """
        Update decay scores for entries.
        
        Args:
            entries: Memory entries to update
            
        Returns:
            Updated entries
        """
        now = datetime.utcnow()
        
        for entry in entries:
            strategy = entry.metadata.decay_strategy
            
            if strategy == DecayStrategy.NONE:
                entry.metadata.decay_score = 1.0
            
            elif strategy == DecayStrategy.TTL:
                entry.metadata.decay_score = self._calculate_ttl_score(entry, now)
            
            elif strategy == DecayStrategy.LRU:
                entry.metadata.decay_score = self._calculate_lru_score(entry, now)
            
            elif strategy == DecayStrategy.LFU:
                entry.metadata.decay_score = self._calculate_lfu_score(entry)
            
            elif strategy == DecayStrategy.ADAPTIVE:
                entry.metadata.decay_score = self._calculate_adaptive_score(entry, now)
            
            # Priority protection
            if self.config.protect_critical and entry.metadata.priority == MemoryPriority.CRITICAL:
                entry.metadata.decay_score = 1.0
            
            if self.config.protect_high and entry.metadata.priority == MemoryPriority.HIGH:
                entry.metadata.decay_score = max(entry.metadata.decay_score, 0.8)
        
        return entries
    
    async def prune_expired(
        self,
        entries: List[MemoryEntry],
    ) -> tuple[List[MemoryEntry], List[MemoryEntry]]:
        """
        Prune expired entries.
        
        Args:
            entries: Memory entries
            
        Returns:
            (kept_entries, pruned_entries)
        """
        now = datetime.utcnow()
        kept = []
        pruned = []
        
        for entry in entries:
            # Check TTL expiration
            if entry.metadata.expires_at and entry.metadata.expires_at < now:
                pruned.append(entry)
                self._total_pruned += 1
                continue
            
            # Check decay score
            if entry.metadata.decay_score < 0.1:  # Fully decayed
                pruned.append(entry)
                self._total_decayed += 1
                continue
            
            kept.append(entry)
        
        return kept, pruned
    
    async def prune_by_size(
        self,
        entries: List[MemoryEntry],
        target_size_bytes: int,
    ) -> tuple[List[MemoryEntry], List[MemoryEntry]]:
        """
        Prune entries to reach target size.
        
        Args:
            entries: Memory entries
            target_size_bytes: Target total size
            
        Returns:
            (kept_entries, pruned_entries)
        """
        # Sort by decay score (lowest first)
        sorted_entries = sorted(entries, key=lambda e: e.metadata.decay_score)
        
        kept = []
        pruned = []
        current_size = 0
        
        # Keep entries with highest scores
        for entry in reversed(sorted_entries):
            if current_size + entry.size_bytes <= target_size_bytes:
                kept.append(entry)
                current_size += entry.size_bytes
            else:
                pruned.append(entry)
                self._total_pruned += 1
        
        return kept, pruned
    
    async def consolidate_memories(
        self,
        entries: List[MemoryEntry],
        max_entries: int = 10,
    ) -> Optional[MemoryConsolidation]:
        """
        Consolidate similar memories into summary.
        
        Args:
            entries: Entries to consolidate
            max_entries: Maximum entries to consolidate
            
        Returns:
            Consolidation result
        """
        if len(entries) < 2:
            return None
        
        # Limit entries
        entries = entries[:max_entries]
        
        # Calculate total size
        total_size = sum(e.size_bytes for e in entries)
        
        # Create consolidated summary
        summaries = [e.summary or str(e.content)[:100] for e in entries]
        consolidated_content = {
            "type": "consolidated_memory",
            "source_count": len(entries),
            "summaries": summaries,
            "consolidation_time": datetime.utcnow().isoformat(),
        }
        
        # Create consolidated entry
        from .schemas import MemoryMetadata
        metadata = MemoryMetadata(
            memory_type=entries[0].metadata.memory_type,
            scope=entries[0].metadata.scope,
            priority=MemoryPriority.MEDIUM,
            tags=["consolidated"],
        )
        
        consolidated_entry = MemoryEntry(
            metadata=metadata,
            content=consolidated_content,
            summary=f"Consolidated {len(entries)} memories",
        )
        
        # Compression ratio
        compression_ratio = total_size / consolidated_entry.size_bytes if consolidated_entry.size_bytes > 0 else 1.0
        
        consolidation = MemoryConsolidation(
            source_memory_ids=[e.metadata.memory_id for e in entries],
            source_count=len(entries),
            consolidated_entry=consolidated_entry,
            compression_ratio=compression_ratio,
            information_retention=0.7,  # Estimated
            consolidation_strategy="summarization",
        )
        
        self._total_consolidated += len(entries)
        
        return consolidation
    
    def get_statistics(self) -> Dict:
        """Get decay statistics."""
        return {
            "total_decayed": self._total_decayed,
            "total_pruned": self._total_pruned,
            "total_consolidated": self._total_consolidated,
            "config": {
                "strategy": self.config.strategy.value,
                "default_ttl": self.config.default_ttl_seconds,
                "decay_rate": self.config.decay_rate,
                "protect_critical": self.config.protect_critical,
            },
        }
    
    # Internal scoring methods
    
    def _calculate_ttl_score(self, entry: MemoryEntry, now: datetime) -> float:
        """Calculate TTL-based decay score."""
        if not entry.metadata.ttl_seconds:
            return 1.0
        
        age_seconds = (now - entry.metadata.created_at).total_seconds()
        ttl = entry.metadata.ttl_seconds
        
        if age_seconds >= ttl:
            return 0.0
        
        # Linear decay
        return 1.0 - (age_seconds / ttl)
    
    def _calculate_lru_score(self, entry: MemoryEntry, now: datetime) -> float:
        """Calculate LRU-based decay score."""
        time_since_access = (now - entry.metadata.accessed_at).total_seconds()
        
        # Exponential decay with half-life
        half_life = self.config.half_life_seconds
        decay_score = math.exp(-math.log(2) * time_since_access / half_life)
        
        return max(0.0, min(1.0, decay_score))
    
    def _calculate_lfu_score(self, entry: MemoryEntry) -> float:
        """Calculate LFU-based decay score."""
        access_count = entry.metadata.access_count
        
        # Logarithmic scaling
        if access_count == 0:
            return 0.1
        
        score = math.log(1 + access_count) / 10.0  # Normalize to 0-1
        return min(1.0, score)
    
    def _calculate_adaptive_score(self, entry: MemoryEntry, now: datetime) -> float:
        """Calculate adaptive decay score combining multiple factors."""
        # Time-based component
        age_seconds = (now - entry.metadata.created_at).total_seconds()
        time_score = math.exp(-self.config.decay_rate * age_seconds / 3600)
        
        # Access-based component
        access_score = self._calculate_lfu_score(entry)
        
        # Recency component
        recency_score = self._calculate_lru_score(entry, now)
        
        # Boost on access
        if entry.metadata.access_count > 0:
            time_since_access = (now - entry.metadata.accessed_at).total_seconds()
            if time_since_access < 3600:  # Recent access (1 hour)
                boost = self.config.access_boost
            else:
                boost = 0.0
        else:
            boost = 0.0
        
        # Weighted combination
        combined = (
            0.4 * time_score +
            0.3 * access_score +
            0.3 * recency_score +
            boost
        )
        
        return max(0.0, min(1.0, combined))
