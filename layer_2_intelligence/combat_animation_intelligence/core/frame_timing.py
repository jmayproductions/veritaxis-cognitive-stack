"""Frame Timing Engine - calculates animation timing with industry principles."""

from typing import Dict, List, Any, Optional
import math


class FrameTimingEngine:
    """Calculates animation timing with 12 principles of animation."""
    
    def calculate_timing(
        self,
        total_frames: int,
        move_type: str = "normal"
    ) -> Dict[str, int]:
        """
        Calculate frame distribution for animation.
        
        Args:
            total_frames: Total frame count
            move_type: Type of move (normal, special, super)
            
        Returns:
            Frame timing breakdown
        """
        # Timing ratios based on move type
        ratios = {
            'normal': {'anticipation': 0.2, 'active': 0.3, 'recovery': 0.5},
            'special': {'anticipation': 0.25, 'active': 0.35, 'recovery': 0.4},
            'super': {'anticipation': 0.3, 'active': 0.4, 'recovery': 0.3}
        }
        
        ratio = ratios.get(move_type, ratios['normal'])
        
        return {
            'total_frames': total_frames,
            'anticipation_frames': max(1, int(total_frames * ratio['anticipation'])),
            'active_frames': max(1, int(total_frames * ratio['active'])),
            'recovery_frames': max(1, int(total_frames * ratio['recovery'])),
            'hit_pause_frames': self._calculate_hit_pause(move_type)
        }
    
    def _calculate_hit_pause(self, move_type: str) -> int:
        """Calculate hit pause duration."""
        pause_values = {
            'normal': 2,
            'special': 4,
            'super': 6
        }
        return pause_values.get(move_type, 2)
    
    def apply_easing(
        self,
        progress: float,
        easing_type: str = "linear"
    ) -> float:
        """
        Apply easing curve to animation progress.
        
        Args:
            progress: Animation progress (0.0 to 1.0)
            easing_type: Type of easing (linear, ease_in, ease_out, ease_in_out)
            
        Returns:
            Eased progress value
        """
        if easing_type == "ease_in":
            return progress ** 2
        elif easing_type == "ease_out":
            return 1 - (1 - progress) ** 2
        elif easing_type == "ease_in_out":
            if progress < 0.5:
                return 2 * progress ** 2
            else:
                return 1 - 2 * (1 - progress) ** 2
        elif easing_type == "bounce":
            if progress < 0.5:
                return 8 * (1 - progress) ** 2
            else:
                return 8 * progress ** 2
        else:  # linear
            return progress
    
    def generate_smear_frames(
        self,
        total_frames: int,
        speed: str = "fast"
    ) -> List[int]:
        """Generate frame numbers where smear frames should appear."""
        if speed == "very_fast":
            # Every other frame during active phase
            return list(range(2, total_frames - 2, 2))
        elif speed == "fast":
            # A few smear frames
            mid = total_frames // 2
            return [mid - 1, mid, mid + 1]
        else:
            return []
