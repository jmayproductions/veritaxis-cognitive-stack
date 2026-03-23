"""
Authoritarian Regime Plausible Deniability Detection
=====================================================

Detects plausible deniability in authoritarian state operations including
propaganda campaigns, information control, and state-sponsored violence.

Authoritarian PD Archetypes:
- Foreign Saboteur Narrative: Blame external actors for domestic incidents
- Patriotic Unity Campaign: Mobilize nationalist sentiment to drown criticism
- Information Quarantine: Lockstep media coverage with censorship
- Moral Exoneration Doctrine: Frame state violence as necessary defense
- Statistical Obfuscation: Fabricate or suppress statistics

Detection Rules (R15-R19):
- R15: Uniformity spike (sudden media lockstep)
- R16: Censorship timing (blocks coincide with incident)
- R17: Propaganda burst (coordinated narrative amplification)
- R18: Statistical void (missing/fabricated data)
- R19: Repression followup (arrests/disappearances post-incident)

ADSS Components (Authoritarian Deniability Suspicion Score):
- media_uniformity_score: 0-25
- censorship_correlation_score: 0-20
- propaganda_intensity_score: 0-20
- statistical_manipulation_score: 0-20
- repression_timing_score: 0-15
Total ADSS: 0-100
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum


class MediaControlLevel(Enum):
    """Levels of media control"""
    FREE = "free"
    PARTIALLY_CONTROLLED = "partially_controlled"
    HEAVILY_CONTROLLED = "heavily_controlled"
    TOTAL_CONTROL = "total_control"


@dataclass
class ForeignSaboteurNarrative:
    """
    Foreign Saboteur Narrative pattern
    
    Description: Blame external actors (foreign powers, NGOs, terrorists)
    for domestic incidents to deflect from state responsibility.
    
    Indicators:
    - Immediate attribution to foreign actors
    - Lack of evidence for foreign involvement
    - Historical pattern of foreign blame
    """
    
    # Attribution analysis
    foreign_attribution_hours: Optional[int] = None  # How quickly blamed
    foreign_actors_blamed: List[str] = field(default_factory=list)
    evidence_of_foreign_involvement: List[str] = field(default_factory=list)
    
    # Pattern analysis
    historical_foreign_blame_count: int = 0  # Prior similar attributions
    domestic_motive_ignored: bool = False
    
    # Narrative coordination
    state_media_lockstep: bool = False
    opposition_narrative_suppressed: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for foreign saboteur narrative"""
        suspicion = 0.0
        
        # Rapid attribution without evidence
        if self.foreign_attribution_hours and self.foreign_attribution_hours < 12:
            if not self.evidence_of_foreign_involvement:
                suspicion += 30  # Rapid attribution without evidence
            else:
                suspicion += 15  # Rapid but some evidence
        
        # Historical pattern (cry wolf)
        if self.historical_foreign_blame_count > 5:
            suspicion += 25
        elif self.historical_foreign_blame_count > 2:
            suspicion += 15
        
        # Ignored domestic motives
        if self.domestic_motive_ignored:
            suspicion += 20
        
        # Media lockstep
        if self.state_media_lockstep:
            suspicion += 20
        
        # Opposition suppressed
        if self.opposition_narrative_suppressed:
            suspicion += 15
        
        return min(100.0, suspicion)


@dataclass
class PatrioticUnityCampaign:
    """
    Patriotic Unity Campaign pattern
    
    Description: Mobilize nationalist sentiment to drown out criticism
    and delegitimize dissent as unpatriotic.
    
    Indicators:
    - Surge in patriotic messaging post-incident
    - Dissent labeled as treason/foreign influence
    - Rally/demonstration orchestration
    """
    
    # Campaign analysis
    incident_date: Optional[datetime] = None
    patriotic_messaging_surge_days: int = 0  # Days after incident
    messaging_volume_increase_percent: float = 0.0
    
    # Dissent suppression
    dissent_labeled_treason: bool = False
    dissent_labeled_foreign: bool = False
    critics_arrested: List[str] = field(default_factory=list)
    
    # Orchestration evidence
    orchestrated_rallies: List[Dict[str, Any]] = field(default_factory=list)
    state_organized_demonstrations: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for patriotic unity campaign"""
        suspicion = 0.0
        
        # Rapid patriotic surge (within 3 days)
        if self.patriotic_messaging_surge_days <= 3:
            if self.messaging_volume_increase_percent > 200:
                suspicion += 30
            elif self.messaging_volume_increase_percent > 100:
                suspicion += 20
        
        # Dissent labeling
        if self.dissent_labeled_treason:
            suspicion += 25
        if self.dissent_labeled_foreign:
            suspicion += 20
        
        # Arrests of critics
        suspicion += min(len(self.critics_arrested) * 8, 25)
        
        # Orchestrated rallies
        if self.state_organized_demonstrations:
            suspicion += 20
        suspicion += min(len(self.orchestrated_rallies) * 5, 15)
        
        return min(100.0, suspicion)


@dataclass
class InformationQuarantine:
    """
    Information Quarantine pattern
    
    Description: Lockstep media coverage combined with censorship
    of alternative narratives.
    
    Indicators:
    - Identical wording across state media
    - Internet/social media blocks
    - Journalist detentions
    """
    
    # Media uniformity
    identical_phrasing_sources: List[str] = field(default_factory=list)
    narrative_deviation_count: int = 0  # How many sources deviate
    total_media_sources: int = 0
    
    # Censorship
    internet_blocks: List[str] = field(default_factory=list)
    social_media_blocks: List[str] = field(default_factory=list)
    vpn_usage_spike_percent: float = 0.0
    
    # Journalist suppression
    journalists_detained: List[str] = field(default_factory=list)
    news_outlets_closed: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for information quarantine"""
        suspicion = 0.0
        
        # Media uniformity (>80% identical = suspicious)
        if self.total_media_sources > 0:
            uniformity_percent = (len(self.identical_phrasing_sources) / 
                                 self.total_media_sources) * 100
            if uniformity_percent > 90:
                suspicion += 30
            elif uniformity_percent > 80:
                suspicion += 20
            elif uniformity_percent > 60:
                suspicion += 10
        
        # Internet/social media blocks
        suspicion += min(len(self.internet_blocks) * 8, 20)
        suspicion += min(len(self.social_media_blocks) * 6, 15)
        
        # VPN spike (people trying to bypass censorship)
        if self.vpn_usage_spike_percent > 500:
            suspicion += 15
        elif self.vpn_usage_spike_percent > 200:
            suspicion += 10
        
        # Journalist suppression
        suspicion += min(len(self.journalists_detained) * 7, 20)
        suspicion += min(len(self.news_outlets_closed) * 10, 20)
        
        return min(100.0, suspicion)


@dataclass
class MoralExonerationDoctrine:
    """
    Moral Exoneration Doctrine pattern
    
    Description: Frame state violence as necessary defense against
    existential threats (terrorism, separatism, foreign aggression).
    
    Indicators:
    - Excessive force justified as necessary
    - Dehumanization of victims/opposition
    - Legal framework for broad state powers
    """
    
    # Justification narrative
    existential_threat_claimed: bool = False
    threat_types: List[str] = field(default_factory=list)  # terrorism, separatism, etc.
    proportionality_violation: bool = False
    
    # Dehumanization
    victims_labeled_terrorists: bool = False
    victims_labeled_separatists: bool = False
    dehumanizing_language: List[str] = field(default_factory=list)
    
    # Legal framework
    emergency_powers_invoked: bool = False
    due_process_suspended: bool = False
    legal_immunity_granted: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for moral exoneration doctrine"""
        suspicion = 0.0
        
        # Existential threat claim
        if self.existential_threat_claimed:
            suspicion += 20
            if len(self.threat_types) > 2:
                suspicion += 10  # Multiple threats = kitchen sink
        
        # Proportionality violation
        if self.proportionality_violation:
            suspicion += 25
        
        # Dehumanization
        if self.victims_labeled_terrorists or self.victims_labeled_separatists:
            suspicion += 20
        suspicion += min(len(self.dehumanizing_language) * 5, 15)
        
        # Legal framework manipulation
        if self.emergency_powers_invoked:
            suspicion += 15
        if self.due_process_suspended:
            suspicion += 20
        suspicion += min(len(self.legal_immunity_granted) * 6, 15)
        
        return min(100.0, suspicion)


@dataclass
class StatisticalObfuscation:
    """
    Statistical Obfuscation pattern
    
    Description: Fabricate, suppress, or manipulate statistics to
    hide scale of incidents.
    
    Indicators:
    - Official statistics contradict independent counts
    - Delayed/withheld data releases
    - Statistical methodology changes
    """
    
    # Data discrepancies
    official_count: Optional[int] = None
    independent_counts: List[int] = field(default_factory=list)
    discrepancy_percent: float = 0.0
    
    # Data suppression
    data_release_delayed_days: int = 0
    data_withheld: bool = False
    access_to_data_restricted: bool = False
    
    # Methodology manipulation
    methodology_changed: bool = False
    methodology_change_timing_suspicious: bool = False
    retroactive_revisions: List[Dict[str, Any]] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for statistical obfuscation"""
        suspicion = 0.0
        
        # Large discrepancy with independent counts
        if self.discrepancy_percent > 50:
            suspicion += 30
        elif self.discrepancy_percent > 25:
            suspicion += 20
        elif self.discrepancy_percent > 10:
            suspicion += 10
        
        # Data suppression
        if self.data_release_delayed_days > 30:
            suspicion += 20
        elif self.data_release_delayed_days > 14:
            suspicion += 15
        
        if self.data_withheld:
            suspicion += 25
        
        if self.access_to_data_restricted:
            suspicion += 15
        
        # Methodology manipulation
        if self.methodology_changed:
            suspicion += 15
            if self.methodology_change_timing_suspicious:
                suspicion += 10  # Bonus for suspicious timing
        
        suspicion += min(len(self.retroactive_revisions) * 8, 20)
        
        return min(100.0, suspicion)


@dataclass
class R15_UniformitySpike:
    """
    R15: Uniformity Spike Detection
    
    Logic: IF >80% of state media sources use identical phrasing within
    24 hours of incident THEN increase 'media_uniformity_score'
    """
    
    rule_id: str = "R15"
    triggered: bool = False
    
    # Uniformity analysis
    identical_sources_count: int = 0
    total_sources_count: int = 0
    time_window_hours: int = 24
    
    def evaluate(self) -> float:
        """Evaluate uniformity spike score (0-25)"""
        if self.total_sources_count == 0:
            return 0.0
        
        uniformity_percent = (self.identical_sources_count / 
                             self.total_sources_count) * 100
        
        score = 0.0
        
        if uniformity_percent > 95:
            score = 25
            self.triggered = True
        elif uniformity_percent > 85:
            score = 20
            self.triggered = True
        elif uniformity_percent > 75:
            score = 15
            self.triggered = True
        elif uniformity_percent > 60:
            score = 10
            self.triggered = True
        
        return score


@dataclass
class R16_CensorshipTiming:
    """
    R16: Censorship Timing Detection
    
    Logic: IF internet/social media blocks coincide with incident
    within 48 hours THEN increase 'censorship_correlation_score'
    """
    
    rule_id: str = "R16"
    triggered: bool = False
    
    # Timing analysis
    incident_date: Optional[datetime] = None
    censorship_dates: List[datetime] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """Evaluate censorship timing score (0-20)"""
        if not self.incident_date or not self.censorship_dates:
            return 0.0
        
        # Count censorship actions within 48 hours
        within_window = [
            d for d in self.censorship_dates
            if abs((d - self.incident_date).total_seconds()) <= 48 * 3600
        ]
        
        if within_window:
            score = min(len(within_window) * 7, 20)
            self.triggered = True
            return score
        
        return 0.0


@dataclass
class R17_PropagandaBurst:
    """
    R17: Propaganda Burst Detection
    
    Logic: IF patriotic/state-supportive messaging increases >200%
    within 72 hours of incident THEN increase 'propaganda_intensity_score'
    """
    
    rule_id: str = "R17"
    triggered: bool = False
    
    # Volume analysis
    baseline_volume: float = 0.0
    post_incident_volume: float = 0.0
    increase_percent: float = 0.0
    
    def evaluate(self) -> float:
        """Evaluate propaganda burst score (0-20)"""
        score = 0.0
        
        if self.increase_percent > 500:
            score = 20
            self.triggered = True
        elif self.increase_percent > 300:
            score = 16
            self.triggered = True
        elif self.increase_percent > 200:
            score = 12
            self.triggered = True
        elif self.increase_percent > 100:
            score = 8
            self.triggered = True
        
        return score


@dataclass
class R18_StatisticalVoid:
    """
    R18: Statistical Void Detection
    
    Logic: IF official statistics differ from independent sources by >25%
    OR data withheld THEN increase 'statistical_manipulation_score'
    """
    
    rule_id: str = "R18"
    triggered: bool = False
    
    # Discrepancy analysis
    discrepancy_percent: float = 0.0
    data_withheld: bool = False
    data_delayed_days: int = 0
    
    def evaluate(self) -> float:
        """Evaluate statistical void score (0-20)"""
        score = 0.0
        
        # Discrepancy with independent sources
        if self.discrepancy_percent > 75:
            score += 15
            self.triggered = True
        elif self.discrepancy_percent > 50:
            score += 12
            self.triggered = True
        elif self.discrepancy_percent > 25:
            score += 8
            self.triggered = True
        
        # Data withheld
        if self.data_withheld:
            score += 10
            self.triggered = True
        
        # Significant delay
        if self.data_delayed_days > 30:
            score += 5
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R19_RepressionFollowup:
    """
    R19: Repression Followup Detection
    
    Logic: IF arrests, detentions, or disappearances of critics/journalists
    occur within 7 days of incident THEN increase 'repression_timing_score'
    """
    
    rule_id: str = "R19"
    triggered: bool = False
    
    # Repression tracking
    incident_date: Optional[datetime] = None
    arrests: List[Dict[str, Any]] = field(default_factory=list)
    detentions: List[Dict[str, Any]] = field(default_factory=list)
    disappearances: List[Dict[str, Any]] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """Evaluate repression followup score (0-15)"""
        if not self.incident_date:
            return 0.0
        
        score = 0.0
        
        # Count repression within 7 days
        window = timedelta(days=7)
        
        for arrest in self.arrests:
            if arrest.get("date") and (arrest["date"] - self.incident_date) <= window:
                score += 4
                self.triggered = True
        
        for detention in self.detentions:
            if detention.get("date") and (detention["date"] - self.incident_date) <= window:
                score += 5
                self.triggered = True
        
        for disappearance in self.disappearances:
            if disappearance.get("date") and (disappearance["date"] - self.incident_date) <= window:
                score += 6
                self.triggered = True
        
        return min(score, 15.0)


class ADSS_Calculator:
    """
    Authoritarian Deniability Suspicion Score Calculator
    
    Aggregates R15-R19 rule outputs into composite ADSS (0-100)
    """
    
    def __init__(self):
        self.rules: Dict[str, Any] = {}
    
    def add_rule(self, rule):
        """Register detection rule"""
        self.rules[rule.rule_id] = rule
    
    def calculate_adss(self) -> Dict[str, Any]:
        """Calculate ADSS from registered rules"""
        # Evaluate all rules
        r15_score = self.rules.get("R15").evaluate() if "R15" in self.rules else 0.0
        r16_score = self.rules.get("R16").evaluate() if "R16" in self.rules else 0.0
        r17_score = self.rules.get("R17").evaluate() if "R17" in self.rules else 0.0
        r18_score = self.rules.get("R18").evaluate() if "R18" in self.rules else 0.0
        r19_score = self.rules.get("R19").evaluate() if "R19" in self.rules else 0.0
        
        # Map to ADSS components
        media_uniformity = r15_score  # 0-25
        censorship_correlation = r16_score  # 0-20
        propaganda_intensity = r17_score  # 0-20
        statistical_manipulation = r18_score  # 0-20
        repression_timing = r19_score  # 0-15
        
        # Total ADSS
        adss_total = (
            media_uniformity + 
            censorship_correlation + 
            propaganda_intensity + 
            statistical_manipulation + 
            repression_timing
        )
        
        # Categorize
        if adss_total >= 80:
            category = "critical"
        elif adss_total >= 60:
            category = "high"
        elif adss_total >= 30:
            category = "moderate"
        else:
            category = "low"
        
        return {
            "adss_total": round(adss_total, 2),
            "category": category,
            "components": {
                "media_uniformity": round(media_uniformity, 2),
                "censorship_correlation": round(censorship_correlation, 2),
                "propaganda_intensity": round(propaganda_intensity, 2),
                "statistical_manipulation": round(statistical_manipulation, 2),
                "repression_timing": round(repression_timing, 2)
            },
            "rules_triggered": [
                rule.rule_id 
                for rule in self.rules.values() 
                if rule.triggered
            ]
        }


class AuthoritarianPD:
    """
    Comprehensive Authoritarian Plausible Deniability Analyzer
    
    Integrates authoritarian archetypes with ADSS calculation
    """
    
    def __init__(self):
        self.patterns: Dict[str, Any] = {}
        self.calculator = ADSS_Calculator()
    
    def analyze_foreign_saboteur(self, pattern: ForeignSaboteurNarrative) -> float:
        """Analyze foreign saboteur narrative"""
        self.patterns["foreign_saboteur"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_patriotic_unity(self, pattern: PatrioticUnityCampaign) -> float:
        """Analyze patriotic unity campaign"""
        self.patterns["patriotic_unity"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_information_quarantine(self, pattern: InformationQuarantine) -> float:
        """Analyze information quarantine"""
        self.patterns["information_quarantine"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_moral_exoneration(self, pattern: MoralExonerationDoctrine) -> float:
        """Analyze moral exoneration doctrine"""
        self.patterns["moral_exoneration"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_statistical_obfuscation(self, pattern: StatisticalObfuscation) -> float:
        """Analyze statistical obfuscation"""
        self.patterns["statistical_obfuscation"] = pattern
        return pattern.calculate_suspicion()
    
    def calculate_comprehensive_adss(self) -> Dict[str, Any]:
        """Calculate complete ADSS with all patterns and rules"""
        adss_result = self.calculator.calculate_adss()
        
        # Add pattern suspicions
        pattern_suspicions = {
            pattern_name: pattern.calculate_suspicion()
            for pattern_name, pattern in self.patterns.items()
        }
        
        adss_result["authoritarian_patterns"] = pattern_suspicions
        adss_result["dominant_pattern"] = max(
            pattern_suspicions.items(), 
            key=lambda x: x[1]
        )[0] if pattern_suspicions else None
        
        return adss_result
