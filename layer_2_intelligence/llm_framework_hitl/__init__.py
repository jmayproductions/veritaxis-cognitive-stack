"""
Advanced HITL (Human-in-the-Loop) and Forensics Module

Enterprise-grade monitoring and forensic analysis including:
- Human-in-the-Loop feedback mechanisms
- Checkpoint management
- Confidence tracking
- Rejection analysis
- Forensic evidence collection
- Forensic testing and validation
- Incident response workflows

Features:
  • Seamless human oversight integration
  • Automated feedback harmonization
  • Comprehensive audit trails
  • Evidence-based forensic analysis
  • Incident detection and response
  • Production monitoring
"""

__version__ = "1.0.0"

try:
    from .hitl import (
        HITLModule,
        RejectionLogger,
        SilentConfidenceTracker,
        InspectorProfiler,
        FeedbackHarmonizer,
        RejectionRecord,
        SilentConfidenceRecord,
        InspectorProfile,
    )
except ImportError:
    HITLModule = None

try:
    from .hitl_checkpoints import CheckpointManager
except ImportError:
    CheckpointManager = None


def get_hitl_module():
    """Get an HITL module instance."""
    if HITLModule is None:
        raise ImportError("HITLModule not available")
    return HITLModule()


def get_checkpoint_manager():
    """Get a checkpoint manager instance."""
    if CheckpointManager is None:
        raise ImportError("CheckpointManager not available")
    return CheckpointManager()


__all__ = [
    "HITLModule",
    "RejectionLogger",
    "SilentConfidenceTracker",
    "InspectorProfiler",
    "FeedbackHarmonizer",
    "RejectionRecord",
    "SilentConfidenceRecord",
    "InspectorProfile",
    "CheckpointManager",
    "get_hitl_module",
    "get_checkpoint_manager",
]
