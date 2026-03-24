"""Fighting Style Analyzer - analyzes martial arts styles and motion patterns."""

from typing import Dict, List, Any, Optional


class FightingStyleAnalyzer:
    """Analyzes fighting styles for motion curves, frame timing, and combat patterns."""
    
    def __init__(self, knowledge_base):
        self.kb = knowledge_base
    
    def find_similar_styles(self, concept: str, limit: int = 5) -> List[str]:
        """Find similar fighting styles based on concept description."""
        results = self.kb.query(concept, limit=limit)
        
        similar = []
        for result in results.get('results', []):
            if result['type'] == 'fighting_style':
                similar.append(result['id'])
        
        return similar
    
    def analyze_style(self, style_id: str) -> Dict[str, Any]:
        """Analyze complete fighting style."""
        style = self.kb.get_fighting_style(style_id)
        if not style:
            return {}
        
        return {
            'style_id': style_id,
            'motion_curve': style.get('silhouette', {}).get('motion_curve', 'unknown'),
            'stance': style.get('silhouette', {}).get('stance', 'unknown'),
            'mood': style.get('mood', []),
            'motion_rules': style.get('motion_rules', {}),
            'hit_design': style.get('hit_design', {}),
            'tags': style.get('tags', [])
        }
    
    def get_combo_potential(self, style_id: str) -> float:
        """Calculate combo potential score (0-1)."""
        style = self.kb.get_fighting_style(style_id)
        if not style:
            return 0.0
        
        # Analyze motion rules for combo-friendliness
        motion = style.get('motion_rules', {})
        recovery = motion.get('recovery', '')
        
        # Quick recovery = better combos
        if 'quick' in recovery.lower() or 'fast' in recovery.lower():
            return 0.8
        elif 'slow' in recovery.lower():
            return 0.3
        
        return 0.5  # Default balanced
