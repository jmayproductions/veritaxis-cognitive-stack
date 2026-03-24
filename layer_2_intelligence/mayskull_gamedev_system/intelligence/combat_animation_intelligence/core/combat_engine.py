"""
Main Combat & Animation Engine - orchestrates all agents and systems.
"""

from typing import Dict, List, Any, Optional
from pathlib import Path

from .knowledge_base import CombatKnowledgeBase
from .combat_schema import (
    FightingStyle, MoveSet, AnimationCycle, CombatUnit,
    FrameTiming, HitboxData, FormationData, StyleBlend
)

# Import agents (will be implemented)
from ..agents.style_analyzer import FightingStyleAnalyzer
from ..agents.animation_sequencer import AnimationSequencer
from ..agents.formation_designer import CombatFormationDesigner
from ..agents.moveset_composer import MovesetComposer
from ..agents.hitbox_calculator import HitboxCalculator
from ..agents.style_blender import StyleBlender
from ..agents.battle_choreographer import BattleChoreographer

# Import supporting modules
from .frame_timing import FrameTimingEngine
from .sprite_compiler import SpriteAnimationCompiler
from .palette_manager import PaletteManager
from .formation_validator import FormationValidator


class CombatAnimationEngine:
    """
    Main orchestration engine for combat and animation intelligence.
    
    Coordinates 7 AI agents and supporting systems for comprehensive
    fighting game and strategy game combat design.
    """
    
    def __init__(
        self,
        fighting_styles_path: Optional[str] = None,
        combat_styles_path: Optional[str] = None
    ):
        """
        Initialize the Combat & Animation Engine.
        
        Args:
            fighting_styles_path: Path to fighting_styles.json
            combat_styles_path: Path to combat_styles.json
        """
        # Initialize knowledge base
        self.knowledge_base = CombatKnowledgeBase(
            fighting_styles_path=fighting_styles_path,
            combat_styles_path=combat_styles_path
        )
        
        # Initialize agents
        self.agents = {
            'style_analyzer': FightingStyleAnalyzer(self.knowledge_base),
            'animation_sequencer': AnimationSequencer(self.knowledge_base),
            'formation_designer': CombatFormationDesigner(self.knowledge_base),
            'moveset_composer': MovesetComposer(self.knowledge_base),
            'hitbox_calculator': HitboxCalculator(),
            'style_blender': StyleBlender(self.knowledge_base),
            'battle_choreographer': BattleChoreographer(self.knowledge_base)
        }
        
        # Initialize supporting modules
        self.frame_timing = FrameTimingEngine()
        self.sprite_compiler = SpriteAnimationCompiler()
        self.palette_manager = PaletteManager()
        self.formation_validator = FormationValidator(self.knowledge_base)
        
        print("✓ Combat & Animation Engine initialized with 7 agents")
    
    def design_fighting_style(
        self,
        concept: str,
        archetype: str = "balanced",
        special_moves: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Design a complete fighting style from concept.
        
        Args:
            concept: High-level concept (e.g., "aggressive boxer")
            archetype: Character archetype (rushdown, zoner, grappler, balanced)
            special_moves: List of special move names
            
        Returns:
            Complete fighting style design
        """
        # Analyze concept to find similar styles
        similar_styles = self.agents['style_analyzer'].find_similar_styles(concept)
        
        # Compose moveset based on archetype
        moveset = self.agents['moveset_composer'].compose_moveset(
            base_style=similar_styles[0] if similar_styles else None,
            archetype=archetype,
            special_moves=special_moves or []
        )
        
        return {
            'concept': concept,
            'archetype': archetype,
            'similar_styles': similar_styles,
            'moveset': moveset,
            'frame_data': self._calculate_frame_data(moveset)
        }
    
    def generate_animation(
        self,
        style: str,
        move: str,
        fps: int = 60
    ) -> Dict[str, Any]:
        """
        Generate animation sequence for a move.
        
        Args:
            style: Fighting style ID
            move: Move name
            fps: Target frames per second
            
        Returns:
            Animation data with frame timing
        """
        return self.agents['animation_sequencer'].generate_animation(
            style=style,
            move=move,
            fps=fps
        )
    
    def design_formation(
        self,
        era: str,
        units: List[str],
        count: int,
        terrain: str = "flat"
    ) -> Dict[str, Any]:
        """
        Design military formation.
        
        Args:
            era: Historical era
            units: List of unit types
            count: Total unit count
            terrain: Terrain type
            
        Returns:
            Formation design with tactics
        """
        return self.agents['formation_designer'].design_formation(
            era=era,
            units=units,
            count=count,
            terrain=terrain
        )
    
    def blend_styles(
        self,
        style_a: str,
        style_b: str,
        ratio: float = 0.5
    ) -> Dict[str, Any]:
        """
        Blend two fighting styles.
        
        Args:
            style_a: First style ID
            style_b: Second style ID
            ratio: Blend ratio (0.0 = all A, 1.0 = all B)
            
        Returns:
            Hybrid style
        """
        return self.agents['style_blender'].blend_styles(
            style_a=style_a,
            style_b=style_b,
            ratio=ratio
        )
    
    def calculate_hitboxes(
        self,
        animation: Dict[str, Any],
        move_properties: Optional[Dict[str, Any]] = None
    ) -> List[HitboxData]:
        """
        Calculate hitbox/hurtbox data for animation.
        
        Args:
            animation: Animation data
            move_properties: Move properties (reach, height, etc.)
            
        Returns:
            Hitbox data per frame
        """
        return self.agents['hitbox_calculator'].calculate_hitboxes(
            animation=animation,
            properties=move_properties
        )
    
    def choreograph_battle(
        self,
        army_a: Dict[str, Any],
        army_b: Dict[str, Any],
        terrain: str = "flat",
        objectives: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Choreograph battle sequence.
        
        Args:
            army_a: First army composition
            army_b: Second army composition
            terrain: Terrain type
            objectives: Battle objectives
            
        Returns:
            Battle sequence with timing
        """
        return self.agents['battle_choreographer'].choreograph_battle(
            army_a=army_a,
            army_b=army_b,
            terrain=terrain,
            objectives=objectives or []
        )
    
    def compile_spritesheet(
        self,
        animations: Dict[str, Any],
        palette: Optional[Dict[str, Any]] = None,
        size: int = 64
    ) -> Dict[str, Any]:
        """
        Compile animations into spritesheet.
        
        Args:
            animations: Animation data
            palette: Color palette
            size: Sprite size (width/height)
            
        Returns:
            Spritesheet layout and metadata
        """
        return self.sprite_compiler.compile(
            animations=animations,
            palette=palette,
            sprite_size=size
        )
    
    def design_army(
        self,
        era: str,
        composition: Dict[str, int]
    ) -> Dict[str, Any]:
        """
        Design army composition.
        
        Args:
            era: Historical era
            composition: Unit type -> count mapping
            
        Returns:
            Army design with units
        """
        units = []
        for unit_type, count in composition.items():
            unit_data = self.knowledge_base.get_combat_unit(era, unit_type)
            if unit_data:
                units.extend([{
                    'type': unit_type,
                    'era': era,
                    'data': unit_data
                }] * count)
        
        return {
            'era': era,
            'composition': composition,
            'units': units,
            'total_count': len(units)
        }
    
    def generate_unit_animations(
        self,
        unit_type: str,
        era: str
    ) -> Dict[str, Any]:
        """
        Generate all animations for a unit.
        
        Args:
            unit_type: Unit type
            era: Historical era
            
        Returns:
            Complete animation set
        """
        unit = self.knowledge_base.get_combat_unit(era, unit_type)
        if not unit or 'animation_cycles' not in unit:
            return {}
        
        animations = {}
        for cycle_type, cycles in unit['animation_cycles'].items():
            animations[cycle_type] = []
            for cycle in cycles:
                animations[cycle_type].append({
                    'id': cycle['id'],
                    'frames': cycle['frames'],
                    'loop': cycle['loop'],
                    'description': cycle['description']
                })
        
        return animations
    
    def design_complete_character(
        self,
        name: str,
        style: str,
        archetype: str,
        special_moves: List[str],
        super_moves: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Design complete fighting game character.
        
        Args:
            name: Character name
            style: Base fighting style
            archetype: Character archetype
            special_moves: Special move list
            super_moves: Super move list
            
        Returns:
            Complete character design
        """
        style_data = self.knowledge_base.get_fighting_style(style)
        if not style_data:
            return {}
        
        # Compose moveset
        moveset = self.agents['moveset_composer'].compose_moveset(
            base_style=style_data,
            archetype=archetype,
            special_moves=special_moves
        )
        
        return {
            'name': name,
            'style': style,
            'archetype': archetype,
            'moveset': moveset,
            'palette': style_data.get('palette', {}),
            'special_moves': special_moves,
            'super_moves': super_moves or [],
            'silhouette': style_data.get('silhouette', {}),
            'motion_rules': style_data.get('motion_rules', {})
        }
    
    def validate_balance(
        self,
        moveset: Dict[str, Any],
        criteria: List[str]
    ) -> Dict[str, Any]:
        """
        Validate moveset balance.
        
        Args:
            moveset: Moveset to validate
            criteria: Balance criteria to check
            
        Returns:
            Balance report
        """
        return self.agents['moveset_composer'].validate_balance(
            moveset=moveset,
            criteria=criteria
        )
    
    def _calculate_frame_data(self, moveset: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate detailed frame data for moveset."""
        frame_data = {}
        
        for move in moveset.get('moves', []):
            move_name = move.get('name', 'unknown')
            frame_data[move_name] = {
                'startup': move.get('anticipation', 0),
                'active': move.get('impact', 0),
                'recovery': move.get('recovery', 0),
                'total': move.get('frames', 0),
                'advantage_on_hit': move.get('hit_advantage'),
                'advantage_on_block': move.get('block_advantage')
            }
        
        return frame_data
