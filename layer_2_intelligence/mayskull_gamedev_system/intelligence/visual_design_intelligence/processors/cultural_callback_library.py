"""
Cultural Callback Library for Visual Design Intelligence

Manages 1990s pop culture references: Space Jam, Dream Team, Showtime, etc.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class CulturalCallback:
    """Cultural reference with visual elements"""
    name: str
    era: str
    description: str
    visual_elements: List[str]
    color_palette: List[str]
    typography_style: str
    icon_elements: List[str]
    weighting: float = 1.0


class CulturalCallbackLibrary:
    """Library of 1990s cultural callbacks and meme references"""
    
    def __init__(self):
        self.callbacks = self._initialize_callbacks()
    
    def _initialize_callbacks(self) -> Dict[str, CulturalCallback]:
        """Initialize library with 1990s cultural references"""
        return {
            "Space Jam": CulturalCallback(
                name="Space Jam",
                era="1996",
                description="Looney Tunes meet NBA in cosmic basketball battle",
                visual_elements=[
                    "Tune Squad logo",
                    "Monstars silhouettes",
                    "Basketball court in space",
                    "Cartoon/athlete mashup",
                    "Stars and cosmic rays"
                ],
                color_palette=["#FF6B35", "#004E98", "#FFD700", "#FFFFFF", "#000000"],
                typography_style="Eurostile Extended Bold",
                icon_elements=["basketball", "looney_tunes_circle", "stars", "portal"],
                weighting=0.5  # 50% in meme remixing
            ),
            
            "Olympic Dream Team": CulturalCallback(
                name="Olympic Dream Team",
                era="1992",
                description="USA Basketball's legendary Olympic gold medal team",
                visual_elements=[
                    "USA flag pattern",
                    "Gold medal graphics",
                    "Olympic rings",
                    "Patriotic stars",
                    "Barcelona '92 references"
                ],
                color_palette=["#FFD700", "#B22234", "#FFFFFF", "#3C3B6E", "#C0C0C0"],
                typography_style="Impact Bold",
                icon_elements=["medal", "flag", "olympic_rings", "torch"],
                weighting=0.3  # 30% in meme remixing
            ),
            
            "Showtime Lakers": CulturalCallback(
                name="Showtime Lakers",
                era="1980s-1990s",
                description="Magic Johnson's fast-paced, entertaining Lakers dynasty",
                visual_elements=[
                    "Hollywood sign",
                    "Palm tree silhouettes",
                    "Forum arena spotlight",
                    "Fast break motion lines",
                    "Purple and gold dominance"
                ],
                color_palette=["#552583", "#FDB927", "#000000", "#FF6B6B", "#FFFFFF"],
                typography_style="Graffiti Throwup Script",
                icon_elements=["palm_tree", "hollywood_sign", "spotlight", "basketball_court"],
                weighting=0.2  # 20% in meme remixing
            ),
            
            "Fresh Prince": CulturalCallback(
                name="Fresh Prince of Bel-Air",
                era="1990-1996",
                description="90s hip-hop fashion and sitcom aesthetic",
                visual_elements=[
                    "Graffiti-style text",
                    "Bold geometric patterns",
                    "Neon color blocks",
                    "Urban street vibes",
                    "90s streetwear styling"
                ],
                color_palette=["#FF00FF", "#00FFFF", "#FFFF00", "#FF6B35", "#000000"],
                typography_style="Graffiti Bubble Letters",
                icon_elements=["boombox", "basketball", "snapback", "high_tops"],
                weighting=0.15
            ),
            
            "NBA Jam": CulturalCallback(
                name="NBA Jam",
                era="1993",
                description="Arcade basketball with exaggerated gameplay",
                visual_elements=[
                    "Fire trails",
                    "Explosive dunks",
                    "Pixelated flames",
                    "Neon court lines",
                    "8-bit style text"
                ],
                color_palette=["#FF4500", "#FFD700", "#FF1493", "#00FF00", "#000000"],
                typography_style="Pixelated Bold Sans",
                icon_elements=["flame", "basketball_on_fire", "explosion", "boom_text"],
                weighting=0.15
            ),
            
            "MTV Style": CulturalCallback(
                name="MTV 90s Graphics",
                era="1990s",
                description="MTV's bold, experimental graphic design",
                visual_elements=[
                    "Zigzag patterns",
                    "Paint splatters",
                    "Warped typography",
                    "Asymmetric layouts",
                    "High contrast color blocks"
                ],
                color_palette=["#FF00FF", "#00FFFF", "#FFFF00", "#000000", "#FFFFFF"],
                typography_style="Distorted Sans Serif",
                icon_elements=["zigzag", "splatter", "tv_static", "music_note"],
                weighting=0.1
            ),
            
            "Street Fighter II": CulturalCallback(
                name="Street Fighter II",
                era="1991-1994",
                description="Fighting game aesthetic and energy",
                visual_elements=[
                    "Motion blur trails",
                    "Impact bursts",
                    "Health bar graphics",
                    "Character select grid",
                    "Pixel art styling"
                ],
                color_palette=["#FF0000", "#FFD700", "#0066FF", "#00FF00", "#FFFFFF"],
                typography_style="Bold Angular Condensed",
                icon_elements=["hadouken", "star_burst", "health_bar", "ko_text"],
                weighting=0.1
            ),
            
            "Grunge Aesthetic": CulturalCallback(
                name="90s Grunge",
                era="1990-1995",
                description="Raw, distressed, anti-polished design",
                visual_elements=[
                    "Torn paper edges",
                    "Photocopy distortion",
                    "Ink splatters",
                    "Cracked textures",
                    "Handwritten scrawl"
                ],
                color_palette=["#2F4F4F", "#8B4513", "#696969", "#A9A9A9", "#000000"],
                typography_style="Distressed Handwritten",
                icon_elements=["tear", "stain", "crack", "scribble"],
                weighting=0.05
            ),
            
            "Neon Tech": CulturalCallback(
                name="90s Neon Tech",
                era="1990s",
                description="Early digital aesthetic with neon accents",
                visual_elements=[
                    "Grid lines",
                    "Wireframe graphics",
                    "Neon glows",
                    "Digital noise",
                    "Futuristic fonts"
                ],
                color_palette=["#00FFFF", "#FF00FF", "#00FF00", "#0000FF", "#000000"],
                typography_style="Futuristic Sans Serif",
                icon_elements=["grid", "circuit", "laser", "digital_wave"],
                weighting=0.05
            )
        }
    
    def get_callback(self, name: str) -> Optional[CulturalCallback]:
        """Get specific cultural callback by name"""
        return self.callbacks.get(name)
    
    def get_all_callbacks(self) -> List[CulturalCallback]:
        """Get all available callbacks"""
        return list(self.callbacks.values())
    
    def get_callbacks_by_era(self, era: str) -> List[CulturalCallback]:
        """Filter callbacks by era"""
        return [cb for cb in self.callbacks.values() if era in cb.era]
    
    def get_weighted_selection(self, count: int = 1) -> List[CulturalCallback]:
        """
        Get weighted random selection of callbacks
        Higher weighting = more likely to be selected
        """
        import random
        
        callbacks_list = list(self.callbacks.values())
        weights = [cb.weighting for cb in callbacks_list]
        
        selected = random.choices(
            callbacks_list,
            weights=weights,
            k=min(count, len(callbacks_list))
        )
        
        return selected
    
    def merge_callback_elements(
        self,
        callback_names: List[str]
    ) -> Dict[str, List[str]]:
        """
        Merge visual elements from multiple callbacks
        Returns combined elements for composite designs
        """
        merged = {
            "visual_elements": [],
            "color_palette": [],
            "icon_elements": []
        }
        
        for name in callback_names:
            callback = self.get_callback(name)
            if callback:
                merged["visual_elements"].extend(callback.visual_elements)
                merged["color_palette"].extend(callback.color_palette)
                merged["icon_elements"].extend(callback.icon_elements)
        
        # Remove duplicates while preserving order
        merged["visual_elements"] = list(dict.fromkeys(merged["visual_elements"]))
        merged["color_palette"] = list(dict.fromkeys(merged["color_palette"]))
        merged["icon_elements"] = list(dict.fromkeys(merged["icon_elements"]))
        
        return merged
    
    def get_typography_for_callback(self, callback_name: str) -> str:
        """Get recommended typography style for callback"""
        callback = self.get_callback(callback_name)
        return callback.typography_style if callback else "Bold Sans Serif"
    
    def get_color_palette_for_callback(self, callback_name: str) -> List[str]:
        """Get color palette for specific callback"""
        callback = self.get_callback(callback_name)
        return callback.color_palette if callback else ["#000000", "#FFFFFF"]
