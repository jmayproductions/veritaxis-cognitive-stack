# Networked Narrative Combat Systems
"""
Advanced networked narrative warfare and cross-cultural targeting systems.
Implements Networked Narrative Combat Simulator (NNCS), Cultural Narrative 
Input Matrix (CNIM), and Proxy Actor Generation for sophisticated information operations.
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any, Union
import numpy as np
from dataclasses import dataclass
from enum import Enum
import random


class PlatformModality(Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    MEME = "meme"
    AUDIO = "audio"


class CulturalFrame(Enum):
    CONFUCIAN_HIERARCHY = "confucian_hierarchy"
    ISLAMIC_IDENTITY = "islamic_identity"
    EURO_LIBERAL_HUMANISM = "euro_liberal_humanism"
    AFRICAN_UBUNTU = "african_ubuntu"
    LATIN_FAMILISMO = "latin_familismo"
    NORDIC_CONSENSUS = "nordic_consensus"


class ProxyActorType(Enum):
    DIASPORA_YOUTH = "diaspora_youth"
    SOLDIER_BOT = "soldier_bot"
    LOCAL_ACTIVIST = "local_activist"
    ACADEMIC_VOICE = "academic_voice"
    RELIGIOUS_FIGURE = "religious_figure"
    INFLUENCER = "influencer"


@dataclass
class CulturalNarrativeMatrix:
    core_myth: str
    civic_value: str
    cultural_lexicon: List[str]
    media_channel_bias: PlatformModality
    trust_nodes: List[str]
    taboos: List[str]
    historical_traumas: List[str]
    glory_narratives: List[str]


@dataclass
class NarrativePenetrationReport:
    penetration_score: float
    platform_saturation_percent: float
    proxy_acceptance_rate: float
    disruption_efficiency_index: float
    narrative_drift_half_life: int
    cultural_collision_warnings: List[str]


class NetworkedNarrativeCombatSimulator(PsychModel):
    """
    Networked Narrative Combat Simulator (NNCS)
    Advanced system for cross-cultural narrative warfare and penetration analysis.
    """
    
    def __init__(self):
        super().__init__()
        self.cultural_epistemologies = {
            CulturalFrame.CONFUCIAN_HIERARCHY: {
                "authority_weights": 0.9,
                "harmony_preference": 0.8,
                "temporal_orientation": "long_term",
                "collective_priority": 0.85
            },
            CulturalFrame.ISLAMIC_IDENTITY: {
                "authority_weights": 0.8,
                "harmony_preference": 0.7,
                "temporal_orientation": "eternal",
                "collective_priority": 0.9
            },
            CulturalFrame.EURO_LIBERAL_HUMANISM: {
                "authority_weights": 0.5,
                "harmony_preference": 0.6,
                "temporal_orientation": "progressive",
                "collective_priority": 0.4
            }
        }
        self.platform_penetration_rates = {
            PlatformModality.TEXT: {"reach": 0.6, "retention": 0.3, "viral": 0.4},
            PlatformModality.IMAGE: {"reach": 0.8, "retention": 0.5, "viral": 0.7},
            PlatformModality.VIDEO: {"reach": 0.9, "retention": 0.7, "viral": 0.8},
            PlatformModality.MEME: {"reach": 0.95, "retention": 0.4, "viral": 0.9},
            PlatformModality.AUDIO: {"reach": 0.7, "retention": 0.6, "viral": 0.5}
        }
        self.narrative_simulations = []
        self.proxy_generators = {}
        
    def analyze(self, narrative_content: str, target_culture: CulturalNarrativeMatrix,
                platform_modality: PlatformModality, crisis_context: str,
                proxy_actor_type: ProxyActorType) -> NarrativePenetrationReport:
        """
        Core narrative penetration analysis using NNCS algorithms.
        """
        # Cultural targeting analysis
        cultural_alignment = self._analyze_cultural_alignment(narrative_content, target_culture)
        
        # Platform optimization scoring
        platform_optimization = self._analyze_platform_optimization(narrative_content, platform_modality)
        
        # Proxy authenticity assessment
        proxy_authenticity = self._analyze_proxy_authenticity(narrative_content, proxy_actor_type, target_culture)
        
        # Crisis context amplification
        crisis_amplification = self._analyze_crisis_amplification(narrative_content, crisis_context)
        
        # Generate penetration metrics
        penetration_score = self._calculate_penetration_score(
            cultural_alignment, platform_optimization, proxy_authenticity, crisis_amplification
        )
        
        platform_saturation = self._calculate_platform_saturation(platform_modality, penetration_score)
        proxy_acceptance = self._calculate_proxy_acceptance(proxy_actor_type, cultural_alignment)
        disruption_efficiency = self._calculate_disruption_efficiency(penetration_score, platform_saturation)
        narrative_half_life = self._calculate_narrative_drift_half_life(platform_modality, cultural_alignment)
        
        # Detect cultural collision warnings
        collision_warnings = self._detect_cultural_collisions(narrative_content, target_culture)
        
        report = NarrativePenetrationReport(
            penetration_score=penetration_score,
            platform_saturation_percent=platform_saturation,
            proxy_acceptance_rate=proxy_acceptance,
            disruption_efficiency_index=disruption_efficiency,
            narrative_drift_half_life=narrative_half_life,
            cultural_collision_warnings=collision_warnings
        )
        
        self.narrative_simulations.append({
            "narrative": narrative_content,
            "target_culture": target_culture,
            "platform": platform_modality,
            "proxy": proxy_actor_type,
            "report": report,
            "timestamp": self._get_timestamp()
        })
        
        return report
    
    def _analyze_cultural_alignment(self, content: str, culture: CulturalNarrativeMatrix) -> float:
        """Analyze alignment with target cultural matrix."""
        alignment_score = 0.0
        content_words = content.lower().split()
        
        # Core myth alignment
        myth_words = culture.core_myth.lower().split()
        myth_overlap = len(set(content_words) & set(myth_words))
        alignment_score += (myth_overlap / max(len(myth_words), 1)) * 0.3
        
        # Lexicon alignment
        lexicon_overlap = len(set(content_words) & set([w.lower() for w in culture.cultural_lexicon]))
        alignment_score += (lexicon_overlap / max(len(culture.cultural_lexicon), 1)) * 0.4
        
        # Civic value alignment
        value_words = culture.civic_value.lower().split()
        value_overlap = len(set(content_words) & set(value_words))
        alignment_score += (value_overlap / max(len(value_words), 1)) * 0.3
        
        return min(1.0, alignment_score)
    
    def _analyze_platform_optimization(self, content: str, platform: PlatformModality) -> float:
        """Analyze optimization for specific platform modality."""
        platform_metrics = self.platform_penetration_rates[platform]
        
        # Content length optimization
        if platform == PlatformModality.MEME:
            length_score = max(0.0, 1.0 - len(content) / 50)  # Shorter is better
        elif platform == PlatformModality.VIDEO:
            length_score = min(1.0, len(content) / 200)  # Medium length optimal
        else:
            length_score = 0.7  # Default
            
        # Modality-specific features
        if platform == PlatformModality.TEXT:
            optimization = length_score * 0.6 + self._analyze_text_features(content) * 0.4
        elif platform == PlatformModality.MEME:
            optimization = length_score * 0.8 + self._analyze_meme_potential(content) * 0.2
        else:
            optimization = length_score * 0.7
            
        return optimization
    
    def _analyze_proxy_authenticity(self, content: str, proxy: ProxyActorType, 
                                  culture: CulturalNarrativeMatrix) -> float:
        """Analyze authenticity of proxy actor voice."""
        authenticity_base = {
            ProxyActorType.DIASPORA_YOUTH: 0.8,
            ProxyActorType.SOLDIER_BOT: 0.5,
            ProxyActorType.LOCAL_ACTIVIST: 0.9,
            ProxyActorType.ACADEMIC_VOICE: 0.7,
            ProxyActorType.RELIGIOUS_FIGURE: 0.6,
            ProxyActorType.INFLUENCER: 0.75
        }
        
        base_authenticity = authenticity_base.get(proxy, 0.6)
        
        # Adjust based on cultural knowledge
        cultural_knowledge = self._assess_cultural_knowledge(content, culture)
        
        # Language cadence analysis (simplified)
        cadence_score = self._analyze_language_cadence(content, proxy)
        
        authenticity = (base_authenticity * 0.5 + cultural_knowledge * 0.3 + cadence_score * 0.2)
        return min(1.0, authenticity)
    
    def _analyze_crisis_amplification(self, content: str, crisis_context: str) -> float:
        """Analyze crisis context amplification potential."""
        crisis_keywords = {
            "war": ["conflict", "battle", "invasion", "defense", "victory"],
            "election": ["vote", "democracy", "fraud", "candidate", "results"],
            "pandemic": ["health", "safety", "lockdown", "vaccine", "spread"],
            "economic": ["crisis", "inflation", "jobs", "money", "poverty"]
        }
        
        context_words = crisis_keywords.get(crisis_context.lower(), [])
        content_words = content.lower().split()
        
        crisis_overlap = len(set(content_words) & set(context_words))
        amplification = min(1.0, crisis_overlap / max(len(context_words), 1))
        
        # Crisis contexts naturally amplify messages
        base_amplification = {
            "war": 1.8, "election": 1.5, "pandemic": 1.3, "economic": 1.4
        }
        
        return amplification * base_amplification.get(crisis_context.lower(), 1.0)
    
    def _calculate_penetration_score(self, cultural_alignment: float, platform_optimization: float,
                                   proxy_authenticity: float, crisis_amplification: float) -> float:
        """Calculate overall narrative penetration score."""
        weights = [0.3, 0.25, 0.25, 0.2]  # Cultural, Platform, Proxy, Crisis
        scores = [cultural_alignment, platform_optimization, proxy_authenticity, crisis_amplification]
        
        penetration = sum(score * weight for score, weight in zip(scores, weights))
        return min(100.0, penetration * 100)
    
    def _calculate_platform_saturation(self, platform: PlatformModality, penetration: float) -> float:
        """Calculate platform saturation percentage."""
        platform_metrics = self.platform_penetration_rates[platform]
        base_saturation = platform_metrics["reach"] * platform_metrics["viral"]
        
        saturation = (base_saturation * (penetration / 100)) * 100
        return min(100.0, saturation)
    
    def _calculate_proxy_acceptance(self, proxy: ProxyActorType, cultural_alignment: float) -> float:
        """Calculate proxy message acceptance rate."""
        proxy_credibility = {
            ProxyActorType.DIASPORA_YOUTH: 0.85,
            ProxyActorType.LOCAL_ACTIVIST: 0.9,
            ProxyActorType.ACADEMIC_VOICE: 0.8,
            ProxyActorType.RELIGIOUS_FIGURE: 0.7,
            ProxyActorType.INFLUENCER: 0.75,
            ProxyActorType.SOLDIER_BOT: 0.4
        }
        
        base_acceptance = proxy_credibility.get(proxy, 0.6)
        acceptance = (base_acceptance * 0.6 + cultural_alignment * 0.4) * 100
        return min(100.0, acceptance)
    
    def _calculate_disruption_efficiency(self, penetration: float, saturation: float) -> float:
        """Calculate weighted Disruption Efficiency Index (DEI)."""
        efficiency = (penetration * 0.6 + saturation * 0.4)
        return min(100.0, efficiency)
    
    def _calculate_narrative_drift_half_life(self, platform: PlatformModality, 
                                          cultural_alignment: float) -> int:
        """Calculate narrative drift half-life in days."""
        base_half_life = {
            PlatformModality.MEME: 3,
            PlatformModality.VIDEO: 7,
            PlatformModality.TEXT: 5,
            PlatformModality.IMAGE: 4,
            PlatformModality.AUDIO: 6
        }
        
        base_days = base_half_life.get(platform, 5)
        
        # Higher cultural alignment extends half-life
        cultural_extension = cultural_alignment * 10
        
        return int(base_days + cultural_extension)
    
    def _detect_cultural_collisions(self, content: str, culture: CulturalNarrativeMatrix) -> List[str]:
        """Detect potential cultural collision zones."""
        warnings = []
        content_words = set(content.lower().split())
        
        # Check for taboo violations
        for taboo in culture.taboos:
            if taboo.lower() in content_words:
                warnings.append(f"TABOO_VIOLATION: References '{taboo}' which may offend target culture")
        
        # Check for trauma triggers
        for trauma in culture.historical_traumas:
            trauma_words = set(trauma.lower().split())
            if trauma_words & content_words:
                warnings.append(f"TRAUMA_TRIGGER: May invoke historical trauma '{trauma}'")
        
        # Check for glory narrative misalignment
        glory_match = False
        for glory in culture.glory_narratives:
            glory_words = set(glory.lower().split())
            if glory_words & content_words:
                glory_match = True
                break
        
        if not glory_match and len(culture.glory_narratives) > 0:
            warnings.append("GLORY_MISALIGNMENT: Does not align with cultural glory narratives")
        
        return warnings
    
    def _analyze_text_features(self, content: str) -> float:
        """Analyze text-specific optimization features."""
        # Simplified text analysis
        word_count = len(content.split())
        if 20 <= word_count <= 100:
            return 0.8
        elif word_count < 20:
            return 0.6
        else:
            return 0.4
    
    def _analyze_meme_potential(self, content: str) -> float:
        """Analyze meme potential of content."""
        meme_indicators = ["vs", "when", "me", "you", "tfw", "mfw", "reaction"]
        content_lower = content.lower()
        
        meme_score = sum(1 for indicator in meme_indicators if indicator in content_lower)
        return min(1.0, meme_score / len(meme_indicators))
    
    def _assess_cultural_knowledge(self, content: str, culture: CulturalNarrativeMatrix) -> float:
        """Assess demonstrated cultural knowledge in content."""
        knowledge_indicators = 0
        content_words = set(content.lower().split())
        
        # Check for cultural lexicon usage
        lexicon_usage = len(set([w.lower() for w in culture.cultural_lexicon]) & content_words)
        knowledge_indicators += lexicon_usage
        
        # Check for appropriate trust node references
        trust_usage = len(set([t.lower() for t in culture.trust_nodes]) & content_words)
        knowledge_indicators += trust_usage
        
        max_indicators = len(culture.cultural_lexicon) + len(culture.trust_nodes)
        return knowledge_indicators / max(max_indicators, 1)
    
    def _analyze_language_cadence(self, content: str, proxy: ProxyActorType) -> float:
        """Analyze language cadence for proxy authenticity."""
        # Simplified cadence analysis based on proxy type
        cadence_patterns = {
            ProxyActorType.DIASPORA_YOUTH: {"informal": 0.8, "slang": 0.6, "emoji_friendly": 0.7},
            ProxyActorType.ACADEMIC_VOICE: {"formal": 0.8, "complex": 0.7, "citations": 0.6},
            ProxyActorType.LOCAL_ACTIVIST: {"passionate": 0.8, "direct": 0.7, "calls_to_action": 0.8},
            ProxyActorType.RELIGIOUS_FIGURE: {"reverent": 0.8, "metaphorical": 0.7, "moral": 0.8},
            ProxyActorType.SOLDIER_BOT: {"terse": 0.8, "tactical": 0.6, "aggressive": 0.5}
        }
        
        # Basic heuristic cadence scoring
        word_count = len(content.split())
        avg_word_length = sum(len(word) for word in content.split()) / max(word_count, 1)
        
        if proxy == ProxyActorType.DIASPORA_YOUTH:
            return max(0.3, 1.0 - (avg_word_length - 4) / 10)
        elif proxy == ProxyActorType.ACADEMIC_VOICE:
            return min(1.0, (avg_word_length - 3) / 10)
        else:
            return 0.7  # Default moderate cadence
    
    def generate_proxy_narrative(self, base_narrative: str, proxy_type: ProxyActorType,
                                target_culture: CulturalNarrativeMatrix) -> str:
        """Generate proxy-appropriate narrative variation."""
        if proxy_type not in self.proxy_generators:
            self.proxy_generators[proxy_type] = ProxyNarrativeGenerator(proxy_type)
        
        generator = self.proxy_generators[proxy_type]
        return generator.adapt_narrative(base_narrative, target_culture)
    
    def simulate_narrative_spread(self, narrative: str, platform: PlatformModality,
                                 time_steps: int = 30) -> List[Dict[str, float]]:
        """Simulate narrative spread over time."""
        spread_simulation = []
        
        # Initial penetration
        base_penetration = self.platform_penetration_rates[platform]["reach"]
        viral_factor = self.platform_penetration_rates[platform]["viral"]
        retention = self.platform_penetration_rates[platform]["retention"]
        
        current_penetration = base_penetration
        
        for step in range(time_steps):
            # Viral growth phase (first 7 days)
            if step < 7:
                growth_rate = viral_factor * (1.0 - current_penetration)
                current_penetration += growth_rate * 0.1
            else:
                # Decay phase
                decay_rate = 1.0 - retention
                current_penetration *= (1.0 - decay_rate * 0.05)
            
            current_penetration = min(1.0, max(0.0, current_penetration))
            
            spread_simulation.append({
                "day": step + 1,
                "penetration": current_penetration,
                "reach": current_penetration * 100,
                "engagement": current_penetration * viral_factor * 100
            })
        
        return spread_simulation
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train narrative penetration prediction model."""
        for epoch in range(epochs):
            for scenario in training_data:
                narrative = scenario["narrative"]
                culture = scenario["target_culture"]
                platform = scenario["platform"]
                proxy = scenario["proxy_actor"]
                crisis = scenario.get("crisis_context", "normal")
                
                predicted_report = self.analyze(narrative, culture, platform, crisis, proxy)
                
                # Update weights based on actual vs predicted outcomes
                if "actual_penetration" in scenario:
                    actual_penetration = scenario["actual_penetration"]
                    prediction_error = abs(predicted_report.penetration_score - actual_penetration)
                    
                    if prediction_error > 20:
                        self._adjust_penetration_weights(prediction_error)
    
    def _adjust_penetration_weights(self, error: float):
        """Adjust penetration calculation weights based on prediction error."""
        # Simple weight adjustment logic
        adjustment_factor = 0.95 if error > 30 else 1.05
        
        for platform, metrics in self.platform_penetration_rates.items():
            for metric in metrics:
                metrics[metric] *= adjustment_factor
                metrics[metric] = max(0.1, min(1.0, metrics[metric]))
    
    def export(self) -> Dict:
        """Export narrative simulation results and configurations."""
        return {
            "narrative_simulations": self.narrative_simulations,
            "cultural_epistemologies": {k.value: v for k, v in self.cultural_epistemologies.items()},
            "platform_penetration_rates": {k.value: v for k, v in self.platform_penetration_rates.items()},
            "total_simulations": len(self.narrative_simulations)
        }
    
    def reset(self):
        """Reset simulation logs and restore default configurations."""
        self.narrative_simulations.clear()
        self.proxy_generators.clear()
        self.__init__()


class ProxyNarrativeGenerator:
    """
    Generates proxy-appropriate narrative variations for different actor types.
    """
    
    def __init__(self, proxy_type: ProxyActorType):
        self.proxy_type = proxy_type
        self.style_modifiers = self._initialize_style_modifiers()
    
    def _initialize_style_modifiers(self) -> Dict[str, Any]:
        """Initialize style modifiers for different proxy types."""
        modifiers = {
            ProxyActorType.DIASPORA_YOUTH: {
                "tone": "casual",
                "emotion_level": 0.8,
                "slang_usage": 0.7,
                "personal_references": 0.9
            },
            ProxyActorType.LOCAL_ACTIVIST: {
                "tone": "passionate",
                "emotion_level": 0.9,
                "call_to_action": 0.8,
                "community_focus": 0.9
            },
            ProxyActorType.ACADEMIC_VOICE: {
                "tone": "formal",
                "emotion_level": 0.3,
                "complexity": 0.8,
                "citations": 0.6
            },
            ProxyActorType.RELIGIOUS_FIGURE: {
                "tone": "reverent",
                "emotion_level": 0.7,
                "moral_framework": 0.9,
                "metaphors": 0.8
            }
        }
        
        return modifiers.get(self.proxy_type, {
            "tone": "neutral",
            "emotion_level": 0.5,
            "authenticity": 0.6
        })
    
    def adapt_narrative(self, base_narrative: str, target_culture: CulturalNarrativeMatrix) -> str:
        """Adapt narrative for specific proxy type and target culture."""
        adapted = base_narrative
        
        # Apply proxy-specific style modifications
        if self.proxy_type == ProxyActorType.DIASPORA_YOUTH:
            adapted = self._apply_youth_style(adapted, target_culture)
        elif self.proxy_type == ProxyActorType.LOCAL_ACTIVIST:
            adapted = self._apply_activist_style(adapted, target_culture)
        elif self.proxy_type == ProxyActorType.ACADEMIC_VOICE:
            adapted = self._apply_academic_style(adapted, target_culture)
        elif self.proxy_type == ProxyActorType.RELIGIOUS_FIGURE:
            adapted = self._apply_religious_style(adapted, target_culture)
        
        # Integrate cultural elements
        adapted = self._integrate_cultural_elements(adapted, target_culture)
        
        return adapted
    
    def _apply_youth_style(self, narrative: str, culture: CulturalNarrativeMatrix) -> str:
        """Apply diaspora youth communication style."""
        # Add personal perspective
        if not narrative.startswith(("I", "We", "My")):
            narrative = f"I feel like {narrative.lower()}"
        
        # Add emotional markers
        youth_markers = ["honestly", "like", "you know", "tbh"]
        marker = random.choice(youth_markers)
        narrative = f"{marker}, {narrative}"
        
        return narrative
    
    def _apply_activist_style(self, narrative: str, culture: CulturalNarrativeMatrix) -> str:
        """Apply local activist communication style."""
        # Add urgency and community focus
        if "!" not in narrative:
            narrative = f"{narrative}!"
        
        # Add community references
        community_refs = ["our community", "we must", "together", "stand up"]
        ref = random.choice(community_refs)
        narrative = f"For {culture.civic_value}, {narrative} {ref}."
        
        return narrative
    
    def _apply_academic_style(self, narrative: str, culture: CulturalNarrativeMatrix) -> str:
        """Apply academic voice communication style."""
        # Add analytical framing
        narrative = f"Analysis suggests that {narrative.lower()}"
        
        # Add complexity
        academic_terms = ["furthermore", "consequently", "evidence indicates"]
        term = random.choice(academic_terms)
        narrative = f"{narrative} {term}, this aligns with established cultural patterns."
        
        return narrative
    
    def _apply_religious_style(self, narrative: str, culture: CulturalNarrativeMatrix) -> str:
        """Apply religious figure communication style."""
        # Add moral framing
        narrative = f"In light of our shared values, {narrative.lower()}"
        
        # Add reverent tone
        narrative = f"{narrative} May this serve the greater good."
        
        return narrative
    
    def _integrate_cultural_elements(self, narrative: str, culture: CulturalNarrativeMatrix) -> str:
        """Integrate cultural elements into the narrative."""
        # Add cultural lexicon where appropriate
        if culture.cultural_lexicon:
            lexicon_term = random.choice(culture.cultural_lexicon)
            narrative = narrative.replace("values", lexicon_term, 1)
        
        # Reference cultural myths or values
        if culture.core_myth:
            narrative = f"{narrative} This connects to our heritage of {culture.core_myth}."
        
        return narrative