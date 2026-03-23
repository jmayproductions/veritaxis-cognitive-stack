"""
Explosives Analysis Module
Comprehensive forensic explosives and incendiary device analysis.

This module provides specialized analysis for:
- Explosive residue identification and characterization
- Blast damage pattern analysis
- Unexploded explosive device analysis
- Post-blast scene reconstruction
- Incendiary accelerant detection
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from enum import Enum
import math

from .core_framework import (
    ChemistryAnalyzer, ChemicalEvidence, AnalyticalResult, ComparisonAnalysis,
    AnalysisMethod, TestResult, EvidenceType
)


class ExplosiveType(Enum):
    """Types of explosive materials"""
    HIGH_EXPLOSIVE = "high_explosive"
    LOW_EXPLOSIVE = "low_explosive"
    PRIMARY_EXPLOSIVE = "primary_explosive"
    SECONDARY_EXPLOSIVE = "secondary_explosive"
    IMPROVISED_EXPLOSIVE = "improvised_explosive"
    COMMERCIAL_EXPLOSIVE = "commercial_explosive"
    MILITARY_EXPLOSIVE = "military_explosive"
    INCENDIARY = "incendiary"
    PYROTECHNIC = "pyrotechnic"
    UNKNOWN = "unknown"


class BlastPattern(Enum):
    """Blast damage patterns"""
    SPHERICAL = "spherical"
    HEMISPHERICAL = "hemispherical"
    DIRECTIONAL = "directional"
    CONFINED = "confined"
    UNCONFINED = "unconfined"
    FRAGMENTATION = "fragmentation"
    COMPRESSION = "compression"
    SHEAR = "shear"


class ExplosiveClass(Enum):
    """ATF explosive classification"""
    CLASS_A = "class_a"  # Detonating or other maximum hazard
    CLASS_B = "class_b"  # Flammable hazard
    CLASS_C = "class_c"  # Minimum hazard
    FORBIDDEN = "forbidden"
    UNKNOWN = "unknown"


class IncendiaryType(Enum):
    """Types of incendiary materials"""
    PETROLEUM_BASED = "petroleum_based"
    ALCOHOL_BASED = "alcohol_based"
    THERMITE = "thermite"
    WHITE_PHOSPHORUS = "white_phosphorus"
    NAPALM = "napalm"
    MOLOTOV_COCKTAIL = "molotov_cocktail"
    UNKNOWN_ACCELERANT = "unknown_accelerant"


@dataclass
class ExplosiveComposition:
    """Chemical composition of explosive material"""
    primary_compound: str
    concentration: float  # Percentage
    secondary_compounds: List[Tuple[str, float]] = field(default_factory=list)
    additives: List[Tuple[str, float]] = field(default_factory=list)
    stabilizers: List[str] = field(default_factory=list)
    plasticizers: List[str] = field(default_factory=list)
    
    # Physical properties
    density: Optional[float] = None  # g/cm³
    detonation_velocity: Optional[float] = None  # m/s
    brisance: Optional[float] = None  # Relative explosive strength


@dataclass
class BlastAnalysis:
    """Blast scene analysis results"""
    blast_center: Optional[Tuple[float, float, float]] = None  # x, y, z coordinates
    blast_radius: Optional[float] = None  # meters
    blast_pattern: BlastPattern = BlastPattern.SPHERICAL
    
    # Pressure analysis
    peak_overpressure: Optional[float] = None  # kPa
    impulse: Optional[float] = None  # kPa⋅ms
    
    # Damage assessment
    crater_diameter: Optional[float] = None  # meters
    crater_depth: Optional[float] = None  # meters
    fragmentation_pattern: str = ""
    structural_damage: List[str] = field(default_factory=list)
    
    # Explosive characteristics
    estimated_charge_weight: Optional[float] = None  # kg TNT equivalent
    standoff_distance: Optional[float] = None  # meters
    confinement_factor: float = 1.0


@dataclass
class DeviceConstruction:
    """Explosive device construction analysis"""
    device_type: str = "unknown"
    container_material: str = ""
    container_dimensions: Optional[Tuple[float, float, float]] = None
    
    # Components
    initiation_system: str = ""
    timing_mechanism: str = ""
    power_source: str = ""
    switching_mechanism: str = ""
    
    # Fragmentation
    fragmentation_materials: List[str] = field(default_factory=list)
    fragment_velocity: Optional[float] = None  # m/s
    
    # Construction quality
    sophistication_level: str = "amateur"  # amateur, intermediate, professional
    manufacturing_origin: str = "unknown"
    signature_characteristics: List[str] = field(default_factory=list)


@dataclass
class ExplosiveResidue:
    """Explosive residue analysis"""
    residue_type: str
    concentration: float  # μg/g
    location_found: str
    collection_method: str
    
    # Chemical identification
    molecular_formula: str = ""
    molecular_weight: Optional[float] = None
    melting_point: Optional[float] = None
    
    # Analytical data
    mass_spectrum: Dict[str, float] = field(default_factory=dict)
    ir_spectrum: Dict[str, float] = field(default_factory=dict)
    gc_retention_time: Optional[float] = None


@dataclass
class ExplosivesResult(AnalyticalResult):
    """Specialized explosives analysis results"""
    explosive_type: ExplosiveType = ExplosiveType.UNKNOWN
    explosive_class: ExplosiveClass = ExplosiveClass.UNKNOWN
    composition: Optional[ExplosiveComposition] = None
    blast_analysis: Optional[BlastAnalysis] = None
    device_construction: Optional[DeviceConstruction] = None
    explosive_residues: List[ExplosiveResidue] = field(default_factory=list)
    
    # Scene analysis
    blast_scene_photos: List[str] = field(default_factory=list)
    evidence_locations: List[Tuple[str, float, float, float]] = field(default_factory=list)
    
    # Safety assessment
    safety_hazard_level: str = "unknown"
    disposal_recommendation: str = ""


class ExplosivesAnalyzer(ChemistryAnalyzer):
    """
    Specialized analyzer for explosives and incendiary devices
    """
    
    def __init__(self):
        super().__init__("ExplosivesAnalyzer")
        
        # Explosives databases
        self.explosive_compounds: Dict[str, Dict[str, Any]] = {}
        self.blast_signatures: Dict[str, Dict[str, Any]] = {}
        self.device_signatures: Dict[str, Dict[str, Any]] = {}
        self.safety_protocols: Dict[str, Dict[str, Any]] = {}
        
        # Load reference databases
        self._load_explosives_databases()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> ExplosivesResult:
        """
        Perform explosives analysis
        
        Args:
            evidence_id: Evidence to analyze
            method: Analysis method
            parameters: Method parameters
            
        Returns:
            ExplosivesResult: Complete explosives analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        evidence = self.evidence_database[evidence_id]
        
        # Create explosives result
        result = ExplosivesResult(
            evidence_id=evidence_id,
            analysis_method=method,
            analyst="Explosives Analysis System",
            instrument_id=parameters.get('instrument', 'Unknown'),
            analysis_parameters=parameters
        )
        
        # Determine analysis type
        analysis_type = parameters.get('analysis_type', 'residue_analysis')
        
        if analysis_type == 'residue_analysis':
            result = self._perform_residue_analysis(result, evidence, parameters)
        elif analysis_type == 'intact_explosive':
            result = self._analyze_intact_explosive(result, evidence, parameters)
        elif analysis_type == 'blast_scene':
            result = self._analyze_blast_scene(result, evidence, parameters)
        elif analysis_type == 'device_construction':
            result = self._analyze_device_construction(result, evidence, parameters)
        elif analysis_type == 'incendiary':
            result = self._analyze_incendiary_device(result, evidence, parameters)
        else:
            result.interpretation = f"Analysis type {analysis_type} not supported"
            result.test_result = TestResult.INCONCLUSIVE
            
        # Store result
        self.results_database[result.result_id] = result
        
        # Update sample consumption
        sample_consumed = parameters.get('sample_mass', 0.1)  # grams
        self.update_sample_consumption(evidence_id, method, sample_consumed)
        
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare explosive evidence
        
        Args:
            evidence_1_id: First explosive evidence
            evidence_2_id: Second explosive evidence
            methods: Comparison methods
            
        Returns:
            ComparisonAnalysis: Detailed comparison
        """
        comparison = ComparisonAnalysis(
            evidence_1_id=evidence_1_id,
            evidence_2_id=evidence_2_id,
            analyst="Explosives Comparison System",
            methods_used=methods
        )
        
        # Get analysis results for both pieces of evidence
        results_1 = [r for r in self.results_database.values() if r.evidence_id == evidence_1_id]
        results_2 = [r for r in self.results_database.values() if r.evidence_id == evidence_2_id]
        
        if not results_1 or not results_2:
            comparison.comparison_result = "inconclusive"
            comparison.examiner_conclusion = "Insufficient analysis data for comparison"
            return comparison
            
        # Perform detailed comparison
        comparison = self._perform_explosives_comparison(comparison, results_1, results_2)
        
        # Store comparison
        self.comparison_database[comparison.comparison_id] = comparison
        
        return comparison
    
    def _perform_residue_analysis(self, result: ExplosivesResult, 
                                 evidence: ChemicalEvidence, 
                                 parameters: Dict[str, Any]) -> ExplosivesResult:
        """Analyze explosive residue"""
        
        # Simulate residue detection and analysis
        detected_residues = parameters.get('detected_residues', [
            {
                'type': 'TNT',
                'concentration': 15.2,
                'location': 'blast crater',
                'collection_method': 'swab',
                'molecular_formula': 'C7H5N3O6',
                'molecular_weight': 227.13
            },
            {
                'type': 'RDX',
                'concentration': 8.7,
                'location': 'metal fragment',
                'collection_method': 'solvent wash',
                'molecular_formula': 'C3H6N6O6',
                'molecular_weight': 222.12
            }
        ])
        
        for residue_data in detected_residues:
            residue = ExplosiveResidue(
                residue_type=residue_data['type'],
                concentration=residue_data['concentration'],
                location_found=residue_data['location'],
                collection_method=residue_data['collection_method'],
                molecular_formula=residue_data.get('molecular_formula', ''),
                molecular_weight=residue_data.get('molecular_weight')
            )
            
            # Add analytical data if available
            if 'mass_spectrum' in residue_data:
                residue.mass_spectrum = residue_data['mass_spectrum']
            if 'gc_retention_time' in residue_data:
                residue.gc_retention_time = residue_data['gc_retention_time']
                
            result.explosive_residues.append(residue)
            
        # Identify explosive type from residues
        if result.explosive_residues:
            primary_residue = max(result.explosive_residues, key=lambda r: r.concentration)
            result.explosive_type = self._identify_explosive_type(primary_residue.residue_type)
            result.explosive_class = self._classify_explosive(primary_residue.residue_type)
            result.test_result = TestResult.POSITIVE
            
            residue_names = [r.residue_type for r in result.explosive_residues]
            result.interpretation = f"Explosive residues detected: {', '.join(residue_names)}"
            
            # Determine composition
            result.composition = self._determine_composition(result.explosive_residues)
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "No explosive residues detected"
            
        result.quality_score = 0.92
        
        return result
    
    def _analyze_intact_explosive(self, result: ExplosivesResult, 
                                 evidence: ChemicalEvidence, 
                                 parameters: Dict[str, Any]) -> ExplosivesResult:
        """Analyze intact explosive material"""
        
        # Simulate analysis of intact explosive
        explosive_data = parameters.get('explosive_data', {
            'primary_compound': 'C-4',
            'concentration': 91.2,
            'secondary_compounds': [('plasticizer', 5.3), ('binder', 2.1)],
            'density': 1.59,
            'detonation_velocity': 8050
        })
        
        # Create composition analysis
        composition = ExplosiveComposition(
            primary_compound=explosive_data['primary_compound'],
            concentration=explosive_data['concentration'],
            secondary_compounds=explosive_data.get('secondary_compounds', []),
            density=explosive_data.get('density'),
            detonation_velocity=explosive_data.get('detonation_velocity')
        )
        
        # Add additives and stabilizers
        if 'additives' in explosive_data:
            composition.additives = explosive_data['additives']
        if 'stabilizers' in explosive_data:
            composition.stabilizers = explosive_data['stabilizers']
            
        result.composition = composition
        result.explosive_type = self._identify_explosive_type(explosive_data['primary_compound'])
        result.explosive_class = self._classify_explosive(explosive_data['primary_compound'])
        
        # Safety assessment
        result.safety_hazard_level = self._assess_safety_hazard(result.explosive_type, composition)
        result.disposal_recommendation = self._recommend_disposal(result.explosive_type)
        
        result.test_result = TestResult.POSITIVE
        result.interpretation = f"Intact explosive identified: {explosive_data['primary_compound']} ({explosive_data['concentration']:.1f}%)"
        result.quality_score = 0.95
        
        return result
    
    def _analyze_blast_scene(self, result: ExplosivesResult, 
                           evidence: ChemicalEvidence, 
                           parameters: Dict[str, Any]) -> ExplosivesResult:
        """Analyze blast scene characteristics"""
        
        blast_data = parameters.get('blast_data', {
            'crater_diameter': 3.2,
            'crater_depth': 0.8,
            'blast_radius': 15.0,
            'structural_damage': ['windows broken', 'concrete cracked', 'vehicle damaged'],
            'fragmentation_pattern': 'radial with concentrated forward projection'
        })
        
        # Create blast analysis
        blast_analysis = BlastAnalysis(
            crater_diameter=blast_data.get('crater_diameter'),
            crater_depth=blast_data.get('crater_depth'),
            blast_radius=blast_data.get('blast_radius'),
            fragmentation_pattern=blast_data.get('fragmentation_pattern', ''),
            structural_damage=blast_data.get('structural_damage', [])
        )
        
        # Calculate blast characteristics
        if blast_analysis.crater_diameter and blast_analysis.crater_depth:
            # Estimate charge weight using crater analysis
            crater_volume = (math.pi / 4) * blast_analysis.crater_diameter ** 2 * blast_analysis.crater_depth
            blast_analysis.estimated_charge_weight = crater_volume * 2.5  # Rough estimate kg TNT
            
        # Determine blast pattern
        if blast_data.get('directional_damage'):
            blast_analysis.blast_pattern = BlastPattern.DIRECTIONAL
        elif blast_analysis.crater_depth and blast_analysis.crater_diameter:
            if blast_analysis.crater_depth / blast_analysis.crater_diameter > 0.3:
                blast_analysis.blast_pattern = BlastPattern.CONFINED
            else:
                blast_analysis.blast_pattern = BlastPattern.UNCONFINED
        else:
            blast_analysis.blast_pattern = BlastPattern.SPHERICAL
            
        # Estimate overpressure based on damage
        if 'building_collapse' in blast_data.get('damage_types', []):
            blast_analysis.peak_overpressure = 200.0  # kPa
        elif 'structural_damage' in blast_data.get('damage_types', []):
            blast_analysis.peak_overpressure = 50.0  # kPa
        elif 'window_breakage' in blast_data.get('damage_types', []):
            blast_analysis.peak_overpressure = 7.0  # kPa
            
        result.blast_analysis = blast_analysis
        result.test_result = TestResult.POSITIVE
        
        if blast_analysis.estimated_charge_weight:
            result.interpretation = f"Blast analysis: Estimated {blast_analysis.estimated_charge_weight:.1f} kg TNT equivalent"
        else:
            result.interpretation = f"Blast pattern: {blast_analysis.blast_pattern.value}"
            
        result.quality_score = 0.85
        
        return result
    
    def _analyze_device_construction(self, result: ExplosivesResult, 
                                   evidence: ChemicalEvidence, 
                                   parameters: Dict[str, Any]) -> ExplosivesResult:
        """Analyze explosive device construction"""
        
        device_data = parameters.get('device_data', {
            'device_type': 'pipe bomb',
            'container_material': 'steel pipe',
            'container_dimensions': (0.2, 0.05, 0.05),  # length, diameter, wall_thickness
            'initiation_system': 'electrical',
            'timing_mechanism': 'digital timer',
            'power_source': '9V battery',
            'fragmentation_materials': ['steel pipe', 'end caps', 'nuts and bolts']
        })
        
        # Create device construction analysis
        device = DeviceConstruction(
            device_type=device_data.get('device_type', 'unknown'),
            container_material=device_data.get('container_material', ''),
            container_dimensions=device_data.get('container_dimensions'),
            initiation_system=device_data.get('initiation_system', ''),
            timing_mechanism=device_data.get('timing_mechanism', ''),
            power_source=device_data.get('power_source', ''),
            fragmentation_materials=device_data.get('fragmentation_materials', [])
        )
        
        # Assess sophistication level
        sophistication_indicators = 0
        if device.timing_mechanism and 'digital' in device.timing_mechanism:
            sophistication_indicators += 1
        if device.initiation_system == 'electrical':
            sophistication_indicators += 1
        if 'shaped charge' in device.device_type.lower():
            sophistication_indicators += 2
        if 'military' in device_data.get('components', []):
            sophistication_indicators += 2
            
        if sophistication_indicators >= 3:
            device.sophistication_level = 'professional'
        elif sophistication_indicators >= 1:
            device.sophistication_level = 'intermediate'
        else:
            device.sophistication_level = 'amateur'
            
        # Identify signature characteristics
        device.signature_characteristics = self._identify_device_signatures(device_data)
        
        result.device_construction = device
        result.test_result = TestResult.POSITIVE
        result.interpretation = f"Device analysis: {device.device_type} with {device.sophistication_level} construction"
        result.quality_score = 0.88
        
        return result
    
    def _analyze_incendiary_device(self, result: ExplosivesResult, 
                                 evidence: ChemicalEvidence, 
                                 parameters: Dict[str, Any]) -> ExplosivesResult:
        """Analyze incendiary device or accelerant"""
        
        incendiary_data = parameters.get('incendiary_data', {
            'accelerant_type': 'gasoline',
            'ignition_method': 'electrical',
            'container_type': 'glass bottle',
            'wick_material': 'cloth'
        })
        
        # Identify incendiary type
        accelerant = incendiary_data.get('accelerant_type', '')
        if 'gasoline' in accelerant.lower():
            incendiary_type = IncendiaryType.PETROLEUM_BASED
        elif 'alcohol' in accelerant.lower():
            incendiary_type = IncendiaryType.ALCOHOL_BASED
        elif 'thermite' in accelerant.lower():
            incendiary_type = IncendiaryType.THERMITE
        else:
            incendiary_type = IncendiaryType.UNKNOWN_ACCELERANT
            
        # Create device construction for incendiary
        device = DeviceConstruction(
            device_type="incendiary device",
            container_material=incendiary_data.get('container_type', ''),
            initiation_system=incendiary_data.get('ignition_method', ''),
            sophistication_level='amateur'  # Most incendiary devices are simple
        )
        
        result.device_construction = device
        result.explosive_type = ExplosiveType.INCENDIARY
        result.test_result = TestResult.POSITIVE
        result.interpretation = f"Incendiary device: {incendiary_type.value} accelerant with {device.initiation_system} ignition"
        result.quality_score = 0.82
        
        return result
    
    def _perform_explosives_comparison(self, comparison: ComparisonAnalysis,
                                     results_1: List[ExplosivesResult],
                                     results_2: List[ExplosivesResult]) -> ComparisonAnalysis:
        """Perform explosives evidence comparison"""
        
        # Get best results for comparison
        best_result_1 = max(results_1, key=lambda r: r.quality_score)
        best_result_2 = max(results_2, key=lambda r: r.quality_score)
        
        similarities = []
        differences = []
        
        # Compare explosive types
        if best_result_1.explosive_type == best_result_2.explosive_type:
            similarities.append(f"Same explosive type: {best_result_1.explosive_type.value}")
        else:
            differences.append(f"Different explosive types: {best_result_1.explosive_type.value} vs {best_result_2.explosive_type.value}")
            
        # Compare compositions
        if best_result_1.composition and best_result_2.composition:
            comp_1 = best_result_1.composition
            comp_2 = best_result_2.composition
            
            if comp_1.primary_compound == comp_2.primary_compound:
                similarities.append(f"Same primary compound: {comp_1.primary_compound}")
                
                # Compare concentrations
                conc_diff = abs(comp_1.concentration - comp_2.concentration)
                if conc_diff <= 5.0:  # Within 5%
                    similarities.append("Similar concentrations")
                else:
                    differences.append("Different concentrations")
            else:
                differences.append("Different primary compounds")
                
        # Compare device construction
        if best_result_1.device_construction and best_result_2.device_construction:
            dev_1 = best_result_1.device_construction
            dev_2 = best_result_2.device_construction
            
            if dev_1.device_type == dev_2.device_type:
                similarities.append(f"Same device type: {dev_1.device_type}")
                
            if dev_1.initiation_system == dev_2.initiation_system:
                similarities.append(f"Same initiation system: {dev_1.initiation_system}")
            else:
                differences.append("Different initiation systems")
                
            if dev_1.sophistication_level == dev_2.sophistication_level:
                similarities.append(f"Same sophistication level: {dev_1.sophistication_level}")
            else:
                differences.append("Different sophistication levels")
                
        # Compare signature characteristics
        if (best_result_1.device_construction and best_result_2.device_construction and
            best_result_1.device_construction.signature_characteristics and
            best_result_2.device_construction.signature_characteristics):
            
            sigs_1 = set(best_result_1.device_construction.signature_characteristics)
            sigs_2 = set(best_result_2.device_construction.signature_characteristics)
            
            common_sigs = sigs_1 & sigs_2
            if common_sigs:
                similarities.append(f"Common signatures: {', '.join(common_sigs)}")
                
        # Compare residue patterns
        residues_1 = set(r.residue_type for r in best_result_1.explosive_residues)
        residues_2 = set(r.residue_type for r in best_result_2.explosive_residues)
        
        common_residues = residues_1 & residues_2
        if common_residues:
            similarities.append(f"Common residues: {', '.join(common_residues)}")
            
        different_residues = (residues_1 | residues_2) - common_residues
        if different_residues:
            differences.append("Different residue patterns detected")
            
        # Determine comparison result
        comparison.similarities_identified = similarities
        comparison.differences_identified = differences
        
        if len(similarities) >= 3 and len(differences) <= 1:
            comparison.comparison_result = "consistent"
            comparison.examiner_conclusion = "Evidence shows strong consistency suggesting common source"
        elif len(similarities) >= 2 and len(differences) <= 2:
            comparison.comparison_result = "similar"
            comparison.examiner_conclusion = "Evidence shows similarities but some differences noted"
        elif len(differences) > len(similarities):
            comparison.comparison_result = "inconsistent"
            comparison.examiner_conclusion = "Evidence shows significant differences suggesting different sources"
        else:
            comparison.comparison_result = "inconclusive"
            comparison.examiner_conclusion = "Insufficient distinctive characteristics for definitive comparison"
            
        return comparison
    
    # Helper methods
    def _identify_explosive_type(self, compound: str) -> ExplosiveType:
        """Identify explosive type from compound"""
        
        compound_lower = compound.lower()
        
        if compound_lower in ['tnt', 'rdx', 'petn', 'c-4', 'semtex']:
            return ExplosiveType.HIGH_EXPLOSIVE
        elif compound_lower in ['black powder', 'smokeless powder', 'flash powder']:
            return ExplosiveType.LOW_EXPLOSIVE
        elif compound_lower in ['lead azide', 'mercury fulminate']:
            return ExplosiveType.PRIMARY_EXPLOSIVE
        elif compound_lower in ['anfo', 'ammonium nitrate', 'fuel oil']:
            return ExplosiveType.IMPROVISED_EXPLOSIVE
        elif 'thermite' in compound_lower:
            return ExplosiveType.INCENDIARY
        else:
            return ExplosiveType.UNKNOWN
    
    def _classify_explosive(self, compound: str) -> ExplosiveClass:
        """Classify explosive by ATF standards"""
        
        explosive_type = self._identify_explosive_type(compound)
        
        if explosive_type in [ExplosiveType.HIGH_EXPLOSIVE, ExplosiveType.PRIMARY_EXPLOSIVE]:
            return ExplosiveClass.CLASS_A
        elif explosive_type == ExplosiveType.LOW_EXPLOSIVE:
            return ExplosiveClass.CLASS_B
        elif explosive_type == ExplosiveType.INCENDIARY:
            return ExplosiveClass.CLASS_C
        else:
            return ExplosiveClass.UNKNOWN
    
    def _determine_composition(self, residues: List[ExplosiveResidue]) -> ExplosiveComposition:
        """Determine explosive composition from residues"""
        
        if not residues:
            return ExplosiveComposition(primary_compound="unknown", concentration=0.0)
            
        # Find primary compound (highest concentration)
        primary_residue = max(residues, key=lambda r: r.concentration)
        
        # Calculate relative concentrations
        total_concentration = sum(r.concentration for r in residues)
        primary_percentage = (primary_residue.concentration / total_concentration) * 100
        
        # Secondary compounds
        secondary_compounds = []
        for residue in residues:
            if residue != primary_residue:
                percentage = (residue.concentration / total_concentration) * 100
                secondary_compounds.append((residue.residue_type, percentage))
                
        return ExplosiveComposition(
            primary_compound=primary_residue.residue_type,
            concentration=primary_percentage,
            secondary_compounds=secondary_compounds
        )
    
    def _assess_safety_hazard(self, explosive_type: ExplosiveType, 
                            composition: ExplosiveComposition) -> str:
        """Assess safety hazard level"""
        
        if explosive_type == ExplosiveType.HIGH_EXPLOSIVE:
            return "EXTREME - Handle with explosive ordnance disposal protocols"
        elif explosive_type == ExplosiveType.PRIMARY_EXPLOSIVE:
            return "EXTREME - Highly sensitive to shock and friction"
        elif explosive_type == ExplosiveType.LOW_EXPLOSIVE:
            return "HIGH - Fire and explosion hazard"
        elif explosive_type == ExplosiveType.INCENDIARY:
            return "MODERATE - Fire hazard, toxic fumes possible"
        else:
            return "UNKNOWN - Treat as high hazard until identified"
    
    def _recommend_disposal(self, explosive_type: ExplosiveType) -> str:
        """Recommend disposal method"""
        
        if explosive_type == ExplosiveType.HIGH_EXPLOSIVE:
            return "Contact EOD for controlled detonation"
        elif explosive_type == ExplosiveType.PRIMARY_EXPLOSIVE:
            return "Immediate EOD response required"
        elif explosive_type == ExplosiveType.LOW_EXPLOSIVE:
            return "Burn in approved facility or EOD disposal"
        elif explosive_type == ExplosiveType.INCENDIARY:
            return "Neutralize accelerant, dispose per hazmat protocols"
        else:
            return "Contact EOD for assessment and disposal"
    
    def _identify_device_signatures(self, device_data: Dict[str, Any]) -> List[str]:
        """Identify unique device construction signatures"""
        
        signatures = []
        
        # Check for specific construction techniques
        if 'pipe threading' in device_data.get('construction_details', []):
            signatures.append("threaded pipe construction")
            
        if 'soldering' in device_data.get('assembly_methods', []):
            signatures.append("soldered electrical connections")
            
        if 'electrical tape' in device_data.get('materials', []):
            signatures.append("electrical tape wrapping pattern")
            
        # Check for component sources
        if 'radio shack' in device_data.get('component_sources', []):
            signatures.append("Radio Shack electronic components")
            
        # Check for unique modifications
        if device_data.get('custom_modifications'):
            signatures.extend(device_data['custom_modifications'])
            
        return signatures
    
    def _load_explosives_databases(self):
        """Load explosives reference databases"""
        
        # Explosive compounds database
        self.explosive_compounds = {
            'TNT': {
                'molecular_formula': 'C7H5N3O6',
                'detonation_velocity': 6900,
                'density': 1.654,
                'classification': 'high_explosive'
            },
            'RDX': {
                'molecular_formula': 'C3H6N6O6',
                'detonation_velocity': 8750,
                'density': 1.82,
                'classification': 'high_explosive'
            },
            'PETN': {
                'molecular_formula': 'C5H8N4O12',
                'detonation_velocity': 8300,
                'density': 1.77,
                'classification': 'high_explosive'
            },
            'C-4': {
                'primary_compound': 'RDX',
                'concentration': 91.0,
                'plasticizer': 'polyisobutylene',
                'classification': 'plastic_explosive'
            }
        }
        
        # Blast signature patterns
        self.blast_signatures = {
            'pipe_bomb': {
                'fragmentation_pattern': 'cylindrical',
                'crater_depth_ratio': 0.15,
                'typical_charge_weight': 0.1
            },
            'vehicle_bomb': {
                'fragmentation_pattern': 'hemispherical',
                'crater_depth_ratio': 0.25,
                'typical_charge_weight': 50.0
            }
        }


def main():
    """Demonstration of explosives analysis system"""
    
    print("=== Explosives Analysis System ===\n")
    
    # Initialize explosives analyzer
    explosives_analyzer = ExplosivesAnalyzer()
    
    # Example explosive evidence (post-blast residue)
    blast_residue = ChemicalEvidence(
        evidence_id="EXP_001",
        case_number="CASE_2025_003",
        evidence_description="Post-blast residue from crater",
        evidence_type=EvidenceType.EXPLOSIVE_RESIDUE,
        collection_date=datetime.now(),
        collection_location="Blast scene - downtown",
        collector="Bomb Squad Technician",
        physical_description="Black residue on concrete fragments",
        quantity="5 swabs",
        sample_weight=0.5
    )
    
    # Register evidence
    success = explosives_analyzer.register_evidence(blast_residue)
    print(f"Evidence registered: {success}")
    
    # Perform explosives analyses
    print("\nPerforming explosives analysis...")
    
    # Residue analysis
    residue_result = explosives_analyzer.analyze_evidence(
        "EXP_001", AnalysisMethod.GC_MS,
        {
            "analysis_type": "residue_analysis",
            "detected_residues": [
                {
                    "type": "TNT",
                    "concentration": 25.3,
                    "location": "blast crater",
                    "collection_method": "swab",
                    "molecular_formula": "C7H5N3O6"
                },
                {
                    "type": "RDX",
                    "concentration": 12.7,
                    "location": "metal fragment",
                    "collection_method": "solvent wash"
                }
            ]
        }
    )
    print(f"Residue analysis: {residue_result.interpretation}")
    
    # Blast scene analysis
    blast_result = explosives_analyzer.analyze_evidence(
        "EXP_001", AnalysisMethod.VISUAL_EXAMINATION,
        {
            "analysis_type": "blast_scene",
            "blast_data": {
                "crater_diameter": 2.8,
                "crater_depth": 0.6,
                "blast_radius": 12.0,
                "structural_damage": ["windows broken", "concrete spalled", "vehicle damaged"],
                "fragmentation_pattern": "radial with upward projection"
            }
        }
    )
    print(f"Blast analysis: {blast_result.interpretation}")
    
    # Display detailed results
    if blast_result.blast_analysis:
        blast = blast_result.blast_analysis
        print(f"\nBlast Analysis Details:")
        print(f"Estimated charge weight: {blast.estimated_charge_weight:.1f} kg TNT equivalent")
        print(f"Blast pattern: {blast.blast_pattern.value}")
        print(f"Crater dimensions: {blast.crater_diameter:.1f}m diameter, {blast.crater_depth:.1f}m depth")
    
    if residue_result.composition:
        comp = residue_result.composition
        print(f"\nExplosive Composition:")
        print(f"Primary compound: {comp.primary_compound} ({comp.concentration:.1f}%)")
        if comp.secondary_compounds:
            for compound, percentage in comp.secondary_compounds:
                print(f"Secondary: {compound} ({percentage:.1f}%)")
    
    print(f"\nExplosives analysis system demonstration completed")


if __name__ == "__main__":
    main()