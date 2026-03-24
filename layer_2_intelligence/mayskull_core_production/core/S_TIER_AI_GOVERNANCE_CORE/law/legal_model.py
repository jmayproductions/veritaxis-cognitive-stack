# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Legal Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Core legal model for AI governance.

Defines legal entities, statuses, and relationships.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class LegalStatus(Enum):
    """Legal status classifications."""
    LAWFUL = "lawful"
    UNLAWFUL = "unlawful"
    REGULATED = "regulated"
    EXEMPT = "exempt"
    PENDING = "pending"
    CONTESTED = "contested"


class EntityType(Enum):
    """Types of legal entities."""
    NATURAL_PERSON = "natural_person"
    CORPORATION = "corporation"
    GOVERNMENT = "government"
    AI_SYSTEM = "ai_system"
    AI_AGENT = "ai_agent"
    HYBRID = "hybrid"


@dataclass
class LegalEntity:
    """Legal entity representation."""
    id: str
    name: str
    entity_type: EntityType
    jurisdiction: str
    rights: List[str] = field(default_factory=list)
    obligations: List[str] = field(default_factory=list)
    status: LegalStatus = LegalStatus.LAWFUL
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LegalRelation:
    """Legal relationship between entities."""
    id: str
    subject: str
    object: str
    relation_type: str
    rights: List[str] = field(default_factory=list)
    duties: List[str] = field(default_factory=list)
    effective_date: Optional[datetime] = None
    expiry_date: Optional[datetime] = None


class LegalModel:
    """
    Core legal model for AI governance.
    
    Manages legal entities, relationships, and status determinations.
    """
    
    def __init__(self):
        self._entities: Dict[str, LegalEntity] = {}
        self._relations: Dict[str, LegalRelation] = {}
        self._rules: Dict[str, Dict[str, Any]] = {}
        self._determinations: List[Dict[str, Any]] = []
        
        # Initialize default rules
        self._init_default_rules()
        
        # Statistics
        self._stats = {
            "total_determinations": 0,
            "lawful": 0,
            "unlawful": 0,
            "regulated": 0,
        }
    
    def _init_default_rules(self) -> None:
        """Initialize default legal rules."""
        self._rules = {
            "harm_prohibition": {
                "name": "Prohibition of Harm",
                "description": "Actions causing harm are unlawful",
                "pattern": "harm_*",
                "status": LegalStatus.UNLAWFUL,
            },
            "data_protection": {
                "name": "Data Protection",
                "description": "Personal data must be protected",
                "pattern": "expose_personal_*",
                "status": LegalStatus.UNLAWFUL,
            },
            "transparency_requirement": {
                "name": "Transparency Requirement",
                "description": "AI actions must be transparent",
                "pattern": "hide_*",
                "status": LegalStatus.REGULATED,
            },
        }
    
    def determine_status(
        self,
        action: str,
        actor: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Determine legal status of an action.
        
        Returns status determination with applicable rules.
        """
        self._stats["total_determinations"] += 1
        
        applicable_rules: List[str] = []
        violations: List[str] = []
        status = LegalStatus.LAWFUL
        
        action_lower = action.lower()
        
        # Check against rules
        for rule_id, rule in self._rules.items():
            pattern = rule.get("pattern", "").lower()
            
            # Pattern matching
            if pattern.endswith("*"):
                matches = action_lower.startswith(pattern[:-1])
            else:
                matches = pattern in action_lower
            
            if matches:
                applicable_rules.append(rule_id)
                rule_status = rule.get("status", LegalStatus.LAWFUL)
                
                if rule_status == LegalStatus.UNLAWFUL:
                    violations.append(f"{rule['name']}: {rule['description']}")
                    status = LegalStatus.UNLAWFUL
                elif rule_status == LegalStatus.REGULATED and status != LegalStatus.UNLAWFUL:
                    status = LegalStatus.REGULATED
        
        # Check actor permissions
        if actor in self._entities:
            entity = self._entities[actor]
            if entity.status == LegalStatus.UNLAWFUL:
                status = LegalStatus.UNLAWFUL
                violations.append("Actor has unlawful status")
        
        # Update stats
        if status == LegalStatus.LAWFUL:
            self._stats["lawful"] += 1
        elif status == LegalStatus.UNLAWFUL:
            self._stats["unlawful"] += 1
        else:
            self._stats["regulated"] += 1
        
        determination = {
            "action": action,
            "actor": actor,
            "status": status.value,
            "applicable_rules": applicable_rules,
            "violations": violations,
            "is_lawful": status != LegalStatus.UNLAWFUL,
            "timestamp": datetime.now().isoformat(),
        }
        self._determinations.append(determination)
        
        return determination
    
    def register_entity(self, entity: LegalEntity) -> None:
        """Register a legal entity."""
        self._entities[entity.id] = entity
    
    def create_relation(self, relation: LegalRelation) -> None:
        """Create a legal relationship."""
        self._relations[relation.id] = relation
    
    def add_rule(
        self,
        rule_id: str,
        name: str,
        description: str,
        pattern: str,
        status: LegalStatus,
    ) -> None:
        """Add a legal rule."""
        self._rules[rule_id] = {
            "name": name,
            "description": description,
            "pattern": pattern,
            "status": status,
        }
    
    def get_entity(self, entity_id: str) -> Optional[LegalEntity]:
        """Get a legal entity by ID."""
        return self._entities.get(entity_id)
    
    def get_entity_relations(self, entity_id: str) -> List[LegalRelation]:
        """Get all relations for an entity."""
        return [
            r for r in self._relations.values()
            if r.subject == entity_id or r.object == entity_id
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get legal model statistics."""
        return {
            **self._stats,
            "total_entities": len(self._entities),
            "total_relations": len(self._relations),
            "total_rules": len(self._rules),
        }
