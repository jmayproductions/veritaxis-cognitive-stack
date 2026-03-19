"""
Recipe Search Service - Core RAG-powered search functionality
Supports semantic search, ingredient matching, and advanced filtering
"""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

from engines.rag_engine import RAGEngine, RAGQuery, RetrievalStrategy

logger = logging.getLogger(__name__)


class SearchMode(Enum):
    """Search modes for different query types"""
    SEMANTIC = "semantic"  # Natural language search
    INGREDIENT = "ingredient"  # Search by ingredients
    TECHNIQUE = "technique"  # Search by cooking technique
    CUISINE = "cuisine"  # Search by cuisine type
    HYBRID = "hybrid"  # Combination of multiple modes


class DietaryRestriction(Enum):
    """Common dietary restrictions"""
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    GLUTEN_FREE = "gluten_free"
    DAIRY_FREE = "dairy_free"
    NUT_FREE = "nut_free"
    KETO = "keto"
    PALEO = "paleo"
    LOW_CARB = "low_carb"


class SkillLevel(Enum):
    """Cooking skill levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    PROFESSIONAL = "professional"


@dataclass
class SearchFilters:
    """Advanced search filters"""
    max_time_minutes: Optional[int] = None
    min_time_minutes: Optional[int] = None
    skill_level: Optional[SkillLevel] = None
    dietary_restrictions: List[DietaryRestriction] = None
    cuisine_type: Optional[str] = None
    max_cost_per_serving: Optional[float] = None
    equipment_required: List[str] = None
    servings: Optional[int] = None
    
    def __post_init__(self):
        if self.dietary_restrictions is None:
            self.dietary_restrictions = []
        if self.equipment_required is None:
            self.equipment_required = []


@dataclass
class RecipeSearchResult:
    """Recipe search result with metadata"""
    recipe_name: str
    source: str
    relevance_score: float
    ingredients: List[str]
    cooking_time: Optional[int]
    difficulty: Optional[str]
    cuisine: Optional[str]
    techniques: List[str]
    summary: str
    full_content: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses"""
        return {
            "recipe_name": self.recipe_name,
            "source": self.source,
            "relevance_score": round(self.relevance_score, 3),
            "ingredients": self.ingredients,
            "cooking_time": self.cooking_time,
            "difficulty": self.difficulty,
            "cuisine": self.cuisine,
            "techniques": self.techniques,
            "summary": self.summary,
            "full_content": self.full_content
        }


class RecipeSearchService:
    """
    High-level recipe search service
    Wraps RAG engine with recipe-specific functionality
    """
    
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
        self.logger = logging.getLogger(__name__)
    
    def search_recipes(
        self,
        query: str,
        mode: SearchMode = SearchMode.SEMANTIC,
        filters: Optional[SearchFilters] = None,
        max_results: int = 10
    ) -> List[RecipeSearchResult]:
        """
        Main search interface - supports multiple search modes
        
        Args:
            query: Natural language query or structured search terms
            mode: Search mode (semantic, ingredient, technique, etc.)
            filters: Optional advanced filters
            max_results: Maximum number of results to return
            
        Returns:
            List of RecipeSearchResult objects
        """
        try:
            if mode == SearchMode.SEMANTIC:
                return self._semantic_search(query, filters, max_results)
            elif mode == SearchMode.INGREDIENT:
                return self._ingredient_search(query, filters, max_results)
            elif mode == SearchMode.TECHNIQUE:
                return self._technique_search(query, filters, max_results)
            elif mode == SearchMode.CUISINE:
                return self._cuisine_search(query, filters, max_results)
            elif mode == SearchMode.HYBRID:
                return self._hybrid_search(query, filters, max_results)
            else:
                raise ValueError(f"Unknown search mode: {mode}")
                
        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            return []
    
    def _semantic_search(
        self,
        query: str,
        filters: Optional[SearchFilters],
        max_results: int
    ) -> List[RecipeSearchResult]:
        """Natural language semantic search"""
        # Build enhanced query with filters
        enhanced_query = self._build_enhanced_query(query, filters)
        
        # Create RAGQuery object
        rag_query = RAGQuery(
            query_text=enhanced_query,
            max_results=max_results,
            strategy=RetrievalStrategy.SEMANTIC,

        )
        
        # Use RAG engine for semantic retrieval
        rag_result = self.rag.retrieve(rag_query)
        
        return self._parse_rag_results(rag_result.documents)
    
    def _ingredient_search(
        self,
        ingredients: str,
        filters: Optional[SearchFilters],
        max_results: int
    ) -> List[RecipeSearchResult]:
        """Search recipes by ingredient list"""
        # Parse ingredient list
        ingredient_list = [i.strip() for i in ingredients.split(",")]
        
        # Build query focusing on ingredients
        query = f"Find recipes using these ingredients: {', '.join(ingredient_list)}"
        
        if filters and filters.dietary_restrictions:
            restrictions = ", ".join([r.value for r in filters.dietary_restrictions])
            query += f". Must be {restrictions}."
        
        rag_query = RAGQuery(
            query_text=query,
            max_results=max_results,
            strategy=RetrievalStrategy.SEMANTIC,

        )
        
        rag_result = self.rag.retrieve(rag_query)
        
        return self._parse_rag_results(rag_result.documents)
    
    def _technique_search(
        self,
        technique: str,
        filters: Optional[SearchFilters],
        max_results: int
    ) -> List[RecipeSearchResult]:
        """Search recipes by cooking technique"""
        query = f"Find recipes that use the {technique} cooking technique"
        
        # Search for recipes using this technique
        rag_query = RAGQuery(
            query_text=query,
            max_results=max_results,
            strategy=RetrievalStrategy.SEMANTIC,

        )
        
        rag_result = self.rag.retrieve(rag_query)
        
        return self._parse_rag_results(rag_result.documents)
    
    def _cuisine_search(
        self,
        cuisine: str,
        filters: Optional[SearchFilters],
        max_results: int
    ) -> List[RecipeSearchResult]:
        """Search recipes by cuisine type"""
        query = f"Find {cuisine} cuisine recipes"
        
        if filters:
            if filters.skill_level:
                query += f" suitable for {filters.skill_level.value} cooks"
            if filters.max_time_minutes:
                query += f" that take under {filters.max_time_minutes} minutes"
        
        rag_query = RAGQuery(
            query_text=query,
            max_results=max_results,
            strategy=RetrievalStrategy.SEMANTIC,

        )
        
        rag_result = self.rag.retrieve(rag_query)
        
        return self._parse_rag_results(rag_result.documents)
    
    def _hybrid_search(
        self,
        query: str,
        filters: Optional[SearchFilters],
        max_results: int
    ) -> List[RecipeSearchResult]:
        """Hybrid search combining multiple signals"""
        # Perform semantic search
        semantic_results = self._semantic_search(query, filters, max_results)
        
        # If query mentions ingredients, also do ingredient search
        if any(word in query.lower() for word in ['using', 'with', 'have', 'ingredient']):
            ingredient_results = self._ingredient_search(query, filters, max_results // 2)
            semantic_results.extend(ingredient_results)
        
        # Deduplicate and re-rank by relevance score
        seen = set()
        unique_results = []
        for result in sorted(semantic_results, key=lambda x: x.relevance_score, reverse=True):
            if result.recipe_name not in seen:
                seen.add(result.recipe_name)
                unique_results.append(result)
        
        return unique_results[:max_results]
    
    def _build_enhanced_query(self, query: str, filters: Optional[SearchFilters]) -> str:
        """Build enhanced query with filter constraints"""
        enhanced = query
        
        if not filters:
            return enhanced
        
        if filters.max_time_minutes:
            enhanced += f" (under {filters.max_time_minutes} minutes)"
        
        if filters.skill_level:
            enhanced += f" ({filters.skill_level.value} level)"
        
        if filters.dietary_restrictions:
            restrictions = ", ".join([r.value.replace("_", " ") for r in filters.dietary_restrictions])
            enhanced += f" ({restrictions})"
        
        if filters.cuisine_type:
            enhanced += f" ({filters.cuisine_type} cuisine)"
        
        return enhanced
    
    def _parse_rag_results(self, rag_results: List) -> List[RecipeSearchResult]:
        """Parse RAG engine results into RecipeSearchResult objects"""
        parsed_results = []
        
        for result in rag_results:
            try:
                # Handle both Document objects and dict results
                if hasattr(result, 'content'):
                    # It's a Document object
                    content = result.content
                    metadata = result.metadata if hasattr(result, 'metadata') else {}
                    score = result.score if hasattr(result, 'score') else 0.8
                else:
                    # It's a dict
                    content = result.get("content", "")
                    metadata = result.get("metadata", {})
                    score = result.get("score", 0.0)
                
                # Parse recipe information from content
                recipe_result = RecipeSearchResult(
                    recipe_name=metadata.get("title", "Unknown Recipe"),
                    source=metadata.get("source", "Unknown"),
                    relevance_score=score,
                    ingredients=self._extract_ingredients(content),
                    cooking_time=metadata.get("cooking_time"),
                    difficulty=metadata.get("difficulty"),
                    cuisine=metadata.get("cuisine"),
                    techniques=metadata.get("techniques", []),
                    summary=self._generate_summary(content),
                    full_content=content
                )
                
                parsed_results.append(recipe_result)
                
            except Exception as e:
                self.logger.warning(f"Failed to parse result: {e}")
                continue
        
        return parsed_results
    
    def _extract_ingredients(self, content: str) -> List[str]:
        """Extract ingredient list from recipe content"""
        # Simple extraction - look for common patterns
        ingredients = []
        lines = content.split("\n")
        
        in_ingredient_section = False
        for line in lines:
            line_lower = line.lower().strip()
            
            # Detect ingredient section
            if "ingredient" in line_lower:
                in_ingredient_section = True
                continue
            
            # Stop at next section
            if in_ingredient_section and any(word in line_lower for word in ["instruction", "direction", "method", "step"]):
                break
            
            # Extract ingredients (lines starting with -, *, or numbers)
            if in_ingredient_section and line.strip():
                if line.strip()[0] in ['-', '*', '•'] or line.strip()[0].isdigit():
                    ingredients.append(line.strip().lstrip('-*•0123456789. '))
        
        return ingredients[:20]  # Limit to 20 ingredients
    
    def _generate_summary(self, content: str, max_length: int = 200) -> str:
        """Generate a short summary of the recipe"""
        # Take first paragraph or first N characters
        paragraphs = content.split("\n\n")
        if paragraphs:
            summary = paragraphs[0]
            if len(summary) > max_length:
                summary = summary[:max_length].rsplit(' ', 1)[0] + "..."
            return summary
        return content[:max_length] + "..."


# Convenience function for quick searches
def quick_search(query: str, max_results: int = 5) -> List[Dict]:
    """Quick search function for simple use cases"""
    rag = RAGEngine()
    service = RecipeSearchService(rag)
    results = service.search_recipes(query, max_results=max_results)
    return [r.to_dict() for r in results]
