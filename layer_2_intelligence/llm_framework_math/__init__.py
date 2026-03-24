"""
Advanced Mathematics and Formal Reasoning Module

Pure mathematics and formal reasoning capabilities:
- Abstract algebra
- Algebraic topology
- Category theory
- Differential geometry
- Functional analysis
- Graph theory
- Measure theory
- Number theory
- Topology
- Type theory
- Operator theory
- Homotopy type theory
- Harmonic analysis
- Set theory and set construction
- Neuro-symbolic integration
- Matrix theory (v6.1.0)
- Numerical computing (v6.1.0)
- Statistical analysis (v6.1.0)

Features:
  • Comprehensive mathematical foundations
  • Formal reasoning capabilities
  • Type-safe mathematical operations
  • Advanced topological reasoning
  • Matrix decompositions and eigenvalue analysis
  • Numerical computing primitives
  • Statistical inference and hypothesis testing
"""

__version__ = "1.1.0"

# Mathematics modules are available as subdirectories
# Access via: mathematics.abstract_algebra, mathematics.algebraic_topology, etc.
#
# Example:
#   from llm_framework.mathematics_advanced import abstract_algebra
#   from llm_framework.mathematics_advanced import category_theory
#   from llm_framework.mathematics_advanced import type_theory
#   from llm_framework.mathematics_advanced import matrix_theory
#   from llm_framework.mathematics_advanced import numerical_computing
#   from llm_framework.mathematics_advanced import statistical_analysis

# New mathematics modules (v6.1.0)
try:
    from . import matrix_theory
    from . import numerical_computing
    from . import statistical_analysis
except ImportError:
    pass

__all__ = [
    # The subdirectories contain the actual implementations:
    # abstract_algebra, algebraic_topology, category_theory,
    # differential_geometry, functional_analysis, graph_theory,
    # measure_theory, number_theory, topology, type_theory,
    # operator_theory, homotopy_type_theory, harmonic_analysis,
    # set_theory, set_construction, neuro_symbolic,
    # matrix_theory, numerical_computing, statistical_analysis
    "matrix_theory",
    "numerical_computing",
    "statistical_analysis",
]
