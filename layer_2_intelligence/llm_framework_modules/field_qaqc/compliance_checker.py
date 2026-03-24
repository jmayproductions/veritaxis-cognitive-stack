"""
Module 105: Field QAQC - Compliance Checker

Construction code compliance validation (ACI-318, IBC, OSHA).
Validates inspection results against industry standards.
"""

from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime

from core.intelligence.llm_logic.field_qaqc.core import (
    DefectDetection,
    DefectType,
    SeverityLevel,
    InspectionType
)


class ComplianceStandard(Enum):
    """Construction compliance standards"""
    ACI_318 = "aci_318"  # Concrete structures
    IBC = "ibc"  # International Building Code
    OSHA = "osha"  # Safety standards
    ASTM = "astm"  # Material testing
    AWS = "aws"  # Welding standards
    AISC = "aisc"  # Steel construction


@dataclass
class ComplianceRule:
    """Individual compliance rule"""
    rule_id: str
    standard: ComplianceStandard
    section: str
    description: str
    requirement: str
    check_function: str  # Function name to execute
    severity_if_violated: SeverityLevel
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComplianceViolation:
    """Compliance violation record"""
    violation_id: str
    rule: ComplianceRule
    detection: DefectDetection
    violation_details: str
    remediation_required: bool
    estimated_cost_impact: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)


class ComplianceChecker:
    """
    Construction code compliance checker
    
    Features:
    - ACI-318: Concrete crack limits, cover requirements
    - IBC: Structural tolerances, safety margins
    - OSHA: Safety equipment, fall protection
    - Automated rule evaluation
    - Violation tracking and reporting
    
    From aidev.md:
    - Validate against construction codes
    - Auto-flag compliance violations
    - Generate remediation recommendations
    - Track code version compliance
    """
    
    def __init__(self, enabled_standards: Optional[List[ComplianceStandard]] = None):
        self.enabled_standards = enabled_standards or [
            ComplianceStandard.ACI_318,
            ComplianceStandard.IBC,
            ComplianceStandard.OSHA
        ]
        
        self._rules: Dict[str, ComplianceRule] = {}
        self._violations: List[ComplianceViolation] = []
        
        self._initialize_rules()
    
    def _initialize_rules(self):
        """Initialize compliance rules for enabled standards"""
        if ComplianceStandard.ACI_318 in self.enabled_standards:
            self._add_aci_318_rules()
        
        if ComplianceStandard.IBC in self.enabled_standards:
            self._add_ibc_rules()
        
        if ComplianceStandard.OSHA in self.enabled_standards:
            self._add_osha_rules()
    
    def _add_aci_318_rules(self):
        """Add ACI-318 concrete code rules"""
        # Crack width limits (ACI 318-19, Section 24.3.2)
        self._rules["aci_318_crack_width"] = ComplianceRule(
            rule_id="aci_318_crack_width",
            standard=ComplianceStandard.ACI_318,
            section="24.3.2",
            description="Maximum crack width for reinforced concrete",
            requirement="Crack width < 0.41mm (0.016 in) for exterior exposure",
            check_function="check_crack_width",
            severity_if_violated=SeverityLevel.MAJOR,
            metadata={
                "max_width_mm": 0.41,
                "exposure": "exterior"
            }
        )
        
        # Concrete cover (ACI 318-19, Section 20.5.1)
        self._rules["aci_318_concrete_cover"] = ComplianceRule(
            rule_id="aci_318_concrete_cover",
            standard=ComplianceStandard.ACI_318,
            section="20.5.1",
            description="Minimum concrete cover for rebar",
            requirement="Cover >= 40mm (1.5 in) for exterior exposure",
            check_function="check_concrete_cover",
            severity_if_violated=SeverityLevel.CRITICAL,
            metadata={
                "min_cover_mm": 40,
                "location": "exterior"
            }
        )
        
        # Honeycombing tolerance
        self._rules["aci_318_honeycombing"] = ComplianceRule(
            rule_id="aci_318_honeycombing",
            standard=ComplianceStandard.ACI_318,
            section="26.12",
            description="Honeycombing not permitted in structural elements",
            requirement="No honeycombing > 25mm depth in structural concrete",
            check_function="check_honeycombing",
            severity_if_violated=SeverityLevel.CRITICAL,
            metadata={
                "max_depth_mm": 25
            }
        )
    
    def _add_ibc_rules(self):
        """Add IBC (International Building Code) rules"""
        # Structural tolerance (IBC 2021, Section 1704.3)
        self._rules["ibc_alignment_tolerance"] = ComplianceRule(
            rule_id="ibc_alignment_tolerance",
            standard=ComplianceStandard.IBC,
            section="1704.3",
            description="Vertical alignment tolerance for structural members",
            requirement="Out-of-plumb < L/500 (where L = height)",
            check_function="check_alignment",
            severity_if_violated=SeverityLevel.MAJOR,
            metadata={
                "tolerance_ratio": 1/500
            }
        )
        
        # Level tolerance
        self._rules["ibc_level_tolerance"] = ComplianceRule(
            rule_id="ibc_level_tolerance",
            standard=ComplianceStandard.IBC,
            section="1704.3",
            description="Level tolerance for horizontal structural members",
            requirement="Out-of-level < L/360 (where L = span)",
            check_function="check_level",
            severity_if_violated=SeverityLevel.MAJOR,
            metadata={
                "tolerance_ratio": 1/360
            }
        )
    
    def _add_osha_rules(self):
        """Add OSHA safety rules"""
        # Fall protection (OSHA 1926.501)
        self._rules["osha_fall_protection"] = ComplianceRule(
            rule_id="osha_fall_protection",
            standard=ComplianceStandard.OSHA,
            section="1926.501",
            description="Fall protection required at heights > 6 feet",
            requirement="Guardrails, safety nets, or personal fall arrest systems required",
            check_function="check_fall_protection",
            severity_if_violated=SeverityLevel.CRITICAL,
            metadata={
                "height_threshold_ft": 6,
                "required_systems": ["guardrails", "safety_nets", "harness"]
            }
        )
        
        # Excavation safety (OSHA 1926.651)
        self._rules["osha_excavation_safety"] = ComplianceRule(
            rule_id="osha_excavation_safety",
            standard=ComplianceStandard.OSHA,
            section="1926.651",
            description="Excavation protection for depths > 5 feet",
            requirement="Protective system (sloping, benching, or shoring) required",
            check_function="check_excavation_safety",
            severity_if_violated=SeverityLevel.CRITICAL,
            metadata={
                "depth_threshold_ft": 5
            }
        )
    
    def check_compliance(
        self,
        detection: DefectDetection,
        inspection_context: Optional[Dict[str, Any]] = None
    ) -> List[ComplianceViolation]:
        """
        Check defect against compliance rules
        
        Args:
            detection: Defect detection to check
            inspection_context: Additional context (dimensions, location, etc.)
        
        Returns:
            List of compliance violations
        """
        violations = []
        context = inspection_context or {}
        
        for rule in self._rules.values():
            # Check if rule applies to this defect
            if self._rule_applies(rule, detection):
                # Execute compliance check
                is_violation, details = self._execute_check(
                    rule,
                    detection,
                    context
                )
                
                if is_violation:
                    violation = ComplianceViolation(
                        violation_id=f"vio_{len(self._violations) + 1:06d}",
                        rule=rule,
                        detection=detection,
                        violation_details=details,
                        remediation_required=True,
                        estimated_cost_impact=self._estimate_cost_impact(rule, detection)
                    )
                    
                    violations.append(violation)
                    self._violations.append(violation)
        
        return violations
    
    def _rule_applies(self, rule: ComplianceRule, detection: DefectDetection) -> bool:
        """Check if compliance rule applies to defect"""
        # ACI-318 rules apply to concrete defects
        if rule.standard == ComplianceStandard.ACI_318:
            concrete_defects = {
                DefectType.CRACK_STRUCTURAL,
                DefectType.CRACK_SURFACE,
                DefectType.HONEYCOMBING,
                DefectType.INSUFFICIENT_COVER,
                DefectType.EXPOSED_REBAR
            }
            return detection.defect_type in concrete_defects
        
        # IBC rules apply to structural defects
        if rule.standard == ComplianceStandard.IBC:
            structural_defects = {
                DefectType.MISALIGNMENT,
                DefectType.OUT_OF_PLUMB,
                DefectType.OUT_OF_LEVEL
            }
            return detection.defect_type in structural_defects
        
        # OSHA rules apply to safety defects
        if rule.standard == ComplianceStandard.OSHA:
            safety_defects = {
                DefectType.UNSAFE_CONDITION,
                DefectType.FALL_HAZARD,
                DefectType.MISSING_SAFETY_EQUIPMENT
            }
            return detection.defect_type in safety_defects
        
        return False
    
    def _execute_check(
        self,
        rule: ComplianceRule,
        detection: DefectDetection,
        context: Dict[str, Any]
    ) -> tuple[bool, str]:
        """Execute compliance check function"""
        check_func = rule.check_function
        
        # Crack width check
        if check_func == "check_crack_width":
            width = detection.dimensions.get("width", 0.0)
            max_width = rule.metadata.get("max_width_mm", 0.41) / 1000  # Convert to meters
            
            if width > max_width:
                return True, f"Crack width {width*1000:.2f}mm exceeds limit of {max_width*1000:.2f}mm"
            return False, ""
        
        # Concrete cover check
        if check_func == "check_concrete_cover":
            cover = context.get("concrete_cover_mm", 50) / 1000  # Convert to meters
            min_cover = rule.metadata.get("min_cover_mm", 40) / 1000
            
            if cover < min_cover:
                return True, f"Concrete cover {cover*1000:.1f}mm < minimum {min_cover*1000:.1f}mm"
            return False, ""
        
        # Honeycombing check
        if check_func == "check_honeycombing":
            if detection.defect_type == DefectType.HONEYCOMBING:
                depth = detection.dimensions.get("depth", 0.0)
                max_depth = rule.metadata.get("max_depth_mm", 25) / 1000
                
                if depth > max_depth:
                    return True, f"Honeycombing depth {depth*1000:.1f}mm exceeds {max_depth*1000:.1f}mm"
            return False, ""
        
        # Alignment check
        if check_func == "check_alignment":
            offset = context.get("offset_mm", 0.0) / 1000
            height = context.get("height_m", 3.0)
            tolerance = height * rule.metadata.get("tolerance_ratio", 1/500)
            
            if offset > tolerance:
                return True, f"Out-of-plumb {offset*1000:.1f}mm exceeds tolerance {tolerance*1000:.1f}mm"
            return False, ""
        
        # Level check
        if check_func == "check_level":
            offset = context.get("level_offset_mm", 0.0) / 1000
            span = context.get("span_m", 6.0)
            tolerance = span * rule.metadata.get("tolerance_ratio", 1/360)
            
            if offset > tolerance:
                return True, f"Out-of-level {offset*1000:.1f}mm exceeds tolerance {tolerance*1000:.1f}mm"
            return False, ""
        
        # Fall protection check
        if check_func == "check_fall_protection":
            if detection.defect_type == DefectType.FALL_HAZARD:
                height_ft = context.get("height_ft", 0.0)
                threshold = rule.metadata.get("height_threshold_ft", 6)
                
                if height_ft > threshold:
                    return True, f"Fall protection missing at {height_ft:.1f} ft (>{threshold} ft threshold)"
            return False, ""
        
        # Default: no violation
        return False, ""
    
    def _estimate_cost_impact(
        self,
        rule: ComplianceRule,
        detection: DefectDetection
    ) -> Optional[float]:
        """Estimate remediation cost impact"""
        # Simplified cost estimates (production would use detailed cost models)
        cost_by_severity = {
            SeverityLevel.MINOR: 500,
            SeverityLevel.MODERATE: 2000,
            SeverityLevel.MAJOR: 10000,
            SeverityLevel.CRITICAL: 50000
        }
        
        base_cost = cost_by_severity.get(detection.severity, 1000)
        
        # Scale by defect dimensions
        area = (
            detection.dimensions.get("width", 0.1) *
            detection.dimensions.get("height", 0.1)
        )
        
        return base_cost * (1 + area * 10)  # Scale by area
    
    def get_violations_by_standard(
        self,
        standard: ComplianceStandard
    ) -> List[ComplianceViolation]:
        """Get all violations for a specific standard"""
        return [
            v for v in self._violations
            if v.rule.standard == standard
        ]
    
    def get_violations_by_severity(
        self,
        severity: SeverityLevel
    ) -> List[ComplianceViolation]:
        """Get violations by severity level"""
        return [
            v for v in self._violations
            if v.detection.severity == severity
        ]
    
    def generate_compliance_report(self) -> Dict[str, Any]:
        """Generate comprehensive compliance report"""
        violations_by_standard = {}
        for standard in self.enabled_standards:
            violations_by_standard[standard.value] = len(
                self.get_violations_by_standard(standard)
            )
        
        violations_by_severity = {}
        for severity in SeverityLevel:
            violations_by_severity[severity.value] = len(
                self.get_violations_by_severity(severity)
            )
        
        total_cost = sum(
            v.estimated_cost_impact or 0.0
            for v in self._violations
        )
        
        return {
            "total_violations": len(self._violations),
            "violations_by_standard": violations_by_standard,
            "violations_by_severity": violations_by_severity,
            "estimated_total_cost": total_cost,
            "enabled_standards": [s.value for s in self.enabled_standards],
            "rules_count": len(self._rules)
        }
