"""
Module 105: Field QAQC Core

Construction-specific quality assurance and quality control.
Defect detection, severity scoring, and code compliance validation.

From aidev.md:
- Defect classification with confidence scoring
- Severity assessment: Minor → Critical
- Multi-modal input: Vision + telemetry + BIM
- Code compliance: ACI-318, IBC, OSHA
- Confidence thresholding for auto-approval
- HITL escalation for low-confidence cases
"""

from core.intelligence.llm_logic.field_qaqc.core import (
    FieldQAQCModule,
    DefectDetection,
    InspectionReport,
    InspectionType,
    DefectCategory,
    DefectType,
    SeverityLevel,
    InspectionStatus,
)

from core.intelligence.llm_logic.field_qaqc.compliance_checker import (
    ComplianceChecker,
    ComplianceRule,
    ComplianceViolation,
    ComplianceStandard,
)

__all__ = [
    # Core
    "FieldQAQCModule",
    "DefectDetection",
    "InspectionReport",
    "InspectionType",
    "DefectCategory",
    "DefectType",
    "SeverityLevel",
    "InspectionStatus",
    
    # Compliance
    "ComplianceChecker",
    "ComplianceRule",
    "ComplianceViolation",
    "ComplianceStandard",
]
