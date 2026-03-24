"""Animation Sequencer - generates frame-perfect animation sequences."""

from typing import Dict, List, Any, Optional


class AnimationSequencer:
    """Generates pixel-perfect animation sequences with precise frame timing."""
    
    def __init__(self, knowledge_base):
        self.kb = knowledge_base
    
    def generate_animation(
        self,
        style: str,
        move: str,
        fps: int = 60
    ) -> Dict[str, Any]:
        """Generate animation sequence for a move."""
        style_data = self.kb.get_fighting_style(style)
        if not style_data:
            return {}
        
        # Find move in moveset
        move_data = self.kb.get_move_by_name(style, move)
        if not move_data:
            # Generate generic animation based on style
            return self._generate_generic(style_data, move, fps)
        
        return {
            'style': style,
            'move': move,
            'fps': fps,
            'frame_count': move_data.get('frames', 10),
            'anticipation_frames': move_data.get('anticipation', 2),
            'impact_frames': move_data.get('impact', 2),
            'recovery_frames': move_data.get('recovery', 3),
            'total_duration_ms': (move_data.get('frames', 10) / fps) * 1000,
            'notes': move_data.get('notes', '')
        }
    
    def _generate_generic(
        self,
        style_data: Dict[str, Any],
        move: str,
        fps: int
    ) -> Dict[str, Any]:
        """Generate generic animation when specific move not found."""
        motion_rules = style_data.get('motion_rules', {})
        attack_rule = motion_rules.get('attack', '6–10 frames')
        
        # Parse frame count from rule
        import re
        frames_match = re.search(r'(\d+)', attack_rule)
        total_frames = int(frames_match.group(1)) if frames_match else 8
        
        return {
            'style': style_data.get('style_id', 'unknown'),
            'move': move,
            'fps': fps,
            'frame_count': total_frames,
            'anticipation_frames': max(1, total_frames // 4),
            'impact_frames': max(1, total_frames // 4),
            'recovery_frames': max(1, total_frames // 2),
            'total_duration_ms': (total_frames / fps) * 1000,
            'generated': True
        }
