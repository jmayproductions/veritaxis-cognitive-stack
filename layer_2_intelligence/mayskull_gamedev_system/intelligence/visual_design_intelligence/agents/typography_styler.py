"""
Typography Styler Agent

Era-appropriate text design (90s bold, game cover angular)
"""

from typing import List, Dict, Optional
import random
from ..schemas import TypographyConfig, TypographyStyle, DropSeries, GameArtStyle


class TypographyStylerAgent:
    """AI Agent for 1990s typography styling"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
        self.font_library = self._initialize_font_library()
    
    def _initialize_font_library(self) -> Dict[TypographyStyle, List[str]]:
        """1990s font library"""
        return {
            TypographyStyle.BOLD_SANS: [
                "Impact", "Eurostile Extended", "Helvetica Black", "Arial Black"
            ],
            TypographyStyle.GRAFFITI_SCRIPT: [
                "Throwup Graffiti", "Wildstyle", "Bubble Letters", "Tag Script"
            ],
            TypographyStyle.ANGULAR_BLOCKY: [
                "Bold Angular Condensed", "Futuristic Block", "Geometric Sans", "Techno Bold"
            ],
            TypographyStyle.CHROME_3D: [
                "Chrome Bold", "3D Extrusion", "Metallic Sans", "Beveled Bold"
            ]
        }
    
    def create_apparel_typography(
        self,
        text: str,
        drop_series: DropSeries,
        cultural_callback: Optional[str] = None
    ) -> TypographyConfig:
        """Create typography for apparel design"""
        if cultural_callback == "Space Jam":
            style = TypographyStyle.BOLD_SANS
            font = "Eurostile Extended"
            chrome = True
        elif drop_series == DropSeries.LEGENDS_SERIES:
            style = TypographyStyle.BOLD_SANS
            font = "Impact"
            chrome = False
        else:
            style = TypographyStyle.GRAFFITI_SCRIPT
            font = random.choice(self.font_library[style])
            chrome = False
        
        return TypographyConfig(
            style=style,
            font_name=font,
            size_range=(48, 96),
            drop_shadow={"offset": 5, "blur": 2} if not chrome else None,
            chrome_effect=chrome,
            outline_width=3.0,
            rotation_angle=random.uniform(-5, 5)
        )
    
    def create_game_typography(
        self,
        title: str,
        art_style: GameArtStyle
    ) -> TypographyConfig:
        """Create typography for game cover"""
        style_mapping = {
            GameArtStyle.SUPER_FAMICOM: TypographyStyle.ANGULAR_BLOCKY,
            GameArtStyle.EVANGELION_MECHA: TypographyStyle.ANGULAR_BLOCKY,
            GameArtStyle.BORIS_VALLEJO: TypographyStyle.CHROME_3D,
            GameArtStyle.COCONUTS_STYLE: TypographyStyle.BOLD_SANS
        }
        
        style = style_mapping.get(art_style, TypographyStyle.BOLD_SANS)
        font = random.choice(self.font_library[style])
        
        return TypographyConfig(
            style=style,
            font_name=font,
            size_range=(64, 128),
            drop_shadow={"offset": 3, "blur": 1} if style != TypographyStyle.CHROME_3D else None,
            chrome_effect=style == TypographyStyle.CHROME_3D,
            outline_width=2.0,
            rotation_angle=0.0
        )
    
    def apply_effects(
        self,
        config: TypographyConfig,
        effects: List[str]
    ) -> TypographyConfig:
        """Apply additional effects to typography"""
        updated = config.copy()
        
        if "drop_shadow" in effects:
            updated.drop_shadow = {"offset": 5, "blur": 3}
        if "chrome" in effects:
            updated.chrome_effect = True
        if "outline" in effects:
            updated.outline_width = 4.0
        if "warped" in effects:
            updated.rotation_angle = random.uniform(-15, 15)
        
        return updated
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query typography knowledge"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="typography")
        return []
