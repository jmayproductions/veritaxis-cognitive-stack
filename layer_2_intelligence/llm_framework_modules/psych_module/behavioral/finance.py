"""
Financial Behavior Analysis.

Models for analyzing financial decision-making, spending patterns,
and wealth psychology based on "The Psychology of Money" frameworks.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import math

from ..core.base import PsychModel, PsychOutput, AnalysisDomain, RiskLevel
from ..core.schemas import BehaviorPattern, BehaviorCategory
from ..core.metrics import calculate_compound_effect


class WealthMindset(Enum):
    """Wealth vs Rich mindset distinction."""
    WEALTH_FOCUSED = "wealth_focused"  # Invisible, freedom-oriented
    RICH_FOCUSED = "rich_focused"  # Visible, status-oriented
    BALANCED = "balanced"


class FinancialBehavior(Enum):
    """Types of financial behaviors."""
    SAVING = "saving"
    SPENDING = "spending"
    INVESTING = "investing"
    DEBT_MANAGEMENT = "debt_management"
    RISK_TAKING = "risk_taking"
    WEALTH_BUILDING = "wealth_building"
    CONSUMPTION = "consumption"


class SpendingDriver(Enum):
    """Psychological drivers of spending."""
    NECESSITY = "necessity"
    STATUS = "status"
    EMOTIONAL = "emotional"
    SOCIAL = "social"
    HEDONIC = "hedonic"
    HABIT = "habit"
    IMPULSE = "impulse"


@dataclass
class FinancialProfile:
    """Psychological financial profile."""
    
    # Core metrics (0-1 scale)
    savings_rate: float = 0.0
    impulse_control: float = 0.5
    delayed_gratification: float = 0.5
    risk_tolerance: float = 0.5
    loss_aversion: float = 0.5  # Higher = more loss averse
    
    # Mindset indicators
    wealth_vs_rich_score: float = 0.5  # Higher = wealth-focused
    lifestyle_inflation_tendency: float = 0.5
    financial_anxiety: float = 0.5
    
    # Behavioral patterns
    primary_spending_drivers: List[SpendingDriver] = field(default_factory=list)
    dominant_biases: List[str] = field(default_factory=list)
    
    # Calculated metrics
    compounding_awareness: float = 0.5
    long_term_orientation: float = 0.5
    
    @property
    def financial_health_score(self) -> float:
        """Calculate overall financial psychological health."""
        positive = [
            self.savings_rate,
            self.impulse_control,
            self.delayed_gratification,
            self.wealth_vs_rich_score,
            self.compounding_awareness,
            self.long_term_orientation,
        ]
        
        negative = [
            self.lifestyle_inflation_tendency,
            self.financial_anxiety,
            1 - self.loss_aversion if self.loss_aversion < 0.3 else 0,  # Too little is bad too
        ]
        
        pos_avg = sum(positive) / len(positive)
        neg_avg = sum(negative) / len(negative)
        
        return (pos_avg * 0.7) + ((1 - neg_avg) * 0.3)


@dataclass
class WealthSchema:
    """
    Wealth vs Rich schema from Psychology of Money.
    
    Wealth = financial assets that haven't been converted to stuff
    Rich = current income that's spent on visible things
    """
    
    name: str
    description: str
    
    # Wealth indicators
    values_freedom: bool = True
    values_optionality: bool = True
    accepts_invisibility: bool = True
    long_term_focused: bool = True
    
    # Rich indicators
    values_display: bool = False
    values_status: bool = False
    needs_validation: bool = False
    short_term_focused: bool = False
    
    @property
    def wealth_score(self) -> float:
        """Calculate wealth-orientation score."""
        wealth_points = sum([
            self.values_freedom,
            self.values_optionality,
            self.accepts_invisibility,
            self.long_term_focused,
        ])
        
        rich_points = sum([
            self.values_display,
            self.values_status,
            self.needs_validation,
            self.short_term_focused,
        ])
        
        return (wealth_points - rich_points + 4) / 8  # Normalize to 0-1


# =============================================================================
# FINANCIAL BIASES (from Psychology of Money)
# =============================================================================

FINANCIAL_BIASES: Dict[str, Dict[str, Any]] = {
    "lifestyle_creep": {
        "name": "Lifestyle Creep",
        "description": "Increasing spending as income rises",
        "symptoms": [
            "upgrading possessions after raises",
            "new income disappears quickly",
            "savings rate stays flat despite income growth",
        ],
        "antidote": "Bank raises before spending them",
        "severity": 0.7,
    },
    "keeping_up_with_joneses": {
        "name": "Keeping Up with the Joneses",
        "description": "Spending based on others' visible consumption",
        "symptoms": [
            "comparing purchases to peers",
            "feeling inadequate about possessions",
            "buying to impress",
        ],
        "antidote": "Remember: you see their spending, not their wealth or stress",
        "severity": 0.8,
    },
    "wealth_invisibility_paradox": {
        "name": "Wealth Invisibility Paradox",
        "description": "Mistaking visible spending for wealth",
        "symptoms": [
            "assuming luxury items = financial security",
            "not valuing invisible wealth",
            "confusing income with wealth",
        ],
        "antidote": "True wealth is what you don't see",
        "severity": 0.6,
    },
    "pessimism_attraction": {
        "name": "Pessimism Attraction",
        "description": "Pessimism sounds smarter than optimism",
        "symptoms": [
            "dismissing positive trends",
            "attracted to doom predictions",
            "selling during downturns",
        ],
        "antidote": "Optimism isn't naivety - it's belief in eventual progress",
        "severity": 0.5,
    },
    "tail_event_blindness": {
        "name": "Tail Event Blindness",
        "description": "Underestimating impact of rare events",
        "symptoms": [
            "no emergency fund",
            "over-concentrated investments",
            "dismissing 'black swans'",
        ],
        "antidote": "The unexpected has more impact than the expected",
        "severity": 0.7,
    },
    "compounding_underestimation": {
        "name": "Compounding Underestimation",
        "description": "Failing to grasp exponential growth",
        "symptoms": [
            "preferring quick wins",
            "impatience with investments",
            "not starting early",
        ],
        "antidote": "Most of compounding gains come at the end",
        "severity": 0.8,
    },
    "time_horizon_mismatch": {
        "name": "Time Horizon Mismatch",
        "description": "Using wrong time frame for decisions",
        "symptoms": [
            "checking portfolio daily",
            "reacting to short-term news",
            "comparing returns to different horizons",
        ],
        "antidote": "Match your behavior to your actual time horizon",
        "severity": 0.6,
    },
    "regret_aversion": {
        "name": "Regret Aversion",
        "description": "Avoiding decisions that might cause regret",
        "symptoms": [
            "paralysis in investment decisions",
            "following the crowd to avoid blame",
            "holding losers too long",
        ],
        "antidote": "Accept that some regret is inevitable",
        "severity": 0.5,
    },
}


class FinancialBehaviorAnalyzer(PsychModel):
    """
    Analyzes financial decision-making psychology.
    
    Based on concepts from "The Psychology of Money" by Morgan Housel.
    """
    
    def __init__(self):
        self.financial_biases = FINANCIAL_BIASES
        self.analysis_history: List[FinancialProfile] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze financial behavior patterns."""
        profile = self.analyze_profile(input_data)
        
        # Convert to behaviors
        behaviors = [
            BehaviorPattern(
                category=BehaviorCategory.FINANCIAL,
                frequency="regular",
                triggers=[d.value for d in profile.primary_spending_drivers],
                emotional_drivers=["status", "security", "freedom"],
            )
        ]
        
        # Detect biases
        biases = self._detect_financial_biases(input_data)
        
        return PsychOutput(
            biases=biases,
            emotions=[],
            behaviors=behaviors,
            identity_markers=[],
            risk_factors=profile.dominant_biases,
            confidence=0.7,
            raw_output=profile.__dict__
        )
    
    def analyze_profile(self, data: Dict[str, Any]) -> FinancialProfile:
        """
        Build comprehensive financial profile.
        
        Args:
            data: Financial behavior data
            
        Returns:
            Complete financial profile
        """
        profile = FinancialProfile(
            savings_rate=data.get("savings_rate", 0.0),
            impulse_control=data.get("impulse_control", 0.5),
            delayed_gratification=data.get("delayed_gratification", 0.5),
            risk_tolerance=data.get("risk_tolerance", 0.5),
            loss_aversion=data.get("loss_aversion", 0.5),
        )
        
        # Analyze spending drivers
        profile.primary_spending_drivers = self._identify_spending_drivers(data)
        
        # Calculate wealth vs rich score
        profile.wealth_vs_rich_score = self._calculate_wealth_score(data)
        
        # Detect dominant biases
        profile.dominant_biases = self._identify_dominant_biases(data)
        
        # Calculate derived metrics
        profile.compounding_awareness = self._assess_compounding_awareness(data)
        profile.long_term_orientation = self._assess_time_orientation(data)
        
        self.analysis_history.append(profile)
        return profile
    
    def _detect_financial_biases(
        self,
        data: Dict[str, Any]
    ) -> List[Any]:
        """Detect financial biases from behavior data."""
        from ..core.schemas import BiasMatch, BiasCategory
        
        detected = []
        
        # Check for lifestyle creep
        if data.get("income_increase", 0) > 0 and data.get("savings_rate_change", 0) <= 0:
            detected.append(BiasMatch(
                name="Lifestyle Creep",
                category=BiasCategory.BEHAVIORAL,
                confidence=0.7,
                evidence=["Income up but savings flat or down"],
                counter_strategy="Automatically save 50% of any raise"
            ))
        
        # Check for status spending
        if data.get("status_spending_ratio", 0) > 0.3:
            detected.append(BiasMatch(
                name="Keeping Up with the Joneses",
                category=BiasCategory.SOCIAL,
                confidence=0.6,
                evidence=["High proportion of status-driven purchases"],
                counter_strategy="Remember: you're comparing to visible spending, not wealth"
            ))
        
        # Check for compounding blind spot
        if not data.get("has_retirement_savings", True) and data.get("age", 30) < 40:
            detected.append(BiasMatch(
                name="Compounding Underestimation",
                category=BiasCategory.BEHAVIORAL,
                confidence=0.8,
                evidence=["No retirement savings despite time advantage"],
                counter_strategy="Most compounding gains come at the end - start now"
            ))
        
        return detected
    
    def _identify_spending_drivers(
        self,
        data: Dict[str, Any]
    ) -> List[SpendingDriver]:
        """Identify primary spending drivers."""
        drivers = []
        
        if data.get("necessity_spending_ratio", 0) > 0.5:
            drivers.append(SpendingDriver.NECESSITY)
        if data.get("status_spending_ratio", 0) > 0.2:
            drivers.append(SpendingDriver.STATUS)
        if data.get("emotional_purchases", False):
            drivers.append(SpendingDriver.EMOTIONAL)
        if data.get("social_spending_ratio", 0) > 0.15:
            drivers.append(SpendingDriver.SOCIAL)
        if data.get("impulse_purchase_frequency", "") in ["high", "very_high"]:
            drivers.append(SpendingDriver.IMPULSE)
        
        return drivers if drivers else [SpendingDriver.HABIT]
    
    def _calculate_wealth_score(self, data: Dict[str, Any]) -> float:
        """Calculate wealth vs rich orientation."""
        wealth_indicators = [
            data.get("values_freedom", 0.5),
            data.get("values_optionality", 0.5),
            data.get("accepts_invisibility", 0.5),
            data.get("long_term_focus", 0.5),
        ]
        
        rich_indicators = [
            data.get("values_display", 0.5),
            data.get("values_status", 0.5),
            data.get("needs_validation", 0.5),
            data.get("short_term_focus", 0.5),
        ]
        
        wealth_avg = sum(wealth_indicators) / len(wealth_indicators)
        rich_avg = sum(rich_indicators) / len(rich_indicators)
        
        return (wealth_avg - rich_avg + 1) / 2
    
    def _identify_dominant_biases(self, data: Dict[str, Any]) -> List[str]:
        """Identify dominant financial biases."""
        biases = []
        
        # Based on behavioral patterns
        if data.get("checks_portfolio_daily", False):
            biases.append("time_horizon_mismatch")
        
        if data.get("sold_in_downturn", False):
            biases.append("pessimism_attraction")
        
        if data.get("no_emergency_fund", False):
            biases.append("tail_event_blindness")
        
        if data.get("follows_crowd_investments", False):
            biases.append("regret_aversion")
        
        return biases
    
    def _assess_compounding_awareness(self, data: Dict[str, Any]) -> float:
        """Assess understanding of compounding."""
        indicators = [
            data.get("started_investing_early", 0.5),
            data.get("reinvests_dividends", 0.5),
            data.get("understands_exponential", 0.5),
            data.get("patient_with_investments", 0.5),
        ]
        
        return sum(indicators) / len(indicators)
    
    def _assess_time_orientation(self, data: Dict[str, Any]) -> float:
        """Assess long-term vs short-term orientation."""
        long_term_indicators = [
            data.get("has_retirement_plan", 0.5),
            data.get("has_financial_goals", 0.5),
            data.get("holds_investments_long", 0.5),
            data.get("delays_gratification", 0.5),
        ]
        
        return sum(long_term_indicators) / len(long_term_indicators)
    
    def calculate_freedom_index(
        self,
        monthly_expenses: float,
        liquid_assets: float,
        passive_income: float = 0
    ) -> Dict[str, Any]:
        """
        Calculate financial freedom metrics.
        
        Args:
            monthly_expenses: Monthly expenses
            liquid_assets: Accessible financial assets
            passive_income: Monthly passive income
            
        Returns:
            Freedom index and runway
        """
        if monthly_expenses <= 0:
            return {"error": "Invalid expenses"}
        
        # Runway (months of expenses covered)
        runway_months = liquid_assets / monthly_expenses
        
        # Expense coverage from passive income
        expense_coverage = passive_income / monthly_expenses if monthly_expenses > 0 else 0
        
        # Freedom index (0-1, where 1 = fully financially free)
        # Based on 25x annual expenses rule
        target_assets = monthly_expenses * 12 * 25
        freedom_index = min(liquid_assets / target_assets, 1.0) if target_assets > 0 else 0
        
        return {
            "runway_months": runway_months,
            "runway_years": runway_months / 12,
            "expense_coverage": expense_coverage,
            "freedom_index": freedom_index,
            "target_assets": target_assets,
            "gap_to_freedom": max(0, target_assets - liquid_assets),
            "interpretation": self._interpret_freedom(freedom_index, runway_months),
        }
    
    def _interpret_freedom(
        self,
        freedom_index: float,
        runway_months: float
    ) -> str:
        """Interpret freedom metrics."""
        if freedom_index >= 1.0:
            return "Financially independent - can sustain indefinitely"
        elif freedom_index >= 0.5:
            return "Strong progress toward independence"
        elif freedom_index >= 0.25:
            return "Building foundation - continue consistent saving"
        elif runway_months >= 6:
            return "Emergency buffer established - focus on growth"
        elif runway_months >= 3:
            return "Basic buffer - prioritize emergency fund"
        else:
            return "Vulnerable - immediate focus on emergency savings"
    
    def project_wealth(
        self,
        current_assets: float,
        monthly_savings: float,
        years: int,
        annual_return: float = 0.07
    ) -> Dict[str, Any]:
        """
        Project future wealth with compounding.
        
        Args:
            current_assets: Starting assets
            monthly_savings: Monthly contributions
            years: Years to project
            annual_return: Expected annual return
            
        Returns:
            Wealth projection
        """
        monthly_return = annual_return / 12
        months = years * 12
        
        # Future value of current assets
        fv_current = current_assets * ((1 + monthly_return) ** months)
        
        # Future value of monthly contributions
        if monthly_return > 0:
            fv_contributions = monthly_savings * (
                ((1 + monthly_return) ** months - 1) / monthly_return
            )
        else:
            fv_contributions = monthly_savings * months
        
        total_future_value = fv_current + fv_contributions
        total_contributions = current_assets + (monthly_savings * months)
        total_growth = total_future_value - total_contributions
        
        return {
            "future_value": total_future_value,
            "total_contributions": total_contributions,
            "total_growth": total_growth,
            "growth_percentage": (total_growth / total_contributions) * 100 if total_contributions > 0 else 0,
            "years": years,
            "breakdown": {
                "from_current_assets": fv_current,
                "from_contributions": fv_contributions,
            }
        }
    
    def analyze_greed_fear_balance(
        self,
        recent_actions: List[str],
        market_sentiment: str = "neutral"
    ) -> Dict[str, Any]:
        """
        Analyze greed-fear balance in financial decisions.
        
        From Housel's framework on the greed-fear-patience triad.
        """
        greed_indicators = ["bought aggressively", "leveraged", "all-in", "fomo"]
        fear_indicators = ["sold", "panic", "moved to cash", "worried"]
        patience_indicators = ["held", "stayed course", "rebalanced", "dollar-cost"]
        
        greed_score = sum(1 for a in recent_actions 
                         for g in greed_indicators if g in a.lower())
        fear_score = sum(1 for a in recent_actions 
                        for f in fear_indicators if f in a.lower())
        patience_score = sum(1 for a in recent_actions 
                            for p in patience_indicators if p in a.lower())
        
        total = greed_score + fear_score + patience_score
        if total == 0:
            total = 1
        
        return {
            "greed_ratio": greed_score / total,
            "fear_ratio": fear_score / total,
            "patience_ratio": patience_score / total,
            "dominant_driver": max(
                [("greed", greed_score), ("fear", fear_score), ("patience", patience_score)],
                key=lambda x: x[1]
            )[0],
            "recommendation": self._recommend_balance(greed_score, fear_score, patience_score),
        }
    
    def _recommend_balance(
        self,
        greed: int,
        fear: int,
        patience: int
    ) -> str:
        """Recommend balance adjustment."""
        if greed > fear and greed > patience:
            return "Consider: Is excitement overriding analysis? Check for FOMO."
        elif fear > greed and fear > patience:
            return "Consider: Are you reacting to short-term noise? Zoom out."
        elif patience > greed and patience > fear:
            return "Good balance: Patience is the key to compounding."
        else:
            return "Mixed signals: Consider writing down your investment thesis."
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on financial behavior examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "financial_behavior_analyzer",
            "history_length": len(self.analysis_history),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.analysis_history = []
