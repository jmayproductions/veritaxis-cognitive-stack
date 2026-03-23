"""
Forensic Chemistry Laboratory - Core Framework
Comprehensive forensic chemistry analysis system following DEA and FBI protocols.

This module provides the foundational framework for all forensic chemistry analyses including:
- Evidence sample management and chain of custody
- Analytical method selection and validation
- Quality control and assurance protocols  
- Instrument calibration and maintenance
- Data analysis and interpretation
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union, Tuple
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod
import uuid

from ...base_module import BaseModule, ModuleCapability, ModuleStatus


class EvidenceType(Enum):
    """Types of forensic chemistry evidence"""
    CONTROLLED_SUBSTANCE = "controlled_substance"
    UNKNOWN_POWDER = "unknown_powder"
    UNKNOWN_LIQUID = "unknown_liquid"
    UNKNOWN_PLANT = "unknown_plant"
    FIRE_DEBRIS = "fire_debris"
    EXPLOSIVE_RESIDUE = "explosive_residue"
    PAINT_SAMPLE = "paint_sample"
    TOXICOLOGY_SAMPLE = "toxicology_sample"
    QUESTIONED_DOCUMENT = "questioned_document"
    TRACE_CHEMICAL = "trace_chemical"


class AnalysisMethod(Enum):
    """Analytical chemistry methods"""
    # Spectroscopy
    FTIR = "ftir_spectroscopy"
    UV_VIS = "uv_vis_spectroscopy"
    NMR = "nmr_spectroscopy"
    RAMAN = "raman_spectroscopy"
    
    # Chromatography  
    GC_MS = "gc_ms"
    LC_MS = "lc_ms"
    HPLC = "hplc"
    GC_FID = "gc_fid"
    
    # Mass Spectrometry
    MS_MS = "tandem_ms"
    TOF_MS = "tof_ms"
    MALDI_MS = "maldi_ms"
    
    # Microscopy
    PLM = "polarized_light_microscopy"
    SEM_EDS = "sem_eds"
    
    # Other methods
    XRD = "x_ray_diffraction"
    ICP_MS = "icp_ms"
    MICROCHEMICAL = "microchemical_tests"
    PRESUMPTIVE = "presumptive_tests"


class TestResult(Enum):
    """Test result classifications"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    PRESUMPTIVE_POSITIVE = "presumptive_positive"
    INCONCLUSIVE = "inconclusive"
    INSUFFICIENT_SAMPLE = "insufficient_sample"
    INTERFERENCE = "interference"


class QualityLevel(Enum):
    """Quality assessment levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    ADEQUATE = "adequate"
    POOR = "poor"
    UNACCEPTABLE = "unacceptable"


class ConclusionType(Enum):
    """Types of analytical conclusions"""
    IDENTIFICATION = "identification"
    CLASSIFICATION = "classification"
    COMPARISON = "comparison"
    QUANTITATION = "quantitation"
    EXCLUSION = "exclusion"
    NO_CONCLUSION = "no_conclusion"


@dataclass
class ChemicalEvidence:
    """Forensic chemistry evidence item"""
    evidence_id: str
    case_number: str
    evidence_description: str
    evidence_type: EvidenceType
    collection_date: datetime
    collection_location: str
    collector: str
    
    # Physical properties
    physical_description: str = ""
    quantity: str = ""
    packaging: str = ""
    condition: str = ""
    
    # Sample information
    sample_weight: Optional[float] = None
    sample_volume: Optional[float] = None
    sample_ph: Optional[float] = None
    sample_color: str = ""
    sample_odor: str = ""
    
    # Chain of custody
    chain_of_custody: List[Dict[str, Any]] = field(default_factory=list)
    storage_conditions: str = ""
    storage_location: str = ""
    
    # Analysis tracking
    samples_consumed: Dict[str, float] = field(default_factory=dict)
    remaining_quantity: Optional[float] = None
    
    # Metadata
    creation_date: datetime = field(default_factory=datetime.now)
    last_modified: datetime = field(default_factory=datetime.now)


@dataclass
class AnalyticalResult:
    """Individual analytical test result"""
    result_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_id: str = ""
    analysis_method: AnalysisMethod = AnalysisMethod.PRESUMPTIVE
    test_date: datetime = field(default_factory=datetime.now)
    analyst: str = ""
    
    # Test conditions
    instrument_id: str = ""
    method_reference: str = ""
    sample_preparation: str = ""
    analysis_parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Results
    test_result: TestResult = TestResult.INCONCLUSIVE
    quantitative_result: Optional[float] = None
    measurement_unit: str = ""
    detection_limit: Optional[float] = None
    
    # Data
    raw_data: Dict[str, Any] = field(default_factory=dict)
    processed_data: Dict[str, Any] = field(default_factory=dict)
    spectrum_data: Optional[bytes] = None
    chromatogram_data: Optional[bytes] = None
    
    # Quality metrics
    quality_score: float = 0.0
    signal_to_noise: Optional[float] = None
    precision: Optional[float] = None
    accuracy: Optional[float] = None
    
    # Interpretation
    interpretation: str = ""
    confidence_level: str = ""
    limitations: List[str] = field(default_factory=list)
    
    # Quality control
    qc_check: bool = False
    qc_notes: str = ""
    reviewed_by: str = ""
    review_date: Optional[datetime] = None


@dataclass
class ComparisonAnalysis:
    """Chemical comparison between evidence items"""
    comparison_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_1_id: str = ""
    evidence_2_id: str = ""
    comparison_date: datetime = field(default_factory=datetime.now)
    analyst: str = ""
    
    # Comparison methods
    methods_used: List[AnalysisMethod] = field(default_factory=list)
    comparison_type: str = ""  # "identification", "classification", "exclusion"
    
    # Results
    comparison_result: str = ""  # "consistent", "inconsistent", "inconclusive"
    similarity_score: Optional[float] = None
    differences_identified: List[str] = field(default_factory=list)
    similarities_identified: List[str] = field(default_factory=list)
    
    # Statistical analysis
    statistical_significance: Optional[float] = None
    confidence_interval: Optional[Tuple[float, float]] = None
    
    # Conclusion
    examiner_conclusion: str = ""
    confidence_level: str = ""
    supporting_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChemistryReport:
    """Comprehensive chemistry analysis report"""
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    report_date: datetime = field(default_factory=datetime.now)
    examiner: str = ""
    reviewer: str = ""
    
    # Evidence summary
    evidence_items: List[str] = field(default_factory=list)
    evidence_descriptions: List[str] = field(default_factory=list)
    
    # Analysis summary
    analytical_results: List[str] = field(default_factory=list)  # result IDs
    methods_employed: List[AnalysisMethod] = field(default_factory=list)
    
    # Findings
    primary_findings: List[str] = field(default_factory=list)
    secondary_findings: List[str] = field(default_factory=list)
    conclusions: List[str] = field(default_factory=list)
    
    # Quality assurance
    qa_measures: Dict[str, Any] = field(default_factory=dict)
    limitations: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # Administrative
    report_status: str = "draft"
    approval_date: Optional[datetime] = None
    approved_by: str = ""


class ChemistryAnalyzer(ABC):
    """
    Abstract base class for specialized chemistry analyzers
    """
    
    def __init__(self, analyzer_type: str):
        self.analyzer_type = analyzer_type
        self.evidence_database: Dict[str, ChemicalEvidence] = {}
        self.results_database: Dict[str, AnalyticalResult] = {}
        self.comparison_database: Dict[str, ComparisonAnalysis] = {}
        
        # Quality control
        self.calibration_standards: Dict[str, Dict[str, Any]] = {}
        self.qc_samples: Dict[str, Dict[str, Any]] = {}
        self.method_validation: Dict[str, Dict[str, Any]] = {}
        
        # Instrument management
        self.instruments: Dict[str, Dict[str, Any]] = {}
        self.maintenance_log: List[Dict[str, Any]] = []
        
    @abstractmethod
    def analyze_evidence(self, evidence_id: str, method: AnalysisMethod, 
                        parameters: Dict[str, Any]) -> AnalyticalResult:
        """Perform chemical analysis on evidence"""
        pass
    
    @abstractmethod
    def compare_evidence(self, evidence_1_id: str, evidence_2_id: str,
                        methods: List[AnalysisMethod]) -> ComparisonAnalysis:
        """Compare two evidence items"""
        pass
    
    def register_evidence(self, evidence: ChemicalEvidence) -> bool:
        """Register evidence for analysis"""
        try:
            if not evidence.evidence_id:
                raise ValueError("Evidence ID is required")
                
            # Add chain of custody entry
            custody_entry = {
                "action": "evidence_registered",
                "timestamp": datetime.now().isoformat(),
                "user": f"{self.analyzer_type}_Analyzer",
                "location": "Chemistry Laboratory"
            }
            evidence.chain_of_custody.append(custody_entry)
            
            # Store evidence
            self.evidence_database[evidence.evidence_id] = evidence
            return True
            
        except Exception as e:
            print(f"Error registering evidence: {e}")
            return False
    
    def get_evidence_summary(self, evidence_id: str) -> Dict[str, Any]:
        """Get comprehensive evidence summary"""
        if evidence_id not in self.evidence_database:
            return {"error": "Evidence not found"}
            
        evidence = self.evidence_database[evidence_id]
        results = [r for r in self.results_database.values() if r.evidence_id == evidence_id]
        
        return {
            "evidence_info": {
                "id": evidence.evidence_id,
                "type": evidence.evidence_type.value,
                "description": evidence.evidence_description,
                "quantity": evidence.quantity,
                "condition": evidence.condition
            },
            "analysis_summary": {
                "total_analyses": len(results),
                "methods_used": list(set(r.analysis_method.value for r in results)),
                "average_quality": sum(r.quality_score for r in results) / len(results) if results else 0,
                "positive_results": len([r for r in results if r.test_result == TestResult.POSITIVE])
            },
            "sample_tracking": {
                "original_quantity": evidence.sample_weight or evidence.sample_volume,
                "samples_consumed": evidence.samples_consumed,
                "remaining_quantity": evidence.remaining_quantity
            }
        }
    
    def perform_quality_control(self, method: AnalysisMethod) -> Dict[str, Any]:
        """Perform quality control checks"""
        qc_results = {
            "method": method.value,
            "qc_date": datetime.now().isoformat(),
            "calibration_check": self._check_calibration(method),
            "blank_analysis": self._analyze_blank(method),
            "standard_verification": self._verify_standards(method),
            "overall_status": "PASS"
        }
        
        # Determine overall QC status
        if not all([qc_results["calibration_check"], 
                   qc_results["blank_analysis"], 
                   qc_results["standard_verification"]]):
            qc_results["overall_status"] = "FAIL"
            
        return qc_results
    
    def _check_calibration(self, method: AnalysisMethod) -> bool:
        """Check instrument calibration"""
        # Simplified calibration check
        return True
    
    def _analyze_blank(self, method: AnalysisMethod) -> bool:
        """Analyze method blank"""
        # Simplified blank analysis
        return True
    
    def _verify_standards(self, method: AnalysisMethod) -> bool:
        """Verify reference standards"""
        # Simplified standard verification
        return True
    
    def update_sample_consumption(self, evidence_id: str, method: AnalysisMethod, 
                                amount_consumed: float) -> bool:
        """Update sample consumption tracking"""
        if evidence_id not in self.evidence_database:
            return False
            
        evidence = self.evidence_database[evidence_id]
        
        # Track consumption by method
        method_key = method.value
        if method_key not in evidence.samples_consumed:
            evidence.samples_consumed[method_key] = 0.0
        evidence.samples_consumed[method_key] += amount_consumed
        
        # Update remaining quantity
        total_consumed = sum(evidence.samples_consumed.values())
        if evidence.sample_weight:
            evidence.remaining_quantity = evidence.sample_weight - total_consumed
        elif evidence.sample_volume:
            evidence.remaining_quantity = evidence.sample_volume - total_consumed
            
        evidence.last_modified = datetime.now()
        return True
    
    def generate_method_report(self, evidence_id: str, method: AnalysisMethod) -> Dict[str, Any]:
        """Generate detailed method report"""
        if evidence_id not in self.evidence_database:
            return {"error": "Evidence not found"}
            
        # Get all results for this evidence and method
        results = [r for r in self.results_database.values() 
                  if r.evidence_id == evidence_id and r.analysis_method == method]
        
        if not results:
            return {"error": "No results found for specified method"}
            
        # Generate comprehensive report
        report = {
            "evidence_id": evidence_id,
            "method": method.value,
            "analysis_summary": {
                "total_tests": len(results),
                "positive_results": len([r for r in results if r.test_result == TestResult.POSITIVE]),
                "average_quality": sum(r.quality_score for r in results) / len(results),
                "date_range": {
                    "first_analysis": min(r.test_date for r in results).isoformat(),
                    "last_analysis": max(r.test_date for r in results).isoformat()
                }
            },
            "technical_details": {
                "instruments_used": list(set(r.instrument_id for r in results)),
                "analysts": list(set(r.analyst for r in results)),
                "sample_consumption": self.evidence_database[evidence_id].samples_consumed.get(method.value, 0)
            },
            "quality_metrics": {
                "avg_signal_to_noise": sum(r.signal_to_noise for r in results if r.signal_to_noise) / 
                                     len([r for r in results if r.signal_to_noise]) if any(r.signal_to_noise for r in results) else None,
                "precision_values": [r.precision for r in results if r.precision],
                "accuracy_values": [r.accuracy for r in results if r.accuracy]
            },
            "interpretations": [r.interpretation for r in results if r.interpretation],
            "limitations": list(set(limitation for r in results for limitation in r.limitations))
        }
        
        return report


class ForensicChemistryLab(BaseModule):
    """
    Main forensic chemistry laboratory system
    Coordinates all specialized chemistry analyzers
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the forensic chemistry lab"""
        
        capabilities = [
            ModuleCapability.DATA_ANALYSIS,
            ModuleCapability.CHEMICAL_ANALYSIS,
            ModuleCapability.PATTERN_RECOGNITION,
            ModuleCapability.DATABASE_SEARCH,
            ModuleCapability.QUALITY_ASSESSMENT
        ]
        
        super().__init__(
            module_name="ForensicChemistryLab",
            module_version="1.0.0",
            capabilities=capabilities
        )
        
        self.config = config or {}
        
        # Laboratory management
        self.evidence_registry: Dict[str, ChemicalEvidence] = {}
        self.case_registry: Dict[str, List[str]] = {}  # case -> evidence_ids
        self.reports: Dict[str, ChemistryReport] = {}
        
        # Specialized analyzers (to be initialized by submodules)
        self.analyzers: Dict[str, ChemistryAnalyzer] = {}
        
        # Laboratory configuration
        self.lab_config = {
            "name": "Forensic Chemistry Laboratory",
            "accreditation": "ISO 17025",
            "quality_system": "ASCLD/LAB",
            "analyst_certification": "ABC Board Certified"
        }
        
        self.logger.info("Forensic Chemistry Laboratory initialized")
    
    def register_analyzer(self, analyzer_name: str, analyzer: ChemistryAnalyzer) -> bool:
        """Register a specialized chemistry analyzer"""
        try:
            self.analyzers[analyzer_name] = analyzer
            self.logger.info(f"Registered analyzer: {analyzer_name}")
            return True
        except Exception as e:
            self.logger.error(f"Error registering analyzer {analyzer_name}: {e}")
            return False
    
    def register_case_evidence(self, case_number: str, evidence_items: List[ChemicalEvidence]) -> List[str]:
        """Register multiple evidence items for a case"""
        registered_ids = []
        
        for evidence in evidence_items:
            # Register with lab
            self.evidence_registry[evidence.evidence_id] = evidence
            
            # Associate with case
            if case_number not in self.case_registry:
                self.case_registry[case_number] = []
            self.case_registry[case_number].append(evidence.evidence_id)
            
            registered_ids.append(evidence.evidence_id)
            
        self.logger.info(f"Registered {len(registered_ids)} evidence items for case {case_number}")
        return registered_ids
    
    def perform_comprehensive_analysis(self, evidence_id: str, 
                                     analysis_plan: Optional[Dict[str, List[AnalysisMethod]]] = None) -> Dict[str, List[AnalyticalResult]]:
        """Perform comprehensive analysis using multiple analyzers"""
        if evidence_id not in self.evidence_registry:
            self.logger.error(f"Evidence {evidence_id} not registered")
            return {}
            
        results = {}
        evidence = self.evidence_registry[evidence_id]
        
        # Determine analysis plan if not provided
        if analysis_plan is None:
            analysis_plan = self._generate_analysis_plan(evidence)
            
        # Execute analysis plan
        for analyzer_name, methods in analysis_plan.items():
            if analyzer_name not in self.analyzers:
                self.logger.warning(f"Analyzer {analyzer_name} not available")
                continue
                
            analyzer = self.analyzers[analyzer_name]
            
            # Register evidence with analyzer if not already done
            if evidence_id not in analyzer.evidence_database:
                analyzer.register_evidence(evidence)
                
            analyzer_results = []
            for method in methods:
                try:
                    result = analyzer.analyze_evidence(evidence_id, method, {})
                    analyzer_results.append(result)
                except Exception as e:
                    self.logger.error(f"Error in {method.value} analysis: {e}")
                    
            if analyzer_results:
                results[analyzer_name] = analyzer_results
                
        return results
    
    def generate_case_report(self, case_number: str, examiner: str, reviewer: str = "") -> ChemistryReport:
        """Generate comprehensive case report"""
        if case_number not in self.case_registry:
            raise ValueError(f"Case {case_number} not found")
            
        evidence_ids = self.case_registry[case_number]
        
        # Create report
        report = ChemistryReport(
            case_number=case_number,
            examiner=examiner,
            reviewer=reviewer,
            evidence_items=evidence_ids,
            evidence_descriptions=[self.evidence_registry[eid].evidence_description for eid in evidence_ids]
        )
        
        # Collect all results
        all_results = []
        for analyzer in self.analyzers.values():
            results = [r for r in analyzer.results_database.values() if r.evidence_id in evidence_ids]
            all_results.extend(results)
            
        report.analytical_results = [r.result_id for r in all_results]
        report.methods_employed = list(set(r.analysis_method for r in all_results))
        
        # Generate findings and conclusions
        report.primary_findings = self._generate_primary_findings(all_results)
        report.conclusions = self._generate_conclusions(all_results)
        report.limitations = self._identify_limitations(all_results)
        report.qa_measures = self._summarize_qa_measures(all_results)
        
        # Store report
        self.reports[report.report_id] = report
        
        self.logger.info(f"Generated case report: {report.report_id}")
        return report
    
    def _generate_analysis_plan(self, evidence: ChemicalEvidence) -> Dict[str, List[AnalysisMethod]]:
        """Generate analysis plan based on evidence type"""
        # Simplified analysis plan generation
        plan = {}
        
        if evidence.evidence_type == EvidenceType.CONTROLLED_SUBSTANCE:
            plan["drug_analyzer"] = [AnalysisMethod.PRESUMPTIVE, AnalysisMethod.FTIR, AnalysisMethod.GC_MS]
        elif evidence.evidence_type == EvidenceType.FIRE_DEBRIS:
            plan["accelerant_analyzer"] = [AnalysisMethod.GC_MS, AnalysisMethod.GC_FID]
        elif evidence.evidence_type == EvidenceType.EXPLOSIVE_RESIDUE:
            plan["explosive_analyzer"] = [AnalysisMethod.FTIR, AnalysisMethod.LC_MS, AnalysisMethod.XRD]
        elif evidence.evidence_type == EvidenceType.TOXICOLOGY_SAMPLE:
            plan["toxicology_analyzer"] = [AnalysisMethod.GC_MS, AnalysisMethod.LC_MS]
            
        return plan
    
    def _generate_primary_findings(self, results: List[AnalyticalResult]) -> List[str]:
        """Generate primary findings from results"""
        findings = []
        
        # Positive identifications
        positive_results = [r for r in results if r.test_result == TestResult.POSITIVE]
        if positive_results:
            findings.append(f"{len(positive_results)} positive identification(s) obtained")
            
        # Method summary
        methods_used = set(r.analysis_method for r in results)
        findings.append(f"Analysis performed using {len(methods_used)} analytical methods")
        
        return findings
    
    def _generate_conclusions(self, results: List[AnalyticalResult]) -> List[str]:
        """Generate conclusions from results"""
        conclusions = []
        
        if results:
            avg_quality = sum(r.quality_score for r in results) / len(results)
            conclusions.append(f"Average analysis quality score: {avg_quality:.2f}")
            
        return conclusions
    
    def _identify_limitations(self, results: List[AnalyticalResult]) -> List[str]:
        """Identify analysis limitations"""
        limitations = set()
        
        for result in results:
            limitations.update(result.limitations)
            
        return list(limitations)
    
    def _summarize_qa_measures(self, results: List[AnalyticalResult]) -> Dict[str, Any]:
        """Summarize quality assurance measures"""
        return {
            "total_analyses": len(results),
            "qc_checked": len([r for r in results if r.qc_check]),
            "reviewed_results": len([r for r in results if r.reviewed_by]),
            "average_quality": sum(r.quality_score for r in results) / len(results) if results else 0
        }


def main():
    """Demonstration of forensic chemistry lab system"""
    
    print("=== Forensic Chemistry Laboratory System ===\n")
    
    # Initialize lab
    chem_lab = ForensicChemistryLab()
    
    # Example chemical evidence
    evidence = ChemicalEvidence(
        evidence_id="CHEM_001",
        case_number="CASE_2025_001",
        evidence_description="White crystalline powder",
        evidence_type=EvidenceType.CONTROLLED_SUBSTANCE,
        collection_date=datetime.now(),
        collection_location="Suspect residence",
        collector="DEA Agent",
        physical_description="White crystalline powder in plastic bag",
        quantity="5.2 grams",
        sample_weight=5.2
    )
    
    # Register evidence
    registered = chem_lab.register_case_evidence("CASE_2025_001", [evidence])
    print(f"Registered evidence: {registered}")
    
    print("\nForensic Chemistry Laboratory System initialized successfully")
    print("Ready for specialized analyzer modules")


if __name__ == "__main__":
    main()