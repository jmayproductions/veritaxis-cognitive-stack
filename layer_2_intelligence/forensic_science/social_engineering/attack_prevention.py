"""
Attack Prevention & Organizational Security Policies
=====================================================

Organizational security policy framework, attack prevention strategies,
defense-in-depth implementation, and NIST cybersecurity framework application.

Based on: Erbschloe Chapter 4 (Securing Organizations Against SE Attacks)

Core Principles:
- Defense-in-Depth: Multiple layers of security controls
- Least Privilege: Minimum access required for job function
- Separation of Duties: No single person controls entire process
- Security by Design: Built into systems, not bolted on
- Continuous Monitoring: Real-time threat detection
- Incident Response: Prepared for when (not if) attacks occur

NIST Cybersecurity Framework Functions:
1. IDENTIFY: Asset management, risk assessment, governance
2. PROTECT: Access control, awareness training, data security
3. DETECT: Anomaly detection, continuous monitoring, events
4. RESPOND: Response planning, communications, analysis, mitigation
5. RECOVER: Recovery planning, improvements, communications

Control Categories:
- Technical Controls: Firewalls, encryption, MFA, DLP, SIEM
- Administrative Controls: Policies, procedures, training, audits
- Physical Controls: Badges, cameras, locked doors, shredders

Attack Prevention Strategies:
1. Email Security: SPF, DKIM, DMARC, sandboxing, URL rewriting
2. Access Management: MFA, SSO, privileged access management (PAM)
3. Network Security: Segmentation, zero trust, VPN, IDS/IPS
4. Endpoint Protection: EDR, antivirus, application whitelisting
5. Data Protection: DLP, encryption, backup, classification
6. Identity Verification: Out-of-band verification, callback procedures
7. Vendor Management: Third-party risk assessment, contracts
8. Incident Response: IR plan, tabletop exercises, forensic capability
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Set


class NISTFunction(Enum):
    """NIST Cybersecurity Framework functions."""
    IDENTIFY = "identify"
    PROTECT = "protect"
    DETECT = "detect"
    RESPOND = "respond"
    RECOVER = "recover"


class ControlType(Enum):
    """Security control types."""
    TECHNICAL = "technical"
    ADMINISTRATIVE = "administrative"
    PHYSICAL = "physical"


class ControlCategory(Enum):
    """NIST control categories."""
    ACCESS_CONTROL = "access_control"
    AWARENESS_TRAINING = "awareness_training"
    AUDIT_ACCOUNTABILITY = "audit_accountability"
    SECURITY_ASSESSMENT = "security_assessment"
    CONFIGURATION_MANAGEMENT = "configuration_management"
    IDENTIFICATION_AUTHENTICATION = "identification_authentication"
    INCIDENT_RESPONSE = "incident_response"
    MAINTENANCE = "maintenance"
    MEDIA_PROTECTION = "media_protection"
    PHYSICAL_PROTECTION = "physical_protection"
    RISK_ASSESSMENT = "risk_assessment"
    SECURITY_PLANNING = "security_planning"
    SYSTEM_PROTECTION = "system_protection"


class MaturityLevel(Enum):
    """Security control maturity levels."""
    INITIAL = "initial"  # Ad-hoc, reactive
    DEVELOPING = "developing"  # Basic controls implemented
    DEFINED = "defined"  # Policies and procedures documented
    MANAGED = "managed"  # Monitored and measured
    OPTIMIZED = "optimized"  # Continuous improvement


@dataclass
class SecurityControl:
    """Individual security control specification."""
    control_id: str
    name: str
    nist_function: NISTFunction
    control_type: ControlType
    category: ControlCategory
    
    # Implementation
    description: str = ""
    implementation_status: str = "not_implemented"  # not_implemented, partial, implemented
    maturity_level: MaturityLevel = MaturityLevel.INITIAL
    
    # Effectiveness
    effectiveness_score: int = 0  # 0-100
    last_tested: Optional[datetime] = None
    findings: List[str] = field(default_factory=list)
    
    # Metadata
    owner: str = ""
    cost_estimate: float = 0.0
    priority: str = "medium"  # low, medium, high, critical


@dataclass
class SecurityPolicy:
    """Security policy document."""
    policy_id: str
    title: str
    version: str
    effective_date: datetime
    
    # Content
    purpose: str = ""
    scope: str = ""
    policy_statements: List[str] = field(default_factory=list)
    procedures: List[str] = field(default_factory=list)
    
    # Compliance
    related_controls: List[str] = field(default_factory=list)
    compliance_frameworks: List[str] = field(default_factory=list)  # NIST, ISO 27001, etc.
    
    # Management
    policy_owner: str = ""
    review_frequency_days: int = 365
    last_review_date: Optional[datetime] = None
    next_review_date: Optional[datetime] = None
    approval_status: str = "draft"  # draft, approved, retired


@dataclass
class AttackSurface:
    """Organization's attack surface assessment."""
    organization: str
    assessment_date: datetime
    
    # Digital attack surface
    email_accounts: int = 0
    web_applications: int = 0
    public_ip_addresses: int = 0
    cloud_services: int = 0
    mobile_devices: int = 0
    
    # Human attack surface
    total_employees: int = 0
    remote_workers: int = 0
    contractors: int = 0
    privileged_users: int = 0
    
    # Third-party risk
    vendors_with_access: int = 0
    supply_chain_partners: int = 0
    
    # Exposure metrics
    phishing_susceptibility: float = 0.0  # Percentage
    unpatched_systems: int = 0
    shadow_it_services: int = 0
    
    # Overall risk
    attack_surface_score: int = 0  # 0-100 (higher = larger surface)


@dataclass
class DefenseLayer:
    """Defense-in-depth layer configuration."""
    layer_name: str
    layer_type: str  # "perimeter", "network", "endpoint", "application", "data"
    
    controls: List[str] = field(default_factory=list)
    effectiveness: int = 0  # 0-100
    coverage: float = 0.0  # Percentage of assets covered


class AttackPreventionFramework:
    """
    Organizational Attack Prevention and Policy Framework.
    
    Implements Erbschloe Chapter 4 recommendations for comprehensive
    organizational security against social engineering attacks.
    
    Capabilities:
    - NIST Cybersecurity Framework alignment
    - Defense-in-depth architecture
    - Security control management
    - Policy lifecycle management
    - Attack surface assessment
    - Maturity assessment
    """
    
    def __init__(self, organization: str, verbose: bool = True):
        self.organization = organization
        self.verbose = verbose
        
        self.security_controls: Dict[str, SecurityControl] = {}
        self.security_policies: Dict[str, SecurityPolicy] = {}
        self.defense_layers: List[DefenseLayer] = []
        
        # Initialize standard controls
        self._initialize_standard_controls()
    
    def _initialize_standard_controls(self):
        """Initialize standard security controls for social engineering prevention."""
        standard_controls = [
            # PROTECT - Email Security
            SecurityControl(
                control_id="PROTECT-01",
                name="Email Authentication (SPF/DKIM/DMARC)",
                nist_function=NISTFunction.PROTECT,
                control_type=ControlType.TECHNICAL,
                category=ControlCategory.SYSTEM_PROTECTION,
                description="Implement SPF, DKIM, and DMARC to prevent email spoofing",
                priority="critical"
            ),
            SecurityControl(
                control_id="PROTECT-02",
                name="Multi-Factor Authentication (MFA)",
                nist_function=NISTFunction.PROTECT,
                control_type=ControlType.TECHNICAL,
                category=ControlCategory.IDENTIFICATION_AUTHENTICATION,
                description="Require MFA for all user accounts, especially privileged access",
                priority="critical"
            ),
            SecurityControl(
                control_id="PROTECT-03",
                name="Security Awareness Training",
                nist_function=NISTFunction.PROTECT,
                control_type=ControlType.ADMINISTRATIVE,
                category=ControlCategory.AWARENESS_TRAINING,
                description="Annual mandatory security awareness training for all users",
                priority="high"
            ),
            
            # DETECT - Monitoring
            SecurityControl(
                control_id="DETECT-01",
                name="Email Threat Detection",
                nist_function=NISTFunction.DETECT,
                control_type=ControlType.TECHNICAL,
                category=ControlCategory.SECURITY_ASSESSMENT,
                description="Automated phishing and malicious email detection",
                priority="high"
            ),
            SecurityControl(
                control_id="DETECT-02",
                name="User Behavior Analytics (UBA)",
                nist_function=NISTFunction.DETECT,
                control_type=ControlType.TECHNICAL,
                category=ControlCategory.SECURITY_ASSESSMENT,
                description="Detect anomalous user behavior indicating compromise",
                priority="medium"
            ),
            
            # RESPOND - Incident Response
            SecurityControl(
                control_id="RESPOND-01",
                name="Incident Response Plan",
                nist_function=NISTFunction.RESPOND,
                control_type=ControlType.ADMINISTRATIVE,
                category=ControlCategory.INCIDENT_RESPONSE,
                description="Documented IR plan with roles, procedures, and escalation",
                priority="critical"
            ),
            SecurityControl(
                control_id="RESPOND-02",
                name="Phishing Incident Response",
                nist_function=NISTFunction.RESPOND,
                control_type=ControlType.ADMINISTRATIVE,
                category=ControlCategory.INCIDENT_RESPONSE,
                description="Specific procedures for responding to phishing attacks",
                priority="high"
            ),
            
            # IDENTIFY - Risk Assessment
            SecurityControl(
                control_id="IDENTIFY-01",
                name="Risk Assessment Program",
                nist_function=NISTFunction.IDENTIFY,
                control_type=ControlType.ADMINISTRATIVE,
                category=ControlCategory.RISK_ASSESSMENT,
                description="Annual risk assessments including social engineering threats",
                priority="high"
            ),
        ]
        
        for control in standard_controls:
            self.security_controls[control.control_id] = control
    
    def create_defense_in_depth(self) -> List[DefenseLayer]:
        """
        Build defense-in-depth architecture.
        
        Multiple layers ensure attacker must bypass multiple controls.
        """
        layers = [
            DefenseLayer(
                layer_name="Perimeter Defense",
                layer_type="perimeter",
                controls=[
                    "Email gateway filtering",
                    "SPF/DKIM/DMARC authentication",
                    "URL rewriting and sandboxing",
                    "Web application firewall (WAF)",
                    "DDoS protection"
                ]
            ),
            DefenseLayer(
                layer_name="Network Defense",
                layer_type="network",
                controls=[
                    "Network segmentation",
                    "Intrusion detection/prevention (IDS/IPS)",
                    "VPN for remote access",
                    "Zero trust network access (ZTNA)",
                    "DNS filtering"
                ]
            ),
            DefenseLayer(
                layer_name="Endpoint Defense",
                layer_type="endpoint",
                controls=[
                    "Endpoint detection and response (EDR)",
                    "Antivirus/anti-malware",
                    "Application whitelisting",
                    "Host-based firewall",
                    "Full disk encryption"
                ]
            ),
            DefenseLayer(
                layer_name="Application Defense",
                layer_type="application",
                controls=[
                    "Multi-factor authentication (MFA)",
                    "Single sign-on (SSO)",
                    "Privileged access management (PAM)",
                    "Session timeout enforcement",
                    "Input validation and sanitization"
                ]
            ),
            DefenseLayer(
                layer_name="Data Defense",
                layer_type="data",
                controls=[
                    "Data loss prevention (DLP)",
                    "Encryption at rest and in transit",
                    "Data classification",
                    "Access control lists (ACLs)",
                    "Backup and recovery"
                ]
            ),
            DefenseLayer(
                layer_name="Human Defense",
                layer_type="human",
                controls=[
                    "Security awareness training",
                    "Phishing simulations",
                    "Incident reporting procedures",
                    "Background checks",
                    "Least privilege principle"
                ]
            )
        ]
        
        self.defense_layers = layers
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"DEFENSE-IN-DEPTH ARCHITECTURE")
            print(f"{'='*80}")
            print(f"\nOrganization: {self.organization}")
            print(f"Layers: {len(layers)}")
            
            for i, layer in enumerate(layers, 1):
                print(f"\n{i}. {layer.layer_name.upper()} ({layer.layer_type})")
                print(f"   Controls ({len(layer.controls)}):")
                for control in layer.controls:
                    print(f"     • {control}")
            
            print(f"\n{'='*80}")
            print(f"Principle: Attacker must bypass ALL layers")
            print(f"{'='*80}")
        
        return layers
    
    def assess_attack_surface(
        self,
        email_accounts: int,
        employees: int,
        remote_workers: int,
        vendors_with_access: int,
        web_apps: int,
        cloud_services: int
    ) -> AttackSurface:
        """
        Assess organization's attack surface.
        
        Larger attack surface = more opportunities for attackers.
        """
        surface = AttackSurface(
            organization=self.organization,
            assessment_date=datetime.now(),
            email_accounts=email_accounts,
            total_employees=employees,
            remote_workers=remote_workers,
            vendors_with_access=vendors_with_access,
            web_applications=web_apps,
            cloud_services=cloud_services
        )
        
        # Calculate attack surface score
        score = 0
        
        # Email exposure
        score += min(email_accounts / 100, 20)
        
        # Remote work increases risk
        if employees > 0:
            remote_percentage = (remote_workers / employees) * 100
            score += min(remote_percentage / 5, 20)
        
        # Third-party risk
        score += min(vendors_with_access * 2, 20)
        
        # Digital footprint
        score += min(web_apps * 3, 15)
        score += min(cloud_services * 2, 15)
        
        # Phishing susceptibility (assumed 30% baseline)
        surface.phishing_susceptibility = 30.0
        score += 10
        
        surface.attack_surface_score = int(min(score, 100))
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"ATTACK SURFACE ASSESSMENT")
            print(f"{'='*80}")
            print(f"\nOrganization: {self.organization}")
            print(f"Assessment Date: {surface.assessment_date.strftime('%Y-%m-%d')}")
            
            print(f"\nDigital Attack Surface:")
            print(f"  Email Accounts: {email_accounts:,}")
            print(f"  Web Applications: {web_apps}")
            print(f"  Cloud Services: {cloud_services}")
            
            print(f"\nHuman Attack Surface:")
            print(f"  Total Employees: {employees:,}")
            print(f"  Remote Workers: {remote_workers:,} ({(remote_workers/employees*100 if employees>0 else 0):.1f}%)")
            print(f"  Phishing Susceptibility: {surface.phishing_susceptibility:.1f}%")
            
            print(f"\nThird-Party Risk:")
            print(f"  Vendors with Access: {vendors_with_access}")
            
            print(f"\n{'='*80}")
            print(f"ATTACK SURFACE SCORE: {surface.attack_surface_score}/100")
            print(f"{'='*80}")
            
            if surface.attack_surface_score > 70:
                print(f"\n⚠️  LARGE ATTACK SURFACE - Significant exposure")
            elif surface.attack_surface_score > 40:
                print(f"\n⚠️  MODERATE ATTACK SURFACE - Standard enterprise risk")
            else:
                print(f"\n✓ SMALL ATTACK SURFACE - Limited exposure")
            
            print(f"\nRECOMMENDATIONS:")
            print(f"  1. Implement email authentication (SPF/DKIM/DMARC)")
            print(f"  2. Deploy phishing-resistant MFA")
            print(f"  3. Conduct regular security awareness training")
            print(f"  4. Review and minimize third-party access")
            print(f"  5. Implement zero trust architecture")
        
        return surface
    
    def assess_control_maturity(self) -> Dict:
        """
        Assess security control maturity across NIST functions.
        
        Maturity levels: Initial → Developing → Defined → Managed → Optimized
        """
        function_maturity = {
            NISTFunction.IDENTIFY: [],
            NISTFunction.PROTECT: [],
            NISTFunction.DETECT: [],
            NISTFunction.RESPOND: [],
            NISTFunction.RECOVER: []
        }
        
        # Group controls by NIST function
        for control in self.security_controls.values():
            function_maturity[control.nist_function].append(control)
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"NIST CYBERSECURITY FRAMEWORK MATURITY ASSESSMENT")
            print(f"{'='*80}")
            print(f"\nOrganization: {self.organization}")
            
            for function in NISTFunction:
                controls = function_maturity[function]
                print(f"\n{function.value.upper()} Function:")
                print(f"  Controls: {len(controls)}")
                
                if controls:
                    implemented = sum(1 for c in controls if c.implementation_status == "implemented")
                    partial = sum(1 for c in controls if c.implementation_status == "partial")
                    not_impl = sum(1 for c in controls if c.implementation_status == "not_implemented")
                    
                    print(f"  Implemented: {implemented}/{len(controls)}")
                    print(f"  Partial: {partial}/{len(controls)}")
                    print(f"  Not Implemented: {not_impl}/{len(controls)}")
                    
                    # List critical controls
                    critical = [c for c in controls if c.priority == "critical"]
                    if critical:
                        print(f"  Critical Controls:")
                        for c in critical:
                            status_icon = "✓" if c.implementation_status == "implemented" else "✗"
                            print(f"    {status_icon} {c.name}")
            
            print(f"\n{'='*80}")
            print(f"RECOMMENDATIONS:")
            print(f"{'='*80}")
            
            # Find gaps
            not_implemented = [c for c in self.security_controls.values() 
                             if c.implementation_status == "not_implemented" and c.priority in ["critical", "high"]]
            
            if not_implemented:
                print(f"\nPriority Gap Remediation:")
                for i, control in enumerate(sorted(not_implemented, key=lambda x: (x.priority != "critical", x.priority)), 1):
                    print(f"  {i}. {control.name} ({control.priority.upper()})")
                    print(f"     Category: {control.category.value.replace('_', ' ').title()}")
        
        return function_maturity
    
    def generate_control_recommendations(
        self,
        recent_incidents: List[str],
        budget: float = 100000.0
    ) -> List[SecurityControl]:
        """
        Generate prioritized control recommendations.
        
        Based on:
        - Recent incidents (reactive)
        - Risk assessment (proactive)
        - Budget constraints
        - Quick wins vs. long-term projects
        """
        recommendations = []
        
        # Find not-implemented critical controls
        critical_gaps = [c for c in self.security_controls.values()
                        if c.implementation_status != "implemented" and c.priority == "critical"]
        
        # Find high-priority gaps
        high_gaps = [c for c in self.security_controls.values()
                    if c.implementation_status != "implemented" and c.priority == "high"]
        
        recommendations.extend(critical_gaps)
        recommendations.extend(high_gaps)
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"CONTROL IMPLEMENTATION RECOMMENDATIONS")
            print(f"{'='*80}")
            print(f"\nBudget: ${budget:,.2f}")
            print(f"Recent Incidents: {len(recent_incidents)}")
            
            if recent_incidents:
                print(f"\nRecent Incident Types:")
                for incident in recent_incidents:
                    print(f"  • {incident}")
            
            print(f"\n{'='*80}")
            print(f"PRIORITIZED RECOMMENDATIONS")
            print(f"{'='*80}")
            
            for i, control in enumerate(recommendations[:10], 1):  # Top 10
                print(f"\n{i}. {control.name}")
                print(f"   Priority: {control.priority.upper()}")
                print(f"   Function: {control.nist_function.value.upper()}")
                print(f"   Type: {control.control_type.value.title()}")
                print(f"   Description: {control.description}")
                
                if i <= 3:
                    print(f"   ⚠️  IMMEDIATE ACTION REQUIRED")
        
        return recommendations


def demo_attack_prevention_framework():
    """Demonstrate attack prevention framework."""
    print("=" * 80)
    print("ATTACK PREVENTION & ORGANIZATIONAL POLICIES DEMONSTRATION")
    print("=" * 80)
    print("\nBased on: Erbschloe Chapter 4 (Securing Organizations)")
    print("Framework: NIST Cybersecurity Framework + Defense-in-Depth\n")
    
    framework = AttackPreventionFramework(organization="Global Enterprises Inc.", verbose=True)
    
    # Build defense-in-depth
    print("\n" + "=" * 80)
    print("DEFENSE-IN-DEPTH ARCHITECTURE")
    print("=" * 80)
    
    framework.create_defense_in_depth()
    
    # Assess attack surface
    print("\n\n" + "=" * 80)
    print("ATTACK SURFACE ASSESSMENT")
    print("=" * 80)
    
    surface = framework.assess_attack_surface(
        email_accounts=5000,
        employees=1200,
        remote_workers=800,  # 67% remote
        vendors_with_access=45,
        web_apps=12,
        cloud_services=8
    )
    
    # Set some controls as implemented
    framework.security_controls["PROTECT-02"].implementation_status = "implemented"
    framework.security_controls["PROTECT-02"].maturity_level = MaturityLevel.MANAGED
    
    framework.security_controls["PROTECT-03"].implementation_status = "implemented"
    framework.security_controls["PROTECT-03"].maturity_level = MaturityLevel.DEFINED
    
    framework.security_controls["DETECT-01"].implementation_status = "partial"
    
    # Maturity assessment
    print("\n\n" + "=" * 80)
    print("CONTROL MATURITY ASSESSMENT")
    print("=" * 80)
    
    framework.assess_control_maturity()
    
    # Generate recommendations
    print("\n\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)
    
    recommendations = framework.generate_control_recommendations(
        recent_incidents=["Phishing attack - 15 users clicked", "BEC attempt - $50K", "Credential stuffing"],
        budget=250000.0
    )
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("ATTACK PREVENTION & ORGANIZATIONAL POLICIES MODULE")
    print("Social Engineering Framework - Erbschloe Methodology")
    print("=" * 80)
    print("\n⚠️  FOR ORGANIZATIONAL SECURITY ARCHITECTURE")
    print("⚠️  NIST Framework + Defense-in-Depth Implementation\n")
    
    demo_attack_prevention_framework()
    
    print("\n" + "=" * 80)
    print("ATTACK PREVENTION DEMONSTRATION COMPLETE")
    print("=" * 80)
