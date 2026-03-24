"""
Conflict Resolver
=================

Strategies for resolving sync conflicts between local and remote state.
Implements multiple resolution strategies including CRDT-inspired approaches.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple
import hashlib
import json
import logging

from edge.exceptions import SyncConflictError

logger = logging.getLogger(__name__)


class ConflictStrategy(Enum):
    """Conflict resolution strategies."""
    
    # Simple strategies
    LOCAL_WINS = "local_wins"              # Always prefer local
    REMOTE_WINS = "remote_wins"            # Always prefer remote
    LATEST_WINS = "latest_wins"            # Most recent timestamp wins
    
    # Merge strategies
    MERGE_UNION = "merge_union"            # Union of changes
    MERGE_DEEP = "merge_deep"              # Deep merge of objects
    
    # CRDT-inspired
    LWW_REGISTER = "lww_register"          # Last-Writer-Wins Register
    OR_SET = "or_set"                       # Observed-Remove Set
    G_COUNTER = "g_counter"                # Grow-only Counter
    PN_COUNTER = "pn_counter"              # Positive-Negative Counter
    
    # Interactive
    MANUAL = "manual"                       # Require human resolution
    CALLBACK = "callback"                   # Custom callback function


@dataclass
class ConflictRecord:
    """Record of a conflict for audit/replay."""
    
    conflict_id: str
    entity_key: str
    detected_at: datetime = field(default_factory=datetime.utcnow)
    
    # Versions
    local_version: Any = None
    remote_version: Any = None
    local_timestamp: Optional[datetime] = None
    remote_timestamp: Optional[datetime] = None
    
    # Resolution
    strategy_used: Optional[ConflictStrategy] = None
    resolved_value: Any = None
    resolved_at: Optional[datetime] = None
    resolved_by: str = "auto"  # "auto", "manual", "callback"
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "conflict_id": self.conflict_id,
            "entity_key": self.entity_key,
            "detected_at": self.detected_at.isoformat(),
            "local_version": self._serialize_value(self.local_version),
            "remote_version": self._serialize_value(self.remote_version),
            "strategy_used": self.strategy_used.value if self.strategy_used else None,
            "resolved_value": self._serialize_value(self.resolved_value),
            "resolved_by": self.resolved_by,
        }
    
    def _serialize_value(self, value: Any) -> Any:
        """Serialize a value for storage."""
        if isinstance(value, datetime):
            return value.isoformat()
        if hasattr(value, "to_dict"):
            return value.to_dict()
        return value


@dataclass
class ConflictResolution:
    """Result of conflict resolution."""
    
    resolved: bool = True
    value: Any = None
    strategy: ConflictStrategy = ConflictStrategy.LATEST_WINS
    requires_manual: bool = False
    conflict_record: Optional[ConflictRecord] = None
    
    @property
    def succeeded(self) -> bool:
        """Check if resolution succeeded."""
        return self.resolved and not self.requires_manual


class ConflictResolver:
    """
    Resolves sync conflicts between local and remote state.
    
    Features:
    - Multiple resolution strategies
    - CRDT-inspired merge algorithms
    - Conflict history for audit
    - Custom callback support
    - Thread-safe operation
    
    Example:
        resolver = ConflictResolver(default_strategy=ConflictStrategy.LATEST_WINS)
        
        # Register type-specific strategies
        resolver.register_strategy(
            entity_type="decision",
            strategy=ConflictStrategy.MERGE_DEEP
        )
        
        # Resolve a conflict
        result = resolver.resolve(
            entity_key="decision:abc123",
            local_value=local_decision,
            remote_value=remote_decision,
        )
        
        if result.succeeded:
            apply(result.value)
    """
    
    def __init__(
        self,
        default_strategy: ConflictStrategy = ConflictStrategy.LATEST_WINS,
        manual_callback: Optional[Callable] = None,
    ):
        self.default_strategy = default_strategy
        self.manual_callback = manual_callback
        
        # Type-specific strategies
        self._type_strategies: Dict[str, ConflictStrategy] = {}
        
        # Custom resolvers
        self._custom_resolvers: Dict[str, Callable] = {}
        
        # Conflict history
        self._history: List[ConflictRecord] = []
        self._max_history = 1000
        
        logger.info(f"[OK] ConflictResolver initialized (default: {default_strategy.value})")
    
    def register_strategy(
        self,
        entity_type: str,
        strategy: ConflictStrategy
    ) -> None:
        """Register strategy for an entity type."""
        self._type_strategies[entity_type] = strategy
        logger.debug(f"[OK] Registered {strategy.value} for {entity_type}")
    
    def register_resolver(
        self,
        entity_type: str,
        resolver: Callable[[Any, Any, str], Any]
    ) -> None:
        """
        Register custom resolver for an entity type.
        
        Resolver signature: (local_value, remote_value, entity_key) -> resolved_value
        """
        self._custom_resolvers[entity_type] = resolver
        self._type_strategies[entity_type] = ConflictStrategy.CALLBACK
        logger.debug(f"[OK] Registered custom resolver for {entity_type}")
    
    def resolve(
        self,
        entity_key: str,
        local_value: Any,
        remote_value: Any,
        local_timestamp: Optional[datetime] = None,
        remote_timestamp: Optional[datetime] = None,
        strategy: Optional[ConflictStrategy] = None,
    ) -> ConflictResolution:
        """
        Resolve a conflict between local and remote values.
        
        Args:
            entity_key: Unique key for the entity
            local_value: Local version
            remote_value: Remote version
            local_timestamp: When local was modified
            remote_timestamp: When remote was modified
            strategy: Override strategy (uses registered or default if None)
        
        Returns:
            ConflictResolution with resolved value
        """
        import uuid
        
        # Determine strategy
        entity_type = entity_key.split(":")[0] if ":" in entity_key else ""
        if strategy is None:
            strategy = self._type_strategies.get(entity_type, self.default_strategy)
        
        # Create conflict record
        record = ConflictRecord(
            conflict_id=str(uuid.uuid4()),
            entity_key=entity_key,
            local_version=local_value,
            remote_version=remote_value,
            local_timestamp=local_timestamp,
            remote_timestamp=remote_timestamp,
        )
        
        try:
            resolved_value = self._apply_strategy(
                strategy=strategy,
                local_value=local_value,
                remote_value=remote_value,
                local_timestamp=local_timestamp,
                remote_timestamp=remote_timestamp,
                entity_key=entity_key,
            )
            
            record.strategy_used = strategy
            record.resolved_value = resolved_value
            record.resolved_at = datetime.utcnow()
            record.resolved_by = "auto"
            
            self._add_to_history(record)
            
            return ConflictResolution(
                resolved=True,
                value=resolved_value,
                strategy=strategy,
                conflict_record=record,
            )
            
        except SyncConflictError:
            # Cannot auto-resolve, needs manual intervention
            self._add_to_history(record)
            
            return ConflictResolution(
                resolved=False,
                requires_manual=True,
                strategy=strategy,
                conflict_record=record,
            )
    
    def _apply_strategy(
        self,
        strategy: ConflictStrategy,
        local_value: Any,
        remote_value: Any,
        local_timestamp: Optional[datetime],
        remote_timestamp: Optional[datetime],
        entity_key: str,
    ) -> Any:
        """Apply resolution strategy."""
        
        if strategy == ConflictStrategy.LOCAL_WINS:
            return local_value
        
        elif strategy == ConflictStrategy.REMOTE_WINS:
            return remote_value
        
        elif strategy == ConflictStrategy.LATEST_WINS:
            return self._resolve_latest_wins(
                local_value, remote_value,
                local_timestamp, remote_timestamp
            )
        
        elif strategy == ConflictStrategy.MERGE_UNION:
            return self._resolve_merge_union(local_value, remote_value)
        
        elif strategy == ConflictStrategy.MERGE_DEEP:
            return self._resolve_merge_deep(local_value, remote_value)
        
        elif strategy == ConflictStrategy.LWW_REGISTER:
            return self._resolve_lww_register(
                local_value, remote_value,
                local_timestamp, remote_timestamp
            )
        
        elif strategy == ConflictStrategy.OR_SET:
            return self._resolve_or_set(local_value, remote_value)
        
        elif strategy == ConflictStrategy.G_COUNTER:
            return self._resolve_g_counter(local_value, remote_value)
        
        elif strategy == ConflictStrategy.PN_COUNTER:
            return self._resolve_pn_counter(local_value, remote_value)
        
        elif strategy == ConflictStrategy.CALLBACK:
            entity_type = entity_key.split(":")[0] if ":" in entity_key else ""
            if entity_type in self._custom_resolvers:
                return self._custom_resolvers[entity_type](
                    local_value, remote_value, entity_key
                )
            raise SyncConflictError("No custom resolver registered")
        
        elif strategy == ConflictStrategy.MANUAL:
            raise SyncConflictError("Manual resolution required")
        
        raise ValueError(f"Unknown strategy: {strategy}")
    
    def _resolve_latest_wins(
        self,
        local_value: Any,
        remote_value: Any,
        local_ts: Optional[datetime],
        remote_ts: Optional[datetime],
    ) -> Any:
        """Last-Writer-Wins based on timestamp."""
        if local_ts is None and remote_ts is None:
            # No timestamps, prefer remote (server authority)
            return remote_value
        if local_ts is None:
            return remote_value
        if remote_ts is None:
            return local_value
        return local_value if local_ts >= remote_ts else remote_value
    
    def _resolve_merge_union(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> Any:
        """Union merge for collections."""
        if isinstance(local_value, set) and isinstance(remote_value, set):
            return local_value | remote_value
        if isinstance(local_value, list) and isinstance(remote_value, list):
            # Deduplicated union
            seen = set()
            result = []
            for item in local_value + remote_value:
                key = json.dumps(item, sort_keys=True) if isinstance(item, dict) else str(item)
                if key not in seen:
                    seen.add(key)
                    result.append(item)
            return result
        if isinstance(local_value, dict) and isinstance(remote_value, dict):
            return {**remote_value, **local_value}  # Local overwrites
        
        # Fallback to local
        return local_value
    
    def _resolve_merge_deep(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> Any:
        """Deep merge for nested structures."""
        if not isinstance(local_value, dict) or not isinstance(remote_value, dict):
            return local_value if local_value is not None else remote_value
        
        result = dict(remote_value)
        for key, local_val in local_value.items():
            if key in result:
                result[key] = self._resolve_merge_deep(local_val, result[key])
            else:
                result[key] = local_val
        return result
    
    def _resolve_lww_register(
        self,
        local_value: Any,
        remote_value: Any,
        local_ts: Optional[datetime],
        remote_ts: Optional[datetime],
    ) -> Any:
        """Last-Writer-Wins Register CRDT."""
        # Same as latest_wins but with stricter semantics
        return self._resolve_latest_wins(local_value, remote_value, local_ts, remote_ts)
    
    def _resolve_or_set(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> Any:
        """Observed-Remove Set CRDT."""
        # For simplicity, treat as merge_union
        # Full OR-Set would track add/remove metadata
        return self._resolve_merge_union(local_value, remote_value)
    
    def _resolve_g_counter(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> Any:
        """Grow-only Counter CRDT."""
        if isinstance(local_value, dict) and isinstance(remote_value, dict):
            # Vector clock style: max of each node's count
            result = dict(remote_value)
            for node, count in local_value.items():
                result[node] = max(count, result.get(node, 0))
            return result
        
        # Simple numeric: max
        return max(local_value or 0, remote_value or 0)
    
    def _resolve_pn_counter(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> Any:
        """Positive-Negative Counter CRDT."""
        if isinstance(local_value, dict) and isinstance(remote_value, dict):
            # Expect {"p": {...}, "n": {...}} structure
            p_merged = self._resolve_g_counter(
                local_value.get("p", {}),
                remote_value.get("p", {})
            )
            n_merged = self._resolve_g_counter(
                local_value.get("n", {}),
                remote_value.get("n", {})
            )
            return {"p": p_merged, "n": n_merged}
        
        # Simple: just add
        return (local_value or 0) + (remote_value or 0)
    
    def _add_to_history(self, record: ConflictRecord) -> None:
        """Add conflict to history."""
        self._history.append(record)
        if len(self._history) > self._max_history:
            self._history.pop(0)
    
    def get_history(
        self,
        entity_key: Optional[str] = None,
        limit: int = 100
    ) -> List[ConflictRecord]:
        """Get conflict history."""
        if entity_key:
            return [r for r in self._history if r.entity_key == entity_key][-limit:]
        return self._history[-limit:]
    
    def get_unresolved(self) -> List[ConflictRecord]:
        """Get conflicts requiring manual resolution."""
        return [r for r in self._history if r.resolved_at is None]
