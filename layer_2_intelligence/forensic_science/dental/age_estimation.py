"""
Age Estimation
==============

Age estimation from dental development and characteristics.

Dental age estimation methods:
- Tooth eruption patterns (children/adolescents)
- Root development stages (children/adolescents)
- Tooth wear patterns (adults)
- Secondary dentin formation (adults)
- Periodontal recession (adults/elderly)
- Radiographic analysis

Most accurate in children (<18 years), less precise in adults.

Usage:
    from core.intelligence.forensics.dental import AgeEstimator

    estimator = AgeEstimator()
    age = estimator.estimate_age(
        erupted_teeth=[11, 12, 13, 21, 22, 23, 31, 32, 33, 41, 42, 43],
        development_stage="mixed_dentition"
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


class DentitionStage(Enum):
    """Stages of dental development."""
    PRIMARY = "primary"  # Baby teeth only (0-6 years)
    MIXED = "mixed"  # Mix of baby and permanent (6-12 years)
    PERMANENT = "permanent"  # All permanent teeth (12+ years)
    COMPLETE = "complete"  # Including third molars (18+ years)


class ToothDevelopmentStage(Enum):
    """Demirjian stages of tooth development."""
    STAGE_A = "A"  # Beginning calcification
    STAGE_B = "B"  # Fusion of calcification centers
    STAGE_C = "C"  # Enamel complete
    STAGE_D = "D"  # Crown complete
    STAGE_E = "E"  # Root length less than crown
    STAGE_F = "F"  # Root length greater than crown
    STAGE_G = "G"  # Root complete, apex open
    STAGE_H = "H"  # Root complete, apex closed


class WearLevel(Enum):
    """Tooth wear levels (for adult age estimation)."""
    MINIMAL = "minimal"  # 18-25 years
    SLIGHT = "slight"  # 25-35 years
    MODERATE = "moderate"  # 35-50 years
    ADVANCED = "advanced"  # 50-65 years
    SEVERE = "severe"  # 65+ years


class EstimationMethod(Enum):
    """Methods for age estimation."""
    ERUPTION_PATTERN = "eruption_pattern"
    DEMIRJIAN = "demirjian"  # Dental development stages
    TOOTH_WEAR = "tooth_wear"
    PULP_TOOTH_RATIO = "pulp_tooth_ratio"  # Radiographic
    PERIODONTAL_RECESSION = "periodontal_recession"
    COMBINED = "combined"  # Multiple methods


@dataclass
class ToothDevelopment:
    """Development status of individual tooth."""
    tooth_number: int
    erupted: bool
    development_stage: Optional[ToothDevelopmentStage] = None
    root_completion: float = 0.0  # 0-1
    wear_level: Optional[WearLevel] = None


@dataclass
class AgeRange:
    """Estimated age range."""
    min_age: float  # years
    max_age: float  # years
    mean_age: float  # years
    confidence: float  # 0-1
    
    def __str__(self) -> str:
        return f"{self.min_age:.1f}-{self.max_age:.1f} years (mean: {self.mean_age:.1f})"


@dataclass
class DentalAge:
    """Complete dental age estimation."""
    estimation_id: str
    
    # Age estimate
    age_range: AgeRange
    method: EstimationMethod
    
    # Supporting data
    erupted_teeth: List[int]
    tooth_development: List[ToothDevelopment]
    dentition_stage: DentitionStage
    
    # Confidence factors
    reliability: str  # "High", "Moderate", "Low"
    limitations: List[str]
    reasoning: List[str]
    
    examiner: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


class AgeEstimator(BaseModule):
    """
    Dental age estimation engine.
    
    Uses multiple methods depending on available data:
    - Children (0-18): Eruption patterns and development stages
    - Adults (18-50): Tooth wear, pulp/tooth ratios
    - Elderly (50+): Advanced wear, periodontal changes
    
    Accuracy:
    - High for children (±1-2 years)
    - Moderate for young adults (±5 years)
    - Low for older adults (±10+ years)
    """

    # Tooth eruption ages (mean age in years, FDI notation)
    ERUPTION_AGES = {
        # Primary teeth (not commonly used for forensics)
        # Permanent teeth
        11: 7.0, 12: 8.0, 13: 11.0, 14: 10.0, 15: 11.0, 16: 6.0, 17: 12.0, 18: 20.0,  # Upper right
        21: 7.0, 22: 8.0, 23: 11.0, 24: 10.0, 25: 11.0, 26: 6.0, 27: 12.0, 28: 20.0,  # Upper left
        31: 6.0, 32: 7.0, 33: 10.0, 34: 10.0, 35: 11.0, 36: 6.0, 37: 12.0, 38: 20.0,  # Lower left
        41: 6.0, 42: 7.0, 43: 10.0, 44: 10.0, 45: 11.0, 46: 6.0, 47: 12.0, 48: 20.0,  # Lower right
    }

    # Demirjian stage ages (simplified)
    DEMIRJIAN_AGES = {
        "A": 3.0,
        "B": 4.5,
        "C": 6.0,
        "D": 7.5,
        "E": 9.0,
        "F": 11.0,
        "G": 13.0,
        "H": 15.0,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Estimation history
        self.estimations: List[DentalAge] = []
        
        # Statistics
        self.total_estimations: int = 0

    def estimate_age(
        self,
        erupted_teeth: List[int],
        tooth_development: Optional[List[ToothDevelopment]] = None,
        wear_pattern: Optional[WearLevel] = None,
        third_molars_erupted: bool = False,
    ) -> DentalAge:
        """
        Estimate age from dental characteristics.
        
        Args:
            erupted_teeth: List of erupted tooth numbers (FDI)
            tooth_development: Development stages if known
            wear_pattern: Overall tooth wear level
            third_molars_erupted: Whether wisdom teeth are erupted
        """
        self.total_estimations += 1
        estimation_id = f"AGE_{self.total_estimations:04d}"
        
        # Determine dentition stage
        dentition_stage = self._determine_dentition_stage(
            erupted_teeth,
            third_molars_erupted
        )
        
        # Choose estimation method based on available data
        if tooth_development:
            method = EstimationMethod.DEMIRJIAN
            age_range = self._estimate_from_development(tooth_development)
            reliability = "High"
        elif dentition_stage in [DentitionStage.PRIMARY, DentitionStage.MIXED]:
            method = EstimationMethod.ERUPTION_PATTERN
            age_range = self._estimate_from_eruption(erupted_teeth, dentition_stage)
            reliability = "High"
        elif wear_pattern:
            method = EstimationMethod.TOOTH_WEAR
            age_range = self._estimate_from_wear(wear_pattern)
            reliability = "Moderate"
        else:
            # Fallback to basic eruption
            method = EstimationMethod.ERUPTION_PATTERN
            age_range = self._estimate_from_eruption(erupted_teeth, dentition_stage)
            reliability = "Low"
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            dentition_stage,
            erupted_teeth,
            third_molars_erupted,
            wear_pattern,
            method
        )
        
        # Identify limitations
        limitations = self._identify_limitations(
            method,
            dentition_stage,
            len(erupted_teeth)
        )
        
        estimation = DentalAge(
            estimation_id=estimation_id,
            age_range=age_range,
            method=method,
            erupted_teeth=erupted_teeth,
            tooth_development=tooth_development or [],
            dentition_stage=dentition_stage,
            reliability=reliability,
            limitations=limitations,
            reasoning=reasoning,
        )
        
        self.estimations.append(estimation)
        
        return estimation

    def _determine_dentition_stage(
        self,
        erupted_teeth: List[int],
        third_molars: bool,
    ) -> DentitionStage:
        """Determine stage of dentition."""
        # Count erupted permanent teeth
        permanent_count = len(erupted_teeth)
        
        if permanent_count <= 8:
            return DentitionStage.PRIMARY
        elif permanent_count <= 24:
            return DentitionStage.MIXED
        elif third_molars or permanent_count >= 28:
            return DentitionStage.COMPLETE
        else:
            return DentitionStage.PERMANENT

    def _estimate_from_eruption(
        self,
        erupted_teeth: List[int],
        stage: DentitionStage,
    ) -> AgeRange:
        """Estimate age from tooth eruption pattern."""
        if not erupted_teeth:
            return AgeRange(0, 100, 50, 0.1)
        
        # Get eruption ages for erupted teeth
        eruption_ages = [
            self.ERUPTION_AGES.get(tooth, 0)
            for tooth in erupted_teeth
        ]
        
        # Most recently erupted tooth suggests minimum age
        min_age = max(eruption_ages) if eruption_ages else 0
        
        # Adjust based on dentition stage
        if stage == DentitionStage.PRIMARY:
            mean_age = min(min_age + 1, 6)
            max_age = 7
            confidence = 0.8
        elif stage == DentitionStage.MIXED:
            mean_age = min_age + 1.5
            max_age = min_age + 3
            confidence = 0.75
        elif stage == DentitionStage.PERMANENT:
            mean_age = max(min_age + 2, 14)
            max_age = 20
            confidence = 0.6
        else:  # COMPLETE
            mean_age = max(min_age, 18) + 5
            max_age = mean_age + 10
            min_age = 18
            confidence = 0.4
        
        return AgeRange(
            min_age=min_age,
            max_age=max_age,
            mean_age=mean_age,
            confidence=confidence
        )

    def _estimate_from_development(
        self,
        tooth_development: List[ToothDevelopment],
    ) -> AgeRange:
        """Estimate age from Demirjian development stages."""
        ages = []
        
        for tooth_dev in tooth_development:
            if tooth_dev.development_stage:
                stage_age = self.DEMIRJIAN_AGES.get(
                    tooth_dev.development_stage.value,
                    10.0
                )
                ages.append(stage_age)
        
        if ages:
            mean_age = sum(ages) / len(ages)
            min_age = mean_age - 1.5
            max_age = mean_age + 1.5
            confidence = 0.85
        else:
            mean_age = 10.0
            min_age = 5.0
            max_age = 15.0
            confidence = 0.3
        
        return AgeRange(
            min_age=max(0, min_age),
            max_age=max_age,
            mean_age=mean_age,
            confidence=confidence
        )

    def _estimate_from_wear(
        self,
        wear_level: WearLevel,
    ) -> AgeRange:
        """Estimate age from tooth wear patterns."""
        wear_age_ranges = {
            WearLevel.MINIMAL: (18, 25, 21),
            WearLevel.SLIGHT: (25, 35, 30),
            WearLevel.MODERATE: (35, 50, 42),
            WearLevel.ADVANCED: (50, 65, 57),
            WearLevel.SEVERE: (65, 85, 75),
        }
        
        min_age, max_age, mean_age = wear_age_ranges.get(
            wear_level,
            (20, 60, 40)
        )
        
        # Tooth wear is less precise
        confidence = 0.5
        
        return AgeRange(
            min_age=min_age,
            max_age=max_age,
            mean_age=mean_age,
            confidence=confidence
        )

    def _generate_reasoning(
        self,
        stage: DentitionStage,
        erupted_teeth: List[int],
        third_molars: bool,
        wear: Optional[WearLevel],
        method: EstimationMethod,
    ) -> List[str]:
        """Generate reasoning for age estimate."""
        reasoning = []
        
        reasoning.append(f"Dentition stage: {stage.value}")
        reasoning.append(f"Number of erupted teeth: {len(erupted_teeth)}")
        
        if stage == DentitionStage.PRIMARY:
            reasoning.append("Primary dentition suggests age under 6 years")
        elif stage == DentitionStage.MIXED:
            reasoning.append("Mixed dentition suggests age 6-12 years")
        elif stage == DentitionStage.PERMANENT:
            reasoning.append("Permanent dentition without third molars suggests age 12-18 years")
        elif stage == DentitionStage.COMPLETE:
            if third_molars:
                reasoning.append("Third molars erupted suggests age 18+ years")
            else:
                reasoning.append("Complete dentition suggests age 18+ years")
        
        if wear:
            reasoning.append(f"Tooth wear level: {wear.value}")
        
        reasoning.append(f"Estimation method: {method.value}")
        
        return reasoning

    def _identify_limitations(
        self,
        method: EstimationMethod,
        stage: DentitionStage,
        tooth_count: int,
    ) -> List[str]:
        """Identify limitations in age estimation."""
        limitations = []
        
        if method == EstimationMethod.TOOTH_WEAR:
            limitations.append("Tooth wear varies significantly with diet and habits")
            limitations.append("Age estimation from wear is imprecise (±10 years)")
        
        if stage == DentitionStage.COMPLETE:
            limitations.append("Age estimation in adults (18+) is less accurate")
            limitations.append("Wide age range expected for adult estimates")
        
        if tooth_count < 10:
            limitations.append("Limited number of teeth reduces accuracy")
        
        if method == EstimationMethod.ERUPTION_PATTERN and stage != DentitionStage.MIXED:
            limitations.append("Eruption patterns most accurate in children 6-12 years")
        
        limitations.append("Individual variation in dental development affects accuracy")
        limitations.append("Environmental and genetic factors influence dental age")
        
        return limitations

    def estimate_age_from_third_molars(
        self,
        third_molar_status: Dict[int, str],
    ) -> AgeRange:
        """
        Estimate age specifically from third molar (wisdom teeth) development.
        
        Third molars useful for age 15-25 estimation.
        
        Args:
            third_molar_status: Dict of tooth number to status
                               ("unerupted", "partial", "complete")
        """
        statuses = list(third_molar_status.values())
        
        if all(s == "unerupted" for s in statuses):
            # All wisdom teeth unerupted
            return AgeRange(12, 18, 15, 0.7)
        elif all(s == "complete" for s in statuses):
            # All wisdom teeth fully erupted
            return AgeRange(21, 30, 25, 0.6)
        elif any(s == "partial" for s in statuses):
            # Some partially erupted
            return AgeRange(17, 23, 20, 0.65)
        else:
            # Mixed status
            return AgeRange(18, 25, 21, 0.5)

    def get_statistics(self) -> Dict[str, Any]:
        """Get age estimation statistics."""
        if not self.estimations:
            return {
                "total_estimations": 0,
                "average_confidence": 0.0,
                "method_distribution": {},
            }
        
        # Calculate average confidence
        avg_confidence = sum(
            est.age_range.confidence
            for est in self.estimations
        ) / len(self.estimations)
        
        # Method distribution
        method_counts = {}
        for est in self.estimations:
            method = est.method.value
            method_counts[method] = method_counts.get(method, 0) + 1
        
        return {
            "total_estimations": self.total_estimations,
            "average_confidence": avg_confidence,
            "method_distribution": method_counts,
            "estimations_history": len(self.estimations),
        }


# Example usage
if __name__ == "__main__":
    print("=== DENTAL AGE ESTIMATOR DEMO ===\n")
    
    estimator = AgeEstimator()
    
    # Scenario 1: Child with mixed dentition
    print("=== SCENARIO 1: Child (Mixed Dentition) ===")
    child_teeth = [11, 12, 16, 21, 22, 26, 31, 32, 36, 41, 42, 46]  # Some permanent teeth
    
    child_age = estimator.estimate_age(
        erupted_teeth=child_teeth,
        third_molars_erupted=False
    )
    
    print(f"Estimation ID: {child_age.estimation_id}")
    print(f"Dentition Stage: {child_age.dentition_stage.value}")
    print(f"Estimated Age: {child_age.age_range}")
    print(f"Method: {child_age.method.value}")
    print(f"Reliability: {child_age.reliability}")
    print(f"Confidence: {child_age.age_range.confidence:.0%}")
    
    print("\nReasoning:")
    for reason in child_age.reasoning:
        print(f"  - {reason}")
    
    # Scenario 2: Young adult with complete dentition
    print("\n=== SCENARIO 2: Young Adult ===")
    adult_teeth = list(range(11, 19)) + list(range(21, 29)) + list(range(31, 39)) + list(range(41, 49))
    
    adult_age = estimator.estimate_age(
        erupted_teeth=adult_teeth,
        third_molars_erupted=True,
        wear_pattern=WearLevel.SLIGHT
    )
    
    print(f"Dentition Stage: {adult_age.dentition_stage.value}")
    print(f"Estimated Age: {adult_age.age_range}")
    print(f"Method: {adult_age.method.value}")
    print(f"Reliability: {adult_age.reliability}")
    
    print("\nLimitations:")
    for limitation in adult_age.limitations[:3]:
        print(f"  ⚠ {limitation}")
    
    # Scenario 3: Third molar specific estimation
    print("\n=== SCENARIO 3: Third Molar Analysis ===")
    third_molar_status = {
        18: "partial",
        28: "partial",
        38: "unerupted",
        48: "unerupted",
    }
    
    tm_age = estimator.estimate_age_from_third_molars(third_molar_status)
    print(f"Estimated Age from Third Molars: {tm_age}")
    print(f"Confidence: {tm_age.confidence:.0%}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = estimator.get_statistics()
    print(f"Total Estimations: {stats['total_estimations']}")
    print(f"Average Confidence: {stats['average_confidence']:.0%}")
    print(f"Method Distribution: {stats['method_distribution']}")
