"""
DecisionOS Core Module
======================

Core abstractions, contracts, and engine.

This module contains the essential components that all other modules depend on.
"""

from decisionos.core.errors import *
from decisionos.core.contracts import *
from decisionos.core.config import *
from decisionos.core.engine import DecisionEngine, decide

__all__ = [
    # Engine
    'DecisionEngine',
    'decide',
    
    # Config
    'Config',
    'ConfigBuilder',
    'minimal_config',
    'standard_config',
    'enterprise_config',
    'development_config',
    
    # Contracts
    'DecisionInput',
    'DecisionOutput',
    'DecisionContext',
    'DecisionStatus',
    'ReplayInput',
    'ExtensionPoint',
    'ModuleInterface',
    'StorageBackend',
    'Capability',
    'CapabilityGate',
    
    # Errors
    'DecisionOSError',
    'ConfigurationError',
    'ValidationError',
    'DeadlockError',
    'EscalationError',
    'ResolutionError',
    'AuditError',
    'LearningError',
    'AdversarialError',
    'GovernanceError',
    'DeterminismViolationError',
]
