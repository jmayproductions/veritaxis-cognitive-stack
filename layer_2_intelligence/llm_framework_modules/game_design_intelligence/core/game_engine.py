"""
Main orchestration engine for Game Design Intelligence System.
Coordinates all 8 agents and supporting modules.
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
import json

from .game_schema import (
    GameDesignSchema,
    ConsoleHardwareSpec,
    ProceduralConfig,
    GameFeelProfile,
    EconomyMetrics,
    GameDesignDocument
)
from .knowledge_base import GameDesignKnowledgeBase
from .schema_validator import SchemaValidator
from .asset_generator import AssetGenerator
from .gdd_compiler import GDDCompiler

from ..agents.design_advisor import GameDesignAdvisor
from ..agents.retro_authenticator import RetroConsoleAuthenticator
from ..agents.procedural_generator import ProceduralContentGenerator
from ..agents.narrative_designer import NarrativeSpaceDesigner
from ..agents.style_translator import VisualStyleTranslator
from ..agents.feel_optimizer import GameFeelOptimizer
from ..agents.economy_balancer import MMOEconomyBalancer
from ..agents.hardware_analyzer import HardwareSpecAnalyzer


class GameDesignEngine:
    """
    Main orchestration engine coordinating all 8 agents.
    
    This is the primary interface for the Game Design Intelligence System.
    It manages all agents, knowledge bases, and compilation workflows.
    """
    
    def __init__(
        self,
        knowledge_base_path: Optional[Path] = None,
        console_specs_path: Optional[Path] = None,
        llm_provider: str = "openai",
        model: str = "gpt-4",
        enable_logging: bool = True
    ):
        """
        Initialize the Game Design Engine.
        
        Args:
            knowledge_base_path: Path to gamedesign.md
            console_specs_path: Path to game_system_styles.json
            llm_provider: LLM provider for AI agents
            model: Model to use for recommendations
            enable_logging: Enable debug logging
        """
        self.knowledge_base_path = knowledge_base_path or Path(__file__).parent.parent / "knowledge" / "gamedesign.md"
        self.console_specs_path = console_specs_path or Path(__file__).parent.parent / "knowledge" / "game_system_styles.json"
        
        self.llm_provider = llm_provider
        self.model = model
        self.enable_logging = enable_logging
        
        # Initialize knowledge base
        self.knowledge_base = GameDesignKnowledgeBase(
            gamedesign_path=self.knowledge_base_path,
            console_specs_path=self.console_specs_path
        )
        
        # Initialize supporting modules
        self.validator = SchemaValidator(self.knowledge_base)
        self.asset_generator = AssetGenerator()
        self.gdd_compiler = GDDCompiler()
        
        # Initialize all 8 agents
        self.agents = {
            'design_advisor': GameDesignAdvisor(self.knowledge_base, llm_provider, model),
            'retro_authenticator': RetroConsoleAuthenticator(self.knowledge_base),
            'procedural_generator': ProceduralContentGenerator(self.knowledge_base),
            'narrative_designer': NarrativeSpaceDesigner(self.knowledge_base, llm_provider, model),
            'style_translator': VisualStyleTranslator(self.knowledge_base),
            'feel_optimizer': GameFeelOptimizer(self.knowledge_base),
            'economy_balancer': MMOEconomyBalancer(self.knowledge_base),
            'hardware_analyzer': HardwareSpecAnalyzer(self.knowledge_base)
        }
        
        if self.enable_logging:
            print(f"✓ Game Design Engine initialized with {len(self.agents)} agents")
    
    
    def design_game(
        self,
        concept: str,
        target_audience: str = "general gamers",
        development_constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a complete game design from a concept.
        
        Args:
            concept: High-level game concept (e.g., "retro metroidvania for NES")
            target_audience: Target player demographic
            development_constraints: Team size, timeline, budget
            
        Returns:
            Complete game design with all systems defined
        """
        constraints = development_constraints or {}
        
        # Parse console from concept if mentioned
        console = self._extract_console_from_concept(concept)
        
        # 1. Get design recommendations from Design Advisor
        design_rec = self.agents['design_advisor'].recommend_mechanics(
            concept=concept,
            target_audience=target_audience,
            constraints=constraints
        )
        
        # 2. Get hardware constraints if retro console targeted
        hardware_spec = None
        if console:
            hardware_spec = self.agents['hardware_analyzer'].get_console_specs(console)
        
        # 3. Generate procedural systems configuration
        procedural_config = self.agents['procedural_generator'].configure_procedural_systems(
            genre=design_rec.get('genre', 'action'),
            complexity=constraints.get('complexity', 'medium')
        )
        
        # 4. Design narrative structure
        narrative_design = self.agents['narrative_designer'].design_narrative_space(
            concept=concept,
            story_structure=design_rec.get('narrative_structure', 'linear')
        )
        
        # 5. Translate visual style
        visual_style = None
        if console:
            visual_style = self.agents['style_translator'].translate_to_retro_style(
                concept=concept,
                console=console
            )
        
        # 6. Optimize game feel
        game_feel = self.agents['feel_optimizer'].optimize_core_feel(
            genre=design_rec.get('genre', 'action'),
            platform=console or 'pc'
        )
        
        # Compile into unified design
        game_design = {
            'concept': concept,
            'target_audience': target_audience,
            'mechanics': design_rec,
            'hardware_constraints': hardware_spec,
            'procedural_systems': procedural_config,
            'narrative_design': narrative_design,
            'visual_style': visual_style,
            'game_feel': game_feel,
            'development_constraints': constraints
        }
        
        return game_design
    
    
    def design_complete_game(
        self,
        concept: str,
        constraints: Dict[str, Any]
    ) -> GameDesignSchema:
        """
        Design a complete game with full schema validation.
        
        Args:
            concept: Game concept description
            constraints: Development constraints (hardware, team, timeline, budget)
            
        Returns:
            Fully validated GameDesignSchema
        """
        # Get base design
        design_dict = self.design_game(
            concept=concept,
            target_audience=constraints.get('target_audience', 'general'),
            development_constraints=constraints
        )
        
        # Convert to schema
        game_schema = self._dict_to_schema(design_dict, constraints)
        
        # Validate
        validation = self.validator.validate_design(game_schema)
        if not validation['valid']:
            raise ValueError(f"Design validation failed: {validation['errors']}")
        
        return game_schema
    
    
    def compile_gdd(self, game_design: GameDesignSchema) -> GameDesignDocument:
        """
        Compile a Game Design Document from a design schema.
        
        Args:
            game_design: Validated game design schema
            
        Returns:
            Complete Game Design Document
        """
        return self.gdd_compiler.compile(game_design)
    
    
    def generate_starter_assets(
        self,
        game: GameDesignSchema,
        include: List[str]
    ) -> Dict[str, Any]:
        """
        Generate starter assets for the game.
        
        Args:
            game: Game design schema
            include: Asset types to generate
            
        Returns:
            Generated assets dictionary
        """
        assets = {}
        
        if 'character_sprites' in include and game.hardware_specs:
            assets['character_sprites'] = self.asset_generator.generate_character_sprites(
                hardware=game.hardware_specs
            )
        
        if 'tileset' in include and game.hardware_specs:
            assets['tileset'] = self.asset_generator.generate_tileset(
                hardware=game.hardware_specs,
                theme=game.art_style
            )
        
        if 'palette' in include and game.hardware_specs:
            assets['palette'] = game.color_palette
        
        if 'ui_mockups' in include:
            assets['ui_mockups'] = self.asset_generator.generate_ui_mockups(
                style=game.art_style
            )
        
        return assets
    
    
    def setup_procedural_systems(
        self,
        game: GameDesignSchema,
        systems: List[str]
    ) -> Dict[str, Any]:
        """
        Set up procedural generation systems.
        
        Args:
            game: Game design schema
            systems: Systems to configure
            
        Returns:
            Configured procedural systems
        """
        procedural = {}
        
        if 'map_generation' in systems:
            procedural['map_generator'] = self.agents['procedural_generator'].setup_map_generation(
                config=game.procedural_config
            )
        
        if 'enemy_spawning' in systems:
            procedural['enemy_spawner'] = self.agents['procedural_generator'].setup_enemy_spawning(
                difficulty=game.procedural_config.difficulty if game.procedural_config else 'medium'
            )
        
        if 'loot_tables' in systems:
            procedural['loot_system'] = self.agents['procedural_generator'].setup_loot_tables(
                genre=game.genre
            )
        
        return procedural
    
    
    def validate_assets(
        self,
        console: str,
        assets: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate assets against hardware constraints.
        
        Args:
            console: Target console ID
            assets: Assets to validate
            
        Returns:
            Validation results
        """
        return self.agents['retro_authenticator'].validate_assets(
            console=console,
            assets=assets
        )
    
    
    def analyze_economy(
        self,
        metrics: EconomyMetrics
    ) -> Dict[str, Any]:
        """
        Analyze MMO economy health.
        
        Args:
            metrics: Current economy metrics
            
        Returns:
            Analysis and recommendations
        """
        return self.agents['economy_balancer'].analyze_economy(metrics)
    
    
    def query_knowledge(self, question: str) -> Dict[str, Any]:
        """
        Query the game design knowledge base.
        
        Args:
            question: Natural language question
            
        Returns:
            Answer with sources
        """
        return self.knowledge_base.query(question)
    
    
    def compare_consoles(self, console_ids: List[str]) -> Dict[str, Any]:
        """
        Compare hardware specs across multiple consoles.
        
        Args:
            console_ids: List of console IDs to compare
            
        Returns:
            Comparison table
        """
        return self.agents['hardware_analyzer'].compare_consoles(console_ids)
    
    
    # Private helpers
    
    def _extract_console_from_concept(self, concept: str) -> Optional[str]:
        """Extract console ID from concept string."""
        concept_lower = concept.lower()
        
        console_keywords = {
            'nes': 'nes_famicom_v1',
            'nintendo': 'nes_famicom_v1',
            'famicom': 'nes_famicom_v1',
            'snes': 'nintendo_snes_superfamicom_v1',
            'super nintendo': 'nintendo_snes_superfamicom_v1',
            'genesis': 'sega_genesis_megadrive_v1',
            'mega drive': 'sega_genesis_megadrive_v1',
            'game boy': 'nintendo_gameboy_v1',
            'gameboy': 'nintendo_gameboy_v1',
            'master system': 'sega_master_system_v1',
            'atari': 'atari_2600_v1',
            'playstation': 'sony_playstation_ps1_v1',
            'ps1': 'sony_playstation_ps1_v1',
            'n64': 'nintendo_n64_v1',
            'nintendo 64': 'nintendo_n64_v1',
            'saturn': 'sega_saturn_v1',
            'dreamcast': 'sega_dreamcast_v1',
        }
        
        for keyword, console_id in console_keywords.items():
            if keyword in concept_lower:
                return console_id
        
        return None
    
    
    def _dict_to_schema(self, design_dict: Dict[str, Any], constraints: Dict[str, Any]) -> GameDesignSchema:
        """Convert design dictionary to GameDesignSchema."""
        
        mechanics = design_dict.get('mechanics', {})
        
        return GameDesignSchema(
            game_title=constraints.get('title', 'Untitled Game'),
            concept=design_dict['concept'],
            genre=mechanics.get('genre', 'action'),
            core_loop=mechanics.get('core_loop', ['explore', 'combat', 'progress']),
            mechanics=mechanics,
            target_console=constraints.get('hardware'),
            hardware_specs=design_dict.get('hardware_constraints'),
            procedural_config=design_dict.get('procedural_systems'),
            narrative_structure=design_dict.get('narrative_design', {}).get('structure', 'linear'),
            game_feel=design_dict.get('game_feel', GameFeelProfile()),
            art_style=str(design_dict.get('visual_style', 'pixel art')),
            team_size=constraints.get('team_size', 5),
            timeline_months=constraints.get('timeline', 12),
            budget_category=constraints.get('budget', 'indie'),
            target_audience=design_dict.get('target_audience', 'general')
        )
