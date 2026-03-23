"""
Platform Analytics Engine for Digital Diplomacy Intelligence

Analyzes algorithm-driven engagement, platform-specific metrics, network effects,
viral coefficients, echo chambers, and cross-platform coordination.

Based on: The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Set, Optional, Tuple
from decimal import Decimal


class AlgorithmType(Enum):
    """Social media algorithm types"""
    CHRONOLOGICAL = "chronological"
    ENGAGEMENT_BASED = "engagement_based"
    PERSONALIZED_FEED = "personalized_feed"
    TRENDING_AMPLIFICATION = "trending_amplification"
    VIRALITY_PREDICTION = "virality_prediction"
    ECHO_CHAMBER_FORMING = "echo_chamber_forming"


class NetworkEffectType(Enum):
    """Types of network effects"""
    DIRECT_NETWORK = "direct_network"  # More users = more value
    INDIRECT_NETWORK = "indirect_network"  # Complementary products
    TWO_SIDED_NETWORK = "two_sided_network"  # Platforms with two user groups
    DATA_NETWORK = "data_network"  # More data = better service
    CASCADE_EFFECT = "cascade_effect"  # Chain reactions
    BANDWAGON_EFFECT = "bandwagon_effect"  # Following the crowd


class ViralityDriver(Enum):
    """Drivers of viral content"""
    EMOTIONAL_RESONANCE = "emotional_resonance"
    SOCIAL_CURRENCY = "social_currency"  # Makes sharers look good
    PRACTICAL_VALUE = "practical_value"  # Useful information
    STORYTELLING = "storytelling"  # Compelling narrative
    TRIGGER_ASSOCIATION = "trigger_association"  # Linked to common triggers
    PUBLIC_VISIBILITY = "public_visibility"  # Observable behavior


class EchoChamberIndicator(Enum):
    """Indicators of echo chambers"""
    HIGH_HOMOPHILY = "high_homophily"  # Similar users cluster
    LIMITED_DIVERSITY = "limited_diversity"  # Narrow content range
    REINFORCEMENT_LOOPS = "reinforcement_loops"  # Self-reinforcing beliefs
    FILTER_BUBBLE = "filter_bubble"  # Algorithmic filtering
    SELECTIVE_EXPOSURE = "selective_exposure"  # Users avoid disagreement
    GROUP_POLARIZATION = "group_polarization"  # Extreme views intensify


@dataclass
class AlgorithmAnalysis:
    """Analysis of platform algorithm behavior"""
    platform: str
    algorithm_type: AlgorithmType
    analysis_date: datetime
    content_ranking_factors: Dict[str, Decimal]  # Factor -> weight
    engagement_amplification: Decimal  # How much engagement boosts visibility
    viral_threshold: int  # Engagement needed to trigger viral spread
    echo_chamber_tendency: Decimal  # 0-100: likelihood of creating echo chambers
    personalization_strength: Decimal  # 0-100: how personalized the feed is
    avg_content_lifespan_hours: Decimal
    discovery_vs_following_ratio: Decimal  # New content vs. followed accounts
    
    def calculate_algorithmic_bias(self) -> Decimal:
        """Calculate algorithmic bias toward certain content types"""
        # Higher personalization and echo chamber tendency = higher bias
        return (self.personalization_strength + self.echo_chamber_tendency) / Decimal('2')


@dataclass
class NetworkMetrics:
    """Network effect metrics"""
    platform: str
    measurement_date: datetime
    total_users: int
    active_users: int
    network_density: Decimal  # Connection density
    avg_connections_per_user: Decimal
    clustering_coefficient: Decimal  # How clustered the network is
    avg_path_length: Decimal  # Degrees of separation
    network_effects: List[NetworkEffectType]
    growth_rate: Decimal  # User growth rate
    retention_rate: Decimal  # User retention
    
    def calculate_network_value(self) -> Decimal:
        """Calculate network value using Metcalfe's Law"""
        # Value proportional to square of users
        return Decimal(self.active_users ** 2) / Decimal('1000000')
    
    def assess_network_health(self) -> str:
        """Assess overall network health"""
        health_score = (
            (self.retention_rate * Decimal('0.4')) +
            (min(self.growth_rate * Decimal('10'), Decimal('100')) * Decimal('0.3')) +
            (self.network_density * Decimal('100') * Decimal('0.3'))
        )
        
        if health_score > Decimal('75'):
            return "HEALTHY"
        elif health_score > Decimal('50'):
            return "MODERATE"
        else:
            return "DECLINING"


@dataclass
class ViralContentAnalysis:
    """Analysis of viral content patterns"""
    content_id: str
    platform: str
    initial_post_time: datetime
    viral_trigger_time: datetime
    peak_viral_time: datetime
    virality_drivers: List[ViralityDriver]
    viral_coefficient: Decimal  # Shares per viewer
    R0_value: Decimal  # Reproduction number (avg shares per share)
    total_views: int
    total_shares: int
    engagement_rate: Decimal
    geographic_spread: List[str]
    demographic_reach: Dict[str, int]
    influencer_amplifiers: int
    time_to_viral_hours: Decimal
    viral_duration_hours: Decimal
    decay_rate: Decimal  # How quickly it loses momentum
    
    def calculate_virality_score(self) -> Decimal:
        """Calculate overall virality score"""
        coefficient_score = min(self.viral_coefficient * Decimal('20'), Decimal('30'))
        r0_score = min(self.R0_value * Decimal('10'), Decimal('30'))
        spread_score = min(Decimal(len(self.geographic_spread)) * Decimal('2'), Decimal('20'))
        speed_score = max(Decimal('20') - (self.time_to_viral_hours / Decimal('2')), Decimal('0'))
        
        return coefficient_score + r0_score + spread_score + speed_score
    
    def predict_viral_potential(self, early_engagement: int, early_hours: int = 1) -> Decimal:
        """Predict viral potential from early engagement"""
        early_rate = Decimal(early_engagement) / Decimal(early_hours)
        predicted_total = early_rate * self.viral_duration_hours
        
        return min((predicted_total / Decimal('10000')) * Decimal('100'), Decimal('100'))


@dataclass
class EchoChamber:
    """Echo chamber detection"""
    chamber_id: str
    platform: str
    topic: str
    formation_date: datetime
    member_count: int
    content_diversity_score: Decimal  # 0-100: low = echo chamber
    internal_agreement_rate: Decimal  # % of members agreeing
    external_interaction_rate: Decimal  # % interacting outside chamber
    indicators: List[EchoChamberIndicator]
    dominant_narratives: List[str]
    excluded_perspectives: List[str]
    polarization_score: Decimal  # 0-100: measure of extremity
    filter_bubble_strength: Decimal  # 0-100: algorithmic contribution
    
    def calculate_echo_chamber_severity(self) -> Decimal:
        """Calculate echo chamber severity"""
        diversity_penalty = Decimal('100') - self.content_diversity_score
        agreement_factor = self.internal_agreement_rate
        isolation_factor = Decimal('100') - self.external_interaction_rate
        polarization_factor = self.polarization_score
        
        severity = (
            diversity_penalty * Decimal('0.3') +
            agreement_factor * Decimal('0.2') +
            isolation_factor * Decimal('0.3') +
            polarization_factor * Decimal('0.2')
        )
        
        return min(severity, Decimal('100'))
    
    def assess_intervention_urgency(self) -> str:
        """Assess urgency of intervention"""
        severity = self.calculate_echo_chamber_severity()
        
        if severity > Decimal('80'):
            return "URGENT"
        elif severity > Decimal('60'):
            return "HIGH"
        elif severity > Decimal('40'):
            return "MODERATE"
        else:
            return "LOW"


@dataclass
class CrossPlatformCoordination:
    """Cross-platform coordination detection"""
    coordination_id: str
    platforms: List[str]
    detection_date: datetime
    coordinating_accounts: Dict[str, List[str]]  # Platform -> account IDs
    coordination_type: str  # e.g., "synchronized_posting", "identical_content"
    shared_hashtags: List[str]
    shared_urls: List[str]
    temporal_correlation: Decimal  # 0-1: how synchronized
    content_similarity: Decimal  # 0-1: how similar the content
    suspected_purpose: str
    total_reach: int
    total_engagement: int
    organic_vs_coordinated_ratio: Decimal
    
    def calculate_coordination_strength(self) -> Decimal:
        """Calculate strength of coordination"""
        return (
            self.temporal_correlation * Decimal('40') +
            self.content_similarity * Decimal('40') +
            (Decimal('100') - (self.organic_vs_coordinated_ratio * Decimal('20')))
        )


@dataclass
class PlatformMetrics:
    """Platform-specific performance metrics"""
    platform: str
    account_id: str
    measurement_period: Tuple[datetime, datetime]
    impressions: int
    reach: int
    engagement_count: int
    engagement_rate: Decimal
    follower_growth: int
    follower_growth_rate: Decimal
    post_frequency: Decimal  # Posts per day
    optimal_posting_times: List[str]
    best_content_type: str
    avg_content_lifespan_hours: Decimal
    platform_specific_metrics: Dict[str, Decimal]  # Platform-specific KPIs
    
    def calculate_performance_score(self) -> Decimal:
        """Calculate overall platform performance"""
        engagement_score = min(self.engagement_rate, Decimal('100')) * Decimal('0.4')
        growth_score = min(self.follower_growth_rate * Decimal('10'), Decimal('100')) * Decimal('0.3')
        reach_score = min((Decimal(self.reach) / Decimal('100000')) * Decimal('100'), Decimal('100')) * Decimal('0.3')
        
        return engagement_score + growth_score + reach_score


class PlatformAnalyticsEngine:
    """
    Analyzes platform algorithms, network effects, viral patterns,
    echo chambers, and cross-platform coordination.
    """
    
    def __init__(self):
        self.algorithm_analyses: Dict[str, AlgorithmAnalysis] = {}
        self.network_metrics: Dict[Tuple[str, datetime], NetworkMetrics] = {}
        self.viral_content: Dict[str, ViralContentAnalysis] = {}
        self.echo_chambers: Dict[str, EchoChamber] = {}
        self.cross_platform_coord: Dict[str, CrossPlatformCoordination] = {}
        self.platform_metrics: Dict[Tuple[str, str], PlatformMetrics] = {}
    
    def analyze_algorithm(self, analysis: AlgorithmAnalysis) -> None:
        """Analyze platform algorithm"""
        self.algorithm_analyses[analysis.platform] = analysis
    
    def track_network_metrics(self, metrics: NetworkMetrics) -> None:
        """Track network metrics"""
        key = (metrics.platform, metrics.measurement_date)
        self.network_metrics[key] = metrics
    
    def analyze_viral_content(self, analysis: ViralContentAnalysis) -> None:
        """Analyze viral content"""
        self.viral_content[analysis.content_id] = analysis
    
    def detect_echo_chamber(self, chamber: EchoChamber) -> None:
        """Detect echo chamber"""
        self.echo_chambers[chamber.chamber_id] = chamber
    
    def detect_cross_platform_coordination(self, coordination: CrossPlatformCoordination) -> None:
        """Detect cross-platform coordination"""
        self.cross_platform_coord[coordination.coordination_id] = coordination
    
    def track_platform_performance(self, metrics: PlatformMetrics) -> None:
        """Track platform performance"""
        key = (metrics.platform, metrics.account_id)
        self.platform_metrics[key] = metrics
    
    def assess_algorithmic_bias(self, platform: str) -> Dict[str, any]:
        """Assess algorithmic bias for platform"""
        analysis = self.algorithm_analyses.get(platform)
        if not analysis:
            return {}
        
        bias_score = analysis.calculate_algorithmic_bias()
        
        return {
            'platform': platform,
            'algorithm_type': analysis.algorithm_type.value,
            'bias_score': float(bias_score),
            'echo_chamber_tendency': float(analysis.echo_chamber_tendency),
            'personalization_strength': float(analysis.personalization_strength),
            'ranking_factors': {k: float(v) for k, v in analysis.content_ranking_factors.items()},
            'viral_threshold': analysis.viral_threshold,
            'assessment': 'HIGH_BIAS' if bias_score > Decimal('70') else 'MODERATE_BIAS' if bias_score > Decimal('40') else 'LOW_BIAS',
        }
    
    def calculate_network_value(self, platform: str) -> Dict[str, any]:
        """Calculate network value and health"""
        # Get most recent metrics
        platform_metrics = [(date, m) for (p, date), m in self.network_metrics.items() if p == platform]
        if not platform_metrics:
            return {}
        
        latest_date, latest_metrics = max(platform_metrics, key=lambda x: x[0])
        
        network_value = latest_metrics.calculate_network_value()
        health_status = latest_metrics.assess_network_health()
        
        return {
            'platform': platform,
            'measurement_date': latest_date.isoformat(),
            'total_users': latest_metrics.total_users,
            'active_users': latest_metrics.active_users,
            'network_value': float(network_value),
            'health_status': health_status,
            'growth_rate': float(latest_metrics.growth_rate),
            'retention_rate': float(latest_metrics.retention_rate),
            'network_density': float(latest_metrics.network_density),
        }
    
    def analyze_viral_patterns(self, min_virality_score: Decimal = Decimal('60')) -> List[Dict[str, any]]:
        """Analyze viral content patterns"""
        viral_patterns = []
        
        for content in self.viral_content.values():
            virality_score = content.calculate_virality_score()
            
            if virality_score >= min_virality_score:
                viral_patterns.append({
                    'content_id': content.content_id,
                    'platform': content.platform,
                    'virality_score': float(virality_score),
                    'viral_coefficient': float(content.viral_coefficient),
                    'R0_value': float(content.R0_value),
                    'time_to_viral_hours': float(content.time_to_viral_hours),
                    'viral_duration_hours': float(content.viral_duration_hours),
                    'drivers': [d.value for d in content.virality_drivers],
                    'total_views': content.total_views,
                    'total_shares': content.total_shares,
                    'geographic_spread': len(content.geographic_spread),
                })
        
        return sorted(viral_patterns, key=lambda x: x['virality_score'], reverse=True)
    
    def detect_echo_chambers(self, min_severity: Decimal = Decimal('50')) -> List[Dict[str, any]]:
        """Detect and assess echo chambers"""
        detected_chambers = []
        
        for chamber in self.echo_chambers.values():
            severity = chamber.calculate_echo_chamber_severity()
            
            if severity >= min_severity:
                detected_chambers.append({
                    'chamber_id': chamber.chamber_id,
                    'platform': chamber.platform,
                    'topic': chamber.topic,
                    'member_count': chamber.member_count,
                    'severity_score': float(severity),
                    'intervention_urgency': chamber.assess_intervention_urgency(),
                    'content_diversity': float(chamber.content_diversity_score),
                    'internal_agreement': float(chamber.internal_agreement_rate),
                    'external_interaction': float(chamber.external_interaction_rate),
                    'polarization': float(chamber.polarization_score),
                    'indicators': [i.value for i in chamber.indicators],
                })
        
        return sorted(detected_chambers, key=lambda x: x['severity_score'], reverse=True)
    
    def identify_cross_platform_campaigns(self, min_strength: Decimal = Decimal('60')) -> List[Dict[str, any]]:
        """Identify cross-platform coordinated campaigns"""
        campaigns = []
        
        for coord in self.cross_platform_coord.values():
            strength = coord.calculate_coordination_strength()
            
            if strength >= min_strength:
                total_accounts = sum(len(accounts) for accounts in coord.coordinating_accounts.values())
                
                campaigns.append({
                    'coordination_id': coord.coordination_id,
                    'platforms': coord.platforms,
                    'coordination_strength': float(strength),
                    'temporal_correlation': float(coord.temporal_correlation),
                    'content_similarity': float(coord.content_similarity),
                    'total_accounts': total_accounts,
                    'total_reach': coord.total_reach,
                    'suspected_purpose': coord.suspected_purpose,
                    'shared_hashtags': coord.shared_hashtags,
                })
        
        return sorted(campaigns, key=lambda x: x['coordination_strength'], reverse=True)
    
    def optimize_platform_strategy(self, platform: str, account_id: str) -> Dict[str, any]:
        """Optimize strategy for specific platform"""
        metrics = self.platform_metrics.get((platform, account_id))
        if not metrics:
            return {}
        
        performance_score = metrics.calculate_performance_score()
        
        recommendations = []
        
        # Engagement optimization
        if metrics.engagement_rate < Decimal('2'):
            recommendations.append("Increase content interactivity and calls-to-action")
        
        # Posting frequency
        if metrics.post_frequency < Decimal('1'):
            recommendations.append("Increase posting frequency to at least 1 post per day")
        elif metrics.post_frequency > Decimal('5'):
            recommendations.append("Reduce posting frequency to avoid audience fatigue")
        
        # Growth optimization
        if metrics.follower_growth_rate < Decimal('5'):
            recommendations.append("Implement follower growth campaigns and cross-promotion")
        
        # Content type
        recommendations.append(f"Focus on {metrics.best_content_type} content (best performing)")
        
        # Timing
        if metrics.optimal_posting_times:
            recommendations.append(f"Post during optimal times: {', '.join(metrics.optimal_posting_times[:3])}")
        
        return {
            'platform': platform,
            'account_id': account_id,
            'performance_score': float(performance_score),
            'current_metrics': {
                'engagement_rate': float(metrics.engagement_rate),
                'follower_growth_rate': float(metrics.follower_growth_rate),
                'post_frequency': float(metrics.post_frequency),
            },
            'recommendations': recommendations,
            'best_content_type': metrics.best_content_type,
            'optimal_posting_times': metrics.optimal_posting_times,
        }


# Export classes
__all__ = [
    'AlgorithmType',
    'NetworkEffectType',
    'ViralityDriver',
    'EchoChamberIndicator',
    'AlgorithmAnalysis',
    'NetworkMetrics',
    'ViralContentAnalysis',
    'EchoChamber',
    'CrossPlatformCoordination',
    'PlatformMetrics',
    'PlatformAnalyticsEngine',
]
