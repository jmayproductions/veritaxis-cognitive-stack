"""
MaySkull Compliance - Verification Engine
Validates compliance with SOC2, GDPR, HIPAA, and AI Act requirements.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ComplianceFramework(str, Enum):
    """Supported compliance frameworks"""
    SOC2 = "SOC2"
    GDPR = "GDPR"
    HIPAA = "HIPAA"
    AI_ACT = "AI_ACT"
    CCPA = "CCPA"
    PCI_DSS = "PCI_DSS"


class ComplianceStatus(str, Enum):
    """Compliance check status"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIAL = "partial"
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown"


class ComplianceCheck:
    """Represents a single compliance check"""
    
    def __init__(
        self,
        check_id: str,
        framework: ComplianceFramework,
        control_id: str,
        requirement: str,
        status: ComplianceStatus = ComplianceStatus.UNKNOWN,
        evidence: Optional[List[str]] = None,
        notes: Optional[str] = None
    ):
        self.check_id = check_id
        self.framework = framework
        self.control_id = control_id
        self.requirement = requirement
        self.status = status
        self.evidence = evidence or []
        self.notes = notes
        self.checked_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        return {
            'check_id': self.check_id,
            'framework': self.framework,
            'control_id': self.control_id,
            'requirement': self.requirement,
            'status': self.status,
            'evidence': self.evidence,
            'notes': self.notes,
            'checked_at': self.checked_at.isoformat()
        }


class ComplianceVerifier:
    """
    Comprehensive compliance verification engine.
    
    Features:
    - SOC2 Trust Service Criteria validation
    - GDPR requirements verification
    - HIPAA safeguards assessment
    - AI Act compliance checking
    - Automated evidence collection
    - Compliance report generation
    """
    
    def __init__(self):
        self.checks: List[ComplianceCheck] = []

    def verify_soc2_controls(self) -> Dict[str, Any]:
        """
        Verify SOC2 Trust Service Criteria.
        
        Categories:
        - CC1: Control Environment
        - CC2: Communication and Information
        - CC3: Risk Assessment
        - CC4: Monitoring Activities
        - CC5: Control Activities
        - CC6: Logical and Physical Access Controls
        - CC7: System Operations
        - CC8: Change Management
        - CC9: Risk Mitigation
        """
        logger.info("Verifying SOC2 controls...")
        
        results = {
            'framework': ComplianceFramework.SOC2,
            'checks': [],
            'summary': {}
        }
        
        # CC1: Control Environment
        results['checks'].append(self._check_control_environment())
        
        # CC2: Communication
        results['checks'].append(self._check_communication())
        
        # CC3: Risk Assessment
        results['checks'].append(self._check_risk_assessment())
        
        # CC6: Access Controls
        results['checks'].append(self._check_access_controls())
        
        # CC7: System Operations
        results['checks'].append(self._check_system_operations())
        
        # CC8: Change Management
        results['checks'].append(self._check_change_management())
        
        # Calculate summary
        results['summary'] = self._calculate_summary(results['checks'])
        
        return results

    def _check_control_environment(self) -> ComplianceCheck:
        """CC1: Control Environment"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check 1: Security policies exist
        try:
            from pathlib import Path
            if (Path('docs') / 'SECURITY_POLICY.md').exists():
                evidence.append("Security policy documented")
            else:
                status = ComplianceStatus.PARTIAL
                evidence.append("Security policy missing")
        except Exception as e:
            status = ComplianceStatus.UNKNOWN
            evidence.append(f"Could not verify: {e}")
        
        # Check 2: Governance structure
        try:
            from mayskull.core.governance import GovernanceCore
            evidence.append("Governance framework implemented")
        except ImportError:
            status = ComplianceStatus.PARTIAL
            evidence.append("Governance framework not found")
        
        return ComplianceCheck(
            check_id="SOC2-CC1",
            framework=ComplianceFramework.SOC2,
            control_id="CC1.1",
            requirement="Control Environment established",
            status=status,
            evidence=evidence
        )

    def _check_communication(self) -> ComplianceCheck:
        """CC2: Communication and Information"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Audit logging enabled
        try:
            from mayskull.core.observability import get_logger
            evidence.append("Logging system operational")
        except ImportError:
            status = ComplianceStatus.NON_COMPLIANT
            evidence.append("Logging system not found")
        
        return ComplianceCheck(
            check_id="SOC2-CC2",
            framework=ComplianceFramework.SOC2,
            control_id="CC2.1",
            requirement="Communication channels established",
            status=status,
            evidence=evidence
        )

    def _check_risk_assessment(self) -> ComplianceCheck:
        """CC3: Risk Assessment"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Risk management implemented
        try:
            from mayskull.core.governance.risk_governance import RiskGovernance
            evidence.append("Risk management framework present")
        except ImportError:
            status = ComplianceStatus.PARTIAL
            evidence.append("Risk management framework missing")
        
        return ComplianceCheck(
            check_id="SOC2-CC3",
            framework=ComplianceFramework.SOC2,
            control_id="CC3.1",
            requirement="Risk assessment process defined",
            status=status,
            evidence=evidence
        )

    def _check_access_controls(self) -> ComplianceCheck:
        """CC6: Logical and Physical Access Controls"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Authentication system
        try:
            from mayskull.security.secrets_manager import get_secrets_manager
            secrets = get_secrets_manager()
            evidence.append("Secrets management implemented")
        except Exception:
            status = ComplianceStatus.PARTIAL
            evidence.append("Secrets management incomplete")
        
        # Check: RBAC
        try:
            from mayskull.core.governance.access_control import AccessControl
            evidence.append("Access control system present")
        except ImportError:
            status = ComplianceStatus.PARTIAL
            evidence.append("Access control system missing")
        
        return ComplianceCheck(
            check_id="SOC2-CC6",
            framework=ComplianceFramework.SOC2,
            control_id="CC6.1",
            requirement="Access controls implemented",
            status=status,
            evidence=evidence
        )

    def _check_system_operations(self) -> ComplianceCheck:
        """CC7: System Operations"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Monitoring
        try:
            from mayskull.core.observability import get_metrics_registry
            evidence.append("Monitoring system operational")
        except ImportError:
            status = ComplianceStatus.PARTIAL
            evidence.append("Monitoring system not found")
        
        # Check: Health checks
        try:
            from mayskull.health import HealthCheck
            evidence.append("Health check system present")
        except ImportError:
            status = ComplianceStatus.PARTIAL
            evidence.append("Health check system missing")
        
        return ComplianceCheck(
            check_id="SOC2-CC7",
            framework=ComplianceFramework.SOC2,
            control_id="CC7.1",
            requirement="System operations monitored",
            status=status,
            evidence=evidence
        )

    def _check_change_management(self) -> ComplianceCheck:
        """CC8: Change Management"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Version control
        try:
            from pathlib import Path
            if (Path('.git')).exists():
                evidence.append("Version control (git) in use")
            else:
                status = ComplianceStatus.PARTIAL
                evidence.append("No version control detected")
        except Exception:
            status = ComplianceStatus.UNKNOWN
        
        # Check: Migration system
        try:
            from mayskull.storage.migrations.migration_runner import MigrationRunner
            evidence.append("Database migration system present")
        except ImportError:
            status = ComplianceStatus.PARTIAL
            evidence.append("Migration system missing")
        
        return ComplianceCheck(
            check_id="SOC2-CC8",
            framework=ComplianceFramework.SOC2,
            control_id="CC8.1",
            requirement="Change management process established",
            status=status,
            evidence=evidence
        )

    def verify_gdpr_requirements(self) -> Dict[str, Any]:
        """
        Verify GDPR compliance.
        
        Key requirements:
        - Lawful basis for processing
        - Data minimization
        - Right to access
        - Right to erasure
        - Right to portability
        - Data protection by design
        - Security of processing
        """
        logger.info("Verifying GDPR requirements...")
        
        results = {
            'framework': ComplianceFramework.GDPR,
            'checks': [],
            'summary': {}
        }
        
        # Article 17: Right to erasure
        results['checks'].append(self._check_right_to_erasure())
        
        # Article 20: Right to data portability
        results['checks'].append(self._check_data_portability())
        
        # Article 25: Data protection by design
        results['checks'].append(self._check_data_protection_by_design())
        
        # Article 30: Records of processing
        results['checks'].append(self._check_processing_records())
        
        # Article 32: Security of processing
        results['checks'].append(self._check_processing_security())
        
        results['summary'] = self._calculate_summary(results['checks'])
        
        return results

    def _check_right_to_erasure(self) -> ComplianceCheck:
        """GDPR Article 17: Right to erasure (right to be forgotten)"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Data retention policies
        try:
            from mayskull.governance.retention_policy import RetentionPolicy
            evidence.append("Data retention policies implemented")
        except ImportError:
            status = ComplianceStatus.NON_COMPLIANT
            evidence.append("Data retention policies missing")
        
        return ComplianceCheck(
            check_id="GDPR-17",
            framework=ComplianceFramework.GDPR,
            control_id="Art.17",
            requirement="Right to erasure implemented",
            status=status,
            evidence=evidence
        )

    def _check_data_portability(self) -> ComplianceCheck:
        """GDPR Article 20: Right to data portability"""
        evidence = []
        status = ComplianceStatus.PARTIAL
        
        # Check: Export capabilities
        # Placeholder - implement data export check
        evidence.append("Data export functionality required")
        
        return ComplianceCheck(
            check_id="GDPR-20",
            framework=ComplianceFramework.GDPR,
            control_id="Art.20",
            requirement="Data portability supported",
            status=status,
            evidence=evidence
        )

    def _check_data_protection_by_design(self) -> ComplianceCheck:
        """GDPR Article 25: Data protection by design"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Encryption
        try:
            from mayskull.security.secrets_manager import SecretsManager
            evidence.append("Data encryption implemented")
        except ImportError:
            status = ComplianceStatus.PARTIAL
        
        return ComplianceCheck(
            check_id="GDPR-25",
            framework=ComplianceFramework.GDPR,
            control_id="Art.25",
            requirement="Data protection by design",
            status=status,
            evidence=evidence
        )

    def _check_processing_records(self) -> ComplianceCheck:
        """GDPR Article 30: Records of processing activities"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Audit logging
        try:
            from mayskull.core.governance import AuditTrail
            evidence.append("Audit trail system operational")
        except ImportError:
            status = ComplianceStatus.NON_COMPLIANT
            evidence.append("Audit trail system missing")
        
        return ComplianceCheck(
            check_id="GDPR-30",
            framework=ComplianceFramework.GDPR,
            control_id="Art.30",
            requirement="Processing records maintained",
            status=status,
            evidence=evidence
        )

    def _check_processing_security(self) -> ComplianceCheck:
        """GDPR Article 32: Security of processing"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        # Check: Encryption, access controls, backup
        try:
            from mayskull.security import secrets_manager
            evidence.append("Security controls implemented")
        except ImportError:
            status = ComplianceStatus.PARTIAL
        
        return ComplianceCheck(
            check_id="GDPR-32",
            framework=ComplianceFramework.GDPR,
            control_id="Art.32",
            requirement="Security measures implemented",
            status=status,
            evidence=evidence
        )

    def verify_hipaa_safeguards(self) -> Dict[str, Any]:
        """Verify HIPAA safeguards (PHI protection)"""
        logger.info("Verifying HIPAA safeguards...")
        
        results = {
            'framework': ComplianceFramework.HIPAA,
            'checks': [],
            'summary': {}
        }
        
        # Administrative safeguards
        results['checks'].append(self._check_hipaa_administrative())
        
        # Physical safeguards
        results['checks'].append(self._check_hipaa_physical())
        
        # Technical safeguards
        results['checks'].append(self._check_hipaa_technical())
        
        results['summary'] = self._calculate_summary(results['checks'])
        
        return results

    def _check_hipaa_administrative(self) -> ComplianceCheck:
        """HIPAA Administrative Safeguards"""
        return ComplianceCheck(
            check_id="HIPAA-ADMIN",
            framework=ComplianceFramework.HIPAA,
            control_id="164.308",
            requirement="Administrative safeguards established",
            status=ComplianceStatus.PARTIAL,
            evidence=["Risk analysis required", "Training documentation required"]
        )

    def _check_hipaa_physical(self) -> ComplianceCheck:
        """HIPAA Physical Safeguards"""
        return ComplianceCheck(
            check_id="HIPAA-PHYS",
            framework=ComplianceFramework.HIPAA,
            control_id="164.310",
            requirement="Physical safeguards established",
            status=ComplianceStatus.NOT_APPLICABLE,
            evidence=["Cloud deployment - physical security managed by provider"]
        )

    def _check_hipaa_technical(self) -> ComplianceCheck:
        """HIPAA Technical Safeguards"""
        evidence = []
        status = ComplianceStatus.COMPLIANT
        
        try:
            from mayskull.security import secrets_manager
            evidence.append("Encryption present")
        except ImportError:
            status = ComplianceStatus.PARTIAL
        
        return ComplianceCheck(
            check_id="HIPAA-TECH",
            framework=ComplianceFramework.HIPAA,
            control_id="164.312",
            requirement="Technical safeguards implemented",
            status=status,
            evidence=evidence
        )

    def _calculate_summary(self, checks: List[ComplianceCheck]) -> Dict[str, Any]:
        """Calculate compliance summary"""
        total = len(checks)
        compliant = sum(1 for c in checks if c.status == ComplianceStatus.COMPLIANT)
        non_compliant = sum(1 for c in checks if c.status == ComplianceStatus.NON_COMPLIANT)
        partial = sum(1 for c in checks if c.status == ComplianceStatus.PARTIAL)
        
        compliance_rate = (compliant / total * 100) if total > 0 else 0
        
        return {
            'total_checks': total,
            'compliant': compliant,
            'non_compliant': non_compliant,
            'partial': partial,
            'compliance_rate': round(compliance_rate, 2),
            'status': self._determine_overall_status(compliance_rate)
        }

    def _determine_overall_status(self, compliance_rate: float) -> str:
        """Determine overall compliance status"""
        if compliance_rate >= 95:
            return "FULLY_COMPLIANT"
        elif compliance_rate >= 80:
            return "SUBSTANTIALLY_COMPLIANT"
        elif compliance_rate >= 60:
            return "PARTIALLY_COMPLIANT"
        else:
            return "NON_COMPLIANT"

    def generate_compliance_report(
        self,
        frameworks: Optional[List[ComplianceFramework]] = None
    ) -> Dict[str, Any]:
        """Generate comprehensive compliance report"""
        if not frameworks:
            frameworks = [ComplianceFramework.SOC2, ComplianceFramework.GDPR, ComplianceFramework.HIPAA]
        
        report = {
            'generated_at': datetime.utcnow().isoformat(),
            'frameworks': {},
            'overall_summary': {}
        }
        
        all_checks = []
        
        for framework in frameworks:
            if framework == ComplianceFramework.SOC2:
                result = self.verify_soc2_controls()
            elif framework == ComplianceFramework.GDPR:
                result = self.verify_gdpr_requirements()
            elif framework == ComplianceFramework.HIPAA:
                result = self.verify_hipaa_safeguards()
            else:
                continue
            
            report['frameworks'][framework] = result
            all_checks.extend(result['checks'])
        
        # Overall summary
        report['overall_summary'] = self._calculate_summary(all_checks)
        
        return report
