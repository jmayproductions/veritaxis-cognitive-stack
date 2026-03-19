"""
Texture Treatment Agent

Halftones, VHS glitches, chrome effects, vintage distressing
"""

from typing import List, Dict
import random
from ..schemas import TextureTreatment, TextureType, EmotionalTone, DropSeries


class TextureTreatmentAgent:
    """AI Agent for vintage texture application"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
    
    def create_analog_textures(
        self,
        emotional_tone: EmotionalTone = EmotionalTone.NOSTALGIA
    ) -> List[TextureTreatment]:
        """Create analog textures (halftone, cracked ink, photocopy)"""
        textures = []
        
        # Halftone dots (60% for Legends Series)
        textures.append(TextureTreatment(
            texture_type=TextureType.HALFTONE,
            opacity=0.25 if emotional_tone == EmotionalTone.NOSTALGIA else 0.15,
            blend_mode="multiply",
            coverage=0.6,
            tint_color="#D8A7B1"  # Dusty rose tint
        ))
        
        # Cracked ink (30%)
        textures.append(TextureTreatment(
            texture_type=TextureType.CRACKED_INK,
            opacity=0.2,
            blend_mode="overlay",
            coverage=0.4,
            tint_color=None
        ))
        
        return textures
    
    def create_digital_textures(
        self,
        emotional_tone: EmotionalTone = EmotionalTone.INTENSITY
    ) -> List[TextureTreatment]:
        """Create digital textures (VHS glitch, chrome, pixelated)"""
        textures = []
        
        # VHS glitch (50% for Street Remix)
        textures.append(TextureTreatment(
            texture_type=TextureType.VHS_GLITCH,
            opacity=0.3 if emotional_tone == EmotionalTone.INTENSITY else 0.2,
            blend_mode="overlay",
            coverage=0.5,
            tint_color="#00FFFF"  # Cyan tint
        ))
        
        # Chrome effect (20%)
        textures.append(TextureTreatment(
            texture_type=TextureType.CHROME_EFFECT,
            opacity=0.25,
            blend_mode="screen",
            coverage=0.3,
            tint_color="#C0C0C0"  # Silver chrome
        ))
        
        return textures
    
    def create_textures_for_drop(
        self,
        drop_series: DropSeries,
        emotional_tone: EmotionalTone
    ) -> List[TextureTreatment]:
        """Create textures optimized for drop series"""
        if drop_series == DropSeries.LEGENDS_SERIES or emotional_tone == EmotionalTone.NOSTALGIA:
            return self.create_analog_textures(emotional_tone)
        elif drop_series == DropSeries.STREET_REMIX or emotional_tone == EmotionalTone.INTENSITY:
            return self.create_digital_textures(emotional_tone)
        else:
            # Mixed approach
            analog = self.create_analog_textures(emotional_tone)[:1]
            digital = self.create_digital_textures(emotional_tone)[:1]
            return analog + digital
    
    def adjust_texture_opacity(
        self,
        texture: TextureTreatment,
        canvas_coverage: float
    ) -> TextureTreatment:
        """Adjust opacity based on canvas density"""
        adjusted = texture.copy()
        
        if canvas_coverage > 0.7:
            adjusted.opacity *= 0.7  # Reduce if crowded
        elif canvas_coverage < 0.3:
            adjusted.opacity *= 1.2  # Increase if sparse
        
        adjusted.opacity = max(0.1, min(0.5, adjusted.opacity))
        return adjusted
    
    def create_game_texture(
        self,
        rendering_mode: str = "flat_shading"
    ) -> List[TextureTreatment]:
        """Create textures for retro game art"""
        if rendering_mode == "flat_shading":
            # 16-bit aesthetic
            return [TextureTreatment(
                texture_type=TextureType.PHOTOCOPY_NOISE,
                opacity=0.1,
                blend_mode="overlay",
                coverage=1.0,
                tint_color=None
            )]
        else:
            # Smooth fantasy art
            return []
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query texture knowledge"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="textures")
        return []
