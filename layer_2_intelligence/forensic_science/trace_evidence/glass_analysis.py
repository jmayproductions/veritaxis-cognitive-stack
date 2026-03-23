"""
Forensic Glass Analysis Module
Comprehensive glass examination following FBI Laboratory protocols.

This module provides detailed glass analysis including:
- Refractive index measurement
- Density determination
- Elemental composition analysis
- Surface feature examination
- Physical match assessment
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from enum import Enum

from .core_framework import (
    TraceEvidenceAnalyzer, TraceEvidenceItem, AnalysisResult, 
    ComparisonAnalysis, EvidenceType, AnalysisMethod, ComparisonResult
)


class GlassType(Enum):
    """Glass classification types"""
    WINDOW = "window"
    AUTOMOTIVE = "automotive"
    CONTAINER = "container"
    OPTICAL = "optical"
    TEMPERED = "tempered"
    LAMINATED = "laminated"
    BOROSILICATE = "borosilicate"
    UNKNOWN = "unknown"


class SurfaceFeature(Enum):
    """Glass surface features"""
    SMOOTH = "smooth"
    TEXTURED = "textured"
    TINTED = "tinted"
    COATED = "coated"
    PATTERNED = "patterned"
    WEATHERED = "weathered"


@dataclass
class GlassCharacteristics:
    """Physical and chemical characteristics of glass"""
    refractive_index: Optional[float] = None
    refractive_index_uncertainty: Optional[float] = None
    density: Optional[float] = None
    density_uncertainty: Optional[float] = None
    thickness: Optional[float] = None
    color: str = ""
    transparency: Optional[float] = None
    surface_features: List[SurfaceFeature] = field(default_factory=list)
    edge_type: Optional[str] = None
    stress_patterns: List[str] = field(default_factory=list)
    elemental_composition: Dict[str, float] = field(default_factory=dict)
    fluorescence: Optional[str] = None


@dataclass
class GlassAnalysisResult(AnalysisResult):
    """Specialized glass analysis results"""
    glass_characteristics: Optional[GlassCharacteristics] = None
    glass_type: GlassType = GlassType.UNKNOWN
    manufacturer_indicators: List[str] = field(default_factory=list)
    match_probability: Optional[float] = None
    physical_match_features: List[str] = field(default_factory=list)


class GlassAnalyzer(TraceEvidenceAnalyzer):
    """
    Specialized analyzer for forensic glass examination
    """
    
    def __init__(self):
        super().__init__(EvidenceType.GLASS)
        self.glass_database: Dict[str, Dict[str, Any]] = {}
        self.refractive_index_database: Dict[str, Tuple[float, float]] = {}
        self._load_glass_databases()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """
        Perform comprehensive glass analysis
        
        Args:
            evidence_id: Glass evidence identifier
            method: Analysis method to use
            parameters: Analysis parameters and measurements
            
        Returns:
            GlassAnalysisResult: Complete glass analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        result = GlassAnalysisResult(
            analysis_id=f"{evidence_id}_{method.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_id=evidence_id,
            analysis_date=datetime.now(),
            analyst="Automated Glass Analysis System",
            method=method,
            instrument_used=parameters.get('instrument', 'Unknown'),
            conditions=parameters
        )
        
        # Initialize glass characteristics if not present
        if not result.glass_characteristics:
            result.glass_characteristics = GlassCharacteristics()
            
        # Perform analysis based on method
        if method == AnalysisMethod.REFRACTIVE_INDEX:
            result = self._refractive_index_analysis(result, parameters)
        elif method == AnalysisMethod.DENSITY_MEASUREMENT:
            result = self._density_analysis(result, parameters)
        elif method == AnalysisMethod.SEM_EDS:
            result = self._sem_eds_analysis(result, parameters)
        elif method == AnalysisMethod.XRF:
            result = self._xrf_analysis(result, parameters)
        elif method == AnalysisMethod.OPTICAL_MICROSCOPY:
            result = self._optical_microscopy_analysis(result, parameters)
        elif method == AnalysisMethod.STEREOMICROSCOPY:
            result = self._stereomicroscopy_analysis(result, parameters)
        else:
            result.conclusions.append(f"Analysis method {method.value} not implemented")
            result.quality_score = 0.0
            
        # Classify glass type if sufficient data
        if result.glass_characteristics:
            result.glass_type = self._classify_glass_type(result.glass_characteristics)
            
        # Store results
        self.analysis_database[result.analysis_id] = result
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        comparison_methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare two glass evidence items
        
        Args:
            evidence_1_id: First glass evidence
            evidence_2_id: Second glass evidence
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
            analyst="Automated Glass Comparison System",
            methods_used=comparison_methods
        )
        
        # Get analysis results for both glass samples
        analyses_1 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_1_id]
        analyses_2 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_2_id]
        
        if not analyses_1 or not analyses_2:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.examiner_notes = "Insufficient analysis data for comparison"
            comparison.confidence_level = 0.0
        else:
            comparison = self._perform_glass_comparison(comparison, analyses_1, analyses_2)
            
        self.comparison_database[comparison.comparison_id] = comparison
        return comparison
    
    def _refractive_index_analysis(self, result: GlassAnalysisResult, 
                                 parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """Perform refractive index measurement"""
        
        if 'refractive_index' in parameters:
            ri_value = parameters['refractive_index']
            ri_uncertainty = parameters.get('uncertainty', 0.0001)
            
            result.glass_characteristics.refractive_index = ri_value
            result.glass_characteristics.refractive_index_uncertainty = ri_uncertainty
            
            # Store measurement details
            result.raw_data['refractive_index_measurement'] = {
                'value': ri_value,
                'uncertainty': ri_uncertainty,
                'temperature': parameters.get('temperature', 25.0),
                'wavelength': parameters.get('wavelength', 589.3),
                'immersion_oil': parameters.get('immersion_oil', 'unknown')
            }
            
            # Compare with database
            database_matches = self._compare_refractive_index(ri_value, ri_uncertainty)
            if database_matches:
                result.manufacturer_indicators.extend(database_matches)
                
        conclusions = [
            f"Refractive index analysis completed",
            f"RI value: {result.glass_characteristics.refractive_index:.4f} ± {result.glass_characteristics.refractive_index_uncertainty:.4f}",
            f"Database matches: {len(result.manufacturer_indicators)}"
        ]
        
        result.conclusions = conclusions
        result.quality_score = 0.9  # High precision method
        
        return result
    
    def _density_analysis(self, result: GlassAnalysisResult,
                        parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """Perform density measurement"""
        
        if 'density' in parameters:
            density_value = parameters['density']
            density_uncertainty = parameters.get('uncertainty', 0.001)
            
            result.glass_characteristics.density = density_value
            result.glass_characteristics.density_uncertainty = density_uncertainty
            
            # Store measurement details
            result.raw_data['density_measurement'] = {
                'value': density_value,
                'uncertainty': density_uncertainty,
                'method': parameters.get('method', 'sink-float'),
                'temperature': parameters.get('temperature', 25.0),
                'liquid_medium': parameters.get('liquid_medium', 'bromoform mixtures')
            }
            
        conclusions = [
            f"Density analysis completed",
            f"Density: {result.glass_characteristics.density:.3f} ± {result.glass_characteristics.density_uncertainty:.3f} g/cm³"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.8)
        
        return result
    
    def _sem_eds_analysis(self, result: GlassAnalysisResult,
                        parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """Perform SEM-EDS elemental analysis"""
        
        if 'elemental_composition' in parameters:
            elements = parameters['elemental_composition']
            result.glass_characteristics.elemental_composition = elements
            
            # Store raw EDS data
            result.raw_data['eds_spectrum'] = parameters.get('spectrum_data', {})
            
            # Normalize composition to major oxides
            normalized_composition = self._normalize_glass_composition(elements)
            result.processed_data['oxide_composition'] = normalized_composition
            
            # Identify glass type from composition
            glass_type_from_composition = self._classify_glass_by_composition(normalized_composition)
            if glass_type_from_composition != GlassType.UNKNOWN:
                result.glass_type = glass_type_from_composition
                
            # Check for trace elements (manufacturer signatures)
            trace_elements = self._identify_trace_elements(elements)
            if trace_elements:
                result.manufacturer_indicators.extend(trace_elements)
                
        conclusions = [
            f"SEM-EDS analysis completed",
            f"Major elements detected: {len([e for e, c in result.glass_characteristics.elemental_composition.items() if c > 1.0])}",
            f"Trace elements: {len(result.manufacturer_indicators)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.85)
        
        return result
    
    def _xrf_analysis(self, result: GlassAnalysisResult,
                    parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """Perform XRF elemental analysis"""
        
        if 'xrf_composition' in parameters:
            xrf_data = parameters['xrf_composition']
            
            # Combine with existing elemental data if available
            if result.glass_characteristics.elemental_composition:
                # Update with XRF data (generally more accurate for heavier elements)
                for element, concentration in xrf_data.items():
                    result.glass_characteristics.elemental_composition[element] = concentration
            else:
                result.glass_characteristics.elemental_composition = xrf_data
                
            result.raw_data['xrf_spectrum'] = parameters.get('spectrum_data', {})
            
            # Identify specialty glass indicators
            specialty_indicators = self._identify_specialty_glass_elements(xrf_data)
            if specialty_indicators:
                result.manufacturer_indicators.extend(specialty_indicators)
                
        conclusions = [
            f"XRF analysis completed", 
            f"Enhanced elemental composition data"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.8)
        
        return result
    
    def _optical_microscopy_analysis(self, result: GlassAnalysisResult,
                                   parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """Perform optical microscopy for surface features"""
        
        # Color and transparency
        if 'color' in parameters:
            result.glass_characteristics.color = parameters['color']
            
        if 'transparency' in parameters:
            result.glass_characteristics.transparency = parameters['transparency']
            
        # Surface features
        if 'surface_features' in parameters:
            features = []
            for feature_str in parameters['surface_features']:
                try:
                    feature = SurfaceFeature(feature_str.lower())
                    features.append(feature)
                except ValueError:
                    pass  # Skip unknown features
            result.glass_characteristics.surface_features = features
            
        # Edge characteristics
        if 'edge_type' in parameters:
            result.glass_characteristics.edge_type = parameters['edge_type']
            
        # Stress patterns
        if 'stress_patterns' in parameters:
            result.glass_characteristics.stress_patterns = parameters['stress_patterns']
            
        # Fluorescence under UV
        if 'fluorescence' in parameters:
            result.glass_characteristics.fluorescence = parameters['fluorescence']
            
        conclusions = [
            f"Optical microscopy analysis completed",
            f"Color: {result.glass_characteristics.color or 'colorless'}",
            f"Surface features: {len(result.glass_characteristics.surface_features)}",
            f"Edge type: {result.glass_characteristics.edge_type or 'not determined'}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.6)
        
        return result
    
    def _stereomicroscopy_analysis(self, result: GlassAnalysisResult,
                                 parameters: Dict[str, Any]) -> GlassAnalysisResult:
        """Perform stereomicroscopy for physical match"""
        
        # Thickness measurement
        if 'thickness' in parameters:
            result.glass_characteristics.thickness = parameters['thickness']
            
        # Physical match features
        if 'physical_match_features' in parameters:
            result.physical_match_features = parameters['physical_match_features']
            
        # Overall fragment characteristics
        fragment_info = parameters.get('fragment_characteristics', {})
        result.processed_data['fragment_analysis'] = fragment_info
        
        conclusions = [
            f"Stereomicroscopy analysis completed",
            f"Thickness: {result.glass_characteristics.thickness or 'not measured'} mm",
            f"Physical match features: {len(result.physical_match_features)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.7)
        
        return result
    
    def _perform_glass_comparison(self, comparison: ComparisonAnalysis,
                                analyses_1: List[GlassAnalysisResult], 
                                analyses_2: List[GlassAnalysisResult]) -> ComparisonAnalysis:
        """Perform detailed glass comparison"""
        
        similar_characteristics = []
        different_characteristics = []
        confidence_factors = []
        
        # Get most comprehensive analyses
        analysis_1 = max(analyses_1, key=lambda a: a.quality_score)
        analysis_2 = max(analyses_2, key=lambda a: a.quality_score)
        
        char_1 = analysis_1.glass_characteristics
        char_2 = analysis_2.glass_characteristics
        
        if not char_1 or not char_2:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.examiner_notes = "Insufficient characterization data"
            comparison.confidence_level = 0.0
            return comparison
            
        # Compare refractive index (most discriminating)
        if char_1.refractive_index and char_2.refractive_index:
            ri_diff = abs(char_1.refractive_index - char_2.refractive_index)
            
            # Calculate combined uncertainty
            unc_1 = char_1.refractive_index_uncertainty or 0.0001
            unc_2 = char_2.refractive_index_uncertainty or 0.0001
            combined_uncertainty = (unc_1**2 + unc_2**2)**0.5
            
            if ri_diff <= 2 * combined_uncertainty:
                similar_characteristics.append("Refractive index")
                confidence_factors.append(0.4)  # Very high weight
            else:
                different_characteristics.append("Refractive index")
                # RI difference is highly discriminating - strong elimination
                if ri_diff > 5 * combined_uncertainty:
                    comparison.result = ComparisonResult.ELIMINATION
                    comparison.confidence_level = 0.95
                    comparison.examiner_notes = "Elimination based on significant refractive index difference"
                    comparison.similar_characteristics = similar_characteristics
                    comparison.different_characteristics = different_characteristics
                    comparison.statistical_significance = ri_diff / combined_uncertainty
                    return comparison
                    
        # Compare density
        if char_1.density and char_2.density:
            density_diff = abs(char_1.density - char_2.density)
            
            # Calculate combined uncertainty
            unc_1 = char_1.density_uncertainty or 0.001
            unc_2 = char_2.density_uncertainty or 0.001
            combined_uncertainty = (unc_1**2 + unc_2**2)**0.5
            
            if density_diff <= 2 * combined_uncertainty:
                similar_characteristics.append("Density")
                confidence_factors.append(0.3)
            else:
                different_characteristics.append("Density")
                
        # Compare elemental composition
        if char_1.elemental_composition and char_2.elemental_composition:
            elemental_similarity = self._compare_elemental_composition_glass(
                char_1.elemental_composition, char_2.elemental_composition
            )
            
            if elemental_similarity > 0.9:
                similar_characteristics.append("Elemental composition")
                confidence_factors.append(0.35)
            elif elemental_similarity < 0.7:
                different_characteristics.append("Elemental composition")
            else:
                # Marginal similarity
                similar_characteristics.append("Elemental composition (marginal)")
                confidence_factors.append(0.15)
                
        # Compare glass type
        if analysis_1.glass_type == analysis_2.glass_type and analysis_1.glass_type != GlassType.UNKNOWN:
            similar_characteristics.append("Glass type")
            confidence_factors.append(0.1)
        elif analysis_1.glass_type != analysis_2.glass_type:
            different_characteristics.append("Glass type")
            
        # Compare color
        if char_1.color and char_2.color:
            if char_1.color.lower() == char_2.color.lower():
                similar_characteristics.append("Color")
                confidence_factors.append(0.05)
            else:
                different_characteristics.append("Color")
                
        # Compare thickness (if automotive glass)
        if (char_1.thickness and char_2.thickness and
            analysis_1.glass_type == GlassType.AUTOMOTIVE):
            thickness_diff = abs(char_1.thickness - char_2.thickness)
            if thickness_diff <= 0.1:  # 0.1 mm tolerance
                similar_characteristics.append("Thickness")
                confidence_factors.append(0.1)
            else:
                different_characteristics.append("Thickness")
                
        # Compare surface features
        if char_1.surface_features and char_2.surface_features:
            common_features = set(char_1.surface_features) & set(char_2.surface_features)
            total_features = set(char_1.surface_features) | set(char_2.surface_features)
            
            if total_features:
                feature_similarity = len(common_features) / len(total_features)
                if feature_similarity >= 0.7:
                    similar_characteristics.append("Surface features")
                    confidence_factors.append(0.05)
                else:
                    different_characteristics.append("Surface features")
                    
        # Physical match assessment
        if (analysis_1.physical_match_features and analysis_2.physical_match_features):
            common_match_features = set(analysis_1.physical_match_features) & set(analysis_2.physical_match_features)
            if common_match_features:
                similar_characteristics.append(f"Physical match ({len(common_match_features)} features)")
                confidence_factors.append(0.5)  # Very high weight for physical match
                
        # Calculate overall assessment
        total_confidence = sum(confidence_factors)
        total_comparisons = len(similar_characteristics) + len(different_characteristics)
        
        if total_comparisons == 0:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.confidence_level = 0.0
            comparison.examiner_notes = "Insufficient data for meaningful comparison"
        else:
            similarity_ratio = len(similar_characteristics) / total_comparisons
            
            # Physical match trumps other considerations
            if any("Physical match" in char for char in similar_characteristics):
                comparison.result = ComparisonResult.ASSOCIATION
                comparison.confidence_level = min(total_confidence, 0.98)
                comparison.examiner_notes = "Strong association based on physical match and analytical properties"
            elif (similarity_ratio >= 0.8 and total_confidence >= 0.7 and
                  "Refractive index" in similar_characteristics):
                comparison.result = ComparisonResult.ASSOCIATION
                comparison.confidence_level = min(total_confidence, 0.95)
                comparison.examiner_notes = "Association based on refractive index and other properties"
            elif "Refractive index" in different_characteristics:
                comparison.result = ComparisonResult.ELIMINATION
                comparison.confidence_level = 0.95
                comparison.examiner_notes = "Elimination based on refractive index difference"
            elif similarity_ratio <= 0.3:
                comparison.result = ComparisonResult.ELIMINATION
                comparison.confidence_level = 0.8
                comparison.examiner_notes = "Elimination based on multiple property differences"
            else:
                comparison.result = ComparisonResult.INCONCLUSIVE
                comparison.confidence_level = total_confidence * 0.6
                comparison.examiner_notes = "Inconclusive - insufficient discriminating properties"
                
        comparison.similar_characteristics = similar_characteristics
        comparison.different_characteristics = different_characteristics
        comparison.statistical_significance = total_confidence
        
        return comparison
    
    # Helper methods
    def _classify_glass_type(self, characteristics: GlassCharacteristics) -> GlassType:
        """Classify glass type based on characteristics"""
        
        # Refractive index ranges for common glass types
        ri = characteristics.refractive_index
        if ri:
            if 1.510 <= ri <= 1.520:
                return GlassType.WINDOW
            elif 1.515 <= ri <= 1.525:
                return GlassType.AUTOMOTIVE
            elif 1.480 <= ri <= 1.490:
                return GlassType.BOROSILICATE
            elif 1.505 <= ri <= 1.515:
                return GlassType.CONTAINER
                
        # Use elemental composition if available
        if characteristics.elemental_composition:
            return self._classify_glass_by_composition(characteristics.elemental_composition)
            
        # Use surface features
        if SurfaceFeature.TEMPERED in characteristics.surface_features:
            return GlassType.TEMPERED
        if SurfaceFeature.TINTED in characteristics.surface_features:
            return GlassType.AUTOMOTIVE
            
        return GlassType.UNKNOWN
    
    def _classify_glass_by_composition(self, composition: Dict[str, float]) -> GlassType:
        """Classify glass type by elemental composition"""
        
        # Convert to typical glass oxide composition ranges
        sio2 = composition.get('Si', 0) * 2.14  # Convert Si to SiO2 equivalent
        cao = composition.get('Ca', 0) * 1.4    # Convert Ca to CaO equivalent
        na2o = composition.get('Na', 0) * 1.35  # Convert Na to Na2O equivalent
        mgo = composition.get('Mg', 0) * 1.66   # Convert Mg to MgO equivalent
        al2o3 = composition.get('Al', 0) * 1.89 # Convert Al to Al2O3 equivalent
        
        # Window glass: high SiO2, moderate CaO, low MgO
        if (sio2 > 70 and cao > 8 and cao < 12 and mgo < 4):
            return GlassType.WINDOW
            
        # Container glass: high SiO2, high CaO
        elif (sio2 > 70 and cao > 10):
            return GlassType.CONTAINER
            
        # Borosilicate: high SiO2, significant B2O3 (look for Boron)
        elif (sio2 > 75 and composition.get('B', 0) > 3):
            return GlassType.BOROSILICATE
            
        return GlassType.UNKNOWN
    
    def _normalize_glass_composition(self, elements: Dict[str, float]) -> Dict[str, float]:
        """Normalize elemental composition to oxide percentages"""
        
        # Conversion factors from element to oxide
        oxide_conversions = {
            'Si': ('SiO2', 2.14),
            'Ca': ('CaO', 1.40),
            'Na': ('Na2O', 1.35),
            'Mg': ('MgO', 1.66),
            'Al': ('Al2O3', 1.89),
            'K': ('K2O', 1.21),
            'Fe': ('Fe2O3', 1.43),
            'Ti': ('TiO2', 1.67),
            'B': ('B2O3', 3.22)
        }
        
        oxides = {}
        for element, concentration in elements.items():
            if element in oxide_conversions:
                oxide_name, factor = oxide_conversions[element]
                oxides[oxide_name] = concentration * factor
                
        return oxides
    
    def _compare_refractive_index(self, ri_value: float, uncertainty: float) -> List[str]:
        """Compare RI with database values"""
        
        matches = []
        tolerance = 3 * uncertainty  # 3-sigma matching
        
        for glass_type, (ri_min, ri_max) in self.refractive_index_database.items():
            if ri_min - tolerance <= ri_value <= ri_max + tolerance:
                matches.append(f"RI consistent with {glass_type}")
                
        return matches
    
    def _identify_trace_elements(self, composition: Dict[str, float]) -> List[str]:
        """Identify manufacturer-specific trace elements"""
        
        indicators = []
        
        # Automotive glass markers
        if composition.get('Ce', 0) > 0.1:
            indicators.append("Cerium (UV blocker - automotive)")
        if composition.get('La', 0) > 0.05:
            indicators.append("Lanthanum (high-end automotive)")
            
        # Container glass markers  
        if composition.get('Cr', 0) > 0.1:
            indicators.append("Chromium (green tint)")
        if composition.get('Co', 0) > 0.01:
            indicators.append("Cobalt (blue tint)")
            
        # Specialty glass markers
        if composition.get('Pb', 0) > 1.0:
            indicators.append("Lead (crystal or optical glass)")
        if composition.get('B', 0) > 3.0:
            indicators.append("Boron (borosilicate glass)")
            
        return indicators
    
    def _identify_specialty_glass_elements(self, composition: Dict[str, float]) -> List[str]:
        """Identify specialty glass from XRF data"""
        
        indicators = []
        
        # High-tech glass indicators
        if composition.get('In', 0) > 0.01:
            indicators.append("Indium (ITO coating)")
        if composition.get('Sn', 0) > 0.1:
            indicators.append("Tin (float glass or coating)")
        if composition.get('Ag', 0) > 0.01:
            indicators.append("Silver (low-E coating)")
            
        return indicators
    
    def _compare_elemental_composition_glass(self, comp_1: Dict[str, float], 
                                           comp_2: Dict[str, float]) -> float:
        """Compare glass elemental compositions"""
        
        # Focus on major glass-forming elements
        major_elements = ['Si', 'Ca', 'Na', 'Mg', 'Al', 'K']
        
        similarities = []
        for element in major_elements:
            val_1 = comp_1.get(element, 0)
            val_2 = comp_2.get(element, 0)
            
            if val_1 == 0 and val_2 == 0:
                similarities.append(1.0)
            elif val_1 == 0 or val_2 == 0:
                similarities.append(0.0)
            else:
                # Calculate relative difference
                max_val = max(val_1, val_2)
                diff = abs(val_1 - val_2) / max_val
                similarity = max(0, 1.0 - diff)
                similarities.append(similarity)
                
        if not similarities:
            return 0.0
            
        # Weighted average (Si gets higher weight)
        weights = [3, 1, 1, 1, 1, 1]  # Si weighted higher
        weighted_sum = sum(s * w for s, w in zip(similarities, weights))
        total_weight = sum(weights)
        
        return weighted_sum / total_weight
    
    def _load_glass_databases(self):
        """Load glass reference databases"""
        
        # Refractive index ranges for common glass types
        self.refractive_index_database = {
            "Window glass": (1.5110, 1.5190),
            "Automotive windshield": (1.5150, 1.5250),
            "Container glass": (1.5050, 1.5150),
            "Borosilicate": (1.4700, 1.4900),
            "Optical glass": (1.5000, 1.9000)
        }
        
        # Glass composition database (simplified)
        self.glass_database = {
            "standard_window": {
                "SiO2": 72.0, "CaO": 10.0, "Na2O": 14.0, "MgO": 2.5, "Al2O3": 1.0
            },
            "automotive_windshield": {
                "SiO2": 70.0, "CaO": 9.0, "Na2O": 13.0, "MgO": 4.0, "Al2O3": 2.0
            }
        }


def main():
    """Demonstration of glass analysis system"""
    
    print("=== FBI Glass Analysis System ===\n")
    
    # Initialize analyzer
    glass_analyzer = GlassAnalyzer()
    
    # Example glass evidence
    glass_evidence = TraceEvidenceItem(
        evidence_id="GLASS_001",
        evidence_type=EvidenceType.GLASS,
        collection_date=datetime.now(),
        collection_location="Crime scene window",
        collector="Crime Scene Tech",
        physical_description="Clear glass fragments",
        quantity="5 fragments, 2-4mm"
    )
    
    # Register evidence
    glass_analyzer.register_evidence(glass_evidence)
    print(f"Registered evidence: {glass_evidence.evidence_id}")
    
    # Perform refractive index measurement
    ri_params = {
        'instrument': 'GRIM 4',
        'refractive_index': 1.5163,
        'uncertainty': 0.0001,
        'temperature': 25.0,
        'wavelength': 589.3,
        'immersion_oil': 'Cargille series'
    }
    
    ri_result = glass_analyzer.analyze_evidence(
        "GLASS_001", AnalysisMethod.REFRACTIVE_INDEX, ri_params
    )
    
    print("\nRefractive Index Results:")
    print(f"Quality score: {ri_result.quality_score:.2f}")
    for conclusion in ri_result.conclusions:
        print(f"- {conclusion}")
    print(f"Glass type: {ri_result.glass_type.value}")
    
    # Perform elemental analysis
    eds_params = {
        'instrument': 'SEM-EDS Zeiss',
        'elemental_composition': {
            'Si': 33.2, 'Ca': 7.8, 'Na': 10.1, 'Mg': 1.5, 
            'Al': 0.8, 'K': 0.3, 'Fe': 0.2, 'Ti': 0.1
        }
    }
    
    eds_result = glass_analyzer.analyze_evidence(
        "GLASS_001", AnalysisMethod.SEM_EDS, eds_params
    )
    
    print("\nSEM-EDS Results:")
    print(f"Quality score: {eds_result.quality_score:.2f}")
    for conclusion in eds_result.conclusions:
        print(f"- {conclusion}")
    print(f"Manufacturer indicators: {eds_result.manufacturer_indicators}")


if __name__ == "__main__":
    main()