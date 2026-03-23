"""
Bite Mark Analysis
==================

Forensic analysis of bite marks for suspect identification and evidence evaluation.

Bite mark analysis examines:
- Pattern characteristics
- Dental arch dimensions
- Individual tooth marks
- Bite force patterns
- Comparison with suspect dentition

Note: Bite mark evidence is controversial and requires careful interpretation
with acknowledged limitations.

Usage:
    from core.intelligence.forensics.dental import BiteMarkAnalyzer

    analyzer = BiteMarkAnalyzer()
    comparison = analyzer.compare_bite_mark(
        evidence_pattern=bite_mark_photo,
        suspect_dentition=dental_cast
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import math

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class BiteMarkLocation(Enum):
    """Location of bite mark on body."""
    SKIN_ARM = "skin_arm"
    SKIN_LEG = "skin_leg"
    SKIN_TORSO = "skin_torso"
    SKIN_NECK = "skin_neck"
    SKIN_FACE = "skin_face"
    FOOD = "food"
    OBJECT = "object"


class BiteMarkQuality(Enum):
    """Quality of bite mark impression."""
    EXCELLENT = "excellent"  # Clear individual tooth marks
    GOOD = "good"  # Most features visible
    FAIR = "fair"  # Some features visible
    POOR = "poor"  # Limited features
    INSUFFICIENT = "insufficient"  # Not analyzable


class ToothMarkType(Enum):
    """Type of individual tooth mark."""
    INCISOR = "incisor"  # Front cutting teeth
    CANINE = "canine"  # Pointed teeth
    PREMOLAR = "premolar"
    MOLAR = "molar"
    INDETERMINATE = "indeterminate"


@dataclass
class ToothMark:
    """Individual tooth mark within bite pattern."""
    position: Tuple[float, float]  # X, Y coordinates (mm)
    tooth_type: ToothMarkType
    width: float  # mm
    depth: Optional[float] = None  # mm (if measurable)
    angle: float = 0.0  # degrees
    distinctive_features: List[str] = field(default_factory=list)


@dataclass
class BiteMarkPattern:
    """Complete bite mark pattern analysis."""
    pattern_id: str
    location: BiteMarkLocation
    quality: BiteMarkQuality
    
    # Measurements (in millimeters)
    arch_width: float  # Distance across arch
    arch_depth: float  # Front-to-back measurement
    intercanine_distance: float  # Distance between canines
    
    # Individual tooth marks
    tooth_marks: List[ToothMark] = field(default_factory=list)
    
    # Pattern characteristics
    symmetry: float = 0.5  # 0-1 (0=asymmetric, 1=symmetric)
    distortion: float = 0.0  # 0-1 (tissue distortion)
    bite_force_estimate: Optional[str] = None  # "light", "moderate", "severe"
    
    # Evidence details
    photographed: bool = False
    casted: bool = False
    swabbed_for_dna: bool = False
    
    notes: str = ""
    examiner: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BiteMarkComparison:
    """Comparison between bite mark and suspect dentition."""
    evidence_id: str
    suspect_id: str
    
    # Comparison metrics (boolean matches)
    arch_width_match: bool
    arch_depth_match: bool
    intercanine_match: bool
    individual_tooth_matches: int
    total_tooth_marks: int
    
    # Overall assessment
    match_score: float  # 0-1
    match_level: str  # "Exclusion", "Inconclusive", "Possible", "Probable"
    confidence: float  # 0-1
    
    # Detailed analysis
    concordant_features: List[str]
    discordant_features: List[str]
    limitations: List[str]
    
    reasoning: List[str]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BiteMarkEvidence:
    """Complete bite mark evidence package."""
    evidence_id: str
    case_id: str
    
    pattern: BiteMarkPattern
    photographs: List[str] = field(default_factory=list)
    casts: List[str] = field(default_factory=list)
    
    # Analysis results
    comparisons: List[BiteMarkComparison] = field(default_factory=list)
    
    # Chain of custody
    collected_by: str = ""
    collection_date: Optional[datetime] = None
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PatternMatch:
    """Match between pattern features."""
    feature_name: str
    evidence_value: float
    suspect_value: float
    tolerance: float
    matches: bool
    difference: float


class BiteMarkAnalyzer(BaseModule):
    """
    Bite mark analysis engine for forensic comparison.
    
    IMPORTANT LIMITATIONS:
    - Bite marks can distort significantly on skin
    - Tissue elasticity affects measurements
    - Time since bite affects clarity
    - Individual variation in bite patterns
    - Should be used WITH other evidence, not alone
    
    Standards:
    - Measurements within 10% considered matching
    - Requires minimum quality threshold
    - Acknowledges uncertainty in conclusions
    """

    # Measurement tolerances (percentage)
    ARCH_WIDTH_TOLERANCE = 0.10  # 10%
    ARCH_DEPTH_TOLERANCE = 0.12  # 12%
    INTERCANINE_TOLERANCE = 0.08  # 8%
    TOOTH_POSITION_TOLERANCE = 3.0  # mm

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Evidence database
        self.evidence_database: Dict[str, BiteMarkEvidence] = {}
        
        # Suspect dentition records
        self.suspect_records: Dict[str, Dict[str, Any]] = {}
        
        # Analysis history
        self.comparisons: List[BiteMarkComparison] = []
        
        # Statistics
        self.total_analyses: int = 0
        self.exclusions: int = 0
        self.possible_matches: int = 0

    def analyze_bite_mark(
        self,
        location: BiteMarkLocation,
        arch_width: float,
        arch_depth: float,
        intercanine_distance: float,
        tooth_marks: Optional[List[ToothMark]] = None,
        quality: BiteMarkQuality = BiteMarkQuality.GOOD,
    ) -> BiteMarkPattern:
        """
        Analyze bite mark pattern from measurements.
        
        Args:
            location: Where bite mark was found
            arch_width: Width across dental arch (mm)
            arch_depth: Front-to-back depth (mm)
            intercanine_distance: Distance between canine marks (mm)
            tooth_marks: Individual tooth mark details
            quality: Quality of bite mark impression
        """
        pattern_id = f"BM_{self.total_analyses:04d}"
        
        # Assess symmetry from tooth marks
        symmetry = self._assess_symmetry(tooth_marks) if tooth_marks else 0.5
        
        # Estimate distortion based on location
        distortion = self._estimate_distortion(location)
        
        # Estimate bite force
        bite_force = self._estimate_bite_force(tooth_marks, location)
        
        pattern = BiteMarkPattern(
            pattern_id=pattern_id,
            location=location,
            quality=quality,
            arch_width=arch_width,
            arch_depth=arch_depth,
            intercanine_distance=intercanine_distance,
            tooth_marks=tooth_marks or [],
            symmetry=symmetry,
            distortion=distortion,
            bite_force_estimate=bite_force,
        )
        
        return pattern

    def compare_bite_mark(
        self,
        evidence_pattern: BiteMarkPattern,
        suspect_dentition: Dict[str, Any],
        suspect_id: str,
    ) -> BiteMarkComparison:
        """
        Compare bite mark evidence with suspect's dentition.
        
        Args:
            evidence_pattern: Bite mark from evidence
            suspect_dentition: Suspect's dental measurements
            suspect_id: Identifier for suspect
        """
        self.total_analyses += 1
        
        # Extract suspect measurements
        suspect_arch_width = suspect_dentition.get("arch_width", 0.0)
        suspect_arch_depth = suspect_dentition.get("arch_depth", 0.0)
        suspect_intercanine = suspect_dentition.get("intercanine_distance", 0.0)
        
        # Compare arch measurements
        arch_width_match = self._compare_measurement(
            evidence_pattern.arch_width,
            suspect_arch_width,
            self.ARCH_WIDTH_TOLERANCE
        )
        
        arch_depth_match = self._compare_measurement(
            evidence_pattern.arch_depth,
            suspect_arch_depth,
            self.ARCH_DEPTH_TOLERANCE
        )
        
        intercanine_match = self._compare_measurement(
            evidence_pattern.intercanine_distance,
            suspect_intercanine,
            self.INTERCANINE_TOLERANCE
        )
        
        # Compare individual tooth marks if available
        tooth_matches = 0
        total_marks = len(evidence_pattern.tooth_marks)
        
        if total_marks > 0 and "tooth_positions" in suspect_dentition:
            tooth_matches = self._compare_tooth_marks(
                evidence_pattern.tooth_marks,
                suspect_dentition["tooth_positions"]
            )
        
        # Calculate overall match score (using .matches boolean)
        match_score = (
            (1.0 if arch_width_match.matches else 0.0) * 0.3 +
            (1.0 if arch_depth_match.matches else 0.0) * 0.3 +
            (1.0 if intercanine_match.matches else 0.0) * 0.25 +
            (tooth_matches / max(1, total_marks)) * 0.15
        )
        
        # Determine match level and confidence
        match_level, confidence, reasoning = self._determine_match_level(
            arch_width_match,
            arch_depth_match,
            intercanine_match,
            tooth_matches,
            total_marks,
            evidence_pattern.quality,
            evidence_pattern.distortion
        )
        
        # Collect concordant and discordant features
        concordant = []
        discordant = []
        
        if arch_width_match.matches:
            concordant.append(f"Arch width: {evidence_pattern.arch_width:.1f}mm vs {suspect_arch_width:.1f}mm")
        else:
            discordant.append(f"Arch width differs: {arch_width_match.difference:.1f}mm")
        
        if arch_depth_match.matches:
            concordant.append(f"Arch depth: {evidence_pattern.arch_depth:.1f}mm vs {suspect_arch_depth:.1f}mm")
        else:
            discordant.append(f"Arch depth differs: {arch_depth_match.difference:.1f}mm")
        
        if intercanine_match.matches:
            concordant.append(f"Intercanine distance: {evidence_pattern.intercanine_distance:.1f}mm vs {suspect_intercanine:.1f}mm")
        else:
            discordant.append(f"Intercanine distance differs: {intercanine_match.difference:.1f}mm")
        
        # Note limitations
        limitations = self._identify_limitations(evidence_pattern)
        
        comparison = BiteMarkComparison(
            evidence_id=evidence_pattern.pattern_id,
            suspect_id=suspect_id,
            arch_width_match=arch_width_match.matches,
            arch_depth_match=arch_depth_match.matches,
            intercanine_match=intercanine_match.matches,
            individual_tooth_matches=tooth_matches,
            total_tooth_marks=total_marks,
            match_score=match_score,
            match_level=match_level,
            confidence=confidence,
            concordant_features=concordant,
            discordant_features=discordant,
            limitations=limitations,
            reasoning=reasoning,
        )
        
        self.comparisons.append(comparison)
        
        if match_level == "Exclusion":
            self.exclusions += 1
        elif match_level in ["Possible", "Probable"]:
            self.possible_matches += 1
        
        return comparison

    def _compare_measurement(
        self,
        evidence_value: float,
        suspect_value: float,
        tolerance: float,
    ) -> PatternMatch:
        """Compare two measurements with tolerance."""
        difference = abs(evidence_value - suspect_value)
        allowed_difference = suspect_value * tolerance
        
        matches = difference <= allowed_difference
        
        # Calculate match value (0-1)
        if matches:
            # Within tolerance - score based on how close
            match_value = 1.0 - (difference / allowed_difference) * 0.3
        else:
            # Outside tolerance - score based on how far
            match_value = max(0.0, 0.7 - (difference - allowed_difference) / suspect_value)
        
        return PatternMatch(
            feature_name="measurement",
            evidence_value=evidence_value,
            suspect_value=suspect_value,
            tolerance=allowed_difference,
            matches=matches,
            difference=difference
        )

    def _compare_tooth_marks(
        self,
        evidence_marks: List[ToothMark],
        suspect_positions: List[Dict[str, Any]],
    ) -> int:
        """Compare individual tooth mark positions."""
        matches = 0
        
        for ev_mark in evidence_marks:
            for sus_pos in suspect_positions:
                # Check if tooth types match
                if ev_mark.tooth_type.value == sus_pos.get("tooth_type"):
                    # Check if positions match within tolerance
                    ev_pos = ev_mark.position
                    sus_pos_coords = sus_pos.get("position", (0, 0))
                    
                    distance = math.sqrt(
                        (ev_pos[0] - sus_pos_coords[0])**2 +
                        (ev_pos[1] - sus_pos_coords[1])**2
                    )
                    
                    if distance <= self.TOOTH_POSITION_TOLERANCE:
                        matches += 1
                        break
        
        return matches

    def _assess_symmetry(self, tooth_marks: Optional[List[ToothMark]]) -> float:
        """Assess symmetry of bite pattern."""
        if not tooth_marks or len(tooth_marks) < 4:
            return 0.5  # Unknown
        
        # Simple symmetry check: compare left/right distances
        # This is simplified - real analysis would be more complex
        
        left_marks = [m for m in tooth_marks if m.position[0] < 0]
        right_marks = [m for m in tooth_marks if m.position[0] > 0]
        
        if len(left_marks) == len(right_marks):
            return 0.8
        else:
            return 0.6

    def _estimate_distortion(self, location: BiteMarkLocation) -> float:
        """Estimate tissue distortion based on location."""
        distortion_by_location = {
            BiteMarkLocation.SKIN_ARM: 0.3,
            BiteMarkLocation.SKIN_LEG: 0.3,
            BiteMarkLocation.SKIN_TORSO: 0.5,  # More elastic
            BiteMarkLocation.SKIN_NECK: 0.4,
            BiteMarkLocation.SKIN_FACE: 0.4,
            BiteMarkLocation.FOOD: 0.1,  # Minimal distortion
            BiteMarkLocation.OBJECT: 0.1,
        }
        return distortion_by_location.get(location, 0.5)

    def _estimate_bite_force(
        self,
        tooth_marks: Optional[List[ToothMark]],
        location: BiteMarkLocation,
    ) -> str:
        """Estimate bite force from pattern."""
        if not tooth_marks:
            return "unknown"
        
        # Check mark depth if available
        depths = [m.depth for m in tooth_marks if m.depth is not None]
        
        if depths:
            avg_depth = sum(depths) / len(depths)
            if avg_depth < 1.0:
                return "light"
            elif avg_depth < 3.0:
                return "moderate"
            else:
                return "severe"
        
        return "moderate"  # Default

    def _determine_match_level(
        self,
        arch_width_match: PatternMatch,
        arch_depth_match: PatternMatch,
        intercanine_match: PatternMatch,
        tooth_matches: int,
        total_marks: int,
        quality: BiteMarkQuality,
        distortion: float,
    ) -> Tuple[str, float, List[str]]:
        """Determine match level and confidence."""
        reasoning = []
        
        # Count matching dimensions
        dimension_matches = sum([
            arch_width_match.matches,
            arch_depth_match.matches,
            intercanine_match.matches,
        ])
        
        # Quality affects confidence
        quality_confidence = {
            BiteMarkQuality.EXCELLENT: 0.9,
            BiteMarkQuality.GOOD: 0.7,
            BiteMarkQuality.FAIR: 0.5,
            BiteMarkQuality.POOR: 0.3,
            BiteMarkQuality.INSUFFICIENT: 0.1,
        }
        
        base_confidence = quality_confidence.get(quality, 0.5)
        
        # Distortion reduces confidence
        distortion_penalty = distortion * 0.3
        base_confidence -= distortion_penalty
        
        # Exclusion criteria
        if dimension_matches == 0:
            reasoning.append("All major dimensions inconsistent - EXCLUSION")
            return ("Exclusion", 0.85, reasoning)
        
        if not arch_width_match.matches and arch_width_match.difference > arch_width_match.suspect_value * 0.2:
            reasoning.append("Arch width significantly different - EXCLUSION")
            return ("Exclusion", 0.80, reasoning)
        
        # Probable match criteria
        if dimension_matches == 3 and tooth_matches >= total_marks * 0.7 and quality in [BiteMarkQuality.EXCELLENT, BiteMarkQuality.GOOD]:
            reasoning.append(f"All dimensions match with {tooth_matches}/{total_marks} tooth marks")
            reasoning.append("PROBABLE match (but bite mark evidence has limitations)")
            return ("Probable", min(0.75, base_confidence), reasoning)
        
        # Possible match criteria
        if dimension_matches >= 2:
            reasoning.append(f"{dimension_matches}/3 dimensions match")
            reasoning.append("POSSIBLE association (requires corroborating evidence)")
            return ("Possible", min(0.60, base_confidence), reasoning)
        
        # Inconclusive
        reasoning.append("Insufficient concordance for meaningful comparison")
        reasoning.append("INCONCLUSIVE - cannot include or exclude")
        return ("Inconclusive", base_confidence * 0.5, reasoning)

    def _identify_limitations(self, pattern: BiteMarkPattern) -> List[str]:
        """Identify limitations in the analysis."""
        limitations = []
        
        if pattern.quality in [BiteMarkQuality.FAIR, BiteMarkQuality.POOR]:
            limitations.append("Limited quality of bite mark impression")
        
        if pattern.distortion > 0.4:
            limitations.append("Significant tissue distortion affects measurements")
        
        if pattern.location in [BiteMarkLocation.SKIN_TORSO, BiteMarkLocation.SKIN_NECK]:
            limitations.append("Location subject to elastic tissue distortion")
        
        if len(pattern.tooth_marks) < 6:
            limitations.append("Limited individual tooth mark detail")
        
        if not pattern.photographed:
            limitations.append("No photographic documentation")
        
        # General limitations of bite mark evidence
        limitations.append("Bite mark evidence has inherent scientific limitations")
        limitations.append("Should be corroborated with other evidence")
        
        return limitations

    def get_statistics(self) -> Dict[str, Any]:
        """Get analysis statistics."""
        if self.total_analyses > 0:
            exclusion_rate = self.exclusions / self.total_analyses
            possible_rate = self.possible_matches / self.total_analyses
        else:
            exclusion_rate = possible_rate = 0.0
        
        return {
            "total_analyses": self.total_analyses,
            "exclusions": self.exclusions,
            "possible_matches": self.possible_matches,
            "exclusion_rate": exclusion_rate,
            "possible_rate": possible_rate,
            "evidence_database_size": len(self.evidence_database),
        }


# Example usage
if __name__ == "__main__":
    print("=== BITE MARK ANALYZER DEMO ===\n")
    
    analyzer = BiteMarkAnalyzer()
    
    # Create bite mark pattern from evidence
    print("=== ANALYZING BITE MARK EVIDENCE ===")
    
    tooth_marks = [
        ToothMark(position=(-15.0, 5.0), tooth_type=ToothMarkType.INCISOR, width=8.0),
        ToothMark(position=(-20.0, 3.0), tooth_type=ToothMarkType.CANINE, width=7.5),
        ToothMark(position=(15.0, 5.0), tooth_type=ToothMarkType.INCISOR, width=8.0),
        ToothMark(position=(20.0, 3.0), tooth_type=ToothMarkType.CANINE, width=7.5),
    ]
    
    evidence_pattern = analyzer.analyze_bite_mark(
        location=BiteMarkLocation.SKIN_ARM,
        arch_width=38.5,  # mm
        arch_depth=32.0,  # mm
        intercanine_distance=26.5,  # mm
        tooth_marks=tooth_marks,
        quality=BiteMarkQuality.GOOD
    )
    
    print(f"Pattern ID: {evidence_pattern.pattern_id}")
    print(f"Location: {evidence_pattern.location.value}")
    print(f"Quality: {evidence_pattern.quality.value}")
    print(f"Arch Width: {evidence_pattern.arch_width:.1f}mm")
    print(f"Arch Depth: {evidence_pattern.arch_depth:.1f}mm")
    print(f"Intercanine Distance: {evidence_pattern.intercanine_distance:.1f}mm")
    print(f"Tooth Marks: {len(evidence_pattern.tooth_marks)}")
    print(f"Distortion Estimate: {evidence_pattern.distortion:.1%}")
    
    # Create suspect dentition record
    print("\n=== SUSPECT DENTITION ===")
    suspect_dentition = {
        "arch_width": 39.0,  # Close match
        "arch_depth": 31.5,  # Close match
        "intercanine_distance": 26.8,  # Close match
        "tooth_positions": [
            {"tooth_type": "incisor", "position": (-15.2, 5.1)},
            {"tooth_type": "canine", "position": (-20.1, 2.9)},
            {"tooth_type": "incisor", "position": (14.8, 5.2)},
            {"tooth_type": "canine", "position": (19.9, 3.1)},
        ]
    }
    
    print(f"Arch Width: {suspect_dentition['arch_width']:.1f}mm")
    print(f"Arch Depth: {suspect_dentition['arch_depth']:.1f}mm")
    print(f"Intercanine: {suspect_dentition['intercanine_distance']:.1f}mm")
    
    # Perform comparison
    print("\n=== COMPARISON ANALYSIS ===")
    comparison = analyzer.compare_bite_mark(
        evidence_pattern=evidence_pattern,
        suspect_dentition=suspect_dentition,
        suspect_id="SUSPECT_001"
    )
    
    print(f"\nMatch Level: {comparison.match_level}")
    print(f"Confidence: {comparison.confidence:.1%}")
    print(f"Match Score: {comparison.match_score:.2f}")
    
    print(f"\nConcordant Features:")
    for feature in comparison.concordant_features:
        print(f"  ✓ {feature}")
    
    if comparison.discordant_features:
        print(f"\nDiscordant Features:")
        for feature in comparison.discordant_features:
            print(f"  ✗ {feature}")
    
    print(f"\nReasoning:")
    for reason in comparison.reasoning:
        print(f"  - {reason}")
    
    print(f"\nLimitations:")
    for limitation in comparison.limitations:
        print(f"  ⚠ {limitation}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = analyzer.get_statistics()
    print(f"Total Analyses: {stats['total_analyses']}")
    print(f"Exclusions: {stats['exclusions']}")
    print(f"Possible Matches: {stats['possible_matches']}")
