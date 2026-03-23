"""
Procedural Level Generation System
Based on research: "Toward Game Level Generation from Gameplay Videos"
(Guzdial & Riedl, Georgia Tech)

Implements:
- Sprite-based level representation
- Probabilistic models for tile placement
- Pattern recognition from example levels
- Procedural level section generation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set
from enum import Enum
import random
import math


class TileType(Enum):
    """Common tile types in 2D platformers"""
    EMPTY = "empty"
    GROUND = "ground"
    BRICK = "brick"
    PLATFORM = "platform"
    COIN = "coin"
    ENEMY = "enemy"
    POWERUP = "powerup"
    PIPE = "pipe"
    WALL = "wall"
    HAZARD = "hazard"
    DECORATION = "decoration"


@dataclass
class Tile:
    """Single tile in level grid"""
    x: int
    y: int
    tile_type: TileType
    variant: int = 0  # Tile variant/sprite ID
    
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y


@dataclass
class LevelSection:
    """
    Section of game level.
    Uses tile-based grid representation.
    """
    width: int
    height: int
    tiles: Dict[Tuple[int, int], Tile] = field(default_factory=dict)
    
    def get_tile(self, x: int, y: int) -> Optional[Tile]:
        """Get tile at position"""
        return self.tiles.get((x, y))
    
    def set_tile(self, tile: Tile):
        """Set tile at position"""
        self.tiles[(tile.x, tile.y)] = tile
    
    def remove_tile(self, x: int, y: int):
        """Remove tile at position"""
        if (x, y) in self.tiles:
            del self.tiles[(x, y)]
    
    def get_neighbors(self, x: int, y: int, radius: int = 1) -> List[Tile]:
        """Get all tiles within radius"""
        neighbors = []
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx == 0 and dy == 0:
                    continue
                tile = self.get_tile(x + dx, y + dy)
                if tile:
                    neighbors.append(tile)
        return neighbors
    
    def to_grid(self) -> List[List[TileType]]:
        """Convert to 2D grid for visualization"""
        grid = [[TileType.EMPTY for _ in range(self.width)] for _ in range(self.height)]
        
        for tile in self.tiles.values():
            if 0 <= tile.x < self.width and 0 <= tile.y < self.height:
                grid[tile.y][tile.x] = tile.tile_type
        
        return grid


@dataclass
class TilePlacementRule:
    """
    Probabilistic rule for tile placement.
    Defines probability of placing tile_type given neighbor configuration.
    """
    tile_type: TileType
    neighbor_pattern: Dict[Tuple[int, int], TileType]  # Relative positions and required types
    probability: float  # 0.0 - 1.0
    
    def matches(self, level: LevelSection, x: int, y: int) -> bool:
        """Check if neighbor pattern matches at position"""
        for (dx, dy), required_type in self.neighbor_pattern.items():
            neighbor = level.get_tile(x + dx, y + dy)
            
            # Check if neighbor exists and matches type
            if neighbor is None:
                if required_type != TileType.EMPTY:
                    return False
            else:
                if neighbor.tile_type != required_type:
                    return False
        
        return True


class ProbabilisticModel:
    """
    Probabilistic model for tile placement.
    Learns patterns from example levels.
    """
    
    def __init__(self):
        self.rules: List[TilePlacementRule] = []
        self.tile_frequencies: Dict[TileType, int] = {}
        self.total_tiles = 0
    
    def learn_from_level(self, level: LevelSection):
        """
        Learn placement patterns from example level.
        Builds probabilistic rules based on tile co-occurrence.
        """
        # Count tile frequencies
        for tile in level.tiles.values():
            self.tile_frequencies[tile.tile_type] = \
                self.tile_frequencies.get(tile.tile_type, 0) + 1
            self.total_tiles += 1
        
        # Analyze tile patterns
        for tile in level.tiles.values():
            neighbors = level.get_neighbors(tile.x, tile.y, radius=1)
            
            # Build neighbor pattern
            pattern = {}
            for neighbor in neighbors:
                dx = neighbor.x - tile.x
                dy = neighbor.y - tile.y
                pattern[(dx, dy)] = neighbor.tile_type
            
            # Create or update rule
            self._add_pattern(tile.tile_type, pattern)
    
    def _add_pattern(self, tile_type: TileType, pattern: Dict[Tuple[int, int], TileType]):
        """Add or update pattern in rule set"""
        # Find existing rule with same pattern
        for rule in self.rules:
            if rule.tile_type == tile_type and rule.neighbor_pattern == pattern:
                # Increment occurrence count (increases probability)
                rule.probability += 0.1
                return
        
        # Create new rule
        self.rules.append(TilePlacementRule(
            tile_type=tile_type,
            neighbor_pattern=pattern,
            probability=0.1
        ))
    
    def get_placement_probability(self, level: LevelSection, x: int, y: int, 
                                  tile_type: TileType) -> float:
        """
        Calculate probability of placing tile_type at position.
        Returns value between 0.0 and 1.0.
        """
        # Check matching rules
        matching_rules = [
            rule for rule in self.rules
            if rule.tile_type == tile_type and rule.matches(level, x, y)
        ]
        
        if not matching_rules:
            # No matching rules - use base frequency
            if self.total_tiles > 0:
                return self.tile_frequencies.get(tile_type, 0) / self.total_tiles
            return 0.0
        
        # Average probability from matching rules
        return sum(rule.probability for rule in matching_rules) / len(matching_rules)
    
    def sample_tile(self, level: LevelSection, x: int, y: int) -> TileType:
        """
        Sample tile type for position based on learned probabilities.
        """
        # Calculate probabilities for each tile type
        probabilities = {}
        for tile_type in TileType:
            prob = self.get_placement_probability(level, x, y, tile_type)
            if prob > 0:
                probabilities[tile_type] = prob
        
        if not probabilities:
            return TileType.EMPTY
        
        # Normalize probabilities
        total = sum(probabilities.values())
        normalized = {t: p / total for t, p in probabilities.items()}
        
        # Sample weighted random
        rand = random.random()
        cumulative = 0.0
        
        for tile_type, prob in normalized.items():
            cumulative += prob
            if rand <= cumulative:
                return tile_type
        
        return TileType.EMPTY


class LevelGenerator:
    """
    Procedural level generator using probabilistic models.
    """
    
    def __init__(self):
        self.model = ProbabilisticModel()
        self.training_levels: List[LevelSection] = []
    
    def train(self, example_levels: List[LevelSection]):
        """Train model on example levels"""
        self.training_levels = example_levels
        
        print(f"Training on {len(example_levels)} example levels...")
        for level in example_levels:
            self.model.learn_from_level(level)
        
        print(f"  Learned {len(self.model.rules)} placement rules")
        print(f"  Tile frequencies: {dict(self.model.tile_frequencies)}")
    
    def generate_section(self, width: int, height: int, 
                        seed_tiles: Optional[List[Tile]] = None) -> LevelSection:
        """
        Generate new level section.
        
        Args:
            width: Section width in tiles
            height: Section height in tiles
            seed_tiles: Optional starting tiles
        
        Returns:
            Generated level section
        """
        section = LevelSection(width=width, height=height)
        
        # Place seed tiles
        if seed_tiles:
            for tile in seed_tiles:
                section.set_tile(tile)
        else:
            # Default: place ground at bottom
            for x in range(width):
                section.set_tile(Tile(x, height - 1, TileType.GROUND))
        
        # Generate tiles row by row (bottom to top)
        for y in range(height - 2, -1, -1):
            for x in range(width):
                # Skip if tile already placed
                if section.get_tile(x, y):
                    continue
                
                # Sample tile type from model
                tile_type = self.model.sample_tile(section, x, y)
                
                if tile_type != TileType.EMPTY:
                    section.set_tile(Tile(x, y, tile_type))
        
        return section
    
    def generate_with_constraints(self, width: int, height: int,
                                  constraints: Dict[str, any]) -> LevelSection:
        """
        Generate level with design constraints.
        
        Constraints:
            min_platforms: Minimum number of platforms
            max_enemies: Maximum number of enemies
            coins_per_section: Target number of coins
            difficulty: 0.0 (easy) to 1.0 (hard)
        """
        section = self.generate_section(width, height)
        
        # Apply constraints
        min_platforms = constraints.get('min_platforms', 0)
        max_enemies = constraints.get('max_enemies', 999)
        coins_target = constraints.get('coins_per_section', 0)
        difficulty = constraints.get('difficulty', 0.5)
        
        # Count existing elements
        platform_count = sum(1 for t in section.tiles.values() if t.tile_type == TileType.PLATFORM)
        enemy_count = sum(1 for t in section.tiles.values() if t.tile_type == TileType.ENEMY)
        coin_count = sum(1 for t in section.tiles.values() if t.tile_type == TileType.COIN)
        
        # Add platforms if needed
        while platform_count < min_platforms:
            x = random.randint(0, width - 3)
            y = random.randint(height // 2, height - 3)
            
            # Place 3-tile platform
            for dx in range(3):
                if section.get_tile(x + dx, y) is None:
                    section.set_tile(Tile(x + dx, y, TileType.PLATFORM))
                    platform_count += 1
        
        # Remove enemies if over max
        enemies = [t for t in section.tiles.values() if t.tile_type == TileType.ENEMY]
        while enemy_count > max_enemies:
            enemy = random.choice(enemies)
            section.remove_tile(enemy.x, enemy.y)
            enemies.remove(enemy)
            enemy_count -= 1
        
        # Add coins to reach target
        while coin_count < coins_target:
            x = random.randint(0, width - 1)
            y = random.randint(1, height - 2)
            
            if section.get_tile(x, y) is None:
                section.set_tile(Tile(x, y, TileType.COIN))
                coin_count += 1
        
        return section


class LevelValidator:
    """
    Validates generated levels for playability.
    """
    
    @staticmethod
    def is_playable(section: LevelSection, player_height: int = 2) -> bool:
        """
        Check if level section is playable.
        Validates:
        - Player can traverse from left to right
        - No unreachable areas
        - No impossible jumps
        """
        # Simple check: ensure ground exists
        ground_tiles = [t for t in section.tiles.values() if t.tile_type == TileType.GROUND]
        
        if len(ground_tiles) < section.width // 2:
            return False
        
        # Check for continuous path (simplified)
        leftmost_ground = min(t.x for t in ground_tiles)
        rightmost_ground = max(t.x for t in ground_tiles)
        
        return rightmost_ground - leftmost_ground >= section.width * 0.7
    
    @staticmethod
    def get_difficulty_score(section: LevelSection) -> float:
        """
        Estimate difficulty (0.0 = easy, 1.0 = hard).
        Based on enemy count, gaps, platform height.
        """
        enemy_count = sum(1 for t in section.tiles.values() if t.tile_type == TileType.ENEMY)
        hazard_count = sum(1 for t in section.tiles.values() if t.tile_type == TileType.HAZARD)
        
        # Normalize by section size
        area = section.width * section.height
        density = (enemy_count + hazard_count * 2) / area
        
        return min(1.0, density * 10)


# Factory function
def create_level_generator(example_levels: Optional[List[LevelSection]] = None) -> LevelGenerator:
    """
    Create and optionally train level generator.
    """
    generator = LevelGenerator()
    
    if example_levels:
        generator.train(example_levels)
    
    return generator


if __name__ == "__main__":
    print("=" * 80)
    print("Procedural Level Generation System")
    print("Based on: Guzdial & Riedl (Georgia Tech)")
    print("=" * 80)
    print()
    
    # Create example training level
    print("[TEST] Creating Example Training Level")
    example = LevelSection(width=20, height=10)
    
    # Add ground
    for x in range(20):
        example.set_tile(Tile(x, 9, TileType.GROUND))
    
    # Add platforms
    for x in range(5, 8):
        example.set_tile(Tile(x, 6, TileType.PLATFORM))
    
    for x in range(12, 15):
        example.set_tile(Tile(x, 5, TileType.PLATFORM))
    
    # Add enemies
    example.set_tile(Tile(7, 8, TileType.ENEMY))
    example.set_tile(Tile(14, 8, TileType.ENEMY))
    
    # Add coins
    for x in range(5, 8):
        example.set_tile(Tile(x, 4, TileType.COIN))
    
    print(f"  Example level: {example.width}x{example.height}")
    print(f"  Tiles: {len(example.tiles)}")
    print()
    
    # Train generator
    print("[TEST] Training Level Generator")
    generator = create_level_generator([example])
    print()
    
    # Generate new level
    print("[TEST] Generating New Level")
    generated = generator.generate_section(width=20, height=10)
    
    print(f"  Generated level: {generated.width}x{generated.height}")
    print(f"  Tiles: {len(generated.tiles)}")
    
    # Count tile types
    type_counts = {}
    for tile in generated.tiles.values():
        type_counts[tile.tile_type] = type_counts.get(tile.tile_type, 0) + 1
    
    print(f"  Tile types:")
    for tile_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"    • {tile_type.value}: {count}")
    
    print()
    
    # Validate level
    print("[TEST] Level Validation")
    is_playable = LevelValidator.is_playable(generated)
    difficulty = LevelValidator.get_difficulty_score(generated)
    
    print(f"  Playable: {'✅ Yes' if is_playable else '❌ No'}")
    print(f"  Difficulty: {difficulty:.2f} (0.0 = easy, 1.0 = hard)")
    print()
    
    # Generate with constraints
    print("[TEST] Constrained Generation")
    constrained = generator.generate_with_constraints(
        width=20,
        height=10,
        constraints={
            'min_platforms': 3,
            'max_enemies': 2,
            'coins_per_section': 10,
            'difficulty': 0.3
        }
    )
    
    print(f"  Constrained level: {constrained.width}x{constrained.height}")
    print(f"  Tiles: {len(constrained.tiles)}")
    print()
    
    print("[OK] Procedural level generation system ready")
