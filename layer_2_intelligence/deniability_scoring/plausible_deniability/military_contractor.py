"""
MODULE 145: MILITARY CONTRACTOR DOMAIN
Plausible Deniability Detection for Private Military Companies (PMCs)

This module detects plausible deniability patterns in military contractor operations - 
private security firms acting as deniable extensions of state power. Includes PMC pipelines,
procurement anomalies, personnel cross-links, defense supply chain opacity, and contractor-state nexus.

Detection Rules R45-R49:
- R45: PMC Pipeline Opacity (0-25) - Contractor recruitment from state military
- R46: Procurement Anomaly (0-20) - Defense contracts with irregular processes
- R47: Personnel Cross-Links (0-20) - Revolving door between state/contractor
- R48: Operational Overlap (0-20) - PMC operations aligned with state interests
- R49: Legal Insulation (0-15) - Liability shields and regulatory exemptions

MCDS (Military Contractor Deniability Score): 0-100 aggregate suspicion
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json


class ContractorType(Enum):
    """PMC classification"""
    SECURITY_SERVICES = "security"  # Static security
    ARMED_OPERATIONS = "armed_ops"  # Combat operations
    LOGISTICS_SUPPORT = "logistics"  # Supply chain
    TRAINING_ADVISORY = "training"  # Military training
    INTELLIGENCE = "intelligence"  # Intelligence gathering
    CYBER_OPERATIONS = "cyber"  # Cyber warfare


class ContractStatus(Enum):
    """Contract award classification"""
    COMPETITIVE_BID = "competitive"  # Open bidding
    SOLE_SOURCE = "sole_source"  # Single contractor
    NO_BID = "no_bid"  # No competitive process
    EMERGENCY = "emergency"  # Emergency procurement
    CLASSIFIED = "classified"  # Classified contract


class OperationalZone(Enum):
    """Geographic operational classification"""
    DOMESTIC = "domestic"
    ALLIED_TERRITORY = "allied"
    NEUTRAL_TERRITORY = "neutral"
    HOSTILE_TERRITORY = "hostile"
    CONFLICT_ZONE = "conflict"


# ============================================================================
# ARCHETYPE 1: PMC PIPELINE OPACITY
# ============================================================================

@dataclass
class PMC_PipelineOpacity:
    """
    Detection of contractor recruitment from state military units.
    
    Suspicion Triggers:
    - >50% PMC personnel are former state military (25 points)
    - Recent separation from military <6 months (20 points)
    - Elite unit personnel (SOF, intelligence) (8 points each, max 30)
    - Active duty personnel moonlighting as contractors (25 points)
    - PMC recruitment at military bases (15 points)
    """
    contractor_name: str
    total_personnel: int = 0
    former_military_personnel: int = 0
    recent_separations_under_6mo: int = 0  # Separated <6 months ago
    elite_unit_personnel: int = 0  # SOF, intel, cyber
    active_duty_moonlighting: int = 0
    recruitment_at_military_facilities: bool = False
    state_military_source: str = ""
    shared_training_facilities: bool = False
    personnel_details: List[Dict] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate PMC pipeline opacity suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious recruitment pipeline
        """
        score = 0.0
        
        if self.total_personnel == 0:
            return 0.0
        
        # High percentage of former military
        military_rate = self.former_military_personnel / self.total_personnel
        if military_rate > 0.75:
            score += 30
        elif military_rate > 0.50:
            score += 25
        elif military_rate > 0.30:
            score += 15
        
        # Recent separations (rapid transition)
        if self.recent_separations_under_6mo > 0:
            recent_rate = self.recent_separations_under_6mo / max(self.former_military_personnel, 1)
            if recent_rate > 0.5:
                score += 20
            elif recent_rate > 0.3:
                score += 12
        
        # Elite unit personnel
        elite_score = min(self.elite_unit_personnel * 8, 30)
        score += elite_score
        
        # Active duty moonlighting
        if self.active_duty_moonlighting > 0:
            score += 25
        
        # Recruitment at bases
        if self.recruitment_at_military_facilities:
            score += 15
        
        # Shared training facilities
        if self.shared_training_facilities:
            score += 12
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 2: PROCUREMENT ANOMALY
# ============================================================================

@dataclass
class ProcurementAnomaly:
    """
    Detection of defense contracts with irregular processes.
    
    Suspicion Triggers:
    - No-bid contracts >$10M (30 points)
    - Sole-source justification weak (20 points)
    - Cost overruns >50% of original contract (15 points)
    - Contract modifications >100% increase (20 points)
    - Emergency procurement without emergency (25 points)
    """
    contract_id: str
    contractor_name: str
    contract_value: float  # USD
    contract_status: ContractStatus
    competitive_bidders: int = 0
    sole_source_justification: str = ""
    original_value: float = 0.0
    final_value: float = 0.0
    modifications_count: int = 0
    emergency_declaration: bool = False
    actual_emergency: bool = False
    oversight_committee_approval: bool = False
    
    def calculate_suspicion(self) -> float:
        """
        Calculate procurement anomaly suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious procurement
        """
        score = 0.0
        
        # No-bid contracts
        if self.contract_status == ContractStatus.NO_BID:
            if self.contract_value > 10_000_000:
                score += 30
            elif self.contract_value > 5_000_000:
                score += 20
        
        # Sole-source with weak justification
        if self.contract_status == ContractStatus.SOLE_SOURCE:
            if len(self.sole_source_justification) < 50:  # Weak justification
                score += 20
        
        # Cost overruns
        if self.original_value > 0 and self.final_value > 0:
            overrun_rate = (self.final_value - self.original_value) / self.original_value
            if overrun_rate > 1.0:  # >100% overrun
                score += 25
            elif overrun_rate > 0.5:  # >50% overrun
                score += 15
            elif overrun_rate > 0.25:
                score += 8
        
        # Contract modifications
        if self.modifications_count > 10:
            score += 20
        elif self.modifications_count > 5:
            score += 10
        
        # Emergency without emergency
        if self.emergency_declaration and not self.actual_emergency:
            score += 25
        
        # No oversight approval
        if self.contract_value > 50_000_000 and not self.oversight_committee_approval:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 3: PERSONNEL CROSS-LINKS
# ============================================================================

@dataclass
class PersonnelCrossLinks:
    """
    Detection of revolving door between state and contractor.
    
    Suspicion Triggers:
    - Officials join contractors within 1 year (8 points each, max 30)
    - Senior officials (flag officers, SES) (12 points each, max 30)
    - Officials overseeing contracts join that contractor (25 points)
    - Contractors return to government positions (15 points)
    - Shared board members (10 points each, max 25)
    """
    contractor_name: str
    officials_joined_within_1yr: int = 0
    senior_officials_joined: int = 0  # Flag officers, SES equivalents
    officials_overseeing_contracts: int = 0  # Direct oversight then joined
    contractors_returned_to_govt: int = 0
    shared_board_members: int = 0  # On both govt advisory and contractor boards
    cooling_off_period_violations: int = 0
    personnel_movements: List[Dict] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate personnel cross-links suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious revolving door
        """
        score = 0.0
        
        # Officials joining within 1 year
        rapid_transition_score = min(self.officials_joined_within_1yr * 8, 30)
        score += rapid_transition_score
        
        # Senior officials
        senior_score = min(self.senior_officials_joined * 12, 30)
        score += senior_score
        
        # Oversight conflict
        if self.officials_overseeing_contracts > 0:
            score += 25
        
        # Return to government
        if self.contractors_returned_to_govt >= 2:
            score += 15
        
        # Shared board members
        board_score = min(self.shared_board_members * 10, 25)
        score += board_score
        
        # Cooling-off violations
        if self.cooling_off_period_violations > 0:
            score += min(self.cooling_off_period_violations * 15, 30)
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 4: OPERATIONAL OVERLAP
# ============================================================================

@dataclass
class OperationalOverlap:
    """
    Detection of PMC operations aligned with state interests.
    
    Suspicion Triggers:
    - PMC operations in state strategic interest zones (25 points)
    - Synchronized timing with state military ops (20 points)
    - PMC equipment matches state military issue (15 points)
    - Intelligence sharing documented (20 points)
    - PMC casualties evacuated by state military (18 points)
    """
    contractor_name: str
    operational_zones: List[OperationalZone] = field(default_factory=list)
    state_strategic_zones: List[str] = field(default_factory=list)
    zone_overlap: int = 0  # Number of overlapping strategic zones
    synchronized_operations: int = 0  # Ops within 30 days of state ops
    equipment_matches_state: bool = False
    intelligence_sharing: bool = False
    casualties_evacuated_by_state: int = 0
    joint_operations_documented: int = 0
    
    def calculate_suspicion(self) -> float:
        """
        Calculate operational overlap suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious alignment
        """
        score = 0.0
        
        # Strategic zone overlap
        if self.zone_overlap >= 3:
            score += 25
        elif self.zone_overlap >= 1:
            score += 15
        
        # Synchronized operations
        if self.synchronized_operations >= 5:
            score += 20
        elif self.synchronized_operations >= 2:
            score += 10
        
        # Equipment matching
        if self.equipment_matches_state:
            score += 15
        
        # Intelligence sharing
        if self.intelligence_sharing:
            score += 20
        
        # Casualty evacuation
        if self.casualties_evacuated_by_state > 0:
            score += 18
        
        # Joint operations
        if self.joint_operations_documented >= 2:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 5: LEGAL INSULATION
# ============================================================================

@dataclass
class LegalInsulation:
    """
    Detection of liability shields and regulatory exemptions.
    
    Suspicion Triggers:
    - Immunity from prosecution in operational zones (30 points)
    - Regulatory exemptions granted (20 points)
    - Legal jurisdiction unclear/disputed (15 points)
    - Indemnification clauses in contracts (12 points)
    - Incidents without accountability (10 points each, max 25)
    """
    contractor_name: str
    immunity_from_prosecution: bool = False
    operational_zones_with_immunity: List[str] = field(default_factory=list)
    regulatory_exemptions: List[str] = field(default_factory=list)
    legal_jurisdiction_clear: bool = True
    indemnification_clause: bool = False
    incidents_without_accountability: int = 0
    investigations_blocked: int = 0
    legal_challenges_dismissed: int = 0
    
    def calculate_suspicion(self) -> float:
        """
        Calculate legal insulation suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious legal shields
        """
        score = 0.0
        
        # Immunity from prosecution
        if self.immunity_from_prosecution:
            score += 30
        
        # Regulatory exemptions
        if len(self.regulatory_exemptions) >= 3:
            score += 20
        elif len(self.regulatory_exemptions) >= 1:
            score += 10
        
        # Unclear jurisdiction
        if not self.legal_jurisdiction_clear:
            score += 15
        
        # Indemnification
        if self.indemnification_clause:
            score += 12
        
        # Incidents without accountability
        incident_score = min(self.incidents_without_accountability * 10, 25)
        score += incident_score
        
        # Blocked investigations
        if self.investigations_blocked >= 2:
            score += 18
        
        # Dismissed legal challenges
        if self.legal_challenges_dismissed >= 3:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# DETECTION RULES R45-R49
# ============================================================================

@dataclass
class R45_PMC_PipelineOpacity:
    """
    Rule R45: PMC Pipeline Opacity Detection
    
    Triggers when contractor recruitment heavily from state military.
    Score: 0-25
    """
    total_personnel: int
    former_military: int
    elite_unit_personnel: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.total_personnel > 0:
            military_rate = self.former_military / self.total_personnel
            if military_rate > 0.75:
                score += 25
            elif military_rate > 0.50:
                score += 18
            elif military_rate > 0.30:
                score += 10
        
        if self.elite_unit_personnel >= 5:
            score += 15
        
        return min(score, 25.0)


@dataclass
class R46_ProcurementAnomaly:
    """
    Rule R46: Procurement Anomaly Detection
    
    Triggers when contracts awarded irregularly.
    Score: 0-20
    """
    contract_value: float
    contract_type: ContractStatus
    cost_overrun_rate: float
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.contract_type == ContractStatus.NO_BID and self.contract_value > 10_000_000:
            score += 20
        
        if self.cost_overrun_rate > 1.0:  # >100%
            score += 15
        elif self.cost_overrun_rate > 0.5:
            score += 10
        
        return min(score, 20.0)


@dataclass
class R47_PersonnelCrossLinks:
    """
    Rule R47: Personnel Cross-Links Detection
    
    Triggers when revolving door between state and contractor.
    Score: 0-20
    """
    officials_joined_1yr: int
    oversight_conflicts: int
    cooling_off_violations: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.officials_joined_1yr >= 3:
            score += 20
        elif self.officials_joined_1yr >= 1:
            score += 10
        
        if self.oversight_conflicts > 0:
            score += 15
        
        if self.cooling_off_violations > 0:
            score += 12
        
        return min(score, 20.0)


@dataclass
class R48_OperationalOverlap:
    """
    Rule R48: Operational Overlap Detection
    
    Triggers when PMC ops align with state interests.
    Score: 0-20
    """
    zone_overlap: int
    synchronized_ops: int
    intelligence_sharing: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.zone_overlap >= 3:
            score += 20
        elif self.zone_overlap >= 1:
            score += 10
        
        if self.synchronized_ops >= 3:
            score += 12
        
        if self.intelligence_sharing:
            score += 15
        
        return min(score, 20.0)


@dataclass
class R49_LegalInsulation:
    """
    Rule R49: Legal Insulation Detection
    
    Triggers when liability shields protect contractor.
    Score: 0-15
    """
    immunity_granted: bool
    regulatory_exemptions: int
    incidents_unaccountable: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.immunity_granted:
            score += 15
        
        if self.regulatory_exemptions >= 2:
            score += 10
        
        if self.incidents_unaccountable >= 3:
            score += 12
        
        return min(score, 15.0)


# ============================================================================
# MCDS CALCULATOR (Military Contractor Deniability Score)
# ============================================================================

@dataclass
class MCDS_Calculator:
    """
    Military Contractor Deniability Score Calculator
    
    Aggregates detection rules R45-R49 into composite 0-100 score:
    - R45: PMC Pipeline Opacity (0-25)
    - R46: Procurement Anomaly (0-20)
    - R47: Personnel Cross-Links (0-20)
    - R48: Operational Overlap (0-20)
    - R49: Legal Insulation (0-15)
    
    MCDS = R45 + R46 + R47 + R48 + R49 (max 100)
    """
    rules: List = field(default_factory=list)
    
    def add_rule(self, rule) -> None:
        """Add detection rule to calculator"""
        self.rules.append(rule)
    
    def calculate_mcds(self) -> Dict:
        """
        Calculate comprehensive MCDS.
        
        Returns:
            Dict with component scores and total MCDS
        """
        components = {
            "pmc_pipeline_opacity": 0.0,      # R45
            "procurement_anomaly": 0.0,        # R46
            "personnel_cross_links": 0.0,      # R47
            "operational_overlap": 0.0,        # R48
            "legal_insulation": 0.0            # R49
        }
        
        for rule in self.rules:
            score = rule.calculate()
            
            if isinstance(rule, R45_PMC_PipelineOpacity):
                components["pmc_pipeline_opacity"] = score
            elif isinstance(rule, R46_ProcurementAnomaly):
                components["procurement_anomaly"] = score
            elif isinstance(rule, R47_PersonnelCrossLinks):
                components["personnel_cross_links"] = score
            elif isinstance(rule, R48_OperationalOverlap):
                components["operational_overlap"] = score
            elif isinstance(rule, R49_LegalInsulation):
                components["legal_insulation"] = score
        
        total_mcds = sum(components.values())
        
        return {
            "components": components,
            "mcds": min(total_mcds, 100.0),
            "category": self._categorize_mcds(total_mcds)
        }
    
    def _categorize_mcds(self, score: float) -> str:
        """Categorize MCDS into risk levels"""
        if score >= 75:
            return "critical"  # Highly suspicious contractor-state nexus
        elif score >= 55:
            return "high"
        elif score >= 35:
            return "medium"
        elif score >= 15:
            return "low"
        else:
            return "minimal"


# ============================================================================
# MAIN ANALYZER
# ============================================================================

class MilitaryContractorPD:
    """
    Main analyzer for military contractor plausible deniability detection.
    
    Integrates all 5 archetypes and detection rules R45-R49 to produce
    comprehensive MCDS (Military Contractor Deniability Score).
    """
    
    def __init__(self):
        self.calculator = MCDS_Calculator()
        self.analysis_timestamp = datetime.now()
        self.archetypes_analyzed: List[str] = []
    
    def analyze_pmc_pipeline(self, pipeline: PMC_PipelineOpacity) -> float:
        """Analyze PMC pipeline opacity archetype"""
        self.archetypes_analyzed.append("pmc_pipeline_opacity")
        return pipeline.calculate_suspicion()
    
    def analyze_procurement(self, procurement: ProcurementAnomaly) -> float:
        """Analyze procurement anomaly archetype"""
        self.archetypes_analyzed.append("procurement_anomaly")
        return procurement.calculate_suspicion()
    
    def analyze_personnel_crosslinks(self, crosslinks: PersonnelCrossLinks) -> float:
        """Analyze personnel cross-links archetype"""
        self.archetypes_analyzed.append("personnel_cross_links")
        return crosslinks.calculate_suspicion()
    
    def analyze_operational_overlap(self, overlap: OperationalOverlap) -> float:
        """Analyze operational overlap archetype"""
        self.archetypes_analyzed.append("operational_overlap")
        return overlap.calculate_suspicion()
    
    def analyze_legal_insulation(self, insulation: LegalInsulation) -> float:
        """Analyze legal insulation archetype"""
        self.archetypes_analyzed.append("legal_insulation")
        return insulation.calculate_suspicion()
    
    def calculate_comprehensive_mcds(self) -> Dict:
        """
        Calculate comprehensive MCDS from all detection rules.
        
        Returns:
            Dict with MCDS score, components, category, metadata
        """
        result = self.calculator.calculate_mcds()
        
        result["metadata"] = {
            "analysis_timestamp": self.analysis_timestamp.isoformat(),
            "archetypes_analyzed": self.archetypes_analyzed,
            "rules_applied": len(self.calculator.rules),
            "provenance_hash": self._generate_provenance_hash(result)
        }
        
        return result
    
    def _generate_provenance_hash(self, result: Dict) -> str:
        """Generate SHA-512 hash for audit trail"""
        provenance_data = {
            "timestamp": self.analysis_timestamp.isoformat(),
            "mcds": result["mcds"],
            "components": result["components"],
            "archetypes": self.archetypes_analyzed
        }
        
        provenance_string = json.dumps(provenance_data, sort_keys=True)
        return hashlib.sha512(provenance_string.encode()).hexdigest()


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example: Analyze suspected PMC-state nexus
    
    analyzer = MilitaryContractorPD()
    
    # Archetype 1: PMC Pipeline
    pipeline = PMC_PipelineOpacity(
        contractor_name="Blackwater Global",
        total_personnel=200,
        former_military_personnel=180,
        recent_separations_under_6mo=50,
        elite_unit_personnel=30,
        recruitment_at_military_facilities=True
    )
    
    pipeline_suspicion = analyzer.analyze_pmc_pipeline(pipeline)
    print(f"PMC Pipeline Suspicion: {pipeline_suspicion}/100")
    
    # Archetype 2: Procurement
    procurement = ProcurementAnomaly(
        contract_id="W52P1J-20-D-0001",
        contractor_name="Blackwater Global",
        contract_value=500_000_000,
        contract_status=ContractStatus.NO_BID,
        original_value=300_000_000,
        final_value=500_000_000,
        modifications_count=12
    )
    
    procurement_suspicion = analyzer.analyze_procurement(procurement)
    print(f"Procurement Anomaly Suspicion: {procurement_suspicion}/100")
    
    # Detection Rules
    analyzer.calculator.add_rule(R45_PMC_PipelineOpacity(
        total_personnel=200,
        former_military=180,
        elite_unit_personnel=30
    ))
    
    analyzer.calculator.add_rule(R46_ProcurementAnomaly(
        contract_value=500_000_000,
        contract_type=ContractStatus.NO_BID,
        cost_overrun_rate=0.67
    ))
    
    analyzer.calculator.add_rule(R48_OperationalOverlap(
        zone_overlap=4,
        synchronized_ops=6,
        intelligence_sharing=True
    ))
    
    # Calculate comprehensive MCDS
    result = analyzer.calculate_comprehensive_mcds()
    
    print(f"\n{'='*60}")
    print(f"MILITARY CONTRACTOR DENIABILITY SCORE (MCDS): {result['mcds']}/100")
    print(f"Category: {result['category'].upper()}")
    print(f"\nComponents:")
    for component, score in result['components'].items():
        print(f"  {component}: {score}")
    print(f"\nProvenance Hash: {result['metadata']['provenance_hash'][:32]}...")
    print(f"{'='*60}")
