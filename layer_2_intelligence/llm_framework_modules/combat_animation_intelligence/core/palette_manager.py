"""Palette Manager - manages color palettes for pixel art."""

from typing import Dict, List, Any, Optional


class PaletteManager:
    """Manages color palettes for pixel art styles."""
    
    def generate_palette(
        self,
        style: str,
        era: Optional[str] = None
    ) -> Dict[str, List[str]]:
        """
        Generate color palette for style.
        
        Args:
            style: Style identifier
            era: Historical era for era-appropriate colors
            
        Returns:
            Color palette with primary, secondary, accent colors
        """
        # Default palettes by era
        era_palettes = {
            'ancient': {
                'primary': ['#8B4513', '#F4A460'],
                'secondary': ['#2F4F4F', '#696969'],
                'accents': ['#FFD700', '#CD853F']
            },
            'medieval': {
                'primary': ['#4169E1', '#DC143C'],
                'secondary': ['#2F4F4F', '#708090'],
                'accents': ['#FFD700', '#C0C0C0']
            },
            'modern': {
                'primary': ['#000000', '#FFFFFF'],
                'secondary': ['#808080', '#C0C0C0'],
                'accents': ['#FF0000', '#0000FF']
            }
        }
        
        return era_palettes.get(era or 'modern', era_palettes['modern'])
    
    def blend_palettes(
        self,
        palette_a: Dict[str, List[str]],
        palette_b: Dict[str, List[str]],
        ratio: float = 0.5
    ) -> Dict[str, List[str]]:
        """Blend two color palettes."""
        # Take colors from both palettes
        return {
            'primary': palette_a.get('primary', [])[:2] + palette_b.get('primary', [])[:1],
            'secondary': palette_a.get('secondary', [])[:1] + palette_b.get('secondary', [])[:1],
            'accents': palette_a.get('accents', [])[:1] + palette_b.get('accents', [])[:1]
        }
    
    def validate_contrast(
        self,
        palette: Dict[str, List[str]]
    ) -> bool:
        """Validate palette has sufficient contrast for readability."""
        # Simple check: ensure we have both light and dark colors
        all_colors = (
            palette.get('primary', []) +
            palette.get('secondary', []) +
            palette.get('accents', [])
        )
        
        if not all_colors:
            return False
        
        # Check for variety (very simple heuristic)
        has_light = any('#F' in c or '#E' in c or '#D' in c for c in all_colors)
        has_dark = any('#0' in c or '#1' in c or '#2' in c for c in all_colors)
        
        return has_light and has_dark
    
    def export_palette(
        self,
        palette: Dict[str, List[str]],
        format: str = "hex"
    ) -> List[str]:
        """Export palette in specified format."""
        all_colors = []
        for color_list in palette.values():
            all_colors.extend(color_list)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_colors = []
        for color in all_colors:
            if color not in seen:
                seen.add(color)
                unique_colors.append(color)
        
        return unique_colors
