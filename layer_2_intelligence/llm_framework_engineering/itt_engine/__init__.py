"""
ITT++ Engine - If-This-Then-That++ Deterministic Rule Engine

Production-grade deterministic rule engine with conflict resolution,
deadlock detection, and human governance.

Features:
  • Deterministic rule execution
  • Conflict detection & resolution
  • Deadlock detection
  • Priority-based arbitration
  • Human governance loops
  • Audit trail generation
  • Rule versioning
  • Safety hardening

Architecture:
  • 14 canonical conflict types
  • 6 weight components
  • 10 deadlock types
  • 6 escalation classes
  • 7 resolution strategies

Use Cases:
  • Business rule engines
  • Decision automation
  • Workflow orchestration
  • Policy enforcement
  • Event-driven systems
"""

__version__ = "1.0.0"

# Core ITT++ engine
try:
    from .itt_engine import ITTEngine, Rule, RuleSet
except ImportError:
    ITTEngine = None

# Rule authoring
try:
    from .rule_builder import RuleBuilder
except ImportError:
    RuleBuilder = None

__all__ = [
    "ITTEngine",
    "Rule",
    "RuleSet",
    "RuleBuilder",
]
