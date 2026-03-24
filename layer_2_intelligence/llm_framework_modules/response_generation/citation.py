"""
Citation Management

Track and format citations for generated responses.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
import re


class CitationType(Enum):
    """Types of citations"""
    DOCUMENT = "document"
    WEBPAGE = "webpage"
    API_DOCS = "api_docs"
    CODE = "code"
    DATABASE = "database"
    OTHER = "other"


@dataclass
class SourceMetadata:
    """Metadata about a source"""
    title: Optional[str] = None
    author: Optional[str] = None
    url: Optional[str] = None
    date: Optional[str] = None
    publisher: Optional[str] = None
    page: Optional[int] = None
    
    def __str__(self) -> str:
        parts = []
        if self.title:
            parts.append(self.title)
        if self.author:
            parts.append(f"by {self.author}")
        if self.url:
            parts.append(f"({self.url})")
        return " ".join(parts) if parts else "Unknown Source"


@dataclass
class Citation:
    """A citation for a source"""
    source_id: str
    citation_type: CitationType
    metadata: SourceMetadata
    style: 'CitationStyle'
    number: Optional[int] = None  # For numeric citations
    text_snippet: Optional[str] = None  # Original text cited
    
    def format(self) -> str:
        """Format citation according to style"""
        from .core import CitationStyle
        
        if self.style == CitationStyle.NUMERIC:
            return f"[{self.number}] {self.metadata}"
        elif self.style == CitationStyle.INLINE:
            return f"(Source: {self.metadata.title or self.source_id})"
        elif self.style == CitationStyle.APA:
            return self._format_apa()
        elif self.style == CitationStyle.MLA:
            return self._format_mla()
        elif self.style == CitationStyle.FOOTNOTE:
            return f"{self.number}. {self.metadata}"
        else:
            return str(self.metadata)
    
    def _format_apa(self) -> str:
        """Format in APA style"""
        parts = []
        
        if self.metadata.author:
            parts.append(f"{self.metadata.author}.")
        
        if self.metadata.date:
            parts.append(f"({self.metadata.date}).")
        
        if self.metadata.title:
            parts.append(f"{self.metadata.title}.")
        
        if self.metadata.url:
            parts.append(f"Retrieved from {self.metadata.url}")
        
        return " ".join(parts)
    
    def _format_mla(self) -> str:
        """Format in MLA style"""
        parts = []
        
        if self.metadata.author:
            parts.append(f"{self.metadata.author}.")
        
        if self.metadata.title:
            parts.append(f'"{self.metadata.title}."')
        
        if self.metadata.publisher:
            parts.append(f"{self.metadata.publisher},")
        
        if self.metadata.date:
            parts.append(f"{self.metadata.date}.")
        
        if self.metadata.url:
            parts.append(f"<{self.metadata.url}>.")
        
        return " ".join(parts)
    
    def __str__(self) -> str:
        return self.format()


class CitationFormatter:
    """Format citations in different styles"""
    
    @staticmethod
    def format_numeric(citations: List[Citation]) -> str:
        """Format numeric citations"""
        lines = ["References:"]
        for i, citation in enumerate(citations, 1):
            citation.number = i
            lines.append(f"  {citation.format()}")
        return "\n".join(lines)
    
    @staticmethod
    def format_footnotes(citations: List[Citation]) -> str:
        """Format footnote citations"""
        lines = ["Footnotes:"]
        for i, citation in enumerate(citations, 1):
            citation.number = i
            lines.append(f"  {citation.format()}")
        return "\n".join(lines)
    
    @staticmethod
    def format_bibliography(citations: List[Citation], style: str = "apa") -> str:
        """Format bibliography"""
        from .core import CitationStyle
        
        lines = ["Bibliography:"]
        for citation in citations:
            if style == "apa":
                citation.style = CitationStyle.APA
            elif style == "mla":
                citation.style = CitationStyle.MLA
            lines.append(f"  {citation.format()}")
        
        return "\n".join(lines)


class CitationManager:
    """
    Manage citations for generated responses.
    
    Tracks sources, formats citations, and inserts them into answers.
    
    Example:
        manager = CitationManager(CitationStyle.NUMERIC)
        
        # Create citations from sources
        citations = manager.create_citations(sources, answer)
        
        # Insert into answer
        answer_with_citations = manager.insert_citations(answer, citations)
        print(answer_with_citations)
        # "Redis is a data store [1]. It supports multiple data structures [2]."
        
        # Format citation list
        citation_list = manager.format_citations(citations)
        print(citation_list)
        # References:
        #   [1] Redis Documentation (redis.io/docs)
        #   [2] Redis University (university.redis.com)
    """
    
    def __init__(self, style: 'CitationStyle' = None):
        """
        Initialize citation manager.
        
        Args:
            style: Citation style to use
        """
        from .core import CitationStyle
        self.style = style or CitationStyle.NUMERIC
        self.citations: List[Citation] = []
    
    def create_citations(self, sources: List[Any], answer: str) -> List[Citation]:
        """
        Create citations from sources.
        
        Args:
            sources: Source chunks
            answer: Generated answer
            
        Returns:
            List of citations
        """
        citations = []
        
        for i, source in enumerate(sources):
            metadata = self._extract_metadata(source)
            citation_type = self._infer_type(source)
            
            citation = Citation(
                source_id=self._get_source_id(source),
                citation_type=citation_type,
                metadata=metadata,
                style=self.style,
                number=i + 1,
                text_snippet=self._get_snippet(source)
            )
            
            citations.append(citation)
        
        self.citations = citations
        return citations
    
    def _extract_metadata(self, source: Any) -> SourceMetadata:
        """Extract metadata from source"""
        metadata = SourceMetadata()
        
        if isinstance(source, dict):
            metadata.title = source.get('title')
            metadata.author = source.get('author')
            metadata.url = source.get('url', source.get('source'))
            metadata.date = source.get('date')
            metadata.publisher = source.get('publisher')
            metadata.page = source.get('page')
        elif hasattr(source, 'metadata'):
            meta = source.metadata
            if isinstance(meta, dict):
                metadata.title = meta.get('title')
                metadata.author = meta.get('author')
                metadata.url = meta.get('url', meta.get('source'))
                metadata.date = meta.get('date')
        
        return metadata
    
    def _infer_type(self, source: Any) -> CitationType:
        """Infer citation type from source"""
        if isinstance(source, dict):
            source_type = source.get('type', '')
        elif hasattr(source, 'type'):
            source_type = source.type
        else:
            source_type = ''
        
        type_str = str(source_type).lower()
        
        if 'web' in type_str or 'http' in type_str:
            return CitationType.WEBPAGE
        elif 'api' in type_str or 'docs' in type_str:
            return CitationType.API_DOCS
        elif 'code' in type_str:
            return CitationType.CODE
        elif 'db' in type_str or 'database' in type_str:
            return CitationType.DATABASE
        else:
            return CitationType.DOCUMENT
    
    def _get_source_id(self, source: Any) -> str:
        """Get source identifier"""
        if isinstance(source, dict):
            return source.get('id', source.get('source', 'unknown'))
        elif hasattr(source, 'id'):
            return source.id
        else:
            return str(hash(str(source)))[:8]
    
    def _get_snippet(self, source: Any) -> Optional[str]:
        """Get text snippet from source"""
        if isinstance(source, dict):
            text = source.get('text', source.get('content', ''))
        elif hasattr(source, 'text'):
            text = source.text
        elif hasattr(source, 'content'):
            text = source.content
        else:
            text = str(source)
        
        # Return first 100 chars
        if text:
            return text[:100] + "..." if len(text) > 100 else text
        return None
    
    def insert_citations(self, answer: str, citations: List[Citation]) -> str:
        """
        Insert citations into answer text.
        
        Args:
            answer: Answer text
            citations: List of citations
            
        Returns:
            Answer with citations inserted
        """
        from .core import CitationStyle
        
        if self.style == CitationStyle.NONE:
            return answer
        
        if self.style == CitationStyle.NUMERIC:
            return self._insert_numeric(answer, citations)
        elif self.style == CitationStyle.INLINE:
            return self._insert_inline(answer, citations)
        elif self.style == CitationStyle.FOOTNOTE:
            return self._insert_footnotes(answer, citations)
        else:
            return answer
    
    def _insert_numeric(self, answer: str, citations: List[Citation]) -> str:
        """Insert numeric citations [1], [2]"""
        # Simple heuristic: add citations at end of sentences
        sentences = answer.split('. ')
        
        result = []
        citation_idx = 0
        
        for i, sentence in enumerate(sentences):
            if citation_idx < len(citations):
                # Add citation
                if sentence.strip():
                    result.append(f"{sentence} [{citation_idx + 1}]")
                    citation_idx += 1
            else:
                result.append(sentence)
        
        return '. '.join(result)
    
    def _insert_inline(self, answer: str, citations: List[Citation]) -> str:
        """Insert inline citations (Source: ...)"""
        # Add inline citation at end
        if citations:
            sources = ", ".join(c.metadata.title or c.source_id for c in citations[:3])
            return f"{answer} (Sources: {sources})"
        return answer
    
    def _insert_footnotes(self, answer: str, citations: List[Citation]) -> str:
        """Insert footnote markers"""
        # Similar to numeric
        return self._insert_numeric(answer, citations)
    
    def format_citations(self, citations: Optional[List[Citation]] = None) -> str:
        """
        Format citations for display.
        
        Args:
            citations: Citations to format (uses self.citations if None)
            
        Returns:
            Formatted citation list
        """
        citations = citations or self.citations
        
        from .core import CitationStyle
        
        if self.style == CitationStyle.NUMERIC:
            return CitationFormatter.format_numeric(citations)
        elif self.style == CitationStyle.FOOTNOTE:
            return CitationFormatter.format_footnotes(citations)
        elif self.style == CitationStyle.APA:
            return CitationFormatter.format_bibliography(citations, "apa")
        elif self.style == CitationStyle.MLA:
            return CitationFormatter.format_bibliography(citations, "mla")
        else:
            lines = []
            for citation in citations:
                lines.append(f"  - {citation.format()}")
            return "\n".join(lines) if lines else ""
    
    def deduplicate_citations(self, citations: List[Citation]) -> List[Citation]:
        """Remove duplicate citations"""
        seen = set()
        unique = []
        
        for citation in citations:
            key = citation.source_id
            if key not in seen:
                seen.add(key)
                unique.append(citation)
        
        # Renumber
        for i, citation in enumerate(unique, 1):
            citation.number = i
        
        return unique
