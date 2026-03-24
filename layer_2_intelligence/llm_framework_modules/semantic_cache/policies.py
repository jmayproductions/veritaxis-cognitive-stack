"""
Cache Eviction and TTL Policies

Provides different strategies for managing cache size and entry lifetime:
- TTL (Time-To-Live): Expire entries after time
- LRU (Least Recently Used): Evict oldest accessed
- LFU (Least Frequently Used): Evict least accessed
- Size-based: Limit total cache size
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class PolicyType(Enum):
    """Types of cache policies"""
    TTL = "ttl"
    LRU = "lru"
    LFU = "lfu"
    SIZE_LIMIT = "size_limit"
    RANDOM = "random"


@dataclass
class PolicyConfig:
    """Configuration for cache policy"""
    policy_type: PolicyType
    max_size: Optional[int] = None  # For size-based policies
    ttl_seconds: Optional[int] = None  # For TTL
    check_interval_seconds: int = 60  # How often to run cleanup


class EvictionPolicy(ABC):
    """Base class for eviction policies"""
    
    @abstractmethod
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """Determine if entry should be evicted"""
        pass
    
    @abstractmethod
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """
        Select entries to evict.
        
        Args:
            entries: All cache entries
            count: Number of entries to evict
            
        Returns:
            List of cache keys to evict
        """
        pass


class TTLPolicy(EvictionPolicy):
    """
    Time-To-Live eviction policy.
    
    Evicts entries that have exceeded their TTL.
    """
    
    def __init__(self, ttl_seconds: int = 3600):
        """
        Initialize TTL policy.
        
        Args:
            ttl_seconds: Time-to-live in seconds (default: 1 hour)
        """
        self.ttl_seconds = ttl_seconds
    
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """Check if entry has expired"""
        if entry.ttl_expires_at is None:
            # Set TTL if not set
            entry.ttl_expires_at = entry.created_at + timedelta(seconds=self.ttl_seconds)
        
        return datetime.now() > entry.ttl_expires_at
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select expired entries"""
        expired = [
            key for key, entry in entries.items()
            if self.should_evict(entry)
        ]
        return expired[:count]


class LRUPolicy(EvictionPolicy):
    """
    Least Recently Used eviction policy.
    
    Evicts entries that haven't been accessed in the longest time.
    Good for: Workloads with temporal locality (recent items likely reused)
    """
    
    def __init__(self, max_size: int = 10000):
        """
        Initialize LRU policy.
        
        Args:
            max_size: Maximum number of entries
        """
        self.max_size = max_size
    
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """LRU doesn't evict individual entries, only when cache is full"""
        return False
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select least recently used entries"""
        # Sort by last accessed time
        sorted_entries = sorted(
            entries.items(),
            key=lambda x: x[1].last_accessed
        )
        
        return [key for key, _ in sorted_entries[:count]]


class LFUPolicy(EvictionPolicy):
    """
    Least Frequently Used eviction policy.
    
    Evicts entries with the lowest access count.
    Good for: Workloads where popular items should stay cached
    """
    
    def __init__(self, max_size: int = 10000):
        """
        Initialize LFU policy.
        
        Args:
            max_size: Maximum number of entries
        """
        self.max_size = max_size
    
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """LFU doesn't evict individual entries"""
        return False
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select least frequently used entries"""
        # Sort by access count
        sorted_entries = sorted(
            entries.items(),
            key=lambda x: x[1].access_count
        )
        
        return [key for key, _ in sorted_entries[:count]]


class SizeLimitPolicy(EvictionPolicy):
    """
    Size-based eviction policy.
    
    Evicts entries when cache exceeds size limit.
    Uses LRU as the eviction strategy.
    """
    
    def __init__(self, max_size: int = 10000, eviction_strategy: str = "lru"):
        """
        Initialize size limit policy.
        
        Args:
            max_size: Maximum number of entries
            eviction_strategy: Strategy when limit reached ("lru", "lfu", "random")
        """
        self.max_size = max_size
        self.eviction_strategy = eviction_strategy
        
        # Delegate to appropriate policy
        if eviction_strategy == "lru":
            self.delegate = LRUPolicy(max_size)
        elif eviction_strategy == "lfu":
            self.delegate = LFUPolicy(max_size)
        else:
            self.delegate = RandomPolicy()
    
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """Delegate to sub-policy"""
        return self.delegate.should_evict(entry)
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select victims using delegation"""
        return self.delegate.select_victims(entries, count)
    
    def needs_eviction(self, current_size: int) -> bool:
        """Check if eviction is needed"""
        return current_size >= self.max_size


class RandomPolicy(EvictionPolicy):
    """
    Random eviction policy.
    
    Evicts random entries. Simple but not optimal.
    Good for: Testing or when no access pattern is known
    """
    
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """Random doesn't evict individual entries"""
        return False
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select random entries"""
        import random
        keys = list(entries.keys())
        return random.sample(keys, min(count, len(keys)))


class AdaptivePolicy(EvictionPolicy):
    """
    Adaptive eviction policy.
    
    Combines TTL, LRU, and access frequency for intelligent eviction:
    - Expired entries evicted first
    - Then infrequently accessed old entries
    - Protects recently accessed and frequently used entries
    """
    
    def __init__(
        self,
        ttl_seconds: int = 3600,
        max_size: int = 10000,
        frequency_weight: float = 0.3,
        recency_weight: float = 0.7
    ):
        """
        Initialize adaptive policy.
        
        Args:
            ttl_seconds: Time-to-live
            max_size: Maximum cache size
            frequency_weight: Weight for access frequency (0-1)
            recency_weight: Weight for recency (0-1)
        """
        self.ttl_seconds = ttl_seconds
        self.max_size = max_size
        self.frequency_weight = frequency_weight
        self.recency_weight = recency_weight
    
    def should_evict(self, entry: 'CacheEntry') -> bool:
        """Check if entry has expired"""
        if entry.ttl_expires_at is None:
            entry.ttl_expires_at = entry.created_at + timedelta(seconds=self.ttl_seconds)
        
        return datetime.now() > entry.ttl_expires_at
    
    def _calculate_score(self, entry: 'CacheEntry') -> float:
        """
        Calculate eviction score (lower = more likely to evict).
        
        Score combines:
        - Recency: How recently accessed
        - Frequency: How often accessed
        """
        # Recency score (0-1, higher = more recent)
        age_seconds = (datetime.now() - entry.last_accessed).total_seconds()
        max_age = self.ttl_seconds
        recency_score = max(0, 1 - (age_seconds / max_age))
        
        # Frequency score (normalized by max access count)
        # This is approximate - in practice, track max_access_count
        frequency_score = min(1.0, entry.access_count / 100)
        
        # Combined score
        score = (
            self.recency_weight * recency_score +
            self.frequency_weight * frequency_score
        )
        
        return score
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select entries with lowest scores"""
        # First, evict expired entries
        expired = [
            key for key, entry in entries.items()
            if self.should_evict(entry)
        ]
        
        if len(expired) >= count:
            return expired[:count]
        
        # Then, evict by score
        scored_entries = [
            (key, self._calculate_score(entry))
            for key, entry in entries.items()
            if key not in expired
        ]
        
        # Sort by score (ascending - lowest first)
        scored_entries.sort(key=lambda x: x[1])
        
        # Combine expired + low-score entries
        victims = expired + [key for key, _ in scored_entries[:count - len(expired)]]
        
        return victims[:count]


class TTLWithExtensionPolicy(TTLPolicy):
    """
    TTL policy that extends lifetime on access.
    
    Each time an entry is accessed, its TTL is refreshed.
    Good for: Keeping active entries alive
    """
    
    def __init__(
        self,
        ttl_seconds: int = 3600,
        max_extensions: int = 10
    ):
        """
        Initialize TTL with extension.
        
        Args:
            ttl_seconds: Initial TTL
            max_extensions: Maximum number of extensions allowed
        """
        super().__init__(ttl_seconds)
        self.max_extensions = max_extensions
        self.extension_count: Dict[str, int] = {}
    
    def extend_ttl(self, entry: 'CacheEntry', cache_key: str):
        """Extend TTL on access"""
        if cache_key not in self.extension_count:
            self.extension_count[cache_key] = 0
        
        if self.extension_count[cache_key] < self.max_extensions:
            entry.ttl_expires_at = datetime.now() + timedelta(seconds=self.ttl_seconds)
            self.extension_count[cache_key] += 1
    
    def select_victims(
        self,
        entries: Dict[str, 'CacheEntry'],
        count: int
    ) -> List[str]:
        """Select expired entries and clean up extension counts"""
        victims = super().select_victims(entries, count)
        
        # Clean up extension counts for evicted entries
        for key in victims:
            if key in self.extension_count:
                del self.extension_count[key]
        
        return victims
