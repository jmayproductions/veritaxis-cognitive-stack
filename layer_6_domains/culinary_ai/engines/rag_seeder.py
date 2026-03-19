"""
RAG Knowledge Seeder - S-Tier Culinary Intelligence Database
Seeds the RAG system with high-quality recipe and cooking knowledge.
"""

from engines.rag_engine import (
    RAGEngine, KnowledgeType, RecipeKnowledge, 
    TechniqueKnowledge, KnowledgeDocument
)
from typing import Dict, Any, List
import json


class CulinaryKnowledgeSeeder:
    """Seeds RAG system with curated culinary knowledge"""
    
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
        
    def seed_all(self) -> Dict[str, int]:
        """Seed all knowledge categories"""
        counts = {
            'recipes': self.seed_recipes(),
            'techniques': self.seed_techniques(),
            'ingredients': self.seed_ingredient_knowledge(),
            'pairings': self.seed_flavor_pairings(),
            'substitutions': self.seed_substitutions(),
            'timing': self.seed_timing_knowledge(),
            'temperatures': self.seed_temperature_knowledge()
        }
        return counts
    
    def seed_recipes(self) -> int:
        """Seed curated S-tier recipes"""
        recipes = [
            # French Classics
            {
                'name': 'Classic French Chicken Jus',
                'cuisine': 'french',
                'description': 'Rich, concentrated chicken stock reduced with aromatics. Foundation for sauces and braises.',
                'ingredients': ['chicken bones', 'onion', 'carrot', 'celery', 'thyme', 'bay leaf', 'white wine'],
                'techniques': ['roasting', 'deglazing', 'reducing', 'straining'],
                'cooking_time': 180,
                'prep_time': 30,
                'skill_level': 'intermediate',
                'tags': ['sauce', 'foundation', 'stock'],
                'metadata': {
                    'taste_profile': {'umami': 9, 'savory': 10, 'richness': 8},
                    'color': 'deep amber',
                    'consistency': 'syrupy'
                }
            },
            {
                'name': 'Beurre Blanc - White Butter Sauce',
                'cuisine': 'french',
                'description': 'Emulsified butter sauce with shallots, white wine, and acid. Delicate, rich, tangy.',
                'ingredients': ['butter', 'shallots', 'white wine', 'white wine vinegar', 'heavy cream', 'salt'],
                'techniques': ['reduction', 'emulsification', 'temperature control'],
                'cooking_time': 20,
                'prep_time': 10,
                'skill_level': 'advanced',
                'tags': ['sauce', 'butter', 'emulsion', 'delicate'],
                'metadata': {
                    'taste_profile': {'acid': 6, 'richness': 10, 'tangy': 5},
                    'temperature_critical': True,
                    'failure_mode': 'breaks if too hot'
                }
            },
            
            # Italian Standards
            {
                'name': 'Cacio e Pepe - Cheese and Pepper Pasta',
                'cuisine': 'italian',
                'description': 'Roman pasta with pecorino romano, black pepper, and pasta water emulsion.',
                'ingredients': ['pecorino romano', 'black pepper', 'pasta', 'pasta water', 'salt'],
                'techniques': ['pasta cooking', 'emulsification', 'tossing', 'temperature control'],
                'cooking_time': 15,
                'prep_time': 5,
                'skill_level': 'intermediate',
                'tags': ['pasta', 'emulsion', 'simple', 'technique-driven'],
                'metadata': {
                    'taste_profile': {'savory': 9, 'salt': 8, 'heat': 7},
                    'common_mistake': 'cheese clumps if water too hot',
                    'servings': 4
                }
            },
            {
                'name': 'San Marzano Tomato Sauce',
                'cuisine': 'italian',
                'description': 'Simple, pure tomato sauce with garlic, basil, and olive oil.',
                'ingredients': ['san marzano tomatoes', 'garlic', 'basil', 'olive oil', 'salt'],
                'techniques': ['slow cooking', 'crushing', 'infusing'],
                'cooking_time': 45,
                'prep_time': 10,
                'skill_level': 'beginner',
                'tags': ['sauce', 'tomato', 'foundation', 'versatile'],
                'metadata': {
                    'taste_profile': {'acid': 6, 'sweet': 5, 'umami': 7},
                    'variations': ['add onion', 'add wine', 'add butter']
                }
            },
            
            # Thai Essentials
            {
                'name': 'Thai Green Curry Paste',
                'cuisine': 'thai',
                'description': 'Aromatic, spicy curry paste with lemongrass, galangal, and chilies.',
                'ingredients': ['green chilies', 'lemongrass', 'galangal', 'garlic', 'shallots', 'coriander root', 'cumin', 'shrimp paste'],
                'techniques': ['pounding', 'grinding', 'toasting spices'],
                'cooking_time': 5,
                'prep_time': 30,
                'skill_level': 'intermediate',
                'tags': ['curry', 'paste', 'aromatic', 'spicy'],
                'metadata': {
                    'taste_profile': {'heat': 8, 'aromatic': 10, 'savory': 7, 'funk': 6},
                    'stores_well': True,
                    'make_ahead': 'refrigerate up to 2 weeks'
                }
            },
            {
                'name': 'Thai Fish Sauce Dressing (Nam Pla Prik)',
                'cuisine': 'thai',
                'description': 'Balance of salty, sour, sweet, and spicy. Perfect condiment.',
                'ingredients': ['fish sauce', 'lime juice', 'sugar', 'thai chilies', 'garlic'],
                'techniques': ['balancing', 'tasting', 'adjusting'],
                'cooking_time': 0,
                'prep_time': 5,
                'skill_level': 'beginner',
                'tags': ['condiment', 'balance', 'essential'],
                'metadata': {
                    'taste_profile': {'salt': 9, 'acid': 8, 'sweet': 5, 'heat': 7},
                    'philosophy': 'perfect balance is the goal'
                }
            },
            
            # Japanese Precision
            {
                'name': 'Dashi - Japanese Stock',
                'cuisine': 'japanese',
                'description': 'Umami-rich stock from kombu and bonito flakes. Foundation of Japanese cuisine.',
                'ingredients': ['kombu', 'bonito flakes', 'water'],
                'techniques': ['cold infusion', 'temperature control', 'straining'],
                'cooking_time': 15,
                'prep_time': 5,
                'skill_level': 'beginner',
                'tags': ['stock', 'umami', 'foundation', 'delicate'],
                'metadata': {
                    'taste_profile': {'umami': 10, 'savory': 9},
                    'temperature_rule': 'never boil kombu',
                    'uses': ['soup', 'sauce', 'braise']
                }
            },
            {
                'name': 'Tare - Japanese Sauce Base',
                'cuisine': 'japanese',
                'description': 'Concentrated sauce base for ramen, yakitori, and more.',
                'ingredients': ['soy sauce', 'mirin', 'sake', 'sugar', 'bonito flakes'],
                'techniques': ['reducing', 'balancing', 'infusing'],
                'cooking_time': 20,
                'prep_time': 5,
                'skill_level': 'intermediate',
                'tags': ['sauce', 'concentrate', 'umami'],
                'metadata': {
                    'taste_profile': {'umami': 9, 'salt': 8, 'sweet': 6},
                    'stores_well': True
                }
            },
            
            # Modern Technique-Driven
            {
                'name': 'Modernist Beurre Monté',
                'cuisine': 'modern',
                'description': 'Emulsified butter sauce that stays stable. Used for poaching and finishing.',
                'ingredients': ['butter', 'water', 'salt'],
                'techniques': ['emulsification', 'temperature control', 'whisking'],
                'cooking_time': 10,
                'prep_time': 5,
                'skill_level': 'advanced',
                'tags': ['butter', 'emulsion', 'technique', 'precise'],
                'metadata': {
                    'taste_profile': {'richness': 10},
                    'temperature_range': (180, 190),
                    'science': 'lecithin emulsifies with water'
                }
            },
            {
                'name': 'Pressure Cooker Chicken Stock',
                'cuisine': 'modern',
                'description': '2-hour stock in 30 minutes. Full flavor extraction under pressure.',
                'ingredients': ['chicken bones', 'vegetables', 'aromatics', 'water'],
                'techniques': ['pressure cooking', 'browning', 'straining'],
                'cooking_time': 30,
                'prep_time': 15,
                'skill_level': 'beginner',
                'tags': ['stock', 'quick', 'efficient', 'modern'],
                'metadata': {
                    'taste_profile': {'umami': 8, 'savory': 9},
                    'advantage': 'speed without sacrifice'
                }
            }
        ]
        
        count = 0
        for recipe in recipes:
            self.rag.index_recipe(recipe)
            count += 1
        
        return count
    
    def seed_techniques(self) -> int:
        """Seed core cooking techniques"""
        techniques = [
            {
                'name': 'Emulsification',
                'description': 'Creating stable suspension of fat in water (or vice versa). Key for sauces, dressings, and batters.',
                'equipment': ['whisk', 'bowl', 'thermometer'],
                'temp_range': (65, 85),
                'timing_critical': True,
                'tags': ['sauce', 'texture', 'chemistry'],
                'metadata': {
                    'science': 'Lecithin and proteins act as emulsifiers',
                    'examples': ['mayo', 'hollandaise', 'vinaigrette'],
                    'failure_modes': ['breaking', 'curdling', 'separating'],
                    'fixes': ['add water', 'lower temp', 'restart with yolk']
                }
            },
            {
                'name': 'Maillard Reaction',
                'description': 'Browning reaction between amino acids and sugars. Creates complex savory flavors.',
                'equipment': ['hot pan', 'high heat source'],
                'temp_range': (140, 165),
                'timing_critical': False,
                'tags': ['browning', 'flavor development', 'chemistry'],
                'metadata': {
                    'science': 'Hundreds of compounds created',
                    'applications': ['searing', 'roasting', 'grilling'],
                    'requirements': ['dry surface', 'high heat', 'patience']
                }
            },
            {
                'name': 'Reduction',
                'description': 'Concentrating flavors by evaporating liquid. Intensifies taste and thickens sauce.',
                'equipment': ['wide pan', 'heat source'],
                'temp_range': (82, 100),
                'timing_critical': False,
                'tags': ['sauce', 'concentration', 'technique'],
                'metadata': {
                    'goal': 'reduce by 50-75%',
                    'watch_for': ['burning', 'over-reduction'],
                    'applications': ['sauce', 'glaze', 'jus']
                }
            },
            {
                'name': 'Mise en Place',
                'description': 'Everything in its place. Prep and organize before cooking.',
                'equipment': ['prep bowls', 'cutting board', 'organization'],
                'timing_critical': True,
                'tags': ['organization', 'efficiency', 'professional'],
                'metadata': {
                    'philosophy': 'Preparation is cooking',
                    'benefits': ['speed', 'accuracy', 'stress reduction'],
                    'applies_to': 'all cooking'
                }
            },
            {
                'name': 'Deglazing',
                'description': 'Using liquid to lift caramelized bits (fond) from pan. Creates instant sauce.',
                'equipment': ['pan', 'wooden spoon', 'liquid (wine/stock)'],
                'temp_range': (80, 100),
                'timing_critical': False,
                'tags': ['sauce', 'fond', 'flavor recovery'],
                'metadata': {
                    'when': 'after searing meat',
                    'liquids': ['wine', 'stock', 'vinegar', 'water'],
                    'technique': 'scrape vigorously while liquid boils'
                }
            },
            {
                'name': 'Confit',
                'description': 'Slow cooking in fat at low temperature. Preserves and tenderizes.',
                'equipment': ['pot', 'thermometer', 'fat (duck/olive oil)'],
                'temp_range': (80, 95),
                'timing_critical': True,
                'tags': ['preservation', 'low temperature', 'fat'],
                'metadata': {
                    'time': '2-8 hours',
                    'traditional': 'duck legs in duck fat',
                    'modern': 'any protein in olive oil'
                }
            },
            {
                'name': 'Tempering',
                'description': 'Gradually raising temperature of cold ingredient before adding to hot mixture.',
                'equipment': ['whisk', 'ladle'],
                'timing_critical': True,
                'tags': ['eggs', 'cream', 'technique'],
                'metadata': {
                    'prevents': 'curdling/scrambling',
                    'method': 'add hot liquid slowly while whisking',
                    'applications': ['custard', 'liaisons', 'ice cream base']
                }
            },
            {
                'name': 'Pasta Water Emulsion',
                'description': 'Using starchy pasta water to create creamy sauce without cream.',
                'equipment': ['pasta pot', 'tongs', 'pan'],
                'timing_critical': True,
                'tags': ['pasta', 'emulsion', 'italian'],
                'metadata': {
                    'key': 'reserve pasta water before draining',
                    'starch': 'acts as emulsifier',
                    'technique': 'toss pasta with sauce and water off heat'
                }
            }
        ]
        
        count = 0
        for tech in techniques:
            self.rag.index_technique(tech)
            count += 1
        
        return count
    
    def seed_ingredient_knowledge(self) -> int:
        """Seed ingredient knowledge"""
        ingredients = [
            {
                'name': 'Fish Sauce',
                'type': 'ingredient',
                'content': 'Fermented fish sauce, high in umami. Use like salt for depth. Start small - very concentrated.',
                'tags': ['umami', 'salt', 'fermented', 'southeast asian'],
                'cuisine': 'thai',
                'metadata': {
                    'taste_profile': {'umami': 10, 'salt': 9, 'funk': 7},
                    'uses': ['seasoning', 'marinade', 'dressing'],
                    'substitutions': ['soy sauce + anchovy', 'worcestershire'],
                    'brands': ['Red Boat', 'Three Crabs']
                }
            },
            {
                'name': 'Miso Paste',
                'type': 'ingredient',
                'content': 'Fermented soybean paste. White is mild, red is intense. Adds umami and depth.',
                'tags': ['umami', 'fermented', 'japanese', 'versatile'],
                'cuisine': 'japanese',
                'metadata': {
                    'taste_profile': {'umami': 9, 'salt': 7, 'funk': 6},
                    'types': {'white': 'mild', 'yellow': 'balanced', 'red': 'strong'},
                    'uses': ['soup', 'marinade', 'glaze', 'dressing'],
                    'storage': 'refrigerate indefinitely'
                }
            }
        ]
        
        count = 0
        for ing in ingredients:
            doc = KnowledgeDocument(
                doc_id=f"ing_{ing['name'].lower().replace(' ', '_')}",
                knowledge_type=KnowledgeType.INGREDIENT,
                title=ing['name'],
                content=ing['content'],
                metadata=ing['metadata'],
                tags=ing['tags'],
                cuisine=ing.get('cuisine')
            )
            self.rag.vector_store.add_document(doc)
            count += 1
        
        return count
    
    def seed_flavor_pairings(self) -> int:
        """Seed classic flavor pairings"""
        pairings = [
            {
                'name': 'Tomato + Basil',
                'content': 'Classic Italian pairing. Sweet tomato with aromatic basil. Add garlic for trinity.',
                'tags': ['italian', 'classic', 'aromatic'],
                'metadata': {'cuisine': 'italian', 'strength': 'strong'}
            },
            {
                'name': 'Lemon + Thyme',
                'content': 'Bright acid meets earthy herb. Perfect for chicken, fish, vegetables.',
                'tags': ['herb', 'citrus', 'versatile'],
                'metadata': {'applications': ['chicken', 'fish', 'vegetables']}
            },
            {
                'name': 'Ginger + Soy',
                'content': 'Spicy warmth with savory umami. Foundation of Asian marinades.',
                'tags': ['asian', 'marinade', 'umami'],
                'metadata': {'cuisine': 'asian', 'applications': ['marinade', 'stir-fry']}
            }
        ]
        
        count = 0
        for pair in pairings:
            doc = KnowledgeDocument(
                doc_id=f"pair_{pair['name'].lower().replace(' + ', '_').replace(' ', '_')}",
                knowledge_type=KnowledgeType.PAIRING,
                title=pair['name'],
                content=pair['content'],
                metadata=pair['metadata'],
                tags=pair['tags']
            )
            self.rag.vector_store.add_document(doc)
            count += 1
        
        return count
    
    def seed_substitutions(self) -> int:
        """Seed ingredient substitutions"""
        subs = [
            {
                'name': 'Substitute: Heavy Cream',
                'content': 'Use: 1) Butter + milk (3:1), 2) Coconut cream, 3) Greek yogurt (for cold applications)',
                'tags': ['substitution', 'dairy', 'cream'],
                'metadata': {'original': 'heavy cream', 'category': 'dairy'}
            },
            {
                'name': 'Substitute: Wine in Cooking',
                'content': 'Use: 1) Stock + acid (lemon/vinegar), 2) Non-alcoholic wine, 3) Grape juice + vinegar',
                'tags': ['substitution', 'alcohol', 'wine'],
                'metadata': {'original': 'wine', 'category': 'alcohol'}
            }
        ]
        
        count = 0
        for sub in subs:
            doc = KnowledgeDocument(
                doc_id=f"sub_{sub['name'].lower().replace(': ', '_').replace(' ', '_')}",
                knowledge_type=KnowledgeType.SUBSTITUTION,
                title=sub['name'],
                content=sub['content'],
                metadata=sub['metadata'],
                tags=sub['tags']
            )
            self.rag.vector_store.add_document(doc)
            count += 1
        
        return count
    
    def seed_timing_knowledge(self) -> int:
        """Seed critical timing knowledge"""
        timings = [
            {
                'name': 'Resting Meat',
                'content': 'Let meat rest 5-10 minutes after cooking. Allows juices to redistribute. Cover loosely with foil.',
                'tags': ['meat', 'timing', 'technique'],
                'metadata': {'critical': True, 'time': '5-10 minutes'}
            },
            {
                'name': 'Pasta Cooking',
                'content': 'Cook 1-2 minutes under package time. Finish in sauce for perfect texture.',
                'tags': ['pasta', 'timing', 'italian'],
                'metadata': {'critical': True, 'adjustment': '-2 minutes from package'}
            }
        ]
        
        count = 0
        for timing in timings:
            doc = KnowledgeDocument(
                doc_id=f"time_{timing['name'].lower().replace(' ', '_')}",
                knowledge_type=KnowledgeType.TIMING,
                title=timing['name'],
                content=timing['content'],
                metadata=timing['metadata'],
                tags=timing['tags']
            )
            self.rag.vector_store.add_document(doc)
            count += 1
        
        return count
    
    def seed_temperature_knowledge(self) -> int:
        """Seed temperature guidelines"""
        temps = [
            {
                'name': 'Searing Temperature',
                'content': 'Pan should be 400-450°F (204-232°C) for proper sear. Test with water droplet - should sizzle violently.',
                'tags': ['temperature', 'searing', 'technique'],
                'metadata': {'range': (400, 450), 'unit': 'F'}
            },
            {
                'name': 'Sauce Reduction Temperature',
                'content': 'Maintain gentle simmer (180-190°F / 82-88°C). Prevents burning while concentrating flavors.',
                'tags': ['temperature', 'sauce', 'reduction'],
                'metadata': {'range': (180, 190), 'unit': 'F'}
            }
        ]
        
        count = 0
        for temp in temps:
            doc = KnowledgeDocument(
                doc_id=f"temp_{temp['name'].lower().replace(' ', '_')}",
                knowledge_type=KnowledgeType.TEMPERATURE,
                title=temp['name'],
                content=temp['content'],
                metadata=temp['metadata'],
                tags=temp['tags']
            )
            self.rag.vector_store.add_document(doc)
            count += 1
        
        return count


def initialize_rag_system() -> RAGEngine:
    """Initialize and seed RAG system with S-tier knowledge"""
    print("Initializing YES_CHEF RAG Engine...")
    rag = RAGEngine(embedding_dim=384)
    
    print("Seeding culinary knowledge...")
    seeder = CulinaryKnowledgeSeeder(rag)
    counts = seeder.seed_all()
    
    print(f"\nRAG System Initialized!")
    print(f"  Recipes: {counts['recipes']}")
    print(f"  Techniques: {counts['techniques']}")
    print(f"  Ingredients: {counts['ingredients']}")
    print(f"  Pairings: {counts['pairings']}")
    print(f"  Substitutions: {counts['substitutions']}")
    print(f"  Timing: {counts['timing']}")
    print(f"  Temperatures: {counts['temperatures']}")
    print(f"  Total: {sum(counts.values())} documents indexed\n")
    
    return rag


if __name__ == "__main__":
    # Test the seeder
    rag = initialize_rag_system()
    print(rag.get_stats())
