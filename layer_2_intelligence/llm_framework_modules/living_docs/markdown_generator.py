"""
Markdown Generator Module

Generates clean, structured Markdown documentation from document sections.
Supports:
- Table of contents
- Code blocks
- Tables
- Diagrams (mermaid)
- Custom formatting
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime


@dataclass
class MarkdownConfig:
    """Configuration for markdown generation"""
    include_toc: bool = True
    toc_depth: int = 3
    include_metadata: bool = True
    include_timestamps: bool = True
    code_language: str = "python"
    emoji_support: bool = True
    mermaid_diagrams: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "include_toc": self.include_toc,
            "toc_depth": self.toc_depth,
            "include_metadata": self.include_metadata,
            "include_timestamps": self.include_timestamps,
            "code_language": self.code_language,
            "emoji_support": self.emoji_support,
            "mermaid_diagrams": self.mermaid_diagrams,
        }


@dataclass
class MarkdownSection:
    """A section of markdown content"""
    heading: str
    level: int = 2
    content: List[str] = field(default_factory=list)
    subsections: List['MarkdownSection'] = field(default_factory=list)
    
    def render(self) -> str:
        """Render section to markdown"""
        lines = []
        
        # Add heading
        lines.append(f"{'#' * self.level} {self.heading}\n")
        
        # Add content
        for item in self.content:
            lines.append(f"{item}\n")
        
        # Add subsections
        for subsection in self.subsections:
            lines.append(subsection.render())
        
        return "\n".join(lines)


class MarkdownGenerator:
    """
    Generates markdown documentation from structured sections
    
    Features:
    - Automatic table of contents
    - Metadata headers
    - Code block formatting
    - Table generation
    - Mermaid diagram support
    - Consistent styling
    """
    
    def __init__(self, config: Optional[MarkdownConfig] = None):
        """
        Initialize markdown generator
        
        Args:
            config: Markdown configuration (uses defaults if not provided)
        """
        self.config = config or MarkdownConfig()
        
    def generate(
        self,
        title: str,
        sections: List[Any],  # List of DocumentSection
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate complete markdown document
        
        Args:
            title: Document title
            sections: List of DocumentSection objects
            metadata: Optional metadata dictionary
            
        Returns:
            Complete markdown document as string
            
        Example:
            >>> generator = MarkdownGenerator()
            >>> markdown = generator.generate(
            ...     title="API Documentation",
            ...     sections=doc_sections,
            ...     metadata={"version": "1.0.0"}
            ... )
        """
        lines = []
        
        # Title
        lines.append(f"# {title}\n")
        
        # Metadata
        if self.config.include_metadata and metadata:
            lines.append(self._render_metadata(metadata))
        
        # Table of contents
        if self.config.include_toc:
            lines.append(self._render_toc(sections))
        
        # Sections
        for section in sections:
            lines.append(self._render_section(section))
        
        # Footer
        if self.config.include_timestamps:
            lines.append(self._render_footer())
        
        return "\n".join(lines)
    
    def generate_from_dict(
        self,
        title: str,
        data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate markdown from dictionary data
        
        Args:
            title: Document title
            data: Dictionary with section data
            metadata: Optional metadata
            
        Returns:
            Markdown document
        """
        lines = []
        
        lines.append(f"# {title}\n")
        
        if self.config.include_metadata and metadata:
            lines.append(self._render_metadata(metadata))
        
        # Render dictionary as nested sections
        for key, value in data.items():
            lines.append(f"\n## {self._humanize_key(key)}\n")
            lines.append(self._render_value(value))
        
        if self.config.include_timestamps:
            lines.append(self._render_footer())
        
        return "\n".join(lines)
    
    def _render_metadata(self, metadata: Dict[str, Any]) -> str:
        """Render metadata section"""
        lines = ["\n---\n"]
        
        for key, value in metadata.items():
            if isinstance(value, (list, set)):
                value = ", ".join(str(v) for v in value)
            lines.append(f"**{self._humanize_key(key)}:** {value}  ")
        
        lines.append("\n---\n")
        return "\n".join(lines)
    
    def _render_toc(self, sections: List[Any]) -> str:
        """Render table of contents"""
        lines = ["\n## Table of Contents\n"]
        
        for section in sections:
            title = section.title if hasattr(section, 'title') else str(section)
            anchor = self._create_anchor(title)
            lines.append(f"- [{title}](#{anchor})")
            
            # Add subsections
            if hasattr(section, 'subsections'):
                for subsection in section.subsections:
                    sub_title = subsection.title if hasattr(subsection, 'title') else str(subsection)
                    sub_anchor = self._create_anchor(sub_title)
                    lines.append(f"  - [{sub_title}](#{sub_anchor})")
        
        lines.append("")
        return "\n".join(lines)
    
    def _render_section(self, section: Any) -> str:
        """Render a documentation section"""
        lines = [f"\n## {section.title}\n"]
        
        # Add section content
        content = section.content if hasattr(section, 'content') else ""
        lines.append(f"{content}\n")
        
        # Add subsections
        if hasattr(section, 'subsections'):
            for subsection in section.subsections:
                lines.append(f"\n### {subsection.title}\n")
                sub_content = subsection.content if hasattr(subsection, 'content') else ""
                lines.append(f"{sub_content}\n")
        
        # Add metadata if auto-generated
        if hasattr(section, 'auto_generated') and section.auto_generated:
            if self.config.emoji_support:
                lines.append("\n*🤖 Auto-generated section*\n")
            else:
                lines.append("\n*Auto-generated section*\n")
        
        return "\n".join(lines)
    
    def _render_value(self, value: Any, indent: int = 0) -> str:
        """Render a value (recursive for nested structures)"""
        prefix = "  " * indent
        
        if isinstance(value, dict):
            lines = []
            for k, v in value.items():
                lines.append(f"{prefix}**{self._humanize_key(k)}:**\n")
                lines.append(self._render_value(v, indent + 1))
            return "\n".join(lines)
        
        elif isinstance(value, (list, set)):
            lines = []
            for item in value:
                if isinstance(item, (dict, list)):
                    lines.append(self._render_value(item, indent + 1))
                else:
                    lines.append(f"{prefix}- {item}")
            return "\n".join(lines)
        
        elif isinstance(value, bool):
            if self.config.emoji_support:
                return f"{prefix}{'✅' if value else '❌'}\n"
            else:
                return f"{prefix}{value}\n"
        
        else:
            return f"{prefix}{value}\n"
    
    def _render_footer(self) -> str:
        """Render document footer"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [
            "\n---\n",
            f"*Generated: {timestamp}*\n",
        ]
        return "\n".join(lines)
    
    def _create_anchor(self, text: str) -> str:
        """Create markdown anchor from text"""
        anchor = text.lower()
        anchor = anchor.replace(" ", "-")
        anchor = "".join(c for c in anchor if c.isalnum() or c == "-")
        return anchor
    
    def _humanize_key(self, key: str) -> str:
        """Convert key to human-readable format"""
        # Convert snake_case to Title Case
        words = key.replace("_", " ").split()
        return " ".join(word.capitalize() for word in words)
    
    def create_code_block(self, code: str, language: Optional[str] = None) -> str:
        """
        Create a code block
        
        Args:
            code: Code content
            language: Programming language for syntax highlighting
            
        Returns:
            Formatted code block
        """
        lang = language or self.config.code_language
        return f"```{lang}\n{code}\n```\n"
    
    def create_table(
        self,
        headers: List[str],
        rows: List[List[str]],
    ) -> str:
        """
        Create a markdown table
        
        Args:
            headers: Column headers
            rows: Table rows
            
        Returns:
            Formatted markdown table
            
        Example:
            >>> generator = MarkdownGenerator()
            >>> table = generator.create_table(
            ...     headers=["Name", "Type", "Required"],
            ...     rows=[
            ...         ["user_id", "string", "Yes"],
            ...         ["email", "string", "No"],
            ...     ]
            ... )
        """
        lines = []
        
        # Header row
        lines.append("| " + " | ".join(headers) + " |")
        
        # Separator row
        lines.append("| " + " | ".join("---" for _ in headers) + " |")
        
        # Data rows
        for row in rows:
            lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
        
        return "\n".join(lines) + "\n"
    
    def create_mermaid_diagram(self, diagram_type: str, content: str) -> str:
        """
        Create a mermaid diagram
        
        Args:
            diagram_type: Type of diagram (flowchart, sequence, class, etc.)
            content: Mermaid diagram content
            
        Returns:
            Formatted mermaid code block
            
        Example:
            >>> generator = MarkdownGenerator()
            >>> diagram = generator.create_mermaid_diagram(
            ...     "flowchart",
            ...     "A[Start] --> B[Process] --> C[End]"
            ... )
        """
        if not self.config.mermaid_diagrams:
            return ""
        
        return f"```mermaid\n{diagram_type}\n{content}\n```\n"
    
    def create_callout(self, type: str, content: str) -> str:
        """
        Create a callout/alert box
        
        Args:
            type: Callout type (note, tip, warning, danger)
            content: Callout content
            
        Returns:
            Formatted callout
        """
        icons = {
            "note": "ℹ️" if self.config.emoji_support else "[!]",
            "tip": "💡" if self.config.emoji_support else "[TIP]",
            "warning": "⚠️" if self.config.emoji_support else "[!]",
            "danger": "❌" if self.config.emoji_support else "[X]",
        }
        
        icon = icons.get(type.lower(), "")
        return f"> {icon} **{type.upper()}:** {content}\n"
    
    def create_badge(self, label: str, value: str, color: str = "blue") -> str:
        """
        Create a status badge (shields.io style)
        
        Args:
            label: Badge label
            value: Badge value
            color: Badge color
            
        Returns:
            Badge markdown
        """
        return f"![{label}](https://img.shields.io/badge/{label}-{value}-{color})\n"
    
    def save(self, content: str, filepath: str) -> None:
        """
        Save markdown content to file
        
        Args:
            content: Markdown content
            filepath: Output file path
        """
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
