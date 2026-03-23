"""
Metadata Extraction

Extract entities, keywords, and summaries from documents.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import re
from collections import Counter


@dataclass
class DocumentMetadata:
    """Metadata extracted from document"""
    entities: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    summary: Optional[str] = None
    word_count: int = 0
    sentence_count: int = 0
    language: str = "en"
    topics: List[str] = field(default_factory=list)


class EntityExtractor:
    """Extract named entities from text"""
    
    def extract(self, text: str) -> List[str]:
        """Extract entities (simplified - use spaCy/NER in production)"""
        entities = []
        
        # Capitalized words (simple NER)
        words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
        entities.extend(words)
        
        # Common patterns
        # Emails
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        entities.extend(emails)
        
        # URLs
        urls = re.findall(r'https?://\S+', text)
        entities.extend(urls)
        
        return list(set(entities))


class KeywordExtractor:
    """Extract keywords from text"""
    
    def __init__(self):
        # Common stopwords
        self.stopwords = set([
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'been', 'be',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
            'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which',
            'who', 'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both',
            'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
            'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'just',
        ])
    
    def extract(self, text: str, top_n: int = 10) -> List[str]:
        """Extract top keywords"""
        # Tokenize
        words = re.findall(r'\b[a-z]+\b', text.lower())
        
        # Filter stopwords and short words
        words = [w for w in words if w not in self.stopwords and len(w) > 3]
        
        # Count frequencies
        word_freq = Counter(words)
        
        # Return top N
        return [word for word, _ in word_freq.most_common(top_n)]


class SummaryGenerator:
    """Generate document summaries"""
    
    def generate(self, text: str, max_sentences: int = 3) -> str:
        """Generate extractive summary (first N sentences)"""
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        # Take first N sentences
        summary_sentences = sentences[:max_sentences]
        
        return ' '.join(summary_sentences)


class MetadataExtractor:
    """Main metadata extractor"""
    
    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.keyword_extractor = KeywordExtractor()
        self.summary_generator = SummaryGenerator()
    
    def extract(
        self,
        text: str,
        extract_entities: bool = True,
        extract_keywords: bool = True,
        generate_summary: bool = False
    ) -> DocumentMetadata:
        """
        Extract all metadata from text.
        
        Args:
            text: Text to analyze
            extract_entities: Extract named entities
            extract_keywords: Extract keywords
            generate_summary: Generate summary
            
        Returns:
            Document metadata
        """
        metadata = DocumentMetadata()
        
        # Basic stats
        metadata.word_count = len(text.split())
        metadata.sentence_count = len(re.split(r'[.!?]+', text))
        
        # Entities
        if extract_entities:
            metadata.entities = self.entity_extractor.extract(text)
        
        # Keywords
        if extract_keywords:
            metadata.keywords = self.keyword_extractor.extract(text)
        
        # Summary
        if generate_summary:
            metadata.summary = self.summary_generator.generate(text)
        
        return metadata
