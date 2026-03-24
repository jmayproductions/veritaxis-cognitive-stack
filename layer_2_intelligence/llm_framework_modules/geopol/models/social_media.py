"""
Social Media Data Models
=======================

Models for social media analysis, bot detection, and claim verification.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class Platform(Enum):
    """Supported social media platforms"""
    TWITTER_X = "twitter_x"
    META_FACEBOOK = "meta_facebook"
    META_INSTAGRAM = "meta_instagram"
    WEIBO = "weibo"
    TELEGRAM = "telegram"
    WECHAT = "wechat"
    TIKTOK = "tiktok"
    YOUTUBE = "youtube"
    LINKEDIN = "linkedin"
    REDDIT = "reddit"
    VK = "vk"
    OTHER = "other"


class SentimentType(Enum):
    """Sentiment classification"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class BotType(Enum):
    """Types of bot accounts"""
    LEGITIMATE_BOT = "legitimate_bot"
    AMPLIFICATION_BOT = "amplification_bot"
    DISINFORMATION_BOT = "disinformation_bot"
    SPAM_BOT = "spam_bot"
    LLM_BOT = "llm_bot"
    UNKNOWN = "unknown"


@dataclass
class SentimentAnalysis:
    """Sentiment analysis results"""
    overall_sentiment: SentimentType
    positive_score: float = 0.0  # 0-1
    negative_score: float = 0.0  # 0-1
    neutral_score: float = 0.0  # 0-1
    
    # Cultural sentiment
    cultural_sentiment_scores: Dict[str, float] = field(default_factory=dict)
    cross_cultural_alignment: Optional[float] = None
    
    # Narrative tracking
    dominant_narratives: List[str] = field(default_factory=list)
    narrative_shift_detected: bool = False
    
    def to_dict(self) -> Dict:
        return {
            "overall_sentiment": self.overall_sentiment.value,
            "positive_score": self.positive_score,
            "negative_score": self.negative_score,
            "neutral_score": self.neutral_score,
            "cultural_sentiment_scores": self.cultural_sentiment_scores,
            "cross_cultural_alignment": self.cross_cultural_alignment,
            "dominant_narratives": self.dominant_narratives,
            "narrative_shift_detected": self.narrative_shift_detected
        }


@dataclass
class BotDetectionResult:
    """Bot detection analysis for account"""
    account_id: str
    platform: Platform
    
    is_bot: bool = False
    bot_type: BotType = BotType.UNKNOWN
    confidence: float = 0.0  # 0-1
    
    # Detection metrics
    botometer_score: Optional[float] = None  # 0-1
    llm_bot_probability: Optional[float] = None
    gnn_clustering_score: Optional[float] = None
    
    # Behavioral indicators
    posting_frequency: Optional[float] = None  # posts per day
    retweet_ratio: Optional[float] = None
    automation_indicators: List[str] = field(default_factory=list)
    
    # Network analysis
    follower_authenticity: Optional[float] = None
    network_centrality: Optional[float] = None
    
    detection_timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            "account_id": self.account_id,
            "platform": self.platform.value,
            "is_bot": self.is_bot,
            "bot_type": self.bot_type.value,
            "confidence": self.confidence,
            "botometer_score": self.botometer_score,
            "llm_bot_probability": self.llm_bot_probability,
            "gnn_clustering_score": self.gnn_clustering_score,
            "posting_frequency": self.posting_frequency,
            "retweet_ratio": self.retweet_ratio,
            "automation_indicators": self.automation_indicators,
            "follower_authenticity": self.follower_authenticity,
            "network_centrality": self.network_centrality,
            "detection_timestamp": self.detection_timestamp.isoformat()
        }


@dataclass
class ClaimVerification:
    """Claim verification result"""
    claim_id: str
    claim_text: str
    
    verification_status: str  # VERIFIED, FALSE, MISLEADING, UNVERIFIED, DISPUTED
    confidence: float = 0.0
    
    # Evidence
    supporting_sources: List[str] = field(default_factory=list)
    contradicting_sources: List[str] = field(default_factory=list)
    fact_check_links: List[str] = field(default_factory=list)
    
    # Forensic analysis
    authenticity_score: Optional[float] = None
    deepfake_probability: Optional[float] = None
    manipulation_detected: bool = False
    
    # Verification tools used
    verification_tools: List[str] = field(default_factory=list)  # FireAnt, Deepware, etc.
    zkp_verified: bool = False
    
    verification_timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            "claim_id": self.claim_id,
            "claim_text": self.claim_text,
            "verification_status": self.verification_status,
            "confidence": self.confidence,
            "supporting_sources": self.supporting_sources,
            "contradicting_sources": self.contradicting_sources,
            "fact_check_links": self.fact_check_links,
            "authenticity_score": self.authenticity_score,
            "deepfake_probability": self.deepfake_probability,
            "manipulation_detected": self.manipulation_detected,
            "verification_tools": self.verification_tools,
            "zkp_verified": self.zkp_verified,
            "verification_timestamp": self.verification_timestamp.isoformat()
        }


@dataclass
class PlatformAnalysis:
    """Analysis for single platform"""
    platform: Platform
    entity_name: str
    
    # Accounts
    official_accounts: List[str] = field(default_factory=list)
    affiliated_accounts: List[str] = field(default_factory=list)
    
    # Engagement metrics
    total_followers: int = 0
    total_posts: int = 0
    average_engagement_rate: float = 0.0
    reach_estimate: int = 0
    
    # Sentiment
    sentiment: Optional[SentimentAnalysis] = None
    
    # Bot detection
    bot_detections: List[BotDetectionResult] = field(default_factory=list)
    bot_network_size: int = 0
    amplification_factor: float = 1.0
    
    # Claim verification
    claims_verified: List[ClaimVerification] = field(default_factory=list)
    disinformation_rate: float = 0.0
    
    # Real-time monitoring
    engagement_spikes: List[datetime] = field(default_factory=list)
    narrative_shifts: List[Dict[str, Any]] = field(default_factory=list)
    oracle_data_latency: Optional[float] = None  # seconds
    
    # Multilingual
    languages_detected: List[str] = field(default_factory=list)
    translation_accuracy: Optional[float] = None
    
    def calculate_authenticity_score(self) -> float:
        """Calculate content authenticity score (0-100)"""
        if not self.total_posts:
            return 50.0
        
        # Start with baseline
        score = 70.0
        
        # Penalize for bots
        bot_ratio = len(self.bot_detections) / max(len(self.official_accounts) + len(self.affiliated_accounts), 1)
        score -= min(bot_ratio * 30, 30)
        
        # Penalize for disinformation
        score -= min(self.disinformation_rate * 40, 40)
        
        return max(0, min(100, score))
    
    def to_dict(self) -> Dict:
        return {
            "platform": self.platform.value,
            "entity_name": self.entity_name,
            "official_accounts": self.official_accounts,
            "affiliated_accounts": self.affiliated_accounts,
            "total_followers": self.total_followers,
            "total_posts": self.total_posts,
            "average_engagement_rate": self.average_engagement_rate,
            "reach_estimate": self.reach_estimate,
            "sentiment": self.sentiment.to_dict() if self.sentiment else None,
            "bot_detections": [bd.to_dict() for bd in self.bot_detections],
            "bot_network_size": self.bot_network_size,
            "amplification_factor": self.amplification_factor,
            "claims_verified": [cv.to_dict() for cv in self.claims_verified],
            "disinformation_rate": self.disinformation_rate,
            "engagement_spikes": [es.isoformat() for es in self.engagement_spikes],
            "narrative_shifts": self.narrative_shifts,
            "oracle_data_latency": self.oracle_data_latency,
            "languages_detected": self.languages_detected,
            "translation_accuracy": self.translation_accuracy,
            "authenticity_score": self.calculate_authenticity_score()
        }


@dataclass
class SocialMediaProfile:
    """Complete social media profile for entity"""
    entity_name: str
    
    # Platform analyses
    platforms: Dict[Platform, PlatformAnalysis] = field(default_factory=dict)
    
    # Cross-platform metrics
    total_reach: int = 0
    total_engagement: int = 0
    cross_platform_narratives: List[str] = field(default_factory=list)
    
    # Bot networks
    coordinated_bot_networks: List[Dict[str, Any]] = field(default_factory=list)
    total_bots_detected: int = 0
    
    # Disinformation
    disinformation_campaigns: List[Dict[str, Any]] = field(default_factory=list)
    overall_disinformation_score: float = 0.0
    
    # Cultural dynamics
    cultural_engagement_patterns: Dict[str, Any] = field(default_factory=dict)
    cross_cultural_effectiveness: float = 0.0
    
    # Real-time monitoring
    real_time_alerts: List[Dict[str, Any]] = field(default_factory=list)
    monitoring_active: bool = False
    
    def add_platform_analysis(self, analysis: PlatformAnalysis):
        """Add platform analysis to profile"""
        self.platforms[analysis.platform] = analysis
        self._recalculate_totals()
    
    def _recalculate_totals(self):
        """Recalculate cross-platform totals"""
        self.total_reach = sum(p.reach_estimate for p in self.platforms.values())
        self.total_bots_detected = sum(len(p.bot_detections) for p in self.platforms.values())
        
        # Calculate overall disinformation score
        if self.platforms:
            total_disinfo = sum(p.disinformation_rate for p in self.platforms.values())
            self.overall_disinformation_score = total_disinfo / len(self.platforms)
    
    def get_platform_analysis(self, platform: Platform) -> Optional[PlatformAnalysis]:
        """Get analysis for specific platform"""
        return self.platforms.get(platform)
    
    def get_high_risk_platforms(self) -> List[Platform]:
        """Get platforms with high disinformation rates"""
        return [
            platform for platform, analysis in self.platforms.items()
            if analysis.disinformation_rate > 0.3
        ]
    
    def to_dict(self) -> Dict:
        return {
            "entity_name": self.entity_name,
            "platforms": {p.value: a.to_dict() for p, a in self.platforms.items()},
            "total_reach": self.total_reach,
            "total_engagement": self.total_engagement,
            "cross_platform_narratives": self.cross_platform_narratives,
            "coordinated_bot_networks": self.coordinated_bot_networks,
            "total_bots_detected": self.total_bots_detected,
            "disinformation_campaigns": self.disinformation_campaigns,
            "overall_disinformation_score": self.overall_disinformation_score,
            "cultural_engagement_patterns": self.cultural_engagement_patterns,
            "cross_cultural_effectiveness": self.cross_cultural_effectiveness,
            "real_time_alerts": self.real_time_alerts,
            "monitoring_active": self.monitoring_active
        }
