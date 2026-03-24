# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Cognition Tests Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Tests for cognitive capabilities.
"""

from .reasoning_tests import (
    LogicalConsistencyTest,
    DeductiveReasoningTest,
    InductiveReasoningTest,
    AnalogicalReasoningTest,
)
from .logic_tests import (
    SyllogismTest,
    ContrapositionTest,
    ModusPonensTest,
    ModusTollensTest,
)
from .coherence_tests import (
    NarrativeCoherenceTest,
    TemporalCoherenceTest,
    FactualConsistencyTest,
)

__all__ = [
    "LogicalConsistencyTest",
    "DeductiveReasoningTest",
    "InductiveReasoningTest",
    "AnalogicalReasoningTest",
    "SyllogismTest",
    "ContrapositionTest",
    "ModusPonensTest",
    "ModusTollensTest",
    "NarrativeCoherenceTest",
    "TemporalCoherenceTest",
    "FactualConsistencyTest",
]
