"""
MODULE 145: PROXY WARFARE DOMAIN
Plausible Deniability Detection for Proxy/Militia Operations

This module detects plausible deniability patterns in proxy warfare - state support for
non-state armed groups with official denial mechanisms. Includes militia networks, weapons
supply chains, command & control leakage, logistics trails, and deniable support structures.

Detection Rules R35-R39:
- R35: Militia Network Linkage (0-25) - Organizational ties to state actors
- R36: Logistics Trail Tracing (0-20) - Supply chain connections
- R37: C2 Leakage (0-20) - Command & control evidence
- R38: Weapons Supply Attribution (0-20) - Traceable arms transfers
- R39: Deniable Support Infrastructure (0-15) - Financial/training connections

PWDS (Proxy Warfare Deniability Score): 0-100 aggregate suspicion
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json


class ProxyRelationship(Enum):
    """State-militia relationship classification"""
    NONE = "none"  # No connection
    IDEOLOGICAL_ALIGNMENT = "ideological"  # Shared ideology only
    TACTICAL_COORDINATION = "tactical"  # Operational coordination
    MATERIAL_SUPPORT = "material"  # Weapons/funds provided
    DIRECT_CONTROL = "direct"  # State command & control


class SupplyChainEvidence(Enum):
    """Supply chain traceability levels"""
    NO_EVIDENCE = "none"
    CIRCUMSTANTIAL = "circumstantial"  # Indirect indicators
    DOCUMENTARY = "documentary"  # Paper trail exists
    PHYSICAL = "physical"  # Captured equipment
    PHOTOGRAPHIC = "photographic"  # Visual documentation


class WeaponOrigin(Enum):
    """Weapon source classification"""
    UNKNOWN = "unknown"
    COMMERCIAL_MARKET = "commercial"
    STATE_ARSENAL = "state_arsenal"  # Government stockpile
    CAPTURED = "captured"  # Seized from enemy
    FOREIGN_TRANSFER = "foreign"  # International transfer


# ============================================================================
# ARCHETYPE 1: MILITIA NETWORK LINKAGE
# ============================================================================

@dataclass
class MilitiaNetworkLinkage:
    """
    Detection of organizational ties between state actors and militias.
    
    Suspicion Triggers:
    - Former state military personnel in militia leadership (8 points each, max 30)
    - Shared communications infrastructure (25 points)
    - Coordinated tactical operations (20 points)
    - Militia bases in state-controlled territory (15 points)
    - State officials meet with militia leaders (10 points each, max 25)
    """
    militia_name: str
    state_actor: str
    former_military_in_leadership: int = 0  # Count of ex-state military
    shared_communications: bool = False
    coordinated_operations: int = 0  # Number of coordinated actions
    militia_bases_in_state_territory: int = 0
    official_meetings: int = 0  # State officials meeting militia
    personnel_overlap: int = 0  # Active state personnel in militia
    training_location_overlap: bool = False  # Trained at state facilities
    
    def calculate_suspicion(self) -> float:
        """
        Calculate militia network linkage suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious state-militia connection
        """
        score = 0.0
        
        # Former military leadership
        leadership_score = min(self.former_military_in_leadership * 8, 30)
        score += leadership_score
        
        # Shared communications (encrypted channels, frequencies)
        if self.shared_communications:
            score += 25
        
        # Coordinated operations
        if self.coordinated_operations >= 5:
            score += 20
        elif self.coordinated_operations >= 2:
            score += 10
        
        # Militia bases in state territory
        if self.militia_bases_in_state_territory > 0:
            score += 15
        
        # Official meetings
        meeting_score = min(self.official_meetings * 10, 25)
        score += meeting_score
        
        # Active personnel overlap
        if self.personnel_overlap > 0:
            score += min(self.personnel_overlap * 12, 30)
        
        # Training location overlap
        if self.training_location_overlap:
            score += 20
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 2: LOGISTICS TRAIL TRACING
# ============================================================================

@dataclass
class LogisticsTrailTracing:
    """
    Detection of supply chain connections to state actors.
    
    Suspicion Triggers:
    - Fuel/supplies from state-controlled depots (25 points)
    - Transportation using state infrastructure (20 points)
    - Medical supplies traceable to state hospitals (15 points)
    - Food rations matching state military issue (12 points)
    - Supply convoys passing through state checkpoints (8 points each, max 30)
    """
    militia_name: str
    state_actor: str
    fuel_source_state_depot: bool = False
    supplies_from_state: List[str] = field(default_factory=list)  # Types of supplies
    transportation_infrastructure: str = "independent"  # independent, commercial, state
    medical_supplies_traceable: bool = False
    rations_match_state_military: bool = False
    checkpoint_passages: int = 0  # Convoys through state checkpoints
    supply_chain_evidence: List[SupplyChainEvidence] = field(default_factory=list)
    documented_deliveries: int = 0  # Documented supply transfers
    
    def calculate_suspicion(self) -> float:
        """
        Calculate logistics trail suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious supply connections
        """
        score = 0.0
        
        # Fuel from state depots
        if self.fuel_source_state_depot:
            score += 25
        
        # State transportation infrastructure
        if self.transportation_infrastructure == "state":
            score += 20
        
        # Medical supplies tracing
        if self.medical_supplies_traceable:
            score += 15
        
        # Military rations
        if self.rations_match_state_military:
            score += 12
        
        # Checkpoint passages
        checkpoint_score = min(self.checkpoint_passages * 8, 30)
        score += checkpoint_score
        
        # Strong evidence types
        if SupplyChainEvidence.PHYSICAL in self.supply_chain_evidence:
            score += 20
        if SupplyChainEvidence.DOCUMENTARY in self.supply_chain_evidence:
            score += 15
        if SupplyChainEvidence.PHOTOGRAPHIC in self.supply_chain_evidence:
            score += 10
        
        # Documented deliveries
        if self.documented_deliveries >= 3:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 3: COMMAND & CONTROL LEAKAGE
# ============================================================================

@dataclass
class C2_Leakage:
    """
    Detection of command & control evidence linking state to militia.
    
    Suspicion Triggers:
    - Intercepted communications to state military (30 points)
    - State military officers directing militia operations (25 points)
    - Shared tactical radio frequencies (20 points)
    - Synchronized attack timing with state forces (20 points)
    - Militia using state military doctrine/tactics (15 points)
    """
    militia_name: str
    state_actor: str
    intercepted_comms_to_state: int = 0  # Count of intercepted communications
    state_officers_directing: int = 0  # Officers identified directing militia
    shared_radio_frequencies: bool = False
    synchronized_operations: int = 0  # Operations synchronized with state forces
    state_military_doctrine_used: bool = False
    encrypted_channel_sharing: bool = False
    joint_planning_evidence: bool = False
    real_time_coordination: int = 0  # Instances of real-time coordination
    
    def calculate_suspicion(self) -> float:
        """
        Calculate C2 leakage suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious command connections
        """
        score = 0.0
        
        # Intercepted communications
        if self.intercepted_comms_to_state >= 3:
            score += 30
        elif self.intercepted_comms_to_state >= 1:
            score += 15
        
        # State officers directing
        if self.state_officers_directing > 0:
            score += min(25 + (self.state_officers_directing - 1) * 10, 35)
        
        # Shared frequencies
        if self.shared_radio_frequencies:
            score += 20
        
        # Synchronized operations
        if self.synchronized_operations >= 3:
            score += 20
        elif self.synchronized_operations >= 1:
            score += 10
        
        # Military doctrine
        if self.state_military_doctrine_used:
            score += 15
        
        # Encrypted channel sharing (strong indicator)
        if self.encrypted_channel_sharing:
            score += 25
        
        # Joint planning evidence
        if self.joint_planning_evidence:
            score += 20
        
        # Real-time coordination
        if self.real_time_coordination >= 2:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 4: WEAPONS SUPPLY ATTRIBUTION
# ============================================================================

@dataclass
class WeaponsSupplyAttribution:
    """
    Detection of traceable arms transfers to militia groups.
    
    Suspicion Triggers:
    - Weapons from state arsenal with serial numbers (30 points)
    - Recent manufacture weapons (manufactured <2 years) (20 points)
    - State-specific weapons (not commercially available) (25 points)
    - Large quantities (>100 weapons) (15 points)
    - Weapons captured in transit from state territory (20 points)
    """
    militia_name: str
    state_actor: str
    weapons_captured: int = 0  # Total weapons documented
    weapons_with_serial_numbers: int = 0
    serial_numbers_traced_to_state: int = 0
    weapons_from_state_specific_models: int = 0  # State-specific variants
    manufacture_dates: List[datetime] = field(default_factory=list)
    weapons_origin: List[WeaponOrigin] = field(default_factory=list)
    captured_in_transit_from_state: bool = False
    weapon_types: List[str] = field(default_factory=list)  # MANPADS, ATGMs, etc.
    
    def calculate_suspicion(self) -> float:
        """
        Calculate weapons supply attribution suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious weapons sourcing
        """
        score = 0.0
        
        # Serial number tracing to state arsenal
        if self.serial_numbers_traced_to_state > 0:
            trace_rate = self.serial_numbers_traced_to_state / max(self.weapons_with_serial_numbers, 1)
            if trace_rate > 0.3:  # >30% traced to state
                score += 30
            elif trace_rate > 0.1:
                score += 15
        
        # Recent manufacture (fresh from production)
        recent_weapons = 0
        current_date = datetime.now()
        for mfg_date in self.manufacture_dates:
            if (current_date - mfg_date).days < 730:  # <2 years
                recent_weapons += 1
        
        if recent_weapons > 0:
            recent_rate = recent_weapons / len(self.manufacture_dates) if self.manufacture_dates else 0
            if recent_rate > 0.5:
                score += 20
        
        # State-specific weapons
        if self.weapons_from_state_specific_models > 0:
            score += 25
        
        # Large quantities
        if self.weapons_captured > 100:
            score += 15
        
        # Captured in transit
        if self.captured_in_transit_from_state:
            score += 20
        
        # Advanced weapons (MANPADS, ATGMs, etc.)
        advanced_weapons = [w for w in self.weapon_types if w in 
                          ["MANPADS", "ATGM", "Guided_Missile", "Advanced_EW"]]
        if advanced_weapons:
            score += min(len(advanced_weapons) * 10, 25)
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 5: DENIABLE SUPPORT INFRASTRUCTURE
# ============================================================================

@dataclass
class DeniableSupportInfrastructure:
    """
    Detection of financial/training support with plausible deniability.
    
    Suspicion Triggers:
    - Funds from state-linked shell companies (25 points)
    - Training at facilities near state military bases (20 points)
    - Intelligence sharing documented (25 points)
    - Medical treatment at state hospitals (15 points)
    - Militia personnel on state payroll (12 points each, max 30)
    """
    militia_name: str
    state_actor: str
    funding_sources: List[str] = field(default_factory=list)  # Shell companies, NGOs, etc.
    state_linked_funding: bool = False
    total_funding_amount: float = 0.0  # USD
    training_locations: List[str] = field(default_factory=list)
    training_near_state_bases: bool = False
    intelligence_sharing_documented: bool = False
    medical_treatment_at_state_facilities: int = 0  # Personnel count
    personnel_on_state_payroll: int = 0
    front_organizations: int = 0  # NGOs/companies as fronts
    
    def calculate_suspicion(self) -> float:
        """
        Calculate deniable support infrastructure suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious support structures
        """
        score = 0.0
        
        # State-linked funding
        if self.state_linked_funding:
            score += 25
        
        # Training near state bases
        if self.training_near_state_bases:
            score += 20
        
        # Intelligence sharing
        if self.intelligence_sharing_documented:
            score += 25
        
        # Medical treatment
        if self.medical_treatment_at_state_facilities > 10:
            score += 15
        elif self.medical_treatment_at_state_facilities > 0:
            score += 8
        
        # Payroll
        payroll_score = min(self.personnel_on_state_payroll * 12, 30)
        score += payroll_score
        
        # Front organizations
        if self.front_organizations >= 2:
            score += 20
        
        # Large funding amounts
        if self.total_funding_amount > 5_000_000:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# DETECTION RULES R35-R39
# ============================================================================

@dataclass
class R35_MilitiaNetworkLinkage:
    """
    Rule R35: Militia Network Linkage Detection
    
    Triggers when organizational ties exist between state and militia.
    Score: 0-25
    """
    former_military_in_leadership: int
    shared_communications: bool
    coordinated_operations: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.former_military_in_leadership >= 3:
            score += 25
        elif self.former_military_in_leadership >= 1:
            score += 12
        
        if self.shared_communications:
            score += 15
        
        if self.coordinated_operations >= 3:
            score += 10
        
        return min(score, 25.0)


@dataclass
class R36_LogisticsTrailTracing:
    """
    Rule R36: Logistics Trail Tracing Detection
    
    Triggers when supply chains link to state actors.
    Score: 0-20
    """
    fuel_from_state: bool
    checkpoint_passages: int
    documented_deliveries: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.fuel_from_state:
            score += 20
        
        if self.checkpoint_passages >= 3:
            score += 15
        
        if self.documented_deliveries >= 2:
            score += 10
        
        return min(score, 20.0)


@dataclass
class R37_C2_Leakage:
    """
    Rule R37: Command & Control Leakage Detection
    
    Triggers when C2 evidence links state to militia operations.
    Score: 0-20
    """
    intercepted_comms: int
    state_officers_directing: int
    synchronized_operations: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.intercepted_comms >= 2:
            score += 20
        elif self.intercepted_comms >= 1:
            score += 10
        
        if self.state_officers_directing > 0:
            score += 15
        
        if self.synchronized_operations >= 2:
            score += 12
        
        return min(score, 20.0)


@dataclass
class R38_WeaponsSupplyAttribution:
    """
    Rule R38: Weapons Supply Attribution Detection
    
    Triggers when weapons traced to state arsenals.
    Score: 0-20
    """
    serial_numbers_traced: int
    state_specific_weapons: int
    captured_in_transit: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.serial_numbers_traced >= 10:
            score += 20
        elif self.serial_numbers_traced >= 3:
            score += 12
        
        if self.state_specific_weapons > 0:
            score += 15
        
        if self.captured_in_transit:
            score += 18
        
        return min(score, 20.0)


@dataclass
class R39_DeniableSupportInfrastructure:
    """
    Rule R39: Deniable Support Infrastructure Detection
    
    Triggers when financial/training support documented.
    Score: 0-15
    """
    state_linked_funding: bool
    intelligence_sharing: bool
    personnel_on_payroll: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.state_linked_funding:
            score += 15
        
        if self.intelligence_sharing:
            score += 12
        
        if self.personnel_on_payroll >= 5:
            score += 10
        
        return min(score, 15.0)


# ============================================================================
# PWDS CALCULATOR (Proxy Warfare Deniability Score)
# ============================================================================

@dataclass
class PWDS_Calculator:
    """
    Proxy Warfare Deniability Score Calculator
    
    Aggregates detection rules R35-R39 into composite 0-100 score:
    - R35: Militia Network Linkage (0-25)
    - R36: Logistics Trail Tracing (0-20)
    - R37: C2 Leakage (0-20)
    - R38: Weapons Supply Attribution (0-20)
    - R39: Deniable Support Infrastructure (0-15)
    
    PWDS = R35 + R36 + R37 + R38 + R39 (max 100)
    """
    rules: List = field(default_factory=list)
    
    def add_rule(self, rule) -> None:
        """Add detection rule to calculator"""
        self.rules.append(rule)
    
    def calculate_pwds(self) -> Dict:
        """
        Calculate comprehensive PWDS.
        
        Returns:
            Dict with component scores and total PWDS
        """
        components = {
            "militia_network_linkage": 0.0,      # R35
            "logistics_trail_tracing": 0.0,      # R36
            "c2_leakage": 0.0,                   # R37
            "weapons_supply_attribution": 0.0,   # R38
            "deniable_support_infrastructure": 0.0  # R39
        }
        
        for rule in self.rules:
            score = rule.calculate()
            
            if isinstance(rule, R35_MilitiaNetworkLinkage):
                components["militia_network_linkage"] = score
            elif isinstance(rule, R36_LogisticsTrailTracing):
                components["logistics_trail_tracing"] = score
            elif isinstance(rule, R37_C2_Leakage):
                components["c2_leakage"] = score
            elif isinstance(rule, R38_WeaponsSupplyAttribution):
                components["weapons_supply_attribution"] = score
            elif isinstance(rule, R39_DeniableSupportInfrastructure):
                components["deniable_support_infrastructure"] = score
        
        total_pwds = sum(components.values())
        
        return {
            "components": components,
            "pwds": min(total_pwds, 100.0),
            "category": self._categorize_pwds(total_pwds)
        }
    
    def _categorize_pwds(self, score: float) -> str:
        """Categorize PWDS into risk levels"""
        if score >= 75:
            return "critical"  # Highly suspicious proxy relationship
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

class ProxyWarfarePD:
    """
    Main analyzer for proxy warfare plausible deniability detection.
    
    Integrates all 5 archetypes and detection rules R35-R39 to produce
    comprehensive PWDS (Proxy Warfare Deniability Score).
    """
    
    def __init__(self):
        self.calculator = PWDS_Calculator()
        self.analysis_timestamp = datetime.now()
        self.archetypes_analyzed: List[str] = []
    
    def analyze_militia_network(self, network: MilitiaNetworkLinkage) -> float:
        """Analyze militia network linkage archetype"""
        self.archetypes_analyzed.append("militia_network_linkage")
        return network.calculate_suspicion()
    
    def analyze_logistics_trail(self, logistics: LogisticsTrailTracing) -> float:
        """Analyze logistics trail tracing archetype"""
        self.archetypes_analyzed.append("logistics_trail_tracing")
        return logistics.calculate_suspicion()
    
    def analyze_c2_leakage(self, c2: C2_Leakage) -> float:
        """Analyze C2 leakage archetype"""
        self.archetypes_analyzed.append("c2_leakage")
        return c2.calculate_suspicion()
    
    def analyze_weapons_supply(self, weapons: WeaponsSupplyAttribution) -> float:
        """Analyze weapons supply attribution archetype"""
        self.archetypes_analyzed.append("weapons_supply_attribution")
        return weapons.calculate_suspicion()
    
    def analyze_support_infrastructure(self, support: DeniableSupportInfrastructure) -> float:
        """Analyze deniable support infrastructure archetype"""
        self.archetypes_analyzed.append("deniable_support_infrastructure")
        return support.calculate_suspicion()
    
    def calculate_comprehensive_pwds(self) -> Dict:
        """
        Calculate comprehensive PWDS from all detection rules.
        
        Returns:
            Dict with PWDS score, components, category, metadata
        """
        result = self.calculator.calculate_pwds()
        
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
            "pwds": result["pwds"],
            "components": result["components"],
            "archetypes": self.archetypes_analyzed
        }
        
        provenance_string = json.dumps(provenance_data, sort_keys=True)
        return hashlib.sha512(provenance_string.encode()).hexdigest()


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example: Analyze suspected proxy warfare relationship
    
    analyzer = ProxyWarfarePD()
    
    # Archetype 1: Militia Network Linkage
    network = MilitiaNetworkLinkage(
        militia_name="Popular Defense Forces",
        state_actor="State X",
        former_military_in_leadership=4,
        shared_communications=True,
        coordinated_operations=6,
        militia_bases_in_state_territory=2,
        official_meetings=3
    )
    
    network_suspicion = analyzer.analyze_militia_network(network)
    print(f"Militia Network Linkage Suspicion: {network_suspicion}/100")
    
    # Archetype 3: C2 Leakage
    c2 = C2_Leakage(
        militia_name="Popular Defense Forces",
        state_actor="State X",
        intercepted_comms_to_state=4,
        state_officers_directing=2,
        shared_radio_frequencies=True,
        synchronized_operations=3
    )
    
    c2_suspicion = analyzer.analyze_c2_leakage(c2)
    print(f"C2 Leakage Suspicion: {c2_suspicion}/100")
    
    # Archetype 4: Weapons Supply
    weapons = WeaponsSupplyAttribution(
        militia_name="Popular Defense Forces",
        state_actor="State X",
        weapons_captured=150,
        weapons_with_serial_numbers=80,
        serial_numbers_traced_to_state=25,
        weapons_from_state_specific_models=12,
        captured_in_transit_from_state=True,
        weapon_types=["ATGM", "MANPADS", "Advanced_EW"]
    )
    
    weapons_suspicion = analyzer.analyze_weapons_supply(weapons)
    print(f"Weapons Supply Suspicion: {weapons_suspicion}/100")
    
    # Detection Rules
    analyzer.calculator.add_rule(R35_MilitiaNetworkLinkage(
        former_military_in_leadership=4,
        shared_communications=True,
        coordinated_operations=6
    ))
    
    analyzer.calculator.add_rule(R37_C2_Leakage(
        intercepted_comms=4,
        state_officers_directing=2,
        synchronized_operations=3
    ))
    
    analyzer.calculator.add_rule(R38_WeaponsSupplyAttribution(
        serial_numbers_traced=25,
        state_specific_weapons=12,
        captured_in_transit=True
    ))
    
    # Calculate comprehensive PWDS
    result = analyzer.calculate_comprehensive_pwds()
    
    print(f"\n{'='*60}")
    print(f"PROXY WARFARE DENIABILITY SCORE (PWDS): {result['pwds']}/100")
    print(f"Category: {result['category'].upper()}")
    print(f"\nComponents:")
    for component, score in result['components'].items():
        print(f"  {component}: {score}")
    print(f"\nProvenance Hash: {result['metadata']['provenance_hash'][:32]}...")
    print(f"{'='*60}")
