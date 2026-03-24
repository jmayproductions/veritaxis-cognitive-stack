# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Modularity Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class ModulePattern(str, Enum):
    """Module patterns."""
    COHESIVE = "cohesive"        # High internal cohesion
    LOOSELY_COUPLED = "loosely_coupled"  # Low external coupling
    ENCAPSULATED = "encapsulated"  # Well-defined interface
    COMPOSABLE = "composable"    # Can be combined
    REUSABLE = "reusable"        # Can be reused


class ModuleProblem(str, Enum):
    """Module problems."""
    LOW_COHESION = "low_cohesion"
    HIGH_COUPLING = "high_coupling"
    LEAKY_ABSTRACTION = "leaky_abstraction"
    FEATURE_ENVY = "feature_envy"
    GOD_MODULE = "god_module"


@dataclass
class ModularityScore:
    """A modularity score."""
    score_id: str
    module: str
    cohesion: float
    coupling: float
    encapsulation: float
    composability: float
    overall: float
    patterns: List[ModulePattern]
    problems: List[ModuleProblem]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ModularityChange:
    """A modularity change."""
    change_id: str
    module: str
    problem: ModuleProblem
    action: str
    impact: str
    timestamp: datetime = field(default_factory=datetime.now)


class ModularityEngine:
    """
    Engine for managing system modularity.
    
    Ensures:
    - High cohesion
    - Low coupling
    - Clean interfaces
    - Composability
    """
    
    def __init__(self):
        self._modules: Dict[str, Dict[str, Any]] = {}
        self._interfaces: Dict[str, Set[str]] = {}
        self._internal: Dict[str, Set[str]] = {}
        self._scores: List[ModularityScore] = []
        self._changes: List[ModularityChange] = []
    
    def define_module(
        self,
        name: str,
        interface: Optional[Set[str]] = None,
        internal: Optional[Set[str]] = None,
        dependencies: Optional[Set[str]] = None,
    ) -> None:
        """Define a module."""
        self._modules[name] = {
            "dependencies": dependencies or set(),
            "size": len(interface or set()) + len(internal or set()),
        }
        self._interfaces[name] = interface or set()
        self._internal[name] = internal or set()
    
    def score(self, module: str) -> ModularityScore:
        """Score modularity for a module."""
        if module not in self._modules:
            return ModularityScore(
                score_id=str(uuid.uuid4()),
                module=module,
                cohesion=0.0,
                coupling=0.0,
                encapsulation=0.0,
                composability=0.0,
                overall=0.0,
                patterns=[],
                problems=[ModuleProblem.LOW_COHESION],
            )
        
        cohesion = self._calculate_cohesion(module)
        coupling = self._calculate_coupling(module)
        encapsulation = self._calculate_encapsulation(module)
        composability = self._calculate_composability(module)
        
        overall = (cohesion + (1 - coupling) + encapsulation + composability) / 4
        
        patterns = self._detect_patterns(cohesion, coupling, encapsulation, composability)
        problems = self._detect_problems(cohesion, coupling, encapsulation, module)
        
        score = ModularityScore(
            score_id=str(uuid.uuid4()),
            module=module,
            cohesion=cohesion,
            coupling=coupling,
            encapsulation=encapsulation,
            composability=composability,
            overall=overall,
            patterns=patterns,
            problems=problems,
        )
        
        self._scores.append(score)
        return score
    
    def _calculate_cohesion(self, module: str) -> float:
        """Calculate cohesion score."""
        interface = self._interfaces.get(module, set())
        internal = self._internal.get(module, set())
        
        if not interface and not internal:
            return 0.5
        
        # Higher ratio of internal to interface = higher cohesion
        total = len(interface) + len(internal)
        if total == 0:
            return 0.5
        
        # Ideal: more internal than interface
        ratio = len(internal) / total
        return min(1.0, ratio + 0.3)
    
    def _calculate_coupling(self, module: str) -> float:
        """Calculate coupling score (lower is better)."""
        deps = self._modules.get(module, {}).get("dependencies", set())
        
        if not deps:
            return 0.0
        
        # More dependencies = higher coupling
        return min(1.0, len(deps) / 10)
    
    def _calculate_encapsulation(self, module: str) -> float:
        """Calculate encapsulation score."""
        interface = self._interfaces.get(module, set())
        internal = self._internal.get(module, set())
        
        if not internal:
            return 0.5
        
        # Good encapsulation: small interface, large internal
        if not interface:
            return 0.8
        
        ratio = len(internal) / (len(interface) + len(internal))
        return ratio
    
    def _calculate_composability(self, module: str) -> float:
        """Calculate composability score."""
        interface = self._interfaces.get(module, set())
        
        if not interface:
            return 0.3  # No interface = hard to compose
        
        # Well-defined interface = good composability
        return min(1.0, 0.5 + len(interface) * 0.1)
    
    def _detect_patterns(
        self,
        cohesion: float,
        coupling: float,
        encapsulation: float,
        composability: float,
    ) -> List[ModulePattern]:
        """Detect modularity patterns."""
        patterns = []
        
        if cohesion >= 0.7:
            patterns.append(ModulePattern.COHESIVE)
        if coupling <= 0.3:
            patterns.append(ModulePattern.LOOSELY_COUPLED)
        if encapsulation >= 0.7:
            patterns.append(ModulePattern.ENCAPSULATED)
        if composability >= 0.6:
            patterns.append(ModulePattern.COMPOSABLE)
        if cohesion >= 0.6 and coupling <= 0.4 and encapsulation >= 0.6:
            patterns.append(ModulePattern.REUSABLE)
        
        return patterns
    
    def _detect_problems(
        self,
        cohesion: float,
        coupling: float,
        encapsulation: float,
        module: str,
    ) -> List[ModuleProblem]:
        """Detect modularity problems."""
        problems = []
        
        if cohesion < 0.4:
            problems.append(ModuleProblem.LOW_COHESION)
        if coupling > 0.6:
            problems.append(ModuleProblem.HIGH_COUPLING)
        if encapsulation < 0.4:
            problems.append(ModuleProblem.LEAKY_ABSTRACTION)
        
        # Check for god module
        size = self._modules.get(module, {}).get("size", 0)
        if size > 20:
            problems.append(ModuleProblem.GOD_MODULE)
        
        return problems
    
    def optimize(self, module: str) -> List[ModularityChange]:
        """Optimize modularity for a module."""
        score = self.score(module)
        changes = []
        
        for problem in score.problems:
            change = self._fix_problem(module, problem)
            if change:
                changes.append(change)
                self._changes.append(change)
        
        return changes
    
    def _fix_problem(
        self,
        module: str,
        problem: ModuleProblem,
    ) -> Optional[ModularityChange]:
        """Fix a modularity problem."""
        actions = {
            ModuleProblem.LOW_COHESION: "Extract unrelated functionality to separate module",
            ModuleProblem.HIGH_COUPLING: "Introduce abstraction layer to reduce dependencies",
            ModuleProblem.LEAKY_ABSTRACTION: "Hide implementation details, expose only interface",
            ModuleProblem.FEATURE_ENVY: "Move functionality to the module it interacts with most",
            ModuleProblem.GOD_MODULE: "Split into multiple focused modules",
        }
        
        action = actions.get(problem, "Review and refactor")
        
        return ModularityChange(
            change_id=str(uuid.uuid4()),
            module=module,
            problem=problem,
            action=action,
            impact="moderate",
        )
    
    def get_modular_ranking(self) -> List[Dict[str, Any]]:
        """Get modules ranked by modularity."""
        rankings = []
        
        for module in self._modules:
            score = self.score(module)
            rankings.append({
                "module": module,
                "overall": score.overall,
                "cohesion": score.cohesion,
                "coupling": score.coupling,
                "patterns": [p.value for p in score.patterns],
                "problems": [p.value for p in score.problems],
            })
        
        rankings.sort(key=lambda x: x["overall"], reverse=True)
        return rankings
    
    def get_stats(self) -> Dict[str, Any]:
        """Get modularity engine statistics."""
        avg_cohesion = 0.0
        avg_coupling = 0.0
        
        if self._scores:
            avg_cohesion = sum(s.cohesion for s in self._scores) / len(self._scores)
            avg_coupling = sum(s.coupling for s in self._scores) / len(self._scores)
        
        return {
            "total_modules": len(self._modules),
            "total_scores": len(self._scores),
            "total_changes": len(self._changes),
            "avg_cohesion": avg_cohesion,
            "avg_coupling": avg_coupling,
        }
