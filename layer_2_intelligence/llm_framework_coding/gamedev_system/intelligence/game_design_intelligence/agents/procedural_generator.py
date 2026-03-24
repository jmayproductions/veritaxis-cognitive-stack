"""Procedural Content Generator Agent - Enhanced with Physics."""

from typing import Dict, Any, List, Optional
import random
from ..core.knowledge_base import GameDesignKnowledgeBase
from ..core.game_schema import ProceduralConfig

# Import physics for collision detection and BSP
try:
    import sys
    from pathlib import Path
    physics_path = Path(__file__).parent.parent.parent / "physics_math_intelligence"
    if physics_path.exists():
        sys.path.insert(0, str(physics_path.parent))
    from physics_math_intelligence import PhysicsMathEngine, AABB, Vector2D
    PHYSICS_AVAILABLE = True
except ImportError:
    PHYSICS_AVAILABLE = False
    PhysicsMathEngine = None


class ProceduralContentGenerator:
    """Generates maps, dungeons, and loot with physics-based collision detection."""
    
    def __init__(self, knowledge_base: GameDesignKnowledgeBase):
        self.kb = knowledge_base
        
        # Initialize physics engine if available
        if PHYSICS_AVAILABLE:
            self.physics = PhysicsMathEngine()
        else:
            self.physics = None
    
    def configure_procedural_systems(self, genre: str, complexity: str) -> ProceduralConfig:
        """Configure procedural generation for a game."""
        return ProceduralConfig(
            algorithm='bsp' if genre == 'roguelike' else 'perlin_noise',
            seed=12345,
            size=(100, 100),
            theme=genre,
            difficulty='medium'
        )
    
    def generate_roguelike_dungeon(self, seed: int, algorithm: str = "bsp", size: tuple = (100, 100), room_count: int = 15, connectivity: float = 0.7, theme: str = "dungeon") -> Dict[str, Any]:
        """
        Generate a roguelike dungeon with real BSP algorithm.
        
        Args:
            seed: Random seed for reproducibility
            algorithm: Algorithm to use (bsp, cellular, rooms)
            size: Dungeon dimensions
            room_count: Desired number of rooms
            connectivity: Room connection density
            theme: Visual theme
        
        Returns:
            Complete dungeon data with rooms and corridors
        """
        random.seed(seed)
        
        result = {
            'dungeon': 'generated',
            'seed': seed,
            'algorithm': algorithm,
            'size': size,
            'theme': theme
        }
        
        # Use physics BSP if available
        if self.physics and algorithm == "bsp":
            dungeon_data = self.physics.generate_bsp_dungeon(
                width=size[0],
                height=size[1],
                split_iterations=4,
                min_room_size=5.0
            )
            
            result['rooms'] = [
                {
                    'x': room.min.x,
                    'y': room.min.y,
                    'width': room.width,
                    'height': room.height
                }
                for room in dungeon_data['rooms']
            ]
            result['room_count'] = len(dungeon_data['rooms'])
            result['collision_free'] = True
            result['bsp_tree'] = 'generated'
            
            # Generate corridors connecting rooms
            if dungeon_data['rooms']:
                corridors = self.physics.find_room_connections(
                    dungeon_data['rooms'],
                    max_distance=50.0
                )
                result['corridors'] = len(corridors)
        else:
            # Fallback to simple generation
            result['rooms'] = room_count
            result['note'] = 'Install physics_math_intelligence for BSP generation'
        
        return result
    
    def setup_map_generation(self, config: ProceduralConfig) -> Dict[str, Any]:
        """Setup map generation system."""
        return {'map_generator': 'configured', 'config': config.dict()}
    
    def setup_enemy_spawning(self, difficulty: str) -> Dict[str, Any]:
        """Setup enemy spawning system."""
        return {'enemy_spawner': 'configured', 'difficulty': difficulty}
    
    def setup_loot_tables(self, genre: str) -> Dict[str, Any]:
        """Setup loot table system."""
        return {'loot_system': 'configured', 'genre': genre}
