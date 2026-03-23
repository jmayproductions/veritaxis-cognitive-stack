"""
Human-in-the-Loop (HITL) Module with Feedback Harmonization.

This module provides comprehensive HITL functionality including:
- Basic feedback collection (implicit/explicit)
- Rejection logging with LLM categorization
- Silent confidence tracking
- Inspector profiling and adaptation
- Prompt calibration based on feedback patterns
- Feedback weight harmonization

Extended with aidev.md requirements for StructureWave QAQC.
"""

# Import base HITL module classes from parent hitl.py
import sys
import os

# Get parent directory and import hitl.py directly
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hitl_module_path = os.path.join(parent_dir, 'hitl.py')

# Import from hitl.py (the original module file in llm_logic/)
import importlib.util
spec = importlib.util.spec_from_file_location("hitl_base", hitl_module_path)
hitl_base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hitl_base)

HITLModule = hitl_base.HITLModule
FeedbackType = hitl_base.FeedbackType
FeedbackMode = hitl_base.FeedbackMode

from .feedback_harmonization import (
    RejectionLogger,
    SilentConfidenceTracker,
    InspectorProfiler,
    FeedbackHarmonizer,
    RejectionRecord,
    SilentConfidenceRecord,
    InspectorProfile,
    RejectionCategory,
    InspectorActionType
)

from .prompt_calibration import (
    PromptCalibrator,
    PromptPerformanceTracker,
    PromptTemplate,
    PromptCalibrationResult,
    PromptStyle
)

__all__ = [
    # Base HITL
    'HITLModule',
    'FeedbackType',
    'FeedbackMode',
    
    # Feedback harmonization
    'RejectionLogger',
    'SilentConfidenceTracker',
    'InspectorProfiler',
    'FeedbackHarmonizer',
    'RejectionRecord',
    'SilentConfidenceRecord',
    'InspectorProfile',
    'RejectionCategory',
    'InspectorActionType',
    
    # Prompt calibration
    'PromptCalibrator',
    'PromptPerformanceTracker',
    'PromptTemplate',
    'PromptCalibrationResult',
    'PromptStyle',
]
