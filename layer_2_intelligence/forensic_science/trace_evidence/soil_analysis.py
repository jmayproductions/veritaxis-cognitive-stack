"""
Forensic Soil Analysis Module
Comprehensive soil examination following FBI Laboratory protocols.

This module provides detailed soil analysis including:
- Mineral composition analysis (XRD, PLM)
- Particle size distribution
- Color analysis and comparison
- Organic matter content
- Microscopic examination
- Comparative soil analysis
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from enum import Enum
import math

from .core_framework import (
    TraceEvidenceAnalyzer, TraceEvidenceItem, AnalysisResult, 
    ComparisonAnalysis, EvidenceType, AnalysisMethod, ComparisonResult
)


class SoilType(Enum):
    """Soil classification types"""
    CLAY = "clay"
    SILT = "silt"
    SAND = "sand"
    LOAM = "loam"
    CLAY_LOAM = "clay_loam"
    SANDY_LOAM = "sandy_loam"
    SILTY_LOAM = "silty_loam"
    ORGANIC = "organic"
    UNKNOWN = "unknown"


class MineralType(Enum):
    """Common soil minerals"""
    QUARTZ = "quartz"
    FELDSPAR = "feldspar"
    MICA = "mica"
    CALCITE = "calcite"
    DOLOMITE = "dolomite"
    GYPSUM = "gypsum"
    CLAY_MINERALS = "clay_minerals"
    IRON_OXIDES = "iron_oxides"
    HEAVY_MINERALS = "heavy_minerals"


@dataclass
class ParticleSizeDistribution:
    """Particle size analysis results"""
    clay_percent: Optional[float] = None      # < 2 μm
    silt_percent: Optional[float] = None      # 2-50 μm  
    fine_sand_percent: Optional[float] = None # 50-250 μm
    medium_sand_percent: Optional[float] = None # 250-500 μm
    coarse_sand_percent: Optional[float] = None # 500-2000 μm
    gravel_percent: Optional[float] = None    # > 2000 μm
    d10: Optional[float] = None  # 10% passing size
    d50: Optional[float] = None  # Median grain size
    d90: Optional[float] = None  # 90% passing size
    uniformity_coefficient: Optional[float] = None
    coefficient_curvature: Optional[float] = None


@dataclass
class MineralComposition:
    """Mineral analysis results"""
    minerals: Dict[MineralType, float] = field(default_factory=dict)
    quartz_varieties: List[str] = field(default_factory=list)
    feldspar_types: List[str] = field(default_factory=list)
    clay_minerals: List[str] = field(default_factory=list)
    heavy_minerals: List[str] = field(default_factory=list)
    accessory_minerals: List[str] = field(default_factory=list)
    crystallinity_index: Optional[float] = None


@dataclass
class SoilColorAnalysis:
    """Soil color analysis using Munsell system"""
    munsell_hue: Optional[str] = None
    munsell_value: Optional[float] = None
    munsell_chroma: Optional[float] = None
    munsell_notation: Optional[str] = None
    dry_color: Optional[str] = None
    moist_color: Optional[str] = None
    spectral_signature: Dict[int, float] = field(default_factory=dict)
    color_coordinates: Dict[str, float] = field(default_factory=dict)


@dataclass
class OrganicMatterAnalysis:
    """Organic matter content analysis"""
    total_organic_carbon: Optional[float] = None
    organic_matter_percent: Optional[float] = None
    humic_acid_content: Optional[float] = None
    fulvic_acid_content: Optional[float] = None
    carbon_nitrogen_ratio: Optional[float] = None
    organic_matter_type: Optional[str] = None
    decomposition_stage: Optional[str] = None


@dataclass
class SoilCharacteristics:
    """Complete soil characterization"""
    particle_size: Optional[ParticleSizeDistribution] = None
    mineral_composition: Optional[MineralComposition] = None
    color_analysis: Optional[SoilColorAnalysis] = None
    organic_matter: Optional[OrganicMatterAnalysis] = None
    ph: Optional[float] = None
    moisture_content: Optional[float] = None
    density: Optional[float] = None
    porosity: Optional[float] = None
    magnetic_susceptibility: Optional[float] = None
    elemental_composition: Dict[str, float] = field(default_factory=dict)
    anthropogenic_indicators: List[str] = field(default_factory=list)


@dataclass
class SoilAnalysisResult(AnalysisResult):
    """Specialized soil analysis results"""
    soil_characteristics: Optional[SoilCharacteristics] = None
    soil_type: SoilType = SoilType.UNKNOWN
    geological_origin: Optional[str] = None
    environmental_indicators: List[str] = field(default_factory=list)
    contamination_indicators: List[str] = field(default_factory=list)
    geographic_source_indicators: List[str] = field(default_factory=list)


class SoilAnalyzer(TraceEvidenceAnalyzer):
    """
    Specialized analyzer for forensic soil examination
    """
    
    def __init__(self):
        super().__init__(EvidenceType.SOIL)
        self.mineral_database: Dict[str, Dict[str, Any]] = {}
        self.soil_reference_database: Dict[str, Dict[str, Any]] = {}
        self._load_soil_databases()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """
        Perform comprehensive soil analysis
        
        Args:
            evidence_id: Soil evidence identifier
            method: Analysis method to use
            parameters: Analysis parameters and measurements
            
        Returns:
            SoilAnalysisResult: Complete soil analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        result = SoilAnalysisResult(
            analysis_id=f"{evidence_id}_{method.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_id=evidence_id,
            analysis_date=datetime.now(),
            analyst="Automated Soil Analysis System",
            method=method,
            instrument_used=parameters.get('instrument', 'Unknown'),
            conditions=parameters
        )
        
        # Initialize soil characteristics if not present
        if not result.soil_characteristics:
            result.soil_characteristics = SoilCharacteristics()
            
        # Perform analysis based on method
        if method == AnalysisMethod.PARTICLE_SIZE_ANALYSIS:
            result = self._particle_size_analysis(result, parameters)
        elif method == AnalysisMethod.XRD:
            result = self._xrd_analysis(result, parameters)
        elif method == AnalysisMethod.OPTICAL_MICROSCOPY:
            result = self._optical_microscopy_analysis(result, parameters)
        elif method == AnalysisMethod.SEM_EDS:
            result = self._sem_eds_analysis(result, parameters)
        elif method == AnalysisMethod.COLOR_ANALYSIS:
            result = self._color_analysis(result, parameters)
        elif method == AnalysisMethod.ORGANIC_ANALYSIS:
            result = self._organic_matter_analysis(result, parameters)
        elif method == AnalysisMethod.PLM:
            result = self._polarized_light_microscopy(result, parameters)
        else:
            result.conclusions.append(f"Analysis method {method.value} not implemented")
            result.quality_score = 0.0
            
        # Classify soil type if sufficient data
        if result.soil_characteristics and result.soil_characteristics.particle_size:
            result.soil_type = self._classify_soil_type(result.soil_characteristics.particle_size)
            
        # Store results
        self.analysis_database[result.analysis_id] = result
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        comparison_methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare two soil evidence items
        
        Args:
            evidence_1_id: First soil evidence
            evidence_2_id: Second soil evidence
            comparison_methods: Methods to use for comparison
            
        Returns:
            ComparisonAnalysis: Detailed comparison results
        """
        if evidence_1_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_1_id} not found")
        if evidence_2_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_2_id} not found")
            
        comparison = ComparisonAnalysis(
            comparison_id=f"{evidence_1_id}_vs_{evidence_2_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_1_id=evidence_1_id,
            evidence_2_id=evidence_2_id,
            comparison_date=datetime.now(),
            analyst="Automated Soil Comparison System",
            methods_used=comparison_methods
        )
        
        # Get analysis results for both soil samples
        analyses_1 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_1_id]
        analyses_2 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_2_id]
        
        if not analyses_1 or not analyses_2:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.examiner_notes = "Insufficient analysis data for comparison"
            comparison.confidence_level = 0.0
        else:
            comparison = self._perform_soil_comparison(comparison, analyses_1, analyses_2)
            
        self.comparison_database[comparison.comparison_id] = comparison
        return comparison
    
    def _particle_size_analysis(self, result: SoilAnalysisResult, 
                              parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform particle size distribution analysis"""
        
        psd = ParticleSizeDistribution()
        
        # Extract particle size data
        if 'size_distribution' in parameters:
            size_data = parameters['size_distribution']
            psd.clay_percent = size_data.get('clay')
            psd.silt_percent = size_data.get('silt')
            psd.fine_sand_percent = size_data.get('fine_sand')
            psd.medium_sand_percent = size_data.get('medium_sand')
            psd.coarse_sand_percent = size_data.get('coarse_sand')
            psd.gravel_percent = size_data.get('gravel')
            
        # Calculate grain size statistics
        if 'grain_size_curve' in parameters:
            curve_data = parameters['grain_size_curve']
            psd.d10 = self._interpolate_grain_size(curve_data, 10)
            psd.d50 = self._interpolate_grain_size(curve_data, 50)
            psd.d90 = self._interpolate_grain_size(curve_data, 90)
            
            # Calculate coefficients
            if psd.d10 and psd.d30 and psd.d60:
                psd.uniformity_coefficient = psd.d60 / psd.d10
                psd.coefficient_curvature = (psd.d30 ** 2) / (psd.d10 * psd.d60)
                
        result.soil_characteristics.particle_size = psd
        
        # Classify soil based on particle size
        soil_type = self._classify_soil_type(psd)
        result.soil_type = soil_type
        
        conclusions = [
            f"Particle size analysis completed",
            f"Clay: {psd.clay_percent or 'not measured'}%",
            f"Silt: {psd.silt_percent or 'not measured'}%", 
            f"Sand: {(psd.fine_sand_percent or 0) + (psd.medium_sand_percent or 0) + (psd.coarse_sand_percent or 0):.1f}%",
            f"Soil classification: {soil_type.value}"
        ]
        
        result.conclusions = conclusions
        result.quality_score = 0.8
        
        return result
    
    def _xrd_analysis(self, result: SoilAnalysisResult,
                    parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform X-ray diffraction mineral analysis"""
        
        if not result.soil_characteristics.mineral_composition:
            result.soil_characteristics.mineral_composition = MineralComposition()
            
        mineral_comp = result.soil_characteristics.mineral_composition
        
        # Process XRD peak data
        if 'xrd_peaks' in parameters:
            xrd_data = parameters['xrd_peaks']
            
            # Identify minerals from peaks
            identified_minerals = self._identify_minerals_xrd(xrd_data)
            mineral_comp.minerals.update(identified_minerals)
            
            # Store raw XRD data
            result.raw_data['xrd_pattern'] = xrd_data
            
        # Process mineral percentages if available
        if 'mineral_percentages' in parameters:
            percentages = parameters['mineral_percentages']
            
            for mineral_name, percentage in percentages.items():
                try:
                    mineral_type = MineralType(mineral_name.lower())
                    mineral_comp.minerals[mineral_type] = percentage
                except ValueError:
                    # Handle unknown minerals
                    if 'accessory_minerals' not in mineral_comp.__dict__:
                        mineral_comp.accessory_minerals = []
                    mineral_comp.accessory_minerals.append(f"{mineral_name}: {percentage}%")
                    
        # Calculate crystallinity
        if 'crystallinity_data' in parameters:
            mineral_comp.crystallinity_index = parameters['crystallinity_data'].get('index')
            
        # Identify specific mineral varieties
        self._identify_mineral_varieties(mineral_comp, parameters)
        
        # Determine geological origin
        result.geological_origin = self._determine_geological_origin(mineral_comp)
        
        conclusions = [
            f"XRD mineral analysis completed",
            f"Major minerals identified: {len(mineral_comp.minerals)}",
            f"Crystallinity index: {mineral_comp.crystallinity_index or 'not calculated'}",
            f"Geological origin: {result.geological_origin or 'undetermined'}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.9)
        
        return result
    
    def _optical_microscopy_analysis(self, result: SoilAnalysisResult,
                                   parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform optical microscopy examination"""
        
        # Color analysis under microscope
        if 'microscopic_color' in parameters:
            if not result.soil_characteristics.color_analysis:
                result.soil_characteristics.color_analysis = SoilColorAnalysis()
            color_data = parameters['microscopic_color']
            result.soil_characteristics.color_analysis.dry_color = color_data.get('dry')
            result.soil_characteristics.color_analysis.moist_color = color_data.get('moist')
            
        # Particle shape and texture analysis
        if 'particle_morphology' in parameters:
            morphology = parameters['particle_morphology']
            result.processed_data['particle_morphology'] = morphology
            
            # Environmental indicators from particle shape
            if 'angular' in morphology.get('shape', '').lower():
                result.environmental_indicators.append("Angular particles - limited transport")
            elif 'rounded' in morphology.get('shape', '').lower():
                result.environmental_indicators.append("Rounded particles - significant transport")
                
        # Organic matter identification
        if 'organic_particles' in parameters:
            organic_data = parameters['organic_particles']
            if not result.soil_characteristics.organic_matter:
                result.soil_characteristics.organic_matter = OrganicMatterAnalysis()
            result.soil_characteristics.organic_matter.organic_matter_type = organic_data.get('type')
            result.soil_characteristics.organic_matter.decomposition_stage = organic_data.get('decomposition')
            
        # Anthropogenic indicators
        if 'anthropogenic_particles' in parameters:
            anthro_particles = parameters['anthropogenic_particles']
            result.soil_characteristics.anthropogenic_indicators.extend(anthro_particles)
            result.contamination_indicators.extend(anthro_particles)
            
        conclusions = [
            f"Optical microscopy analysis completed",
            f"Particle morphology characterized",
            f"Anthropogenic indicators: {len(result.soil_characteristics.anthropogenic_indicators)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.7)
        
        return result
    
    def _sem_eds_analysis(self, result: SoilAnalysisResult,
                        parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform SEM-EDS elemental analysis"""
        
        if 'elemental_composition' in parameters:
            elements = parameters['elemental_composition']
            result.soil_characteristics.elemental_composition = elements
            
            # Store raw EDS data
            result.raw_data['eds_spectrum'] = parameters.get('spectrum_data', {})
            
            # Calculate major oxide composition
            oxide_composition = self._calculate_oxide_composition(elements)
            result.processed_data['oxide_composition'] = oxide_composition
            
            # Identify source rock indicators
            source_indicators = self._identify_source_rock_indicators(elements)
            result.geographic_source_indicators.extend(source_indicators)
            
            # Check for contamination
            contamination = self._check_elemental_contamination(elements)
            if contamination:
                result.contamination_indicators.extend(contamination)
                
        conclusions = [
            f"SEM-EDS analysis completed",
            f"Major elements quantified: {len([e for e, c in result.soil_characteristics.elemental_composition.items() if c > 1.0])}",
            f"Source indicators: {len(result.geographic_source_indicators)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.85)
        
        return result
    
    def _color_analysis(self, result: SoilAnalysisResult,
                      parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform detailed color analysis"""
        
        if not result.soil_characteristics.color_analysis:
            result.soil_characteristics.color_analysis = SoilColorAnalysis()
            
        color_analysis = result.soil_characteristics.color_analysis
        
        # Munsell color notation
        if 'munsell_notation' in parameters:
            munsell = parameters['munsell_notation']
            color_analysis.munsell_hue = munsell.get('hue')
            color_analysis.munsell_value = munsell.get('value')
            color_analysis.munsell_chroma = munsell.get('chroma')
            color_analysis.munsell_notation = f"{munsell.get('hue', '')}{munsell.get('value', '')}/{munsell.get('chroma', '')}"
            
        # Spectral reflectance data
        if 'spectral_reflectance' in parameters:
            color_analysis.spectral_signature = parameters['spectral_reflectance']
            
        # Color coordinates (CIE L*a*b*)
        if 'color_coordinates' in parameters:
            color_analysis.color_coordinates = parameters['color_coordinates']
            
        # Environmental interpretation from color
        environmental_indicators = self._interpret_soil_color(color_analysis)
        result.environmental_indicators.extend(environmental_indicators)
        
        conclusions = [
            f"Color analysis completed",
            f"Munsell notation: {color_analysis.munsell_notation or 'not determined'}",
            f"Environmental indicators from color: {len(environmental_indicators)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.6)
        
        return result
    
    def _organic_matter_analysis(self, result: SoilAnalysisResult,
                               parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform organic matter content analysis"""
        
        if not result.soil_characteristics.organic_matter:
            result.soil_characteristics.organic_matter = OrganicMatterAnalysis()
            
        organic_matter = result.soil_characteristics.organic_matter
        
        # Organic carbon content
        if 'organic_carbon' in parameters:
            organic_matter.total_organic_carbon = parameters['organic_carbon']
            # Convert to organic matter (approximate factor of 1.724)
            organic_matter.organic_matter_percent = parameters['organic_carbon'] * 1.724
            
        # Humic substances
        if 'humic_analysis' in parameters:
            humic_data = parameters['humic_analysis']
            organic_matter.humic_acid_content = humic_data.get('humic_acid')
            organic_matter.fulvic_acid_content = humic_data.get('fulvic_acid')
            
        # C/N ratio
        if 'carbon_nitrogen_ratio' in parameters:
            organic_matter.carbon_nitrogen_ratio = parameters['carbon_nitrogen_ratio']
            
        # Environmental interpretation
        environmental_indicators = self._interpret_organic_matter(organic_matter)
        result.environmental_indicators.extend(environmental_indicators)
        
        conclusions = [
            f"Organic matter analysis completed",
            f"Organic carbon: {organic_matter.total_organic_carbon or 'not measured'}%",
            f"Organic matter: {organic_matter.organic_matter_percent or 'not calculated'}%",
            f"C/N ratio: {organic_matter.carbon_nitrogen_ratio or 'not measured'}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.75)
        
        return result
    
    def _polarized_light_microscopy(self, result: SoilAnalysisResult,
                                  parameters: Dict[str, Any]) -> SoilAnalysisResult:
        """Perform polarized light microscopy for detailed mineral ID"""
        
        if not result.soil_characteristics.mineral_composition:
            result.soil_characteristics.mineral_composition = MineralComposition()
            
        mineral_comp = result.soil_characteristics.mineral_composition
        
        # Identify specific mineral varieties
        if 'plm_observations' in parameters:
            plm_data = parameters['plm_observations']
            
            # Quartz varieties
            if 'quartz_varieties' in plm_data:
                mineral_comp.quartz_varieties = plm_data['quartz_varieties']
                
            # Feldspar types
            if 'feldspar_types' in plm_data:
                mineral_comp.feldspar_types = plm_data['feldspar_types']
                
            # Clay minerals
            if 'clay_minerals' in plm_data:
                mineral_comp.clay_minerals = plm_data['clay_minerals']
                
            # Heavy minerals
            if 'heavy_minerals' in plm_data:
                mineral_comp.heavy_minerals = plm_data['heavy_minerals']
                
        # Store optical properties
        if 'optical_properties' in parameters:
            result.processed_data['optical_properties'] = parameters['optical_properties']
            
        conclusions = [
            f"Polarized light microscopy completed",
            f"Quartz varieties: {len(mineral_comp.quartz_varieties)}",
            f"Heavy minerals: {len(mineral_comp.heavy_minerals)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.8)
        
        return result
    
    def _perform_soil_comparison(self, comparison: ComparisonAnalysis,
                               analyses_1: List[SoilAnalysisResult], 
                               analyses_2: List[SoilAnalysisResult]) -> ComparisonAnalysis:
        """Perform detailed soil comparison"""
        
        similar_characteristics = []
        different_characteristics = []
        confidence_factors = []
        
        # Get most comprehensive analyses
        analysis_1 = max(analyses_1, key=lambda a: a.quality_score)
        analysis_2 = max(analyses_2, key=lambda a: a.quality_score)
        
        char_1 = analysis_1.soil_characteristics
        char_2 = analysis_2.soil_characteristics
        
        if not char_1 or not char_2:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.examiner_notes = "Insufficient soil characterization data"
            comparison.confidence_level = 0.0
            return comparison
            
        # Compare particle size distribution
        if char_1.particle_size and char_2.particle_size:
            psd_similarity = self._compare_particle_size_distributions(
                char_1.particle_size, char_2.particle_size
            )
            
            if psd_similarity > 0.9:
                similar_characteristics.append("Particle size distribution")
                confidence_factors.append(0.25)
            elif psd_similarity < 0.7:
                different_characteristics.append("Particle size distribution")
            else:
                similar_characteristics.append("Particle size distribution (marginal)")
                confidence_factors.append(0.1)
                
        # Compare mineral composition
        if (char_1.mineral_composition and char_2.mineral_composition and
            char_1.mineral_composition.minerals and char_2.mineral_composition.minerals):
            
            mineral_similarity = self._compare_mineral_compositions(
                char_1.mineral_composition.minerals, char_2.mineral_composition.minerals
            )
            
            if mineral_similarity > 0.85:
                similar_characteristics.append("Mineral composition")
                confidence_factors.append(0.3)
            elif mineral_similarity < 0.6:
                different_characteristics.append("Mineral composition")
            else:
                similar_characteristics.append("Mineral composition (partial)")
                confidence_factors.append(0.15)
                
        # Compare elemental composition
        if char_1.elemental_composition and char_2.elemental_composition:
            elemental_similarity = self._compare_elemental_compositions(
                char_1.elemental_composition, char_2.elemental_composition
            )
            
            if elemental_similarity > 0.9:
                similar_characteristics.append("Elemental composition")
                confidence_factors.append(0.25)
            elif elemental_similarity < 0.7:
                different_characteristics.append("Elemental composition")
            else:
                similar_characteristics.append("Elemental composition (marginal)")
                confidence_factors.append(0.1)
                
        # Compare color
        if (char_1.color_analysis and char_2.color_analysis and
            char_1.color_analysis.munsell_notation and char_2.color_analysis.munsell_notation):
            
            if char_1.color_analysis.munsell_notation == char_2.color_analysis.munsell_notation:
                similar_characteristics.append("Color (Munsell)")
                confidence_factors.append(0.1)
            else:
                # Check if colors are close
                color_similarity = self._compare_munsell_colors(
                    char_1.color_analysis, char_2.color_analysis
                )
                if color_similarity > 0.8:
                    similar_characteristics.append("Color (similar)")
                    confidence_factors.append(0.05)
                else:
                    different_characteristics.append("Color")
                    
        # Compare soil type
        if analysis_1.soil_type == analysis_2.soil_type and analysis_1.soil_type != SoilType.UNKNOWN:
            similar_characteristics.append("Soil type")
            confidence_factors.append(0.1)
        elif analysis_1.soil_type != analysis_2.soil_type:
            different_characteristics.append("Soil type")
            
        # Compare organic matter content
        if (char_1.organic_matter and char_2.organic_matter and
            char_1.organic_matter.organic_matter_percent and char_2.organic_matter.organic_matter_percent):
            
            om_diff = abs(char_1.organic_matter.organic_matter_percent - char_2.organic_matter.organic_matter_percent)
            if om_diff <= 1.0:  # Within 1% tolerance
                similar_characteristics.append("Organic matter content")
                confidence_factors.append(0.1)
            else:
                different_characteristics.append("Organic matter content")
                
        # Compare geographic indicators
        common_geographic = set(analysis_1.geographic_source_indicators) & set(analysis_2.geographic_source_indicators)
        if common_geographic:
            similar_characteristics.append(f"Geographic indicators ({len(common_geographic)})")
            confidence_factors.append(0.15)
            
        # Calculate overall assessment
        total_confidence = sum(confidence_factors)
        total_comparisons = len(similar_characteristics) + len(different_characteristics)
        
        if total_comparisons == 0:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.confidence_level = 0.0
            comparison.examiner_notes = "Insufficient comparable data"
        else:
            similarity_ratio = len(similar_characteristics) / total_comparisons
            
            if similarity_ratio >= 0.8 and total_confidence >= 0.7:
                comparison.result = ComparisonResult.ASSOCIATION
                comparison.confidence_level = min(total_confidence, 0.9)
                comparison.examiner_notes = "Strong association based on multiple soil properties"
            elif similarity_ratio <= 0.3:
                comparison.result = ComparisonResult.ELIMINATION
                comparison.confidence_level = 0.8
                comparison.examiner_notes = "Elimination based on significant differences"
            else:
                comparison.result = ComparisonResult.INCONCLUSIVE
                comparison.confidence_level = total_confidence * 0.6
                comparison.examiner_notes = "Inconclusive - some similarities but insufficient for association"
                
        comparison.similar_characteristics = similar_characteristics
        comparison.different_characteristics = different_characteristics
        comparison.statistical_significance = total_confidence
        
        return comparison
    
    # Helper methods for specific analyses
    def _classify_soil_type(self, psd: ParticleSizeDistribution) -> SoilType:
        """Classify soil type using USDA soil texture triangle"""
        
        clay = psd.clay_percent or 0
        silt = psd.silt_percent or 0
        sand = (psd.fine_sand_percent or 0) + (psd.medium_sand_percent or 0) + (psd.coarse_sand_percent or 0)
        
        # Normalize to 100% if needed
        total = clay + silt + sand
        if total > 0:
            clay = clay / total * 100
            silt = silt / total * 100
            sand = sand / total * 100
        else:
            return SoilType.UNKNOWN
            
        # USDA classification
        if clay >= 40:
            return SoilType.CLAY
        elif clay >= 27 and clay < 40 and sand >= 20 and sand <= 45:
            return SoilType.CLAY_LOAM
        elif clay >= 20 and clay < 35 and silt < 28 and sand > 45:
            return SoilType.SANDY_LOAM
        elif (clay >= 7 and clay < 20 and sand > 52 and silt + 1.5 * clay < 15) or (clay < 7 and silt < 50 and sand > 43):
            return SoilType.SAND
        elif silt >= 50 and clay >= 12 and clay < 27:
            return SoilType.SILTY_LOAM
        elif silt >= 80 and clay < 12:
            return SoilType.SILT
        elif clay >= 7 and clay < 27 and silt >= 28 and silt < 50 and sand <= 52:
            return SoilType.LOAM
        else:
            return SoilType.UNKNOWN
    
    def _interpolate_grain_size(self, curve_data: List[Tuple[float, float]], percent_passing: float) -> Optional[float]:
        """Interpolate grain size for given percent passing"""
        
        if not curve_data or len(curve_data) < 2:
            return None
            
        # Sort by percent passing
        sorted_data = sorted(curve_data, key=lambda x: x[1])
        
        # Find bracketing points
        for i in range(len(sorted_data) - 1):
            p1, s1 = sorted_data[i]
            p2, s2 = sorted_data[i + 1]
            
            if s1 <= percent_passing <= s2:
                # Linear interpolation
                if s2 != s1:
                    grain_size = p1 + (p2 - p1) * (percent_passing - s1) / (s2 - s1)
                    return grain_size
                else:
                    return p1
                    
        return None
    
    def _identify_minerals_xrd(self, xrd_peaks: List[Dict[str, Any]]) -> Dict[MineralType, float]:
        """Identify minerals from XRD peak data"""
        
        minerals = {}
        
        # Simplified mineral identification based on d-spacings
        for peak in xrd_peaks:
            d_spacing = peak.get('d_spacing')
            intensity = peak.get('intensity', 0)
            
            if not d_spacing:
                continue
                
            # Quartz identification
            if abs(d_spacing - 3.34) < 0.02 or abs(d_spacing - 4.26) < 0.02:
                minerals[MineralType.QUARTZ] = minerals.get(MineralType.QUARTZ, 0) + intensity
                
            # Feldspar identification
            elif abs(d_spacing - 3.19) < 0.02 or abs(d_spacing - 3.24) < 0.02:
                minerals[MineralType.FELDSPAR] = minerals.get(MineralType.FELDSPAR, 0) + intensity
                
            # Calcite identification
            elif abs(d_spacing - 3.04) < 0.02 or abs(d_spacing - 2.28) < 0.02:
                minerals[MineralType.CALCITE] = minerals.get(MineralType.CALCITE, 0) + intensity
                
            # Clay minerals (broad peak ~14 Å)
            elif abs(d_spacing - 14.0) < 1.0:
                minerals[MineralType.CLAY_MINERALS] = minerals.get(MineralType.CLAY_MINERALS, 0) + intensity
                
        # Normalize to percentages
        total_intensity = sum(minerals.values())
        if total_intensity > 0:
            for mineral in minerals:
                minerals[mineral] = (minerals[mineral] / total_intensity) * 100
                
        return minerals
    
    def _determine_geological_origin(self, mineral_comp: MineralComposition) -> Optional[str]:
        """Determine geological origin from mineral composition"""
        
        minerals = mineral_comp.minerals
        
        # High quartz + feldspar = igneous/metamorphic
        quartz_pct = minerals.get(MineralType.QUARTZ, 0)
        feldspar_pct = minerals.get(MineralType.FELDSPAR, 0)
        
        if quartz_pct > 30 and feldspar_pct > 20:
            return "Igneous/metamorphic origin"
        
        # High calcite = sedimentary/limestone
        calcite_pct = minerals.get(MineralType.CALCITE, 0)
        if calcite_pct > 50:
            return "Sedimentary origin (carbonate)"
            
        # High clay minerals = weathered/sedimentary
        clay_pct = minerals.get(MineralType.CLAY_MINERALS, 0)
        if clay_pct > 40:
            return "Highly weathered/sedimentary origin"
            
        return None
    
    def _load_soil_databases(self):
        """Load soil reference databases"""
        
        # Simplified mineral database
        self.mineral_database = {
            "quartz": {"d_spacings": [3.34, 4.26, 1.82], "hardness": 7},
            "feldspar": {"d_spacings": [3.19, 3.24, 2.94], "hardness": 6},
            "calcite": {"d_spacings": [3.04, 2.28, 2.09], "hardness": 3}
        }


def main():
    """Demonstration of soil analysis system"""
    
    print("=== FBI Soil Analysis System ===\n")
    
    # Initialize analyzer
    soil_analyzer = SoilAnalyzer()
    
    # Example soil evidence
    soil_evidence = TraceEvidenceItem(
        evidence_id="SOIL_001",
        evidence_type=EvidenceType.SOIL,
        collection_date=datetime.now(),
        collection_location="Suspect's shoe",
        collector="Crime Scene Tech",
        physical_description="Brown sandy soil sample",
        quantity="2.5 grams"
    )
    
    # Register evidence
    soil_analyzer.register_evidence(soil_evidence)
    print(f"Registered evidence: {soil_evidence.evidence_id}")
    
    # Perform particle size analysis
    psd_params = {
        'instrument': 'Malvern Mastersizer',
        'size_distribution': {
            'clay': 15.2,
            'silt': 23.8,
            'fine_sand': 35.5,
            'medium_sand': 20.1,
            'coarse_sand': 5.4,
            'gravel': 0.0
        }
    }
    
    psd_result = soil_analyzer.analyze_evidence(
        "SOIL_001", AnalysisMethod.PARTICLE_SIZE_ANALYSIS, psd_params
    )
    
    print("\nParticle Size Analysis Results:")
    print(f"Quality score: {psd_result.quality_score:.2f}")
    for conclusion in psd_result.conclusions:
        print(f"- {conclusion}")
    print(f"Soil type: {psd_result.soil_type.value}")


if __name__ == "__main__":
    main()