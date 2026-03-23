# Motion Adapters Package
# blender_agent/motion_adapters/__init__.py
#
# Adapters for integrating external motion libraries with PixelSynth pipeline.

from typing import Dict, List, Optional

# Lazy imports for compatibility
def get_dance_factory_adapter():
    from .dance_factory_adapter import DanceFactoryAdapter
    return DanceFactoryAdapter

def get_combat_adapter():
    from .combat_adapter import CombatStylesAdapter
    return CombatStylesAdapter

def get_physics_adapter():
    from .physics_adapter import PhysicsMotionAdapter
    return PhysicsMotionAdapter

__all__ = [
    "get_dance_factory_adapter",
    "get_combat_adapter", 
    "get_physics_adapter"
]
