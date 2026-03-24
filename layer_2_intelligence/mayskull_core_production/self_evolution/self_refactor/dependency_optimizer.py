# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Dependency Optimizer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class DependencyType(str, Enum):
    """Types of dependencies."""
    DIRECT = "direct"
    TRANSITIVE = "transitive"
    OPTIONAL = "optional"
    CIRCULAR = "circular"
    PHANTOM = "phantom"  # Unused dependency


class DependencyIssue(str, Enum):
    """Dependency issues."""
    CIRCULAR = "circular"
    EXCESSIVE = "excessive"
    UNUSED = "unused"
    UNSTABLE = "unstable"
    CONFLICT = "conflict"


@dataclass
class DependencyChange:
    """A dependency change."""
    change_id: str
    issue: DependencyIssue
    component: str
    dependency: str
    action: str
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class DependencyAnalysis:
    """Analysis of dependencies."""
    analysis_id: str
    component: str
    direct_count: int
    transitive_count: int
    issues: List[DependencyIssue]
    recommendations: List[str]


class DependencyOptimizer:
    """
    Optimizer for system dependencies.
    
    Addresses:
    - Circular dependencies
    - Excessive dependencies
    - Unused dependencies
    - Dependency conflicts
    """
    
    def __init__(self):
        self._dependencies: Dict[str, Set[str]] = {}
        self._transitive: Dict[str, Set[str]] = {}
        self._changes: List[DependencyChange] = []
        self._max_direct_deps = 10
    
    def add_dependency(
        self,
        component: str,
        depends_on: str,
    ) -> None:
        """Add a dependency."""
        if component not in self._dependencies:
            self._dependencies[component] = set()
        self._dependencies[component].add(depends_on)
        
        # Update transitive dependencies
        self._update_transitive(component)
    
    def remove_dependency(
        self,
        component: str,
        depends_on: str,
    ) -> bool:
        """Remove a dependency."""
        if component not in self._dependencies:
            return False
        if depends_on not in self._dependencies[component]:
            return False
        
        self._dependencies[component].remove(depends_on)
        self._update_transitive(component)
        return True
    
    def _update_transitive(self, component: str) -> None:
        """Update transitive dependencies."""
        visited: Set[str] = set()
        transitive: Set[str] = set()
        
        def collect(comp: str) -> None:
            if comp in visited:
                return
            visited.add(comp)
            
            for dep in self._dependencies.get(comp, set()):
                if dep != component:
                    transitive.add(dep)
                    collect(dep)
        
        for dep in self._dependencies.get(component, set()):
            collect(dep)
        
        self._transitive[component] = transitive
    
    def detect_cycles(self) -> List[List[str]]:
        """Detect circular dependencies."""
        cycles = []
        visited: Set[str] = set()
        rec_stack: List[str] = []
        
        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.append(node)
            
            for dep in self._dependencies.get(node, set()):
                if dep not in visited:
                    if dfs(dep):
                        return True
                elif dep in rec_stack:
                    # Found cycle
                    cycle_start = rec_stack.index(dep)
                    cycles.append(rec_stack[cycle_start:] + [dep])
                    return True
            
            rec_stack.pop()
            return False
        
        for component in self._dependencies:
            if component not in visited:
                dfs(component)
        
        return cycles
    
    def analyze(self, component: str) -> DependencyAnalysis:
        """Analyze dependencies for a component."""
        direct = self._dependencies.get(component, set())
        transitive = self._transitive.get(component, set())
        
        issues = []
        recommendations = []
        
        # Check for excessive dependencies
        if len(direct) > self._max_direct_deps:
            issues.append(DependencyIssue.EXCESSIVE)
            recommendations.append(f"Reduce direct dependencies from {len(direct)} to <={self._max_direct_deps}")
        
        # Check for circular dependencies
        cycles = self.detect_cycles()
        for cycle in cycles:
            if component in cycle:
                issues.append(DependencyIssue.CIRCULAR)
                recommendations.append(f"Break circular dependency: {' -> '.join(cycle)}")
                break
        
        return DependencyAnalysis(
            analysis_id=str(uuid.uuid4()),
            component=component,
            direct_count=len(direct),
            transitive_count=len(transitive),
            issues=issues,
            recommendations=recommendations,
        )
    
    def optimize(self, component: str) -> List[DependencyChange]:
        """Optimize dependencies for a component."""
        analysis = self.analyze(component)
        changes = []
        
        for issue in analysis.issues:
            change = self._fix_issue(component, issue)
            if change:
                changes.append(change)
                self._changes.append(change)
        
        return changes
    
    def _fix_issue(
        self,
        component: str,
        issue: DependencyIssue,
    ) -> Optional[DependencyChange]:
        """Fix a dependency issue."""
        if issue == DependencyIssue.CIRCULAR:
            # Break cycle by removing weakest link
            cycles = self.detect_cycles()
            for cycle in cycles:
                if component in cycle:
                    # Remove last dependency in cycle
                    from_comp = cycle[-2]
                    to_comp = cycle[-1]
                    self.remove_dependency(from_comp, to_comp)
                    
                    return DependencyChange(
                        change_id=str(uuid.uuid4()),
                        issue=issue,
                        component=from_comp,
                        dependency=to_comp,
                        action="remove",
                        reason="Break circular dependency",
                    )
        
        elif issue == DependencyIssue.EXCESSIVE:
            # Identify least-used dependency
            deps = list(self._dependencies.get(component, set()))
            if deps:
                # Remove first (simulated least important)
                dep_to_remove = deps[0]
                self.remove_dependency(component, dep_to_remove)
                
                return DependencyChange(
                    change_id=str(uuid.uuid4()),
                    issue=issue,
                    component=component,
                    dependency=dep_to_remove,
                    action="remove",
                    reason="Reduce excessive dependencies",
                )
        
        return None
    
    def get_dependency_graph(self) -> Dict[str, Any]:
        """Get the dependency graph."""
        return {
            "nodes": list(self._dependencies.keys()),
            "edges": [
                {"from": comp, "to": dep}
                for comp, deps in self._dependencies.items()
                for dep in deps
            ],
        }
    
    def get_most_depended(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most depended-upon components."""
        dependents: Dict[str, int] = {}
        
        for comp, deps in self._dependencies.items():
            for dep in deps:
                dependents[dep] = dependents.get(dep, 0) + 1
        
        sorted_deps = sorted(dependents.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {"component": comp, "dependents": count}
            for comp, count in sorted_deps[:limit]
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get dependency optimizer statistics."""
        total_direct = sum(len(deps) for deps in self._dependencies.values())
        total_transitive = sum(len(deps) for deps in self._transitive.values())
        cycles = self.detect_cycles()
        
        return {
            "components": len(self._dependencies),
            "total_direct_deps": total_direct,
            "total_transitive_deps": total_transitive,
            "circular_dependencies": len(cycles),
            "total_changes": len(self._changes),
        }
