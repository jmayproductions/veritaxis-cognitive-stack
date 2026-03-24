# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Experience Store
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple
import uuid


class ExperienceType(str, Enum):
    """Types of experiences."""
    SUCCESS = "success"
    FAILURE = "failure"
    CORRECTION = "correction"
    EXPLORATION = "exploration"
    TRANSFER = "transfer"


class ExperiencePriority(str, Enum):
    """Priority levels for experience replay."""
    CRITICAL = "critical"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


@dataclass
class Experience:
    """A stored experience."""
    experience_id: str
    experience_type: ExperienceType
    state: Dict[str, Any]
    action: Dict[str, Any]
    outcome: Dict[str, Any]
    reward: float
    priority: ExperiencePriority
    replay_count: int = 0
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExperienceBatch:
    """A batch of experiences for replay."""
    batch_id: str
    experiences: List[Experience]
    sampling_method: str
    created: datetime = field(default_factory=datetime.now)


class ExperienceStore:
    """
    Store for learning experiences.
    
    Implements:
    - Experience storage
    - Prioritized replay
    - Experience sampling
    - Memory management
    """
    
    def __init__(self, capacity: int = 10000):
        self._capacity = capacity
        self._experiences: List[Experience] = []
        self._priority_weights = {
            ExperiencePriority.CRITICAL: 4.0,
            ExperiencePriority.HIGH: 2.0,
            ExperiencePriority.NORMAL: 1.0,
            ExperiencePriority.LOW: 0.5,
        }
        self._type_index: Dict[ExperienceType, List[str]] = {}
        self._id_index: Dict[str, Experience] = {}
    
    def store(
        self,
        experience_type: ExperienceType,
        state: Dict[str, Any],
        action: Dict[str, Any],
        outcome: Dict[str, Any],
        reward: float,
        priority: ExperiencePriority = ExperiencePriority.NORMAL,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Experience:
        """Store an experience."""
        experience = Experience(
            experience_id=str(uuid.uuid4()),
            experience_type=experience_type,
            state=state,
            action=action,
            outcome=outcome,
            reward=reward,
            priority=priority,
            metadata=metadata or {},
        )
        
        # Add to store
        self._experiences.append(experience)
        self._id_index[experience.experience_id] = experience
        
        # Update type index
        if experience_type not in self._type_index:
            self._type_index[experience_type] = []
        self._type_index[experience_type].append(experience.experience_id)
        
        # Enforce capacity
        if len(self._experiences) > self._capacity:
            self._evict_oldest()
        
        return experience
    
    def _evict_oldest(self) -> None:
        """Evict oldest low-priority experiences."""
        # Sort by priority then by timestamp
        self._experiences.sort(
            key=lambda e: (
                self._priority_weights[e.priority],
                e.timestamp.timestamp(),
            )
        )
        
        # Remove lowest priority oldest
        while len(self._experiences) > self._capacity:
            removed = self._experiences.pop(0)
            del self._id_index[removed.experience_id]
            self._type_index[removed.experience_type].remove(removed.experience_id)
    
    def sample(
        self,
        batch_size: int = 32,
        prioritized: bool = True,
    ) -> ExperienceBatch:
        """Sample a batch of experiences."""
        import random
        
        if not self._experiences:
            return ExperienceBatch(
                batch_id=str(uuid.uuid4()),
                experiences=[],
                sampling_method="empty",
            )
        
        if prioritized:
            # Weighted sampling by priority
            weights = [
                self._priority_weights[e.priority]
                for e in self._experiences
            ]
            total_weight = sum(weights)
            probs = [w / total_weight for w in weights]
            
            # Sample with replacement
            indices = []
            for _ in range(min(batch_size, len(self._experiences))):
                r = random.random()
                cumulative = 0.0
                for i, prob in enumerate(probs):
                    cumulative += prob
                    if r <= cumulative:
                        indices.append(i)
                        break
            
            sampled = [self._experiences[i] for i in indices]
            method = "prioritized"
        else:
            # Uniform random sampling
            sampled = random.sample(
                self._experiences,
                min(batch_size, len(self._experiences)),
            )
            method = "uniform"
        
        # Update replay counts
        for exp in sampled:
            exp.replay_count += 1
        
        return ExperienceBatch(
            batch_id=str(uuid.uuid4()),
            experiences=sampled,
            sampling_method=method,
        )
    
    def sample_by_type(
        self,
        experience_type: ExperienceType,
        batch_size: int = 32,
    ) -> ExperienceBatch:
        """Sample experiences of a specific type."""
        import random
        
        type_ids = self._type_index.get(experience_type, [])
        
        if not type_ids:
            return ExperienceBatch(
                batch_id=str(uuid.uuid4()),
                experiences=[],
                sampling_method="type_filtered_empty",
            )
        
        sampled_ids = random.sample(type_ids, min(batch_size, len(type_ids)))
        sampled = [self._id_index[eid] for eid in sampled_ids]
        
        for exp in sampled:
            exp.replay_count += 1
        
        return ExperienceBatch(
            batch_id=str(uuid.uuid4()),
            experiences=sampled,
            sampling_method=f"type_filtered_{experience_type.value}",
        )
    
    def get_by_id(self, experience_id: str) -> Optional[Experience]:
        """Get experience by ID."""
        return self._id_index.get(experience_id)
    
    def get_recent(self, count: int = 10) -> List[Experience]:
        """Get most recent experiences."""
        return self._experiences[-count:]
    
    def get_high_reward(self, threshold: float = 0.8) -> List[Experience]:
        """Get high-reward experiences."""
        return [e for e in self._experiences if e.reward >= threshold]
    
    def get_failures(self) -> List[Experience]:
        """Get failure experiences for analysis."""
        return [
            self._id_index[eid]
            for eid in self._type_index.get(ExperienceType.FAILURE, [])
        ]
    
    def update_priority(
        self,
        experience_id: str,
        new_priority: ExperiencePriority,
    ) -> Optional[Experience]:
        """Update priority of an experience."""
        if experience_id not in self._id_index:
            return None
        
        experience = self._id_index[experience_id]
        experience.priority = new_priority
        return experience
    
    def compute_td_priority(
        self,
        experience_id: str,
        td_error: float,
    ) -> Optional[Experience]:
        """Update priority based on TD error."""
        if experience_id not in self._id_index:
            return None
        
        experience = self._id_index[experience_id]
        
        # Higher TD error = higher learning priority
        abs_td = abs(td_error)
        if abs_td > 1.0:
            new_priority = ExperiencePriority.CRITICAL
        elif abs_td > 0.5:
            new_priority = ExperiencePriority.HIGH
        elif abs_td > 0.1:
            new_priority = ExperiencePriority.NORMAL
        else:
            new_priority = ExperiencePriority.LOW
        
        experience.priority = new_priority
        return experience
    
    def clear(self) -> int:
        """Clear all experiences."""
        count = len(self._experiences)
        self._experiences.clear()
        self._id_index.clear()
        self._type_index.clear()
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get experience store statistics."""
        by_type = {}
        by_priority = {}
        total_reward = 0.0
        total_replays = 0
        
        for exp in self._experiences:
            by_type[exp.experience_type.value] = by_type.get(exp.experience_type.value, 0) + 1
            by_priority[exp.priority.value] = by_priority.get(exp.priority.value, 0) + 1
            total_reward += exp.reward
            total_replays += exp.replay_count
        
        return {
            "total_experiences": len(self._experiences),
            "capacity": self._capacity,
            "utilization": len(self._experiences) / self._capacity,
            "by_type": by_type,
            "by_priority": by_priority,
            "avg_reward": total_reward / len(self._experiences) if self._experiences else 0.0,
            "total_replays": total_replays,
        }
