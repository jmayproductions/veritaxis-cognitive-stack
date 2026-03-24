"""
Enterprise Decision System - Deterministic Decision Engine

Integrated from Decision OS - production-grade deterministic decision engine
for mission-critical applications where explainability, auditability, and
adversarial resilience are non-negotiable.

Core Guarantee: Same inputs → Same outputs. Always. Even years later.

Features:
  • Deterministic decision engine
  • Full audit trail generation
  • Adversarial resilience
  • Conflict detection
  • Escalation management
  • Deadlock detection
  • Formal verification
  • ML-based learning (truth-preserving)
  • Human governance integration

Use Cases:
  • Financial decisions (trading, fraud detection)
  • Compliance and regulatory
  • Safety-critical systems
  • AI agent orchestration
  • Legal determinations
"""

__version__ = "1.0.0"

# Core decision engine
try:
    from .core.engine import DecisionEngine
    from .core.config import Config, DecisionConfig
    from .core.types import DecisionInput, DecisionOutput, Decision
except ImportError:
    DecisionEngine = None

# Conflict detection
try:
    from .conflict_detection import ConflictDetector, Conflict
except ImportError:
    ConflictDetector = None

# Adversarial resilience
try:
    from .adversarial import AdversarialDetector, AttackVector
except ImportError:
    AdversarialDetector = None

# Audit trails
try:
    from .audit import AuditTrail, AuditEntry, AuditLogger
except ImportError:
    AuditTrail = None

# Governance
try:
    from .governance import GovernanceEngine, Policy, PolicyEnforcer
except ImportError:
    GovernanceEngine = None

# Escalation
try:
    from .escalation import EscalationEngine, EscalationPath
except ImportError:
    EscalationEngine = None

# Deadlock detection
try:
    from .deadlock import DeadlockDetector, DeadlockAnalysis
except ImportError:
    DeadlockDetector = None

# Formal verification
try:
    from .formal import FormalVerifier, Proof, Invariant
except ImportError:
    FormalVerifier = None

# Learning (truth-preserving ML)
try:
    from .learning import LearningEngine, Observation
except ImportError:
    LearningEngine = None


def get_decision_engine(config=None):
    """Get a configured decision engine instance."""
    if DecisionEngine is None:
        raise ImportError("DecisionEngine not available")
    return DecisionEngine(config or Config.standard())


def get_conflict_detector():
    """Get a conflict detector instance."""
    if ConflictDetector is None:
        raise ImportError("ConflictDetector not available")
    return ConflictDetector()


def get_audit_trail():
    """Get an audit trail instance."""
    if AuditTrail is None:
        raise ImportError("AuditTrail not available")
    return AuditTrail()


def get_governance_engine():
    """Get a governance engine instance."""
    if GovernanceEngine is None:
        raise ImportError("GovernanceEngine not available")
    return GovernanceEngine()


__all__ = [
    # Core
    "DecisionEngine",
    "Config",
    "DecisionConfig",
    "DecisionInput",
    "DecisionOutput",
    "Decision",
    # Conflict
    "ConflictDetector",
    "Conflict",
    # Adversarial
    "AdversarialDetector",
    "AttackVector",
    # Audit
    "AuditTrail",
    "AuditEntry",
    "AuditLogger",
    # Governance
    "GovernanceEngine",
    "Policy",
    "PolicyEnforcer",
    # Escalation
    "EscalationEngine",
    "EscalationPath",
    # Deadlock
    "DeadlockDetector",
    "DeadlockAnalysis",
    # Formal
    "FormalVerifier",
    "Proof",
    "Invariant",
    # Learning
    "LearningEngine",
    "Observation",
    # Factory functions
    "get_decision_engine",
    "get_conflict_detector",
    "get_audit_trail",
    "get_governance_engine",
]
