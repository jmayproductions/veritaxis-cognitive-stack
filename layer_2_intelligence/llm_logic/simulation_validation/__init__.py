"""
Module 103: Simulation & Validation

Synthetic data generation and adversarial testing for QAQC systems.
Validates model performance before field deployment with controlled test scenarios.

From aidev.md:
- Synthetic defect generation for training and testing
- BIM-to-simulation pipeline for controlled testing  
- Adversarial scenarios: edge cases, boundary conditions, ambiguous inputs
- Regression testing suite for model validation
- Confidence calibration using synthetic data
"""

from core.intelligence.llm_logic.simulation_validation.core import (
    SimulationValidationModule,
    SyntheticDefect,
    SimulationScenario,
    ValidationResult,
    DefectType,
    DefectSeverity,
    SimulationMode,
)

from core.intelligence.llm_logic.simulation_validation.synthetic_generator import (
    SyntheticDefectGenerator,
    DefectTemplate,
    MaterialType,
    EnvironmentCondition,
)

from core.intelligence.llm_logic.simulation_validation.adversarial_tester import (
    AdversarialTester,
    AdversarialScenario,
    AdversarialType,
)

__all__ = [
    # Core
    "SimulationValidationModule",
    "SyntheticDefect",
    "SimulationScenario",
    "ValidationResult",
    "DefectType",
    "DefectSeverity",
    "SimulationMode",
    
    # Synthetic Generator
    "SyntheticDefectGenerator",
    "DefectTemplate",
    "MaterialType",
    "EnvironmentCondition",
    
    # Adversarial Tester
    "AdversarialTester",
    "AdversarialScenario",
    "AdversarialType",
]
