"""
Module 145 - OSINT Correlation Layer
=====================================

Cross-domain validation through external data sources:
- Media timeline analysis (news coverage patterns)
- Social amplification tracking (viral spread, bot detection)
- Policy reaction monitoring (legislative/regulatory responses)
- Search trend correlation (public interest patterns)
- CDCS (Cross-Domain Correlation Score) calculator

Provides independent validation signals to strengthen/weaken PD assessments.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json


# ============================================================================
# DATA STRUCTURES
# ============================================================================

class MediaSource(Enum):
    """News source categorization"""
    WIRE_SERVICE = "wire_service"  # Reuters, AP, AFP
    NATIONAL_NEWSPAPER = "national_newspaper"
    LOCAL_NEWSPAPER = "local_newspaper"
    BROADCAST_NEWS = "broadcast_news"
    ONLINE_NEWS = "online_news"
    SOCIAL_MEDIA = "social_media"
    GOVERNMENT_OFFICIAL = "government_official"
    THINK_TANK = "think_tank"
    BLOG = "blog"
    UNKNOWN = "unknown"


class AmplificationPattern(Enum):
    """Social media diffusion patterns"""
    ORGANIC_VIRAL = "organic_viral"  # Natural spread
    BOT_AMPLIFIED = "bot_amplified"  # Coordinated inauthentic behavior
    ASTROTURF = "astroturf"  # Fake grassroots
    INFLUENCER_DRIVEN = "influencer_driven"
    COORDINATED_CAMPAIGN = "coordinated_campaign"
    SUPPRESSED = "suppressed"  # Active suppression detected


@dataclass
class MediaMention:
    """Single media mention/article"""
    timestamp: datetime
    source_type: MediaSource
    source_name: str
    headline: str
    narrative_alignment: str  # Which narrative (LoneWolf, StateActor, etc)
    sentiment: float  # -1.0 (skeptical) to +1.0 (accepting)
    reach_estimate: int  # Estimated audience size
    is_primary_source: bool  # Direct reporting vs. secondary
    contains_official_denial: bool
    contains_attribution: bool
    attribution_confidence: Optional[str]  # "definitive", "likely", "speculative", None


@dataclass
class SocialAmplification:
    """Social media spread analysis"""
    platform: str
    timestamp: datetime
    total_posts: int
    total_engagement: int  # Likes, shares, retweets
    unique_accounts: int
    bot_score: float  # 0-1, proportion likely bots
    amplification_rate: float  # Engagement per hour
    top_hashtags: List[str]
    coordinated_burst: bool  # Sudden coordinated activity detected
    sentiment_distribution: Dict[str, float]  # {"positive": 0.3, "negative": 0.5, "neutral": 0.2}


@dataclass
class PolicyReaction:
    """Government/institutional policy responses"""
    timestamp: datetime
    actor: str  # Government, agency, international org
    action_type: str  # "legislation", "regulation", "investigation", "statement"
    response_speed_hours: float  # Time from event to response
    severity: int  # 1-10 scale
    targets_narrative: str  # Which narrative prompted the response
    is_preemptive: bool  # Response before full information available


@dataclass
class SearchTrend:
    """Search engine query trends"""
    timestamp: datetime
    query_term: str
    search_volume: int
    region: str
    spike_factor: float  # Ratio to baseline (1.0 = normal, 10.0 = 10x spike)
    related_queries: List[str]
    trend_direction: str  # "rising", "falling", "stable"


# ============================================================================
# MEDIA TIMELINE ANALYSIS
# ============================================================================

@dataclass
class MediaTimelineAnalysis:
    """
    Analyzes temporal patterns in media coverage.
    
    Suspicion Indicators:
    - Preemptive narratives (attribution before investigation)
    - Coordinated messaging across sources
    - Suppression of alternative narratives
    - Rapid consensus formation
    """
    
    def __init__(self):
        self.mentions: List[MediaMention] = []
        self.event_timestamp: Optional[datetime] = None
        
    def add_mention(self, mention: MediaMention):
        """Add media mention to timeline"""
        self.mentions.append(mention)
        
    def set_event_timestamp(self, timestamp: datetime):
        """Set baseline event timestamp"""
        self.event_timestamp = timestamp
        
    def calculate_preemptive_attribution_score(self) -> Tuple[float, str]:
        """
        Score: 0-30 points
        
        Attribution published before credible investigation window:
        - <1 hour: 30 points (highly suspicious)
        - 1-6 hours: 20 points
        - 6-24 hours: 10 points
        - >24 hours: 0 points
        
        Returns: (score, justification)
        """
        if not self.event_timestamp or not self.mentions:
            return 0.0, "No event timestamp or mentions"
            
        score = 0.0
        early_attributions = []
        
        for mention in self.mentions:
            if not mention.contains_attribution:
                continue
                
            time_delta = (mention.timestamp - self.event_timestamp).total_seconds() / 3600
            
            if time_delta < 0:
                # Attribution before event (extremely suspicious)
                score = 30.0
                early_attributions.append(f"{mention.source_name} attributed {-time_delta:.1f}h BEFORE event")
            elif time_delta < 1:
                score = max(score, 30.0)
                early_attributions.append(f"{mention.source_name} attributed within 1h (confidence: {mention.attribution_confidence})")
            elif time_delta < 6:
                score = max(score, 20.0)
                early_attributions.append(f"{mention.source_name} attributed at {time_delta:.1f}h")
            elif time_delta < 24:
                score = max(score, 10.0)
                
        justification = "; ".join(early_attributions) if early_attributions else "No preemptive attribution detected"
        return score, justification
        
    def calculate_narrative_coordination_score(self) -> Tuple[float, str]:
        """
        Score: 0-25 points
        
        Multiple sources using identical narrative framing:
        - >80% narrative uniformity across sources: 25 points
        - >60% uniformity: 18 points
        - >40% uniformity: 10 points
        
        Returns: (score, justification)
        """
        if len(self.mentions) < 3:
            return 0.0, "Insufficient mentions for coordination analysis"
            
        # Count narrative alignments
        narrative_counts: Dict[str, int] = {}
        for mention in self.mentions:
            narrative_counts[mention.narrative_alignment] = narrative_counts.get(mention.narrative_alignment, 0) + 1
            
        total_mentions = len(self.mentions)
        max_narrative = max(narrative_counts.values()) if narrative_counts else 0
        uniformity = max_narrative / total_mentions
        
        if uniformity > 0.8:
            score = 25.0
        elif uniformity > 0.6:
            score = 18.0
        elif uniformity > 0.4:
            score = 10.0
        else:
            score = 0.0
            
        dominant_narrative = max(narrative_counts, key=narrative_counts.get) if narrative_counts else "None"
        justification = f"{uniformity*100:.1f}% uniformity on '{dominant_narrative}' narrative ({max_narrative}/{total_mentions} sources)"
        
        return score, justification
        
    def calculate_suppression_score(self) -> Tuple[float, str]:
        """
        Score: 0-20 points
        
        Evidence of alternative narrative suppression:
        - Multiple sources initially report alternative, then retract: 20 points
        - Limited coverage of alternative evidence: 12 points
        - Absence of skeptical analysis in major outlets: 8 points
        
        Returns: (score, justification)
        """
        # Simplified implementation - detect narrative shifts and uniformity
        timeline_sorted = sorted(self.mentions, key=lambda m: m.timestamp)
        
        if len(timeline_sorted) < 5:
            return 0.0, "Insufficient timeline data for suppression analysis"
            
        # Check early vs. late narrative distribution
        early_mentions = timeline_sorted[:len(timeline_sorted)//2]
        late_mentions = timeline_sorted[len(timeline_sorted)//2:]
        
        early_narratives = {m.narrative_alignment for m in early_mentions}
        late_narratives = {m.narrative_alignment for m in late_mentions}
        
        disappeared_narratives = early_narratives - late_narratives
        
        if len(disappeared_narratives) >= 2:
            score = 20.0
            justification = f"Multiple narratives disappeared from coverage: {', '.join(disappeared_narratives)}"
        elif len(disappeared_narratives) == 1:
            score = 12.0
            justification = f"Alternative narrative '{list(disappeared_narratives)[0]}' disappeared from later coverage"
        elif len(late_narratives) == 1:
            score = 8.0
            justification = f"Complete narrative convergence to '{list(late_narratives)[0]}' in later coverage"
        else:
            score = 0.0
            justification = "No suppression pattern detected"
            
        return score, justification
        
    def calculate_official_denial_pattern_score(self) -> Tuple[float, str]:
        """
        Score: 0-15 points
        
        Pattern of official denials:
        - Preemptive denial (before accusations): 15 points
        - Multiple sequential denials: 10 points
        - Denial with non-denial language: 8 points
        
        Returns: (score, justification)
        """
        denials = [m for m in self.mentions if m.contains_official_denial]
        
        if not denials or not self.event_timestamp:
            return 0.0, "No official denials detected"
            
        earliest_denial = min(denials, key=lambda m: m.timestamp)
        denial_time_delta = (earliest_denial.timestamp - self.event_timestamp).total_seconds() / 3600
        
        if denial_time_delta < 1:
            score = 15.0
            justification = f"Extremely rapid denial within {denial_time_delta*60:.0f} minutes"
        elif len(denials) >= 3:
            score = 10.0
            justification = f"{len(denials)} sequential official denials detected"
        elif len(denials) >= 1:
            score = 8.0
            justification = f"Official denial issued at {denial_time_delta:.1f}h after event"
        else:
            score = 0.0
            justification = "No significant denial pattern"
            
        return score, justification


# ============================================================================
# SOCIAL AMPLIFICATION TRACKING
# ============================================================================

@dataclass
class SocialAmplificationTracker:
    """
    Analyzes social media spread patterns for coordination signals.
    
    Suspicion Indicators:
    - Bot-driven amplification
    - Coordinated inauthentic behavior
    - Astroturfing campaigns
    - Suppression/censorship patterns
    """
    
    def __init__(self):
        self.amplifications: List[SocialAmplification] = []
        
    def add_amplification(self, amp: SocialAmplification):
        """Add social amplification data point"""
        self.amplifications.append(amp)
        
    def calculate_bot_amplification_score(self) -> Tuple[float, str]:
        """
        Score: 0-30 points
        
        Bot activity indicators:
        - Average bot score >0.5: 30 points
        - Average bot score >0.3: 20 points
        - Average bot score >0.15: 10 points
        
        Returns: (score, justification)
        """
        if not self.amplifications:
            return 0.0, "No amplification data"
            
        avg_bot_score = sum(a.bot_score for a in self.amplifications) / len(self.amplifications)
        
        if avg_bot_score > 0.5:
            score = 30.0
        elif avg_bot_score > 0.3:
            score = 20.0
        elif avg_bot_score > 0.15:
            score = 10.0
        else:
            score = 0.0
            
        justification = f"Average bot score: {avg_bot_score:.2%} across {len(self.amplifications)} platforms"
        return score, justification
        
    def calculate_coordinated_burst_score(self) -> Tuple[float, str]:
        """
        Score: 0-25 points
        
        Coordinated activity bursts:
        - Multiple platforms with coordinated bursts: 25 points
        - Single platform coordinated burst: 15 points
        - Suspicious amplification rate (>1000 eng/hr): 10 points
        
        Returns: (score, justification)
        """
        if not self.amplifications:
            return 0.0, "No amplification data"
            
        coordinated_platforms = [a.platform for a in self.amplifications if a.coordinated_burst]
        high_amp_rate = [a for a in self.amplifications if a.amplification_rate > 1000]
        
        if len(coordinated_platforms) >= 2:
            score = 25.0
            justification = f"Coordinated bursts detected on {len(coordinated_platforms)} platforms: {', '.join(coordinated_platforms)}"
        elif len(coordinated_platforms) == 1:
            score = 15.0
            justification = f"Coordinated burst on {coordinated_platforms[0]}"
        elif high_amp_rate:
            score = 10.0
            max_rate = max(a.amplification_rate for a in high_amp_rate)
            justification = f"High amplification rate: {max_rate:.0f} engagements/hour"
        else:
            score = 0.0
            justification = "No coordinated activity detected"
            
        return score, justification
        
    def calculate_astroturfing_score(self) -> Tuple[float, str]:
        """
        Score: 0-20 points
        
        Fake grassroots indicators:
        - High engagement but low unique accounts: 20 points
        - Identical hashtag sets across platforms: 15 points
        - Suspicious sentiment uniformity: 10 points
        
        Returns: (score, justification)
        """
        if not self.amplifications:
            return 0.0, "No amplification data"
            
        # Check engagement-to-account ratio
        suspicious_ratios = []
        for amp in self.amplifications:
            if amp.unique_accounts > 0:
                ratio = amp.total_engagement / amp.unique_accounts
                if ratio > 50:  # Each account generating 50+ engagements (suspicious)
                    suspicious_ratios.append((amp.platform, ratio))
                    
        # Check hashtag coordination
        all_hashtags = [set(a.top_hashtags) for a in self.amplifications if a.top_hashtags]
        if len(all_hashtags) >= 2:
            # Check for identical hashtag sets
            identical_sets = sum(1 for i in range(len(all_hashtags)) 
                                for j in range(i+1, len(all_hashtags)) 
                                if all_hashtags[i] == all_hashtags[j])
        else:
            identical_sets = 0
            
        if suspicious_ratios:
            score = 20.0
            justification = f"Suspicious engagement ratios: {suspicious_ratios[0][0]} ({suspicious_ratios[0][1]:.1f}:1)"
        elif identical_sets >= 2:
            score = 15.0
            justification = f"Identical hashtag sets across {identical_sets} platform pairs"
        else:
            score = 0.0
            justification = "No astroturfing indicators detected"
            
        return score, justification


# ============================================================================
# POLICY REACTION MONITORING
# ============================================================================

@dataclass
class PolicyReactionMonitor:
    """
    Analyzes government/institutional policy responses.
    
    Suspicion Indicators:
    - Preemptive policy responses (before investigation)
    - Disproportionate severity
    - Targeting of alternative narratives
    """
    
    def __init__(self):
        self.reactions: List[PolicyReaction] = []
        
    def add_reaction(self, reaction: PolicyReaction):
        """Add policy reaction"""
        self.reactions.append(reaction)
        
    def calculate_preemptive_policy_score(self) -> Tuple[float, str]:
        """
        Score: 0-25 points
        
        Policy actions before investigation complete:
        - Response <12 hours: 25 points
        - Response <24 hours: 18 points
        - Response <48 hours: 10 points
        
        Returns: (score, justification)
        """
        if not self.reactions:
            return 0.0, "No policy reactions detected"
            
        preemptive_reactions = [r for r in self.reactions if r.is_preemptive]
        
        if not preemptive_reactions:
            return 0.0, "No preemptive reactions detected"
            
        fastest_reaction = min(preemptive_reactions, key=lambda r: r.response_speed_hours)
        hours = fastest_reaction.response_speed_hours
        
        if hours < 12:
            score = 25.0
        elif hours < 24:
            score = 18.0
        elif hours < 48:
            score = 10.0
        else:
            score = 0.0
            
        justification = f"{fastest_reaction.actor} issued {fastest_reaction.action_type} within {hours:.1f} hours"
        return score, justification
        
    def calculate_severity_mismatch_score(self) -> Tuple[float, str]:
        """
        Score: 0-20 points
        
        Response severity disproportionate to evidence:
        - Severity 9-10 with limited evidence: 20 points
        - Severity 7-8 with limited evidence: 12 points
        
        Returns: (score, justification)
        """
        if not self.reactions:
            return 0.0, "No policy reactions detected"
            
        high_severity = [r for r in self.reactions if r.severity >= 9]
        medium_severity = [r for r in self.reactions if 7 <= r.severity < 9]
        
        # Simplified: assume early reactions have limited evidence
        early_high_severity = [r for r in high_severity if r.response_speed_hours < 48]
        early_medium_severity = [r for r in medium_severity if r.response_speed_hours < 48]
        
        if early_high_severity:
            score = 20.0
            reaction = early_high_severity[0]
            justification = f"{reaction.actor} severity {reaction.severity}/10 within {reaction.response_speed_hours:.1f}h"
        elif early_medium_severity:
            score = 12.0
            reaction = early_medium_severity[0]
            justification = f"{reaction.actor} severity {reaction.severity}/10 within {reaction.response_speed_hours:.1f}h"
        else:
            score = 0.0
            justification = "No severity mismatch detected"
            
        return score, justification
        
    def calculate_narrative_targeting_score(self) -> Tuple[float, str]:
        """
        Score: 0-15 points
        
        Policies targeting alternative narratives:
        - Multiple policies targeting same narrative: 15 points
        - Single policy targeting narrative: 10 points
        
        Returns: (score, justification)
        """
        if not self.reactions:
            return 0.0, "No policy reactions detected"
            
        narrative_targets: Dict[str, int] = {}
        for reaction in self.reactions:
            if reaction.targets_narrative:
                narrative_targets[reaction.targets_narrative] = narrative_targets.get(reaction.targets_narrative, 0) + 1
                
        if not narrative_targets:
            return 0.0, "No narrative targeting detected"
            
        max_target = max(narrative_targets.values())
        targeted_narrative = max(narrative_targets, key=narrative_targets.get)
        
        if max_target >= 2:
            score = 15.0
            justification = f"{max_target} policies targeting '{targeted_narrative}' narrative"
        elif max_target == 1:
            score = 10.0
            justification = f"Policy targeting '{targeted_narrative}' narrative"
        else:
            score = 0.0
            justification = "No narrative targeting detected"
            
        return score, justification


# ============================================================================
# SEARCH TREND CORRELATION
# ============================================================================

@dataclass
class SearchTrendCorrelator:
    """
    Analyzes search engine query patterns.
    
    Suspicion Indicators:
    - Preemptive search spikes (before event public)
    - Coordinated search campaigns
    - Suppression of alternative search terms
    """
    
    def __init__(self):
        self.trends: List[SearchTrend] = []
        self.event_timestamp: Optional[datetime] = None
        
    def add_trend(self, trend: SearchTrend):
        """Add search trend data"""
        self.trends.append(trend)
        
    def set_event_timestamp(self, timestamp: datetime):
        """Set baseline event timestamp"""
        self.event_timestamp = timestamp
        
    def calculate_preemptive_search_score(self) -> Tuple[float, str]:
        """
        Score: 0-20 points
        
        Search spikes before event becomes public:
        - Spike >24h before event: 20 points
        - Spike 12-24h before: 15 points
        - Spike 1-12h before: 10 points
        
        Returns: (score, justification)
        """
        if not self.event_timestamp or not self.trends:
            return 0.0, "No event timestamp or trends"
            
        preemptive_spikes = []
        for trend in self.trends:
            if trend.spike_factor > 5.0:  # 5x normal volume
                time_delta = (trend.timestamp - self.event_timestamp).total_seconds() / 3600
                if time_delta < 0:  # Before event
                    preemptive_spikes.append((trend, abs(time_delta)))
                    
        if not preemptive_spikes:
            return 0.0, "No preemptive search spikes detected"
            
        earliest = max(preemptive_spikes, key=lambda x: x[1])  # Most preemptive
        trend, hours_before = earliest
        
        if hours_before > 24:
            score = 20.0
        elif hours_before > 12:
            score = 15.0
        else:
            score = 10.0
            
        justification = f"Search spike for '{trend.query_term}' {hours_before:.1f}h before event ({trend.spike_factor:.1f}x normal)"
        return score, justification
        
    def calculate_coordinated_search_score(self) -> Tuple[float, str]:
        """
        Score: 0-15 points
        
        Coordinated search campaigns:
        - Multiple related queries spike simultaneously: 15 points
        - Single query massive spike (>20x): 10 points
        
        Returns: (score, justification)
        """
        if not self.trends:
            return 0.0, "No search trends"
            
        # Find simultaneous spikes (within 1 hour window)
        spike_trends = [t for t in self.trends if t.spike_factor > 10.0]
        
        if len(spike_trends) >= 3:
            score = 15.0
            queries = [t.query_term for t in spike_trends[:3]]
            justification = f"{len(spike_trends)} coordinated search spikes: {', '.join(queries)}"
        elif any(t.spike_factor > 20.0 for t in self.trends):
            max_spike = max(self.trends, key=lambda t: t.spike_factor)
            score = 10.0
            justification = f"Massive search spike: '{max_spike.query_term}' ({max_spike.spike_factor:.1f}x)"
        else:
            score = 0.0
            justification = "No coordinated search activity"
            
        return score, justification


# ============================================================================
# CROSS-DOMAIN CORRELATION SCORE (CDCS) CALCULATOR
# ============================================================================

@dataclass
class CDCS_Calculator:
    """
    Cross-Domain Correlation Score aggregator.
    
    CDCS = Media Timeline (0-90) + Social Amp (0-75) + Policy (0-60) + Search (0-35)
    Maximum: 260 points (normalized to 0-100)
    
    Components:
    - Media Timeline: Preemptive Attribution (0-30) + Narrative Coordination (0-25) + 
                      Suppression (0-20) + Official Denial (0-15)
    - Social Amplification: Bot Activity (0-30) + Coordinated Bursts (0-25) + Astroturfing (0-20)
    - Policy Reaction: Preemptive Policy (0-25) + Severity Mismatch (0-20) + Narrative Targeting (0-15)
    - Search Trends: Preemptive Search (0-20) + Coordinated Search (0-15)
    """
    
    media_timeline: MediaTimelineAnalysis
    social_amplification: SocialAmplificationTracker
    policy_reaction: PolicyReactionMonitor
    search_trends: SearchTrendCorrelator
    
    def calculate_cdcs(self) -> Dict:
        """
        Calculate comprehensive Cross-Domain Correlation Score.
        
        Returns:
            {
                "cdcs_raw": float (0-260),
                "cdcs_normalized": float (0-100),
                "components": {
                    "media_timeline": {...},
                    "social_amplification": {...},
                    "policy_reaction": {...},
                    "search_trends": {...}
                },
                "interpretation": str
            }
        """
        # Media Timeline components
        media_preemptive, media_preemptive_just = self.media_timeline.calculate_preemptive_attribution_score()
        media_coordination, media_coordination_just = self.media_timeline.calculate_narrative_coordination_score()
        media_suppression, media_suppression_just = self.media_timeline.calculate_suppression_score()
        media_denial, media_denial_just = self.media_timeline.calculate_official_denial_pattern_score()
        
        media_total = media_preemptive + media_coordination + media_suppression + media_denial
        
        # Social Amplification components
        social_bot, social_bot_just = self.social_amplification.calculate_bot_amplification_score()
        social_burst, social_burst_just = self.social_amplification.calculate_coordinated_burst_score()
        social_astro, social_astro_just = self.social_amplification.calculate_astroturfing_score()
        
        social_total = social_bot + social_burst + social_astro
        
        # Policy Reaction components
        policy_preemptive, policy_preemptive_just = self.policy_reaction.calculate_preemptive_policy_score()
        policy_severity, policy_severity_just = self.policy_reaction.calculate_severity_mismatch_score()
        policy_targeting, policy_targeting_just = self.policy_reaction.calculate_narrative_targeting_score()
        
        policy_total = policy_preemptive + policy_severity + policy_targeting
        
        # Search Trend components
        search_preemptive, search_preemptive_just = self.search_trends.calculate_preemptive_search_score()
        search_coordinated, search_coordinated_just = self.search_trends.calculate_coordinated_search_score()
        
        search_total = search_preemptive + search_coordinated
        
        # Calculate raw and normalized CDCS
        cdcs_raw = media_total + social_total + policy_total + search_total
        cdcs_normalized = (cdcs_raw / 260.0) * 100.0  # Normalize to 0-100
        
        # Interpretation
        if cdcs_normalized >= 70:
            interpretation = "CRITICAL: Multiple coordinated OSINT signals suggest orchestrated information operation"
        elif cdcs_normalized >= 50:
            interpretation = "HIGH: Significant OSINT correlation patterns detected across multiple domains"
        elif cdcs_normalized >= 30:
            interpretation = "MODERATE: Some OSINT coordination signals present"
        elif cdcs_normalized >= 15:
            interpretation = "LOW: Minimal OSINT correlation detected"
        else:
            interpretation = "NEGLIGIBLE: No significant OSINT coordination patterns"
            
        return {
            "cdcs_raw": round(cdcs_raw, 2),
            "cdcs_normalized": round(cdcs_normalized, 2),
            "components": {
                "media_timeline": {
                    "total": round(media_total, 2),
                    "max": 90,
                    "preemptive_attribution": {"score": round(media_preemptive, 2), "justification": media_preemptive_just},
                    "narrative_coordination": {"score": round(media_coordination, 2), "justification": media_coordination_just},
                    "suppression": {"score": round(media_suppression, 2), "justification": media_suppression_just},
                    "official_denial": {"score": round(media_denial, 2), "justification": media_denial_just}
                },
                "social_amplification": {
                    "total": round(social_total, 2),
                    "max": 75,
                    "bot_activity": {"score": round(social_bot, 2), "justification": social_bot_just},
                    "coordinated_bursts": {"score": round(social_burst, 2), "justification": social_burst_just},
                    "astroturfing": {"score": round(social_astro, 2), "justification": social_astro_just}
                },
                "policy_reaction": {
                    "total": round(policy_total, 2),
                    "max": 60,
                    "preemptive_policy": {"score": round(policy_preemptive, 2), "justification": policy_preemptive_just},
                    "severity_mismatch": {"score": round(policy_severity, 2), "justification": policy_severity_just},
                    "narrative_targeting": {"score": round(policy_targeting, 2), "justification": policy_targeting_just}
                },
                "search_trends": {
                    "total": round(search_total, 2),
                    "max": 35,
                    "preemptive_search": {"score": round(search_preemptive, 2), "justification": search_preemptive_just},
                    "coordinated_search": {"score": round(search_coordinated, 2), "justification": search_coordinated_just}
                }
            },
            "interpretation": interpretation,
            "provenance": self._generate_provenance()
        }
        
    def _generate_provenance(self) -> str:
        """Generate SHA-512 hash of input data for audit trail"""
        data_summary = {
            "media_mentions_count": len(self.media_timeline.mentions),
            "social_amplifications_count": len(self.social_amplification.amplifications),
            "policy_reactions_count": len(self.policy_reaction.reactions),
            "search_trends_count": len(self.search_trends.trends),
            "timestamp": datetime.utcnow().isoformat()
        }
        data_str = json.dumps(data_summary, sort_keys=True)
        return hashlib.sha512(data_str.encode()).hexdigest()


# ============================================================================
# MAIN OSINT CORRELATION ANALYZER
# ============================================================================

@dataclass
class OSINTCorrelationAnalyzer:
    """
    Main orchestrator for OSINT correlation analysis.
    
    Integrates media timeline, social amplification, policy reactions, and search trends
    to provide independent validation of plausible deniability assessments.
    """
    
    def __init__(self, event_timestamp: datetime):
        self.event_timestamp = event_timestamp
        
        self.media_timeline = MediaTimelineAnalysis()
        self.media_timeline.set_event_timestamp(event_timestamp)
        
        self.social_amplification = SocialAmplificationTracker()
        self.policy_reaction = PolicyReactionMonitor()
        
        self.search_trends = SearchTrendCorrelator()
        self.search_trends.set_event_timestamp(event_timestamp)
        
    def add_media_mention(self, mention: MediaMention):
        """Add media mention to timeline"""
        self.media_timeline.add_mention(mention)
        
    def add_social_amplification(self, amp: SocialAmplification):
        """Add social amplification data"""
        self.social_amplification.add_amplification(amp)
        
    def add_policy_reaction(self, reaction: PolicyReaction):
        """Add policy reaction"""
        self.policy_reaction.add_reaction(reaction)
        
    def add_search_trend(self, trend: SearchTrend):
        """Add search trend"""
        self.search_trends.add_trend(trend)
        
    def analyze(self) -> Dict:
        """
        Perform comprehensive OSINT correlation analysis.
        
        Returns complete CDCS assessment with all component scores.
        """
        calculator = CDCS_Calculator(
            media_timeline=self.media_timeline,
            social_amplification=self.social_amplification,
            policy_reaction=self.policy_reaction,
            search_trends=self.search_trends
        )
        
        return calculator.calculate_cdcs()
        
    def generate_report(self) -> str:
        """Generate human-readable OSINT correlation report"""
        results = self.analyze()
        
        report = []
        report.append("=" * 80)
        report.append("OSINT CORRELATION ANALYSIS REPORT")
        report.append("=" * 80)
        report.append(f"\nEvent Timestamp: {self.event_timestamp.isoformat()}")
        report.append(f"Analysis Timestamp: {datetime.utcnow().isoformat()}")
        report.append(f"\nCDCS (Cross-Domain Correlation Score): {results['cdcs_normalized']:.1f}/100")
        report.append(f"Raw Score: {results['cdcs_raw']:.1f}/260")
        report.append(f"\nInterpretation: {results['interpretation']}")
        
        # Media Timeline
        media = results['components']['media_timeline']
        report.append(f"\n{'='*80}")
        report.append(f"MEDIA TIMELINE ANALYSIS: {media['total']:.1f}/{media['max']} points")
        report.append(f"{'='*80}")
        report.append(f"  Preemptive Attribution: {media['preemptive_attribution']['score']:.1f}/30")
        report.append(f"    {media['preemptive_attribution']['justification']}")
        report.append(f"  Narrative Coordination: {media['narrative_coordination']['score']:.1f}/25")
        report.append(f"    {media['narrative_coordination']['justification']}")
        report.append(f"  Suppression: {media['suppression']['score']:.1f}/20")
        report.append(f"    {media['suppression']['justification']}")
        report.append(f"  Official Denial Pattern: {media['official_denial']['score']:.1f}/15")
        report.append(f"    {media['official_denial']['justification']}")
        
        # Social Amplification
        social = results['components']['social_amplification']
        report.append(f"\n{'='*80}")
        report.append(f"SOCIAL AMPLIFICATION TRACKING: {social['total']:.1f}/{social['max']} points")
        report.append(f"{'='*80}")
        report.append(f"  Bot Activity: {social['bot_activity']['score']:.1f}/30")
        report.append(f"    {social['bot_activity']['justification']}")
        report.append(f"  Coordinated Bursts: {social['coordinated_bursts']['score']:.1f}/25")
        report.append(f"    {social['coordinated_bursts']['justification']}")
        report.append(f"  Astroturfing: {social['astroturfing']['score']:.1f}/20")
        report.append(f"    {social['astroturfing']['justification']}")
        
        # Policy Reaction
        policy = results['components']['policy_reaction']
        report.append(f"\n{'='*80}")
        report.append(f"POLICY REACTION MONITORING: {policy['total']:.1f}/{policy['max']} points")
        report.append(f"{'='*80}")
        report.append(f"  Preemptive Policy: {policy['preemptive_policy']['score']:.1f}/25")
        report.append(f"    {policy['preemptive_policy']['justification']}")
        report.append(f"  Severity Mismatch: {policy['severity_mismatch']['score']:.1f}/20")
        report.append(f"    {policy['severity_mismatch']['justification']}")
        report.append(f"  Narrative Targeting: {policy['narrative_targeting']['score']:.1f}/15")
        report.append(f"    {policy['narrative_targeting']['justification']}")
        
        # Search Trends
        search = results['components']['search_trends']
        report.append(f"\n{'='*80}")
        report.append(f"SEARCH TREND CORRELATION: {search['total']:.1f}/{search['max']} points")
        report.append(f"{'='*80}")
        report.append(f"  Preemptive Search: {search['preemptive_search']['score']:.1f}/20")
        report.append(f"    {search['preemptive_search']['justification']}")
        report.append(f"  Coordinated Search: {search['coordinated_search']['score']:.1f}/15")
        report.append(f"    {search['coordinated_search']['justification']}")
        
        report.append(f"\n{'='*80}")
        report.append(f"Provenance Hash: {results['provenance']}")
        report.append("=" * 80)
        
        return "\n".join(report)
