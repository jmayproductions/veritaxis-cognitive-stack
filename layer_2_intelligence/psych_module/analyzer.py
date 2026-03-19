"""
Comprehensive Psychological Analyzer.

Combines all PSYCH_MODULE components into a unified analyzer.
"""

from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
import json

from ..core.base import PsychModel, PsychOutput, AnalysisDomain, RiskLevel
from ..core.schemas import (
    BiasMatch, EmotionState, BehaviorPattern, IdentityMarker,
    RiskAssessment, NarrativeFrame, InfluenceVector
)
from ..core.metrics import PsychMetrics

# Import all analyzers
from ..cognitive.biases import BiasDetector
from ..cognitive.decision import DecisionAnalyzer
from ..cognitive.reasoning import ReasoningAnalyzer

from ..behavioral.finance import FinancialBehaviorAnalyzer
from ..behavioral.habits import HabitAnalyzer
from ..behavioral.resilience import ResilienceAnalyzer

from ..identity.narrative import NarrativeAnalyzer
from ..identity.polarization import PolarizationAnalyzer
from ..identity.mega_identity import MegaIdentityEngine

from ..emotional.emotion_detection import EmotionAnalyzer
from ..social.influence import SocialInfluenceAnalyzer


@dataclass
class ComprehensiveProfile:
    """Complete psychological profile combining all analyses."""
    
    # Core analyses
    biases_detected: List[BiasMatch] = field(default_factory=list)
    emotions_detected: List[EmotionState] = field(default_factory=list)
    behaviors_detected: List[BehaviorPattern] = field(default_factory=list)
    identity_markers: List[IdentityMarker] = field(default_factory=list)
    
    # Specialized analyses
    decision_quality: Optional[Dict[str, Any]] = None
    reasoning_patterns: Optional[Dict[str, Any]] = None
    financial_profile: Optional[Dict[str, Any]] = None
    habit_patterns: Optional[Dict[str, Any]] = None
    resilience_profile: Optional[Dict[str, Any]] = None
    narrative_archetype: Optional[str] = None
    polarization_risk: float = 0.0
    mega_identity_indicators: Optional[Dict[str, Any]] = None
    influence_susceptibility: Optional[Dict[str, Any]] = None
    
    # Aggregate scores
    overall_risk: float = 0.0
    resilience_index: float = 0.5
    wellbeing_estimate: float = 0.5
    cognitive_flexibility: float = 0.5
    
    # Recommendations
    risk_factors: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "biases": [b.name for b in self.biases_detected],
            "emotions": [str(e.emotion) for e in self.emotions_detected],
            "identity_markers": len(self.identity_markers),
            "decision_quality": self.decision_quality,
            "reasoning": self.reasoning_patterns,
            "financial": self.financial_profile,
            "habits": self.habit_patterns,
            "resilience": self.resilience_profile,
            "narrative": self.narrative_archetype,
            "polarization_risk": self.polarization_risk,
            "mega_identity": self.mega_identity_indicators,
            "influence": self.influence_susceptibility,
            "scores": {
                "overall_risk": self.overall_risk,
                "resilience_index": self.resilience_index,
                "wellbeing_estimate": self.wellbeing_estimate,
                "cognitive_flexibility": self.cognitive_flexibility,
            },
            "risk_factors": self.risk_factors,
            "protective_factors": self.protective_factors,
            "recommendations": self.recommendations,
        }


class PsychAnalyzer(PsychModel):
    """
    Comprehensive Psychological Analyzer.
    
    Combines all PSYCH_MODULE analyzers for holistic analysis.
    
    Usage:
        analyzer = PsychAnalyzer()
        
        # Quick analysis
        result = analyzer.analyze({"text": "Sample text..."})
        
        # Comprehensive profile
        profile = analyzer.create_profile(
            text="Long form text...",
            context={"age": 35, "role": "manager"}
        )
        
        # Specific analyses
        biases = analyzer.detect_biases("Text with potential biases")
        emotions = analyzer.analyze_emotions("Emotional text")
    """
    
    def __init__(
        self,
        enable_all: bool = True,
        enabled_modules: Optional[List[str]] = None
    ):
        """
        Initialize comprehensive analyzer.
        
        Args:
            enable_all: Enable all analysis modules
            enabled_modules: Specific modules to enable
        """
        self.metrics = PsychMetrics()
        
        # Determine which modules to enable
        all_modules = [
            "biases", "decisions", "reasoning",
            "finance", "habits", "resilience",
            "narrative", "polarization", "mega_identity",
            "emotions", "influence"
        ]
        
        active_modules = all_modules if enable_all else (enabled_modules or [])
        
        # Initialize analyzers
        self.analyzers = {}
        
        if "biases" in active_modules:
            self.analyzers["biases"] = BiasDetector()
        
        if "decisions" in active_modules:
            self.analyzers["decisions"] = DecisionAnalyzer()
        
        if "reasoning" in active_modules:
            self.analyzers["reasoning"] = ReasoningAnalyzer()
        
        if "finance" in active_modules:
            self.analyzers["finance"] = FinancialBehaviorAnalyzer()
        
        if "habits" in active_modules:
            self.analyzers["habits"] = HabitAnalyzer()
        
        if "resilience" in active_modules:
            self.analyzers["resilience"] = ResilienceAnalyzer()
        
        if "narrative" in active_modules:
            self.analyzers["narrative"] = NarrativeAnalyzer()
        
        if "polarization" in active_modules:
            self.analyzers["polarization"] = PolarizationAnalyzer()
        
        if "mega_identity" in active_modules:
            self.analyzers["mega_identity"] = MegaIdentityEngine()
        
        if "emotions" in active_modules:
            self.analyzers["emotions"] = EmotionAnalyzer()
        
        if "influence" in active_modules:
            self.analyzers["influence"] = SocialInfluenceAnalyzer()
        
        self.analysis_history: List[ComprehensiveProfile] = []
    
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """
        Perform quick psychological analysis.
        
        Args:
            input_data: Dictionary with "text" and optional parameters
            
        Returns:
            PsychOutput with analysis results
        """
        text = input_data.get("text", "")
        
        # Run available analyzers
        biases = []
        emotions = []
        behaviors = []
        identity_markers = []
        risk_factors = []
        
        # Bias detection
        if "biases" in self.analyzers:
            bias_result = self.analyzers["biases"].analyze({"text": text})
            biases = bias_result.biases
            risk_factors.extend(bias_result.risk_factors)
        
        # Emotion analysis
        if "emotions" in self.analyzers:
            emotion_result = self.analyzers["emotions"].analyze({"text": text})
            emotions = emotion_result.emotions
        
        # Calculate overall risk
        risk_score = self.metrics.calculate_risk_score(
            bias_count=len(biases),
            emotion_volatility=self._calculate_emotion_volatility(emotions),
            identity_rigidity=0.5,  # Default without full identity analysis
            social_isolation=0.3   # Default without social analysis
        )
        
        return PsychOutput(
            biases=biases,
            emotions=emotions,
            behaviors=behaviors,
            identity_markers=identity_markers,
            risk_factors=risk_factors,
            confidence=0.75,
            raw_output={"quick_analysis": True}
        )
    
    def create_profile(
        self,
        text: str,
        context: Optional[Dict[str, Any]] = None,
        focus_areas: Optional[List[str]] = None
    ) -> ComprehensiveProfile:
        """
        Create comprehensive psychological profile.
        
        Args:
            text: Text to analyze
            context: Optional context (demographics, history)
            focus_areas: Optional list of areas to focus on
            
        Returns:
            ComprehensiveProfile with all analyses
        """
        profile = ComprehensiveProfile()
        context = context or {}
        
        # Run all relevant analyzers
        input_data = {"text": text, "context": context}
        
        # Cognitive analyses
        if "biases" in self.analyzers:
            result = self.analyzers["biases"].analyze(input_data)
            profile.biases_detected = result.biases
            profile.risk_factors.extend(result.risk_factors)
        
        if "reasoning" in self.analyzers:
            result = self.analyzers["reasoning"].analyze(input_data)
            profile.reasoning_patterns = result.raw_output
            profile.risk_factors.extend(result.risk_factors)
        
        # Emotional analysis
        if "emotions" in self.analyzers:
            result = self.analyzers["emotions"].analyze(input_data)
            profile.emotions_detected = result.emotions
            
            # Calculate wellbeing estimate from emotions
            if result.emotions:
                avg_valence = sum(e.valence for e in result.emotions) / len(result.emotions)
                profile.wellbeing_estimate = avg_valence
        
        # Behavioral analyses
        if "finance" in self.analyzers and "financial" in (focus_areas or ["financial"]):
            result = self.analyzers["finance"].analyze(input_data)
            profile.financial_profile = result.raw_output
        
        if "habits" in self.analyzers:
            result = self.analyzers["habits"].analyze(input_data)
            profile.habit_patterns = result.raw_output
        
        if "resilience" in self.analyzers:
            result = self.analyzers["resilience"].analyze(input_data)
            profile.resilience_profile = result.raw_output
            if result.raw_output:
                profile.resilience_index = result.raw_output.get("resilience_score", 0.5)
        
        # Identity analyses
        if "narrative" in self.analyzers:
            result = self.analyzers["narrative"].analyze(input_data)
            profile.narrative_archetype = result.raw_output.get("primary_archetype")
        
        if "polarization" in self.analyzers:
            result = self.analyzers["polarization"].analyze(input_data)
            profile.polarization_risk = result.raw_output.get("polarization_score", 0.0)
        
        if "mega_identity" in self.analyzers:
            result = self.analyzers["mega_identity"].analyze(input_data)
            profile.mega_identity_indicators = result.raw_output
            profile.identity_markers = result.identity_markers
        
        # Social analyses
        if "influence" in self.analyzers:
            result = self.analyzers["influence"].analyze(input_data)
            profile.influence_susceptibility = result.raw_output
        
        # Calculate aggregate scores
        profile.overall_risk = self._calculate_overall_risk(profile)
        profile.cognitive_flexibility = self._calculate_cognitive_flexibility(profile)
        
        # Generate recommendations
        profile.recommendations = self._generate_recommendations(profile)
        
        # Identify protective factors
        profile.protective_factors = self._identify_protective_factors(profile)
        
        self.analysis_history.append(profile)
        return profile
    
    def _calculate_emotion_volatility(self, emotions: List[EmotionState]) -> float:
        """Calculate emotional volatility from emotion list."""
        if not emotions or len(emotions) < 2:
            return 0.3
        
        # Calculate variance in arousal and valence
        arousal_values = [e.arousal for e in emotions]
        valence_values = [e.valence for e in emotions]
        
        def variance(values):
            if len(values) < 2:
                return 0
            mean = sum(values) / len(values)
            return sum((x - mean) ** 2 for x in values) / len(values)
        
        arousal_var = variance(arousal_values)
        valence_var = variance(valence_values)
        
        return min(1.0, (arousal_var + valence_var) / 2 * 4)
    
    def _calculate_overall_risk(self, profile: ComprehensiveProfile) -> float:
        """Calculate overall psychological risk score."""
        risk_components = []
        
        # Bias risk
        if profile.biases_detected:
            bias_risk = min(1.0, len(profile.biases_detected) / 10)
            risk_components.append(bias_risk)
        
        # Polarization risk
        risk_components.append(profile.polarization_risk)
        
        # Low resilience is a risk
        if profile.resilience_index < 0.5:
            risk_components.append(1.0 - profile.resilience_index)
        
        # Low wellbeing
        if profile.wellbeing_estimate < 0.4:
            risk_components.append(0.4 - profile.wellbeing_estimate + 0.2)
        
        if risk_components:
            return sum(risk_components) / len(risk_components)
        return 0.3
    
    def _calculate_cognitive_flexibility(
        self,
        profile: ComprehensiveProfile
    ) -> float:
        """Estimate cognitive flexibility from profile."""
        flexibility = 0.5  # Start neutral
        
        # High bias count reduces flexibility
        if profile.biases_detected:
            flexibility -= min(0.3, len(profile.biases_detected) * 0.03)
        
        # High polarization reduces flexibility
        flexibility -= profile.polarization_risk * 0.2
        
        # Mega-identity indicators reduce flexibility
        if profile.mega_identity_indicators:
            fusion_level = profile.mega_identity_indicators.get("fusion_level", 0)
            flexibility -= fusion_level * 0.15
        
        # High resilience increases flexibility
        flexibility += (profile.resilience_index - 0.5) * 0.2
        
        return max(0.0, min(1.0, flexibility))
    
    def _generate_recommendations(
        self,
        profile: ComprehensiveProfile
    ) -> List[str]:
        """Generate actionable recommendations from profile."""
        recommendations = []
        
        # Bias recommendations
        if len(profile.biases_detected) > 3:
            recommendations.append(
                "Consider implementing structured decision-making frameworks "
                "to counteract identified cognitive biases"
            )
        
        # Polarization recommendations
        if profile.polarization_risk > 0.6:
            recommendations.append(
                "Actively seek diverse information sources and perspectives. "
                "Practice perspective-taking exercises."
            )
        
        # Resilience recommendations
        if profile.resilience_index < 0.4:
            recommendations.append(
                "Focus on building resilience through social connections, "
                "stress management, and developing coping strategies."
            )
        
        # Wellbeing recommendations
        if profile.wellbeing_estimate < 0.4:
            recommendations.append(
                "Consider practices that improve emotional wellbeing: "
                "mindfulness, physical exercise, social connection."
            )
        
        # Cognitive flexibility
        if profile.cognitive_flexibility < 0.4:
            recommendations.append(
                "Practice intellectual humility. Regularly challenge "
                "your own assumptions and seek disconfirming evidence."
            )
        
        return recommendations
    
    def _identify_protective_factors(
        self,
        profile: ComprehensiveProfile
    ) -> List[str]:
        """Identify psychological protective factors."""
        protective = []
        
        if profile.resilience_index > 0.6:
            protective.append("High psychological resilience")
        
        if profile.wellbeing_estimate > 0.6:
            protective.append("Positive emotional baseline")
        
        if profile.cognitive_flexibility > 0.6:
            protective.append("High cognitive flexibility")
        
        if profile.polarization_risk < 0.3:
            protective.append("Low polarization - open to diverse views")
        
        if len(profile.biases_detected) < 3:
            protective.append("Relatively low cognitive bias susceptibility")
        
        return protective
    
    # Convenience methods for specific analyses
    def detect_biases(self, text: str) -> List[BiasMatch]:
        """Quick bias detection."""
        if "biases" in self.analyzers:
            result = self.analyzers["biases"].analyze({"text": text})
            return result.biases
        return []
    
    def analyze_emotions(self, text: str) -> List[EmotionState]:
        """Quick emotion analysis."""
        if "emotions" in self.analyzers:
            result = self.analyzers["emotions"].analyze({"text": text})
            return result.emotions
        return []
    
    def assess_polarization(self, text: str) -> float:
        """Quick polarization assessment."""
        if "polarization" in self.analyzers:
            result = self.analyzers["polarization"].analyze({"text": text})
            return result.raw_output.get("polarization_score", 0.0)
        return 0.0
    
    def analyze_decision(
        self,
        decision_description: str,
        options: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Analyze a decision scenario."""
        if "decisions" in self.analyzers:
            result = self.analyzers["decisions"].analyze({
                "text": decision_description,
                "options": options
            })
            return result.raw_output
        return {}
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train all sub-analyzers."""
        for analyzer in self.analyzers.values():
            analyzer.train(examples)
    
    def export(self) -> Dict[str, Any]:
        """Export configuration and state."""
        return {
            "type": "comprehensive_psych_analyzer",
            "enabled_modules": list(self.analyzers.keys()),
            "history_length": len(self.analysis_history),
            "sub_analyzers": {
                name: analyzer.export()
                for name, analyzer in self.analyzers.items()
            }
        }
    
    def reset(self) -> None:
        """Reset all analyzers."""
        self.analysis_history = []
        for analyzer in self.analyzers.values():
            analyzer.reset()
