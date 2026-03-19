"""
Visual Design Intelligence Engine - Module #154

Main orchestration system for 1990s visual design generation
Coordinates 8 specialized AI agents for apparel and game art design
"""

from typing import Optional, List
from pathlib import Path

from .schemas import (
    ApparelDesignRequest, GameCoverDesignRequest, VisualDesignOutput,
    StyleConfidenceScore
)
from .agents import (
    RetroApparelDesigner, GameCoverArtistAgent, ColorPaletteOptimizer,
    TypographyStylerAgent, MotifCompositionEngine, TextureTreatmentAgent,
    MultiFormatExporter, StyleConfidenceScorer
)
from .knowledge_base import VisualDesignKnowledgeBase


class VisualDesignEngine:
    """
    Visual Design Intelligence System
    
    Comprehensive AI system for generating 1990s-style visual designs:
    - Retro apparel/merchandise (T-shirts, athlete gear)
    - Retro game cover art (Super Famicom, fantasy illustration)
    - Era-specific colorways and typography
    - Material-optimized multi-format output
    
    Features:
    - 8 specialized AI agents
    - Fuzzy logic adjustments (±10-20%)
    - Conditional rule processing (IF/THEN/ELSE)
    - Confidence-scored style schemas (0.91-0.98)
    - RAG knowledge base (38,750+ lines)
    - Multi-format export (CMYK, RGB, AR, NFT, SVG)
    """
    
    def __init__(self, knowledge_dir: Optional[Path] = None):
        """
        Initialize Visual Design Intelligence Engine
        
        Args:
            knowledge_dir: Directory containing knowledge files (shirts.md, STYLES1.md)
        """
        # Initialize knowledge base
        self.knowledge_base = VisualDesignKnowledgeBase(knowledge_dir)
        
        # Initialize 8 specialized agents
        self.apparel_designer = RetroApparelDesigner(self.knowledge_base)
        self.game_artist = GameCoverArtistAgent(self.knowledge_base)
        self.color_optimizer = ColorPaletteOptimizer(self.knowledge_base)
        self.typography_styler = TypographyStylerAgent(self.knowledge_base)
        self.motif_engine = MotifCompositionEngine(self.knowledge_base)
        self.texture_agent = TextureTreatmentAgent(self.knowledge_base)
        self.exporter = MultiFormatExporter(self.knowledge_base)
        self.confidence_scorer = StyleConfidenceScorer(self.knowledge_base)
        
        # Statistics
        self.designs_generated = 0
    
    def load_knowledge(self) -> dict:
        """
        Load and index knowledge base
        
        Returns:
            Statistics about loaded knowledge
        """
        return self.knowledge_base.load_knowledge_files()
    
    def generate_apparel_design(
        self,
        request: ApparelDesignRequest
    ) -> VisualDesignOutput:
        """
        Generate 1990s apparel design
        
        Args:
            request: Apparel design request with athlete, drop series, material, etc.
        
        Returns:
            Complete visual design with color palette, typography, motifs, textures
        
        Example:
            >>> request = ApparelDesignRequest(
            ...     athlete_name="Magic Johnson",
            ...     drop_series=DropSeries.LEGENDS_SERIES,
            ...     emotional_tone=EmotionalTone.NOSTALGIA,
            ...     material_type=MaterialType.COTTON,
            ...     cultural_callbacks=["Dream Team"]
            ... )
            >>> design = engine.generate_apparel_design(request)
        """
        design = self.apparel_designer.generate_design(request)
        self.designs_generated += 1
        return design
    
    def generate_game_cover_design(
        self,
        request: GameCoverDesignRequest
    ) -> VisualDesignOutput:
        """
        Generate retro game cover art
        
        Args:
            request: Game cover design request with title, art style, character pose
        
        Returns:
            Complete visual design with style rules applied
        
        Example:
            >>> request = GameCoverDesignRequest(
            ...     game_title="Space Warriors",
            ...     art_style=GameArtStyle.SUPER_FAMICOM,
            ...     character_pose="dynamic action",
            ...     mecha_elements=False
            ... )
            >>> design = engine.generate_game_cover_design(request)
        """
        design = self.game_artist.generate_design(request)
        self.designs_generated += 1
        return design
    
    def export_design(
        self,
        design: VisualDesignOutput,
        output_dir: str = "output"
    ) -> dict:
        """
        Export design in all requested formats
        
        Args:
            design: Visual design to export
            output_dir: Output directory path
        
        Returns:
            Dictionary mapping formats to file paths
        """
        return self.exporter.export_all_formats(design, output_dir)
    
    def score_design(
        self,
        design: VisualDesignOutput
    ) -> StyleConfidenceScore:
        """
        Calculate style confidence score
        
        Args:
            design: Visual design to evaluate
        
        Returns:
            Style confidence score with weak areas and recommendations
        """
        return self.confidence_scorer.score_design(design)
    
    def optimize_color_palette(
        self,
        design: VisualDesignOutput
    ) -> VisualDesignOutput:
        """
        Optimize color palette for material and era
        
        Args:
            design: Design to optimize
        
        Returns:
            Design with optimized color palette
        """
        optimized_palette = self.color_optimizer.optimize_palette(
            design.color_palette,
            design.material_constraints.material_type
        )
        design.color_palette = optimized_palette
        return design
    
    def query_knowledge(
        self,
        query: str,
        domain: Optional[str] = None,
        top_k: int = 5
    ) -> List[dict]:
        """
        Query visual design knowledge base
        
        Args:
            query: Search query
            domain: Filter by 'apparel' or 'game_art' (None for all)
            top_k: Number of results
        
        Returns:
            List of relevant knowledge entries
        
        Example:
            >>> results = engine.query_knowledge(
            ...     "1990s neon colorways",
            ...     domain="apparel",
            ...     top_k=3
            ... )
        """
        return self.knowledge_base.search(query, top_k=top_k, domain=domain)
    
    def get_statistics(self) -> dict:
        """
        Get engine statistics
        
        Returns:
            Statistics about knowledge base and generation activity
        """
        kb_stats = self.knowledge_base.get_statistics()
        
        return {
            "designs_generated": self.designs_generated,
            "knowledge_base": kb_stats,
            "agents": {
                "apparel_designer": "RetroApparelDesigner",
                "game_artist": "GameCoverArtistAgent",
                "color_optimizer": "ColorPaletteOptimizer",
                "typography_styler": "TypographyStylerAgent",
                "motif_engine": "MotifCompositionEngine",
                "texture_agent": "TextureTreatmentAgent",
                "exporter": "MultiFormatExporter",
                "confidence_scorer": "StyleConfidenceScorer"
            }
        }
    
    def validate_design_export(
        self,
        design: VisualDesignOutput,
        output_format: str
    ) -> dict:
        """
        Validate design meets export requirements
        
        Args:
            design: Design to validate
            output_format: Target export format
        
        Returns:
            Validation results with issues and warnings
        """
        from .schemas import OutputFormat
        
        format_enum = OutputFormat(output_format)
        return self.exporter.validate_export_requirements(design, format_enum)
    
    # Convenience methods for specific design types
    
    def create_magic_johnson_shirt(
        self,
        drop_series: str = "legends_series",
        material: str = "cotton"
    ) -> VisualDesignOutput:
        """Quick method to create Magic Johnson T-shirt design"""
        from .schemas import ApparelDesignRequest, DropSeries, MaterialType, EmotionalTone, OutputFormat
        
        request = ApparelDesignRequest(
            athlete_name="Magic Johnson",
            drop_series=DropSeries(drop_series),
            emotional_tone=EmotionalTone.NOSTALGIA,
            material_type=MaterialType(material),
            cultural_callbacks=["Dream Team", "Showtime Lakers"],
            output_formats=[OutputFormat.CMYK_PRINT, OutputFormat.RGB_PREVIEW]
        )
        
        return self.generate_apparel_design(request)
    
    def create_16bit_game_cover(
        self,
        game_title: str,
        style: str = "super_famicom_16bit"
    ) -> VisualDesignOutput:
        """Quick method to create 16-bit game cover"""
        from .schemas import GameCoverDesignRequest, GameArtStyle, OutputFormat
        
        request = GameCoverDesignRequest(
            game_title=game_title,
            art_style=GameArtStyle(style),
            character_pose="dynamic action",
            output_formats=[OutputFormat.RGB_PREVIEW]
        )
        
        return self.generate_game_cover_design(request)
    
    def __repr__(self) -> str:
        return (
            f"VisualDesignEngine(designs_generated={self.designs_generated}, "
            f"knowledge_entries={len(self.knowledge_base.apparel_knowledge) + len(self.knowledge_base.game_art_knowledge)})"
        )
