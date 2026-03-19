"""
Document Ingestion System for YES_CHEF RAG
Supports: TXT, PDF, EPUB, DOCX, MD, HTML
Extracts recipes, techniques, and culinary knowledge
"""
import re
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass, field
from enum import Enum
import hashlib
import json


class DocumentType(Enum):
    """Supported document types"""
    TEXT = "text"
    PDF = "pdf"
    EPUB = "epub"
    DOCX = "docx"
    MARKDOWN = "markdown"
    HTML = "html"
    JSON = "json"


class ContentType(Enum):
    """Type of culinary content"""
    RECIPE = "recipe"
    TECHNIQUE = "technique"
    INGREDIENT = "ingredient"
    CUISINE_GUIDE = "cuisine_guide"
    CHEF_NOTES = "chef_notes"
    GENERAL = "general"


@dataclass
class DocumentMetadata:
    """Metadata for ingested documents"""
    file_path: str
    file_name: str
    file_type: DocumentType
    file_size: int
    content_type: ContentType
    title: Optional[str] = None
    author: Optional[str] = None
    cuisine: Optional[str] = None
    language: str = "en"
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    ingestion_date: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'file_path': self.file_path,
            'file_name': self.file_name,
            'file_type': self.file_type.value,
            'file_size': self.file_size,
            'content_type': self.content_type.value,
            'title': self.title,
            'author': self.author,
            'cuisine': self.cuisine,
            'language': self.language,
            'page_count': self.page_count,
            'word_count': self.word_count,
            'ingestion_date': self.ingestion_date,
            'tags': self.tags
        }


@dataclass
class ExtractedContent:
    """Content extracted from document"""
    doc_id: str
    metadata: DocumentMetadata
    raw_text: str
    structured_sections: List[Dict[str, Any]] = field(default_factory=list)
    recipes: List[Dict[str, Any]] = field(default_factory=list)
    techniques: List[Dict[str, Any]] = field(default_factory=list)
    ingredients: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'doc_id': self.doc_id,
            'metadata': self.metadata.to_dict(),
            'raw_text': self.raw_text[:500] + "..." if len(self.raw_text) > 500 else self.raw_text,
            'structured_sections': len(self.structured_sections),
            'recipes': len(self.recipes),
            'techniques': len(self.techniques),
            'ingredients': len(self.ingredients)
        }


class TextExtractor:
    """Extract text from various document formats with OCR support"""
    
    @staticmethod
    def extract_text(file_path: str, file_type: DocumentType) -> str:
        """Extract raw text from file with OCR fallback"""
        if file_type == DocumentType.TEXT or file_type == DocumentType.MARKDOWN:
            return TextExtractor._extract_text_plain(file_path)
        elif file_type == DocumentType.PDF:
            return TextExtractor._extract_text_pdf(file_path)  # Standard extraction (no OCR)
        elif file_type == DocumentType.EPUB:
            return TextExtractor._extract_text_epub(file_path)
        elif file_type == DocumentType.DOCX:
            return TextExtractor._extract_text_docx(file_path)
        elif file_type == DocumentType.HTML:
            return TextExtractor._extract_text_html(file_path)
        elif file_type == DocumentType.JSON:
            return TextExtractor._extract_text_json(file_path)
        else:
            raise ValueError(f"Unsupported document type: {file_type}")
    
    @staticmethod
    def _extract_text_plain(file_path: str) -> str:
        """Extract from plain text/markdown"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
    
    @staticmethod
    def _extract_text_pdf(file_path: str) -> str:
        """Extract from PDF using PyPDF2"""
        try:
            import PyPDF2
            text = []
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text())
            return "\n\n".join(text)
        except ImportError:
            return f"[PDF extraction requires PyPDF2: pip install PyPDF2]\nFile: {file_path}"
        except Exception as e:
            return f"[PDF extraction failed: {str(e)}]\nFile: {file_path}"
    
    @staticmethod
    def _extract_text_pdf_with_ocr(file_path: str, use_easyocr: bool = True) -> str:
        """
        Extract from PDF with OCR fallback for scanned/image-based PDFs.
        Tries PyPDF2 first, then uses OCR if text is sparse.
        """
        # First try standard text extraction
        text = TextExtractor._extract_text_pdf(file_path)
        
        # Check if extraction was successful (at least 100 chars per page on average)
        word_count = len(text.split())
        if word_count > 50:  # If we got decent text, use it
            return text
        
        print(f"  [OCR Mode] Low text detected ({word_count} words), using OCR for {Path(file_path).name}")
        
        # Use OCR for image-based PDFs
        try:
            from pdf2image import convert_from_path
            import easyocr
            
            # Try to convert PDF pages to images
            try:
                images = convert_from_path(file_path, dpi=150, first_page=1, last_page=20)  # Limit to first 20 pages
            except Exception as poppler_error:
                print(f"  [OCR Skipped] Poppler not available: {poppler_error}")
                print(f"  [Tip] Install Poppler or extract to yes_chef/poppler/ directory")
                return text  # Return PyPDF2 text instead
            
            if use_easyocr:
                # Initialize EasyOCR (supports 80+ languages)
                reader = easyocr.Reader(['en'], gpu=False)
                
                ocr_text = []
                for i, image in enumerate(images):
                    print(f"    OCR processing page {i+1}/{len(images)}...")
                    result = reader.readtext(image, detail=0, paragraph=True)
                    ocr_text.append('\n'.join(result))
                
                return "\n\n".join(ocr_text)
            else:
                # Fallback to Tesseract
                import pytesseract
                ocr_text = []
                for i, image in enumerate(images):
                    print(f"    Tesseract processing page {i+1}/{len(images)}...")
                    page_text = pytesseract.image_to_string(image)
                    ocr_text.append(page_text)
                
                return "\n\n".join(ocr_text)
                
        except Exception as e:
            print(f"  [OCR Failed] {str(e)}")
            return text  # Return whatever we got from PyPDF2
    
    @staticmethod
    def _extract_text_epub(file_path: str) -> str:
        """Extract from EPUB using ebooklib"""
        try:
            import ebooklib
            from ebooklib import epub
            from bs4 import BeautifulSoup
            
            book = epub.read_epub(file_path)
            text = []
            
            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    text.append(soup.get_text())
            
            return "\n\n".join(text)
        except ImportError:
            return f"[EPUB extraction requires ebooklib and beautifulsoup4: pip install ebooklib beautifulsoup4]\nFile: {file_path}"
        except Exception as e:
            return f"[EPUB extraction failed: {str(e)}]\nFile: {file_path}"
    
    @staticmethod
    def _extract_text_docx(file_path: str) -> str:
        """Extract from DOCX using python-docx"""
        try:
            from docx import Document
            doc = Document(file_path)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return "\n".join(text)
        except ImportError:
            return f"[DOCX extraction requires python-docx: pip install python-docx]\nFile: {file_path}"
        except Exception as e:
            return f"[DOCX extraction failed: {str(e)}]\nFile: {file_path}"
    
    @staticmethod
    def _extract_text_html(file_path: str) -> str:
        """Extract from HTML using BeautifulSoup"""
        try:
            from bs4 import BeautifulSoup
            with open(file_path, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
                return soup.get_text()
        except ImportError:
            return f"[HTML extraction requires beautifulsoup4: pip install beautifulsoup4]\nFile: {file_path}"
        except Exception as e:
            return f"[HTML extraction failed: {str(e)}]\nFile: {file_path}"
    
    @staticmethod
    def _extract_text_json(file_path: str) -> str:
        """Extract from JSON"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Convert JSON to readable text
                return json.dumps(data, indent=2)
        except Exception as e:
            return f"[JSON extraction failed: {str(e)}]\nFile: {file_path}"


class RecipeParser:
    """Parse recipes from text using pattern matching"""
    
    # Common recipe section headers
    INGREDIENT_HEADERS = [
        r"ingredients?:",
        r"what you'?ll need:",
        r"shopping list:",
        r"for the .+:",
    ]
    
    INSTRUCTION_HEADERS = [
        r"instructions?:",
        r"directions?:",
        r"method:",
        r"steps?:",
        r"how to make:",
        r"preparation:",
    ]
    
    @staticmethod
    def extract_recipes(text: str) -> List[Dict[str, Any]]:
        """Extract recipe structures from text"""
        recipes = []
        
        # Split into potential recipe sections
        # Look for titles followed by ingredients and instructions
        sections = RecipeParser._split_into_sections(text)
        
        for section in sections:
            recipe = RecipeParser._parse_recipe_section(section)
            if recipe and recipe.get('ingredients') and recipe.get('instructions'):
                recipes.append(recipe)
        
        return recipes
    
    @staticmethod
    def _split_into_sections(text: str) -> List[str]:
        """Split text into potential recipe sections"""
        # Split on common recipe title patterns
        # e.g., "Recipe: Chicken Soup" or "# Pasta Carbonara"
        patterns = [
            r'\n#+\s+(.+)\n',  # Markdown headers
            r'\nRecipe:\s*(.+)\n',
            r'\n([A-Z][^.\n]{10,60})\n(?=Ingredients?:)',  # Title before Ingredients
        ]
        
        sections = []
        current_section = []
        
        lines = text.split('\n')
        for line in lines:
            # Check if line looks like a recipe title
            is_title = any(re.match(p, '\n' + line + '\n') for p in patterns)
            
            if is_title and current_section:
                sections.append('\n'.join(current_section))
                current_section = [line]
            else:
                current_section.append(line)
        
        if current_section:
            sections.append('\n'.join(current_section))
        
        return sections
    
    @staticmethod
    def _parse_recipe_section(text: str) -> Optional[Dict[str, Any]]:
        """Parse a single recipe section"""
        recipe = {
            'title': None,
            'description': None,
            'ingredients': [],
            'instructions': [],
            'metadata': {}
        }
        
        # Extract title (first line or heading)
        lines = text.strip().split('\n')
        if lines:
            title_line = lines[0].strip()
            # Remove markdown headers
            title_line = re.sub(r'^#+\s+', '', title_line)
            title_line = re.sub(r'^Recipe:\s*', '', title_line, flags=re.IGNORECASE)
            recipe['title'] = title_line
        
        # Find ingredients section
        ingredients = RecipeParser._extract_section(text, RecipeParser.INGREDIENT_HEADERS)
        if ingredients:
            recipe['ingredients'] = RecipeParser._parse_ingredients(ingredients)
        
        # Find instructions section
        instructions = RecipeParser._extract_section(text, RecipeParser.INSTRUCTION_HEADERS)
        if instructions:
            recipe['instructions'] = RecipeParser._parse_instructions(instructions)
        
        # Extract metadata (servings, time, etc.)
        recipe['metadata'] = RecipeParser._extract_metadata(text)
        
        return recipe if (recipe['ingredients'] or recipe['instructions']) else None
    
    @staticmethod
    def _extract_section(text: str, headers: List[str]) -> Optional[str]:
        """Extract a section from text based on headers"""
        text_lower = text.lower()
        
        for header_pattern in headers:
            match = re.search(header_pattern, text_lower, re.IGNORECASE)
            if match:
                start = match.end()
                
                # Find next section header or end of text
                next_match = None
                for other_pattern in RecipeParser.INGREDIENT_HEADERS + RecipeParser.INSTRUCTION_HEADERS:
                    if other_pattern == header_pattern:
                        continue
                    m = re.search(other_pattern, text_lower[start:], re.IGNORECASE)
                    if m:
                        if next_match is None or m.start() < next_match.start():
                            next_match = m
                
                end = start + next_match.start() if next_match else len(text)
                return text[start:end].strip()
        
        return None
    
    @staticmethod
    def _parse_ingredients(text: str) -> List[str]:
        """Parse ingredient list"""
        ingredients = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            # Skip empty lines and section headers
            if not line or len(line) < 3:
                continue
            
            # Remove bullet points and numbers
            line = re.sub(r'^[\-\*\•\d\)\.]+\s*', '', line)
            
            # Skip lines that look like headers
            if line.endswith(':') or line.isupper():
                continue
            
            if line:
                ingredients.append(line)
        
        return ingredients
    
    @staticmethod
    def _parse_instructions(text: str) -> List[str]:
        """Parse instruction steps"""
        instructions = []
        lines = text.split('\n')
        
        current_step = []
        for line in lines:
            line = line.strip()
            if not line:
                if current_step:
                    instructions.append(' '.join(current_step))
                    current_step = []
                continue
            
            # Remove step numbers
            line = re.sub(r'^\d+[\.\)]\s*', '', line)
            line = re.sub(r'^Step\s+\d+:?\s*', '', line, flags=re.IGNORECASE)
            
            current_step.append(line)
        
        if current_step:
            instructions.append(' '.join(current_step))
        
        return instructions
    
    @staticmethod
    def _extract_metadata(text: str) -> Dict[str, Any]:
        """Extract recipe metadata (servings, time, difficulty, etc.)"""
        metadata = {}
        
        # Servings
        servings_match = re.search(r'(?:serves?|servings?|yields?):?\s*(\d+(?:\-\d+)?)', text, re.IGNORECASE)
        if servings_match:
            metadata['servings'] = servings_match.group(1)
        
        # Prep time
        prep_match = re.search(r'prep(?:\s+time)?:?\s*(\d+)\s*(min|minutes?|hrs?|hours?)', text, re.IGNORECASE)
        if prep_match:
            metadata['prep_time'] = f"{prep_match.group(1)} {prep_match.group(2)}"
        
        # Cook time
        cook_match = re.search(r'cook(?:ing)?(?:\s+time)?:?\s*(\d+)\s*(min|minutes?|hrs?|hours?)', text, re.IGNORECASE)
        if cook_match:
            metadata['cook_time'] = f"{cook_match.group(1)} {cook_match.group(2)}"
        
        # Difficulty
        diff_match = re.search(r'difficulty:?\s*(easy|medium|hard|beginner|intermediate|advanced)', text, re.IGNORECASE)
        if diff_match:
            metadata['difficulty'] = diff_match.group(1).lower()
        
        # Cuisine
        cuisine_match = re.search(r'cuisine:?\s*([a-z\s]+)', text, re.IGNORECASE)
        if cuisine_match:
            metadata['cuisine'] = cuisine_match.group(1).strip().lower()
        
        return metadata


class TechniqueParser:
    """Parse cooking techniques from text"""
    
    # Common technique keywords
    TECHNIQUE_KEYWORDS = [
        'sauté', 'roast', 'braise', 'poach', 'grill', 'blanch', 'sear',
        'reduce', 'emulsify', 'fold', 'whisk', 'knead', 'proof', 'rest',
        'deglaze', 'caramelize', 'temper', 'confit', 'sous vide', 'smoke'
    ]
    
    @staticmethod
    def extract_techniques(text: str) -> List[Dict[str, Any]]:
        """Extract technique descriptions from text"""
        techniques = []
        
        # Look for technique sections
        sections = TechniqueParser._find_technique_sections(text)
        
        for section in sections:
            technique = TechniqueParser._parse_technique(section)
            if technique:
                techniques.append(technique)
        
        return techniques
    
    @staticmethod
    def _find_technique_sections(text: str) -> List[str]:
        """Find sections that describe techniques"""
        sections = []
        
        # Look for headers with technique keywords
        lines = text.split('\n')
        current_section = []
        in_technique = False
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Check if line is a technique header
            is_header = any(keyword in line_lower for keyword in TechniqueParser.TECHNIQUE_KEYWORDS)
            is_header = is_header and (line.startswith('#') or line.isupper() or ':' in line)
            
            if is_header:
                if current_section:
                    sections.append('\n'.join(current_section))
                current_section = [line]
                in_technique = True
            elif in_technique:
                current_section.append(line)
                # Stop at next major section
                if i < len(lines) - 1 and lines[i + 1].startswith('#'):
                    sections.append('\n'.join(current_section))
                    current_section = []
                    in_technique = False
        
        if current_section:
            sections.append('\n'.join(current_section))
        
        return sections
    
    @staticmethod
    def _parse_technique(text: str) -> Optional[Dict[str, Any]]:
        """Parse a technique section"""
        lines = text.strip().split('\n')
        if not lines:
            return None
        
        technique = {
            'name': lines[0].strip().replace('#', '').strip(),
            'description': '',
            'steps': [],
            'tips': [],
            'equipment': []
        }
        
        # Extract description (first paragraph)
        desc_lines = []
        for line in lines[1:]:
            if line.strip() and not line.startswith('-') and not line.startswith('*'):
                desc_lines.append(line.strip())
            else:
                break
        technique['description'] = ' '.join(desc_lines)
        
        return technique if technique['description'] else None


class DocumentIngestionEngine:
    """Main document ingestion engine"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.text_extractor = TextExtractor()
        self.recipe_parser = RecipeParser()
        self.technique_parser = TechniqueParser()
    
    def ingest_file(self, file_path: str, content_type: ContentType = ContentType.GENERAL) -> ExtractedContent:
        """Ingest a single file"""
        file_path = Path(file_path)
        
        # Determine file type
        file_type = self._detect_file_type(file_path)
        
        # Create metadata
        metadata = DocumentMetadata(
            file_path=str(file_path),
            file_name=file_path.name,
            file_type=file_type,
            file_size=file_path.stat().st_size,
            content_type=content_type
        )
        
        # Extract text
        raw_text = self.text_extractor.extract_text(str(file_path), file_type)
        metadata.word_count = len(raw_text.split())
        
        # Generate document ID
        doc_id = hashlib.md5(f"{file_path.name}_{metadata.file_size}".encode()).hexdigest()[:16]
        
        # Create extracted content
        content = ExtractedContent(
            doc_id=doc_id,
            metadata=metadata,
            raw_text=raw_text
        )
        
        # Parse structured content
        if content_type in [ContentType.RECIPE, ContentType.GENERAL]:
            content.recipes = self.recipe_parser.extract_recipes(raw_text)
        
        if content_type in [ContentType.TECHNIQUE, ContentType.GENERAL]:
            content.techniques = self.technique_parser.extract_techniques(raw_text)
        
        return content
    
    def ingest_directory(self, directory: str, content_type: ContentType = ContentType.GENERAL,
                        recursive: bool = True) -> List[ExtractedContent]:
        """Ingest all documents in a directory"""
        directory = Path(directory)
        results = []
        
        # Supported extensions
        extensions = {'.txt', '.md', '.pdf', '.epub', '.docx', '.html', '.json'}
        
        if recursive:
            files = [f for f in directory.rglob('*') if f.suffix.lower() in extensions]
        else:
            files = [f for f in directory.glob('*') if f.suffix.lower() in extensions]
        
        for file_path in files:
            try:
                content = self.ingest_file(str(file_path), content_type)
                results.append(content)
                print(f"✓ Ingested: {file_path.name} ({len(content.recipes)} recipes, {len(content.techniques)} techniques)")
            except Exception as e:
                print(f"✗ Failed to ingest {file_path.name}: {str(e)}")
        
        return results
    
    def _detect_file_type(self, file_path: Path) -> DocumentType:
        """Detect document type from extension"""
        ext = file_path.suffix.lower()
        
        mapping = {
            '.txt': DocumentType.TEXT,
            '.md': DocumentType.MARKDOWN,
            '.pdf': DocumentType.PDF,
            '.epub': DocumentType.EPUB,
            '.docx': DocumentType.DOCX,
            '.html': DocumentType.HTML,
            '.htm': DocumentType.HTML,
            '.json': DocumentType.JSON,
        }
        
        return mapping.get(ext, DocumentType.TEXT)
    
    def export_to_json(self, content: ExtractedContent, output_path: str):
        """Export extracted content to JSON"""
        output = {
            'doc_id': content.doc_id,
            'metadata': content.metadata.to_dict(),
            'recipes': content.recipes,
            'techniques': content.techniques,
            'ingredients': content.ingredients,
            'raw_text_preview': content.raw_text[:1000]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)


def demo_ingestion():
    """Demonstrate document ingestion"""
    print("="*70)
    print("YES_CHEF DOCUMENT INGESTION DEMO".center(70))
    print("="*70 + "\n")
    
    # Create sample recipe document
    sample_recipe = """
# Classic French Onion Soup

A rich and savory soup with caramelized onions, beef broth, and melted cheese.

**Servings:** 4
**Prep Time:** 15 minutes
**Cook Time:** 1 hour 30 minutes
**Difficulty:** Medium
**Cuisine:** French

## Ingredients:

- 4 large yellow onions, thinly sliced
- 4 tablespoons butter
- 2 cloves garlic, minced
- 1 bay leaf
- 1/2 cup dry white wine
- 6 cups beef stock
- Salt and pepper to taste
- 4 slices French bread
- 1 1/2 cups grated Gruyère cheese

## Instructions:

1. Melt butter in a large pot over medium heat. Add onions and cook slowly, stirring occasionally, until deeply caramelized (about 45 minutes).

2. Add garlic and bay leaf, cook for 2 minutes.

3. Pour in wine and scrape up browned bits from the bottom of the pot. Let wine reduce by half.

4. Add beef stock, bring to a simmer, and cook for 30 minutes. Season with salt and pepper.

5. Toast bread slices, top with cheese, and broil until melted and bubbly.

6. Ladle soup into bowls and top with cheese toasts.

## Techniques:

Caramelization is key here - don't rush the onions. Low and slow creates deep, sweet flavors through the Maillard reaction.
"""
    
    # Save sample to temp file
    temp_file = Path("data/temp_recipe.md")
    temp_file.parent.mkdir(parents=True, exist_ok=True)
    temp_file.write_text(sample_recipe, encoding='utf-8')
    
    # Ingest the file
    engine = DocumentIngestionEngine()
    
    print("Ingesting sample recipe document...")
    content = engine.ingest_file(str(temp_file), ContentType.RECIPE)
    
    print(f"\n{'='*70}")
    print("INGESTION RESULTS".center(70))
    print(f"{'='*70}\n")
    
    print(f"Document ID: {content.doc_id}")
    print(f"File: {content.metadata.file_name}")
    print(f"Word Count: {content.metadata.word_count}")
    print(f"\nRecipes Found: {len(content.recipes)}")
    
    if content.recipes:
        recipe = content.recipes[0]
        print(f"\nRecipe: {recipe['title']}")
        print(f"Ingredients: {len(recipe['ingredients'])}")
        print(f"Instructions: {len(recipe['instructions'])} steps")
        print(f"Metadata: {recipe['metadata']}")
        
        print("\nFirst 3 ingredients:")
        for ing in recipe['ingredients'][:3]:
            print(f"  • {ing}")
        
        print("\nFirst instruction:")
        if recipe['instructions']:
            print(f"  {recipe['instructions'][0][:150]}...")
    
    print(f"\nTechniques Found: {len(content.techniques)}")
    
    # Clean up
    temp_file.unlink()
    
    print(f"\n{'='*70}")
    print("Available for ingestion:".center(70))
    print(f"{'='*70}\n")
    print("  ✓ Plain text (.txt)")
    print("  ✓ Markdown (.md)")
    print("  ✓ PDF (.pdf) - requires PyPDF2")
    print("  ✓ EPUB (.epub) - requires ebooklib")
    print("  ✓ Word (.docx) - requires python-docx")
    print("  ✓ HTML (.html) - requires beautifulsoup4")
    print("  ✓ JSON (.json)")
    
    print("\nInstall optional dependencies:")
    print("  pip install PyPDF2 ebooklib python-docx beautifulsoup4")


if __name__ == "__main__":
    demo_ingestion()
