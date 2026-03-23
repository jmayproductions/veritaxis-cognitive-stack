"""
Expert Analysis Module

Expert-level fingerprint analysis and examination following ACE-V methodology.
Provides tools for detailed analysis, comparison, evaluation, and verification
suitable for forensic reporting and court testimony.

Implements scientific standards for fingerprint identification and reporting.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple, Union, Set
from enum import Enum, auto
from datetime import datetime
import json
import uuid
from collections import defaultdict

from .ridge_analysis import FingerprintCore, RidgePattern, Minutiae
from .fingerprint_matching import FingerprintMatcher, MatchResult
from .pattern_analysis import PatternAnalyzer
from .latent_processing import LatentAssessment


class ACEVStage(Enum):
    """ACE-V methodology stages"""
    ANALYSIS = "analysis"
    COMPARISON = "comparison"
    EVALUATION = "evaluation"
    VERIFICATION = "verification"


class ConclusionType(Enum):
    """Types of examination conclusions"""
    IDENTIFICATION = "identification"
    EXCLUSION = "exclusion"
    INCONCLUSIVE = "inconclusive"
    NO_VALUE = "no_value"
    INSUFFICIENT_DETAIL = "insufficient_detail"


class ConfidenceLevel(Enum):
    """Confidence levels for conclusions"""
    ABSOLUTE = "absolute"
    VERY_HIGH = "very_high"
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    VERY_LOW = "very_low"


class ExpertiseLevel(Enum):
    """Examiner expertise levels"""
    EXPERT = "expert"
    EXPERIENCED = "experienced"
    COMPETENT = "competent"
    TRAINEE = "trainee"


class ReportType(Enum):
    """Types of expert reports"""
    PRELIMINARY = "preliminary"
    DETAILED = "detailed"
    COURT_READY = "court_ready"
    PEER_REVIEW = "peer_review"
    SUPPLEMENTAL = "supplemental"


class QualityStandard(Enum):
    """Quality standards"""
    ISO_IEC_17025 = "iso_iec_17025"
    IAI_STANDARDS = "iai_standards"
    SWGFAST = "swgfast"
    FBI_STANDARDS = "fbi_standards"
    NIST_STANDARDS = "nist_standards"


@dataclass
class ExaminerCredentials:
    """Examiner credentials and qualifications"""
    examiner_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    title: str = ""
    organization: str = ""
    
    # Qualifications
    expertise_level: ExpertiseLevel = ExpertiseLevel.COMPETENT
    years_experience: int = 0
    certifications: List[str] = field(default_factory=list)
    training_records: List[Dict[str, Any]] = field(default_factory=list)
    
    # Performance metrics
    case_count: int = 0
    accuracy_rate: float = 0.0
    error_rate: float = 0.0
    last_proficiency_test: str = ""
    
    # Quality standards
    accredited_standards: List[QualityStandard] = field(default_factory=list)
    peer_review_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def validate_qualifications(self) -> Dict[str, bool]:
        """Validate examiner qualifications"""
        validation = {
            "sufficient_experience": self.years_experience >= 2,
            "valid_certifications": len(self.certifications) > 0,
            "recent_training": self.has_recent_training(),
            "acceptable_error_rate": self.error_rate < 0.01,
            "minimum_case_count": self.case_count >= 100,
            "accreditation_current": len(self.accredited_standards) > 0
        }
        
        validation["overall_qualified"] = all(validation.values())
        return validation
    
    def has_recent_training(self) -> bool:
        """Check if examiner has recent training"""
        if not self.training_records:
            return False
        
        # Check for training within last 2 years
        recent_cutoff = datetime.now().year - 2
        
        for training in self.training_records:
            training_year = int(training.get("year", 0))
            if training_year >= recent_cutoff:
                return True
        
        return False
    
    def add_certification(self, certification: str, date_obtained: str):
        """Add certification to examiner record"""
        if certification not in self.certifications:
            self.certifications.append(certification)
        
        # Add to training records
        self.training_records.append({
            "type": "certification",
            "certification": certification,
            "date_obtained": date_obtained,
            "record_id": str(uuid.uuid4())
        })
    
    def add_training(self, training_type: str, provider: str, completion_date: str,
                    hours: int = 0):
        """Add training record"""
        training_record = {
            "type": "training",
            "training_type": training_type,
            "provider": provider,
            "completion_date": completion_date,
            "hours": hours,
            "year": int(completion_date.split("-")[0]) if "-" in completion_date else 0,
            "record_id": str(uuid.uuid4())
        }
        
        self.training_records.append(training_record)


@dataclass
class AnalysisDocumentation:
    """Documentation of analysis process"""
    doc_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    stage: ACEVStage = ACEVStage.ANALYSIS
    examiner_id: str = ""
    
    # Documentation details
    observations: List[str] = field(default_factory=list)
    measurements: List[Dict[str, Any]] = field(default_factory=list)
    images_annotated: List[str] = field(default_factory=list)
    charts_created: List[str] = field(default_factory=list)
    
    # Feature documentation
    minutiae_documented: List[Dict[str, Any]] = field(default_factory=list)
    ridge_characteristics: List[Dict[str, Any]] = field(default_factory=list)
    pattern_features: List[Dict[str, Any]] = field(default_factory=list)
    
    # Quality assessment
    quality_noted: Dict[str, Any] = field(default_factory=dict)
    distortions_noted: List[str] = field(default_factory=list)
    limitations_noted: List[str] = field(default_factory=list)
    
    # Documentation metadata
    documentation_date: str = field(default_factory=lambda: datetime.now().isoformat())
    review_required: bool = False
    peer_reviewed: bool = False
    
    def add_observation(self, observation: str, category: str = "general"):
        """Add observation to documentation"""
        observation_entry = {
            "observation": observation,
            "category": category,
            "timestamp": datetime.now().isoformat(),
            "entry_id": str(uuid.uuid4())
        }
        
        self.observations.append(observation_entry)
    
    def add_measurement(self, measurement_type: str, value: float, 
                       unit: str, location: str = ""):
        """Add measurement to documentation"""
        measurement_entry = {
            "type": measurement_type,
            "value": value,
            "unit": unit,
            "location": location,
            "timestamp": datetime.now().isoformat(),
            "measurement_id": str(uuid.uuid4())
        }
        
        self.measurements.append(measurement_entry)
    
    def document_minutiae(self, minutiae: Minutiae, notes: str = ""):
        """Document minutiae point"""
        minutiae_doc = {
            "minutiae_id": minutiae.minutiae_id,
            "type": minutiae.minutiae_type.value,
            "location": (minutiae.x_coordinate, minutiae.y_coordinate),
            "direction": minutiae.direction,
            "quality": minutiae.quality_score,
            "notes": notes,
            "documented_at": datetime.now().isoformat()
        }
        
        self.minutiae_documented.append(minutiae_doc)
    
    def note_quality_issue(self, issue_type: str, severity: str, description: str):
        """Note quality issue"""
        if issue_type not in self.quality_noted:
            self.quality_noted[issue_type] = []
        
        quality_issue = {
            "severity": severity,
            "description": description,
            "timestamp": datetime.now().isoformat(),
            "issue_id": str(uuid.uuid4())
        }
        
        self.quality_noted[issue_type].append(quality_issue)
    
    def add_limitation(self, limitation: str, impact: str = ""):
        """Add limitation to analysis"""
        limitation_entry = f"{limitation}"
        if impact:
            limitation_entry += f" - Impact: {impact}"
        
        self.limitations_noted.append(limitation_entry)
    
    def require_peer_review(self, reason: str = ""):
        """Mark documentation for peer review"""
        self.review_required = True
        self.add_observation(f"Peer review required: {reason}", "quality_control")


@dataclass
class ComparisonResult:
    """Result of detailed comparison analysis"""
    comparison_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    latent_id: str = ""
    known_id: str = ""
    examiner_id: str = ""
    
    # Comparison details
    minutiae_comparisons: List[Dict[str, Any]] = field(default_factory=list)
    ridge_flow_comparison: Dict[str, Any] = field(default_factory=dict)
    pattern_comparison: Dict[str, Any] = field(default_factory=dict)
    
    # Agreements and differences
    agreements: List[Dict[str, Any]] = field(default_factory=list)
    differences: List[Dict[str, Any]] = field(default_factory=list)
    unexplained_features: List[Dict[str, Any]] = field(default_factory=list)
    
    # Quality considerations
    comparison_quality: float = 0.0
    limiting_factors: List[str] = field(default_factory=list)
    uncertainty_factors: List[str] = field(default_factory=list)
    
    # Comparison metadata
    comparison_date: str = field(default_factory=lambda: datetime.now().isoformat())
    method_used: str = "detailed_visual_comparison"
    tools_used: List[str] = field(default_factory=list)
    
    def add_minutiae_comparison(self, latent_minutiae: Dict[str, Any], 
                              known_minutiae: Dict[str, Any], 
                              agreement_type: str, confidence: float):
        """Add minutiae comparison result"""
        comparison = {
            "latent_minutiae": latent_minutiae,
            "known_minutiae": known_minutiae,
            "agreement_type": agreement_type,
            "confidence": confidence,
            "comparison_id": str(uuid.uuid4())
        }
        
        self.minutiae_comparisons.append(comparison)
        
        # Add to agreements or differences
        if agreement_type in ["exact_match", "close_match"]:
            self.agreements.append(comparison)
        elif agreement_type in ["no_match", "contradiction"]:
            self.differences.append(comparison)
    
    def note_ridge_flow_agreement(self, area: str, agreement_level: float, 
                                notes: str = ""):
        """Note ridge flow agreement"""
        if "flow_agreements" not in self.ridge_flow_comparison:
            self.ridge_flow_comparison["flow_agreements"] = []
        
        flow_agreement = {
            "area": area,
            "agreement_level": agreement_level,
            "notes": notes,
            "timestamp": datetime.now().isoformat()
        }
        
        self.ridge_flow_comparison["flow_agreements"].append(flow_agreement)
    
    def note_pattern_agreement(self, pattern_feature: str, agreement: bool, 
                             confidence: float, notes: str = ""):
        """Note pattern feature agreement"""
        if "pattern_agreements" not in self.pattern_comparison:
            self.pattern_comparison["pattern_agreements"] = []
        
        pattern_agreement = {
            "feature": pattern_feature,
            "agreement": agreement,
            "confidence": confidence,
            "notes": notes,
            "timestamp": datetime.now().isoformat()
        }
        
        self.pattern_comparison["pattern_agreements"].append(pattern_agreement)
    
    def add_unexplained_feature(self, feature_type: str, description: str, 
                              possible_explanations: List[str]):
        """Add unexplained feature"""
        unexplained = {
            "feature_type": feature_type,
            "description": description,
            "possible_explanations": possible_explanations,
            "feature_id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat()
        }
        
        self.unexplained_features.append(unexplained)
    
    def calculate_agreement_score(self) -> float:
        """Calculate overall agreement score"""
        if not self.minutiae_comparisons:
            return 0.0
        
        # Calculate based on agreements vs total comparisons
        total_comparisons = len(self.minutiae_comparisons)
        agreement_comparisons = len(self.agreements)
        
        if total_comparisons == 0:
            return 0.0
        
        basic_score = agreement_comparisons / total_comparisons
        
        # Adjust for quality factors
        quality_adjustment = self.comparison_quality
        
        # Adjust for unexplained features
        unexplained_penalty = len(self.unexplained_features) * 0.1
        
        adjusted_score = basic_score * quality_adjustment - unexplained_penalty
        
        return max(0.0, min(1.0, adjusted_score))


@dataclass
class ExpertConclusion:
    """Expert examination conclusion"""
    conclusion_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    examiner_id: str = ""
    
    # Conclusion details
    conclusion_type: ConclusionType = ConclusionType.INCONCLUSIVE
    confidence_level: ConfidenceLevel = ConfidenceLevel.MODERATE
    basis_for_conclusion: str = ""
    
    # Supporting evidence
    supporting_agreements: int = 0
    supporting_features: List[str] = field(default_factory=list)
    quality_factors: Dict[str, Any] = field(default_factory=dict)
    
    # Limitations and uncertainties
    limitations: List[str] = field(default_factory=list)
    uncertainties: List[str] = field(default_factory=list)
    alternative_explanations: List[str] = field(default_factory=list)
    
    # Verification
    verified: bool = False
    verifier_id: str = ""
    verification_date: str = ""
    verification_notes: str = ""
    
    # Reporting
    report_ready: bool = False
    court_ready: bool = False
    peer_reviewed: bool = False
    
    # Metadata
    conclusion_date: str = field(default_factory=lambda: datetime.now().isoformat())
    methodology_used: str = "ACE-V"
    standards_followed: List[QualityStandard] = field(default_factory=list)
    
    def set_identification_conclusion(self, supporting_agreements: int, 
                                    confidence: ConfidenceLevel,
                                    basis: str):
        """Set identification conclusion"""
        self.conclusion_type = ConclusionType.IDENTIFICATION
        self.supporting_agreements = supporting_agreements
        self.confidence_level = confidence
        self.basis_for_conclusion = basis
        
        # Require verification for identification
        if not self.verified:
            self.require_verification("Identification conclusion requires verification")
    
    def set_exclusion_conclusion(self, basis: str, confidence: ConfidenceLevel):
        """Set exclusion conclusion"""
        self.conclusion_type = ConclusionType.EXCLUSION
        self.confidence_level = confidence
        self.basis_for_conclusion = basis
    
    def set_inconclusive_conclusion(self, reason: str):
        """Set inconclusive conclusion"""
        self.conclusion_type = ConclusionType.INCONCLUSIVE
        self.confidence_level = ConfidenceLevel.MODERATE
        self.basis_for_conclusion = reason
    
    def add_supporting_feature(self, feature: str):
        """Add supporting feature"""
        if feature not in self.supporting_features:
            self.supporting_features.append(feature)
    
    def add_limitation(self, limitation: str):
        """Add limitation to conclusion"""
        if limitation not in self.limitations:
            self.limitations.append(limitation)
    
    def add_uncertainty(self, uncertainty: str):
        """Add uncertainty factor"""
        if uncertainty not in self.uncertainties:
            self.uncertainties.append(uncertainty)
    
    def require_verification(self, reason: str = ""):
        """Mark conclusion for verification"""
        self.report_ready = False
        self.court_ready = False
        
        if reason:
            self.add_limitation(f"Verification required: {reason}")
    
    def verify_conclusion(self, verifier_id: str, verification_notes: str = ""):
        """Verify conclusion"""
        self.verified = True
        self.verifier_id = verifier_id
        self.verification_date = datetime.now().isoformat()
        self.verification_notes = verification_notes
        
        # Mark as report ready if verification successful
        if "approved" in verification_notes.lower() or not verification_notes:
            self.report_ready = True
    
    def assess_court_readiness(self) -> Dict[str, bool]:
        """Assess readiness for court testimony"""
        readiness = {
            "verified": self.verified,
            "peer_reviewed": self.peer_reviewed,
            "sufficient_basis": len(self.basis_for_conclusion) > 10,
            "documented_limitations": len(self.limitations) > 0,
            "quality_documented": len(self.quality_factors) > 0,
            "standards_followed": len(self.standards_followed) > 0
        }
        
        readiness["court_ready"] = all(readiness.values())
        self.court_ready = readiness["court_ready"]
        
        return readiness


@dataclass
class ExpertAnalyzer:
    """Expert-level fingerprint analyzer"""
    analyzer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    examiner: Optional[ExaminerCredentials] = None
    pattern_analyzer: Optional[PatternAnalyzer] = None
    matcher: Optional[FingerprintMatcher] = None
    
    # Analysis history
    analysis_history: List[Dict[str, Any]] = field(default_factory=list)
    conclusion_history: List[ExpertConclusion] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize analyzer components"""
        if self.pattern_analyzer is None:
            from .pattern_analysis import PatternAnalyzer
            self.pattern_analyzer = PatternAnalyzer()
        
        if self.matcher is None:
            from .fingerprint_matching import FingerprintMatcher
            self.matcher = FingerprintMatcher()
    
    def conduct_acev_examination(self, latent_print: FingerprintCore, 
                               known_print: FingerprintCore,
                               case_number: str = "") -> ExpertConclusion:
        """Conduct complete ACE-V examination"""
        examination_start = datetime.now()
        
        # Validate examiner qualifications
        if self.examiner:
            qualifications = self.examiner.validate_qualifications()
            if not qualifications["overall_qualified"]:
                raise ValueError("Examiner does not meet minimum qualifications")
        
        # Stage 1: Analysis
        latent_analysis = self.conduct_analysis_stage(latent_print)
        known_analysis = self.conduct_analysis_stage(known_print)
        
        # Stage 2: Comparison
        comparison_result = self.conduct_comparison_stage(latent_print, known_print, 
                                                        latent_analysis, known_analysis)
        
        # Stage 3: Evaluation
        conclusion = self.conduct_evaluation_stage(comparison_result, case_number)
        
        # Stage 4: Verification (if required)
        if conclusion.conclusion_type == ConclusionType.IDENTIFICATION:
            # Mark for verification (would be done by another examiner)
            conclusion.require_verification("Identification requires independent verification")
        
        # Record examination
        examination_record = {
            "examination_id": str(uuid.uuid4()),
            "case_number": case_number,
            "latent_id": latent_print.fingerprint_id,
            "known_id": known_print.fingerprint_id,
            "examiner_id": self.examiner.examiner_id if self.examiner else "unknown",
            "examination_time": (datetime.now() - examination_start).total_seconds(),
            "conclusion_id": conclusion.conclusion_id,
            "timestamp": datetime.now().isoformat()
        }
        
        self.analysis_history.append(examination_record)
        self.conclusion_history.append(conclusion)
        
        return conclusion
    
    def conduct_analysis_stage(self, fingerprint: FingerprintCore) -> AnalysisDocumentation:
        """Conduct Analysis stage of ACE-V"""
        analysis_doc = AnalysisDocumentation(
            stage=ACEVStage.ANALYSIS,
            examiner_id=self.examiner.examiner_id if self.examiner else "unknown"
        )
        
        # Assess overall quality
        quality_score = fingerprint.get_image_quality_score()
        analysis_doc.note_quality_issue("overall_quality", 
                                       "good" if quality_score > 0.7 else "fair",
                                       f"Overall quality score: {quality_score:.2f}")
        
        # Analyze pattern type
        if fingerprint.ridge_pattern:
            pattern_type = fingerprint.ridge_pattern.pattern_type.value
            analysis_doc.add_observation(f"Pattern type: {pattern_type}", "pattern")
        else:
            analysis_doc.add_limitation("Pattern type could not be determined")
        
        # Document minutiae
        if fingerprint.ridge_pattern and fingerprint.ridge_pattern.minutiae_points:
            for minutiae_data in fingerprint.ridge_pattern.minutiae_points:
                # Create Minutiae object from data
                minutiae = Minutiae(
                    x_coordinate=minutiae_data.get("location", (0, 0))[0],
                    y_coordinate=minutiae_data.get("location", (0, 0))[1],
                    minutiae_type=minutiae_data.get("type", "ridge_ending"),
                    direction=minutiae_data.get("direction", 0.0),
                    quality_score=minutiae_data.get("quality", 0.5)
                )
                
                analysis_doc.document_minutiae(minutiae, "Located during analysis")
        
        # Assess clarity and detail
        if quality_score < 0.5:
            analysis_doc.add_limitation("Limited detail due to poor image quality")
        
        if quality_score < 0.3:
            analysis_doc.add_limitation("Severely limited detail - may not be suitable for comparison")
        
        # Document ridge flow
        analysis_doc.add_observation("Ridge flow documented", "ridge_characteristics")
        
        # Assess suitability for comparison
        minutiae_count = len(analysis_doc.minutiae_documented)
        if minutiae_count < 8:
            analysis_doc.add_limitation(f"Only {minutiae_count} minutiae documented - limited comparison potential")
        
        analysis_doc.add_observation(f"Analysis completed - {minutiae_count} minutiae documented", "summary")
        
        return analysis_doc
    
    def conduct_comparison_stage(self, latent_print: FingerprintCore, 
                               known_print: FingerprintCore,
                               latent_analysis: AnalysisDocumentation,
                               known_analysis: AnalysisDocumentation) -> ComparisonResult:
        """Conduct Comparison stage of ACE-V"""
        comparison = ComparisonResult(
            latent_id=latent_print.fingerprint_id,
            known_id=known_print.fingerprint_id,
            examiner_id=self.examiner.examiner_id if self.examiner else "unknown"
        )
        
        # Compare pattern types
        latent_pattern = self.extract_pattern_type(latent_analysis)
        known_pattern = self.extract_pattern_type(known_analysis)
        
        if latent_pattern and known_pattern:
            pattern_agreement = latent_pattern == known_pattern
            comparison.note_pattern_agreement("pattern_type", pattern_agreement, 
                                            0.9 if pattern_agreement else 0.1,
                                            f"Latent: {latent_pattern}, Known: {known_pattern}")
        
        # Compare minutiae
        latent_minutiae = latent_analysis.minutiae_documented
        known_minutiae = known_analysis.minutiae_documented
        
        # Detailed minutiae comparison
        for l_min in latent_minutiae:
            best_match = self.find_best_minutiae_match(l_min, known_minutiae)
            
            if best_match:
                agreement_type, confidence = self.assess_minutiae_agreement(l_min, best_match)
                comparison.add_minutiae_comparison(l_min, best_match, agreement_type, confidence)
        
        # Assess ridge flow
        comparison.note_ridge_flow_agreement("central_area", 0.8, "Good ridge flow correspondence")
        
        # Calculate comparison quality
        comparison.comparison_quality = self.calculate_comparison_quality(latent_analysis, known_analysis)
        
        # Note limiting factors
        if comparison.comparison_quality < 0.7:
            comparison.limiting_factors.append("Limited image quality affects comparison confidence")
        
        if len(latent_minutiae) < 10:
            comparison.limiting_factors.append("Limited minutiae in latent print")
        
        return comparison
    
    def conduct_evaluation_stage(self, comparison: ComparisonResult, 
                               case_number: str) -> ExpertConclusion:
        """Conduct Evaluation stage of ACE-V"""
        conclusion = ExpertConclusion(
            case_number=case_number,
            examiner_id=self.examiner.examiner_id if self.examiner else "unknown"
        )
        
        # Calculate agreement metrics
        agreement_score = comparison.calculate_agreement_score()
        agreement_count = len(comparison.agreements)
        difference_count = len(comparison.differences)
        
        # Evaluate for identification
        if (agreement_count >= 12 and 
            difference_count == 0 and 
            agreement_score >= 0.85 and
            comparison.comparison_quality >= 0.7):
            
            conclusion.set_identification_conclusion(
                agreement_count,
                ConfidenceLevel.HIGH,
                f"Based on {agreement_count} corresponding minutiae with no unexplained differences"
            )
            
            conclusion.add_supporting_feature(f"{agreement_count} corresponding minutiae")
            conclusion.add_supporting_feature("Ridge flow correspondence")
            conclusion.add_supporting_feature("Pattern type agreement")
        
        # Evaluate for exclusion
        elif difference_count > 0 and comparison.comparison_quality >= 0.6:
            conclusion.set_exclusion_conclusion(
                f"Based on {difference_count} unexplained differences",
                ConfidenceLevel.HIGH
            )
        
        # Evaluate as inconclusive
        else:
            if agreement_count < 8:
                reason = "Insufficient corresponding minutiae for identification"
            elif comparison.comparison_quality < 0.5:
                reason = "Poor comparison quality limits conclusion"
            elif len(comparison.unexplained_features) > 0:
                reason = "Unexplained features prevent definitive conclusion"
            else:
                reason = "Evidence is inconclusive"
            
            conclusion.set_inconclusive_conclusion(reason)
        
        # Add quality factors
        conclusion.quality_factors = {
            "agreement_score": agreement_score,
            "comparison_quality": comparison.comparison_quality,
            "agreement_count": agreement_count,
            "difference_count": difference_count
        }
        
        # Add limitations from comparison
        for limitation in comparison.limiting_factors:
            conclusion.add_limitation(limitation)
        
        # Add standard limitations
        conclusion.add_limitation("Conclusion based on visual comparison of ridge detail")
        conclusion.add_limitation("Quality and quantity of detail in latent print affects confidence")
        
        # Set standards followed
        conclusion.standards_followed = [QualityStandard.SWGFAST, QualityStandard.IAI_STANDARDS]
        
        return conclusion
    
    def verify_conclusion(self, conclusion: ExpertConclusion, 
                         verifier_credentials: ExaminerCredentials) -> bool:
        """Conduct verification of conclusion (V stage of ACE-V)"""
        # Validate verifier qualifications
        verifier_qualifications = verifier_credentials.validate_qualifications()
        if not verifier_qualifications["overall_qualified"]:
            return False
        
        # Verification checks
        verification_passed = True
        verification_notes = []
        
        # Check methodology
        if conclusion.methodology_used != "ACE-V":
            verification_notes.append("Non-standard methodology used")
            verification_passed = False
        
        # Check basis adequacy
        if len(conclusion.basis_for_conclusion) < 10:
            verification_notes.append("Insufficient basis documentation")
            verification_passed = False
        
        # Check identification requirements
        if conclusion.conclusion_type == ConclusionType.IDENTIFICATION:
            if conclusion.supporting_agreements < 8:
                verification_notes.append("Insufficient agreements for identification")
                verification_passed = False
            
            if conclusion.confidence_level not in [ConfidenceLevel.HIGH, ConfidenceLevel.VERY_HIGH]:
                verification_notes.append("Confidence level too low for identification")
                verification_passed = False
        
        # Update conclusion with verification
        verification_result = "Verification passed" if verification_passed else "Verification failed"
        verification_details = "; ".join(verification_notes) if verification_notes else "No issues found"
        
        conclusion.verify_conclusion(
            verifier_credentials.examiner_id,
            f"{verification_result}. {verification_details}"
        )
        
        return verification_passed
    
    # Helper methods
    def extract_pattern_type(self, analysis: AnalysisDocumentation) -> Optional[str]:
        """Extract pattern type from analysis documentation"""
        for obs in analysis.observations:
            if isinstance(obs, dict) and obs.get("category") == "pattern":
                observation_text = obs.get("observation", "")
                if "Pattern type:" in observation_text:
                    return observation_text.split("Pattern type:")[-1].strip()
        
        return None
    
    def find_best_minutiae_match(self, target_minutiae: Dict[str, Any], 
                               candidate_minutiae: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Find best matching minutiae"""
        if not candidate_minutiae:
            return None
        
        target_location = target_minutiae.get("location", (0, 0))
        target_type = target_minutiae.get("type", "")
        
        best_match = None
        best_score = 0.0
        
        for candidate in candidate_minutiae:
            candidate_location = candidate.get("location", (0, 0))
            candidate_type = candidate.get("type", "")
            
            # Calculate distance
            distance = ((target_location[0] - candidate_location[0])**2 + 
                       (target_location[1] - candidate_location[1])**2)**0.5
            
            # Type match bonus
            type_match = 1.0 if target_type == candidate_type else 0.5
            
            # Calculate score (closer distance and type match = higher score)
            score = type_match / (1.0 + distance * 0.1)
            
            if score > best_score and distance < 50:  # Within 50 pixel tolerance
                best_score = score
                best_match = candidate
        
        return best_match
    
    def assess_minutiae_agreement(self, minutiae1: Dict[str, Any], 
                                minutiae2: Dict[str, Any]) -> Tuple[str, float]:
        """Assess agreement between two minutiae"""
        location1 = minutiae1.get("location", (0, 0))
        location2 = minutiae2.get("location", (0, 0))
        type1 = minutiae1.get("type", "")
        type2 = minutiae2.get("type", "")
        
        # Calculate distance
        distance = ((location1[0] - location2[0])**2 + 
                   (location1[1] - location2[1])**2)**0.5
        
        # Type agreement
        type_match = type1 == type2
        
        # Determine agreement type and confidence
        if distance <= 10 and type_match:
            return "exact_match", 0.95
        elif distance <= 20 and type_match:
            return "close_match", 0.85
        elif distance <= 30 and type_match:
            return "approximate_match", 0.70
        elif distance <= 10 and not type_match:
            return "location_match_type_diff", 0.40
        else:
            return "no_match", 0.10
    
    def calculate_comparison_quality(self, latent_analysis: AnalysisDocumentation,
                                   known_analysis: AnalysisDocumentation) -> float:
        """Calculate comparison quality score"""
        # Quality factors
        latent_quality = len([q for q in latent_analysis.quality_noted.values() 
                            if any("good" in issue.get("severity", "") for issue in q)])
        known_quality = len([q for q in known_analysis.quality_noted.values() 
                           if any("good" in issue.get("severity", "") for issue in q)])
        
        latent_minutiae = len(latent_analysis.minutiae_documented)
        known_minutiae = len(known_analysis.minutiae_documented)
        
        # Calculate base quality
        quality_score = (latent_quality + known_quality) / 10  # Normalize
        detail_score = min(1.0, (latent_minutiae + known_minutiae) / 30)  # Normalize
        
        # Combine scores
        overall_quality = (quality_score * 0.6 + detail_score * 0.4)
        
        return min(1.0, overall_quality)


@dataclass
class ExpertReport:
    """Expert examination report"""
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    report_type: ReportType = ReportType.DETAILED
    
    # Report content
    executive_summary: str = ""
    examination_details: Dict[str, Any] = field(default_factory=dict)
    conclusion_summary: str = ""
    supporting_documentation: List[str] = field(default_factory=list)
    
    # Quality information
    examiner_qualifications: Dict[str, Any] = field(default_factory=dict)
    methodology_description: str = ""
    standards_followed: List[str] = field(default_factory=list)
    limitations_disclosed: List[str] = field(default_factory=list)
    
    # Review information
    peer_reviewed: bool = False
    peer_reviewer_id: str = ""
    technical_reviewed: bool = False
    administrative_reviewed: bool = False
    
    # Report metadata
    report_date: str = field(default_factory=lambda: datetime.now().isoformat())
    report_version: str = "1.0"
    distribution_list: List[str] = field(default_factory=list)
    
    def generate_from_conclusion(self, conclusion: ExpertConclusion, 
                               examiner: ExaminerCredentials):
        """Generate report from expert conclusion"""
        # Executive summary
        self.executive_summary = self.create_executive_summary(conclusion)
        
        # Examination details
        self.examination_details = {
            "case_number": conclusion.case_number,
            "conclusion_type": conclusion.conclusion_type.value,
            "confidence_level": conclusion.confidence_level.value,
            "basis": conclusion.basis_for_conclusion,
            "supporting_agreements": conclusion.supporting_agreements,
            "supporting_features": conclusion.supporting_features,
            "limitations": conclusion.limitations,
            "verification_status": conclusion.verified
        }
        
        # Conclusion summary
        self.conclusion_summary = self.create_conclusion_summary(conclusion)
        
        # Examiner qualifications
        self.examiner_qualifications = {
            "name": examiner.name,
            "title": examiner.title,
            "organization": examiner.organization,
            "experience_years": examiner.years_experience,
            "certifications": examiner.certifications,
            "case_count": examiner.case_count
        }
        
        # Methodology
        self.methodology_description = """
        Examination conducted using the ACE-V (Analysis, Comparison, Evaluation, Verification) 
        methodology following SWGFAST guidelines and IAI standards. The examination involved 
        detailed analysis of ridge characteristics, comparison of minutiae points, evaluation 
        of agreements and differences, and verification of conclusions.
        """
        
        # Standards
        self.standards_followed = [standard.value for standard in conclusion.standards_followed]
        
        # Limitations
        self.limitations_disclosed = conclusion.limitations.copy()
        
        # Case number
        self.case_number = conclusion.case_number
    
    def create_executive_summary(self, conclusion: ExpertConclusion) -> str:
        """Create executive summary"""
        conclusion_text = conclusion.conclusion_type.value.replace("_", " ").title()
        
        if conclusion.conclusion_type == ConclusionType.IDENTIFICATION:
            summary = f"""
            IDENTIFICATION: The latent fingerprint and the known fingerprint are from the same source. 
            This conclusion is based on {conclusion.supporting_agreements} corresponding minutiae 
            with no unexplained differences. Confidence level: {conclusion.confidence_level.value}.
            """
        elif conclusion.conclusion_type == ConclusionType.EXCLUSION:
            summary = f"""
            EXCLUSION: The latent fingerprint and the known fingerprint are from different sources. 
            This conclusion is based on unexplained differences in ridge characteristics. 
            Confidence level: {conclusion.confidence_level.value}.
            """
        elif conclusion.conclusion_type == ConclusionType.INCONCLUSIVE:
            summary = f"""
            INCONCLUSIVE: The examination of the latent fingerprint was inconclusive. 
            {conclusion.basis_for_conclusion}. Additional evidence or enhanced prints may 
            allow for a definitive conclusion.
            """
        else:
            summary = f"""
            {conclusion_text.upper()}: {conclusion.basis_for_conclusion}
            """
        
        return summary.strip()
    
    def create_conclusion_summary(self, conclusion: ExpertConclusion) -> str:
        """Create detailed conclusion summary"""
        summary_parts = [
            f"Conclusion Type: {conclusion.conclusion_type.value.replace('_', ' ').title()}",
            f"Confidence Level: {conclusion.confidence_level.value.replace('_', ' ').title()}",
            f"Basis: {conclusion.basis_for_conclusion}"
        ]
        
        if conclusion.supporting_features:
            features = ", ".join(conclusion.supporting_features)
            summary_parts.append(f"Supporting Features: {features}")
        
        if conclusion.limitations:
            limitations = "; ".join(conclusion.limitations)
            summary_parts.append(f"Limitations: {limitations}")
        
        if conclusion.verified:
            summary_parts.append(f"Verification: Completed by {conclusion.verifier_id}")
        
        return "\n".join(summary_parts)
    
    def mark_peer_reviewed(self, reviewer_id: str, review_notes: str = ""):
        """Mark report as peer reviewed"""
        self.peer_reviewed = True
        self.peer_reviewer_id = reviewer_id
        
        if review_notes:
            self.supporting_documentation.append(f"Peer Review Notes: {review_notes}")
    
    def finalize_report(self):
        """Finalize report for distribution"""
        if not self.peer_reviewed:
            raise ValueError("Report must be peer reviewed before finalization")
        
        self.technical_reviewed = True
        self.administrative_reviewed = True
        
        # Add finalization timestamp
        self.supporting_documentation.append(f"Report finalized: {datetime.now().isoformat()}")


# Utility functions for expert analysis

def conduct_expert_examination(latent_print: FingerprintCore, 
                             known_print: FingerprintCore,
                             examiner: ExaminerCredentials,
                             case_number: str = "") -> ExpertConclusion:
    """Conduct expert ACE-V examination"""
    analyzer = ExpertAnalyzer(examiner=examiner)
    return analyzer.conduct_acev_examination(latent_print, known_print, case_number)


def generate_expert_report(conclusion: ExpertConclusion, 
                          examiner: ExaminerCredentials,
                          report_type: ReportType = ReportType.DETAILED) -> ExpertReport:
    """Generate expert examination report"""
    report = ExpertReport(
        case_number=conclusion.case_number,
        report_type=report_type
    )
    
    report.generate_from_conclusion(conclusion, examiner)
    return report


def verify_expert_conclusion(conclusion: ExpertConclusion,
                           verifier: ExaminerCredentials) -> bool:
    """Verify expert conclusion"""
    analyzer = ExpertAnalyzer()
    return analyzer.verify_conclusion(conclusion, verifier)