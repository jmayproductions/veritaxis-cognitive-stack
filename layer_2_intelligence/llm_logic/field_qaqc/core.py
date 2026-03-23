"""
Module 105: Field QAQC Core

Construction-specific quality assurance and quality control.
Defect detection, severity scoring, and code compliance validation.

From aidev.md:
- Defect classification: Cracks, spalling, misalignment, corrosion
- Severity scoring: Minor → Critical with code compliance
- Multi-modal input: Vision + telemetry + BIM context
- Confidence thresholding: Auto-approve, escalate, or reject
- Code compliance: ACI-318, IBC, OSHA standards
"""

from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime

# Try to import BaseModule from core.intelligence, fallback to creating a base class
try:
    from core.intelligence.base_module import BaseModule
except (ImportError, ModuleNotFoundError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except (ImportError, ModuleNotFoundError):
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class InspectionType(Enum):
    """Types of construction inspections"""
    CONCRETE_POUR = "concrete_pour"
    FORMWORK = "formwork"
    REBAR = "rebar"
    STRUCTURAL = "structural"
    WELDING = "welding"
    MASONRY = "masonry"
    FINISHING = "finishing"
    SAFETY = "safety"


class DefectCategory(Enum):
    """High-level defect categories"""
    STRUCTURAL = "structural"  # Load-bearing issues
    COSMETIC = "cosmetic"  # Appearance only
    SAFETY = "safety"  # Worker/public safety
    COMPLIANCE = "compliance"  # Code violations
    WORKMANSHIP = "workmanship"  # Quality issues


class DefectType(Enum):
    """Specific construction defect types"""
    # Concrete defects
    CRACK_STRUCTURAL = "crack_structural"
    CRACK_SURFACE = "crack_surface"
    SPALLING = "spalling"
    HONEYCOMBING = "honeycombing"
    COLD_JOINT = "cold_joint"
    SEGREGATION = "segregation"
    VOIDS = "voids"
    
    # Alignment defects
    MISALIGNMENT = "misalignment"
    OUT_OF_PLUMB = "out_of_plumb"
    OUT_OF_LEVEL = "out_of_level"
    
    # Material defects
    CORROSION = "corrosion"
    RUST_STAINING = "rust_staining"
    EFFLORESCENCE = "efflorescence"
    
    # Installation defects
    IMPROPER_SPACING = "improper_spacing"
    INSUFFICIENT_COVER = "insufficient_cover"
    EXPOSED_REBAR = "exposed_rebar"
    POOR_CONSOLIDATION = "poor_consolidation"
    
    # Safety defects
    UNSAFE_CONDITION = "unsafe_condition"
    MISSING_SAFETY_EQUIPMENT = "missing_safety_equipment"
    FALL_HAZARD = "fall_hazard"


class SeverityLevel(Enum):
    """Defect severity levels"""
    MINOR = "minor"  # Cosmetic, no structural impact
    MODERATE = "moderate"  # Requires repair, not urgent
    MAJOR = "major"  # Significant issue, repair soon
    CRITICAL = "critical"  # Immediate safety/structural concern


class InspectionStatus(Enum):
    """Inspection result status"""
    APPROVED = "approved"
    APPROVED_WITH_COMMENTS = "approved_with_comments"
    REJECTED = "rejected"
    ESCALATED = "escalated"
    PENDING = "pending"


@dataclass
class DefectDetection:
    """Individual defect detection"""
    detection_id: str
    defect_type: DefectType
    category: DefectCategory
    severity: SeverityLevel
    confidence: float
    location: Dict[str, Any]  # X, Y, Z coordinates
    dimensions: Dict[str, float]  # Width, height, depth
    description: str
    evidence: List[str]  # Image/video paths
    detected_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InspectionReport:
    """Complete inspection report"""
    report_id: str
    inspection_type: InspectionType
    asset_id: str
    inspector_id: str
    defects: List[DefectDetection]
    overall_status: InspectionStatus
    compliance_checks: Dict[str, bool]
    confidence_score: float
    recommendation: str
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class FieldQAQCModule(BaseModule):
    """
    Field QAQC core module for construction inspection
    
    Features:
    - Defect classification with confidence scoring
    - Severity assessment based on dimensions and context
    - Multi-modal input (vision + telemetry + BIM)
    - Confidence thresholding for auto-approval
    - Code compliance validation
    - HITL escalation for low-confidence cases
    
    From aidev.md:
    - Auto-approve at >85% confidence
    - Escalate at 70-85% confidence
    - Reject at <70% confidence
    - Track rejection patterns for model retraining
    """
    
    def __init__(
        self,
        auto_approve_threshold: float = 0.85,
        escalation_threshold: float = 0.70,
        enable_compliance_checks: bool = True
    ):
        super().__init__()
        
        self.auto_approve_threshold = auto_approve_threshold
        self.escalation_threshold = escalation_threshold
        self.enable_compliance_checks = enable_compliance_checks
        
        # Storage
        self._detections: Dict[str, DefectDetection] = {}
        self._reports: Dict[str, InspectionReport] = {}
        
        # Statistics
        self._stats = {
            "total_inspections": 0,
            "auto_approved": 0,
            "escalated": 0,
            "rejected": 0,
            "defects_found": 0,
        }
        
        self.logger.info(
            f"FieldQAQCModule initialized "
            f"(auto_approve={auto_approve_threshold}, escalate={escalation_threshold})"
        )
    
    def classify_defect(
        self,
        image_path: str,
        inspection_type: InspectionType,
        location: Dict[str, Any],
        bim_context: Optional[Dict[str, Any]] = None,
        telemetry: Optional[Dict[str, Any]] = None
    ) -> DefectDetection:
        """
        Classify defect from image with multi-modal context
        
        Args:
            image_path: Path to defect image
            inspection_type: Type of inspection
            location: Spatial coordinates
            bim_context: BIM object context
            telemetry: Sensor telemetry data
        
        Returns:
            Defect detection result
        """
        detection_id = f"det_{len(self._detections) + 1:08d}"
        
        # Simulated classification (production would use vision model)
        defect_type, confidence = self._simulate_classification(
            inspection_type,
            bim_context,
            telemetry
        )
        
        # Determine category
        category = self._get_defect_category(defect_type)
        
        # Assess severity
        severity = self._assess_severity(
            defect_type,
            dimensions={"width": 0.05, "height": 0.05, "depth": 0.02},
            bim_context=bim_context
        )
        
        detection = DefectDetection(
            detection_id=detection_id,
            defect_type=defect_type,
            category=category,
            severity=severity,
            confidence=confidence,
            location=location,
            dimensions={"width": 0.05, "height": 0.05, "depth": 0.02},
            description=f"{defect_type.value} detected with {confidence:.1%} confidence",
            evidence=[image_path],
            metadata={
                "inspection_type": inspection_type.value,
                "bim_context": bim_context or {},
                "telemetry": telemetry or {}
            }
        )
        
        self._detections[detection_id] = detection
        self._stats["defects_found"] += 1
        
        self.logger.info(
            f"Classified defect: {defect_type.value} "
            f"(severity={severity.value}, confidence={confidence:.2f})"
        )
        
        return detection
    
    def _simulate_classification(
        self,
        inspection_type: InspectionType,
        bim_context: Optional[Dict[str, Any]],
        telemetry: Optional[Dict[str, Any]]
    ) -> Tuple[DefectType, float]:
        """Simulate defect classification (placeholder for ML model)"""
        import random
        
        # Map inspection type to likely defects
        type_defects = {
            InspectionType.CONCRETE_POUR: [
                DefectType.CRACK_SURFACE,
                DefectType.HONEYCOMBING,
                DefectType.SEGREGATION,
                DefectType.COLD_JOINT
            ],
            InspectionType.REBAR: [
                DefectType.IMPROPER_SPACING,
                DefectType.INSUFFICIENT_COVER,
                DefectType.EXPOSED_REBAR,
                DefectType.CORROSION
            ],
            InspectionType.STRUCTURAL: [
                DefectType.CRACK_STRUCTURAL,
                DefectType.SPALLING,
                DefectType.MISALIGNMENT
            ],
            InspectionType.SAFETY: [
                DefectType.UNSAFE_CONDITION,
                DefectType.MISSING_SAFETY_EQUIPMENT,
                DefectType.FALL_HAZARD
            ]
        }
        
        defects = type_defects.get(inspection_type, [DefectType.CRACK_SURFACE])
        defect_type = random.choice(defects)
        
        # Simulate confidence (higher with BIM/telemetry context)
        base_confidence = random.uniform(0.65, 0.95)
        
        if bim_context:
            base_confidence += 0.05  # BIM context helps
        if telemetry:
            base_confidence += 0.03  # Telemetry helps
        
        confidence = min(0.99, base_confidence)
        
        return defect_type, confidence
    
    def _get_defect_category(self, defect_type: DefectType) -> DefectCategory:
        """Get high-level category for defect type"""
        structural_defects = {
            DefectType.CRACK_STRUCTURAL,
            DefectType.SPALLING,
            DefectType.INSUFFICIENT_COVER,
            DefectType.EXPOSED_REBAR
        }
        
        safety_defects = {
            DefectType.UNSAFE_CONDITION,
            DefectType.MISSING_SAFETY_EQUIPMENT,
            DefectType.FALL_HAZARD
        }
        
        compliance_defects = {
            DefectType.IMPROPER_SPACING,
            DefectType.OUT_OF_PLUMB,
            DefectType.OUT_OF_LEVEL
        }
        
        if defect_type in structural_defects:
            return DefectCategory.STRUCTURAL
        elif defect_type in safety_defects:
            return DefectCategory.SAFETY
        elif defect_type in compliance_defects:
            return DefectCategory.COMPLIANCE
        else:
            return DefectCategory.WORKMANSHIP
    
    def _assess_severity(
        self,
        defect_type: DefectType,
        dimensions: Dict[str, float],
        bim_context: Optional[Dict[str, Any]]
    ) -> SeverityLevel:
        """Assess defect severity based on dimensions and context"""
        width = dimensions.get("width", 0.0)
        
        # Crack severity by width (ACI-318 guidelines)
        if defect_type in [DefectType.CRACK_STRUCTURAL, DefectType.CRACK_SURFACE]:
            if width < 0.003:  # <3mm
                return SeverityLevel.MINOR
            elif width < 0.006:  # <6mm
                return SeverityLevel.MODERATE
            elif width < 0.013:  # <13mm
                return SeverityLevel.MAJOR
            else:
                return SeverityLevel.CRITICAL
        
        # Safety defects are always major or critical
        if defect_type in [
            DefectType.UNSAFE_CONDITION,
            DefectType.FALL_HAZARD,
            DefectType.EXPOSED_REBAR
        ]:
            return SeverityLevel.CRITICAL
        
        # Structural defects default to major
        if defect_type in [DefectType.SPALLING, DefectType.HONEYCOMBING]:
            return SeverityLevel.MAJOR
        
        # Default assessment
        if width < 0.05:
            return SeverityLevel.MINOR
        elif width < 0.15:
            return SeverityLevel.MODERATE
        else:
            return SeverityLevel.MAJOR
    
    def create_inspection_report(
        self,
        inspection_type: InspectionType,
        asset_id: str,
        inspector_id: str,
        defects: List[DefectDetection],
        compliance_checks: Optional[Dict[str, bool]] = None
    ) -> InspectionReport:
        """
        Create inspection report with overall assessment
        
        Args:
            inspection_type: Type of inspection
            asset_id: Asset being inspected
            inspector_id: Inspector ID
            defects: List of detected defects
            compliance_checks: Code compliance results
        
        Returns:
            Inspection report
        """
        report_id = f"rpt_{len(self._reports) + 1:08d}"
        
        # Calculate overall confidence
        if defects:
            avg_confidence = sum(d.confidence for d in defects) / len(defects)
        else:
            avg_confidence = 1.0  # No defects = perfect
        
        # Determine status based on confidence and severity
        status = self._determine_status(defects, avg_confidence)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(defects, status)
        
        report = InspectionReport(
            report_id=report_id,
            inspection_type=inspection_type,
            asset_id=asset_id,
            inspector_id=inspector_id,
            defects=defects,
            overall_status=status,
            compliance_checks=compliance_checks or {},
            confidence_score=avg_confidence,
            recommendation=recommendation,
            metadata={
                "defect_count": len(defects),
                "critical_count": sum(1 for d in defects if d.severity == SeverityLevel.CRITICAL),
                "major_count": sum(1 for d in defects if d.severity == SeverityLevel.MAJOR)
            }
        )
        
        self._reports[report_id] = report
        self._stats["total_inspections"] += 1
        
        # Update status stats
        if status == InspectionStatus.APPROVED:
            self._stats["auto_approved"] += 1
        elif status == InspectionStatus.ESCALATED:
            self._stats["escalated"] += 1
        elif status == InspectionStatus.REJECTED:
            self._stats["rejected"] += 1
        
        self.logger.info(
            f"Created report: {report_id} "
            f"(status={status.value}, confidence={avg_confidence:.2f})"
        )
        
        return report
    
    def _determine_status(
        self,
        defects: List[DefectDetection],
        avg_confidence: float
    ) -> InspectionStatus:
        """Determine inspection status based on defects and confidence"""
        # No defects and high confidence = approved
        if not defects and avg_confidence >= self.auto_approve_threshold:
            return InspectionStatus.APPROVED
        
        # Critical defects always rejected
        has_critical = any(d.severity == SeverityLevel.CRITICAL for d in defects)
        if has_critical:
            return InspectionStatus.REJECTED
        
        # Major defects escalate for review
        has_major = any(d.severity == SeverityLevel.MAJOR for d in defects)
        if has_major:
            return InspectionStatus.ESCALATED
        
        # Confidence-based routing
        if avg_confidence >= self.auto_approve_threshold:
            # High confidence with minor defects
            if defects:
                return InspectionStatus.APPROVED_WITH_COMMENTS
            return InspectionStatus.APPROVED
        elif avg_confidence >= self.escalation_threshold:
            return InspectionStatus.ESCALATED
        else:
            return InspectionStatus.REJECTED
    
    def _generate_recommendation(
        self,
        defects: List[DefectDetection],
        status: InspectionStatus
    ) -> str:
        """Generate inspection recommendation"""
        if status == InspectionStatus.APPROVED:
            return "No defects found. Approved for next phase."
        
        if status == InspectionStatus.APPROVED_WITH_COMMENTS:
            minor_count = sum(1 for d in defects if d.severity == SeverityLevel.MINOR)
            return f"Approved with {minor_count} minor defect(s). Monitor during next phase."
        
        if status == InspectionStatus.REJECTED:
            critical = [d for d in defects if d.severity == SeverityLevel.CRITICAL]
            if critical:
                return f"REJECTED: {len(critical)} critical defect(s) found. Immediate remediation required."
            return "Rejected. Multiple defects require correction before proceeding."
        
        if status == InspectionStatus.ESCALATED:
            return "Escalated to senior inspector for review. Defects require expert assessment."
        
        return "Pending review."
    
    def get_report(self, report_id: str) -> Optional[InspectionReport]:
        """Get inspection report by ID"""
        return self._reports.get(report_id)
    
    def get_detection(self, detection_id: str) -> Optional[DefectDetection]:
        """Get defect detection by ID"""
        return self._detections.get(detection_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        total = self._stats["total_inspections"]
        
        if total > 0:
            auto_approve_rate = self._stats["auto_approved"] / total
            escalation_rate = self._stats["escalated"] / total
            rejection_rate = self._stats["rejected"] / total
        else:
            auto_approve_rate = escalation_rate = rejection_rate = 0.0
        
        return {
            **self._stats,
            "auto_approve_rate": auto_approve_rate,
            "escalation_rate": escalation_rate,
            "rejection_rate": rejection_rate,
            "avg_defects_per_inspection": (
                self._stats["defects_found"] / total if total > 0 else 0.0
            )
        }
