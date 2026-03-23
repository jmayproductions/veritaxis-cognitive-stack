"""
Refractive Index Analysis
==========================

Refractive index (RI) measurement and comparison for glass evidence.

The refractive index is the most discriminating physical property
for glass. Measured using immersion methods or automated systems.

Methods:
- Glass Refractive Index Measurement (GRIM)
- Immersion method with oils
- Temperature variation
- Becke line observation

Typical RI values:
- Float glass: 1.518 - 1.520
- Container glass: 1.510 - 1.525
- Automotive: 1.517 - 1.519

Discrimination:
- ±0.0002 RI match = indistinguishable
- >0.0004 RI difference = different sources

Usage:
    from core.intelligence.forensics.glass import RefractiveIndexAnalyzer

    analyzer = RefractiveIndexAnalyzer()
    measurement = analyzer.measure_ri(
        sample_id="GLASS_001",
        ri_value=1.51850,
        temperature=20.0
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


class RIMeasurementMethod(Enum):
    """Method used for RI measurement."""
    GRIM = "grim"  # Glass Refractive Index Measurement
    IMMERSION = "immersion"  # Oil immersion
    BECKE_LINE = "becke_line"  # Microscopic observation
    AUTOMATED = "automated"  # Automated refractometer
    TEMPERATURE_VARIATION = "temperature_variation"


class MatchLevel(Enum):
    """Level of match between RI values."""
    INDISTINGUISHABLE = "indistinguishable"  # ±0.0002
    SIMILAR = "similar"  # ±0.0004
    DIFFERENT = "different"  # >0.0004
    INCONCLUSIVE = "inconclusive"  # Insufficient data


@dataclass
class RIMeasurement:
    """Single refractive index measurement."""
    sample_id: str
    
    # Measurement
    ri_value: float  # Refractive index (typically 1.5-1.6 for soda-lime glass)
    temperature: float  # °C (RI varies with temperature)
    wavelength: float = 589.3  # nm (sodium D-line default)
    
    # Method
    measurement_method: RIMeasurementMethod = RIMeasurementMethod.GRIM
    precision: float = 0.0001  # Measurement precision
    
    # Replicate measurements
    replicates: List[float] = field(default_factory=list)
    standard_deviation: Optional[float] = None
    
    # Context
    case_id: str = ""
    examiner: str = ""
    instrument: str = ""
    
    # Metadata
    measurement_date: Optional[datetime] = None
    notes: str = ""


@dataclass
class RIComparison:
    """Comparison between two RI measurements."""
    sample1_id: str
    sample2_id: str
    
    # RI values (temperature-corrected)
    ri1: float
    ri2: float
    
    # Difference
    ri_difference: float
    absolute_difference: float
    
    # Match assessment
    match_level: MatchLevel
    confidence: float  # 0-1
    
    # Statistics
    combined_uncertainty: float
    significance_test: bool  # True if difference is statistically significant
    
    # Reasoning
    reasoning: List[str]
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


class RefractiveIndexAnalyzer(BaseModule):
    """
    Refractive index analysis for glass forensics.
    
    The RI is the most important physical property for
    glass comparison. Glass with RI values differing by
    more than 0.0004 are considered from different sources.
    
    Temperature correction:
    RI changes ~0.000015 per °C for typical glass.
    All measurements corrected to 25°C.
    
    Measurement uncertainty:
    GRIM: ±0.00002
    Immersion: ±0.0001
    Becke line: ±0.001
    """

    # Temperature coefficient (ΔRI per °C for soda-lime glass)
    TEMP_COEFFICIENT = -0.000015
    
    # Standard temperature for reporting
    STANDARD_TEMP = 25.0  # °C
    
    # Match thresholds
    INDISTINGUISHABLE_THRESHOLD = 0.0002
    SIMILAR_THRESHOLD = 0.0004
    
    # Method precisions
    METHOD_PRECISION = {
        RIMeasurementMethod.GRIM: 0.00002,
        RIMeasurementMethod.AUTOMATED: 0.00005,
        RIMeasurementMethod.IMMERSION: 0.0001,
        RIMeasurementMethod.BECKE_LINE: 0.001,
        RIMeasurementMethod.TEMPERATURE_VARIATION: 0.00003,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Measurement database
        self.measurements: Dict[str, RIMeasurement] = {}
        
        # Comparison history
        self.comparisons: List[RIComparison] = []
        
        # Statistics
        self.total_measurements: int = 0
        self.total_comparisons: int = 0

    def measure_ri(
        self,
        sample_id: str,
        ri_value: float,
        temperature: float,
        method: RIMeasurementMethod = RIMeasurementMethod.GRIM,
        replicates: Optional[List[float]] = None,
    ) -> RIMeasurement:
        """
        Record RI measurement for glass sample.
        
        Args:
            sample_id: Sample identifier
            ri_value: Measured refractive index
            temperature: Temperature during measurement (°C)
            method: Measurement method used
            replicates: Replicate measurements (if available)
        """
        self.total_measurements += 1
        
        # Calculate standard deviation if replicates provided
        std_dev = None
        if replicates and len(replicates) > 1:
            mean = sum(replicates) / len(replicates)
            variance = sum((x - mean) ** 2 for x in replicates) / (len(replicates) - 1)
            std_dev = math.sqrt(variance)
        
        # Get precision for method
        precision = self.METHOD_PRECISION.get(method, 0.0001)
        
        measurement = RIMeasurement(
            sample_id=sample_id,
            ri_value=ri_value,
            temperature=temperature,
            measurement_method=method,
            precision=precision,
            replicates=replicates or [],
            standard_deviation=std_dev,
        )
        
        self.measurements[sample_id] = measurement
        
        return measurement

    def correct_temperature(
        self,
        ri_value: float,
        measured_temp: float,
        target_temp: Optional[float] = None,
    ) -> float:
        """
        Correct RI value to standard temperature.
        
        Args:
            ri_value: Measured RI
            measured_temp: Temperature during measurement (°C)
            target_temp: Target temperature (default: 25°C)
        """
        target_temp = target_temp or self.STANDARD_TEMP
        temp_diff = target_temp - measured_temp
        
        # Apply temperature correction
        corrected_ri = ri_value + (temp_diff * self.TEMP_COEFFICIENT)
        
        return corrected_ri

    def compare_ri(
        self,
        sample1_id: str,
        sample2_id: str,
    ) -> RIComparison:
        """
        Compare RI values of two glass samples.
        
        Determines if samples could have common origin
        based on RI values.
        """
        self.total_comparisons += 1
        
        # Get measurements
        if sample1_id not in self.measurements or sample2_id not in self.measurements:
            raise ValueError("Both samples must be measured before comparison")
        
        meas1 = self.measurements[sample1_id]
        meas2 = self.measurements[sample2_id]
        
        # Temperature-correct both to standard temperature
        ri1_corrected = self.correct_temperature(meas1.ri_value, meas1.temperature)
        ri2_corrected = self.correct_temperature(meas2.ri_value, meas2.temperature)
        
        # Calculate difference
        ri_diff = ri1_corrected - ri2_corrected
        abs_diff = abs(ri_diff)
        
        # Combined measurement uncertainty
        combined_uncertainty = math.sqrt(
            meas1.precision ** 2 + meas2.precision ** 2
        )
        
        # Statistical significance test (difference > 2× combined uncertainty)
        significance_test = abs_diff > (2 * combined_uncertainty)
        
        # Determine match level
        if abs_diff <= self.INDISTINGUISHABLE_THRESHOLD:
            match_level = MatchLevel.INDISTINGUISHABLE
            confidence = 0.95
        elif abs_diff <= self.SIMILAR_THRESHOLD:
            match_level = MatchLevel.SIMILAR
            confidence = 0.70
        elif significance_test:
            match_level = MatchLevel.DIFFERENT
            confidence = 0.95
        else:
            match_level = MatchLevel.INCONCLUSIVE
            confidence = 0.50
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            meas1, meas2,
            ri1_corrected, ri2_corrected,
            abs_diff, match_level,
            combined_uncertainty
        )
        
        comparison = RIComparison(
            sample1_id=sample1_id,
            sample2_id=sample2_id,
            ri1=ri1_corrected,
            ri2=ri2_corrected,
            ri_difference=ri_diff,
            absolute_difference=abs_diff,
            match_level=match_level,
            confidence=confidence,
            combined_uncertainty=combined_uncertainty,
            significance_test=significance_test,
            reasoning=reasoning,
        )
        
        self.comparisons.append(comparison)
        
        return comparison

    def _generate_reasoning(
        self,
        meas1: RIMeasurement,
        meas2: RIMeasurement,
        ri1: float,
        ri2: float,
        abs_diff: float,
        match_level: MatchLevel,
        uncertainty: float,
    ) -> List[str]:
        """Generate reasoning for comparison."""
        reasoning = []
        
        reasoning.append(f"Sample 1 RI: {ri1:.5f} (corrected to {self.STANDARD_TEMP}°C)")
        reasoning.append(f"Sample 2 RI: {ri2:.5f} (corrected to {self.STANDARD_TEMP}°C)")
        reasoning.append(f"Absolute difference: {abs_diff:.5f}")
        reasoning.append(f"Combined uncertainty: ±{uncertainty:.5f}")
        
        if match_level == MatchLevel.INDISTINGUISHABLE:
            reasoning.append(f"✓ Difference ≤{self.INDISTINGUISHABLE_THRESHOLD} = INDISTINGUISHABLE")
            reasoning.append("Samples could have common origin")
        elif match_level == MatchLevel.SIMILAR:
            reasoning.append(f"Difference ≤{self.SIMILAR_THRESHOLD} = SIMILAR")
            reasoning.append("Samples are similar but not indistinguishable")
        elif match_level == MatchLevel.DIFFERENT:
            reasoning.append(f"✗ Difference >{self.SIMILAR_THRESHOLD} = DIFFERENT")
            reasoning.append("Samples likely from different sources")
        else:
            reasoning.append("Difference within measurement uncertainty")
            reasoning.append("Additional testing recommended")
        
        # Method precision note
        method1 = meas1.measurement_method.value
        method2 = meas2.measurement_method.value
        reasoning.append(f"Methods: {method1}, {method2}")
        
        return reasoning

    def batch_compare(
        self,
        query_sample_id: str,
        comparison_sample_ids: List[str],
    ) -> List[RIComparison]:
        """
        Compare one sample against multiple samples.
        
        Returns comparisons sorted by similarity.
        """
        comparisons = []
        
        for sample_id in comparison_sample_ids:
            if sample_id == query_sample_id:
                continue
            
            try:
                comp = self.compare_ri(query_sample_id, sample_id)
                comparisons.append(comp)
            except ValueError:
                continue
        
        # Sort by absolute difference (most similar first)
        comparisons.sort(key=lambda c: c.absolute_difference)
        
        return comparisons

    def get_ri_range(
        self,
        sample_ids: Optional[List[str]] = None,
    ) -> Tuple[float, float, float]:
        """
        Get RI range for samples.
        
        Returns (min, max, mean) RI values (temperature-corrected).
        """
        if sample_ids is None:
            sample_ids = list(self.measurements.keys())
        
        if not sample_ids:
            return (0.0, 0.0, 0.0)
        
        ri_values = [
            self.correct_temperature(
                self.measurements[sid].ri_value,
                self.measurements[sid].temperature
            )
            for sid in sample_ids
            if sid in self.measurements
        ]
        
        if not ri_values:
            return (0.0, 0.0, 0.0)
        
        return (min(ri_values), max(ri_values), sum(ri_values) / len(ri_values))

    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics."""
        if not self.comparisons:
            match_distribution = {}
        else:
            match_distribution = {}
            for comp in self.comparisons:
                level = comp.match_level.value
                match_distribution[level] = match_distribution.get(level, 0) + 1
        
        return {
            "total_measurements": self.total_measurements,
            "total_comparisons": self.total_comparisons,
            "match_distribution": match_distribution,
            "measurement_methods": [
                m.measurement_method.value
                for m in self.measurements.values()
            ],
        }


# Example usage
if __name__ == "__main__":
    print("=== REFRACTIVE INDEX ANALYZER DEMO ===\n")
    
    analyzer = RefractiveIndexAnalyzer()
    
    # Scenario 1: Crime scene vs suspect samples
    print("=== SCENARIO 1: Crime Scene Comparison ===")
    
    # Crime scene glass
    crime_scene = analyzer.measure_ri(
        sample_id="CRIME_001",
        ri_value=1.51850,
        temperature=22.0,
        method=RIMeasurementMethod.GRIM,
        replicates=[1.51848, 1.51850, 1.51852, 1.51851]
    )
    
    print(f"Crime scene glass: RI = {crime_scene.ri_value:.5f} at {crime_scene.temperature}°C")
    if crime_scene.standard_deviation:
        print(f"Std dev: ±{crime_scene.standard_deviation:.5f}")
    
    # Suspect's shoe glass
    suspect_glass = analyzer.measure_ri(
        sample_id="SUSPECT_001",
        ri_value=1.51848,
        temperature=21.5,
        method=RIMeasurementMethod.GRIM,
        replicates=[1.51846, 1.51848, 1.51849, 1.51848]
    )
    
    print(f"Suspect glass: RI = {suspect_glass.ri_value:.5f} at {suspect_glass.temperature}°C\n")
    
    # Compare
    comparison = analyzer.compare_ri("CRIME_001", "SUSPECT_001")
    
    print(f"=== COMPARISON RESULT ===")
    print(f"Match Level: {comparison.match_level.value.upper()}")
    print(f"Confidence: {comparison.confidence:.0%}")
    print(f"RI Difference: {comparison.absolute_difference:.5f}")
    print(f"\nReasoning:")
    for reason in comparison.reasoning:
        print(f"  {reason}")
    
    # Scenario 2: Multiple window samples
    print("\n\n=== SCENARIO 2: Hit-and-Run Investigation ===")
    
    # Scene evidence
    analyzer.measure_ri("SCENE_GLASS", 1.51920, 23.0, RIMeasurementMethod.GRIM)
    
    # Multiple vehicle windows tested
    analyzer.measure_ri("VEHICLE_A", 1.51918, 23.0, RIMeasurementMethod.GRIM)
    analyzer.measure_ri("VEHICLE_B", 1.52150, 23.0, RIMeasurementMethod.GRIM)
    analyzer.measure_ri("VEHICLE_C", 1.51750, 23.0, RIMeasurementMethod.GRIM)
    
    # Batch compare
    comparisons = analyzer.batch_compare(
        "SCENE_GLASS",
        ["VEHICLE_A", "VEHICLE_B", "VEHICLE_C"]
    )
    
    print("Comparing scene glass to 3 vehicles:")
    for i, comp in enumerate(comparisons, 1):
        print(f"\n  Vehicle {comp.sample2_id[-1]}:")
        print(f"    RI difference: {comp.absolute_difference:.5f}")
        print(f"    Match: {comp.match_level.value}")
        if comp.match_level == MatchLevel.INDISTINGUISHABLE:
            print(f"    ★ POTENTIAL MATCH - Further testing recommended")
    
    # Scenario 3: Temperature correction importance
    print("\n\n=== SCENARIO 3: Temperature Correction ===")
    
    # Same glass measured at different temperatures
    analyzer.measure_ri("GLASS_HOT", 1.51800, 30.0, RIMeasurementMethod.GRIM)
    analyzer.measure_ri("GLASS_COLD", 1.51807, 20.0, RIMeasurementMethod.GRIM)
    
    meas_hot = analyzer.measurements["GLASS_HOT"]
    meas_cold = analyzer.measurements["GLASS_COLD"]
    
    corrected_hot = analyzer.correct_temperature(meas_hot.ri_value, meas_hot.temperature)
    corrected_cold = analyzer.correct_temperature(meas_cold.ri_value, meas_cold.temperature)
    
    print(f"Sample measured at 30°C: RI = {meas_hot.ri_value:.5f}")
    print(f"  Corrected to 25°C: RI = {corrected_hot:.5f}")
    print(f"\nSample measured at 20°C: RI = {meas_cold.ri_value:.5f}")
    print(f"  Corrected to 25°C: RI = {corrected_cold:.5f}")
    print(f"\nDifference after correction: {abs(corrected_hot - corrected_cold):.5f}")
    print("(Temperature correction essential for accurate comparison)")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = analyzer.get_statistics()
    print(f"Total measurements: {stats['total_measurements']}")
    print(f"Total comparisons: {stats['total_comparisons']}")
    if stats['match_distribution']:
        print(f"Match distribution:")
        for level, count in stats['match_distribution'].items():
            print(f"  {level}: {count}")
