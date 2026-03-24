"""
Applied Domains and Enterprise Module

Domain-specific and enterprise applications:
- Building Information Modeling (BIM) integration
- Field QA/QC workflows
- Forensic testing and validation
- Incident response and management
- OSINT (Open Source Intelligence) collection
- Data quality and validation
- Strategic planning and execution
- Cost optimization
- Error recovery and resilience

Features:
  • Domain-specific implementations
  • Enterprise-grade workflows
  • Forensic analysis capabilities
  • Incident management
  • Strategic execution support
"""

__version__ = "1.0.0"

try:
    from .data_quality import DataQualityModule
except ImportError:
    DataQualityModule = None

try:
    from .strategic_planning import StrategicPlanningModule
except ImportError:
    StrategicPlanningModule = None

try:
    from .cost_optimization import CostOptimizationModule
except ImportError:
    CostOptimizationModule = None

try:
    from .error_recovery import ErrorRecoveryModule
except ImportError:
    ErrorRecoveryModule = None


def get_data_quality_module():
    """Get a data quality module instance."""
    if DataQualityModule is None:
        raise ImportError("DataQualityModule not available")
    return DataQualityModule()


def get_strategic_planner():
    """Get a strategic planning module instance."""
    if StrategicPlanningModule is None:
        raise ImportError("StrategicPlanningModule not available")
    return StrategicPlanningModule()


def get_cost_optimizer():
    """Get a cost optimization module instance."""
    if CostOptimizationModule is None:
        raise ImportError("CostOptimizationModule not available")
    return CostOptimizationModule()


def get_error_recovery():
    """Get an error recovery module instance."""
    if ErrorRecoveryModule is None:
        raise ImportError("ErrorRecoveryModule not available")
    return ErrorRecoveryModule()


__all__ = [
    "DataQualityModule",
    "StrategicPlanningModule",
    "CostOptimizationModule",
    "ErrorRecoveryModule",
    "get_data_quality_module",
    "get_strategic_planner",
    "get_cost_optimizer",
    "get_error_recovery",
    # Domain subdirectories:
    # bim_integration, field_qaqc, forensic_testing,
    # forensic_validation, forensic_evidence, incident_response,
    # osint_collection, behavioral_analysis, behavioral_deception,
    # computer_vision, geomapping, information_warfare, legal_warfare, narrative
]

# New applied domain modules (v6.1.0)
try:
    from . import behavioral_analysis
    from . import behavioral_deception
    from . import computer_vision
    from . import geomapping
    from . import information_warfare
    from . import legal_warfare
    from . import narrative
except ImportError:
    pass
