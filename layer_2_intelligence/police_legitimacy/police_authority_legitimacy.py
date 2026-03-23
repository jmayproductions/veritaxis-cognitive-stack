"""
Police Authority & Legitimacy Assessment Module
==============================================

Police legitimacy, procedural justice, and corruption risk assessment system.
Based on "Policing Citizens: Authority and Rights" - comprehensive analysis
of police authority, citizen compliance, corruption patterns, and reform.

Core Framework:
- Procedural Justice → Citizen Compliance (Tyler model)
- "Invitational Edge" Corruption Risk (Brodeur 1981)
- Police Discretion vs. Rule of Law Tension
- Youth Victimization/Harassment Imbalance
- Crime-Fighting Mythology vs. Service Reality

Key Findings:
- Public (not police) detect most crime - police respond to citizen reports
- Police discretion endemic (cannot strictly enforce law)
- "Invitational edges of corruption" - same actions, proper/improper motives
- Youth over-supervised in public space, under-protected as victims
- Procedural justice > crime control for legitimacy
- Scandal-prone occupation (nether world beyond respectability limits)

Corruption Patterns:
- "Verballing" (fabricating confessions)
- Evidence manipulation
- Selective enforcement by class/race
- Noble cause corruption (ends justify means)

Applications:
- Police department legitimacy scoring
- Corruption risk assessment (invitational edge detection)
- Procedural justice audit (citizen trust predictor)
- Youth policing imbalance detection
- Reform intervention targeting

Framework: Veritaxis Police Legitimacy Module
Version: 1.0.0
Status: Operational
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMS - POLICE LEGITIMACY CLASSIFICATION
# ============================================================================

class LegitimacyLevel(Enum):
    """Police legitimacy levels (procedural justice theory)"""
    HIGHLY_LEGITIMATE = "highly_legitimate"  # Strong trust, voluntary compliance
    LEGITIMATE = "legitimate"  # Adequate trust, general compliance
    CONTESTED = "contested"  # Mixed trust, selective compliance
    ILLEGITIMATE = "illegitimate"  # Low trust, resistance common
    CRISIS = "crisis"  # Collapse of trust, open defiance


class CorruptionRisk(Enum):
    """Corruption risk levels (invitational edge model)"""
    MINIMAL = "minimal"  # Strong institutional controls
    LOW = "low"  # Adequate oversight
    MODERATE = "moderate"  # Some invitational edges crossed
    HIGH = "high"  # Endemic rule-bending
    SYSTEMIC = "systemic"  # Institutional corruption


class PoliceFunction(Enum):
    """Police function types (crime vs. service)"""
    CRIME_FIGHTING = "crime_fighting"  # Coercive enforcement
    ORDER_MAINTENANCE = "order_maintenance"  # Public space control
    SERVICE_PROVISION = "service_provision"  # Assistance to public
    COMMUNITY_ENGAGEMENT = "community_engagement"  # Relationship building
    ADMINISTRATIVE = "administrative"  # Paperwork, bureaucracy


class ProceduralJusticeElement(Enum):
    """Procedural justice components (Tyler model)"""
    VOICE = "voice"  # Citizens heard in process
    NEUTRALITY = "neutrality"  # Unbiased decision-making
    RESPECT = "respect"  # Dignified treatment
    TRUSTWORTHINESS = "trustworthiness"  # Benevolent intentions


class CorruptionType(Enum):
    """Police corruption types"""
    VERBALLING = "verballing"  # Fabricating confessions/statements
    EVIDENCE_MANIPULATION = "evidence_manipulation"  # Planting, tampering
    SELECTIVE_ENFORCEMENT = "selective_enforcement"  # Class/race bias
    NOBLE_CAUSE = "noble_cause"  # Rule-breaking for "good" outcomes
    BRUTALITY = "brutality"  # Excessive force
    BRIBERY = "bribery"  # Financial corruption
    THEFT = "theft"  # Stealing from suspects/crime scenes
    PROTECTION_RACKET = "protection_racket"  # Protecting criminals


class VictimGroup(Enum):
    """Groups victimized by police malpractice"""
    YOUTH = "youth"  # Over-policed, under-protected
    ETHNIC_MINORITIES = "ethnic_minorities"  # Racist policing
    WORKING_CLASS = "working_class"  # Class-based enforcement
    MENTALLY_ILL = "mentally_ill"  # Inadequate crisis response
    HOMELESS = "homeless"  # Status-based harassment
    PROTESTERS = "protesters"  # Political suppression


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class PoliceDepartmentProfile:
    """Police department characteristics for legitimacy assessment"""
    department_id: str
    department_name: str
    jurisdiction: str
    population_served: int
    officers_count: int
    
    # Procedural justice metrics (0-1 scale)
    citizen_voice_mechanisms: float = 0.5  # Complaint systems, civilian review
    decision_neutrality: float = 0.5  # Bias-free enforcement
    respectful_treatment: float = 0.5  # Dignity in interactions
    trustworthiness_perception: float = 0.5  # Public confidence
    
    # Corruption indicators
    misconduct_complaints_per_1000: float = 0.0  # Annual rate
    sustained_complaints_rate: float = 0.0  # % investigated complaints sustained
    use_of_force_incidents_per_1000: float = 0.0  # Annual rate
    officer_prosecutions_annual: int = 0
    civil_rights_violations: int = 0
    
    # Transparency & accountability
    body_camera_deployment: float = 0.0  # % officers with cameras
    complaint_transparency: bool = False  # Public complaint data
    independent_oversight: bool = False  # Civilian review board
    early_warning_system: bool = False  # Problem officer tracking
    
    # Community relations
    community_policing_hrs_per_officer: float = 0.0  # Annual hours
    youth_engagement_programs: int = 0
    minority_representation: float = 0.0  # % officers from minority communities
    
    # Service vs. enforcement balance
    crime_fighting_emphasis: float = 0.7  # 0=service, 1=enforcement
    arrest_rate_per_1000: float = 0.0  # Annual arrests per 1000 population
    citation_rate_per_1000: float = 0.0  # Annual citations
    
    # Scandal history
    major_scandals_5yr: int = 0  # Scandals in last 5 years
    consent_decree: bool = False  # Under federal oversight
    reform_mandates: List[str] = field(default_factory=list)


@dataclass
class LegitimacyAssessment:
    """Police department legitimacy assessment"""
    department_id: str
    legitimacy_level: LegitimacyLevel
    legitimacy_score: float  # 0-1 scale
    
    # Component scores
    procedural_justice_score: float
    accountability_score: float
    community_trust_score: float
    corruption_risk_score: float
    
    # Procedural justice breakdown
    voice_score: float
    neutrality_score: float
    respect_score: float
    trustworthiness_score: float
    
    # Risk factors
    corruption_risks: List[CorruptionType] = field(default_factory=list)
    victimized_groups: List[VictimGroup] = field(default_factory=list)
    invitational_edges_identified: int = 0
    
    # Compliance prediction
    predicted_voluntary_compliance_rate: float = 0.5
    predicted_resistance_rate: float = 0.2
    
    # Recommendations
    reform_priorities: List[str] = field(default_factory=list)
    intervention_strategies: List[str] = field(default_factory=list)
    legitimacy_building_actions: List[str] = field(default_factory=list)


@dataclass
class CorruptionRiskProfile:
    """Individual officer or unit corruption risk"""
    officer_id: str
    risk_level: CorruptionRisk
    risk_score: float  # 0-1 scale
    
    # Invitational edge exposure
    invitational_edges: List[str] = field(default_factory=list)
    edge_crossings_suspected: int = 0
    
    # Indicators
    excessive_force_incidents: int = 0
    citizen_complaints: int = 0
    evidence_discrepancies: int = 0
    arrest_dismissal_rate: float = 0.0  # % arrests not prosecuted
    
    # Corruption types at risk
    corruption_vulnerabilities: List[CorruptionType] = field(default_factory=list)
    
    # Protective factors
    body_camera_usage: bool = False
    supervision_level: float = 0.5  # 0=minimal, 1=close
    ethics_training_hours: int = 0
    
    # Interventions
    recommended_interventions: List[str] = field(default_factory=list)


@dataclass
class YouthPolicingImbalance:
    """Youth victimization vs. harassment imbalance analysis"""
    jurisdiction: str
    youth_population: int
    
    # Harassment metrics (over-policing)
    youth_stops_annual: int = 0
    youth_citations_annual: int = 0
    youth_arrests_annual: int = 0
    public_space_harassment_incidents: int = 0
    
    # Victimization metrics (under-protection)
    youth_victimization_reports: int = 0
    youth_crimes_investigated: int = 0
    youth_crimes_solved: int = 0
    youth_protection_hours: float = 0.0
    
    # Imbalance calculation
    harassment_rate_per_1000_youth: float = 0.0
    victimization_response_rate: float = 0.0  # % reports investigated
    imbalance_ratio: float = 1.0  # harassment/protection
    
    # Youth perception
    youth_trust_score: float = 0.3  # Default low
    youth_fear_of_police: float = 0.5
    youth_willingness_to_report: float = 0.3


# ============================================================================
# CORE POLICE LEGITIMACY SYSTEM
# ============================================================================

class PoliceLegitimacySystem:
    """
    Police Authority & Legitimacy Assessment System
    
    Based on procedural justice theory (Tyler) + invitational edge corruption model:
    - Legitimacy = Procedural Justice (voice, neutrality, respect, trust)
    - Compliance driven by legitimacy (not deterrence)
    - Corruption risk from "invitational edges" (proper/improper motive ambiguity)
    - Youth imbalance: over-supervised in public, under-protected as victims
    
    Core Formula: Legitimacy = (Procedural Justice × Accountability) - Corruption Risk
    """
    
    def __init__(self):
        self.name = "Police Legitimacy Assessment System"
        self.version = "1.0.0"
        self.source = "Policing Citizens: Authority and Rights"
        
        # Procedural justice weights (Tyler model)
        self.procedural_justice_weights = {
            "voice": 0.25,  # Citizens heard
            "neutrality": 0.30,  # Unbiased decisions
            "respect": 0.20,  # Dignified treatment
            "trustworthiness": 0.25  # Benevolent intentions
        }
        
        # Legitimacy component weights
        self.legitimacy_weights = {
            "procedural_justice": 0.40,  # Strongest predictor
            "accountability": 0.25,
            "community_trust": 0.20,
            "corruption_risk": 0.15  # Negative weight
        }
        
        # Invitational edges (corruption temptations)
        self.invitational_edges = [
            "Evidence handling (planting vs. preserving)",
            "Interrogation (coercion vs. persuasion)",
            "Use of force (necessary vs. excessive)",
            "Arrests (legitimate vs. harassment)",
            "Informant management (cooperation vs. exploitation)",
            "Discretion (fairness vs. bias)",
            "Noble cause (justice vs. rule-breaking)",
            "Gratuities (appreciation vs. bribery)"
        ]
    
    
    def assess_legitimacy(self, department: PoliceDepartmentProfile) -> LegitimacyAssessment:
        """
        Assess police department legitimacy
        
        Methodology:
        1. Calculate procedural justice score (4 components)
        2. Calculate accountability score
        3. Calculate community trust score
        4. Calculate corruption risk score
        5. Weighted overall legitimacy
        6. Identify victimized groups
        7. Generate reform recommendations
        """
        
        # Component 1: Procedural justice (Tyler model)
        voice_score = department.citizen_voice_mechanisms
        neutrality_score = department.decision_neutrality
        respect_score = department.respectful_treatment
        trustworthiness_score = department.trustworthiness_perception
        
        procedural_justice = (
            voice_score * self.procedural_justice_weights["voice"] +
            neutrality_score * self.procedural_justice_weights["neutrality"] +
            respect_score * self.procedural_justice_weights["respect"] +
            trustworthiness_score * self.procedural_justice_weights["trustworthiness"]
        )
        
        # Component 2: Accountability
        accountability = self._calculate_accountability(department)
        
        # Component 3: Community trust
        community_trust = self._calculate_community_trust(department)
        
        # Component 4: Corruption risk (negative factor)
        corruption_risk = self._calculate_corruption_risk(department)
        
        # Weighted overall legitimacy
        legitimacy_score = (
            procedural_justice * self.legitimacy_weights["procedural_justice"] +
            accountability * self.legitimacy_weights["accountability"] +
            community_trust * self.legitimacy_weights["community_trust"] -
            (corruption_risk * self.legitimacy_weights["corruption_risk"])
        )
        
        legitimacy_score = min(1.0, max(0.0, legitimacy_score))
        
        # Determine legitimacy level
        legitimacy_level = self._determine_legitimacy_level(legitimacy_score, department)
        
        # Identify corruption risks
        corruption_risks = self._identify_corruption_types(department)
        
        # Identify victimized groups
        victimized_groups = self._identify_victimized_groups(department)
        
        # Count invitational edges crossed
        invitational_edges_count = self._count_invitational_edges(department, corruption_risk)
        
        # Predict compliance rates
        voluntary_compliance = self._predict_compliance(procedural_justice, legitimacy_score)
        resistance_rate = self._predict_resistance(legitimacy_score, corruption_risk)
        
        # Generate recommendations
        reform_priorities = self._generate_reform_priorities(
            department, procedural_justice, accountability, corruption_risk
        )
        interventions = self._generate_interventions(corruption_risks, victimized_groups)
        legitimacy_actions = self._generate_legitimacy_building_actions(
            voice_score, neutrality_score, respect_score, trustworthiness_score
        )
        
        return LegitimacyAssessment(
            department_id=department.department_id,
            legitimacy_level=legitimacy_level,
            legitimacy_score=legitimacy_score,
            procedural_justice_score=procedural_justice,
            accountability_score=accountability,
            community_trust_score=community_trust,
            corruption_risk_score=corruption_risk,
            voice_score=voice_score,
            neutrality_score=neutrality_score,
            respect_score=respect_score,
            trustworthiness_score=trustworthiness_score,
            corruption_risks=corruption_risks,
            victimized_groups=victimized_groups,
            invitational_edges_identified=invitational_edges_count,
            predicted_voluntary_compliance_rate=voluntary_compliance,
            predicted_resistance_rate=resistance_rate,
            reform_priorities=reform_priorities,
            intervention_strategies=interventions,
            legitimacy_building_actions=legitimacy_actions
        )
    
    
    def _calculate_accountability(self, dept: PoliceDepartmentProfile) -> float:
        """Calculate accountability score"""
        
        # Transparency measures
        transparency = 0.0
        if dept.complaint_transparency:
            transparency += 0.3
        if dept.independent_oversight:
            transparency += 0.3
        if dept.early_warning_system:
            transparency += 0.2
        transparency += dept.body_camera_deployment * 0.2
        
        # Misconduct response
        sustained_rate = dept.sustained_complaints_rate
        low_misconduct = 1.0 - min(1.0, dept.misconduct_complaints_per_1000 / 50.0)
        
        # Oversight penalty
        consent_decree_penalty = 0.3 if dept.consent_decree else 0.0
        
        accountability = (transparency * 0.5 + sustained_rate * 0.3 + low_misconduct * 0.2) - consent_decree_penalty
        
        return min(1.0, max(0.0, accountability))
    
    
    def _calculate_community_trust(self, dept: PoliceDepartmentProfile) -> float:
        """Calculate community trust score"""
        
        # Representation
        representation_score = min(1.0, dept.minority_representation * 2.0)
        
        # Community engagement
        engagement = min(1.0, dept.community_policing_hrs_per_officer / 100.0)
        youth_programs = min(1.0, dept.youth_engagement_programs / 10.0)
        
        # Service orientation
        service_balance = 1.0 - dept.crime_fighting_emphasis
        
        trust = (
            representation_score * 0.25 +
            engagement * 0.30 +
            youth_programs * 0.15 +
            service_balance * 0.30
        )
        
        return trust
    
    
    def _calculate_corruption_risk(self, dept: PoliceDepartmentProfile) -> float:
        """Calculate corruption risk (invitational edge model)"""
        
        # Misconduct indicators
        misconduct_risk = min(1.0, dept.misconduct_complaints_per_1000 / 50.0)
        force_risk = min(1.0, dept.use_of_force_incidents_per_1000 / 20.0)
        
        # Prosecution/violation indicators
        prosecution_risk = min(1.0, dept.officer_prosecutions_annual / 10.0)
        civil_rights_risk = min(1.0, dept.civil_rights_violations / 5.0)
        
        # Scandal history
        scandal_risk = min(1.0, dept.major_scandals_5yr / 3.0)
        
        # Protective factors (reduce risk)
        body_cam_protection = dept.body_camera_deployment * 0.3
        oversight_protection = 0.2 if dept.independent_oversight else 0.0
        
        risk = (
            misconduct_risk * 0.25 +
            force_risk * 0.20 +
            prosecution_risk * 0.20 +
            civil_rights_risk * 0.20 +
            scandal_risk * 0.15
        ) - (body_cam_protection + oversight_protection)
        
        return min(1.0, max(0.0, risk))
    
    
    def _determine_legitimacy_level(self, score: float, dept: PoliceDepartmentProfile) -> LegitimacyLevel:
        """Determine legitimacy level from score"""
        
        # Consent decree = automatic crisis/illegitimate
        if dept.consent_decree or dept.major_scandals_5yr >= 3:
            return LegitimacyLevel.CRISIS
        
        if score >= 0.75:
            return LegitimacyLevel.HIGHLY_LEGITIMATE
        elif score >= 0.60:
            return LegitimacyLevel.LEGITIMATE
        elif score >= 0.40:
            return LegitimacyLevel.CONTESTED
        elif score >= 0.25:
            return LegitimacyLevel.ILLEGITIMATE
        else:
            return LegitimacyLevel.CRISIS
    
    
    def _identify_corruption_types(self, dept: PoliceDepartmentProfile) -> List[CorruptionType]:
        """Identify corruption types at risk"""
        
        risks = []
        
        if dept.use_of_force_incidents_per_1000 > 10:
            risks.append(CorruptionType.BRUTALITY)
        
        if dept.decision_neutrality < 0.5:
            risks.append(CorruptionType.SELECTIVE_ENFORCEMENT)
        
        if dept.sustained_complaints_rate < 0.1 and dept.misconduct_complaints_per_1000 > 20:
            risks.append(CorruptionType.EVIDENCE_MANIPULATION)
            risks.append(CorruptionType.VERBALLING)
        
        if dept.crime_fighting_emphasis > 0.8:
            risks.append(CorruptionType.NOBLE_CAUSE)
        
        if dept.officer_prosecutions_annual > 5:
            risks.append(CorruptionType.BRIBERY)
        
        return risks
    
    
    def _identify_victimized_groups(self, dept: PoliceDepartmentProfile) -> List[VictimGroup]:
        """Identify groups victimized by policing practices"""
        
        groups = []
        
        if dept.youth_engagement_programs < 3:
            groups.append(VictimGroup.YOUTH)
        
        if dept.minority_representation < 0.3 and dept.decision_neutrality < 0.5:
            groups.append(VictimGroup.ETHNIC_MINORITIES)
        
        if dept.crime_fighting_emphasis > 0.7:
            groups.append(VictimGroup.WORKING_CLASS)
        
        if dept.use_of_force_incidents_per_1000 > 15:
            groups.append(VictimGroup.MENTALLY_ILL)
        
        return groups
    
    
    def _count_invitational_edges(self, dept: PoliceDepartmentProfile, corruption_risk: float) -> int:
        """Count invitational edges crossed (corruption temptations)"""
        
        # Estimate based on corruption risk
        edge_count = int(corruption_risk * len(self.invitational_edges))
        
        return edge_count
    
    
    def _predict_compliance(self, procedural_justice: float, legitimacy: float) -> float:
        """Predict voluntary compliance rate (Tyler model)"""
        
        # Procedural justice primary predictor
        compliance = procedural_justice * 0.7 + legitimacy * 0.3
        
        return compliance
    
    
    def _predict_resistance(self, legitimacy: float, corruption_risk: float) -> float:
        """Predict citizen resistance rate"""
        
        resistance = (1.0 - legitimacy) * 0.6 + corruption_risk * 0.4
        
        return min(0.9, resistance)
    
    
    def _generate_reform_priorities(self, dept: PoliceDepartmentProfile, 
                                   pj: float, accountability: float, corruption: float) -> List[str]:
        """Generate reform priorities"""
        
        priorities = []
        
        if pj < 0.5:
            priorities.append("CRITICAL: Implement procedural justice training")
        
        if accountability < 0.4:
            priorities.append("URGENT: Establish independent civilian oversight")
        
        if not dept.body_camera_deployment > 0.8:
            priorities.append("HIGH: Mandate body camera usage (currently {:.0%})".format(dept.body_camera_deployment))
        
        if corruption > 0.6:
            priorities.append("CRITICAL: Anti-corruption task force required")
        
        if dept.consent_decree:
            priorities.append("FEDERAL MANDATE: Comply with consent decree reforms")
        
        if dept.community_policing_hrs_per_officer < 50:
            priorities.append("MEDIUM: Increase community policing hours")
        
        return priorities
    
    
    def _generate_interventions(self, corruption_risks: List[CorruptionType], 
                                victimized_groups: List[VictimGroup]) -> List[str]:
        """Generate intervention strategies"""
        
        interventions = []
        
        if CorruptionType.VERBALLING in corruption_risks:
            interventions.append("Mandatory recording of all interrogations")
        
        if CorruptionType.BRUTALITY in corruption_risks:
            interventions.append("De-escalation training and use-of-force review board")
        
        if CorruptionType.SELECTIVE_ENFORCEMENT in corruption_risks:
            interventions.append("Bias audit and diversity recruitment")
        
        if VictimGroup.YOUTH in victimized_groups:
            interventions.append("Youth liaison officers and school resource officer reform")
        
        if VictimGroup.ETHNIC_MINORITIES in victimized_groups:
            interventions.append("Racial bias training and stop-data collection")
        
        return interventions
    
    
    def _generate_legitimacy_building_actions(self, voice: float, neutrality: float, 
                                              respect: float, trust: float) -> List[str]:
        """Generate legitimacy-building actions (procedural justice)"""
        
        actions = []
        
        if voice < 0.5:
            actions.append("Create accessible complaint mechanisms with citizen feedback")
        
        if neutrality < 0.5:
            actions.append("Implement objective decision-making criteria and bias training")
        
        if respect < 0.5:
            actions.append("Dignity and respect training, community engagement")
        
        if trust < 0.5:
            actions.append("Transparency initiatives, public accountability forums")
        
        actions.append("Shift from crime-fighting to service provision emphasis")
        
        return actions
    
    
    def assess_youth_policing_imbalance(self, youth_data: YouthPolicingImbalance) -> Dict[str, Any]:
        """
        Assess youth victimization/harassment imbalance
        
        Research finding: Youth over-supervised in public space but under-protected as victims
        """
        
        # Calculate rates
        if youth_data.youth_population > 0:
            harassment_rate = (
                (youth_data.youth_stops_annual + youth_data.youth_citations_annual + 
                 youth_data.youth_arrests_annual + youth_data.public_space_harassment_incidents)
                / youth_data.youth_population * 1000
            )
        else:
            harassment_rate = 0.0
        
        # Calculate victimization response
        if youth_data.youth_victimization_reports > 0:
            response_rate = youth_data.youth_crimes_investigated / youth_data.youth_victimization_reports
        else:
            response_rate = 0.0
        
        # Calculate imbalance ratio
        if response_rate > 0:
            imbalance = harassment_rate / (response_rate * 100)
        else:
            imbalance = 999.0  # Extreme imbalance
        
        # Determine severity
        if imbalance > 10:
            severity = "EXTREME"
        elif imbalance > 5:
            severity = "HIGH"
        elif imbalance > 2:
            severity = "MODERATE"
        else:
            severity = "BALANCED"
        
        return {
            "jurisdiction": youth_data.jurisdiction,
            "harassment_rate_per_1000": harassment_rate,
            "victimization_response_rate": response_rate,
            "imbalance_ratio": imbalance,
            "severity": severity,
            "youth_trust_score": youth_data.youth_trust_score,
            "recommendations": self._generate_youth_recommendations(imbalance, response_rate)
        }
    
    
    def _generate_youth_recommendations(self, imbalance: float, response_rate: float) -> List[str]:
        """Generate youth policing reform recommendations"""
        
        recs = []
        
        if imbalance > 5:
            recs.append("CRITICAL: Reduce public space harassment (stop-and-frisk reform)")
        
        if response_rate < 0.5:
            recs.append("URGENT: Increase youth victimization investigation rates")
        
        recs.append("Establish youth advisory councils")
        recs.append("School resource officer reform (service vs. enforcement)")
        recs.append("Youth-focused community policing initiatives")
        
        return recs


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def quick_legitimacy_assessment(
    department_name: str,
    procedural_justice: float,
    accountability: float,
    corruption_indicators: int,
    consent_decree: bool = False
) -> Dict[str, Any]:
    """Quick legitimacy assessment for rapid evaluation"""
    
    dept = PoliceDepartmentProfile(
        department_id=f"{department_name}_quick",
        department_name=department_name,
        jurisdiction=department_name,
        population_served=500000,
        officers_count=1000,
        citizen_voice_mechanisms=procedural_justice,
        decision_neutrality=procedural_justice,
        respectful_treatment=procedural_justice,
        trustworthiness_perception=procedural_justice,
        independent_oversight=accountability > 0.6,
        body_camera_deployment=accountability,
        misconduct_complaints_per_1000=corruption_indicators,
        consent_decree=consent_decree
    )
    
    system = PoliceLegitimacySystem()
    assessment = system.assess_legitimacy(dept)
    
    return {
        "department": department_name,
        "legitimacy_level": assessment.legitimacy_level.value,
        "legitimacy_score": f"{assessment.legitimacy_score:.0%}",
        "procedural_justice": f"{assessment.procedural_justice_score:.0%}",
        "corruption_risk": f"{assessment.corruption_risk_score:.0%}",
        "voluntary_compliance": f"{assessment.predicted_voluntary_compliance_rate:.0%}",
        "top_priorities": assessment.reform_priorities[:3],
        "invitational_edges_crossed": assessment.invitational_edges_identified
    }
