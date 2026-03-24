"""
Typography Engine - Main orchestration system

Coordinates all typography intelligence agents and provides
a unified interface for typography operations.
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
import json
from datetime import datetime


class TypographyEngine:
    """
    Main engine that orchestrates all typography intelligence operations.
    
    Provides a unified interface to:
    - Font recommendations
    - Classification and analysis
    - Responsive generation
    - Branding consultation
    - Accessibility validation
    - Cultural analysis
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the Typography Engine.
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or self._default_config()
        self.initialized = False
        self._agents = {}
        
    def _default_config(self) -> Dict:
        """Default configuration for the engine."""
        return {
            'knowledge_base_path': Path(__file__).parent.parent / 'knowledge' / 'typography_bible.md',
            'cache_embeddings': True,
            'llm_provider': 'openai',
            'model': 'gpt-4',
            'temperature': 0.7,
            'max_tokens': 2000,
            'enable_logging': True,
        }
    
    def initialize(self):
        """Initialize all agents and load knowledge base."""
        if self.initialized:
            return
        
        # Import agents lazily
        from ..agents.typography_advisor import TypographyAdvisor
        from ..agents.font_classifier import FontClassifier
        from ..agents.responsive_generator import ResponsiveGenerator
        from ..agents.branding_consultant import BrandingConsultant
        from ..agents.font_generator import FontGenerator
        from ..agents.accessibility_validator import AccessibilityValidator
        from ..agents.knowledge_base import TypographyKnowledgeBase
        from ..agents.cultural_analyzer import CulturalAnalyzer
        
        # Initialize agents
        self._agents = {
            'advisor': TypographyAdvisor(self.config),
            'classifier': FontClassifier(self.config),
            'responsive': ResponsiveGenerator(self.config),
            'branding': BrandingConsultant(self.config),
            'generator': FontGenerator(self.config),
            'accessibility': AccessibilityValidator(self.config),
            'knowledge': TypographyKnowledgeBase(self.config),
            'cultural': CulturalAnalyzer(self.config),
        }
        
        self.initialized = True
        self._log("Typography Engine initialized successfully")
    
    def recommend_typography(
        self,
        brand_personality: str,
        target_audience: str,
        medium: str = "web",
        cultural_context: str = "global",
        accessibility_level: str = "AA"
    ) -> Dict[str, Any]:
        """
        Get comprehensive typography recommendations.
        
        Args:
            brand_personality: Description of brand personality
            target_audience: Target audience description
            medium: Medium (web, print, motion, ar_vr)
            cultural_context: Cultural context for recommendations
            accessibility_level: WCAG level (A, AA, AAA)
            
        Returns:
            Dictionary with recommendations including fonts, hierarchy, and rationale
        """
        self.initialize()
        
        # Get base recommendations
        recommendations = self._agents['advisor'].recommend(
            brand_personality=brand_personality,
            target_audience=target_audience,
            medium=medium,
            cultural_context=cultural_context
        )
        
        # Validate accessibility
        for font_type, font_info in recommendations.get('fonts', {}).items():
            validation = self._agents['accessibility'].validate_font_choice(
                font=font_info['name'],
                context=font_type,
                level=accessibility_level
            )
            font_info['accessibility'] = validation
        
        # Validate cultural appropriateness
        cultural_analysis = self._agents['cultural'].analyze(
            fonts=recommendations.get('fonts', {}),
            cultural_context=cultural_context,
            use_case=f"{medium} typography"
        )
        recommendations['cultural_analysis'] = cultural_analysis
        
        return recommendations
    
    def classify_font(
        self,
        font_name: str,
        attributes: Optional[Dict] = None,
        generate_schema: bool = True
    ) -> Dict[str, Any]:
        """
        Classify and analyze a font.
        
        Args:
            font_name: Name of the font
            attributes: Optional font attributes
            generate_schema: Whether to generate JSON schema
            
        Returns:
            Classification results with schema
        """
        self.initialize()
        
        result = self._agents['classifier'].classify(
            font_name=font_name,
            attributes=attributes
        )
        
        if generate_schema:
            result['schema'] = self._agents['classifier'].generate_schema(result)
        
        return result
    
    def generate_responsive_system(
        self,
        font: str,
        brand: Optional[str] = None,
        breakpoints: Optional[Dict] = None,
        hierarchy: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate responsive typography system.
        
        Args:
            font: Primary font name
            brand: Optional brand name for context
            breakpoints: Custom breakpoints
            hierarchy: Typography hierarchy specification
            
        Returns:
            Complete responsive system with CSS
        """
        self.initialize()
        
        return self._agents['responsive'].generate_responsive_system(
            font=font,
            brand=brand,
            breakpoints=breakpoints,
            hierarchy=hierarchy
        )
    
    def create_brand_system(
        self,
        brand_name: str,
        industry: str,
        values: List[str],
        touchpoints: List[str],
        cultural_markets: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create complete brand typography system.
        
        Args:
            brand_name: Name of the brand
            industry: Industry/sector
            values: Brand values
            touchpoints: Brand touchpoints (logo, web, print, etc.)
            cultural_markets: Target cultural markets
            
        Returns:
            Complete brand typography system
        """
        self.initialize()
        
        system = self._agents['branding'].create_brand_system(
            brand_name=brand_name,
            industry=industry,
            values=values,
            touchpoints=touchpoints
        )
        
        # Validate for cultural markets if specified
        if cultural_markets:
            for market in cultural_markets:
                analysis = self._agents['cultural'].analyze(
                    fonts=system.get('fonts', {}),
                    cultural_context=market,
                    use_case=f"{brand_name} branding"
                )
                system.setdefault('cultural_validation', {})[market] = analysis
        
        return system
    
    def generate_custom_font(
        self,
        prompt: str,
        variable_axes: Optional[List[str]] = None,
        cultural_scripts: Optional[List[str]] = None,
        export_format: str = "woff2"
    ) -> Dict[str, Any]:
        """
        Generate custom AI-driven font.
        
        Args:
            prompt: Description of desired font
            variable_axes: Axes for variable font
            cultural_scripts: Scripts to support
            export_format: Export format (woff2, ttf, otf)
            
        Returns:
            Generated font info and export path
        """
        self.initialize()
        
        return self._agents['generator'].generate_from_prompt(
            prompt=prompt,
            variable_axes=variable_axes,
            cultural_scripts=cultural_scripts,
            export_format=export_format
        )
    
    def validate_accessibility(
        self,
        font: str,
        size: float,
        line_height: float,
        color: str,
        background: str,
        context: str = "body",
        level: str = "AA"
    ) -> Dict[str, Any]:
        """
        Validate typography for accessibility.
        
        Args:
            font: Font name
            size: Font size in pt or px
            line_height: Line height multiplier
            color: Text color (hex)
            background: Background color (hex)
            context: Context (body, heading, caption)
            level: WCAG level (A, AA, AAA)
            
        Returns:
            Validation results with recommendations
        """
        self.initialize()
        
        return self._agents['accessibility'].validate(
            font=font,
            size=size,
            line_height=line_height,
            color=color,
            background=background,
            context=context,
            level=level
        )
    
    def query_knowledge(
        self,
        query: str,
        include_history: bool = False,
        include_examples: bool = True
    ) -> Dict[str, Any]:
        """
        Query the Typography Bible knowledge base.
        
        Args:
            query: Natural language query
            include_history: Include historical context
            include_examples: Include examples
            
        Returns:
            Query results with relevant information
        """
        self.initialize()
        
        return self._agents['knowledge'].query(
            query=query,
            include_history=include_history,
            include_examples=include_examples
        )
    
    def analyze_cultural_fit(
        self,
        font: str,
        cultural_context: str,
        use_case: str
    ) -> Dict[str, Any]:
        """
        Analyze cultural appropriateness of font choice.
        
        Args:
            font: Font name
            cultural_context: Cultural context/market
            use_case: Use case description
            
        Returns:
            Cultural analysis with warnings and recommendations
        """
        self.initialize()
        
        return self._agents['cultural'].analyze(
            font=font,
            cultural_context=cultural_context,
            use_case=use_case
        )
    
    def get_agent(self, agent_name: str):
        """
        Get direct access to a specific agent.
        
        Args:
            agent_name: Name of agent (advisor, classifier, etc.)
            
        Returns:
            Agent instance
        """
        self.initialize()
        return self._agents.get(agent_name)
    
    def _log(self, message: str):
        """Log message if logging is enabled."""
        if self.config.get('enable_logging'):
            timestamp = datetime.now().isoformat()
            print(f"[{timestamp}] TypographyEngine: {message}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics."""
        return {
            'initialized': self.initialized,
            'agents_loaded': len(self._agents),
            'config': self.config,
            'available_agents': list(self._agents.keys()) if self.initialized else []
        }
