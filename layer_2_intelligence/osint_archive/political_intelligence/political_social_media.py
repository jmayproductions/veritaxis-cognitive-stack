"""
Political Social Media Monitoring Module
Based on: Urdinez F. "R for Political Data Science" Ch 12.4, 13.1

Monitors political social media activity for intelligence gathering:
- Twitter/X political tracking and hashtag analysis
- Influence operation detection
- Political sentiment tracking
- Astroturfing and bot detection
- Social media campaign analysis
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Set


class SocialMediaPlatform(Enum):
    """Social media platforms"""
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    REDDIT = "reddit"
    TIKTOK = "tiktok"


class SentimentScore(Enum):
    """Sentiment classification"""
    VERY_POSITIVE = "very_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"


@dataclass
class PoliticalHashtagAnalysis:
    """
    Analysis of political hashtag usage
    Based on Urdinez Ch 13.1 (Analysis of political hashtags)
    """
    hashtag: str
    platform: SocialMediaPlatform
    analysis_period_start: datetime
    analysis_period_end: datetime
    
    # Usage metrics
    total_uses: int = 0
    unique_users: int = 0
    reach_estimate: int = 0  # Total potential views
    
    # Temporal patterns
    peak_usage_time: Optional[datetime] = None
    usage_trend: str = "stable"  # rising, falling, stable, viral
    
    # User analysis
    top_influencers: List[Dict[str, any]] = field(default_factory=list)  # Users driving hashtag
    bot_percentage: float = 0.0  # Estimated bot activity
    
    # Content analysis
    associated_keywords: List[str] = field(default_factory=list)
    dominant_sentiment: SentimentScore = SentimentScore.NEUTRAL
    sentiment_distribution: Dict[str, float] = field(default_factory=dict)
    
    # Political context
    related_politicians: List[str] = field(default_factory=list)
    related_events: List[str] = field(default_factory=list)
    
    def virality_score(self) -> float:
        """Calculate virality (reach per unique user)"""
        if self.unique_users > 0:
            return self.reach_estimate / self.unique_users
        return 0.0


@dataclass
class SocialMediaCampaign:
    """Political social media campaign tracking"""
    campaign_id: str
    name: str
    organizer: str  # Candidate, party, PAC, etc.
    platform: SocialMediaPlatform
    
    # Timeline
    start_date: datetime
    end_date: Optional[datetime] = None
    
    # Campaign elements
    hashtags_used: List[str] = field(default_factory=list)
    key_messages: List[str] = field(default_factory=list)
    target_demographics: List[str] = field(default_factory=list)
    
    # Performance metrics
    engagement_count: int = 0  # Likes, shares, comments
    reach: int = 0
    conversion_rate: float = 0.0  # If tracking specific action (donations, sign-ups)
    
    # Funding
    estimated_budget: float = 0.0
    paid_promotion: bool = False
    
    # Intelligence flags
    coordination_detected: bool = False  # Coordinated inauthentic behavior
    foreign_actors_involved: bool = False


@dataclass
class InfluenceOperationDetector:
    """
    Detect and analyze influence operations
    Identifies coordinated campaigns, bot networks, disinformation
    """
    operation_id: str
    detected_date: datetime
    platform: SocialMediaPlatform
    
    # Operation characteristics
    operation_type: str  # disinformation, amplification, suppression, polarization
    suspected_origin: str = "Unknown"  # Country or organization
    target_audience: str = ""
    
    # Technical indicators
    bot_network_detected: bool = False
    bot_account_ids: List[str] = field(default_factory=list)
    coordination_patterns: List[str] = field(default_factory=list)
    
    # Content analysis
    narratives_pushed: List[str] = field(default_factory=list)
    misinformation_detected: List[str] = field(default_factory=list)
    
    # Impact assessment
    estimated_reach: int = 0
    impact_score: float = 0.0  # 0-100
    
    # Evidence
    sample_posts: List[Dict] = field(default_factory=list)
    technical_artifacts: List[str] = field(default_factory=list)


@dataclass
class AstroturfingDetection:
    """
    Detect astroturfing (fake grassroots campaigns)
    """
    campaign_signature: str
    platform: SocialMediaPlatform
    detection_date: datetime
    
    # Suspicious indicators
    account_creation_burst: bool = False  # Many new accounts created around same time
    identical_messaging: bool = False  # Suspiciously similar posts
    coordinated_timing: bool = False  # Posts at exact same times
    bot_like_behavior: bool = False
    
    # Account characteristics
    suspicious_accounts: List[str] = field(default_factory=list)
    average_account_age_days: float = 0.0
    follower_network_overlap: float = 0.0  # How much accounts follow same people
    
    # Campaign characteristics
    claimed_organizer: str = ""
    actual_organizer: str = ""  # If different from claimed
    
    # Astroturfing confidence score
    confidence_score: float = 0.0  # 0-1
    
    def assess_astroturfing_likelihood(self) -> str:
        """Assess likelihood of astroturfing"""
        if self.confidence_score > 0.8:
            return "Very Likely Astroturfing"
        elif self.confidence_score > 0.6:
            return "Likely Astroturfing"
        elif self.confidence_score > 0.4:
            return "Possible Astroturfing"
        return "Unlikely Astroturfing"


@dataclass
class PoliticalSentimentTracker:
    """Track political sentiment over time"""
    topic: str  # Politician, policy, party, etc.
    platform: SocialMediaPlatform
    tracking_start: datetime
    
    # Sentiment time series
    sentiment_over_time: List[Dict[str, any]] = field(default_factory=list)
    # Format: [{'date': datetime, 'sentiment': float, 'volume': int}, ...]
    
    # Current state
    current_sentiment: float = 0.0  # -1 (very negative) to +1 (very positive)
    current_volume: int = 0  # Mentions per day
    
    # Trend analysis
    sentiment_trend: str = "stable"  # improving, declining, stable
    volatility: float = 0.0  # How much sentiment fluctuates
    
    # Key events correlation
    sentiment_shifts: List[Dict[str, any]] = field(default_factory=list)
    # Format: [{'date': datetime, 'shift': float, 'likely_cause': str}, ...]
    
    def add_sentiment_measurement(self, date: datetime, sentiment: float, volume: int):
        """Add a sentiment data point"""
        self.sentiment_over_time.append({
            'date': date,
            'sentiment': sentiment,
            'volume': volume
        })
        
        self.current_sentiment = sentiment
        self.current_volume = volume
        
        # Update trend if we have enough data
        if len(self.sentiment_over_time) >= 7:
            self._calculate_trend()
    
    def _calculate_trend(self):
        """Calculate sentiment trend from recent data"""
        recent = self.sentiment_over_time[-7:]  # Last 7 data points
        sentiments = [d['sentiment'] for d in recent]
        
        # Simple linear trend
        avg_first_half = sum(sentiments[:3]) / 3
        avg_second_half = sum(sentiments[-3:]) / 3
        
        change = avg_second_half - avg_first_half
        
        if change > 0.1:
            self.sentiment_trend = "improving"
        elif change < -0.1:
            self.sentiment_trend = "declining"
        else:
            self.sentiment_trend = "stable"


@dataclass
class TwitterPoliticalAPI:
    """
    Twitter/X API integration for political data collection
    Based on Urdinez Ch 12.4 (Using APIs and extracting data from Twitter)
    """
    api_authenticated: bool = False
    rate_limit_remaining: int = 0
    
    # Cached data
    cached_tweets: Dict[str, Dict] = field(default_factory=dict)
    cached_users: Dict[str, Dict] = field(default_factory=dict)
    
    def collect_politician_tweets(self, politician_handle: str, count: int = 100) -> List[Dict]:
        """
        Collect recent tweets from a politician
        (Placeholder - actual implementation would use Twitter API)
        """
        # Placeholder implementation
        return [
            {
                'tweet_id': f'TWEET_{i}',
                'text': f'Sample tweet {i}',
                'timestamp': datetime.now(),
                'likes': 100 * i,
                'retweets': 50 * i,
                'replies': 20 * i
            }
            for i in range(min(count, 10))
        ]
    
    def collect_hashtag_tweets(self, hashtag: str, count: int = 500) -> List[Dict]:
        """
        Collect tweets using a specific hashtag
        """
        # Placeholder implementation
        return [
            {
                'tweet_id': f'HASH_TWEET_{i}',
                'text': f'Tweet about #{hashtag}',
                'author': f'user_{i}',
                'timestamp': datetime.now(),
                'engagement': i * 10
            }
            for i in range(min(count, 20))
        ]
    
    def analyze_user_network(self, user_handle: str) -> Dict[str, any]:
        """
        Analyze a user's follower/following network
        """
        # Placeholder implementation
        return {
            'user': user_handle,
            'followers_count': 10000,
            'following_count': 500,
            'follower_following_ratio': 20.0,
            'verified': False,
            'account_age_days': 1825,
            'tweets_per_day': 5.2
        }


class PoliticalSocialMediaMonitor:
    """
    Main monitor for political social media intelligence
    Based on Urdinez Ch 12.4 and Ch 13.1
    """
    
    def __init__(self):
        self.hashtag_analyses: Dict[str, PoliticalHashtagAnalysis] = {}
        self.campaigns: Dict[str, SocialMediaCampaign] = {}
        self.influence_operations: Dict[str, InfluenceOperationDetector] = {}
        self.astroturfing_detections: Dict[str, AstroturfingDetection] = {}
        self.sentiment_trackers: Dict[str, PoliticalSentimentTracker] = {}
        self.twitter_api = TwitterPoliticalAPI()
    
    def analyze_political_hashtag(self, hashtag: str, platform: SocialMediaPlatform,
                                  start_date: datetime, end_date: datetime) -> PoliticalHashtagAnalysis:
        """
        Comprehensive analysis of a political hashtag
        Based on Urdinez Ch 13.1
        """
        # In real implementation, would collect data from API
        # Here we create a sample analysis
        
        analysis = PoliticalHashtagAnalysis(
            hashtag=hashtag,
            platform=platform,
            analysis_period_start=start_date,
            analysis_period_end=end_date,
            total_uses=15000,
            unique_users=8500,
            reach_estimate=2500000,
            usage_trend="viral",
            bot_percentage=12.5,
            dominant_sentiment=SentimentScore.POSITIVE
        )
        
        self.hashtag_analyses[hashtag] = analysis
        return analysis
    
    def detect_bot_networks(self, account_ids: List[str]) -> Dict[str, any]:
        """
        Detect bot networks and coordinated inauthentic behavior
        """
        # Simplified bot detection heuristics
        bot_indicators = {}
        
        for account_id in account_ids:
            # Placeholder - real implementation would analyze:
            # - Posting frequency patterns
            # - Content similarity
            # - Account metadata
            # - Network patterns
            
            bot_score = 0.0
            indicators = []
            
            # Simulate some detection logic
            if account_id.startswith('bot_'):
                bot_score = 0.85
                indicators.append('Suspicious account pattern')
                indicators.append('High posting frequency')
            
            bot_indicators[account_id] = {
                'bot_probability': bot_score,
                'indicators': indicators,
                'classification': 'Likely Bot' if bot_score > 0.7 else 'Likely Human'
            }
        
        return bot_indicators
    
    def track_campaign_performance(self, campaign_id: str) -> Dict[str, any]:
        """
        Track performance metrics for a social media campaign
        """
        campaign = self.campaigns.get(campaign_id)
        if not campaign:
            return {}
        
        # Calculate metrics
        engagement_rate = (campaign.engagement_count / max(campaign.reach, 1)) * 100
        
        performance = {
            'campaign_id': campaign_id,
            'name': campaign.name,
            'duration_days': (campaign.end_date - campaign.start_date).days if campaign.end_date else 0,
            'total_reach': campaign.reach,
            'total_engagement': campaign.engagement_count,
            'engagement_rate': f'{engagement_rate:.2f}%',
            'conversion_rate': f'{campaign.conversion_rate:.2f}%',
            'hashtags': campaign.hashtags_used,
            'flags': []
        }
        
        if campaign.coordination_detected:
            performance['flags'].append('Coordinated behavior detected')
        if campaign.foreign_actors_involved:
            performance['flags'].append('Foreign actor involvement suspected')
        
        return performance
    
    def detect_influence_operation(self, hashtags: List[str], keywords: List[str]) -> Optional[InfluenceOperationDetector]:
        """
        Detect potential influence operations based on pattern analysis
        """
        # Simplified detection - real implementation would use ML/pattern recognition
        
        # Check for suspicious patterns
        suspicious_score = 0.0
        coordination_patterns = []
        
        # Analyze timing patterns, bot activity, narrative consistency
        # This is a placeholder for actual sophisticated detection
        
        if suspicious_score > 0.6:
            operation = InfluenceOperationDetector(
                operation_id=f"INFOP_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                detected_date=datetime.now(),
                platform=SocialMediaPlatform.TWITTER,
                operation_type="amplification",
                coordination_patterns=coordination_patterns,
                impact_score=suspicious_score * 100
            )
            
            self.influence_operations[operation.operation_id] = operation
            return operation
        
        return None
    
    def generate_social_media_intelligence_report(self, politician_id: str) -> Dict[str, any]:
        """
        Generate comprehensive social media intelligence report for a politician
        """
        # Collect all relevant data
        relevant_hashtags = [
            ha for ha in self.hashtag_analyses.values()
            if politician_id in ha.related_politicians
        ]
        
        relevant_campaigns = [
            c for c in self.campaigns.values()
            if politician_id in c.organizer
        ]
        
        sentiment_tracker = self.sentiment_trackers.get(politician_id)
        
        report = {
            'politician_id': politician_id,
            'analysis_date': datetime.now().strftime('%Y-%m-%d'),
            'hashtag_mentions': len(relevant_hashtags),
            'total_social_reach': sum(ha.reach_estimate for ha in relevant_hashtags),
            'active_campaigns': len(relevant_campaigns),
            'current_sentiment': sentiment_tracker.current_sentiment if sentiment_tracker else 0.0,
            'sentiment_trend': sentiment_tracker.sentiment_trend if sentiment_tracker else 'unknown',
            'top_hashtags': [
                {'hashtag': ha.hashtag, 'uses': ha.total_uses, 'sentiment': ha.dominant_sentiment.value}
                for ha in sorted(relevant_hashtags, key=lambda x: x.total_uses, reverse=True)[:5]
            ],
            'risk_flags': []
        }
        
        # Add risk flags
        for ha in relevant_hashtags:
            if ha.bot_percentage > 20:
                report['risk_flags'].append(f'High bot activity on #{ha.hashtag}')
        
        for campaign in relevant_campaigns:
            if campaign.coordination_detected:
                report['risk_flags'].append(f'Coordinated inauthentic behavior in campaign: {campaign.name}')
        
        return report


# Sample data for demonstration
def create_sample_social_media_data() -> PoliticalSocialMediaMonitor:
    """Create sample social media monitoring data"""
    monitor = PoliticalSocialMediaMonitor()
    
    # Create hashtag analysis
    hashtag = PoliticalHashtagAnalysis(
        hashtag="#ElectionIntegrity",
        platform=SocialMediaPlatform.TWITTER,
        analysis_period_start=datetime(2024, 10, 1),
        analysis_period_end=datetime(2024, 10, 31),
        total_uses=45000,
        unique_users=28000,
        reach_estimate=5200000,
        peak_usage_time=datetime(2024, 10, 15, 19, 30),
        usage_trend="viral",
        bot_percentage=8.5,
        associated_keywords=["voting", "fraud", "democracy", "ballots"],
        dominant_sentiment=SentimentScore.NEGATIVE,
        sentiment_distribution={
            "very_positive": 5.0,
            "positive": 15.0,
            "neutral": 25.0,
            "negative": 35.0,
            "very_negative": 20.0
        },
        related_politicians=["POL_SMITH", "POL_JONES"],
        related_events=["Election Debate", "Voting Rights Bill"]
    )
    
    monitor.hashtag_analyses["#ElectionIntegrity"] = hashtag
    
    # Create campaign
    campaign = SocialMediaCampaign(
        campaign_id="CAMP_001",
        name="Get Out The Vote 2024",
        organizer="Democratic Party",
        platform=SocialMediaPlatform.TWITTER,
        start_date=datetime(2024, 9, 1),
        end_date=datetime(2024, 11, 5),
        hashtags_used=["#Vote2024", "#YourVoteMatters", "#Democracy"],
        key_messages=["Register to vote", "Early voting available", "Make your voice heard"],
        target_demographics=["18-35 age group", "Urban voters"],
        engagement_count=250000,
        reach=3500000,
        conversion_rate=4.2,
        estimated_budget=500000.0,
        paid_promotion=True
    )
    
    monitor.campaigns["CAMP_001"] = campaign
    
    # Create sentiment tracker
    sentiment = PoliticalSentimentTracker(
        topic="Healthcare Reform",
        platform=SocialMediaPlatform.TWITTER,
        tracking_start=datetime(2024, 1, 1),
        current_sentiment=0.15,
        current_volume=8500,
        sentiment_trend="improving"
    )
    
    # Add some historical data
    for i in range(10):
        date = datetime(2024, 1, 1 + i*3)
        sent = -0.2 + (i * 0.04)  # Improving trend
        vol = 5000 + (i * 300)
        sentiment.add_sentiment_measurement(date, sent, vol)
    
    monitor.sentiment_trackers["Healthcare Reform"] = sentiment
    
    return monitor
