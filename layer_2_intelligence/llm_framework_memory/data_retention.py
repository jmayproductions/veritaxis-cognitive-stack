"""
Data Retention and TTL Management
=================================

Automatically manage data retention, expiration, and cleanup policies.

HARDENING (Phase 4):
- Data retention policies (MEM-007)
- TTL (Time To Live) support
- Automatic cleanup and expiration
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Callable, Any, List
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class RetentionUnit(Enum):
    """Unit for retention time."""
    SECONDS = "seconds"
    MINUTES = "minutes"
    HOURS = "hours"
    DAYS = "days"
    WEEKS = "weeks"


@dataclass
class RetentionPolicy:
    """Policy for data retention."""
    name: str
    max_age: int                           # Amount of time
    unit: RetentionUnit = RetentionUnit.HOURS
    cleanup_enabled: bool = True
    on_expiration: Optional[Callable[[Any], None]] = None
    
    def get_max_age_seconds(self) -> int:
        """Get max age in seconds."""
        multipliers = {
            RetentionUnit.SECONDS: 1,
            RetentionUnit.MINUTES: 60,
            RetentionUnit.HOURS: 3600,
            RetentionUnit.DAYS: 86400,
            RetentionUnit.WEEKS: 604800
        }
        return self.max_age * multipliers[self.unit]


@dataclass
class DataItem:
    """Item with retention tracking."""
    item_id: str
    data: Any
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    ttl_seconds: Optional[int] = None
    
    def is_expired(self, reference_time: Optional[datetime] = None) -> bool:
        """Check if item has expired.
        
        Args:
            reference_time: Time to check against (defaults to now)
        
        Returns:
            True if item is expired
        """
        if self.ttl_seconds is None:
            return False
        
        ref_time = reference_time or datetime.now()
        age = (ref_time - self.created_at).total_seconds()
        return age >= self.ttl_seconds
    
    def get_age_seconds(self) -> float:
        """Get age of item in seconds."""
        return (datetime.now() - self.created_at).total_seconds()
    
    def get_remaining_ttl_seconds(self) -> Optional[float]:
        """Get remaining TTL before expiration."""
        if self.ttl_seconds is None:
            return None
        
        age = self.get_age_seconds()
        remaining = self.ttl_seconds - age
        return max(0, remaining)


class RetentionManager:
    """Manages data retention and TTL."""
    
    def __init__(self):
        """Initialize retention manager."""
        self._items: Dict[str, DataItem] = {}
        self._policies: Dict[str, RetentionPolicy] = {}
        self._cleanup_stats = {
            "items_cleaned": 0,
            "total_cleaned_bytes": 0,
            "last_cleanup_time": None
        }
    
    def add_policy(self, policy: RetentionPolicy):
        """Add or update retention policy.
        
        Args:
            policy: RetentionPolicy to add
        """
        self._policies[policy.name] = policy
        logger.debug(f"Added retention policy: {policy.name}")
    
    def store_item(
        self,
        item_id: str,
        data: Any,
        policy_name: Optional[str] = None,
        ttl_seconds: Optional[int] = None
    ) -> DataItem:
        """Store item with retention.
        
        Args:
            item_id: Unique item identifier
            data: Data to store
            policy_name: Policy to apply (alternative to ttl_seconds)
            ttl_seconds: Direct TTL in seconds
        
        Returns:
            Stored DataItem
        """
        # Determine TTL
        if ttl_seconds is None and policy_name and policy_name in self._policies:
            ttl_seconds = self._policies[policy_name].get_max_age_seconds()
        
        item = DataItem(
            item_id=item_id,
            data=data,
            ttl_seconds=ttl_seconds
        )
        self._items[item_id] = item
        
        logger.debug(
            f"Stored item {item_id} with TTL: "
            f"{ttl_seconds}s" if ttl_seconds else "no expiration"
        )
        return item
    
    def get_item(self, item_id: str) -> Optional[DataItem]:
        """Get item, checking expiration.
        
        Args:
            item_id: Item identifier
        
        Returns:
            DataItem if exists and not expired, None otherwise
        """
        if item_id not in self._items:
            return None
        
        item = self._items[item_id]
        
        # Check expiration
        if item.is_expired():
            logger.debug(f"Item {item_id} has expired, removing")
            del self._items[item_id]
            return None
        
        return item
    
    def update_item(self, item_id: str, data: Any) -> Optional[DataItem]:
        """Update item data and timestamp.
        
        Args:
            item_id: Item identifier
            data: New data
        
        Returns:
            Updated DataItem or None if doesn't exist
        """
        item = self.get_item(item_id)
        if item is None:
            return None
        
        item.data = data
        item.updated_at = datetime.now()
        logger.debug(f"Updated item {item_id}")
        return item
    
    def cleanup_expired(self) -> Dict[str, Any]:
        """Clean up all expired items.
        
        Returns:
            Statistics about cleanup
        """
        expired_items = []
        
        for item_id, item in list(self._items.items()):
            if item.is_expired():
                expired_items.append(item_id)
                
                # Call expiration callback if defined
                for policy in self._policies.values():
                    if policy.on_expiration:
                        try:
                            policy.on_expiration(item.data)
                        except Exception as e:
                            logger.error(f"Expiration callback error: {e}")
                
                del self._items[item_id]
        
        stats = {
            "expired_count": len(expired_items),
            "remaining_count": len(self._items),
            "cleaned_ids": expired_items,
            "timestamp": datetime.now().isoformat()
        }
        
        self._cleanup_stats["items_cleaned"] += len(expired_items)
        self._cleanup_stats["last_cleanup_time"] = datetime.now()
        
        logger.info(
            f"Cleaned up {len(expired_items)} expired items. "
            f"Remaining: {len(self._items)}"
        )
        
        return stats
    
    def get_items_by_age(
        self,
        max_age_seconds: float
    ) -> List[DataItem]:
        """Get items younger than max age.
        
        Args:
            max_age_seconds: Maximum age in seconds
        
        Returns:
            List of young items
        """
        return [
            item for item in self._items.values()
            if item.get_age_seconds() <= max_age_seconds
        ]
    
    def get_items_expiring_soon(
        self,
        within_seconds: float
    ) -> List[DataItem]:
        """Get items expiring within time window.
        
        Args:
            within_seconds: Look ahead window
        
        Returns:
            List of items expiring soon
        """
        expiring = []
        for item in self._items.values():
            remaining = item.get_remaining_ttl_seconds()
            if remaining is not None and 0 < remaining < within_seconds:
                expiring.append(item)
        
        return expiring
    
    def get_stats(self) -> Dict[str, Any]:
        """Get retention statistics.
        
        Returns:
            Statistics dictionary
        """
        expiring_soon = self.get_items_expiring_soon(within_seconds=3600)
        
        return {
            "total_items": len(self._items),
            "items_with_ttl": sum(
                1 for item in self._items.values()
                if item.ttl_seconds is not None
            ),
            "expiring_soon": len(expiring_soon),
            "cleanup_stats": self._cleanup_stats,
            "policies_count": len(self._policies)
        }
    
    def clear_all(self):
        """Clear all stored items."""
        count = len(self._items)
        self._items.clear()
        logger.info(f"Cleared {count} items")
    
    def remove_item(self, item_id: str) -> bool:
        """Remove specific item.
        
        Args:
            item_id: Item to remove
        
        Returns:
            True if item was removed
        """
        if item_id in self._items:
            del self._items[item_id]
            return True
        return False


# Global retention manager
_global_manager: Optional[RetentionManager] = None


def get_retention_manager() -> RetentionManager:
    """Get or create global retention manager."""
    global _global_manager
    if _global_manager is None:
        _global_manager = RetentionManager()
    return _global_manager


# Common retention policies
POLICY_SHORT_TERM = RetentionPolicy(
    name="short_term",
    max_age=1,
    unit=RetentionUnit.HOURS
)

POLICY_STANDARD = RetentionPolicy(
    name="standard",
    max_age=24,
    unit=RetentionUnit.HOURS
)

POLICY_LONG_TERM = RetentionPolicy(
    name="long_term",
    max_age=7,
    unit=RetentionUnit.DAYS
)

POLICY_ARCHIVE = RetentionPolicy(
    name="archive",
    max_age=30,
    unit=RetentionUnit.DAYS
)
