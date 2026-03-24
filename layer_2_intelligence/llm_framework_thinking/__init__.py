"""
Advanced Thinking Module - Multiple Thinking Paradigms and Mesh Engine

Integrates the thinking_module into llm_framework, providing:
- Quantum thinking
- Critical thinking
- Lateral thinking
- Systems thinking
- Probabilistic thinking
- Mesh engine for combining thinking types
- Custom thinking module support

Features:
  • Multiple thinking types for different problem domains
  • Mesh engine for combining complementary thinking approaches
  • Belief state management and contradiction handling
  • Extensible architecture for custom thinking modules
"""

__version__ = "1.0.0"

try:
    from .core.base import (
        ThinkingModule,
        CompositeThinkingModule,
        ThinkingOutput,
        BeliefState,
        Contradiction
    )
except ImportError:
    ThinkingModule = None
    CompositeThinkingModule = None
    ThinkingOutput = None
    BeliefState = None
    Contradiction = None

try:
    from .thinking_types.quantum_thinking import (
        QuantumThinkingModule,
        QuantumBeliefState
    )
except ImportError:
    QuantumThinkingModule = None

try:
    from .thinking_types.advanced_thinking import (
        CriticalThinkingModule,
        LateralThinkingModule,
        SystemsThinkingModule,
        ProbabilisticThinkingModule
    )
except ImportError:
    CriticalThinkingModule = None
    LateralThinkingModule = None
    SystemsThinkingModule = None
    ProbabilisticThinkingModule = None

try:
    from .mesh_engine.core import (
        MeshEngine,
        ThinkingMesh,
        MeshStrategy
    )
except ImportError:
    MeshEngine = None
    ThinkingMesh = None
    MeshStrategy = None


def create_quantum_thinker(config=None):
    """Create a quantum thinking module instance."""
    if QuantumThinkingModule is None:
        raise ImportError("QuantumThinkingModule not available")
    return QuantumThinkingModule(config)


def create_critical_thinker(config=None):
    """Create a critical thinking module instance."""
    if CriticalThinkingModule is None:
        raise ImportError("CriticalThinkingModule not available")
    return CriticalThinkingModule(config)


def create_lateral_thinker(config=None):
    """Create a lateral thinking module instance."""
    if LateralThinkingModule is None:
        raise ImportError("LateralThinkingModule not available")
    return LateralThinkingModule(config)


def create_systems_thinker(config=None):
    """Create a systems thinking module instance."""
    if SystemsThinkingModule is None:
        raise ImportError("SystemsThinkingModule not available")
    return SystemsThinkingModule(config)


def create_probabilistic_thinker(config=None):
    """Create a probabilistic thinking module instance."""
    if ProbabilisticThinkingModule is None:
        raise ImportError("ProbabilisticThinkingModule not available")
    return ProbabilisticThinkingModule(config)


def create_thinking_mesh(thinking_modules, strategy=None):
    """Create a mesh engine that combines multiple thinking modules."""
    if MeshEngine is None:
        raise ImportError("MeshEngine not available")
    return MeshEngine(thinking_modules, strategy)


__all__ = [
    # Base classes
    "ThinkingModule",
    "CompositeThinkingModule",
    "ThinkingOutput",
    "BeliefState",
    "Contradiction",
    # Thinking types
    "QuantumThinkingModule",
    "CriticalThinkingModule",
    "LateralThinkingModule",
    "SystemsThinkingModule",
    "ProbabilisticThinkingModule",
    # Mesh engine
    "MeshEngine",
    "ThinkingMesh",
    "MeshStrategy",
    # Convenience functions
    "create_quantum_thinker",
    "create_critical_thinker",
    "create_lateral_thinker",
    "create_systems_thinker",
    "create_probabilistic_thinker",
    "create_thinking_mesh",
]
