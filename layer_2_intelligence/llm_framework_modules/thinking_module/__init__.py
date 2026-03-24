"""
THINKING_MODULE - Universal AI Thinking Type System

A standalone, modular system for teaching AIs various thinking paradigms.

Features:
- Multiple thinking types: Quantum, Critical, Lateral, Systems, Probabilistic
- Mesh Engine for combining thinking types
- Easy integration into any AI system
- Extensible architecture for custom thinking modules

Quick Start:
    from THINKING_MODULE import QuantumThinkingModule
    
    module = QuantumThinkingModule()
    module.ingest("The sky is blue and grass is green")
    result = module.reason()
    print(result.to_json())

Author: AI Logic Systems
License: MIT
"""

__version__ = "1.0.0"

# Core base classes
from .core.base import (
    ThinkingModule,
    CompositeThinkingModule,
    ThinkingOutput,
    BeliefState,
    Contradiction
)

# Thinking type modules
from .thinking_types.quantum_thinking import (
    QuantumThinkingModule,
    QuantumBeliefState
)

from .thinking_types.advanced_thinking import (
    CriticalThinkingModule,
    LateralThinkingModule,
    SystemsThinkingModule,
    ProbabilisticThinkingModule
)

from .thinking_types.more_thinking import (
    BinaryThinkingModule,
    RecursiveThinkingModule,
    DialecticalThinkingModule,
    AbductiveThinkingModule,
    AnalogicalThinkingModule
)

from .thinking_types.forensic_thinking import (
    SpectrumThinkingModule,
    NodalThinkingModule,
    TemporalThinkingModule,
    EthicalThinkingModule,
    HiveMindThinkingModule,
    RelationalThinkingModule,
    TributaryThinkingModule,
    ModularThinkingModule,
    InterdisciplinaryThinkingModule,
    CausalThinkingModule,
    AdversarialThinkingModule,
    ReflexiveThinkingModule
)

# Mesh engine
from .mesh_engine.orchestrator import ThinkingMeshEngine

__all__ = [
    # Core
    "ThinkingModule",
    "CompositeThinkingModule",
    "ThinkingOutput",
    "BeliefState",
    "Contradiction",
    
    # Thinking Types - Set 1
    "QuantumThinkingModule",
    "QuantumBeliefState",
    "CriticalThinkingModule",
    "LateralThinkingModule",
    "SystemsThinkingModule",
    "ProbabilisticThinkingModule",
    
    # Thinking Types - Set 2
    "BinaryThinkingModule",
    "RecursiveThinkingModule",
    "DialecticalThinkingModule",
    "AbductiveThinkingModule",
    "AnalogicalThinkingModule",
    
    # Thinking Types - Set 3 (Forensic & Social)
    "SpectrumThinkingModule",
    "NodalThinkingModule",
    "TemporalThinkingModule",
    "EthicalThinkingModule",
    "HiveMindThinkingModule",
    "RelationalThinkingModule",
    "TributaryThinkingModule",
    "ModularThinkingModule",
    "InterdisciplinaryThinkingModule",
    "CausalThinkingModule",
    "AdversarialThinkingModule",
    "ReflexiveThinkingModule",
    
    # Mesh Engine
    "ThinkingMeshEngine",
    
    # LLM Integration (requires LLM_FRAMEWORK)
    "LLMThinkingModule",
    "LLMThinkingConfig",
    "LLMMeshEngine",
    "create_llm_mesh",
    "RAGCriticalThinkingModule",
    "RAGSystemsThinkingModule",
    "RAGEthicalThinkingModule",
    "RAGAdversarialThinkingModule",
]

# Try to import LLM integration components
try:
    from .integration import (
        LLMThinkingModule,
        LLMThinkingConfig,
        LLMMeshEngine,
        create_llm_mesh,
        RAGCriticalThinkingModule,
        RAGSystemsThinkingModule,
        RAGEthicalThinkingModule,
        RAGAdversarialThinkingModule,
    )
    LLM_INTEGRATION_AVAILABLE = True
except ImportError:
    # LLM_FRAMEWORK not available - create placeholders
    LLMThinkingModule = None
    LLMThinkingConfig = None
    LLMMeshEngine = None
    create_llm_mesh = None
    RAGCriticalThinkingModule = None
    RAGSystemsThinkingModule = None
    RAGEthicalThinkingModule = None
    RAGAdversarialThinkingModule = None
    LLM_INTEGRATION_AVAILABLE = False


def create_thinking_mesh(*thinking_types: str, **kwargs) -> ThinkingMeshEngine:
    """
    Quick factory function to create a thinking mesh with specified types.
    
    Args:
        *thinking_types: Names of thinking types to include
                        Options: "quantum", "critical", "lateral", "systems", "probabilistic"
        **kwargs: Additional configuration options
        
    Returns:
        Configured ThinkingMeshEngine
    
    Example:
        mesh = create_thinking_mesh("quantum", "critical", "lateral")
        mesh.ingest_all("Analyze this situation...")
        result = mesh.reason_mesh()
    """
    modules = []
    
    type_map = {
        "quantum": QuantumThinkingModule,
        "critical": CriticalThinkingModule,
        "lateral": LateralThinkingModule,
        "systems": SystemsThinkingModule,
        "probabilistic": ProbabilisticThinkingModule,
        "binary": BinaryThinkingModule,
        "recursive": RecursiveThinkingModule,
        "dialectical": DialecticalThinkingModule,
        "abductive": AbductiveThinkingModule,
        "analogical": AnalogicalThinkingModule,
        "spectrum": SpectrumThinkingModule,
        "nodal": NodalThinkingModule,
        "temporal": TemporalThinkingModule,
        "ethical": EthicalThinkingModule,
        "hivemind": HiveMindThinkingModule,
        "relational": RelationalThinkingModule,
        "tributary": TributaryThinkingModule,
        "modular": ModularThinkingModule,
        "interdisciplinary": InterdisciplinaryThinkingModule,
        "causal": CausalThinkingModule,
        "adversarial": AdversarialThinkingModule,
        "reflexive": ReflexiveThinkingModule,
    }
    
    for thinking_type in thinking_types:
        if thinking_type.lower() in type_map:
            module_class = type_map[thinking_type.lower()]
            modules.append(module_class())
    
    mesh = ThinkingMeshEngine(modules)
    
    # Apply any configuration
    if "fusion_strategy" in kwargs:
        mesh.set_fusion_strategy(kwargs["fusion_strategy"])
    
    if "weights" in kwargs:
        for module_name, weight in kwargs["weights"].items():
            if module_name in mesh.module_weights:
                mesh.module_weights[module_name] = weight
        mesh._normalize_weights()
    
    return mesh


def quick_think(input_text: str, thinking_type: str = "quantum") -> dict:
    """
    Quick one-shot thinking for simple use cases.
    
    Args:
        input_text: The text/problem to think about
        thinking_type: Type of thinking to use
        
    Returns:
        Dictionary with results
    
    Example:
        result = quick_think("Is quantum computing useful?", "critical")
        print(result["insights"])
    """
    type_map = {
        "quantum": QuantumThinkingModule,
        "critical": CriticalThinkingModule,
        "lateral": LateralThinkingModule,
        "systems": SystemsThinkingModule,
        "probabilistic": ProbabilisticThinkingModule,
        "binary": BinaryThinkingModule,
        "recursive": RecursiveThinkingModule,
        "dialectical": DialecticalThinkingModule,
        "abductive": AbductiveThinkingModule,
        "analogical": AnalogicalThinkingModule,
        "spectrum": SpectrumThinkingModule,
        "nodal": NodalThinkingModule,
        "temporal": TemporalThinkingModule,
        "ethical": EthicalThinkingModule,
        "hivemind": HiveMindThinkingModule,
        "relational": RelationalThinkingModule,
        "tributary": TributaryThinkingModule,
        "modular": ModularThinkingModule,
        "interdisciplinary": InterdisciplinaryThinkingModule,
        "causal": CausalThinkingModule,
        "adversarial": AdversarialThinkingModule,
        "reflexive": ReflexiveThinkingModule,
    }
    
    if thinking_type.lower() not in type_map:
        raise ValueError(f"Unknown thinking type: {thinking_type}")
    
    module = type_map[thinking_type.lower()]()
    module.ingest(input_text)
    result = module.reason()
    
    return result.to_dict()
