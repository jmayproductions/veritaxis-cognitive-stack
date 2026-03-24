"""
Combat & Animation Intelligence System
======================================

AI-driven combat design and animation system for fighting games and strategy games.

Main Components:
- CombatAnimationEngine: Main orchestration system
- 7 Specialized Agents for combat and animation design
- Knowledge base with 17,350 lines of martial arts styles + 8,230 lines of military combat

Usage:
    from combat_animation_intelligence import CombatAnimationEngine
    
    engine = CombatAnimationEngine()
    
    # Design a fighting style
    style = engine.design_fighting_style(
        concept="Fast aggressive boxer with powerful hooks"
    )
    
    # Generate animation sequence
    animation = engine.generate_animation(
        style="karate",
        move="side_kick",
        target_fps=60
    )
    
    # Design military formation
    formation = engine.design_formation(
        era="medieval",
        unit_type="knight",
        tactical_goal="cavalry_charge"
    )
"""

from .core.combat_engine import CombatAnimationEngine
from .core.combat_schema import (
    FightingStyle,
    MoveSet,
    AnimationCycle,
    CombatUnit,
    FrameTiming,
    HitboxData,
    FormationData,
    StyleBlend
)

# Agents
from .agents.style_analyzer import FightingStyleAnalyzer
from .agents.animation_sequencer import AnimationSequencer
from .agents.formation_designer import CombatFormationDesigner
from .agents.moveset_composer import MovesetComposer
from .agents.hitbox_calculator import HitboxCalculator
from .agents.style_blender import StyleBlender
from .agents.battle_choreographer import BattleChoreographer

# Supporting modules
from .core.frame_timing import FrameTimingEngine
from .core.sprite_compiler import SpriteAnimationCompiler
from .core.palette_manager import PaletteManager
from .core.formation_validator import FormationValidator

__version__ = "1.0.0"
__all__ = [
    "CombatAnimationEngine",
    "FightingStyle",
    "MoveSet",
    "AnimationCycle",
    "CombatUnit",
    "FrameTiming",
    "HitboxData",
    "FormationData",
    "StyleBlend",
    "FightingStyleAnalyzer",
    "AnimationSequencer",
    "CombatFormationDesigner",
    "MovesetComposer",
    "HitboxCalculator",
    "StyleBlender",
    "BattleChoreographer",
    "FrameTimingEngine",
    "SpriteAnimationCompiler",
    "PaletteManager",
    "FormationValidator"
]
