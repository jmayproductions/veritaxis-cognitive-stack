"""Hardware Spec Analyzer Agent."""

from typing import Dict, Any, List, Optional
from ..core.knowledge_base import GameDesignKnowledgeBase


class HardwareSpecAnalyzer:
    """Analyzes hardware specifications and provides optimization tips."""
    
    def __init__(self, knowledge_base: GameDesignKnowledgeBase):
        self.kb = knowledge_base
    
    def get_console_specs(self, console_id: str) -> Optional[Dict[str, Any]]:
        """Get complete hardware specifications for a console."""
        return self.kb.get_console_spec(console_id)
    
    def compare_consoles(self, console_ids: List[str]) -> Dict[str, Any]:
        """Compare hardware specs across multiple consoles."""
        comparisons = {}
        for console_id in console_ids:
            spec = self.kb.get_console_spec(console_id)
            if spec:
                comparisons[console_id] = {
                    'era': spec.get('era'),
                    'colors': spec.get('colors_supported'),
                    'resolution': spec.get('resolution')
                }
        
        return {'consoles': comparisons}
    
    def get_optimization_tips(self, console: str, game_type: str) -> List[str]:
        """Get optimization tips for console and game type."""
        spec = self.kb.get_console_spec(console)
        if not spec:
            return []
        
        tips = [
            f"Target {spec.get('resolution', 'unknown')} resolution",
            f"Limit to {spec.get('simultaneous_colors', 'unknown')} on-screen colors",
            "Use hardware scrolling where available",
            "Leverage sprite multiplexing for more objects"
        ]
        
        return tips
    
    def analyze_platform(self, console: str, game_type: str, target_performance: str, asset_budget: str) -> Dict[str, Any]:
        """Complete platform analysis."""
        spec = self.kb.get_console_spec(console)
        return {
            'console': console,
            'specs': spec,
            'recommendations': self.get_optimization_tips(console, game_type)
        }
