"""
Misinformation Indices - Metrics for tracking misinformation spread and correction.

Based on societal indices from psych.md documentation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime
import math

from ..core.base import PsychModel


class MisinformationType(Enum):
    """Types of misinformation."""
    FABRICATED = "fabricated"  # Completely false
    MANIPULATED = "manipulated"  # Distorted truth
    MISLEADING = "misleading"  # Out of context
    SATIRE = "satire"  # Misunderstood parody
    FALSE_CONTEXT = "false_context"  # Real content, wrong context
    IMPOSTER = "imposter"  # Fake sources
    PROPAGANDA = "propaganda"  # State-sponsored


class ViralityStage(Enum):
    """Stages of viral spread."""
    SEEDING = "seeding"
    EARLY_SPREAD = "early_spread"
    EXPONENTIAL = "exponential"
    PEAK = "peak"
    PLATEAU = "plateau"
    DECLINE = "decline"


@dataclass
class MisinformationClaim:
    """A tracked misinformation claim."""
    claim_id: str
    content: str
    type: MisinformationType
    first_seen: datetime
    source_platform: str
    share_count: int = 0
    debunk_count: int = 0
    correction_reach: int = 0
    audience_exposed: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DebunkingEffort:
    """A fact-check or debunking attempt."""
    debunk_id: str
    claim_id: str
    source: str
    reach: int
    engagement: int
    timestamp: datetime
    effectiveness_score: float = 0.0


class FactCheckingEffectivenessIndex(PsychModel):
    """
    Measures how effective fact-checking efforts are at countering misinformation.
    
    Index = (Correction_Reach × Acceptance_Rate) / (Misinfo_Reach × Persistence_Rate)
    """
    
    def __init__(self):
        super().__init__()
        self.claims: Dict[str, MisinformationClaim] = {}
        self.debunks: Dict[str, List[DebunkingEffort]] = {}
        self.acceptance_baseline = 0.3  # 30% baseline acceptance of corrections
        
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze fact-checking effectiveness."""
        claim = data.get("claim")
        debunks = data.get("debunks", [])
        
        if not claim:
            return {"error": "No claim data provided"}
        
        # Calculate correction reach ratio
        total_debunk_reach = sum(d.get("reach", 0) for d in debunks)
        misinfo_reach = claim.get("audience_exposed", 1)
        reach_ratio = total_debunk_reach / max(misinfo_reach, 1)
        
        # Calculate acceptance rate
        corrections_accepted = claim.get("corrections_accepted", 0)
        corrections_seen = claim.get("corrections_seen", 1)
        acceptance_rate = corrections_accepted / max(corrections_seen, 1)
        
        # Calculate persistence rate (how much misinfo persists after debunking)
        initial_believers = claim.get("initial_believers", misinfo_reach * 0.4)
        current_believers = claim.get("current_believers", initial_believers * 0.7)
        persistence_rate = current_believers / max(initial_believers, 1)
        
        # Effectiveness Index
        numerator = reach_ratio * acceptance_rate
        denominator = persistence_rate if persistence_rate > 0 else 0.1
        effectiveness_index = numerator / denominator
        
        result = {
            "effectiveness_index": min(effectiveness_index, 10.0),  # Cap at 10
            "reach_ratio": reach_ratio,
            "acceptance_rate": acceptance_rate,
            "persistence_rate": persistence_rate,
            "interpretation": self._interpret_effectiveness(effectiveness_index),
            "recommendations": self._get_recommendations(reach_ratio, acceptance_rate, persistence_rate),
        }
        
        self._record_analysis(result)
        return result
    
    def _interpret_effectiveness(self, index: float) -> str:
        """Interpret the effectiveness index."""
        if index >= 2.0:
            return "Highly effective - corrections outpacing misinformation"
        elif index >= 1.0:
            return "Effective - corrections matching misinformation spread"
        elif index >= 0.5:
            return "Moderately effective - corrections making impact"
        elif index >= 0.2:
            return "Weakly effective - corrections struggling to compete"
        else:
            return "Ineffective - misinformation dominant"
    
    def _get_recommendations(
        self, reach_ratio: float, acceptance_rate: float, persistence_rate: float
    ) -> List[str]:
        """Generate recommendations based on metrics."""
        recs = []
        
        if reach_ratio < 0.5:
            recs.append("Increase correction distribution - debunks not reaching enough people")
        
        if acceptance_rate < 0.3:
            recs.append("Improve correction messaging - low acceptance rate")
            recs.append("Consider source credibility - trusted messengers needed")
        
        if persistence_rate > 0.7:
            recs.append("Repeated exposure needed - misinformation highly persistent")
            recs.append("Target core believer groups with tailored messaging")
        
        return recs if recs else ["Current strategy effective - maintain course"]


class DebunkingReachRatio(PsychModel):
    """
    Calculates the ratio of debunking reach to original misinformation reach.
    
    Studies show debunks typically reach only 10-20% of original audience.
    """
    
    def __init__(self):
        super().__init__()
        self.platform_decay_rates = {
            "twitter": 0.15,  # Corrections reach ~15% of misinfo audience
            "facebook": 0.12,
            "instagram": 0.08,
            "tiktok": 0.05,  # Hardest to correct
            "youtube": 0.20,
            "reddit": 0.25,  # Better correction culture
            "news": 0.30,
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate debunking reach ratio."""
        platform = data.get("platform", "twitter")
        misinfo_reach = data.get("misinfo_reach", 0)
        debunk_reach = data.get("debunk_reach", 0)
        time_delay_hours = data.get("time_delay_hours", 24)
        
        # Base ratio
        actual_ratio = debunk_reach / max(misinfo_reach, 1)
        
        # Expected ratio based on platform
        expected_ratio = self.platform_decay_rates.get(platform, 0.15)
        
        # Time decay - corrections lose 5% effectiveness per hour of delay
        time_penalty = math.exp(-0.05 * time_delay_hours)
        adjusted_expected = expected_ratio * time_penalty
        
        # Performance vs expectation
        performance = actual_ratio / max(adjusted_expected, 0.01)
        
        result = {
            "actual_reach_ratio": actual_ratio,
            "expected_reach_ratio": adjusted_expected,
            "platform_baseline": expected_ratio,
            "time_penalty_factor": time_penalty,
            "performance_vs_expected": performance,
            "reach_gap": misinfo_reach - debunk_reach,
            "interpretation": self._interpret(performance),
        }
        
        self._record_analysis(result)
        return result
    
    def _interpret(self, performance: float) -> str:
        """Interpret performance ratio."""
        if performance >= 2.0:
            return "Exceptional - debunk outperforming platform norms"
        elif performance >= 1.0:
            return "Good - meeting platform expectations"
        elif performance >= 0.5:
            return "Below average - consider amplification strategies"
        else:
            return "Poor - significant reach gap needs addressing"


class MisinformationSpreadIndex(PsychModel):
    """
    Models the spread dynamics of misinformation.
    
    Uses epidemiological SIR model adapted for information spread:
    - Susceptible: Haven't seen the claim
    - Infected: Believe the claim
    - Recovered: Have been corrected
    """
    
    def __init__(self):
        super().__init__()
        self.transmission_rate = 0.3  # Base rate of spread
        self.recovery_rate = 0.1  # Rate of accepting corrections
        self.immunity_rate = 0.05  # Rate of developing skepticism
        
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze misinformation spread dynamics."""
        population = data.get("population", 1000000)
        initial_infected = data.get("initial_infected", 100)
        days = data.get("days", 30)
        platform_factor = data.get("platform_virality", 1.0)
        
        # Adjust rates based on platform
        beta = self.transmission_rate * platform_factor
        gamma = self.recovery_rate
        
        # SIR model simulation
        S = population - initial_infected
        I = initial_infected
        R = 0
        
        trajectory = []
        for day in range(days):
            # Daily changes
            new_infections = (beta * S * I) / population
            new_recoveries = gamma * I
            
            S -= new_infections
            I += new_infections - new_recoveries
            R += new_recoveries
            
            trajectory.append({
                "day": day,
                "susceptible": int(S),
                "infected": int(I),
                "recovered": int(R),
            })
        
        # Calculate key metrics
        peak_infected = max(t["infected"] for t in trajectory)
        peak_day = next(i for i, t in enumerate(trajectory) if t["infected"] == peak_infected)
        final_infected = trajectory[-1]["infected"]
        total_ever_infected = population - trajectory[-1]["susceptible"]
        
        # Basic reproduction number R0
        R0 = beta / gamma
        
        result = {
            "R0": R0,
            "peak_infected": peak_infected,
            "peak_day": peak_day,
            "final_infected": final_infected,
            "total_ever_infected": int(total_ever_infected),
            "infection_rate": total_ever_infected / population,
            "trajectory": trajectory[:10],  # First 10 days
            "interpretation": self._interpret_R0(R0),
            "containment_needed": R0 > 1.0,
        }
        
        self._record_analysis(result)
        return result
    
    def _interpret_R0(self, R0: float) -> str:
        """Interpret R0 value."""
        if R0 > 3.0:
            return "Highly viral - rapid intervention needed"
        elif R0 > 2.0:
            return "Viral - spreading quickly"
        elif R0 > 1.0:
            return "Spreading - each person infects more than one other"
        elif R0 > 0.5:
            return "Contained - spread slowing"
        else:
            return "Dying out - natural decay"


class CorrectionAcceptanceRate(PsychModel):
    """
    Models factors affecting whether people accept corrections to misinformation.
    
    Based on research showing:
    - Identity-congruent corrections more effective
    - Source credibility matters
    - Repetition of correction helps
    - Detailed explanations outperform simple denials
    """
    
    def __init__(self):
        super().__init__()
        self.base_acceptance = 0.25  # 25% baseline
        
        self.acceptance_factors = {
            "trusted_source": 1.5,
            "detailed_explanation": 1.4,
            "visual_evidence": 1.3,
            "identity_affirming": 1.6,
            "repeated_exposure": 1.2,
            "social_consensus": 1.4,
            "expert_consensus": 1.5,
            "humor": 1.1,
        }
        
        self.resistance_factors = {
            "identity_threatening": 0.5,
            "politically_charged": 0.6,
            "emotionally_invested": 0.4,
            "conspiracy_adjacent": 0.3,
            "long_held_belief": 0.5,
            "social_cost": 0.6,
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate expected correction acceptance rate."""
        # Get applicable factors
        positive_factors = data.get("positive_factors", [])
        negative_factors = data.get("negative_factors", [])
        
        # Calculate multipliers
        positive_multiplier = 1.0
        for factor in positive_factors:
            if factor in self.acceptance_factors:
                positive_multiplier *= self.acceptance_factors[factor]
        
        negative_multiplier = 1.0
        for factor in negative_factors:
            if factor in self.resistance_factors:
                negative_multiplier *= self.resistance_factors[factor]
        
        # Final acceptance rate
        acceptance_rate = self.base_acceptance * positive_multiplier * negative_multiplier
        acceptance_rate = min(max(acceptance_rate, 0.01), 0.95)  # Cap between 1% and 95%
        
        # Confidence interval based on factor strength
        confidence_range = 0.1 * len(positive_factors + negative_factors)
        
        result = {
            "predicted_acceptance_rate": acceptance_rate,
            "base_rate": self.base_acceptance,
            "positive_multiplier": positive_multiplier,
            "negative_multiplier": negative_multiplier,
            "confidence_interval": {
                "low": max(acceptance_rate - confidence_range, 0.01),
                "high": min(acceptance_rate + confidence_range, 0.95),
            },
            "most_impactful_positive": max(
                positive_factors, 
                key=lambda x: self.acceptance_factors.get(x, 1.0),
                default=None
            ),
            "most_impactful_negative": max(
                negative_factors,
                key=lambda x: 1/self.resistance_factors.get(x, 1.0),
                default=None
            ),
            "recommendations": self._get_recommendations(positive_factors, negative_factors),
        }
        
        self._record_analysis(result)
        return result
    
    def _get_recommendations(
        self, current_positive: List[str], current_negative: List[str]
    ) -> List[str]:
        """Suggest ways to improve acceptance."""
        recs = []
        
        # Suggest unused positive factors
        unused_positive = set(self.acceptance_factors.keys()) - set(current_positive)
        top_unused = sorted(
            unused_positive, 
            key=lambda x: self.acceptance_factors[x], 
            reverse=True
        )[:3]
        
        for factor in top_unused:
            recs.append(f"Add {factor.replace('_', ' ')} to increase acceptance")
        
        # Suggest mitigation for negative factors
        for factor in current_negative:
            if factor == "identity_threatening":
                recs.append("Reframe correction to affirm core identity")
            elif factor == "politically_charged":
                recs.append("Use non-partisan sources and framing")
            elif factor == "emotionally_invested":
                recs.append("Allow face-saving interpretation")
        
        return recs[:5]


class AudienceTrustIndex(PsychModel):
    """
    Tracks audience trust levels in different information sources.
    
    Trust affects both susceptibility to misinformation and acceptance of corrections.
    """
    
    def __init__(self):
        super().__init__()
        self.trust_scores: Dict[str, float] = {}
        self.trust_history: Dict[str, List[Dict]] = {}
        
        # Default trust baselines
        self.default_trust = {
            "mainstream_media": 0.45,
            "social_media": 0.25,
            "government": 0.35,
            "scientists": 0.65,
            "doctors": 0.70,
            "friends_family": 0.75,
            "celebrities": 0.20,
            "fact_checkers": 0.50,
            "religious_leaders": 0.55,
            "local_news": 0.55,
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze trust patterns."""
        source = data.get("source")
        audience_segment = data.get("audience_segment", "general")
        
        # Get or initialize trust score
        key = f"{source}_{audience_segment}"
        current_trust = self.trust_scores.get(key, self.default_trust.get(source, 0.5))
        
        # Apply any trust events
        trust_events = data.get("trust_events", [])
        for event in trust_events:
            impact = event.get("impact", 0)
            current_trust = max(0, min(1, current_trust + impact))
        
        # Update stored trust
        self.trust_scores[key] = current_trust
        
        # Calculate trust stability
        history = self.trust_history.get(key, [])
        if len(history) >= 3:
            variance = sum((h["trust"] - current_trust) ** 2 for h in history[-3:]) / 3
            stability = 1 - min(variance * 10, 1)
        else:
            stability = 0.5
        
        # Record in history
        if key not in self.trust_history:
            self.trust_history[key] = []
        self.trust_history[key].append({
            "trust": current_trust,
            "timestamp": datetime.now().isoformat(),
        })
        
        result = {
            "source": source,
            "audience_segment": audience_segment,
            "trust_score": current_trust,
            "trust_stability": stability,
            "trust_category": self._categorize_trust(current_trust),
            "default_baseline": self.default_trust.get(source, 0.5),
            "deviation_from_baseline": current_trust - self.default_trust.get(source, 0.5),
            "implications": self._get_implications(source, current_trust),
        }
        
        self._record_analysis(result)
        return result
    
    def _categorize_trust(self, score: float) -> str:
        """Categorize trust level."""
        if score >= 0.8:
            return "High trust"
        elif score >= 0.6:
            return "Moderate trust"
        elif score >= 0.4:
            return "Mixed/neutral"
        elif score >= 0.2:
            return "Low trust"
        else:
            return "Deep distrust"
    
    def _get_implications(self, source: str, trust: float) -> Dict[str, str]:
        """Get implications of trust level."""
        return {
            "misinfo_susceptibility": "Low" if trust >= 0.6 else "High",
            "correction_effectiveness": "High" if trust >= 0.5 else "Low",
            "recommended_messenger": "Use this source" if trust >= 0.6 else "Find alternative messenger",
        }


class BehavioralConsistencyIndex(PsychModel):
    """
    Measures consistency between stated beliefs and actual behavior.
    
    High inconsistency can indicate:
    - Social desirability bias in reporting
    - Cognitive dissonance
    - Awareness-action gap
    """
    
    def __init__(self):
        super().__init__()
        self.behavior_mappings = {
            "vaccine_belief": ["vaccination_rate", "medical_appointment_adherence"],
            "climate_concern": ["carbon_footprint", "sustainable_purchases"],
            "health_consciousness": ["exercise_frequency", "diet_quality"],
            "political_engagement": ["voting_rate", "activism_participation"],
            "financial_prudence": ["savings_rate", "debt_level"],
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze belief-behavior consistency."""
        stated_beliefs = data.get("stated_beliefs", {})
        observed_behaviors = data.get("observed_behaviors", {})
        
        consistency_scores = {}
        gaps = []
        
        for belief, belief_strength in stated_beliefs.items():
            if belief in self.behavior_mappings:
                related_behaviors = self.behavior_mappings[belief]
                behavior_scores = [
                    observed_behaviors.get(b, 0.5) 
                    for b in related_behaviors 
                    if b in observed_behaviors
                ]
                
                if behavior_scores:
                    avg_behavior = sum(behavior_scores) / len(behavior_scores)
                    consistency = 1 - abs(belief_strength - avg_behavior)
                    consistency_scores[belief] = consistency
                    
                    if consistency < 0.5:
                        gaps.append({
                            "belief": belief,
                            "stated_strength": belief_strength,
                            "behavioral_expression": avg_behavior,
                            "gap": belief_strength - avg_behavior,
                        })
        
        # Overall consistency index
        if consistency_scores:
            overall_consistency = sum(consistency_scores.values()) / len(consistency_scores)
        else:
            overall_consistency = 0.5
        
        result = {
            "overall_consistency_index": overall_consistency,
            "belief_specific_consistency": consistency_scores,
            "significant_gaps": sorted(gaps, key=lambda x: abs(x["gap"]), reverse=True),
            "interpretation": self._interpret(overall_consistency),
            "implications": self._get_implications(overall_consistency, gaps),
        }
        
        self._record_analysis(result)
        return result
    
    def _interpret(self, consistency: float) -> str:
        """Interpret consistency score."""
        if consistency >= 0.8:
            return "High consistency - beliefs align with behaviors"
        elif consistency >= 0.6:
            return "Moderate consistency - some gaps present"
        elif consistency >= 0.4:
            return "Mixed - significant belief-behavior gaps"
        else:
            return "Low consistency - major disconnects between stated and actual"
    
    def _get_implications(self, consistency: float, gaps: List[Dict]) -> List[str]:
        """Get implications of consistency analysis."""
        implications = []
        
        if consistency < 0.5:
            implications.append("Survey responses may not predict actual behavior")
            implications.append("Consider observational data over self-report")
        
        for gap in gaps[:3]:
            if gap["gap"] > 0:
                implications.append(
                    f"High stated {gap['belief']} not reflected in behavior - "
                    "possible social desirability or intention-action gap"
                )
            else:
                implications.append(
                    f"Behavior exceeds stated {gap['belief']} - "
                    "possible hidden motivations or habits"
                )
        
        return implications
