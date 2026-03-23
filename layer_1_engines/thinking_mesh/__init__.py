"""
Thinking Mesh Engine — orchestrates multiple thinking modules synergistically.
Ported from Parmenion/Agents/thinking_module/
"""

from .base import ThinkingModule, ThinkingOutput, Contradiction, BeliefState, CompositeThinkingModule
from .mesh_engine import ThinkingMeshEngine
from .thinking_types import (
    QuantumThinkingModule,
    CriticalThinkingModule,
    LateralThinkingModule,
    SystemsThinkingModule,
    ProbabilisticThinkingModule,
    BinaryThinkingModule,
    RecursiveThinkingModule,
    DialecticalThinkingModule,
    AbductiveThinkingModule,
    AnalogicalThinkingModule,
    CausalThinkingModule,
    AdversarialThinkingModule,
    TemporalThinkingModule,
    ReflexiveThinkingModule,
    SyntheticThinkingModule,
    EthicalThinkingModule,
    RelationalThinkingModule,
    TributaryThinkingModule,
    SpectrumThinkingModule,
)

_MODULE_REGISTRY = {
    "quantum":        QuantumThinkingModule,
    "critical":       CriticalThinkingModule,
    "lateral":        LateralThinkingModule,
    "systems":        SystemsThinkingModule,
    "probabilistic":  ProbabilisticThinkingModule,
    "binary":         BinaryThinkingModule,
    "recursive":      RecursiveThinkingModule,
    "dialectical":    DialecticalThinkingModule,
    "abductive":      AbductiveThinkingModule,
    "analogical":     AnalogicalThinkingModule,
    # Wave 27
    "causal":         CausalThinkingModule,
    "adversarial":    AdversarialThinkingModule,
    "temporal":       TemporalThinkingModule,
    "reflexive":      ReflexiveThinkingModule,
    "synthetic":      SyntheticThinkingModule,
    "ethical":        EthicalThinkingModule,
    "relational":     RelationalThinkingModule,
    "tributary":      TributaryThinkingModule,
    "spectrum":       SpectrumThinkingModule,
}


def create_thinking_mesh(*module_names: str, fusion_strategy: str = "weighted_average") -> ThinkingMeshEngine:
    """
    Factory — create a ThinkingMeshEngine with the named modules.

    Usage::

        mesh = create_thinking_mesh("quantum", "critical")
        mesh = create_thinking_mesh("quantum", "critical", fusion_strategy="consensus")
    """
    modules = []
    for name in module_names:
        cls = _MODULE_REGISTRY.get(name.lower())
        if cls is None:
            raise ValueError(f"Unknown thinking module: '{name}'. Available: {list(_MODULE_REGISTRY)}")
        modules.append(cls())

    engine = ThinkingMeshEngine(modules=modules)
    engine.set_fusion_strategy(fusion_strategy)
    return engine


def quick_think(input_data, *module_names: str) -> dict:
    """
    One-shot helper: ingest → reason → return fused dict.

    Usage::

        result = quick_think("Some input", "quantum")
        result = quick_think("Some input", "quantum", "critical")
    """
    if not module_names:
        module_names = ("quantum",)
    mesh = create_thinking_mesh(*module_names)
    mesh.ingest_all(input_data)
    output = mesh.reason_mesh()
    return output.to_dict()


__all__ = [
    # Base classes
    "ThinkingModule",
    "ThinkingOutput",
    "Contradiction",
    "BeliefState",
    "CompositeThinkingModule",
    # Engine
    "ThinkingMeshEngine",
    # Thinking types (original)
    "QuantumThinkingModule",
    "CriticalThinkingModule",
    "LateralThinkingModule",
    "SystemsThinkingModule",
    "ProbabilisticThinkingModule",
    "BinaryThinkingModule",
    "RecursiveThinkingModule",
    "DialecticalThinkingModule",
    "AbductiveThinkingModule",
    "AnalogicalThinkingModule",
    # Wave 27 extended
    "CausalThinkingModule",
    "AdversarialThinkingModule",
    "TemporalThinkingModule",
    "ReflexiveThinkingModule",
    "SyntheticThinkingModule",
    "EthicalThinkingModule",
    "RelationalThinkingModule",
    "TributaryThinkingModule",
    "SpectrumThinkingModule",
    # Factories
    "create_thinking_mesh",
    "quick_think",
]
