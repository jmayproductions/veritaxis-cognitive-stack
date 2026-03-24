"""Hitbox Calculator - generates collision detection data."""

from typing import Dict, List, Any, Optional


class HitboxCalculator:
    """Generates hitbox/hurtbox collision data for combat systems."""
    
    def calculate_hitboxes(
        self,
        animation: Dict[str, Any],
        properties: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Calculate hitbox data per frame."""
        properties = properties or {}
        frame_count = animation.get('frame_count', 10)
        impact_frames = animation.get('impact_frames', 2)
        anticipation = animation.get('anticipation_frames', 2)
        
        hitboxes = []
        
        for frame in range(frame_count):
            # Hitbox only active during impact frames
            is_active = anticipation <= frame < (anticipation + impact_frames)
            
            reach = properties.get('reach', 'medium')
            reach_values = {'short': 30, 'medium': 50, 'long': 70}
            reach_px = reach_values.get(reach, 50)
            
            hitbox_data = {
                'frame': frame,
                'hitbox_active': is_active,
                'hitbox_x': 40 if is_active else 0,
                'hitbox_y': 20,
                'hitbox_width': reach_px if is_active else 0,
                'hitbox_height': 40,
                'hurtbox_x': 10,
                'hurtbox_y': 10,
                'hurtbox_width': 30,
                'hurtbox_height': 60,
                'priority': 1 if is_active else 0
            }
            
            hitboxes.append(hitbox_data)
        
        return hitboxes
