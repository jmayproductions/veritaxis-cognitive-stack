"""
Toxicology Analysis Module
Comprehensive forensic toxicology analysis for post-mortem and ante-mortem specimens.

This module provides specialized analysis for:
- Blood alcohol concentration (BAC) analysis
- Drug screening and confirmation in biological matrices
- Postmortem toxicology interpretation
- Therapeutic vs. toxic vs. lethal levels
- Metabolite identification and interpretation
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from enum import Enum

from .core_framework import (
    ChemistryAnalyzer, ChemicalEvidence, AnalyticalResult, ComparisonAnalysis,
    AnalysisMethod, TestResult, EvidenceType
)


class SpecimenType(Enum):
    """Types of toxicology specimens"""
    BLOOD = "blood"
    URINE = "urine"
    VITREOUS_HUMOR = "vitreous_humor"
    LIVER = "liver"
    BRAIN = "brain"
    STOMACH_CONTENTS = "stomach_contents"
    BILE = "bile"
    HAIR = "hair"
    SALIVA = "saliva"
    BREATH = "breath"
    OTHER_TISSUE = "other_tissue"


class ToxicologyTest(Enum):
    """Types of toxicology tests"""
    ALCOHOL_ANALYSIS = "alcohol_analysis"
    DRUG_SCREENING = "drug_screening"
    DRUG_CONFIRMATION = "drug_confirmation"
    CARBON_MONOXIDE = "carbon_monoxide"
    CYANIDE = "cyanide"
    METALS_SCREENING = "metals_screening"
    VOLATILES_ANALYSIS = "volatiles_analysis"
    THERAPEUTIC_DRUG_MONITORING = "therapeutic_drug_monitoring"


class InterpretationLevel(Enum):
    """Toxicological interpretation levels"""
    NOT_DETECTED = "not_detected"
    TRACE = "trace"
    THERAPEUTIC = "therapeutic"
    TOXIC = "toxic"
    POTENTIALLY_LETHAL = "potentially_lethal"
    LETHAL = "lethal"
    UNKNOWN = "unknown"


class CauseOfDeath(Enum):
    """Potential causes of death from toxicology"""
    ALCOHOL_POISONING = "alcohol_poisoning"
    DRUG_OVERDOSE = "drug_overdose"
    CARBON_MONOXIDE_POISONING = "carbon_monoxide_poisoning"
    CYANIDE_POISONING = "cyanide_poisoning"
    COMBINED_DRUG_TOXICITY = "combined_drug_toxicity"
    UNDETERMINED = "undetermined"
    NOT_TOXICOLOGICAL = "not_toxicological"


@dataclass
class ToxicologySpecimen:
    """Toxicology specimen information"""
    specimen_id: str
    specimen_type: SpecimenType
    collection_date: datetime
    collection_time: Optional[datetime] = None
    volume_weight: Optional[float] = None
    storage_temperature: str = "refrigerated"
    preservative: Optional[str] = None
    decomposition_level: str = "none"
    
    # Collection circumstances
    postmortem_interval: Optional[timedelta] = None
    circumstances: str = ""
    medications_reported: List[str] = field(default_factory=list)
    
    # Quality indicators
    hemolysis: bool = False
    contamination: bool = False
    clotted: bool = False


@dataclass
class DrugConcentration:
    """Drug concentration with interpretation"""
    substance_name: str
    concentration: float
    unit: str = "mg/L"
    metabolites: List[Tuple[str, float]] = field(default_factory=list)
    
    # Interpretation
    interpretation_level: InterpretationLevel = InterpretationLevel.UNKNOWN
    therapeutic_range: Optional[Tuple[float, float]] = None
    toxic_level: Optional[float] = None
    lethal_level: Optional[float] = None
    
    # Method information
    detection_method: AnalysisMethod = AnalysisMethod.GC_MS
    limit_of_detection: Optional[float] = None
    limit_of_quantitation: Optional[float] = None


@dataclass
class AlcoholAnalysis:
    """Alcohol analysis results"""
    ethanol_concentration: Optional[float] = None  # g/100mL
    methanol_concentration: Optional[float] = None
    isopropanol_concentration: Optional[float] = None
    acetone_concentration: Optional[float] = None
    
    # Interpretation
    impairment_level: str = ""
    legal_limit_exceeded: bool = False
    postmortem_redistribution: bool = False
    
    # Supporting analysis
    vitreous_ethanol: Optional[float] = None
    urine_ethanol: Optional[float] = None
    blood_urine_ratio: Optional[float] = None


@dataclass
class ToxicologyInterpretation:
    """Comprehensive toxicology interpretation"""
    primary_findings: List[str] = field(default_factory=list)
    secondary_findings: List[str] = field(default_factory=list)
    drug_interactions: List[str] = field(default_factory=list)
    
    # Cause of death assessment
    potential_cause_of_death: CauseOfDeath = CauseOfDeath.UNDETERMINED
    contributing_factors: List[str] = field(default_factory=list)
    
    # Interpretation confidence
    interpretation_confidence: str = "moderate"
    limitations: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class ToxicologyResult(AnalyticalResult):
    """Specialized toxicology analysis results"""
    specimen_info: Optional[ToxicologySpecimen] = None
    alcohol_analysis: Optional[AlcoholAnalysis] = None
    drug_concentrations: List[DrugConcentration] = field(default_factory=list)
    toxicology_interpretation: Optional[ToxicologyInterpretation] = None
    
    # Special analyses
    carbon_monoxide_saturation: Optional[float] = None
    cyanide_concentration: Optional[float] = None
    metals_detected: Dict[str, float] = field(default_factory=dict)
    volatiles_detected: List[str] = field(default_factory=list)


class ToxicologyAnalyzer(ChemistryAnalyzer):
    """
    Specialized analyzer for forensic toxicology
    """
    
    def __init__(self):
        super().__init__("ToxicologyAnalyzer")
        
        # Toxicology reference databases
        self.therapeutic_ranges: Dict[str, Dict[str, float]] = {}
        self.toxic_levels: Dict[str, Dict[str, float]] = {}
        self.lethal_levels: Dict[str, Dict[str, float]] = {}
        self.drug_metabolites: Dict[str, List[str]] = {}
        self.drug_interactions: Dict[str, List[str]] = {}
        
        # Method-specific parameters
        self.detection_limits: Dict[str, Dict[str, float]] = {}
        self.matrix_effects: Dict[str, Dict[str, float]] = {}
        
        # Load reference data
        self._load_toxicology_databases()
        
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> ToxicologyResult:
        """
        Perform toxicology analysis
        
        Args:
            evidence_id: Evidence to analyze
            method: Analysis method
            parameters: Method parameters
            
        Returns:
            ToxicologyResult: Complete toxicology analysis
        """
        if evidence_id not in self.evidence_database:
            raise ValueError(f"Evidence {evidence_id} not found")
            
        evidence = self.evidence_database[evidence_id]
        
        # Create toxicology result
        result = ToxicologyResult(
            evidence_id=evidence_id,
            analysis_method=method,
            analyst="Toxicology Analysis System",
            instrument_id=parameters.get('instrument', 'Unknown'),
            analysis_parameters=parameters
        )
        
        # Extract specimen information
        result.specimen_info = self._extract_specimen_info(evidence, parameters)
        
        # Perform analysis based on method and test type
        test_type = parameters.get('test_type', ToxicologyTest.DRUG_SCREENING)
        
        if test_type == ToxicologyTest.ALCOHOL_ANALYSIS:
            result = self._perform_alcohol_analysis(result, evidence, parameters)
        elif test_type == ToxicologyTest.DRUG_SCREENING:
            result = self._perform_drug_screening(result, evidence, parameters)
        elif test_type == ToxicologyTest.DRUG_CONFIRMATION:
            result = self._perform_drug_confirmation(result, evidence, parameters)
        elif test_type == ToxicologyTest.CARBON_MONOXIDE:
            result = self._perform_carbon_monoxide_analysis(result, evidence, parameters)
        elif test_type == ToxicologyTest.CYANIDE:
            result = self._perform_cyanide_analysis(result, evidence, parameters)
        elif test_type == ToxicologyTest.METALS_SCREENING:
            result = self._perform_metals_screening(result, evidence, parameters)
        elif test_type == ToxicologyTest.VOLATILES_ANALYSIS:
            result = self._perform_volatiles_analysis(result, evidence, parameters)
        else:
            result.interpretation = f"Test type {test_type.value} not implemented"
            result.test_result = TestResult.INCONCLUSIVE
            
        # Perform toxicological interpretation
        if result.drug_concentrations or result.alcohol_analysis:
            result.toxicology_interpretation = self._perform_toxicological_interpretation(result)
            
        # Store result
        self.results_database[result.result_id] = result
        
        # Update sample consumption
        sample_consumed = parameters.get('sample_volume', 1.0)  # mL
        self.update_sample_consumption(evidence_id, method, sample_consumed)
        
        return result
    
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """
        Compare two toxicology specimens
        
        Args:
            evidence_1_id: First specimen
            evidence_2_id: Second specimen
            methods: Comparison methods
            
        Returns:
            ComparisonAnalysis: Detailed comparison
        """
        comparison = ComparisonAnalysis(
            evidence_1_id=evidence_1_id,
            evidence_2_id=evidence_2_id,
            analyst="Toxicology Comparison System",
            methods_used=methods
        )
        
        # Get analysis results for both specimens
        results_1 = [r for r in self.results_database.values() if r.evidence_id == evidence_1_id]
        results_2 = [r for r in self.results_database.values() if r.evidence_id == evidence_2_id]
        
        if not results_1 or not results_2:
            comparison.comparison_result = "inconclusive"
            comparison.examiner_conclusion = "Insufficient analysis data for comparison"
            return comparison
            
        # Perform detailed comparison
        comparison = self._perform_toxicology_comparison(comparison, results_1, results_2)
        
        # Store comparison
        self.comparison_database[comparison.comparison_id] = comparison
        
        return comparison
    
    def _extract_specimen_info(self, evidence: ChemicalEvidence, 
                             parameters: Dict[str, Any]) -> ToxicologySpecimen:
        """Extract specimen information from evidence and parameters"""
        
        specimen = ToxicologySpecimen(
            specimen_id=evidence.evidence_id,
            specimen_type=SpecimenType(parameters.get('specimen_type', 'blood')),
            collection_date=evidence.collection_date,
            volume_weight=evidence.sample_volume or evidence.sample_weight,
            circumstances=parameters.get('circumstances', ''),
            medications_reported=parameters.get('medications', [])
        )
        
        # Extract postmortem interval if available
        if 'postmortem_interval_hours' in parameters:
            specimen.postmortem_interval = timedelta(hours=parameters['postmortem_interval_hours'])
            
        # Quality indicators
        specimen.hemolysis = parameters.get('hemolysis', False)
        specimen.contamination = parameters.get('contamination', False)
        specimen.clotted = parameters.get('clotted', False)
        
        return specimen
    
    def _perform_alcohol_analysis(self, result: ToxicologyResult, 
                                evidence: ChemicalEvidence, 
                                parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform alcohol analysis"""
        
        # Simulate alcohol analysis results
        alcohol_data = parameters.get('alcohol_data', {})
        
        alcohol_analysis = AlcoholAnalysis(
            ethanol_concentration=alcohol_data.get('ethanol', 0.15),  # g/100mL
            methanol_concentration=alcohol_data.get('methanol', 0.0),
            isopropanol_concentration=alcohol_data.get('isopropanol', 0.0),
            acetone_concentration=alcohol_data.get('acetone', 0.0)
        )
        
        # Interpret alcohol levels
        ethanol = alcohol_analysis.ethanol_concentration or 0.0
        
        if ethanol >= 0.40:
            alcohol_analysis.impairment_level = "potentially lethal"
        elif ethanol >= 0.30:
            alcohol_analysis.impairment_level = "severe intoxication"
        elif ethanol >= 0.15:
            alcohol_analysis.impairment_level = "moderate to severe intoxication"
        elif ethanol >= 0.08:
            alcohol_analysis.impairment_level = "legally intoxicated"
            alcohol_analysis.legal_limit_exceeded = True
        elif ethanol >= 0.05:
            alcohol_analysis.impairment_level = "mild impairment"
        else:
            alcohol_analysis.impairment_level = "minimal or no impairment"
            
        # Check for postmortem redistribution
        if (result.specimen_info and result.specimen_info.postmortem_interval and
            result.specimen_info.postmortem_interval.total_seconds() > 24 * 3600):
            alcohol_analysis.postmortem_redistribution = True
            
        result.alcohol_analysis = alcohol_analysis
        result.test_result = TestResult.POSITIVE if ethanol > 0.01 else TestResult.NEGATIVE
        result.interpretation = f"Ethanol concentration: {ethanol:.3f} g/100mL - {alcohol_analysis.impairment_level}"
        result.quality_score = 0.95
        
        return result
    
    def _perform_drug_screening(self, result: ToxicologyResult, 
                              evidence: ChemicalEvidence, 
                              parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform immunoassay drug screening"""
        
        # Simulate immunoassay screening results
        screening_results = parameters.get('screening_results', {
            'amphetamines': True,
            'cocaine': True,
            'opiates': False,
            'cannabinoids': True,
            'benzodiazepines': False,
            'barbiturates': False
        })
        
        positive_screens = [drug for drug, positive in screening_results.items() if positive]
        
        if positive_screens:
            result.test_result = TestResult.PRESUMPTIVE_POSITIVE
            result.interpretation = f"Presumptive positive for: {', '.join(positive_screens)}. Confirmation testing recommended."
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "All drug classes screened negative"
            
        # Store screening data
        result.processed_data['immunoassay_screening'] = screening_results
        result.quality_score = 0.75  # Screening has moderate reliability
        
        return result
    
    def _perform_drug_confirmation(self, result: ToxicologyResult, 
                                 evidence: ChemicalEvidence, 
                                 parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform confirmatory drug analysis using GC-MS or LC-MS"""
        
        # Simulate confirmation analysis
        confirmed_drugs = parameters.get('confirmed_drugs', [
            {
                'name': 'methamphetamine',
                'concentration': 0.25,
                'unit': 'mg/L',
                'metabolites': [('amphetamine', 0.08)]
            },
            {
                'name': 'benzoylecgonine',
                'concentration': 0.15,
                'unit': 'mg/L',
                'metabolites': []
            }
        ])
        
        for drug_data in confirmed_drugs:
            concentration = DrugConcentration(
                substance_name=drug_data['name'],
                concentration=drug_data['concentration'],
                unit=drug_data.get('unit', 'mg/L'),
                metabolites=drug_data.get('metabolites', []),
                detection_method=result.analysis_method,
                limit_of_detection=0.01,
                limit_of_quantitation=0.05
            )
            
            # Interpret concentration level
            concentration.interpretation_level = self._interpret_drug_concentration(
                drug_data['name'], drug_data['concentration'], result.specimen_info.specimen_type
            )
            
            # Add reference levels
            if drug_data['name'] in self.therapeutic_ranges:
                ref_data = self.therapeutic_ranges[drug_data['name']]
                concentration.therapeutic_range = (ref_data.get('min', 0), ref_data.get('max', 0))
                concentration.toxic_level = self.toxic_levels.get(drug_data['name'], {}).get('level')
                concentration.lethal_level = self.lethal_levels.get(drug_data['name'], {}).get('level')
            
            result.drug_concentrations.append(concentration)
            
        if result.drug_concentrations:
            result.test_result = TestResult.POSITIVE
            drug_names = [dc.substance_name for dc in result.drug_concentrations]
            result.interpretation = f"Confirmed presence of: {', '.join(drug_names)}"
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "No drugs confirmed by instrumental analysis"
            
        result.quality_score = 0.95  # Confirmation has high reliability
        
        return result
    
    def _perform_carbon_monoxide_analysis(self, result: ToxicologyResult, 
                                        evidence: ChemicalEvidence, 
                                        parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform carbon monoxide analysis"""
        
        co_saturation = parameters.get('co_saturation', 5.0)  # %COHb
        result.carbon_monoxide_saturation = co_saturation
        
        # Interpret CO levels
        if co_saturation >= 50.0:
            interpretation = "lethal level"
            result.test_result = TestResult.POSITIVE
        elif co_saturation >= 30.0:
            interpretation = "severe poisoning"
            result.test_result = TestResult.POSITIVE
        elif co_saturation >= 10.0:
            interpretation = "mild to moderate poisoning"
            result.test_result = TestResult.POSITIVE
        elif co_saturation >= 3.0:
            interpretation = "elevated (possible exposure)"
            result.test_result = TestResult.PRESUMPTIVE_POSITIVE
        else:
            interpretation = "normal range"
            result.test_result = TestResult.NEGATIVE
            
        result.interpretation = f"Carbon monoxide saturation: {co_saturation:.1f}% - {interpretation}"
        result.quality_score = 0.90
        
        return result
    
    def _perform_cyanide_analysis(self, result: ToxicologyResult, 
                                evidence: ChemicalEvidence, 
                                parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform cyanide analysis"""
        
        cyanide_conc = parameters.get('cyanide_concentration', 0.0)  # mg/L
        result.cyanide_concentration = cyanide_conc
        
        # Interpret cyanide levels
        if cyanide_conc >= 3.0:
            interpretation = "lethal level"
            result.test_result = TestResult.POSITIVE
        elif cyanide_conc >= 1.0:
            interpretation = "toxic level"
            result.test_result = TestResult.POSITIVE
        elif cyanide_conc >= 0.1:
            interpretation = "elevated"
            result.test_result = TestResult.PRESUMPTIVE_POSITIVE
        else:
            interpretation = "normal or not detected"
            result.test_result = TestResult.NEGATIVE
            
        result.interpretation = f"Cyanide concentration: {cyanide_conc:.2f} mg/L - {interpretation}"
        result.quality_score = 0.88
        
        return result
    
    def _perform_metals_screening(self, result: ToxicologyResult, 
                                evidence: ChemicalEvidence, 
                                parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform toxic metals screening"""
        
        metals_data = parameters.get('metals_data', {
            'lead': 0.05,      # mg/L
            'mercury': 0.002,
            'arsenic': 0.008,
            'cadmium': 0.001
        })
        
        result.metals_detected = metals_data
        
        # Check for toxic levels
        toxic_metals = []
        for metal, concentration in metals_data.items():
            toxic_level = self._get_toxic_metal_level(metal)
            if concentration > toxic_level:
                toxic_metals.append(f"{metal} ({concentration:.3f} mg/L)")
                
        if toxic_metals:
            result.test_result = TestResult.POSITIVE
            result.interpretation = f"Toxic levels detected: {', '.join(toxic_metals)}"
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "No toxic metal levels detected"
            
        result.quality_score = 0.85
        
        return result
    
    def _perform_volatiles_analysis(self, result: ToxicologyResult, 
                                  evidence: ChemicalEvidence, 
                                  parameters: Dict[str, Any]) -> ToxicologyResult:
        """Perform volatile compounds analysis"""
        
        volatiles = parameters.get('volatiles_detected', ['toluene', 'ethylbenzene'])
        result.volatiles_detected = volatiles
        
        if volatiles:
            result.test_result = TestResult.POSITIVE
            result.interpretation = f"Volatile compounds detected: {', '.join(volatiles)}"
        else:
            result.test_result = TestResult.NEGATIVE
            result.interpretation = "No volatile compounds detected"
            
        result.quality_score = 0.80
        
        return result
    
    def _perform_toxicological_interpretation(self, result: ToxicologyResult) -> ToxicologyInterpretation:
        """Perform comprehensive toxicological interpretation"""
        
        interpretation = ToxicologyInterpretation()
        
        # Analyze alcohol findings
        if result.alcohol_analysis and result.alcohol_analysis.ethanol_concentration:
            ethanol = result.alcohol_analysis.ethanol_concentration
            if ethanol >= 0.30:
                interpretation.primary_findings.append(f"Lethal ethanol concentration ({ethanol:.3f} g/100mL)")
                interpretation.potential_cause_of_death = CauseOfDeath.ALCOHOL_POISONING
            elif ethanol >= 0.15:
                interpretation.primary_findings.append(f"Significant ethanol intoxication ({ethanol:.3f} g/100mL)")
                interpretation.contributing_factors.append("ethanol intoxication")
                
        # Analyze drug findings
        lethal_drugs = []
        toxic_drugs = []
        
        for drug_conc in result.drug_concentrations:
            if drug_conc.interpretation_level == InterpretationLevel.LETHAL:
                lethal_drugs.append(drug_conc.substance_name)
            elif drug_conc.interpretation_level == InterpretationLevel.TOXIC:
                toxic_drugs.append(drug_conc.substance_name)
                
        if lethal_drugs:
            interpretation.primary_findings.append(f"Lethal drug concentrations: {', '.join(lethal_drugs)}")
            if len(lethal_drugs) == 1:
                interpretation.potential_cause_of_death = CauseOfDeath.DRUG_OVERDOSE
            else:
                interpretation.potential_cause_of_death = CauseOfDeath.COMBINED_DRUG_TOXICITY
                
        if toxic_drugs:
            interpretation.secondary_findings.append(f"Toxic drug concentrations: {', '.join(toxic_drugs)}")
            interpretation.contributing_factors.extend(toxic_drugs)
            
        # Check for drug interactions
        interpretation.drug_interactions = self._identify_drug_interactions(result.drug_concentrations)
        
        # Analyze special cases
        if result.carbon_monoxide_saturation and result.carbon_monoxide_saturation >= 30:
            interpretation.primary_findings.append(f"Lethal carbon monoxide saturation ({result.carbon_monoxide_saturation:.1f}%)")
            interpretation.potential_cause_of_death = CauseOfDeath.CARBON_MONOXIDE_POISONING
            
        if result.cyanide_concentration and result.cyanide_concentration >= 3.0:
            interpretation.primary_findings.append(f"Lethal cyanide concentration ({result.cyanide_concentration:.2f} mg/L)")
            interpretation.potential_cause_of_death = CauseOfDeath.CYANIDE_POISONING
            
        # Determine interpretation confidence
        if interpretation.primary_findings:
            interpretation.interpretation_confidence = "high"
        elif interpretation.secondary_findings:
            interpretation.interpretation_confidence = "moderate"
        else:
            interpretation.interpretation_confidence = "low"
            interpretation.potential_cause_of_death = CauseOfDeath.NOT_TOXICOLOGICAL
            
        # Add limitations
        if result.specimen_info and result.specimen_info.postmortem_redistribution:
            interpretation.limitations.append("Postmortem redistribution may affect interpretation")
            
        if result.specimen_info and result.specimen_info.decomposition_level != "none":
            interpretation.limitations.append("Decomposition may affect drug stability")
            
        return interpretation
    
    def _perform_toxicology_comparison(self, comparison: ComparisonAnalysis,
                                     results_1: List[ToxicologyResult],
                                     results_2: List[ToxicologyResult]) -> ComparisonAnalysis:
        """Perform toxicology specimen comparison"""
        
        # Get best results for comparison
        best_result_1 = max(results_1, key=lambda r: r.quality_score)
        best_result_2 = max(results_2, key=lambda r: r.quality_score)
        
        similarities = []
        differences = []
        
        # Compare alcohol levels
        if (best_result_1.alcohol_analysis and best_result_2.alcohol_analysis):
            ethanol_1 = best_result_1.alcohol_analysis.ethanol_concentration or 0
            ethanol_2 = best_result_2.alcohol_analysis.ethanol_concentration or 0
            
            ethanol_diff = abs(ethanol_1 - ethanol_2)
            if ethanol_diff <= 0.02:  # Within 0.02 g/100mL
                similarities.append(f"Similar ethanol levels ({ethanol_1:.3f} vs {ethanol_2:.3f} g/100mL)")
            else:
                differences.append(f"Different ethanol levels ({ethanol_1:.3f} vs {ethanol_2:.3f} g/100mL)")
                
        # Compare drug profiles
        drugs_1 = set(dc.substance_name for dc in best_result_1.drug_concentrations)
        drugs_2 = set(dc.substance_name for dc in best_result_2.drug_concentrations)
        
        common_drugs = drugs_1 & drugs_2
        unique_drugs = (drugs_1 | drugs_2) - common_drugs
        
        if common_drugs:
            similarities.append(f"Common drugs detected: {', '.join(common_drugs)}")
            
        if unique_drugs:
            differences.append(f"Different drugs detected in specimens")
            
        # Compare drug concentrations for common drugs
        for drug in common_drugs:
            conc_1 = next((dc.concentration for dc in best_result_1.drug_concentrations if dc.substance_name == drug), 0)
            conc_2 = next((dc.concentration for dc in best_result_2.drug_concentrations if dc.substance_name == drug), 0)
            
            if abs(conc_1 - conc_2) / max(conc_1, conc_2, 0.001) <= 0.3:  # Within 30%
                similarities.append(f"Similar {drug} concentrations")
            else:
                differences.append(f"Different {drug} concentrations")
                
        # Determine comparison result
        comparison.similarities_identified = similarities
        comparison.differences_identified = differences
        
        if len(similarities) >= len(differences) and similarities:
            comparison.comparison_result = "consistent"
            comparison.examiner_conclusion = "Toxicology profiles are consistent"
        elif len(differences) > len(similarities):
            comparison.comparison_result = "inconsistent"
            comparison.examiner_conclusion = "Toxicology profiles show significant differences"
        else:
            comparison.comparison_result = "inconclusive"
            comparison.examiner_conclusion = "Unable to determine consistency of toxicology profiles"
            
        return comparison
    
    # Helper methods
    def _interpret_drug_concentration(self, drug_name: str, concentration: float, 
                                    specimen_type: SpecimenType) -> InterpretationLevel:
        """Interpret drug concentration level"""
        
        # Simplified interpretation logic
        if drug_name in self.lethal_levels:
            lethal_level = self.lethal_levels[drug_name].get('level', float('inf'))
            if concentration >= lethal_level:
                return InterpretationLevel.LETHAL
                
        if drug_name in self.toxic_levels:
            toxic_level = self.toxic_levels[drug_name].get('level', float('inf'))
            if concentration >= toxic_level:
                return InterpretationLevel.TOXIC
                
        if drug_name in self.therapeutic_ranges:
            therapeutic_max = self.therapeutic_ranges[drug_name].get('max', 0)
            if concentration <= therapeutic_max:
                return InterpretationLevel.THERAPEUTIC
            else:
                return InterpretationLevel.TOXIC
                
        # Default interpretation
        if concentration > 0.1:
            return InterpretationLevel.TOXIC
        elif concentration > 0.01:
            return InterpretationLevel.THERAPEUTIC
        else:
            return InterpretationLevel.TRACE
    
    def _identify_drug_interactions(self, drug_concentrations: List[DrugConcentration]) -> List[str]:
        """Identify potential drug interactions"""
        
        interactions = []
        drug_names = [dc.substance_name for dc in drug_concentrations]
        
        # Check for known interactions
        for drug in drug_names:
            if drug in self.drug_interactions:
                for interacting_drug in self.drug_interactions[drug]:
                    if interacting_drug in drug_names:
                        interactions.append(f"{drug} + {interacting_drug}")
                        
        return list(set(interactions))  # Remove duplicates
    
    def _get_toxic_metal_level(self, metal: str) -> float:
        """Get toxic level for metal (mg/L)"""
        toxic_levels = {
            'lead': 0.10,
            'mercury': 0.020,
            'arsenic': 0.050,
            'cadmium': 0.005
        }
        return toxic_levels.get(metal, 0.001)
    
    def _load_toxicology_databases(self):
        """Load toxicology reference databases"""
        
        # Therapeutic ranges (mg/L)
        self.therapeutic_ranges = {
            'alprazolam': {'min': 0.01, 'max': 0.05},
            'diazepam': {'min': 0.1, 'max': 2.5},
            'morphine': {'min': 0.01, 'max': 0.08},
            'cocaine': {'min': 0.0, 'max': 0.0},  # No therapeutic use
            'methamphetamine': {'min': 0.0, 'max': 0.0}  # No therapeutic use
        }
        
        # Toxic levels (mg/L)
        self.toxic_levels = {
            'alprazolam': {'level': 0.1},
            'diazepam': {'level': 5.0},
            'morphine': {'level': 0.2},
            'cocaine': {'level': 1.0},
            'methamphetamine': {'level': 0.5}
        }
        
        # Lethal levels (mg/L)
        self.lethal_levels = {
            'alprazolam': {'level': 0.5},
            'diazepam': {'level': 20.0},
            'morphine': {'level': 1.0},
            'cocaine': {'level': 10.0},
            'methamphetamine': {'level': 5.0}
        }
        
        # Drug metabolites
        self.drug_metabolites = {
            'cocaine': ['benzoylecgonine', 'ecgonine methyl ester'],
            'methamphetamine': ['amphetamine'],
            'heroin': ['6-monoacetylmorphine', 'morphine'],
            'codeine': ['morphine', 'norcodeine']
        }
        
        # Drug interactions
        self.drug_interactions = {
            'alprazolam': ['ethanol', 'opiates'],
            'diazepam': ['ethanol', 'opiates'],
            'morphine': ['ethanol', 'benzodiazepines'],
            'cocaine': ['ethanol']  # Forms cocaethylene
        }


def main():
    """Demonstration of toxicology analysis system"""
    
    print("=== Toxicology Analysis System ===\n")
    
    # Initialize toxicology analyzer
    tox_analyzer = ToxicologyAnalyzer()
    
    # Example toxicology evidence (blood specimen)
    blood_specimen = ChemicalEvidence(
        evidence_id="TOX_001",
        case_number="CASE_2025_002",
        evidence_description="Postmortem blood specimen",
        evidence_type=EvidenceType.TOXICOLOGY_SAMPLE,
        collection_date=datetime.now(),
        collection_location="Medical Examiner's Office",
        collector="Medical Examiner",
        physical_description="Dark red blood in gray-top tube",
        quantity="10 mL",
        sample_volume=10.0
    )
    
    # Register evidence
    success = tox_analyzer.register_evidence(blood_specimen)
    print(f"Evidence registered: {success}")
    
    # Perform various toxicology analyses
    print("\nPerforming toxicology analysis...")
    
    # Alcohol analysis
    alcohol_result = tox_analyzer.analyze_evidence(
        "TOX_001", AnalysisMethod.GC_FID,
        {
            "test_type": ToxicologyTest.ALCOHOL_ANALYSIS,
            "specimen_type": "blood",
            "alcohol_data": {"ethanol": 0.22},
            "instrument": "Agilent 7890 GC-FID"
        }
    )
    print(f"Alcohol analysis: {alcohol_result.interpretation}")
    
    # Drug screening
    screening_result = tox_analyzer.analyze_evidence(
        "TOX_001", AnalysisMethod.LC_MS,
        {
            "test_type": ToxicologyTest.DRUG_SCREENING,
            "specimen_type": "blood",
            "screening_results": {
                "amphetamines": True,
                "cocaine": True,
                "opiates": False,
                "benzodiazepines": True
            }
        }
    )
    print(f"Drug screening: {screening_result.interpretation}")
    
    # Drug confirmation
    confirmation_result = tox_analyzer.analyze_evidence(
        "TOX_001", AnalysisMethod.GC_MS,
        {
            "test_type": ToxicologyTest.DRUG_CONFIRMATION,
            "specimen_type": "blood",
            "confirmed_drugs": [
                {
                    "name": "methamphetamine",
                    "concentration": 2.5,
                    "unit": "mg/L",
                    "metabolites": [("amphetamine", 0.8)]
                },
                {
                    "name": "alprazolam",
                    "concentration": 0.15,
                    "unit": "mg/L"
                }
            ]
        }
    )
    print(f"Drug confirmation: {confirmation_result.interpretation}")
    
    # Display toxicological interpretation
    if confirmation_result.toxicology_interpretation:
        interp = confirmation_result.toxicology_interpretation
        print(f"\nToxicological Interpretation:")
        print(f"Potential cause of death: {interp.potential_cause_of_death.value}")
        print(f"Primary findings: {interp.primary_findings}")
        print(f"Contributing factors: {interp.contributing_factors}")
        print(f"Confidence: {interp.interpretation_confidence}")
    
    print(f"\nToxicology analysis system demonstration completed")


if __name__ == "__main__":
    main()