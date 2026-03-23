"""
Document Forensics Analyzer

Based on techniques from "The Medici Conspiracy" investigation.

Analyzes documents for:
- Forged signatures and stamps
- Falsified export licenses
- Backdated documentation
- Inconsistent metadata (fonts, paper, ink)
- Template forgery patterns
- Digital manipulation detection
- Cross-reference verification failures
- Authority validation issues

Applications:
- Art trafficking document verification
- Customs declaration fraud detection
- Legal document authentication
- Financial document forensics
- Identity document verification
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
import re
import hashlib


class DocumentClass(Enum):
    """Classes of documents"""
    EXPORT_LICENSE = "export_license"
    CUSTOMS_DECLARATION = "customs_declaration"
    INVOICE = "invoice"
    CERTIFICATE = "certificate"
    PASSPORT = "passport"
    CONTRACT = "contract"
    APPRAISAL = "appraisal"
    LETTER = "letter"
    PERMIT = "permit"
    REGISTRATION = "registration"


class ForgeryIndicator(Enum):
    """Types of forgery indicators"""
    ANACHRONISTIC_FONT = "anachronistic_font"
    BACKDATED_METADATA = "backdated_metadata"
    SIGNATURE_MISMATCH = "signature_mismatch"
    STAMP_FORGERY = "stamp_forgery"
    PAPER_INCONSISTENCY = "paper_inconsistency"
    INK_ANACHRONISM = "ink_anachronism"
    AUTHORITY_INVALID = "authority_invalid"
    TEMPLATE_MISMATCH = "template_mismatch"
    DIGITAL_MANIPULATION = "digital_manipulation"
    SEQUENTIAL_ANOMALY = "sequential_anomaly"
    CROSS_REFERENCE_FAILURE = "cross_reference_failure"
    LANGUAGE_INCONSISTENCY = "language_inconsistency"
    MISSING_SECURITY_FEATURES = "missing_security_features"


class AuthenticityLevel(Enum):
    """Document authenticity assessment"""
    AUTHENTIC = "authentic"
    LIKELY_AUTHENTIC = "likely_authentic"
    UNCERTAIN = "uncertain"
    LIKELY_FORGED = "likely_forged"
    FORGED = "forged"


@dataclass
class DocumentMetadata:
    """Metadata extracted from document"""
    # Document identifiers
    document_id: str
    document_class: DocumentClass
    issuing_authority: str
    issue_date: datetime
    
    # Physical properties
    paper_type: Optional[str] = None
    ink_type: Optional[str] = None
    dimensions_mm: Optional[Tuple[float, float]] = None
    weight_grams: Optional[float] = None
    
    # Security features
    watermark_present: bool = False
    hologram_present: bool = False
    security_thread: bool = False
    microprinting: bool = False
    uv_features: bool = False
    
    # Digital properties (if scanned/digital)
    file_format: Optional[str] = None
    creation_timestamp: Optional[datetime] = None
    modification_timestamp: Optional[datetime] = None
    exif_data: Dict[str, Any] = field(default_factory=dict)
    file_hash: Optional[str] = None
    
    # Content properties
    font_families: List[str] = field(default_factory=list)
    language: str = "unknown"
    text_extracted: str = ""
    
    # References
    reference_numbers: List[str] = field(default_factory=list)
    cited_authorities: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if isinstance(self.issue_date, str):
            self.issue_date = datetime.fromisoformat(self.issue_date)
        if isinstance(self.creation_timestamp, str):
            self.creation_timestamp = datetime.fromisoformat(self.creation_timestamp)
        if isinstance(self.modification_timestamp, str):
            self.modification_timestamp = datetime.fromisoformat(self.modification_timestamp)


@dataclass
class SignatureAnalysis:
    """Analysis of signature authenticity"""
    signature_id: str
    claimed_signer: str
    signature_date: datetime
    
    # Comparison with known signatures
    reference_signatures_available: bool = False
    similarity_score: float = 0.0  # 0-1, if comparison available
    
    # Physical analysis
    pressure_variation: Optional[str] = None  # "consistent", "inconsistent", "unknown"
    stroke_confidence: Optional[str] = None  # "confident", "hesitant", "traced"
    ink_consistency: Optional[str] = None
    
    # Forensic findings
    forgery_indicators: List[str] = field(default_factory=list)
    is_authentic: bool = True
    confidence: float = 0.5  # 0-1


@dataclass
class StampAnalysis:
    """Analysis of official stamp/seal"""
    stamp_id: str
    claimed_authority: str
    stamp_type: str  # "embossed", "ink", "digital"
    
    # Template matching
    template_available: bool = False
    template_match_score: float = 0.0  # 0-1
    
    # Physical properties
    impression_quality: Optional[str] = None  # "sharp", "blurry", "irregular"
    ink_type_correct: Optional[bool] = None
    alignment_correct: bool = True
    
    # Forensic findings
    forgery_indicators: List[str] = field(default_factory=list)
    is_authentic: bool = True
    confidence: float = 0.5


@dataclass
class DocumentForensicAnalysis:
    """Complete forensic analysis of a document"""
    metadata: DocumentMetadata
    authenticity_level: AuthenticityLevel
    authenticity_score: float  # 0-1, higher = more likely authentic
    
    # Detected issues
    forgery_indicators: List[Tuple[ForgeryIndicator, str]] = field(default_factory=list)
    temporal_inconsistencies: List[str] = field(default_factory=list)
    authority_issues: List[str] = field(default_factory=list)
    
    # Component analyses
    signature_analyses: List[SignatureAnalysis] = field(default_factory=list)
    stamp_analyses: List[StampAnalysis] = field(default_factory=list)
    
    # Cross-verification
    cross_references_verified: int = 0
    cross_references_failed: int = 0
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    expert_review_required: bool = False
    
    # Detailed findings
    findings: Dict[str, Any] = field(default_factory=dict)


class DocumentForensicsAnalyzer:
    """
    Document Forensics Analyzer
    
    Implements document authentication techniques from Medici investigation:
    - Anachronistic font detection (fonts that didn't exist at claimed date)
    - Metadata backdating detection (creation date after claimed date)
    - Signature comparison and forgery detection
    - Official stamp/seal verification
    - Authority validation (did claimed issuer exist/have authority?)
    - Cross-reference verification (do cited documents exist?)
    - Template matching (does format match known genuine documents?)
    """
    
    # Known anachronistic fonts (font name -> first available year)
    FONT_AVAILABILITY = {
        "arial": 1982,
        "calibri": 2007,
        "times new roman": 1932,
        "helvetica": 1957,
        "comic sans": 1994,
        "verdana": 1996,
        "georgia": 1993,
        "trebuchet": 1996,
        "courier new": 1955,
        "palatino": 1948
    }
    
    # Standard security features by era
    SECURITY_FEATURES_BY_ERA = {
        "pre_1980": ["watermark"],
        "1980_1990": ["watermark", "microprinting"],
        "1990_2000": ["watermark", "microprinting", "security_thread"],
        "2000_2010": ["watermark", "microprinting", "security_thread", "hologram"],
        "2010_plus": ["watermark", "microprinting", "security_thread", "hologram", "uv_features"]
    }
    
    # Common fake authority patterns (from Medici case)
    FAKE_AUTHORITY_PATTERNS = [
        r"department\s+of\s+antiquities\s+\(private\)",
        r"swiss\s+cultural\s+ministry",  # Switzerland has cantonal, not federal
        r"international\s+export\s+office",  # Too vague
        r"private\s+authentication\s+board",
        r"collector's\s+registry"
    ]
    
    def __init__(self):
        self.analysis_count = 0
        self.forgery_detections = 0
        self.authentic_confirmations = 0
    
    def analyze_document(self, metadata: DocumentMetadata) -> DocumentForensicAnalysis:
        """
        Perform comprehensive forensic analysis of document.
        
        Args:
            metadata: DocumentMetadata object
            
        Returns:
            DocumentForensicAnalysis with findings
        """
        self.analysis_count += 1
        
        # Initialize analysis
        analysis = DocumentForensicAnalysis(
            metadata=metadata,
            authenticity_level=AuthenticityLevel.UNCERTAIN,
            authenticity_score=0.5
        )
        
        # Run all forensic tests
        self._check_temporal_consistency(metadata, analysis)
        self._detect_anachronistic_fonts(metadata, analysis)
        self._verify_authority(metadata, analysis)
        self._check_security_features(metadata, analysis)
        self._analyze_digital_metadata(metadata, analysis)
        self._check_reference_validity(metadata, analysis)
        self._detect_template_anomalies(metadata, analysis)
        self._analyze_language_consistency(metadata, analysis)
        
        # Calculate overall authenticity
        analysis.authenticity_score = self._calculate_authenticity_score(analysis)
        analysis.authenticity_level = self._determine_authenticity_level(analysis.authenticity_score)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        # Update statistics
        if analysis.authenticity_level in [AuthenticityLevel.FORGED, AuthenticityLevel.LIKELY_FORGED]:
            self.forgery_detections += 1
        elif analysis.authenticity_level in [AuthenticityLevel.AUTHENTIC, AuthenticityLevel.LIKELY_AUTHENTIC]:
            self.authentic_confirmations += 1
        
        return analysis
    
    def _check_temporal_consistency(self, metadata: DocumentMetadata,
                                    analysis: DocumentForensicAnalysis) -> None:
        """Check for temporal inconsistencies (backdating)"""
        # Check digital timestamps vs claimed date
        if metadata.creation_timestamp and metadata.issue_date:
            days_diff = (metadata.creation_timestamp - metadata.issue_date).days
            
            # If file created significantly after claimed issue date
            if days_diff > 365:  # More than 1 year
                analysis.temporal_inconsistencies.append(
                    f"Document claims issue date {metadata.issue_date.year}, "
                    f"but digital file created {metadata.creation_timestamp.year}. "
                    f"Likely backdated forgery."
                )
                analysis.forgery_indicators.append((
                    ForgeryIndicator.BACKDATED_METADATA,
                    f"{days_diff} day gap between claimed date and file creation"
                ))
            
            # If file created before claimed date (clock issues aside)
            elif days_diff < -30:  # 30 day tolerance
                analysis.temporal_inconsistencies.append(
                    f"File created before claimed issue date - metadata manipulation"
                )
        
        # Check modification timestamp
        if metadata.modification_timestamp and metadata.creation_timestamp:
            if metadata.modification_timestamp < metadata.creation_timestamp:
                analysis.temporal_inconsistencies.append(
                    "File modification timestamp before creation timestamp - forensic red flag"
                )
                analysis.forgery_indicators.append((
                    ForgeryIndicator.DIGITAL_MANIPULATION,
                    "Timestamp manipulation detected"
                ))
    
    def _detect_anachronistic_fonts(self, metadata: DocumentMetadata,
                                    analysis: DocumentForensicAnalysis) -> None:
        """Detect fonts that didn't exist at claimed document date"""
        if not metadata.font_families:
            return
        
        for font in metadata.font_families:
            font_lower = font.lower()
            
            # Check against known font availability
            for known_font, available_year in self.FONT_AVAILABILITY.items():
                if known_font in font_lower:
                    if metadata.issue_date.year < available_year:
                        analysis.forgery_indicators.append((
                            ForgeryIndicator.ANACHRONISTIC_FONT,
                            f"Font '{font}' used in document dated {metadata.issue_date.year}, "
                            f"but font not available until {available_year}. Clear forgery."
                        ))
        
        # Famous example: Calibri in 2006 documents (wasn't available until 2007)
        if any("calibri" in f.lower() for f in metadata.font_families):
            if metadata.issue_date.year < 2007:
                analysis.forgery_indicators.append((
                    ForgeryIndicator.ANACHRONISTIC_FONT,
                    f"CRITICAL: Calibri font in {metadata.issue_date.year} document. "
                    f"Calibri released 2007. Famous forgery indicator."
                ))
    
    def _verify_authority(self, metadata: DocumentMetadata,
                         analysis: DocumentForensicAnalysis) -> None:
        """Verify issuing authority is legitimate"""
        authority_lower = metadata.issuing_authority.lower()
        
        # Check against fake authority patterns
        for pattern in self.FAKE_AUTHORITY_PATTERNS:
            if re.search(pattern, authority_lower, re.IGNORECASE):
                analysis.authority_issues.append(
                    f"Suspicious authority pattern: '{metadata.issuing_authority}' matches known fake authority"
                )
                analysis.forgery_indicators.append((
                    ForgeryIndicator.AUTHORITY_INVALID,
                    f"Authority '{metadata.issuing_authority}' matches forgery pattern"
                ))
        
        # Check for overly vague authorities
        vague_terms = ["private", "international", "independent", "unofficial"]
        if any(term in authority_lower for term in vague_terms):
            analysis.authority_issues.append(
                f"Vague authority name: '{metadata.issuing_authority}' - requires verification"
            )
        
        # Check for specific known issues
        if "swiss cultural ministry" in authority_lower:
            analysis.authority_issues.append(
                "Switzerland has cantonal cultural authorities, not federal 'Swiss Cultural Ministry'. Likely fake."
            )
            analysis.forgery_indicators.append((
                ForgeryIndicator.AUTHORITY_INVALID,
                "Non-existent 'Swiss Cultural Ministry' - Switzerland uses cantonal system"
            ))
    
    def _check_security_features(self, metadata: DocumentMetadata,
                                 analysis: DocumentForensicAnalysis) -> None:
        """Check if document has appropriate security features for era"""
        if not metadata.issue_date:
            return
        
        # Determine expected security features by era
        year = metadata.issue_date.year
        if year < 1980:
            expected_era = "pre_1980"
        elif year < 1990:
            expected_era = "1980_1990"
        elif year < 2000:
            expected_era = "1990_2000"
        elif year < 2010:
            expected_era = "2000_2010"
        else:
            expected_era = "2010_plus"
        
        expected_features = self.SECURITY_FEATURES_BY_ERA.get(expected_era, [])
        
        # Check for missing features
        missing_features = []
        feature_map = {
            "watermark": metadata.watermark_present,
            "microprinting": metadata.microprinting,
            "security_thread": metadata.security_thread,
            "hologram": metadata.hologram_present,
            "uv_features": metadata.uv_features
        }
        
        for feature in expected_features:
            if not feature_map.get(feature, False):
                missing_features.append(feature)
        
        if missing_features:
            analysis.forgery_indicators.append((
                ForgeryIndicator.MISSING_SECURITY_FEATURES,
                f"Missing security features for {year} document: {', '.join(missing_features)}. "
                f"Expected features: {', '.join(expected_features)}"
            ))
    
    def _analyze_digital_metadata(self, metadata: DocumentMetadata,
                                  analysis: DocumentForensicAnalysis) -> None:
        """Analyze digital file metadata for manipulation"""
        if not metadata.exif_data:
            return
        
        # Check for metadata stripping (suspicious)
        if metadata.file_format in ["pdf", "jpg", "png"]:
            if len(metadata.exif_data) < 3:
                analysis.forgery_indicators.append((
                    ForgeryIndicator.DIGITAL_MANIPULATION,
                    "Minimal EXIF metadata - may indicate deliberate stripping to hide manipulation"
                ))
        
        # Check for software signatures
        software = metadata.exif_data.get("Software", "").lower()
        creator = metadata.exif_data.get("Creator", "").lower()
        
        # Image manipulation software
        manipulation_tools = ["photoshop", "gimp", "paint.net", "pixlr", "affinity"]
        if any(tool in software or tool in creator for tool in manipulation_tools):
            analysis.forgery_indicators.append((
                ForgeryIndicator.DIGITAL_MANIPULATION,
                f"Document created/modified with image manipulation software: {software or creator}"
            ))
        
        # Check for GPS coordinates (suspicious in official documents)
        if "GPSLatitude" in metadata.exif_data or "GPSLongitude" in metadata.exif_data:
            analysis.findings["gps_data"] = "Document contains GPS metadata - unusual for official documents"
    
    def _check_reference_validity(self, metadata: DocumentMetadata,
                                  analysis: DocumentForensicAnalysis) -> None:
        """Check if cited references/authorities are valid"""
        # This would integrate with external databases in production
        # For now, check for suspicious patterns
        
        for ref in metadata.reference_numbers:
            # Check format validity
            if len(ref) < 5:  # Too short to be legitimate
                analysis.forgery_indicators.append((
                    ForgeryIndicator.SEQUENTIAL_ANOMALY,
                    f"Reference number '{ref}' suspiciously short - likely fabricated"
                ))
            
            # Check for sequential patterns that are too simple
            if re.match(r"^\d+$", ref) and len(ref) <= 6:
                analysis.findings["simple_reference"] = f"Simple sequential reference {ref} - verify authenticity"
    
    def _detect_template_anomalies(self, metadata: DocumentMetadata,
                                   analysis: DocumentForensicAnalysis) -> None:
        """Detect deviations from standard document templates"""
        # Check for language consistency in official documents
        if metadata.document_class in [DocumentClass.EXPORT_LICENSE, DocumentClass.CUSTOMS_DECLARATION]:
            # Official documents should use formal language
            informal_markers = ["gonna", "wanna", "can't", "won't", "etc."]
            text_lower = metadata.text_extracted.lower()
            
            for marker in informal_markers:
                if marker in text_lower:
                    analysis.forgery_indicators.append((
                        ForgeryIndicator.LANGUAGE_INCONSISTENCY,
                        f"Informal language '{marker}' in official document - likely forgery"
                    ))
    
    def _analyze_language_consistency(self, metadata: DocumentMetadata,
                                      analysis: DocumentForensicAnalysis) -> None:
        """Check for language inconsistencies"""
        if not metadata.text_extracted:
            return
        
        # Check for mixed languages (suspicious in official docs)
        # This is simplified - production would use NLP
        text = metadata.text_extracted
        
        # Check for common translation artifacts
        translation_artifacts = [
            "Google Translate",
            "machine translation",
            "translated by",
            "[sic]"
        ]
        
        for artifact in translation_artifacts:
            if artifact.lower() in text.lower():
                analysis.forgery_indicators.append((
                    ForgeryIndicator.LANGUAGE_INCONSISTENCY,
                    f"Translation artifact detected: '{artifact}' - document may be hastily forged"
                ))
    
    def _calculate_authenticity_score(self, analysis: DocumentForensicAnalysis) -> float:
        """Calculate overall authenticity score (0-1, higher = more authentic)"""
        score = 1.0  # Start assuming authentic
        
        # Deduct for forgery indicators
        deductions = {
            ForgeryIndicator.ANACHRONISTIC_FONT: 0.40,  # Critical
            ForgeryIndicator.BACKDATED_METADATA: 0.35,  # Critical
            ForgeryIndicator.AUTHORITY_INVALID: 0.30,
            ForgeryIndicator.DIGITAL_MANIPULATION: 0.25,
            ForgeryIndicator.MISSING_SECURITY_FEATURES: 0.20,
            ForgeryIndicator.SIGNATURE_MISMATCH: 0.30,
            ForgeryIndicator.STAMP_FORGERY: 0.25,
            ForgeryIndicator.TEMPLATE_MISMATCH: 0.15,
            ForgeryIndicator.LANGUAGE_INCONSISTENCY: 0.10,
            ForgeryIndicator.SEQUENTIAL_ANOMALY: 0.10,
            ForgeryIndicator.CROSS_REFERENCE_FAILURE: 0.20
        }
        
        for indicator, _ in analysis.forgery_indicators:
            score -= deductions.get(indicator, 0.05)
        
        # Additional deductions
        if len(analysis.temporal_inconsistencies) > 0:
            score -= 0.15 * len(analysis.temporal_inconsistencies)
        
        if len(analysis.authority_issues) > 1:
            score -= 0.10
        
        # Cross-reference failures
        if analysis.cross_references_failed > 0:
            failure_rate = analysis.cross_references_failed / max(1, analysis.cross_references_verified + analysis.cross_references_failed)
            score -= 0.25 * failure_rate
        
        return max(0.0, min(1.0, score))
    
    def _determine_authenticity_level(self, score: float) -> AuthenticityLevel:
        """Determine authenticity level from score"""
        if score >= 0.85:
            return AuthenticityLevel.AUTHENTIC
        elif score >= 0.65:
            return AuthenticityLevel.LIKELY_AUTHENTIC
        elif score >= 0.35:
            return AuthenticityLevel.UNCERTAIN
        elif score >= 0.15:
            return AuthenticityLevel.LIKELY_FORGED
        else:
            return AuthenticityLevel.FORGED
    
    def _generate_recommendations(self, analysis: DocumentForensicAnalysis) -> None:
        """Generate actionable recommendations"""
        if analysis.authenticity_level in [AuthenticityLevel.FORGED, AuthenticityLevel.LIKELY_FORGED]:
            analysis.expert_review_required = True
            analysis.recommendations.append(
                "URGENT: Document shows strong indicators of forgery. Reject or escalate for expert forensic analysis."
            )
        
        if any(indicator == ForgeryIndicator.ANACHRONISTIC_FONT for indicator, _ in analysis.forgery_indicators):
            analysis.recommendations.append(
                "Anachronistic font detected - definitive forgery indicator. Document is backdated."
            )
        
        if len(analysis.authority_issues) > 0:
            analysis.recommendations.append(
                "Verify issuing authority with independent sources (embassy, government database)"
            )
        
        if len(analysis.temporal_inconsistencies) > 0:
            analysis.recommendations.append(
                "Request original physical document for direct inspection (not scan/copy)"
            )
        
        if analysis.authenticity_level == AuthenticityLevel.UNCERTAIN:
            analysis.expert_review_required = True
            analysis.recommendations.append(
                "Insufficient evidence for definitive assessment. Require additional documentation or expert analysis."
            )
    
    def analyze_signature(self, signature_analysis: SignatureAnalysis) -> None:
        """
        Analyze signature authenticity.
        
        In production, would use computer vision and signature comparison algorithms.
        This is a simplified version.
        """
        # Check for common forgery indicators
        if signature_analysis.stroke_confidence == "traced":
            signature_analysis.forgery_indicators.append("Traced signature (lack of natural variation)")
            signature_analysis.is_authentic = False
            signature_analysis.confidence = 0.2
        
        if signature_analysis.pressure_variation == "inconsistent":
            signature_analysis.forgery_indicators.append("Inconsistent pressure (multiple signing sessions)")
            signature_analysis.confidence *= 0.7
        
        # If reference available, use similarity score
        if signature_analysis.reference_signatures_available:
            if signature_analysis.similarity_score < 0.60:
                signature_analysis.is_authentic = False
                signature_analysis.forgery_indicators.append(
                    f"Low similarity to reference signatures ({signature_analysis.similarity_score:.0%})"
                )
                signature_analysis.confidence = signature_analysis.similarity_score
    
    def analyze_stamp(self, stamp_analysis: StampAnalysis) -> None:
        """
        Analyze official stamp/seal authenticity.
        
        In production, would use template matching and image forensics.
        """
        # Check template matching if available
        if stamp_analysis.template_available:
            if stamp_analysis.template_match_score < 0.70:
                stamp_analysis.is_authentic = False
                stamp_analysis.forgery_indicators.append(
                    f"Stamp does not match official template ({stamp_analysis.template_match_score:.0%} match)"
                )
                stamp_analysis.confidence = stamp_analysis.template_match_score
        
        # Check physical properties
        if stamp_analysis.impression_quality == "blurry":
            stamp_analysis.forgery_indicators.append("Blurry impression - may be photocopied/scanned forgery")
            stamp_analysis.confidence *= 0.8
        
        if stamp_analysis.ink_type_correct is False:
            stamp_analysis.forgery_indicators.append("Incorrect ink type for claimed authority")
            stamp_analysis.is_authentic = False
            stamp_analysis.confidence *= 0.5
    
    def batch_analyze(self, documents: List[DocumentMetadata]) -> List[DocumentForensicAnalysis]:
        """Analyze multiple documents in batch"""
        results = []
        for doc in documents:
            results.append(self.analyze_document(doc))
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_analyses": self.analysis_count,
            "forgery_detections": self.forgery_detections,
            "authentic_confirmations": self.authentic_confirmations,
            "forgery_rate": self.forgery_detections / self.analysis_count if self.analysis_count > 0 else 0.0
        }


# Example usage and testing
if __name__ == "__main__":
    print("=" * 80)
    print("DOCUMENT FORENSICS ANALYZER - Test Cases")
    print("Based on Medici Conspiracy Investigation Techniques")
    print("=" * 80)
    
    analyzer = DocumentForensicsAnalyzer()
    
    # Test Case 1: Forged export license (backdated with Calibri font)
    print("\n" + "=" * 80)
    print("TEST CASE 1: Suspicious Export License (Calibri Forgery)")
    print("=" * 80)
    
    doc1 = DocumentMetadata(
        document_id="EXP-2005-12345",
        document_class=DocumentClass.EXPORT_LICENSE,
        issuing_authority="Swiss Cultural Ministry",  # Fake authority
        issue_date=datetime(2005, 6, 15),
        font_families=["Calibri", "Arial"],  # Calibri didn't exist in 2005!
        creation_timestamp=datetime(2018, 3, 20),  # Created 13 years after claimed date
        file_format="pdf",
        watermark_present=False,  # Missing for official document
        exif_data={"Software": "Adobe Photoshop CC"}  # Manipulation tool
    )
    
    analysis1 = analyzer.analyze_document(doc1)
    
    print(f"\nDocument: {doc1.document_id}")
    print(f"Claimed Authority: {doc1.issuing_authority}")
    print(f"Claimed Date: {doc1.issue_date.date()}")
    print(f"\nAuthenticity Assessment:")
    print(f"  Level: {analysis1.authenticity_level.value.upper()}")
    print(f"  Score: {analysis1.authenticity_score:.2f}")
    print(f"\nForgery Indicators: {len(analysis1.forgery_indicators)}")
    for indicator, explanation in analysis1.forgery_indicators:
        print(f"  • [{indicator.value}] {explanation}")
    
    print(f"\nTemporal Inconsistencies: {len(analysis1.temporal_inconsistencies)}")
    for issue in analysis1.temporal_inconsistencies:
        print(f"  • {issue}")
    
    print(f"\nAuthority Issues: {len(analysis1.authority_issues)}")
    for issue in analysis1.authority_issues:
        print(f"  • {issue}")
    
    print(f"\nRecommendations:")
    for rec in analysis1.recommendations:
        print(f"  • {rec}")
    
    # Test Case 2: Authentic document
    print("\n" + "=" * 80)
    print("TEST CASE 2: Legitimate Customs Declaration")
    print("=" * 80)
    
    doc2 = DocumentMetadata(
        document_id="CUST-1995-45678",
        document_class=DocumentClass.CUSTOMS_DECLARATION,
        issuing_authority="US Customs and Border Protection",
        issue_date=datetime(1995, 8, 10),
        font_families=["Times New Roman", "Courier"],
        creation_timestamp=datetime(1995, 8, 10),
        file_format="pdf",
        watermark_present=True,
        microprinting=True,
        reference_numbers=["CBP-1995-0045678", "PORT-NY-12345"]
    )
    
    analysis2 = analyzer.analyze_document(doc2)
    
    print(f"\nDocument: {doc2.document_id}")
    print(f"Claimed Authority: {doc2.issuing_authority}")
    print(f"Claimed Date: {doc2.issue_date.date()}")
    print(f"\nAuthenticity Assessment:")
    print(f"  Level: {analysis2.authenticity_level.value.upper()}")
    print(f"  Score: {analysis2.authenticity_score:.2f}")
    print(f"\nForgery Indicators: {len(analysis2.forgery_indicators)}")
    if analysis2.forgery_indicators:
        for indicator, explanation in analysis2.forgery_indicators:
            print(f"  • [{indicator.value}] {explanation}")
    else:
        print("  None detected - document appears authentic")
    
    # Test Case 3: Backdated invoice
    print("\n" + "=" * 80)
    print("TEST CASE 3: Backdated Gallery Invoice")
    print("=" * 80)
    
    doc3 = DocumentMetadata(
        document_id="INV-1988-001",
        document_class=DocumentClass.INVOICE,
        issuing_authority="Private Authentication Board",  # Vague/fake
        issue_date=datetime(1988, 3, 20),
        font_families=["Arial", "Verdana"],  # Verdana from 1996!
        creation_timestamp=datetime(2010, 5, 15),  # 22 years later
        modification_timestamp=datetime(2010, 5, 14),  # Before creation!
        file_format="pdf",
        watermark_present=False,
        exif_data={"Creator": "Scanner"}  # Minimal metadata
    )
    
    analysis3 = analyzer.analyze_document(doc3)
    
    print(f"\nDocument: {doc3.document_id}")
    print(f"Claimed Authority: {doc3.issuing_authority}")
    print(f"Claimed Date: {doc3.issue_date.date()}")
    print(f"File Created: {doc3.creation_timestamp.date() if doc3.creation_timestamp else 'Unknown'}")
    print(f"\nAuthenticity Assessment:")
    print(f"  Level: {analysis3.authenticity_level.value.upper()}")
    print(f"  Score: {analysis3.authenticity_score:.2f}")
    print(f"\nForgery Indicators: {len(analysis3.forgery_indicators)}")
    for indicator, explanation in analysis3.forgery_indicators:
        print(f"  • [{indicator.value}] {explanation}")
    
    # Statistics
    print("\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    stats = analyzer.get_statistics()
    print(f"Total Analyses: {stats['total_analyses']}")
    print(f"Forgery Detections: {stats['forgery_detections']}")
    print(f"Authentic Confirmations: {stats['authentic_confirmations']}")
    print(f"Forgery Rate: {stats['forgery_rate']:.1%}")
    
    print("\n✅ Document Forensics Analyzer: OPERATIONAL")
