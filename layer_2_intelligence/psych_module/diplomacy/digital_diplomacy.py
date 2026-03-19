"""
Digital Diplomacy - Strategic communication and crisis management engines.

Based on Oxford Handbook of Digital Diplomacy frameworks.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from datetime import datetime
import math

from ..core.base import PsychModel


class CrisisLevel(Enum):
    """Diplomatic crisis severity levels."""
    ROUTINE = "routine"
    ELEVATED = "elevated"
    SERIOUS = "serious"
    SEVERE = "severe"
    CRITICAL = "critical"


class DiplomaticTone(Enum):
    """Tone of diplomatic communication."""
    CONCILIATORY = "conciliatory"
    NEUTRAL = "neutral"
    FIRM = "firm"
    ASSERTIVE = "assertive"
    THREATENING = "threatening"


class CommunicationChannel(Enum):
    """Diplomatic communication channels."""
    OFFICIAL_STATEMENT = "official_statement"
    PRESS_BRIEFING = "press_briefing"
    SOCIAL_MEDIA = "social_media"
    BACK_CHANNEL = "back_channel"
    SUMMIT = "summit"
    PROXY = "proxy"


@dataclass
class DiplomaticContext:
    """Context for diplomatic situation."""
    actors: List[str]
    issue: str
    crisis_level: CrisisLevel
    history: List[str]
    current_tensions: float  # 0-1
    public_attention: float  # 0-1
    third_party_involvement: List[str] = field(default_factory=list)


@dataclass
class CrisisEvent:
    """A crisis event in diplomatic context."""
    event_id: str
    description: str
    severity: float
    timestamp: datetime
    actors_involved: List[str]
    requires_response: bool = True


class DigitalDiplomacyDisruptionEngine(PsychModel):
    """
    Digital Diplomacy Disruption Engine (DDDE).
    
    Models how digital communications disrupt traditional diplomacy
    and how to navigate the new landscape.
    """
    
    def __init__(self):
        super().__init__()
        
        self.disruption_factors = {
            "speed": {
                "description": "Real-time communication requirements",
                "impact": 0.8,
            },
            "audience": {
                "description": "Multiple simultaneous audiences",
                "impact": 0.7,
            },
            "permanence": {
                "description": "Permanent record of all statements",
                "impact": 0.6,
            },
            "authenticity": {
                "description": "Demand for authentic communication",
                "impact": 0.5,
            },
            "virality": {
                "description": "Uncontrollable message spread",
                "impact": 0.9,
            },
        }
        
        self.platform_dynamics = {
            "twitter": {
                "speed_pressure": 0.9,
                "formality_expectation": 0.3,
                "viral_risk": 0.8,
                "diplomatic_norm": "direct_engagement",
            },
            "facebook": {
                "speed_pressure": 0.6,
                "formality_expectation": 0.5,
                "viral_risk": 0.6,
                "diplomatic_norm": "community_building",
            },
            "linkedin": {
                "speed_pressure": 0.4,
                "formality_expectation": 0.8,
                "viral_risk": 0.3,
                "diplomatic_norm": "professional_dialogue",
            },
            "press_release": {
                "speed_pressure": 0.3,
                "formality_expectation": 0.95,
                "viral_risk": 0.4,
                "diplomatic_norm": "traditional_diplomacy",
            },
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze digital diplomacy disruption."""
        platform = data.get("platform", "twitter")
        message_urgency = data.get("urgency", 0.5)
        audience_diversity = data.get("audience_diversity", 0.7)
        topic_sensitivity = data.get("sensitivity", 0.5)
        
        platform_info = self.platform_dynamics.get(platform, self.platform_dynamics["twitter"])
        
        # Calculate disruption score
        disruption_score = sum(f["impact"] for f in self.disruption_factors.values()) / len(self.disruption_factors)
        
        # Platform-specific adjustments
        speed_pressure = platform_info["speed_pressure"] * message_urgency
        formality_mismatch = abs(platform_info["formality_expectation"] - topic_sensitivity)
        viral_risk = platform_info["viral_risk"] * audience_diversity
        
        # Risk assessment
        overall_risk = (speed_pressure + formality_mismatch + viral_risk) / 3
        
        # Strategic recommendations
        recommendations = self._generate_recommendations(
            platform, speed_pressure, formality_mismatch, viral_risk
        )
        
        result = {
            "disruption_score": disruption_score,
            "platform": platform,
            "platform_dynamics": platform_info,
            "speed_pressure": speed_pressure,
            "formality_mismatch": formality_mismatch,
            "viral_risk": viral_risk,
            "overall_risk": overall_risk,
            "recommended_approach": self._recommend_approach(overall_risk, platform_info),
            "strategic_recommendations": recommendations,
            "timing_guidance": self._timing_guidance(speed_pressure),
        }
        
        self._record_analysis(result)
        return result
    
    def _generate_recommendations(
        self, platform: str, speed: float, formality: float, viral: float
    ) -> List[str]:
        """Generate strategic recommendations."""
        recs = []
        
        if speed > 0.7:
            recs.append("Prepare response templates for rapid deployment")
            recs.append("Establish clear approval chains for urgent communications")
        
        if formality > 0.5:
            recs.append("Consider multi-platform strategy - formal and informal channels")
        
        if viral > 0.6:
            recs.append("Prepare for message amplification beyond intended audience")
            recs.append("Have crisis response team on standby")
        
        return recs
    
    def _recommend_approach(self, risk: float, platform_info: Dict) -> str:
        """Recommend communication approach."""
        if risk > 0.7:
            return "cautious - high coordination required"
        elif risk > 0.4:
            return "measured - standard protocols with monitoring"
        else:
            return "standard - normal diplomatic communication"
    
    def _timing_guidance(self, speed_pressure: float) -> Dict[str, str]:
        """Guidance on response timing."""
        if speed_pressure > 0.8:
            return {"response_window": "minutes", "preparation_time": "minimal"}
        elif speed_pressure > 0.5:
            return {"response_window": "hours", "preparation_time": "brief"}
        else:
            return {"response_window": "days", "preparation_time": "thorough"}


class NetworkedNarrativeCombatSimulator(PsychModel):
    """
    Networked Narrative Combat Simulator (NNCS).
    
    Simulates how competing narratives battle for dominance
    in the information space.
    """
    
    def __init__(self):
        super().__init__()
        
        self.narrative_weapons = {
            "framing": {
                "description": "Defining how issue is perceived",
                "effectiveness": 0.8,
                "cost": 0.3,
            },
            "flooding": {
                "description": "Overwhelming with volume",
                "effectiveness": 0.6,
                "cost": 0.7,
            },
            "discrediting": {
                "description": "Attacking source credibility",
                "effectiveness": 0.7,
                "cost": 0.4,
            },
            "distraction": {
                "description": "Shifting attention elsewhere",
                "effectiveness": 0.5,
                "cost": 0.5,
            },
            "co-opting": {
                "description": "Adopting opposing narrative elements",
                "effectiveness": 0.6,
                "cost": 0.6,
            },
            "emotional_appeal": {
                "description": "Leveraging emotions",
                "effectiveness": 0.9,
                "cost": 0.2,
            },
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate narrative combat."""
        friendly_narrative = data.get("friendly_narrative", {})
        opposing_narrative = data.get("opposing_narrative", {})
        audience_segments = data.get("audience_segments", ["general"])
        resource_budget = data.get("resource_budget", 1.0)
        
        # Calculate narrative strength
        friendly_strength = self._calculate_strength(friendly_narrative)
        opposing_strength = self._calculate_strength(opposing_narrative)
        
        # Determine dominant narrative by segment
        segment_outcomes = {}
        for segment in audience_segments:
            segment_lean = data.get(f"{segment}_lean", 0.5)  # 0 = oppose, 1 = friendly
            
            effective_friendly = friendly_strength * (0.5 + segment_lean * 0.5)
            effective_opposing = opposing_strength * (0.5 + (1 - segment_lean) * 0.5)
            
            if effective_friendly > effective_opposing:
                segment_outcomes[segment] = {
                    "winner": "friendly",
                    "margin": effective_friendly - effective_opposing,
                }
            else:
                segment_outcomes[segment] = {
                    "winner": "opposing",
                    "margin": effective_opposing - effective_friendly,
                }
        
        # Strategic recommendations
        weapon_recommendations = self._recommend_weapons(
            friendly_strength, opposing_strength, resource_budget
        )
        
        result = {
            "friendly_narrative_strength": friendly_strength,
            "opposing_narrative_strength": opposing_strength,
            "strength_ratio": friendly_strength / max(opposing_strength, 0.1),
            "segment_outcomes": segment_outcomes,
            "overall_projection": "friendly" if friendly_strength > opposing_strength else "opposing",
            "recommended_tactics": weapon_recommendations,
            "resource_allocation": self._allocate_resources(resource_budget, weapon_recommendations),
        }
        
        self._record_analysis(result)
        return result
    
    def _calculate_strength(self, narrative: Dict) -> float:
        """Calculate narrative strength."""
        base_strength = narrative.get("base_strength", 0.5)
        reach = narrative.get("reach", 0.5)
        credibility = narrative.get("credibility", 0.5)
        emotional_resonance = narrative.get("emotional_resonance", 0.5)
        
        return (base_strength + reach + credibility + emotional_resonance) / 4
    
    def _recommend_weapons(
        self, friendly: float, opposing: float, budget: float
    ) -> List[Dict[str, Any]]:
        """Recommend narrative weapons."""
        recommendations = []
        
        if friendly < opposing:
            # Need to catch up
            recommendations.append({
                "tactic": "emotional_appeal",
                "reason": "High effectiveness, low cost - good for closing gap",
                **self.narrative_weapons["emotional_appeal"],
            })
            recommendations.append({
                "tactic": "discrediting",
                "reason": "Reduce opposing strength",
                **self.narrative_weapons["discrediting"],
            })
        else:
            # Maintain advantage
            recommendations.append({
                "tactic": "framing",
                "reason": "Consolidate narrative dominance",
                **self.narrative_weapons["framing"],
            })
        
        return recommendations
    
    def _allocate_resources(
        self, budget: float, weapons: List[Dict]
    ) -> Dict[str, float]:
        """Allocate resources across tactics."""
        total_cost = sum(w.get("cost", 0.5) for w in weapons)
        
        allocation = {}
        for weapon in weapons:
            tactic = weapon.get("tactic", "unknown")
            cost = weapon.get("cost", 0.5)
            allocation[tactic] = (cost / total_cost) * budget
        
        return allocation


class DiplomaticCrisisModulationSystem(PsychModel):
    """
    Diplomatic Crisis Modulation System (DCMS).
    
    Models crisis escalation/de-escalation dynamics
    and optimal intervention points.
    """
    
    def __init__(self):
        super().__init__()
        
        self.escalation_triggers = {
            "public_statement": 0.1,
            "military_movement": 0.3,
            "economic_sanction": 0.2,
            "diplomatic_expulsion": 0.25,
            "alliance_invocation": 0.35,
            "ultimatum": 0.4,
            "cyber_attack": 0.25,
            "border_incident": 0.35,
        }
        
        self.de_escalation_tools = {
            "back_channel_dialogue": 0.2,
            "public_de_escalation": 0.15,
            "third_party_mediation": 0.25,
            "confidence_building": 0.1,
            "partial_concession": 0.2,
            "cooling_off_period": 0.15,
            "summit_proposal": 0.3,
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze crisis dynamics."""
        current_level = data.get("current_tension_level", 0.5)
        recent_events = data.get("recent_events", [])
        actors = data.get("actors", [])
        has_back_channel = data.get("back_channel_exists", False)
        third_parties = data.get("potential_mediators", [])
        
        # Calculate tension trajectory
        escalation_pressure = sum(
            self.escalation_triggers.get(e, 0.1) for e in recent_events
        )
        
        projected_level = min(current_level + escalation_pressure, 1.0)
        
        # Identify crisis phase
        crisis_phase = self._identify_phase(current_level)
        
        # Generate de-escalation options
        de_escalation_options = self._generate_options(
            current_level, has_back_channel, len(third_parties) > 0
        )
        
        # Calculate intervention windows
        intervention_windows = self._calculate_windows(projected_level, current_level)
        
        result = {
            "current_tension_level": current_level,
            "projected_tension_level": projected_level,
            "escalation_pressure": escalation_pressure,
            "crisis_phase": crisis_phase.value,
            "trajectory": "escalating" if projected_level > current_level else "stable",
            "de_escalation_options": de_escalation_options,
            "intervention_windows": intervention_windows,
            "recommended_immediate_action": self._recommend_action(crisis_phase),
            "red_lines": self._identify_red_lines(current_level),
        }
        
        self._record_analysis(result)
        return result
    
    def _identify_phase(self, level: float) -> CrisisLevel:
        """Identify current crisis phase."""
        if level >= 0.9:
            return CrisisLevel.CRITICAL
        elif level >= 0.7:
            return CrisisLevel.SEVERE
        elif level >= 0.5:
            return CrisisLevel.SERIOUS
        elif level >= 0.3:
            return CrisisLevel.ELEVATED
        else:
            return CrisisLevel.ROUTINE
    
    def _generate_options(
        self, level: float, has_back_channel: bool, has_mediators: bool
    ) -> List[Dict[str, Any]]:
        """Generate de-escalation options."""
        options = []
        
        if has_back_channel:
            options.append({
                "tool": "back_channel_dialogue",
                "effectiveness": self.de_escalation_tools["back_channel_dialogue"],
                "recommended": True,
            })
        
        if has_mediators and level > 0.5:
            options.append({
                "tool": "third_party_mediation",
                "effectiveness": self.de_escalation_tools["third_party_mediation"],
                "recommended": True,
            })
        
        if level < 0.7:
            options.append({
                "tool": "cooling_off_period",
                "effectiveness": self.de_escalation_tools["cooling_off_period"],
                "recommended": True,
            })
        
        if level > 0.8:
            options.append({
                "tool": "summit_proposal",
                "effectiveness": self.de_escalation_tools["summit_proposal"],
                "recommended": True,
                "note": "High-level engagement needed at this crisis level",
            })
        
        return options
    
    def _calculate_windows(
        self, projected: float, current: float
    ) -> Dict[str, str]:
        """Calculate intervention windows."""
        if projected > 0.9:
            return {
                "urgency": "immediate",
                "window": "hours",
                "closure_risk": "high",
            }
        elif projected > 0.7:
            return {
                "urgency": "urgent",
                "window": "days",
                "closure_risk": "moderate",
            }
        else:
            return {
                "urgency": "standard",
                "window": "weeks",
                "closure_risk": "low",
            }
    
    def _recommend_action(self, phase: CrisisLevel) -> str:
        """Recommend immediate action."""
        actions = {
            CrisisLevel.CRITICAL: "Initiate emergency back-channel, consider summit",
            CrisisLevel.SEVERE: "Activate mediation, public de-escalation statement",
            CrisisLevel.SERIOUS: "Propose confidence-building measures",
            CrisisLevel.ELEVATED: "Open dialogue channels, monitor closely",
            CrisisLevel.ROUTINE: "Maintain standard diplomatic engagement",
        }
        return actions.get(phase, "Monitor situation")
    
    def _identify_red_lines(self, level: float) -> List[str]:
        """Identify red lines not to cross."""
        red_lines = ["Avoid public ultimatums", "No inflammatory rhetoric"]
        
        if level > 0.5:
            red_lines.append("Avoid military signaling")
        if level > 0.7:
            red_lines.append("No new sanctions without consultation")
        
        return red_lines


class StrategicPressureNavigationSystem(PsychModel):
    """
    Strategic Pressure Navigation System (SPNS).
    
    Models how to navigate pressure campaigns while
    maintaining strategic objectives.
    """
    
    def __init__(self):
        super().__init__()
        
        self.pressure_types = {
            "economic": {
                "visibility": "high",
                "reversibility": "medium",
                "collateral_damage": "high",
            },
            "diplomatic": {
                "visibility": "medium",
                "reversibility": "high",
                "collateral_damage": "low",
            },
            "military": {
                "visibility": "very_high",
                "reversibility": "low",
                "collateral_damage": "very_high",
            },
            "information": {
                "visibility": "variable",
                "reversibility": "low",
                "collateral_damage": "medium",
            },
            "cyber": {
                "visibility": "low",
                "reversibility": "low",
                "collateral_damage": "variable",
            },
        }
        
        self.response_strategies = {
            "absorption": "Accept pressure, minimize visible impact",
            "deflection": "Redirect pressure elsewhere",
            "escalation": "Apply counter-pressure",
            "circumvention": "Find alternative paths around pressure",
            "negotiation": "Engage to modify pressure",
            "coalition_building": "Rally allies against pressure",
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze pressure navigation options."""
        incoming_pressure = data.get("pressure_type", "diplomatic")
        pressure_intensity = data.get("intensity", 0.5)
        strategic_objectives = data.get("objectives", [])
        available_resources = data.get("resources", 1.0)
        ally_support = data.get("ally_support", 0.5)
        
        pressure_profile = self.pressure_types.get(
            incoming_pressure, self.pressure_types["diplomatic"]
        )
        
        # Calculate pressure impact
        impact_score = self._calculate_impact(pressure_intensity, pressure_profile)
        
        # Evaluate response options
        response_options = self._evaluate_responses(
            pressure_intensity, available_resources, ally_support
        )
        
        # Strategic alignment check
        alignment_scores = {
            obj: self._check_alignment(obj, response_options)
            for obj in strategic_objectives
        }
        
        result = {
            "pressure_type": incoming_pressure,
            "pressure_profile": pressure_profile,
            "impact_score": impact_score,
            "response_options": response_options,
            "strategic_alignment": alignment_scores,
            "recommended_response": max(response_options, key=response_options.get),
            "resource_requirement": self._estimate_resources(pressure_intensity),
            "timeline": self._estimate_timeline(pressure_profile),
        }
        
        self._record_analysis(result)
        return result
    
    def _calculate_impact(self, intensity: float, profile: Dict) -> float:
        """Calculate pressure impact."""
        visibility_map = {"low": 0.3, "medium": 0.5, "high": 0.7, "very_high": 0.9, "variable": 0.5}
        visibility = visibility_map.get(profile.get("visibility", "medium"), 0.5)
        
        return intensity * visibility
    
    def _evaluate_responses(
        self, intensity: float, resources: float, allies: float
    ) -> Dict[str, float]:
        """Evaluate response strategy effectiveness."""
        scores = {}
        
        # Absorption - good if low intensity, requires resilience
        scores["absorption"] = (1 - intensity) * 0.7
        
        # Deflection - moderate resources
        scores["deflection"] = 0.5 * resources
        
        # Escalation - risky but sometimes necessary
        scores["escalation"] = intensity * resources * 0.4
        
        # Circumvention - creative, moderate effectiveness
        scores["circumvention"] = 0.6 * resources
        
        # Negotiation - depends on good faith
        scores["negotiation"] = 0.5 * (1 - intensity * 0.5)
        
        # Coalition building - requires allies
        scores["coalition_building"] = allies * 0.8
        
        return scores
    
    def _check_alignment(self, objective: str, responses: Dict[str, float]) -> float:
        """Check alignment of responses with objectives."""
        # Simplified - in reality would analyze specific objective
        return max(responses.values())
    
    def _estimate_resources(self, intensity: float) -> str:
        """Estimate resource requirements."""
        if intensity > 0.7:
            return "high - significant mobilization required"
        elif intensity > 0.4:
            return "medium - standard diplomatic resources"
        else:
            return "low - routine resources sufficient"
    
    def _estimate_timeline(self, profile: Dict) -> str:
        """Estimate timeline for pressure navigation."""
        reversibility = profile.get("reversibility", "medium")
        
        if reversibility == "low":
            return "long-term - sustained campaign needed"
        elif reversibility == "medium":
            return "medium-term - months to resolve"
        else:
            return "short-term - weeks to months"


class GlobalSentimentDiplomacyEngine(PsychModel):
    """
    Global Sentiment Diplomacy Engine (GSDE).
    
    Tracks and analyzes global public sentiment for
    diplomatic strategy optimization.
    """
    
    def __init__(self):
        super().__init__()
        
        self.sentiment_drivers = {
            "economic_conditions": 0.25,
            "security_concerns": 0.20,
            "cultural_affinity": 0.15,
            "historical_relations": 0.15,
            "media_coverage": 0.15,
            "leadership_perception": 0.10,
        }
        
        self.sentiment_trends = {}
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze global sentiment landscape."""
        target_country = data.get("target_country", "unknown")
        source_country = data.get("source_country", "unknown")
        sentiment_data = data.get("sentiment_data", {})
        
        # Calculate overall sentiment
        overall_sentiment = self._calculate_sentiment(sentiment_data)
        
        # Identify sentiment drivers
        driver_analysis = self._analyze_drivers(sentiment_data)
        
        # Trend analysis
        trend = self._analyze_trend(target_country, overall_sentiment)
        
        # Strategic opportunities
        opportunities = self._identify_opportunities(driver_analysis, overall_sentiment)
        
        result = {
            "target_country": target_country,
            "overall_sentiment": overall_sentiment,
            "sentiment_category": self._categorize_sentiment(overall_sentiment),
            "driver_analysis": driver_analysis,
            "trend": trend,
            "strategic_opportunities": opportunities,
            "recommended_messaging": self._recommend_messaging(overall_sentiment),
            "diplomatic_approach": self._recommend_approach(overall_sentiment),
        }
        
        self._record_analysis(result)
        return result
    
    def _calculate_sentiment(self, data: Dict) -> float:
        """Calculate weighted sentiment score."""
        score = 0
        
        for driver, weight in self.sentiment_drivers.items():
            driver_value = data.get(driver, 0.5)
            score += driver_value * weight
        
        return score
    
    def _analyze_drivers(self, data: Dict) -> Dict[str, Dict]:
        """Analyze individual sentiment drivers."""
        analysis = {}
        
        for driver, weight in self.sentiment_drivers.items():
            value = data.get(driver, 0.5)
            analysis[driver] = {
                "value": value,
                "weight": weight,
                "contribution": value * weight,
                "status": "positive" if value > 0.6 else "negative" if value < 0.4 else "neutral",
            }
        
        return analysis
    
    def _analyze_trend(self, country: str, current: float) -> Dict[str, Any]:
        """Analyze sentiment trend."""
        historical = self.sentiment_trends.get(country, [])
        historical.append({"value": current, "timestamp": datetime.now().isoformat()})
        self.sentiment_trends[country] = historical[-10:]  # Keep last 10
        
        if len(historical) >= 2:
            change = current - historical[-2]["value"]
            direction = "improving" if change > 0.05 else "declining" if change < -0.05 else "stable"
        else:
            change = 0
            direction = "insufficient_data"
        
        return {"direction": direction, "change": change}
    
    def _identify_opportunities(
        self, drivers: Dict, overall: float
    ) -> List[str]:
        """Identify strategic opportunities."""
        opportunities = []
        
        for driver, info in drivers.items():
            if info["status"] == "negative" and info["weight"] > 0.15:
                opportunities.append(
                    f"Address {driver.replace('_', ' ')} - high impact improvement potential"
                )
            elif info["status"] == "positive":
                opportunities.append(
                    f"Leverage {driver.replace('_', ' ')} in messaging"
                )
        
        return opportunities[:5]
    
    def _categorize_sentiment(self, score: float) -> str:
        """Categorize sentiment score."""
        if score >= 0.7:
            return "favorable"
        elif score >= 0.5:
            return "neutral-positive"
        elif score >= 0.3:
            return "neutral-negative"
        else:
            return "unfavorable"
    
    def _recommend_messaging(self, sentiment: float) -> Dict[str, str]:
        """Recommend messaging approach."""
        if sentiment >= 0.6:
            return {
                "tone": "collaborative",
                "emphasis": "shared interests and values",
            }
        elif sentiment >= 0.4:
            return {
                "tone": "constructive",
                "emphasis": "areas of agreement, address concerns",
            }
        else:
            return {
                "tone": "respectful but direct",
                "emphasis": "core interests, confidence building",
            }
    
    def _recommend_approach(self, sentiment: float) -> str:
        """Recommend diplomatic approach."""
        if sentiment >= 0.7:
            return "partnership - pursue deeper cooperation"
        elif sentiment >= 0.5:
            return "engagement - active diplomacy on key issues"
        elif sentiment >= 0.3:
            return "stabilization - prevent deterioration"
        else:
            return "repair - focus on relationship rebuilding"
