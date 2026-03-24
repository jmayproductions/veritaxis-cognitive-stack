"""
Tone Engine - Manages narrative tone presets and style application

Five core tones:
- journalist: Observational realism with grit
- investigator: Cold-read examination 
- spook: Intelligence officer perspective
- diplomat: Emotional intelligence
- authentic: Unfiltered earned truth
"""

from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass


class TonePreset(Enum):
    """Available narrative tone presets"""
    JOURNALIST = "journalist"
    INVESTIGATOR = "investigator"
    SPOOK = "spook"
    DIPLOMAT = "diplomat"
    AUTHENTIC = "authentic"


@dataclass
class ToneProfile:
    """Complete tone configuration"""
    key: str
    title: str
    icon: str
    description: str
    style_rules: List[str]
    example_lines: List[str]
    voice_markers: Dict[str, str]


class ToneEngine:
    """
    Manages tone presets and applies stylistic transformations to memoir narratives
    """
    
    TONE_PROFILES: Dict[TonePreset, ToneProfile] = {
        TonePreset.JOURNALIST: ToneProfile(
            key="journalist",
            title="📰 Journalist Mode",
            icon="📰",
            description="Observational realism with grit; the memoir as reportage.",
            style_rules=[
                "Anchor scenes in verifiable detail (time, weather, sound)",
                "Keep sentences clean and confident",
                "Let emotion emerge through precision, not sentiment",
                "Use sensory facts as narrative anchors",
                "Blend objectivity with internal monologue"
            ],
            example_lines=[
                "Portland, 2017. The rain wrote its own captions across the job site.",
                "The rebar gleamed like punctuation. Someone yelled about lunch, someone else about safety.",
                "I just watched the story build itself, one weld at a time."
            ],
            voice_markers={
                "sentence_style": "lean and confident",
                "detail_focus": "time, place, sensory anchors",
                "emotional_strategy": "precision over sentiment",
                "pacing": "steady reportage rhythm"
            }
        ),
        
        TonePreset.INVESTIGATOR: ToneProfile(
            key="investigator",
            title="🕵️ Investigator Mode",
            icon="🕵️",
            description="Examine memories like a cold case; everything's evidence.",
            style_rules=[
                "Treat events as evidence and clues",
                "Build tension through pacing and withheld detail",
                "Use repetition for emphasis (e.g., 'Same truck. Same lie. Same week.')",
                "Close with a reveal or realization",
                "Frame dialogue and memory fragments as case evidence"
            ],
            example_lines=[
                "I kept replaying that night — the missing tool, the wrong number, the silence after.",
                "None of it added up, but guilt doesn't need math.",
                "It only needs time to sit and rot into certainty."
            ],
            voice_markers={
                "sentence_style": "evidence-based, analytical",
                "detail_focus": "contradictions, patterns, clues",
                "emotional_strategy": "tension through omission",
                "pacing": "investigation rhythm with reveals"
            }
        ),
        
        TonePreset.SPOOK: ToneProfile(
            key="spook",
            title="🕶 Spook Mode",
            icon="🕶",
            description="Intelligence officer perspective; truth lives between the lines.",
            style_rules=[
                "Use coded language and double meanings",
                "Keep tone calm, almost detached — the calm before paranoia",
                "Mix geopolitics with personal metaphors",
                "Let silence and omission do work",
                "Use implication over exposition"
            ],
            example_lines=[
                "Officially, I was just another contractor. Unofficially, I was watching for patterns — the kind that make history stutter.",
                "When the lights flickered twice, I knew the message had landed.",
                "Some truths aren't whispered. They hum in the wires."
            ],
            voice_markers={
                "sentence_style": "coded, understated",
                "detail_focus": "patterns, signals, implications",
                "emotional_strategy": "detached awareness",
                "pacing": "measured, intelligence briefing"
            }
        ),
        
        TonePreset.DIPLOMAT: ToneProfile(
            key="diplomat",
            title="🤝 Diplomat Mode",
            icon="🤝",
            description="Grace under fire; emotional intelligence as soft power.",
            style_rules=[
                "Speak in layered politeness masking sharp insight",
                "Use rhythm like negotiation: concede, then cut",
                "Favor elegant understatement over bluntness",
                "End scenes with a moral that lands quietly",
                "Alternate concession and insight"
            ],
            example_lines=[
                "We shook hands like two men agreeing not to lie too loudly.",
                "Every smile was a chess move, every pause a paragraph.",
                "Peace, for the moment, was the polite thing to do."
            ],
            voice_markers={
                "sentence_style": "elegant, understated",
                "detail_focus": "social dynamics, power moves",
                "emotional_strategy": "restraint and implication",
                "pacing": "negotiation rhythm"
            }
        ),
        
        TonePreset.AUTHENTIC: ToneProfile(
            key="authentic",
            title="⚔️ Authentic Mode",
            icon="⚔️",
            description="The unfiltered ethos — blunt, earned, self-possessed truth.",
            style_rules=[
                "Speak like you've earned the mic",
                "Humor is dry, not mean",
                "Call things as they are but never punch down",
                "Blend stoicism, empathy, and swagger",
                "End with a truth that stands on its own",
                "Use dry humor and humility"
            ],
            example_lines=[
                "Nobody teaches you how to keep showing up when the dream sours.",
                "You just do it.",
                "Because quitting doesn't pay rent and self-pity's a lousy side hustle."
            ],
            voice_markers={
                "sentence_style": "plain, earned",
                "detail_focus": "lived truth, hard-won wisdom",
                "emotional_strategy": "blunt honesty without performance",
                "pacing": "direct, no filler"
            }
        )
    }
    
    def __init__(self):
        self.current_tone: Optional[TonePreset] = None
    
    def set_tone(self, tone: TonePreset) -> None:
        """Set the active narrative tone"""
        if tone not in TonePreset:
            raise ValueError(f"Invalid tone: {tone}")
        self.current_tone = tone
    
    def get_tone_profile(self, tone: Optional[TonePreset] = None) -> ToneProfile:
        """Get the complete profile for a tone preset"""
        target_tone = tone or self.current_tone
        if target_tone is None:
            raise ValueError("No tone currently set")
        return self.TONE_PROFILES[target_tone]
    
    def get_style_rules(self, tone: Optional[TonePreset] = None) -> List[str]:
        """Get style rules for the current or specified tone"""
        profile = self.get_tone_profile(tone)
        return profile.style_rules
    
    def get_voice_markers(self, tone: Optional[TonePreset] = None) -> Dict[str, str]:
        """Get voice markers for narrative generation"""
        profile = self.get_tone_profile(tone)
        return profile.voice_markers
    
    def generate_tone_prompt(self, tone: Optional[TonePreset] = None) -> str:
        """Generate LLM prompt for tone application"""
        profile = self.get_tone_profile(tone)
        
        prompt = f"""You are writing in {profile.title} style.

Description: {profile.description}

Style Rules:
"""
        for i, rule in enumerate(profile.style_rules, 1):
            prompt += f"{i}. {rule}\n"
        
        prompt += f"\nVoice Markers:\n"
        for key, value in profile.voice_markers.items():
            prompt += f"- {key.replace('_', ' ').title()}: {value}\n"
        
        prompt += f"\nExample Lines:\n"
        for example in profile.example_lines:
            prompt += f'"{example}"\n'
        
        return prompt
    
    def list_tones(self) -> List[Dict[str, str]]:
        """List all available tones with descriptions"""
        return [
            {
                "key": profile.key,
                "title": profile.title,
                "icon": profile.icon,
                "description": profile.description
            }
            for profile in self.TONE_PROFILES.values()
        ]
    
    def validate_tone_application(self, text: str, tone: Optional[TonePreset] = None) -> Dict[str, any]:
        """
        Validate if text matches tone characteristics
        Returns scoring of tone adherence
        """
        profile = self.get_tone_profile(tone)
        
        # Simple heuristics - can be expanded with NLP
        results = {
            "tone": profile.key,
            "text_length": len(text),
            "sentence_count": text.count('.') + text.count('!') + text.count('?'),
            "avg_sentence_length": 0,
            "validation_passed": True,
            "suggestions": []
        }
        
        if results["sentence_count"] > 0:
            results["avg_sentence_length"] = results["text_length"] / results["sentence_count"]
        
        # Tone-specific validation
        if tone == TonePreset.JOURNALIST:
            if results["avg_sentence_length"] > 100:
                results["suggestions"].append("Consider shorter, cleaner sentences for journalist mode")
        
        elif tone == TonePreset.INVESTIGATOR:
            if "..." not in text and text.count(',') < 2:
                results["suggestions"].append("Consider adding more tension through pacing")
        
        elif tone == TonePreset.SPOOK:
            if len(text) < 100:
                results["suggestions"].append("Spook mode benefits from measured, deliberate pacing")
        
        return results
