# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Dependency Resolution
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class DependencyType(str, Enum):
    """Types of dependencies."""
    REQUIRES = "requires"
    BLOCKS = "blocks"
    OPTIONAL = "optional"
    CONFLICTS = "conflicts"


class DependencyStatus(str, Enum):
    """Status of a dependency."""
    PENDING = "pending"
    SATISFIED = "satisfied"
    BLOCKED = "blocked"
    FAILED = "failed"


@dataclass
class Dependency:
    """A dependency between tasks or agents."""
    dependency_id: str
    source_id: str
    target_id: str
    dep_type: DependencyType
    status: DependencyStatus = DependencyStatus.PENDING
    priority: int = 50
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResolutionResult:
    """Result of dependency resolution."""
    resolution_id: str
    ready_items: List[str]
    blocked_items: Dict[str, List[str]]  # item -> blocking deps
    execution_order: List[List[str]]  # Stages of parallel execution
    has_cycles: bool
    cycle_items: List[str]
    resolved_at: datetime


class DependencyResolver:
    """
    Resolves dependencies between items.
    
    Provides:
    - Dependency tracking
    - Cycle detection
    - Execution ordering
    """
    
    def __init__(self):
        self._dependencies: Dict[str, Dependency] = {}
        self._by_source: Dict[str, List[str]] = {}
        self._by_target: Dict[str, List[str]] = {}
        self._item_status: Dict[str, str] = {}
    
    def add_dependency(
        self,
        source_id: str,
        target_id: str,
        dep_type: DependencyType = DependencyType.REQUIRES,
        priority: int = 50,
    ) -> Dependency:
        """Add a dependency."""
        dep = Dependency(
            dependency_id=str(uuid.uuid4()),
            source_id=source_id,
            target_id=target_id,
            dep_type=dep_type,
            priority=priority,
        )
        
        self._dependencies[dep.dependency_id] = dep
        
        if source_id not in self._by_source:
            self._by_source[source_id] = []
        self._by_source[source_id].append(dep.dependency_id)
        
        if target_id not in self._by_target:
            self._by_target[target_id] = []
        self._by_target[target_id].append(dep.dependency_id)
        
        return dep
    
    def remove_dependency(self, dependency_id: str) -> bool:
        """Remove a dependency."""
        if dependency_id not in self._dependencies:
            return False
        
        dep = self._dependencies[dependency_id]
        del self._dependencies[dependency_id]
        
        self._by_source[dep.source_id].remove(dependency_id)
        self._by_target[dep.target_id].remove(dependency_id)
        
        return True
    
    def get_dependencies(self, source_id: str) -> List[Dependency]:
        """Get dependencies for a source."""
        dep_ids = self._by_source.get(source_id, [])
        return [self._dependencies[did] for did in dep_ids if did in self._dependencies]
    
    def get_dependents(self, target_id: str) -> List[Dependency]:
        """Get items dependent on target."""
        dep_ids = self._by_target.get(target_id, [])
        return [self._dependencies[did] for did in dep_ids if did in self._dependencies]
    
    def mark_completed(self, item_id: str) -> List[str]:
        """Mark item as completed and return newly ready items."""
        self._item_status[item_id] = "completed"
        
        # Update dependencies
        for dep_id in self._by_target.get(item_id, []):
            dep = self._dependencies.get(dep_id)
            if dep:
                dep.status = DependencyStatus.SATISFIED
        
        # Find newly ready items
        newly_ready = []
        for dep_id in self._by_target.get(item_id, []):
            dep = self._dependencies.get(dep_id)
            if dep and self.is_ready(dep.source_id):
                newly_ready.append(dep.source_id)
        
        return newly_ready
    
    def is_ready(self, item_id: str) -> bool:
        """Check if item has all dependencies satisfied."""
        deps = self.get_dependencies(item_id)
        
        for dep in deps:
            if dep.dep_type == DependencyType.REQUIRES:
                if dep.status != DependencyStatus.SATISFIED:
                    return False
            elif dep.dep_type == DependencyType.BLOCKS:
                if dep.status == DependencyStatus.PENDING:
                    return False
        
        return True
    
    def get_blocking_dependencies(self, item_id: str) -> List[Dependency]:
        """Get dependencies blocking an item."""
        deps = self.get_dependencies(item_id)
        
        blocking = []
        for dep in deps:
            if dep.dep_type == DependencyType.REQUIRES and dep.status != DependencyStatus.SATISFIED:
                blocking.append(dep)
            elif dep.dep_type == DependencyType.BLOCKS and dep.status == DependencyStatus.PENDING:
                blocking.append(dep)
        
        return blocking
    
    def detect_cycles(self) -> List[List[str]]:
        """Detect dependency cycles."""
        cycles = []
        visited = set()
        rec_stack = set()
        
        def dfs(item: str, path: List[str]) -> None:
            visited.add(item)
            rec_stack.add(item)
            path.append(item)
            
            for dep in self.get_dependencies(item):
                target = dep.target_id
                if target not in visited:
                    dfs(target, path)
                elif target in rec_stack:
                    # Found cycle
                    cycle_start = path.index(target)
                    cycles.append(path[cycle_start:] + [target])
            
            path.pop()
            rec_stack.remove(item)
        
        all_items = set(self._by_source.keys()) | set(self._by_target.keys())
        for item in all_items:
            if item not in visited:
                dfs(item, [])
        
        return cycles
    
    def resolve(self, items: List[str]) -> ResolutionResult:
        """Resolve dependencies and determine execution order."""
        # Detect cycles
        cycles = self.detect_cycles()
        cycle_items = set()
        for cycle in cycles:
            cycle_items.update(cycle)
        
        # Find ready and blocked items
        ready = []
        blocked = {}
        
        for item in items:
            if item in cycle_items:
                blocked[item] = ["cycle"]
            elif self.is_ready(item):
                ready.append(item)
            else:
                blocking = self.get_blocking_dependencies(item)
                blocked[item] = [d.target_id for d in blocking]
        
        # Determine execution order (topological sort with stages)
        execution_order = self._topological_stages(items, cycle_items)
        
        return ResolutionResult(
            resolution_id=str(uuid.uuid4()),
            ready_items=ready,
            blocked_items=blocked,
            execution_order=execution_order,
            has_cycles=len(cycles) > 0,
            cycle_items=list(cycle_items),
            resolved_at=datetime.now(),
        )
    
    def _topological_stages(
        self,
        items: List[str],
        exclude: Set[str],
    ) -> List[List[str]]:
        """Get execution stages (items in same stage can run in parallel)."""
        stages = []
        remaining = set(item for item in items if item not in exclude)
        completed = set()
        
        while remaining:
            stage = []
            for item in remaining:
                deps = self.get_dependencies(item)
                required = [
                    d.target_id for d in deps
                    if d.dep_type == DependencyType.REQUIRES
                ]
                
                if all(r in completed or r not in remaining for r in required):
                    stage.append(item)
            
            if not stage:
                # Remaining items have unresolvable deps
                break
            
            stages.append(stage)
            completed.update(stage)
            remaining -= set(stage)
        
        return stages
    
    def get_stats(self) -> Dict[str, Any]:
        """Get resolver statistics."""
        by_type = {}
        for dep in self._dependencies.values():
            t = dep.dep_type.value
            by_type[t] = by_type.get(t, 0) + 1
        
        return {
            "total_dependencies": len(self._dependencies),
            "by_type": by_type,
            "items_tracked": len(self._item_status),
            "has_cycles": len(self.detect_cycles()) > 0,
        }
