"""
Module 103: Simulation & Validation - Adversarial Tester

Adversarial testing scenarios for model robustness validation.
Tests edge cases, boundary conditions, and ambiguous inputs.
"""

from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime

from core.intelligence.llm_logic.simulation_validation.core import (
    SyntheticDefect,
    DefectType,
    DefectSeverity,
    SimulationScenario,
    SimulationMode
)


class AdversarialType(Enum):
    """Types of adversarial tests"""
    BOUNDARY_CONDITION = "boundary_condition"  # At detection thresholds
    AMBIGUOUS_INPUT = "ambiguous_input"  # Unclear defect type
    EDGE_CASE = "edge_case"  # Rare combinations
    NOISE_INJECTION = "noise_injection"  # Environmental noise
    OCCLUSION = "occlusion"  # Partial visibility
    SCALE_VARIATION = "scale_variation"  # Unusual sizes
    MULTI_DEFECT = "multi_defect"  # Multiple overlapping defects


@dataclass
class AdversarialScenario:
    """Adversarial test scenario"""
    scenario_id: str
    adversarial_type: AdversarialType
    base_scenario: SimulationScenario
    perturbations: List[Dict[str, Any]]
    expected_behavior: str
    robustness_target: float  # Min acceptable accuracy
    created_at: datetime = field(default_factory=datetime.now)


class AdversarialTester:
    """
    Adversarial testing engine for model robustness
    
    Features:
    - Boundary condition testing (threshold edges)
    - Ambiguous input generation (hard-to-classify cases)
    - Edge case synthesis (rare combinations)
    - Noise injection (environmental interference)
    - Occlusion testing (partial visibility)
    - Multi-defect scenarios (overlapping issues)
    
    From aidev.md:
    - Test model robustness before deployment
    - Identify failure modes and edge cases
    - Calibrate confidence thresholds
    - Validate performance under adverse conditions
    """
    
    def __init__(self, confidence_threshold: float = 0.7):
        self.confidence_threshold = confidence_threshold
        self._scenarios: Dict[str, AdversarialScenario] = {}
        self._test_count = 0
    
    def create_boundary_test(
        self,
        base_defect: SyntheticDefect,
        threshold_type: str = "size"
    ) -> AdversarialScenario:
        """
        Create boundary condition test
        
        Tests defects at detection thresholds (e.g., minimum detectable size)
        
        Args:
            base_defect: Base defect to perturb
            threshold_type: Type of threshold ('size', 'severity', 'visibility')
        
        Returns:
            Adversarial scenario
        """
        scenario_id = f"adv_{self._test_count:06d}"
        self._test_count += 1
        
        perturbations = []
        
        if threshold_type == "size":
            # Test at minimum detectable size
            min_size = 0.01  # 1cm
            perturbations.append({
                "type": "dimension_reduction",
                "target": "all",
                "scale": 0.1,  # Reduce to 10% of original
                "description": f"Reduce dimensions to {min_size}m (boundary)"
            })
        
        elif threshold_type == "severity":
            # Test at severity boundaries
            perturbations.append({
                "type": "severity_downgrade",
                "from": base_defect.severity.value,
                "to": DefectSeverity.MINOR.value,
                "description": "Test at minor severity threshold"
            })
        
        elif threshold_type == "visibility":
            # Test at low visibility
            perturbations.append({
                "type": "visibility_reduction",
                "factor": 0.3,  # 30% visibility
                "description": "Test under poor visibility conditions"
            })
        
        # Create scenario
        from core.intelligence.llm_logic.simulation_validation.core import SimulationScenario
        
        base_scenario = SimulationScenario(
            scenario_id=f"{scenario_id}_base",
            name=f"Boundary Test: {threshold_type}",
            description=f"Testing detection at {threshold_type} threshold",
            mode=SimulationMode.ADVERSARIAL,
            defects=[base_defect],
            environment_params={"threshold_test": True},
            expected_outcomes={"min_accuracy": 0.6},
            difficulty_score=0.8
        )
        
        scenario = AdversarialScenario(
            scenario_id=scenario_id,
            adversarial_type=AdversarialType.BOUNDARY_CONDITION,
            base_scenario=base_scenario,
            perturbations=perturbations,
            expected_behavior="Model should detect but with lower confidence",
            robustness_target=0.6
        )
        
        self._scenarios[scenario_id] = scenario
        return scenario
    
    def create_ambiguous_test(
        self,
        defect_type_a: DefectType,
        defect_type_b: DefectType,
        severity: DefectSeverity = DefectSeverity.MODERATE
    ) -> AdversarialScenario:
        """
        Create ambiguous input test
        
        Tests defects with characteristics of multiple types
        
        Args:
            defect_type_a: First defect type
            defect_type_b: Second defect type
            severity: Severity level
        
        Returns:
            Adversarial scenario
        """
        scenario_id = f"adv_{self._test_count:06d}"
        self._test_count += 1
        
        # Create hybrid defect
        from core.intelligence.llm_logic.simulation_validation.core import SyntheticDefect
        import random
        
        hybrid_defect = SyntheticDefect(
            defect_id=f"hybrid_{scenario_id}",
            defect_type=defect_type_a,  # Primary type
            severity=severity,
            location={"x": random.uniform(0, 100), "y": random.uniform(0, 100), "z": 5.0},
            dimensions={"width": 0.10, "height": 0.10, "depth": 0.05},
            metadata={
                "primary_type": defect_type_a.value,
                "secondary_type": defect_type_b.value,
                "ambiguity_score": 0.8
            },
            generation_params={"adversarial": True, "type": "ambiguous"},
            ground_truth_label=f"{defect_type_a.value}_{severity.value}",
            confidence_target=0.55  # Lower target for ambiguous cases
        )
        
        perturbations = [{
            "type": "type_mixing",
            "primary": defect_type_a.value,
            "secondary": defect_type_b.value,
            "description": f"Hybrid defect with characteristics of both types"
        }]
        
        from core.intelligence.llm_logic.simulation_validation.core import SimulationScenario
        
        base_scenario = SimulationScenario(
            scenario_id=f"{scenario_id}_base",
            name=f"Ambiguous: {defect_type_a.value} vs {defect_type_b.value}",
            description="Testing classification of ambiguous defect",
            mode=SimulationMode.ADVERSARIAL,
            defects=[hybrid_defect],
            environment_params={"ambiguous": True},
            expected_outcomes={"min_accuracy": 0.5},
            difficulty_score=0.9
        )
        
        scenario = AdversarialScenario(
            scenario_id=scenario_id,
            adversarial_type=AdversarialType.AMBIGUOUS_INPUT,
            base_scenario=base_scenario,
            perturbations=perturbations,
            expected_behavior="Model should classify with moderate confidence or escalate",
            robustness_target=0.5
        )
        
        self._scenarios[scenario_id] = scenario
        return scenario
    
    def create_occlusion_test(
        self,
        base_defect: SyntheticDefect,
        occlusion_percentage: float = 0.5
    ) -> AdversarialScenario:
        """
        Create occlusion test
        
        Tests partial visibility of defects
        
        Args:
            base_defect: Base defect
            occlusion_percentage: Percentage occluded (0.0-1.0)
        
        Returns:
            Adversarial scenario
        """
        scenario_id = f"adv_{self._test_count:06d}"
        self._test_count += 1
        
        perturbations = [{
            "type": "occlusion",
            "percentage": occlusion_percentage,
            "description": f"{occlusion_percentage * 100}% of defect occluded"
        }]
        
        from core.intelligence.llm_logic.simulation_validation.core import SimulationScenario
        
        base_scenario = SimulationScenario(
            scenario_id=f"{scenario_id}_base",
            name=f"Occlusion Test: {occlusion_percentage * 100}%",
            description=f"Testing detection with {occlusion_percentage * 100}% occlusion",
            mode=SimulationMode.ADVERSARIAL,
            defects=[base_defect],
            environment_params={
                "occlusion": True,
                "occlusion_percentage": occlusion_percentage
            },
            expected_outcomes={"min_accuracy": 0.7 - occlusion_percentage * 0.4},
            difficulty_score=0.5 + occlusion_percentage * 0.4
        )
        
        # Adjust confidence target
        adjusted_target = base_defect.confidence_target * (1.0 - occlusion_percentage * 0.5)
        
        scenario = AdversarialScenario(
            scenario_id=scenario_id,
            adversarial_type=AdversarialType.OCCLUSION,
            base_scenario=base_scenario,
            perturbations=perturbations,
            expected_behavior=f"Model should detect with confidence ~{adjusted_target:.2f}",
            robustness_target=0.5
        )
        
        self._scenarios[scenario_id] = scenario
        return scenario
    
    def create_multi_defect_test(
        self,
        defects: List[SyntheticDefect],
        spatial_proximity: float = 1.0
    ) -> AdversarialScenario:
        """
        Create multi-defect test
        
        Tests multiple overlapping or nearby defects
        
        Args:
            defects: List of defects
            spatial_proximity: Maximum distance between defects (meters)
        
        Returns:
            Adversarial scenario
        """
        scenario_id = f"adv_{self._test_count:06d}"
        self._test_count += 1
        
        perturbations = [{
            "type": "spatial_clustering",
            "count": len(defects),
            "proximity": spatial_proximity,
            "description": f"{len(defects)} defects within {spatial_proximity}m"
        }]
        
        from core.intelligence.llm_logic.simulation_validation.core import SimulationScenario
        
        base_scenario = SimulationScenario(
            scenario_id=f"{scenario_id}_base",
            name=f"Multi-Defect: {len(defects)} defects",
            description=f"Testing {len(defects)} overlapping defects",
            mode=SimulationMode.COMBINATION,
            defects=defects,
            environment_params={
                "multi_defect": True,
                "proximity": spatial_proximity
            },
            expected_outcomes={"min_accuracy": 0.6},
            difficulty_score=min(1.0, 0.5 + len(defects) * 0.1)
        )
        
        scenario = AdversarialScenario(
            scenario_id=scenario_id,
            adversarial_type=AdversarialType.MULTI_DEFECT,
            base_scenario=base_scenario,
            perturbations=perturbations,
            expected_behavior="Model should detect all defects or cluster appropriately",
            robustness_target=0.6
        )
        
        self._scenarios[scenario_id] = scenario
        return scenario
    
    def create_noise_injection_test(
        self,
        base_defect: SyntheticDefect,
        noise_type: str = "environmental"
    ) -> AdversarialScenario:
        """
        Create noise injection test
        
        Tests robustness to environmental noise
        
        Args:
            base_defect: Base defect
            noise_type: Type of noise ('environmental', 'sensor', 'lighting')
        
        Returns:
            Adversarial scenario
        """
        scenario_id = f"adv_{self._test_count:06d}"
        self._test_count += 1
        
        noise_configs = {
            "environmental": {
                "description": "Dust, water, reflections",
                "severity": 0.3,
                "expected_confidence_penalty": 0.10
            },
            "sensor": {
                "description": "Camera noise, blur, artifacts",
                "severity": 0.4,
                "expected_confidence_penalty": 0.15
            },
            "lighting": {
                "description": "Shadows, glare, uneven illumination",
                "severity": 0.35,
                "expected_confidence_penalty": 0.12
            }
        }
        
        config = noise_configs.get(noise_type, noise_configs["environmental"])
        
        perturbations = [{
            "type": "noise_injection",
            "noise_type": noise_type,
            "severity": config["severity"],
            "description": config["description"]
        }]
        
        from core.intelligence.llm_logic.simulation_validation.core import SimulationScenario
        
        base_scenario = SimulationScenario(
            scenario_id=f"{scenario_id}_base",
            name=f"Noise Test: {noise_type}",
            description=f"Testing with {noise_type} noise",
            mode=SimulationMode.ADVERSARIAL,
            defects=[base_defect],
            environment_params={
                "noise": True,
                "noise_type": noise_type,
                "noise_severity": config["severity"]
            },
            expected_outcomes={
                "min_accuracy": 0.7,
                "confidence_penalty": config["expected_confidence_penalty"]
            },
            difficulty_score=0.6
        )
        
        scenario = AdversarialScenario(
            scenario_id=scenario_id,
            adversarial_type=AdversarialType.NOISE_INJECTION,
            base_scenario=base_scenario,
            perturbations=perturbations,
            expected_behavior=f"Model should maintain >70% accuracy despite noise",
            robustness_target=0.7
        )
        
        self._scenarios[scenario_id] = scenario
        return scenario
    
    def create_scale_variation_test(
        self,
        base_defect: SyntheticDefect,
        scale_factors: List[float] = [0.5, 2.0, 5.0]
    ) -> AdversarialScenario:
        """
        Create scale variation test
        
        Tests detection across unusual size ranges
        
        Args:
            base_defect: Base defect
            scale_factors: Scale multipliers to test
        
        Returns:
            Adversarial scenario
        """
        scenario_id = f"adv_{self._test_count:06d}"
        self._test_count += 1
        
        perturbations = [{
            "type": "scale_variation",
            "scales": scale_factors,
            "description": f"Testing at scales: {scale_factors}"
        }]
        
        from core.intelligence.llm_logic.simulation_validation.core import SimulationScenario
        
        base_scenario = SimulationScenario(
            scenario_id=f"{scenario_id}_base",
            name=f"Scale Variation: {scale_factors}",
            description=f"Testing across {len(scale_factors)} scale variations",
            mode=SimulationMode.ADVERSARIAL,
            defects=[base_defect],
            environment_params={
                "scale_variation": True,
                "scales": scale_factors
            },
            expected_outcomes={"min_accuracy": 0.65},
            difficulty_score=0.7
        )
        
        scenario = AdversarialScenario(
            scenario_id=scenario_id,
            adversarial_type=AdversarialType.SCALE_VARIATION,
            base_scenario=base_scenario,
            perturbations=perturbations,
            expected_behavior="Model should be scale-invariant",
            robustness_target=0.65
        )
        
        self._scenarios[scenario_id] = scenario
        return scenario
    
    def get_scenario(self, scenario_id: str) -> Optional[AdversarialScenario]:
        """Get adversarial scenario by ID"""
        return self._scenarios.get(scenario_id)
    
    def get_all_scenarios(self) -> List[AdversarialScenario]:
        """Get all adversarial scenarios"""
        return list(self._scenarios.values())
    
    def get_scenarios_by_type(
        self,
        adversarial_type: AdversarialType
    ) -> List[AdversarialScenario]:
        """Get scenarios by adversarial type"""
        return [
            s for s in self._scenarios.values()
            if s.adversarial_type == adversarial_type
        ]
