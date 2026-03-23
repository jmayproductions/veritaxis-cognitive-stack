# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Federation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust-based federation management.

Manages trust relationships across federated nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class TrustLevel(Enum):
    """Trust levels."""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    FULL = "full"


class TrustAction(Enum):
    """Trust actions."""
    ESTABLISH = "establish"
    REVOKE = "revoke"
    UPGRADE = "upgrade"
    DOWNGRADE = "downgrade"


@dataclass
class TrustRelation:
    """Trust relationship between nodes."""
    source: str
    target: str
    level: TrustLevel
    score: float = 1.0
    established_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


class TrustFederation:
    """
    Trust federation manager.
    
    Manages trust across federated nodes.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._relations: Dict[Tuple[str, str], TrustRelation] = {}
        self._federation_trust: Dict[str, float] = {}
        
        # Trust settings
        self._trust_threshold = 0.5
        self._decay_rate = 0.01
        
        # Statistics
        self._stats = {
            "relations_established": 0,
            "relations_revoked": 0,
            "trust_queries": 0,
        }
    
    def establish_trust(
        self,
        target: str,
        level: TrustLevel = TrustLevel.MEDIUM,
        score: float = 0.7,
    ) -> TrustRelation:
        """Establish trust with target node."""
        relation = TrustRelation(
            source=self._node_id,
            target=target,
            level=level,
            score=score,
        )
        
        self._relations[(self._node_id, target)] = relation
        self._stats["relations_established"] += 1
        
        return relation
    
    def revoke_trust(
        self,
        target: str,
    ) -> Dict[str, Any]:
        """Revoke trust from target."""
        key = (self._node_id, target)
        
        if key not in self._relations:
            return {"revoked": False, "reason": "no_relation"}
        
        del self._relations[key]
        self._stats["relations_revoked"] += 1
        
        return {"revoked": True, "target": target}
    
    def update_trust(
        self,
        target: str,
        level: Optional[TrustLevel] = None,
        score_delta: float = 0.0,
    ) -> Dict[str, Any]:
        """Update trust relationship."""
        key = (self._node_id, target)
        
        if key not in self._relations:
            return {"updated": False, "reason": "no_relation"}
        
        relation = self._relations[key]
        
        if level:
            relation.level = level
        
        relation.score = max(0.0, min(1.0, relation.score + score_delta))
        
        return {
            "updated": True,
            "target": target,
            "level": relation.level.value,
            "score": relation.score,
        }
    
    def get_trust(
        self,
        target: str,
    ) -> Optional[TrustRelation]:
        """Get trust relation with target."""
        self._stats["trust_queries"] += 1
        return self._relations.get((self._node_id, target))
    
    def get_trust_score(
        self,
        target: str,
    ) -> float:
        """Get trust score for target."""
        relation = self.get_trust(target)
        return relation.score if relation else 0.0
    
    def is_trusted(
        self,
        target: str,
        min_level: TrustLevel = TrustLevel.LOW,
    ) -> bool:
        """Check if target is trusted."""
        relation = self.get_trust(target)
        
        if not relation:
            return False
        
        levels = list(TrustLevel)
        return levels.index(relation.level) >= levels.index(min_level)
    
    def get_trusted_nodes(
        self,
        min_level: TrustLevel = TrustLevel.LOW,
    ) -> List[str]:
        """Get all trusted nodes."""
        trusted = []
        levels = list(TrustLevel)
        min_index = levels.index(min_level)
        
        for (source, target), relation in self._relations.items():
            if source == self._node_id:
                if levels.index(relation.level) >= min_index:
                    trusted.append(target)
        
        return trusted
    
    def propagate_trust(
        self,
        from_node: str,
        to_node: str,
        decay: float = 0.2,
    ) -> Optional[TrustRelation]:
        """Propagate trust through network."""
        source_trust = self.get_trust(from_node)
        
        if not source_trust:
            return None
        
        # Decayed trust
        propagated_score = source_trust.score * (1.0 - decay)
        
        if propagated_score < self._trust_threshold:
            return None
        
        return self.establish_trust(
            to_node,
            level=TrustLevel.LOW,
            score=propagated_score,
        )
    
    def set_federation_trust(
        self,
        federation_id: str,
        trust: float,
    ) -> None:
        """Set trust for entire federation."""
        self._federation_trust[federation_id] = trust
    
    def get_federation_trust(
        self,
        federation_id: str,
    ) -> float:
        """Get trust for federation."""
        return self._federation_trust.get(federation_id, 0.0)
    
    def decay_all_trust(self) -> int:
        """Apply decay to all trust relationships."""
        decayed = 0
        
        for relation in self._relations.values():
            if relation.source == self._node_id:
                old_score = relation.score
                relation.score = max(0.0, relation.score - self._decay_rate)
                if relation.score < old_score:
                    decayed += 1
        
        return decayed
    
    def get_stats(self) -> Dict[str, Any]:
        """Get trust federation statistics."""
        return {
            "node_id": self._node_id,
            "total_relations": len(self._relations),
            "federation_trusts": len(self._federation_trust),
            **self._stats,
        }
