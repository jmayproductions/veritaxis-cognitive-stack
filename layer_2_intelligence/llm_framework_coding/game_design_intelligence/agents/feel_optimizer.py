"""Game Feel Optimizer Agent - Enhanced with Physics."""

from typing import Dict, Any, Optional
from ..core.knowledge_base import GameDesignKnowledgeBase
from ..core.game_schema import GameFeelProfile

# Import physics engine if available
try:
    import sys
    from pathlib import Path
    physics_path = Path(__file__).parent.parent.parent / "physics_math_intelligence"
    if physics_path.exists():
        sys.path.insert(0, str(physics_path.parent))
    from physics_math_intelligence import PhysicsMathEngine
    PHYSICS_AVAILABLE = True
except ImportError:
    PHYSICS_AVAILABLE = False
    PhysicsMathEngine = None


class GameFeelOptimizer:
    """Optimizes responsiveness, juice, and game feel with real physics."""
    
    def __init__(self, knowledge_base: GameDesignKnowledgeBase):
        self.kb = knowledge_base
        
        # Initialize physics engine if available
        if PHYSICS_AVAILABLE:
            self.physics = PhysicsMathEngine(gravity=9.8)
        else:
            self.physics = None
    
    def optimize_core_feel(self, genre: str, platform: str) -> GameFeelProfile:
        """Optimize core game feel for genre and platform."""
        return GameFeelProfile(
            input_latency=50,
            control_smoothness=0.9,
            screen_shake=0.1 if genre != 'puzzle' else 0.0,
            particles=True
        )
    
    def optimize_jump(
        self,
        jump_height: float,
        jump_duration: float,
        coyote_time: float = 0.1,
        jump_buffer: float = 0.15,
        gravity_multiplier: float = 2.5,
        juice: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Optimize jump mechanics with real physics calculations.
        
        Args:
            jump_height: Maximum jump height (units)
            jump_duration: Time in air (seconds)
            coyote_time: Grace period after leaving platform (seconds)
            jump_buffer: Input buffer window (seconds)
            gravity_multiplier: Adjust gravity feel
            juice: Optional juice effects (particles, screen shake)
        
        Returns:
            Complete jump implementation with physics
        """
        if juice is None:
            juice = {'particles': True, 'screen_shake': 0.1}
        
        # Use physics engine if available
        if self.physics:
            physics_jump = self.physics.optimize_jump_physics(
                jump_height=jump_height,
                jump_duration=jump_duration,
                gravity_multiplier=gravity_multiplier,
                enable_variable_jump=True
            )
            
            return {
                'jump_feel': 'physics_optimized',
                'height': jump_height,
                'duration': jump_duration,
                'coyote_time': coyote_time,
                'jump_buffer': jump_buffer,
                'physics': physics_jump,
                'initial_velocity': physics_jump['initial_velocity'],
                'gravity': physics_jump['gravity'],
                'arc_points': physics_jump['arc_points'],
                'variable_jump': physics_jump.get('variable_jump'),
                'juice': juice,
                'implementation': physics_jump['implementation']
            }
        else:
            # Fallback to simple calculation
            return {
                'jump_feel': 'basic_optimized',
                'height': jump_height,
                'duration': jump_duration,
                'coyote_time': coyote_time,
                'jump_buffer': jump_buffer,
                'gravity_multiplier': gravity_multiplier,
                'juice': juice,
                'note': 'Install physics_math_intelligence for real physics'
            }
    
    def optimize_feel(
        self,
        mechanic: str,
        input_latency: float = 50.0,
        control_smoothness: float = 0.9,
        juice_level: str = "medium",
        target_framerate: int = 60
    ) -> Dict[str, Any]:
        """
        Optimize feel for specific mechanic with physics.
        
        Args:
            mechanic: Mechanic type (movement, jump, dash, etc)
            input_latency: Maximum allowed input delay (ms)
            control_smoothness: Control responsiveness (0-1)
            juice_level: Effect intensity (low, medium, high)
            target_framerate: Target FPS
        
        Returns:
            Optimized feel parameters
        """
        result = {
            'mechanic': mechanic,
            'input_latency_ms': input_latency,
            'control_smoothness': control_smoothness,
            'juice_level': juice_level,
            'target_framerate': target_framerate
        }
        
        if not self.physics:
            result['note'] = 'Install physics_math_intelligence for advanced optimization'
            return result
        
        # Optimize based on mechanic type
        if mechanic == 'movement':
            result['physics'] = self.physics.calculate_movement_physics(
                max_speed=10.0,
                acceleration_time=0.2,
                friction_coefficient=0.85,
                surface_type='normal'
            )
        
        elif mechanic == 'dash':
            result['physics'] = {
                'dash_curve': self.physics.calculate_dash_physics(
                    dash_distance=5.0,
                    dash_duration=0.2
                )
            }
        
        elif mechanic == 'screen_shake':
            juice_force = {'low': 5.0, 'medium': 10.0, 'high': 20.0}
            result['physics'] = {
                'shake_data': self.physics.calculate_screen_shake_physics(
                    impact_force=juice_force.get(juice_level, 10.0),
                    duration=0.5
                )
            }
        
        return result
