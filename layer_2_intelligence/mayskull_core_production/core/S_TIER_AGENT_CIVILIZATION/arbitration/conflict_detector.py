# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Conflict Detector
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class ConflictType(str, Enum):
    """Types of conflicts."""
    RESOURCE = "resource"
    AUTHORITY = "authority"
    PRIORITY = "priority"
    DATA = "data"
    DECISION = "decision"
    BEHAVIOR = "behavior"
    POLICY = "policy"


class ConflictSeverity(str, Enum):
    """Severity of conflicts."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ConflictPattern:
    """A pattern for detecting conflicts."""
    pattern_id: str
    name: str
    conflict_type: ConflictType
    condition: str
    severity: ConflictSeverity = ConflictSeverity.MEDIUM
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Conflict:
    """A detected conflict."""
    conflict_id: str
    conflict_type: ConflictType
    severity: ConflictSeverity
    parties: List[str]
    resource: Optional[str]
    description: str
    detected_at: datetime
    pattern_id: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    resolved: bool = False


class ConflictDetector:
    """
    Detects conflicts between agents.
    
    Provides:
    - Pattern-based detection
    - Resource conflict detection
    - Authority conflict detection
    """
    
    def __init__(self):
        self._patterns: Dict[str, ConflictPattern] = {}
        self._detectors: Dict[str, Callable] = {}
        self._conflicts: Dict[str, Conflict] = {}
        self._resource_claims: Dict[str, Set[str]] = {}  # resource -> agents
        self._authority_claims: Dict[str, Dict[str, Set[str]]] = {}  # scope -> perm -> agents
    
    def register_pattern(self, pattern: ConflictPattern) -> None:
        """Register a conflict pattern."""
        self._patterns[pattern.pattern_id] = pattern
    
    def create_pattern(
        self,
        name: str,
        conflict_type: ConflictType,
        condition: str,
        severity: ConflictSeverity = ConflictSeverity.MEDIUM,
    ) -> ConflictPattern:
        """Create and register a pattern."""
        pattern = ConflictPattern(
            pattern_id=str(uuid.uuid4()),
            name=name,
            conflict_type=conflict_type,
            condition=condition,
            severity=severity,
        )
        self.register_pattern(pattern)
        return pattern
    
    def register_detector(
        self,
        name: str,
        detector: Callable[[Dict[str, Any]], Optional[Conflict]],
    ) -> None:
        """Register a custom detector."""
        self._detectors[name] = detector
    
    def claim_resource(
        self,
        agent_id: str,
        resource: str,
    ) -> Optional[Conflict]:
        """Claim a resource and detect conflicts."""
        if resource not in self._resource_claims:
            self._resource_claims[resource] = set()
        
        existing = self._resource_claims[resource]
        
        if existing and agent_id not in existing:
            # Conflict detected
            conflict = Conflict(
                conflict_id=str(uuid.uuid4()),
                conflict_type=ConflictType.RESOURCE,
                severity=ConflictSeverity.HIGH,
                parties=list(existing) + [agent_id],
                resource=resource,
                description=f"Resource conflict: {resource}",
                detected_at=datetime.now(),
            )
            self._conflicts[conflict.conflict_id] = conflict
            return conflict
        
        self._resource_claims[resource].add(agent_id)
        return None
    
    def release_resource(self, agent_id: str, resource: str) -> None:
        """Release a resource claim."""
        if resource in self._resource_claims:
            self._resource_claims[resource].discard(agent_id)
    
    def claim_authority(
        self,
        agent_id: str,
        scope: str,
        permission: str,
    ) -> Optional[Conflict]:
        """Claim authority and detect conflicts."""
        if scope not in self._authority_claims:
            self._authority_claims[scope] = {}
        if permission not in self._authority_claims[scope]:
            self._authority_claims[scope][permission] = set()
        
        existing = self._authority_claims[scope][permission]
        
        if existing and agent_id not in existing:
            conflict = Conflict(
                conflict_id=str(uuid.uuid4()),
                conflict_type=ConflictType.AUTHORITY,
                severity=ConflictSeverity.HIGH,
                parties=list(existing) + [agent_id],
                resource=f"{scope}:{permission}",
                description=f"Authority conflict: {scope}:{permission}",
                detected_at=datetime.now(),
            )
            self._conflicts[conflict.conflict_id] = conflict
            return conflict
        
        self._authority_claims[scope][permission].add(agent_id)
        return None
    
    def detect(self, context: Dict[str, Any]) -> List[Conflict]:
        """Run all detectors on context."""
        conflicts = []
        
        # Run pattern-based detection
        for pattern in self._patterns.values():
            if not pattern.enabled:
                continue
            
            if self._check_pattern(pattern, context):
                conflict = Conflict(
                    conflict_id=str(uuid.uuid4()),
                    conflict_type=pattern.conflict_type,
                    severity=pattern.severity,
                    parties=context.get("parties", []),
                    resource=context.get("resource"),
                    description=f"Pattern matched: {pattern.name}",
                    detected_at=datetime.now(),
                    pattern_id=pattern.pattern_id,
                    context=context,
                )
                conflicts.append(conflict)
                self._conflicts[conflict.conflict_id] = conflict
        
        # Run custom detectors
        for detector in self._detectors.values():
            try:
                result = detector(context)
                if result:
                    conflicts.append(result)
                    self._conflicts[result.conflict_id] = result
            except Exception:
                pass
        
        return conflicts
    
    def _check_pattern(
        self,
        pattern: ConflictPattern,
        context: Dict[str, Any],
    ) -> bool:
        """Check if pattern matches context."""
        condition = pattern.condition
        
        if condition == "*":
            return True
        if condition.startswith("has:"):
            key = condition[4:]
            return key in context
        if condition.startswith("multiple_claims:"):
            resource = condition[16:]
            return len(self._resource_claims.get(resource, set())) > 1
        
        return False
    
    def get_active_conflicts(self) -> List[Conflict]:
        """Get unresolved conflicts."""
        return [c for c in self._conflicts.values() if not c.resolved]
    
    def get_conflicts_for_agent(self, agent_id: str) -> List[Conflict]:
        """Get conflicts involving an agent."""
        return [
            c for c in self._conflicts.values()
            if agent_id in c.parties
        ]
    
    def mark_resolved(self, conflict_id: str) -> bool:
        """Mark conflict as resolved."""
        if conflict_id in self._conflicts:
            self._conflicts[conflict_id].resolved = True
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get detector statistics."""
        active = sum(1 for c in self._conflicts.values() if not c.resolved)
        by_type = {}
        for c in self._conflicts.values():
            t = c.conflict_type.value
            by_type[t] = by_type.get(t, 0) + 1
        
        return {
            "patterns": len(self._patterns),
            "detectors": len(self._detectors),
            "total_conflicts": len(self._conflicts),
            "active_conflicts": active,
            "by_type": by_type,
        }
