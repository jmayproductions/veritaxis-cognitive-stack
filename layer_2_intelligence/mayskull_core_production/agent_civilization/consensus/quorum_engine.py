# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Quorum Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class QuorumStatus(str, Enum):
    """Status of quorum."""
    NOT_MET = "not_met"
    MET = "met"
    EXCEEDED = "exceeded"
    LOST = "lost"


class QuorumType(str, Enum):
    """Types of quorum requirements."""
    ABSOLUTE = "absolute"
    PERCENTAGE = "percentage"
    WEIGHTED = "weighted"
    HIERARCHICAL = "hierarchical"


@dataclass
class Quorum:
    """A quorum requirement."""
    quorum_id: str
    name: str
    quorum_type: QuorumType
    threshold: float
    eligible_members: Set[str]
    present_members: Set[str] = field(default_factory=set)
    status: QuorumStatus = QuorumStatus.NOT_MET
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class QuorumEvent:
    """A quorum-related event."""
    event_id: str
    quorum_id: str
    event_type: str
    member_id: Optional[str]
    old_status: QuorumStatus
    new_status: QuorumStatus
    occurred_at: datetime = field(default_factory=datetime.now)


class QuorumEngine:
    """
    Quorum management engine.
    
    Provides:
    - Quorum tracking
    - Presence management
    - Status calculation
    """
    
    def __init__(self):
        self._quorums: Dict[str, Quorum] = {}
        self._member_weights: Dict[str, float] = {}
        self._hierarchy_levels: Dict[str, int] = {}
        self._events: List[QuorumEvent] = []
    
    def set_member_weight(self, member_id: str, weight: float) -> None:
        """Set weight for a member."""
        self._member_weights[member_id] = weight
    
    def set_hierarchy_level(self, member_id: str, level: int) -> None:
        """Set hierarchy level for a member."""
        self._hierarchy_levels[member_id] = level
    
    def create_quorum(
        self,
        name: str,
        eligible_members: List[str],
        threshold: float,
        quorum_type: QuorumType = QuorumType.PERCENTAGE,
    ) -> Quorum:
        """Create a quorum requirement."""
        quorum = Quorum(
            quorum_id=str(uuid.uuid4()),
            name=name,
            quorum_type=quorum_type,
            threshold=threshold,
            eligible_members=set(eligible_members),
        )
        
        self._quorums[quorum.quorum_id] = quorum
        return quorum
    
    def mark_present(self, quorum_id: str, member_id: str) -> Optional[QuorumStatus]:
        """Mark a member as present."""
        if quorum_id not in self._quorums:
            return None
        
        quorum = self._quorums[quorum_id]
        
        if member_id not in quorum.eligible_members:
            return None
        
        old_status = quorum.status
        quorum.present_members.add(member_id)
        
        new_status = self._calculate_status(quorum)
        quorum.status = new_status
        
        if old_status != new_status:
            self._record_event(quorum_id, "presence", member_id, old_status, new_status)
        
        return new_status
    
    def mark_absent(self, quorum_id: str, member_id: str) -> Optional[QuorumStatus]:
        """Mark a member as absent."""
        if quorum_id not in self._quorums:
            return None
        
        quorum = self._quorums[quorum_id]
        old_status = quorum.status
        
        quorum.present_members.discard(member_id)
        
        new_status = self._calculate_status(quorum)
        
        # Track if quorum was lost
        if old_status in (QuorumStatus.MET, QuorumStatus.EXCEEDED) and new_status == QuorumStatus.NOT_MET:
            new_status = QuorumStatus.LOST
        
        quorum.status = new_status
        
        if old_status != new_status:
            self._record_event(quorum_id, "absence", member_id, old_status, new_status)
        
        return new_status
    
    def _calculate_status(self, quorum: Quorum) -> QuorumStatus:
        """Calculate quorum status."""
        if quorum.quorum_type == QuorumType.ABSOLUTE:
            return self._calculate_absolute(quorum)
        elif quorum.quorum_type == QuorumType.PERCENTAGE:
            return self._calculate_percentage(quorum)
        elif quorum.quorum_type == QuorumType.WEIGHTED:
            return self._calculate_weighted(quorum)
        elif quorum.quorum_type == QuorumType.HIERARCHICAL:
            return self._calculate_hierarchical(quorum)
        return QuorumStatus.NOT_MET
    
    def _calculate_absolute(self, quorum: Quorum) -> QuorumStatus:
        """Calculate absolute quorum."""
        present = len(quorum.present_members)
        
        if present >= quorum.threshold:
            if present > quorum.threshold:
                return QuorumStatus.EXCEEDED
            return QuorumStatus.MET
        return QuorumStatus.NOT_MET
    
    def _calculate_percentage(self, quorum: Quorum) -> QuorumStatus:
        """Calculate percentage quorum."""
        if not quorum.eligible_members:
            return QuorumStatus.NOT_MET
        
        percentage = len(quorum.present_members) / len(quorum.eligible_members)
        
        if percentage >= quorum.threshold:
            if percentage > quorum.threshold:
                return QuorumStatus.EXCEEDED
            return QuorumStatus.MET
        return QuorumStatus.NOT_MET
    
    def _calculate_weighted(self, quorum: Quorum) -> QuorumStatus:
        """Calculate weighted quorum."""
        present_weight = sum(
            self._member_weights.get(m, 1.0)
            for m in quorum.present_members
        )
        
        total_weight = sum(
            self._member_weights.get(m, 1.0)
            for m in quorum.eligible_members
        )
        
        if total_weight == 0:
            return QuorumStatus.NOT_MET
        
        percentage = present_weight / total_weight
        
        if percentage >= quorum.threshold:
            return QuorumStatus.MET
        return QuorumStatus.NOT_MET
    
    def _calculate_hierarchical(self, quorum: Quorum) -> QuorumStatus:
        """Calculate hierarchical quorum (requires senior members)."""
        # Get present members by level
        levels_present = {}
        for member in quorum.present_members:
            level = self._hierarchy_levels.get(member, 0)
            levels_present[level] = levels_present.get(level, 0) + 1
        
        # Check if top level is present
        top_level = max(self._hierarchy_levels.values()) if self._hierarchy_levels else 0
        
        if levels_present.get(top_level, 0) >= 1:
            return QuorumStatus.MET
        return QuorumStatus.NOT_MET
    
    def _record_event(
        self,
        quorum_id: str,
        event_type: str,
        member_id: Optional[str],
        old_status: QuorumStatus,
        new_status: QuorumStatus,
    ) -> None:
        """Record a quorum event."""
        event = QuorumEvent(
            event_id=str(uuid.uuid4()),
            quorum_id=quorum_id,
            event_type=event_type,
            member_id=member_id,
            old_status=old_status,
            new_status=new_status,
        )
        self._events.append(event)
    
    def check_quorum(self, quorum_id: str) -> Optional[QuorumStatus]:
        """Check current quorum status."""
        if quorum_id not in self._quorums:
            return None
        return self._quorums[quorum_id].status
    
    def is_met(self, quorum_id: str) -> bool:
        """Check if quorum is met."""
        status = self.check_quorum(quorum_id)
        return status in (QuorumStatus.MET, QuorumStatus.EXCEEDED)
    
    def get_present_count(self, quorum_id: str) -> int:
        """Get count of present members."""
        if quorum_id not in self._quorums:
            return 0
        return len(self._quorums[quorum_id].present_members)
    
    def get_missing_for_quorum(self, quorum_id: str) -> int:
        """Get number needed for quorum."""
        if quorum_id not in self._quorums:
            return 0
        
        quorum = self._quorums[quorum_id]
        
        if quorum.quorum_type == QuorumType.ABSOLUTE:
            needed = quorum.threshold - len(quorum.present_members)
        else:
            needed_count = int(len(quorum.eligible_members) * quorum.threshold)
            needed = needed_count - len(quorum.present_members)
        
        return max(0, int(needed))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get quorum engine statistics."""
        by_status = {}
        by_type = {}
        
        for quorum in self._quorums.values():
            by_status[quorum.status.value] = by_status.get(quorum.status.value, 0) + 1
            by_type[quorum.quorum_type.value] = by_type.get(quorum.quorum_type.value, 0) + 1
        
        return {
            "total_quorums": len(self._quorums),
            "met": sum(1 for q in self._quorums.values() if self.is_met(q.quorum_id)),
            "events": len(self._events),
            "by_status": by_status,
            "by_type": by_type,
        }
