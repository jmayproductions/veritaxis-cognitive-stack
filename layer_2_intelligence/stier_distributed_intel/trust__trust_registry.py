# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Registry
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust registry.

Centralized registry for trust information.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class TrustCategory(Enum):
    """Trust categories."""
    IDENTITY = "identity"
    CAPABILITY = "capability"
    BEHAVIOR = "behavior"
    COMPLIANCE = "compliance"
    REPUTATION = "reputation"


@dataclass
class TrustRecord:
    """Trust registry record."""
    node_id: str
    category: TrustCategory
    score: float
    attesters: Set[str] = field(default_factory=set)
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


class TrustRegistry:
    """
    Trust registry.
    
    Centralized trust information registry.
    """
    
    def __init__(self):
        self._records: Dict[str, Dict[str, TrustRecord]] = {}
        
        # Registry settings
        self._min_attesters = 1
        
        # Statistics
        self._stats = {
            "records_created": 0,
            "attestations_added": 0,
            "lookups": 0,
        }
    
    def register(
        self,
        node_id: str,
        category: TrustCategory,
        score: float,
        attester: str,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> TrustRecord:
        """Register trust record."""
        if node_id not in self._records:
            self._records[node_id] = {}
        
        key = category.value
        
        if key in self._records[node_id]:
            record = self._records[node_id][key]
            record.attesters.add(attester)
            if evidence:
                record.evidence.append(evidence)
            # Update score as average
            record.score = (record.score + score) / 2
            self._stats["attestations_added"] += 1
        else:
            record = TrustRecord(
                node_id=node_id,
                category=category,
                score=score,
                attesters={attester},
                evidence=[evidence] if evidence else [],
            )
            self._records[node_id][key] = record
            self._stats["records_created"] += 1
        
        return record
    
    def lookup(
        self,
        node_id: str,
        category: Optional[TrustCategory] = None,
    ) -> Dict[str, TrustRecord]:
        """Lookup trust records."""
        self._stats["lookups"] += 1
        
        if node_id not in self._records:
            return {}
        
        records = self._records[node_id]
        
        if category:
            return {category.value: records[category.value]} if category.value in records else {}
        
        return records.copy()
    
    def get_score(
        self,
        node_id: str,
        category: TrustCategory,
    ) -> Optional[float]:
        """Get trust score for category."""
        records = self.lookup(node_id, category)
        
        if not records:
            return None
        
        return records[category.value].score
    
    def get_aggregate_score(
        self,
        node_id: str,
        weights: Optional[Dict[TrustCategory, float]] = None,
    ) -> float:
        """Get weighted aggregate trust score."""
        records = self.lookup(node_id)
        
        if not records:
            return 0.0
        
        if weights:
            total = 0.0
            weight_sum = 0.0
            
            for key, record in records.items():
                cat = TrustCategory(key)
                w = weights.get(cat, 1.0)
                total += record.score * w
                weight_sum += w
            
            return total / weight_sum if weight_sum > 0 else 0.0
        else:
            return sum(r.score for r in records.values()) / len(records)
    
    def is_trusted(
        self,
        node_id: str,
        min_score: float = 0.5,
        required_categories: Optional[List[TrustCategory]] = None,
    ) -> bool:
        """Check if node meets trust requirements."""
        records = self.lookup(node_id)
        
        if not records:
            return False
        
        if required_categories:
            for cat in required_categories:
                if cat.value not in records:
                    return False
                if records[cat.value].score < min_score:
                    return False
            return True
        else:
            return all(r.score >= min_score for r in records.values())
    
    def revoke(
        self,
        node_id: str,
        category: Optional[TrustCategory] = None,
    ) -> Dict[str, Any]:
        """Revoke trust records."""
        if node_id not in self._records:
            return {"revoked": False, "reason": "not_found"}
        
        if category:
            if category.value in self._records[node_id]:
                del self._records[node_id][category.value]
                return {"revoked": True, "category": category.value}
            return {"revoked": False, "reason": "category_not_found"}
        else:
            del self._records[node_id]
            return {"revoked": True, "all_categories": True}
    
    def get_trusted_nodes(
        self,
        category: TrustCategory,
        min_score: float = 0.5,
    ) -> List[str]:
        """Get nodes with sufficient trust in category."""
        trusted = []
        
        for node_id, records in self._records.items():
            if category.value in records:
                if records[category.value].score >= min_score:
                    trusted.append(node_id)
        
        return trusted
    
    def get_attesters(
        self,
        node_id: str,
    ) -> Set[str]:
        """Get all attesters for a node."""
        records = self.lookup(node_id)
        
        attesters = set()
        for record in records.values():
            attesters.update(record.attesters)
        
        return attesters
    
    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        return {
            "registered_nodes": len(self._records),
            "total_records": sum(len(r) for r in self._records.values()),
            **self._stats,
        }
