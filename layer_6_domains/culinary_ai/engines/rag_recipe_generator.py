"""
RAG-Powered Recipe Generator
Uses retrieval-augmented generation for intelligent recipe creation.
"""

from engines.rag_engine import RAGEngine, RAGQuery, RetrievalStrategy, KnowledgeType
from core.schemas.canon import CuisineAnchor
from typing import Dict, Any, List, Optional
import json


class RAGRecipeGenerator:
    """
    S-Tier recipe generator using RAG for intelligent suggestions.
    Retrieves similar recipes, techniques, and pairings to guide generation.
    """
    
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
    
    def generate_recipe_with_context(self, 
                                     cuisine: str,
                                     main_ingredient: str,
                                     cooking_method: Optional[str] = None,
                                     skill_level: int = 5,
                                     dietary_restrictions: List[str] = None) -> Dict[str, Any]:
        """
        Generate recipe using RAG to pull relevant knowledge.
        
        Process:
        1. Retrieve similar recipes from knowledge base
        2. Retrieve relevant techniques
        3. Get flavor pairings for ingredients
        4. Augment context with retrieved knowledge
        5. Generate recipe with enhanced context
        """
        
        # Build context query
        query_parts = [main_ingredient, cuisine]
        if cooking_method:
            query_parts.append(cooking_method)
        
        query_text = " ".join(query_parts)
        
        # Retrieve recipes
        recipe_query = RAGQuery(
            query_text=query_text,
            strategy=RetrievalStrategy.HYBRID,
            knowledge_types=[KnowledgeType.RECIPE],
            cuisine_filter=cuisine,
            max_results=5,
            min_relevance=0.3,
            context={'skill_level': skill_level}
        )
        
        recipe_results = self.rag.retrieve(recipe_query)
        
        # Retrieve techniques
        technique_query = RAGQuery(
            query_text=f"{cooking_method if cooking_method else 'cooking'} {main_ingredient}",
            strategy=RetrievalStrategy.SEMANTIC,
            knowledge_types=[KnowledgeType.TECHNIQUE],
            max_results=3,
            min_relevance=0.4
        )
        
        technique_results = self.rag.retrieve(technique_query)
        
        # Retrieve pairings
        pairing_query = RAGQuery(
            query_text=f"{main_ingredient} pairings {cuisine}",
            strategy=RetrievalStrategy.HYBRID,
            knowledge_types=[KnowledgeType.PAIRING, KnowledgeType.INGREDIENT],
            max_results=5,
            min_relevance=0.3
        )
        
        pairing_results = self.rag.retrieve(pairing_query)
        
        # Build augmented context
        context = self._build_generation_context(
            main_ingredient=main_ingredient,
            cuisine=cuisine,
            cooking_method=cooking_method,
            skill_level=skill_level,
            recipe_examples=recipe_results.documents,
            techniques=technique_results.documents,
            pairings=pairing_results.documents
        )
        
        # Generate recipe (placeholder - in production, call LLM with context)
        recipe = self._generate_from_context(context, dietary_restrictions)
        
        return {
            'recipe': recipe,
            'context_used': {
                'recipes_referenced': len(recipe_results.documents),
                'techniques_used': len(technique_results.documents),
                'pairings_considered': len(pairing_results.documents)
            },
            'retrieval_stats': {
                'recipe_retrieval_ms': recipe_results.retrieval_time_ms,
                'technique_retrieval_ms': technique_results.retrieval_time_ms,
                'pairing_retrieval_ms': pairing_results.retrieval_time_ms
            }
        }
    
    def _build_generation_context(self,
                                   main_ingredient: str,
                                   cuisine: str,
                                   cooking_method: Optional[str],
                                   skill_level: int,
                                   recipe_examples: List,
                                   techniques: List,
                                   pairings: List) -> str:
        """Build rich context string for generation"""
        
        context_parts = [
            f"GENERATION REQUEST:",
            f"  Main Ingredient: {main_ingredient}",
            f"  Cuisine: {cuisine}",
            f"  Method: {cooking_method or 'flexible'}",
            f"  Skill Level: {skill_level}/10",
            "",
            "SIMILAR RECIPES IN KNOWLEDGE BASE:"
        ]
        
        for i, doc in enumerate(recipe_examples[:3], 1):
            context_parts.append(f"  {i}. {doc.title}")
            context_parts.append(f"     {doc.content[:150]}...")
            if hasattr(doc, 'ingredients'):
                context_parts.append(f"     Key ingredients: {', '.join(doc.ingredients[:5])}")
        
        if techniques:
            context_parts.append("\nRELEVANT TECHNIQUES:")
            for doc in techniques:
                context_parts.append(f"  - {doc.title}")
                context_parts.append(f"    {doc.content[:120]}...")
        
        if pairings:
            context_parts.append("\nFLAVOR PAIRINGS TO CONSIDER:")
            for doc in pairings:
                context_parts.append(f"  - {doc.title}")
                context_parts.append(f"    {doc.content}")
        
        return "\n".join(context_parts)
    
    def _generate_from_context(self, context: str, dietary_restrictions: List[str] = None) -> Dict[str, Any]:
        """
        Generate recipe from context.
        In production, this would call an LLM with the context.
        For now, returns a structured template.
        """
        
        return {
            'name': 'RAG-Generated Recipe',
            'description': 'Recipe generated using retrieved culinary knowledge',
            'context': context,
            'note': 'In production, this would be generated by LLM using the retrieved context',
            'dietary_considerations': dietary_restrictions or []
        }
    
    def suggest_similar_recipes(self, recipe_name: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Find similar recipes to a given recipe"""
        
        query = RAGQuery(
            query_text=recipe_name,
            strategy=RetrievalStrategy.SEMANTIC,
            knowledge_types=[KnowledgeType.RECIPE],
            max_results=max_results,
            min_relevance=0.4
        )
        
        results = self.rag.retrieve(query)
        
        return [
            {
                'name': doc.title,
                'cuisine': doc.cuisine,
                'similarity': doc.relevance_score,
                'ingredients': getattr(doc, 'ingredients', [])[:5],
                'techniques': getattr(doc, 'techniques', [])
            }
            for doc in results.documents
        ]
    
    def get_technique_guidance(self, technique_name: str) -> Dict[str, Any]:
        """Get detailed guidance for a specific technique"""
        
        query = RAGQuery(
            query_text=technique_name,
            strategy=RetrievalStrategy.HYBRID,
            knowledge_types=[KnowledgeType.TECHNIQUE],
            max_results=1,
            min_relevance=0.5
        )
        
        results = self.rag.retrieve(query)
        
        if results.documents:
            doc = results.documents[0]
            return {
                'technique': doc.title,
                'description': doc.content,
                'metadata': doc.metadata,
                'tags': doc.tags,
                'relevance': doc.relevance_score
            }
        
        return {'error': 'Technique not found in knowledge base'}
    
    def find_substitutions(self, ingredient: str) -> List[Dict[str, Any]]:
        """Find substitutions for an ingredient"""
        
        query = RAGQuery(
            query_text=f"substitute {ingredient}",
            strategy=RetrievalStrategy.KEYWORD,
            knowledge_types=[KnowledgeType.SUBSTITUTION],
            max_results=5,
            min_relevance=0.3
        )
        
        results = self.rag.retrieve(query)
        
        return [
            {
                'substitution': doc.title,
                'details': doc.content,
                'relevance': doc.relevance_score
            }
            for doc in results.documents
        ]
    
    def intelligent_recipe_search(self, 
                                  query: str,
                                  filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Intelligent recipe search with filters.
        Combines semantic understanding with structured filters.
        """
        
        cuisine_filter = filters.get('cuisine') if filters else None
        
        rag_query = RAGQuery(
            query_text=query,
            strategy=RetrievalStrategy.HYBRID,
            knowledge_types=[KnowledgeType.RECIPE],
            cuisine_filter=cuisine_filter,
            max_results=filters.get('max_results', 10) if filters else 10,
            min_relevance=0.3
        )
        
        results = self.rag.retrieve(rag_query)
        
        recipes = []
        for doc in results.documents:
            recipe_data = {
                'name': doc.title,
                'description': doc.content,
                'cuisine': doc.cuisine,
                'relevance': doc.relevance_score,
                'tags': doc.tags
            }
            
            # Add recipe-specific fields if available
            if hasattr(doc, 'ingredients'):
                recipe_data['ingredients'] = doc.ingredients
            if hasattr(doc, 'techniques'):
                recipe_data['techniques'] = doc.techniques
            if hasattr(doc, 'cooking_time'):
                recipe_data['cooking_time'] = doc.cooking_time
            
            recipes.append(recipe_data)
        
        return recipes


class RAGCookingAssistant:
    """
    Interactive cooking assistant powered by RAG.
    Answers cooking questions using retrieved knowledge.
    """
    
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
        self.conversation_history: List[str] = []
    
    def ask(self, question: str) -> Dict[str, Any]:
        """
        Ask a cooking question and get an answer based on retrieved knowledge.
        """
        
        # Determine question type and strategy
        if any(word in question.lower() for word in ['how', 'technique', 'method']):
            knowledge_types = [KnowledgeType.TECHNIQUE]
            strategy = RetrievalStrategy.SEMANTIC
        elif any(word in question.lower() for word in ['recipe', 'dish', 'make']):
            knowledge_types = [KnowledgeType.RECIPE]
            strategy = RetrievalStrategy.HYBRID
        elif any(word in question.lower() for word in ['substitute', 'replace', 'instead']):
            knowledge_types = [KnowledgeType.SUBSTITUTION]
            strategy = RetrievalStrategy.KEYWORD
        elif any(word in question.lower() for word in ['pair', 'goes with', 'combination']):
            knowledge_types = [KnowledgeType.PAIRING]
            strategy = RetrievalStrategy.SEMANTIC
        else:
            # General question - search all types
            knowledge_types = []
            strategy = RetrievalStrategy.HYBRID
        
        # Retrieve relevant knowledge
        query = RAGQuery(
            query_text=question,
            strategy=strategy,
            knowledge_types=knowledge_types,
            max_results=5,
            min_relevance=0.3
        )
        
        results = self.rag.retrieve(query)
        
        # Build answer from retrieved docs
        if results.documents:
            answer_parts = ["Based on culinary knowledge:\n"]
            
            for i, doc in enumerate(results.documents[:3], 1):
                answer_parts.append(f"\n{i}. {doc.title}")
                answer_parts.append(f"   {doc.content}")
                
                # Add relevant metadata
                if doc.metadata:
                    if 'science' in doc.metadata:
                        answer_parts.append(f"   Science: {doc.metadata['science']}")
                    if 'applications' in doc.metadata:
                        answer_parts.append(f"   Applications: {', '.join(doc.metadata['applications'])}")
            
            answer = "\n".join(answer_parts)
            
            # Store in history
            self.conversation_history.append(f"Q: {question}")
            self.conversation_history.append(f"A: {answer}")
            
            return {
                'question': question,
                'answer': answer,
                'sources': [
                    {'title': doc.title, 'type': doc.knowledge_type.value, 'relevance': doc.relevance_score}
                    for doc in results.documents
                ],
                'retrieval_time_ms': results.retrieval_time_ms
            }
        else:
            answer = 'I don\'t have specific knowledge about that in my culinary database.'
            # Store in history even for empty results
            self.conversation_history.append(f"Q: {question}")
            self.conversation_history.append(f"A: {answer}")
            
            return {
                'question': question,
                'answer': answer,
                'sources': [],
                'retrieval_time_ms': results.retrieval_time_ms
            }
    
    def get_conversation_history(self) -> List[str]:
        """Get full conversation history"""
        return self.conversation_history.copy()


if __name__ == "__main__":
    # Demo the RAG-powered systems
    from engines.rag_seeder import initialize_rag_system
    
    print("Initializing RAG system...")
    rag = initialize_rag_system()
    
    print("\n" + "="*60)
    print("RAG RECIPE GENERATOR DEMO")
    print("="*60)
    
    generator = RAGRecipeGenerator(rag)
    
    # Generate recipe with RAG context
    print("\nGenerating Italian pasta recipe with chicken...")
    result = generator.generate_recipe_with_context(
        cuisine="italian",
        main_ingredient="chicken",
        cooking_method="pan-searing",
        skill_level=6
    )
    
    print(f"\nRecipe: {result['recipe']['name']}")
    print(f"Context used: {result['context_used']}")
    print(f"\nRetrieval stats: {result['retrieval_stats']}")
    
    # Find similar recipes
    print("\n" + "-"*60)
    print("SIMILAR RECIPE SEARCH")
    print("-"*60)
    
    similar = generator.suggest_similar_recipes("pasta with cheese", max_results=3)
    print("\nSimilar recipes to 'pasta with cheese':")
    for recipe in similar:
        print(f"  - {recipe['name']} ({recipe['cuisine']}) - {recipe['similarity']:.2f}")
    
    # Get technique guidance
    print("\n" + "-"*60)
    print("TECHNIQUE GUIDANCE")
    print("-"*60)
    
    guidance = generator.get_technique_guidance("emulsification")
    print(f"\nTechnique: {guidance.get('technique', 'N/A')}")
    print(f"Description: {guidance.get('description', 'N/A')}")
    
    # Intelligent search
    print("\n" + "-"*60)
    print("INTELLIGENT RECIPE SEARCH")
    print("-"*60)
    
    recipes = generator.intelligent_recipe_search(
        "umami rich sauce",
        filters={'cuisine': 'japanese', 'max_results': 3}
    )
    print("\nRecipes for 'umami rich sauce' in Japanese cuisine:")
    for recipe in recipes:
        print(f"  - {recipe['name']} (relevance: {recipe['relevance']:.2f})")
    
    # Cooking assistant
    print("\n" + "="*60)
    print("RAG COOKING ASSISTANT DEMO")
    print("="*60)
    
    assistant = RAGCookingAssistant(rag)
    
    questions = [
        "How do I make an emulsion?",
        "What pairs well with tomato?",
        "How do I fix a broken sauce?"
    ]
    
    for question in questions:
        print(f"\nQ: {question}")
        response = assistant.ask(question)
        print(f"A: {response['answer'][:200]}...")
        print(f"   (Retrieved from {len(response['sources'])} sources in {response['retrieval_time_ms']:.1f}ms)")
