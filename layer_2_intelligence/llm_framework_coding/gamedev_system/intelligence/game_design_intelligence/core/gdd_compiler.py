"""Game Design Document compiler."""

from datetime import datetime
from .game_schema import GameDesignSchema, GameDesignDocument, GDDSection


class GDDCompiler:
    """Compiles Game Design Documents from schemas."""
    
    def compile(self, design: GameDesignSchema) -> GameDesignDocument:
        """Compile a complete GDD from design schema."""
        sections = [
            self._create_overview_section(design),
            self._create_mechanics_section(design),
            self._create_narrative_section(design),
            self._create_technical_section(design),
            self._create_development_section(design)
        ]
        
        return GameDesignDocument(
            game_design=design,
            sections=sections,
            version="1.0.0",
            last_updated=datetime.now().isoformat(),
            contributors=["Game Design Intelligence System"]
        )
    
    def _create_overview_section(self, design: GameDesignSchema) -> GDDSection:
        """Create overview section."""
        content = f"""
# {design.game_title}

## Concept
{design.concept}

## Genre
Primary: {design.genre}
Secondary: {', '.join(str(g) for g in design.subgenres)}

## Target Audience
{design.target_audience}

## Platform
{design.target_platform} ({design.target_console or 'Modern'})
"""
        return GDDSection(title="Overview", content=content, order=1)
    
    def _create_mechanics_section(self, design: GameDesignSchema) -> GDDSection:
        """Create mechanics section."""
        content = f"""
# Core Mechanics

## Core Loop
{' → '.join(design.core_loop)}

## Player Agency
Score: {design.player_agency:.2f}

## Emergence Potential
Score: {design.emergence_potential:.2f}
"""
        return GDDSection(title="Mechanics", content=content, order=2)
    
    def _create_narrative_section(self, design: GameDesignSchema) -> GDDSection:
        """Create narrative section."""
        content = f"""
# Narrative Design

## Structure
{design.narrative_structure}

## Story Beats
{chr(10).join(f'- {beat}' for beat in design.story_beats)}
"""
        return GDDSection(title="Narrative", content=content, order=3)
    
    def _create_technical_section(self, design: GameDesignSchema) -> GDDSection:
        """Create technical specifications section."""
        content = "# Technical Specifications\n\n"
        if design.hardware_specs:
            content += f"## Hardware Target\n{design.hardware_specs.console_name}\n"
        return GDDSection(title="Technical", content=content, order=4)
    
    def _create_development_section(self, design: GameDesignSchema) -> GDDSection:
        """Create development plan section."""
        content = f"""
# Development Plan

## Team
Size: {design.team_size} members

## Timeline
{design.timeline_months} months

## Budget Category
{design.budget_category}
"""
        return GDDSection(title="Development", content=content, order=5)
