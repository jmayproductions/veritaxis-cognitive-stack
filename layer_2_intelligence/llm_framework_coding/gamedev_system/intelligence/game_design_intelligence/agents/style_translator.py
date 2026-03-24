"""Visual Style Translator Agent."""

from typing import Dict, Any
from ..core.knowledge_base import GameDesignKnowledgeBase


class VisualStyleTranslator:
    """Translates concepts to era-appropriate visual styles."""
    
    def __init__(self, knowledge_base: GameDesignKnowledgeBase):
        self.kb = knowledge_base
    
    def translate_to_retro_style(self, concept: str, console: str) -> Dict[str, Any]:
        """Translate modern concept to retro style."""
        spec = self.kb.get_console_spec(console)
        return {
            'console': console,
            'palette': spec.get('palette', {}) if spec else {},
            'style': spec.get('mood', []) if spec else []
        }
    
    def translate(self, concept: str, target_console: str, color_depth: str, aesthetic_references: list) -> 'StyleGuide':
        """Comprehensive style translation."""
        return StyleGuide(self.kb, target_console)


class StyleGuide:
    """Style guide wrapper."""
    def __init__(self, kb, console):
        self.kb = kb
        self.console = console
    
    def generate_palette(self) -> Dict[str, list]:
        """Generate color palette."""
        spec = self.kb.get_console_spec(self.console)
        return spec.get('palette', {}) if spec else {'primary': [], 'secondary': [], 'accents': []}
