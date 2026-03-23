"""
Digital Public Diplomacy Analysis for Digital Diplomacy Intelligence

Analyzes online influence campaigns, digital engagement strategies, audience targeting,
narrative construction, and nation branding in the digital space.

Based on: The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Set, Optional, Tuple
from decimal import Decimal


class InfluenceCampaignType(Enum):
    """Types of digital influence campaigns"""
    NATION_BRANDING = "nation_branding"
    POLICY_ADVOCACY = "policy_advocacy"
    CULTURAL_DIPLOMACY = "cultural_diplomacy"
    COUNTER_NARRATIVE = "counter_narrative"
    REPUTATION_MANAGEMENT = "reputation_management"
    PUBLIC_ENGAGEMENT = "public_engagement"
    DIASPORA_OUTREACH = "diaspora_outreach"
    TOURISM_PROMOTION = "tourism_promotion"
    INVESTMENT_ATTRACTION = "investment_attraction"
    CRISIS_COMMUNICATION = "crisis_communication"


class AudienceSegment(Enum):
    """Target audience segments"""
    DOMESTIC_PUBLIC = "domestic_public"
    FOREIGN_PUBLIC = "foreign_public"
    DIASPORA = "diaspora"
    OPINION_LEADERS = "opinion_leaders"
    JOURNALISTS = "journalists"
    ACADEMICS = "academics"
    BUSINESS_LEADERS = "business_leaders"
    YOUTH = "youth"
    CIVIL_SOCIETY = "civil_society"
    GOVERNMENT_OFFICIALS = "government_officials"


class NarrativeStrategy(Enum):
    """Narrative construction strategies"""
    POSITIVE_FRAMING = "positive_framing"
    PROBLEM_SOLUTION = "problem_solution"
    HEROIC_NARRATIVE = "heroic_narrative"
    VICTIM_NARRATIVE = "victim_narrative"
    PROGRESS_NARRATIVE = "progress_narrative"
    TRADITION_MODERNIT = "tradition_modernity"
    DAVID_VS_GOLIATH = "david_vs_goliath"
    FEAR_APPEAL = "fear_appeal"
    HOPE_APPEAL = "hope_appeal"
    IDENTITY_NARRATIVE = "identity_narrative"


class EngagementTactic(Enum):
    """Digital engagement tactics"""
    CONTENT_CREATION = "content_creation"
    INFLUENCER_PARTNERSHIP = "influencer_partnership"
    USER_GENERATED_CONTENT = "user_generated_content"
    INTERACTIVE_CAMPAIGNS = "interactive_campaigns"
    LIVE_STREAMING = "live_streaming"
    STORYTELLING = "storytelling"
    GAMIFICATION = "gamification"
    CONTESTS = "contests"
    Q_AND_A_SESSIONS = "q_and_a_sessions"
    VIRTUAL_EVENTS = "virtual_events"


class ContentType(Enum):
    """Types of digital content"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    INFOGRAPHIC = "infographic"
    PODCAST = "podcast"
    LIVE_STREAM = "live_stream"
    INTERACTIVE_MAP = "interactive_map"
    VIRTUAL_TOUR = "virtual_tour"
    STORY = "story"
    MEME = "meme"


class ReputationMetric(Enum):
    """Online reputation metrics"""
    SENTIMENT_SCORE = "sentiment_score"
    BRAND_AWARENESS = "brand_awareness"
    TRUST_INDEX = "trust_index"
    VISIBILITY_SCORE = "visibility_score"
    ENGAGEMENT_QUALITY = "engagement_quality"
    INFLUENCE_REACH = "influence_reach"
    CRISIS_IMPACT = "crisis_impact"
    RECOVERY_SPEED = "recovery_speed"


@dataclass
class InfluenceCampaign:
    """Digital influence campaign"""
    campaign_id: str
    country: str
    campaign_type: InfluenceCampaignType
    name: str
    objectives: List[str]
    start_date: datetime
    end_date: Optional[datetime]
    target_audiences: List[AudienceSegment]
    narrative_strategy: NarrativeStrategy
    engagement_tactics: List[EngagementTactic]
    platforms: List[str]
    budget: Optional[Decimal] = None
    content_pieces: int = 0
    total_reach: int = 0
    total_engagement: int = 0
    conversion_rate: Decimal = Decimal('0')
    success_metrics: Dict[str, Decimal] = field(default_factory=dict)
    key_messages: List[str] = field(default_factory=list)
    coordinating_agencies: List[str] = field(default_factory=list)
    
    def calculate_roi(self) -> Decimal:
        """Calculate return on investment"""
        if not self.budget or self.budget == 0:
            return Decimal('0')
        value = Decimal(self.total_engagement) + (Decimal(self.total_reach) / Decimal('100'))
        return (value / self.budget) * Decimal('100')
    
    def calculate_success_score(self) -> Decimal:
        """Calculate overall campaign success"""
        reach_score = min(Decimal(self.total_reach) / Decimal('1000000'), Decimal('25'))
        engagement_score = min(Decimal(self.total_engagement) / Decimal('100000'), Decimal('25'))
        conversion_score = self.conversion_rate * Decimal('25')
        metric_score = sum(self.success_metrics.values()) / max(len(self.success_metrics), 1)
        metric_score = min(metric_score, Decimal('25'))
        
        return reach_score + engagement_score + conversion_score + metric_score


@dataclass
class AudienceProfile:
    """Target audience profile"""
    segment: AudienceSegment
    country: str
    size_estimate: int
    demographics: Dict[str, any]
    interests: List[str]
    preferred_platforms: List[str]
    language_preferences: List[str]
    active_hours: List[str]
    influencers: List[str]
    sentiment_baseline: Decimal = Decimal('0')
    engagement_propensity: Decimal = Decimal('0')
    
    def calculate_targeting_score(self, campaign: InfluenceCampaign) -> Decimal:
        """Calculate how well campaign targets this audience"""
        score = Decimal('0')
        
        # Platform alignment
        platform_match = len(set(self.preferred_platforms) & set(campaign.platforms))
        score += Decimal(platform_match) * Decimal('20')
        
        # Tactic alignment
        if EngagementTactic.INFLUENCER_PARTNERSHIP in campaign.engagement_tactics and self.influencers:
            score += Decimal('20')
        
        # Audience segment match
        if self.segment in campaign.target_audiences:
            score += Decimal('40')
        
        # Engagement propensity
        score += self.engagement_propensity * Decimal('20')
        
        return min(score, Decimal('100'))


@dataclass
class NarrativeFrame:
    """Narrative framing for digital content"""
    frame_id: str
    country: str
    strategy: NarrativeStrategy
    core_message: str
    supporting_messages: List[str]
    emotional_appeal: str
    evidence_points: List[str]
    visual_elements: List[str]
    language_variants: Dict[str, str]  # Language -> translated message
    target_audiences: List[AudienceSegment]
    effectiveness_score: Decimal = Decimal('0')
    resonance_by_audience: Dict[AudienceSegment, Decimal] = field(default_factory=dict)
    
    def adapt_for_platform(self, platform: str) -> Dict[str, str]:
        """Adapt narrative for specific platform"""
        adaptations = {
            'twitter': self._shorten_message(280),
            'facebook': self._expand_message(),
            'instagram': self._visualize_message(),
            'linkedin': self._professionalize_message(),
        }
        return adaptations.get(platform.lower(), {'message': self.core_message})
    
    def _shorten_message(self, max_chars: int) -> Dict[str, str]:
        """Shorten message for character limits"""
        short_message = self.core_message[:max_chars-3] + "..."
        return {'message': short_message, 'format': 'short'}
    
    def _expand_message(self) -> Dict[str, str]:
        """Expand message with supporting points"""
        expanded = f"{self.core_message}\n\n" + "\n".join(f"• {msg}" for msg in self.supporting_messages[:3])
        return {'message': expanded, 'format': 'expanded'}
    
    def _visualize_message(self) -> Dict[str, str]:
        """Emphasize visual elements"""
        return {
            'message': self.core_message,
            'format': 'visual',
            'visuals': self.visual_elements
        }
    
    def _professionalize_message(self) -> Dict[str, str]:
        """Professional tone for LinkedIn"""
        professional = f"{self.core_message}\n\nKey insights:\n" + "\n".join(self.evidence_points[:3])
        return {'message': professional, 'format': 'professional'}


@dataclass
class DigitalContent:
    """Digital content piece"""
    content_id: str
    campaign: InfluenceCampaign
    content_type: ContentType
    title: str
    description: str
    narrative_frame: NarrativeFrame
    creation_date: datetime
    publish_date: datetime
    platforms: List[str]
    language: str
    target_audience: AudienceSegment
    creator: str
    views: int = 0
    likes: int = 0
    shares: int = 0
    comments: int = 0
    engagement_rate: Decimal = Decimal('0')
    sentiment_score: Decimal = Decimal('0')
    virality_score: Decimal = Decimal('0')
    
    @property
    def total_engagement(self) -> int:
        """Total engagement count"""
        return self.likes + self.shares + self.comments
    
    def calculate_performance(self) -> Dict[str, Decimal]:
        """Calculate content performance metrics"""
        if self.views == 0:
            engagement_rate = Decimal('0')
        else:
            engagement_rate = (Decimal(self.total_engagement) / Decimal(self.views)) * Decimal('100')
        
        share_rate = (Decimal(self.shares) / Decimal(max(self.views, 1))) * Decimal('100')
        
        return {
            'engagement_rate': engagement_rate,
            'share_rate': share_rate,
            'sentiment_score': self.sentiment_score,
            'virality_score': self.virality_score,
        }


@dataclass
class OnlineReputation:
    """Online reputation tracking"""
    country: str
    measurement_date: datetime
    sentiment_score: Decimal  # -100 to 100
    brand_awareness: Decimal  # 0 to 100
    trust_index: Decimal  # 0 to 100
    visibility_score: Decimal  # 0 to 100
    positive_mentions: int
    negative_mentions: int
    neutral_mentions: int
    total_reach: int
    influencer_endorsements: int
    crisis_events: List[str] = field(default_factory=list)
    reputation_trends: Dict[str, Decimal] = field(default_factory=dict)
    
    def calculate_overall_score(self) -> Decimal:
        """Calculate overall reputation score"""
        normalized_sentiment = (self.sentiment_score + Decimal('100')) / Decimal('2')
        
        return (
            normalized_sentiment * Decimal('0.3') +
            self.brand_awareness * Decimal('0.2') +
            self.trust_index * Decimal('0.3') +
            self.visibility_score * Decimal('0.2')
        )
    
    def compare_to_baseline(self, baseline: 'OnlineReputation') -> Dict[str, Decimal]:
        """Compare to baseline reputation"""
        return {
            'sentiment_change': self.sentiment_score - baseline.sentiment_score,
            'awareness_change': self.brand_awareness - baseline.brand_awareness,
            'trust_change': self.trust_index - baseline.trust_index,
            'visibility_change': self.visibility_score - baseline.visibility_score,
        }


class DigitalPublicDiplomacyAnalyzer:
    """
    Analyzes digital public diplomacy campaigns and strategies.
    
    Tracks influence campaigns, audience targeting, narrative construction,
    content performance, and online reputation management.
    """
    
    def __init__(self):
        self.campaigns: Dict[str, InfluenceCampaign] = {}
        self.audience_profiles: Dict[Tuple[str, AudienceSegment], AudienceProfile] = {}
        self.narratives: Dict[str, NarrativeFrame] = {}
        self.content: Dict[str, DigitalContent] = {}
        self.reputations: Dict[Tuple[str, datetime], OnlineReputation] = {}
    
    def track_campaign(self, campaign: InfluenceCampaign) -> None:
        """Track a digital influence campaign"""
        self.campaigns[campaign.campaign_id] = campaign
    
    def create_audience_profile(self, profile: AudienceProfile) -> None:
        """Create audience profile"""
        key = (profile.country, profile.segment)
        self.audience_profiles[key] = profile
    
    def develop_narrative(self, narrative: NarrativeFrame) -> None:
        """Develop narrative framework"""
        self.narratives[narrative.frame_id] = narrative
    
    def publish_content(self, content: DigitalContent) -> None:
        """Publish digital content"""
        self.content[content.content_id] = content
    
    def track_reputation(self, reputation: OnlineReputation) -> None:
        """Track online reputation"""
        key = (reputation.country, reputation.measurement_date)
        self.reputations[key] = reputation
    
    def analyze_campaign_performance(self, campaign_id: str) -> Dict[str, any]:
        """Analyze campaign performance"""
        campaign = self.campaigns.get(campaign_id)
        if not campaign:
            return {}
        
        campaign_content = [c for c in self.content.values() 
                           if c.campaign.campaign_id == campaign_id]
        
        total_views = sum(c.views for c in campaign_content)
        total_engagement = sum(c.total_engagement for c in campaign_content)
        avg_sentiment = (sum(c.sentiment_score for c in campaign_content) / len(campaign_content)
                        if campaign_content else Decimal('0'))
        
        success_score = campaign.calculate_success_score()
        roi = campaign.calculate_roi()
        
        return {
            'campaign_id': campaign_id,
            'name': campaign.name,
            'type': campaign.campaign_type.value,
            'duration_days': (campaign.end_date - campaign.start_date).days if campaign.end_date else None,
            'total_content': len(campaign_content),
            'total_views': total_views,
            'total_engagement': total_engagement,
            'avg_sentiment': float(avg_sentiment),
            'success_score': float(success_score),
            'roi': float(roi) if roi else None,
            'platforms': campaign.platforms,
            'target_audiences': [a.value for a in campaign.target_audiences],
        }
    
    def optimize_audience_targeting(self, campaign_id: str) -> List[Dict[str, any]]:
        """Optimize audience targeting for campaign"""
        campaign = self.campaigns.get(campaign_id)
        if not campaign:
            return []
        
        targeting_scores = []
        
        for (country, segment), profile in self.audience_profiles.items():
            if country == campaign.country:
                score = profile.calculate_targeting_score(campaign)
                targeting_scores.append({
                    'segment': segment.value,
                    'targeting_score': float(score),
                    'size_estimate': profile.size_estimate,
                    'preferred_platforms': profile.preferred_platforms,
                    'recommended': score >= Decimal('70'),
                })
        
        return sorted(targeting_scores, key=lambda x: x['targeting_score'], reverse=True)
    
    def analyze_narrative_effectiveness(self, frame_id: str) -> Dict[str, any]:
        """Analyze narrative frame effectiveness"""
        narrative = self.narratives.get(frame_id)
        if not narrative:
            return {}
        
        # Find content using this narrative
        narrative_content = [c for c in self.content.values() 
                            if c.narrative_frame.frame_id == frame_id]
        
        if not narrative_content:
            return {
                'frame_id': frame_id,
                'message': narrative.core_message,
                'content_count': 0,
                'effectiveness': 0,
            }
        
        avg_engagement = (sum(c.engagement_rate for c in narrative_content) / 
                         len(narrative_content))
        avg_sentiment = (sum(c.sentiment_score for c in narrative_content) / 
                        len(narrative_content))
        
        return {
            'frame_id': frame_id,
            'strategy': narrative.strategy.value,
            'message': narrative.core_message,
            'content_count': len(narrative_content),
            'avg_engagement_rate': float(avg_engagement),
            'avg_sentiment': float(avg_sentiment),
            'effectiveness_score': float(narrative.effectiveness_score),
            'resonance_by_audience': {k.value: float(v) for k, v in narrative.resonance_by_audience.items()},
        }
    
    def compare_content_performance(self, content_type: Optional[ContentType] = None) -> List[Dict[str, any]]:
        """Compare performance across content types"""
        content_list = list(self.content.values())
        
        if content_type:
            content_list = [c for c in content_list if c.content_type == content_type]
        
        performance_data = []
        
        for content in content_list:
            perf = content.calculate_performance()
            performance_data.append({
                'content_id': content.content_id,
                'title': content.title,
                'type': content.content_type.value,
                'platform': content.platforms[0] if content.platforms else None,
                'views': content.views,
                'total_engagement': content.total_engagement,
                'engagement_rate': float(perf['engagement_rate']),
                'share_rate': float(perf['share_rate']),
                'sentiment': float(perf['sentiment_score']),
                'virality': float(perf['virality_score']),
            })
        
        return sorted(performance_data, key=lambda x: x['engagement_rate'], reverse=True)
    
    def track_reputation_trend(self, country: str) -> List[Dict[str, any]]:
        """Track reputation trend over time"""
        country_reps = [(date, rep) for (c, date), rep in self.reputations.items() 
                       if c == country]
        country_reps.sort(key=lambda x: x[0])
        
        trend = []
        for date, rep in country_reps:
            overall_score = rep.calculate_overall_score()
            trend.append({
                'date': date.isoformat(),
                'overall_score': float(overall_score),
                'sentiment': float(rep.sentiment_score),
                'brand_awareness': float(rep.brand_awareness),
                'trust_index': float(rep.trust_index),
                'visibility': float(rep.visibility_score),
                'positive_mentions': rep.positive_mentions,
                'negative_mentions': rep.negative_mentions,
            })
        
        return trend
    
    def detect_reputation_crisis(self, country: str, threshold: Decimal = Decimal('-20')) -> Optional[Dict[str, any]]:
        """Detect reputation crisis"""
        recent_reps = [(date, rep) for (c, date), rep in self.reputations.items() 
                      if c == country]
        recent_reps.sort(key=lambda x: x[0], reverse=True)
        
        if len(recent_reps) < 2:
            return None
        
        current_rep = recent_reps[0][1]
        previous_rep = recent_reps[1][1]
        
        changes = current_rep.compare_to_baseline(previous_rep)
        
        # Check for crisis indicators
        sentiment_drop = changes['sentiment_change'] < threshold
        trust_drop = changes['trust_change'] < threshold
        negative_spike = current_rep.negative_mentions > (previous_rep.negative_mentions * 2)
        
        if sentiment_drop or trust_drop or negative_spike:
            return {
                'country': country,
                'crisis_detected': True,
                'sentiment_change': float(changes['sentiment_change']),
                'trust_change': float(changes['trust_change']),
                'negative_mentions': current_rep.negative_mentions,
                'crisis_events': current_rep.crisis_events,
                'severity': 'high' if sentiment_drop and trust_drop else 'medium',
                'detection_date': recent_reps[0][0].isoformat(),
            }
        
        return None
    
    def recommend_engagement_tactics(self, audience: AudienceSegment, 
                                     campaign_type: InfluenceCampaignType) -> List[EngagementTactic]:
        """Recommend engagement tactics for audience and campaign type"""
        recommendations = []
        
        # Youth audiences
        if audience == AudienceSegment.YOUTH:
            recommendations.extend([
                EngagementTactic.INTERACTIVE_CAMPAIGNS,
                EngagementTactic.GAMIFICATION,
                EngagementTactic.LIVE_STREAMING,
                EngagementTactic.USER_GENERATED_CONTENT,
            ])
        
        # Opinion leaders
        elif audience == AudienceSegment.OPINION_LEADERS:
            recommendations.extend([
                EngagementTactic.INFLUENCER_PARTNERSHIP,
                EngagementTactic.Q_AND_A_SESSIONS,
                EngagementTactic.VIRTUAL_EVENTS,
            ])
        
        # General public
        elif audience in [AudienceSegment.DOMESTIC_PUBLIC, AudienceSegment.FOREIGN_PUBLIC]:
            recommendations.extend([
                EngagementTactic.STORYTELLING,
                EngagementTactic.CONTENT_CREATION,
                EngagementTactic.CONTESTS,
            ])
        
        # Campaign type adjustments
        if campaign_type == InfluenceCampaignType.CRISIS_COMMUNICATION:
            recommendations.insert(0, EngagementTactic.LIVE_STREAMING)
        elif campaign_type == InfluenceCampaignType.CULTURAL_DIPLOMACY:
            recommendations.append(EngagementTactic.VIRTUAL_TOUR)
        
        return recommendations[:5]  # Top 5 recommendations


# Export classes
__all__ = [
    'InfluenceCampaignType',
    'AudienceSegment',
    'NarrativeStrategy',
    'EngagementTactic',
    'ContentType',
    'ReputationMetric',
    'InfluenceCampaign',
    'AudienceProfile',
    'NarrativeFrame',
    'DigitalContent',
    'OnlineReputation',
    'DigitalPublicDiplomacyAnalyzer',
]
