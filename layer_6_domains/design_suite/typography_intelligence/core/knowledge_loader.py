"""
Knowledge Loader

Loads and parses the Typography Bible markdown file,
creating searchable indexes and embeddings for RAG operations.
"""

from pathlib import Path
from typing import Dict, List, Optional
import re


class KnowledgeLoader:
    """
    Loads and indexes the Typography Bible for quick retrieval.
    """
    
    def __init__(self, knowledge_path: Path):
        """
        Initialize knowledge loader.
        
        Args:
            knowledge_path: Path to typography_bible.md
        """
        self.knowledge_path = knowledge_path
        self.content = None
        self.sections = {}
        self.index = {}
        
    def load(self):
        """Load and parse the Typography Bible."""
        if not self.knowledge_path.exists():
            raise FileNotFoundError(f"Typography Bible not found at {self.knowledge_path}")
        
        with open(self.knowledge_path, 'r', encoding='utf-8') as f:
            self.content = f.read()
        
        self._parse_sections()
        self._create_index()
    
    def _parse_sections(self):
        """Parse the markdown into logical sections."""
        # Split by major headings
        sections = re.split(r'\n#{1,2}\s+', self.content)
        
        for section in sections[1:]:  # Skip preamble
            lines = section.split('\n', 1)
            if len(lines) == 2:
                title = lines[0].strip()
                content = lines[1].strip()
                self.sections[title] = content
    
    def _create_index(self):
        """Create searchable index of key terms."""
        # Index key typography terms
        keywords = [
            'serif', 'sans-serif', 'display', 'script', 'monospace',
            'variable font', 'weight', 'width', 'optical size',
            'hierarchy', 'readability', 'accessibility', 'WCAG',
            'branding', 'logo', 'responsive', 'web typography',
            'cultural', 'Arabic', 'CJK', 'Latin',
            'contrast', 'kerning', 'tracking', 'leading',
            'Helvetica', 'Futura', 'Garamond', 'Bodoni'
        ]
        
        for keyword in keywords:
            self.index[keyword.lower()] = []
            
            for section_title, content in self.sections.items():
                if keyword.lower() in content.lower():
                    self.index[keyword.lower()].append({
                        'section': section_title,
                        'context': self._extract_context(content, keyword)
                    })
    
    def _extract_context(self, content: str, keyword: str, window: int = 200) -> str:
        """Extract context around keyword."""
        content_lower = content.lower()
        keyword_lower = keyword.lower()
        
        idx = content_lower.find(keyword_lower)
        if idx == -1:
            return ""
        
        start = max(0, idx - window)
        end = min(len(content), idx + len(keyword) + window)
        
        return content[start:end]
    
    def search(self, query: str) -> List[Dict]:
        """
        Search for query in knowledge base.
        
        Args:
            query: Search query
            
        Returns:
            List of relevant sections with context
        """
        query_lower = query.lower()
        results = []
        
        # Direct keyword match
        for keyword, occurrences in self.index.items():
            if keyword in query_lower:
                results.extend(occurrences)
        
        # Full text search in sections
        for section_title, content in self.sections.items():
            if query_lower in content.lower():
                results.append({
                    'section': section_title,
                    'context': self._extract_context(content, query),
                    'relevance': 'full_text'
                })
        
        return results
    
    def get_section(self, section_title: str) -> Optional[str]:
        """Get full section content by title."""
        return self.sections.get(section_title)
    
    def get_historical_context(self, topic: str) -> str:
        """Get historical context for a topic."""
        # Search in historical sections
        historical_sections = [
            title for title in self.sections.keys()
            if 'histor' in title.lower() or 'context' in title.lower()
        ]
        
        context = []
        for section in historical_sections:
            content = self.sections[section]
            if topic.lower() in content.lower():
                context.append(self._extract_context(content, topic, window=300))
        
        return '\n\n'.join(context) if context else f"No historical context found for '{topic}'"
    
    def get_best_practices(self, topic: str) -> List[str]:
        """Extract best practices for a topic."""
        practices = []
        
        for section_title, content in self.sections.items():
            if 'best practice' in section_title.lower() or 'rules' in section_title.lower():
                if topic.lower() in content.lower():
                    # Extract bullet points or numbered lists
                    lines = content.split('\n')
                    for line in lines:
                        line = line.strip()
                        if line.startswith('-') or line.startswith('*') or re.match(r'^\d+\.', line):
                            if topic.lower() in line.lower():
                                practices.append(line.lstrip('-*0123456789. '))
        
        return practices
    
    def get_cultural_notes(self, culture: str) -> List[str]:
        """Get cultural notes for a specific culture or region."""
        notes = []
        
        for section_title, content in self.sections.items():
            if 'cultural' in section_title.lower():
                # Look for mentions of the culture
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if culture.lower() in line.lower():
                        # Get surrounding context
                        start = max(0, i - 2)
                        end = min(len(lines), i + 3)
                        context = '\n'.join(lines[start:end])
                        notes.append(context)
        
        return notes
    
    def get_font_examples(self, category: str) -> List[str]:
        """Get example fonts for a category."""
        examples = []
        category_lower = category.lower()
        
        for content in self.sections.values():
            # Look for "Example:" or "e.g.," patterns near category mentions
            if category_lower in content.lower():
                matches = re.findall(
                    rf'{category_lower}.*?(?:example|e\.g\.|such as):?\s*([A-Z][a-z]+(?: [A-Z][a-z]+)*)',
                    content,
                    re.IGNORECASE
                )
                examples.extend(matches)
        
        return list(set(examples))[:10]  # Return unique examples, max 10
    
    def get_stats(self) -> Dict:
        """Get knowledge base statistics."""
        return {
            'total_sections': len(self.sections),
            'total_characters': len(self.content) if self.content else 0,
            'indexed_terms': len(self.index),
            'loaded': self.content is not None
        }
