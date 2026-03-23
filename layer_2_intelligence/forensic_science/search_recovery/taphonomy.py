"""
Taphonomy Analysis
==================

Postmortem processes, decomposition stages, and remains analysis for
forensic search and recovery operations.

Based on: "Cadaver Dog Handbook" Chapter 9 (Taphonomy)

Taphonomy: The study of what happens to organisms after death,
            including decomposition, disarticulation, scavenging,
            and environmental modification.

Key Processes:
- Decomposition (autolysis, putrefaction, skeletonization)
- Disarticulation (joint separation)
- Scavenger modification (scatter, tooth marks, consumption)
- Environmental effects (weather, water, soil, insects)

Applications:
- Postmortem interval (PMI) estimation
- Search strategy adaptation
- Evidence preservation
- Scene reconstruction
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, List, Dict, Tuple
import math


class DecompositionStage(Enum):
    """Stages of human decomposition (Chapter 9)."""
    FRESH = "fresh"  # 0-2 days: Minimal decomposition, autolysis begins
    BLOAT = "bloat"  # 2-7 days: Gas accumulation, purge fluid
    ACTIVE_DECAY = "active_decay"  # 7-30 days: Tissue liquefaction, strong odor
    ADVANCED_DECAY = "advanced_decay"  # 30-90 days: Mostly skeletonized, some tissue
    SKELETONIZATION = "skeletonization"  # 90+ days: Bone only, no soft tissue


class DisarticulationPattern(Enum):
    """Patterns of skeletal disarticulation."""
    NONE = "none"  # Articulated skeleton
    PARTIAL = "partial"  # Some joint separation
    SCATTERED_CLOSE = "scattered_close"  # Within 10 meters
    SCATTERED_WIDE = "scattered_wide"  # Beyond 10 meters
    EXTENSIVE = "extensive"  # Multiple separate locations


class ScavengerType(Enum):
    """Animals that modify human remains."""
    CARNIVORE_LARGE = "carnivore_large"  # Bears, coyotes, wolves
    CARNIVORE_SMALL = "carnivore_small"  # Foxes, raccoons, opossums
    RODENT = "rodent"  # Mice, rats, squirrels
    BIRD = "bird"  # Vultures, crows, ravens
    INSECT = "insect"  # Flies, beetles, ants
    DOMESTIC = "domestic"  # Dogs, cats
    AQUATIC = "aquatic"  # Fish, turtles, crustaceans


class EnvironmentalFactor(Enum):
    """Environmental conditions affecting decomposition."""
    TEMPERATURE_COLD = "temperature_cold"  # Below 40°F - slows decomposition
    TEMPERATURE_MODERATE = "temperature_moderate"  # 40-80°F - normal rate
    TEMPERATURE_HOT = "temperature_hot"  # Above 80°F - accelerates
    MOISTURE_DRY = "moisture_dry"  # Mummification possible
    MOISTURE_WET = "moisture_wet"  # Adipocere formation
    MOISTURE_SUBMERGED = "moisture_submerged"  # Water decomposition
    SOIL_ACIDIC = "soil_acidic"  # pH < 6.0
    SOIL_ALKALINE = "soil_alkaline"  # pH > 7.5
    BURIAL_SHALLOW = "burial_shallow"  # 0-1 foot
    BURIAL_DEEP = "burial_deep"  # > 2 feet
    EXPOSURE_OUTDOOR = "exposure_outdoor"  # Surface, exposed to elements
    EXPOSURE_INDOOR = "exposure_indoor"  # Protected from elements
    EXPOSURE_VEHICLE = "exposure_vehicle"  # Enclosed space


class ScavengerActivity(Enum):
    """Types of scavenger modification."""
    TOOTH_MARKS = "tooth_marks"  # Gnawing, punctures
    DISMEMBERMENT = "dismemberment"  # Body parts separated
    CONSUMPTION = "consumption"  # Tissue removed
    SCATTER = "scatter"  # Remains dispersed
    CACHING = "caching"  # Hidden by animal
    TRANSPORT = "transport"  # Moved from death location


@dataclass
class TaphonomicObservation:
    """Single taphonomic observation at scene."""
    observation_id: str
    timestamp: datetime
    observer: str
    observation_type: str  # "decomposition", "disarticulation", "scavenger", "environment"
    description: str
    location: Tuple[float, float]
    evidence_markers: List[str] = field(default_factory=list)
    photographs: List[str] = field(default_factory=list)


@dataclass
class DecompositionAnalysis:
    """Decomposition stage analysis."""
    stage: DecompositionStage
    confidence: str  # "high", "moderate", "low"
    
    # Observable indicators
    soft_tissue_present: bool
    bloating_present: bool
    purge_fluid_present: bool
    active_insect_activity: bool
    skeletonization_percent: float  # 0-100
    mummification: bool
    adipocere_formation: bool
    
    # Environmental context
    temperature_avg_f: float
    moisture_condition: str
    sun_exposure: str  # "full", "partial", "shaded"
    burial_depth_inches: Optional[float]
    
    # Scent availability
    expected_scent_strength: str  # "strong", "moderate", "weak", "minimal"
    scent_characteristics: List[str] = field(default_factory=list)


@dataclass
class DisarticulationAnalysis:
    """Skeletal disarticulation analysis."""
    pattern: DisarticulationPattern
    
    # Joint separation details
    skull_separated: bool
    mandible_separated: bool
    vertebrae_separated: bool
    ribs_separated: bool
    pelvis_separated: bool
    limbs_separated: bool
    hands_feet_separated: bool
    
    # Scatter pattern
    scatter_radius_ft: float
    scatter_direction: Optional[str]  # "downhill", "toward_water", "random"
    highest_concentration: Tuple[float, float]  # Location
    
    # Cause analysis
    likely_cause: str  # "decomposition", "scavenger", "water_flow", "terrain"
    evidence_of_scavenging: bool


@dataclass
class ScavengerAnalysis:
    """Scavenger activity analysis."""
    scavenger_types_present: List[ScavengerType]
    activity_level: str  # "none", "minimal", "moderate", "extensive"
    
    # Evidence
    tooth_marks_observed: bool
    gnaw_marks: bool
    consumption_pattern: str  # "none", "soft_tissue_only", "cartilage", "bone"
    scatter_pattern: bool
    caching_evidence: bool
    
    # Identification clues
    scat_present: bool
    tracks_present: bool
    hair_present: bool
    
    # Impact on search
    expected_scatter_radius_ft: float
    search_expansion_recommended: bool
    
    tooth_mark_characteristics: List[str] = field(default_factory=list)


@dataclass
class PostmortemIntervalEstimate:
    """
    Estimated time since death based on taphonomic indicators.
    
    Note: Should be corroborated with entomology, pathology, and
          missing person timeline.
    """
    estimated_pmi_days: float
    confidence_range_days: Tuple[float, float]  # (min, max)
    confidence_level: str  # "high", "moderate", "low"
    estimation_method: str  # "decomposition_stage", "entomology", "combined"
    
    # Basis for estimate
    primary_indicators: List[str] = field(default_factory=list)
    supporting_indicators: List[str] = field(default_factory=list)
    confounding_factors: List[str] = field(default_factory=list)


class TaphonomyAnalyzer:
    """
    Taphonomic analysis engine for forensic search operations.
    
    Analyzes postmortem processes to:
    - Estimate postmortem interval (PMI)
    - Predict scent availability for cadaver dogs
    - Guide search expansion for scattered remains
    - Document scene modifications
    
    Based on Rebmann/David/Sorg forensic anthropology methodology.
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.observations: List[TaphonomicObservation] = []
        self.analyses: List[Dict] = []
        
    def assess_decomposition_stage(
        self,
        soft_tissue_percent: float,
        bloating: bool,
        purge_fluid: bool,
        insect_activity: bool,
        temperature_avg_f: float,
        moisture: str,
        days_since_last_seen: Optional[float] = None
    ) -> DecompositionAnalysis:
        """
        Assess decomposition stage from observable indicators.
        
        Based on Chapter 9 decomposition progression.
        """
        if self.verbose:
            print(f"\n🔬 Decomposition Stage Assessment")
            print(f"   Soft tissue present: {soft_tissue_percent:.1f}%")
            print(f"   Bloating: {bloating}")
            print(f"   Purge fluid: {purge_fluid}")
            print(f"   Insect activity: {insect_activity}")
            print(f"   Temperature: {temperature_avg_f}°F")
            print(f"   Moisture: {moisture}")
            if days_since_last_seen:
                print(f"   Days since last seen: {days_since_last_seen:.1f}")
        
        # Determine stage
        skeletonization_percent = 100 - soft_tissue_percent
        
        if soft_tissue_percent > 90 and not bloating:
            stage = DecompositionStage.FRESH
            confidence = "high"
            scent_strength = "minimal"
            scent_chars = ["minimal_odor", "fresh_tissue"]
            
        elif bloating and soft_tissue_percent > 70:
            stage = DecompositionStage.BLOAT
            confidence = "high"
            scent_strength = "strong"
            scent_chars = ["gas_accumulation", "purge_fluid", "intense_odor"]
            
        elif soft_tissue_percent > 30 and soft_tissue_percent <= 70:
            stage = DecompositionStage.ACTIVE_DECAY
            confidence = "high"
            scent_strength = "strong"
            scent_chars = ["tissue_liquefaction", "very_strong_odor", "active_decomposition"]
            
        elif soft_tissue_percent > 5 and soft_tissue_percent <= 30:
            stage = DecompositionStage.ADVANCED_DECAY
            confidence = "moderate"
            scent_strength = "moderate"
            scent_chars = ["mostly_skeletonized", "residual_tissue", "moderate_odor"]
            
        else:  # soft_tissue_percent <= 5
            stage = DecompositionStage.SKELETONIZATION
            confidence = "moderate"
            scent_strength = "weak"
            scent_chars = ["bone_only", "minimal_odor", "trace_scent"]
        
        # Check for special conditions
        mummification = False
        adipocere = False
        
        if moisture == "dry" and temperature_avg_f < 90:
            mummification = True
            scent_strength = "weak"
            scent_chars.append("mummification")
            
        if moisture in ["wet", "submerged"] and temperature_avg_f < 70:
            adipocere = True
            scent_chars.append("adipocere_formation")
        
        analysis = DecompositionAnalysis(
            stage=stage,
            confidence=confidence,
            soft_tissue_present=soft_tissue_percent > 5,
            bloating_present=bloating,
            purge_fluid_present=purge_fluid,
            active_insect_activity=insect_activity,
            skeletonization_percent=skeletonization_percent,
            mummification=mummification,
            adipocere_formation=adipocere,
            temperature_avg_f=temperature_avg_f,
            moisture_condition=moisture,
            sun_exposure="unknown",
            burial_depth_inches=None,
            expected_scent_strength=scent_strength,
            scent_characteristics=scent_chars
        )
        
        if self.verbose:
            print(f"\n   ✅ Stage: {stage.value.upper()}")
            print(f"   Confidence: {confidence}")
            print(f"   Skeletonization: {skeletonization_percent:.1f}%")
            print(f"   Expected scent: {scent_strength}")
            if mummification:
                print(f"   ⚠️  Mummification present - reduced scent")
            if adipocere:
                print(f"   ⚠️  Adipocere formation - altered decomposition")
        
        return analysis
    
    def analyze_disarticulation(
        self,
        skull_present: bool,
        skull_separated: bool,
        vertebrae_scattered: bool,
        limbs_separated: bool,
        scatter_radius_ft: float,
        terrain_slope: str  # "flat", "gentle", "steep"
    ) -> DisarticulationAnalysis:
        """
        Analyze skeletal disarticulation pattern.
        
        Joint separation occurs naturally during decomposition
        but is accelerated by scavengers and terrain.
        """
        if self.verbose:
            print(f"\n🦴 Disarticulation Analysis")
            print(f"   Skull separated: {skull_separated}")
            print(f"   Vertebrae scattered: {vertebrae_scattered}")
            print(f"   Limbs separated: {limbs_separated}")
            print(f"   Scatter radius: {scatter_radius_ft} ft")
            print(f"   Terrain: {terrain_slope}")
        
        # Determine pattern
        if scatter_radius_ft < 3:
            pattern = DisarticulationPattern.NONE
        elif scatter_radius_ft < 10:
            pattern = DisarticulationPattern.PARTIAL
        elif scatter_radius_ft < 50:
            pattern = DisarticulationPattern.SCATTERED_CLOSE
        elif scatter_radius_ft < 200:
            pattern = DisarticulationPattern.SCATTERED_WIDE
        else:
            pattern = DisarticulationPattern.EXTENSIVE
        
        # Determine likely cause
        if terrain_slope == "steep" and scatter_radius_ft > 20:
            likely_cause = "terrain_gravity"
            scatter_dir = "downhill"
        elif vertebrae_scattered and limbs_separated:
            likely_cause = "scavenger_activity"
            scatter_dir = "random"
            evidence_scavenging = True
        else:
            likely_cause = "natural_decomposition"
            scatter_dir = None
            evidence_scavenging = False
        
        analysis = DisarticulationAnalysis(
            pattern=pattern,
            skull_separated=skull_separated,
            mandible_separated=True if skull_separated else False,
            vertebrae_separated=vertebrae_scattered,
            ribs_separated=vertebrae_scattered,
            pelvis_separated=limbs_separated,
            limbs_separated=limbs_separated,
            hands_feet_separated=limbs_separated,
            scatter_radius_ft=scatter_radius_ft,
            scatter_direction=scatter_dir,
            highest_concentration=(0.0, 0.0),  # Would be actual location
            likely_cause=likely_cause,
            evidence_of_scavenging=evidence_scavenging
        )
        
        if self.verbose:
            print(f"\n   ✅ Pattern: {pattern.value.upper()}")
            print(f"   Likely cause: {likely_cause}")
            if scatter_dir:
                print(f"   Scatter direction: {scatter_dir}")
            if evidence_scavenging:
                print(f"   ⚠️  Scavenger activity suspected")
        
        return analysis
    
    def analyze_scavenger_activity(
        self,
        tooth_marks: bool,
        gnaw_marks: bool,
        missing_elements: List[str],
        scatter_present: bool,
        scatter_radius_ft: float,
        scat_found: bool,
        tracks_found: bool
    ) -> ScavengerAnalysis:
        """
        Analyze evidence of scavenger modification.
        
        Based on Chapter 9 scavenger patterns and effects.
        """
        if self.verbose:
            print(f"\n🐾 Scavenger Activity Analysis")
            print(f"   Tooth marks: {tooth_marks}")
            print(f"   Gnaw marks: {gnaw_marks}")
            print(f"   Missing elements: {len(missing_elements)}")
            print(f"   Scatter: {scatter_present}")
            print(f"   Scat found: {scat_found}")
            print(f"   Tracks found: {tracks_found}")
        
        # Determine activity level
        evidence_count = sum([tooth_marks, gnaw_marks, scatter_present, scat_found, tracks_found])
        
        if evidence_count == 0:
            activity = "none"
            scavenger_types = []
            expand_search = False
            expected_scatter = 0
        elif evidence_count <= 2:
            activity = "minimal"
            scavenger_types = [ScavengerType.RODENT, ScavengerType.BIRD]
            expand_search = False
            expected_scatter = scatter_radius_ft
        elif evidence_count <= 3:
            activity = "moderate"
            scavenger_types = [ScavengerType.CARNIVORE_SMALL, ScavengerType.BIRD]
            expand_search = True
            expected_scatter = scatter_radius_ft * 2
        else:
            activity = "extensive"
            scavenger_types = [ScavengerType.CARNIVORE_LARGE, ScavengerType.CARNIVORE_SMALL]
            expand_search = True
            expected_scatter = scatter_radius_ft * 3
        
        # Tooth mark characteristics
        tooth_chars = []
        if tooth_marks:
            if gnaw_marks:
                tooth_chars.append("gnawing_pattern")
                tooth_chars.append("puncture_marks")
            else:
                tooth_chars.append("carnivore_bites")
        
        # Consumption pattern
        if len(missing_elements) == 0:
            consumption = "none"
        elif any("soft" in elem for elem in missing_elements):
            consumption = "soft_tissue_only"
        elif any("cartilage" in elem for elem in missing_elements):
            consumption = "cartilage"
        else:
            consumption = "bone"
        
        analysis = ScavengerAnalysis(
            scavenger_types_present=scavenger_types,
            activity_level=activity,
            tooth_marks_observed=tooth_marks,
            tooth_mark_characteristics=tooth_chars,
            gnaw_marks=gnaw_marks,
            consumption_pattern=consumption,
            scatter_pattern=scatter_present,
            caching_evidence=False,
            scat_present=scat_found,
            tracks_present=tracks_found,
            hair_present=False,
            expected_scatter_radius_ft=expected_scatter,
            search_expansion_recommended=expand_search
        )
        
        if self.verbose:
            print(f"\n   ✅ Activity level: {activity.upper()}")
            print(f"   Scavenger types: {[s.value for s in scavenger_types]}")
            print(f"   Consumption: {consumption}")
            if expand_search:
                print(f"   ⚠️  RECOMMEND: Expand search to {expected_scatter:.0f} ft radius")
        
        return analysis
    
    def estimate_pmi(
        self,
        decomp_analysis: DecompositionAnalysis,
        temperature_avg_f: float,
        days_since_last_seen: Optional[float] = None
    ) -> PostmortemIntervalEstimate:
        """
        Estimate postmortem interval from decomposition stage.
        
        Uses Accumulated Degree Days (ADD) method adjusted for
        temperature and environmental conditions.
        
        Note: This is a simplified estimation. Real forensic cases
              require entomology and pathology consultation.
        """
        if self.verbose:
            print(f"\n⏱️  Postmortem Interval Estimation")
            print(f"   Decomposition stage: {decomp_analysis.stage.value}")
            print(f"   Average temperature: {temperature_avg_f}°F")
        
        # Base estimates by stage (temperate conditions ~70°F)
        stage_estimates = {
            DecompositionStage.FRESH: (0.5, 2.0),
            DecompositionStage.BLOAT: (2.0, 7.0),
            DecompositionStage.ACTIVE_DECAY: (7.0, 30.0),
            DecompositionStage.ADVANCED_DECAY: (30.0, 90.0),
            DecompositionStage.SKELETONIZATION: (90.0, 365.0)
        }
        
        base_min, base_max = stage_estimates[decomp_analysis.stage]
        
        # Temperature adjustment factor
        # Warmer = faster decomposition, Colder = slower
        if temperature_avg_f > 80:
            temp_factor = 0.7  # Faster
        elif temperature_avg_f > 60:
            temp_factor = 1.0  # Normal
        elif temperature_avg_f > 40:
            temp_factor = 1.5  # Slower
        else:
            temp_factor = 2.5  # Much slower
        
        # Moisture adjustment
        if decomp_analysis.moisture_condition == "dry":
            moisture_factor = 1.5  # Mummification slows
        elif decomp_analysis.moisture_condition in ["wet", "submerged"]:
            moisture_factor = 1.3  # Adipocere slows
        else:
            moisture_factor = 1.0
        
        # Combined adjustment
        adjusted_min = base_min * temp_factor * moisture_factor
        adjusted_max = base_max * temp_factor * moisture_factor
        
        estimated_pmi = (adjusted_min + adjusted_max) / 2
        
        # Confidence determination
        if days_since_last_seen and abs(estimated_pmi - days_since_last_seen) < 7:
            confidence = "high"
        elif decomp_analysis.confidence == "high":
            confidence = "moderate"
        else:
            confidence = "low"
        
        # Indicators
        primary_indicators = [
            f"decomposition_stage_{decomp_analysis.stage.value}",
            f"skeletonization_{decomp_analysis.skeletonization_percent:.0f}%"
        ]
        
        if decomp_analysis.bloating_present:
            primary_indicators.append("bloating_present")
        if decomp_analysis.active_insect_activity:
            primary_indicators.append("insect_activity")
        
        confounding = []
        if decomp_analysis.mummification:
            confounding.append("mummification_slows_decomposition")
        if decomp_analysis.adipocere_formation:
            confounding.append("adipocere_slows_decomposition")
        if temperature_avg_f < 40 or temperature_avg_f > 90:
            confounding.append("extreme_temperature")
        
        estimate = PostmortemIntervalEstimate(
            estimated_pmi_days=estimated_pmi,
            confidence_range_days=(adjusted_min, adjusted_max),
            confidence_level=confidence,
            primary_indicators=primary_indicators,
            supporting_indicators=[f"temperature_{temperature_avg_f:.0f}F"],
            confounding_factors=confounding,
            estimation_method="decomposition_stage"
        )
        
        if self.verbose:
            print(f"\n   ✅ Estimated PMI: {estimated_pmi:.1f} days")
            print(f"   Confidence range: {adjusted_min:.1f} - {adjusted_max:.1f} days")
            print(f"   Confidence level: {confidence}")
            if days_since_last_seen:
                print(f"   Missing person timeline: {days_since_last_seen:.1f} days")
                diff = abs(estimated_pmi - days_since_last_seen)
                if diff < 7:
                    print(f"   ✅ Good correlation (±{diff:.1f} days)")
                else:
                    print(f"   ⚠️  Timeline discrepancy (±{diff:.1f} days)")
            if confounding:
                print(f"\n   ⚠️  Confounding factors:")
                for factor in confounding:
                    print(f"      - {factor}")
        
        return estimate


def demo_taphonomy_analysis():
    """Demonstrate taphonomic analysis workflow."""
    print("=" * 80)
    print("TAPHONOMIC ANALYSIS DEMONSTRATION")
    print("=" * 80)
    print("\nScenario: Outdoor remains recovery - hilly forested terrain")
    print("          Moderate scavenger activity, 3-week timeline")
    print("\nBased on: 'Cadaver Dog Handbook' Chapter 9 (Taphonomy)")
    print()
    
    analyzer = TaphonomyAnalyzer(verbose=True)
    
    # Decomposition assessment
    print("=" * 80)
    print("DECOMPOSITION STAGE ASSESSMENT")
    print("=" * 80)
    
    decomp = analyzer.assess_decomposition_stage(
        soft_tissue_percent=45.0,
        bloating=False,
        purge_fluid=True,
        insect_activity=True,
        temperature_avg_f=68.0,
        moisture="moderate",
        days_since_last_seen=21.0
    )
    
    # Disarticulation analysis
    print("\n" + "=" * 80)
    print("DISARTICULATION ANALYSIS")
    print("=" * 80)
    
    disartic = analyzer.analyze_disarticulation(
        skull_present=True,
        skull_separated=True,
        vertebrae_scattered=True,
        limbs_separated=True,
        scatter_radius_ft=35.0,
        terrain_slope="gentle"
    )
    
    # Scavenger activity
    print("\n" + "=" * 80)
    print("SCAVENGER ACTIVITY ANALYSIS")
    print("=" * 80)
    
    scavenger = analyzer.analyze_scavenger_activity(
        tooth_marks=True,
        gnaw_marks=True,
        missing_elements=["soft_tissue_arms", "soft_tissue_legs"],
        scatter_present=True,
        scatter_radius_ft=35.0,
        scat_found=True,
        tracks_found=False
    )
    
    # PMI estimation
    print("\n" + "=" * 80)
    print("POSTMORTEM INTERVAL ESTIMATION")
    print("=" * 80)
    
    pmi = analyzer.estimate_pmi(
        decomp_analysis=decomp,
        temperature_avg_f=68.0,
        days_since_last_seen=21.0
    )
    
    # Summary
    print("\n" + "=" * 80)
    print("TAPHONOMIC ANALYSIS SUMMARY")
    print("=" * 80)
    print(f"\nDecomposition: {decomp.stage.value.upper()}")
    print(f"Disarticulation: {disartic.pattern.value.upper()}")
    print(f"Scavenger activity: {scavenger.activity_level.upper()}")
    print(f"Estimated PMI: {pmi.estimated_pmi_days:.1f} days (range: {pmi.confidence_range_days[0]:.1f}-{pmi.confidence_range_days[1]:.1f})")
    print(f"Expected scent: {decomp.expected_scent_strength.upper()}")
    
    if scavenger.search_expansion_recommended:
        print(f"\n⚠️  CRITICAL: Expand search to {scavenger.expected_scatter_radius_ft:.0f} ft radius")
        print(f"            Scavenger scatter likely beyond initial area")
    
    print("\n" + "=" * 80)
    print("Analysis complete - ready for medical examiner consultation")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("TAPHONOMY ANALYSIS MODULE")
    print("Cadaver Dog Handbook - Chapter 9 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED FORENSIC INVESTIGATIONS ONLY")
    print("⚠️  Medical examiner and forensic anthropologist coordination required\n")
    
    demo_taphonomy_analysis()
    
    print("\n" + "=" * 80)
    print("TAPHONOMIC ANALYSIS DEMONSTRATION COMPLETE")
    print("=" * 80)
