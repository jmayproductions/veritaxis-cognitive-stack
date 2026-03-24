"""
Typography Advisor Agent

AI-powered agent that recommends typography based on brand personality,
target audience, medium, and cultural context.
"""

from typing import Dict, List, Optional, Any
from ..core.knowledge_loader import KnowledgeLoader
from ..core.font_schema import FontCategory, FontSchema


class TypographyAdvisor:
    """
    Intelligent typography recommendation agent.
    
    Analyzes brand requirements and provides context-aware
    font recommendations with rationale.
    """
    
    def __init__(self, config: Dict):
        """Initialize typography advisor."""
        self.config = config
        self.knowledge = KnowledgeLoader(config['knowledge_base_path'])
        self.knowledge.load()
        
    def recommend(
        self,
        brand_personality: str,
        target_audience: str,
        medium: str = "web",
        cultural_context: str = "global"
    ) -> Dict[str, Any]:
        """
        Generate typography recommendations.
        
        Args:
            brand_personality: Brand personality description
            target_audience: Target audience description
            medium: Medium (web, print, motion, ar_vr)
            cultural_context: Cultural context
            
        Returns:
            Comprehensive recommendations with rationale
        """
        recommendations = {
            'timestamp': self._get_timestamp(),
            'input': {
                'brand_personality': brand_personality,
                'target_audience': target_audience,
                'medium': medium,
                'cultural_context': cultural_context
            },
            'fonts': {},
            'hierarchy': {},
            'rationale': {},
            'alternatives': []
        }
        
        # Analyze brand personality
        personality_traits = self._parse_personality(brand_personality)
        
        # Get primary font recommendation
        primary_font = self._recommend_primary_font(
            personality_traits, medium, cultural_context
        )
        recommendations['fonts']['primary'] = primary_font
        recommendations['rationale']['primary'] = self._explain_choice(
            primary_font, personality_traits, medium
        )
        
        # Get secondary font
        secondary_font = self._recommend_secondary_font(
            primary_font, personality_traits
        )
        recommendations['fonts']['secondary'] = secondary_font
        recommendations['rationale']['secondary'] = self._explain_choice(
            secondary_font, personality_traits, medium
        )
        
        # Build hierarchy
        recommendations['hierarchy'] = self._build_hierarchy(
            primary_font, secondary_font, medium
        )
        
        # Add alternatives
        recommendations['alternatives'] = self._get_alternatives(
            primary_font, personality_traits
        )
        
        # Add best practices
        recommendations['best_practices'] = self.knowledge.get_best_practices(medium)
        
        return recommendations
    
    def _parse_personality(self, personality: str) -> List[str]:
        """Parse personality description into traits."""
        # Map common descriptors to typography attributes
        trait_map = {
            'modern': ['clean', 'sans-serif', 'geometric'],
            'traditional': ['serif', 'elegant', 'classic'],
            'friendly': ['rounded', 'humanist', 'approachable'],
            'professional': ['neutral', 'clean', 'legible'],
            'innovative': ['variable', 'experimental', 'forward-thinking'],
            'luxury': ['high-contrast', 'elegant', 'sophisticated'],
            'bold': ['display', 'strong', 'impactful'],
            'playful': ['rounded', 'script', 'expressive'],
            'technical': ['monospace', 'precise', 'geometric'],
            'artisanal': ['handwritten', 'organic', 'craft'],
        }
        
        traits = []
        personality_lower = personality.lower()
        
        for key, values in trait_map.items():
            if key in personality_lower:
                traits.extend(values)
        
        return list(set(traits))
    
    def _recommend_primary_font(
        self, traits: List[str], medium: str, culture: str
    ) -> Dict[str, Any]:
        """Recommend primary font based on traits."""
        # Simplified recommendation logic
        # In production, this would use ML or more sophisticated rules
        
        font_recommendations = {
            ('sans-serif', 'modern', 'web'): {
                'name': 'Inter Variable',
                'category': 'sans-serif',
                'subfamily': 'neo-grotesque',
                'why': 'Clean, modern, optimized for web with variable axes'
            },
            ('serif', 'traditional'): {
                'name': 'Source Serif Variable',
                'category': 'serif',
                'subfamily': 'transitional',
                'why': 'Elegant, professional, variable for flexibility'
            },
            ('display', 'bold'): {
                'name': 'Bebas Neue',
                'category': 'display',
                'subfamily': 'condensed',
                'why': 'Strong, impactful, attention-grabbing'
            },
            ('rounded', 'friendly'): {
                'name': 'Montserrat',
                'category': 'sans-serif',
                'subfamily': 'geometric',
                'why': 'Friendly, approachable, versatile'
            },
        }
        
        # Find best match
        for key, font in font_recommendations.items():
            if any(trait in key for trait in traits):
                return font
        
        # Default recommendation
        return {
            'name': 'Roboto Flex',
            'category': 'sans-serif',
            'subfamily': 'geometric',
            'why': 'Versatile, accessible, variable font with wide browser support'
        }
    
    def _recommend_secondary_font(
        self, primary: Dict, traits: List[str]
    ) -> Dict[str, Any]:
        """Recommend complementary secondary font."""
        # Complement primary with contrasting category
        if primary['category'] == 'sans-serif':
            return {
                'name': 'Source Serif Pro',
                'category': 'serif',
                'subfamily': 'transitional',
                'why': 'Complements sans-serif with traditional elegance'
            }
        else:
            return {
                'name': 'Open Sans',
                'category': 'sans-serif',
                'subfamily': 'humanist',
                'why': 'Provides clarity and modern contrast to serif'
            }
    
    def _build_hierarchy(
        self, primary: Dict, secondary: Dict, medium: str
    ) -> Dict[str, Any]:
        """Build typography hierarchy."""
        hierarchy = {
            'headline': {
                'font': primary['name'],
                'weight': 700,
                'size': {'desktop': 48, 'mobile': 32},
                'line_height': 1.2
            },
            'subhead': {
                'font': primary['name'],
                'weight': 600,
                'size': {'desktop': 24, 'mobile': 20},
                'line_height': 1.3
            },
            'body': {
                'font': secondary['name'],
                'weight': 400,
                'size': {'desktop': 16, 'mobile': 14},
                'line_height': 1.5
            },
            'caption': {
                'font': secondary['name'],
                'weight': 400,
                'size': {'desktop': 12, 'mobile': 11},
                'line_height': 1.4
            }
        }
        
        return hierarchy
    
    def _explain_choice(
        self, font: Dict, traits: List[str], medium: str
    ) -> str:
        """Explain font choice rationale."""
        return (
            f"{font['name']} is recommended because: {font['why']}. "
            f"It aligns with traits: {', '.join(traits[:3])}. "
            f"Optimized for {medium} usage."
        )
    
    def _get_alternatives(
        self, primary: Dict, traits: List[str]
    ) -> List[Dict]:
        """Get alternative font recommendations."""
        alternatives_map = {
            'Inter Variable': ['Roboto Flex', 'IBM Plex Sans', 'Work Sans'],
            'Source Serif Variable': ['Merriweather', 'Crimson Pro', 'Lora'],
            'Bebas Neue': ['Oswald', 'Anton', 'Impact'],
            'Montserrat': ['Raleway', 'Poppins', 'Nunito']
        }
        
        alternatives = alternatives_map.get(primary['name'], ['Open Sans', 'Lato'])
        
        return [{'name': alt, 'reason': 'Similar characteristics and use cases'} 
                for alt in alternatives[:3]]
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_recommendation_by_industry(self, industry: str) -> Dict:
        """Get typography recommendations by industry."""
        industry_map = {
            'tech': {
                'personality': 'modern, innovative, professional',
                'fonts': ['Inter', 'Roboto', 'IBM Plex Sans']
            },
            'fashion': {
                'personality': 'elegant, bold, sophisticated',
                'fonts': ['Didot', 'Bodoni', 'Playfair Display']
            },
            'education': {
                'personality': 'friendly, approachable, clear',
                'fonts': ['Open Sans', 'Montserrat', 'Nunito']
            },
            'finance': {
                'personality': 'professional, trustworthy, traditional',
                'fonts': ['Georgia', 'Merriweather', 'Lora']
            },
            'creative': {
                'personality': 'bold, expressive, unique',
                'fonts': ['Bebas Neue', 'Oswald', 'Archivo Black']
            }
        }
        
        return industry_map.get(industry.lower(), industry_map['tech'])
