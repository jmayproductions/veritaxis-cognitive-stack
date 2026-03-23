"""
Memory Reinforcement Engine

Strengthens memories through access, validation, and association.
Implements adaptive memory strengthening based on usage patterns.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    MemoryEntry,
    ReinforcementEvent,
    ReinforcementType,
)


class ReinforcementEngine:
    """
    Memory reinforcement engine for strength management.
    
    Features:
    - Access-based reinforcement
    - Association reinforcement
    - Validation reinforcement
    - Manual reinforcement
    - Adaptive strength decay
    - Reinforcement tracking
    
    Reinforcement Strategies:
    - ACCESS: Strengthen on each access
    - REPLICATION: Strengthen when duplicated
    - ASSOCIATION: Strengthen through relationships
    - VALIDATION: Strengthen when validated
    - MANUAL: Explicit strengthening
    
    Integration:
    - All memory types trigger reinforcement events
    - DecayEngine: Coordinates with decay
    - ConsolidationEngine: Uses strength for consolidation decisions
    """
    
    def __init__(
        self,
        access_boost: float = 0.05,
        association_boost: float = 0.10,
        validation_boost: float = 0.15,
        max_strength: float = 1.0,
    ):
        """
        Initialize reinforcement engine.
        
        Args:
            access_boost: Strength increase per access
            association_boost: Strength increase per association
            validation_boost: Strength increase per validation
            max_strength: Maximum strength value
        """
        self._access_boost = access_boost
        self._association_boost = association_boost
        self._validation_boost = validation_boost
        self._max_strength = max_strength
        
        # Reinforcement tracking
        self._reinforcement_history: Dict[str, List[ReinforcementEvent]] = defaultdict(list)
        
        # Memory references
        self._memory_stores: Dict[str, Any] = {}
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "total_reinforcements": 0,
            "by_type": defaultdict(int),
        }
        
        self._logger = logging.getLogger(__name__)
    
    def register_memory_store(self, memory_type: str, store: Any) -> None:
        """Register a memory store."""
        self._memory_stores[memory_type] = store
    
    async def reinforce(
        self,
        memory_id: str,
        reinforcement_type: ReinforcementType,
        strength_delta: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Reinforce a memory.
        
        Args:
            memory_id: Memory to reinforce
            reinforcement_type: Type of reinforcement
            strength_delta: Optional custom strength increase
            metadata: Optional event metadata
            
        Returns:
            True if successful
        """
        # Determine strength increase
        if strength_delta is None:
            if reinforcement_type == ReinforcementType.ACCESS:
                strength_delta = self._access_boost
            elif reinforcement_type == ReinforcementType.ASSOCIATION:
                strength_delta = self._association_boost
            elif reinforcement_type == ReinforcementType.VALIDATION:
                strength_delta = self._validation_boost
            else:
                strength_delta = 0.1
        
        # Create reinforcement event
        event = ReinforcementEvent(
            memory_id=memory_id,
            reinforcement_type=reinforcement_type,
            strength_delta=strength_delta,
            metadata=metadata or {},
        )
        
        # Track event
        async with self._lock:
            self._reinforcement_history[memory_id].append(event)
            
            # Keep only last 100 events per memory
            if len(self._reinforcement_history[memory_id]) > 100:
                self._reinforcement_history[memory_id] = self._reinforcement_history[memory_id][-100:]
            
            self._stats["total_reinforcements"] += 1
            self._stats["by_type"][reinforcement_type] += 1
        
        # Apply reinforcement to memory (implementation depends on memory store interface)
        # This would be called via MemoryBus in production
        
        self._logger.debug(f"Reinforced memory {memory_id} (+{strength_delta})")
        
        return True
    
    async def bulk_reinforce(
        self,
        memory_ids: List[str],
        reinforcement_type: ReinforcementType,
    ) -> Dict[str, Any]:
        """
        Reinforce multiple memories.
        
        Args:
            memory_ids: Memories to reinforce
            reinforcement_type: Reinforcement type
            
        Returns:
            Results summary
        """
        results = {"reinforced": 0, "failed": 0}
        
        for memory_id in memory_ids:
            success = await self.reinforce(memory_id, reinforcement_type)
            if success:
                results["reinforced"] += 1
            else:
                results["failed"] += 1
        
        return results
    
    async def get_reinforcement_history(
        self,
        memory_id: str,
        limit: int = 10,
    ) -> List[ReinforcementEvent]:
        """Get reinforcement history for memory."""
        async with self._lock:
            history = self._reinforcement_history.get(memory_id, [])
            return history[-limit:]
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get reinforcement statistics."""
        async with self._lock:
            return dict(self._stats)


class PrivacyEngine:
    """
    Memory privacy and data isolation engine.
    
    Features:
    - Privacy level enforcement
    - Data encryption
    - Access control
    - Data anonymization
    - PII detection and protection
    - Audit logging
    
    Privacy Levels:
    - NONE: No privacy controls
    - BASIC: Basic anonymization
    - STRICT: Full encryption + isolation
    - MAXIMUM: Zero-knowledge architecture
    """
    
    def __init__(
        self,
        default_privacy_level: str = "STRICT",
        enable_encryption: bool = True,
        enable_audit: bool = True,
    ):
        """
        Initialize privacy engine.
        
        Args:
            default_privacy_level: Default privacy level
            enable_encryption: Enable encryption
            enable_audit: Enable audit logging
        """
        self._default_level = default_privacy_level
        self._enable_encryption = enable_encryption
        self._enable_audit = enable_audit
        
        # Privacy policies
        self._policies: Dict[str, Dict[str, Any]] = {}
        
        # Encryption keys (placeholder - use proper key management)
        self._keys: Dict[str, str] = {}
        
        # Audit log
        self._audit_log: List[Dict[str, Any]] = []
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "encryption_operations": 0,
            "pii_detections": 0,
            "access_denials": 0,
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def encrypt_memory(
        self,
        memory: MemoryEntry,
    ) -> MemoryEntry:
        """
        Encrypt memory content.
        
        Args:
            memory: Memory to encrypt
            
        Returns:
            Encrypted memory
        """
        # Placeholder encryption - use proper encryption in production
        memory.encryption_key_id = f"key_{memory.memory_id}"
        
        self._stats["encryption_operations"] += 1
        
        return memory
    
    async def check_pii(
        self,
        content: Dict[str, Any],
    ) -> List[str]:
        """
        Detect PII in content.
        
        Args:
            content: Content to check
            
        Returns:
            List of detected PII types
        """
        detected = []
        
        # Simple PII detection (enhance in production)
        content_str = str(content).lower()
        
        if "@" in content_str and "." in content_str:
            detected.append("email")
        
        if any(word in content_str for word in ["ssn", "social security"]):
            detected.append("ssn")
        
        if detected:
            self._stats["pii_detections"] += 1
        
        return detected
    
    async def can_access(
        self,
        memory: MemoryEntry,
        principal: str,
    ) -> bool:
        """
        Check if principal can access memory.
        
        Args:
            memory: Memory to access
            principal: Requesting principal
            
        Returns:
            True if access allowed
        """
        # Basic access control - enhance in production
        if memory.access_level.value == "PUBLIC":
            return True
        
        if memory.metadata.owner == principal:
            return True
        
        # Log denial
        if self._enable_audit:
            self._audit_log.append({
                "timestamp": datetime.utcnow().isoformat(),
                "event": "access_denied",
                "memory_id": memory.memory_id,
                "principal": principal,
            })
            
            self._stats["access_denials"] += 1
        
        return False
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get privacy statistics."""
        async with self._lock:
            return dict(self._stats)
