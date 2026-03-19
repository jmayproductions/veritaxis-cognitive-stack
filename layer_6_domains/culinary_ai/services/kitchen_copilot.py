"""
Kitchen Copilot - Natural Language Interface for Recipe Search
Acts as an intelligent assistant for all culinary queries
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import re
import logging

from services.recipe_search import (
    RecipeSearchService,
    SearchMode,
    SearchFilters,
    SkillLevel,
    DietaryRestriction
)
from engines.rag_engine import RAGEngine, RAGQuery, RetrievalStrategy

logger = logging.getLogger(__name__)


@dataclass
class CopilotResponse:
    """Structured response from Kitchen Copilot"""
    answer: str
    recipes: List[Dict[str, Any]]
    suggestions: List[str]
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "answer": self.answer,
            "recipes": self.recipes,
            "suggestions": self.suggestions,
            "metadata": self.metadata
        }


class QueryIntent:
    """Detected intent from user query"""
    RECIPE_SEARCH = "recipe_search"
    INGREDIENT_QUERY = "ingredient_query"
    TECHNIQUE_QUESTION = "technique_question"
    MEAL_PLANNING = "meal_planning"
    SUBSTITUTION = "substitution"
    PAIRING = "pairing"
    GENERAL_QUESTION = "general_question"


class KitchenCopilot:
    """
    Intelligent kitchen assistant that understands natural language queries
    and provides relevant recipe recommendations, cooking advice, and culinary knowledge
    """
    
    def __init__(self):
        self.rag = RAGEngine()
        self.search_service = RecipeSearchService(self.rag)
        self.logger = logging.getLogger(__name__)
    
    def ask(self, query: str, user_context: Optional[Dict] = None) -> CopilotResponse:
        """
        Main interface - answer any culinary question
        
        Args:
            query: Natural language question from user
            user_context: Optional user preferences (skill level, dietary restrictions, etc.)
            
        Returns:
            CopilotResponse with answer, recipes, and suggestions
        """
        try:
            # Detect query intent
            intent = self._detect_intent(query)
            
            # Parse query parameters
            params = self._parse_query(query, user_context)
            
            # Route to appropriate handler
            if intent == QueryIntent.RECIPE_SEARCH:
                return self._handle_recipe_search(query, params)
            elif intent == QueryIntent.INGREDIENT_QUERY:
                return self._handle_ingredient_query(query, params)
            elif intent == QueryIntent.TECHNIQUE_QUESTION:
                return self._handle_technique_question(query, params)
            elif intent == QueryIntent.SUBSTITUTION:
                return self._handle_substitution(query, params)
            elif intent == QueryIntent.MEAL_PLANNING:
                return self._handle_meal_planning(query, params)
            elif intent == QueryIntent.PAIRING:
                return self._handle_pairing(query, params)
            else:
                return self._handle_general_question(query, params)
                
        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            return CopilotResponse(
                answer=f"I encountered an error processing your question: {str(e)}",
                recipes=[],
                suggestions=["Try rephrasing your question", "Ask about a specific recipe or ingredient"],
                metadata={"error": str(e)}
            )
    
    def _detect_intent(self, query: str) -> str:
        """Detect user intent from query"""
        query_lower = query.lower()
        
        # Recipe search patterns
        if any(word in query_lower for word in ['recipe', 'make', 'cook', 'prepare', 'dish']):
            return QueryIntent.RECIPE_SEARCH
        
        # Ingredient-based queries
        if any(word in query_lower for word in ['have', 'using', 'with', 'ingredients', 'leftover']):
            return QueryIntent.INGREDIENT_QUERY
        
        # Technique questions
        if any(word in query_lower for word in ['how to', 'technique', 'method', 'way to', 'properly']):
            return QueryIntent.TECHNIQUE_QUESTION
        
        # Substitutions
        if any(word in query_lower for word in ['substitute', 'replace', 'instead of', 'alternative', 'out of']):
            return QueryIntent.SUBSTITUTION
        
        # Meal planning
        if any(word in query_lower for word in ['plan', 'week', 'meal prep', 'menu', 'schedule']):
            return QueryIntent.MEAL_PLANNING
        
        # Pairing questions
        if any(word in query_lower for word in ['pair', 'goes with', 'complement', 'match']):
            return QueryIntent.PAIRING
        
        return QueryIntent.GENERAL_QUESTION
    
    def _parse_query(self, query: str, user_context: Optional[Dict]) -> Dict[str, Any]:
        """Extract parameters from natural language query"""
        params = {
            "filters": SearchFilters(),
            "ingredients": [],
            "techniques": [],
            "cuisines": [],
            "time_constraint": None,
            "skill_level": None,
            "dietary": []
        }
        
        query_lower = query.lower()
        
        # Extract time constraints
        time_match = re.search(r'(\d+)\s*(minute|min|hour|hr)', query_lower)
        if time_match:
            value = int(time_match.group(1))
            unit = time_match.group(2)
            if 'hour' in unit or 'hr' in unit:
                value *= 60
            params["time_constraint"] = value
            params["filters"].max_time_minutes = value
        
        # Extract skill level
        for level in SkillLevel:
            if level.value in query_lower:
                params["skill_level"] = level
                params["filters"].skill_level = level
                break
        
        # Extract dietary restrictions
        for restriction in DietaryRestriction:
            if restriction.value.replace("_", " ") in query_lower or restriction.value in query_lower:
                params["dietary"].append(restriction)
                params["filters"].dietary_restrictions.append(restriction)
        
        # Extract cuisine types (common cuisines)
        cuisines = ['italian', 'french', 'chinese', 'japanese', 'thai', 'indian', 'mexican', 
                   'mediterranean', 'greek', 'spanish', 'korean', 'vietnamese']
        for cuisine in cuisines:
            if cuisine in query_lower:
                params["cuisines"].append(cuisine)
                params["filters"].cuisine_type = cuisine
                break
        
        # Merge with user context if provided
        if user_context:
            if "skill_level" in user_context and not params["skill_level"]:
                params["skill_level"] = SkillLevel(user_context["skill_level"])
            if "dietary_restrictions" in user_context:
                for restriction in user_context["dietary_restrictions"]:
                    if restriction not in params["dietary"]:
                        params["dietary"].append(DietaryRestriction(restriction))
        
        return params
    
    def _handle_recipe_search(self, query: str, params: Dict) -> CopilotResponse:
        """Handle recipe search queries"""
        # Perform search
        results = self.search_service.search_recipes(
            query=query,
            mode=SearchMode.SEMANTIC,

            max_results=10
        )
        
        # Generate response
        if results:
            answer = f"I found {len(results)} recipes for you. "
            if params["time_constraint"]:
                answer += f"All take under {params['time_constraint']} minutes. "
            if params["dietary"]:
                restrictions = ", ".join([d.value.replace("_", " ") for d in params["dietary"]])
                answer += f"Filtered for {restrictions}. "
            
            answer += f"The top recommendation is '{results[0].recipe_name}' from {results[0].source}."
        else:
            answer = "I couldn't find any recipes matching your criteria. Try broadening your search."
        
        suggestions = [
            "Show me more details about the first recipe",
            "Find similar recipes",
            "Suggest ingredient substitutions"
        ]
        
        return CopilotResponse(
            answer=answer,
            recipes=[r.to_dict() for r in results],
            suggestions=suggestions,
            metadata={"intent": "recipe_search", "result_count": len(results)}
        )
    
    def _handle_ingredient_query(self, query: str, params: Dict) -> CopilotResponse:
        """Handle 'what can I make with...' type queries"""
        # Extract ingredient mentions from query
        # Simple approach - words after "with", "using", "have"
        ingredients = self._extract_ingredients_from_text(query)
        
        if not ingredients:
            return CopilotResponse(
                answer="I didn't catch which ingredients you have. Could you list them? Example: 'I have chicken, garlic, and tomatoes'",
                recipes=[],
                suggestions=["List your ingredients clearly", "Try a different search"],
                metadata={"intent": "ingredient_query"}
            )
        
        # Search by ingredients
        ingredient_str = ", ".join(ingredients)
        results = self.search_service.search_recipes(
            query=ingredient_str,
            mode=SearchMode.INGREDIENT,

            max_results=10
        )
        
        answer = f"With {ingredient_str}, you can make: "
        if results:
            top_3 = [r.recipe_name for r in results[:3]]
            answer += ", ".join(top_3) + ", and more!"
        else:
            answer = f"I couldn't find specific recipes using {ingredient_str}. Try a general search instead."
        
        return CopilotResponse(
            answer=answer,
            recipes=[r.to_dict() for r in results],
            suggestions=[
                "Show me the easiest recipe",
                "Find recipes using only these ingredients",
                "Suggest additional ingredients to add"
            ],
            metadata={"intent": "ingredient_query", "ingredients": ingredients}
        )
    
    def _handle_technique_question(self, query: str, params: Dict) -> CopilotResponse:
        """Handle cooking technique questions"""
        # Search in techniques collection
        rag_query = RAGQuery(
            query_text=query,
            max_results=3,
            strategy=RetrievalStrategy.SEMANTIC,

        )
        
        technique_result = self.rag.retrieve(rag_query)
        
        if technique_result.documents:
            # Get first result as main answer
            main_result = technique_result.documents[0]
            answer = main_result.content[:500] + "..."
            
            # Find recipes using this technique
            recipes = self.search_service.search_recipes(
                query=query,
                mode=SearchMode.TECHNIQUE,
                max_results=5
            )
        else:
            answer = "I don't have specific information about that technique. Let me search for recipes that might help."
            recipes = self.search_service.search_recipes(query, max_results=5)
        
        return CopilotResponse(
            answer=answer,
            recipes=[r.to_dict() for r in recipes],
            suggestions=[
                "Show me beginner-friendly recipes using this technique",
                "What equipment do I need?",
                "Are there similar techniques?"
            ],
            metadata={"intent": "technique_question"}
        )
    
    def _handle_substitution(self, query: str, params: Dict) -> CopilotResponse:
        """Handle ingredient substitution questions"""
        # Use RAG to find substitution advice
        rag_query = RAGQuery(
            query_text=query + " ingredient substitution alternatives",
            max_results=5,
            strategy=RetrievalStrategy.SEMANTIC
        )
        
        rag_result = self.rag.retrieve(rag_query)
        
        answer = "Here are some substitution options: "
        if rag_result.documents:
            # Extract substitution info from results
            answer += rag_result.documents[0].content[:300] + "..."
        else:
            answer = "I don't have specific substitution information. Try searching for recipes without that ingredient."
        
        return CopilotResponse(
            answer=answer,
            recipes=[],
            suggestions=[
                "Find recipes without this ingredient",
                "Show me similar ingredients",
                "What's the difference in taste?"
            ],
            metadata={"intent": "substitution"}
        )
    
    def _handle_meal_planning(self, query: str, params: Dict) -> CopilotResponse:
        """Handle meal planning requests"""
        # Extract duration (week, days, etc.)
        duration_match = re.search(r'(\d+)\s*(day|week|meal)', query.lower())
        num_meals = 7  # Default to week
        if duration_match:
            value = int(duration_match.group(1))
            unit = duration_match.group(2)
            if 'week' in unit:
                num_meals = value * 7
            elif 'day' in unit:
                num_meals = value
            else:
                num_meals = value
        
        # Get diverse recipes
        results = self.search_service.search_recipes(
            query=query,
            mode=SearchMode.HYBRID,

            max_results=num_meals
        )
        
        answer = f"Here's a meal plan with {len(results)} recipes. "
        answer += "I've selected a variety of cuisines and cooking methods to keep things interesting."
        
        return CopilotResponse(
            answer=answer,
            recipes=[r.to_dict() for r in results],
            suggestions=[
                "Generate a shopping list",
                "Show me prep-ahead options",
                "Adjust for different serving sizes"
            ],
            metadata={"intent": "meal_planning", "num_meals": num_meals}
        )
    
    def _handle_pairing(self, query: str, params: Dict) -> CopilotResponse:
        """Handle food/wine pairing questions"""
        rag_query = RAGQuery(
            query_text=query + " pairing recommendation",
            max_results=5,
            strategy=RetrievalStrategy.SEMANTIC
        )
        
        rag_result = self.rag.retrieve(rag_query)
        
        answer = "Based on flavor profiles, here are some pairing suggestions: "
        if rag_result.documents:
            answer += rag_result.documents[0].content[:300] + "..."
        else:
            answer = "I don't have specific pairing information. Try searching for complementary flavors."
        
        return CopilotResponse(
            answer=answer,
            recipes=[],
            suggestions=[
                "Show me recipes with these flavors",
                "What wines pair well?",
                "Suggest side dishes"
            ],
            metadata={"intent": "pairing"}
        )
    
    def _handle_general_question(self, query: str, params: Dict) -> CopilotResponse:
        """Handle general culinary questions"""
        # Use RAG to find relevant information
        rag_query = RAGQuery(
            query_text=query,
            max_results=5,
            strategy=RetrievalStrategy.SEMANTIC
        )
        
        rag_result = self.rag.retrieve(rag_query)
        
        if rag_result.documents:
            answer = rag_result.documents[0].content[:400] + "..."
            
            # Also get related recipes
            recipes = self.search_service.search_recipes(
                query=query,
                max_results=3
            )
        else:
            answer = "I'm not sure about that. Could you rephrase your question or ask about a specific recipe, ingredient, or technique?"
            recipes = []
        
        return CopilotResponse(
            answer=answer,
            recipes=[r.to_dict() for r in recipes],
            suggestions=[
                "Ask about a specific cooking technique",
                "Search for recipes",
                "Ask about ingredient substitutions"
            ],
            metadata={"intent": "general_question"}
        )
    
    def _extract_ingredients_from_text(self, text: str) -> List[str]:
        """Extract ingredient names from natural language text"""
        # Simple approach - look for words after trigger phrases
        trigger_phrases = ['have', 'using', 'with', 'got']
        
        ingredients = []
        text_lower = text.lower()
        
        for phrase in trigger_phrases:
            if phrase in text_lower:
                # Get text after the trigger phrase
                after_trigger = text_lower.split(phrase, 1)[1]
                # Split by common delimiters
                parts = re.split(r'[,;and]', after_trigger)
                for part in parts:
                    # Clean up and extract potential ingredient
                    ingredient = part.strip().split()[0] if part.strip() else ""
                    if ingredient and len(ingredient) > 2:
                        ingredients.append(ingredient)
        
        return ingredients[:10]  # Limit to 10 ingredients
