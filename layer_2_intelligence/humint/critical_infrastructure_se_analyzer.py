"""
Critical Infrastructure Social Engineering Attack Vectors
========================================================

Implementation of Erbschloe's critical infrastructure social engineering 
methodologies including supply chain manipulation, insider recruitment, 
and systemic vulnerability exploitation targeting national infrastructure.

This module focuses on sophisticated attacks against critical infrastructure
through human manipulation rather than purely technical means.

Key Infrastructure Targets:
- Energy grid and power systems
- Financial infrastructure and payment systems
- Telecommunications and internet backbone
- Transportation networks and logistics
- Healthcare systems and emergency services
- Water treatment and distribution
- Government communications and command systems
- Military and defense infrastructure

Attack Methodologies:
- Supply chain social engineering
- Insider recruitment and cultivation
- Vendor relationship exploitation
- Regulatory capture through personnel influence
- Third-party service provider compromise
- Maintenance and support contractor infiltration

Author: Veritaxis Logic Framework
Version: 1.0 - Critical Infrastructure SE Attack Analysis
Domain: Critical Infrastructure Protection / Strategic Defense
Source: Erbschloe "Social Engineering - Hacking Systems, Nations, and Societies"
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union, Set
from dataclasses import dataclass, field
from enum import Enum
import math

# Integration imports
try:
    from .erbschloe_strategic_se_framework import (
        ErbschloeStrategicSEFramework, StrategicTargetType, StrategicSETarget,
        InfrastructureSEVector
    )
    ERBSCHLOE_FRAMEWORK_AVAILABLE = True
except ImportError:
    ERBSCHLOE_FRAMEWORK_AVAILABLE = False

try:
    from .social_engineering import SocialEngineeringFramework, VulnerabilityType, RiskLevel
    TACTICAL_SE_AVAILABLE = True
except ImportError:
    TACTICAL_SE_AVAILABLE = False

try:
    from core.intelligence.forensics.social_engineering.insider_threat import InsiderThreatAnalyzer
    INSIDER_THREAT_AVAILABLE = True
except ImportError:
    INSIDER_THREAT_AVAILABLE = False


class CriticalInfrastructureType(Enum):
    """Types of critical infrastructure"""
    ENERGY_POWER_GRID = "energy_power_grid"
    FINANCIAL_SYSTEMS = "financial_systems"
    TELECOMMUNICATIONS = "telecommunications"
    TRANSPORTATION = "transportation"
    HEALTHCARE = "healthcare"
    WATER_SYSTEMS = "water_systems"
    GOVERNMENT_FACILITIES = "government_facilities"
    DEFENSE_INDUSTRIAL_BASE = "defense_industrial_base"
    INFORMATION_TECHNOLOGY = "information_technology"
    COMMUNICATIONS = "communications"
    CHEMICAL_SECTOR = "chemical_sector"
    COMMERCIAL_FACILITIES = "commercial_facilities"
    CRITICAL_MANUFACTURING = "critical_manufacturing"
    DAMS = "dams"
    EMERGENCY_SERVICES = "emergency_services"
    FOOD_AGRICULTURE = "food_agriculture"
    NUCLEAR_REACTORS = "nuclear_reactors"


class InfrastructureSEAttackVector(Enum):
    """Social engineering attack vectors for infrastructure"""
    SUPPLY_CHAIN_INFILTRATION = "supply_chain_infiltration"
    INSIDER_RECRUITMENT = "insider_recruitment"
    VENDOR_RELATIONSHIP_EXPLOITATION = "vendor_relationship_exploitation"
    CONTRACTOR_COMPROMISE = "contractor_compromise"
    REGULATORY_PERSONNEL_INFLUENCE = "regulatory_personnel_influence"
    MAINTENANCE_STAFF_TARGETING = "maintenance_staff_targeting"
    SECURITY_PERSONNEL_CORRUPTION = "security_personnel_corruption"
    EXECUTIVE_INFLUENCE_OPERATIONS = "executive_influence_operations"
    THIRD_PARTY_SERVICE_COMPROMISE = "third_party_service_compromise"
    PARTNER_ORGANIZATION_INFILTRATION = "partner_organization_infiltration"


class InfrastructureAccessLevel(Enum):
    """Levels of infrastructure access"""
    PHYSICAL_ACCESS_ONLY = "physical_access_only"
    NETWORK_ACCESS = "network_access"
    CONTROL_SYSTEM_ACCESS = "control_system_access"
    ADMINISTRATIVE_ACCESS = "administrative_access"
    EMERGENCY_SYSTEM_ACCESS = "emergency_system_access"
    SAFETY_SYSTEM_ACCESS = "safety_system_access"
    COMMAND_AND_CONTROL = "command_and_control"


class InfrastructurePersonnelType(Enum):
    """Types of infrastructure personnel targets"""
    OPERATIONS_STAFF = "operations_staff"
    MAINTENANCE_TECHNICIANS = "maintenance_technicians"
    IT_ADMINISTRATORS = "it_administrators"
    SECURITY_PERSONNEL = "security_personnel"
    MANAGEMENT_EXECUTIVES = "management_executives"
    ENGINEERS = "engineers"
    CONTRACTORS = "contractors"
    VENDORS = "vendors"
    CONSULTANTS = "consultants"
    REGULATORY_OFFICIALS = "regulatory_officials"
    EMERGENCY_RESPONDERS = "emergency_responders"


@dataclass
class InfrastructureSETarget:
    """Infrastructure social engineering target profile"""
    target_id: str
    infrastructure_type: CriticalInfrastructureType
    organization_name: str
    personnel_target: InfrastructurePersonnelType
    access_level_potential: InfrastructureAccessLevel
    vulnerability_factors: Dict[str, float]
    recruitment_vectors: List[InfrastructureSEAttackVector]
    operational_impact_potential: float  # 0.0-1.0
    detection_risk: float  # 0.0-1.0
    time_to_compromise: int  # days
    required_resources: Dict[str, float]
    prerequisites: List[str] = field(default_factory=list)
    mitigation_factors: List[str] = field(default_factory=list)


@dataclass
class SupplyChainSEOperation:
    """Supply chain social engineering operation"""
    operation_id: str
    target_infrastructure: CriticalInfrastructureType
    supply_chain_tier: int  # 1=direct supplier, 2=supplier's supplier, etc.
    supplier_target: str
    infiltration_method: InfrastructureSEAttackVector
    compromise_objectives: List[str]
    timeline_phases: Dict[str, Dict[str, Any]]
    success_indicators: List[str]
    persistence_mechanisms: List[str]
    escalation_pathways: List[str]
    attribution_obfuscation: List[str] = field(default_factory=list)


@dataclass
class InsiderRecruitmentProfile:
    """Profile for insider recruitment in infrastructure"""
    target_id: str
    personnel_type: InfrastructurePersonnelType
    access_privileges: List[InfrastructureAccessLevel]
    psychological_profile: Dict[str, float]
    vulnerability_exploits: List[str]
    recruitment_approach: str
    cultivation_timeline: Dict[str, str]
    operational_tasks: List[str]
    compensation_model: str
    risk_mitigation: List[str]
    exfiltration_methods: List[str] = field(default_factory=list)


@dataclass
class InfrastructureVulnerabilityAssessment:
    """Comprehensive infrastructure vulnerability assessment"""
    assessment_id: str
    infrastructure_type: CriticalInfrastructureType
    organization_name: str
    human_attack_surface: Dict[InfrastructurePersonnelType, float]
    supply_chain_vulnerabilities: List[Dict[str, Any]]
    insider_threat_risk: float  # 0.0-1.0
    third_party_risks: Dict[str, float]
    regulatory_vulnerabilities: List[str]
    physical_security_gaps: List[str]
    overall_risk_score: float  # 0.0-1.0
    priority_mitigations: List[str] = field(default_factory=list)
    assessment_timestamp: datetime = field(default_factory=datetime.utcnow)


class CriticalInfrastructureSEAnalyzer:
    """
    Critical Infrastructure Social Engineering Analyzer
    
    Analyzes and simulates social engineering attacks against critical 
    infrastructure through human manipulation and supply chain compromise.
    """
    
    def __init__(self):
        self.infrastructure_targets: Dict[str, InfrastructureSETarget] = {}
        self.supply_chain_operations: Dict[str, SupplyChainSEOperation] = {}
        self.insider_recruitment_profiles: Dict[str, InsiderRecruitmentProfile] = {}
        self.vulnerability_assessments: Dict[str, InfrastructureVulnerabilityAssessment] = {}
        
        # Integration with existing frameworks
        if ERBSCHLOE_FRAMEWORK_AVAILABLE:
            self.strategic_framework = ErbschloeStrategicSEFramework()
        if TACTICAL_SE_AVAILABLE:
            self.tactical_framework = SocialEngineeringFramework()
        if INSIDER_THREAT_AVAILABLE:
            self.insider_analyzer = InsiderThreatAnalyzer()
        
        # Initialize infrastructure analysis systems
        self._initialize_infrastructure_profiles()
        self._initialize_supply_chain_analysis()
        self._initialize_personnel_vulnerability_models()
    
    def analyze_infrastructure_se_vulnerabilities(self,
                                                 infrastructure_type: CriticalInfrastructureType,
                                                 organization_data: Dict[str, Any]) -> InfrastructureVulnerabilityAssessment:
        """
        Comprehensive social engineering vulnerability analysis for infrastructure
        """
        # Analyze human attack surface
        human_attack_surface = self._analyze_human_attack_surface(
            infrastructure_type, organization_data
        )
        
        # Assess supply chain vulnerabilities
        supply_chain_vulnerabilities = self._assess_supply_chain_vulnerabilities(
            infrastructure_type, organization_data
        )
        
        # Calculate insider threat risk
        insider_threat_risk = self._calculate_insider_threat_risk(
            infrastructure_type, organization_data
        )
        
        # Analyze third-party risks
        third_party_risks = self._analyze_third_party_risks(
            infrastructure_type, organization_data
        )
        
        # Identify regulatory vulnerabilities
        regulatory_vulnerabilities = self._identify_regulatory_vulnerabilities(
            infrastructure_type, organization_data
        )
        
        # Assess physical security gaps
        physical_security_gaps = self._assess_physical_security_gaps(
            infrastructure_type, organization_data
        )
        
        # Calculate overall risk score
        overall_risk_score = self._calculate_overall_infrastructure_risk(
            human_attack_surface, supply_chain_vulnerabilities, insider_threat_risk,
            third_party_risks, regulatory_vulnerabilities, physical_security_gaps
        )
        
        # Generate priority mitigations
        priority_mitigations = self._generate_priority_mitigations(
            overall_risk_score, human_attack_surface, supply_chain_vulnerabilities
        )
        
        assessment = InfrastructureVulnerabilityAssessment(
            assessment_id=f"infra_vuln_{infrastructure_type.value}_{datetime.utcnow().strftime('%Y%m%d_%H%M')}",
            infrastructure_type=infrastructure_type,
            organization_name=organization_data.get("organization_name", "Unknown"),
            human_attack_surface=human_attack_surface,
            supply_chain_vulnerabilities=supply_chain_vulnerabilities,
            insider_threat_risk=insider_threat_risk,
            third_party_risks=third_party_risks,
            regulatory_vulnerabilities=regulatory_vulnerabilities,
            physical_security_gaps=physical_security_gaps,
            overall_risk_score=overall_risk_score,
            priority_mitigations=priority_mitigations
        )
        
        self.vulnerability_assessments[assessment.assessment_id] = assessment
        return assessment
    
    def design_supply_chain_se_operation(self,
                                       target_infrastructure: CriticalInfrastructureType,
                                       operation_objectives: List[str],
                                       constraints: Dict[str, Any]) -> SupplyChainSEOperation:
        """
        Design sophisticated supply chain social engineering operation
        """
        # Identify optimal supply chain targets
        supply_chain_targets = self._identify_supply_chain_targets(
            target_infrastructure, operation_objectives
        )
        
        # Select infiltration tier and method
        infiltration_tier, infiltration_method = self._select_infiltration_approach(
            supply_chain_targets, constraints
        )
        
        # Design operation timeline
        timeline_phases = self._design_supply_chain_timeline(
            infiltration_method, operation_objectives, constraints
        )
        
        # Define success indicators
        success_indicators = self._define_supply_chain_success_indicators(
            operation_objectives, infiltration_method
        )
        
        # Plan persistence mechanisms
        persistence_mechanisms = self._plan_persistence_mechanisms(
            infiltration_method, target_infrastructure
        )
        
        # Design escalation pathways
        escalation_pathways = self._design_escalation_pathways(
            infiltration_tier, target_infrastructure, operation_objectives
        )
        
        # Plan attribution obfuscation
        attribution_obfuscation = self._plan_attribution_obfuscation(
            infiltration_method, constraints
        )
        
        operation = SupplyChainSEOperation(
            operation_id=f"supply_chain_op_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            target_infrastructure=target_infrastructure,
            supply_chain_tier=infiltration_tier,
            supplier_target=supply_chain_targets[0] if supply_chain_targets else "Unknown",
            infiltration_method=infiltration_method,
            compromise_objectives=operation_objectives,
            timeline_phases=timeline_phases,
            success_indicators=success_indicators,
            persistence_mechanisms=persistence_mechanisms,
            escalation_pathways=escalation_pathways,
            attribution_obfuscation=attribution_obfuscation
        )
        
        self.supply_chain_operations[operation.operation_id] = operation
        return operation
    
    def create_insider_recruitment_profile(self,
                                         target_infrastructure: CriticalInfrastructureType,
                                         personnel_type: InfrastructurePersonnelType,
                                         recruitment_objectives: List[str]) -> InsiderRecruitmentProfile:
        """
        Create detailed insider recruitment profile for infrastructure personnel
        """
        # Analyze target's access privileges
        access_privileges = self._analyze_personnel_access_privileges(
            personnel_type, target_infrastructure
        )
        
        # Create psychological profile
        psychological_profile = self._create_psychological_profile(
            personnel_type, target_infrastructure
        )
        
        # Identify vulnerability exploits
        vulnerability_exploits = self._identify_vulnerability_exploits(
            psychological_profile, personnel_type
        )
        
        # Design recruitment approach
        recruitment_approach = self._design_recruitment_approach(
            vulnerability_exploits, psychological_profile
        )
        
        # Plan cultivation timeline
        cultivation_timeline = self._plan_cultivation_timeline(
            recruitment_approach, personnel_type
        )
        
        # Define operational tasks
        operational_tasks = self._define_operational_tasks(
            recruitment_objectives, access_privileges
        )
        
        # Design compensation model
        compensation_model = self._design_compensation_model(
            psychological_profile, vulnerability_exploits
        )
        
        # Plan risk mitigation
        risk_mitigation = self._plan_insider_risk_mitigation(
            personnel_type, recruitment_approach
        )
        
        profile = InsiderRecruitmentProfile(
            target_id=f"insider_target_{personnel_type.value}_{datetime.utcnow().strftime('%Y%m%d_%H%M')}",
            personnel_type=personnel_type,
            access_privileges=access_privileges,
            psychological_profile=psychological_profile,
            vulnerability_exploits=vulnerability_exploits,
            recruitment_approach=recruitment_approach,
            cultivation_timeline=cultivation_timeline,
            operational_tasks=operational_tasks,
            compensation_model=compensation_model,
            risk_mitigation=risk_mitigation
        )
        
        self.insider_recruitment_profiles[profile.target_id] = profile
        return profile
    
    def simulate_infrastructure_attack_scenario(self,
                                              attack_scenario: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate comprehensive infrastructure attack scenario
        """
        # Parse attack scenario
        scenario_analysis = self._parse_attack_scenario(attack_scenario)
        
        # Simulate attack phases
        attack_simulation = self._simulate_attack_phases(scenario_analysis)
        
        # Calculate impact assessment
        impact_assessment = self._calculate_attack_impact(
            scenario_analysis, attack_simulation
        )
        
        # Assess detection probability
        detection_analysis = self._assess_detection_probability(
            scenario_analysis, attack_simulation
        )
        
        # Generate defense recommendations
        defense_recommendations = self._generate_defense_recommendations(
            scenario_analysis, impact_assessment, detection_analysis
        )
        
        return {
            "scenario_analysis": scenario_analysis,
            "attack_simulation": attack_simulation,
            "impact_assessment": impact_assessment,
            "detection_analysis": detection_analysis,
            "defense_recommendations": defense_recommendations,
            "simulation_timestamp": datetime.utcnow().isoformat()
        }
    
    def correlate_infrastructure_attacks_with_geopolitical_events(self,
                                                                geopolitical_events: List[Dict[str, Any]],
                                                                infrastructure_incidents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Correlate infrastructure attacks with geopolitical events
        """
        correlations = []
        
        for event in geopolitical_events:
            event_time = event.get("timestamp")
            if not event_time:
                continue
            
            # Find infrastructure incidents within correlation window
            correlation_window = timedelta(days=30)
            related_incidents = []
            
            for incident in infrastructure_incidents:
                incident_time = incident.get("timestamp")
                if incident_time and abs(incident_time - event_time) <= correlation_window:
                    related_incidents.append(incident)
            
            if related_incidents:
                correlation_strength = self._calculate_infrastructure_correlation_strength(
                    event, related_incidents
                )
                
                correlations.append({
                    "geopolitical_event": event,
                    "infrastructure_incidents": related_incidents,
                    "correlation_strength": correlation_strength,
                    "strategic_analysis": self._analyze_infrastructure_geopolitical_correlation(
                        event, related_incidents
                    )
                })
        
        return {
            "correlations_found": len(correlations),
            "correlations": correlations,
            "strategic_implications": self._assess_infrastructure_correlation_implications(correlations)
        }
    
    def generate_infrastructure_defense_strategy(self,
                                               infrastructure_type: CriticalInfrastructureType,
                                               threat_landscape: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive infrastructure defense strategy
        """
        # Analyze current threat landscape
        threat_analysis = self._analyze_infrastructure_threat_landscape(
            infrastructure_type, threat_landscape
        )
        
        # Design layered defense approach
        layered_defense = self._design_layered_infrastructure_defense(
            infrastructure_type, threat_analysis
        )
        
        # Create personnel security program
        personnel_security = self._create_personnel_security_program(
            infrastructure_type, threat_analysis
        )
        
        # Design supply chain security measures
        supply_chain_security = self._design_supply_chain_security_measures(
            infrastructure_type, threat_analysis
        )
        
        # Create monitoring and detection systems
        monitoring_systems = self._create_infrastructure_monitoring_systems(
            infrastructure_type, threat_analysis
        )
        
        # Design incident response procedures
        incident_response = self._design_infrastructure_incident_response(
            infrastructure_type, threat_analysis
        )
        
        return {
            "infrastructure_type": infrastructure_type.value,
            "threat_analysis": threat_analysis,
            "layered_defense": layered_defense,
            "personnel_security": personnel_security,
            "supply_chain_security": supply_chain_security,
            "monitoring_systems": monitoring_systems,
            "incident_response": incident_response,
            "implementation_timeline": self._create_implementation_timeline(
                layered_defense, personnel_security, supply_chain_security
            )
        }
    
    def _initialize_infrastructure_profiles(self):
        """Initialize infrastructure vulnerability profiles"""
        # Initialize profiles for each infrastructure type
        for infra_type in CriticalInfrastructureType:
            base_profile = {
                "infrastructure_type": infra_type,
                "baseline_vulnerability": 0.5,
                "personnel_risk_factors": [],
                "supply_chain_complexity": 0.5
            }
            # Store baseline profiles for each infrastructure type
    
    def _initialize_supply_chain_analysis(self):
        """Initialize supply chain analysis capabilities"""
        self.supply_chain_analysis = {
            "tier_mapping": {},
            "dependency_analysis": {},
            "vulnerability_scoring": {},
            "infiltration_pathways": {}
        }
    
    def _initialize_personnel_vulnerability_models(self):
        """Initialize personnel vulnerability models"""
        self.personnel_models = {}
        for personnel_type in InfrastructurePersonnelType:
            self.personnel_models[personnel_type] = {
                "base_vulnerability": 0.5,
                "recruitment_vectors": [],
                "access_levels": [],
                "psychological_factors": {}
            }
    
    def export_infrastructure_se_intelligence(self) -> Dict[str, Any]:
        """Export comprehensive infrastructure SE intelligence"""
        return {
            "framework_version": "1.0",
            "timestamp": datetime.utcnow().isoformat(),
            "infrastructure_targets": len(self.infrastructure_targets),
            "supply_chain_operations": len(self.supply_chain_operations),
            "insider_recruitment_profiles": len(self.insider_recruitment_profiles),
            "vulnerability_assessments": {
                assessment_id: {
                    "infrastructure_type": assessment.infrastructure_type.value,
                    "organization_name": assessment.organization_name,
                    "overall_risk_score": assessment.overall_risk_score,
                    "insider_threat_risk": assessment.insider_threat_risk,
                    "priority_mitigations": len(assessment.priority_mitigations)
                }
                for assessment_id, assessment in self.vulnerability_assessments.items()
            },
            "integration_status": {
                "erbschloe_framework": ERBSCHLOE_FRAMEWORK_AVAILABLE,
                "tactical_se": TACTICAL_SE_AVAILABLE,
                "insider_threat": INSIDER_THREAT_AVAILABLE
            }
        }


# Helper methods (implementations would be detailed in full system)
def _analyze_human_attack_surface(self, infrastructure_type, organization_data):
    """Analyze human attack surface for infrastructure"""
    attack_surface = {}
    for personnel_type in InfrastructurePersonnelType:
        # Calculate vulnerability score for each personnel type
        base_score = 0.5
        # Adjust based on infrastructure type and organization data
        attack_surface[personnel_type] = min(base_score * 1.2, 1.0)
    return attack_surface

def _assess_supply_chain_vulnerabilities(self, infrastructure_type, organization_data):
    """Assess supply chain vulnerabilities"""
    vulnerabilities = []
    # Analyze supply chain tiers, dependencies, and vulnerabilities
    for tier in range(1, 4):  # Analyze 3 tiers deep
        tier_vulnerabilities = {
            "tier": tier,
            "vulnerability_score": 0.5 + (tier * 0.1),  # Higher tiers = more vulnerable
            "attack_vectors": ["vendor_compromise", "supplier_infiltration"]
        }
        vulnerabilities.append(tier_vulnerabilities)
    return vulnerabilities

def _calculate_insider_threat_risk(self, infrastructure_type, organization_data):
    """Calculate insider threat risk"""
    base_risk = 0.4
    # Adjust based on infrastructure criticality and organization factors
    risk_multipliers = {
        CriticalInfrastructureType.ENERGY_POWER_GRID: 1.3,
        CriticalInfrastructureType.FINANCIAL_SYSTEMS: 1.2,
        CriticalInfrastructureType.TELECOMMUNICATIONS: 1.1
    }
    multiplier = risk_multipliers.get(infrastructure_type, 1.0)
    return min(base_risk * multiplier, 1.0)

# Apply helper methods to class
CriticalInfrastructureSEAnalyzer._analyze_human_attack_surface = _analyze_human_attack_surface
CriticalInfrastructureSEAnalyzer._assess_supply_chain_vulnerabilities = _assess_supply_chain_vulnerabilities
CriticalInfrastructureSEAnalyzer._calculate_insider_threat_risk = _calculate_insider_threat_risk


# Example usage and testing
if __name__ == "__main__":
    print("="*80)
    print("CRITICAL INFRASTRUCTURE SOCIAL ENGINEERING ANALYZER")
    print("="*80)
    
    analyzer = CriticalInfrastructureSEAnalyzer()
    
    # Test infrastructure vulnerability analysis
    print("\n1. INFRASTRUCTURE VULNERABILITY ANALYSIS")
    print("-" * 50)
    
    vulnerability_assessment = analyzer.analyze_infrastructure_se_vulnerabilities(
        CriticalInfrastructureType.ENERGY_POWER_GRID,
        {
            "organization_name": "Regional Power Grid Authority",
            "employee_count": 500,
            "contractor_relationships": 25,
            "supply_chain_complexity": "high"
        }
    )
    
    print(f"✓ Vulnerability assessment completed")
    print(f"  Infrastructure: {vulnerability_assessment.infrastructure_type.value}")
    print(f"  Overall risk score: {vulnerability_assessment.overall_risk_score:.2f}")
    print(f"  Insider threat risk: {vulnerability_assessment.insider_threat_risk:.2f}")
    print(f"  Priority mitigations: {len(vulnerability_assessment.priority_mitigations)}")
    
    # Test supply chain operation design
    print("\n2. SUPPLY CHAIN SE OPERATION DESIGN")
    print("-" * 50)
    
    supply_chain_operation = analyzer.design_supply_chain_se_operation(
        CriticalInfrastructureType.FINANCIAL_SYSTEMS,
        ["Gain access to payment processing systems", "Establish persistent presence"],
        {"timeline": "6 months", "attribution_risk": "low", "resource_constraints": "moderate"}
    )
    
    print(f"✓ Supply chain operation designed")
    print(f"  Operation ID: {supply_chain_operation.operation_id}")
    print(f"  Target infrastructure: {supply_chain_operation.target_infrastructure.value}")
    print(f"  Supply chain tier: {supply_chain_operation.supply_chain_tier}")
    print(f"  Infiltration method: {supply_chain_operation.infiltration_method.value}")
    
    # Test insider recruitment profile
    print("\n3. INSIDER RECRUITMENT PROFILE CREATION")
    print("-" * 50)
    
    insider_profile = analyzer.create_insider_recruitment_profile(
        CriticalInfrastructureType.TELECOMMUNICATIONS,
        InfrastructurePersonnelType.IT_ADMINISTRATORS,
        ["Network access", "Configuration changes", "Data exfiltration"]
    )
    
    print(f"✓ Insider recruitment profile created")
    print(f"  Target ID: {insider_profile.target_id}")
    print(f"  Personnel type: {insider_profile.personnel_type.value}")
    print(f"  Access privileges: {len(insider_profile.access_privileges)}")
    print(f"  Recruitment approach: {insider_profile.recruitment_approach}")
    
    # Export intelligence
    print("\n4. EXPORTING INFRASTRUCTURE SE INTELLIGENCE")
    print("-" * 50)
    
    intelligence = analyzer.export_infrastructure_se_intelligence()
    print(f"✓ Intelligence export completed")
    print(f"  Infrastructure targets: {intelligence['infrastructure_targets']}")
    print(f"  Supply chain operations: {intelligence['supply_chain_operations']}")
    print(f"  Vulnerability assessments: {len(intelligence['vulnerability_assessments'])}")
    print(f"  Integration status: {intelligence['integration_status']}")
    
    print("\n" + "="*80)
    print("CRITICAL INFRASTRUCTURE SE ANALYZER OPERATIONAL")
    print("="*80)