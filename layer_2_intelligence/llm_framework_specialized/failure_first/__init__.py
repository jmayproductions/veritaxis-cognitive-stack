"""
Failure-First Architecture Pack (FFAP)

Production-grade failure-first architecture principles and patterns.

Features:
  • Failure taxonomy & classification
  • Axiom-based architecture
  • Audit trail generation
  • Failure mode analysis
  • Recovery pattern library
  • Architecture validation
  • Compliance verification

Core Axioms:
  1. All systems fail
  2. Failures must be classified
  3. Detection before explanation
  4. Graceful degradation required
  5. Audit trails mandatory
  6. Recovery plans documented

Use Cases:
  • Mission-critical systems
  • Financial applications
  • Healthcare systems
  • Compliance-heavy domains
  • High-availability services
"""

__version__ = "1.0.0"

# Core FFAP
try:
    from .ffap import FailureFirstArchitect, FailureTaxonomy
except ImportError:
    FailureFirstArchitect = None

__all__ = [
    "FailureFirstArchitect",
    "FailureTaxonomy",
]
