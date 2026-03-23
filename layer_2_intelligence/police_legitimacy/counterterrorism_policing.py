"""
Police Legitimacy - Counterterrorism Policing Module

Implements counterterrorism policing strategies while maintaining community relations
and police legitimacy, balancing security with procedural justice.

Classes:
    - TerrorismThreat: Threat assessment and tracking
    - CounterterrorismOperation: CT operations management
    - IntelligenceLedPolicing: Intelligence-led strategies
    - MinorityPolicing: Policing in minority communities
    - SecurityMeasure: Security measure implementation
    
Enumerations:
    - ThreatLevel: Critical to low
    - ThreatType: Domestic, international, lone wolf, etc.
    - OperationType: Prevention, investigation, response
    - MinorityConcern: Profiling, discrimination, trust
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict


class ThreatLevel(Enum):
    """Terrorism threat levels"""
    CRITICAL = "critical"  # Imminent attack
    SEVERE = "severe"  # Highly likely
    SUBSTANTIAL = "substantial"  # Strong possibility
    MODERATE = "moderate"  # Possible but not likely
    LOW = "low"  # Unlikely


class ThreatType(Enum):
    """Types of terrorism threats"""
    INTERNATIONAL = "international"  # Foreign terrorist organizations
    DOMESTIC = "domestic"  # Domestic extremists
    LONE_WOLF = "lone_wolf"  # Individual actors
    CYBER = "cyber"  # Cyber terrorism
    BIOTERRORISM = "bioterrorism"  # Biological weapons
    CHEMICAL = "chemical"  # Chemical weapons
    RADIOLOGICAL = "radiological"  # Radiological/nuclear
    VEHICLE_RAMMING = "vehicle_ramming"  # Vehicle attacks
    EXPLOSIVE = "explosive"  # Bombings
    ARMED_ASSAULT = "armed_assault"  # Active shooter/armed attack


class OperationType(Enum):
    """Types of counterterrorism operations"""
    PREVENTION = "prevention"  # Preventive measures
    INVESTIGATION = "investigation"  # Active investigation
    SURVEILLANCE = "surveillance"  # Monitoring suspects
    INTERDICTION = "interdiction"  # Stopping attacks
    RESPONSE = "response"  # Responding to attacks
    INTELLIGENCE_GATHERING = "intelligence_gathering"  # Intel collection
    COMMUNITY_ENGAGEMENT = "community_engagement"  # Community partnerships


class MinorityConcern(Enum):
    """Concerns in minority community policing"""
    PROFILING = "profiling"  # Racial/ethnic profiling
    DISCRIMINATION = "discrimination"  # Discriminatory treatment
    TRUST_DEFICIT = "trust_deficit"  # Lack of trust
    OVER_POLICING = "over_policing"  # Excessive enforcement
    SURVEILLANCE_CONCERNS = "surveillance_concerns"  # Intrusive monitoring
    STIGMATIZATION = "stigmatization"  # Community stigma
    LEGITIMACY_CRISIS = "legitimacy_crisis"  # Loss of legitimacy


class IntelligenceSource(Enum):
    """Sources of intelligence"""
    COMMUNITY_TIP = "community_tip"  # Community information
    INFORMANT = "informant"  # Paid/unpaid informant
    SURVEILLANCE = "surveillance"  # Technical surveillance
    SIGNALS_INTELLIGENCE = "signals_intelligence"  # SIGINT
    HUMAN_INTELLIGENCE = "human_intelligence"  # HUMINT
    OPEN_SOURCE = "open_source"  # Public information
    FOREIGN_PARTNER = "foreign_partner"  # Foreign intelligence
    LAW_ENFORCEMENT = "law_enforcement"  # Other agencies


@dataclass
class TerrorismThreat:
    """Terrorism threat assessment"""
    threat_id: str
    threat_type: ThreatType
    threat_level: ThreatLevel
    reported_date: datetime
    
    description: str = ""
    target: Optional[str] = None  # Potential target
    suspects: List[str] = field(default_factory=list)
    organizations_involved: List[str] = field(default_factory=list)
    
    intelligence_sources: List[IntelligenceSource] = field(default_factory=list)
    credibility: str = "unverified"  # verified, credible, unverified, low
    
    prevention_measures: List[str] = field(default_factory=list)
    investigation_status: str = "open"  # open, monitoring, closed
    
    community_notification: bool = False
    public_alert: bool = False
    
    def escalate_threat(self, new_level: ThreatLevel, reason: str) -> None:
        """Escalate threat level"""
        self.threat_level = new_level
        self.prevention_measures.append(f"Threat escalated to {new_level.value}: {reason}")
    
    def add_suspect(self, suspect_name: str, affiliation: str, evidence: str) -> None:
        """Add suspect to threat"""
        self.suspects.append(f"{suspect_name} ({affiliation}): {evidence}")
    
    def add_intelligence(self, source: IntelligenceSource, information: str) -> None:
        """Add intelligence to threat"""
        if source not in self.intelligence_sources:
            self.intelligence_sources.append(source)
    
    def implement_prevention(self, measure: str) -> None:
        """Implement prevention measure"""
        self.prevention_measures.append(f"{datetime.now().date()}: {measure}")
    
    def notify_community(self, notification_method: str) -> None:
        """Notify affected community"""
        self.community_notification = True
    
    def issue_public_alert(self, alert_message: str) -> None:
        """Issue public threat alert"""
        self.public_alert = True


@dataclass
class CounterterrorismOperation:
    """Counterterrorism operation management"""
    operation_id: str
    operation_name: str
    operation_type: OperationType
    start_date: datetime
    end_date: Optional[datetime] = None
    
    commander: str = ""
    officers_assigned: int = 0
    partner_agencies: List[str] = field(default_factory=list)
    
    targets: List[str] = field(default_factory=list)
    intelligence_basis: str = ""
    legal_authority: str = ""  # Warrant, authorization, etc.
    
    actions_taken: List[str] = field(default_factory=list)
    arrests_made: int = 0
    evidence_collected: List[str] = field(default_factory=list)
    
    community_impact: Optional[str] = None
    legitimacy_concerns: List[str] = field(default_factory=list)
    procedural_justice_measures: List[str] = field(default_factory=list)
    
    operation_status: str = "planning"  # planning, active, completed, suspended
    success_metrics: Dict[str, any] = field(default_factory=dict)
    
    def add_partner_agency(self, agency: str, role: str) -> None:
        """Add partner agency"""
        self.partner_agencies.append(f"{agency}: {role}")
    
    def log_action(self, action: str, procedural_justice_maintained: bool = True) -> None:
        """Log operation action"""
        self.actions_taken.append(f"{datetime.now()}: {action}")
        if procedural_justice_maintained:
            self.procedural_justice_measures.append(f"PJ maintained during: {action}")
    
    def make_arrest(self, suspect: str, charges: str, procedure_followed: bool = True) -> None:
        """Record arrest"""
        self.arrests_made += 1
        self.actions_taken.append(f"Arrest: {suspect} - Charges: {charges}")
        if not procedure_followed:
            self.legitimacy_concerns.append(f"Procedural concerns in arrest of {suspect}")
    
    def collect_evidence(self, evidence: str, collection_method: str) -> None:
        """Record evidence collection"""
        self.evidence_collected.append(f"{evidence} (Method: {collection_method})")
    
    def assess_community_impact(self, impact: str, mitigation: str) -> None:
        """Assess impact on community relations"""
        self.community_impact = impact
        if mitigation:
            self.procedural_justice_measures.append(f"Mitigation: {mitigation}")
    
    def raise_legitimacy_concern(self, concern: str) -> None:
        """Document legitimacy concern"""
        self.legitimacy_concerns.append(concern)
    
    def complete_operation(self, outcome: str) -> None:
        """Complete operation"""
        self.operation_status = "completed"
        self.end_date = datetime.now()
        self.success_metrics["outcome"] = outcome


@dataclass
class IntelligenceLedPolicing:
    """Intelligence-led policing strategy"""
    jurisdiction: str
    intelligence_unit: str
    
    intelligence_products: List[Dict[str, any]] = field(default_factory=list)
    threats_monitored: List[TerrorismThreat] = field(default_factory=list)
    operations_launched: List[CounterterrorismOperation] = field(default_factory=list)
    
    community_intelligence_sources: int = 0
    informant_network_size: int = 0
    
    analysis_capabilities: List[str] = field(default_factory=list)
    information_sharing: List[str] = field(default_factory=list)  # Partner agencies
    
    privacy_protections: List[str] = field(default_factory=list)
    oversight_mechanisms: List[str] = field(default_factory=list)
    
    def produce_intelligence(self, title: str, source: IntelligenceSource,
                            classification: str, findings: str) -> None:
        """Produce intelligence product"""
        product = {
            "title": title,
            "source": source.value,
            "classification": classification,
            "findings": findings,
            "date": datetime.now().isoformat()
        }
        self.intelligence_products.append(product)
    
    def monitor_threat(self, threat: TerrorismThreat) -> None:
        """Add threat to monitoring list"""
        self.threats_monitored.append(threat)
    
    def launch_operation(self, operation: CounterterrorismOperation) -> None:
        """Launch CT operation based on intelligence"""
        self.operations_launched.append(operation)
    
    def develop_community_source(self, community: str, liaison: str) -> None:
        """Develop community intelligence source"""
        self.community_intelligence_sources += 1
    
    def add_analysis_capability(self, capability: str) -> None:
        """Add intelligence analysis capability"""
        self.analysis_capabilities.append(capability)
    
    def share_intelligence(self, partner_agency: str, protocol: str) -> None:
        """Share intelligence with partner"""
        if partner_agency not in self.information_sharing:
            self.information_sharing.append(f"{partner_agency} ({protocol})")
    
    def implement_privacy_protection(self, protection: str) -> None:
        """Implement privacy protection measure"""
        self.privacy_protections.append(protection)
    
    def establish_oversight(self, mechanism: str) -> None:
        """Establish oversight mechanism"""
        self.oversight_mechanisms.append(mechanism)


@dataclass
class MinorityPolicing:
    """Policing in minority communities with CT considerations"""
    community_name: str
    population: int
    minority_type: str  # Ethnic, religious, immigrant, etc.
    
    threat_environment: str = "normal"  # normal, elevated, high
    ct_operations_conducted: int = 0
    
    concerns_raised: List[MinorityConcern] = field(default_factory=list)
    trust_score: Optional[float] = None  # 0-100
    cooperation_level: str = "low"  # low, moderate, high
    
    profiling_complaints: int = 0
    discrimination_allegations: int = 0
    
    legitimacy_building_efforts: List[str] = field(default_factory=list)
    community_liaisons: List[str] = field(default_factory=list)
    transparency_initiatives: List[str] = field(default_factory=list)
    
    intelligence_cooperation: int = 0  # Tips provided by community
    positive_interactions: int = 0
    negative_interactions: int = 0
    
    def raise_concern(self, concern: MinorityConcern, description: str) -> None:
        """Raise community concern"""
        if concern not in self.concerns_raised:
            self.concerns_raised.append(concern)
        
        if concern == MinorityConcern.PROFILING:
            self.profiling_complaints += 1
        elif concern == MinorityConcern.DISCRIMINATION:
            self.discrimination_allegations += 1
    
    def implement_legitimacy_effort(self, effort: str, expected_impact: str) -> None:
        """Implement legitimacy-building effort"""
        self.legitimacy_building_efforts.append(f"{effort}: {expected_impact}")
    
    def assign_liaison(self, officer_name: str, cultural_background: str) -> None:
        """Assign community liaison officer"""
        self.community_liaisons.append(f"{officer_name} ({cultural_background})")
    
    def enhance_transparency(self, initiative: str) -> None:
        """Enhance transparency"""
        self.transparency_initiatives.append(initiative)
    
    def receive_intelligence(self, tip_type: str, actionable: bool) -> None:
        """Record community intelligence cooperation"""
        self.intelligence_cooperation += 1
        if actionable:
            self.positive_interactions += 1
    
    def record_interaction(self, interaction_type: str, positive: bool) -> None:
        """Record police-community interaction"""
        if positive:
            self.positive_interactions += 1
        else:
            self.negative_interactions += 1
    
    def assess_cooperation(self) -> str:
        """Assess community cooperation level"""
        if self.intelligence_cooperation >= 10 and self.positive_interactions > self.negative_interactions * 2:
            self.cooperation_level = "high"
        elif self.intelligence_cooperation >= 5:
            self.cooperation_level = "moderate"
        else:
            self.cooperation_level = "low"
        
        return self.cooperation_level


@dataclass
class SecurityMeasure:
    """Security measure implementation"""
    measure_id: str
    measure_name: str
    implemented_date: datetime
    
    purpose: str = ""  # Threat prevention, deterrence, detection
    target_threat: Optional[ThreatType] = None
    
    security_benefit: str = ""
    community_impact: str = ""
    legitimacy_cost: Optional[str] = None
    
    locations: List[str] = field(default_factory=list)
    affected_communities: List[str] = field(default_factory=list)
    
    procedural_safeguards: List[str] = field(default_factory=list)
    transparency_measures: List[str] = field(default_factory=list)
    complaint_mechanism: Optional[str] = None
    
    effectiveness_rating: Optional[float] = None  # 0-100
    legitimacy_rating: Optional[float] = None  # 0-100
    
    def deploy_to_location(self, location: str, justification: str) -> None:
        """Deploy security measure to location"""
        self.locations.append(f"{location}: {justification}")
    
    def identify_affected_community(self, community: str, impact: str) -> None:
        """Identify affected community"""
        self.affected_communities.append(f"{community}: {impact}")
    
    def add_safeguard(self, safeguard: str) -> None:
        """Add procedural safeguard"""
        self.procedural_safeguards.append(safeguard)
    
    def enhance_transparency(self, measure: str) -> None:
        """Enhance transparency"""
        self.transparency_measures.append(measure)
    
    def establish_complaint_process(self, process: str) -> None:
        """Establish complaint mechanism"""
        self.complaint_mechanism = process
    
    def evaluate_measure(self, effectiveness: float, legitimacy: float) -> None:
        """Evaluate security measure"""
        self.effectiveness_rating = effectiveness
        self.legitimacy_rating = legitimacy
        
        if legitimacy < 40:
            self.legitimacy_cost = f"Low legitimacy rating: {legitimacy}/100"


def balance_security_legitimacy(security_need: float, legitimacy_impact: float) -> str:
    """
    Balance security needs with legitimacy concerns
    
    Args:
        security_need: Security necessity score (0-100)
        legitimacy_impact: Negative impact on legitimacy (0-100, higher=worse)
    
    Returns:
        Recommendation: implement, reconsider, reject
    """
    if security_need >= 80 and legitimacy_impact <= 40:
        return "implement"  # High security need, acceptable legitimacy cost
    elif security_need >= 60 and legitimacy_impact <= 30:
        return "implement"  # Moderate security need, low legitimacy cost
    elif security_need >= 80 and legitimacy_impact <= 60:
        return "implement_with_safeguards"  # High security need, add protections
    elif legitimacy_impact >= 70:
        return "reject"  # Unacceptable legitimacy cost
    else:
        return "reconsider"  # Review alternatives


def calculate_community_cooperation_score(trust: float, positive_interactions: int,
                                          negative_interactions: int,
                                          intelligence_tips: int) -> float:
    """
    Calculate community cooperation score
    
    Args:
        trust: Trust score (0-100)
        positive_interactions: Count of positive police-community interactions
        negative_interactions: Count of negative interactions
        intelligence_tips: Count of intelligence tips provided
    
    Returns:
        Cooperation score (0-100)
    """
    # Trust weight: 50%
    trust_component = trust * 0.5
    
    # Interaction ratio weight: 30%
    total_interactions = positive_interactions + negative_interactions
    if total_interactions > 0:
        interaction_ratio = (positive_interactions / total_interactions) * 100
    else:
        interaction_ratio = 50  # Neutral if no interactions
    interaction_component = interaction_ratio * 0.3
    
    # Intelligence tips weight: 20%
    # Normalize tips (10 tips = 100%)
    tips_component = min(intelligence_tips * 10, 100) * 0.2
    
    return trust_component + interaction_component + tips_component
