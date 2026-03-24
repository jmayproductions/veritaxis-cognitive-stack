"""
Graceful Degradation Engine

A production-ready, zero-dependency reliability module for LLM SaaS, APIs, and AI systems.
Prevents hard crashes through intelligent degradation and recovery strategies.

Modular bolt-on design - drop into any Python application.

Installation:
    pip install graceful-degradation-engine

Quick Start:
    from gde import GracefulDegradationEngine, EngineConfig
    
    engine = GracefulDegradationEngine(EngineConfig.default_config())
    result = engine.handle_request(request_id, payload, user_id)

Docs:
    - QUICKSTART.md - 5 minute setup
    - docs/DEPLOYMENT.md - Production deployment
    - docs/API.md - Complete API reference
    - examples/ - Working examples
"""

from gde.engine import GracefulDegradationEngine
from gde.config import EngineConfig, StrategyType, SubscriptionTier
from gde.signals import SystemSignals
from gde.audit import AuditLogger

# Version
__version__ = "1.7.0"
__author__ = "Reliability Engineering Team"

# Core exports
__all__ = [
    "GracefulDegradationEngine",
    "EngineConfig",
    "StrategyType",
    "SubscriptionTier",
    "SystemSignals",
    "AuditLogger",
]
