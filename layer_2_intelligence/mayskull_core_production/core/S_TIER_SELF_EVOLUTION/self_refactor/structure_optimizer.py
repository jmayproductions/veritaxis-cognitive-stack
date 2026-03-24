# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Structure Optimizer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class StructurePattern(str, Enum):
    """Structural patterns."""
    HIERARCHICAL = "hierarchical"
    LAYERED = "layered"
    MODULAR = "modular"
    PIPELINE = "pipeline"
    MESH = "mesh"


class StructureIssue(str, Enum):
    """Structural issues."""
    DEEP_NESTING = "deep_nesting"
    CIRCULAR_DEPENDENCY = "circular_dependency"
    GOD_OBJECT = "god_object"
    ORPHAN_COMPONENT = "orphan_component"
    BOTTLENECK = "bottleneck"


@dataclass
class StructureChange:
    """A structural change."""
    change_id: str
    issue: StructureIssue
    before_pattern: StructurePattern
    after_pattern: StructurePattern
    components_affected: List[str]
    description: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class StructureAnalysis:
    """Analysis of system structure."""
    analysis_id: str
    current_pattern: StructurePattern
    issues: List[StructureIssue]
    depth: int
    components: int
    connections: int
    recommendations: List[str]


class StructureOptimizer:
    """
    Optimizer for system structure.
    
    Addresses:
    - Deep nesting
    - Circular dependencies
    - God objects
    - Structural bottlenecks
    """
    
    def __init__(self):
        self._components: Dict[str, Dict[str, Any]] = {}
        self._connections: List[tuple] = []
        self._changes: List[StructureChange] = []
        self._target_pattern = StructurePattern.MODULAR
    
    def add_component(
        self,
        name: str,
        parent: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add a component to the structure."""
        self._components[name] = {
            "parent": parent,
            "properties": properties or {},
            "depth": 0,
        }
        
        if parent:
            self._connections.append((parent, name))
            parent_depth = self._components.get(parent, {}).get("depth", 0)
            self._components[name]["depth"] = parent_depth + 1
    
    def add_connection(self, from_component: str, to_component: str) -> None:
        """Add a connection between components."""
        self._connections.append((from_component, to_component))
    
    def analyze(self) -> StructureAnalysis:
        """Analyze the current structure."""
        issues = []
        recommendations = []
        
        # Check for deep nesting
        max_depth = max((c.get("depth", 0) for c in self._components.values()), default=0)
        if max_depth > 5:
            issues.append(StructureIssue.DEEP_NESTING)
            recommendations.append(f"Reduce nesting depth from {max_depth} to <=5")
        
        # Check for circular dependencies
        if self._detect_cycles():
            issues.append(StructureIssue.CIRCULAR_DEPENDENCY)
            recommendations.append("Break circular dependencies")
        
        # Check for god objects (many connections)
        connection_counts = self._count_connections()
        for component, count in connection_counts.items():
            if count > 10:
                issues.append(StructureIssue.GOD_OBJECT)
                recommendations.append(f"Split {component} ({count} connections)")
                break
        
        # Check for orphans
        connected = set()
        for from_c, to_c in self._connections:
            connected.add(from_c)
            connected.add(to_c)
        orphans = set(self._components.keys()) - connected
        if orphans and len(self._components) > 1:
            issues.append(StructureIssue.ORPHAN_COMPONENT)
            recommendations.append(f"Connect orphan components: {list(orphans)[:3]}")
        
        # Determine current pattern
        current_pattern = self._detect_pattern()
        
        return StructureAnalysis(
            analysis_id=str(uuid.uuid4()),
            current_pattern=current_pattern,
            issues=issues,
            depth=max_depth,
            components=len(self._components),
            connections=len(self._connections),
            recommendations=recommendations,
        )
    
    def _detect_cycles(self) -> bool:
        """Detect circular dependencies."""
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        
        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            
            for from_c, to_c in self._connections:
                if from_c == node:
                    if to_c not in visited:
                        if dfs(to_c):
                            return True
                    elif to_c in rec_stack:
                        return True
            
            rec_stack.remove(node)
            return False
        
        for component in self._components:
            if component not in visited:
                if dfs(component):
                    return True
        
        return False
    
    def _count_connections(self) -> Dict[str, int]:
        """Count connections per component."""
        counts: Dict[str, int] = {}
        for from_c, to_c in self._connections:
            counts[from_c] = counts.get(from_c, 0) + 1
            counts[to_c] = counts.get(to_c, 0) + 1
        return counts
    
    def _detect_pattern(self) -> StructurePattern:
        """Detect the current structural pattern."""
        if not self._components:
            return StructurePattern.MODULAR
        
        max_depth = max((c.get("depth", 0) for c in self._components.values()), default=0)
        
        if max_depth > 3:
            return StructurePattern.HIERARCHICAL
        
        # Check for layered structure
        depths = [c.get("depth", 0) for c in self._components.values()]
        unique_depths = len(set(depths))
        if unique_depths <= 3 and len(self._components) > 5:
            return StructurePattern.LAYERED
        
        # Default to modular
        return StructurePattern.MODULAR
    
    def optimize(
        self,
        target_pattern: Optional[StructurePattern] = None,
    ) -> List[StructureChange]:
        """Optimize structure towards target pattern."""
        target = target_pattern or self._target_pattern
        analysis = self.analyze()
        
        changes = []
        
        for issue in analysis.issues:
            change = self._fix_issue(issue, analysis.current_pattern, target)
            if change:
                changes.append(change)
                self._changes.append(change)
        
        return changes
    
    def _fix_issue(
        self,
        issue: StructureIssue,
        current_pattern: StructurePattern,
        target_pattern: StructurePattern,
    ) -> Optional[StructureChange]:
        """Fix a structural issue."""
        affected = []
        description = ""
        
        if issue == StructureIssue.DEEP_NESTING:
            # Flatten deep components
            deep_components = [
                name for name, data in self._components.items()
                if data.get("depth", 0) > 5
            ]
            affected = deep_components[:5]
            description = "Flatten deep nesting by extracting intermediate layers"
            
            # Apply fix (simulated)
            for comp in affected:
                if comp in self._components:
                    self._components[comp]["depth"] = min(5, self._components[comp].get("depth", 0))
        
        elif issue == StructureIssue.CIRCULAR_DEPENDENCY:
            # Break cycles by removing weakest link
            affected = ["dependency_cycle"]
            description = "Break circular dependency by introducing abstraction"
        
        elif issue == StructureIssue.GOD_OBJECT:
            connection_counts = self._count_connections()
            god_objects = [c for c, count in connection_counts.items() if count > 10]
            affected = god_objects[:3]
            description = "Split god objects into focused components"
        
        elif issue == StructureIssue.ORPHAN_COMPONENT:
            connected = set()
            for from_c, to_c in self._connections:
                connected.add(from_c)
                connected.add(to_c)
            orphans = set(self._components.keys()) - connected
            affected = list(orphans)[:5]
            description = "Connect or remove orphan components"
        
        if affected:
            return StructureChange(
                change_id=str(uuid.uuid4()),
                issue=issue,
                before_pattern=current_pattern,
                after_pattern=target_pattern,
                components_affected=affected,
                description=description,
            )
        
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get structure optimizer statistics."""
        analysis = self.analyze()
        
        return {
            "total_components": len(self._components),
            "total_connections": len(self._connections),
            "total_changes": len(self._changes),
            "current_pattern": analysis.current_pattern.value,
            "max_depth": analysis.depth,
            "issues_found": len(analysis.issues),
        }
