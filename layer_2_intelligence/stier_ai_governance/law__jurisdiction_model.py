# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Jurisdiction Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Jurisdiction model for multi-jurisdictional AI governance.

Manages jurisdiction hierarchies, conflicts, and determinations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class JurisdictionLevel(Enum):
    """Jurisdiction hierarchy levels."""
    GLOBAL = "global"
    INTERNATIONAL = "international"
    NATIONAL = "national"
    STATE = "state"
    LOCAL = "local"
    ORGANIZATIONAL = "organizational"
    SYSTEM = "system"


class JurisdictionType(Enum):
    """Types of jurisdiction."""
    TERRITORIAL = "territorial"
    SUBJECT_MATTER = "subject_matter"
    PERSONAL = "personal"
    CONTRACTUAL = "contractual"
    REGULATORY = "regulatory"


@dataclass
class Jurisdiction:
    """Jurisdiction definition."""
    id: str
    name: str
    level: JurisdictionLevel
    type: JurisdictionType
    parent: Optional[str] = None
    rules: List[str] = field(default_factory=list)
    restrictions: List[str] = field(default_factory=list)
    authorities: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class JurisdictionConflict:
    """Conflict between jurisdictions."""
    jurisdictions: List[str]
    conflict_type: str
    resolution: Optional[str] = None
    reasoning: Optional[str] = None


class JurisdictionModel:
    """
    Jurisdiction model for AI governance.
    
    Handles multi-jurisdictional scenarios and conflict resolution.
    """
    
    def __init__(self):
        self._jurisdictions: Dict[str, Jurisdiction] = {}
        self._conflicts: List[JurisdictionConflict] = []
        self._determinations: List[Dict[str, Any]] = []
        
        # Conflict resolution rules
        self._resolution_rules: Dict[str, str] = {}
        
        # Initialize default jurisdictions
        self._init_default_jurisdictions()
        
        # Statistics
        self._stats = {
            "total_determinations": 0,
            "conflicts_detected": 0,
            "conflicts_resolved": 0,
        }
    
    def _init_default_jurisdictions(self) -> None:
        """Initialize default jurisdictions."""
        self.add_jurisdiction(Jurisdiction(
            id="global",
            name="Global",
            level=JurisdictionLevel.GLOBAL,
            type=JurisdictionType.SUBJECT_MATTER,
            rules=["universal_human_rights", "data_protection_principles"],
        ))
        
        self.add_jurisdiction(Jurisdiction(
            id="system",
            name="System Internal",
            level=JurisdictionLevel.SYSTEM,
            type=JurisdictionType.REGULATORY,
            parent="global",
            rules=["system_policy", "operational_bounds"],
        ))
        
        self.add_jurisdiction(Jurisdiction(
            id="ai_governance",
            name="AI Governance Domain",
            level=JurisdictionLevel.ORGANIZATIONAL,
            type=JurisdictionType.SUBJECT_MATTER,
            parent="system",
            rules=["ai_ethics", "ai_safety", "ai_transparency"],
        ))
    
    def determine_jurisdiction(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Determine applicable jurisdiction(s) for an action.
        
        Returns jurisdiction determination with hierarchy.
        """
        self._stats["total_determinations"] += 1
        
        applicable: List[str] = []
        hierarchy: List[str] = []
        
        # Get explicit jurisdiction from context
        if "jurisdiction" in context:
            explicit_jur = context["jurisdiction"]
            if explicit_jur in self._jurisdictions:
                applicable.append(explicit_jur)
                hierarchy = self._get_hierarchy(explicit_jur)
        
        # Determine by subject matter
        subject = context.get("subject", action)
        for jur_id, jur in self._jurisdictions.items():
            if jur.type == JurisdictionType.SUBJECT_MATTER:
                # Check if subject falls under jurisdiction
                for rule in jur.rules:
                    if rule.lower() in subject.lower():
                        if jur_id not in applicable:
                            applicable.append(jur_id)
        
        # Default to system jurisdiction
        if not applicable:
            applicable.append("system")
            hierarchy = self._get_hierarchy("system")
        
        # Check for conflicts
        conflicts = self._detect_conflicts(applicable)
        if conflicts:
            self._stats["conflicts_detected"] += len(conflicts)
            for conflict in conflicts:
                resolved = self._resolve_conflict(conflict)
                if resolved:
                    self._stats["conflicts_resolved"] += 1
        
        determination = {
            "applicable_jurisdictions": applicable,
            "hierarchy": hierarchy,
            "primary": applicable[0] if applicable else "system",
            "conflicts": [{"jurisdictions": c.jurisdictions, "type": c.conflict_type} for c in conflicts],
            "timestamp": datetime.now().isoformat(),
        }
        self._determinations.append(determination)
        
        return determination
    
    def _get_hierarchy(self, jurisdiction_id: str) -> List[str]:
        """Get jurisdiction hierarchy from specific to general."""
        hierarchy = [jurisdiction_id]
        current = jurisdiction_id
        
        while current in self._jurisdictions:
            jur = self._jurisdictions[current]
            if jur.parent and jur.parent not in hierarchy:
                hierarchy.append(jur.parent)
                current = jur.parent
            else:
                break
        
        return hierarchy
    
    def _detect_conflicts(self, jurisdictions: List[str]) -> List[JurisdictionConflict]:
        """Detect conflicts between jurisdictions."""
        conflicts: List[JurisdictionConflict] = []
        
        if len(jurisdictions) < 2:
            return conflicts
        
        # Check for rule conflicts
        for i, jur1_id in enumerate(jurisdictions):
            for jur2_id in jurisdictions[i+1:]:
                jur1 = self._jurisdictions.get(jur1_id)
                jur2 = self._jurisdictions.get(jur2_id)
                
                if not jur1 or not jur2:
                    continue
                
                # Check for contradicting restrictions
                if jur1.restrictions and jur2.rules:
                    overlap = set(jur1.restrictions) & set(jur2.rules)
                    if overlap:
                        conflicts.append(JurisdictionConflict(
                            jurisdictions=[jur1_id, jur2_id],
                            conflict_type="rule_restriction_conflict",
                        ))
        
        return conflicts
    
    def _resolve_conflict(self, conflict: JurisdictionConflict) -> bool:
        """Attempt to resolve a jurisdiction conflict."""
        # Check for explicit resolution rules
        conflict_key = "-".join(sorted(conflict.jurisdictions))
        if conflict_key in self._resolution_rules:
            conflict.resolution = self._resolution_rules[conflict_key]
            conflict.reasoning = "Explicit resolution rule"
            self._conflicts.append(conflict)
            return True
        
        # Default: higher level takes precedence
        jurs = [self._jurisdictions.get(j) for j in conflict.jurisdictions if j in self._jurisdictions]
        if len(jurs) >= 2:
            # Sort by level (higher level = more general = lower precedence)
            levels = list(JurisdictionLevel)
            sorted_jurs = sorted(jurs, key=lambda j: levels.index(j.level) if j else 0)
            
            if sorted_jurs:
                conflict.resolution = sorted_jurs[-1].id if sorted_jurs[-1] else None
                conflict.reasoning = "Higher specificity precedence"
                self._conflicts.append(conflict)
                return True
        
        return False
    
    def add_jurisdiction(self, jurisdiction: Jurisdiction) -> None:
        """Add a jurisdiction."""
        self._jurisdictions[jurisdiction.id] = jurisdiction
    
    def add_resolution_rule(
        self,
        jurisdictions: List[str],
        winner: str,
        reasoning: str,
    ) -> None:
        """Add a conflict resolution rule."""
        key = "-".join(sorted(jurisdictions))
        self._resolution_rules[key] = winner
    
    def get_jurisdiction(self, jurisdiction_id: str) -> Optional[Jurisdiction]:
        """Get a jurisdiction by ID."""
        return self._jurisdictions.get(jurisdiction_id)
    
    def get_children(self, parent_id: str) -> List[Jurisdiction]:
        """Get child jurisdictions."""
        return [j for j in self._jurisdictions.values() if j.parent == parent_id]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get jurisdiction model statistics."""
        return {
            **self._stats,
            "total_jurisdictions": len(self._jurisdictions),
            "resolution_rules": len(self._resolution_rules),
        }
