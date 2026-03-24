"""Style Blender - creates hybrid fighting styles."""

from typing import Dict, List, Any, Optional


class StyleBlender:
    """Creates hybrid fighting styles by blending existing styles."""
    
    def __init__(self, knowledge_base):
        self.kb = knowledge_base
    
    def blend_styles(
        self,
        style_a: str,
        style_b: str,
        ratio: float = 0.5
    ) -> Dict[str, Any]:
        """Blend two fighting styles."""
        data_a = self.kb.get_fighting_style(style_a)
        data_b = self.kb.get_fighting_style(style_b)
        
        if not data_a or not data_b:
            return {}
        
        # Blend name
        name = f"{style_a}_{int(ratio*100)}_{style_b}_{int((1-ratio)*100)}"
        
        # Blend palette
        palette_a = data_a.get('palette', {})
        palette_b = data_b.get('palette', {})
        blended_palette = self._blend_palette(palette_a, palette_b, ratio)
        
        # Blend moves
        moves_a = data_a.get('move_set', [])
        moves_b = data_b.get('move_set', [])
        
        # Take moves from both styles based on ratio
        count_a = int(len(moves_a) * ratio) if moves_a else 0
        count_b = int(len(moves_b) * (1 - ratio)) if moves_b else 0
        
        hybrid_moves = (moves_a[:count_a] if moves_a else []) + (moves_b[:count_b] if moves_b else [])
        
        return {
            'name': name,
            'style_a': style_a,
            'style_b': style_b,
            'ratio': ratio,
            'blended_palette': blended_palette,
            'hybrid_moves': hybrid_moves,
            'stance': self._blend_text(
                data_a.get('silhouette', {}).get('stance', ''),
                data_b.get('silhouette', {}).get('stance', ''),
                ratio
            ),
            'signature_moves': [m.get('name', '') for m in hybrid_moves[:3]]
        }
    
    def _blend_palette(
        self,
        palette_a: Dict[str, Any],
        palette_b: Dict[str, Any],
        ratio: float
    ) -> Dict[str, Any]:
        """Blend color palettes."""
        # Simple approach: take colors from both
        return {
            'primary': (palette_a.get('primary', [])[:2] + palette_b.get('primary', [])[:1]),
            'secondary': (palette_a.get('secondary', [])[:1] + palette_b.get('secondary', [])[:1]),
            'accents': palette_a.get('accents', [])[:1] + palette_b.get('accents', [])[:1]
        }
    
    def _blend_text(self, text_a: str, text_b: str, ratio: float) -> str:
        """Blend text descriptions."""
        if ratio >= 0.7:
            return text_a
        elif ratio <= 0.3:
            return text_b
        else:
            return f"{text_a} with elements of {text_b}"
