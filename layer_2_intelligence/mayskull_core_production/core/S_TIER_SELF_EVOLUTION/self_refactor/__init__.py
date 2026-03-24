# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Self-Refactor Package
# ═══════════════════════════════════════════════════════════════════════════════

from .refactor_engine import RefactorEngine, RefactorType, RefactorResult
from .structure_optimizer import StructureOptimizer, StructurePattern, StructureChange
from .complexity_reducer import ComplexityReducer, ComplexityMetric, ReductionStrategy
from .dependency_optimizer import DependencyOptimizer, DependencyType, DependencyChange
from .modularity_engine import ModularityEngine, ModulePattern, ModularityScore

__all__ = [
    "RefactorEngine", "RefactorType", "RefactorResult",
    "StructureOptimizer", "StructurePattern", "StructureChange",
    "ComplexityReducer", "ComplexityMetric", "ReductionStrategy",
    "DependencyOptimizer", "DependencyType", "DependencyChange",
    "ModularityEngine", "ModulePattern", "ModularityScore",
]
