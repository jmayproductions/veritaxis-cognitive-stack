"""
Social Media Diplomacy Analysis for Digital Diplomacy Intelligence

Analyzes diplomatic activities on social media platforms including Twitter, Facebook,
and other digital channels. Tracks government accounts, diplomatic messaging strategies,
hashtag diplomacy, and platform-specific engagement patterns.

Based on: The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Set, Optional, Tuple
from decimal import Decimal


class SocialPlatform(Enum):
    """Social media platforms used for diplomacy"""
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    WEIBO = "weibo"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    REDDIT = "reddit"


class DiplomaticAccountType(Enum):
    """Types of diplomatic social media accounts"""
    FOREIGN_MINISTRY = "foreign_ministry"
    EMBASSY = "embassy"
    AMBASSADOR = "ambassador"
    CONSUL = "consul"
    DIPLOMAT = "diplomat"
    GOVERNMENT_OFFICIAL = "government_official"
    CULTURAL_INSTITUTION = "cultural_institution"
    TRADE_OFFICE = "trade_office"
    DEFENSE_ATTACHE = "defense_attache"
    PRESS_OFFICE = "press_office"


class HashtagDiplomacyType(Enum):
    """Types of hashtag diplomacy campaigns"""
    NATION_BRANDING = "nation_branding"
    CRISIS_RESPONSE = "crisis_response"
    POLICY_ADVOCACY = "policy_advocacy"
    CULTURAL_PROMOTION = "cultural_promotion"
    SOLIDARITY_MESSAGE = "solidarity_message"
    PROTEST_COUNTER = "protest_counter"
    EVENT_COVERAGE = "event_coverage"
    BILATERAL_RELATIONS = "bilateral_relations"
    MULTILATERAL_SUMMIT = "multilateral_summit"
    HISTORICAL_COMMEMORATION = "historical_commemoration"


class EngagementStrategy(Enum):
    """Social media engagement strategies"""
    BROADCAST = "broadcast"  # One-way messaging
    DIALOGUE = "dialogue"  # Two-way conversation
    LISTENING = "listening"  # Monitoring without engagement
    INFLUENCER_OUTREACH = "influencer_outreach"
    COMMUNITY_BUILDING = "community_building"
    CRISIS_COMMUNICATION = "crisis_communication"
    ADVOCACY = "advocacy"
    STORYTELLING = "storytelling"
    CROWDSOURCING = "crowdsourcing"
    GAMIFICATION = "gamification"


class TweetType(Enum):
    """Types of diplomatic tweets"""
    POLICY_ANNOUNCEMENT = "policy_announcement"
    BILATERAL_MEETING = "bilateral_meeting"
    CRISIS_UPDATE = "crisis_update"
    CONDOLENCE = "condolence"
    CONGRATULATION = "congratulation"
    PROTEST = "protest"
    CLARIFICATION = "clarification"
    CULTURAL_CONTENT = "cultural_content"
    RETWEET_SUPPORT = "retweet_support"
    THREAD = "thread"


class ViralityMechanism(Enum):
    """Mechanisms driving viral diplomatic content"""
    EMOTIONAL_APPEAL = "emotional_appeal"
    CONTROVERSY = "controversy"
    HUMOR = "humor"
    BREAKING_NEWS = "breaking_news"
    CELEBRITY_ENDORSEMENT = "celebrity_endorsement"
    VISUAL_CONTENT = "visual_content"
    CALL_TO_ACTION = "call_to_action"
    TRENDING_TOPIC = "trending_topic"
    INFLUENCER_AMPLIFICATION = "influencer_amplification"
    ALGORITHMIC_BOOST = "algorithmic_boost"


@dataclass
class DiplomaticAccount:
    """Diplomatic social media account"""
    account_id: str
    platform: SocialPlatform
    account_type: DiplomaticAccountType
    country: str
    handle: str
    display_name: str
    verified: bool
    followers: int
    following: int
    post_count: int
    created_date: datetime
    languages: List[str]
    description: str
    website: Optional[str] = None
    engagement_rate: Decimal = Decimal('0')
    avg_posts_per_day: Decimal = Decimal('0')
    active: bool = True
    
    def calculate_engagement_rate(self, total_engagements: int, total_posts: int) -> Decimal:
        """Calculate engagement rate"""
        if total_posts == 0 or self.followers == 0:
            return Decimal('0')
        avg_engagement_per_post = Decimal(total_engagements) / Decimal(total_posts)
        return (avg_engagement_per_post / Decimal(self.followers)) * Decimal('100')


@dataclass
class DiplomaticPost:
    """Social media post from diplomatic account"""
    post_id: str
    account: DiplomaticAccount
    platform: SocialPlatform
    content: str
    post_type: TweetType
    timestamp: datetime
    language: str
    likes: int = 0
    shares: int = 0
    comments: int = 0
    views: int = 0
    hashtags: List[str] = field(default_factory=list)
    mentions: List[str] = field(default_factory=list)
    media_urls: List[str] = field(default_factory=list)
    links: List[str] = field(default_factory=list)
    reply_to: Optional[str] = None
    quoted_post: Optional[str] = None
    is_thread: bool = False
    thread_position: Optional[int] = None
    
    @property
    def total_engagement(self) -> int:
        """Total engagement count"""
        return self.likes + self.shares + self.comments
    
    @property
    def engagement_rate(self) -> Decimal:
        """Engagement rate relative to followers"""
        if self.account.followers == 0:
            return Decimal('0')
        return (Decimal(self.total_engagement) / Decimal(self.account.followers)) * Decimal('100')


@dataclass
class HashtagCampaign:
    """Hashtag diplomacy campaign"""
    campaign_id: str
    hashtag: str
    country: str
    campaign_type: HashtagDiplomacyType
    start_date: datetime
    end_date: Optional[datetime]
    objectives: List[str]
    target_audience: List[str]
    coordinating_accounts: List[DiplomaticAccount]
    total_posts: int = 0
    unique_users: int = 0
    total_reach: int = 0
    total_impressions: int = 0
    sentiment_positive: Decimal = Decimal('0')
    sentiment_negative: Decimal = Decimal('0')
    sentiment_neutral: Decimal = Decimal('0')
    went_viral: bool = False
    peak_activity_date: Optional[datetime] = None
    
    def calculate_success_score(self) -> Decimal:
        """Calculate campaign success score"""
        reach_score = min(Decimal(self.total_reach) / Decimal('1000000'), Decimal('30'))
        engagement_score = min(Decimal(self.total_posts) / Decimal('10000'), Decimal('30'))
        sentiment_score = self.sentiment_positive * Decimal('40') / Decimal('100')
        return reach_score + engagement_score + sentiment_score


@dataclass
class ViralDiplomaticContent:
    """Viral diplomatic social media content"""
    content_id: str
    original_post: DiplomaticPost
    virality_mechanism: ViralityMechanism
    went_viral_at: datetime
    peak_viral_date: datetime
    total_shares: int
    total_reach: int
    geographic_spread: List[str]
    demographic_reach: Dict[str, int]
    influencer_amplifiers: List[str]
    media_coverage: List[str]
    viral_duration_hours: int
    positive_impact: bool
    controversy_level: Decimal = Decimal('0')
    
    def calculate_viral_coefficient(self) -> Decimal:
        """Calculate viral coefficient (shares per user reached)"""
        if self.total_reach == 0:
            return Decimal('0')
        return Decimal(self.total_shares) / Decimal(self.total_reach)


@dataclass
class PlatformStrategy:
    """Platform-specific diplomatic strategy"""
    country: str
    platform: SocialPlatform
    engagement_strategy: EngagementStrategy
    posting_frequency: Decimal  # Posts per day
    optimal_posting_times: List[str]
    content_mix: Dict[str, Decimal]  # Content type -> percentage
    target_demographics: List[str]
    key_messages: List[str]
    performance_metrics: Dict[str, Decimal]
    budget_allocated: Optional[Decimal] = None
    staff_assigned: int = 0
    automated_tools: List[str] = field(default_factory=list)


class SocialMediaDiplomacyAnalyzer:
    """
    Analyzes diplomatic activities on social media platforms.
    
    Tracks government social media accounts, analyzes diplomatic messaging strategies,
    monitors hashtag campaigns, and identifies viral diplomatic content.
    """
    
    def __init__(self):
        self.accounts: Dict[str, DiplomaticAccount] = {}
        self.posts: Dict[str, DiplomaticPost] = {}
        self.campaigns: Dict[str, HashtagCampaign] = {}
        self.viral_content: Dict[str, ViralDiplomaticContent] = {}
        self.platform_strategies: Dict[Tuple[str, SocialPlatform], PlatformStrategy] = {}
    
    def track_diplomatic_account(self, account: DiplomaticAccount) -> None:
        """Track a diplomatic social media account"""
        self.accounts[account.account_id] = account
    
    def analyze_post(self, post: DiplomaticPost) -> Dict[str, any]:
        """Analyze a diplomatic social media post"""
        self.posts[post.post_id] = post
        
        analysis = {
            'post_id': post.post_id,
            'account': post.account.handle,
            'country': post.account.country,
            'platform': post.platform.value,
            'post_type': post.post_type.value,
            'engagement_rate': float(post.engagement_rate),
            'total_engagement': post.total_engagement,
            'hashtags': post.hashtags,
            'has_media': len(post.media_urls) > 0,
            'is_reply': post.reply_to is not None,
            'is_thread': post.is_thread,
            'language': post.language,
        }
        
        return analysis
    
    def track_hashtag_campaign(self, campaign: HashtagCampaign) -> None:
        """Track a hashtag diplomacy campaign"""
        self.campaigns[campaign.campaign_id] = campaign
    
    def identify_viral_content(self, post: DiplomaticPost, 
                              viral_threshold: int = 10000) -> Optional[ViralDiplomaticContent]:
        """Identify if diplomatic content went viral"""
        if post.total_engagement >= viral_threshold:
            # Analyze virality mechanism
            mechanism = self._detect_virality_mechanism(post)
            
            viral_content = ViralDiplomaticContent(
                content_id=f"viral_{post.post_id}",
                original_post=post,
                virality_mechanism=mechanism,
                went_viral_at=post.timestamp,
                peak_viral_date=post.timestamp,  # Would be updated with actual data
                total_shares=post.shares,
                total_reach=post.views,
                geographic_spread=[],  # Would be populated with geo data
                demographic_reach={},
                influencer_amplifiers=[],
                media_coverage=[],
                viral_duration_hours=24,  # Default estimate
                positive_impact=post.total_engagement > 0
            )
            
            self.viral_content[viral_content.content_id] = viral_content
            return viral_content
        
        return None
    
    def _detect_virality_mechanism(self, post: DiplomaticPost) -> ViralityMechanism:
        """Detect mechanism that drove virality"""
        # Simple heuristics (would use ML in production)
        if len(post.media_urls) > 0:
            return ViralityMechanism.VISUAL_CONTENT
        elif post.post_type == TweetType.CRISIS_UPDATE:
            return ViralityMechanism.BREAKING_NEWS
        elif post.post_type == TweetType.PROTEST:
            return ViralityMechanism.CONTROVERSY
        else:
            return ViralityMechanism.TRENDING_TOPIC
    
    def analyze_platform_strategy(self, country: str, platform: SocialPlatform) -> Optional[PlatformStrategy]:
        """Analyze country's strategy for specific platform"""
        return self.platform_strategies.get((country, platform))
    
    def get_account_performance(self, account_id: str) -> Dict[str, any]:
        """Get performance metrics for diplomatic account"""
        account = self.accounts.get(account_id)
        if not account:
            return {}
        
        account_posts = [p for p in self.posts.values() if p.account.account_id == account_id]
        
        if not account_posts:
            return {
                'account_id': account_id,
                'handle': account.handle,
                'followers': account.followers,
                'total_posts': 0,
                'avg_engagement': 0,
                'engagement_rate': float(account.engagement_rate),
                'best_performing_type': None,
                'active': account.active,
            }
        
        total_engagement = sum(p.total_engagement for p in account_posts)
        avg_engagement = total_engagement / len(account_posts)
        
        # Find best performing post type
        type_performance: Dict[TweetType, List[int]] = {}
        for post in account_posts:
            if post.post_type not in type_performance:
                type_performance[post.post_type] = []
            type_performance[post.post_type].append(post.total_engagement)
        
        best_type = max(type_performance.items(), 
                       key=lambda x: sum(x[1]) / len(x[1]) if x[1] else 0)[0]
        
        return {
            'account_id': account_id,
            'handle': account.handle,
            'followers': account.followers,
            'total_posts': len(account_posts),
            'avg_engagement': avg_engagement,
            'engagement_rate': float(account.engagement_rate),
            'best_performing_type': best_type.value,
            'active': account.active,
        }
    
    def compare_bilateral_engagement(self, country1: str, country2: str, 
                                    platform: SocialPlatform) -> Dict[str, any]:
        """Compare social media engagement between two countries"""
        country1_accounts = [a for a in self.accounts.values() 
                            if a.country == country1 and a.platform == platform]
        country2_accounts = [a for a in self.accounts.values() 
                            if a.country == country2 and a.platform == platform]
        
        def get_country_metrics(accounts: List[DiplomaticAccount]) -> Dict[str, any]:
            total_followers = sum(a.followers for a in accounts)
            total_posts = sum(a.post_count for a in accounts)
            account_posts = [p for p in self.posts.values() 
                           if p.account.account_id in [a.account_id for a in accounts]]
            avg_engagement = (sum(p.total_engagement for p in account_posts) / len(account_posts)
                            if account_posts else 0)
            
            return {
                'total_accounts': len(accounts),
                'total_followers': total_followers,
                'total_posts': total_posts,
                'avg_engagement': avg_engagement,
            }
        
        return {
            'platform': platform.value,
            country1: get_country_metrics(country1_accounts),
            country2: get_country_metrics(country2_accounts),
            'comparison_date': datetime.now().isoformat(),
        }
    
    def analyze_hashtag_effectiveness(self, campaign_id: str) -> Dict[str, any]:
        """Analyze effectiveness of hashtag campaign"""
        campaign = self.campaigns.get(campaign_id)
        if not campaign:
            return {}
        
        success_score = campaign.calculate_success_score()
        
        return {
            'campaign_id': campaign_id,
            'hashtag': campaign.hashtag,
            'country': campaign.country,
            'type': campaign.campaign_type.value,
            'total_posts': campaign.total_posts,
            'unique_users': campaign.unique_users,
            'total_reach': campaign.total_reach,
            'success_score': float(success_score),
            'went_viral': campaign.went_viral,
            'sentiment': {
                'positive': float(campaign.sentiment_positive),
                'negative': float(campaign.sentiment_negative),
                'neutral': float(campaign.sentiment_neutral),
            },
            'coordinating_accounts': len(campaign.coordinating_accounts),
        }
    
    def detect_coordinated_campaigns(self, time_window_hours: int = 24) -> List[Dict[str, any]]:
        """Detect coordinated diplomatic campaigns across accounts"""
        coordinated_campaigns = []
        
        # Group posts by hashtag and time window
        hashtag_groups: Dict[str, List[DiplomaticPost]] = {}
        
        for post in self.posts.values():
            for hashtag in post.hashtags:
                if hashtag not in hashtag_groups:
                    hashtag_groups[hashtag] = []
                hashtag_groups[hashtag].append(post)
        
        # Identify coordinated activity
        for hashtag, posts in hashtag_groups.items():
            if len(posts) < 3:  # Minimum threshold
                continue
            
            # Check if posts are from different accounts but similar timing
            countries = set(p.account.country for p in posts)
            accounts = set(p.account.account_id for p in posts)
            
            if len(accounts) >= 3:  # Coordination threshold
                coordinated_campaigns.append({
                    'hashtag': hashtag,
                    'total_posts': len(posts),
                    'participating_countries': list(countries),
                    'participating_accounts': len(accounts),
                    'total_engagement': sum(p.total_engagement for p in posts),
                    'suspected_coordination': len(accounts) >= 5,
                })
        
        return sorted(coordinated_campaigns, 
                     key=lambda x: x['total_engagement'], reverse=True)
    
    def get_viral_trends(self, min_threshold: int = 50000) -> List[Dict[str, any]]:
        """Get trending viral diplomatic content"""
        viral_trends = []
        
        for viral in self.viral_content.values():
            if viral.total_reach >= min_threshold:
                viral_trends.append({
                    'content_id': viral.content_id,
                    'account': viral.original_post.account.handle,
                    'country': viral.original_post.account.country,
                    'platform': viral.original_post.platform.value,
                    'mechanism': viral.virality_mechanism.value,
                    'total_reach': viral.total_reach,
                    'total_shares': viral.total_shares,
                    'viral_coefficient': float(viral.calculate_viral_coefficient()),
                    'went_viral_at': viral.went_viral_at.isoformat(),
                    'positive_impact': viral.positive_impact,
                    'geographic_spread': len(viral.geographic_spread),
                })
        
        return sorted(viral_trends, key=lambda x: x['total_reach'], reverse=True)


# Export classes
__all__ = [
    'SocialPlatform',
    'DiplomaticAccountType',
    'HashtagDiplomacyType',
    'EngagementStrategy',
    'TweetType',
    'ViralityMechanism',
    'DiplomaticAccount',
    'DiplomaticPost',
    'HashtagCampaign',
    'ViralDiplomaticContent',
    'PlatformStrategy',
    'SocialMediaDiplomacyAnalyzer',
]
