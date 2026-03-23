"""
Central Bank Intelligence Module
=================================
Wansleben L. "The Rise of Central Banks" (2023) - 353 pages

Institutional analysis of central banking organizations, governance structures,
decision-making processes, and power dynamics in the financial system.

Key Concepts (Wansleben 2023):
- Central banks as "infrastructural power" in financial capitalism
- Institutional autonomy vs political accountability
- Technocratic governance and expert networks
- Crisis response as institutional legitimation
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any
import logging

logger = logging.getLogger(__name__)


class CentralBankType(Enum):
    """Types of central banking institutions"""
    FEDERAL_RESERVE = "federal_reserve"          # US Federal Reserve System
    EUROPEAN_CENTRAL_BANK = "ecb"                # European Central Bank
    BANK_OF_ENGLAND = "boe"                      # Bank of England
    BANK_OF_JAPAN = "boj"                        # Bank of Japan
    PEOPLES_BANK_CHINA = "pboc"                  # People's Bank of China
    SWISS_NATIONAL_BANK = "snb"                  # Swiss National Bank
    BUNDESBANK = "bundesbank"                    # Deutsche Bundesbank
    BANK_OF_CANADA = "boc"                       # Bank of Canada
    RESERVE_BANK_AUSTRALIA = "rba"               # Reserve Bank of Australia
    RESERVE_BANK_INDIA = "rbi"                   # Reserve Bank of India
    OTHER = "other"


class GovernanceStructure(Enum):
    """Central bank governance models"""
    INDEPENDENT_TECHNOCRATIC = "independent_technocratic"     # High autonomy, expert-led
    GOVERNMENT_SUBORDINATE = "government_subordinate"         # Direct political control
    HYBRID_ACCOUNTABILITY = "hybrid_accountability"           # Mixed governance
    FEDERAL_SYSTEM = "federal_system"                        # Distributed authority (Fed)
    SUPRANATIONAL = "supranational"                          # Multi-country (ECB)


class MonetaryPolicyTool(Enum):
    """Monetary policy instruments"""
    INTEREST_RATE_POLICY = "interest_rate"                   # Policy rate adjustments
    QUANTITATIVE_EASING = "qe"                               # Asset purchases
    FORWARD_GUIDANCE = "forward_guidance"                    # Communication strategy
    RESERVE_REQUIREMENTS = "reserve_requirements"            # Bank reserve ratios
    DISCOUNT_WINDOW = "discount_window"                      # Emergency lending
    CURRENCY_INTERVENTION = "currency_intervention"          # FX market operations
    MACROPRUDENTIAL = "macroprudential"                     # Financial stability tools


@dataclass
class CentralBankMandate:
    """Central bank operational mandate"""
    price_stability: bool = True                             # Inflation targeting
    inflation_target: Optional[float] = None                 # Target rate (e.g., 2%)
    full_employment: bool = False                            # Employment mandate (dual mandate)
    financial_stability: bool = False                        # Systemic risk oversight
    exchange_rate_stability: bool = False                    # Currency management
    economic_growth: bool = False                            # Growth promotion
    lender_of_last_resort: bool = True                       # Emergency liquidity provider
    
    def mandate_complexity(self) -> str:
        """Assess mandate complexity"""
        mandates = sum([
            self.price_stability,
            self.full_employment,
            self.financial_stability,
            self.exchange_rate_stability,
            self.economic_growth,
        ])
        
        if mandates == 1:
            return "SINGULAR"  # Simple mandate (e.g., ECB price stability focus)
        elif mandates == 2:
            return "DUAL"      # Dual mandate (e.g., Fed: price + employment)
        else:
            return "MULTIPLE"  # Complex mandate


@dataclass
class GovernanceBoard:
    """Central bank decision-making body"""
    name: str                                                # E.g., "FOMC", "ECB Governing Council"
    members: List[str] = field(default_factory=list)        # Board members
    voting_members: int = 0                                  # Number with voting rights
    appointment_process: str = ""                            # Political vs technocratic selection
    term_length_years: int = 0                              # Member term duration
    meeting_frequency: str = ""                              # Decision-making cadence
    transparency_score: float = 0.0                         # Communication openness (0-100)
    
    political_independence: float = 0.0                      # Autonomy from government (0-100)


@dataclass
class CentralBankInstitution:
    """
    Central banking institution model
    
    Based on Wansleben's analysis of central banks as sites of
    infrastructural power in financial capitalism.
    """
    name: str
    bank_type: CentralBankType
    country: str
    established_year: int
    governance: GovernanceStructure
    mandate: CentralBankMandate
    governing_board: Optional[GovernanceBoard] = None
    
    # Institutional characteristics
    statutory_independence: bool = False                     # Legal autonomy
    operational_independence: bool = False                   # Day-to-day freedom
    goal_independence: bool = False                          # Mandate-setting autonomy
    
    # Power relationships
    government_coordination: str = ""                        # Relationship with treasury/finance ministry
    banking_supervision: bool = False                        # Prudential regulation authority
    macroprudential_authority: bool = False                  # Systemic risk powers
    
    # International networks
    bis_membership: bool = True                              # Bank for International Settlements
    imf_relationship: str = ""                               # IMF coordination
    swap_line_partners: List[str] = field(default_factory=list)  # Currency swap agreements
    
    # Crisis history
    crisis_interventions: List[str] = field(default_factory=list)  # Major interventions
    
    balance_sheet_size_bn: float = 0.0                       # Assets in billions USD
    timestamp: datetime = field(default_factory=datetime.now)
    
    def independence_score(self) -> float:
        """
        Calculate institutional independence score
        
        Based on Wansleben's analysis of central bank autonomy
        as key to technocratic legitimacy.
        """
        score = 0.0
        
        # Statutory independence (most important)
        if self.statutory_independence:
            score += 40.0
        
        # Operational independence
        if self.operational_independence:
            score += 30.0
        
        # Goal independence
        if self.goal_independence:
            score += 20.0
        
        # Governance structure
        if self.governance == GovernanceStructure.INDEPENDENT_TECHNOCRATIC:
            score += 10.0
        elif self.governance == GovernanceStructure.HYBRID_ACCOUNTABILITY:
            score += 5.0
        
        return min(100.0, score)
    
    def power_classification(self) -> str:
        """
        Classify central bank power in financial system
        
        Wansleben: Central banks wield "infrastructural power" through
        their position in payment systems, money markets, and crisis management.
        """
        score = 0
        
        # Institutional authority
        if self.banking_supervision:
            score += 2
        if self.macroprudential_authority:
            score += 2
        
        # International influence
        if len(self.swap_line_partners) >= 5:
            score += 2
        if self.bank_type in [CentralBankType.FEDERAL_RESERVE, 
                               CentralBankType.EUROPEAN_CENTRAL_BANK]:
            score += 2
        
        # Crisis experience
        if len(self.crisis_interventions) >= 3:
            score += 2
        
        if score >= 8:
            return "SYSTEMIC_HEGEMON"      # Fed-level influence
        elif score >= 5:
            return "REGIONAL_ANCHOR"        # ECB, BoE-level
        elif score >= 3:
            return "NATIONAL_AUTHORITY"     # Strong national CB
        else:
            return "LIMITED_AUTONOMY"       # Constrained institution


class CentralBankAnalyzer:
    """
    Central bank intelligence analyzer
    
    Provides institutional analysis capabilities for OSINT investigations
    of financial power structures and monetary policy networks.
    """
    
    def __init__(self):
        self.institutions: Dict[str, CentralBankInstitution] = {}
        self.logger = logging.getLogger(__name__)
        self._initialize_major_central_banks()
    
    def _initialize_major_central_banks(self):
        """Initialize major central bank profiles"""
        
        # Federal Reserve System
        fed = CentralBankInstitution(
            name="Federal Reserve System",
            bank_type=CentralBankType.FEDERAL_RESERVE,
            country="United States",
            established_year=1913,
            governance=GovernanceStructure.FEDERAL_SYSTEM,
            mandate=CentralBankMandate(
                price_stability=True,
                inflation_target=2.0,
                full_employment=True,  # Dual mandate
                financial_stability=True,
                lender_of_last_resort=True,
            ),
            governing_board=GovernanceBoard(
                name="Federal Open Market Committee (FOMC)",
                voting_members=12,
                appointment_process="Presidential nomination, Senate confirmation",
                term_length_years=14,
                meeting_frequency="8 times per year",
                transparency_score=75.0,
                political_independence=80.0,
            ),
            statutory_independence=True,
            operational_independence=True,
            goal_independence=False,  # Congress sets mandate
            government_coordination="Coordination with Treasury",
            banking_supervision=True,
            macroprudential_authority=True,
            bis_membership=True,
            swap_line_partners=[
                "ECB", "BoE", "BoJ", "SNB", "BoC", "RBA", "Sveriges Riksbank",
                "Norges Bank", "Danmarks Nationalbank", "RBNZ"
            ],
            crisis_interventions=[
                "2008 Financial Crisis (TARP, QE1-QE3)",
                "2020 COVID-19 Crisis (Emergency QE, corporate bond purchases)",
                "Savings & Loan Crisis (1980s-90s)",
            ],
            balance_sheet_size_bn=8500.0,  # Approximate as of 2025
        )
        self.institutions["fed"] = fed
        
        # European Central Bank
        ecb = CentralBankInstitution(
            name="European Central Bank",
            bank_type=CentralBankType.EUROPEAN_CENTRAL_BANK,
            country="European Union",
            established_year=1998,
            governance=GovernanceStructure.SUPRANATIONAL,
            mandate=CentralBankMandate(
                price_stability=True,
                inflation_target=2.0,
                full_employment=False,  # Singular mandate
                financial_stability=True,
                lender_of_last_resort=True,
            ),
            governing_board=GovernanceBoard(
                name="ECB Governing Council",
                voting_members=25,
                appointment_process="National central bank governors + ECB Executive Board",
                term_length_years=8,
                meeting_frequency="Every 6 weeks",
                transparency_score=70.0,
                political_independence=85.0,
            ),
            statutory_independence=True,
            operational_independence=True,
            goal_independence=True,  # Treaty-enshrined mandate
            government_coordination="Limited national government influence",
            banking_supervision=True,  # SSM since 2014
            macroprudential_authority=True,
            bis_membership=True,
            swap_line_partners=["Fed", "BoE", "BoJ", "SNB", "BoC"],
            crisis_interventions=[
                "Eurozone Sovereign Debt Crisis (OMT program)",
                "2020 COVID-19 Crisis (PEPP)",
                "2008 Financial Crisis",
            ],
            balance_sheet_size_bn=7200.0,
        )
        self.institutions["ecb"] = ecb
        
        # Bank of England
        boe = CentralBankInstitution(
            name="Bank of England",
            bank_type=CentralBankType.BANK_OF_ENGLAND,
            country="United Kingdom",
            established_year=1694,
            governance=GovernanceStructure.INDEPENDENT_TECHNOCRATIC,
            mandate=CentralBankMandate(
                price_stability=True,
                inflation_target=2.0,
                full_employment=False,
                financial_stability=True,
                lender_of_last_resort=True,
            ),
            governing_board=GovernanceBoard(
                name="Monetary Policy Committee (MPC)",
                voting_members=9,
                appointment_process="Crown appointment on PM recommendation",
                term_length_years=8,
                meeting_frequency="8 times per year",
                transparency_score=80.0,
                political_independence=75.0,
            ),
            statutory_independence=True,  # Since 1997
            operational_independence=True,
            goal_independence=False,  # Chancellor sets inflation target
            government_coordination="Inflation target set by HM Treasury",
            banking_supervision=True,  # Prudential Regulation Authority
            macroprudential_authority=True,
            bis_membership=True,
            swap_line_partners=["Fed", "ECB", "BoJ", "SNB", "BoC"],
            crisis_interventions=[
                "2008 Financial Crisis (bank nationalization, QE)",
                "Brexit transition support",
                "2020 COVID-19 Crisis",
            ],
            balance_sheet_size_bn=900.0,
        )
        self.institutions["boe"] = boe
    
    def add_institution(self, institution: CentralBankInstitution):
        """Add central bank to analysis database"""
        key = institution.name.lower().replace(" ", "_")
        self.institutions[key] = institution
        self.logger.info(f"Added central bank: {institution.name}")
    
    def analyze_institution(self, institution_key: str) -> Dict[str, Any]:
        """
        Comprehensive institutional analysis
        
        Returns institutional characteristics, power position,
        and network relationships for OSINT investigation.
        """
        if institution_key not in self.institutions:
            return {"error": f"Institution '{institution_key}' not found"}
        
        cb = self.institutions[institution_key]
        
        return {
            "institution": cb.name,
            "type": cb.bank_type.value,
            "country": cb.country,
            "established": cb.established_year,
            
            # Institutional characteristics
            "governance_model": cb.governance.value,
            "independence_score": cb.independence_score(),
            "power_classification": cb.power_classification(),
            "mandate_type": cb.mandate.mandate_complexity(),
            
            # Authority
            "banking_supervision": cb.banking_supervision,
            "macroprudential_authority": cb.macroprudential_authority,
            
            # Network position
            "international_connectivity": len(cb.swap_line_partners),
            "swap_line_partners": cb.swap_line_partners,
            "bis_member": cb.bis_membership,
            
            # Crisis experience
            "crisis_interventions": cb.crisis_interventions,
            "crisis_experience_count": len(cb.crisis_interventions),
            
            # Balance sheet
            "balance_sheet_bn_usd": cb.balance_sheet_size_bn,
            
            # Governance details
            "governing_board": {
                "name": cb.governing_board.name if cb.governing_board else None,
                "voting_members": cb.governing_board.voting_members if cb.governing_board else None,
                "transparency": cb.governing_board.transparency_score if cb.governing_board else None,
                "political_independence": cb.governing_board.political_independence if cb.governing_board else None,
            }
        }
    
    def compare_institutions(self, inst1_key: str, inst2_key: str) -> Dict[str, Any]:
        """Compare two central banks across key dimensions"""
        if inst1_key not in self.institutions or inst2_key not in self.institutions:
            return {"error": "One or both institutions not found"}
        
        cb1 = self.institutions[inst1_key]
        cb2 = self.institutions[inst2_key]
        
        return {
            "comparison": f"{cb1.name} vs {cb2.name}",
            
            "independence": {
                cb1.name: cb1.independence_score(),
                cb2.name: cb2.independence_score(),
                "difference": abs(cb1.independence_score() - cb2.independence_score()),
            },
            
            "power_classification": {
                cb1.name: cb1.power_classification(),
                cb2.name: cb2.power_classification(),
            },
            
            "mandate": {
                cb1.name: cb1.mandate.mandate_complexity(),
                cb2.name: cb2.mandate.mandate_complexity(),
            },
            
            "balance_sheet": {
                cb1.name: cb1.balance_sheet_size_bn,
                cb2.name: cb2.balance_sheet_size_bn,
                "ratio": cb1.balance_sheet_size_bn / cb2.balance_sheet_size_bn if cb2.balance_sheet_size_bn > 0 else 0,
            },
            
            "international_network": {
                cb1.name: len(cb1.swap_line_partners),
                cb2.name: len(cb2.swap_line_partners),
                "shared_partners": list(set(cb1.swap_line_partners) & set(cb2.swap_line_partners)),
            },
            
            "crisis_experience": {
                cb1.name: len(cb1.crisis_interventions),
                cb2.name: len(cb2.crisis_interventions),
            }
        }
    
    def institutional_network_map(self) -> Dict[str, Any]:
        """
        Map institutional relationships across central banks
        
        Wansleben: Central banks form coordinated networks through
        swap lines, BIS meetings, and crisis coordination.
        """
        network = {
            "nodes": [],
            "edges": [],
            "clusters": {},
        }
        
        # Build nodes
        for key, cb in self.institutions.items():
            network["nodes"].append({
                "id": key,
                "name": cb.name,
                "type": cb.bank_type.value,
                "power": cb.power_classification(),
                "independence": cb.independence_score(),
                "balance_sheet_bn": cb.balance_sheet_size_bn,
            })
        
        # Build edges (swap line relationships)
        for key, cb in self.institutions.items():
            for partner in cb.swap_line_partners:
                # Find partner key
                partner_key = None
                for pk, p_cb in self.institutions.items():
                    if partner.lower() in p_cb.name.lower() or partner.lower() in pk:
                        partner_key = pk
                        break
                
                if partner_key:
                    network["edges"].append({
                        "source": key,
                        "target": partner_key,
                        "type": "swap_line",
                    })
        
        # Cluster by power classification
        power_clusters = {}
        for key, cb in self.institutions.items():
            power = cb.power_classification()
            if power not in power_clusters:
                power_clusters[power] = []
            power_clusters[power].append(key)
        
        network["clusters"] = power_clusters
        
        return network


# Demonstration
if __name__ == "__main__":
    analyzer = CentralBankAnalyzer()
    
    print("=" * 80)
    print("CENTRAL BANK INTELLIGENCE ANALYZER")
    print("Based on Wansleben L. 'The Rise of Central Banks' (2023)")
    print("=" * 80)
    
    # Analyze Federal Reserve
    print("\n" + "=" * 80)
    print("FEDERAL RESERVE ANALYSIS")
    print("=" * 80)
    fed_analysis = analyzer.analyze_institution("fed")
    for key, value in fed_analysis.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        elif isinstance(value, list):
            print(f"\n{key.upper()}:")
            for item in value:
                print(f"  - {item}")
        else:
            print(f"{key}: {value}")
    
    # Compare Fed vs ECB
    print("\n" + "=" * 80)
    print("FED vs ECB COMPARISON")
    print("=" * 80)
    comparison = analyzer.compare_institutions("fed", "ecb")
    for key, value in comparison.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")
    
    # Network map
    print("\n" + "=" * 80)
    print("INSTITUTIONAL NETWORK MAP")
    print("=" * 80)
    network = analyzer.institutional_network_map()
    print(f"\nTotal Institutions: {len(network['nodes'])}")
    print(f"Total Swap Line Relationships: {len(network['edges'])}")
    print("\nPower Classification Clusters:")
    for power, institutions in network['clusters'].items():
        print(f"  {power}: {len(institutions)} institutions")
