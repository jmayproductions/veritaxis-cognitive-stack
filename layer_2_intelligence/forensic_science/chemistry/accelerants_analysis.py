"""
Accelerants Analysis Module
Specialized forensic analysis for fire accelerants and incendiary materials.

This module provides comprehensive analysis for:
- Hydrocarbon accelerant identification
- Ignitable liquid residue (ILR) analysis
- Fire pattern and burn damage assessment
- Accelerant comparison and classification
- Fire scene reconstruction support
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from enum import Enum
import re

from .core_framework import (
    ChemistryAnalyzer, ChemicalEvidence, AnalyticalResult, ComparisonAnalysis,
    AnalysisMethod, TestResult, EvidenceType
)


class AccelerantClass(Enum):
    """ASTM E1618 accelerant classification"""
    GASOLINE = "gasoline"
    PETROLEUM_DISTILLATES = "petroleum_distillates"
    ISOPARAFFINIC_PRODUCTS = "isoparaffinic_products"
    AROMATIC_PRODUCTS = "aromatic_products"
    NAPHTHENIC_PARAFFINIC_PRODUCTS = "naphthenic_paraffinic_products"
    NORMAL_ALKANE_PRODUCTS = "normal_alkane_products"
    DEAROMATIZED_DISTILLATES = "dearomatized_distillates"
    OXYGENATED_SOLVENTS = "oxygenated_solvents"
    OTHER = "other"
    UNKNOWN = "unknown"


class EvaporationLevel(Enum):
    """Degree of evaporation/weathering"""
    FRESH = "fresh"
    LIGHT_EVAPORATION = "light_evaporation"
    MODERATE_EVAPORATION = "moderate_evaporation"
    HEAVY_EVAPORATION = "heavy_evaporation"
    SEVERELY_WEATHERED = "severely_weathered"


class ExtractMethod(Enum):
    """Sample extraction methods"""
    PASSIVE_HEADSPACE = "passive_headspace"
    HEATED_HEADSPACE = "heated_headspace"
    SOLID_PHASE_MICROEXTRACTION = "spme"
    STEAM_DISTILLATION = "steam_distillation"
    SOLVENT_EXTRACTION = "solvent_extraction"
    ACTIVATED_CHARCOAL_STRIP = "acs"


class FirePattern(Enum):
    """Fire damage patterns"""
    V_PATTERN = "v_pattern"
    POUR_PATTERN = "pour_pattern"
    TRAILER_PATTERN = "trailer_pattern"
    POOLING_PATTERN = "pooling_pattern"
    LOW_BURN = "low_burn"
    PROTECTED_AREA = "protected_area"
    SPALLING = "spalling"
    CLEAN_BURN = "clean_burn"


@dataclass
class ChromatographicPeak:
    """GC peak information"""
    retention_time: float  # minutes
    peak_area: float
    compound_name: str = ""
    molecular_weight: Optional[float] = None
    mass_spectrum: Dict[int, float] = field(default_factory=dict)
    
    # Peak characteristics
    peak_height: Optional[float] = None
    peak_width: Optional[float] = None
    baseline_resolution: Optional[float] = None


@dataclass
class AccelerantProfile:
    """Chemical profile of accelerant"""
    accelerant_class: AccelerantClass = AccelerantClass.UNKNOWN
    brand_indication: Optional[str] = None
    evaporation_level: EvaporationLevel = EvaporationLevel.FRESH
    
    # Hydrocarbon composition
    carbon_range: Tuple[int, int] = (6, 20)  # C6-C20
    aromatic_content: float = 0.0  # Percentage
    branched_content: float = 0.0  # Percentage
    cyclic_content: float = 0.0  # Percentage
    
    # Target compound analysis
    target_compounds: List[str] = field(default_factory=list)
    compound_ratios: Dict[str, float] = field(default_factory=dict)
    
    # Chromatographic data
    gc_peaks: List[ChromatographicPeak] = field(default_factory=list)
    total_extractable_hydrocarbons: float = 0.0  # mg/L


@dataclass
class FireDamageAnalysis:
    """Fire damage pattern analysis"""
    fire_patterns: List[FirePattern] = field(default_factory=list)
    origin_location: Optional[Tuple[float, float, float]] = None
    burn_severity: str = "moderate"
    
    # Temperature indicators
    estimated_temperature: Optional[float] = None  # Celsius
    temperature_indicators: List[str] = field(default_factory=list)
    
    # Burn time estimation
    estimated_burn_time: Optional[float] = None  # minutes
    fire_spread_direction: str = ""
    
    # Evidence of accelerant use
    accelerant_indicators: List[str] = field(default_factory=list)
    pour_pattern_locations: List[str] = field(default_factory=list)


@dataclass
class AccelerantsResult(AnalyticalResult):
    """Specialized accelerants analysis results"""
    accelerant_profile: Optional[AccelerantProfile] = None
    fire_damage_analysis: Optional[FireDamageAnalysis] = None
    
    # Sample information
    extraction_method: Optional[ExtractMethod] = None
    substrate_material: str = ""
    collection_location: str = ""
    
    # Comparison standards
    reference_standards_tested: List[str] = field(default_factory=list)
    background_interference: bool = False
    pyrolysis_products_detected: bool = False


class AccelerantsAnalyzer(ChemistryAnalyzer):
    """
    Specialized analyzer for fire accelerants and ignitable liquids
    """
    
    def __init__(self):
        super().__init__("AccelerantsAnalyzer")
        
        # Accelerant databases
        self.accelerant_standards: Dict[str, AccelerantProfile] = {}
        self.target_compounds: Dict[str, List[str]] = {}
        self.interference_compounds: List[str] = []
        self.brand_indicators: Dict[str, List[str]] = {}
        
        # Fire pattern databases
        self.temperature_indicators: Dict[str, float] = {}
        self.burn_rate_data: Dict[str, float] = {}
        
        # Load reference databases
        self._load_accelerant_databases()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> AccelerantsResult:
        """
        Perform accelerants analysis
        
        Args:
            evidence_id: Evidence to analyze
            method: Analysis method
            parameters: Method parameters
            
        Returns:
            AccelerantsResult: Complete accelerants analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        evidence = self.evidence_database[evidence_id]
        
        # Create accelerants result
        result = AccelerantsResult(
            evidence_id=evidence_id,
            analysis_method=method,
            analyst="Accelerants Analysis System",
            instrument_id=parameters.get('instrument', 'Unknown'),
            analysis_parameters=parameters
        )
        
        # Extract sample information
        result.extraction_method = ExtractMethod(parameters.get('extraction_method', 'passive_headspace'))
        result.substrate_material = parameters.get('substrate_material', 'unknown')
        result.collection_location = parameters.get('collection_location', '')
        
        # Determine analysis type
        analysis_type = parameters.get('analysis_type', 'accelerant_detection')
        
        if analysis_type == 'accelerant_detection':
            result = self._perform_accelerant_detection(result, evidence, parameters)
        elif analysis_type == 'fire_pattern_analysis':
            result = self._analyze_fire_patterns(result, evidence, parameters)
        elif analysis_type == 'comparative_analysis':
            result = self._perform_comparative_analysis(result, evidence, parameters)
        elif analysis_type == 'brand_identification':
            result = self._identify_accelerant_brand(result, evidence, parameters)
        else:
            result.interpretation = f"Analysis type {analysis_type} not supported"
            result.test_result = TestResult.INCONCLUSIVE
            
        # Store result
        self.results_database[result.result_id] = result
        
        # Update sample consumption
        sample_consumed = parameters.get('sample_volume', 1.0)  # mL
        self.update_sample_consumption(evidence_id, method, sample_consumed)
        
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare accelerant evidence
        
        Args:
            evidence_1_id: First accelerant sample
            evidence_2_id: Second accelerant sample
            methods: Comparison methods
            
        Returns:
            ComparisonAnalysis: Detailed comparison
        """
        comparison = ComparisonAnalysis(
            evidence_1_id=evidence_1_id,
            evidence_2_id=evidence_2_id,
            analyst="Accelerants Comparison System",
            methods_used=methods
        )
        
        # Get analysis results for both samples
        results_1 = [r for r in self.results_database.values() if r.evidence_id == evidence_1_id]
        results_2 = [r for r in self.results_database.values() if r.evidence_id == evidence_2_id]
        
        if not results_1 or not results_2:
            comparison.comparison_result = "inconclusive"
            comparison.examiner_conclusion = "Insufficient analysis data for comparison"
            return comparison
            
        # Perform detailed comparison
        comparison = self._perform_accelerant_comparison(comparison, results_1, results_2)
        
        # Store comparison
        self.comparison_database[comparison.comparison_id] = comparison
        
        return comparison
    
    def _perform_accelerant_detection(self, result: AccelerantsResult, 
                                    evidence: ChemicalEvidence, 
                                    parameters: Dict[str, Any]) -> AccelerantsResult:
        """Perform accelerant detection and classification"""
        
        # Simulate GC-MS analysis data
        gc_data = parameters.get('gc_data', {
            'peaks': [
                {'retention_time': 12.5, 'area': 1500000, 'compound': 'toluene'},
                {'retention_time': 15.2, 'area': 2200000, 'compound': 'ethylbenzene'},
                {'retention_time': 16.8, 'area': 1800000, 'compound': 'xylene'},
                {'retention_time': 18.3, 'area': 950000, 'compound': 'styrene'},
                {'retention_time': 22.1, 'area': 1200000, 'compound': 'indane'}
            ],
            'carbon_range': (6, 12),
            'total_ion_current': 8650000
        })
        
        # Create accelerant profile
        profile = AccelerantProfile()
        
        # Process chromatographic peaks
        for peak_data in gc_data.get('peaks', []):
            peak = ChromatographicPeak(
                retention_time=peak_data['retention_time'],
                peak_area=peak_data['area'],
                compound_name=peak_data.get('compound', 'unknown')
            )
            profile.gc_peaks.append(peak)
            
        # Classify accelerant based on peak pattern
        profile.accelerant_class = self._classify_accelerant(profile.gc_peaks)
        profile.carbon_range = gc_data.get('carbon_range', (6, 20))
        
        # Calculate hydrocarbon characteristics
        profile = self._calculate_hydrocarbon_characteristics(profile)
        
        # Assess evaporation level
        profile.evaporation_level = self._assess_evaporation_level(profile.gc_peaks)
        
        # Check for target compounds
        profile.target_compounds = self._identify_target_compounds(profile.gc_peaks)
        
        result.accelerant_profile = profile
        
        # Determine test result
        if profile.accelerant_class != AccelerantClass.UNKNOWN:
            result.test_result = TestResult.POSITIVE
            result.interpretation = f"Ignitable liquid detected: {profile.accelerant_class.value}"
            if profile.evaporation_level != EvaporationLevel.FRESH:
                result.interpretation += f" ({profile.evaporation_level.value})"
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "No ignitable liquid residue detected"
            
        # Check for interferences
        result.background_interference = self._check_background_interference(profile.gc_peaks)
        result.pyrolysis_products_detected = self._check_pyrolysis_products(profile.gc_peaks)
        
        if result.background_interference:
            result.interpretation += " (background interference noted)"
            
        result.quality_score = 0.90
        
        return result
    
    def _analyze_fire_patterns(self, result: AccelerantsResult, 
                              evidence: ChemicalEvidence, 
                              parameters: Dict[str, Any]) -> AccelerantsResult:
        """Analyze fire damage patterns"""
        
        pattern_data = parameters.get('pattern_data', {
            'patterns_observed': ['v_pattern', 'pour_pattern'],
            'burn_severity': 'severe',
            'temperature_indicators': ['glass_cracking', 'steel_deformation'],
            'pour_locations': ['floor', 'stairs', 'doorway']
        })
        
        # Create fire damage analysis
        fire_analysis = FireDamageAnalysis(
            burn_severity=pattern_data.get('burn_severity', 'moderate'),
            temperature_indicators=pattern_data.get('temperature_indicators', []),
            pour_pattern_locations=pattern_data.get('pour_locations', [])
        )
        
        # Process observed patterns
        for pattern_name in pattern_data.get('patterns_observed', []):
            try:
                pattern = FirePattern(pattern_name)
                fire_analysis.fire_patterns.append(pattern)
            except ValueError:
                continue  # Skip unrecognized patterns
                
        # Estimate temperature based on indicators
        fire_analysis.estimated_temperature = self._estimate_fire_temperature(
            pattern_data.get('temperature_indicators', [])
        )
        
        # Assess accelerant indicators
        fire_analysis.accelerant_indicators = self._assess_accelerant_indicators(pattern_data)
        
        # Estimate origin location if provided
        if 'origin_coordinates' in pattern_data:
            fire_analysis.origin_location = pattern_data['origin_coordinates']
            
        result.fire_damage_analysis = fire_analysis
        
        # Determine accelerant likelihood
        accelerant_score = len(fire_analysis.accelerant_indicators)
        
        if accelerant_score >= 3:
            result.test_result = TestResult.PRESUMPTIVE_POSITIVE
            result.interpretation = "Fire patterns consistent with accelerant use"
        elif accelerant_score >= 1:
            result.test_result = TestResult.INCONCLUSIVE
            result.interpretation = "Some patterns suggestive of accelerant use"
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "Fire patterns consistent with natural fire spread"
            
        result.quality_score = 0.75  # Pattern analysis is more subjective
        
        return result
    
    def _perform_comparative_analysis(self, result: AccelerantsResult, 
                                    evidence: ChemicalEvidence, 
                                    parameters: Dict[str, Any]) -> AccelerantsResult:
        """Perform comparative analysis with known standards"""
        
        # Get reference standards to compare against
        standards_tested = parameters.get('reference_standards', [
            'gasoline_87_octane', 'gasoline_93_octane', 'kerosene', 'diesel_fuel'
        ])
        
        result.reference_standards_tested = standards_tested
        
        # Simulate comparison with standards
        comparison_data = parameters.get('comparison_data', {
            'best_match': 'gasoline_87_octane',
            'match_quality': 0.85,
            'distinguishing_features': ['aromatic profile', 'carbon range', 'peak ratios']
        })
        
        best_match = comparison_data.get('best_match')
        match_quality = comparison_data.get('match_quality', 0.0)
        
        if match_quality >= 0.80:
            result.test_result = TestResult.POSITIVE
            result.interpretation = f"Strong correlation with {best_match} (match quality: {match_quality:.2f})"
        elif match_quality >= 0.60:
            result.test_result = TestResult.PRESUMPTIVE_POSITIVE
            result.interpretation = f"Moderate correlation with {best_match} (match quality: {match_quality:.2f})"
        else:
            result.test_result = TestResult.INCONCLUSIVE
            result.interpretation = "No strong correlation with tested standards"
            
        result.quality_score = 0.88
        
        return result
    
    def _identify_accelerant_brand(self, result: AccelerantsResult, 
                                  evidence: ChemicalEvidence, 
                                  parameters: Dict[str, Any]) -> AccelerantsResult:
        """Attempt to identify specific accelerant brand"""
        
        # Simulate brand identification analysis
        brand_data = parameters.get('brand_data', {
            'brand_indicators': ['MTBE_additive', 'specific_aromatic_ratio'],
            'potential_brands': ['Shell', 'Exxon', 'BP'],
            'confidence_level': 'moderate'
        })
        
        indicators = brand_data.get('brand_indicators', [])
        potential_brands = brand_data.get('potential_brands', [])
        
        if indicators and potential_brands:
            result.test_result = TestResult.PRESUMPTIVE_POSITIVE
            brands_list = ', '.join(potential_brands)
            result.interpretation = f"Brand indicators suggest: {brands_list}"
            
            # Create accelerant profile with brand indication
            if not result.accelerant_profile:
                result.accelerant_profile = AccelerantProfile()
            result.accelerant_profile.brand_indication = potential_brands[0]
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "No distinctive brand indicators detected"
            
        result.quality_score = 0.70  # Brand identification is challenging
        
        return result
    
    def _perform_accelerant_comparison(self, comparison: ComparisonAnalysis,
                                     results_1: List[AccelerantsResult],
                                     results_2: List[AccelerantsResult]) -> ComparisonAnalysis:
        """Perform accelerant evidence comparison"""
        
        # Get best results for comparison
        best_result_1 = max(results_1, key=lambda r: r.quality_score)
        best_result_2 = max(results_2, key=lambda r: r.quality_score)
        
        similarities = []
        differences = []
        
        # Compare accelerant profiles
        if (best_result_1.accelerant_profile and best_result_2.accelerant_profile):
            profile_1 = best_result_1.accelerant_profile
            profile_2 = best_result_2.accelerant_profile
            
            # Compare accelerant class
            if profile_1.accelerant_class == profile_2.accelerant_class:
                similarities.append(f"Same accelerant class: {profile_1.accelerant_class.value}")
            else:
                differences.append(f"Different accelerant classes")
                
            # Compare carbon ranges
            if profile_1.carbon_range == profile_2.carbon_range:
                similarities.append(f"Same carbon range: C{profile_1.carbon_range[0]}-C{profile_1.carbon_range[1]}")
            else:
                differences.append("Different carbon ranges")
                
            # Compare evaporation levels
            if profile_1.evaporation_level == profile_2.evaporation_level:
                similarities.append(f"Same evaporation level: {profile_1.evaporation_level.value}")
            else:
                differences.append("Different evaporation levels")
                
            # Compare target compounds
            compounds_1 = set(profile_1.target_compounds)
            compounds_2 = set(profile_2.target_compounds)
            
            common_compounds = compounds_1 & compounds_2
            if common_compounds:
                similarities.append(f"Common target compounds: {', '.join(common_compounds)}")
                
            unique_compounds = (compounds_1 | compounds_2) - common_compounds
            if unique_compounds:
                differences.append("Different target compound profiles")
                
            # Compare chromatographic patterns
            similarity_score = self._compare_chromatographic_patterns(
                profile_1.gc_peaks, profile_2.gc_peaks
            )
            
            if similarity_score >= 0.80:
                similarities.append(f"Very similar chromatographic patterns (similarity: {similarity_score:.2f})")
            elif similarity_score >= 0.60:
                similarities.append(f"Similar chromatographic patterns (similarity: {similarity_score:.2f})")
            else:
                differences.append(f"Different chromatographic patterns (similarity: {similarity_score:.2f})")
                
            # Compare brand indicators
            if (profile_1.brand_indication and profile_2.brand_indication):
                if profile_1.brand_indication == profile_2.brand_indication:
                    similarities.append(f"Same brand indication: {profile_1.brand_indication}")
                else:
                    differences.append("Different brand indications")
                    
        # Determine comparison result
        comparison.similarities_identified = similarities
        comparison.differences_identified = differences
        
        if len(similarities) >= 3 and len(differences) <= 1:
            comparison.comparison_result = "consistent"
            comparison.examiner_conclusion = "Accelerant profiles are highly consistent"
        elif len(similarities) >= 2 and len(differences) <= 2:
            comparison.comparison_result = "similar"
            comparison.examiner_conclusion = "Accelerant profiles show strong similarities"
        elif len(differences) > len(similarities):
            comparison.comparison_result = "inconsistent"
            comparison.examiner_conclusion = "Accelerant profiles show significant differences"
        else:
            comparison.comparison_result = "inconclusive"
            comparison.examiner_conclusion = "Unable to determine relationship between accelerant profiles"
            
        return comparison
    
    # Helper methods
    def _classify_accelerant(self, peaks: List[ChromatographicPeak]) -> AccelerantClass:
        """Classify accelerant based on chromatographic pattern"""
        
        # Extract compound names
        compounds = [peak.compound_name.lower() for peak in peaks if peak.compound_name]
        
        # Gasoline indicators
        gasoline_indicators = ['toluene', 'ethylbenzene', 'xylene', 'styrene', 'indane']
        gasoline_score = sum(1 for indicator in gasoline_indicators if any(indicator in compound for compound in compounds))
        
        if gasoline_score >= 3:
            return AccelerantClass.GASOLINE
            
        # Petroleum distillate indicators
        distillate_indicators = ['decane', 'undecane', 'dodecane']
        distillate_score = sum(1 for indicator in distillate_indicators if any(indicator in compound for compound in compounds))
        
        if distillate_score >= 2:
            return AccelerantClass.PETROLEUM_DISTILLATES
            
        # Aromatic product indicators
        aromatic_indicators = ['benzene', 'toluene', 'xylene', 'naphthalene']
        aromatic_score = sum(1 for indicator in aromatic_indicators if any(indicator in compound for compound in compounds))
        
        if aromatic_score >= 3:
            return AccelerantClass.AROMATIC_PRODUCTS
            
        # Check for oxygenated solvents
        oxygenated_indicators = ['acetone', 'methanol', 'ethanol', 'isopropanol']
        oxygenated_score = sum(1 for indicator in oxygenated_indicators if any(indicator in compound for compound in compounds))
        
        if oxygenated_score >= 2:
            return AccelerantClass.OXYGENATED_SOLVENTS
            
        return AccelerantClass.UNKNOWN
    
    def _calculate_hydrocarbon_characteristics(self, profile: AccelerantProfile) -> AccelerantProfile:
        """Calculate hydrocarbon composition characteristics"""
        
        if not profile.gc_peaks:
            return profile
            
        # Simulate composition calculation
        total_area = sum(peak.peak_area for peak in profile.gc_peaks)
        
        # Calculate aromatic content (rough estimation)
        aromatic_compounds = ['benzene', 'toluene', 'xylene', 'styrene', 'indane', 'naphthalene']
        aromatic_area = sum(
            peak.peak_area for peak in profile.gc_peaks
            if any(aromatic in peak.compound_name.lower() for aromatic in aromatic_compounds)
        )
        
        if total_area > 0:
            profile.aromatic_content = (aromatic_area / total_area) * 100
            
        # Estimate branched content (simplified)
        branched_indicators = ['methylpentane', 'dimethylbutane', 'isohexane']
        branched_area = sum(
            peak.peak_area for peak in profile.gc_peaks
            if any(branched in peak.compound_name.lower() for branched in branched_indicators)
        )
        
        if total_area > 0:
            profile.branched_content = (branched_area / total_area) * 100
            
        return profile
    
    def _assess_evaporation_level(self, peaks: List[ChromatographicPeak]) -> EvaporationLevel:
        """Assess degree of evaporation based on peak pattern"""
        
        if not peaks:
            return EvaporationLevel.SEVERELY_WEATHERED
            
        # Check for light hydrocarbons (C6-C8)
        light_hydrocarbons = ['hexane', 'heptane', 'octane', 'toluene']
        light_peaks = [p for p in peaks if any(compound in p.compound_name.lower() for compound in light_hydrocarbons)]
        
        # Check for heavy hydrocarbons (C10+)
        heavy_hydrocarbons = ['decane', 'undecane', 'dodecane']
        heavy_peaks = [p for p in peaks if any(compound in p.compound_name.lower() for compound in heavy_hydrocarbons)]
        
        light_ratio = len(light_peaks) / len(peaks) if peaks else 0
        
        if light_ratio >= 0.6:
            return EvaporationLevel.FRESH
        elif light_ratio >= 0.4:
            return EvaporationLevel.LIGHT_EVAPORATION
        elif light_ratio >= 0.2:
            return EvaporationLevel.MODERATE_EVAPORATION
        elif heavy_peaks:
            return EvaporationLevel.HEAVY_EVAPORATION
        else:
            return EvaporationLevel.SEVERELY_WEATHERED
    
    def _identify_target_compounds(self, peaks: List[ChromatographicPeak]) -> List[str]:
        """Identify ASTM target compounds"""
        
        # ASTM E1618 target compounds for accelerant identification
        target_compounds = [
            'toluene', 'ethylbenzene', 'xylene', 'styrene', 'indane',
            'naphthalene', 'methylnaphthalene', 'biphenyl', 'fluorene'
        ]
        
        identified = []
        for peak in peaks:
            for target in target_compounds:
                if target in peak.compound_name.lower():
                    identified.append(target)
                    break
                    
        return list(set(identified))  # Remove duplicates
    
    def _check_background_interference(self, peaks: List[ChromatographicPeak]) -> bool:
        """Check for background interference compounds"""
        
        interference_compounds = [
            'plasticizer', 'carpet', 'foam', 'adhesive', 'synthetic'
        ]
        
        for peak in peaks:
            for interference in interference_compounds:
                if interference in peak.compound_name.lower():
                    return True
                    
        return False
    
    def _check_pyrolysis_products(self, peaks: List[ChromatographicPeak]) -> bool:
        """Check for pyrolysis products from burning materials"""
        
        pyrolysis_indicators = [
            'phenol', 'cresol', 'furfural', 'benzofuran', 'pyridine'
        ]
        
        for peak in peaks:
            for indicator in pyrolysis_indicators:
                if indicator in peak.compound_name.lower():
                    return True
                    
        return False
    
    def _estimate_fire_temperature(self, temperature_indicators: List[str]) -> Optional[float]:
        """Estimate fire temperature based on damage indicators"""
        
        # Temperature thresholds for common materials
        temp_indicators = {
            'paper_charring': 230,
            'wood_ignition': 300,
            'plastic_melting': 150,
            'glass_cracking': 500,
            'aluminum_melting': 660,
            'copper_melting': 1085,
            'steel_deformation': 500
        }
        
        max_temp = 0
        for indicator in temperature_indicators:
            temp = temp_indicators.get(indicator.lower(), 0)
            max_temp = max(max_temp, temp)
            
        return max_temp if max_temp > 0 else None
    
    def _assess_accelerant_indicators(self, pattern_data: Dict[str, Any]) -> List[str]:
        """Assess patterns indicating accelerant use"""
        
        indicators = []
        
        # Check for specific patterns
        patterns = pattern_data.get('patterns_observed', [])
        
        if 'pour_pattern' in patterns:
            indicators.append("pour patterns observed")
        if 'trailer_pattern' in patterns:
            indicators.append("trailer patterns connecting areas")
        if 'pooling_pattern' in patterns:
            indicators.append("pooling burn patterns")
        if 'low_burn' in patterns:
            indicators.append("low burning on floors")
            
        # Check burn severity
        if pattern_data.get('burn_severity') == 'severe':
            indicators.append("unusually severe burning")
            
        # Check for multiple origins
        if len(pattern_data.get('pour_locations', [])) > 2:
            indicators.append("multiple pour locations")
            
        # Check for protected areas
        if 'protected_area' in patterns:
            indicators.append("protected areas suggesting liquid accelerant")
            
        return indicators
    
    def _compare_chromatographic_patterns(self, peaks_1: List[ChromatographicPeak], 
                                        peaks_2: List[ChromatographicPeak]) -> float:
        """Compare chromatographic patterns between samples"""
        
        if not peaks_1 or not peaks_2:
            return 0.0
            
        # Create compound sets
        compounds_1 = set(peak.compound_name.lower() for peak in peaks_1 if peak.compound_name)
        compounds_2 = set(peak.compound_name.lower() for peak in peaks_2 if peak.compound_name)
        
        # Calculate Jaccard similarity
        intersection = len(compounds_1 & compounds_2)
        union = len(compounds_1 | compounds_2)
        
        if union == 0:
            return 0.0
            
        jaccard_similarity = intersection / union
        
        # Compare peak areas for common compounds
        area_similarity = 0.0
        common_compounds = compounds_1 & compounds_2
        
        if common_compounds:
            area_ratios = []
            
            for compound in common_compounds:
                area_1 = next((p.peak_area for p in peaks_1 if p.compound_name.lower() == compound), 0)
                area_2 = next((p.peak_area for p in peaks_2 if p.compound_name.lower() == compound), 0)
                
                if area_1 > 0 and area_2 > 0:
                    ratio = min(area_1, area_2) / max(area_1, area_2)
                    area_ratios.append(ratio)
                    
            if area_ratios:
                area_similarity = sum(area_ratios) / len(area_ratios)
                
        # Combine similarities
        overall_similarity = (jaccard_similarity * 0.6) + (area_similarity * 0.4)
        
        return overall_similarity
    
    def _load_accelerant_databases(self):
        """Load accelerant reference databases"""
        
        # Target compounds for different accelerant classes
        self.target_compounds = {
            'gasoline': ['toluene', 'ethylbenzene', 'xylene', 'styrene', 'indane'],
            'petroleum_distillates': ['decane', 'undecane', 'dodecane', 'tridecane'],
            'aromatic_products': ['benzene', 'toluene', 'xylene', 'naphthalene'],
            'oxygenated_solvents': ['acetone', 'methanol', 'ethanol', 'isopropanol']
        }
        
        # Brand indicators (simplified)
        self.brand_indicators = {
            'Shell': ['MTBE', 'specific_aromatic_profile'],
            'Exxon': ['ETBE', 'distinctive_additive_package'],
            'BP': ['toluene_enhanced', 'proprietary_additive']
        }
        
        # Interference compounds
        self.interference_compounds = [
            'diethyl_phthalate', 'dibutyl_phthalate',  # Plasticizers
            'styrene_butadiene', 'polyurethane_decomp',  # Carpet/foam
            'terpenes', 'limonene'  # Natural products
        ]


def main():
    """Demonstration of accelerants analysis system"""
    
    print("=== Accelerants Analysis System ===\n")
    
    # Initialize accelerants analyzer
    accelerants_analyzer = AccelerantsAnalyzer()
    
    # Example accelerant evidence (fire debris)
    fire_debris = ChemicalEvidence(
        evidence_id="ACC_001",
        case_number="CASE_2025_004",
        evidence_description="Fire debris from suspected arson",
        evidence_type=EvidenceType.FIRE_DEBRIS,
        collection_date=datetime.now(),
        collection_location="Living room floor",
        collector="Fire Investigator",
        physical_description="Charred wood flooring with suspected accelerant residue",
        quantity="500g debris sample",
        sample_weight=500.0
    )
    
    # Register evidence
    success = accelerants_analyzer.register_evidence(fire_debris)
    print(f"Evidence registered: {success}")
    
    # Perform accelerants analyses
    print("\nPerforming accelerants analysis...")
    
    # Accelerant detection
    detection_result = accelerants_analyzer.analyze_evidence(
        "ACC_001", AnalysisMethod.GC_MS,
        {
            "analysis_type": "accelerant_detection",
            "extraction_method": "passive_headspace",
            "substrate_material": "wood flooring",
            "gc_data": {
                "peaks": [
                    {"retention_time": 12.5, "area": 1500000, "compound": "toluene"},
                    {"retention_time": 15.2, "area": 2200000, "compound": "ethylbenzene"},
                    {"retention_time": 16.8, "area": 1800000, "compound": "xylene"},
                    {"retention_time": 18.3, "area": 950000, "compound": "styrene"},
                    {"retention_time": 22.1, "area": 1200000, "compound": "indane"}
                ],
                "carbon_range": (6, 12)
            }
        }
    )
    print(f"Accelerant detection: {detection_result.interpretation}")
    
    # Fire pattern analysis
    pattern_result = accelerants_analyzer.analyze_evidence(
        "ACC_001", AnalysisMethod.VISUAL_EXAMINATION,
        {
            "analysis_type": "fire_pattern_analysis",
            "pattern_data": {
                "patterns_observed": ["v_pattern", "pour_pattern", "low_burn"],
                "burn_severity": "severe",
                "temperature_indicators": ["glass_cracking", "steel_deformation"],
                "pour_locations": ["living_room_floor", "hallway", "stairs"]
            }
        }
    )
    print(f"Fire pattern analysis: {pattern_result.interpretation}")
    
    # Display detailed results
    if detection_result.accelerant_profile:
        profile = detection_result.accelerant_profile
        print(f"\nAccelerant Profile:")
        print(f"Class: {profile.accelerant_class.value}")
        print(f"Evaporation level: {profile.evaporation_level.value}")
        print(f"Carbon range: C{profile.carbon_range[0]}-C{profile.carbon_range[1]}")
        print(f"Target compounds: {', '.join(profile.target_compounds)}")
        print(f"Aromatic content: {profile.aromatic_content:.1f}%")
    
    if pattern_result.fire_damage_analysis:
        fire = pattern_result.fire_damage_analysis
        print(f"\nFire Pattern Analysis:")
        print(f"Patterns observed: {', '.join([p.value for p in fire.fire_patterns])}")
        print(f"Accelerant indicators: {', '.join(fire.accelerant_indicators)}")
        if fire.estimated_temperature:
            print(f"Estimated temperature: {fire.estimated_temperature:.0f}°C")
    
    print(f"\nAccelerants analysis system demonstration completed")


if __name__ == "__main__":
    main()