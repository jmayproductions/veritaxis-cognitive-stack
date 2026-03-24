"""
Game Design Intelligence System

A comprehensive AI-driven game development studio system with 8 specialized agents
for game design, retro console authentication, procedural generation, narrative design,
visual styling, game feel optimization, MMO economy balancing, and hardware analysis.

Built on 4,980 lines of game design fundamentals and 80+ retro console specifications.
"""

from pathlib import Path

# Core engine
from .core.game_engine import GameDesignEngine

# Agents
from .agents.design_advisor import GameDesignAdvisor
from .agents.retro_authenticator import RetroConsoleAuthenticator
from .agents.procedural_generator import ProceduralContentGenerator
from .agents.narrative_designer import NarrativeSpaceDesigner
from .agents.style_translator import VisualStyleTranslator
from .agents.feel_optimizer import GameFeelOptimizer
from .agents.economy_balancer import MMOEconomyBalancer
from .agents.hardware_analyzer import HardwareSpecAnalyzer

# Supporting modules
from .core.knowledge_base import GameDesignKnowledgeBase
from .core.schema_validator import SchemaValidator
from .core.asset_generator import AssetGenerator
from .core.gdd_compiler import GDDCompiler

# Schemas
from .core.game_schema import (
    GameDesignSchema,
    ConsoleHardwareSpec,
    ProceduralConfig,
    NarrativeTrigger,
    GameFeelProfile,
    EconomyMetrics
)

__version__ = "1.0.0"
__author__ = "Game Design Intelligence Team"

__all__ = [
    # Core
    'GameDesignEngine',
    
    # Agents
    'GameDesignAdvisor',
    'RetroConsoleAuthenticator',
    'ProceduralContentGenerator',
    'NarrativeSpaceDesigner',
    'VisualStyleTranslator',
    'GameFeelOptimizer',
    'MMOEconomyBalancer',
    'HardwareSpecAnalyzer',
    
    # Supporting Modules
    'GameDesignKnowledgeBase',
    'SchemaValidator',
    'AssetGenerator',
    'GDDCompiler',
    
    # Schemas
    'GameDesignSchema',
    'ConsoleHardwareSpec',
    'ProceduralConfig',
    'NarrativeTrigger',
    'GameFeelProfile',
    'EconomyMetrics',
]
