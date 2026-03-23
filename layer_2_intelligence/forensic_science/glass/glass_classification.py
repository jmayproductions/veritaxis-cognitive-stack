"""
Glass Classification
====================

Classification of glass by type and origin for forensic purposes.

Glass types:
- Float glass (windows, architectural)
- Container glass (bottles, jars)
- Automotive glass (windshield, tempered)
- Specialty glass (optical, laboratory)

Physical properties used:
- Thickness
- Curvature
- Surface treatments
- Color/tint
- Density

Usage:
    from core.intelligence.forensics.glass import GlassClassifier

    classifier = GlassClassifier()
    result = classifier.classify(
        thickness=3.2,
        curvature=0.0,
        tint="clear",
        surface_coating=False
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class GlassType(Enum):
    """Types of glass by manufacturing process and use."""
    FLOAT_WINDOW = "float_window"  # Architectural flat glass
    CONTAINER = "container"  # Bottles, jars
    TEMPERED_AUTO = "tempered_automotive"  # Side/rear windows
    LAMINATED_AUTO = "laminated_automotive"  # Windshields
    OPTICAL = "optical"  # Lenses, instruments
    DECORATIVE = "decorative"  # Ornamental glass
    LABORATORY = "laboratory"  # Lab glassware
    FIBER = "fiber"  # Fiberglass
    SPECIALTY = "specialty"  # Other types
    UNKNOWN = "unknown"


class GlassColor(Enum):
    """Glass color/tint."""
    CLEAR = "clear"
    GREEN = "green"
    BROWN = "brown"
    BLUE = "blue"
    GRAY = "gray"
    BRONZE = "bronze"
    AMBER = "amber"
    OTHER = "other"


class SurfaceTreatment(Enum):
    """Surface treatments on glass."""
    NONE = "none"
    TEMPERED = "tempered"  # Heat-treated
    LAMINATED = "laminated"  # PVB layer
    COATED = "coated"  # Low-E, tinted film
    FROSTED = "frosted"  # Acid-etched
    MIRRORED = "mirrored"
    UV_PROTECTION = "uv_protection"


@dataclass
class GlassSample:
    """Physical glass sample for analysis."""
    sample_id: str
    
    # Physical measurements
    thickness: float  # mm
    curvature: float  # mm (0 = flat)
    density: Optional[float] = None  # g/cm³
    
    # Visual characteristics
    color: GlassColor = GlassColor.CLEAR
    transparency: float = 1.0  # 0-1
    
    # Surface
    surface_treatment: SurfaceTreatment = SurfaceTreatment.NONE
    fracture_pattern: Optional[str] = None  # "radial", "concentric", "granular"
    
    # Context
    recovery_location: str = ""
    case_id: str = ""
    
    # Metadata
    collector: str = ""
    collection_date: Optional[datetime] = None
    notes: str = ""


@dataclass
class ClassificationResult:
    """Result of glass classification."""
    sample_id: str
    
    # Classification
    glass_type: GlassType
    confidence: float  # 0-1
    
    # Supporting evidence
    thickness_match: bool
    curvature_match: bool
    treatment_match: bool
    fracture_match: bool
    
    # Alternative possibilities
    alternatives: List[Tuple[GlassType, float]]  # (type, confidence)
    
    # Reasoning
    reasoning: List[str]
    limitations: List[str]
    
    examiner: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


class GlassClassifier(BaseModule):
    """
    Forensic glass classification engine.
    
    Classifies glass fragments by type based on physical
    characteristics. Useful for source determination and
    association with crime scenes.
    
    Classification relies on:
    - Thickness ranges (automotive vs architectural)
    - Curvature (automotive windshields are curved)
    - Surface treatments (tempered, laminated)
    - Fracture patterns (tempered glass granular fracture)
    - Color/tint (container glass often colored)
    """

    # Thickness ranges (mm) for different glass types
    THICKNESS_RANGES = {
        GlassType.FLOAT_WINDOW: (2.0, 6.0),
        GlassType.CONTAINER: (1.0, 5.0),
        GlassType.TEMPERED_AUTO: (3.0, 6.0),
        GlassType.LAMINATED_AUTO: (4.0, 7.0),  # Includes PVB layer
        GlassType.OPTICAL: (1.0, 10.0),
        GlassType.DECORATIVE: (1.0, 8.0),
        GlassType.LABORATORY: (0.5, 3.0),
    }

    # Typical densities (g/cm³)
    DENSITY_RANGES = {
        GlassType.FLOAT_WINDOW: (2.4, 2.6),
        GlassType.CONTAINER: (2.4, 2.6),
        GlassType.TEMPERED_AUTO: (2.4, 2.6),
        GlassType.LAMINATED_AUTO: (2.2, 2.5),  # Lower due to PVB
        GlassType.OPTICAL: (2.3, 4.0),  # Varies with composition
        GlassType.LABORATORY: (2.2, 2.5),
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Classification history
        self.classifications: List[ClassificationResult] = []
        
        # Statistics
        self.total_classifications: int = 0
        self.type_counts: Dict[GlassType, int] = {}

    def classify(
        self,
        sample: GlassSample,
    ) -> ClassificationResult:
        """
        Classify glass sample by type.
        
        Args:
            sample: Glass sample with physical measurements
        """
        self.total_classifications += 1
        
        # Score each glass type
        scores = {}
        for glass_type in GlassType:
            if glass_type == GlassType.UNKNOWN:
                continue
            
            score = self._calculate_type_score(sample, glass_type)
            scores[glass_type] = score
        
        # Get best match
        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]
        
        # Get alternatives (>30% confidence)
        alternatives = [
            (gt, score)
            for gt, score in scores.items()
            if score > 0.3 and gt != best_type
        ]
        alternatives.sort(key=lambda x: x[1], reverse=True)
        
        # Check specific features
        thickness_match = self._check_thickness(sample, best_type)
        curvature_match = self._check_curvature(sample, best_type)
        treatment_match = self._check_treatment(sample, best_type)
        fracture_match = self._check_fracture(sample, best_type)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            sample,
            best_type,
            thickness_match,
            curvature_match,
            treatment_match,
            fracture_match
        )
        
        # Identify limitations
        limitations = self._identify_limitations(sample, best_score)
        
        result = ClassificationResult(
            sample_id=sample.sample_id,
            glass_type=best_type,
            confidence=best_score,
            thickness_match=thickness_match,
            curvature_match=curvature_match,
            treatment_match=treatment_match,
            fracture_match=fracture_match,
            alternatives=alternatives[:3],  # Top 3
            reasoning=reasoning,
            limitations=limitations,
        )
        
        self.classifications.append(result)
        self.type_counts[best_type] = self.type_counts.get(best_type, 0) + 1
        
        return result

    def _calculate_type_score(
        self,
        sample: GlassSample,
        glass_type: GlassType,
    ) -> float:
        """Calculate likelihood score for glass type."""
        score = 0.0
        factors = 0
        
        # Thickness
        if glass_type in self.THICKNESS_RANGES:
            min_t, max_t = self.THICKNESS_RANGES[glass_type]
            if min_t <= sample.thickness <= max_t:
                score += 1.0
                factors += 1
            else:
                # Partial credit for near-miss
                distance = min(abs(sample.thickness - min_t), abs(sample.thickness - max_t))
                if distance < 1.0:
                    score += (1.0 - distance)
                factors += 1
        
        # Curvature
        if glass_type == GlassType.LAMINATED_AUTO:
            # Windshields are curved
            if sample.curvature > 10:
                score += 1.0
            elif sample.curvature > 0:
                score += 0.5
        elif glass_type in [GlassType.FLOAT_WINDOW, GlassType.CONTAINER]:
            # Flat glass
            if sample.curvature < 5:
                score += 1.0
            elif sample.curvature < 10:
                score += 0.5
        factors += 1
        
        # Surface treatment
        if sample.surface_treatment == SurfaceTreatment.TEMPERED:
            if glass_type == GlassType.TEMPERED_AUTO:
                score += 1.0
            else:
                score += 0.3  # Tempered glass exists in other categories
        elif sample.surface_treatment == SurfaceTreatment.LAMINATED:
            if glass_type == GlassType.LAMINATED_AUTO:
                score += 1.0
        elif sample.surface_treatment == SurfaceTreatment.NONE:
            if glass_type in [GlassType.FLOAT_WINDOW, GlassType.CONTAINER]:
                score += 0.7
        factors += 1
        
        # Fracture pattern
        if sample.fracture_pattern == "granular":
            if glass_type == GlassType.TEMPERED_AUTO:
                score += 1.0
            else:
                score += 0.2
            factors += 1
        elif sample.fracture_pattern in ["radial", "concentric"]:
            if glass_type in [GlassType.FLOAT_WINDOW, GlassType.LAMINATED_AUTO]:
                score += 0.8
            factors += 1
        
        # Density
        if sample.density and glass_type in self.DENSITY_RANGES:
            min_d, max_d = self.DENSITY_RANGES[glass_type]
            if min_d <= sample.density <= max_d:
                score += 1.0
            factors += 1
        
        # Color
        if sample.color == GlassColor.GREEN and glass_type == GlassType.CONTAINER:
            score += 0.5
        elif sample.color == GlassColor.CLEAR and glass_type == GlassType.FLOAT_WINDOW:
            score += 0.3
        factors += 1
        
        return score / max(1, factors) if factors > 0 else 0.0

    def _check_thickness(self, sample: GlassSample, glass_type: GlassType) -> bool:
        """Check if thickness matches glass type."""
        if glass_type not in self.THICKNESS_RANGES:
            return False
        
        min_t, max_t = self.THICKNESS_RANGES[glass_type]
        return min_t <= sample.thickness <= max_t

    def _check_curvature(self, sample: GlassSample, glass_type: GlassType) -> bool:
        """Check if curvature matches glass type."""
        if glass_type == GlassType.LAMINATED_AUTO:
            return sample.curvature > 5  # Curved windshield
        elif glass_type in [GlassType.FLOAT_WINDOW, GlassType.CONTAINER]:
            return sample.curvature < 5  # Flat
        return True  # Not determinative

    def _check_treatment(self, sample: GlassSample, glass_type: GlassType) -> bool:
        """Check if surface treatment matches glass type."""
        if glass_type == GlassType.TEMPERED_AUTO:
            return sample.surface_treatment == SurfaceTreatment.TEMPERED
        elif glass_type == GlassType.LAMINATED_AUTO:
            return sample.surface_treatment == SurfaceTreatment.LAMINATED
        return True

    def _check_fracture(self, sample: GlassSample, glass_type: GlassType) -> bool:
        """Check if fracture pattern matches glass type."""
        if not sample.fracture_pattern:
            return True  # Not available
        
        if glass_type == GlassType.TEMPERED_AUTO:
            return sample.fracture_pattern == "granular"
        elif glass_type in [GlassType.FLOAT_WINDOW, GlassType.LAMINATED_AUTO]:
            return sample.fracture_pattern in ["radial", "concentric"]
        return True

    def _generate_reasoning(
        self,
        sample: GlassSample,
        glass_type: GlassType,
        thickness_match: bool,
        curvature_match: bool,
        treatment_match: bool,
        fracture_match: bool,
    ) -> List[str]:
        """Generate reasoning for classification."""
        reasoning = []
        
        reasoning.append(f"Classified as: {glass_type.value}")
        reasoning.append(f"Thickness: {sample.thickness}mm")
        
        if thickness_match:
            reasoning.append(f"  ✓ Thickness within expected range for {glass_type.value}")
        
        if sample.curvature > 0:
            reasoning.append(f"Curvature: {sample.curvature}mm")
            if curvature_match:
                reasoning.append(f"  ✓ Curvature consistent with {glass_type.value}")
        
        if sample.surface_treatment != SurfaceTreatment.NONE:
            reasoning.append(f"Surface treatment: {sample.surface_treatment.value}")
            if treatment_match:
                reasoning.append(f"  ✓ Treatment typical for {glass_type.value}")
        
        if sample.fracture_pattern:
            reasoning.append(f"Fracture pattern: {sample.fracture_pattern}")
            if fracture_match:
                reasoning.append(f"  ✓ Fracture pattern characteristic of {glass_type.value}")
        
        if sample.color != GlassColor.CLEAR:
            reasoning.append(f"Color: {sample.color.value}")
        
        return reasoning

    def _identify_limitations(
        self,
        sample: GlassSample,
        confidence: float,
    ) -> List[str]:
        """Identify limitations in classification."""
        limitations = []
        
        if confidence < 0.5:
            limitations.append("Low confidence classification - additional testing recommended")
        
        if not sample.density:
            limitations.append("Density measurement unavailable - would improve accuracy")
        
        if not sample.fracture_pattern:
            limitations.append("Fracture pattern not observed - limits classification")
        
        if sample.surface_treatment == SurfaceTreatment.NONE:
            limitations.append("No surface treatment detected - limits automotive glass distinction")
        
        limitations.append("Classification based on physical properties only")
        limitations.append("Chemical analysis (RI, elemental) recommended for confirmation")
        
        return limitations

    def compare_samples(
        self,
        sample1: GlassSample,
        sample2: GlassSample,
    ) -> Dict[str, Any]:
        """
        Compare two glass samples for similarity.
        
        Returns compatibility assessment.
        """
        # Classify both
        result1 = self.classify(sample1)
        result2 = self.classify(sample2)
        
        # Compare classifications
        same_type = result1.glass_type == result2.glass_type
        
        # Compare physical properties
        thickness_diff = abs(sample1.thickness - sample2.thickness)
        thickness_similar = thickness_diff < 0.5  # mm
        
        curvature_diff = abs(sample1.curvature - sample2.curvature)
        curvature_similar = curvature_diff < 5  # mm
        
        same_color = sample1.color == sample2.color
        same_treatment = sample1.surface_treatment == sample2.surface_treatment
        
        # Overall assessment
        compatibility_score = (
            (1.0 if same_type else 0.0) * 0.4 +
            (1.0 if thickness_similar else 0.0) * 0.2 +
            (1.0 if curvature_similar else 0.0) * 0.15 +
            (1.0 if same_color else 0.0) * 0.15 +
            (1.0 if same_treatment else 0.0) * 0.1
        )
        
        return {
            "sample1_id": sample1.sample_id,
            "sample2_id": sample2.sample_id,
            "same_type": same_type,
            "type1": result1.glass_type.value,
            "type2": result2.glass_type.value,
            "thickness_similar": thickness_similar,
            "thickness_difference": thickness_diff,
            "curvature_similar": curvature_similar,
            "same_color": same_color,
            "same_treatment": same_treatment,
            "compatibility_score": compatibility_score,
            "assessment": self._assess_compatibility(compatibility_score),
        }

    def _assess_compatibility(self, score: float) -> str:
        """Assess compatibility from score."""
        if score >= 0.8:
            return "Highly compatible - likely same source"
        elif score >= 0.6:
            return "Compatible - could be same source"
        elif score >= 0.4:
            return "Partially compatible - same type but different characteristics"
        else:
            return "Incompatible - likely different sources"

    def get_statistics(self) -> Dict[str, Any]:
        """Get classification statistics."""
        total = self.total_classifications
        
        if total == 0:
            return {
                "total_classifications": 0,
                "type_distribution": {},
                "average_confidence": 0.0,
            }
        
        avg_confidence = sum(
            c.confidence for c in self.classifications
        ) / len(self.classifications)
        
        type_percentages = {
            gt.value: (count / total) * 100
            for gt, count in self.type_counts.items()
        }
        
        return {
            "total_classifications": total,
            "type_distribution": type_percentages,
            "average_confidence": avg_confidence,
        }


# Example usage
if __name__ == "__main__":
    print("=== GLASS CLASSIFIER DEMO ===\n")
    
    classifier = GlassClassifier()
    
    # Scenario 1: Automotive windshield
    print("=== SCENARIO 1: Windshield Fragment ===")
    windshield = GlassSample(
        sample_id="GLASS_001",
        thickness=5.5,
        curvature=15.0,
        surface_treatment=SurfaceTreatment.LAMINATED,
        color=GlassColor.CLEAR,
        fracture_pattern="radial",
        recovery_location="Driver's seat area"
    )
    
    result1 = classifier.classify(windshield)
    
    print(f"Sample: {result1.sample_id}")
    print(f"Classification: {result1.glass_type.value}")
    print(f"Confidence: {result1.confidence:.0%}")
    print(f"\nFeature Matches:")
    print(f"  Thickness: {'✓' if result1.thickness_match else '✗'}")
    print(f"  Curvature: {'✓' if result1.curvature_match else '✗'}")
    print(f"  Treatment: {'✓' if result1.treatment_match else '✗'}")
    print(f"  Fracture: {'✓' if result1.fracture_match else '✗'}")
    
    print(f"\nReasoning:")
    for reason in result1.reasoning[:5]:
        print(f"  {reason}")
    
    if result1.alternatives:
        print(f"\nAlternatives:")
        for alt_type, alt_conf in result1.alternatives:
            print(f"  - {alt_type.value}: {alt_conf:.0%}")
    
    # Scenario 2: Tempered automotive side window
    print("\n=== SCENARIO 2: Side Window Fragment ===")
    side_window = GlassSample(
        sample_id="GLASS_002",
        thickness=4.0,
        curvature=2.0,
        surface_treatment=SurfaceTreatment.TEMPERED,
        color=GlassColor.CLEAR,
        fracture_pattern="granular",
        recovery_location="Parking lot"
    )
    
    result2 = classifier.classify(side_window)
    
    print(f"Classification: {result2.glass_type.value}")
    print(f"Confidence: {result2.confidence:.0%}")
    print(f"Fracture: {side_window.fracture_pattern} (characteristic of tempered glass)")
    
    # Scenario 3: Container glass
    print("\n=== SCENARIO 3: Bottle Glass ===")
    bottle = GlassSample(
        sample_id="GLASS_003",
        thickness=2.5,
        curvature=50.0,  # Curved bottle
        color=GlassColor.GREEN,
        surface_treatment=SurfaceTreatment.NONE,
        recovery_location="Crime scene floor"
    )
    
    result3 = classifier.classify(bottle)
    
    print(f"Classification: {result3.glass_type.value}")
    print(f"Confidence: {result3.confidence:.0%}")
    print(f"Color: {bottle.color.value} (common for containers)")
    
    # Scenario 4: Compare two samples
    print("\n=== SCENARIO 4: Sample Comparison ===")
    suspect_glass = GlassSample(
        sample_id="GLASS_004",
        thickness=5.7,
        curvature=14.0,
        surface_treatment=SurfaceTreatment.LAMINATED,
        color=GlassColor.CLEAR,
        recovery_location="Suspect's clothing"
    )
    
    comparison = classifier.compare_samples(windshield, suspect_glass)
    
    print(f"Comparing: {comparison['sample1_id']} vs {comparison['sample2_id']}")
    print(f"Same type: {'Yes' if comparison['same_type'] else 'No'} ({comparison['type1']})")
    print(f"Thickness difference: {comparison['thickness_difference']:.1f}mm")
    print(f"Compatibility: {comparison['compatibility_score']:.0%}")
    print(f"Assessment: {comparison['assessment']}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = classifier.get_statistics()
    print(f"Total classifications: {stats['total_classifications']}")
    print(f"Average confidence: {stats['average_confidence']:.0%}")
    print(f"Type distribution:")
    for glass_type, percentage in stats['type_distribution'].items():
        print(f"  {glass_type}: {percentage:.0f}%")
