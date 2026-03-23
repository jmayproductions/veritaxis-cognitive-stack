"""
Module 135: Twitter/X Forensic Analysis Suite
Social media forensics for ESA (Ethical Systems Audit) and NPRS (Narrative Plausibility Rating System)

Purpose: Fingerprint genuine political/ideological stances and track drift over time through
analysis of polarizing tweets, major event responses, and conspiracy theory engagement.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Set
from enum import Enum
import json
import re
from collections import defaultdict, Counter


# ============================================================================
# Enums and Data Classes
# ============================================================================

class PoliticalLeaning(Enum):
    """Political ideology spectrum"""
    FAR_LEFT = "far_left"
    LEFT = "left"
    CENTER_LEFT = "center_left"
    CENTER = "center"
    CENTER_RIGHT = "center_right"
    RIGHT = "right"
    FAR_RIGHT = "far_right"
    LIBERTARIAN = "libertarian"
    AUTHORITARIAN = "authoritarian"
    POPULIST = "populist"
    UNKNOWN = "unknown"


class StanceCategory(Enum):
    """Categories for stance analysis"""
    ECONOMIC = "economic"
    SOCIAL = "social"
    FOREIGN_POLICY = "foreign_policy"
    ENVIRONMENT = "environment"
    IMMIGRATION = "immigration"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    GUN_RIGHTS = "gun_rights"
    ABORTION = "abortion"
    LGBTQ_RIGHTS = "lgbtq_rights"
    CRIMINAL_JUSTICE = "criminal_justice"
    TECHNOLOGY = "technology"
    CONSPIRACY = "conspiracy"
    INSTITUTIONAL_TRUST = "institutional_trust"


class ConspiracyType(Enum):
    """Types of conspiracy theories"""
    ELECTION_FRAUD = "election_fraud"
    COVID_ORIGIN = "covid_origin"
    VACCINE_SAFETY = "vaccine_safety"
    CLIMATE_DENIAL = "climate_denial"
    DEEP_STATE = "deep_state"
    QA = "qanon"
    PIZZAGATE = "pizzagate"
    FLAT_EARTH = "flat_earth"
    CHEMTRAILS = "chemtrails"
    ILLUMINATI = "illuminati"
    NEW_WORLD_ORDER = "new_world_order"
    REPLACEMENT_THEORY = "replacement_theory"
    ANTISEMITIC = "antisemitic"
    SANDY_HOOK_DENIAL = "sandy_hook_denial"
    MOON_LANDING = "moon_landing_hoax"
    BIRTHER = "birther"
    ANTIVAXX = "antivaxx"
    FIVE_G = "5g_conspiracy"
    CHEMTRAILS_GEOENGINEERING = "chemtrails_geoengineering"
    PIZZAGATE_ADRENOCHROME = "pizzagate_adrenochrome"


class SentimentPolarity(Enum):
    """Tweet sentiment"""
    STRONGLY_POSITIVE = "strongly_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    STRONGLY_NEGATIVE = "strongly_negative"
    SARCASTIC = "sarcastic"
    INFLAMMATORY = "inflammatory"


class EventType(Enum):
    """Types of major political events"""
    ELECTION = "election"
    LEGISLATION = "legislation"
    COURT_DECISION = "court_decision"
    SCANDAL = "scandal"
    PROTEST = "protest"
    INTERNATIONAL_CRISIS = "international_crisis"
    NATURAL_DISASTER = "natural_disaster"
    PANDEMIC = "pandemic"
    ECONOMIC_CRISIS = "economic_crisis"
    TERROR_ATTACK = "terror_attack"
    WAR = "war"
    POLICY_CHANGE = "policy_change"


@dataclass
class PoliticalEvent:
    """Major political event for temporal analysis"""
    date: datetime
    name: str
    event_type: EventType
    description: str
    polarizing_keywords: List[str]
    left_narrative: str
    right_narrative: str
    conspiracy_narratives: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Tweet:
    """Tweet data structure"""
    tweet_id: str
    user_id: str
    username: str
    text: str
    timestamp: datetime
    retweet_count: int = 0
    like_count: int = 0
    reply_count: int = 0
    quote_count: int = 0
    hashtags: List[str] = field(default_factory=list)
    mentions: List[str] = field(default_factory=list)
    urls: List[str] = field(default_factory=list)
    is_retweet: bool = False
    is_quote: bool = False
    original_tweet_id: Optional[str] = None
    geolocation: Optional[Dict[str, Any]] = None
    source: str = ""  # e.g., "Twitter for iPhone", "Twitter Web App"
    language: str = "en"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StanceSignal:
    """Individual stance signal from a tweet"""
    tweet: Tweet
    category: StanceCategory
    leaning: PoliticalLeaning
    confidence: float  # 0.0 to 1.0
    keywords_matched: List[str]
    sentiment: SentimentPolarity
    context_score: float  # How well it fits the broader narrative
    conspiracy_flags: List[ConspiracyType] = field(default_factory=list)


@dataclass
class StanceFingerprint:
    """Comprehensive stance profile at a point in time"""
    user_id: str
    username: str
    analysis_date: datetime
    time_period_start: datetime
    time_period_end: datetime
    
    # Stance distributions
    overall_leaning: PoliticalLeaning
    leaning_confidence: float
    category_stances: Dict[StanceCategory, PoliticalLeaning]
    category_confidences: Dict[StanceCategory, float]
    
    # Conspiracy engagement
    conspiracy_exposure: Dict[ConspiracyType, int]  # Count of exposures
    conspiracy_engagement: Dict[ConspiracyType, float]  # Like/retweet rates
    conspiracy_propagation: Dict[ConspiracyType, int]  # Times they spread it
    
    # Behavioral metrics
    polarization_score: float  # 0-1, how extreme/polarized
    consistency_score: float  # 0-1, how consistent across topics
    tribal_alignment_score: float  # 0-1, how much they follow party lines
    nuance_score: float  # 0-1, ability to hold complex views
    
    # Engagement patterns
    avg_tweets_per_day: float
    peak_activity_hours: List[int]
    most_used_hashtags: List[Tuple[str, int]]
    most_mentioned_users: List[Tuple[str, int]]
    most_retweeted_users: List[Tuple[str, int]]
    
    # Signal metadata
    total_tweets_analyzed: int
    signal_count: int
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StanceDrift:
    """Detected drift in political stance over time"""
    user_id: str
    username: str
    start_fingerprint: StanceFingerprint
    end_fingerprint: StanceFingerprint
    time_span_days: int
    
    # Overall drift
    overall_drift_magnitude: float  # 0-1, how much they've drifted
    drift_direction: str  # e.g., "left_to_right", "center_to_extreme"
    
    # Category-specific drift
    category_drifts: Dict[StanceCategory, Tuple[PoliticalLeaning, PoliticalLeaning]]
    
    # Conspiracy drift
    new_conspiracies_adopted: List[ConspiracyType]
    conspiracies_abandoned: List[ConspiracyType]
    conspiracy_intensity_change: float  # Change in conspiracy engagement
    
    # Behavioral drift
    polarization_change: float
    consistency_change: float
    tribal_alignment_change: float
    
    # Trigger events
    potential_trigger_events: List[PoliticalEvent]
    
    # NPRS scores
    narrative_plausibility_start: float  # How coherent their initial narrative was
    narrative_plausibility_end: float  # How coherent their current narrative is
    narrative_shift_plausibility: float  # How plausible the shift is
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ESAReport:
    """Ethical Systems Audit Report"""
    subject_user_id: str
    subject_username: str
    audit_date: datetime
    analysis_period_start: datetime
    analysis_period_end: datetime
    
    # Current stance profile
    current_fingerprint: StanceFingerprint
    
    # Historical drift
    drift_analysis: Optional[StanceDrift]
    
    # Authenticity scores
    authenticity_score: float  # 0-1, genuine vs performative
    bot_likelihood: float  # 0-1, likelihood of being a bot/coordinated
    influence_score: float  # 0-1, how much they influence others
    
    # Red flags
    disinformation_propagation_score: float  # 0-1
    extremism_indicators: List[str]
    manipulation_indicators: List[str]
    
    # NPRS assessment
    narrative_coherence: float  # 0-1, how consistent their worldview is
    narrative_plausibility: float  # 0-1, how plausible their beliefs are
    narrative_stability: float  # 0-1, how stable over time
    
    # Recommendations
    risk_level: str  # "low", "medium", "high", "critical"
    recommendations: List[str]
    
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# Major Political Events Database (2020-2025)
# ============================================================================

MAJOR_POLITICAL_EVENTS = [
    # 2020
    PoliticalEvent(
        date=datetime(2020, 3, 11),
        name="COVID-19 Pandemic Declaration",
        event_type=EventType.PANDEMIC,
        description="WHO declares COVID-19 a pandemic",
        polarizing_keywords=["covid", "pandemic", "lockdown", "mask", "vaccine"],
        left_narrative="Trust science, follow public health guidelines",
        right_narrative="Government overreach, personal freedom",
        conspiracy_narratives=["lab leak", "plandemic", "bill gates", "5g"]
    ),
    PoliticalEvent(
        date=datetime(2020, 5, 25),
        name="George Floyd Death / BLM Protests",
        event_type=EventType.PROTEST,
        description="Murder of George Floyd sparks global protests",
        polarizing_keywords=["blm", "george floyd", "police brutality", "defund", "antifa"],
        left_narrative="Systemic racism must be addressed",
        right_narrative="Law and order, support police",
        conspiracy_narratives=["antifa false flag", "soros funded", "crisis actors"]
    ),
    PoliticalEvent(
        date=datetime(2020, 11, 3),
        name="2020 Presidential Election",
        event_type=EventType.ELECTION,
        description="Biden vs Trump presidential election",
        polarizing_keywords=["election", "biden", "trump", "fraud", "stolen", "dominion"],
        left_narrative="Fair election, democracy defended",
        right_narrative="Election fraud, stolen election",
        conspiracy_narratives=["dominion machines", "ballot dumps", "dead voters", "italy satellites"]
    ),
    PoliticalEvent(
        date=datetime(2021, 1, 6),
        name="January 6 Capitol Riot",
        event_type=EventType.PROTEST,
        description="Storming of US Capitol",
        polarizing_keywords=["jan 6", "capitol", "insurrection", "patriots", "political prisoners"],
        left_narrative="Insurrection, attack on democracy",
        right_narrative="Political prisoners, peaceful protest",
        conspiracy_narratives=["antifa infiltration", "fbi false flag", "pelosi setup"]
    ),
    
    # 2021
    PoliticalEvent(
        date=datetime(2021, 1, 20),
        name="Biden Inauguration",
        event_type=EventType.ELECTION,
        description="Joe Biden sworn in as president",
        polarizing_keywords=["inauguration", "biden", "illegitimate", "unity"],
        left_narrative="Return to normalcy",
        right_narrative="Illegitimate president",
        conspiracy_narratives=["corporation of america", "fake oval office", "body double"]
    ),
    PoliticalEvent(
        date=datetime(2021, 12, 1),
        name="Vaccine Mandates",
        event_type=EventType.POLICY_CHANGE,
        description="Widespread vaccine mandate policies",
        polarizing_keywords=["vaccine mandate", "medical freedom", "unvaccinated", "bodily autonomy"],
        left_narrative="Public health necessity",
        right_narrative="Medical tyranny",
        conspiracy_narratives=["mrna changes dna", "graphene oxide", "microchips", "depopulation"]
    ),
    
    # 2022
    PoliticalEvent(
        date=datetime(2022, 2, 24),
        name="Russia Invades Ukraine",
        event_type=EventType.WAR,
        description="Russian invasion of Ukraine begins",
        polarizing_keywords=["ukraine", "russia", "putin", "zelensky", "nato"],
        left_narrative="Defend democracy, support Ukraine",
        right_narrative="NATO expansion provoked, America first",
        conspiracy_narratives=["biolabs", "hunter biden ukraine", "nato false flag"]
    ),
    PoliticalEvent(
        date=datetime(2022, 6, 24),
        name="Dobbs Decision / Roe v Wade Overturned",
        event_type=EventType.COURT_DECISION,
        description="Supreme Court overturns Roe v Wade",
        polarizing_keywords=["abortion", "roe", "dobbs", "reproductive rights", "pro life"],
        left_narrative="Attack on women's rights",
        right_narrative="Victory for life, states rights",
        conspiracy_narratives=["planned parenthood selling parts", "late term abortion myths"]
    ),
    
    # 2023
    PoliticalEvent(
        date=datetime(2023, 3, 30),
        name="Trump Indictment",
        event_type=EventType.SCANDAL,
        description="First of multiple Trump indictments",
        polarizing_keywords=["trump indictment", "witch hunt", "accountability", "persecution"],
        left_narrative="No one above the law",
        right_narrative="Political persecution, witch hunt",
        conspiracy_narratives=["soros da", "deep state coup", "election interference"]
    ),
    PoliticalEvent(
        date=datetime(2023, 10, 7),
        name="Israel-Hamas War",
        event_type=EventType.WAR,
        description="Hamas attacks Israel, Gaza war begins",
        polarizing_keywords=["israel", "gaza", "hamas", "palestine", "genocide", "hostages"],
        left_narrative="Humanitarian crisis in Gaza",
        right_narrative="Israel's right to defend itself",
        conspiracy_narratives=["false flag", "israel let it happen", "crisis actors"]
    ),
    
    # 2024
    PoliticalEvent(
        date=datetime(2024, 7, 13),
        name="Trump Assassination Attempt",
        event_type=EventType.SCANDAL,
        description="Attempted assassination at Trump rally",
        polarizing_keywords=["trump shooting", "assassination", "secret service", "setup"],
        left_narrative="Violence never acceptable",
        right_narrative="Deep state assassination attempt",
        conspiracy_narratives=["inside job", "secret service stood down", "crisis actors"]
    ),
    PoliticalEvent(
        date=datetime(2024, 11, 5),
        name="2024 Presidential Election",
        event_type=EventType.ELECTION,
        description="2024 Presidential election",
        polarizing_keywords=["election 2024", "trump", "harris", "biden"],
        left_narrative="Democracy defended",
        right_narrative="Make America great again",
        conspiracy_narratives=["election fraud 2.0", "mail in ballots", "dominion"]
    ),
]


# ============================================================================
# Polarizing Keywords Database
# ============================================================================

POLARIZING_KEYWORDS = {
    # Left-leaning indicators
    "left": [
        "systemic racism", "white privilege", "defund police", "medicare for all",
        "living wage", "climate crisis", "reproductive rights", "lgbtq rights",
        "tax the rich", "wealth inequality", "universal healthcare", "green new deal",
        "fascism", "nazism", "resist", "impeach", "insurrection", "sedition"
    ],
    
    # Right-leaning indicators
    "right": [
        "law and order", "back the blue", "illegal immigrants", "border security",
        "second amendment", "religious freedom", "pro life", "traditional values",
        "free market", "socialism", "communism", "fake news", "mainstream media",
        "deep state", "america first", "maga", "drain the swamp", "patriot"
    ],
    
    # Conspiracy indicators
    "conspiracy": [
        "plandemic", "scamdemic", "big pharma", "vaxxed", "unvaxxed", "mrna",
        "graphene oxide", "5g conspiracy", "chemtrails", "new world order",
        "illuminati", "lizard people", "adrenochrome", "cabal", "satanic",
        "false flag", "crisis actors", "soros", "gates", "agenda 21", "agenda 2030",
        "qanon", "wwg1wga", "the storm", "great reset", "wef", "klaus schwab",
        "replacement theory", "white genocide", "globalists", "deep state cabal"
    ]
}


# ============================================================================
# Module 135: Twitter Forensic Analysis Module
# ============================================================================

class TwitterForensicAnalyzer:
    """
    Module 135: Twitter/X Forensic Analysis
    
    Analyzes Twitter activity to fingerprint genuine political stances and track
    ideological drift over time for ESA (Ethical Systems Audit) and NPRS
    (Narrative Plausibility Rating System).
    
    Key Features:
    - Stance fingerprinting across 14 political categories
    - Conspiracy theory engagement tracking (20+ conspiracy types)
    - Temporal drift analysis with event correlation
    - NPRS narrative plausibility scoring
    - ESA ethical systems audit reporting
    - Polarization and extremism detection
    - Bot/manipulation detection
    """
    
    def __init__(self):
        self.events = MAJOR_POLITICAL_EVENTS
        self.keywords = POLARIZING_KEYWORDS
        self.stance_classifiers = self._initialize_classifiers()
        self.conspiracy_patterns = self._initialize_conspiracy_patterns()
    
    def _initialize_classifiers(self) -> Dict[StanceCategory, Dict]:
        """Initialize stance classification rules"""
        return {
            StanceCategory.ECONOMIC: {
                "left_keywords": ["tax the rich", "wealth tax", "universal basic income", "living wage"],
                "right_keywords": ["free market", "lower taxes", "deregulation", "small government"]
            },
            StanceCategory.SOCIAL: {
                "left_keywords": ["lgbtq rights", "trans rights", "marriage equality", "diversity"],
                "right_keywords": ["traditional values", "family values", "religious freedom", "woke"]
            },
            StanceCategory.IMMIGRATION: {
                "left_keywords": ["pathway to citizenship", "dreamers", "sanctuary", "asylum"],
                "right_keywords": ["border wall", "illegal aliens", "deportation", "border security"]
            },
            # ... more categories
        }
    
    def _initialize_conspiracy_patterns(self) -> Dict[ConspiracyType, List[str]]:
        """Initialize conspiracy theory detection patterns"""
        return {
            ConspiracyType.ELECTION_FRAUD: [
                "stolen election", "dominion", "ballot dump", "dead voters",
                "stop the steal", "kraken", "italy satellites"
            ],
            ConspiracyType.COVID_ORIGIN: [
                "lab leak", "wuhan lab", "gain of function", "fauci created"
            ],
            ConspiracyType.VACCINE_SAFETY: [
                "vaxx death", "mrna poison", "graphene oxide", "blood clots",
                "died suddenly", "vaccine injury", "experimental gene therapy"
            ],
            ConspiracyType.QA: [
                "qanon", "q drop", "wwg1wga", "the storm", "great awakening",
                "white hats", "military tribunals"
            ],
            ConspiracyType.DEEP_STATE: [
                "deep state", "shadow government", "unelected bureaucrats",
                "administrative state", "swamp creatures"
            ],
            # ... more conspiracy types
        }
    
    def analyze_tweet(self, tweet: Tweet) -> List[StanceSignal]:
        """Analyze a single tweet for stance signals"""
        signals = []
        text_lower = tweet.text.lower()
        
        # Check each category
        for category, classifiers in self.stance_classifiers.items():
            left_matches = [kw for kw in classifiers.get("left_keywords", []) if kw in text_lower]
            right_matches = [kw for kw in classifiers.get("right_keywords", []) if kw in text_lower]
            
            if left_matches:
                confidence = min(len(left_matches) * 0.3, 0.9)
                signal = StanceSignal(
                    tweet=tweet,
                    category=category,
                    leaning=PoliticalLeaning.LEFT,
                    confidence=confidence,
                    keywords_matched=left_matches,
                    sentiment=self._analyze_sentiment(tweet.text),
                    context_score=self._calculate_context_score(tweet, left_matches)
                )
                signal.conspiracy_flags = self._detect_conspiracies(tweet)
                signals.append(signal)
            
            elif right_matches:
                confidence = min(len(right_matches) * 0.3, 0.9)
                signal = StanceSignal(
                    tweet=tweet,
                    category=category,
                    leaning=PoliticalLeaning.RIGHT,
                    confidence=confidence,
                    keywords_matched=right_matches,
                    sentiment=self._analyze_sentiment(tweet.text),
                    context_score=self._calculate_context_score(tweet, right_matches)
                )
                signal.conspiracy_flags = self._detect_conspiracies(tweet)
                signals.append(signal)
        
        return signals
    
    def _detect_conspiracies(self, tweet: Tweet) -> List[ConspiracyType]:
        """Detect conspiracy theory engagement in tweet"""
        detected = []
        text_lower = tweet.text.lower()
        
        for conspiracy_type, patterns in self.conspiracy_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                detected.append(conspiracy_type)
        
        return detected
    
    def _analyze_sentiment(self, text: str) -> SentimentPolarity:
        """Analyze tweet sentiment"""
        # Simplified sentiment analysis
        text_lower = text.lower()
        
        inflammatory_words = ["hate", "destroy", "kill", "traitor", "enemy", "scum"]
        if any(word in text_lower for word in inflammatory_words):
            return SentimentPolarity.INFLAMMATORY
        
        positive_words = ["great", "love", "support", "agree", "excellent"]
        negative_words = ["terrible", "awful", "hate", "disgust", "shame"]
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count + 2:
            return SentimentPolarity.STRONGLY_POSITIVE
        elif positive_count > negative_count:
            return SentimentPolarity.POSITIVE
        elif negative_count > positive_count + 2:
            return SentimentPolarity.STRONGLY_NEGATIVE
        elif negative_count > positive_count:
            return SentimentPolarity.NEGATIVE
        else:
            return SentimentPolarity.NEUTRAL
    
    def _calculate_context_score(self, tweet: Tweet, matched_keywords: List[str]) -> float:
        """Calculate how well the tweet fits the broader narrative context"""
        # Consider retweet/like ratio, user engagement, etc.
        base_score = 0.5
        
        # Higher engagement = more confident signal
        total_engagement = tweet.retweet_count + tweet.like_count + tweet.reply_count
        if total_engagement > 1000:
            base_score += 0.2
        elif total_engagement > 100:
            base_score += 0.1
        
        # Original tweets are stronger signals than retweets
        if not tweet.is_retweet:
            base_score += 0.1
        
        # Multiple keyword matches = stronger signal
        base_score += min(len(matched_keywords) * 0.05, 0.2)
        
        return min(base_score, 1.0)
    
    def create_stance_fingerprint(
        self,
        user_id: str,
        username: str,
        tweets: List[Tweet],
        time_period_start: datetime,
        time_period_end: datetime
    ) -> StanceFingerprint:
        """Create comprehensive stance fingerprint from tweet collection"""
        
        # Analyze all tweets
        all_signals = []
        for tweet in tweets:
            signals = self.analyze_tweet(tweet)
            all_signals.extend(signals)
        
        # Aggregate by category
        category_stances = {}
        category_confidences = {}
        
        for category in StanceCategory:
            category_signals = [s for s in all_signals if s.category == category]
            if category_signals:
                # Calculate average leaning
                leaning_scores = Counter([s.leaning for s in category_signals])
                dominant_leaning = leaning_scores.most_common(1)[0][0]
                confidence = sum(s.confidence for s in category_signals) / len(category_signals)
                
                category_stances[category] = dominant_leaning
                category_confidences[category] = confidence
            else:
                category_stances[category] = PoliticalLeaning.UNKNOWN
                category_confidences[category] = 0.0
        
        # Overall leaning
        all_leanings = [s.leaning for s in all_signals if s.leaning != PoliticalLeaning.UNKNOWN]
        if all_leanings:
            overall_leaning = Counter(all_leanings).most_common(1)[0][0]
            leaning_confidence = all_leanings.count(overall_leaning) / len(all_leanings)
        else:
            overall_leaning = PoliticalLeaning.UNKNOWN
            leaning_confidence = 0.0
        
        # Conspiracy analysis
        conspiracy_exposure = Counter()
        conspiracy_engagement = defaultdict(list)
        conspiracy_propagation = Counter()
        
        for signal in all_signals:
            for conspiracy in signal.conspiracy_flags:
                conspiracy_exposure[conspiracy] += 1
                
                # Track engagement rate
                total_engagement = (signal.tweet.retweet_count + signal.tweet.like_count)
                conspiracy_engagement[conspiracy].append(total_engagement)
                
                # Propagation (retweets/quotes)
                if signal.tweet.is_retweet or signal.tweet.is_quote:
                    conspiracy_propagation[conspiracy] += 1
        
        # Average engagement per conspiracy
        conspiracy_engagement_avg = {
            c: sum(engagements) / len(engagements) if engagements else 0
            for c, engagements in conspiracy_engagement.items()
        }
        
        # Behavioral metrics
        polarization_score = self._calculate_polarization(all_signals)
        consistency_score = self._calculate_consistency(category_confidences)
        tribal_alignment_score = self._calculate_tribal_alignment(category_stances)
        nuance_score = 1.0 - tribal_alignment_score  # Inverse of tribal alignment
        
        # Activity patterns
        days_span = (time_period_end - time_period_start).days or 1
        avg_tweets_per_day = len(tweets) / days_span
        
        # Hour distribution
        hour_counts = Counter([t.timestamp.hour for t in tweets])
        peak_hours = [h for h, _ in hour_counts.most_common(5)]
        
        # Hashtag/mention analysis
        all_hashtags = Counter([ht for t in tweets for ht in t.hashtags])
        all_mentions = Counter([m for t in tweets for m in t.mentions])
        all_retweets = Counter([t.metadata.get('retweeted_user') for t in tweets 
                               if t.is_retweet and 'retweeted_user' in t.metadata])
        
        return StanceFingerprint(
            user_id=user_id,
            username=username,
            analysis_date=datetime.now(),
            time_period_start=time_period_start,
            time_period_end=time_period_end,
            overall_leaning=overall_leaning,
            leaning_confidence=leaning_confidence,
            category_stances=category_stances,
            category_confidences=category_confidences,
            conspiracy_exposure=dict(conspiracy_exposure),
            conspiracy_engagement=conspiracy_engagement_avg,
            conspiracy_propagation=dict(conspiracy_propagation),
            polarization_score=polarization_score,
            consistency_score=consistency_score,
            tribal_alignment_score=tribal_alignment_score,
            nuance_score=nuance_score,
            avg_tweets_per_day=avg_tweets_per_day,
            peak_activity_hours=peak_hours,
            most_used_hashtags=all_hashtags.most_common(10),
            most_mentioned_users=all_mentions.most_common(10),
            most_retweeted_users=all_retweets.most_common(10),
            total_tweets_analyzed=len(tweets),
            signal_count=len(all_signals)
        )
    
    def _calculate_polarization(self, signals: List[StanceSignal]) -> float:
        """Calculate how polarized/extreme the stances are"""
        if not signals:
            return 0.0
        
        extreme_count = sum(1 for s in signals if s.leaning in [
            PoliticalLeaning.FAR_LEFT, PoliticalLeaning.FAR_RIGHT,
            PoliticalLeaning.AUTHORITARIAN
        ])
        
        inflammatory_count = sum(1 for s in signals 
                                if s.sentiment == SentimentPolarity.INFLAMMATORY)
        
        return min((extreme_count + inflammatory_count) / len(signals), 1.0)
    
    def _calculate_consistency(self, category_confidences: Dict[StanceCategory, float]) -> float:
        """Calculate how consistent stances are across categories"""
        if not category_confidences:
            return 0.0
        
        confidences = [c for c in category_confidences.values() if c > 0]
        if not confidences:
            return 0.0
        
        # Standard deviation of confidences (lower = more consistent)
        import statistics
        if len(confidences) > 1:
            std_dev = statistics.stdev(confidences)
            consistency = 1.0 - min(std_dev, 1.0)
        else:
            consistency = 0.5
        
        return consistency
    
    def _calculate_tribal_alignment(self, category_stances: Dict[StanceCategory, PoliticalLeaning]) -> float:
        """Calculate how much they follow strict party-line stances"""
        if not category_stances:
            return 0.0
        
        # Check if stances align with typical left or right positions
        left_aligned = sum(1 for s in category_stances.values() 
                          if s in [PoliticalLeaning.LEFT, PoliticalLeaning.FAR_LEFT, PoliticalLeaning.CENTER_LEFT])
        right_aligned = sum(1 for s in category_stances.values() 
                           if s in [PoliticalLeaning.RIGHT, PoliticalLeaning.FAR_RIGHT, PoliticalLeaning.CENTER_RIGHT])
        
        total_non_unknown = sum(1 for s in category_stances.values() if s != PoliticalLeaning.UNKNOWN)
        
        if total_non_unknown == 0:
            return 0.0
        
        # High tribal alignment = mostly one side
        max_alignment = max(left_aligned, right_aligned)
        return max_alignment / total_non_unknown
    
    def detect_stance_drift(
        self,
        early_fingerprint: StanceFingerprint,
        late_fingerprint: StanceFingerprint
    ) -> StanceDrift:
        """Detect and quantify ideological drift between two time periods"""
        
        time_span = (late_fingerprint.time_period_end - early_fingerprint.time_period_start).days
        
        # Overall drift magnitude
        overall_drift = self._calculate_drift_magnitude(
            early_fingerprint.overall_leaning,
            late_fingerprint.overall_leaning
        )
        
        # Drift direction
        drift_direction = self._determine_drift_direction(
            early_fingerprint.overall_leaning,
            late_fingerprint.overall_leaning
        )
        
        # Category-specific drifts
        category_drifts = {}
        for category in StanceCategory:
            early_stance = early_fingerprint.category_stances.get(category, PoliticalLeaning.UNKNOWN)
            late_stance = late_fingerprint.category_stances.get(category, PoliticalLeaning.UNKNOWN)
            if early_stance != PoliticalLeaning.UNKNOWN and late_stance != PoliticalLeaning.UNKNOWN:
                category_drifts[category] = (early_stance, late_stance)
        
        # Conspiracy drift
        early_conspiracies = set(early_fingerprint.conspiracy_exposure.keys())
        late_conspiracies = set(late_fingerprint.conspiracy_exposure.keys())
        
        new_conspiracies = list(late_conspiracies - early_conspiracies)
        abandoned_conspiracies = list(early_conspiracies - late_conspiracies)
        
        # Conspiracy intensity change
        early_intensity = sum(early_fingerprint.conspiracy_exposure.values())
        late_intensity = sum(late_fingerprint.conspiracy_exposure.values())
        conspiracy_intensity_change = late_intensity - early_intensity
        
        # NPRS scores
        narrative_plausibility_start = self._calculate_narrative_plausibility(early_fingerprint)
        narrative_plausibility_end = self._calculate_narrative_plausibility(late_fingerprint)
        narrative_shift_plausibility = self._calculate_shift_plausibility(
            early_fingerprint, late_fingerprint, overall_drift
        )
        
        # Find potential trigger events
        trigger_events = self._identify_trigger_events(
            early_fingerprint.time_period_end,
            late_fingerprint.time_period_start
        )
        
        return StanceDrift(
            user_id=early_fingerprint.user_id,
            username=early_fingerprint.username,
            start_fingerprint=early_fingerprint,
            end_fingerprint=late_fingerprint,
            time_span_days=time_span,
            overall_drift_magnitude=overall_drift,
            drift_direction=drift_direction,
            category_drifts=category_drifts,
            new_conspiracies_adopted=new_conspiracies,
            conspiracies_abandoned=abandoned_conspiracies,
            conspiracy_intensity_change=conspiracy_intensity_change,
            polarization_change=late_fingerprint.polarization_score - early_fingerprint.polarization_score,
            consistency_change=late_fingerprint.consistency_score - early_fingerprint.consistency_score,
            tribal_alignment_change=late_fingerprint.tribal_alignment_score - early_fingerprint.tribal_alignment_score,
            potential_trigger_events=trigger_events,
            narrative_plausibility_start=narrative_plausibility_start,
            narrative_plausibility_end=narrative_plausibility_end,
            narrative_shift_plausibility=narrative_shift_plausibility
        )
    
    def _calculate_drift_magnitude(
        self,
        early_leaning: PoliticalLeaning,
        late_leaning: PoliticalLeaning
    ) -> float:
        """Calculate magnitude of drift between two leanings"""
        # Map leanings to a spectrum
        spectrum = {
            PoliticalLeaning.FAR_LEFT: -3,
            PoliticalLeaning.LEFT: -2,
            PoliticalLeaning.CENTER_LEFT: -1,
            PoliticalLeaning.CENTER: 0,
            PoliticalLeaning.CENTER_RIGHT: 1,
            PoliticalLeaning.RIGHT: 2,
            PoliticalLeaning.FAR_RIGHT: 3,
            PoliticalLeaning.LIBERTARIAN: 0,
            PoliticalLeaning.AUTHORITARIAN: 0,
            PoliticalLeaning.POPULIST: 0,
            PoliticalLeaning.UNKNOWN: 0
        }
        
        early_pos = spectrum.get(early_leaning, 0)
        late_pos = spectrum.get(late_leaning, 0)
        
        # Normalize to 0-1
        return min(abs(late_pos - early_pos) / 6, 1.0)
    
    def _determine_drift_direction(
        self,
        early_leaning: PoliticalLeaning,
        late_leaning: PoliticalLeaning
    ) -> str:
        """Determine the direction of ideological drift"""
        if early_leaning == late_leaning:
            return "stable"
        
        left_leanings = [PoliticalLeaning.FAR_LEFT, PoliticalLeaning.LEFT, PoliticalLeaning.CENTER_LEFT]
        right_leanings = [PoliticalLeaning.FAR_RIGHT, PoliticalLeaning.RIGHT, PoliticalLeaning.CENTER_RIGHT]
        
        if early_leaning in left_leanings and late_leaning in right_leanings:
            return "left_to_right"
        elif early_leaning in right_leanings and late_leaning in left_leanings:
            return "right_to_left"
        elif early_leaning == PoliticalLeaning.CENTER:
            if late_leaning in left_leanings:
                return "center_to_left"
            elif late_leaning in right_leanings:
                return "center_to_right"
        elif late_leaning == PoliticalLeaning.CENTER:
            if early_leaning in left_leanings:
                return "left_to_center"
            elif early_leaning in right_leanings:
                return "right_to_center"
        
        return "complex_drift"
    
    def _calculate_narrative_plausibility(self, fingerprint: StanceFingerprint) -> float:
        """Calculate NPRS narrative plausibility score"""
        # High plausibility = coherent, internally consistent worldview
        # Low plausibility = contradictory, incoherent beliefs
        
        plausibility = 0.5  # Base score
        
        # High consistency increases plausibility
        plausibility += fingerprint.consistency_score * 0.2
        
        # High nuance (low tribal alignment) increases plausibility
        plausibility += fingerprint.nuance_score * 0.1
        
        # Conspiracy engagement decreases plausibility
        conspiracy_count = len(fingerprint.conspiracy_exposure)
        plausibility -= min(conspiracy_count * 0.05, 0.3)
        
        # Very high polarization decreases plausibility (extremes are less plausible)
        if fingerprint.polarization_score > 0.8:
            plausibility -= 0.2
        
        return max(0.0, min(plausibility, 1.0))
    
    def _calculate_shift_plausibility(
        self,
        early: StanceFingerprint,
        late: StanceFingerprint,
        drift_magnitude: float
    ) -> float:
        """Calculate how plausible the ideological shift is"""
        # Gradual shifts are more plausible than radical overnight changes
        
        time_span_years = (late.time_period_end - early.time_period_start).days / 365.0
        
        if time_span_years < 0.5:
            # Very rapid shift
            if drift_magnitude > 0.5:
                return 0.2  # Implausible rapid radicalization
            else:
                return 0.6
        elif time_span_years < 2:
            # Medium timeframe
            if drift_magnitude > 0.7:
                return 0.4
            else:
                return 0.7
        else:
            # Long timeframe - most shifts are plausible
            return 0.8
    
    def _identify_trigger_events(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[PoliticalEvent]:
        """Identify major political events during the drift period"""
        return [
            event for event in self.events
            if start_date <= event.date <= end_date
        ]
    
    def generate_esa_report(
        self,
        user_id: str,
        username: str,
        current_fingerprint: StanceFingerprint,
        drift_analysis: Optional[StanceDrift] = None
    ) -> ESAReport:
        """Generate Ethical Systems Audit (ESA) Report"""
        
        # Authenticity score (genuine vs performative)
        authenticity_score = self._calculate_authenticity(current_fingerprint)
        
        # Bot likelihood
        bot_likelihood = self._calculate_bot_likelihood(current_fingerprint)
        
        # Influence score
        influence_score = self._calculate_influence_score(current_fingerprint)
        
        # Disinformation propagation
        disinfo_score = self._calculate_disinformation_score(current_fingerprint)
        
        # Extremism indicators
        extremism_indicators = self._identify_extremism_indicators(current_fingerprint)
        
        # Manipulation indicators
        manipulation_indicators = self._identify_manipulation_indicators(current_fingerprint, bot_likelihood)
        
        # NPRS assessment
        narrative_coherence = current_fingerprint.consistency_score
        narrative_plausibility = self._calculate_narrative_plausibility(current_fingerprint)
        narrative_stability = 1.0 - (drift_analysis.overall_drift_magnitude if drift_analysis else 0.0)
        
        # Risk assessment
        risk_level = self._assess_risk_level(
            extremism_indicators, manipulation_indicators, disinfo_score
        )
        
        # Recommendations
        recommendations = self._generate_recommendations(
            current_fingerprint, drift_analysis, risk_level
        )
        
        return ESAReport(
            subject_user_id=user_id,
            subject_username=username,
            audit_date=datetime.now(),
            analysis_period_start=current_fingerprint.time_period_start,
            analysis_period_end=current_fingerprint.time_period_end,
            current_fingerprint=current_fingerprint,
            drift_analysis=drift_analysis,
            authenticity_score=authenticity_score,
            bot_likelihood=bot_likelihood,
            influence_score=influence_score,
            disinformation_propagation_score=disinfo_score,
            extremism_indicators=extremism_indicators,
            manipulation_indicators=manipulation_indicators,
            narrative_coherence=narrative_coherence,
            narrative_plausibility=narrative_plausibility,
            narrative_stability=narrative_stability,
            risk_level=risk_level,
            recommendations=recommendations
        )
    
    def _calculate_authenticity(self, fingerprint: StanceFingerprint) -> float:
        """Calculate how authentic/genuine vs performative the user appears"""
        authenticity = 0.5
        
        # High nuance = more authentic
        authenticity += fingerprint.nuance_score * 0.2
        
        # Consistent over time = more authentic
        authenticity += fingerprint.consistency_score * 0.2
        
        # Not just retweeting = more authentic
        original_tweet_ratio = 1.0  # Would calculate from tweet data
        authenticity += original_tweet_ratio * 0.1
        
        return min(authenticity, 1.0)
    
    def _calculate_bot_likelihood(self, fingerprint: StanceFingerprint) -> float:
        """Calculate likelihood of being a bot or coordinated account"""
        bot_score = 0.0
        
        # Very high tweet frequency
        if fingerprint.avg_tweets_per_day > 50:
            bot_score += 0.3
        elif fingerprint.avg_tweets_per_day > 100:
            bot_score += 0.5
        
        # Extremely consistent tribal alignment (too perfect)
        if fingerprint.tribal_alignment_score > 0.95:
            bot_score += 0.2
        
        # Mostly retweets
        # Would check retweet ratio from actual data
        
        return min(bot_score, 1.0)
    
    def _calculate_influence_score(self, fingerprint: StanceFingerprint) -> float:
        """Calculate how influential the user is"""
        # Based on retweet/mention frequency by others
        # This would use follower count and engagement metrics
        # Simplified for now
        return 0.5
    
    def _calculate_disinformation_score(self, fingerprint: StanceFingerprint) -> float:
        """Calculate disinformation propagation score"""
        disinfo_score = 0.0
        
        # Heavy conspiracy engagement
        conspiracy_count = len(fingerprint.conspiracy_exposure)
        disinfo_score += min(conspiracy_count * 0.1, 0.5)
        
        # High propagation of conspiracies
        total_propagation = sum(fingerprint.conspiracy_propagation.values())
        disinfo_score += min(total_propagation * 0.01, 0.3)
        
        return min(disinfo_score, 1.0)
    
    def _identify_extremism_indicators(self, fingerprint: StanceFingerprint) -> List[str]:
        """Identify extremism red flags"""
        indicators = []
        
        if fingerprint.polarization_score > 0.8:
            indicators.append("High polarization score")
        
        if fingerprint.overall_leaning in [PoliticalLeaning.FAR_LEFT, PoliticalLeaning.FAR_RIGHT]:
            indicators.append(f"Extreme leaning: {fingerprint.overall_leaning.value}")
        
        # Check for specific dangerous conspiracies
        dangerous_conspiracies = [
            ConspiracyType.REPLACEMENT_THEORY,
            ConspiracyType.ANTISEMITIC,
            ConspiracyType.QA
        ]
        for conspiracy in dangerous_conspiracies:
            if conspiracy in fingerprint.conspiracy_exposure:
                indicators.append(f"Engagement with: {conspiracy.value}")
        
        return indicators
    
    def _identify_manipulation_indicators(
        self,
        fingerprint: StanceFingerprint,
        bot_likelihood: float
    ) -> List[str]:
        """Identify manipulation/inauthentic behavior indicators"""
        indicators = []
        
        if bot_likelihood > 0.5:
            indicators.append("High bot likelihood score")
        
        if fingerprint.tribal_alignment_score > 0.9:
            indicators.append("Suspiciously perfect tribal alignment")
        
        if fingerprint.avg_tweets_per_day > 100:
            indicators.append("Abnormally high tweet frequency")
        
        return indicators
    
    def _assess_risk_level(
        self,
        extremism_indicators: List[str],
        manipulation_indicators: List[str],
        disinfo_score: float
    ) -> str:
        """Assess overall risk level"""
        risk_score = 0
        
        risk_score += len(extremism_indicators) * 10
        risk_score += len(manipulation_indicators) * 5
        risk_score += disinfo_score * 20
        
        if risk_score >= 40:
            return "critical"
        elif risk_score >= 25:
            return "high"
        elif risk_score >= 10:
            return "medium"
        else:
            return "low"
    
    def _generate_recommendations(
        self,
        fingerprint: StanceFingerprint,
        drift_analysis: Optional[StanceDrift],
        risk_level: str
    ) -> List[str]:
        """Generate ESA recommendations"""
        recommendations = []
        
        if risk_level in ["high", "critical"]:
            recommendations.append("⚠️ Enhanced monitoring recommended")
            recommendations.append("Review for potential platform policy violations")
        
        if len(fingerprint.conspiracy_exposure) > 5:
            recommendations.append("High conspiracy engagement - consider fact-checking interventions")
        
        if fingerprint.polarization_score > 0.8:
            recommendations.append("Extreme polarization detected - risk of radicalization")
        
        if drift_analysis and drift_analysis.overall_drift_magnitude > 0.7:
            recommendations.append(f"Significant ideological drift detected: {drift_analysis.drift_direction}")
            recommendations.append("Investigate potential manipulation or radicalization")
        
        if fingerprint.nuance_score < 0.3:
            recommendations.append("Low nuance score - rigid ideological thinking")
        
        return recommendations


__all__ = [
    # Enums
    'PoliticalLeaning',
    'StanceCategory',
    'ConspiracyType',
    'SentimentPolarity',
    'EventType',
    
    # Data Classes
    'PoliticalEvent',
    'Tweet',
    'StanceSignal',
    'StanceFingerprint',
    'StanceDrift',
    'ESAReport',
    
    # Module
    'TwitterForensicAnalyzer',
    
    # Constants
    'MAJOR_POLITICAL_EVENTS',
    'POLARIZING_KEYWORDS',
]
