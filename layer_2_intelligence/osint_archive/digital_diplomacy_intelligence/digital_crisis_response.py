"""
Digital Crisis Response Analysis for Digital Diplomacy Intelligence

Analyzes real-time social media monitoring, crisis communication strategies,
rapid response protocols, damage control, and digital reputation recovery.

Based on: The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Set, Optional, Tuple
from decimal import Decimal


class CrisisType(Enum):
    """Types of digital crises"""
    DIPLOMATIC_INCIDENT = "diplomatic_incident"
    POLICY_CONTROVERSY = "policy_controversy"
    MISINFORMATION_ATTACK = "misinformation_attack"
    REPUTATION_CRISIS = "reputation_crisis"
    SECURITY_BREACH = "security_breach"
    NATURAL_DISASTER = "natural_disaster"
    POLITICAL_CRISIS = "political_crisis"
    ECONOMIC_CRISIS = "economic_crisis"
    SOCIAL_UNREST = "social_unrest"
    INTERNATIONAL_CONFLICT = "international_conflict"


class CrisisSeverity(Enum):
    """Crisis severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MONITORING = "monitoring"


class ResponseStrategy(Enum):
    """Crisis response strategies"""
    IMMEDIATE_ACKNOWLEDGMENT = "immediate_acknowledgment"
    FACTUAL_CORRECTION = "factual_correction"
    EMPATHY_AND_SUPPORT = "empathy_and_support"
    TRANSPARENCY = "transparency"
    COUNTER_NARRATIVE = "counter_narrative"
    SILENCE_STRATEGY = "silence_strategy"  # Strategic non-response
    DEFLECTION = "deflection"
    APOLOGY = "apology"
    DEFENSIVE = "defensive"
    OFFENSIVE_COUNTER = "offensive_counter"


class CommunicationChannel(Enum):
    """Crisis communication channels"""
    OFFICIAL_STATEMENT = "official_statement"
    SOCIAL_MEDIA = "social_media"
    PRESS_CONFERENCE = "press_conference"
    MEDIA_INTERVIEW = "media_interview"
    DIRECT_MESSAGING = "direct_messaging"
    PUBLIC_FORUM = "public_forum"
    INFLUENCER_OUTREACH = "influencer_outreach"
    DIPLOMATIC_CHANNELS = "diplomatic_channels"


class CrisisPhase(Enum):
    """Crisis lifecycle phases"""
    PRE_CRISIS = "pre_crisis"  # Warning signs
    ACUTE_CRISIS = "acute_crisis"  # Crisis peak
    CHRONIC_CRISIS = "chronic_crisis"  # Prolonged crisis
    RESOLUTION = "resolution"  # Crisis ending
    POST_CRISIS = "post_crisis"  # Recovery phase


@dataclass
class DigitalCrisis:
    """Digital crisis event"""
    crisis_id: str
    crisis_type: CrisisType
    country: str
    start_time: datetime
    detection_time: datetime
    end_time: Optional[datetime]
    severity: CrisisSeverity
    current_phase: CrisisPhase
    trigger_event: str
    description: str
    affected_platforms: List[str]
    affected_stakeholders: List[str]
    initial_reach: int = 0
    peak_reach: int = 0
    total_mentions: int = 0
    negative_sentiment_percentage: Decimal = Decimal('0')
    trending_hashtags: List[str] = field(default_factory=list)
    media_coverage_count: int = 0
    international_attention: bool = False
    response_delay_minutes: Optional[int] = None
    
    def calculate_crisis_magnitude(self) -> Decimal:
        """Calculate overall crisis magnitude"""
        severity_score = {
            CrisisSeverity.CRITICAL: Decimal('100'),
            CrisisSeverity.HIGH: Decimal('75'),
            CrisisSeverity.MEDIUM: Decimal('50'),
            CrisisSeverity.LOW: Decimal('25'),
            CrisisSeverity.MONITORING: Decimal('10'),
        }.get(self.severity, Decimal('50'))
        
        reach_score = min(Decimal(self.peak_reach) / Decimal('10000000'), Decimal('1')) * Decimal('50')
        sentiment_score = self.negative_sentiment_percentage / Decimal('2')
        media_score = min(Decimal(self.media_coverage_count) / Decimal('100'), Decimal('1')) * Decimal('30')
        
        magnitude = severity_score * Decimal('0.3') + reach_score + sentiment_score + media_score
        
        return min(magnitude, Decimal('100'))
    
    def get_response_urgency(self) -> str:
        """Get response urgency level"""
        magnitude = self.calculate_crisis_magnitude()
        
        if self.severity == CrisisSeverity.CRITICAL or magnitude > Decimal('80'):
            return "IMMEDIATE (< 1 hour)"
        elif magnitude > Decimal('60'):
            return "URGENT (< 3 hours)"
        elif magnitude > Decimal('40'):
            return "HIGH (< 6 hours)"
        else:
            return "STANDARD (< 24 hours)"


@dataclass
class CrisisResponse:
    """Crisis response action"""
    response_id: str
    crisis: DigitalCrisis
    response_strategy: ResponseStrategy
    communication_channels: List[CommunicationChannel]
    response_time: datetime
    message_content: str
    target_audience: List[str]
    platforms: List[str]
    reach: int = 0
    engagement: int = 0
    sentiment_shift: Decimal = Decimal('0')  # Change in sentiment after response
    effectiveness_score: Decimal = Decimal('0')
    secondary_responses: List[str] = field(default_factory=list)
    
    def calculate_response_effectiveness(self) -> Decimal:
        """Calculate response effectiveness"""
        # Timing score (faster = better)
        response_delay = (self.response_time - self.crisis.detection_time).total_seconds() / 60
        timing_score = max(Decimal('100') - (Decimal(response_delay) / Decimal('10')), Decimal('0'))
        timing_score = min(timing_score, Decimal('100')) * Decimal('0.3')
        
        # Reach score
        reach_ratio = Decimal(self.reach) / max(Decimal(self.crisis.peak_reach), Decimal('1'))
        reach_score = min(reach_ratio * Decimal('100'), Decimal('100')) * Decimal('0.3')
        
        # Sentiment improvement score
        sentiment_score = max(self.sentiment_shift, Decimal('0')) * Decimal('0.4')
        
        return timing_score + reach_score + sentiment_score


@dataclass
class RealTimeMonitoring:
    """Real-time social media monitoring"""
    monitoring_id: str
    country: str
    monitored_keywords: List[str]
    monitored_hashtags: List[str]
    monitored_accounts: List[str]
    platforms: List[str]
    start_time: datetime
    alert_threshold: int  # Mentions per hour to trigger alert
    sentiment_alert_threshold: Decimal  # Negative sentiment % to alert
    current_mention_rate: int = 0
    current_sentiment: Decimal = Decimal('0')
    alerts_triggered: int = 0
    crisis_detected: List[str] = field(default_factory=list)
    
    def check_alert_conditions(self) -> Tuple[bool, str]:
        """Check if alert should be triggered"""
        if self.current_mention_rate >= self.alert_threshold:
            return (True, f"Mention rate spike: {self.current_mention_rate}/hour (threshold: {self.alert_threshold})")
        
        if self.current_sentiment <= -self.sentiment_alert_threshold:
            return (True, f"Negative sentiment spike: {float(self.current_sentiment)}% (threshold: -{float(self.sentiment_alert_threshold)}%)")
        
        return (False, "")


@dataclass
class DamageControlAction:
    """Damage control action"""
    action_id: str
    crisis: DigitalCrisis
    action_type: str
    execution_time: datetime
    description: str
    platforms: List[str]
    target_narratives: List[str]  # Narratives to counter
    resources_deployed: Dict[str, any]
    effectiveness: Decimal = Decimal('0')
    completion_status: str = "in_progress"
    
    def assess_damage_mitigation(self, before_metrics: Dict[str, any], 
                                 after_metrics: Dict[str, any]) -> Decimal:
        """Assess damage mitigation effectiveness"""
        sentiment_improvement = (
            Decimal(after_metrics.get('sentiment', 0)) - 
            Decimal(before_metrics.get('sentiment', 0))
        )
        
        mention_reduction = (
            Decimal(before_metrics.get('negative_mentions', 0)) - 
            Decimal(after_metrics.get('negative_mentions', 0))
        )
        
        reach_containment = max(
            Decimal('100') - (
                Decimal(after_metrics.get('reach', 1)) / 
                max(Decimal(before_metrics.get('reach', 1)), Decimal('1')) * Decimal('100')
            ),
            Decimal('0')
        )
        
        mitigation_score = (
            (max(sentiment_improvement, Decimal('0')) * Decimal('0.4')) +
            (min(mention_reduction / Decimal('1000'), Decimal('100')) * Decimal('0.3')) +
            (reach_containment * Decimal('0.3'))
        )
        
        return min(mitigation_score, Decimal('100'))


@dataclass
class ReputationRecovery:
    """Reputation recovery tracking"""
    recovery_id: str
    crisis: DigitalCrisis
    recovery_start: datetime
    recovery_target_date: datetime
    baseline_reputation: Decimal  # Pre-crisis reputation score
    current_reputation: Decimal
    target_reputation: Decimal
    recovery_milestones: List[Dict[str, any]] = field(default_factory=list)
    recovery_actions: List[str] = field(default_factory=list)
    
    def calculate_recovery_progress(self) -> Decimal:
        """Calculate reputation recovery progress"""
        if self.baseline_reputation == self.current_reputation:
            return Decimal('0')
        
        total_recovery_needed = self.target_reputation - self.baseline_reputation
        current_recovery = self.current_reputation - self.baseline_reputation
        
        if total_recovery_needed == 0:
            return Decimal('100')
        
        progress = (current_recovery / total_recovery_needed) * Decimal('100')
        return max(min(progress, Decimal('100')), Decimal('0'))
    
    def estimate_full_recovery_date(self) -> Optional[datetime]:
        """Estimate date of full reputation recovery"""
        if self.recovery_milestones:
            # Calculate recovery rate from milestones
            recovery_rate = self._calculate_recovery_rate()
            if recovery_rate > Decimal('0'):
                remaining_recovery = self.target_reputation - self.current_reputation
                days_needed = float(remaining_recovery / recovery_rate)
                return datetime.now() + timedelta(days=days_needed)
        
        return None
    
    def _calculate_recovery_rate(self) -> Decimal:
        """Calculate daily reputation recovery rate"""
        if len(self.recovery_milestones) < 2:
            return Decimal('0')
        
        # Use recent milestones
        recent = self.recovery_milestones[-2:]
        days_diff = (recent[1]['date'] - recent[0]['date']).days
        
        if days_diff == 0:
            return Decimal('0')
        
        reputation_diff = Decimal(recent[1]['reputation']) - Decimal(recent[0]['reputation'])
        return reputation_diff / Decimal(days_diff)


class DigitalCrisisResponseAnalyzer:
    """
    Analyzes digital crises and response effectiveness.
    
    Monitors social media for crisis indicators, tracks crisis responses,
    measures damage control effectiveness, and monitors reputation recovery.
    """
    
    def __init__(self):
        self.crises: Dict[str, DigitalCrisis] = {}
        self.responses: Dict[str, CrisisResponse] = {}
        self.monitoring: Dict[str, RealTimeMonitoring] = {}
        self.damage_control: Dict[str, DamageControlAction] = {}
        self.recovery_tracking: Dict[str, ReputationRecovery] = {}
    
    def detect_crisis(self, crisis: DigitalCrisis) -> None:
        """Detect and register digital crisis"""
        self.crises[crisis.crisis_id] = crisis
    
    def deploy_response(self, response: CrisisResponse) -> None:
        """Deploy crisis response"""
        self.responses[response.response_id] = response
    
    def start_monitoring(self, monitoring: RealTimeMonitoring) -> None:
        """Start real-time monitoring"""
        self.monitoring[monitoring.monitoring_id] = monitoring
    
    def execute_damage_control(self, action: DamageControlAction) -> None:
        """Execute damage control action"""
        self.damage_control[action.action_id] = action
    
    def track_recovery(self, recovery: ReputationRecovery) -> None:
        """Track reputation recovery"""
        self.recovery_tracking[recovery.recovery_id] = recovery
    
    def assess_crisis(self, crisis_id: str) -> Dict[str, any]:
        """Assess crisis situation"""
        crisis = self.crises.get(crisis_id)
        if not crisis:
            return {}
        
        magnitude = crisis.calculate_crisis_magnitude()
        urgency = crisis.get_response_urgency()
        
        # Check if response exists
        crisis_responses = [r for r in self.responses.values() if r.crisis.crisis_id == crisis_id]
        
        return {
            'crisis_id': crisis_id,
            'type': crisis.crisis_type.value,
            'severity': crisis.severity.value,
            'phase': crisis.current_phase.value,
            'magnitude': float(magnitude),
            'urgency': urgency,
            'peak_reach': crisis.peak_reach,
            'negative_sentiment': float(crisis.negative_sentiment_percentage),
            'media_coverage': crisis.media_coverage_count,
            'international_attention': crisis.international_attention,
            'responses_deployed': len(crisis_responses),
            'response_delay_minutes': crisis.response_delay_minutes,
        }
    
    def recommend_response_strategy(self, crisis_id: str) -> Dict[str, any]:
        """Recommend response strategy for crisis"""
        crisis = self.crises.get(crisis_id)
        if not crisis:
            return {}
        
        recommendations = []
        
        # Strategy based on crisis type
        if crisis.crisis_type == CrisisType.MISINFORMATION_ATTACK:
            recommendations.append({
                'strategy': ResponseStrategy.FACTUAL_CORRECTION,
                'priority': 'HIGH',
                'rationale': 'Counter misinformation with facts and evidence',
            })
            recommendations.append({
                'strategy': ResponseStrategy.TRANSPARENCY,
                'priority': 'HIGH',
                'rationale': 'Build trust through transparency',
            })
        
        elif crisis.crisis_type == CrisisType.DIPLOMATIC_INCIDENT:
            recommendations.append({
                'strategy': ResponseStrategy.IMMEDIATE_ACKNOWLEDGMENT,
                'priority': 'CRITICAL',
                'rationale': 'Acknowledge incident to demonstrate awareness',
            })
            recommendations.append({
                'strategy': ResponseStrategy.DIPLOMATIC_CHANNELS,
                'priority': 'HIGH',
                'rationale': 'Use official diplomatic channels',
            })
        
        elif crisis.crisis_type in [CrisisType.NATURAL_DISASTER, CrisisType.SECURITY_BREACH]:
            recommendations.append({
                'strategy': ResponseStrategy.EMPATHY_AND_SUPPORT,
                'priority': 'CRITICAL',
                'rationale': 'Show empathy and provide support information',
            })
        
        # Strategy based on severity
        if crisis.severity in [CrisisSeverity.CRITICAL, CrisisSeverity.HIGH]:
            recommendations.insert(0, {
                'strategy': ResponseStrategy.IMMEDIATE_ACKNOWLEDGMENT,
                'priority': 'CRITICAL',
                'rationale': 'High severity requires immediate acknowledgment',
            })
        
        # Channel recommendations
        channels = [CommunicationChannel.SOCIAL_MEDIA, CommunicationChannel.OFFICIAL_STATEMENT]
        
        if crisis.media_coverage_count > 50:
            channels.append(CommunicationChannel.PRESS_CONFERENCE)
        
        if crisis.international_attention:
            channels.append(CommunicationChannel.DIPLOMATIC_CHANNELS)
        
        return {
            'crisis_id': crisis_id,
            'recommended_strategies': recommendations,
            'recommended_channels': [c.value for c in channels],
            'response_timeline': crisis.get_response_urgency(),
        }
    
    def evaluate_response_effectiveness(self, response_id: str) -> Dict[str, any]:
        """Evaluate crisis response effectiveness"""
        response = self.responses.get(response_id)
        if not response:
            return {}
        
        effectiveness = response.calculate_response_effectiveness()
        
        return {
            'response_id': response_id,
            'crisis_id': response.crisis.crisis_id,
            'strategy': response.response_strategy.value,
            'effectiveness_score': float(effectiveness),
            'reach': response.reach,
            'engagement': response.engagement,
            'sentiment_shift': float(response.sentiment_shift),
            'response_delay_minutes': (response.response_time - response.crisis.detection_time).total_seconds() / 60,
            'assessment': 'HIGHLY_EFFECTIVE' if effectiveness > Decimal('75') else 
                         'EFFECTIVE' if effectiveness > Decimal('50') else 
                         'PARTIALLY_EFFECTIVE' if effectiveness > Decimal('25') else 'INEFFECTIVE',
        }
    
    def monitor_crisis_indicators(self, monitoring_id: str) -> Dict[str, any]:
        """Monitor for crisis indicators"""
        monitor = self.monitoring.get(monitoring_id)
        if not monitor:
            return {}
        
        alert_triggered, alert_message = monitor.check_alert_conditions()
        
        return {
            'monitoring_id': monitoring_id,
            'country': monitor.country,
            'current_mention_rate': monitor.current_mention_rate,
            'current_sentiment': float(monitor.current_sentiment),
            'alert_triggered': alert_triggered,
            'alert_message': alert_message if alert_triggered else None,
            'total_alerts': monitor.alerts_triggered,
            'crises_detected': monitor.crisis_detected,
            'status': 'ALERT' if alert_triggered else 'NORMAL',
        }
    
    def track_damage_control_effectiveness(self, action_id: str,
                                          before_metrics: Dict[str, any],
                                          after_metrics: Dict[str, any]) -> Dict[str, any]:
        """Track damage control action effectiveness"""
        action = self.damage_control.get(action_id)
        if not action:
            return {}
        
        mitigation = action.assess_damage_mitigation(before_metrics, after_metrics)
        
        return {
            'action_id': action_id,
            'crisis_id': action.crisis.crisis_id,
            'action_type': action.action_type,
            'mitigation_score': float(mitigation),
            'completion_status': action.completion_status,
            'before_metrics': before_metrics,
            'after_metrics': after_metrics,
            'effectiveness': 'HIGH' if mitigation > Decimal('70') else 
                           'MEDIUM' if mitigation > Decimal('40') else 'LOW',
        }
    
    def monitor_reputation_recovery(self, recovery_id: str) -> Dict[str, any]:
        """Monitor reputation recovery progress"""
        recovery = self.recovery_tracking.get(recovery_id)
        if not recovery:
            return {}
        
        progress = recovery.calculate_recovery_progress()
        estimated_completion = recovery.estimate_full_recovery_date()
        
        return {
            'recovery_id': recovery_id,
            'crisis_id': recovery.crisis.crisis_id,
            'baseline_reputation': float(recovery.baseline_reputation),
            'current_reputation': float(recovery.current_reputation),
            'target_reputation': float(recovery.target_reputation),
            'recovery_progress': float(progress),
            'estimated_completion_date': estimated_completion.isoformat() if estimated_completion else None,
            'milestones_achieved': len(recovery.recovery_milestones),
            'recovery_status': 'COMPLETE' if progress >= Decimal('100') else 
                             'ON_TRACK' if progress > Decimal('50') else 
                             'IN_PROGRESS' if progress > Decimal('25') else 'SLOW',
        }
    
    def generate_crisis_report(self, country: str) -> Dict[str, any]:
        """Generate comprehensive crisis report"""
        country_crises = [c for c in self.crises.values() if c.country == country]
        
        active_crises = [c for c in country_crises if c.end_time is None]
        resolved_crises = [c for c in country_crises if c.end_time is not None]
        
        # Crisis type breakdown
        type_breakdown = {}
        for crisis in country_crises:
            crisis_type = crisis.crisis_type.value
            type_breakdown[crisis_type] = type_breakdown.get(crisis_type, 0) + 1
        
        # Average response time
        responded_crises = [c for c in country_crises if c.response_delay_minutes is not None]
        avg_response_time = (sum(c.response_delay_minutes for c in responded_crises) / len(responded_crises)
                           if responded_crises else 0)
        
        return {
            'country': country,
            'report_date': datetime.now().isoformat(),
            'total_crises': len(country_crises),
            'active_crises': len(active_crises),
            'resolved_crises': len(resolved_crises),
            'crisis_types': type_breakdown,
            'avg_response_time_minutes': avg_response_time,
            'monitoring_systems': len([m for m in self.monitoring.values() if m.country == country]),
            'active_recoveries': len([r for r in self.recovery_tracking.values() 
                                     if r.crisis.country == country and r.calculate_recovery_progress() < Decimal('100')]),
        }


# Export classes
__all__ = [
    'CrisisType',
    'CrisisSeverity',
    'ResponseStrategy',
    'CommunicationChannel',
    'CrisisPhase',
    'DigitalCrisis',
    'CrisisResponse',
    'RealTimeMonitoring',
    'DamageControlAction',
    'ReputationRecovery',
    'DigitalCrisisResponseAnalyzer',
]
