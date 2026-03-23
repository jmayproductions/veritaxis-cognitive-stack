"""
Twitter Forensics + Partisan Violence Integration
==================================================

Enhances Twitter Forensics (Module 135) with Kalmoe's violent rhetoric typology
and behavioral impact assessment for real-time partisan violence monitoring.

Integration Value:
- Real-time violence detection: Track violent rhetoric as it spreads
- Viral violence tracking: Identify high-engagement violent content
- Behavioral impact scoring: Predict real-world violence from online rhetoric
- Network analysis: Map violence amplification networks
- Early warning: Detect violence escalation before offline manifestation

Author: Veritaxis OSINT Development
Date: November 5, 2025
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from datetime import datetime
import sys
import os

# Import Partisan Violence Analyzer
sys.path.insert(0, os.path.dirname(__file__))
from partisan_violence_analyzer import (
    PartisanViolenceAnalyzer,
    ViolentRhetoricType,
    ViolencePatternType,
    ViolenceRiskLevel,
    PartisanIdentity
)


# ============================================================================
# INTEGRATION DATA STRUCTURES
# ============================================================================

@dataclass
class ViolentTweet:
    """
    Tweet with violent rhetoric analysis.
    """
    tweet_id: str
    author: str
    text: str
    timestamp: datetime
    engagement: Dict[str, int]  # likes, retweets, replies
    
    # Violence analysis
    violence_patterns: List[str]
    rhetoric_types: List[ViolentRhetoricType]
    behavioral_impact_score: float  # Expected increase in violence endorsement
    democratic_harm_score: float  # 0.0-1.0
    virality_risk: str  # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    
    # Classification
    is_elite_incitement: bool
    stochastic_terrorism_risk: bool
    militia_coordination: bool


@dataclass
class ViolenceViralityAnalysis:
    """
    Analysis of violent content virality patterns.
    """
    time_period: str
    total_violent_tweets: int
    viral_violent_tweets: int  # >10k engagement
    
    # Virality metrics
    avg_engagement_violent_vs_normal: float  # Ratio
    violence_amplification_rate: float  # How fast violent content spreads
    platform_recommendation_bias: float  # Algorithm amplification (estimated)
    
    # Content analysis
    top_violence_types: List[Dict]  # Type + count
    elite_amplifiers: List[str]  # Accounts amplifying violent rhetoric
    bridge_accounts: List[str]  # Accounts connecting extremist→mainstream
    
    # Impact assessment
    estimated_audience_exposure: int
    predicted_violence_increase: float  # % increase in violence endorsement


@dataclass
class ViolenceNetworkAnalysis:
    """
    Network analysis of violence amplification.
    """
    network_id: str
    time_period: str
    
    # Network structure
    core_nodes: List[str]  # Primary violence propagators
    amplifier_nodes: List[str]  # Accounts boosting violent content
    bridge_nodes: List[str]  # Connecting extremist→mainstream
    passive_consumers: int  # Estimated passive exposure
    
    # Network dynamics
    centralization: float  # How hub-based vs. distributed
    echo_chamber_strength: float  # In-group isolation
    cross_partisan_spillover: float  # Violence crossing partisan lines
    
    # Violence diffusion
    origin_violence_level: float  # Violence at network core
    periphery_violence_level: float  # Violence at network edges
    radicalization_gradient: float  # Core→Periphery radicalization rate
    
    # Intervention targets
    high_leverage_nodes: List[str]  # Remove these for max disruption
    counter_narrative_entry_points: List[str]  # Best nodes for counter-messaging


@dataclass
class RealTimeViolenceAlert:
    """
    Real-time alert for violent rhetoric going viral.
    """
    alert_id: str
    timestamp: datetime
    severity: str  # "MEDIUM", "HIGH", "CRITICAL"
    
    # Triggering content
    tweet_id: str
    author: str
    text: str
    engagement_velocity: float  # Retweets per hour
    
    # Violence analysis
    violence_type: str
    behavioral_impact: float
    stochastic_terrorism_risk: bool
    
    # Recommended actions
    content_moderation_priority: str
    law_enforcement_notification: bool
    counter_narrative_deployment: bool
    monitoring_escalation: bool


# ============================================================================
# TWITTER FORENSICS INTEGRATION
# ============================================================================

class TwitterForensicsPartisanViolenceIntegration:
    """
    Integrates Partisan Violence Analyzer with Twitter Forensics for
    real-time violent rhetoric monitoring and viral violence tracking.
    """
    
    def __init__(self):
        """Initialize integration with Partisan Violence Analyzer."""
        self.violence_analyzer = PartisanViolenceAnalyzer()
        
        # Virality thresholds
        self.viral_threshold = 10000  # 10k+ engagement
        self.high_engagement_threshold = 1000
        
        # Alert thresholds
        self.alert_thresholds = {
            "behavioral_impact": 0.15,  # 15% increase threshold
            "democratic_harm": 0.7,
            "engagement_velocity": 1000  # retweets/hour
        }
    
    def analyze_tweet_for_violence(
        self,
        tweet_id: str,
        author: str,
        text: str,
        timestamp: datetime,
        engagement: Dict[str, int],
        author_context: Optional[Dict] = None
    ) -> ViolentTweet:
        """
        Analyze individual tweet for violent rhetoric.
        
        Args:
            tweet_id: Tweet ID
            author: Tweet author handle
            text: Tweet text
            timestamp: Post timestamp
            engagement: Dict with likes, retweets, replies
            author_context: Optional context (followers, verified, etc.)
            
        Returns:
            ViolentTweet analysis
        """
        # Detect violence patterns
        patterns = self.violence_analyzer.detect_violence_patterns(text)
        pattern_types = [p.pattern_type.value for p in patterns]
        
        # Analyze violent rhetoric
        rhetoric_analyses = self.violence_analyzer.analyze_violent_rhetoric(
            text,
            speaker=author,
            audience="Twitter followers",
            context="Social media post"
        )
        
        rhetoric_types = [a.rhetoric_type for a in rhetoric_analyses]
        
        # Calculate behavioral impact score
        if rhetoric_analyses:
            behavioral_impact = max(a.behavioral_impact_estimate for a in rhetoric_analyses)
            democratic_harm = max(a.democratic_harm_score for a in rhetoric_analyses)
        else:
            behavioral_impact = 0.0
            democratic_harm = 0.0
        
        # Assess virality risk
        total_engagement = sum(engagement.values())
        if total_engagement >= self.viral_threshold and behavioral_impact >= 0.10:
            virality_risk = "CRITICAL"
        elif total_engagement >= self.high_engagement_threshold and behavioral_impact >= 0.08:
            virality_risk = "HIGH"
        elif total_engagement >= 100 and behavioral_impact >= 0.05:
            virality_risk = "MEDIUM"
        else:
            virality_risk = "LOW"
        
        # Check if elite incitement
        is_elite = author_context.get("verified", False) or \
                   author_context.get("followers", 0) > 100000 if author_context else False
        is_elite_incitement = is_elite and behavioral_impact >= 0.10
        
        # Check stochastic terrorism risk
        # Eliminationist rhetoric + high engagement = stochastic terrorism
        has_eliminationist = any(r == ViolentRhetoricType.ELIMINATIONIST for r in rhetoric_types)
        stochastic_terrorism_risk = has_eliminationist and total_engagement >= 1000
        
        # Check militia coordination
        has_militia_patterns = any(p.pattern_type == ViolencePatternType.MILITIA_FORMATION for p in patterns)
        militia_coordination = has_militia_patterns
        
        return ViolentTweet(
            tweet_id=tweet_id,
            author=author,
            text=text,
            timestamp=timestamp,
            engagement=engagement,
            violence_patterns=pattern_types,
            rhetoric_types=rhetoric_types,
            behavioral_impact_score=behavioral_impact,
            democratic_harm_score=democratic_harm,
            virality_risk=virality_risk,
            is_elite_incitement=is_elite_incitement,
            stochastic_terrorism_risk=stochastic_terrorism_risk,
            militia_coordination=militia_coordination
        )
    
    def track_violence_virality(
        self,
        tweets: List[ViolentTweet],
        time_period: str,
        baseline_engagement: Optional[float] = None
    ) -> ViolenceViralityAnalysis:
        """
        Track virality patterns of violent content.
        
        Args:
            tweets: List of analyzed tweets
            time_period: Time period string
            baseline_engagement: Baseline average engagement for comparison
            
        Returns:
            ViolenceViralityAnalysis
        """
        # Filter violent tweets
        violent_tweets = [t for t in tweets if t.violence_patterns or t.rhetoric_types]
        total_violent = len(violent_tweets)
        
        # Count viral violent tweets
        viral_violent = [t for t in violent_tweets if sum(t.engagement.values()) >= self.viral_threshold]
        
        # Calculate engagement ratio
        if baseline_engagement and baseline_engagement > 0:
            violent_engagement = sum(sum(t.engagement.values()) for t in violent_tweets) / max(len(violent_tweets), 1)
            engagement_ratio = violent_engagement / baseline_engagement
        else:
            engagement_ratio = 1.0
        
        # Calculate amplification rate
        # How much faster violent content spreads vs. normal
        violent_retweet_rate = sum(t.engagement.get("retweets", 0) for t in violent_tweets) / max(len(violent_tweets), 1)
        violence_amplification_rate = violent_retweet_rate / max(baseline_engagement or 100, 1)
        
        # Estimate platform recommendation bias
        # If violent content has disproportionate engagement, suggests algorithmic amplification
        if engagement_ratio > 1.5:
            platform_bias = (engagement_ratio - 1.0) * 0.5  # Estimated factor
        else:
            platform_bias = 0.0
        
        # Analyze violence types
        violence_type_counts = {}
        for tweet in violent_tweets:
            for rtype in tweet.rhetoric_types:
                violence_type_counts[rtype.value] = violence_type_counts.get(rtype.value, 0) + 1
        
        top_types = sorted(
            [{"type": k, "count": v} for k, v in violence_type_counts.items()],
            key=lambda x: x["count"],
            reverse=True
        )[:5]
        
        # Identify elite amplifiers
        elite_amplifiers = list(set([
            t.author for t in violent_tweets
            if t.is_elite_incitement
        ]))[:10]
        
        # Identify bridge accounts (high followers + violent content)
        bridge_accounts = list(set([
            t.author for t in violent_tweets
            if sum(t.engagement.values()) >= self.high_engagement_threshold
        ]))[:10]
        
        # Estimate audience exposure
        total_exposure = sum(sum(t.engagement.values()) * 10 for t in viral_violent)  # 10x multiplier for impressions
        
        # Predict violence increase
        # Sum behavioral impacts weighted by exposure
        total_impact = sum(t.behavioral_impact_score * sum(t.engagement.values()) for t in violent_tweets)
        total_reach = sum(sum(t.engagement.values()) for t in violent_tweets)
        predicted_increase = (total_impact / max(total_reach, 1)) if total_reach > 0 else 0.0
        
        return ViolenceViralityAnalysis(
            time_period=time_period,
            total_violent_tweets=total_violent,
            viral_violent_tweets=len(viral_violent),
            avg_engagement_violent_vs_normal=engagement_ratio,
            violence_amplification_rate=violence_amplification_rate,
            platform_recommendation_bias=platform_bias,
            top_violence_types=top_types,
            elite_amplifiers=elite_amplifiers,
            bridge_accounts=bridge_accounts,
            estimated_audience_exposure=total_exposure,
            predicted_violence_increase=predicted_increase
        )
    
    def analyze_violence_network(
        self,
        tweets: List[ViolentTweet],
        retweet_network: Dict[str, List[str]],  # author -> retweeted_by
        time_period: str
    ) -> ViolenceNetworkAnalysis:
        """
        Analyze network structure of violence amplification.
        
        Args:
            tweets: List of violent tweets
            retweet_network: Network graph (author -> list of retweeters)
            time_period: Time period string
            
        Returns:
            ViolenceNetworkAnalysis
        """
        # Identify core nodes (high violence + high centrality)
        violence_scores = {t.author: t.behavioral_impact_score for t in tweets}
        centrality_scores = {}
        
        for author, retweeters in retweet_network.items():
            centrality_scores[author] = len(retweeters)
        
        # Core nodes: Top violence * centrality
        core_candidates = {}
        for author in set(violence_scores.keys()) & set(centrality_scores.keys()):
            core_candidates[author] = violence_scores[author] * centrality_scores[author]
        
        core_nodes = sorted(core_candidates.keys(), key=lambda x: core_candidates[x], reverse=True)[:10]
        
        # Amplifier nodes: High centrality, medium violence
        amplifiers = [
            author for author, cent in sorted(centrality_scores.items(), key=lambda x: x[1], reverse=True)[:20]
            if author not in core_nodes and violence_scores.get(author, 0) > 0.05
        ][:10]
        
        # Bridge nodes: Connect high-violence to low-violence
        bridge_nodes = self._identify_bridge_nodes(tweets, retweet_network, core_nodes)[:10]
        
        # Estimate passive consumers
        total_retweeters = set()
        for retweeters in retweet_network.values():
            total_retweeters.update(retweeters)
        passive_consumers = len(total_retweeters)
        
        # Calculate centralization
        if centrality_scores:
            max_centrality = max(centrality_scores.values())
            avg_centrality = sum(centrality_scores.values()) / len(centrality_scores)
            centralization = max_centrality / max(avg_centrality, 1) if avg_centrality > 0 else 0
            centralization = min(centralization / 10.0, 1.0)  # Normalize
        else:
            centralization = 0.0
        
        # Estimate echo chamber strength
        # High if core nodes mainly retweet each other
        internal_connections = sum(
            1 for node in core_nodes
            if node in retweet_network and any(r in core_nodes for r in retweet_network[node])
        )
        echo_chamber_strength = internal_connections / max(len(core_nodes), 1)
        
        # Calculate cross-partisan spillover (simplified - would need partisan labels)
        cross_partisan_spillover = 0.3  # Placeholder - requires partisan classification
        
        # Calculate violence levels
        core_violence = sum(violence_scores.get(n, 0) for n in core_nodes) / max(len(core_nodes), 1)
        all_nodes = list(violence_scores.keys())
        periphery_nodes = [n for n in all_nodes if n not in core_nodes]
        periphery_violence = sum(violence_scores.get(n, 0) for n in periphery_nodes) / max(len(periphery_nodes), 1)
        
        # Radicalization gradient
        radicalization_gradient = (core_violence - periphery_violence) if periphery_violence > 0 else 0
        
        # Identify high-leverage nodes for disruption
        # Nodes with high betweenness (simplified as high centrality here)
        high_leverage = sorted(
            centrality_scores.keys(),
            key=lambda x: centrality_scores[x],
            reverse=True
        )[:5]
        
        # Counter-narrative entry points (periphery nodes with moderate engagement)
        counter_entry = [
            n for n in periphery_nodes
            if 10 < centrality_scores.get(n, 0) < 100
        ][:5]
        
        return ViolenceNetworkAnalysis(
            network_id=f"violence_network_{time_period}",
            time_period=time_period,
            core_nodes=core_nodes,
            amplifier_nodes=amplifiers,
            bridge_nodes=bridge_nodes,
            passive_consumers=passive_consumers,
            centralization=centralization,
            echo_chamber_strength=echo_chamber_strength,
            cross_partisan_spillover=cross_partisan_spillover,
            origin_violence_level=core_violence,
            periphery_violence_level=periphery_violence,
            radicalization_gradient=radicalization_gradient,
            high_leverage_nodes=high_leverage,
            counter_narrative_entry_points=counter_entry
        )
    
    def generate_realtime_violence_alert(
        self,
        tweet: ViolentTweet,
        engagement_velocity: float  # retweets per hour
    ) -> Optional[RealTimeViolenceAlert]:
        """
        Generate real-time alert for violent rhetoric going viral.
        
        Args:
            tweet: Violent tweet analysis
            engagement_velocity: Rate of engagement (retweets/hour)
            
        Returns:
            RealTimeViolenceAlert if thresholds met, None otherwise
        """
        # Check alert thresholds
        meets_impact_threshold = tweet.behavioral_impact_score >= self.alert_thresholds["behavioral_impact"]
        meets_harm_threshold = tweet.democratic_harm_score >= self.alert_thresholds["democratic_harm"]
        meets_velocity_threshold = engagement_velocity >= self.alert_thresholds["engagement_velocity"]
        
        # Generate alert if critical or high severity
        if tweet.virality_risk in ["CRITICAL", "HIGH"] and (meets_impact_threshold or meets_harm_threshold):
            severity = "CRITICAL" if tweet.virality_risk == "CRITICAL" else "HIGH"
        elif meets_velocity_threshold and meets_impact_threshold:
            severity = "HIGH"
        elif tweet.stochastic_terrorism_risk:
            severity = "CRITICAL"
        else:
            return None  # No alert
        
        # Determine violence type
        if tweet.rhetoric_types:
            violence_type = tweet.rhetoric_types[0].value
        elif tweet.violence_patterns:
            violence_type = tweet.violence_patterns[0]
        else:
            violence_type = "unspecified"
        
        # Determine recommended actions
        content_moderation_priority = "URGENT" if severity == "CRITICAL" else "HIGH"
        law_enforcement_notification = tweet.stochastic_terrorism_risk or tweet.militia_coordination
        counter_narrative_deployment = tweet.is_elite_incitement or tweet.virality_risk == "CRITICAL"
        monitoring_escalation = True
        
        return RealTimeViolenceAlert(
            alert_id=f"violence_alert_{tweet.tweet_id}_{datetime.now().timestamp()}",
            timestamp=datetime.now(),
            severity=severity,
            tweet_id=tweet.tweet_id,
            author=tweet.author,
            text=tweet.text,
            engagement_velocity=engagement_velocity,
            violence_type=violence_type,
            behavioral_impact=tweet.behavioral_impact_score,
            stochastic_terrorism_risk=tweet.stochastic_terrorism_risk,
            content_moderation_priority=content_moderation_priority,
            law_enforcement_notification=law_enforcement_notification,
            counter_narrative_deployment=counter_narrative_deployment,
            monitoring_escalation=monitoring_escalation
        )
    
    # Helper methods
    
    def _identify_bridge_nodes(
        self,
        tweets: List[ViolentTweet],
        network: Dict[str, List[str]],
        core_nodes: List[str]
    ) -> List[str]:
        """Identify bridge nodes connecting extremist core to mainstream."""
        violence_scores = {t.author: t.behavioral_impact_score for t in tweets}
        
        bridges = []
        for author, retweeters in network.items():
            # Bridge if: moderate violence + retweets both core and non-core
            if 0.05 < violence_scores.get(author, 0) < 0.15:
                has_core_connections = any(r in core_nodes for r in retweeters)
                has_noncore_connections = any(r not in core_nodes for r in retweeters)
                
                if has_core_connections and has_noncore_connections:
                    bridges.append(author)
        
        return bridges


# ============================================================================
# INTEGRATION FUNCTIONS
# ============================================================================

def enhance_twitter_forensics_with_violence_detection(
    tweets: List[Dict],  # {"id": str, "author": str, "text": str, "timestamp": datetime, "engagement": dict}
    author_metadata: Optional[Dict[str, Dict]] = None,  # author -> metadata
    time_period: str = "current"
) -> List[ViolentTweet]:
    """
    Enhance Twitter Forensics tweet analysis with violence detection.
    
    Args:
        tweets: List of tweet dicts
        author_metadata: Optional metadata per author
        time_period: Time period string
        
    Returns:
        List of ViolentTweet analyses
    """
    integration = TwitterForensicsPartisanViolenceIntegration()
    
    violent_tweets = []
    for tweet in tweets:
        author_context = author_metadata.get(tweet["author"]) if author_metadata else None
        
        analysis = integration.analyze_tweet_for_violence(
            tweet_id=tweet["id"],
            author=tweet["author"],
            text=tweet["text"],
            timestamp=tweet["timestamp"],
            engagement=tweet["engagement"],
            author_context=author_context
        )
        
        # Only include if violence detected
        if analysis.violence_patterns or analysis.rhetoric_types:
            violent_tweets.append(analysis)
    
    return violent_tweets


def generate_twitter_violence_report(
    violent_tweets: List[ViolentTweet],
    virality_analysis: ViolenceViralityAnalysis,
    network_analysis: ViolenceNetworkAnalysis,
    alerts: List[RealTimeViolenceAlert]
) -> str:
    """
    Generate comprehensive Twitter violence monitoring report.
    
    Args:
        violent_tweets: List of violent tweet analyses
        virality_analysis: Virality analysis
        network_analysis: Network analysis
        alerts: List of real-time alerts
        
    Returns:
        Markdown-formatted report
    """
    report = f"""
# Twitter Forensics + Partisan Violence Report

**Generated:** {datetime.now().isoformat()}  
**Time Period:** {virality_analysis.time_period}  
**Critical Alerts:** {len([a for a in alerts if a.severity == "CRITICAL"])}

---

## Executive Summary

**Violent Tweets Detected:** {virality_analysis.total_violent_tweets}  
**Viral Violent Content:** {virality_analysis.viral_violent_tweets}  
**Predicted Violence Increase:** +{virality_analysis.predicted_violence_increase:.1%}  
**Estimated Exposure:** {virality_analysis.estimated_audience_exposure:,}

---

## Violent Content Analysis

### Top Violence Types
{chr(10).join(f'{i+1}. **{vtype["type"]}**: {vtype["count"]} instances' for i, vtype in enumerate(virality_analysis.top_violence_types))}

### Virality Metrics
- **Violent vs. Normal Engagement:** {virality_analysis.avg_engagement_violent_vs_normal:.2f}x
- **Violence Amplification Rate:** {virality_analysis.violence_amplification_rate:.2f}x
- **Platform Recommendation Bias:** {virality_analysis.platform_recommendation_bias:.1%}

---

## Elite Amplifiers

{chr(10).join(f'- @{elite}' for elite in virality_analysis.elite_amplifiers[:10])}

---

## Network Analysis

**Network ID:** {network_analysis.network_id}

### Network Structure
- **Core Violence Propagators:** {len(network_analysis.core_nodes)}
- **Amplifier Nodes:** {len(network_analysis.amplifier_nodes)}
- **Bridge Nodes (Extremist→Mainstream):** {len(network_analysis.bridge_nodes)}
- **Passive Consumers:** {network_analysis.passive_consumers:,}

### Network Dynamics
- **Centralization:** {network_analysis.centralization:.1%}
- **Echo Chamber Strength:** {network_analysis.echo_chamber_strength:.1%}
- **Cross-Partisan Spillover:** {network_analysis.cross_partisan_spillover:.1%}

### Violence Diffusion
- **Core Violence Level:** {network_analysis.origin_violence_level:.2f}
- **Periphery Violence Level:** {network_analysis.periphery_violence_level:.2f}
- **Radicalization Gradient:** {network_analysis.radicalization_gradient:.2f}

---

## Intervention Targets

### High-Leverage Nodes (Remove for Maximum Disruption)
{chr(10).join(f'- @{node}' for node in network_analysis.high_leverage_nodes)}

### Counter-Narrative Entry Points
{chr(10).join(f'- @{node}' for node in network_analysis.counter_narrative_entry_points)}

---

## Real-Time Alerts ({len(alerts)})

{chr(10).join(f"### Alert {i+1} - {alert.severity}\\n**Tweet:** {alert.tweet_id}\\n**Author:** @{alert.author}\\n**Violence Type:** {alert.violence_type}\\n**Behavioral Impact:** +{alert.behavioral_impact:.1%}\\n**Actions:** {'Law enforcement notified' if alert.law_enforcement_notification else 'Monitor'}\\n" for i, alert in enumerate(alerts[:5]))}

---

## Recommendations

1. **Content Moderation:** Prioritize tweets with stochastic terrorism risk
2. **Network Disruption:** Remove high-leverage nodes: {', '.join('@' + n for n in network_analysis.high_leverage_nodes[:3])}
3. **Counter-Narrative:** Deploy at entry points: {', '.join('@' + n for n in network_analysis.counter_narrative_entry_points[:3])}
4. **Law Enforcement:** {len([a for a in alerts if a.law_enforcement_notification])} tweets require notification
5. **Platform Policy:** Address algorithmic amplification bias ({virality_analysis.platform_recommendation_bias:.1%})
"""
    
    return report


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    'ViolentTweet',
    'ViolenceViralityAnalysis',
    'ViolenceNetworkAnalysis',
    'RealTimeViolenceAlert',
    'TwitterForensicsPartisanViolenceIntegration',
    'enhance_twitter_forensics_with_violence_detection',
    'generate_twitter_violence_report'
]
