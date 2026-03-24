"""
Document Structure Extraction

Extracts structural elements from documents (headings, lists, tables, code).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
import re


class ElementType(Enum):
    """Types of document elements"""
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    LIST = "list"
    TABLE = "table"
    CODE = "code"
    QUOTE = "quote"
    LINK = "link"
    IMAGE = "image"


@dataclass
class StructureElement:
    """A structural element in a document"""
    type: str  # ElementType value
    content: str
    start_char: int
    end_char: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    children: List['StructureElement'] = field(default_factory=list)


@dataclass
class Heading(StructureElement):
    """Heading element"""
    level: int = 1
    
    def __post_init__(self):
        self.type = "heading"
        self.metadata['level'] = self.level


@dataclass
class List(StructureElement):
    """List element"""
    ordered: bool = False
    items: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        self.type = "list"
        self.metadata['ordered'] = self.ordered


@dataclass
class Table(StructureElement):
    """Table element"""
    rows: List[List[str]] = field(default_factory=list)
    headers: Optional[List[str]] = None
    
    def __post_init__(self):
        self.type = "table"


@dataclass
class CodeBlock(StructureElement):
    """Code block element"""
    language: Optional[str] = None
    
    def __post_init__(self):
        self.type = "code"
        if self.language:
            self.metadata['language'] = self.language


@dataclass
class DocumentStructure:
    """Complete document structure"""
    elements: List[StructureElement] = field(default_factory=list)
    headings: List[Heading] = field(default_factory=list)
    code_blocks: List[CodeBlock] = field(default_factory=list)
    tables: List[Table] = field(default_factory=list)
    lists: List[List] = field(default_factory=list)


class StructureExtractor:
    """Extract structure from documents"""
    
    def extract(
        self,
        content: str,
        doc_type: 'DocumentType'
    ) -> DocumentStructure:
        """
        Extract structure from document.
        
        Args:
            content: Document content
            doc_type: Document type
            
        Returns:
            Document structure
        """
        if doc_type.value == "markdown":
            return self._extract_markdown(content)
        elif doc_type.value == "html":
            return self._extract_html(content)
        elif doc_type.value == "code":
            return self._extract_code(content)
        else:
            return self._extract_text(content)
    
    def _extract_markdown(self, content: str) -> DocumentStructure:
        """Extract Markdown structure"""
        structure = DocumentStructure()
        lines = content.split('\n')
        pos = 0
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Heading
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if heading_match:
                level = len(heading_match.group(1))
                title = heading_match.group(2)
                element = Heading(
                    content=title,
                    start_char=pos,
                    end_char=pos + len(line),
                    level=level
                )
                structure.elements.append(element)
                structure.headings.append(element)
            
            # Code block
            elif line.startswith('```'):
                lang_match = re.match(r'^```(\w+)?', line)
                language = lang_match.group(1) if lang_match else None
                code_lines = []
                i += 1
                code_start = pos + len(line) + 1
                
                while i < len(lines) and not lines[i].startswith('```'):
                    code_lines.append(lines[i])
                    i += 1
                
                code_content = '\n'.join(code_lines)
                element = CodeBlock(
                    content=code_content,
                    start_char=code_start,
                    end_char=code_start + len(code_content),
                    language=language
                )
                structure.elements.append(element)
                structure.code_blocks.append(element)
            
            # List
            elif re.match(r'^\s*[-*+]\s+', line) or re.match(r'^\s*\d+\.\s+', line):
                list_lines = []
                list_start = pos
                ordered = bool(re.match(r'^\s*\d+\.\s+', line))
                
                while i < len(lines) and (
                    re.match(r'^\s*[-*+]\s+', lines[i]) or
                    re.match(r'^\s*\d+\.\s+', lines[i])
                ):
                    list_lines.append(lines[i])
                    i += 1
                    if i < len(lines):
                        pos += len(lines[i-1]) + 1
                
                i -= 1  # Back up one
                list_content = '\n'.join(list_lines)
                items = [re.sub(r'^\s*[-*+\d.]\s+', '', l) for l in list_lines]
                
                element = List(
                    content=list_content,
                    start_char=list_start,
                    end_char=list_start + len(list_content),
                    ordered=ordered,
                    items=items
                )
                structure.elements.append(element)
                structure.lists.append(element)
            
            pos += len(line) + 1
            i += 1
        
        return structure
    
    def _extract_html(self, content: str) -> DocumentStructure:
        """Extract HTML structure (simplified)"""
        structure = DocumentStructure()
        
        # Extract headings
        for match in re.finditer(r'<h([1-6])>(.*?)</h\1>', content, re.DOTALL):
            level = int(match.group(1))
            title = match.group(2)
            element = Heading(
                content=title,
                start_char=match.start(),
                end_char=match.end(),
                level=level
            )
            structure.elements.append(element)
            structure.headings.append(element)
        
        # Extract code
        for match in re.finditer(r'<code>(.*?)</code>', content, re.DOTALL):
            element = CodeBlock(
                content=match.group(1),
                start_char=match.start(),
                end_char=match.end()
            )
            structure.elements.append(element)
            structure.code_blocks.append(element)
        
        return structure
    
    def _extract_code(self, content: str) -> DocumentStructure:
        """Extract code structure"""
        structure = DocumentStructure()
        
        # Treat entire content as code
        element = CodeBlock(
            content=content,
            start_char=0,
            end_char=len(content)
        )
        structure.elements.append(element)
        structure.code_blocks.append(element)
        
        return structure
    
    def _extract_text(self, content: str) -> DocumentStructure:
        """Extract plain text structure (paragraphs)"""
        structure = DocumentStructure()
        
        # Split by double newlines (paragraphs)
        paragraphs = re.split(r'\n\s*\n', content)
        pos = 0
        
        for para in paragraphs:
            if para.strip():
                element = StructureElement(
                    type="paragraph",
                    content=para.strip(),
                    start_char=pos,
                    end_char=pos + len(para)
                )
                structure.elements.append(element)
            pos += len(para) + 2
        
        return structure
