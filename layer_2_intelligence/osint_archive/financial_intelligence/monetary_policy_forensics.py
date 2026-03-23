"""
Monetary Policy Forensics Module
=================================
Wansleben L. "The Rise of Central Banks" (2023)

Forensic analysis of monetary policy decisions, crisis response mechanisms,
and quantitative easing programs.

Integrates with:
- central_bank_intelligence (institutional context)
- modules/forensic_accounting (financial impact analysis)
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
import logging

logger = logging.getLogger(__name__)


class PolicyType(Enum):
    """Types of monetary policy actions"""
    INTEREST_RATE_CHANGE = "interest_rate_change"
    QUANTITATIVE_EASING = "quantitative_easing"
    QUANTITATIVE_TIGHTENING = "quantitative_tightening"
    FORWARD_GUIDANCE = "forward_guidance"
    EMERGENCY_LENDING = "emergency_lending"
    CURRENCY_INTERVENTION = "currency_intervention"
    RESERVE_REQUIREMENT_CHANGE = "reserve_requirement"
    ASSET_PURCHASE_PROGRAM = "asset_purchase"
    YIELD_CURVE_CONTROL = "yield_curve_control"


class CrisisType(Enum):
    """Types of financial crises"""
    BANKING_CRISIS = "banking_crisis"
    SOVEREIGN_DEBT_CRISIS = "sovereign_debt"
    CURRENCY_CRISIS = "currency_crisis"
    LIQUIDITY_CRISIS = "liquidity_crisis"
    SYSTEMIC_CRISIS = "systemic_crisis"
    ASSET_BUBBLE_BURST = "asset_bubble"
    CONTAGION_CRISIS = "contagion"


@dataclass
class PolicyDecision:
    """Monetary policy decision record"""
    decision_date: datetime
    central_bank: str
    policy_type: PolicyType
    
    # Interest rate decisions
    interest_rate_change: Optional[float] = None  # Basis points
    new_policy_rate: Optional[float] = None       # Percentage
    
    # QE/Asset purchase decisions
    asset_purchase_amount_bn: Optional[float] = None
    asset_types: List[str] = field(default_factory=list)  # Government bonds, MBS, corporate bonds
    program_duration_months: Optional[int] = None
    
    # Forward guidance
    guidance_horizon: Optional[str] = None        # "Extended period", "Until inflation reaches X"
    commitment_type: str = ""                     # "Calendar-based", "State-contingent"
    
    # Context
    inflation_rate: Optional[float] = None
    unemployment_rate: Optional[float] = None
    gdp_growth: Optional[float] = None
    
    # Justification
    stated_rationale: str = ""
    voting_outcome: str = ""                      # E.g., "Unanimous", "7-3 split"
    dissenting_opinions: List[str] = field(default_factory=list)
    
    # Market impact
    market_reaction_equity: Optional[float] = None     # % change day of announcement
    market_reaction_bond_yield: Optional[float] = None  # Basis points change
    
    def policy_stance(self) -> str:
        """Determine accommodative vs restrictive stance"""
        if self.policy_type == PolicyType.INTEREST_RATE_CHANGE:
            if self.interest_rate_change and self.interest_rate_change > 0:
                return "RESTRICTIVE"
            elif self.interest_rate_change and self.interest_rate_change < 0:
                return "ACCOMMODATIVE"
        elif self.policy_type in [PolicyType.QUANTITATIVE_EASING, PolicyType.ASSET_PURCHASE_PROGRAM]:
            return "ACCOMMODATIVE"
        elif self.policy_type == PolicyType.QUANTITATIVE_TIGHTENING:
            return "RESTRICTIVE"
        
        return "NEUTRAL"


@dataclass
class InterestRateAnalysis:
    """Interest rate policy analysis"""
    central_bank: str
    rate_decisions: List[PolicyDecision] = field(default_factory=list)
    
    def calculate_rate_trajectory(self) -> Dict[str, Any]:
        """Analyze interest rate path over time"""
        if not self.rate_decisions:
            return {"error": "No rate decisions to analyze"}
        
        # Sort by date
        sorted_decisions = sorted(self.rate_decisions, key=lambda x: x.decision_date)
        
        # Calculate metrics
        total_changes = sum(
            d.interest_rate_change for d in sorted_decisions 
            if d.interest_rate_change is not None
        )
        
        rate_cuts = sum(1 for d in sorted_decisions if d.interest_rate_change and d.interest_rate_change < 0)
        rate_hikes = sum(1 for d in sorted_decisions if d.interest_rate_change and d.interest_rate_change > 0)
        
        # Determine cycle
        if rate_hikes > rate_cuts * 2:
            cycle = "TIGHTENING_CYCLE"
        elif rate_cuts > rate_hikes * 2:
            cycle = "EASING_CYCLE"
        else:
            cycle = "MIXED_CYCLE"
        
        return {
            "central_bank": self.central_bank,
            "total_rate_change_bps": total_changes,
            "num_rate_hikes": rate_hikes,
            "num_rate_cuts": rate_cuts,
            "policy_cycle": cycle,
            "start_date": sorted_decisions[0].decision_date,
            "end_date": sorted_decisions[-1].decision_date,
            "start_rate": sorted_decisions[0].new_policy_rate,
            "end_rate": sorted_decisions[-1].new_policy_rate,
        }


@dataclass
class QuantitativeEasingAnalysis:
    """
    QE program analysis
    
    Wansleben: QE represents central banks' "infrastructural power"
    to directly intervene in asset markets and reshape financial flows.
    """
    program_name: str
    central_bank: str
    start_date: datetime
    end_date: Optional[datetime] = None
    
    # Program details
    total_purchases_bn: float = 0.0
    monthly_purchase_rate_bn: float = 0.0
    asset_composition: Dict[str, float] = field(default_factory=dict)  # Asset type -> amount
    
    # Balance sheet impact
    balance_sheet_expansion_bn: float = 0.0
    peak_balance_sheet_bn: float = 0.0
    
    # Market impact
    yield_impact_bps: Optional[float] = None      # Impact on 10-year govt bond yield
    equity_market_return: Optional[float] = None   # Stock market % gain during program
    
    # Financial stability implications
    asset_price_inflation: bool = False
    search_for_yield_behavior: bool = False
    moral_hazard_concerns: bool = False
    
    def program_scale_assessment(self) -> str:
        """Assess QE program scale relative to economy"""
        # Rough heuristic based on total purchases
        if self.total_purchases_bn < 500:
            return "MODEST"
        elif self.total_purchases_bn < 2000:
            return "SUBSTANTIAL"
        elif self.total_purchases_bn < 5000:
            return "LARGE_SCALE"
        else:
            return "UNPRECEDENTED"
    
    def exit_strategy_analysis(self) -> Dict[str, Any]:
        """Analyze QE exit and normalization"""
        if not self.end_date:
            return {"status": "ONGOING"}
        
        duration_months = (self.end_date - self.start_date).days / 30
        
        return {
            "program_duration_months": duration_months,
            "total_purchases_bn": self.total_purchases_bn,
            "avg_monthly_purchases": self.total_purchases_bn / duration_months if duration_months > 0 else 0,
            "scale": self.program_scale_assessment(),
            "asset_composition": self.asset_composition,
        }


@dataclass
class CrisisResponse:
    """
    Crisis response mechanism analysis
    
    Wansleben: Crisis interventions are key moments where central banks
    assert/legitimize their power through emergency actions.
    """
    crisis_name: str
    crisis_type: CrisisType
    central_bank: str
    crisis_start: datetime
    crisis_end: Optional[datetime] = None
    
    # Emergency measures
    interest_rate_actions: List[PolicyDecision] = field(default_factory=list)
    emergency_lending_bn: float = 0.0
    asset_purchases_bn: float = 0.0
    currency_swap_lines_activated: List[str] = field(default_factory=list)
    
    # Lender of last resort actions
    discount_window_usage_bn: float = 0.0
    special_lending_facilities: List[str] = field(default_factory=list)
    institutions_bailed_out: List[str] = field(default_factory=list)
    
    # Coordination
    government_coordination: str = ""             # Treasury/fiscal policy coordination
    international_coordination: List[str] = field(default_factory=list)  # Other central banks
    
    # Outcomes
    systemic_stability_restored: bool = False
    moral_hazard_created: bool = False
    political_backlash: bool = False
    
    institutional_legitimacy_impact: str = ""      # "Enhanced", "Challenged", "Mixed"
    
    def intervention_intensity(self) -> str:
        """Assess intensity of crisis response"""
        score = 0
        
        # Emergency lending
        if self.emergency_lending_bn > 1000:
            score += 3
        elif self.emergency_lending_bn > 100:
            score += 2
        elif self.emergency_lending_bn > 0:
            score += 1
        
        # Asset purchases
        if self.asset_purchases_bn > 2000:
            score += 3
        elif self.asset_purchases_bn > 500:
            score += 2
        elif self.asset_purchases_bn > 0:
            score += 1
        
        # Special facilities
        score += min(3, len(self.special_lending_facilities))
        
        # Swap lines
        score += min(2, len(self.currency_swap_lines_activated))
        
        if score >= 10:
            return "MAXIMUM_INTERVENTION"
        elif score >= 7:
            return "AGGRESSIVE_INTERVENTION"
        elif score >= 4:
            return "MODERATE_INTERVENTION"
        else:
            return "LIMITED_INTERVENTION"


class MonetaryPolicyAnalyzer:
    """
    Monetary policy forensics analyzer
    
    Provides detailed analysis of policy decisions, QE programs,
    and crisis responses for financial intelligence investigations.
    """
    
    def __init__(self):
        self.policy_decisions: List[PolicyDecision] = []
        self.qe_programs: List[QuantitativeEasingAnalysis] = []
        self.crisis_responses: List[CrisisResponse] = []
        self.logger = logging.getLogger(__name__)
        
        self._initialize_major_interventions()
    
    def _initialize_major_interventions(self):
        """Initialize major historical crisis responses"""
        
        # 2008 Financial Crisis - Fed Response
        crisis_2008_fed = CrisisResponse(
            crisis_name="2008 Global Financial Crisis",
            crisis_type=CrisisType.SYSTEMIC_CRISIS,
            central_bank="Federal Reserve",
            crisis_start=datetime(2008, 9, 15),  # Lehman collapse
            crisis_end=datetime(2010, 6, 30),
            emergency_lending_bn=3500.0,
            asset_purchases_bn=1750.0,  # QE1
            currency_swap_lines_activated=["ECB", "BoE", "BoJ", "SNB", "BoC"],
            discount_window_usage_bn=400.0,
            special_lending_facilities=[
                "Term Auction Facility (TAF)",
                "Primary Dealer Credit Facility (PDCF)",
                "Term Securities Lending Facility (TSLF)",
                "Commercial Paper Funding Facility (CPFF)",
                "Money Market Investor Funding Facility (MMIFF)",
            ],
            institutions_bailed_out=["AIG", "Bear Stearns", "Fannie Mae", "Freddie Mac"],
            government_coordination="TARP coordination with Treasury",
            international_coordination=["ECB", "BoE", "BoJ", "BoC", "SNB"],
            systemic_stability_restored=True,
            moral_hazard_created=True,
            political_backlash=True,
            institutional_legitimacy_impact="Mixed - expanded powers but faced criticism",
        )
        self.crisis_responses.append(crisis_2008_fed)
        
        # 2020 COVID-19 Crisis - Fed Response
        crisis_2020_fed = CrisisResponse(
            crisis_name="COVID-19 Pandemic Crisis",
            crisis_type=CrisisType.LIQUIDITY_CRISIS,
            central_bank="Federal Reserve",
            crisis_start=datetime(2020, 3, 1),
            crisis_end=datetime(2021, 12, 31),
            emergency_lending_bn=2300.0,
            asset_purchases_bn=4500.0,  # Massive QE expansion
            currency_swap_lines_activated=["ECB", "BoE", "BoJ", "SNB", "BoC", "RBA", "RBNZ", "Riksbank", "Norges Bank"],
            special_lending_facilities=[
                "Primary Market Corporate Credit Facility (PMCCF)",
                "Secondary Market Corporate Credit Facility (SMCCF)",
                "Main Street Lending Program",
                "Municipal Liquidity Facility",
                "Paycheck Protection Program Liquidity Facility (PPPLF)",
            ],
            government_coordination="CARES Act fiscal coordination",
            international_coordination=["ECB", "BoE", "BoJ", "BoC", "RBA"],
            systemic_stability_restored=True,
            moral_hazard_created=True,
            political_backlash=False,  # More consensus during pandemic
            institutional_legitimacy_impact="Enhanced - swift decisive action praised",
        )
        self.crisis_responses.append(crisis_2020_fed)
        
        # Eurozone Sovereign Debt Crisis - ECB Response
        crisis_euro_ecb = CrisisResponse(
            crisis_name="Eurozone Sovereign Debt Crisis",
            crisis_type=CrisisType.SOVEREIGN_DEBT_CRISIS,
            central_bank="European Central Bank",
            crisis_start=datetime(2010, 5, 1),
            crisis_end=datetime(2012, 9, 6),  # "Whatever it takes" speech
            emergency_lending_bn=1000.0,
            asset_purchases_bn=220.0,  # Securities Markets Programme
            special_lending_facilities=[
                "Long-Term Refinancing Operations (LTRO)",
                "Securities Markets Programme (SMP)",
                "Outright Monetary Transactions (OMT)",
            ],
            institutions_bailed_out=["Greek banks", "Irish banks", "Spanish banks"],
            government_coordination="EU/IMF troika coordination",
            international_coordination=["IMF", "European Commission"],
            systemic_stability_restored=True,
            moral_hazard_created=True,
            political_backlash=True,  # German criticism of OMT
            institutional_legitimacy_impact="Enhanced in periphery, challenged in core",
        )
        self.crisis_responses.append(crisis_euro_ecb)
        
        # QE1 Program
        qe1 = QuantitativeEasingAnalysis(
            program_name="QE1",
            central_bank="Federal Reserve",
            start_date=datetime(2008, 11, 25),
            end_date=datetime(2010, 3, 31),
            total_purchases_bn=1750.0,
            monthly_purchase_rate_bn=100.0,
            asset_composition={
                "MBS": 1250.0,
                "Agency Debt": 175.0,
                "Treasury Securities": 300.0,
            },
            balance_sheet_expansion_bn=1750.0,
            peak_balance_sheet_bn=2100.0,
            yield_impact_bps=-100.0,  # 100 bps reduction in 10-year yield
            equity_market_return=49.0,  # S&P 500 gain during program
            asset_price_inflation=True,
            search_for_yield_behavior=True,
            moral_hazard_concerns=True,
        )
        self.qe_programs.append(qe1)
    
    def add_policy_decision(self, decision: PolicyDecision):
        """Add policy decision to database"""
        self.policy_decisions.append(decision)
        self.logger.info(f"Added policy decision: {decision.central_bank} - {decision.policy_type.value}")
    
    def analyze_crisis_response(self, crisis_name: str) -> Dict[str, Any]:
        """Detailed analysis of crisis response mechanism"""
        crisis = None
        for c in self.crisis_responses:
            if c.crisis_name.lower() == crisis_name.lower():
                crisis = c
                break
        
        if not crisis:
            return {"error": f"Crisis '{crisis_name}' not found"}
        
        return {
            "crisis": crisis.crisis_name,
            "type": crisis.crisis_type.value,
            "central_bank": crisis.central_bank,
            "duration_days": (crisis.crisis_end - crisis.crisis_start).days if crisis.crisis_end else "Ongoing",
            
            "intervention_intensity": crisis.intervention_intensity(),
            
            "emergency_measures": {
                "emergency_lending_bn": crisis.emergency_lending_bn,
                "asset_purchases_bn": crisis.asset_purchases_bn,
                "discount_window_usage_bn": crisis.discount_window_usage_bn,
                "special_facilities": crisis.special_lending_facilities,
                "swap_lines_activated": crisis.currency_swap_lines_activated,
            },
            
            "institutions_bailed_out": crisis.institutions_bailed_out,
            
            "coordination": {
                "government": crisis.government_coordination,
                "international": crisis.international_coordination,
            },
            
            "outcomes": {
                "stability_restored": crisis.systemic_stability_restored,
                "moral_hazard_created": crisis.moral_hazard_created,
                "political_backlash": crisis.political_backlash,
                "legitimacy_impact": crisis.institutional_legitimacy_impact,
            }
        }
    
    def compare_crisis_responses(self, crisis1: str, crisis2: str) -> Dict[str, Any]:
        """Compare two crisis response strategies"""
        c1_analysis = self.analyze_crisis_response(crisis1)
        c2_analysis = self.analyze_crisis_response(crisis2)
        
        if "error" in c1_analysis or "error" in c2_analysis:
            return {"error": "One or both crises not found"}
        
        return {
            "comparison": f"{crisis1} vs {crisis2}",
            
            "intervention_intensity": {
                crisis1: c1_analysis["intervention_intensity"],
                crisis2: c2_analysis["intervention_intensity"],
            },
            
            "emergency_lending": {
                crisis1: c1_analysis["emergency_measures"]["emergency_lending_bn"],
                crisis2: c2_analysis["emergency_measures"]["emergency_lending_bn"],
            },
            
            "asset_purchases": {
                crisis1: c1_analysis["emergency_measures"]["asset_purchases_bn"],
                crisis2: c2_analysis["emergency_measures"]["asset_purchases_bn"],
            },
            
            "special_facilities": {
                crisis1: len(c1_analysis["emergency_measures"]["special_facilities"]),
                crisis2: len(c2_analysis["emergency_measures"]["special_facilities"]),
            },
            
            "outcomes_comparison": {
                crisis1: c1_analysis["outcomes"],
                crisis2: c2_analysis["outcomes"],
            }
        }
    
    def qe_program_analysis(self, program_name: str) -> Dict[str, Any]:
        """Analyze QE program characteristics"""
        program = None
        for qe in self.qe_programs:
            if qe.program_name.lower() == program_name.lower():
                program = qe
                break
        
        if not program:
            return {"error": f"QE program '{program_name}' not found"}
        
        exit_analysis = program.exit_strategy_analysis()
        
        return {
            "program": program.program_name,
            "central_bank": program.central_bank,
            "scale_assessment": program.program_scale_assessment(),
            
            "program_details": {
                "start_date": program.start_date,
                "end_date": program.end_date,
                "duration_months": exit_analysis.get("program_duration_months"),
                "total_purchases_bn": program.total_purchases_bn,
                "monthly_rate_bn": exit_analysis.get("avg_monthly_purchases"),
                "asset_composition": program.asset_composition,
            },
            
            "balance_sheet_impact": {
                "expansion_bn": program.balance_sheet_expansion_bn,
                "peak_balance_sheet_bn": program.peak_balance_sheet_bn,
            },
            
            "market_impact": {
                "yield_impact_bps": program.yield_impact_bps,
                "equity_return_pct": program.equity_market_return,
            },
            
            "financial_stability_concerns": {
                "asset_price_inflation": program.asset_price_inflation,
                "search_for_yield": program.search_for_yield_behavior,
                "moral_hazard": program.moral_hazard_concerns,
            }
        }


# Demonstration
if __name__ == "__main__":
    analyzer = MonetaryPolicyAnalyzer()
    
    print("=" * 80)
    print("MONETARY POLICY FORENSICS ANALYZER")
    print("Based on Wansleben L. 'The Rise of Central Banks' (2023)")
    print("=" * 80)
    
    # Analyze 2008 crisis
    print("\n" + "=" * 80)
    print("2008 FINANCIAL CRISIS RESPONSE ANALYSIS")
    print("=" * 80)
    crisis_analysis = analyzer.analyze_crisis_response("2008 Global Financial Crisis")
    for key, value in crisis_analysis.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                if isinstance(v, list):
                    print(f"  {k}:")
                    for item in v:
                        print(f"    - {item}")
                else:
                    print(f"  {k}: {v}")
        elif isinstance(value, list):
            print(f"\n{key.upper()}:")
            for item in value:
                print(f"  - {item}")
        else:
            print(f"{key}: {value}")
    
    # Compare 2008 vs 2020
    print("\n" + "=" * 80)
    print("CRISIS COMPARISON: 2008 vs 2020")
    print("=" * 80)
    comparison = analyzer.compare_crisis_responses(
        "2008 Global Financial Crisis",
        "COVID-19 Pandemic Crisis"
    )
    for key, value in comparison.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")
    
    # QE1 Analysis
    print("\n" + "=" * 80)
    print("QE1 PROGRAM ANALYSIS")
    print("=" * 80)
    qe_analysis = analyzer.qe_program_analysis("QE1")
    for key, value in qe_analysis.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")
