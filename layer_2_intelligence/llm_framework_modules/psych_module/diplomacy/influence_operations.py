"""
Influence Operations - State and non-state actor influence campaign modeling.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set
from enum import Enum
from datetime import datetime
import math

from ..core.base import PsychModel


class InfluenceActorType(Enum):
    """Types of influence actors."""
    STATE = "state"
    PROXY = "proxy"
    NGO = "ngo"
    CORPORATION = "corporation"
    GRASSROOTS = "grassroots"
    ASTROTURF = "astroturf"
    HYBRID = "hybrid"


class InfluenceObjective(Enum):
    """Objectives of influence operations."""
    ELECTION_INTERFERENCE = "election_interference"
    POLICY_SHIFT = "policy_shift"
    PUBLIC_OPINION = "public_opinion"
    ALLIANCE_DISRUPTION = "alliance_disruption"
    ECONOMIC_ADVANTAGE = "economic_advantage"
    SOCIAL_DIVISION = "social_division"
    REGIME_SUPPORT = "regime_support"
    NARRATIVE_CONTROL = "narrative_control"


class InfluenceVector(Enum):
    """Vectors of influence."""
    SOCIAL_MEDIA = "social_media"
    TRADITIONAL_MEDIA = "traditional_media"
    ACADEMIC = "academic"
    CULTURAL = "cultural"
    ECONOMIC = "economic"
    POLITICAL_DONATION = "political_donation"
    LOBBYING = "lobbying"
    DIASPORA = "diaspora"


@dataclass
class InfluenceOperation:
    """An influence operation."""
    operation_id: str
    actor_type: InfluenceActorType
    objective: InfluenceObjective
    vectors: List[InfluenceVector]
    target_audiences: List[str]
    start_date: Optional[datetime] = None
    status: str = "active"
    resources_committed: float = 0.0
    effectiveness_estimate: float = 0.0


class InfluenceOperationAnalyzer(PsychModel):
    """
    Analyze influence operations for attribution and effectiveness.
    """
    
    def __init__(self):
        super().__init__()
        
        self.actor_signatures = {
            InfluenceActorType.STATE: {
                "resource_level": "high",
                "coordination": "tight",
                "narrative_consistency": "high",
                "operational_security": "high",
            },
            InfluenceActorType.PROXY: {
                "resource_level": "medium",
                "coordination": "loose",
                "narrative_consistency": "medium",
                "operational_security": "medium",
            },
            InfluenceActorType.ASTROTURF: {
                "resource_level": "medium",
                "coordination": "tight",
                "narrative_consistency": "high",
                "operational_security": "low",
            },
            InfluenceActorType.GRASSROOTS: {
                "resource_level": "low",
                "coordination": "organic",
                "narrative_consistency": "low",
                "operational_security": "low",
            },
        }
        
        self.vector_effectiveness = {
            InfluenceVector.SOCIAL_MEDIA: {"reach": 0.9, "credibility": 0.3, "cost": 0.2},
            InfluenceVector.TRADITIONAL_MEDIA: {"reach": 0.7, "credibility": 0.7, "cost": 0.6},
            InfluenceVector.ACADEMIC: {"reach": 0.3, "credibility": 0.9, "cost": 0.7},
            InfluenceVector.CULTURAL: {"reach": 0.5, "credibility": 0.6, "cost": 0.5},
            InfluenceVector.LOBBYING: {"reach": 0.2, "credibility": 0.5, "cost": 0.9},
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze an influence operation."""
        observed_behaviors = data.get("observed_behaviors", [])
        narrative_content = data.get("narrative_content", {})
        resource_indicators = data.get("resource_indicators", {})
        coordination_patterns = data.get("coordination_patterns", [])
        
        # Attribution analysis
        attribution_scores = self._analyze_attribution(
            observed_behaviors, coordination_patterns
        )
        
        # Objective analysis
        likely_objectives = self._identify_objectives(narrative_content)
        
        # Vector analysis
        active_vectors = data.get("vectors", [])
        vector_analysis = self._analyze_vectors(active_vectors)
        
        # Effectiveness assessment
        effectiveness = self._assess_effectiveness(
            vector_analysis, resource_indicators
        )
        
        # Countermeasure recommendations
        countermeasures = self._recommend_countermeasures(
            attribution_scores, active_vectors
        )
        
        result = {
            "attribution_scores": attribution_scores,
            "most_likely_actor": max(attribution_scores, key=attribution_scores.get),
            "likely_objectives": likely_objectives,
            "vector_analysis": vector_analysis,
            "effectiveness_assessment": effectiveness,
            "countermeasures": countermeasures,
            "confidence_level": self._calculate_confidence(attribution_scores),
        }
        
        self._record_analysis(result)
        return result
    
    def _analyze_attribution(
        self, behaviors: List[str], coordination: List[str]
    ) -> Dict[str, float]:
        """Analyze attribution to actor types."""
        scores = {actor.value: 0.0 for actor in InfluenceActorType}
        
        # Coordination patterns suggest actor type
        if "synchronized_posting" in coordination:
            scores["state"] += 0.3
            scores["astroturf"] += 0.3
        
        if "high_volume" in behaviors:
            scores["state"] += 0.2
            scores["proxy"] += 0.2
        
        if "consistent_narrative" in behaviors:
            scores["state"] += 0.2
            scores["astroturf"] += 0.2
        
        if "organic_variation" in behaviors:
            scores["grassroots"] += 0.4
        
        # Normalize
        total = sum(scores.values())
        if total > 0:
            scores = {k: v/total for k, v in scores.items()}
        
        return scores
    
    def _identify_objectives(self, narrative: Dict) -> List[str]:
        """Identify likely objectives from narrative content."""
        objectives = []
        
        themes = narrative.get("themes", [])
        targets = narrative.get("targets", [])
        
        if "election" in str(themes).lower():
            objectives.append(InfluenceObjective.ELECTION_INTERFERENCE.value)
        if "division" in str(themes).lower() or "polarization" in str(themes).lower():
            objectives.append(InfluenceObjective.SOCIAL_DIVISION.value)
        if "policy" in str(themes).lower():
            objectives.append(InfluenceObjective.POLICY_SHIFT.value)
        
        return objectives if objectives else [InfluenceObjective.PUBLIC_OPINION.value]
    
    def _analyze_vectors(self, vectors: List[str]) -> Dict[str, Dict]:
        """Analyze influence vectors."""
        analysis = {}
        
        for vector_str in vectors:
            try:
                vector = InfluenceVector(vector_str)
                if vector in self.vector_effectiveness:
                    analysis[vector_str] = self.vector_effectiveness[vector]
            except ValueError:
                analysis[vector_str] = {"reach": 0.5, "credibility": 0.5, "cost": 0.5}
        
        return analysis
    
    def _assess_effectiveness(
        self, vector_analysis: Dict, resources: Dict
    ) -> Dict[str, Any]:
        """Assess operation effectiveness."""
        if not vector_analysis:
            return {"overall": 0.3, "assessment": "limited_data"}
        
        avg_reach = sum(v.get("reach", 0.5) for v in vector_analysis.values()) / len(vector_analysis)
        avg_credibility = sum(v.get("credibility", 0.5) for v in vector_analysis.values()) / len(vector_analysis)
        
        overall = (avg_reach + avg_credibility) / 2
        
        return {
            "overall": overall,
            "reach_score": avg_reach,
            "credibility_score": avg_credibility,
            "assessment": "effective" if overall > 0.6 else "moderate" if overall > 0.4 else "limited",
        }
    
    def _recommend_countermeasures(
        self, attribution: Dict, vectors: List[str]
    ) -> List[str]:
        """Recommend countermeasures."""
        measures = []
        
        top_actor = max(attribution, key=attribution.get)
        
        if top_actor in ["state", "proxy"]:
            measures.append("Engage diplomatic channels to address")
            measures.append("Public attribution if confidence high")
        
        if top_actor == "astroturf":
            measures.append("Platform engagement to remove fake accounts")
            measures.append("Media literacy campaign")
        
        if "social_media" in vectors:
            measures.append("Social media monitoring and response")
            measures.append("Counter-narrative deployment")
        
        measures.append("Document and archive evidence")
        
        return measures
    
    def _calculate_confidence(self, attribution: Dict) -> str:
        """Calculate confidence level."""
        max_score = max(attribution.values()) if attribution else 0
        
        if max_score > 0.6:
            return "high"
        elif max_score > 0.4:
            return "medium"
        else:
            return "low"


class SoftPowerCalculator(PsychModel):
    """
    Calculate soft power indices and project effectiveness.
    
    Based on frameworks like Portland's Soft Power 30.
    """
    
    def __init__(self):
        super().__init__()
        
        self.soft_power_dimensions = {
            "culture": {
                "weight": 0.2,
                "indicators": ["cultural_exports", "tourism", "language_learners"],
            },
            "education": {
                "weight": 0.15,
                "indicators": ["international_students", "university_rankings", "research_output"],
            },
            "enterprise": {
                "weight": 0.15,
                "indicators": ["innovation_index", "ease_of_business", "startup_ecosystem"],
            },
            "engagement": {
                "weight": 0.2,
                "indicators": ["diplomatic_network", "development_aid", "multilateral_membership"],
            },
            "digital": {
                "weight": 0.15,
                "indicators": ["tech_infrastructure", "digital_governance", "cyber_capability"],
            },
            "government": {
                "weight": 0.15,
                "indicators": ["governance_index", "human_rights", "rule_of_law"],
            },
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate soft power index."""
        country = data.get("country", "unknown")
        dimension_scores = data.get("dimension_scores", {})
        
        # Calculate weighted score
        total_score = 0
        dimension_analysis = {}
        
        for dimension, config in self.soft_power_dimensions.items():
            score = dimension_scores.get(dimension, 0.5)
            weighted = score * config["weight"]
            total_score += weighted
            
            dimension_analysis[dimension] = {
                "raw_score": score,
                "weight": config["weight"],
                "weighted_score": weighted,
                "indicators": config["indicators"],
            }
        
        # Identify strengths and weaknesses
        strengths = [d for d, info in dimension_analysis.items() if info["raw_score"] > 0.7]
        weaknesses = [d for d, info in dimension_analysis.items() if info["raw_score"] < 0.4]
        
        result = {
            "country": country,
            "soft_power_index": total_score,
            "ranking_estimate": self._estimate_ranking(total_score),
            "dimension_analysis": dimension_analysis,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "improvement_priorities": self._prioritize_improvements(dimension_analysis),
            "projection_capability": self._assess_projection(total_score, dimension_analysis),
        }
        
        self._record_analysis(result)
        return result
    
    def _estimate_ranking(self, score: float) -> str:
        """Estimate global ranking from score."""
        if score >= 0.8:
            return "Top 10"
        elif score >= 0.6:
            return "Top 30"
        elif score >= 0.4:
            return "Middle tier"
        else:
            return "Lower tier"
    
    def _prioritize_improvements(self, dimensions: Dict) -> List[str]:
        """Prioritize areas for improvement."""
        priorities = []
        
        # Sort by weighted potential (gap × weight)
        gaps = [
            (d, (1 - info["raw_score"]) * info["weight"])
            for d, info in dimensions.items()
        ]
        gaps.sort(key=lambda x: x[1], reverse=True)
        
        for dimension, _ in gaps[:3]:
            priorities.append(f"Improve {dimension} - high impact potential")
        
        return priorities
    
    def _assess_projection(self, score: float, dimensions: Dict) -> Dict[str, str]:
        """Assess power projection capability."""
        digital_score = dimensions.get("digital", {}).get("raw_score", 0.5)
        engagement_score = dimensions.get("engagement", {}).get("raw_score", 0.5)
        
        return {
            "global_reach": "extensive" if engagement_score > 0.7 else "moderate" if engagement_score > 0.4 else "limited",
            "digital_projection": "strong" if digital_score > 0.7 else "developing" if digital_score > 0.4 else "weak",
            "overall_capability": "high" if score > 0.7 else "medium" if score > 0.5 else "developing",
        }


class PublicDiplomacyOptimizer(PsychModel):
    """
    Optimize public diplomacy campaigns for maximum effectiveness.
    """
    
    def __init__(self):
        super().__init__()
        
        self.audience_segments = {
            "policy_elites": {
                "best_channels": ["academic", "conferences", "publications"],
                "messaging": "evidence-based, nuanced",
                "influence_path": "top-down",
            },
            "media": {
                "best_channels": ["press_briefings", "interviews", "op_eds"],
                "messaging": "newsworthy, quotable",
                "influence_path": "amplification",
            },
            "youth": {
                "best_channels": ["social_media", "cultural", "education_exchange"],
                "messaging": "authentic, visual, values-based",
                "influence_path": "peer-to-peer",
            },
            "diaspora": {
                "best_channels": ["community_events", "cultural", "digital"],
                "messaging": "identity-affirming, practical",
                "influence_path": "community",
            },
            "general_public": {
                "best_channels": ["mass_media", "social_media", "cultural"],
                "messaging": "simple, emotional, relatable",
                "influence_path": "broad",
            },
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize public diplomacy campaign."""
        campaign_objective = data.get("objective", "general_favorability")
        target_country = data.get("target_country", "unknown")
        target_segments = data.get("target_segments", ["general_public"])
        available_resources = data.get("resources", {})
        timeline = data.get("timeline_months", 12)
        
        # Segment-specific strategies
        segment_strategies = {}
        for segment in target_segments:
            if segment in self.audience_segments:
                segment_strategies[segment] = self._develop_segment_strategy(
                    segment, campaign_objective, available_resources
                )
        
        # Resource allocation
        allocation = self._allocate_resources(
            target_segments, available_resources
        )
        
        # Timeline and milestones
        milestones = self._create_milestones(timeline, campaign_objective)
        
        # Success metrics
        metrics = self._define_metrics(campaign_objective, target_segments)
        
        result = {
            "campaign_objective": campaign_objective,
            "target_country": target_country,
            "segment_strategies": segment_strategies,
            "resource_allocation": allocation,
            "timeline_milestones": milestones,
            "success_metrics": metrics,
            "risk_factors": self._identify_risks(target_country, target_segments),
            "optimization_score": self._calculate_optimization(segment_strategies),
        }
        
        self._record_analysis(result)
        return result
    
    def _develop_segment_strategy(
        self, segment: str, objective: str, resources: Dict
    ) -> Dict[str, Any]:
        """Develop strategy for specific segment."""
        segment_info = self.audience_segments[segment]
        
        return {
            "primary_channels": segment_info["best_channels"][:2],
            "messaging_approach": segment_info["messaging"],
            "influence_path": segment_info["influence_path"],
            "key_actions": self._generate_actions(segment, objective),
            "estimated_reach": self._estimate_reach(segment, resources),
        }
    
    def _generate_actions(self, segment: str, objective: str) -> List[str]:
        """Generate specific actions for segment."""
        actions = []
        
        if segment == "youth":
            actions.extend([
                "Launch social media campaign with local influencers",
                "Expand education exchange programs",
                "Cultural events targeting young audiences",
            ])
        elif segment == "policy_elites":
            actions.extend([
                "Host policy dialogue forums",
                "Publish research in local journals",
                "Engage think tanks for joint projects",
            ])
        elif segment == "media":
            actions.extend([
                "Regular press briefings",
                "Facilitate journalist visits",
                "Provide exclusive access to stories",
            ])
        
        return actions
    
    def _estimate_reach(self, segment: str, resources: Dict) -> str:
        """Estimate campaign reach."""
        budget = resources.get("budget", 0)
        
        if budget > 1000000:
            return "extensive"
        elif budget > 100000:
            return "moderate"
        else:
            return "limited"
    
    def _allocate_resources(
        self, segments: List[str], resources: Dict
    ) -> Dict[str, float]:
        """Allocate resources across segments."""
        if not segments:
            return {}
        
        # Equal allocation as baseline
        per_segment = 1.0 / len(segments)
        
        allocation = {segment: per_segment for segment in segments}
        
        return allocation
    
    def _create_milestones(self, months: int, objective: str) -> List[Dict]:
        """Create timeline milestones."""
        milestones = []
        
        if months >= 3:
            milestones.append({"month": 3, "milestone": "Campaign launch complete"})
        if months >= 6:
            milestones.append({"month": 6, "milestone": "Mid-campaign assessment"})
        if months >= 9:
            milestones.append({"month": 9, "milestone": "Strategy refinement"})
        if months >= 12:
            milestones.append({"month": 12, "milestone": "Year-end evaluation"})
        
        return milestones
    
    def _define_metrics(
        self, objective: str, segments: List[str]
    ) -> Dict[str, List[str]]:
        """Define success metrics."""
        return {
            "awareness": ["brand recognition surveys", "media mentions"],
            "favorability": ["favorability polling", "sentiment analysis"],
            "engagement": ["event attendance", "social media engagement"],
            "behavioral": ["visa applications", "trade inquiries", "tourism"],
        }
    
    def _identify_risks(
        self, country: str, segments: List[str]
    ) -> List[str]:
        """Identify campaign risks."""
        return [
            "Political developments may affect reception",
            "Competing narratives from other actors",
            "Resource constraints may limit reach",
            "Cultural missteps could backfire",
        ]
    
    def _calculate_optimization(self, strategies: Dict) -> float:
        """Calculate optimization score."""
        if not strategies:
            return 0.5
        
        # Based on completeness of strategy
        score = len(strategies) * 0.2
        return min(score, 1.0)
