"""
LLM Framework Enterprise Edition
================================

Production-grade enterprise modules for mission-critical AI applications.

This package integrates TIER-1 (5) + TIER-2 (4) critical frameworks:

TIER-1 Enterprise Modules:
1. Decision System (from Decision OS)
   - Deterministic decision engine
   - Full audit trail generation
   - Adversarial resilience
   - Formal verification

2. Governance (from Conflict Resolution)
   - 8-layer conflict resolution
   - Human-in-the-loop governance
   - Weighted decision arbitration
   - Deadlock detection

3. Rule Engine (from If-This-Then-That++)
   - Rule-based decision making
   - Dynamic rule compilation
   - Preset management
   - Safety hardening

4. System Scaffolding (from Universal System Scaffolding)
   - Automated system generation
   - Architecture creation from specifications
   - Template-based scaffolding
   - Validation framework

3. Reliability (from Graceful Degradation Engine)
   - Graceful failover management
   - Multi-tenant safety
   - Circuit breaker patterns
   - Load shedding

4. Logic Compiler (from ULSG)
   - Specification-to-code compilation
   - Rule extraction
   - Multi-format code generation

5. Resilience (from Failsafe System)
   - Self-healing logic modules
   - Fault detection and recovery
   - Automatic rollback mechanisms

6. Licensing (from Marketplace Licensing) - TIER-2
   - License key management
   - Usage tracking & metering
   - Quota enforcement
   - Subscription management

Usage:
    from llm_framework.enterprise import (
        # Decision System
        decision_system,
        
        # Governance
        governance,
        
        # Reliability
        reliability,
        
        # Logic Compiler
        logic_compiler,
        
        # Resilience
        resilience,
    )
    
    # Or import specific components
    from llm_framework.enterprise.decision_system import DecisionEngine
    from llm_framework.enterprise.governance import ConflictDetector
    from llm_framework.enterprise.reliability import CircuitBreaker

Enterprise Guarantee:
    All enterprise modules are designed for deterministic, auditable,
    and production-ready deployment. Every decision can be traced,
    every conflict can be resolved, and every failure can be recovered.
"""

__version__ = "2.0.0"  # TIER-1 + TIER-2 licensing integration
__all__ = [
    "decision_system",
    "governance", 
    "reliability",
    "logic_compiler",
    "resilience",
    "licensing",  # TIER-2
]

# Import submodules
from . import decision_system
from . import governance
from . import reliability
from . import logic_compiler
from . import resilience
from . import licensing  # TIER-2

# Convenience factory functions
def get_decision_engine(config=None):
    """Get a configured decision engine from the decision_system module."""
    return decision_system.get_decision_engine(config)


def get_conflict_detector():
    """Get a conflict detector from the governance module."""
    return governance.get_conflict_detector()


def get_degradation_engine(config=None):
    """Get a graceful degradation engine from the reliability module."""
    return reliability.get_degradation_engine(config)


def get_logic_compiler(config=None):
    """Get a logic compiler from the logic_compiler module."""
    return logic_compiler.get_logic_compiler(config)


def get_failsafe_manager(config=None):
    """Get a failsafe manager from the resilience module."""
    return resilience.get_failsafe_manager(config)


def get_license_manager():
    """Get a license manager from the licensing module."""
    return licensing.get_license_manager()


def get_usage_tracker():
    """Get a usage tracker from the licensing module."""
    return licensing.get_usage_tracker()


# Quick status check
def enterprise_status():
    """Check availability of all enterprise modules."""
    status = {}
    
    try:
        decision_system.DecisionEngine
        status["decision_system"] = "✅ Available"
    except (ImportError, AttributeError):
        status["decision_system"] = "⚠️ Partial"
    
    try:
        governance.ConflictDetector
        status["governance"] = "✅ Available"
    except (ImportError, AttributeError):
        status["governance"] = "⚠️ Partial"
    
    try:
        reliability.GracefulDegradationEngine
        status["reliability"] = "✅ Available"
    except (ImportError, AttributeError):
        status["reliability"] = "⚠️ Partial"
    
    try:
        logic_compiler.LogicCompiler
        status["logic_compiler"] = "✅ Available"
    except (ImportError, AttributeError):
        status["logic_compiler"] = "⚠️ Partial"
    
    try:
        resilience.FailsafeManager
        status["resilience"] = "✅ Available"
    except (ImportError, AttributeError):
        status["resilience"] = "⚠️ Partial"
    
    try:
        licensing.LicenseManager
        status["licensing"] = "✅ Available"
    except (ImportError, AttributeError):
        status["licensing"] = "⚠️ Partial"
    
    # NEW: Rule Engine (If-This-Then-That++)
    try:
        rule_engine.ITTPlusEngineAdapter
        status["rule_engine"] = "✅ Available"
    except (ImportError, AttributeError):
        status["rule_engine"] = "⚠️ Partial"
    
    # NEW: System Scaffolding
    try:
        system_scaffolding.UniversalSystemScaffoldingAdapter
        status["system_scaffolding"] = "✅ Available"
    except (ImportError, AttributeError):
        status["system_scaffolding"] = "⚠️ Partial"
    
    return status

# NEW: Import adapters for rule engine and system scaffolding
try:
    from . import rule_engine
    from .rule_engine.integration import ITTPlusEngineAdapter, get_rule_engine
except ImportError:
    ITTPlusEngineAdapter = None
    get_rule_engine = None

try:
    from . import system_scaffolding
    from .system_scaffolding.integration import UniversalSystemScaffoldingAdapter, get_system_generator
except ImportError:
    UniversalSystemScaffoldingAdapter = None
    get_system_generator = None
