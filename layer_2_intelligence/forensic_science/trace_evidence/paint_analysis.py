"""
Forensic Paint Analysis Module
Comprehensive paint examination following FBI Laboratory protocols.

This module provides detailed paint analysis including:
- Layer structure analysis
- Micro-spectrophotometry 
- FTIR polymer identification
- Elemental analysis (SEM-EDS, XRF)
- Physical match examination
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from enum import Enum

from .core_framework import (
    TraceEvidenceAnalyzer, TraceEvidenceItem, AnalysisResult, 
    ComparisonAnalysis, EvidenceType, AnalysisMethod, ComparisonResult
)


class PaintType(Enum):
    """Paint classification types"""
    AUTOMOTIVE = "automotive"
    ARCHITECTURAL = "architectural"
    INDUSTRIAL = "industrial"
    MARINE = "marine"
    AEROSOL = "aerosol"
    ARTIST = "artist"
    UNKNOWN = "unknown"


class LayerType(Enum):
    """Paint layer types"""
    PRIMER = "primer"
    BASE_COAT = "base_coat"
    COLOR_COAT = "color_coat"
    CLEAR_COAT = "clear_coat"
    UNDERCOAT = "undercoat"
    TOP_COAT = "top_coat"
    UNKNOWN = "unknown"


@dataclass
class PaintLayer:
    """Individual paint layer characteristics"""
    layer_number: int
    layer_type: LayerType = LayerType.UNKNOWN
    thickness_microns: Optional[float] = None
    color_description: str = ""
    polymer_type: Optional[str] = None
    pigments: List[str] = field(default_factory=list)
    additives: List[str] = field(default_factory=list)
    elemental_composition: Dict[str, float] = field(default_factory=dict)
    refractive_index: Optional[float] = None
    fluorescence: Optional[str] = None
    surface_texture: Optional[str] = None


@dataclass
class PaintStructure:
    """Complete paint layer structure"""
    total_layers: int = 0
    total_thickness: Optional[float] = None
    layers: List[PaintLayer] = field(default_factory=list)
    layer_sequence: List[str] = field(default_factory=list)
    edge_characteristics: List[str] = field(default_factory=list)
    weathering_indicators: List[str] = field(default_factory=list)


@dataclass
class PaintAnalysisResult(AnalysisResult):
    """Specialized paint analysis results"""
    paint_structure: Optional[PaintStructure] = None
    paint_type: PaintType = PaintType.UNKNOWN
    manufacturer_indicators: List[str] = field(default_factory=list)
    age_indicators: List[str] = field(default_factory=list)
    physical_match_points: List[str] = field(default_factory=list)
    microscopy_images: List[str] = field(default_factory=list)


class PaintAnalyzer(TraceEvidenceAnalyzer):
    """
    Specialized analyzer for forensic paint examination
    """
    
    def __init__(self):
        super().__init__(EvidenceType.PAINT)
        self.paint_database: Dict[str, Dict[str, Any]] = {}
        self.automotive_database: Dict[str, Dict[str, Any]] = {}
        self._load_automotive_database()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """
        Perform comprehensive paint analysis
        
        Args:
            evidence_id: Paint evidence identifier
            method: Analysis method to use
            parameters: Analysis parameters and measurements
            
        Returns:
            PaintAnalysisResult: Complete paint analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        result = PaintAnalysisResult(
            analysis_id=f"{evidence_id}_{method.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            evidence_id=evidence_id,
            analysis_date=datetime.now(),
            analyst="Automated Paint Analysis System",
            method=method,
            instrument_used=parameters.get('instrument', 'Unknown'),
            conditions=parameters
        )
        
        # Perform analysis based on method
        if method == AnalysisMethod.STEREOMICROSCOPY:
            result = self._stereomicroscopy_analysis(result, parameters)
        elif method == AnalysisMethod.OPTICAL_MICROSCOPY:
            result = self._optical_microscopy_analysis(result, parameters)
        elif method == AnalysisMethod.MICRO_SPECTROPHOTOMETRY:
            result = self._micro_spectrophotometry_analysis(result, parameters)
        elif method == AnalysisMethod.FTIR:
            result = self._ftir_analysis(result, parameters)
        elif method == AnalysisMethod.SEM_EDS:
            result = self._sem_eds_analysis(result, parameters)
        elif method == AnalysisMethod.XRF:
            result = self._xrf_analysis(result, parameters)
        else:
            result.conclusions.append(f"Analysis method {method.value} not implemented")
            result.quality_score = 0.0
            
        # Store results
        self.analysis_database[result.analysis_id] = result
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        comparison_methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare two paint evidence items
        
        Args:
            evidence_1_id: First paint evidence
            evidence_2_id: Second paint evidence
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
            analyst="Automated Paint Comparison System",
            methods_used=comparison_methods
        )
        
        # Get analysis results for both paint samples
        analyses_1 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_1_id]
        analyses_2 = [a for a in self.analysis_database.values() if a.evidence_id == evidence_2_id]
        
        if not analyses_1 or not analyses_2:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.examiner_notes = "Insufficient analysis data for comparison"
            comparison.confidence_level = 0.0
        else:
            comparison = self._perform_paint_comparison(comparison, analyses_1, analyses_2)
            
        self.comparison_database[comparison.comparison_id] = comparison
        return comparison
    
    def _stereomicroscopy_analysis(self, result: PaintAnalysisResult, 
                                 parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """Perform stereomicroscopy analysis for layer structure"""
        
        paint_structure = PaintStructure()
        
        # Extract layer information
        if 'layer_count' in parameters:
            paint_structure.total_layers = parameters['layer_count']
            
        if 'total_thickness' in parameters:
            paint_structure.total_thickness = parameters['total_thickness']
            
        # Process individual layers
        if 'layers' in parameters:
            for layer_data in parameters['layers']:
                layer = PaintLayer(
                    layer_number=layer_data.get('number', 0),
                    thickness_microns=layer_data.get('thickness'),
                    color_description=layer_data.get('color', ''),
                    surface_texture=layer_data.get('texture')
                )
                
                # Classify layer type
                if layer_data.get('position') == 'bottom':
                    layer.layer_type = LayerType.PRIMER
                elif layer_data.get('position') == 'top':
                    layer.layer_type = LayerType.CLEAR_COAT
                else:
                    layer.layer_type = LayerType.COLOR_COAT
                    
                paint_structure.layers.append(layer)
                paint_structure.layer_sequence.append(layer.color_description)
                
        # Extract edge characteristics
        if 'edge_characteristics' in parameters:
            paint_structure.edge_characteristics = parameters['edge_characteristics']
            
        # Check for weathering
        if 'weathering_indicators' in parameters:
            paint_structure.weathering_indicators = parameters['weathering_indicators']
            
        # Classify paint type based on structure
        result.paint_type = self._classify_paint_type(paint_structure)
        
        # Check for physical match indicators
        if 'physical_match_features' in parameters:
            result.physical_match_points = parameters['physical_match_features']
            
        conclusions = [
            f"Stereomicroscopy analysis completed",
            f"Layer count: {paint_structure.total_layers}",
            f"Total thickness: {paint_structure.total_thickness or 'not measured'} μm",
            f"Paint type: {result.paint_type.value}",
            f"Layer sequence: {' -> '.join(paint_structure.layer_sequence)}"
        ]
        
        # Assess quality based on layer detail
        quality_score = 0.5  # Base score
        if paint_structure.total_layers > 0:
            quality_score += 0.2
        if paint_structure.total_thickness:
            quality_score += 0.1
        if paint_structure.edge_characteristics:
            quality_score += 0.1
        if result.physical_match_points:
            quality_score += 0.1
            
        result.paint_structure = paint_structure
        result.conclusions = conclusions
        result.quality_score = quality_score
        
        return result
    
    def _optical_microscopy_analysis(self, result: PaintAnalysisResult,
                                   parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """Perform optical microscopy analysis for layer details"""
        
        if not result.paint_structure:
            result.paint_structure = PaintStructure()
            
        # Enhanced layer analysis with optical properties
        if 'layer_details' in parameters:
            for i, layer_detail in enumerate(parameters['layer_details']):
                if i < len(result.paint_structure.layers):
                    layer = result.paint_structure.layers[i]
                else:
                    layer = PaintLayer(layer_number=i+1)
                    result.paint_structure.layers.append(layer)
                    
                # Add optical properties
                layer.refractive_index = layer_detail.get('refractive_index')
                layer.fluorescence = layer_detail.get('fluorescence')
                
                # Update pigment information
                if 'pigments' in layer_detail:
                    layer.pigments = layer_detail['pigments']
                    
        conclusions = [
            f"Optical microscopy analysis completed",
            f"Refractive index measurements: {len([l for l in result.paint_structure.layers if l.refractive_index])}",
            f"Fluorescence observed: {any(l.fluorescence for l in result.paint_structure.layers)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.7)
        
        return result
    
    def _micro_spectrophotometry_analysis(self, result: PaintAnalysisResult,
                                        parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """Perform micro-spectrophotometry for color analysis"""
        
        # Color analysis for each layer
        if 'spectral_data' in parameters:
            spectral_results = parameters['spectral_data']
            
            # Store spectral data
            result.processed_data['spectral_analysis'] = spectral_results
            
            # Identify pigments from spectral features
            identified_pigments = self._identify_pigments_spectral(spectral_results)
            
            # Update paint structure with pigment information
            if result.paint_structure and identified_pigments:
                for i, pigments in enumerate(identified_pigments):
                    if i < len(result.paint_structure.layers):
                        result.paint_structure.layers[i].pigments.extend(pigments)
                        
        conclusions = [
            f"Micro-spectrophotometry analysis completed",
            f"Spectral data collected for {len(parameters.get('spectral_data', []))} layers",
            f"Pigments identified: {sum(len(l.pigments) for l in result.paint_structure.layers if result.paint_structure)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.8)
        
        return result
    
    def _ftir_analysis(self, result: PaintAnalysisResult,
                     parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """Perform FTIR analysis for polymer identification"""
        
        # Polymer identification for each layer
        if 'ftir_data' in parameters:
            ftir_results = parameters['ftir_data']
            
            for layer_index, ftir_spectrum in enumerate(ftir_results):
                polymer_type = self._identify_polymer_ftir_paint(ftir_spectrum)
                
                # Update layer with polymer information
                if result.paint_structure and layer_index < len(result.paint_structure.layers):
                    result.paint_structure.layers[layer_index].polymer_type = polymer_type
                    
                # Store raw FTIR data
                result.raw_data[f'ftir_layer_{layer_index}'] = ftir_spectrum
                
        # Classify paint type based on polymer composition
        if result.paint_structure:
            result.paint_type = self._classify_paint_type_polymer(result.paint_structure)
            
        conclusions = [
            f"FTIR analysis completed",
            f"Polymer identification for {len(parameters.get('ftir_data', []))} layers",
            f"Paint type classification: {result.paint_type.value}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.85)
        
        return result
    
    def _sem_eds_analysis(self, result: PaintAnalysisResult,
                        parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """Perform SEM-EDS elemental analysis"""
        
        # Elemental analysis for each layer
        if 'elemental_data' in parameters:
            elemental_results = parameters['elemental_data']
            
            for layer_index, elements in enumerate(elemental_results):
                # Update layer with elemental composition
                if result.paint_structure and layer_index < len(result.paint_structure.layers):
                    result.paint_structure.layers[layer_index].elemental_composition = elements
                    
                    # Identify pigments from elemental composition
                    pigments = self._identify_pigments_elemental(elements)
                    result.paint_structure.layers[layer_index].pigments.extend(pigments)
                    
        # Check for manufacturer-specific elements
        result.manufacturer_indicators = self._identify_manufacturer_elements(
            parameters.get('elemental_data', [])
        )
        
        conclusions = [
            f"SEM-EDS analysis completed",
            f"Elemental analysis for {len(parameters.get('elemental_data', []))} layers",
            f"Manufacturer indicators: {len(result.manufacturer_indicators)}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.9)
        
        return result
    
    def _xrf_analysis(self, result: PaintAnalysisResult,
                    parameters: Dict[str, Any]) -> PaintAnalysisResult:
        """Perform XRF elemental analysis"""
        
        # Bulk elemental composition
        if 'xrf_data' in parameters:
            result.raw_data['xrf_composition'] = parameters['xrf_data']
            
            # Identify heavy elements and trace components
            heavy_elements = {k: v for k, v in parameters['xrf_data'].items() 
                            if k in ['Pb', 'Cr', 'Ti', 'Fe', 'Zn', 'Ba']}
            
            if heavy_elements:
                result.processed_data['heavy_elements'] = heavy_elements
                
                # Age estimation based on lead content
                if 'Pb' in heavy_elements and heavy_elements['Pb'] > 5.0:
                    result.age_indicators.append("High lead content - likely pre-1980")
                elif 'Pb' in heavy_elements and heavy_elements['Pb'] < 0.1:
                    result.age_indicators.append("Low lead content - likely post-1980")
                    
        conclusions = [
            f"XRF analysis completed",
            f"Heavy elements detected: {len(result.processed_data.get('heavy_elements', {}))}"
        ]
        
        result.conclusions.extend(conclusions)
        result.quality_score = max(result.quality_score, 0.75)
        
        return result
    
    def _perform_paint_comparison(self, comparison: ComparisonAnalysis,
                                analyses_1: List[PaintAnalysisResult], 
                                analyses_2: List[PaintAnalysisResult]) -> ComparisonAnalysis:
        """Perform detailed paint comparison"""
        
        similar_characteristics = []
        different_characteristics = []
        confidence_factors = []
        
        # Get most comprehensive analyses
        analysis_1 = max(analyses_1, key=lambda a: a.quality_score)
        analysis_2 = max(analyses_2, key=lambda a: a.quality_score)
        
        # Compare layer structure
        if (hasattr(analysis_1, 'paint_structure') and 
            hasattr(analysis_2, 'paint_structure') and
            analysis_1.paint_structure and analysis_2.paint_structure):
            
            struct_1 = analysis_1.paint_structure
            struct_2 = analysis_2.paint_structure
            
            # Compare layer count
            if struct_1.total_layers == struct_2.total_layers:
                similar_characteristics.append("Layer count")
                confidence_factors.append(0.2)
            else:
                different_characteristics.append("Layer count")
                
            # Compare layer sequence
            if struct_1.layer_sequence == struct_2.layer_sequence:
                similar_characteristics.append("Layer sequence")
                confidence_factors.append(0.25)
            else:
                different_characteristics.append("Layer sequence")
                
            # Compare total thickness (within tolerance)
            if (struct_1.total_thickness and struct_2.total_thickness):
                thickness_diff = abs(struct_1.total_thickness - struct_2.total_thickness)
                tolerance = max(struct_1.total_thickness, struct_2.total_thickness) * 0.15
                
                if thickness_diff <= tolerance:
                    similar_characteristics.append("Total thickness")
                    confidence_factors.append(0.15)
                else:
                    different_characteristics.append("Total thickness")
                    
            # Compare individual layers
            layer_matches = 0
            min_layers = min(len(struct_1.layers), len(struct_2.layers))
            
            for i in range(min_layers):
                layer_1 = struct_1.layers[i]
                layer_2 = struct_2.layers[i]
                
                layer_similarities = []
                
                # Color comparison
                if (layer_1.color_description and layer_2.color_description and
                    layer_1.color_description.lower() == layer_2.color_description.lower()):
                    layer_similarities.append("color")
                    
                # Polymer comparison
                if (layer_1.polymer_type and layer_2.polymer_type and
                    layer_1.polymer_type.lower() == layer_2.polymer_type.lower()):
                    layer_similarities.append("polymer")
                    
                # Pigment comparison
                if layer_1.pigments and layer_2.pigments:
                    common_pigments = set(layer_1.pigments) & set(layer_2.pigments)
                    if len(common_pigments) >= len(layer_1.pigments) * 0.7:
                        layer_similarities.append("pigments")
                        
                # Elemental comparison
                if layer_1.elemental_composition and layer_2.elemental_composition:
                    elemental_similarity = self._compare_elemental_composition(
                        layer_1.elemental_composition, layer_2.elemental_composition
                    )
                    if elemental_similarity > 0.8:
                        layer_similarities.append("elemental composition")
                        
                # Layer match assessment
                if len(layer_similarities) >= 2:
                    layer_matches += 1
                    
            if min_layers > 0:
                layer_match_ratio = layer_matches / min_layers
                if layer_match_ratio >= 0.7:
                    similar_characteristics.append(f"Layer composition ({layer_matches}/{min_layers} layers)")
                    confidence_factors.append(0.3)
                else:
                    different_characteristics.append("Layer composition")
                    
        # Compare paint type
        if analysis_1.paint_type == analysis_2.paint_type:
            similar_characteristics.append("Paint type")
            confidence_factors.append(0.1)
        else:
            different_characteristics.append("Paint type")
            
        # Compare physical match points
        if (analysis_1.physical_match_points and analysis_2.physical_match_points):
            common_features = set(analysis_1.physical_match_points) & set(analysis_2.physical_match_points)
            if common_features:
                similar_characteristics.append(f"Physical match features ({len(common_features)})")
                confidence_factors.append(0.4)  # High weight for physical matches
                
        # Calculate overall confidence
        total_confidence = sum(confidence_factors)
        total_comparisons = len(similar_characteristics) + len(different_characteristics)
        
        if total_comparisons == 0:
            comparison.result = ComparisonResult.INCONCLUSIVE
            comparison.confidence_level = 0.0
            comparison.examiner_notes = "Insufficient data for meaningful comparison"
        else:
            similarity_ratio = len(similar_characteristics) / total_comparisons
            
            # Physical match is strongest evidence
            if any("Physical match" in char for char in similar_characteristics):
                comparison.result = ComparisonResult.ASSOCIATION
                comparison.confidence_level = min(total_confidence, 0.95)
                comparison.examiner_notes = "Strong association based on physical match and layer structure"
            elif similarity_ratio >= 0.8 and total_confidence >= 0.6:
                comparison.result = ComparisonResult.ASSOCIATION
                comparison.confidence_level = min(total_confidence, 0.9)
                comparison.examiner_notes = "Association based on layer structure and composition"
            elif similarity_ratio <= 0.3:
                comparison.result = ComparisonResult.ELIMINATION
                comparison.confidence_level = 1.0 - (total_confidence * 0.5)
                comparison.examiner_notes = "Elimination - significant differences in paint characteristics"
            else:
                comparison.result = ComparisonResult.INCONCLUSIVE
                comparison.confidence_level = total_confidence * 0.6
                comparison.examiner_notes = "Inconclusive - some similarities but not sufficient for association"
                
        comparison.similar_characteristics = similar_characteristics
        comparison.different_characteristics = different_characteristics
        comparison.statistical_significance = total_confidence
        
        return comparison
    
    # Helper methods
    def _classify_paint_type(self, paint_structure: PaintStructure) -> PaintType:
        """Classify paint type based on layer structure"""
        
        layer_count = paint_structure.total_layers
        has_clear_coat = any(layer.layer_type == LayerType.CLEAR_COAT for layer in paint_structure.layers)
        has_primer = any(layer.layer_type == LayerType.PRIMER for layer in paint_structure.layers)
        
        # Automotive paints typically have 3-5 layers with clear coat
        if layer_count >= 3 and has_clear_coat and has_primer:
            return PaintType.AUTOMOTIVE
            
        # Architectural paints usually 1-2 layers, no clear coat
        elif layer_count <= 2 and not has_clear_coat:
            return PaintType.ARCHITECTURAL
            
        # Industrial paints often have specialized primers
        elif has_primer and layer_count >= 2:
            return PaintType.INDUSTRIAL
            
        return PaintType.UNKNOWN
    
    def _classify_paint_type_polymer(self, paint_structure: PaintStructure) -> PaintType:
        """Enhanced paint classification using polymer information"""
        
        polymers = [layer.polymer_type for layer in paint_structure.layers if layer.polymer_type]
        
        # Automotive polymers
        automotive_polymers = ['polyurethane', 'acrylic', 'polyester', 'melamine']
        if any(poly in polymers for poly in automotive_polymers):
            return PaintType.AUTOMOTIVE
            
        # Architectural polymers
        architectural_polymers = ['latex', 'acrylic emulsion', 'alkyd']
        if any(poly in polymers for poly in architectural_polymers):
            return PaintType.ARCHITECTURAL
            
        return self._classify_paint_type(paint_structure)
    
    def _identify_pigments_spectral(self, spectral_data: List[Dict[str, Any]]) -> List[List[str]]:
        """Identify pigments from spectral analysis"""
        
        pigment_results = []
        
        for layer_spectrum in spectral_data:
            pigments = []
            peaks = layer_spectrum.get('peak_wavelengths', [])
            
            # Simplified pigment identification
            if 480 in peaks:  # Blue
                pigments.append("Ultramarine blue")
            if 520 in peaks:  # Green
                pigments.append("Chrome green")
            if 650 in peaks:  # Red
                pigments.append("Iron oxide red")
            if 580 in peaks:  # Yellow
                pigments.append("Chrome yellow")
                
            pigment_results.append(pigments)
            
        return pigment_results
    
    def _identify_pigments_elemental(self, elements: Dict[str, float]) -> List[str]:
        """Identify pigments from elemental composition"""
        
        pigments = []
        
        # Common pigment elements
        if elements.get('Ti', 0) > 10:
            pigments.append("Titanium dioxide (white)")
        if elements.get('Cr', 0) > 5:
            pigments.append("Chrome pigment")
        if elements.get('Fe', 0) > 10:
            pigments.append("Iron oxide")
        if elements.get('Pb', 0) > 20:
            pigments.append("Lead-based pigment")
        if elements.get('Cd', 0) > 1:
            pigments.append("Cadmium pigment")
        if elements.get('Zn', 0) > 5:
            pigments.append("Zinc compound")
            
        return pigments
    
    def _identify_manufacturer_elements(self, elemental_data: List[Dict[str, float]]) -> List[str]:
        """Identify manufacturer-specific elemental signatures"""
        
        indicators = []
        
        for elements in elemental_data:
            # Check for rare earth elements (manufacturer markers)
            if elements.get('Ce', 0) > 0.1:
                indicators.append("Cerium compound (UV absorber)")
            if elements.get('La', 0) > 0.05:
                indicators.append("Lanthanum compound")
            if elements.get('Y', 0) > 0.05:
                indicators.append("Yttrium compound")
                
            # Check for specific additive markers
            if elements.get('Al', 0) > 5 and elements.get('Si', 0) > 5:
                indicators.append("Aluminum silicate filler")
            if elements.get('Ba', 0) > 10:
                indicators.append("Barium sulfate extender")
                
        return indicators
    
    def _identify_polymer_ftir_paint(self, ftir_spectrum: Dict[str, Any]) -> Optional[str]:
        """Identify polymer from FTIR spectrum"""
        
        absorption_bands = ftir_spectrum.get('absorption_bands', [])
        
        if not absorption_bands:
            return None
            
        bands = [band[0] for band in absorption_bands]
        
        # Acrylic: 1730 (C=O), 1450, 1385
        if (any(1720 <= band <= 1740 for band in bands) and
            any(1440 <= band <= 1460 for band in bands)):
            return "Acrylic"
            
        # Polyurethane: 1730 (C=O), 1530 (N-H), 1220 (C-O)
        elif (any(1720 <= band <= 1740 for band in bands) and
              any(1520 <= band <= 1540 for band in bands)):
            return "Polyurethane"
            
        # Alkyd: 1730 (C=O), 1270, 1125
        elif (any(1720 <= band <= 1740 for band in bands) and
              any(1260 <= band <= 1280 for band in bands)):
            return "Alkyd"
            
        # Polyester: 1715 (C=O), 1250, 1095
        elif (any(1710 <= band <= 1720 for band in bands) and
              any(1240 <= band <= 1260 for band in bands)):
            return "Polyester"
            
        return None
    
    def _compare_elemental_composition(self, elements_1: Dict[str, float], 
                                     elements_2: Dict[str, float]) -> float:
        """Compare elemental compositions for similarity"""
        
        # Get common elements
        common_elements = set(elements_1.keys()) & set(elements_2.keys())
        
        if not common_elements:
            return 0.0
            
        # Calculate normalized differences
        differences = []
        for element in common_elements:
            val_1 = elements_1[element]
            val_2 = elements_2[element]
            
            if val_1 == 0 and val_2 == 0:
                continue
                
            max_val = max(val_1, val_2)
            if max_val > 0:
                diff = abs(val_1 - val_2) / max_val
                differences.append(1.0 - diff)  # Convert to similarity
                
        if not differences:
            return 0.0
            
        # Average similarity
        avg_similarity = sum(differences) / len(differences)
        return avg_similarity
    
    def _load_automotive_database(self):
        """Load automotive paint database"""
        
        # Simplified automotive paint database
        self.automotive_database = {
            "ford_blue": {
                "manufacturer": "Ford",
                "color": "Oxford Blue",
                "years": [2018, 2019, 2020],
                "layers": 4,
                "polymers": ["acrylic", "polyurethane"]
            },
            "toyota_red": {
                "manufacturer": "Toyota", 
                "color": "Ruby Red",
                "years": [2019, 2020, 2021],
                "layers": 3,
                "polymers": ["acrylic", "melamine"]
            }
        }


def main():
    """Demonstration of paint analysis system"""
    
    print("=== FBI Paint Analysis System ===\n")
    
    # Initialize analyzer
    paint_analyzer = PaintAnalyzer()
    
    # Example paint evidence
    paint_evidence = TraceEvidenceItem(
        evidence_id="PAINT_001",
        evidence_type=EvidenceType.PAINT,
        collection_date=datetime.now(),
        collection_location="Vehicle bumper",
        collector="Crime Scene Tech",
        physical_description="Blue paint chip with multiple layers",
        quantity="1 chip, 3x2mm"
    )
    
    # Register evidence
    paint_analyzer.register_evidence(paint_evidence)
    print(f"Registered evidence: {paint_evidence.evidence_id}")
    
    # Perform stereomicroscopy
    stereo_params = {
        'instrument': 'Leica MZ125',
        'magnification': '50x',
        'layer_count': 4,
        'total_thickness': 95.5,
        'layers': [
            {'number': 1, 'position': 'bottom', 'color': 'gray', 'thickness': 15.2, 'texture': 'smooth'},
            {'number': 2, 'position': 'middle', 'color': 'white', 'thickness': 25.1, 'texture': 'smooth'},
            {'number': 3, 'position': 'middle', 'color': 'blue', 'thickness': 45.3, 'texture': 'metallic'},
            {'number': 4, 'position': 'top', 'color': 'clear', 'thickness': 9.9, 'texture': 'glossy'}
        ],
        'edge_characteristics': ['clean break', 'layered structure visible'],
        'physical_match_features': ['fracture pattern', 'layer alignment']
    }
    
    stereo_result = paint_analyzer.analyze_evidence(
        "PAINT_001", AnalysisMethod.STEREOMICROSCOPY, stereo_params
    )
    
    print("\nStereomicroscopy Results:")
    print(f"Quality score: {stereo_result.quality_score:.2f}")
    for conclusion in stereo_result.conclusions:
        print(f"- {conclusion}")
    print(f"Physical match points: {len(stereo_result.physical_match_points)}")
    
    # Perform FTIR analysis
    ftir_params = {
        'instrument': 'Nicolet iS50',
        'ftir_data': [
            {'absorption_bands': [(1730, 1735), (1450, 1455)]},  # Primer
            {'absorption_bands': [(1730, 1735), (1270, 1275)]},  # Base coat
            {'absorption_bands': [(1730, 1735), (1220, 1225)]},  # Color coat
            {'absorption_bands': [(1730, 1735), (1530, 1535)]}   # Clear coat
        ]
    }
    
    ftir_result = paint_analyzer.analyze_evidence(
        "PAINT_001", AnalysisMethod.FTIR, ftir_params
    )
    
    print("\nFTIR Analysis Results:")
    print(f"Quality score: {ftir_result.quality_score:.2f}")
    for conclusion in ftir_result.conclusions:
        print(f"- {conclusion}")
        
    if ftir_result.paint_structure:
        print(f"\nPolymer types identified:")
        for i, layer in enumerate(ftir_result.paint_structure.layers):
            if layer.polymer_type:
                print(f"- Layer {i+1}: {layer.polymer_type}")


if __name__ == "__main__":
    main()