"""
Module 103: Simulation & Validation - Synthetic Generator

Advanced synthetic data generation with BIM integration and procedural generation.
"""

from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import random
import math

from core.intelligence.llm_logic.simulation_validation.core import (
    SyntheticDefect,
    DefectType,
    DefectSeverity
)


class MaterialType(Enum):
    """Construction material types"""
    CONCRETE = "concrete"
    STEEL = "steel"
    MASONRY = "masonry"
    WOOD = "wood"
    COMPOSITE = "composite"


class EnvironmentCondition(Enum):
    """Environmental conditions affecting defect visibility"""
    CLEAR = "clear"
    LOW_LIGHT = "low_light"
    BACKLIT = "backlit"
    DUSTY = "dusty"
    WET = "wet"
    OCCLUDED = "occluded"


@dataclass
class DefectTemplate:
    """Template for defect generation"""
    name: str
    defect_type: DefectType
    severity_distribution: Dict[DefectSeverity, float]  # Probability weights
    typical_dimensions: Dict[str, Tuple[float, float]]  # Min, max ranges
    material_affinity: Dict[MaterialType, float]  # Material compatibility
    common_locations: List[str]  # Typical locations
    metadata: Dict[str, Any]


class SyntheticDefectGenerator:
    """
    Advanced synthetic defect generator
    
    Features:
    - Template-based generation with realistic distributions
    - Material-specific defect patterns
    - Environment-aware visibility modeling
    - Procedural texture generation (metadata)
    - BIM-aware spatial placement
    
    From aidev.md:
    - Generate training data for defect detection models
    - Create test cases with known ground truth
    - Model real-world defect distributions
    - Support adversarial testing scenarios
    """
    
    def __init__(self):
        self._templates = self._initialize_templates()
        self._generation_count = 0
    
    def _initialize_templates(self) -> Dict[str, DefectTemplate]:
        """Initialize defect templates"""
        templates = {}
        
        # Crack template
        templates["crack"] = DefectTemplate(
            name="crack",
            defect_type=DefectType.CRACK,
            severity_distribution={
                DefectSeverity.MINOR: 0.4,
                DefectSeverity.MODERATE: 0.35,
                DefectSeverity.MAJOR: 0.20,
                DefectSeverity.CRITICAL: 0.05
            },
            typical_dimensions={
                "width": (0.001, 0.05),  # 1mm to 5cm
                "length": (0.10, 5.0),   # 10cm to 5m
                "depth": (0.001, 0.10)   # 1mm to 10cm
            },
            material_affinity={
                MaterialType.CONCRETE: 1.0,
                MaterialType.MASONRY: 0.8,
                MaterialType.STEEL: 0.3,
                MaterialType.WOOD: 0.6,
                MaterialType.COMPOSITE: 0.5
            },
            common_locations=["wall", "slab", "beam", "column"],
            metadata={
                "propagation_patterns": ["linear", "branching", "map_cracking"],
                "orientations": ["horizontal", "vertical", "diagonal"]
            }
        )
        
        # Spalling template
        templates["spalling"] = DefectTemplate(
            name="spalling",
            defect_type=DefectType.SPALLING,
            severity_distribution={
                DefectSeverity.MINOR: 0.3,
                DefectSeverity.MODERATE: 0.35,
                DefectSeverity.MAJOR: 0.25,
                DefectSeverity.CRITICAL: 0.10
            },
            typical_dimensions={
                "width": (0.05, 0.30),
                "height": (0.05, 0.30),
                "depth": (0.01, 0.08)
            },
            material_affinity={
                MaterialType.CONCRETE: 1.0,
                MaterialType.MASONRY: 0.7,
                MaterialType.STEEL: 0.1,
                MaterialType.WOOD: 0.2,
                MaterialType.COMPOSITE: 0.4
            },
            common_locations=["column", "beam", "wall", "slab"],
            metadata={
                "causes": ["corrosion", "freeze_thaw", "impact"],
                "shapes": ["circular", "irregular", "elongated"]
            }
        )
        
        # Corrosion template
        templates["corrosion"] = DefectTemplate(
            name="corrosion",
            defect_type=DefectType.CORROSION,
            severity_distribution={
                DefectSeverity.MINOR: 0.35,
                DefectSeverity.MODERATE: 0.40,
                DefectSeverity.MAJOR: 0.20,
                DefectSeverity.CRITICAL: 0.05
            },
            typical_dimensions={
                "width": (0.02, 0.20),
                "height": (0.02, 0.20),
                "depth": (0.001, 0.05)
            },
            material_affinity={
                MaterialType.STEEL: 1.0,
                MaterialType.CONCRETE: 0.6,  # Rebar corrosion
                MaterialType.MASONRY: 0.3,
                MaterialType.WOOD: 0.1,
                MaterialType.COMPOSITE: 0.4
            },
            common_locations=["rebar", "connection", "beam", "column"],
            metadata={
                "stages": ["surface_rust", "pitting", "section_loss"],
                "patterns": ["uniform", "pitting", "crevice"]
            }
        )
        
        # Misalignment template
        templates["misalignment"] = DefectTemplate(
            name="misalignment",
            defect_type=DefectType.MISALIGNMENT,
            severity_distribution={
                DefectSeverity.MINOR: 0.50,
                DefectSeverity.MODERATE: 0.30,
                DefectSeverity.MAJOR: 0.15,
                DefectSeverity.CRITICAL: 0.05
            },
            typical_dimensions={
                "offset": (0.005, 0.10),  # 5mm to 10cm
                "angle": (0.5, 10.0),     # degrees
                "length": (0.10, 5.0)
            },
            material_affinity={
                MaterialType.CONCRETE: 0.7,
                MaterialType.STEEL: 0.8,
                MaterialType.MASONRY: 0.6,
                MaterialType.WOOD: 0.5,
                MaterialType.COMPOSITE: 0.6
            },
            common_locations=["formwork", "joint", "connection", "wall"],
            metadata={
                "types": ["translation", "rotation", "warping"],
                "causes": ["settlement", "formwork_issue", "installation_error"]
            }
        )
        
        # Honeycombing template
        templates["honeycombing"] = DefectTemplate(
            name="honeycombing",
            defect_type=DefectType.HONEYCOMBING,
            severity_distribution={
                DefectSeverity.MINOR: 0.25,
                DefectSeverity.MODERATE: 0.40,
                DefectSeverity.MAJOR: 0.25,
                DefectSeverity.CRITICAL: 0.10
            },
            typical_dimensions={
                "width": (0.05, 0.30),
                "height": (0.05, 0.30),
                "depth": (0.02, 0.15)
            },
            material_affinity={
                MaterialType.CONCRETE: 1.0,
                MaterialType.MASONRY: 0.3,
                MaterialType.STEEL: 0.0,
                MaterialType.WOOD: 0.0,
                MaterialType.COMPOSITE: 0.2
            },
            common_locations=["column", "wall", "beam"],
            metadata={
                "causes": ["inadequate_vibration", "segregation", "formwork_leakage"],
                "patterns": ["isolated", "clustered", "widespread"]
            }
        )
        
        return templates
    
    def generate_from_template(
        self,
        template_name: str,
        material: MaterialType,
        environment: EnvironmentCondition = EnvironmentCondition.CLEAR,
        location_hint: Optional[str] = None,
        override_severity: Optional[DefectSeverity] = None
    ) -> SyntheticDefect:
        """
        Generate defect from template
        
        Args:
            template_name: Template to use
            material: Material type
            environment: Environmental conditions
            location_hint: Preferred location type
            override_severity: Force specific severity
        
        Returns:
            Generated synthetic defect
        """
        template = self._templates.get(template_name)
        if not template:
            raise ValueError(f"Template {template_name} not found")
        
        # Check material compatibility
        affinity = template.material_affinity.get(material, 0.0)
        if affinity < 0.3:
            raise ValueError(
                f"Template {template_name} has low affinity for {material.value} "
                f"(affinity={affinity:.2f})"
            )
        
        # Select severity
        if override_severity:
            severity = override_severity
        else:
            severity = self._sample_severity(template.severity_distribution)
        
        # Generate dimensions
        dimensions = self._generate_dimensions(template, severity)
        
        # Generate location
        location = self._generate_location(template, location_hint)
        
        # Generate metadata
        metadata = self._generate_metadata(template, material, environment, severity)
        
        # Create defect
        self._generation_count += 1
        defect_id = f"synthetic_{self._generation_count:06d}"
        
        defect = SyntheticDefect(
            defect_id=defect_id,
            defect_type=template.defect_type,
            severity=severity,
            location=location,
            dimensions=dimensions,
            metadata=metadata,
            generation_params={
                "template": template_name,
                "material": material.value,
                "environment": environment.value,
                "affinity": affinity
            },
            ground_truth_label=f"{template.defect_type.value}_{severity.value}",
            confidence_target=self._calculate_confidence_target(
                template.defect_type,
                severity,
                environment
            )
        )
        
        return defect
    
    def _sample_severity(
        self,
        distribution: Dict[DefectSeverity, float]
    ) -> DefectSeverity:
        """Sample severity from probability distribution"""
        severities = list(distribution.keys())
        weights = list(distribution.values())
        return random.choices(severities, weights=weights)[0]
    
    def _generate_dimensions(
        self,
        template: DefectTemplate,
        severity: DefectSeverity
    ) -> Dict[str, float]:
        """Generate dimensions based on severity"""
        dimensions = {}
        
        # Severity scaling factor
        severity_scales = {
            DefectSeverity.MINOR: 0.3,
            DefectSeverity.MODERATE: 0.6,
            DefectSeverity.MAJOR: 0.85,
            DefectSeverity.CRITICAL: 1.0
        }
        scale = severity_scales[severity]
        
        for dim_name, (min_val, max_val) in template.typical_dimensions.items():
            # Sample from range, weighted toward severity
            range_size = max_val - min_val
            value = min_val + (range_size * scale * random.uniform(0.8, 1.2))
            dimensions[dim_name] = max(min_val, min(max_val, value))
        
        return dimensions
    
    def _generate_location(
        self,
        template: DefectTemplate,
        location_hint: Optional[str]
    ) -> Dict[str, float]:
        """Generate spatial location"""
        # Use hint if provided and valid
        if location_hint and location_hint in template.common_locations:
            location_type = location_hint
        else:
            location_type = random.choice(template.common_locations)
        
        # Generate coordinates (simplified - would use BIM in production)
        return {
            "x": random.uniform(0, 100),
            "y": random.uniform(0, 100),
            "z": random.uniform(0, 10),
            "location_type": location_type
        }
    
    def _generate_metadata(
        self,
        template: DefectTemplate,
        material: MaterialType,
        environment: EnvironmentCondition,
        severity: DefectSeverity
    ) -> Dict[str, Any]:
        """Generate defect metadata"""
        metadata = {
            "material": material.value,
            "environment": environment.value,
            "severity": severity.value,
            "template": template.name
        }
        
        # Add template-specific metadata
        if "propagation_patterns" in template.metadata:
            metadata["pattern"] = random.choice(template.metadata["propagation_patterns"])
        
        if "orientations" in template.metadata:
            metadata["orientation"] = random.choice(template.metadata["orientations"])
        
        if "causes" in template.metadata:
            metadata["likely_cause"] = random.choice(template.metadata["causes"])
        
        if "shapes" in template.metadata:
            metadata["shape"] = random.choice(template.metadata["shapes"])
        
        # Environment effects on visibility
        if environment == EnvironmentCondition.LOW_LIGHT:
            metadata["visibility_factor"] = random.uniform(0.4, 0.7)
        elif environment == EnvironmentCondition.OCCLUDED:
            metadata["visibility_factor"] = random.uniform(0.3, 0.6)
        elif environment == EnvironmentCondition.DUSTY:
            metadata["visibility_factor"] = random.uniform(0.5, 0.8)
        else:
            metadata["visibility_factor"] = random.uniform(0.8, 1.0)
        
        return metadata
    
    def _calculate_confidence_target(
        self,
        defect_type: DefectType,
        severity: DefectSeverity,
        environment: EnvironmentCondition
    ) -> float:
        """Calculate expected model confidence"""
        # Base confidence by severity
        severity_confidence = {
            DefectSeverity.CRITICAL: 0.95,
            DefectSeverity.MAJOR: 0.85,
            DefectSeverity.MODERATE: 0.75,
            DefectSeverity.MINOR: 0.65
        }
        
        base = severity_confidence[severity]
        
        # Environment penalty
        env_penalties = {
            EnvironmentCondition.CLEAR: 0.0,
            EnvironmentCondition.LOW_LIGHT: 0.10,
            EnvironmentCondition.BACKLIT: 0.08,
            EnvironmentCondition.DUSTY: 0.05,
            EnvironmentCondition.WET: 0.03,
            EnvironmentCondition.OCCLUDED: 0.15
        }
        
        penalty = env_penalties.get(environment, 0.0)
        
        return max(0.5, min(0.99, base - penalty))
    
    def batch_generate(
        self,
        template_name: str,
        material: MaterialType,
        count: int,
        vary_environment: bool = True,
        vary_severity: bool = True
    ) -> List[SyntheticDefect]:
        """
        Generate batch of defects from template
        
        Args:
            template_name: Template to use
            material: Material type
            count: Number to generate
            vary_environment: Vary environmental conditions
            vary_severity: Vary severity levels
        
        Returns:
            List of generated defects
        """
        defects = []
        
        for i in range(count):
            # Vary environment
            if vary_environment:
                environment = random.choice(list(EnvironmentCondition))
            else:
                environment = EnvironmentCondition.CLEAR
            
            # Vary severity
            override_severity = None if vary_severity else DefectSeverity.MODERATE
            
            defect = self.generate_from_template(
                template_name=template_name,
                material=material,
                environment=environment,
                override_severity=override_severity
            )
            
            defects.append(defect)
        
        return defects
    
    def get_available_templates(self) -> List[str]:
        """Get list of available template names"""
        return list(self._templates.keys())
    
    def get_template_info(self, template_name: str) -> Dict[str, Any]:
        """Get information about template"""
        template = self._templates.get(template_name)
        if not template:
            raise ValueError(f"Template {template_name} not found")
        
        return {
            "name": template.name,
            "defect_type": template.defect_type.value,
            "common_locations": template.common_locations,
            "material_compatibility": {
                mat.value: aff for mat, aff in template.material_affinity.items()
            }
        }
