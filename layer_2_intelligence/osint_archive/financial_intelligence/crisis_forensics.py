"""
Crisis Forensics Module
========================
Wansleben L. "The Rise of Central Banks" (2023)

Forensic analysis of financial crises: causes, central bank interventions,
bailout decisions, and institutional legitimacy dynamics.

Cross-integrates with:
- monetary_policy_forensics (intervention mechanisms)
- financial_system_mapper (contagion pathways)
- modules/forensic_accounting (financial fraud detection)
- modules/timeline (crisis timeline reconstruction)
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any
import logging

logger = logging.getLogger(__name__)


class CrisisType(Enum):
    """Financial crisis categories"""
    BANKING_CRISIS = "banking_crisis"
    SOVEREIGN_DEBT = "sovereign_debt_crisis"
    CURRENCY_CRISIS = "currency_crisis"
    ASSET_BUBBLE_COLLAPSE = "asset_bubble_collapse"
    LIQUIDITY_FREEZE = "liquidity_freeze"
    CONTAGION_CRISIS = "contagion_crisis"
    SYSTEMIC_MELTDOWN = "systemic_meltdown"
    SHADOW_BANKING_RUN = "shadow_banking_run"


class InterventionMechanism(Enum):
    """Central bank intervention tools"""
    INTEREST_RATE_CUT = "interest_rate_cut"
    QUANTITATIVE_EASING = "quantitative_easing"
    EMERGENCY_LENDING = "emergency_lending"
    ASSET_PURCHASE = "asset_purchase"
    SWAP_LINE_ACTIVATION = "swap_line"
    BANK_NATIONALIZATION = "nationalization"
    CAPITAL_INJECTION = "capital_injection"
    GUARANTEE_SCHEME = "guarantee_scheme"
    FORBEARANCE = "regulatory_forbearance"
    STRESS_TEST = "stress_test"


@dataclass
class FinancialCrisis:
    """Financial crisis event"""
    crisis_id: str
    name: str
    crisis_type: CrisisType
    
    # Timeline
    start_date: datetime
    acute_phase_start: Optional[datetime] = None
    stabilization_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    # Geographic scope
    epicenter_country: str = ""
    affected_countries: List[str] = field(default_factory=list)
    global_crisis: bool = False
    
    # Trigger events
    trigger_event: str = ""
    underlying_causes: List[str] = field(default_factory=list)
    
    # Affected institutions
    failed_institutions: List[str] = field(default_factory=list)
    bailed_out_institutions: List[str] = field(default_factory=list)
    
    # Economic impact
    gdp_contraction_pct: Optional[float] = None
    unemployment_increase_pct: Optional[float] = None
    asset_value_loss_bn: Optional[float] = None
    credit_contraction_pct: Optional[float] = None
    
    # Policy response
    interventions: List[str] = field(default_factory=list)
    total_bailout_cost_bn: float = 0.0
    fiscal_stimulus_bn: float = 0.0
    
    # Institutional dynamics
    central_bank_legitimacy_impact: str = ""  # "Enhanced", "Challenged", "Mixed"
    political_backlash: bool = False
    regulatory_reform_enacted: bool = False
    
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class BailoutAnalysis:
    """
    Bailout decision forensics
    
    Wansleben: Bailouts reveal central bank power to selectively
    rescue institutions, creating moral hazard.
    """
    bailout_id: str
    crisis_context: str
    institution_bailed_out: str
    distress_date: datetime
    intervention_date: datetime
    mechanism: InterventionMechanism
    
    # Decision timeline
    resolution_date: Optional[datetime] = None
    
    # Bailout structure
    direct_capital_injection_bn: float = 0.0
    loan_guarantee_bn: float = 0.0
    asset_purchase_bn: float = 0.0
    total_support_bn: float = 0.0
    
    # Institution characteristics
    institution_assets_bn: float = 0.0
    institution_employees: int = 0
    systemically_important: bool = False
    politically_connected: bool = False
    
    # Justification
    official_rationale: str = ""
    systemic_risk_assessment: str = ""
    alternative_options_considered: List[str] = field(default_factory=list)
    
    # Outcomes
    institution_survived: bool = False
    taxpayer_recovery_pct: float = 0.0  # % of bailout cost recovered
    moral_hazard_created: bool = False
    
    # Controversy
    public_opposition_score: float = 0.0  # 0-100
    legal_challenges: bool = False
    political_cost: str = ""
    
    def bailout_justification_score(self) -> float:
        """
        Assess strength of bailout justification
        
        Higher score = more justified intervention
        """
        score = 0.0
        
        # Systemic importance
        if self.systemically_important:
            score += 40.0
        
        # Institution size
        if self.institution_assets_bn > 1000:
            score += 20.0
        elif self.institution_assets_bn > 500:
            score += 10.0
        
        # Alternatives considered
        score += min(20.0, len(self.alternative_options_considered) * 5)
        
        # Taxpayer recovery
        score += min(20.0, self.taxpayer_recovery_pct / 5)
        
        return min(100.0, score)
    
    def moral_hazard_assessment(self) -> str:
        """Assess moral hazard implications"""
        if self.moral_hazard_created and not self.systemically_important:
            return "HIGH - Non-systemic bailout creates expectation of future support"
        elif self.moral_hazard_created and self.taxpayer_recovery_pct < 50:
            return "MODERATE - Systemic bailout but poor taxpayer recovery"
        elif not self.moral_hazard_created:
            return "LOW - Intervention structured to minimize moral hazard"
        else:
            return "MODERATE"


@dataclass
class SystemicRiskAssessment:
    """Systemic risk measurement"""
    assessment_date: datetime
    assessed_by: str  # Central bank or regulatory authority
    
    # Risk indicators
    interbank_lending_frozen: bool = False
    credit_spreads_elevated_bps: Optional[float] = None
    volatility_index_level: Optional[float] = None  # VIX or equivalent
    
    # Network fragility
    interconnectedness_score: float = 0.0
    concentration_risk_score: float = 0.0
    contagion_probability: float = 0.0
    
    # Liquidity stress
    repo_market_dysfunction: bool = False
    funding_market_stress: bool = False
    flight_to_quality: bool = False
    
    # Overall risk
    systemic_risk_level: str = ""  # "LOW", "MODERATE", "HIGH", "CRITICAL"
    
    intervention_recommended: bool = False
    recommended_actions: List[str] = field(default_factory=list)


class CrisisForensicAnalyzer:
    """
    Financial crisis forensic analyzer
    
    Analyzes crisis anatomy, intervention decisions, and institutional
    power dynamics during financial emergencies.
    """
    
    def __init__(self):
        self.crises: Dict[str, FinancialCrisis] = {}
        self.bailouts: Dict[str, BailoutAnalysis] = {}
        self.logger = logging.getLogger(__name__)
        
        self._initialize_major_crises()
    
    def _initialize_major_crises(self):
        """Initialize major historical crises"""
        
        # 2008 Financial Crisis
        crisis_2008 = FinancialCrisis(
            crisis_id="2008_gfc",
            name="2008 Global Financial Crisis",
            crisis_type=CrisisType.SYSTEMIC_MELTDOWN,
            start_date=datetime(2007, 8, 9),  # BNP Paribas freezes funds
            acute_phase_start=datetime(2008, 9, 15),  # Lehman collapse
            stabilization_date=datetime(2009, 3, 9),  # Market bottom
            end_date=datetime(2010, 12, 31),
            epicenter_country="United States",
            affected_countries=["US", "UK", "EU", "Japan", "Global"],
            global_crisis=True,
            trigger_event="Lehman Brothers bankruptcy",
            underlying_causes=[
                "Subprime mortgage bubble",
                "Excessive leverage in banking system",
                "Shadow banking run (repo market freeze)",
                "Regulatory failure (light-touch supervision)",
                "Credit rating agency failures",
                "Securitization opacity (CDOs, MBS)",
            ],
            failed_institutions=[
                "Lehman Brothers",
                "Bear Stearns",
                "Washington Mutual",
                "Wachovia",
                "Merrill Lynch (acquired under duress)",
            ],
            bailed_out_institutions=[
                "AIG",
                "Citigroup",
                "Bank of America",
                "Fannie Mae",
                "Freddie Mac",
                "Goldman Sachs (TARP)",
                "Morgan Stanley (TARP)",
            ],
            gdp_contraction_pct=-4.3,
            unemployment_increase_pct=5.0,  # Peak 10% from 5%
            asset_value_loss_bn=10000.0,
            total_bailout_cost_bn=700.0,  # TARP alone
            fiscal_stimulus_bn=787.0,  # ARRA
            interventions=[
                "TARP (Troubled Asset Relief Program)",
                "QE1, QE2, QE3",
                "Fed emergency lending facilities",
                "Zero interest rate policy (ZIRP)",
                "Currency swap lines",
                "Stress tests (SCAP)",
            ],
            central_bank_legitimacy_impact="Mixed - Expanded powers but faced populist backlash",
            political_backlash=True,  # Tea Party, Occupy Wall Street
            regulatory_reform_enacted=True,  # Dodd-Frank
        )
        self.crises["2008_gfc"] = crisis_2008
        
        # AIG Bailout
        aig_bailout = BailoutAnalysis(
            bailout_id="aig_2008",
            crisis_context="2008_gfc",
            institution_bailed_out="American International Group (AIG)",
            distress_date=datetime(2008, 9, 15),
            intervention_date=datetime(2008, 9, 16),
            resolution_date=datetime(2012, 12, 14),
            mechanism=InterventionMechanism.EMERGENCY_LENDING,
            direct_capital_injection_bn=67.8,
            loan_guarantee_bn=85.0,
            asset_purchase_bn=52.5,
            total_support_bn=182.3,
            institution_assets_bn=1000.0,
            institution_employees=116000,
            systemically_important=True,
            politically_connected=True,
            official_rationale="AIG counterparty to major banks; failure would cause cascading failures",
            systemic_risk_assessment="CRITICAL - AIG had $2.7 trillion in derivative exposure",
            alternative_options_considered=[
                "Bankruptcy (rejected - too systemic)",
                "Partial bailout (rejected - insufficient)",
            ],
            institution_survived=True,
            taxpayer_recovery_pct=105.0,  # Treasury made profit
            moral_hazard_created=True,
            public_opposition_score=85.0,
            legal_challenges=True,
            political_cost="Massive public anger at Wall Street bailouts",
        )
        self.bailouts["aig_2008"] = aig_bailout
        
        # Eurozone Crisis
        eurozone_crisis = FinancialCrisis(
            crisis_id="eurozone_2010",
            name="Eurozone Sovereign Debt Crisis",
            crisis_type=CrisisType.SOVEREIGN_DEBT,
            start_date=datetime(2010, 5, 2),
            acute_phase_start=datetime(2011, 8, 1),
            stabilization_date=datetime(2012, 9, 6),  # Draghi "whatever it takes"
            end_date=datetime(2015, 7, 13),  # Greek bailout #3
            epicenter_country="Greece",
            affected_countries=["Greece", "Ireland", "Portugal", "Spain", "Italy", "Cyprus"],
            global_crisis=False,
            trigger_event="Greek deficit revelation",
            underlying_causes=[
                "Eurozone structural flaws (no fiscal union)",
                "Sovereign debt accumulation",
                "Banking system fragility",
                "Current account imbalances",
                "Loss of competitiveness (periphery)",
            ],
            failed_institutions=[
                "Greek banks",
                "Irish banks (Anglo Irish, Allied Irish)",
                "Spanish savings banks (cajas)",
            ],
            bailed_out_institutions=[
                "Greek government",
                "Irish government",
                "Portuguese government",
                "Spanish banks",
                "Cypriot banks",
            ],
            gdp_contraction_pct=-25.0,  # Greece peak-to-trough
            unemployment_increase_pct=20.0,  # Greece peak
            total_bailout_cost_bn=400.0,  # EU/IMF packages
            interventions=[
                "ECB LTRO (Long-Term Refinancing Operations)",
                "OMT (Outright Monetary Transactions)",
                "SMP (Securities Markets Programme)",
                "EU/IMF bailout packages",
                "Banking Union creation",
            ],
            central_bank_legitimacy_impact="Enhanced in periphery, challenged in Germany",
            political_backlash=True,
            regulatory_reform_enacted=True,  # Banking Union, ESM
        )
        self.crises["eurozone_2010"] = eurozone_crisis
    
    def add_crisis(self, crisis: FinancialCrisis):
        """Add crisis to database"""
        self.crises[crisis.crisis_id] = crisis
        self.logger.info(f"Added crisis: {crisis.name}")
    
    def add_bailout(self, bailout: BailoutAnalysis):
        """Add bailout to database"""
        self.bailouts[bailout.bailout_id] = bailout
        self.logger.info(f"Added bailout: {bailout.institution_bailed_out}")
    
    def analyze_crisis(self, crisis_id: str) -> Dict[str, Any]:
        """Comprehensive crisis analysis"""
        if crisis_id not in self.crises:
            return {"error": f"Crisis '{crisis_id}' not found"}
        
        crisis = self.crises[crisis_id]
        
        # Calculate duration
        duration_days = 0
        if crisis.end_date:
            duration_days = (crisis.end_date - crisis.start_date).days
        
        acute_duration = 0
        if crisis.acute_phase_start and crisis.stabilization_date:
            acute_duration = (crisis.stabilization_date - crisis.acute_phase_start).days
        
        return {
            "crisis_name": crisis.name,
            "type": crisis.crisis_type.value,
            "scope": "Global" if crisis.global_crisis else "Regional",
            
            "timeline": {
                "start": crisis.start_date,
                "acute_phase": crisis.acute_phase_start,
                "stabilization": crisis.stabilization_date,
                "end": crisis.end_date,
                "total_duration_days": duration_days,
                "acute_phase_days": acute_duration,
            },
            
            "geography": {
                "epicenter": crisis.epicenter_country,
                "affected_countries": crisis.affected_countries,
            },
            
            "causes": {
                "trigger_event": crisis.trigger_event,
                "underlying_causes": crisis.underlying_causes,
            },
            
            "institutional_damage": {
                "failed_institutions": crisis.failed_institutions,
                "failed_count": len(crisis.failed_institutions),
                "bailed_out_institutions": crisis.bailed_out_institutions,
                "bailout_count": len(crisis.bailed_out_institutions),
            },
            
            "economic_impact": {
                "gdp_contraction_pct": crisis.gdp_contraction_pct,
                "unemployment_increase_pct": crisis.unemployment_increase_pct,
                "asset_value_loss_bn": crisis.asset_value_loss_bn,
                "credit_contraction_pct": crisis.credit_contraction_pct,
            },
            
            "policy_response": {
                "interventions": crisis.interventions,
                "total_bailout_bn": crisis.total_bailout_cost_bn,
                "fiscal_stimulus_bn": crisis.fiscal_stimulus_bn,
            },
            
            "institutional_dynamics": {
                "central_bank_legitimacy": crisis.central_bank_legitimacy_impact,
                "political_backlash": crisis.political_backlash,
                "regulatory_reform": crisis.regulatory_reform_enacted,
            }
        }
    
    def analyze_bailout(self, bailout_id: str) -> Dict[str, Any]:
        """Detailed bailout forensics"""
        if bailout_id not in self.bailouts:
            return {"error": f"Bailout '{bailout_id}' not found"}
        
        bailout = self.bailouts[bailout_id]
        
        return {
            "institution": bailout.institution_bailed_out,
            "crisis_context": bailout.crisis_context,
            
            "timeline": {
                "distress": bailout.distress_date,
                "intervention": bailout.intervention_date,
                "resolution": bailout.resolution_date,
                "response_time_hours": (bailout.intervention_date - bailout.distress_date).total_seconds() / 3600,
            },
            
            "bailout_structure": {
                "mechanism": bailout.mechanism.value,
                "direct_capital_bn": bailout.direct_capital_injection_bn,
                "loan_guarantee_bn": bailout.loan_guarantee_bn,
                "asset_purchase_bn": bailout.asset_purchase_bn,
                "total_support_bn": bailout.total_support_bn,
            },
            
            "institution_profile": {
                "assets_bn": bailout.institution_assets_bn,
                "employees": bailout.institution_employees,
                "systemically_important": bailout.systemically_important,
                "politically_connected": bailout.politically_connected,
            },
            
            "justification": {
                "official_rationale": bailout.official_rationale,
                "systemic_risk": bailout.systemic_risk_assessment,
                "alternatives_considered": bailout.alternative_options_considered,
                "justification_score": bailout.bailout_justification_score(),
            },
            
            "outcomes": {
                "institution_survived": bailout.institution_survived,
                "taxpayer_recovery_pct": bailout.taxpayer_recovery_pct,
                "moral_hazard": bailout.moral_hazard_assessment(),
            },
            
            "controversy": {
                "public_opposition": bailout.public_opposition_score,
                "legal_challenges": bailout.legal_challenges,
                "political_cost": bailout.political_cost,
            }
        }
    
    def compare_crises(self, crisis1_id: str, crisis2_id: str) -> Dict[str, Any]:
        """Compare two financial crises"""
        if crisis1_id not in self.crises or crisis2_id not in self.crises:
            return {"error": "One or both crises not found"}
        
        c1 = self.crises[crisis1_id]
        c2 = self.crises[crisis2_id]
        
        return {
            "comparison": f"{c1.name} vs {c2.name}",
            
            "scope": {
                c1.name: "Global" if c1.global_crisis else "Regional",
                c2.name: "Global" if c2.global_crisis else "Regional",
            },
            
            "economic_damage": {
                f"{c1.name} GDP loss": c1.gdp_contraction_pct,
                f"{c2.name} GDP loss": c2.gdp_contraction_pct,
                f"{c1.name} unemployment": c1.unemployment_increase_pct,
                f"{c2.name} unemployment": c2.unemployment_increase_pct,
            },
            
            "institutional_failures": {
                c1.name: len(c1.failed_institutions),
                c2.name: len(c2.failed_institutions),
            },
            
            "bailout_scale": {
                c1.name: c1.total_bailout_cost_bn,
                c2.name: c2.total_bailout_cost_bn,
            },
            
            "political_impact": {
                f"{c1.name} backlash": c1.political_backlash,
                f"{c2.name} backlash": c2.political_backlash,
                f"{c1.name} reform": c1.regulatory_reform_enacted,
                f"{c2.name} reform": c2.regulatory_reform_enacted,
            }
        }


# Demonstration
if __name__ == "__main__":
    analyzer = CrisisForensicAnalyzer()
    
    print("=" * 80)
    print("CRISIS FORENSICS ANALYZER")
    print("Based on Wansleben L. 'The Rise of Central Banks' (2023)")
    print("=" * 80)
    
    # Analyze 2008 crisis
    print("\n" + "=" * 80)
    print("2008 FINANCIAL CRISIS ANALYSIS")
    print("=" * 80)
    analysis = analyzer.analyze_crisis("2008_gfc")
    for key, value in analysis.items():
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
    
    # AIG bailout analysis
    print("\n" + "=" * 80)
    print("AIG BAILOUT FORENSICS")
    print("=" * 80)
    bailout_analysis = analyzer.analyze_bailout("aig_2008")
    for key, value in bailout_analysis.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                if isinstance(v, list):
                    print(f"  {k}:")
                    for item in v:
                        print(f"    - {item}")
                else:
                    print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")
    
    # Compare crises
    print("\n" + "=" * 80)
    print("CRISIS COMPARISON: 2008 GFC vs Eurozone Crisis")
    print("=" * 80)
    comparison = analyzer.compare_crises("2008_gfc", "eurozone_2010")
    for key, value in comparison.items():
        if isinstance(value, dict):
            print(f"\n{key.upper()}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key}: {value}")
