"""
Twitter Forensics + Reactionary Democracy Integration
=======================================================

Integrates Reactionary Democracy Mainstreaming Analyzer with Twitter Forensics
module for real-time dog whistle detection, mainstreaming velocity tracking, and
coded messaging analysis on social media.

Key Enhancements:
- Real-time dog whistle detection in tweets and threads
- Mainstreaming velocity tracking on Twitter platform
- Coded messaging pattern analysis across political accounts
- Overton window shift indicators from social media discourse
- Racism-populism nexus amplification tracking

Author: Veritaxis OSINT Development
Date: November 4, 2025
Module: Twitter Forensics + Reactionary Democracy Integration
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from enum import Enum

# Import from reactionary democracy analyzer
try:
    from reactionary_democracy_mainstreaming_analyzer import (
        ReactionaryDemocracyMainstreamingAnalyzer,
        DogWhistle,
        DogWhistleType,
        MainstreamingStage
    )
except ImportError:
    pass


# ============================================================================
# TWITTER DATA STRUCTURES
# ============================================================================

@dataclass
class EnhancedTweet:
    """Tweet with reactionary democracy analysis."""
    tweet_id: str
    author: str
    text: str
    timestamp: datetime
    retweet_count: int
    like_count: int
    reply_count: int
    quoted_tweet_id: Optional[str] = None
    
    # Political leaning (from existing Twitter Forensics)
    political_leaning: Optional[str] = None  # FAR_LEFT, LEFT, CENTER, RIGHT, FAR_RIGHT
    
    # RD analysis
    dog_whistles_detected: List[DogWhistle] = field(default_factory=list)
    coded_messaging_score: float = 0.0  # 0.0-1.0
    mainstreaming_contribution: float = 0.0  # How much this tweet contributes to normalization
    virality_risk: float = 0.0  # Likelihood of spreading extremism


@dataclass
class PoliticalAccountProfile:
    """Political Twitter account with RD profiling."""
    username: str
    display_name: str
    follower_count: int
    verified: bool
    account_created: datetime
    
    # Political classification (from Twitter Forensics)
    political_leaning: str
    radicalization_score: float  # Existing metric
    
    # RD enhancement
    dog_whistle_frequency: float = 0.0  # Whistles per 100 tweets
    mainstreaming_activity_score: float = 0.0  # Contribution to extremism normalization
    coded_messaging_sophistication: float = 0.0  # How subtle their dog whistles are
    amplification_network_centrality: float = 0.0  # Role in spreading coded messaging


@dataclass
class MainstreamingVelocityMetrics:
    """Tracks mainstreaming velocity on Twitter platform."""
    topic: str
    measurement_period: str
    
    # Velocity metrics
    fringe_to_mainstream_speed: float = 0.0  # 0.0-1.0
    viral_dog_whistle_count: int = 0  # Dog whistles in viral tweets (>10k engagements)
    normalization_tactic_prevalence: Dict[str, int] = field(default_factory=dict)
    overton_shift_indicators: List[str] = field(default_factory=list)
    
    # Network metrics
    extremist_to_mainstream_bridge_accounts: List[str] = field(default_factory=list)
    mainstream_amplification_of_extremism: float = 0.0


@dataclass
class CodedMessagingNetwork:
    """Network analysis of coded messaging spread."""
    dog_whistle_type: DogWhistleType
    detection_period: str
    
    # Network nodes
    source_accounts: Set[str] = field(default_factory=set)  # Originators
    amplifier_accounts: Set[str] = field(default_factory=set)  # Retweeters
    mainstream_adopter_accounts: Set[str] = field(default_factory=set)  # Non-extremists using whistle
    
    # Network metrics
    average_reach: float = 0.0
    mainstream_penetration: float = 0.0  # % of adopters who are mainstream
    network_density: float = 0.0


# ============================================================================
# INTEGRATION ENGINE
# ============================================================================

class TwitterForensicsRDIntegration:
    """
    Integration engine combining Twitter Forensics with Reactionary Democracy
    Mainstreaming Analyzer.
    
    Provides real-time social media monitoring for dog whistles, mainstreaming
    patterns, and coded messaging networks.
    """
    
    def __init__(self):
        self.rd_analyzer = ReactionaryDemocracyMainstreamingAnalyzer()
        self.analyzed_tweets: List[EnhancedTweet] = []
        self.tracked_accounts: Dict[str, PoliticalAccountProfile] = {}
        self.mainstreaming_metrics: Dict[str, MainstreamingVelocityMetrics] = {}
        self.coded_networks: List[CodedMessagingNetwork] = []
        
        # Caches for performance
        self.recent_dog_whistles: List[Tuple[datetime, DogWhistle, str]] = []  # (time, whistle, author)
        self.viral_threshold = 10000  # Engagement count for "viral"
    
    def analyze_tweet(
        self,
        tweet: EnhancedTweet,
        detect_dog_whistles: bool = True,
        assess_virality_risk: bool = True
    ) -> EnhancedTweet:
        """
        Analyze tweet for dog whistles and mainstreaming indicators.
        
        Args:
            tweet: Tweet to analyze
            detect_dog_whistles: Whether to detect dog whistles
            assess_virality_risk: Whether to assess viral spread risk
            
        Returns:
            Enhanced tweet with RD analysis
        """
        if detect_dog_whistles:
            # Detect dog whistles
            dog_whistles = self.rd_analyzer.detect_dog_whistle(
                text=tweet.text,
                speaker=tweet.author,
                context=f"Twitter - {tweet.political_leaning or 'Unknown leaning'}",
                target_audience=self._infer_target_audience(tweet)
            )
            
            tweet.dog_whistles_detected = dog_whistles
            
            # Calculate coded messaging score
            if dog_whistles:
                avg_confidence = sum(dw.confidence for dw in dog_whistles) / len(dog_whistles)
                tweet.coded_messaging_score = avg_confidence
                
                # Cache recent dog whistles
                for whistle in dog_whistles:
                    self.recent_dog_whistles.append((tweet.timestamp, whistle, tweet.author))
            
            # Calculate mainstreaming contribution
            tweet.mainstreaming_contribution = self._assess_mainstreaming_contribution(tweet)
        
        if assess_virality_risk:
            # Assess viral spread risk
            tweet.virality_risk = self._assess_virality_risk(tweet)
        
        self.analyzed_tweets.append(tweet)
        
        # Update account profile
        if tweet.author in self.tracked_accounts:
            self._update_account_profile(tweet.author, tweet)
        
        return tweet
    
    def analyze_tweet_thread(
        self,
        tweets: List[EnhancedTweet]
    ) -> Dict:
        """
        Analyze entire tweet thread for cumulative dog whistle strategy.
        
        Args:
            tweets: List of tweets in thread (ordered)
            
        Returns:
            Thread analysis with cumulative metrics
        """
        thread_analysis = {
            "thread_length": len(tweets),
            "total_dog_whistles": 0,
            "whistle_types": set(),
            "cumulative_coded_messaging_score": 0.0,
            "mainstreaming_narrative": None,
            "strategic_dog_whistle_placement": []
        }
        
        for i, tweet in enumerate(tweets):
            analyzed_tweet = self.analyze_tweet(tweet)
            
            thread_analysis["total_dog_whistles"] += len(analyzed_tweet.dog_whistles_detected)
            
            for whistle in analyzed_tweet.dog_whistles_detected:
                thread_analysis["whistle_types"].add(whistle.whistle_type.value)
            
            # Check if dog whistles strategically placed (early in thread for engagement)
            if analyzed_tweet.dog_whistles_detected and i < 3:
                thread_analysis["strategic_dog_whistle_placement"].append({
                    "position": i,
                    "whistle_count": len(analyzed_tweet.dog_whistles_detected)
                })
        
        # Calculate cumulative score
        if tweets:
            thread_analysis["cumulative_coded_messaging_score"] = sum(
                t.coded_messaging_score for t in tweets
            ) / len(tweets)
        
        # Assess if thread is building mainstreaming narrative
        if thread_analysis["total_dog_whistles"] >= 3:
            thread_analysis["mainstreaming_narrative"] = "Active mainstreaming strategy detected"
        
        return thread_analysis
    
    def track_political_account(
        self,
        username: str,
        display_name: str,
        follower_count: int,
        verified: bool,
        account_created: datetime,
        political_leaning: str,
        radicalization_score: float
    ) -> PoliticalAccountProfile:
        """
        Track political account for dog whistle usage and mainstreaming activity.
        
        Args:
            username: Twitter username
            display_name: Display name
            follower_count: Follower count
            verified: Whether verified
            account_created: Account creation date
            political_leaning: Political leaning classification
            radicalization_score: Existing radicalization metric
            
        Returns:
            PoliticalAccountProfile
        """
        profile = PoliticalAccountProfile(
            username=username,
            display_name=display_name,
            follower_count=follower_count,
            verified=verified,
            account_created=account_created,
            political_leaning=political_leaning,
            radicalization_score=radicalization_score
        )
        
        # Calculate initial metrics
        profile = self._calculate_account_metrics(profile)
        
        self.tracked_accounts[username] = profile
        return profile
    
    def measure_mainstreaming_velocity(
        self,
        topic: str,
        measurement_period: str,
        relevant_tweets: List[EnhancedTweet]
    ) -> MainstreamingVelocityMetrics:
        """
        Measure velocity of extremism mainstreaming on Twitter for specific topic.
        
        Args:
            topic: Topic being analyzed (e.g., "immigration", "race relations")
            measurement_period: Time period of measurement
            relevant_tweets: Tweets related to topic
            
        Returns:
            MainstreamingVelocityMetrics
        """
        metrics = MainstreamingVelocityMetrics(
            topic=topic,
            measurement_period=measurement_period
        )
        
        # Count viral dog whistles
        for tweet in relevant_tweets:
            total_engagement = tweet.retweet_count + tweet.like_count + tweet.reply_count
            
            if tweet.dog_whistles_detected and total_engagement >= self.viral_threshold:
                metrics.viral_dog_whistle_count += len(tweet.dog_whistles_detected)
        
        # Calculate fringe-to-mainstream speed
        metrics.fringe_to_mainstream_speed = self._calculate_mainstreaming_speed(
            relevant_tweets, topic
        )
        
        # Identify bridge accounts (extremist → mainstream connectors)
        metrics.extremist_to_mainstream_bridge_accounts = self._identify_bridge_accounts(
            relevant_tweets
        )
        
        # Calculate mainstream amplification
        metrics.mainstream_amplification_of_extremism = self._calculate_mainstream_amplification(
            relevant_tweets
        )
        
        self.mainstreaming_metrics[topic] = metrics
        return metrics
    
    def analyze_coded_messaging_network(
        self,
        dog_whistle_type: DogWhistleType,
        detection_period: str,
        time_window_hours: int = 24
    ) -> CodedMessagingNetwork:
        """
        Analyze network of accounts spreading specific type of dog whistle.
        
        Args:
            dog_whistle_type: Type of dog whistle to track
            detection_period: Description of time period
            time_window_hours: Hours to look back
            
        Returns:
            CodedMessagingNetwork
        """
        network = CodedMessagingNetwork(
            dog_whistle_type=dog_whistle_type,
            detection_period=detection_period
        )
        
        cutoff_time = datetime.now() - timedelta(hours=time_window_hours)
        
        # Analyze recent tweets for this dog whistle type
        for tweet in self.analyzed_tweets:
            if tweet.timestamp < cutoff_time:
                continue
            
            for whistle in tweet.dog_whistles_detected:
                if whistle.whistle_type == dog_whistle_type:
                    # Classify account role
                    account = self.tracked_accounts.get(tweet.author)
                    
                    if account:
                        if account.radicalization_score >= 0.7:
                            network.source_accounts.add(tweet.author)
                        elif account.radicalization_score >= 0.4:
                            network.amplifier_accounts.add(tweet.author)
                        else:
                            network.mainstream_adopter_accounts.add(tweet.author)
        
        # Calculate network metrics
        total_accounts = len(network.source_accounts) + len(network.amplifier_accounts) + len(network.mainstream_adopter_accounts)
        
        if total_accounts > 0:
            network.mainstream_penetration = len(network.mainstream_adopter_accounts) / total_accounts
        
        self.coded_networks.append(network)
        return network
    
    def generate_twitter_forensics_report(self) -> Dict:
        """
        Generate comprehensive Twitter forensics report with RD integration.
        
        Returns:
            Dict containing all Twitter + RD analysis
        """
        return {
            "report_timestamp": datetime.now().isoformat(),
            
            "tweet_analysis": {
                "total_tweets_analyzed": len(self.analyzed_tweets),
                "dog_whistle_prevalence": self._calculate_dog_whistle_prevalence(),
                "viral_dog_whistles": self._identify_viral_dog_whistles(),
                "high_risk_tweets": self._identify_high_risk_tweets()
            },
            
            "account_analysis": {
                "total_accounts_tracked": len(self.tracked_accounts),
                "high_dog_whistle_frequency_accounts": self._identify_high_frequency_accounts(),
                "sophisticated_coded_messaging_accounts": self._identify_sophisticated_accounts(),
                "mainstreaming_amplifier_accounts": self._identify_amplifier_accounts()
            },
            
            "mainstreaming_velocity": {
                "topics_tracked": list(self.mainstreaming_metrics.keys()),
                "high_velocity_topics": self._identify_high_velocity_topics(),
                "bridge_account_analysis": self._analyze_bridge_accounts()
            },
            
            "coded_messaging_networks": {
                "total_networks_analyzed": len(self.coded_networks),
                "high_mainstream_penetration_networks": self._identify_penetrated_networks(),
                "network_growth_trends": self._analyze_network_growth()
            },
            
            "strategic_alerts": self._generate_strategic_alerts()
        }
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _infer_target_audience(self, tweet: EnhancedTweet) -> str:
        """Infer target audience from political leaning and engagement."""
        if tweet.political_leaning == "FAR_RIGHT":
            return "Far-right base, white nationalist sympathizers"
        elif tweet.political_leaning == "RIGHT":
            return "Conservative base, Republican voters"
        elif tweet.political_leaning == "CENTER":
            return "Moderate/swing voters"
        elif tweet.political_leaning == "LEFT":
            return "Progressive base, Democratic voters"
        elif tweet.political_leaning == "FAR_LEFT":
            return "Far-left base, socialist/anarchist sympathizers"
        else:
            return "General Twitter audience"
    
    def _assess_mainstreaming_contribution(self, tweet: EnhancedTweet) -> float:
        """Assess how much tweet contributes to mainstreaming extremism."""
        if not tweet.dog_whistles_detected:
            return 0.0
        
        # Factors: coded messaging score, engagement, political leaning
        base_contribution = tweet.coded_messaging_score
        
        # Higher engagement = more mainstreaming
        total_engagement = tweet.retweet_count + tweet.like_count + tweet.reply_count
        engagement_multiplier = min(total_engagement / 1000, 2.0)  # Max 2x boost
        
        # Mainstream accounts using dog whistles = higher mainstreaming
        leaning_multiplier = 1.0
        if tweet.political_leaning in ["CENTER", "CENTER_RIGHT"]:
            leaning_multiplier = 1.5  # Moderate using dog whistles = normalization
        
        return min(base_contribution * engagement_multiplier * leaning_multiplier, 1.0)
    
    def _assess_virality_risk(self, tweet: EnhancedTweet) -> float:
        """Assess risk of tweet going viral and spreading extremism."""
        if not tweet.dog_whistles_detected:
            return 0.0
        
        risk = tweet.coded_messaging_score * 0.4
        
        # Check account influence
        if tweet.author in self.tracked_accounts:
            account = self.tracked_accounts[tweet.author]
            
            # High follower count = higher virality risk
            if account.follower_count > 100000:
                risk += 0.2
            elif account.follower_count > 10000:
                risk += 0.1
            
            # Verified accounts = higher reach
            if account.verified:
                risk += 0.15
        
        # Current engagement trajectory
        total_engagement = tweet.retweet_count + tweet.like_count + tweet.reply_count
        if total_engagement > 1000:
            risk += 0.15
        elif total_engagement > 100:
            risk += 0.1
        
        return min(risk, 1.0)
    
    def _update_account_profile(self, username: str, tweet: EnhancedTweet):
        """Update account profile based on tweet analysis."""
        account = self.tracked_accounts[username]
        
        # Recalculate metrics
        account_tweets = [t for t in self.analyzed_tweets if t.author == username]
        
        if account_tweets:
            total_dog_whistles = sum(len(t.dog_whistles_detected) for t in account_tweets)
            account.dog_whistle_frequency = (total_dog_whistles / len(account_tweets)) * 100
            
            # Calculate sophistication
            whistles_with_high_deniability = sum(
                1 for t in account_tweets
                for dw in t.dog_whistles_detected
                if dw.plausible_deniability >= 0.7
            )
            
            if total_dog_whistles > 0:
                account.coded_messaging_sophistication = whistles_with_high_deniability / total_dog_whistles
            
            # Calculate mainstreaming activity
            account.mainstreaming_activity_score = sum(
                t.mainstreaming_contribution for t in account_tweets
            ) / len(account_tweets)
    
    def _calculate_account_metrics(self, profile: PoliticalAccountProfile) -> PoliticalAccountProfile:
        """Calculate account metrics from historical data."""
        account_tweets = [t for t in self.analyzed_tweets if t.author == profile.username]
        
        if account_tweets:
            total_dog_whistles = sum(len(t.dog_whistles_detected) for t in account_tweets)
            profile.dog_whistle_frequency = (total_dog_whistles / len(account_tweets)) * 100
        
        return profile
    
    def _calculate_mainstreaming_speed(
        self,
        tweets: List[EnhancedTweet],
        topic: str
    ) -> float:
        """Calculate speed of mainstreaming for topic."""
        if not tweets:
            return 0.0
        
        # Check if dog whistles moving from extremist to mainstream accounts
        extremist_tweets = [t for t in tweets if t.political_leaning in ["FAR_RIGHT", "FAR_LEFT"]]
        mainstream_tweets = [t for t in tweets if t.political_leaning in ["CENTER", "CENTER_RIGHT", "CENTER_LEFT"]]
        
        extremist_whistles = sum(len(t.dog_whistles_detected) for t in extremist_tweets)
        mainstream_whistles = sum(len(t.dog_whistles_detected) for t in mainstream_tweets)
        
        if extremist_whistles + mainstream_whistles == 0:
            return 0.0
        
        # Higher ratio of mainstream to extremist = faster mainstreaming
        mainstreaming_ratio = mainstream_whistles / (extremist_whistles + mainstream_whistles)
        
        return mainstreaming_ratio
    
    def _identify_bridge_accounts(self, tweets: List[EnhancedTweet]) -> List[str]:
        """Identify accounts bridging extremist and mainstream audiences."""
        bridge_accounts = []
        
        for tweet in tweets:
            if tweet.author not in self.tracked_accounts:
                continue
            
            account = self.tracked_accounts[tweet.author]
            
            # Bridge = moderate radicalization but high dog whistle usage
            if 0.3 <= account.radicalization_score <= 0.6 and account.dog_whistle_frequency >= 10:
                if tweet.author not in bridge_accounts:
                    bridge_accounts.append(tweet.author)
        
        return bridge_accounts
    
    def _calculate_mainstream_amplification(self, tweets: List[EnhancedTweet]) -> float:
        """Calculate how much mainstream accounts amplify extremist dog whistles."""
        mainstream_tweets = [t for t in tweets if t.political_leaning in ["CENTER", "CENTER_RIGHT", "CENTER_LEFT"]]
        
        if not mainstream_tweets:
            return 0.0
        
        mainstream_with_whistles = sum(1 for t in mainstream_tweets if t.dog_whistles_detected)
        
        return mainstream_with_whistles / len(mainstream_tweets)
    
    def _calculate_dog_whistle_prevalence(self) -> Dict:
        """Calculate dog whistle prevalence across platform."""
        total_tweets = len(self.analyzed_tweets)
        tweets_with_whistles = sum(1 for t in self.analyzed_tweets if t.dog_whistles_detected)
        
        whistle_type_counts = {}
        for tweet in self.analyzed_tweets:
            for whistle in tweet.dog_whistles_detected:
                wtype = whistle.whistle_type.value
                whistle_type_counts[wtype] = whistle_type_counts.get(wtype, 0) + 1
        
        return {
            "prevalence_rate": tweets_with_whistles / total_tweets if total_tweets > 0 else 0,
            "total_dog_whistles_detected": sum(len(t.dog_whistles_detected) for t in self.analyzed_tweets),
            "whistle_type_distribution": whistle_type_counts
        }
    
    def _identify_viral_dog_whistles(self) -> List[Dict]:
        """Identify dog whistles in viral tweets."""
        viral_whistles = []
        
        for tweet in self.analyzed_tweets:
            total_engagement = tweet.retweet_count + tweet.like_count + tweet.reply_count
            
            if total_engagement >= self.viral_threshold and tweet.dog_whistles_detected:
                for whistle in tweet.dog_whistles_detected:
                    viral_whistles.append({
                        "tweet_id": tweet.tweet_id,
                        "author": tweet.author,
                        "whistle_type": whistle.whistle_type.value,
                        "surface_text": whistle.surface_text,
                        "engagement": total_engagement,
                        "virality_risk": tweet.virality_risk
                    })
        
        return sorted(viral_whistles, key=lambda x: x["engagement"], reverse=True)[:20]
    
    def _identify_high_risk_tweets(self) -> List[Dict]:
        """Identify tweets with high virality risk."""
        high_risk = []
        
        for tweet in self.analyzed_tweets:
            if tweet.virality_risk >= 0.7:
                high_risk.append({
                    "tweet_id": tweet.tweet_id,
                    "author": tweet.author,
                    "virality_risk": tweet.virality_risk,
                    "coded_messaging_score": tweet.coded_messaging_score,
                    "dog_whistle_count": len(tweet.dog_whistles_detected)
                })
        
        return sorted(high_risk, key=lambda x: x["virality_risk"], reverse=True)[:50]
    
    def _identify_high_frequency_accounts(self) -> List[Dict]:
        """Identify accounts with high dog whistle frequency."""
        high_freq = []
        
        for username, account in self.tracked_accounts.items():
            if account.dog_whistle_frequency >= 15:  # 15+ whistles per 100 tweets
                high_freq.append({
                    "username": username,
                    "dog_whistle_frequency": account.dog_whistle_frequency,
                    "follower_count": account.follower_count,
                    "political_leaning": account.political_leaning
                })
        
        return sorted(high_freq, key=lambda x: x["dog_whistle_frequency"], reverse=True)
    
    def _identify_sophisticated_accounts(self) -> List[Dict]:
        """Identify accounts with sophisticated coded messaging."""
        sophisticated = []
        
        for username, account in self.tracked_accounts.items():
            if account.coded_messaging_sophistication >= 0.7:
                sophisticated.append({
                    "username": username,
                    "sophistication": account.coded_messaging_sophistication,
                    "dog_whistle_frequency": account.dog_whistle_frequency,
                    "follower_count": account.follower_count
                })
        
        return sorted(sophisticated, key=lambda x: x["sophistication"], reverse=True)
    
    def _identify_amplifier_accounts(self) -> List[Dict]:
        """Identify accounts amplifying mainstreaming."""
        amplifiers = []
        
        for username, account in self.tracked_accounts.items():
            if account.mainstreaming_activity_score >= 0.6:
                amplifiers.append({
                    "username": username,
                    "mainstreaming_score": account.mainstreaming_activity_score,
                    "follower_count": account.follower_count,
                    "political_leaning": account.political_leaning
                })
        
        return sorted(amplifiers, key=lambda x: x["mainstreaming_score"], reverse=True)
    
    def _identify_high_velocity_topics(self) -> List[Dict]:
        """Identify topics with high mainstreaming velocity."""
        high_velocity = []
        
        for topic, metrics in self.mainstreaming_metrics.items():
            if metrics.fringe_to_mainstream_speed >= 0.6:
                high_velocity.append({
                    "topic": topic,
                    "velocity": metrics.fringe_to_mainstream_speed,
                    "viral_dog_whistles": metrics.viral_dog_whistle_count,
                    "bridge_accounts": len(metrics.extremist_to_mainstream_bridge_accounts)
                })
        
        return sorted(high_velocity, key=lambda x: x["velocity"], reverse=True)
    
    def _analyze_bridge_accounts(self) -> Dict:
        """Analyze bridge accounts across all topics."""
        all_bridge_accounts = set()
        
        for metrics in self.mainstreaming_metrics.values():
            all_bridge_accounts.update(metrics.extremist_to_mainstream_bridge_accounts)
        
        # Get details for bridge accounts
        bridge_details = []
        for username in all_bridge_accounts:
            if username in self.tracked_accounts:
                account = self.tracked_accounts[username]
                bridge_details.append({
                    "username": username,
                    "follower_count": account.follower_count,
                    "radicalization_score": account.radicalization_score,
                    "dog_whistle_frequency": account.dog_whistle_frequency
                })
        
        return {
            "total_bridge_accounts": len(all_bridge_accounts),
            "top_bridge_accounts": sorted(bridge_details, key=lambda x: x["follower_count"], reverse=True)[:10]
        }
    
    def _identify_penetrated_networks(self) -> List[Dict]:
        """Identify coded messaging networks with high mainstream penetration."""
        penetrated = []
        
        for network in self.coded_networks:
            if network.mainstream_penetration >= 0.3:  # 30%+ mainstream adoption
                penetrated.append({
                    "dog_whistle_type": network.dog_whistle_type.value,
                    "mainstream_penetration": network.mainstream_penetration,
                    "total_accounts": len(network.source_accounts) + len(network.amplifier_accounts) + len(network.mainstream_adopter_accounts),
                    "mainstream_adopters": len(network.mainstream_adopter_accounts)
                })
        
        return sorted(penetrated, key=lambda x: x["mainstream_penetration"], reverse=True)
    
    def _analyze_network_growth(self) -> Dict:
        """Analyze growth trends in coded messaging networks."""
        # Simplified - would track over time in production
        return {
            "total_networks_tracked": len(self.coded_networks),
            "networks_with_mainstream_penetration": sum(1 for n in self.coded_networks if n.mainstream_penetration > 0),
            "average_mainstream_penetration": sum(n.mainstream_penetration for n in self.coded_networks) / len(self.coded_networks) if self.coded_networks else 0
        }
    
    def _generate_strategic_alerts(self) -> List[str]:
        """Generate strategic alerts based on Twitter analysis."""
        alerts = []
        
        # Check for viral dog whistles
        viral_whistles = self._identify_viral_dog_whistles()
        if len(viral_whistles) >= 5:
            alerts.append(f"ALERT: {len(viral_whistles)} viral dog whistles detected - high mainstream exposure")
        
        # Check for high-velocity mainstreaming
        high_velocity = self._identify_high_velocity_topics()
        if high_velocity:
            for topic_data in high_velocity[:3]:
                alerts.append(f"WARNING: '{topic_data['topic']}' mainstreaming at {topic_data['velocity']:.0%} velocity")
        
        # Check for bridge account activity
        bridge_analysis = self._analyze_bridge_accounts()
        if bridge_analysis["total_bridge_accounts"] >= 10:
            alerts.append(f"MONITOR: {bridge_analysis['total_bridge_accounts']} bridge accounts spreading coded messaging to mainstream")
        
        # Check for network penetration
        penetrated = self._identify_penetrated_networks()
        if penetrated:
            for network in penetrated[:2]:
                alerts.append(f"CRITICAL: {network['dog_whistle_type']} dog whistles at {network['mainstream_penetration']:.0%} mainstream penetration")
        
        return alerts if alerts else ["No critical alerts at this time"]


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    'EnhancedTweet',
    'PoliticalAccountProfile',
    'MainstreamingVelocityMetrics',
    'CodedMessagingNetwork',
    'TwitterForensicsRDIntegration'
]
