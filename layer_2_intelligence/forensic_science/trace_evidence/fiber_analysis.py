"""
Forensic Fiber Analysis Module
Comprehensive fiber examination following FBI Laboratory protocols.

This module provides detailed fiber analysis including:
- Optical microscopy examination
- Polarized light microscopy  
- Micro-spectrophotometry
- FTIR analysis
- Comparative analysis for source determination
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from enum import Enum

from .core_framework import (
    TraceEvidenceAnalyzer, TraceEvidenceItem, AnalysisResult, 
    ComparisonAnalysis, EvidenceType, AnalysisMethod, ComparisonResult
)


class FiberType(Enum):
    """Fiber classification types"""
    NATURAL_ANIMAL = "natural_animal"  # wool, silk, etc.
    NATURAL_PLANT = "natural_plant"    # cotton, linen, etc.
    NATURAL_MINERAL = "natural_mineral" # asbestos
    SYNTHETIC = "synthetic"            # polyester, nylon, etc.
    MANUFACTURED = "manufactured"      # rayon, acetate
    UNKNOWN = "unknown"


class FiberShape(Enum):
    """Cross-sectional fiber shapes"""
    ROUND = "round"
    OVAL = "oval"
    TRIANGULAR = "triangular"
    KIDNEY = "kidney"
    MULTI_LOBAL = "multi_lobal"
    FLAT = "flat"
    IRREGULAR = "irregular"
    UNKNOWN = "unknown"


@dataclass
class FiberCharacteristics:
    """Detailed fiber physical characteristics"""
    fiber_type: FiberType = FiberType.UNKNOWN
    fiber_subtype: Optional[str] = None  # specific polymer type
    diameter_microns: Optional[float] = None
    length_mm: Optional[float] = None
    cross_sectional_shape: FiberShape = FiberShape.UNKNOWN
    cross_sectional_area: Optional[float] = None
    color_description: str = ""
    optical_properties: Dict[str, Any] = field(default_factory=dict)
    surface_characteristics: List[str] = field(default_factory=list)
    denier: Optional[float] = None  # fiber thickness
    crimp_characteristics: Optional[str] = None
    birefringence: Optional[float] = None
    refractive_indices: Dict[str, float] = field(default_factory=dict)
    melting_point: Optional[float] = None
    pleochroism: Optional[str] = None


@dataclass
class SpectralAnalysis:
    """Spectral analysis results"""
    method: AnalysisMethod
    wavelength_range: Tuple[float, float]  # nm
    spectral_data: List[Tuple[float, float]] = field(default_factory=list)  # wavelength, intensity
    peak_wavelengths: List[float] = field(default_factory=list)
    absorption_bands: List[Tuple[float, float]] = field(default_factory=list)
    color_coordinates: Optional[Dict[str, float]] = None  # CIE, Munsell, etc.
    spectral_signature: Optional[str] = None
    library_matches: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class FiberAnalysisResult(AnalysisResult):
    """Specialized fiber analysis results"""
    fiber_characteristics: Optional[FiberCharacteristics] = None
    spectral_analysis: Optional[SpectralAnalysis] = None
    microscopy_images: List[str] = field(default_factory=list)
    damage_assessment: List[str] = field(default_factory=list)
    comparison_points: List[str] = field(default_factory=list)


class FiberAnalyzer(TraceEvidenceAnalyzer):
    """
    Specialized analyzer for forensic fiber examination
    """
    
    def __init__(self):
        super().__init__(EvidenceType.FIBER)
        self.fiber_database: Dict[str, Dict[str, Any]] = {}
        self.reference_library: Dict[str, FiberCharacteristics] = {}
        self._load_reference_library()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> FiberAnalysisResult:
        """
        Perform comprehensive fiber analysis
        
        Args:
            evidence_id: Fiber evidence identifier
            method: Analysis method to use
            parameters: Analysis parameters and measurements
            
        Returns:
            FiberAnalysisResult: Complete fiber analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        result = FiberAnalysisResult(
            analysis_id=f"{evidence_id}_{method.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_id=evidence_id,
            analysis_date=datetime.now(),
            analyst="Automated Fiber Analysis System",
            method=method,
            instrument_used=parameters.get('instrument', 'Unknown'),
            conditions=parameters
        )
        
        # Perform analysis based on method
        if method == AnalysisMethod.OPTICAL_MICROSCOPY:
            result = self._optical_microscopy_analysis(result, parameters)
        elif method == AnalysisMethod.POLARIZED_LIGHT:
            result = self._polarized_light_analysis(result, parameters)
        elif method == AnalysisMethod.MICRO_SPECTROPHOTOMETRY:
            result = self._micro_spectrophotometry_analysis(result, parameters)
        elif method == AnalysisMethod.FTIR:
            result = self._ftir_analysis(result, parameters)
        elif method == AnalysisMethod.SEM_EDS:
            result = self._sem_eds_analysis(result, parameters)
        else:
            result.conclusions.append(f"Analysis method {method.value} not implemented")
            result.quality_score = 0.0
            
        # Store results
        self.analysis_database[result.analysis_id] = result
        return result
        
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        comparison_methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare two fiber evidence items
        
        Args:
            evidence_1_id: First fiber evidence
            evidence_2_id: Second fiber evidence  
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
            analyst="Automated Fiber Comparison System",
            methods_used=comparison_methods
        )
        
        # Get analysis results for both fibers
        analyses_1 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_1_id]
        analyses_2 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_2_id]
        
        if not analyses_1 or not analyses_2:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.examiner_notes = "Insufficient analysis data for comparison"
            comparison.confidence_level = 0.0
        else:
            comparison = self._perform_fiber_comparison(comparison, analyses_1, analyses_2)
            
        self.comparison_database[comparison.comparison_id] = comparison
        return comparison
    
    def _optical_microscopy_analysis(self, result: FiberAnalysisResult, 
                                   parameters: Dict[str, Any]) -> FiberAnalysisResult:
        """Perform optical microscopy analysis"""
        
        characteristics = FiberCharacteristics()
        
        # Extract measurements from parameters
        if 'diameter_microns' in parameters:
            characteristics.diameter_microns = parameters['diameter_microns']
            
        if 'length_mm' in parameters:
            characteristics.length_mm = parameters['length_mm']
            
        if 'color' in parameters:
            characteristics.color_description = parameters['color']
            
        if 'cross_section' in parameters:
            try:
                characteristics.cross_sectional_shape = FiberShape(parameters['cross_section'].lower())
            except ValueError:
                characteristics.cross_sectional_shape = FiberShape.UNKNOWN
                
        if 'surface_features' in parameters:
            characteristics.surface_characteristics = parameters['surface_features']
            
        # Classify fiber type based on characteristics
        characteristics.fiber_type = self._classify_fiber_type(characteristics, parameters)
        
        # Generate conclusions
        conclusions = [
            f"Optical microscopy analysis completed",
            f"Fiber type: {characteristics.fiber_type.value}",
            f"Diameter: {characteristics.diameter_microns or 'not measured'} μm",
            f"Color: {characteristics.color_description or 'not described'}",
            f"Cross-section: {characteristics.cross_sectional_shape.value}"
        ]
        
        # Assess quality
        quality_factors = []
        if characteristics.diameter_microns:
            quality_factors.append(0.2)
        if characteristics.color_description:
            quality_factors.append(0.2)
        if characteristics.cross_sectional_shape != FiberShape.UNKNOWN:
            quality_factors.append(0.3)
        if characteristics.surface_characteristics:
            quality_factors.append(0.3)
            
        result.fiber_characteristics = characteristics
        result.conclusions = conclusions
        result.quality_score = sum(quality_factors)
        result.comparison_points = self._generate_comparison_points(characteristics)
        
        return result
    
    def _polarized_light_analysis(self, result: FiberAnalysisResult, 
                                parameters: Dict[str, Any]) -> FiberAnalysisResult:
        """Perform polarized light microscopy analysis"""
        
        if not result.fiber_characteristics:
            result.fiber_characteristics = FiberCharacteristics()
            
        characteristics = result.fiber_characteristics
        
        # Extract optical properties
        if 'birefringence' in parameters:
            characteristics.birefringence = parameters['birefringence']
            
        if 'refractive_index_parallel' in parameters:
            characteristics.refractive_indices['parallel'] = parameters['refractive_index_parallel']
            
        if 'refractive_index_perpendicular' in parameters:
            characteristics.refractive_indices['perpendicular'] = parameters['refractive_index_perpendicular']
            
        if 'pleochroism' in parameters:
            characteristics.pleochroism = parameters['pleochroism']
            
        if 'extinction_angle' in parameters:
            characteristics.optical_properties['extinction_angle'] = parameters['extinction_angle']
            
        # Enhanced fiber type classification with optical properties
        if characteristics.fiber_type == FiberType.UNKNOWN:
            characteristics.fiber_type = self._classify_fiber_type_optical(characteristics)
            
        # Generate conclusions
        conclusions = [
            f"Polarized light microscopy analysis completed",
            f"Birefringence: {characteristics.birefringence or 'not measured'}",
            f"Refractive indices: {characteristics.refractive_indices}",
            f"Pleochroism: {characteristics.pleochroism or 'not observed'}"
        ]
        
        # Assess quality
        quality_score = 0.6  # Base score for PLM
        if characteristics.birefringence is not None:
            quality_score += 0.2
        if characteristics.refractive_indices:
            quality_score += 0.2
            
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, quality_score)
        
        return result
    
    def _micro_spectrophotometry_analysis(self, result: FiberAnalysisResult,
                                        parameters: Dict[str, Any]) -> FiberAnalysisResult:
        """Perform micro-spectrophotometry analysis"""
        
        spectral_analysis = SpectralAnalysis(
            method=AnalysisMethod.MICRO_SPECTROPHOTOMETRY,
            wavelength_range=(parameters.get('wavelength_start', 380), 
                            parameters.get('wavelength_end', 780))
        )
        
        # Extract spectral data
        if 'spectral_data' in parameters:
            spectral_analysis.spectral_data = parameters['spectral_data']
            
        if 'peak_wavelengths' in parameters:
            spectral_analysis.peak_wavelengths = parameters['peak_wavelengths']
            
        if 'color_coordinates' in parameters:
            spectral_analysis.color_coordinates = parameters['color_coordinates']
            
        # Analyze spectral signature
        spectral_analysis.spectral_signature = self._generate_spectral_signature(spectral_analysis)
        
        # Match against reference library
        spectral_analysis.library_matches = self._match_spectral_library(spectral_analysis)
        
        # Update fiber characteristics based on spectral analysis
        if not result.fiber_characteristics:
            result.fiber_characteristics = FiberCharacteristics()
            
        if spectral_analysis.library_matches:
            best_match = spectral_analysis.library_matches[0]
            if best_match.get('confidence', 0) > 0.8:
                result.fiber_characteristics.fiber_subtype = best_match.get('material_type')
                
        conclusions = [
            f"Micro-spectrophotometry analysis completed",
            f"Spectral range: {spectral_analysis.wavelength_range[0]}-{spectral_analysis.wavelength_range[1]} nm",
            f"Peak wavelengths: {spectral_analysis.peak_wavelengths}",
            f"Library matches: {len(spectral_analysis.library_matches)} found"
        ]
        
        result.spectral_analysis = spectral_analysis
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.85)
        
        return result
    
    def _ftir_analysis(self, result: FiberAnalysisResult, 
                     parameters: Dict[str, Any]) -> FiberAnalysisResult:
        """Perform FTIR spectroscopy analysis"""
        
        spectral_analysis = SpectralAnalysis(
            method=AnalysisMethod.FTIR,
            wavelength_range=(parameters.get('wavenumber_start', 4000), 
                            parameters.get('wavenumber_end', 400))
        )
        
        # Extract FTIR data
        if 'ftir_spectrum' in parameters:
            spectral_analysis.spectral_data = parameters['ftir_spectrum']
            
        if 'absorption_bands' in parameters:
            spectral_analysis.absorption_bands = parameters['absorption_bands']
            
        # Identify polymer type from FTIR
        polymer_type = self._identify_polymer_ftir(spectral_analysis)
        
        if not result.fiber_characteristics:
            result.fiber_characteristics = FiberCharacteristics()
            
        if polymer_type:
            result.fiber_characteristics.fiber_subtype = polymer_type
            result.fiber_characteristics.fiber_type = self._polymer_to_fiber_type(polymer_type)
            
        # Match against FTIR library
        spectral_analysis.library_matches = self._match_ftir_library(spectral_analysis)
        
        conclusions = [
            f"FTIR analysis completed",
            f"Polymer identification: {polymer_type or 'Unknown'}",
            f"Key absorption bands: {spectral_analysis.absorption_bands}",
            f"Library matches: {len(spectral_analysis.library_matches)} found"
        ]
        
        result.spectral_analysis = spectral_analysis
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.9)
        
        return result
    
    def _sem_eds_analysis(self, result: FiberAnalysisResult,
                        parameters: Dict[str, Any]) -> FiberAnalysisResult:
        """Perform SEM-EDS analysis"""
        
        # Extract elemental composition
        elemental_composition = parameters.get('elemental_composition', {})
        surface_morphology = parameters.get('surface_morphology', [])
        
        if not result.fiber_characteristics:
            result.fiber_characteristics = FiberCharacteristics()
            
        # Store elemental data
        result.raw_data['elemental_composition'] = elemental_composition
        result.raw_data['surface_morphology'] = surface_morphology
        
        # Analyze elemental composition for fiber identification
        fiber_type_from_elements = self._classify_fiber_from_elements(elemental_composition)
        if fiber_type_from_elements:
            result.fiber_characteristics.fiber_type = fiber_type_from_elements
            
        conclusions = [
            f"SEM-EDS analysis completed",
            f"Elements detected: {list(elemental_composition.keys())}",
            f"Surface features: {surface_morphology}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.8)
        
        return result
    
    def _perform_fiber_comparison(self, comparison: ComparisonAnalysis,
                                analyses_1: List[AnalysisResult], 
                                analyses_2: List[AnalysisResult]) -> ComparisonAnalysis:
        """Perform detailed fiber comparison"""
        
        similar_characteristics = []
        different_characteristics = []
        confidence_factors = []
        
        # Get most recent analyses for each fiber
        analysis_1 = max(analyses_1, key=lambda a: a.analysis_date)
        analysis_2 = max(analyses_2, key=lambda a: a.analysis_date)
        
        if (hasattr(analysis_1, 'fiber_characteristics') and 
            hasattr(analysis_2, 'fiber_characteristics') and
            analysis_1.fiber_characteristics and analysis_2.fiber_characteristics):
            
            char_1 = analysis_1.fiber_characteristics
            char_2 = analysis_2.fiber_characteristics
            
            # Compare fiber type
            if char_1.fiber_type == char_2.fiber_type:
                similar_characteristics.append("Fiber type")
                confidence_factors.append(0.3)
            else:
                different_characteristics.append("Fiber type")
                
            # Compare diameter (within tolerance)
            if (char_1.diameter_microns and char_2.diameter_microns):
                diameter_diff = abs(char_1.diameter_microns - char_2.diameter_microns)
                tolerance = max(char_1.diameter_microns, char_2.diameter_microns) * 0.1  # 10% tolerance
                
                if diameter_diff <= tolerance:
                    similar_characteristics.append("Diameter")
                    confidence_factors.append(0.2)
                else:
                    different_characteristics.append("Diameter")
                    
            # Compare color
            if (char_1.color_description and char_2.color_description):
                if char_1.color_description.lower() == char_2.color_description.lower():
                    similar_characteristics.append("Color")
                    confidence_factors.append(0.2)
                else:
                    different_characteristics.append("Color")
                    
            # Compare cross-sectional shape
            if char_1.cross_sectional_shape == char_2.cross_sectional_shape:
                similar_characteristics.append("Cross-sectional shape")
                confidence_factors.append(0.15)
            else:
                different_characteristics.append("Cross-sectional shape")
                
            # Compare optical properties
            if (char_1.birefringence and char_2.birefringence):
                biref_diff = abs(char_1.birefringence - char_2.birefringence)
                if biref_diff <= 0.005:  # Typical tolerance
                    similar_characteristics.append("Birefringence")
                    confidence_factors.append(0.15)
                else:
                    different_characteristics.append("Birefringence")
                    
        # Compare spectral data if available
        spectral_1 = getattr(analysis_1, 'spectral_analysis', None)
        spectral_2 = getattr(analysis_2, 'spectral_analysis', None)
        
        if spectral_1 and spectral_2:
            spectral_similarity = self._compare_spectral_data(spectral_1, spectral_2)
            if spectral_similarity > 0.9:
                similar_characteristics.append("Spectral signature")
                confidence_factors.append(0.3)
            elif spectral_similarity > 0.7:
                similar_characteristics.append("Spectral signature (partial)")
                confidence_factors.append(0.15)
            else:
                different_characteristics.append("Spectral signature")
                
        # Calculate overall confidence
        total_confidence = sum(confidence_factors)
        total_comparisons = len(similar_characteristics) + len(different_characteristics)
        
        if total_comparisons == 0:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.confidence_level = 0.0
            comparison.examiner_notes = "Insufficient data for meaningful comparison"
        else:
            similarity_ratio = len(similar_characteristics) / total_comparisons
            
            if similarity_ratio >= 0.8 and total_confidence >= 0.7:
                comparison.result = ComparisonResult.ASSOCIATION
                comparison.confidence_level = min(total_confidence, 0.95)
                comparison.examiner_notes = "Strong association - fibers could have come from same source"
            elif similarity_ratio <= 0.3:
                comparison.result = ComparisonResult.ELIMINATION
                comparison.confidence_level = 1.0 - total_confidence
                comparison.examiner_notes = "Elimination - fibers did not come from same source"
            else:
                comparison.result = ComparisonResult.INCONCLUSIVE
                comparison.confidence_level = total_confidence * 0.5
                comparison.examiner_notes = "Inconclusive - insufficient distinctive characteristics"
                
        comparison.similar_characteristics = similar_characteristics
        comparison.different_characteristics = different_characteristics
        comparison.statistical_significance = total_confidence
        
        return comparison
    
    # Helper methods
    def _classify_fiber_type(self, characteristics: FiberCharacteristics, 
                           parameters: Dict[str, Any]) -> FiberType:
        """Classify fiber type based on characteristics"""
        
        # Classification based on diameter and shape
        diameter = characteristics.diameter_microns
        shape = characteristics.cross_sectional_shape
        
        if diameter:
            # Cotton: 12-20 μm, kidney-shaped cross-section
            if 12 <= diameter <= 20 and shape == FiberShape.KIDNEY:
                return FiberType.NATURAL_PLANT
                
            # Wool: 20-40 μm, round with scales
            elif 20 <= diameter <= 40 and "scales" in characteristics.surface_characteristics:
                return FiberType.NATURAL_ANIMAL
                
            # Synthetic fibers: often round, various diameters
            elif shape == FiberShape.ROUND and diameter < 20:
                return FiberType.SYNTHETIC
                
        # Check for specific identifiers in parameters
        if 'fiber_type_hint' in parameters:
            hint = parameters['fiber_type_hint'].lower()
            if 'cotton' in hint or 'linen' in hint:
                return FiberType.NATURAL_PLANT
            elif 'wool' in hint or 'silk' in hint:
                return FiberType.NATURAL_ANIMAL
            elif any(synthetic in hint for synthetic in ['polyester', 'nylon', 'acrylic']):
                return FiberType.SYNTHETIC
                
        return FiberType.UNKNOWN
    
    def _classify_fiber_type_optical(self, characteristics: FiberCharacteristics) -> FiberType:
        """Enhanced classification using optical properties"""
        
        if characteristics.birefringence:
            # Cotton: low birefringence (~0.004)
            if 0.002 <= characteristics.birefringence <= 0.006:
                return FiberType.NATURAL_PLANT
                
            # Wool: moderate birefringence (~0.005-0.008)  
            elif 0.005 <= characteristics.birefringence <= 0.010:
                return FiberType.NATURAL_ANIMAL
                
            # Polyester: high birefringence (~0.17-0.20)
            elif 0.15 <= characteristics.birefringence <= 0.25:
                return FiberType.SYNTHETIC
                
        return characteristics.fiber_type  # Keep existing classification
    
    def _generate_spectral_signature(self, spectral_analysis: SpectralAnalysis) -> str:
        """Generate unique spectral signature"""
        
        if not spectral_analysis.peak_wavelengths:
            return "No peaks identified"
            
        # Create signature from peak positions
        peaks = sorted(spectral_analysis.peak_wavelengths)
        signature = "_".join([f"{int(peak)}" for peak in peaks[:5]])  # Top 5 peaks
        
        return f"SPEC_{signature}"
    
    def _match_spectral_library(self, spectral_analysis: SpectralAnalysis) -> List[Dict[str, Any]]:
        """Match against spectral reference library"""
        
        # Simplified library matching
        library_matches = []
        
        # Common fiber spectral signatures (simplified)
        reference_spectra = {
            "cotton": [450, 520, 650],
            "polyester": [480, 560, 620, 680],
            "nylon": [440, 540, 600],
            "wool": [460, 540, 620, 700],
            "acrylic": [420, 500, 580]
        }
        
        for material, ref_peaks in reference_spectra.items():
            # Calculate match score based on peak overlap
            common_peaks = 0
            for peak in spectral_analysis.peak_wavelengths:
                for ref_peak in ref_peaks:
                    if abs(peak - ref_peak) <= 10:  # 10nm tolerance
                        common_peaks += 1
                        break
                        
            if ref_peaks:
                confidence = common_peaks / len(ref_peaks)
                if confidence > 0.5:
                    library_matches.append({
                        "material_type": material,
                        "confidence": confidence,
                        "match_score": common_peaks
                    })
                    
        # Sort by confidence
        library_matches.sort(key=lambda x: x["confidence"], reverse=True)
        
        return library_matches
    
    def _identify_polymer_ftir(self, spectral_analysis: SpectralAnalysis) -> Optional[str]:
        """Identify polymer type from FTIR absorption bands"""
        
        # Simplified FTIR identification based on key bands
        absorption_bands = spectral_analysis.absorption_bands
        
        if not absorption_bands:
            return None
            
        # Convert to wavenumbers for analysis
        bands = [band[0] for band in absorption_bands]  # Get center frequencies
        
        # Polyester: 1713 (C=O), 1410, 1240, 1090 cm⁻¹
        if any(1700 <= band <= 1720 for band in bands) and \
           any(1230 <= band <= 1250 for band in bands):
            return "Polyester"
            
        # Nylon: 1630-1650 (amide I), 1530-1550 (amide II)
        elif any(1630 <= band <= 1650 for band in bands) and \
             any(1530 <= band <= 1550 for band in bands):
            return "Nylon"
            
        # Acrylic: 2240 (C≡N), 1730 (C=O)
        elif any(2230 <= band <= 2250 for band in bands):
            return "Acrylic"
            
        # Cotton (cellulose): 3340 (O-H), 1315, 1060 cm⁻¹
        elif any(3300 <= band <= 3400 for band in bands) and \
             any(1050 <= band <= 1070 for band in bands):
            return "Cotton"
            
        return None
    
    def _polymer_to_fiber_type(self, polymer: str) -> FiberType:
        """Convert polymer identification to fiber type"""
        
        natural_polymers = ["cotton", "cellulose", "wool", "silk", "linen"]
        synthetic_polymers = ["polyester", "nylon", "acrylic", "polypropylene", "aramid"]
        
        polymer_lower = polymer.lower()
        
        if any(nat in polymer_lower for nat in natural_polymers):
            if any(plant in polymer_lower for plant in ["cotton", "cellulose", "linen"]):
                return FiberType.NATURAL_PLANT
            else:
                return FiberType.NATURAL_ANIMAL
        elif any(syn in polymer_lower for syn in synthetic_polymers):
            return FiberType.SYNTHETIC
        else:
            return FiberType.MANUFACTURED
    
    def _classify_fiber_from_elements(self, elements: Dict[str, float]) -> Optional[FiberType]:
        """Classify fiber based on elemental composition"""
        
        # Natural fibers: primarily C, O, sometimes N
        if "N" in elements and elements["N"] > 10:
            return FiberType.NATURAL_ANIMAL  # Protein fibers
        elif "C" in elements and "O" in elements and "N" not in elements:
            return FiberType.NATURAL_PLANT   # Cellulose fibers
        elif "Cl" in elements or "F" in elements:
            return FiberType.SYNTHETIC       # Halogenated synthetics
            
        return None
    
    def _compare_spectral_data(self, spectral_1: SpectralAnalysis, 
                             spectral_2: SpectralAnalysis) -> float:
        """Compare two spectral datasets for similarity"""
        
        if not spectral_1.peak_wavelengths or not spectral_2.peak_wavelengths:
            return 0.0
            
        # Calculate overlap of peak wavelengths
        peaks_1 = set(spectral_1.peak_wavelengths)
        peaks_2 = set(spectral_2.peak_wavelengths)
        
        # Allow 5nm tolerance for peak matching
        matched_peaks = 0
        total_peaks = len(peaks_1) + len(peaks_2)
        
        for peak1 in peaks_1:
            for peak2 in peaks_2:
                if abs(peak1 - peak2) <= 5:
                    matched_peaks += 2
                    break
                    
        if total_peaks == 0:
            return 0.0
            
        similarity = matched_peaks / total_peaks
        return min(similarity, 1.0)
    
    def _match_ftir_library(self, spectral_analysis: SpectralAnalysis) -> List[Dict[str, Any]]:
        """Match FTIR spectrum against reference library"""
        
        # Simplified FTIR library matching
        matches = []
        
        # This would normally compare against a comprehensive FTIR library
        # For now, return basic matches based on identified polymer
        if spectral_analysis.absorption_bands:
            polymer = self._identify_polymer_ftir(spectral_analysis)
            if polymer:
                matches.append({
                    "material_type": polymer,
                    "confidence": 0.85,
                    "library_source": "FBI FTIR Database",
                    "match_method": "Absorption band correlation"
                })
                
        return matches
    
    def _generate_comparison_points(self, characteristics: FiberCharacteristics) -> List[str]:
        """Generate list of comparison points for fiber"""
        
        points = []
        
        if characteristics.fiber_type != FiberType.UNKNOWN:
            points.append(f"Fiber type: {characteristics.fiber_type.value}")
            
        if characteristics.diameter_microns:
            points.append(f"Diameter: {characteristics.diameter_microns} μm")
            
        if characteristics.color_description:
            points.append(f"Color: {characteristics.color_description}")
            
        if characteristics.cross_sectional_shape != FiberShape.UNKNOWN:
            points.append(f"Cross-section: {characteristics.cross_sectional_shape.value}")
            
        if characteristics.birefringence:
            points.append(f"Birefringence: {characteristics.birefringence}")
            
        if characteristics.surface_characteristics:
            points.append(f"Surface features: {', '.join(characteristics.surface_characteristics)}")
            
        return points
    
    def _load_reference_library(self):
        """Load reference fiber library"""
        
        # Load common fiber reference data
        self.reference_library = {
            "cotton": FiberCharacteristics(
                fiber_type=FiberType.NATURAL_PLANT,
                fiber_subtype="cotton",
                diameter_microns=16.0,
                cross_sectional_shape=FiberShape.KIDNEY,
                birefringence=0.004,
                surface_characteristics=["natural twist", "lumen visible"]
            ),
            "wool": FiberCharacteristics(
                fiber_type=FiberType.NATURAL_ANIMAL,
                fiber_subtype="wool",
                diameter_microns=30.0,
                cross_sectional_shape=FiberShape.ROUND,
                birefringence=0.006,
                surface_characteristics=["scales", "crimp"]
            ),
            "polyester": FiberCharacteristics(
                fiber_type=FiberType.SYNTHETIC,
                fiber_subtype="polyester",
                diameter_microns=15.0,
                cross_sectional_shape=FiberShape.ROUND,
                birefringence=0.175,
                surface_characteristics=["smooth", "longitudinal striations"]
            )
        }


def main():
    """Demonstration of fiber analysis system"""
    
    print("=== FBI Fiber Analysis System ===\n")
    
    # Initialize analyzer
    fiber_analyzer = FiberAnalyzer()
    
    # Example fiber evidence
    fiber_evidence = TraceEvidenceItem(
        evidence_id="FIBER_001",
        evidence_type=EvidenceType.FIBER,
        collection_date=datetime.now(),
        collection_location="Suspect's jacket",
        collector="Crime Scene Tech",
        physical_description="Blue fiber, approximately 2mm length",
        quantity="1 fiber"
    )
    
    # Register evidence
    fiber_analyzer.register_evidence(fiber_evidence)
    print(f"Registered evidence: {fiber_evidence.evidence_id}")
    
    # Perform optical microscopy
    optical_params = {
        'instrument': 'Leica DM2500',
        'magnification': '400x',
        'diameter_microns': 15.2,
        'length_mm': 2.1,
        'color': 'blue',
        'cross_section': 'round',
        'surface_features': ['smooth', 'longitudinal striations']
    }
    
    optical_result = fiber_analyzer.analyze_evidence(
        "FIBER_001", AnalysisMethod.OPTICAL_MICROSCOPY, optical_params
    )
    
    print("\nOptical Microscopy Results:")
    print(f"Quality score: {optical_result.quality_score:.2f}")
    for conclusion in optical_result.conclusions:
        print(f"- {conclusion}")
    
    # Perform FTIR analysis
    ftir_params = {
        'instrument': 'Perkin Elmer Spectrum 100',
        'wavenumber_start': 4000,
        'wavenumber_end': 400,
        'absorption_bands': [(1713, 1720), (1240, 1250), (1090, 1100)],
        'ftir_spectrum': [(1713, 0.8), (1240, 0.6), (1090, 0.7)]
    }
    
    ftir_result = fiber_analyzer.analyze_evidence(
        "FIBER_001", AnalysisMethod.FTIR, ftir_params
    )
    
    print("\nFTIR Analysis Results:")
    print(f"Quality score: {ftir_result.quality_score:.2f}")
    for conclusion in ftir_result.conclusions:
        print(f"- {conclusion}")
        
    print(f"\nComparison points available: {len(optical_result.comparison_points)}")
    for point in optical_result.comparison_points:
        print(f"- {point}")


if __name__ == "__main__":
    main()