"""
DecisionOS - Production-Grade Deterministic Decision Engine
============================================================

A mission-critical decision system designed for SaaS, government, finance,
safety-critical automation, and AI agent orchestration.

Key Guarantees:
- Deterministic: Same inputs always produce same outputs
- Auditable: Full cryptographic audit trails
- Adversarially Resilient: Defends against manipulation
- Legally Defensible: Explainable and replay-capable
- No Hidden Side Effects: All IO and randomness is injected

Public API:
    from decisionos import DecisionEngine, Config
    
    engine = DecisionEngine(config)
    outcome = engine.decide(inputs)
    
For full documentation, see ARCHITECTURE.md

Version: 1.0.0
License: Dual (Open Core + Enterprise)
"""

__version__ = "1.0.0"
__author__ = "ITT++ Team"
__license__ = "Dual: Apache 2.0 (Core) + Proprietary (Enterprise)"

# Public API - Core (OSS)
from decisionos.core.engine import DecisionEngine
from decisionos.core.config import Config, ConfigBuilder
from decisionos.core.contracts import (
    DecisionInput,
    DecisionOutput,
    DecisionContext,
)
from decisionos.core.errors import (
    DecisionOSError,
    ConfigurationError,
    ValidationError,
    DeadlockError,
    AuditError,
)

# Public API - Module Access (Advanced)
from decisionos import (
    conflict_detection,
    weighting,
    deadlock,
    escalation,
    resolution,
    audit,
    learning,
    adversarial,
    governance,
)

# Version exports
__all__ = [
    # Core API
    "DecisionEngine",
    "Config",
    "ConfigBuilder",
    
    # Contracts
    "DecisionInput",
    "DecisionOutput",
    "DecisionContext",
    
    # Errors
    "DecisionOSError",
    "ConfigurationError",
    "ValidationError",
    "DeadlockError",
    "AuditError",
    
    # Modules (for advanced usage)
    "conflict_detection",
    "weighting",
    "deadlock",
    "escalation",
    "resolution",
    "audit",
    "learning",
    "adversarial",
    "governance",
    
    # Metadata
    "__version__",
]
