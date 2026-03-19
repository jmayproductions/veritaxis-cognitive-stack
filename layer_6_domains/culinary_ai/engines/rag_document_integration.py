"""
RAG Document Ingestion Integration
Connects document ingestion with RAG knowledge base
"""
import sys
sys.path.insert(0, '.')

from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from engines.document_ingestion import (
    DocumentIngestionEngine,
    ContentType,
    ExtractedContent
)
from engines.rag_engine import RAGEngine, KnowledgeType
from engines.rag_seeder import CulinaryKnowledgeSeeder


class RAGDocumentIngester:
    """Ingest documents directly into RAG system"""
    
    def __init__(self, rag_engine: RAGEngine):
        self.rag = rag_engine
        self.ingestion_engine = DocumentIngestionEngine()
        self.ingestion_log: List[Dict[str, Any]] = []
    
    def ingest_cookbook(self, file_path: str, cuisine: Optional[str] = None) -> Dict[str, Any]:
        """Ingest a cookbook and add to RAG"""
        print(f"\nIngesting cookbook: {Path(file_path).name}")
        
        # Extract content
        content = self.ingestion_engine.ingest_file(file_path, ContentType.RECIPE)
        
        # Add recipes to RAG
        recipes_added = 0
        for recipe in content.recipes:
            try:
                recipe_data = {
                    'id': f"{content.doc_id}_recipe_{recipes_added}",
                    'name': recipe['title'],
                    'description': recipe.get('description', ''),
                    'ingredients': recipe['ingredients'],
                    'techniques': self._extract_technique_names(recipe.get('instructions', [])),
                    'cuisine': cuisine or recipe['metadata'].get('cuisine', 'unknown'),
                    'metadata': recipe['metadata'],
                    'tags': [cuisine] if cuisine else []
                }
                
                self.rag.index_recipe(recipe_data)
                recipes_added += 1
            except Exception as e:
                print(f"  ✗ Failed to add recipe '{recipe['title']}': {str(e)}")
        
        # Add techniques to RAG
        techniques_added = 0
        for technique in content.techniques:
            try:
                technique_data = {
                    'id': f"{content.doc_id}_tech_{techniques_added}",
                    'name': technique['name'],
                    'description': technique['description'],
                    'equipment': technique.get('equipment', []),
                    'tags': [cuisine] if cuisine else []
                }
                
                self.rag.index_technique(technique_data)
                techniques_added += 1
            except Exception as e:
                print(f"  ✗ Failed to add technique '{technique['name']}': {str(e)}")
        
        # Log ingestion
        log_entry = {
            'file_path': file_path,
            'doc_id': content.doc_id,
            'recipes_added': recipes_added,
            'techniques_added': techniques_added,
            'timestamp': datetime.now().isoformat()
        }
        self.ingestion_log.append(log_entry)
        
        print(f"  ✓ Added {recipes_added} recipes and {techniques_added} techniques")
        
        return log_entry
    
    def ingest_directory(self, directory: str, cuisine: Optional[str] = None,
                        recursive: bool = True) -> Dict[str, Any]:
        """Ingest all cookbooks in a directory"""
        print(f"\n{'='*70}")
        print(f"Ingesting cookbooks from: {directory}")
        print(f"{'='*70}\n")
        
        directory = Path(directory)
        extensions = {'.txt', '.md', '.pdf', '.epub', '.docx', '.html'}
        
        if recursive:
            files = [f for f in directory.rglob('*') if f.suffix.lower() in extensions]
        else:
            files = [f for f in directory.glob('*') if f.suffix.lower() in extensions]
        
        total_recipes = 0
        total_techniques = 0
        
        for file_path in files:
            try:
                result = self.ingest_cookbook(str(file_path), cuisine)
                total_recipes += result['recipes_added']
                total_techniques += result['techniques_added']
            except Exception as e:
                print(f"  ✗ Failed to ingest {file_path.name}: {str(e)}")
        
        summary = {
            'directory': str(directory),
            'files_processed': len(self.ingestion_log),
            'total_recipes': total_recipes,
            'total_techniques': total_techniques,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n{'='*70}")
        print("INGESTION SUMMARY".center(70))
        print(f"{'='*70}\n")
        print(f"Files processed: {summary['files_processed']}")
        print(f"Total recipes added: {summary['total_recipes']}")
        print(f"Total techniques added: {summary['total_techniques']}")
        
        return summary
    
    def ingest_technique_guide(self, file_path: str) -> Dict[str, Any]:
        """Ingest a technique guide"""
        print(f"\nIngesting technique guide: {Path(file_path).name}")
        
        content = self.ingestion_engine.ingest_file(file_path, ContentType.TECHNIQUE)
        
        techniques_added = 0
        for technique in content.techniques:
            try:
                technique_data = {
                    'id': f"{content.doc_id}_tech_{techniques_added}",
                    'name': technique['name'],
                    'description': technique['description'],
                    'equipment': technique.get('equipment', []),
                    'tags': ['guide']
                }
                
                self.rag.index_technique(technique_data)
                techniques_added += 1
            except Exception as e:
                print(f"  ✗ Failed to add technique '{technique['name']}': {str(e)}")
        
        print(f"  ✓ Added {techniques_added} techniques")
        
        return {
            'file_path': file_path,
            'techniques_added': techniques_added,
            'timestamp': datetime.now().isoformat()
        }
    
    def _extract_technique_names(self, instructions: List[str]) -> List[str]:
        """Extract technique names from instruction text"""
        from engines.document_ingestion import TechniqueParser
        
        techniques = []
        text = ' '.join(instructions).lower()
        
        for keyword in TechniqueParser.TECHNIQUE_KEYWORDS:
            if keyword in text:
                techniques.append(keyword)
        
        return list(set(techniques))
    
    def get_ingestion_stats(self) -> Dict[str, Any]:
        """Get statistics about ingested documents"""
        return {
            'total_files': len(self.ingestion_log),
            'total_recipes': sum(log['recipes_added'] for log in self.ingestion_log),
            'total_techniques': sum(log.get('techniques_added', 0) for log in self.ingestion_log),
            'rag_stats': self.rag.get_stats()
        }


def create_sample_cookbook():
    """Create a sample cookbook for testing"""
    cookbook_content = """
# Italian Pasta Masterclass

## Spaghetti Aglio e Olio

**Servings:** 4
**Prep Time:** 5 minutes
**Cook Time:** 15 minutes
**Cuisine:** Italian
**Difficulty:** Easy

### Ingredients:

- 1 pound spaghetti
- 1/2 cup extra virgin olive oil
- 8 cloves garlic, thinly sliced
- 1/2 teaspoon red pepper flakes
- 1/2 cup fresh parsley, chopped
- Salt to taste
- 1/2 cup pasta water
- Parmesan cheese for serving (optional)

### Instructions:

1. Bring a large pot of salted water to boil. Cook spaghetti according to package directions until al dente. Reserve 1 cup pasta water before draining.

2. While pasta cooks, heat olive oil in a large skillet over medium-low heat. Add garlic and cook slowly until golden and fragrant (about 3-4 minutes). Don't let it burn.

3. Add red pepper flakes and cook for 30 seconds.

4. Add drained pasta to the skillet. Toss with garlic oil, adding pasta water as needed to create a light sauce that coats the pasta.

5. Remove from heat, add parsley, and toss. Season with salt.

6. Serve immediately with optional Parmesan.

### Technique Notes:

The key to this dish is the gentle sautéing of garlic - it should become golden and sweet, not brown and bitter. The pasta water creates an emulsion with the oil, binding the sauce to the pasta.

---

## Pasta all'Amatriciana

**Servings:** 4
**Prep Time:** 10 minutes
**Cook Time:** 25 minutes
**Cuisine:** Italian
**Difficulty:** Medium

### Ingredients:

- 1 pound bucatini or rigatoni
- 6 ounces guanciale (or pancetta), diced
- 1 small onion, finely diced
- 1/2 cup white wine
- 1 can (28 oz) San Marzano tomatoes, crushed
- 1/2 teaspoon red pepper flakes
- Salt and black pepper
- 1 cup grated Pecorino Romano
- Fresh basil for garnish

### Instructions:

1. Bring a large pot of salted water to boil for pasta.

2. In a large skillet, cook guanciale over medium heat until fat renders and meat is crispy (about 8 minutes). Remove guanciale and set aside, leaving fat in pan.

3. Add onion to the guanciale fat and cook until softened (5 minutes).

4. Deglaze with white wine, scraping up brown bits. Let wine reduce by half.

5. Add crushed tomatoes and red pepper flakes. Simmer for 15 minutes, stirring occasionally. Season with salt and pepper.

6. Meanwhile, cook pasta until al dente. Reserve 1 cup pasta water.

7. Add cooked pasta to sauce with crispy guanciale. Toss, adding pasta water as needed.

8. Remove from heat, add half the Pecorino, and toss. Serve with remaining cheese and basil.

### Technique Notes:

Rendering the guanciale properly is crucial - you want it crispy with plenty of fat released to flavor the sauce. The deglazing step adds acidity and depth. Using pasta water helps the sauce cling to the pasta.

---

## Risotto alla Milanese

**Servings:** 6
**Prep Time:** 10 minutes
**Cook Time:** 30 minutes
**Cuisine:** Italian
**Difficulty:** Medium

### Ingredients:

- 2 cups Arborio rice
- 6 cups hot chicken stock
- 1/2 cup dry white wine
- 1 small onion, finely diced
- 4 tablespoons butter, divided
- 2 tablespoons olive oil
- Pinch of saffron threads
- 3/4 cup grated Parmigiano-Reggiano
- Salt and pepper to taste

### Instructions:

1. Steep saffron in 2 tablespoons hot stock.

2. Heat stock in a saucepan and keep warm.

3. In a large, heavy-bottomed pot, melt 2 tablespoons butter with olive oil over medium heat. Add onion and cook until softened (5 minutes).

4. Add rice and toast for 2-3 minutes, stirring constantly, until edges become translucent.

5. Add wine and stir until absorbed.

6. Add saffron with its liquid. Stir until color distributes.

7. Add stock one ladle at a time, stirring frequently. Wait until each addition is mostly absorbed before adding more. This takes about 20-25 minutes total.

8. When rice is al dente and creamy, remove from heat. Stir in remaining butter and Parmigiano. Season with salt and pepper.

9. Let rest covered for 2 minutes, then serve immediately.

### Technique Notes:

The constant stirring releases starch from the rice, creating the signature creamy texture. Adding stock gradually ensures even cooking. The final butter and cheese addition (mantecatura) creates luxurious richness.

"""
    
    # Save to data directory
    output_path = Path("data/cookbooks/italian_pasta_masterclass.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(cookbook_content, encoding='utf-8')
    
    return str(output_path)


def demo_rag_ingestion():
    """Demonstrate RAG document ingestion"""
    from engines.rag_seeder import initialize_rag_system
    
    print("\n" + "="*70)
    print("RAG DOCUMENT INGESTION DEMO".center(70))
    print("="*70 + "\n")
    
    # Initialize RAG system
    print("Initializing RAG system...")
    rag = initialize_rag_system()
    print("✓ RAG system initialized\n")
    
    # Create sample cookbook
    print("Creating sample cookbook...")
    cookbook_path = create_sample_cookbook()
    print(f"✓ Created: {cookbook_path}\n")
    
    # Create ingester
    ingester = RAGDocumentIngester(rag)
    
    # Ingest cookbook
    result = ingester.ingest_cookbook(cookbook_path, cuisine="italian")
    
    # Show updated stats
    print(f"\n{'='*70}")
    print("UPDATED RAG STATS".center(70))
    print(f"{'='*70}\n")
    
    stats = rag.get_stats()
    print(f"Total documents: {stats['total_documents']}")
    print(f"Recipes: {stats['by_type'].get('recipe', 0)}")
    print(f"Techniques: {stats['by_type'].get('technique', 0)}")
    
    print(f"\nBy cuisine:")
    for cuisine, count in stats['by_cuisine'].items():
        print(f"  • {cuisine}: {count}")
    
    # Test retrieval
    from engines.rag_engine import RAGQuery, RetrievalStrategy
    
    print(f"\n{'='*70}")
    print("TESTING RETRIEVAL FROM INGESTED COOKBOOK".center(70))
    print(f"{'='*70}\n")
    
    query = RAGQuery(
        query_text="pasta with garlic and oil",
        strategy=RetrievalStrategy.HYBRID,
        cuisine_filter="italian",
        max_results=3,
        min_relevance=0.2
    )
    
    results = rag.retrieve(query)
    print(f"Query: '{query.query_text}'")
    print(f"Found {len(results.documents)} results:\n")
    
    for doc in results.documents:
        print(f"  • {doc.title}")
        print(f"    Relevance: {doc.relevance_score:.3f}")
        print(f"    Type: {doc.knowledge_type.value}")
        if hasattr(doc, 'ingredients') and doc.ingredients:
            print(f"    Ingredients: {len(doc.ingredients)}")
        print()
    
    print(f"{'='*70}")
    print("\nDocument ingestion complete!")
    print("Place your cookbooks in data/cookbooks/ to ingest them into RAG.")


if __name__ == "__main__":
    demo_rag_ingestion()
