# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED
# ═══════════════════════════════════════════════════════════════════════════════
# Cognitive QA / Validation / Regression / Trust Layer
#
# Purpose: Continuously test, validate, benchmark, and harden:
#   - Reasoning         - Memory           - Safety
#   - Agents            - Tools            - Hallucinations
#   - RAG               - Pipelines        - Trustworthiness
#   - Reliability       - Determinism      - Alignment
#   - Coherence         - Epistemic state
# ═══════════════════════════════════════════════════════════════════════════════

"""
S_TIER_INTELLIGENCE_TESTBED

DevOps for Cognition - Intelligence CI/CD

This testbed transforms S_TIER_LLM_CORE from a framework into a
Living Intelligence System with continuous validation.
"""

__version__ = "1.0.0"
__all__ = ["__version__"]

try:
    from .core import (
        IntelligenceTestbed,
        TestScheduler,
        TestOrchestrator,
        TestRegistry,
        TestRunner,
        TestContext,
        BaseTest,
        TestResult,
        TestCategory,
    )
    __all__.extend([
        "IntelligenceTestbed", "TestScheduler", "TestOrchestrator",
        "TestRegistry", "TestRunner", "TestContext",
        "BaseTest", "TestResult", "TestCategory",
    ])
except ImportError:
    pass

try:
    from .trust_engine import (
        TrustScorer,
        ConfidenceScorer,
        ReliabilityIndex,
        EpistemicScore,
        RiskModel,
        TrustReport,
    )
    __all__.extend([
        "TrustScorer", "ConfidenceScorer", "ReliabilityIndex",
        "EpistemicScore", "RiskModel", "TrustReport",
    ])
except ImportError:
    pass
