"""
adversarial - Self-Attack & Counterfactual Engine
===================================================

GAP 3: The System Learns by Trying to Break Itself

Every high-impact conclusion must survive an internal adversary.
If the system can't argue against itself, it doesn't understand itself.

Modules:
    attack_trace       - Immutable record of every attack
    adversarial_policy - When and how hard to attack
    counterfactual_generator - "What would make this false?"
    narrative_inverter - "Argue the opposite"
    assumption_breaker - "Which assumptions carried this answer?"
    failure_injection  - "What if this component lied/failed?"
    self_attack_engine - Master controller

NON-NEGOTIABLE LAWS:
    1. Every high-impact output runs adversarial before exiting
    2. Counterfactual generation is mandatory for claims above 0.8 confidence
    3. Adversarial results feed back into ConfidenceEnvelope
    4. No self-deception: if you can't break it, you don't understand it
"""

# Attack trace
from .attack_trace import (
    AttackTrace,
    AttackTraceEntry,
    AttackResult,
    Vulnerability,
    AttackType,
    AttackOutcome,
    create_trace,
)

# Policy
from .adversarial_policy import (
    AdversarialPolicy,
    AttackIntensity,
    create_policy,
)

# Counterfactual
from .counterfactual_generator import (
    CounterfactualGenerator,
    Counterfactual,
    CounterfactualType,
    CounterfactualResult,
    create_generator,
)

# Narrative inversion
from .narrative_inverter import (
    NarrativeInverter,
    InvertedNarrative,
    InversionStrength,
    InversionResult,
    create_inverter,
)

# Assumption breaking
from .assumption_breaker import (
    AssumptionBreaker,
    Assumption,
    AssumptionType,
    ImpactLevel,
    NegationResult,
    BreakingResult,
    create_breaker,
)

# Failure injection
from .failure_injection import (
    FailureInjection,
    FailureMode,
    InjectedFailure,
    InjectionResult,
    InjectionSuiteResult,
    create_injector,
)

# Master controller
from .self_attack_engine import (
    SelfAttackEngine,
    AttackSummary,
    create_engine,
    evaluate_output,
)


__all__ = [
    # Trace
    "AttackTrace",
    "AttackTraceEntry",
    "AttackResult",
    "Vulnerability",
    "AttackType",
    "AttackOutcome",
    "create_trace",
    # Policy
    "AdversarialPolicy",
    "AttackIntensity",
    "create_policy",
    # Counterfactual
    "CounterfactualGenerator",
    "Counterfactual",
    "CounterfactualType",
    "CounterfactualResult",
    "create_generator",
    # Narrative
    "NarrativeInverter",
    "InvertedNarrative",
    "InversionStrength",
    "InversionResult",
    "create_inverter",
    # Assumption
    "AssumptionBreaker",
    "Assumption",
    "AssumptionType",
    "ImpactLevel",
    "NegationResult",
    "BreakingResult",
    "create_breaker",
    # Injection
    "FailureInjection",
    "FailureMode",
    "InjectedFailure",
    "InjectionResult",
    "InjectionSuiteResult",
    "create_injector",
    # Engine
    "SelfAttackEngine",
    "AttackSummary",
    "create_engine",
    "evaluate_output",
]

__version__ = "1.0.0"
