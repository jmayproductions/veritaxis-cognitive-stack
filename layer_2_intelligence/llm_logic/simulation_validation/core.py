"""
Module 103: Simulation & Validation - Core

Synthetic data generation and adversarial testing for QAQC systems.
Validates model performance before field deployment.

From aidev.md:
- Synthetic defect generation for training and testing
- BIM-to-simulation pipeline for controlled testing
- Adversarial scenarios: edge cases, boundary conditions, ambiguous inputs
- Regression testing suite for model validation
- Confidence calibration using synthetic data
"""

from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import random
from pathlib import Path

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ...base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for simulation_validation"""
            def __init__(self):
                pass


class DefectType(Enum):
    """Types of construction defects"""
    CRACK = "crack"
    SPALLING = "spalling"
    MISALIGNMENT = "misalignment"
    CORROSION = "corrosion"
    VOID = "void"
    SEGREGATION = "segregation"
    HONEYCOMBING = "honeycombing"
    DELAMINATION = "delamination"
    SURFACE_DEFECT = "surface_defect"
    STRUCTURAL_DAMAGE = "structural_damage"


class DefectSeverity(Enum):
    """Severity levels for defects"""
    MINOR = "minor"
    MODERATE = "moderate"
    MAJOR = "major"
    CRITICAL = "critical"


class SimulationMode(Enum):
    """Simulation generation modes"""
    RANDOM = "random"  # Random defect generation
    TARGETED = "targeted"  # Target specific defect types
    ADVERSARIAL = "adversarial"  # Edge cases and ambiguous scenarios
    PROGRESSIVE = "progressive"  # Increasing severity
    COMBINATION = "combination"  # Multiple simultaneous defects


@dataclass
class SyntheticDefect:
    """Synthetic defect for testing"""
    defect_id: str
    defect_type: DefectType
    severity: DefectSeverity
    location: Dict[str, float]  # X, Y, Z coordinates
    dimensions: Dict[str, float]  # Width, height, depth
    metadata: Dict[str, Any]
    generation_params: Dict[str, Any]
    ground_truth_label: str
    confidence_target: float  # Expected confidence from model
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class SimulationScenario:
    """Test scenario with multiple defects"""
    scenario_id: str
    name: str
    description: str
    mode: SimulationMode
    defects: List[SyntheticDefect]
    environment_params: Dict[str, Any]  # Lighting, weather, occlusion
    expected_outcomes: Dict[str, Any]
    difficulty_score: float  # 0.0 (easy) to 1.0 (very hard)
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ValidationResult:
    """Result from validation test"""
    test_id: str
    scenario_id: str
    defect_id: str
    predicted_label: str
    ground_truth_label: str
    confidence: float
    is_correct: bool
    error_type: Optional[str]  # 'false_positive', 'false_negative', 'misclassification'
    latency_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class SimulationValidationModule(BaseModule):
    """
    Core simulation and validation system
    
    Features:
    - Synthetic defect generation with configurable parameters
    - Scenario builder for complex test cases
    - Validation runner with metrics tracking
    - Confidence calibration testing
    
    From aidev.md:
    - Generate synthetic defects for training/testing
    - Create adversarial scenarios (edge cases, ambiguous inputs)
    - Track model performance across difficulty levels
    - Calibrate confidence thresholds before deployment
    """
    
    def __init__(
        self,
        defect_catalog_path: Optional[Path] = None,
        confidence_threshold: float = 0.7,
        max_defects_per_scenario: int = 10
    ):
        super().__init__()
        
        self.defect_catalog_path = defect_catalog_path
        self.confidence_threshold = confidence_threshold
        self.max_defects_per_scenario = max_defects_per_scenario
        
        # Storage
        self._defects: Dict[str, SyntheticDefect] = {}
        self._scenarios: Dict[str, SimulationScenario] = {}
        self._validation_results: List[ValidationResult] = []
        
        # Statistics
        self._stats = {
            "defects_generated": 0,
            "scenarios_created": 0,
            "tests_run": 0,
            "total_correct": 0,
            "total_incorrect": 0,
        }
        
        self.logger.info(
            f"SimulationValidationModule initialized "
            f"(threshold={confidence_threshold}, max_defects={max_defects_per_scenario})"
        )
    
    def generate_defect(
        self,
        defect_type: DefectType,
        severity: DefectSeverity,
        location: Optional[Dict[str, float]] = None,
        dimensions: Optional[Dict[str, float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        generation_params: Optional[Dict[str, Any]] = None
    ) -> SyntheticDefect:
        """
        Generate synthetic defect
        
        Args:
            defect_type: Type of defect
            severity: Severity level
            location: X,Y,Z coordinates (random if None)
            dimensions: Width, height, depth (default if None)
            metadata: Additional metadata
            generation_params: Generation parameters
        
        Returns:
            Generated defect
        """
        defect_id = f"defect_{len(self._defects) + 1:06d}"
        
        # Default location (random)
        if location is None:
            location = {
                "x": random.uniform(0, 100),
                "y": random.uniform(0, 100),
                "z": random.uniform(0, 10)
            }
        
        # Default dimensions based on severity
        if dimensions is None:
            dimension_ranges = {
                DefectSeverity.MINOR: (0.01, 0.05),  # cm
                DefectSeverity.MODERATE: (0.05, 0.15),
                DefectSeverity.MAJOR: (0.15, 0.50),
                DefectSeverity.CRITICAL: (0.50, 2.0)
            }
            min_dim, max_dim = dimension_ranges[severity]
            dimensions = {
                "width": random.uniform(min_dim, max_dim),
                "height": random.uniform(min_dim, max_dim),
                "depth": random.uniform(min_dim / 2, max_dim / 2)
            }
        
        # Confidence target based on severity and type
        confidence_target = self._calculate_confidence_target(defect_type, severity)
        
        defect = SyntheticDefect(
            defect_id=defect_id,
            defect_type=defect_type,
            severity=severity,
            location=location,
            dimensions=dimensions,
            metadata=metadata or {},
            generation_params=generation_params or {},
            ground_truth_label=f"{defect_type.value}_{severity.value}",
            confidence_target=confidence_target
        )
        
        self._defects[defect_id] = defect
        self._stats["defects_generated"] += 1
        
        self.logger.debug(f"Generated defect: {defect_id} ({defect_type.value}, {severity.value})")
        
        return defect
    
    def _calculate_confidence_target(
        self,
        defect_type: DefectType,
        severity: DefectSeverity
    ) -> float:
        """Calculate expected confidence based on defect characteristics"""
        # Base confidence by severity
        severity_confidence = {
            DefectSeverity.CRITICAL: 0.95,
            DefectSeverity.MAJOR: 0.85,
            DefectSeverity.MODERATE: 0.75,
            DefectSeverity.MINOR: 0.65
        }
        
        # Adjustment by defect type clarity
        type_multiplier = {
            DefectType.CRACK: 1.0,  # Clear
            DefectType.SPALLING: 1.0,
            DefectType.CORROSION: 0.95,
            DefectType.MISALIGNMENT: 0.90,
            DefectType.VOID: 0.85,
            DefectType.HONEYCOMBING: 0.85,
            DefectType.SEGREGATION: 0.80,
            DefectType.DELAMINATION: 0.80,
            DefectType.SURFACE_DEFECT: 0.75,
            DefectType.STRUCTURAL_DAMAGE: 0.90
        }
        
        base = severity_confidence[severity]
        multiplier = type_multiplier.get(defect_type, 0.75)
        
        return min(0.99, base * multiplier)
    
    def create_scenario(
        self,
        name: str,
        mode: SimulationMode,
        num_defects: int = 5,
        description: Optional[str] = None,
        environment_params: Optional[Dict[str, Any]] = None,
        difficulty_score: Optional[float] = None
    ) -> SimulationScenario:
        """
        Create test scenario with multiple defects
        
        Args:
            name: Scenario name
            mode: Generation mode
            num_defects: Number of defects to generate
            description: Scenario description
            environment_params: Environment conditions
            difficulty_score: Override auto-calculated difficulty
        
        Returns:
            Created scenario
        """
        scenario_id = f"scenario_{len(self._scenarios) + 1:06d}"
        
        # Generate defects based on mode
        defects = self._generate_scenario_defects(mode, num_defects)
        
        # Calculate difficulty if not provided
        if difficulty_score is None:
            difficulty_score = self._calculate_scenario_difficulty(defects, environment_params)
        
        scenario = SimulationScenario(
            scenario_id=scenario_id,
            name=name,
            description=description or f"{mode.value} scenario with {num_defects} defects",
            mode=mode,
            defects=defects,
            environment_params=environment_params or {},
            expected_outcomes={
                "min_accuracy": 0.8 if difficulty_score < 0.5 else 0.6,
                "min_avg_confidence": 0.75
            },
            difficulty_score=difficulty_score
        )
        
        self._scenarios[scenario_id] = scenario
        self._stats["scenarios_created"] += 1
        
        self.logger.info(
            f"Created scenario: {scenario_id} ({name}, {num_defects} defects, "
            f"difficulty={difficulty_score:.2f})"
        )
        
        return scenario
    
    def _generate_scenario_defects(
        self,
        mode: SimulationMode,
        num_defects: int
    ) -> List[SyntheticDefect]:
        """Generate defects for scenario based on mode"""
        defects = []
        
        if mode == SimulationMode.RANDOM:
            # Random mix of types and severities
            for _ in range(num_defects):
                defect_type = random.choice(list(DefectType))
                severity = random.choice(list(DefectSeverity))
                defects.append(self.generate_defect(defect_type, severity))
        
        elif mode == SimulationMode.TARGETED:
            # Focus on specific defect type
            target_type = random.choice(list(DefectType))
            for _ in range(num_defects):
                severity = random.choice(list(DefectSeverity))
                defects.append(self.generate_defect(target_type, severity))
        
        elif mode == SimulationMode.ADVERSARIAL:
            # Edge cases: minor defects, ambiguous types
            for _ in range(num_defects):
                defect_type = random.choice([
                    DefectType.SURFACE_DEFECT,
                    DefectType.SEGREGATION,
                    DefectType.DELAMINATION
                ])
                severity = DefectSeverity.MINOR
                defects.append(self.generate_defect(defect_type, severity))
        
        elif mode == SimulationMode.PROGRESSIVE:
            # Increasing severity
            severities = [
                DefectSeverity.MINOR,
                DefectSeverity.MODERATE,
                DefectSeverity.MAJOR,
                DefectSeverity.CRITICAL
            ]
            for i in range(num_defects):
                severity = severities[min(i, len(severities) - 1)]
                defect_type = random.choice(list(DefectType))
                defects.append(self.generate_defect(defect_type, severity))
        
        elif mode == SimulationMode.COMBINATION:
            # Multiple defects in same location
            location = {
                "x": random.uniform(0, 100),
                "y": random.uniform(0, 100),
                "z": random.uniform(0, 10)
            }
            for _ in range(num_defects):
                defect_type = random.choice(list(DefectType))
                severity = random.choice(list(DefectSeverity))
                # Add small offset to location
                loc = {
                    "x": location["x"] + random.uniform(-0.5, 0.5),
                    "y": location["y"] + random.uniform(-0.5, 0.5),
                    "z": location["z"] + random.uniform(-0.1, 0.1)
                }
                defects.append(self.generate_defect(defect_type, severity, location=loc))
        
        return defects
    
    def _calculate_scenario_difficulty(
        self,
        defects: List[SyntheticDefect],
        environment_params: Optional[Dict[str, Any]]
    ) -> float:
        """Calculate scenario difficulty score"""
        if not defects:
            return 0.0
        
        # Base difficulty from defect severities
        severity_scores = {
            DefectSeverity.MINOR: 0.8,
            DefectSeverity.MODERATE: 0.5,
            DefectSeverity.MAJOR: 0.3,
            DefectSeverity.CRITICAL: 0.1
        }
        avg_severity = sum(severity_scores[d.severity] for d in defects) / len(defects)
        
        # Difficulty from environment
        env_difficulty = 0.0
        if environment_params:
            if environment_params.get("low_light"):
                env_difficulty += 0.2
            if environment_params.get("occlusion"):
                env_difficulty += 0.15
            if environment_params.get("weather_interference"):
                env_difficulty += 0.1
        
        return min(1.0, avg_severity + env_difficulty)
    
    def validate_prediction(
        self,
        scenario_id: str,
        defect_id: str,
        predicted_label: str,
        confidence: float,
        latency_ms: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """
        Validate model prediction against ground truth
        
        Args:
            scenario_id: Scenario ID
            defect_id: Defect ID
            predicted_label: Model prediction
            confidence: Model confidence
            latency_ms: Inference latency
            metadata: Additional metadata
        
        Returns:
            Validation result
        """
        defect = self._defects.get(defect_id)
        if not defect:
            raise ValueError(f"Defect {defect_id} not found")
        
        ground_truth = defect.ground_truth_label
        is_correct = (predicted_label == ground_truth)
        
        # Determine error type
        error_type = None
        if not is_correct:
            if predicted_label == "no_defect":
                error_type = "false_negative"
            elif ground_truth == "no_defect":
                error_type = "false_positive"
            else:
                error_type = "misclassification"
        
        result = ValidationResult(
            test_id=f"test_{len(self._validation_results) + 1:06d}",
            scenario_id=scenario_id,
            defect_id=defect_id,
            predicted_label=predicted_label,
            ground_truth_label=ground_truth,
            confidence=confidence,
            is_correct=is_correct,
            error_type=error_type,
            latency_ms=latency_ms,
            metadata=metadata or {}
        )
        
        self._validation_results.append(result)
        self._stats["tests_run"] += 1
        
        if is_correct:
            self._stats["total_correct"] += 1
        else:
            self._stats["total_incorrect"] += 1
        
        return result
    
    def get_scenario_results(
        self,
        scenario_id: str
    ) -> Dict[str, Any]:
        """Get validation results for scenario"""
        results = [r for r in self._validation_results if r.scenario_id == scenario_id]
        
        if not results:
            return {
                "scenario_id": scenario_id,
                "total_tests": 0,
                "accuracy": 0.0,
                "avg_confidence": 0.0
            }
        
        total = len(results)
        correct = sum(1 for r in results if r.is_correct)
        avg_conf = sum(r.confidence for r in results) / total
        avg_latency = sum(r.latency_ms for r in results) / total
        
        # Error breakdown
        errors = [r.error_type for r in results if r.error_type]
        error_counts = {}
        for error in errors:
            error_counts[error] = error_counts.get(error, 0) + 1
        
        return {
            "scenario_id": scenario_id,
            "total_tests": total,
            "correct": correct,
            "incorrect": total - correct,
            "accuracy": correct / total if total > 0 else 0.0,
            "avg_confidence": avg_conf,
            "avg_latency_ms": avg_latency,
            "error_breakdown": error_counts
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        if self._validation_results:
            overall_accuracy = (
                self._stats["total_correct"] / 
                (self._stats["total_correct"] + self._stats["total_incorrect"])
            )
        else:
            overall_accuracy = 0.0
        
        return {
            **self._stats,
            "overall_accuracy": overall_accuracy,
            "scenarios_active": len(self._scenarios),
            "defects_in_catalog": len(self._defects)
        }
