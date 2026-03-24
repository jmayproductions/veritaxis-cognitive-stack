"""
Diplomatic Crisis Modulation System (DCMS)
===========================================
Crisis response modulation with AI governance layers for digital statecraft.

Components:
- Signal-Attuned Comms Filter (SACF)
- Soft Power Reinforcement Index (SPRI)
- Escalation-Aware Simulator (EAS)
- Crisis Response Modulation Table (CRMT)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import datetime
from ..core.base import PsychModel


class CrisisType(Enum):
    CYBERATTACK = "cyberattack"
    MILITARY_SKIRMISH = "military_skirmish"
    ASSASSINATION = "assassination"
    ELECTION_INTERFERENCE = "election_interference"
    DIPLOMATIC_INCIDENT = "diplomatic_incident"
    ECONOMIC_SANCTION = "economic_sanction"


class EscalationColor(Enum):
    GREEN = "harmless"
    YELLOW = "watch"
    ORANGE = "concerning"
    RED = "provocative"
    

class PlatformType(Enum):
    TWITTER_X = "twitter_x"
    TELEGRAM = "telegram"
    TIKTOK = "tiktok"
    YOUTUBE = "youtube"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    STATE_TV = "state_tv"


@dataclass
class CrisisEvent:
    """Represents a diplomatic crisis event."""
    event_id: str
    crisis_type: CrisisType
    description: str
    timestamp: str
    severity: float  # 0-1
    platforms_affected: List[PlatformType] = field(default_factory=list)
    actors_involved: List[str] = field(default_factory=list)


@dataclass
class MessagePackage:
    """Diplomatic message with escalation analysis."""
    content: str
    platform: PlatformType
    format_type: str  # text, video, image, deepfake
    escalation_color: EscalationColor
    escalation_score: float
    alternatives: List[str] = field(default_factory=list)
    timing_recommendation: str = "immediate"


class SignalAttunedCommsFilter(PsychModel):
    """
    Signal-Attuned Comms Filter (SACF)
    Screens out off-brand messages from official accounts in real-time.
    Prevents "rogue actor effect" where low-ranking officials destabilize.
    """
    
    def __init__(self):
        super().__init__()
        self.approved_messaging = {}
        self.blocked_messages = []
        self.official_tone_profiles = {
            "diplomatic": {"keywords": ["cooperation", "dialogue", "partnership"], "forbidden": ["threat", "destroy", "enemy"]},
            "firm": {"keywords": ["concern", "unacceptable", "consequences"], "forbidden": ["war", "attack"]},
            "neutral": {"keywords": ["monitoring", "observing", "reviewing"], "forbidden": ["ultimatum", "retaliate"]}
        }
        
    def screen_message(
        self,
        message: str,
        official_rank: str,
        desired_tone: str
    ) -> Dict:
        """Screen message for brand consistency."""
        tone_profile = self.official_tone_profiles.get(desired_tone, self.official_tone_profiles["neutral"])
        
        # Check for forbidden words
        forbidden_found = [word for word in tone_profile["forbidden"] if word.lower() in message.lower()]
        
        # Check for brand alignment
        keyword_match = sum(1 for kw in tone_profile["keywords"] if kw.lower() in message.lower())
        
        brand_aligned = len(forbidden_found) == 0 and keyword_match > 0
        
        result = {
            "approved": brand_aligned,
            "forbidden_words": forbidden_found,
            "keyword_matches": keyword_match,
            "official_rank": official_rank,
            "recommendation": "approve" if brand_aligned else "revise"
        }
        
        if not brand_aligned:
            self.blocked_messages.append({
                "message": message,
                "reason": forbidden_found if forbidden_found else "insufficient brand alignment",
                "timestamp": datetime.now().isoformat()
            })
            
        return result
    
    def analyze(self, data: Dict) -> Dict:
        message = data.get("message", "")
        rank = data.get("official_rank", "mid-level")
        tone = data.get("desired_tone", "diplomatic")
        return self.screen_message(message, rank, tone)


class SoftPowerReinforcementIndex(PsychModel):
    """
    Soft Power Reinforcement Index (SPRI)
    Tracks approval, memes, remixes, news hits globally.
    Scores cultural effectiveness of public diplomacy actions.
    """
    
    def __init__(self):
        super().__init__()
        self.campaigns = {}
        self.approval_scores = {}
        
    def track_campaign(
        self,
        campaign_id: str,
        metrics: Dict[str, float]
    ) -> Dict:
        """Track soft power campaign metrics."""
        # Calculate SPRI score
        weights = {
            "approval_rate": 0.30,
            "meme_adoption": 0.20,
            "news_coverage": 0.25,
            "engagement_rate": 0.15,
            "remix_creativity": 0.10
        }
        
        spri_score = sum(
            metrics.get(metric, 0) * weight
            for metric, weight in weights.items()
        )
        
        self.campaigns[campaign_id] = {
            "metrics": metrics,
            "spri_score": spri_score,
            "timestamp": datetime.now().isoformat()
        }
        
        # Determine action threshold
        if spri_score >= 75:
            action = "mfa_level_response_triggered"
        elif spri_score >= 50:
            action = "continue_monitoring"
        else:
            action = "reassess_strategy"
            
        return {
            "campaign_id": campaign_id,
            "spri_score": spri_score,
            "recommended_action": action,
            "metrics_breakdown": metrics
        }
    
    def analyze(self, data: Dict) -> Dict:
        campaign_id = data.get("campaign_id", "default")
        metrics = data.get("metrics", {})
        return self.track_campaign(campaign_id, metrics)


class EscalationAwareSimulator(PsychModel):
    """
    Escalation-Aware Simulator (EAS)
    Generates hypothetical messages and predicts escalation potential.
    Tags with color codes and suggests alternatives.
    """
    
    def __init__(self):
        super().__init__()
        self.escalation_keywords = {
            "red": ["war", "attack", "destroy", "retaliate", "ultimatum", "invasion"],
            "orange": ["unacceptable", "consequences", "warning", "respond forcefully"],
            "yellow": ["concern", "monitoring", "disappointment", "urge caution"],
            "green": ["dialogue", "cooperation", "partnership", "understanding"]
        }
        self.simulation_history = []
        
    def simulate_message(
        self,
        message: str,
        platform: PlatformType,
        format_type: str,
        crisis_context: Optional[CrisisEvent] = None
    ) -> MessagePackage:
        """Simulate message and predict escalation."""
        # Calculate base escalation score
        escalation_score = 0.0
        detected_level = "green"
        
        message_lower = message.lower()
        for level, keywords in self.escalation_keywords.items():
            matches = sum(1 for kw in keywords if kw in message_lower)
            if matches > 0:
                if level == "red":
                    escalation_score += matches * 0.4
                    detected_level = "red"
                elif level == "orange":
                    escalation_score += matches * 0.3
                    if detected_level == "green":
                        detected_level = "orange"
                elif level == "yellow":
                    escalation_score += matches * 0.2
                    if detected_level == "green":
                        detected_level = "yellow"
                        
        # Apply platform multipliers
        platform_multipliers = {
            PlatformType.TELEGRAM: 2.0,
            PlatformType.TWITTER_X: 1.5,
            PlatformType.TIKTOK: 1.3,
            PlatformType.YOUTUBE: 1.2,
            PlatformType.FACEBOOK: 1.1,
            PlatformType.STATE_TV: 1.4
        }
        escalation_score *= platform_multipliers.get(platform, 1.0)
        
        # Format type multipliers
        if format_type == "deepfake":
            escalation_score *= 1.7
        elif format_type == "video":
            escalation_score *= 1.4
        elif format_type == "image":
            escalation_score *= 1.2
            
        # Normalize
        escalation_score = min(1.0, escalation_score)
        
        # Map to color
        color_map = {
            "green": EscalationColor.GREEN,
            "yellow": EscalationColor.YELLOW,
            "orange": EscalationColor.ORANGE,
            "red": EscalationColor.RED
        }
        
        if escalation_score > 0.7:
            final_color = EscalationColor.RED
        elif escalation_score > 0.5:
            final_color = EscalationColor.ORANGE
        elif escalation_score > 0.3:
            final_color = EscalationColor.YELLOW
        else:
            final_color = EscalationColor.GREEN
            
        # Generate alternatives if escalation is high
        alternatives = []
        if escalation_score > 0.4:
            alternatives = self._generate_alternatives(message)
            
        package = MessagePackage(
            content=message,
            platform=platform,
            format_type=format_type,
            escalation_color=final_color,
            escalation_score=escalation_score,
            alternatives=alternatives
        )
        
        self.simulation_history.append({
            "message": message,
            "escalation_score": escalation_score,
            "color": final_color.value,
            "timestamp": datetime.now().isoformat()
        })
        
        return package
    
    def _generate_alternatives(self, message: str) -> List[str]:
        """Generate alternative phrasings to reduce escalation."""
        # Replace high-escalation words with moderate ones
        replacements = {
            "war": "conflict",
            "attack": "action",
            "destroy": "neutralize",
            "retaliate": "respond",
            "ultimatum": "firm position",
            "invasion": "incursion"
        }
        
        alt_message = message
        for harsh, mild in replacements.items():
            alt_message = alt_message.replace(harsh, mild)
            
        alternatives = [
            alt_message,
            f"We are monitoring the situation with concern: {alt_message}",
            f"In dialogue with partners regarding: {alt_message}"
        ]
        
        return alternatives
    
    def analyze(self, data: Dict) -> Dict:
        message = data.get("message", "")
        platform = PlatformType(data.get("platform", "twitter_x"))
        format_type = data.get("format_type", "text")
        package = self.simulate_message(message, platform, format_type)
        return {
            "escalation_score": package.escalation_score,
            "color": package.escalation_color.value,
            "alternatives": package.alternatives
        }


class CrisisResponseModulationTable(PsychModel):
    """
    Crisis Response Modulation Table (CRMT)
    Impact weighting system for crisis response variables.
    """
    
    def __init__(self):
        super().__init__()
        self.impact_weights = {
            "crisis_type": {
                CrisisType.CYBERATTACK: 1.2,
                CrisisType.MILITARY_SKIRMISH: 1.5,
                CrisisType.ASSASSINATION: 1.8,
                CrisisType.ELECTION_INTERFERENCE: 1.3,
                CrisisType.DIPLOMATIC_INCIDENT: 1.1,
                CrisisType.ECONOMIC_SANCTION: 1.4
            },
            "platform": {
                PlatformType.TELEGRAM: 2.0,
                PlatformType.TWITTER_X: 1.5,
                PlatformType.TIKTOK: 1.3,
                PlatformType.YOUTUBE: 1.2,
                PlatformType.STATE_TV: 1.4
            },
            "format": {
                "deepfake": 1.7,
                "video": 1.4,
                "image": 1.2,
                "text": 1.0
            }
        }
        
    def calculate_modulation(
        self,
        crisis_type: CrisisType,
        platform: PlatformType,
        format_type: str,
        base_severity: float
    ) -> Dict:
        """Calculate modulated response severity."""
        crisis_weight = self.impact_weights["crisis_type"].get(crisis_type, 1.0)
        platform_weight = self.impact_weights["platform"].get(platform, 1.0)
        format_weight = self.impact_weights["format"].get(format_type, 1.0)
        
        modulated_severity = base_severity * crisis_weight * platform_weight * format_weight
        modulated_severity = min(1.0, modulated_severity)
        
        return {
            "base_severity": base_severity,
            "modulated_severity": modulated_severity,
            "crisis_weight": crisis_weight,
            "platform_weight": platform_weight,
            "format_weight": format_weight,
            "recommendation": "immediate_response" if modulated_severity > 0.7 else "monitored_response"
        }
    
    def analyze(self, data: Dict) -> Dict:
        crisis_type = CrisisType(data.get("crisis_type", "diplomatic_incident"))
        platform = PlatformType(data.get("platform", "twitter_x"))
        format_type = data.get("format_type", "text")
        base_severity = data.get("base_severity", 0.5)
        return self.calculate_modulation(crisis_type, platform, format_type, base_severity)


class DCMS(PsychModel):
    """
    Diplomatic Crisis Modulation System (DCMS)
    Orchestrates all crisis modulation components.
    """
    
    def __init__(self):
        super().__init__()
        self.sacf = SignalAttunedCommsFilter()
        self.spri = SoftPowerReinforcementIndex()
        self.eas = EscalationAwareSimulator()
        self.crmt = CrisisResponseModulationTable()
        self.crisis_log = []
        
    def process_crisis(
        self,
        crisis: CrisisEvent,
        proposed_message: str,
        platform: PlatformType,
        format_type: str
    ) -> Dict:
        """Process crisis through full DCMS pipeline."""
        # Step 1: Screen message
        screen_result = self.sacf.screen_message(proposed_message, "mfa", "firm")
        
        # Step 2: Simulate escalation
        message_package = self.eas.simulate_message(
            proposed_message,
            platform,
            format_type,
            crisis
        )
        
        # Step 3: Calculate modulation
        modulation = self.crmt.calculate_modulation(
            crisis.crisis_type,
            platform,
            format_type,
            crisis.severity
        )
        
        # Step 4: Generate recommendation
        recommendation = self._generate_recommendation(
            screen_result,
            message_package,
            modulation
        )
        
        # Log crisis
        self.crisis_log.append({
            "crisis_id": crisis.event_id,
            "timestamp": datetime.now().isoformat(),
            "recommendation": recommendation
        })
        
        return {
            "crisis_id": crisis.event_id,
            "screen_result": screen_result,
            "escalation_analysis": {
                "score": message_package.escalation_score,
                "color": message_package.escalation_color.value,
                "alternatives": message_package.alternatives
            },
            "modulation": modulation,
            "final_recommendation": recommendation
        }
    
    def _generate_recommendation(
        self,
        screen: Dict,
        package: MessagePackage,
        modulation: Dict
    ) -> str:
        """Generate final recommendation."""
        if not screen["approved"]:
            return "revise_message_brand_alignment"
        elif package.escalation_color == EscalationColor.RED:
            return "use_alternative_phrasing"
        elif modulation["modulated_severity"] > 0.7:
            return "deploy_with_caution"
        else:
            return "approve_for_deployment"
    
    def analyze(self, data: Dict) -> Dict:
        crisis = CrisisEvent(
            event_id=data.get("event_id", "crisis_001"),
            crisis_type=CrisisType(data.get("crisis_type", "diplomatic_incident")),
            description=data.get("description", ""),
            timestamp=datetime.now().isoformat(),
            severity=data.get("severity", 0.5)
        )
        message = data.get("message", "")
        platform = PlatformType(data.get("platform", "twitter_x"))
        format_type = data.get("format_type", "text")
        return self.process_crisis(crisis, message, platform, format_type)
