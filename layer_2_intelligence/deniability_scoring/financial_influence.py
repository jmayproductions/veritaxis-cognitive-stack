"""
MODULE 145: FINANCIAL INFLUENCE DOMAIN
Plausible Deniability Detection for High-Net-Worth Influence Networks

This module detects plausible deniability patterns in financial influence operations -
wealthy individuals/entities shaping policy through opaque mechanisms. Includes offshore
structures, regulatory capture, political donations, influence networks, and wealth opacity.

Detection Rules R50-R54:
- R50: Offshore Structure Opacity (0-25) - Shell companies, tax havens, beneficial ownership
- R51: Regulatory Capture (0-20) - Officials join regulated industries, revolving door
- R52: Political Donation Tracing (0-20) - Dark money, coordinated contributions
- R53: Influence Network Mapping (0-20) - Think tanks, foundations, lobbying connections
- R54: Wealth Opacity (0-15) - Asset concealment, disclosure gaps, trust structures

FIDS (Financial Influence Deniability Score): 0-100 aggregate suspicion
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json


class EntityType(Enum):
    """Financial entity classification"""
    INDIVIDUAL = "individual"
    CORPORATION = "corporation"
    SHELL_COMPANY = "shell"
    TRUST = "trust"
    FOUNDATION = "foundation"
    LLC = "llc"
    OFFSHORE = "offshore"


class JurisdictionType(Enum):
    """Jurisdiction classification"""
    TRANSPARENT = "transparent"  # High disclosure requirements
    MODERATE = "moderate"  # Standard regulation
    OPAQUE = "opaque"  # Limited disclosure
    TAX_HAVEN = "tax_haven"  # Known tax haven
    SECRECY_JURISDICTION = "secrecy"  # Banking secrecy laws


class DonationType(Enum):
    """Political contribution classification"""
    DIRECT = "direct"  # Direct candidate contribution
    PAC = "pac"  # Political Action Committee
    SUPER_PAC = "super_pac"  # Unlimited contributions
    DARK_MONEY = "dark_money"  # Anonymous/untraceable
    FOUNDATION = "foundation"  # Through charitable foundation


# ============================================================================
# ARCHETYPE 1: OFFSHORE STRUCTURE OPACITY
# ============================================================================

@dataclass
class OffshoreStructureOpacity:
    """
    Detection of shell companies and opaque ownership structures.
    
    Suspicion Triggers:
    - Multiple shell company layers >3 (8 points per layer, max 30)
    - Tax haven jurisdictions (20 points)
    - Beneficial ownership concealed (25 points)
    - Nominee directors (15 points)
    - Asset transfers to offshore entities (12 points each, max 30)
    """
    entity_name: str
    entity_type: EntityType
    shell_company_layers: int = 0
    jurisdictions: List[JurisdictionType] = field(default_factory=list)
    beneficial_owner_disclosed: bool = False
    nominee_directors_count: int = 0
    offshore_asset_transfers: int = 0
    offshore_jurisdictions: List[str] = field(default_factory=list)
    ownership_chain_length: int = 0
    bank_secrecy_jurisdictions: int = 0
    
    def calculate_suspicion(self) -> float:
        """
        Calculate offshore structure opacity suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious ownership structure
        """
        score = 0.0
        
        # Shell company layers
        if self.shell_company_layers > 0:
            layer_score = min(self.shell_company_layers * 8, 30)
            score += layer_score
        
        # Tax haven usage
        tax_haven_count = sum(1 for j in self.jurisdictions 
                             if j in [JurisdictionType.TAX_HAVEN, 
                                     JurisdictionType.SECRECY_JURISDICTION])
        if tax_haven_count > 0:
            score += 20
        
        # Beneficial ownership concealment
        if not self.beneficial_owner_disclosed and self.shell_company_layers > 1:
            score += 25
        
        # Nominee directors
        if self.nominee_directors_count >= 2:
            score += 15
        elif self.nominee_directors_count >= 1:
            score += 8
        
        # Offshore transfers
        transfer_score = min(self.offshore_asset_transfers * 12, 30)
        score += transfer_score
        
        # Banking secrecy
        if self.bank_secrecy_jurisdictions >= 2:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 2: REGULATORY CAPTURE
# ============================================================================

@dataclass
class RegulatoryCapture:
    """
    Detection of officials joining regulated industries (revolving door).
    
    Suspicion Triggers:
    - Regulators join regulated industry <2 years (25 points)
    - Senior officials (commissioners, directors) (20 points)
    - Officials overseeing entity join that entity (30 points)
    - Industry executives join regulatory body (15 points)
    - Favorable rulings before departure (12 points each, max 25)
    """
    entity_name: str
    industry_sector: str
    regulators_joined_under_2yr: int = 0
    senior_officials_joined: int = 0  # Commissioners, agency directors
    direct_oversight_conflicts: int = 0  # Overseeing then joined
    industry_execs_to_regulator: int = 0
    favorable_rulings_before_departure: int = 0
    cooling_off_period_violations: int = 0
    personnel_movements: List[Dict] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate regulatory capture suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious regulatory capture
        """
        score = 0.0
        
        # Rapid transitions <2 years
        if self.regulators_joined_under_2yr >= 3:
            score += 25
        elif self.regulators_joined_under_2yr >= 1:
            score += 12
        
        # Senior officials
        if self.senior_officials_joined >= 2:
            score += 20
        elif self.senior_officials_joined >= 1:
            score += 10
        
        # Direct oversight conflicts
        if self.direct_oversight_conflicts > 0:
            score += 30
        
        # Industry to regulator movement
        if self.industry_execs_to_regulator >= 2:
            score += 15
        
        # Favorable rulings
        ruling_score = min(self.favorable_rulings_before_departure * 12, 25)
        score += ruling_score
        
        # Cooling-off violations
        if self.cooling_off_period_violations > 0:
            score += min(self.cooling_off_period_violations * 15, 25)
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 3: POLITICAL DONATION TRACING
# ============================================================================

@dataclass
class PoliticalDonationTracing:
    """
    Detection of dark money and coordinated political contributions.
    
    Suspicion Triggers:
    - Dark money contributions >$1M (30 points)
    - Coordinated donations same timing (20 points)
    - Shell companies as donors (25 points)
    - Immediate policy benefits post-donation (15 points)
    - Foreign-sourced funds (20 points)
    """
    entity_name: str
    total_contributions: float  # USD
    donation_types: List[DonationType] = field(default_factory=list)
    dark_money_amount: float = 0.0
    coordinated_donations: int = 0  # Donations within same 7-day period
    shell_company_donors: int = 0
    policy_benefits_within_90days: int = 0
    foreign_sourced_suspicion: bool = False
    recipient_officials: List[str] = field(default_factory=list)
    donation_timing_correlation: bool = False
    
    def calculate_suspicion(self) -> float:
        """
        Calculate political donation tracing suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious influence buying
        """
        score = 0.0
        
        # Dark money
        if DonationType.DARK_MONEY in self.donation_types:
            if self.dark_money_amount > 5_000_000:
                score += 30
            elif self.dark_money_amount > 1_000_000:
                score += 20
            elif self.dark_money_amount > 100_000:
                score += 10
        
        # Coordinated donations
        if self.coordinated_donations >= 5:
            score += 20
        elif self.coordinated_donations >= 2:
            score += 10
        
        # Shell company donors
        if self.shell_company_donors >= 3:
            score += 25
        elif self.shell_company_donors >= 1:
            score += 15
        
        # Policy benefits
        if self.policy_benefits_within_90days >= 2:
            score += 15
        
        # Foreign sourcing
        if self.foreign_sourced_suspicion:
            score += 20
        
        # Donation timing correlation with legislative action
        if self.donation_timing_correlation:
            score += 12
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 4: INFLUENCE NETWORK MAPPING
# ============================================================================

@dataclass
class InfluenceNetworkMapping:
    """
    Detection of think tank, foundation, and lobbying connections.
    
    Suspicion Triggers:
    - Multiple influence nodes >5 (8 points each, max 30)
    - Think tank funding + policy alignment (20 points)
    - Foundation grants to aligned organizations (15 points)
    - Lobbying expenditures >$5M (12 points)
    - Personnel overlap across network (10 points each, max 25)
    """
    entity_name: str
    influence_nodes: List[str] = field(default_factory=list)  # Think tanks, foundations
    think_tank_funding: float = 0.0
    policy_alignment_documented: bool = False
    foundation_grants: int = 0
    aligned_organizations: int = 0
    lobbying_expenditures: float = 0.0
    personnel_overlap_count: int = 0  # Same people on multiple boards
    network_connections: List[Dict] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate influence network mapping suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious influence network
        """
        score = 0.0
        
        # Multiple influence nodes
        node_score = min(len(self.influence_nodes) * 8, 30)
        score += node_score
        
        # Think tank funding + alignment
        if self.think_tank_funding > 1_000_000 and self.policy_alignment_documented:
            score += 20
        
        # Foundation grants
        if self.foundation_grants >= 5:
            score += 15
        elif self.foundation_grants >= 2:
            score += 8
        
        # Lobbying expenditures
        if self.lobbying_expenditures > 10_000_000:
            score += 18
        elif self.lobbying_expenditures > 5_000_000:
            score += 12
        elif self.lobbying_expenditures > 1_000_000:
            score += 6
        
        # Personnel overlap
        overlap_score = min(self.personnel_overlap_count * 10, 25)
        score += overlap_score
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 5: WEALTH OPACITY
# ============================================================================

@dataclass
class WealthOpacity:
    """
    Detection of asset concealment and disclosure gaps.
    
    Suspicion Triggers:
    - Wealth estimates vary >50% (25 points)
    - Assets in non-reporting jurisdictions (20 points)
    - Trust structures concealing ownership (18 points)
    - Disclosure violations (15 points)
    - Unexplained wealth increases (12 points)
    """
    entity_name: str
    estimated_wealth_low: float = 0.0
    estimated_wealth_high: float = 0.0
    assets_in_non_reporting_jurisdictions: float = 0.0
    total_assets: float = 0.0
    trust_structures: int = 0
    disclosure_violations: int = 0
    unexplained_wealth_increase: float = 0.0  # Increase beyond reported income
    offshore_holdings_undisclosed: bool = False
    
    def calculate_suspicion(self) -> float:
        """
        Calculate wealth opacity suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious asset concealment
        """
        score = 0.0
        
        # Wealth estimate variance
        if self.estimated_wealth_low > 0 and self.estimated_wealth_high > 0:
            variance_rate = (self.estimated_wealth_high - self.estimated_wealth_low) / self.estimated_wealth_low
            if variance_rate > 1.0:  # >100% variance
                score += 25
            elif variance_rate > 0.5:  # >50% variance
                score += 15
        
        # Non-reporting jurisdictions
        if self.total_assets > 0:
            non_reporting_rate = self.assets_in_non_reporting_jurisdictions / self.total_assets
            if non_reporting_rate > 0.5:
                score += 20
            elif non_reporting_rate > 0.25:
                score += 10
        
        # Trust structures
        if self.trust_structures >= 5:
            score += 18
        elif self.trust_structures >= 2:
            score += 10
        
        # Disclosure violations
        if self.disclosure_violations >= 3:
            score += 15
        elif self.disclosure_violations >= 1:
            score += 8
        
        # Unexplained wealth
        if self.unexplained_wealth_increase > 10_000_000:
            score += 12
        
        # Undisclosed offshore
        if self.offshore_holdings_undisclosed:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# DETECTION RULES R50-R54
# ============================================================================

@dataclass
class R50_OffshoreStructureOpacity:
    """
    Rule R50: Offshore Structure Opacity Detection
    
    Triggers when shell companies and tax havens used.
    Score: 0-25
    """
    shell_layers: int
    tax_haven_usage: bool
    beneficial_owner_concealed: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.shell_layers >= 3:
            score += 25
        elif self.shell_layers >= 2:
            score += 15
        elif self.shell_layers >= 1:
            score += 8
        
        if self.tax_haven_usage:
            score += 12
        
        if self.beneficial_owner_concealed:
            score += 15
        
        return min(score, 25.0)


@dataclass
class R51_RegulatoryCapture:
    """
    Rule R51: Regulatory Capture Detection
    
    Triggers when revolving door between regulator and industry.
    Score: 0-20
    """
    regulators_joined_2yr: int
    oversight_conflicts: int
    favorable_rulings: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.regulators_joined_2yr >= 3:
            score += 20
        elif self.regulators_joined_2yr >= 1:
            score += 10
        
        if self.oversight_conflicts > 0:
            score += 18
        
        if self.favorable_rulings >= 2:
            score += 12
        
        return min(score, 20.0)


@dataclass
class R52_PoliticalDonationTracing:
    """
    Rule R52: Political Donation Tracing Detection
    
    Triggers when dark money or coordinated contributions detected.
    Score: 0-20
    """
    dark_money_amount: float
    shell_donors: int
    policy_benefits: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.dark_money_amount > 5_000_000:
            score += 20
        elif self.dark_money_amount > 1_000_000:
            score += 12
        
        if self.shell_donors >= 2:
            score += 15
        
        if self.policy_benefits >= 2:
            score += 10
        
        return min(score, 20.0)


@dataclass
class R53_InfluenceNetworkMapping:
    """
    Rule R53: Influence Network Mapping Detection
    
    Triggers when extensive influence network identified.
    Score: 0-20
    """
    influence_nodes: int
    lobbying_expenditures: float
    personnel_overlap: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.influence_nodes >= 5:
            score += 20
        elif self.influence_nodes >= 3:
            score += 12
        
        if self.lobbying_expenditures > 5_000_000:
            score += 15
        
        if self.personnel_overlap >= 3:
            score += 10
        
        return min(score, 20.0)


@dataclass
class R54_WealthOpacity:
    """
    Rule R54: Wealth Opacity Detection
    
    Triggers when asset concealment or disclosure gaps identified.
    Score: 0-15
    """
    wealth_variance_rate: float
    non_reporting_rate: float
    disclosure_violations: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.wealth_variance_rate > 1.0:
            score += 15
        elif self.wealth_variance_rate > 0.5:
            score += 10
        
        if self.non_reporting_rate > 0.5:
            score += 12
        
        if self.disclosure_violations >= 2:
            score += 10
        
        return min(score, 15.0)


# ============================================================================
# FIDS CALCULATOR (Financial Influence Deniability Score)
# ============================================================================

@dataclass
class FIDS_Calculator:
    """
    Financial Influence Deniability Score Calculator
    
    Aggregates detection rules R50-R54 into composite 0-100 score:
    - R50: Offshore Structure Opacity (0-25)
    - R51: Regulatory Capture (0-20)
    - R52: Political Donation Tracing (0-20)
    - R53: Influence Network Mapping (0-20)
    - R54: Wealth Opacity (0-15)
    
    FIDS = R50 + R51 + R52 + R53 + R54 (max 100)
    """
    rules: List = field(default_factory=list)
    
    def add_rule(self, rule) -> None:
        """Add detection rule to calculator"""
        self.rules.append(rule)
    
    def calculate_fids(self) -> Dict:
        """
        Calculate comprehensive FIDS.
        
        Returns:
            Dict with component scores and total FIDS
        """
        components = {
            "offshore_structure_opacity": 0.0,    # R50
            "regulatory_capture": 0.0,            # R51
            "political_donation_tracing": 0.0,    # R52
            "influence_network_mapping": 0.0,     # R53
            "wealth_opacity": 0.0                 # R54
        }
        
        for rule in self.rules:
            score = rule.calculate()
            
            if isinstance(rule, R50_OffshoreStructureOpacity):
                components["offshore_structure_opacity"] = score
            elif isinstance(rule, R51_RegulatoryCapture):
                components["regulatory_capture"] = score
            elif isinstance(rule, R52_PoliticalDonationTracing):
                components["political_donation_tracing"] = score
            elif isinstance(rule, R53_InfluenceNetworkMapping):
                components["influence_network_mapping"] = score
            elif isinstance(rule, R54_WealthOpacity):
                components["wealth_opacity"] = score
        
        total_fids = sum(components.values())
        
        return {
            "components": components,
            "fids": min(total_fids, 100.0),
            "category": self._categorize_fids(total_fids)
        }
    
    def _categorize_fids(self, score: float) -> str:
        """Categorize FIDS into risk levels"""
        if score >= 75:
            return "critical"  # Highly suspicious financial influence network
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

class FinancialInfluencePD:
    """
    Main analyzer for financial influence plausible deniability detection.
    
    Integrates all 5 archetypes and detection rules R50-R54 to produce
    comprehensive FIDS (Financial Influence Deniability Score).
    """
    
    def __init__(self):
        self.calculator = FIDS_Calculator()
        self.analysis_timestamp = datetime.now()
        self.archetypes_analyzed: List[str] = []
    
    def analyze_offshore_structure(self, structure: OffshoreStructureOpacity) -> float:
        """Analyze offshore structure opacity archetype"""
        self.archetypes_analyzed.append("offshore_structure_opacity")
        return structure.calculate_suspicion()
    
    def analyze_regulatory_capture(self, capture: RegulatoryCapture) -> float:
        """Analyze regulatory capture archetype"""
        self.archetypes_analyzed.append("regulatory_capture")
        return capture.calculate_suspicion()
    
    def analyze_political_donations(self, donations: PoliticalDonationTracing) -> float:
        """Analyze political donation tracing archetype"""
        self.archetypes_analyzed.append("political_donation_tracing")
        return donations.calculate_suspicion()
    
    def analyze_influence_network(self, network: InfluenceNetworkMapping) -> float:
        """Analyze influence network mapping archetype"""
        self.archetypes_analyzed.append("influence_network_mapping")
        return network.calculate_suspicion()
    
    def analyze_wealth_opacity(self, opacity: WealthOpacity) -> float:
        """Analyze wealth opacity archetype"""
        self.archetypes_analyzed.append("wealth_opacity")
        return opacity.calculate_suspicion()
    
    def calculate_comprehensive_fids(self) -> Dict:
        """
        Calculate comprehensive FIDS from all detection rules.
        
        Returns:
            Dict with FIDS score, components, category, metadata
        """
        result = self.calculator.calculate_fids()
        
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
            "fids": result["fids"],
            "components": result["components"],
            "archetypes": self.archetypes_analyzed
        }
        
        provenance_string = json.dumps(provenance_data, sort_keys=True)
        return hashlib.sha512(provenance_string.encode()).hexdigest()


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example: Analyze suspected financial influence network
    
    analyzer = FinancialInfluencePD()
    
    # Archetype 1: Offshore Structure
    offshore = OffshoreStructureOpacity(
        entity_name="Global Holdings Ltd",
        entity_type=EntityType.SHELL_COMPANY,
        shell_company_layers=4,
        jurisdictions=[JurisdictionType.TAX_HAVEN, JurisdictionType.SECRECY_JURISDICTION],
        beneficial_owner_disclosed=False,
        nominee_directors_count=3,
        offshore_asset_transfers=5
    )
    
    offshore_suspicion = analyzer.analyze_offshore_structure(offshore)
    print(f"Offshore Structure Suspicion: {offshore_suspicion}/100")
    
    # Archetype 2: Regulatory Capture
    capture = RegulatoryCapture(
        entity_name="MegaBank Corp",
        industry_sector="Financial Services",
        regulators_joined_under_2yr=4,
        senior_officials_joined=2,
        direct_oversight_conflicts=1,
        favorable_rulings_before_departure=3
    )
    
    capture_suspicion = analyzer.analyze_regulatory_capture(capture)
    print(f"Regulatory Capture Suspicion: {capture_suspicion}/100")
    
    # Archetype 3: Political Donations
    donations = PoliticalDonationTracing(
        entity_name="Influence Fund LLC",
        total_contributions=15_000_000,
        donation_types=[DonationType.DARK_MONEY, DonationType.SUPER_PAC],
        dark_money_amount=8_000_000,
        shell_company_donors=4,
        policy_benefits_within_90days=3
    )
    
    donations_suspicion = analyzer.analyze_political_donations(donations)
    print(f"Political Donation Suspicion: {donations_suspicion}/100")
    
    # Detection Rules
    analyzer.calculator.add_rule(R50_OffshoreStructureOpacity(
        shell_layers=4,
        tax_haven_usage=True,
        beneficial_owner_concealed=True
    ))
    
    analyzer.calculator.add_rule(R51_RegulatoryCapture(
        regulators_joined_2yr=4,
        oversight_conflicts=1,
        favorable_rulings=3
    ))
    
    analyzer.calculator.add_rule(R52_PoliticalDonationTracing(
        dark_money_amount=8_000_000,
        shell_donors=4,
        policy_benefits=3
    ))
    
    analyzer.calculator.add_rule(R53_InfluenceNetworkMapping(
        influence_nodes=7,
        lobbying_expenditures=12_000_000,
        personnel_overlap=5
    ))
    
    # Calculate comprehensive FIDS
    result = analyzer.calculate_comprehensive_fids()
    
    print(f"\n{'='*60}")
    print(f"FINANCIAL INFLUENCE DENIABILITY SCORE (FIDS): {result['fids']}/100")
    print(f"Category: {result['category'].upper()}")
    print(f"\nComponents:")
    for component, score in result['components'].items():
        print(f"  {component}: {score}")
    print(f"\nProvenance Hash: {result['metadata']['provenance_hash'][:32]}...")
    print(f"{'='*60}")
