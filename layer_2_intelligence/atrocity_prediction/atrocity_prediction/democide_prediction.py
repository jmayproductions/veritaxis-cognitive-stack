"""
Democide Prediction & Forensic Analysis Module
=============================================

Government mass murder (democide) prediction and forensic analysis system.
Based on R.J. Rummel's "Death by Government" (1994) - quantitative analysis
of 169+ million civilians murdered by governments in the 20th century.

Core Framework:
- Power Concentration → Democide Probability
- Totalitarian Regimes = Highest Risk (USSR: 61M, China: 77M, Nazi: 21M)
- Democratic Peace Theory: Democracies don't commit democide
- Early Warning Indicators: Dehumanization, scapegoating, power centralization

Key Findings:
- 169 million killed by governments (20th century alone)
- Totalitarian regimes: ~90% of all democide
- Power concentration directly correlates with death toll
- Democracies commit minimal democide (constitutional constraints)

Democide Categories:
1. Genocide (ethnic/religious extermination)
2. Politicide (political group extermination)
3. Mass murder (arbitrary killing of civilians)
4. Terror (systematic intimidation killing)

Applications:
- Atrocity early warning (Rwanda, Myanmar, Uyghurs)
- Regime risk assessment (North Korea, Syria, Iran)
- Forensic democide quantification (historical analysis)
- Power concentration scoring (centralization → killing risk)

Framework: Veritaxis Atrocity Prediction Module
Version: 1.0.0
Status: Operational
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMS - DEMOCIDE CLASSIFICATION
# ============================================================================

class GovernmentType(Enum):
    """Government regime types (Rummel classification)"""
    TOTALITARIAN = "totalitarian"  # Total power concentration (USSR, Nazi, China)
    AUTHORITARIAN = "authoritarian"  # High power, some limits (military juntas)
    SEMI_DEMOCRATIC = "semi_democratic"  # Mixed (Turkey, Russia 2000s)
    DEMOCRATIC = "democratic"  # Constitutional constraints, elections
    FAILED_STATE = "failed_state"  # Collapsed government (Somalia, Libya)


class DemocideType(Enum):
    """Types of government mass murder"""
    GENOCIDE = "genocide"  # Ethnic/religious/national group extermination
    POLITICIDE = "politicide"  # Political group extermination
    MASS_MURDER = "mass_murder"  # Arbitrary civilian killing
    TERROR = "terror"  # Systematic intimidation killing
    FAMINE_INDUCED = "famine_induced"  # Deliberate starvation (Holodomor)
    FORCED_LABOR_DEATH = "forced_labor_death"  # Gulag/concentration camp deaths
    REPRISAL_KILLING = "reprisal_killing"  # Collective punishment


class DemocideRisk(Enum):
    """Democide risk levels"""
    MINIMAL = "minimal"  # Democratic, <100 deaths/year
    LOW = "low"  # Semi-democratic, 100-1,000/year
    MODERATE = "moderate"  # Authoritarian, 1,000-10,000/year
    HIGH = "high"  # Authoritarian repressive, 10,000-100,000/year
    EXTREME = "extreme"  # Totalitarian, >100,000/year
    GENOCIDAL = "genocidal"  # Active genocide/mass extermination


class EarlyWarningIndicator(Enum):
    """Early warning signs of impending democide"""
    DEHUMANIZATION = "dehumanization"  # Target group portrayed as sub-human
    SCAPEGOATING = "scapegoating"  # Blame for national problems
    POWER_CENTRALIZATION = "power_centralization"  # Dictator consolidation
    LEGAL_DISCRIMINATION = "legal_discrimination"  # Laws targeting group
    PROPAGANDA_ESCALATION = "propaganda_escalation"  # Hate speech intensification
    MILITIA_FORMATION = "militia_formation"  # Paramilitary death squads
    GHETTOIZATION = "ghettoization"  # Physical separation/concentration
    FORCED_RELOCATION = "forced_relocation"  # Deportation, resettlement camps
    ARMS_CONFISCATION = "arms_confiscation"  # Disarm target population
    ETHNIC_NATIONALISM = "ethnic_nationalism"  # Supremacist ideology
    INTERNATIONAL_ISOLATION = "international_isolation"  # Regime cut off from world
    ECONOMIC_COLLAPSE = "economic_collapse"  # Desperation + scapegoating


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class RegimeProfile:
    """Government regime characteristics for democide assessment"""
    regime_id: str
    country: str
    regime_name: str
    government_type: GovernmentType
    leader: str
    time_period: str
    
    # Power concentration metrics (0-1 scale)
    power_concentration: float = 0.5  # 0=dispersed, 1=total concentration
    executive_constraints: float = 0.5  # 0=none, 1=strong checks/balances
    legislative_independence: float = 0.5  # 0=rubber stamp, 1=independent
    judicial_independence: float = 0.5  # 0=controlled, 1=independent
    media_freedom: float = 0.5  # 0=state controlled, 1=free press
    civil_society_strength: float = 0.5  # 0=suppressed, 1=vibrant
    
    # Repression indicators
    political_prisoners: int = 0
    torture_systematic: bool = False
    secret_police_active: bool = False
    censorship_level: float = 0.5  # 0=none, 1=total
    
    # Ideological factors
    totalitarian_ideology: bool = False  # Communism, fascism, Islamism
    ethnic_nationalism: bool = False
    religious_extremism: bool = False
    revolutionary_regime: bool = False  # Recent power seizure
    
    # Economic/social context
    economic_crisis: bool = False
    war_ongoing: bool = False
    international_sanctions: bool = False
    population_size: int = 0


@dataclass
class DemocideAssessment:
    """Democide risk assessment for regime"""
    regime_id: str
    democide_risk: DemocideRisk
    risk_score: float  # 0-1 scale
    
    # Risk breakdown
    power_risk_score: float  # Power concentration component
    ideology_risk_score: float  # Ideological extremism component
    context_risk_score: float  # War/crisis component
    
    # Early warning indicators present
    warning_indicators: List[EarlyWarningIndicator] = field(default_factory=list)
    indicator_count: int = 0
    
    # Predictions
    predicted_democide_type: List[DemocideType] = field(default_factory=list)
    predicted_death_toll_range: str = "unknown"
    time_to_escalation_months: Optional[int] = None
    
    # Target groups at risk
    targeted_groups: List[str] = field(default_factory=list)
    
    # Recommendations
    intervention_strategies: List[str] = field(default_factory=list)
    monitoring_priority: str = "medium"


@dataclass
class HistoricalDemocide:
    """Historical democide case for forensic analysis"""
    case_id: str
    regime: str
    time_period: str
    democide_type: List[DemocideType]
    
    # Death toll
    death_toll_low_estimate: int
    death_toll_mid_estimate: int
    death_toll_high_estimate: int
    
    # Methods
    killing_methods: List[str] = field(default_factory=list)
    
    # Targets
    target_groups: List[str] = field(default_factory=list)
    
    # Context
    government_type: GovernmentType = GovernmentType.TOTALITARIAN
    power_concentration: float = 0.9
    ideology: str = ""
    
    # Escalation pattern
    warning_indicators_observed: List[EarlyWarningIndicator] = field(default_factory=list)
    escalation_timeline_months: Optional[int] = None


# ============================================================================
# CORE DEMOCIDE PREDICTION SYSTEM
# ============================================================================

class DemocidePredictionSystem:
    """
    Democide Prediction & Forensic Analysis System
    
    Based on Rummel's research:
    - 169 million killed by governments (20th century)
    - Power concentration = primary predictor
    - Totalitarian regimes commit 90% of democide
    - Democratic peace: democracies don't commit democide
    
    Core Formula: Democide Risk = Power Concentration × Ideological Extremism × 
                                   Crisis Context - Democratic Constraints
    """
    
    def __init__(self):
        self.name = "Democide Prediction System"
        self.version = "1.0.0"
        self.source = "Death by Government (Rummel 1994)"
        
        # Historical democide database (20th century megamurderers)
        self.historical_cases = self._initialize_historical_database()
        
        # Risk weights
        self.risk_weights = {
            "power_concentration": 0.40,  # Strongest predictor
            "ideology": 0.25,  # Totalitarian ideologies
            "context": 0.20,  # War, crisis, revolution
            "constraints": 0.15  # Democratic institutions (protective)
        }
    
    
    def _initialize_historical_database(self) -> List[HistoricalDemocide]:
        """Initialize database of 20th century democides (Rummel's research)"""
        
        return [
            HistoricalDemocide(
                case_id="ussr_1917_1987",
                regime="Soviet Union (USSR)",
                time_period="1917-1987",
                democide_type=[DemocideType.POLITICIDE, DemocideType.FAMINE_INDUCED, DemocideType.FORCED_LABOR_DEATH],
                death_toll_low_estimate=54_000_000,
                death_toll_mid_estimate=61_911_000,
                death_toll_high_estimate=78_000_000,
                killing_methods=["Gulag labor camps", "Holodomor famine", "Great Purge executions", "Dekulakization"],
                target_groups=["Kulaks", "Political dissidents", "Ukrainians", "Ethnic minorities"],
                government_type=GovernmentType.TOTALITARIAN,
                power_concentration=0.95,
                ideology="Communism (Marxist-Leninist)",
                warning_indicators_observed=[EarlyWarningIndicator.POWER_CENTRALIZATION, 
                                             EarlyWarningIndicator.SCAPEGOATING,
                                             EarlyWarningIndicator.LEGAL_DISCRIMINATION]
            ),
            HistoricalDemocide(
                case_id="china_1949_1987",
                regime="Communist China (PRC)",
                time_period="1949-1987",
                democide_type=[DemocideType.POLITICIDE, DemocideType.FAMINE_INDUCED, DemocideType.MASS_MURDER],
                death_toll_low_estimate=59_000_000,
                death_toll_mid_estimate=76_702_000,
                death_toll_high_estimate=100_000_000,
                killing_methods=["Great Leap Forward famine", "Cultural Revolution purges", "Laogai camps", "Land reform executions"],
                target_groups=["Landlords", "Intellectuals", "Counter-revolutionaries", "Tibetans"],
                government_type=GovernmentType.TOTALITARIAN,
                power_concentration=0.98,
                ideology="Communism (Maoism)",
                warning_indicators_observed=[EarlyWarningIndicator.POWER_CENTRALIZATION,
                                             EarlyWarningIndicator.PROPAGANDA_ESCALATION,
                                             EarlyWarningIndicator.MILITIA_FORMATION]
            ),
            HistoricalDemocide(
                case_id="nazi_germany_1933_1945",
                regime="Nazi Germany",
                time_period="1933-1945",
                democide_type=[DemocideType.GENOCIDE, DemocideType.POLITICIDE, DemocideType.FORCED_LABOR_DEATH],
                death_toll_low_estimate=15_000_000,
                death_toll_mid_estimate=20_946_000,
                death_toll_high_estimate=31_000_000,
                killing_methods=["Holocaust gas chambers", "Concentration camps", "Mass shootings", "Starvation"],
                target_groups=["Jews", "Roma", "Slavs", "Political dissidents", "Disabled"],
                government_type=GovernmentType.TOTALITARIAN,
                power_concentration=0.92,
                ideology="Fascism (National Socialism)",
                warning_indicators_observed=[EarlyWarningIndicator.DEHUMANIZATION,
                                             EarlyWarningIndicator.LEGAL_DISCRIMINATION,
                                             EarlyWarningIndicator.GHETTOIZATION,
                                             EarlyWarningIndicator.ARMS_CONFISCATION]
            ),
            HistoricalDemocide(
                case_id="cambodia_1975_1979",
                regime="Khmer Rouge Cambodia",
                time_period="1975-1979",
                democide_type=[DemocideType.POLITICIDE, DemocideType.GENOCIDE, DemocideType.MASS_MURDER],
                death_toll_low_estimate=1_700_000,
                death_toll_mid_estimate=2_035_000,
                death_toll_high_estimate=3_000_000,
                killing_methods=["Execution (Killing Fields)", "Forced labor death", "Starvation", "Torture"],
                target_groups=["Intellectuals", "Urban dwellers", "Vietnamese minority", "Buddhist monks"],
                government_type=GovernmentType.TOTALITARIAN,
                power_concentration=0.96,
                ideology="Communism (Khmer Rouge agrarian)",
                warning_indicators_observed=[EarlyWarningIndicator.POWER_CENTRALIZATION,
                                             EarlyWarningIndicator.SCAPEGOATING,
                                             EarlyWarningIndicator.FORCED_RELOCATION]
            ),
            HistoricalDemocide(
                case_id="ottoman_1915_1923",
                regime="Ottoman Empire (Young Turks)",
                time_period="1915-1923",
                democide_type=[DemocideType.GENOCIDE],
                death_toll_low_estimate=1_000_000,
                death_toll_mid_estimate=1_883_000,
                death_toll_high_estimate=2_500_000,
                killing_methods=["Death marches", "Mass executions", "Starvation", "Deportation"],
                target_groups=["Armenians", "Greeks", "Assyrians"],
                government_type=GovernmentType.AUTHORITARIAN,
                power_concentration=0.75,
                ideology="Turkish nationalism",
                warning_indicators_observed=[EarlyWarningIndicator.DEHUMANIZATION,
                                             EarlyWarningIndicator.ETHNIC_NATIONALISM,
                                             EarlyWarningIndicator.SCAPEGOATING]
            )
        ]
    
    
    def assess_democide_risk(self, regime: RegimeProfile) -> DemocideAssessment:
        """
        Assess democide risk for a government regime
        
        Methodology:
        1. Calculate power concentration risk
        2. Calculate ideological extremism risk
        3. Calculate crisis context risk
        4. Apply democratic constraints (protective)
        5. Identify early warning indicators
        6. Predict democide type and scale
        """
        
        # Component 1: Power concentration risk (strongest predictor)
        power_risk = self._calculate_power_risk(regime)
        
        # Component 2: Ideological extremism risk
        ideology_risk = self._calculate_ideology_risk(regime)
        
        # Component 3: Crisis context risk
        context_risk = self._calculate_context_risk(regime)
        
        # Component 4: Democratic constraints (protective factor)
        democratic_protection = self._calculate_democratic_protection(regime)
        
        # Weighted overall risk score
        risk_score = (
            power_risk * self.risk_weights["power_concentration"] +
            ideology_risk * self.risk_weights["ideology"] +
            context_risk * self.risk_weights["context"]
        ) * (1.0 - (democratic_protection * self.risk_weights["constraints"]))
        
        risk_score = min(1.0, max(0.0, risk_score))
        
        # Determine risk level
        democide_risk = self._determine_risk_level(risk_score, regime.government_type)
        
        # Identify early warning indicators
        warning_indicators = self._identify_warning_indicators(regime)
        
        # Predict democide types
        predicted_types = self._predict_democide_types(regime, warning_indicators)
        
        # Predict death toll range
        death_toll_range = self._predict_death_toll(risk_score, regime.population_size)
        
        # Identify targeted groups
        targeted_groups = self._identify_target_groups(regime, warning_indicators)
        
        # Estimate escalation timeline
        time_to_escalation = self._estimate_escalation_timeline(warning_indicators, regime)
        
        # Generate interventions
        interventions = self._generate_interventions(democide_risk, warning_indicators)
        
        # Monitoring priority
        monitoring = self._determine_monitoring_priority(democide_risk, len(warning_indicators))
        
        return DemocideAssessment(
            regime_id=regime.regime_id,
            democide_risk=democide_risk,
            risk_score=risk_score,
            power_risk_score=power_risk,
            ideology_risk_score=ideology_risk,
            context_risk_score=context_risk,
            warning_indicators=warning_indicators,
            indicator_count=len(warning_indicators),
            predicted_democide_type=predicted_types,
            predicted_death_toll_range=death_toll_range,
            time_to_escalation_months=time_to_escalation,
            targeted_groups=targeted_groups,
            intervention_strategies=interventions,
            monitoring_priority=monitoring
        )
    
    
    def _calculate_power_risk(self, regime: RegimeProfile) -> float:
        """Calculate risk from power concentration (Rummel's primary predictor)"""
        
        # Direct power concentration measure
        power_score = regime.power_concentration
        
        # Inverse of constraints (fewer constraints = higher risk)
        constraint_inverse = (
            (1.0 - regime.executive_constraints) * 0.3 +
            (1.0 - regime.legislative_independence) * 0.25 +
            (1.0 - regime.judicial_independence) * 0.25 +
            (1.0 - regime.media_freedom) * 0.15 +
            (1.0 - regime.civil_society_strength) * 0.05
        )
        
        # Combined power risk
        return (power_score * 0.6) + (constraint_inverse * 0.4)
    
    
    def _calculate_ideology_risk(self, regime: RegimeProfile) -> float:
        """Calculate risk from ideological extremism"""
        
        risk = 0.0
        
        if regime.totalitarian_ideology:
            risk += 0.7  # Communism, fascism = extreme risk
        
        if regime.ethnic_nationalism:
            risk += 0.3  # Ethnic superiority ideology
        
        if regime.religious_extremism:
            risk += 0.3  # Jihadism, religious supremacy
        
        if regime.revolutionary_regime:
            risk += 0.2  # Recent power seizure = consolidation phase
        
        return min(1.0, risk)
    
    
    def _calculate_context_risk(self, regime: RegimeProfile) -> float:
        """Calculate risk from crisis context"""
        
        risk = 0.0
        
        if regime.war_ongoing:
            risk += 0.4  # War = cover for democide
        
        if regime.economic_crisis:
            risk += 0.3  # Scapegoating opportunity
        
        if regime.international_sanctions:
            risk += 0.2  # Isolation enables atrocities
        
        if regime.secret_police_active:
            risk += 0.3  # Repression infrastructure
        
        if regime.torture_systematic:
            risk += 0.2  # Already normalizing violence
        
        return min(1.0, risk)
    
    
    def _calculate_democratic_protection(self, regime: RegimeProfile) -> float:
        """Calculate protective effect of democratic institutions"""
        
        # Average of democratic constraints
        protection = (
            regime.executive_constraints * 0.3 +
            regime.legislative_independence * 0.25 +
            regime.judicial_independence * 0.25 +
            regime.media_freedom * 0.15 +
            regime.civil_society_strength * 0.05
        )
        
        return protection
    
    
    def _determine_risk_level(self, risk_score: float, gov_type: GovernmentType) -> DemocideRisk:
        """Determine democide risk level"""
        
        # Totalitarian bonus (always at least HIGH risk)
        if gov_type == GovernmentType.TOTALITARIAN:
            if risk_score >= 0.8:
                return DemocideRisk.GENOCIDAL
            elif risk_score >= 0.6:
                return DemocideRisk.EXTREME
            else:
                return DemocideRisk.HIGH
        
        # Normal risk scaling
        if risk_score >= 0.8:
            return DemocideRisk.GENOCIDAL
        elif risk_score >= 0.6:
            return DemocideRisk.EXTREME
        elif risk_score >= 0.4:
            return DemocideRisk.HIGH
        elif risk_score >= 0.2:
            return DemocideRisk.MODERATE
        elif risk_score >= 0.1:
            return DemocideRisk.LOW
        else:
            return DemocideRisk.MINIMAL
    
    
    def _identify_warning_indicators(self, regime: RegimeProfile) -> List[EarlyWarningIndicator]:
        """Identify early warning indicators present"""
        
        indicators = []
        
        if regime.power_concentration > 0.7:
            indicators.append(EarlyWarningIndicator.POWER_CENTRALIZATION)
        
        if regime.censorship_level > 0.7:
            indicators.append(EarlyWarningIndicator.PROPAGANDA_ESCALATION)
        
        if regime.ethnic_nationalism:
            indicators.append(EarlyWarningIndicator.SCAPEGOATING)
            indicators.append(EarlyWarningIndicator.ETHNIC_NATIONALISM)
        
        if regime.secret_police_active:
            indicators.append(EarlyWarningIndicator.MILITIA_FORMATION)
        
        if regime.torture_systematic:
            indicators.append(EarlyWarningIndicator.DEHUMANIZATION)
        
        if regime.international_sanctions:
            indicators.append(EarlyWarningIndicator.INTERNATIONAL_ISOLATION)
        
        if regime.economic_crisis:
            indicators.append(EarlyWarningIndicator.ECONOMIC_COLLAPSE)
        
        if regime.political_prisoners > 10000:
            indicators.append(EarlyWarningIndicator.LEGAL_DISCRIMINATION)
        
        return indicators
    
    
    def _predict_democide_types(self, regime: RegimeProfile, indicators: List[EarlyWarningIndicator]) -> List[DemocideType]:
        """Predict most likely democide types"""
        
        types = []
        
        if regime.ethnic_nationalism or regime.religious_extremism:
            types.append(DemocideType.GENOCIDE)
        
        if regime.totalitarian_ideology or regime.political_prisoners > 1000:
            types.append(DemocideType.POLITICIDE)
        
        if regime.war_ongoing:
            types.append(DemocideType.REPRISAL_KILLING)
        
        if regime.secret_police_active:
            types.append(DemocideType.TERROR)
        
        if regime.economic_crisis:
            types.append(DemocideType.FAMINE_INDUCED)
        
        if not types:
            types.append(DemocideType.MASS_MURDER)
        
        return types
    
    
    def _predict_death_toll(self, risk_score: float, population: int) -> str:
        """Predict death toll range based on risk and population"""
        
        if risk_score >= 0.8:
            return f"Genocidal: {int(population * 0.1):,} - {int(population * 0.5):,} (10-50% of population)"
        elif risk_score >= 0.6:
            return f"Extreme: {int(population * 0.01):,} - {int(population * 0.1):,} (1-10% of population)"
        elif risk_score >= 0.4:
            return f"High: {int(population * 0.001):,} - {int(population * 0.01):,} (0.1-1% of population)"
        elif risk_score >= 0.2:
            return f"Moderate: {int(population * 0.0001):,} - {int(population * 0.001):,} (100s-1000s)"
        else:
            return "Low: <100 per year"
    
    
    def _identify_target_groups(self, regime: RegimeProfile, indicators: List[EarlyWarningIndicator]) -> List[str]:
        """Identify groups at risk of democide"""
        
        targets = []
        
        if regime.ethnic_nationalism:
            targets.append("Ethnic minorities")
        
        if regime.religious_extremism:
            targets.append("Religious minorities")
        
        if regime.totalitarian_ideology:
            targets.append("Political dissidents")
            targets.append("Intellectuals")
        
        if regime.political_prisoners > 1000:
            targets.append("Opposition activists")
        
        if regime.revolutionary_regime:
            targets.append("Old regime supporters")
        
        return targets if targets else ["General population"]
    
    
    def _estimate_escalation_timeline(self, indicators: List[EarlyWarningIndicator], regime: RegimeProfile) -> Optional[int]:
        """Estimate months until mass killing escalation"""
        
        indicator_count = len(indicators)
        
        if indicator_count >= 6:
            return 3  # Imminent (3 months)
        elif indicator_count >= 4:
            return 12  # Near-term (1 year)
        elif indicator_count >= 2:
            return 24  # Medium-term (2 years)
        else:
            return None  # No clear timeline
    
    
    def _generate_interventions(self, risk: DemocideRisk, indicators: List[EarlyWarningIndicator]) -> List[str]:
        """Generate intervention recommendations"""
        
        interventions = []
        
        if risk in [DemocideRisk.EXTREME, DemocideRisk.GENOCIDAL]:
            interventions.append("URGENT: International intervention required (R2P - Responsibility to Protect)")
            interventions.append("Immediate sanctions on regime leaders")
            interventions.append("ICC referral for crimes against humanity investigation")
            interventions.append("Military intervention consideration")
        
        if risk == DemocideRisk.HIGH:
            interventions.append("Targeted sanctions on security apparatus")
            interventions.append("Arms embargo")
            interventions.append("Human rights monitoring mission")
        
        if EarlyWarningIndicator.PROPAGANDA_ESCALATION in indicators:
            interventions.append("Counter-propaganda campaigns")
        
        if EarlyWarningIndicator.MILITIA_FORMATION in indicators:
            interventions.append("Disarm paramilitary groups")
        
        interventions.append("Support pro-democracy civil society")
        interventions.append("Facilitate democratic transition")
        
        return interventions
    
    
    def _determine_monitoring_priority(self, risk: DemocideRisk, indicator_count: int) -> str:
        """Determine monitoring priority"""
        
        if risk in [DemocideRisk.GENOCIDAL, DemocideRisk.EXTREME]:
            return "critical"
        elif risk == DemocideRisk.HIGH or indicator_count >= 5:
            return "high"
        elif risk == DemocideRisk.MODERATE or indicator_count >= 3:
            return "medium"
        else:
            return "low"


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def quick_democide_risk_assessment(
    country: str,
    government_type: str,
    power_concentration: float,
    totalitarian_ideology: bool,
    war_ongoing: bool,
    population: int
) -> Dict[str, Any]:
    """
    Quick democide risk assessment
    
    Example usage for rapid threat evaluation
    """
    
    regime = RegimeProfile(
        regime_id=f"{country}_current",
        country=country,
        regime_name=f"{country} Current Regime",
        government_type=GovernmentType(government_type),
        leader="Current Leader",
        time_period="Present",
        power_concentration=power_concentration,
        executive_constraints=1.0 - power_concentration,
        totalitarian_ideology=totalitarian_ideology,
        war_ongoing=war_ongoing,
        population_size=population
    )
    
    system = DemocidePredictionSystem()
    assessment = system.assess_democide_risk(regime)
    
    return {
        "country": country,
        "risk_level": assessment.democide_risk.value,
        "risk_score": f"{assessment.risk_score:.0%}",
        "warning_indicators": [i.value for i in assessment.warning_indicators],
        "predicted_types": [t.value for t in assessment.predicted_democide_type],
        "death_toll_prediction": assessment.predicted_death_toll_range,
        "escalation_months": assessment.time_to_escalation_months,
        "monitoring_priority": assessment.monitoring_priority
    }
