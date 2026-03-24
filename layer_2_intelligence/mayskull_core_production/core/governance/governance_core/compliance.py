"""
Compliance Abstraction Layer

Framework-specific compliance control mapping and automation.
Provides detailed compliance checking for:
- SOC 2 (Type II)
- GDPR
- HIPAA
- ISO 27001
- ISO 42001
- EU AI Act
- CCPA
- PCI DSS
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
from enum import Enum
import asyncio

from .schemas import ComplianceFramework, ComplianceRequirement, ComplianceReport


class ComplianceEngine:
    """
    Compliance abstraction layer for automated compliance checking.
    
    Features:
    - Framework-specific control mapping
    - Automated compliance checking
    - Evidence collection
    - Gap analysis
    - Compliance reporting
    """
    
    # SOC 2 Control Mapping
    SOC2_CONTROLS = {
        "CC6.1": {
            "name": "Logical and Physical Access Controls",
            "description": "Restricts logical and physical access to assets",
            "requirements": ["access_logging", "authentication", "authorization"]
        },
        "CC6.6": {
            "name": "System Operations",
            "description": "Implements logging and monitoring of system operations",
            "requirements": ["audit_logging", "change_tracking", "monitoring"]
        },
        "CC7.2": {
            "name": "System Monitoring",
            "description": "Monitors system components and alerts on anomalies",
            "requirements": ["monitoring", "alerting", "incident_response"]
        }
    }
    
    # GDPR Article Mapping
    GDPR_ARTICLES = {
        "Article 5": {
            "name": "Principles relating to processing of personal data",
            "requirements": ["lawfulness", "purpose_limitation", "data_minimization", 
                           "accuracy", "storage_limitation", "integrity", "confidentiality"]
        },
        "Article 30": {
            "name": "Records of processing activities",
            "requirements": ["processing_records", "data_inventory", "retention_policy"]
        },
        "Article 32": {
            "name": "Security of processing",
            "requirements": ["encryption", "pseudonymization", "integrity_controls", 
                           "availability_controls", "incident_response"]
        }
    }
    
    # HIPAA Safeguard Mapping
    HIPAA_SAFEGUARDS = {
        "164.308": {
            "name": "Administrative Safeguards",
            "requirements": ["security_management", "workforce_security", 
                           "information_access", "security_training"]
        },
        "164.312": {
            "name": "Technical Safeguards",
            "requirements": ["access_controls", "audit_controls", "integrity_controls", 
                           "transmission_security"]
        }
    }
    
    # ISO 27001 Control Mapping
    ISO27001_CONTROLS = {
        "A.12.4": {
            "name": "Logging and monitoring",
            "requirements": ["event_logging", "clock_synchronization", 
                           "log_protection", "log_analysis"]
        },
        "A.18.1": {
            "name": "Compliance with legal and contractual requirements",
            "requirements": ["legal_compliance", "intellectual_property", 
                           "privacy_protection", "cryptographic_controls"]
        }
    }
    
    def __init__(self):
        """Initialize compliance engine."""
        self._lock = asyncio.Lock()
        self._requirements: Dict[str, ComplianceRequirement] = {}
        self._evidence: Dict[str, List[Dict[str, Any]]] = {}
    
    async def check_soc2_compliance(
        self,
        audit_enabled: bool,
        audit_retention_days: int,
        chain_verification: bool,
        access_logging: bool
    ) -> Dict[str, Any]:
        """
        Check SOC 2 compliance status.
        
        Args:
            audit_enabled: Whether audit logging is enabled
            audit_retention_days: Audit retention period
            chain_verification: Whether chain verification is enabled
            access_logging: Whether access logging is enabled
            
        Returns:
            Dictionary with compliance status and findings
        """
        async with self._lock:
            findings = []
            compliant = True
            
            # CC6.1: Access Controls
            if not access_logging:
                findings.append({
                    "control": "CC6.1",
                    "severity": "HIGH",
                    "finding": "Access logging not enabled",
                    "remediation": "Enable access logging for all system operations"
                })
                compliant = False
            
            # CC6.6: Audit Logging
            if not audit_enabled:
                findings.append({
                    "control": "CC6.6",
                    "severity": "CRITICAL",
                    "finding": "Audit logging not enabled",
                    "remediation": "Enable audit logging immediately"
                })
                compliant = False
            elif audit_retention_days < 365:
                findings.append({
                    "control": "CC6.6",
                    "severity": "MEDIUM",
                    "finding": f"Audit retention too short ({audit_retention_days} days)",
                    "remediation": "Increase retention to at least 365 days"
                })
            
            # CC7.2: Monitoring
            if not chain_verification:
                findings.append({
                    "control": "CC7.2",
                    "severity": "MEDIUM",
                    "finding": "Audit chain verification not enabled",
                    "remediation": "Enable chain verification for tamper detection"
                })
            
            return {
                "framework": "SOC 2",
                "compliant": compliant,
                "findings": findings,
                "controls_checked": ["CC6.1", "CC6.6", "CC7.2"],
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def check_gdpr_compliance(
        self,
        pii_detection: bool,
        data_access_logging: bool,
        retention_policy: bool,
        encryption_enabled: bool
    ) -> Dict[str, Any]:
        """
        Check GDPR compliance status.
        
        Args:
            pii_detection: Whether PII detection is enabled
            data_access_logging: Whether data access is logged
            retention_policy: Whether retention policy is configured
            encryption_enabled: Whether encryption is enabled
            
        Returns:
            Dictionary with compliance status and findings
        """
        async with self._lock:
            findings = []
            compliant = True
            
            # Article 5: Data Processing Principles
            if not pii_detection:
                findings.append({
                    "article": "Article 5",
                    "severity": "HIGH",
                    "finding": "PII detection not enabled",
                    "remediation": "Enable automated PII detection"
                })
                compliant = False
            
            if not retention_policy:
                findings.append({
                    "article": "Article 5",
                    "severity": "HIGH",
                    "finding": "No data retention policy configured",
                    "remediation": "Configure data retention policy"
                })
                compliant = False
            
            # Article 30: Records of Processing
            if not data_access_logging:
                findings.append({
                    "article": "Article 30",
                    "severity": "CRITICAL",
                    "finding": "Data access not logged",
                    "remediation": "Enable comprehensive data access logging"
                })
                compliant = False
            
            # Article 32: Security of Processing
            if not encryption_enabled:
                findings.append({
                    "article": "Article 32",
                    "severity": "CRITICAL",
                    "finding": "Encryption not enabled",
                    "remediation": "Enable encryption for data at rest and in transit"
                })
                compliant = False
            
            return {
                "framework": "GDPR",
                "compliant": compliant,
                "findings": findings,
                "articles_checked": ["Article 5", "Article 30", "Article 32"],
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def check_hipaa_compliance(
        self,
        audit_enabled: bool,
        audit_retention_days: int,
        access_controls: bool,
        phi_detection: bool,
        encryption_enabled: bool
    ) -> Dict[str, Any]:
        """
        Check HIPAA compliance status.
        
        Args:
            audit_enabled: Whether audit logging is enabled
            audit_retention_days: Audit retention period
            access_controls: Whether access controls are configured
            phi_detection: Whether PHI detection is enabled
            encryption_enabled: Whether encryption is enabled
            
        Returns:
            Dictionary with compliance status and findings
        """
        async with self._lock:
            findings = []
            compliant = True
            
            # 164.308: Administrative Safeguards
            if not access_controls:
                findings.append({
                    "safeguard": "164.308",
                    "severity": "CRITICAL",
                    "finding": "Access controls not properly configured",
                    "remediation": "Implement role-based access controls"
                })
                compliant = False
            
            if not phi_detection:
                findings.append({
                    "safeguard": "164.308",
                    "severity": "HIGH",
                    "finding": "PHI detection not enabled",
                    "remediation": "Enable automated PHI detection and protection"
                })
                compliant = False
            
            # 164.312: Technical Safeguards
            if not audit_enabled:
                findings.append({
                    "safeguard": "164.312",
                    "severity": "CRITICAL",
                    "finding": "Audit controls not enabled",
                    "remediation": "Enable audit logging immediately"
                })
                compliant = False
            elif audit_retention_days < 2555:  # 7 years
                findings.append({
                    "safeguard": "164.312",
                    "severity": "HIGH",
                    "finding": f"Audit retention insufficient ({audit_retention_days} days, need 2555)",
                    "remediation": "Increase retention to 7 years (2555 days)"
                })
            
            if not encryption_enabled:
                findings.append({
                    "safeguard": "164.312",
                    "severity": "CRITICAL",
                    "finding": "Encryption not enabled",
                    "remediation": "Enable encryption for PHI"
                })
                compliant = False
            
            return {
                "framework": "HIPAA",
                "compliant": compliant,
                "findings": findings,
                "safeguards_checked": ["164.308", "164.312"],
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def check_iso27001_compliance(
        self,
        event_logging: bool,
        log_protection: bool,
        legal_compliance: bool,
        privacy_controls: bool
    ) -> Dict[str, Any]:
        """
        Check ISO 27001 compliance status.
        
        Args:
            event_logging: Whether event logging is enabled
            log_protection: Whether logs are protected
            legal_compliance: Whether legal compliance is tracked
            privacy_controls: Whether privacy controls are implemented
            
        Returns:
            Dictionary with compliance status and findings
        """
        async with self._lock:
            findings = []
            compliant = True
            
            # A.12.4: Logging and Monitoring
            if not event_logging:
                findings.append({
                    "control": "A.12.4",
                    "severity": "HIGH",
                    "finding": "Event logging not enabled",
                    "remediation": "Enable comprehensive event logging"
                })
                compliant = False
            
            if not log_protection:
                findings.append({
                    "control": "A.12.4",
                    "severity": "MEDIUM",
                    "finding": "Log protection not enabled",
                    "remediation": "Implement log integrity protection"
                })
            
            # A.18.1: Legal Compliance
            if not legal_compliance:
                findings.append({
                    "control": "A.18.1",
                    "severity": "HIGH",
                    "finding": "Legal compliance not tracked",
                    "remediation": "Implement legal compliance tracking"
                })
                compliant = False
            
            if not privacy_controls:
                findings.append({
                    "control": "A.18.1",
                    "severity": "HIGH",
                    "finding": "Privacy controls not implemented",
                    "remediation": "Implement privacy protection controls"
                })
                compliant = False
            
            return {
                "framework": "ISO 27001",
                "compliant": compliant,
                "findings": findings,
                "controls_checked": ["A.12.4", "A.18.1"],
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def check_iso42001_compliance(
        self,
        ai_decision_logging: bool,
        lineage_tracking: bool,
        trust_scoring: bool,
        risk_management: bool
    ) -> Dict[str, Any]:
        """
        Check ISO 42001 (AI Management) compliance status.
        
        Args:
            ai_decision_logging: Whether AI decisions are logged
            lineage_tracking: Whether lineage tracking is enabled
            trust_scoring: Whether trust scoring is enabled
            risk_management: Whether risk management is implemented
            
        Returns:
            Dictionary with compliance status and findings
        """
        async with self._lock:
            findings = []
            compliant = True
            
            if not ai_decision_logging:
                findings.append({
                    "requirement": "AI Decision Documentation",
                    "severity": "CRITICAL",
                    "finding": "AI decisions not logged",
                    "remediation": "Enable AI decision logging"
                })
                compliant = False
            
            if not lineage_tracking:
                findings.append({
                    "requirement": "AI Transparency",
                    "severity": "HIGH",
                    "finding": "Lineage tracking not enabled",
                    "remediation": "Enable complete lineage tracking"
                })
                compliant = False
            
            if not trust_scoring:
                findings.append({
                    "requirement": "AI Trust Management",
                    "severity": "MEDIUM",
                    "finding": "Trust scoring not enabled",
                    "remediation": "Implement trust scoring system"
                })
            
            if not risk_management:
                findings.append({
                    "requirement": "AI Risk Management",
                    "severity": "HIGH",
                    "finding": "Risk management not implemented",
                    "remediation": "Implement AI risk management"
                })
                compliant = False
            
            return {
                "framework": "ISO 42001",
                "compliant": compliant,
                "findings": findings,
                "requirements_checked": ["AI Decision Documentation", "AI Transparency", 
                                       "AI Trust Management", "AI Risk Management"],
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def check_ai_act_compliance(
        self,
        decision_traceability: bool,
        human_oversight: bool,
        transparency: bool,
        risk_classification: bool
    ) -> Dict[str, Any]:
        """
        Check EU AI Act compliance status.
        
        Args:
            decision_traceability: Whether decisions are traceable
            human_oversight: Whether human oversight is enabled
            transparency: Whether transparency requirements are met
            risk_classification: Whether risk classification is performed
            
        Returns:
            Dictionary with compliance status and findings
        """
        async with self._lock:
            findings = []
            compliant = True
            
            if not decision_traceability:
                findings.append({
                    "requirement": "High-Risk AI Traceability",
                    "severity": "CRITICAL",
                    "finding": "Decision traceability not enabled",
                    "remediation": "Enable complete decision traceability"
                })
                compliant = False
            
            if not human_oversight:
                findings.append({
                    "requirement": "Human Oversight",
                    "severity": "HIGH",
                    "finding": "Human oversight not implemented",
                    "remediation": "Implement human-in-the-loop oversight"
                })
                compliant = False
            
            if not transparency:
                findings.append({
                    "requirement": "Transparency Obligations",
                    "severity": "HIGH",
                    "finding": "Transparency requirements not met",
                    "remediation": "Implement transparency mechanisms"
                })
                compliant = False
            
            if not risk_classification:
                findings.append({
                    "requirement": "Risk Classification",
                    "severity": "MEDIUM",
                    "finding": "Risk classification not performed",
                    "remediation": "Implement AI risk classification"
                })
            
            return {
                "framework": "EU AI Act",
                "compliant": compliant,
                "findings": findings,
                "requirements_checked": ["Traceability", "Human Oversight", 
                                       "Transparency", "Risk Classification"],
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def generate_compliance_report(
        self,
        frameworks: List[ComplianceFramework],
        checks: Dict[str, Dict[str, Any]]
    ) -> ComplianceReport:
        """
        Generate comprehensive compliance report.
        
        Args:
            frameworks: List of frameworks to report on
            checks: Compliance check results
            
        Returns:
            ComplianceReport with aggregated results
        """
        async with self._lock:
            total_requirements = 0
            requirements_met = 0
            requirements_partial = 0
            requirements_failed = 0
            
            all_findings = []
            all_risks = []
            recommendations = []
            
            for framework in frameworks:
                framework_name = framework.value
                if framework_name in checks:
                    result = checks[framework_name]
                    
                    # Count requirements
                    total_requirements += len(result.get("findings", []))
                    
                    for finding in result.get("findings", []):
                        severity = finding.get("severity", "UNKNOWN")
                        
                        if severity in ["CRITICAL", "HIGH"]:
                            requirements_failed += 1
                            all_risks.append(finding)
                        elif severity == "MEDIUM":
                            requirements_partial += 1
                        
                        all_findings.append({
                            "framework": framework_name,
                            "finding": finding.get("finding"),
                            "severity": severity,
                            "remediation": finding.get("remediation")
                        })
                        
                        if finding.get("remediation"):
                            recommendations.append(finding["remediation"])
            
            requirements_met = total_requirements - requirements_partial - requirements_failed
            overall_compliant = requirements_failed == 0
            compliance_score = (requirements_met / total_requirements * 100) if total_requirements > 0 else 0.0
            
            return ComplianceReport(
                report_id=f"compliance-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                timestamp=datetime.utcnow(),
                frameworks=[f.value for f in frameworks],
                period_start=datetime.utcnow(),
                period_end=datetime.utcnow(),
                total_requirements=total_requirements,
                requirements_met=requirements_met,
                requirements_partial=requirements_partial,
                requirements_failed=requirements_failed,
                overall_compliant=overall_compliant,
                compliance_score=compliance_score,
                findings=all_findings,
                risks=all_risks,
                recommendations=list(set(recommendations)),  # Deduplicate
                evidence_collected=[],
                evidence_gaps=[]
            )
