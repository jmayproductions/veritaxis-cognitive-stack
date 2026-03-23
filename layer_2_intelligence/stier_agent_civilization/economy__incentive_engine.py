# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Incentive Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class IncentiveType(str, Enum):
    """Types of incentives."""
    BONUS = "bonus"
    PRIORITY = "priority"
    ACCESS = "access"
    REPUTATION = "reputation"
    CAPABILITY = "capability"
    AUTONOMY = "autonomy"


class IncentiveStatus(str, Enum):
    """Status of incentives."""
    AVAILABLE = "available"
    CLAIMED = "claimed"
    EXPIRED = "expired"
    REVOKED = "revoked"


@dataclass
class IncentiveCriteria:
    """Criteria for earning an incentive."""
    criteria_id: str
    metric: str
    threshold: float
    comparison: str  # gt, gte, lt, lte, eq
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Incentive:
    """An incentive for agents."""
    incentive_id: str
    name: str
    incentive_type: IncentiveType
    value: float
    criteria: List[IncentiveCriteria]
    status: IncentiveStatus = IncentiveStatus.AVAILABLE
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    claimed_by: Optional[str] = None
    claimed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class IncentiveEngine:
    """
    Incentive management engine.
    
    Provides:
    - Incentive creation
    - Criteria evaluation
    - Claim management
    """
    
    def __init__(self):
        self._incentives: Dict[str, Incentive] = {}
        self._by_type: Dict[IncentiveType, List[str]] = {}
        self._agent_incentives: Dict[str, List[str]] = {}  # agent -> claimed incentive_ids
        self._metrics: Dict[str, Dict[str, float]] = {}  # agent -> metric -> value
    
    def create_incentive(
        self,
        name: str,
        incentive_type: IncentiveType,
        value: float,
        criteria: Optional[List[Dict[str, Any]]] = None,
        expires_at: Optional[datetime] = None,
    ) -> Incentive:
        """Create a new incentive."""
        incentive_criteria = []
        if criteria:
            for c in criteria:
                ic = IncentiveCriteria(
                    criteria_id=str(uuid.uuid4()),
                    metric=c.get("metric", ""),
                    threshold=c.get("threshold", 0),
                    comparison=c.get("comparison", "gte"),
                )
                incentive_criteria.append(ic)
        
        incentive = Incentive(
            incentive_id=str(uuid.uuid4()),
            name=name,
            incentive_type=incentive_type,
            value=value,
            criteria=incentive_criteria,
            expires_at=expires_at,
        )
        
        self._incentives[incentive.incentive_id] = incentive
        
        if incentive_type not in self._by_type:
            self._by_type[incentive_type] = []
        self._by_type[incentive_type].append(incentive.incentive_id)
        
        return incentive
    
    def record_metric(
        self,
        agent_id: str,
        metric: str,
        value: float,
    ) -> None:
        """Record a metric for an agent."""
        if agent_id not in self._metrics:
            self._metrics[agent_id] = {}
        self._metrics[agent_id][metric] = value
    
    def evaluate_criteria(
        self,
        agent_id: str,
        incentive_id: str,
    ) -> bool:
        """Evaluate if agent meets incentive criteria."""
        if incentive_id not in self._incentives:
            return False
        
        incentive = self._incentives[incentive_id]
        agent_metrics = self._metrics.get(agent_id, {})
        
        for criteria in incentive.criteria:
            metric_value = agent_metrics.get(criteria.metric, 0)
            
            if criteria.comparison == "gt" and not metric_value > criteria.threshold:
                return False
            elif criteria.comparison == "gte" and not metric_value >= criteria.threshold:
                return False
            elif criteria.comparison == "lt" and not metric_value < criteria.threshold:
                return False
            elif criteria.comparison == "lte" and not metric_value <= criteria.threshold:
                return False
            elif criteria.comparison == "eq" and not metric_value == criteria.threshold:
                return False
        
        return True
    
    def claim_incentive(
        self,
        agent_id: str,
        incentive_id: str,
    ) -> bool:
        """Claim an incentive."""
        if incentive_id not in self._incentives:
            return False
        
        incentive = self._incentives[incentive_id]
        
        if incentive.status != IncentiveStatus.AVAILABLE:
            return False
        
        if incentive.expires_at and datetime.now() > incentive.expires_at:
            incentive.status = IncentiveStatus.EXPIRED
            return False
        
        if not self.evaluate_criteria(agent_id, incentive_id):
            return False
        
        incentive.status = IncentiveStatus.CLAIMED
        incentive.claimed_by = agent_id
        incentive.claimed_at = datetime.now()
        
        if agent_id not in self._agent_incentives:
            self._agent_incentives[agent_id] = []
        self._agent_incentives[agent_id].append(incentive_id)
        
        return True
    
    def revoke_incentive(
        self,
        incentive_id: str,
        reason: str,
    ) -> bool:
        """Revoke an incentive."""
        if incentive_id not in self._incentives:
            return False
        
        incentive = self._incentives[incentive_id]
        incentive.status = IncentiveStatus.REVOKED
        incentive.metadata["revoke_reason"] = reason
        
        return True
    
    def get_available_incentives(
        self,
        agent_id: Optional[str] = None,
        incentive_type: Optional[IncentiveType] = None,
    ) -> List[Incentive]:
        """Get available incentives."""
        incentives = [
            i for i in self._incentives.values()
            if i.status == IncentiveStatus.AVAILABLE
        ]
        
        if incentive_type:
            incentives = [i for i in incentives if i.incentive_type == incentive_type]
        
        if agent_id:
            incentives = [i for i in incentives if self.evaluate_criteria(agent_id, i.incentive_id)]
        
        return incentives
    
    def get_agent_incentives(self, agent_id: str) -> List[Incentive]:
        """Get incentives claimed by an agent."""
        ids = self._agent_incentives.get(agent_id, [])
        return [self._incentives[iid] for iid in ids if iid in self._incentives]
    
    def get_total_value(self, agent_id: str) -> float:
        """Get total incentive value for an agent."""
        incentives = self.get_agent_incentives(agent_id)
        return sum(i.value for i in incentives)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get incentive engine statistics."""
        by_type = {}
        by_status = {}
        
        for i in self._incentives.values():
            by_type[i.incentive_type.value] = by_type.get(i.incentive_type.value, 0) + 1
            by_status[i.status.value] = by_status.get(i.status.value, 0) + 1
        
        total_value = sum(i.value for i in self._incentives.values() if i.status == IncentiveStatus.CLAIMED)
        
        return {
            "total_incentives": len(self._incentives),
            "available": sum(1 for i in self._incentives.values() if i.status == IncentiveStatus.AVAILABLE),
            "claimed": sum(1 for i in self._incentives.values() if i.status == IncentiveStatus.CLAIMED),
            "total_value_claimed": total_value,
            "by_type": by_type,
            "by_status": by_status,
        }
