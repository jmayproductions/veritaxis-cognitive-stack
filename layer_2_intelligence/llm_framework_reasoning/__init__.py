"""
Advanced Reasoning and Logic Module

Comprehensive reasoning and formal logic system including:
- Advanced causal reasoning
- Temporal reasoning
- Hypothesis generation
- Self-improvement mechanisms
- Formal logic systems (propositional, first-order, proof theory)
- Type theory and type checking
- Neuro-symbolic integration

Features:
  • Causal inference and reasoning
  • Temporal constraint handling
  • Hypothesis generation and testing
  • Self-improving systems
  • Full formal logic support
  • Type-safe reasoning
"""

__version__ = "1.0.0"

try:
    from .advanced_reasoning import AdvancedReasoningModule
except ImportError:
    AdvancedReasoningModule = None

try:
    from .causal_reasoning import CausalReasoningModule
except ImportError:
    CausalReasoningModule = None

try:
    from .temporal_reasoning import TemporalReasoningModule
except ImportError:
    TemporalReasoningModule = None

try:
    from .hypothesis_generation import HypothesisGenerationModule
except ImportError:
    HypothesisGenerationModule = None

try:
    from .self_improvement import SelfImprovementModule
except ImportError:
    SelfImprovementModule = None

# Formal logic directories will be available as subdirectories
# Access via: reasoning.propositional_logic, reasoning.first_order_logic, etc.


def get_causal_reasoner():
    """Get a causal reasoning module instance."""
    if CausalReasoningModule is None:
        raise ImportError("CausalReasoningModule not available")
    return CausalReasoningModule()


def get_temporal_reasoner():
    """Get a temporal reasoning module instance."""
    if TemporalReasoningModule is None:
        raise ImportError("TemporalReasoningModule not available")
    return TemporalReasoningModule()


def get_hypothesis_generator():
    """Get a hypothesis generation module instance."""
    if HypothesisGenerationModule is None:
        raise ImportError("HypothesisGenerationModule not available")
    return HypothesisGenerationModule()


def get_self_improver():
    """Get a self-improvement module instance."""
    if SelfImprovementModule is None:
        raise ImportError("SelfImprovementModule not available")
    return SelfImprovementModule()


def get_advanced_reasoner():
    """Get an advanced reasoning module instance."""
    if AdvancedReasoningModule is None:
        raise ImportError("AdvancedReasoningModule not available")
    return AdvancedReasoningModule()


__all__ = [
    "AdvancedReasoningModule",
    "CausalReasoningModule",
    "TemporalReasoningModule",
    "HypothesisGenerationModule",
    "SelfImprovementModule",
    "get_causal_reasoner",
    "get_temporal_reasoner",
    "get_hypothesis_generator",
    "get_self_improver",
    "get_advanced_reasoner",
    # New subdirectories (v6.1.0):
    # logical_reasoning, temporal
]

# New reasoning modules (v6.1.0)
try:
    from . import logical_reasoning
    from . import temporal
except ImportError:
    pass
