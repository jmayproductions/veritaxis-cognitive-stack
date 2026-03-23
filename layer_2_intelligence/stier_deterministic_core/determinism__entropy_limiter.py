# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Entropy Limiter
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class EntropySource(str, Enum):
    """Known entropy sources."""
    RANDOM = "random"
    TIMESTAMP = "timestamp"
    UUID = "uuid"
    NETWORK = "network"
    FILESYSTEM = "filesystem"
    HARDWARE = "hardware"
    ENVIRONMENT = "environment"


@dataclass
class EntropyViolation:
    """Record of entropy source access."""
    violation_id: str
    source: EntropySource
    component: str
    timestamp: datetime
    blocked: bool
    details: str = ""


class EntropyLimiter:
    """
    Limits and tracks entropy sources for determinism.
    
    Controls:
    - Random number access
    - Timestamp usage
    - UUID generation
    - External data sources
    """
    
    def __init__(self, strict: bool = True):
        self._strict = strict
        self._blocked_sources: set[EntropySource] = set()
        self._violations: List[EntropyViolation] = []
        self._overrides: Dict[EntropySource, Callable] = {}
        self._fixed_timestamp: Optional[datetime] = None
        self._fixed_uuid: Optional[str] = None
    
    def block_source(self, source: EntropySource) -> None:
        """Block an entropy source."""
        self._blocked_sources.add(source)
    
    def unblock_source(self, source: EntropySource) -> None:
        """Unblock an entropy source."""
        self._blocked_sources.discard(source)
    
    def is_blocked(self, source: EntropySource) -> bool:
        """Check if source is blocked."""
        return source in self._blocked_sources
    
    def set_override(
        self,
        source: EntropySource,
        override: Callable[[], Any],
    ) -> None:
        """Set an override for an entropy source."""
        self._overrides[source] = override
    
    def check_access(
        self,
        source: EntropySource,
        component: str = "unknown",
    ) -> tuple[bool, Any]:
        """
        Check if access to entropy source is allowed.
        
        Returns:
            Tuple of (allowed, override_value or None)
        """
        if source in self._blocked_sources:
            violation = EntropyViolation(
                violation_id=str(uuid.uuid4()),
                source=source,
                component=component,
                timestamp=datetime.now(),
                blocked=True,
                details=f"Access blocked in strict mode",
            )
            self._violations.append(violation)
            
            if self._strict:
                return False, None
        
        # Check for override
        if source in self._overrides:
            return True, self._overrides[source]()
        
        return True, None
    
    def set_fixed_timestamp(self, timestamp: datetime) -> None:
        """Set a fixed timestamp for determinism."""
        self._fixed_timestamp = timestamp
        self.set_override(
            EntropySource.TIMESTAMP,
            lambda: self._fixed_timestamp,
        )
    
    def get_timestamp(self, component: str = "unknown") -> datetime:
        """Get a timestamp (fixed or current)."""
        allowed, override = self.check_access(EntropySource.TIMESTAMP, component)
        
        if override is not None:
            return override
        
        if self._fixed_timestamp:
            return self._fixed_timestamp
        
        return datetime.now()
    
    def set_fixed_uuid(self, uuid_str: str) -> None:
        """Set a fixed UUID for determinism."""
        self._fixed_uuid = uuid_str
    
    def get_uuid(self, component: str = "unknown") -> str:
        """Get a UUID (fixed or new)."""
        allowed, override = self.check_access(EntropySource.UUID, component)
        
        if override is not None:
            return override
        
        if self._fixed_uuid:
            return self._fixed_uuid
        
        return str(uuid.uuid4())
    
    def enable_strict_mode(self) -> None:
        """Enable strict mode (block all entropy by default)."""
        self._strict = True
        for source in EntropySource:
            self.block_source(source)
    
    def disable_strict_mode(self) -> None:
        """Disable strict mode."""
        self._strict = False
        self._blocked_sources.clear()
    
    def get_violations(
        self,
        source: Optional[EntropySource] = None,
        limit: int = 100,
    ) -> List[EntropyViolation]:
        """Get entropy violations."""
        violations = self._violations
        
        if source:
            violations = [v for v in violations if v.source == source]
        
        return violations[-limit:]
    
    def clear_violations(self) -> None:
        """Clear violation history."""
        self._violations.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics."""
        source_counts = {}
        for v in self._violations:
            s = v.source.value
            source_counts[s] = source_counts.get(s, 0) + 1
        
        return {
            "strict_mode": self._strict,
            "blocked_sources": [s.value for s in self._blocked_sources],
            "total_violations": len(self._violations),
            "violations_by_source": source_counts,
            "overrides_set": len(self._overrides),
        }
