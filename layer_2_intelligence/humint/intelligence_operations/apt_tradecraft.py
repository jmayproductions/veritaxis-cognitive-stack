"""
APT Tradecraft and Economic Espionage Extension
================================================

Extends Module 144 (Counterintelligence) with Chinese APT group tradecraft
patterns and economic espionage indicators from "The Chinese Information War".

Research Foundation:
- APT1 (PLA Unit 61398): Shanghai-based, healthcare/tech targeting
- APT3: Chinese government-linked espionage
- APT28 (Fancy Bear): Russian GRU military intelligence
- APT29 (Cozy Bear): Russian FSB, "over a year" undetected
- Economic espionage: $342.6B trade deficit context, IP theft patterns

Extension to Module 144 - Counterintelligence
Version: 1.0.1
Status: OPERATIONAL - APT Tradecraft Detection

New Detection Rules:
- R90: APT Group TTPs Profiling (persistence, patience, targeting)
- R91: Economic Espionage Indicators (IP theft, certification abuse)
- R92: HUMINT Recruitment Patterns (academic, think tank, EB-5 visa)
- R93: Multi-Year Campaign Detection (state-level patience)
- R94: Attribution Correlation (APT groups + economic motives)

Integration: Cross-links with Module 146 (Cyber Attribution domain)
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum


class APTGroup(Enum):
    """Known APT groups with state sponsorship."""
    APT1 = "apt1"  # PLA Unit 61398 (China)
    APT3 = "apt3"  # Chinese government
    APT28 = "apt28"  # Fancy Bear (Russia GRU)
    APT29 = "apt29"  # Cozy Bear (Russia FSB)
    UNKNOWN = "unknown"


class EspionageTarget(Enum):
    """Target categories for espionage."""
    HEALTHCARE = "healthcare"  # China priority
    TECHNOLOGY = "technology"  # China priority
    DEFENSE = "defense"  # Both China/Russia
    POLITICAL = "political"  # Russia priority
    ENERGY = "energy"
    FINANCE = "finance"
    CRITICAL_INFRASTRUCTURE = "critical_infrastructure"


@dataclass
class APTTradecraft:
    """APT group tradecraft indicators."""
    group: APTGroup
    dwell_time_months: int  # "Over a year" = state actor
    stealth_level: float  # 0-100 (100 = undetected for years)
    target_sectors: List[EspionageTarget]
    patience_indicators: List[str]  # Non-commercial behavior
    resource_commitment: float  # 0-100 (state-level resources)
    research_note: str = "APT29: 'Inside network for over a year'"


@dataclass
class EconomicEspionage:
    """Economic espionage indicators."""
    ip_theft_evidence: bool
    certification_abuse: bool  # "Knockoffs before formal production"
    time_to_market_anomaly: float  # 0-100 (competitor too fast)
    trade_secret_access: bool
    forced_transfer_context: bool  # Joint venture IP demands
    state_benefit: float  # 0-100 (benefits state vs company)
    research_note: str = "$342.6B trade deficit, systematic IP theft"


@dataclass
class HUMINTRecruitment:
    """HUMINT recruitment pattern indicators."""
    academic_partnerships: int  # University collaborations
    think_tank_influence: int  # Policy research funding
    eb5_visa_pattern: bool  # 9,128 of 10,000 Chinese
    talent_programs: List[str]  # "Thousand Talents" etc
    dual_affiliation: bool  # Chinese + US institutions
    technology_transfer: bool
    research_note: str = "EB-5: 9,128 of 10,000 applicants Chinese"


@dataclass
class MultiYearCampaign:
    """Multi-year espionage campaign indicators."""
    campaign_duration_months: int
    infrastructure_persistence: bool
    gradual_escalation: bool  # "Lowered a little each day"
    long_term_positioning: bool
    non_profit_motive: float  # 0-100 (defies business logic)
    state_patience_level: float  # 0-100
    research_note: str = "Only states sustain multi-year non-profitable ops"


class APTTradeAnalyzer:
    """
    R90: APT Group TTPs Profiling
    
    Identifies advanced persistent threat group tradecraft patterns.
    
    Research: APT1, APT3, APT28, APT29 documented operations
    Pattern: "Among the most capable groups that we track"
    """
    
    def analyze(self, tradecraft: APTTradecraft) -> float:
        """
        Calculate APT Tradecraft Score (ATS): 0-100
        
        Args:
            tradecraft: APT group indicators
            
        Returns:
            ATS score (0-100)
        """
        # Dwell time: "Over a year" = 100
        dwell_score = min(100.0, (tradecraft.dwell_time_months / 18) * 100)
        
        # Stealth level
        stealth = tradecraft.stealth_level
        
        # Target sector correlation with known APT priorities
        target_score = len(tradecraft.target_sectors) * 20
        target_score = min(100.0, target_score)
        
        # Patience indicators (non-commercial)
        patience = min(100.0, len(tradecraft.patience_indicators) * 25)
        
        # State resource commitment
        resources = tradecraft.resource_commitment
        
        ats = (
            dwell_score * 0.25 +
            stealth * 0.20 +
            target_score * 0.20 +
            patience * 0.15 +
            resources * 0.20
        )
        
        return round(ats, 2)


class EconomicEspionageAnalyzer:
    """
    R91: Economic Espionage Indicators
    
    Detects systematic IP theft and economic espionage patterns.
    
    Research: $342.6B trade deficit, "knockoffs before production"
    Pattern: "Steal technology, counterfeit goods, manipulate business"
    """
    
    def analyze(self, espionage: EconomicEspionage) -> float:
        """
        Calculate Economic Espionage Score (EES): 0-100
        
        Args:
            espionage: Economic espionage indicators
            
        Returns:
            EES score (0-100)
        """
        # IP theft evidence
        ip_score = 100.0 if espionage.ip_theft_evidence else 20.0
        
        # Certification abuse: "Knockoffs show up before formal production"
        cert_score = 90.0 if espionage.certification_abuse else 30.0
        
        # Time-to-market anomaly
        market_anomaly = espionage.time_to_market_anomaly
        
        # Trade secret access
        secret_score = 80.0 if espionage.trade_secret_access else 25.0
        
        # Forced transfer (GE $2B pattern)
        transfer_score = 85.0 if espionage.forced_transfer_context else 35.0
        
        # State benefit vs company benefit
        state_benefit = espionage.state_benefit
        
        ees = (
            ip_score * 0.20 +
            cert_score * 0.15 +
            market_anomaly * 0.15 +
            secret_score * 0.15 +
            transfer_score * 0.15 +
            state_benefit * 0.20
        )
        
        return round(ees, 2)


class HUMINTRecruitmentAnalyzer:
    """
    R92: HUMINT Recruitment Patterns
    
    Identifies intelligence recruitment through academic, think tank,
    and visa program channels.
    
    Research: EB-5 visa - 9,128 of 10,000 applicants Chinese
    Pattern: Academic partnerships, talent programs, dual affiliation
    """
    
    def analyze(self, recruitment: HUMINTRecruitment) -> float:
        """
        Calculate HUMINT Recruitment Score (HRS): 0-100
        
        Args:
            recruitment: HUMINT recruitment indicators
            
        Returns:
            HRS score (0-100)
        """
        # Academic partnerships
        academic = min(100.0, recruitment.academic_partnerships * 20)
        
        # Think tank influence
        think_tank = min(100.0, recruitment.think_tank_influence * 25)
        
        # EB-5 visa pattern: 9,128 of 10,000 = 91.28%
        eb5_score = 90.0 if recruitment.eb5_visa_pattern else 30.0
        
        # Talent programs ("Thousand Talents")
        talent = min(100.0, len(recruitment.talent_programs) * 30)
        
        # Dual affiliation red flag
        dual_score = 85.0 if recruitment.dual_affiliation else 35.0
        
        # Technology transfer
        tech_score = 80.0 if recruitment.technology_transfer else 25.0
        
        hrs = (
            academic * 0.15 +
            think_tank * 0.15 +
            eb5_score * 0.20 +
            talent * 0.15 +
            dual_score * 0.20 +
            tech_score * 0.15
        )
        
        return round(hrs, 2)


class MultiYearCampaignAnalyzer:
    """
    R93: Multi-Year Campaign Detection
    
    Identifies campaigns sustained over multiple years with state-level patience.
    
    Research: "Cozy Bear inside network for over a year"
    Research: "Lowered price a little each day" (gradual approach)
    """
    
    def analyze(self, campaign: MultiYearCampaign) -> float:
        """
        Calculate Multi-Year Campaign Score (MYCS): 0-100
        
        Args:
            campaign: Multi-year campaign indicators
            
        Returns:
            MYCS score (0-100)
        """
        # Campaign duration
        duration = min(100.0, (campaign.campaign_duration_months / 24) * 100)
        
        # Infrastructure persistence
        persistence = 100.0 if campaign.infrastructure_persistence else 40.0
        
        # Gradual escalation ("a little each day")
        gradual = 90.0 if campaign.gradual_escalation else 45.0
        
        # Long-term positioning
        positioning = 95.0 if campaign.long_term_positioning else 35.0
        
        # Non-profit motive
        non_profit = campaign.non_profit_motive
        
        # State patience level
        patience = campaign.state_patience_level
        
        mycs = (
            duration * 0.20 +
            persistence * 0.15 +
            gradual * 0.15 +
            positioning * 0.15 +
            non_profit * 0.175 +
            patience * 0.175
        )
        
        return round(mycs, 2)


class APTAttributionCorrelator:
    """
    R94: Attribution Correlation
    
    Correlates APT group patterns with economic espionage motives.
    
    Combines cyber indicators with economic/strategic benefit analysis.
    """
    
    def analyze(
        self,
        apt_score: float,
        economic_score: float,
        humint_score: float,
        campaign_score: float
    ) -> Dict[str, Any]:
        """
        Correlate APT tradecraft with espionage motives.
        
        Args:
            apt_score: APT Tradecraft Score (R90)
            economic_score: Economic Espionage Score (R91)
            humint_score: HUMINT Recruitment Score (R92)
            campaign_score: Multi-Year Campaign Score (R93)
            
        Returns:
            Correlation analysis with attribution confidence
        """
        # Weighted composite
        composite = (
            apt_score * 0.30 +
            economic_score * 0.25 +
            humint_score * 0.20 +
            campaign_score * 0.25
        )
        
        # Attribution logic
        if apt_score >= 70 and economic_score >= 70:
            likely_actor = "Chinese state-sponsored (APT1/APT3 pattern)"
            confidence = "VERY HIGH"
        elif apt_score >= 70 and humint_score >= 70:
            likely_actor = "State intelligence operation with HUMINT component"
            confidence = "HIGH"
        elif campaign_score >= 70 and economic_score >= 60:
            likely_actor = "Long-term economic espionage campaign"
            confidence = "HIGH"
        elif composite >= 60:
            likely_actor = "Likely state-sponsored operation"
            confidence = "MODERATE"
        else:
            likely_actor = "Insufficient indicators for attribution"
            confidence = "LOW"
        
        return {
            'R90_ATS': apt_score,
            'R91_EES': economic_score,
            'R92_HRS': humint_score,
            'R93_MYCS': campaign_score,
            'composite_score': round(composite, 2),
            'likely_actor': likely_actor,
            'confidence': confidence,
            'doctrine_note': "$342.6B trade deficit, systematic IP theft campaign"
        }


class CounterIntelligenceExtension:
    """
    Unified APT Tradecraft and Economic Espionage Analysis
    
    Extends Module 144 (Counterintelligence) with Chinese APT patterns.
    
    Integrates with Module 146 (Information Warfare Detection).
    """
    
    def __init__(self):
        self.apt_analyzer = APTTradeAnalyzer()
        self.economic_analyzer = EconomicEspionageAnalyzer()
        self.humint_analyzer = HUMINTRecruitmentAnalyzer()
        self.campaign_analyzer = MultiYearCampaignAnalyzer()
        self.correlator = APTAttributionCorrelator()
    
    def comprehensive_analysis(
        self,
        tradecraft: Optional[APTTradecraft] = None,
        espionage: Optional[EconomicEspionage] = None,
        recruitment: Optional[HUMINTRecruitment] = None,
        campaign: Optional[MultiYearCampaign] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive APT and economic espionage analysis.
        
        Returns:
            Full analysis with individual scores and attribution
        """
        scores = {}
        
        # R90: APT Tradecraft
        apt_score = self.apt_analyzer.analyze(tradecraft) if tradecraft else 0.0
        scores['R90_ATS'] = apt_score
        
        # R91: Economic Espionage
        econ_score = self.economic_analyzer.analyze(espionage) if espionage else 0.0
        scores['R91_EES'] = econ_score
        
        # R92: HUMINT Recruitment
        humint_score = self.humint_analyzer.analyze(recruitment) if recruitment else 0.0
        scores['R92_HRS'] = humint_score
        
        # R93: Multi-Year Campaign
        camp_score = self.campaign_analyzer.analyze(campaign) if campaign else 0.0
        scores['R93_MYCS'] = camp_score
        
        # R94: Attribution Correlation
        correlation = self.correlator.analyze(apt_score, econ_score, humint_score, camp_score)
        scores.update(correlation)
        
        return scores


# Export key classes
__all__ = [
    'APTGroup',
    'EspionageTarget',
    'APTTradecraft',
    'EconomicEspionage',
    'HUMINTRecruitment',
    'MultiYearCampaign',
    'APTTradeAnalyzer',
    'EconomicEspionageAnalyzer',
    'HUMINTRecruitmentAnalyzer',
    'MultiYearCampaignAnalyzer',
    'APTAttributionCorrelator',
    'CounterIntelligenceExtension',
]
