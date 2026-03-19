"""
LLM Integration for PSYCH_MODULE.

Provides LLM-powered psychological analysis capabilities
with integration to LLM_FRAMEWORK.
"""

from typing import Dict, List, Any, Optional, Union, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import json

from ..core.base import PsychModel, PsychOutput, AnalysisDomain, RiskLevel
from ..core.schemas import (
    BiasMatch, EmotionState, BehaviorPattern,
    IdentityMarker, BiasCategory, EmotionCategory
)


@dataclass
class LLMConfig:
    """Configuration for LLM integration."""
    provider: str = "openai"
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 2000
    system_prompt: Optional[str] = None


class LLMProviderInterface(ABC):
    """Abstract interface for LLM providers."""
    
    @abstractmethod
    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate completion for prompt."""
        pass
    
    @abstractmethod
    def structured_complete(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate structured completion matching schema."""
        pass


class MockLLMProvider(LLMProviderInterface):
    """Mock LLM provider for testing."""
    
    def complete(self, prompt: str, system: Optional[str] = None) -> str:
        return "Mock LLM response - integrate with actual LLM provider"
    
    def structured_complete(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system: Optional[str] = None
    ) -> Dict[str, Any]:
        # Return minimal valid response based on schema
        return {"analysis": "Mock structured response"}


# =============================================================================
# PSYCHOLOGICAL PROMPTS
# =============================================================================

SYSTEM_PROMPTS = {
    "bias_detector": """You are an expert cognitive psychologist specializing in 
cognitive bias detection. Analyze text for cognitive biases with precision.

For each bias detected, provide:
1. Name of the bias
2. Category (decision, social, memory, probability, belief, behavioral)
3. Confidence level (0-1)
4. Specific evidence from the text
5. Recommended counter-strategy

Be thorough but avoid false positives. Only report biases with clear evidence.""",

    "emotion_analyzer": """You are an expert in emotion science and affective psychology.
Analyze text for emotional content using the circumplex model of affect.

Identify:
1. Primary and secondary emotions
2. Valence (negative to positive, 0-1)
3. Arousal (low to high activation, 0-1)
4. Emotional triggers if identifiable
5. Emotional regulation recommendations if needed

Use Plutchik's wheel of emotions as a reference framework.""",

    "identity_analyzer": """You are an expert in social identity theory and political psychology.
Analyze text for identity-related patterns, including:

1. Identity markers and their strength
2. In-group/out-group dynamics
3. Identity fusion and mega-identity indicators
4. Polarization markers
5. Narrative patterns

Reference work by Dannagal Young on motivated reasoning and identity.""",

    "behavior_analyst": """You are an expert behavioral psychologist specializing in 
decision-making and behavioral economics.

Analyze text for:
1. Decision-making patterns and quality
2. Financial behavior tendencies
3. Risk tolerance indicators
4. Habit patterns
5. Behavioral biases (from Kahneman, Thaler, and behavioral economics)

Reference work by Morgan Housel on financial psychology.""",

    "comprehensive": """You are a comprehensive psychological analyst combining expertise in:
- Cognitive psychology (biases, reasoning)
- Affective science (emotions, mood)
- Social psychology (influence, conformity)
- Personality psychology (identity, traits)
- Behavioral economics (decisions, habits)

Provide a holistic psychological analysis that integrates all these domains.
Be evidence-based, nuanced, and actionable in your recommendations."""
}


class LLMPsychAnalyzer(PsychModel):
    """
    LLM-powered psychological analyzer.
    
    Integrates with LLM_FRAMEWORK for advanced analysis.
    """
    
    def __init__(
        self,
        provider: Optional[LLMProviderInterface] = None,
        config: Optional[LLMConfig] = None
    ):
        """
        Initialize LLM analyzer.
        
        Args:
            provider: LLM provider implementation
            config: LLM configuration
        """
        self.provider = provider or MockLLMProvider()
        self.config = config or LLMConfig()
        self.system_prompts = SYSTEM_PROMPTS
        self.analysis_history: List[PsychOutput] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Perform comprehensive psychological analysis."""
        text = input_data.get("text", "")
        analysis_type = input_data.get("type", "comprehensive")
        
        # Get appropriate system prompt
        system = self.system_prompts.get(analysis_type, self.system_prompts["comprehensive"])
        
        # Build analysis prompt
        prompt = self._build_analysis_prompt(text, analysis_type)
        
        # Get LLM analysis
        raw_response = self.provider.complete(prompt, system)
        
        # Parse into structured output
        output = self._parse_response(raw_response, analysis_type)
        
        self.analysis_history.append(output)
        return output
    
    def _build_analysis_prompt(
        self,
        text: str,
        analysis_type: str
    ) -> str:
        """Build analysis prompt."""
        prompts = {
            "bias_detector": f"""Analyze the following text for cognitive biases:

TEXT:
{text}

Provide your analysis in JSON format with:
{{
    "biases": [
        {{
            "name": "bias name",
            "category": "category",
            "confidence": 0.0-1.0,
            "evidence": ["quote1", "quote2"],
            "counter_strategy": "strategy"
        }}
    ],
    "overall_bias_risk": 0.0-1.0,
    "recommendations": ["rec1", "rec2"]
}}""",
            
            "emotion_analyzer": f"""Analyze the emotional content of the following text:

TEXT:
{text}

Provide your analysis in JSON format with:
{{
    "emotions": [
        {{
            "emotion": "name",
            "intensity": 0.0-1.0,
            "valence": 0.0-1.0,
            "arousal": 0.0-1.0,
            "trigger": "identified trigger or null"
        }}
    ],
    "overall_valence": 0.0-1.0,
    "overall_arousal": 0.0-1.0,
    "regulation_suggestions": ["sug1", "sug2"]
}}""",
            
            "identity_analyzer": f"""Analyze identity patterns in the following text:

TEXT:
{text}

Provide your analysis in JSON format with:
{{
    "identity_markers": [
        {{
            "type": "political/religious/cultural/etc",
            "strength": 0.0-1.0,
            "rigidity": 0.0-1.0,
            "associated_beliefs": ["belief1", "belief2"]
        }}
    ],
    "polarization_indicators": ["indicator1"],
    "mega_identity_risk": 0.0-1.0,
    "recommendations": ["rec1"]
}}""",
            
            "comprehensive": f"""Perform a comprehensive psychological analysis of:

TEXT:
{text}

Analyze for:
1. Cognitive biases
2. Emotional states
3. Identity patterns
4. Behavioral tendencies
5. Risk factors

Provide JSON output with all relevant findings."""
        }
        
        return prompts.get(analysis_type, prompts["comprehensive"])
    
    def _parse_response(
        self,
        response: str,
        analysis_type: str
    ) -> PsychOutput:
        """Parse LLM response into PsychOutput."""
        # Attempt JSON parsing
        try:
            # Find JSON in response
            start = response.find('{')
            end = response.rfind('}') + 1
            if start >= 0 and end > start:
                data = json.loads(response[start:end])
            else:
                data = {}
        except json.JSONDecodeError:
            data = {}
        
        # Build structured output
        biases = []
        for b in data.get("biases", []):
            biases.append(BiasMatch(
                name=b.get("name", "Unknown"),
                category=BiasCategory.BELIEF,
                confidence=b.get("confidence", 0.5),
                evidence=b.get("evidence", []),
                counter_strategy=b.get("counter_strategy", "")
            ))
        
        emotions = []
        for e in data.get("emotions", []):
            emotions.append(EmotionState(
                emotion=EmotionCategory.NEUTRAL,  # Would need mapping
                intensity=e.get("intensity", 0.5),
                valence=e.get("valence", 0.5),
                arousal=e.get("arousal", 0.5),
                trigger=e.get("trigger", "")
            ))
        
        identity_markers = []
        for i in data.get("identity_markers", []):
            identity_markers.append(IdentityMarker(
                identity_type=IdentityType.SOCIAL,  # Would need mapping
                strength=i.get("strength", 0.5),
                rigidity=i.get("rigidity", 0.5),
                associated_beliefs=i.get("associated_beliefs", [])
            ))
        
        return PsychOutput(
            biases=biases,
            emotions=emotions,
            behaviors=[],
            identity_markers=identity_markers,
            risk_factors=data.get("risk_factors", []),
            confidence=0.8,
            raw_output=data
        )
    
    def analyze_with_context(
        self,
        text: str,
        context: Dict[str, Any],
        focus_areas: List[str]
    ) -> PsychOutput:
        """
        Analyze with additional context and focus areas.
        
        Args:
            text: Text to analyze
            context: Additional context (history, demographics, etc.)
            focus_areas: Areas to focus on (biases, emotions, etc.)
        """
        # Build enhanced prompt with context
        context_str = json.dumps(context, indent=2) if context else "None provided"
        focus_str = ", ".join(focus_areas) if focus_areas else "all areas"
        
        prompt = f"""Analyze the following text with provided context.

CONTEXT:
{context_str}

FOCUS AREAS: {focus_str}

TEXT:
{text}

Provide detailed psychological analysis focusing on the specified areas.
Include actionable recommendations."""
        
        response = self.provider.complete(
            prompt,
            self.system_prompts["comprehensive"]
        )
        
        return self._parse_response(response, "comprehensive")
    
    def detect_manipulation(self, text: str) -> Dict[str, Any]:
        """
        Detect manipulation tactics in text.
        """
        prompt = f"""Analyze the following text for manipulation tactics:

TEXT:
{text}

Identify:
1. Emotional manipulation
2. Logical fallacies used for manipulation
3. Social influence tactics (Cialdini's principles)
4. Dark psychology patterns
5. Gaslighting indicators

Rate overall manipulation risk (0-1) and provide defenses.

Return JSON format."""
        
        response = self.provider.complete(
            prompt,
            """You are an expert in detecting psychological manipulation,
dark psychology, and unethical influence tactics. Be thorough and precise."""
        )
        
        try:
            start = response.find('{')
            end = response.rfind('}') + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except:
            pass
        
        return {"error": "Could not parse manipulation analysis"}
    
    def generate_psychological_profile(
        self,
        texts: List[str],
        demographics: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive psychological profile from multiple texts.
        """
        combined_text = "\n---\n".join(texts[:10])  # Limit to 10
        
        demographics_str = json.dumps(demographics) if demographics else "Not provided"
        
        prompt = f"""Based on the following text samples, generate a psychological profile.

DEMOGRAPHICS: {demographics_str}

TEXT SAMPLES:
{combined_text}

Generate a comprehensive profile including:
1. Likely cognitive patterns and biases
2. Emotional tendencies
3. Communication style
4. Value system indicators
5. Personality trait estimates (Big Five if possible)
6. Risk factors and strengths

Be nuanced and acknowledge uncertainty."""
        
        response = self.provider.complete(
            prompt,
            """You are an expert psychological profiler. Generate evidence-based
profiles while acknowledging limitations and uncertainty. Avoid stereotyping."""
        )
        
        return {
            "profile": response,
            "sample_count": len(texts),
            "confidence": 0.6,  # Lower for profiling
        }
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train/fine-tune (placeholder for future implementation)."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export configuration."""
        return {
            "type": "llm_psych_analyzer",
            "config": self.config.__dict__,
            "history_length": len(self.analysis_history),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.analysis_history = []


# Import for type hints
from ..core.schemas import IdentityType


def create_llm_analyzer(
    provider_type: str = "mock",
    **kwargs
) -> LLMPsychAnalyzer:
    """
    Factory function to create LLM analyzer.
    
    Args:
        provider_type: Type of provider (mock, openai, anthropic, etc.)
        **kwargs: Additional provider configuration
        
    Returns:
        Configured LLMPsychAnalyzer
    """
    # Try to import from LLM_FRAMEWORK
    try:
        from LLM_FRAMEWORK.core.providers import get_provider
        provider = get_provider(provider_type, **kwargs)
        
        # Wrap in our interface
        class FrameworkProviderWrapper(LLMProviderInterface):
            def __init__(self, fw_provider):
                self.fw_provider = fw_provider
            
            def complete(self, prompt: str, system: Optional[str] = None) -> str:
                return self.fw_provider.generate(prompt, system_prompt=system)
            
            def structured_complete(
                self,
                prompt: str,
                schema: Dict[str, Any],
                system: Optional[str] = None
            ) -> Dict[str, Any]:
                response = self.fw_provider.generate(prompt, system_prompt=system)
                try:
                    return json.loads(response)
                except:
                    return {"raw": response}
        
        return LLMPsychAnalyzer(provider=FrameworkProviderWrapper(provider))
    
    except ImportError:
        # Fall back to mock
        return LLMPsychAnalyzer(provider=MockLLMProvider())
