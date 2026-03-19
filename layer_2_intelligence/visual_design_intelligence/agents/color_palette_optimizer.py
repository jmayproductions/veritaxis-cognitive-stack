"""
Color Palette Optimizer Agent

Era-specific palettes (16-32 colors for games, 6-8 for print)
"""

from typing import List, Dict, Tuple
from ..schemas import ColorPalette, ColorwayCategory, MaterialType


class ColorPaletteOptimizer:
    """AI Agent for optimizing color palettes for era and material"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
    
    def optimize_palette(
        self,
        palette: ColorPalette,
        material: MaterialType,
        era: str = "1990s"
    ) -> ColorPalette:
        """Optimize color palette for material and era constraints"""
        optimized = palette.copy()
        
        # Material-based optimization
        if material == MaterialType.COTTON:
            optimized.max_colors = min(6, optimized.max_colors)
            optimized.saturation_adjustment -= 15  # Softer for cotton
        elif material == MaterialType.POLYBLEND:
            optimized.max_colors = min(8, optimized.max_colors)
            optimized.saturation_adjustment += 10  # Boost for polyblend
        
        # Trim colors to max
        total_colors = len(optimized.primary_colors) + len(optimized.accent_colors)
        if total_colors > optimized.max_colors:
            excess = total_colors - optimized.max_colors
            if excess <= len(optimized.accent_colors):
                optimized.accent_colors = optimized.accent_colors[:-excess]
            else:
                optimized.accent_colors = []
                optimized.primary_colors = optimized.primary_colors[:optimized.max_colors]
        
        # Ensure minimum contrast
        optimized.contrast_ratio = max(0.8, optimized.contrast_ratio)
        
        return optimized
    
    def generate_neon_palette(self, max_colors: int = 8) -> ColorPalette:
        """Generate 1990s neon bright palette"""
        return ColorPalette(
            primary_colors=["#FF00FF", "#00FFFF", "#FF1493", "#32CD32", "#FFFF00"][:max_colors-2],
            accent_colors=["#FFFFFF", "#000000"],
            category=ColorwayCategory.NEON_BRIGHTS,
            max_colors=max_colors,
            saturation_adjustment=20.0,
            contrast_ratio=0.9
        )
    
    def generate_metallic_palette(self, max_colors: int = 8) -> ColorPalette:
        """Generate metallic/jewel tone palette"""
        return ColorPalette(
            primary_colors=["#FFD700", "#800080", "#008B8B", "#0000FF"][:max_colors-2],
            accent_colors=["#C0C0C0", "#CD7F32"],
            category=ColorwayCategory.METALLIC_JEWEL,
            max_colors=max_colors,
            saturation_adjustment=5.0,
            contrast_ratio=0.85
        )
    
    def generate_muted_palette(self, max_colors: int = 6) -> ColorPalette:
        """Generate muted retro palette"""
        return ColorPalette(
            primary_colors=["#4682B4", "#D8A7B1", "#DAA520", "#6B8E23"][:max_colors-2],
            accent_colors=["#F5F5DC", "#8B7355"],
            category=ColorwayCategory.MUTED_RETRO,
            max_colors=max_colors,
            saturation_adjustment=-10.0,
            contrast_ratio=0.75
        )
    
    def calculate_contrast_ratio(self, color1_hex: str, color2_hex: str) -> float:
        """Calculate WCAG contrast ratio between two colors"""
        def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        def relative_luminance(rgb: Tuple[int, int, int]) -> float:
            r, g, b = [x / 255.0 for x in rgb]
            r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
            g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
            b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4
            return 0.2126 * r + 0.7152 * g + 0.0722 * b
        
        lum1 = relative_luminance(hex_to_rgb(color1_hex))
        lum2 = relative_luminance(hex_to_rgb(color2_hex))
        
        lighter = max(lum1, lum2)
        darker = min(lum1, lum2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query color palette knowledge"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="color_palettes")
        return []
