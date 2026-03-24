"""
Google Docs Formatting and Export Utilities
Based on ULTIMATE META-FILE INGESTION SYSTEM™ (UMIS™)

Features:
- Clean, copy-safe formatting for Google Docs
- Multiple output formats (Markdown, Plain Text, HTML, DOCX)
- Domain-specific templates
- Rich media support (tables, images, code blocks)
"""

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class OutputFormat(Enum):
    """Supported output formats"""
    MARKDOWN = "md"
    PLAIN_TEXT = "txt"
    HTML = "html"
    DOCX = "docx"
    JSON = "json"


class TemplateStyle(Enum):
    """Document template styles"""
    ACADEMIC = "academic"
    TECHNICAL = "technical"
    CREATIVE = "creative"
    BUSINESS = "business"
    DATA_SCIENCE = "data_science"
    CONSTRUCTION = "construction"
    HEALTH = "health"
    GENERAL = "general"


@dataclass
class FormattedSection:
    """Formatted document section"""
    title: str
    content: str
    level: int = 2  # Heading level
    section_type: str = "content"  # content, table, code, list


@dataclass
class FormattedDocument:
    """Complete formatted document"""
    title: str
    sections: List[FormattedSection]
    metadata: Dict[str, Any]
    format: OutputFormat
    template_style: TemplateStyle


class GoogleDocsExporter:
    """
    Export ingested documents to Google Docs-compatible formats
    
    Features:
    - Clean formatting without markdown artifacts
    - Proper heading hierarchy (H2/H3)
    - Table formatting
    - Code block handling
    - Copy-paste safety
    """
    
    def __init__(self, template_style: TemplateStyle = TemplateStyle.GENERAL):
        """
        Initialize exporter
        
        Args:
            template_style: Document template style
        """
        self.template_style = template_style
    
    def export_to_google_docs(
        self,
        ingested_doc: Any,
        output_path: Optional[Path] = None
    ) -> str:
        """
        Export to Google Docs-ready plain text
        
        Args:
            ingested_doc: Ingested document from AdvancedIngestionEngine
            output_path: Optional output file path
            
        Returns:
            Formatted plain text content
        """
        sections = []
        
        # Add document title
        title = ingested_doc.metadata.filename.replace('.md', '').replace('_', ' ')
        
        # Process each schema into sections
        for i, schema in enumerate(ingested_doc.schemas):
            # Add section heading
            section_title = self._extract_section_title(
                ingested_doc.chunks[i] if i < len(ingested_doc.chunks) else None
            )
            
            # Summary
            if schema.summary:
                sections.append(FormattedSection(
                    title=section_title or f"Section {i+1}",
                    content=self._format_summary(schema),
                    level=2,
                    section_type="content"
                ))
            
            # Key Ideas
            if schema.key_ideas:
                sections.append(FormattedSection(
                    title="Key Ideas",
                    content=self._format_key_ideas(schema.key_ideas),
                    level=3,
                    section_type="list"
                ))
            
            # Tables
            if schema.tables:
                sections.append(FormattedSection(
                    title="Data Tables",
                    content=self._format_tables(schema.tables),
                    level=3,
                    section_type="table"
                ))
            
            # Code Blocks
            if schema.code_blocks:
                sections.append(FormattedSection(
                    title="Code Samples",
                    content=self._format_code_blocks(schema.code_blocks),
                    level=3,
                    section_type="code"
                ))
            
            # AI Prompts
            if schema.prompts:
                sections.append(FormattedSection(
                    title="AI Prompts",
                    content=self._format_prompts(schema.prompts),
                    level=3,
                    section_type="content"
                ))
            
            # Tags
            if schema.tags:
                sections.append(FormattedSection(
                    title="Tags",
                    content=self._format_tags(schema.tags),
                    level=3,
                    section_type="content"
                ))
        
        # Format document
        formatted_doc = FormattedDocument(
            title=title,
            sections=sections,
            metadata=self._extract_metadata(ingested_doc),
            format=OutputFormat.PLAIN_TEXT,
            template_style=self.template_style
        )
        
        # Generate output
        output = self._generate_plain_text(formatted_doc)
        
        # Save to file if path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(output, encoding='utf-8')
        
        return output
    
    def export_to_markdown(
        self,
        ingested_doc: Any,
        output_path: Optional[Path] = None
    ) -> str:
        """
        Export to enhanced Markdown with prompt blocks
        
        Args:
            ingested_doc: Ingested document
            output_path: Optional output file path
            
        Returns:
            Formatted Markdown content
        """
        sections = []
        
        # Add document title
        title = ingested_doc.metadata.filename.replace('.md', '').replace('_', ' ')
        sections.append(f"# {title}\n")
        
        # Add metadata
        sections.append(f"**Domain**: {ingested_doc.metadata.domain.value}\n")
        sections.append(f"**File Type**: {ingested_doc.metadata.file_type.value}\n")
        sections.append(f"**Processing Time**: {ingested_doc.processing_time:.2f}s\n")
        sections.append("\n---\n")
        
        # Process each schema
        for i, schema in enumerate(ingested_doc.schemas):
            section_title = self._extract_section_title(
                ingested_doc.chunks[i] if i < len(ingested_doc.chunks) else None
            )
            
            sections.append(f"\n## {section_title or f'Section {i+1}'}\n")
            
            # Summary
            if schema.summary:
                sections.append(f"### Summary\n{schema.summary}\n")
            
            # Key Ideas
            if schema.key_ideas:
                sections.append("\n### Key Ideas\n")
                for idea in schema.key_ideas:
                    sections.append(f"- {idea}\n")
            
            # Tables
            if schema.tables:
                sections.append("\n### Logic Tables\n")
                for table in schema.tables:
                    sections.append(f"{table.get('content', '')}\n")
            
            # Code Blocks
            if schema.code_blocks:
                sections.append("\n### Code Samples\n")
                for code in schema.code_blocks:
                    lang = code.get('language', 'python')
                    sections.append(f"```{lang}\n{code.get('code', '')}\n```\n")
            
            # Prompts
            if schema.prompts:
                sections.append("\n### AI Prompts\n")
                for prompt in schema.prompts:
                    sections.append(f"> {prompt}\n\n")
            
            # Tags
            if schema.tags:
                sections.append("\n### Tags\n")
                sections.append(" ".join(schema.tags) + "\n")
        
        output = "".join(sections)
        
        # Save to file if path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(output, encoding='utf-8')
        
        return output
    
    def export_to_json(
        self,
        ingested_doc: Any,
        output_path: Optional[Path] = None
    ) -> str:
        """
        Export to structured JSON
        
        Args:
            ingested_doc: Ingested document
            output_path: Optional output file path
            
        Returns:
            JSON string
        """
        import json
        
        data = {
            "metadata": {
                "filename": ingested_doc.metadata.filename,
                "file_type": ingested_doc.metadata.file_type.value,
                "domain": ingested_doc.metadata.domain.value,
                "size_bytes": ingested_doc.metadata.size_bytes,
                "processing_time": ingested_doc.processing_time
            },
            "schemas": [
                {
                    "summary": schema.summary,
                    "key_ideas": schema.key_ideas,
                    "entities": schema.entities,
                    "tables": schema.tables,
                    "code_blocks": schema.code_blocks,
                    "prompts": schema.prompts,
                    "tags": schema.tags,
                    "domain": schema.domain.value,
                    "confidence": schema.confidence
                }
                for schema in ingested_doc.schemas
            ],
            "structure": ingested_doc.structure,
            "warnings": ingested_doc.warnings,
            "errors": ingested_doc.errors
        }
        
        output = json.dumps(data, indent=2, ensure_ascii=False)
        
        # Save to file if path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(output, encoding='utf-8')
        
        return output
    
    def _extract_section_title(self, chunk: Optional[Any]) -> Optional[str]:
        """Extract section title from chunk metadata"""
        if chunk and chunk.metadata:
            return chunk.metadata.get('title')
        return None
    
    def _format_summary(self, schema: Any) -> str:
        """Format summary section"""
        return f"Summary:\n{schema.summary}\n"
    
    def _format_key_ideas(self, key_ideas: List[str]) -> str:
        """Format key ideas as bullet list"""
        if not key_ideas:
            return ""
        
        lines = ["Key Ideas:"]
        for idea in key_ideas:
            lines.append(f"- {idea}")
        
        return "\n".join(lines) + "\n"
    
    def _format_tables(self, tables: List[Dict[str, Any]]) -> str:
        """Format tables for Google Docs"""
        if not tables:
            return ""
        
        formatted = []
        for table in tables:
            content = table.get('content', '')
            # Remove markdown table delimiters for clean copy-paste
            clean_content = self._clean_table_for_google_docs(content)
            formatted.append(clean_content)
        
        return "\n\n".join(formatted) + "\n"
    
    def _clean_table_for_google_docs(self, table_content: str) -> str:
        """Clean markdown table for Google Docs compatibility"""
        lines = table_content.split('\n')
        cleaned = []
        
        for line in lines:
            # Skip separator lines (---|---)
            if re.match(r'^\s*\|?\s*[-:]+\s*\|', line):
                continue
            
            # Clean up pipe delimiters
            line = line.strip()
            if line.startswith('|'):
                line = line[1:]
            if line.endswith('|'):
                line = line[:-1]
            
            # Replace pipes with tabs for better Google Docs formatting
            line = ' | '.join(cell.strip() for cell in line.split('|'))
            cleaned.append(line)
        
        return '\n'.join(cleaned)
    
    def _format_code_blocks(self, code_blocks: List[Dict[str, Any]]) -> str:
        """Format code blocks for Google Docs"""
        if not code_blocks:
            return ""
        
        formatted = []
        for block in code_blocks:
            lang = block.get('language', 'unknown')
            code = block.get('code', '')
            formatted.append(f"[{lang.upper()} CODE]\n{code}\n")
        
        return "\n".join(formatted) + "\n"
    
    def _format_prompts(self, prompts: List[str]) -> str:
        """Format AI prompts"""
        if not prompts:
            return ""
        
        lines = ["AI-Ready Prompts:"]
        for i, prompt in enumerate(prompts, 1):
            lines.append(f"{i}. {prompt}")
        
        return "\n".join(lines) + "\n"
    
    def _format_tags(self, tags: List[str]) -> str:
        """Format tags"""
        return "Tags: " + " ".join(tags) + "\n"
    
    def _extract_metadata(self, ingested_doc: Any) -> Dict[str, Any]:
        """Extract metadata for export"""
        return {
            "filename": ingested_doc.metadata.filename,
            "file_type": ingested_doc.metadata.file_type.value,
            "domain": ingested_doc.metadata.domain.value,
            "size_bytes": ingested_doc.metadata.size_bytes,
            "processing_time": ingested_doc.processing_time,
            "schema_count": len(ingested_doc.schemas),
            "chunk_count": len(ingested_doc.chunks)
        }
    
    def _generate_plain_text(self, doc: FormattedDocument) -> str:
        """
        Generate plain text output optimized for Google Docs
        
        Args:
            doc: Formatted document
            
        Returns:
            Plain text content
        """
        lines = []
        
        # Title
        lines.append(doc.title.upper())
        lines.append("=" * len(doc.title))
        lines.append("")
        
        # Apply template-specific formatting
        if self.template_style == TemplateStyle.ACADEMIC:
            lines.extend(self._apply_academic_template(doc))
        elif self.template_style == TemplateStyle.TECHNICAL:
            lines.extend(self._apply_technical_template(doc))
        elif self.template_style == TemplateStyle.DATA_SCIENCE:
            lines.extend(self._apply_data_science_template(doc))
        else:
            lines.extend(self._apply_general_template(doc))
        
        return "\n".join(lines)
    
    def _apply_general_template(self, doc: FormattedDocument) -> List[str]:
        """Apply general template formatting"""
        lines = []
        
        for section in doc.sections:
            # Section title
            if section.level == 2:
                lines.append("")
                lines.append(section.title.upper())
                lines.append("-" * len(section.title))
            else:
                lines.append("")
                lines.append(section.title)
            
            lines.append("")
            lines.append(section.content)
        
        return lines
    
    def _apply_academic_template(self, doc: FormattedDocument) -> List[str]:
        """Apply academic template formatting"""
        lines = []
        
        # Add metadata header
        lines.append("Document Information")
        lines.append("-" * 20)
        for key, value in doc.metadata.items():
            lines.append(f"{key.replace('_', ' ').title()}: {value}")
        lines.append("")
        
        # Sections with formal formatting
        for section in doc.sections:
            lines.append("")
            if section.level == 2:
                lines.append(f"{section.level-1}. {section.title}")
            else:
                lines.append(f"  {section.level-1}.1 {section.title}")
            lines.append("")
            lines.append(section.content)
        
        return lines
    
    def _apply_technical_template(self, doc: FormattedDocument) -> List[str]:
        """Apply technical template formatting"""
        lines = []
        
        # Technical document header
        lines.append("TECHNICAL DOCUMENTATION")
        lines.append("=" * 50)
        lines.append(f"Domain: {doc.metadata.get('domain', 'N/A')}")
        lines.append(f"File: {doc.metadata.get('filename', 'N/A')}")
        lines.append("=" * 50)
        lines.append("")
        
        # Sections with technical formatting
        for section in doc.sections:
            lines.append("")
            lines.append(f"[{section.section_type.upper()}] {section.title}")
            lines.append("-" * 50)
            lines.append(section.content)
        
        return lines
    
    def _apply_data_science_template(self, doc: FormattedDocument) -> List[str]:
        """Apply data science template formatting"""
        lines = []
        
        # Data science header
        lines.append("DATA SCIENCE ANALYSIS")
        lines.append("=" * 50)
        lines.append(f"Dataset: {doc.metadata.get('filename', 'N/A')}")
        lines.append(f"Processing Time: {doc.metadata.get('processing_time', 0):.2f}s")
        lines.append("=" * 50)
        lines.append("")
        
        # Sections with data-focused formatting
        for section in doc.sections:
            if section.section_type == "table":
                lines.append("")
                lines.append(f">>> {section.title}")
                lines.append(section.content)
            elif section.section_type == "code":
                lines.append("")
                lines.append(f"[CODE] {section.title}")
                lines.append(section.content)
            else:
                lines.append("")
                lines.append(section.title)
                lines.append(section.content)
        
        return lines


class PromptBlockGenerator:
    """
    Generate AI-ready prompt blocks from ingested content
    """
    
    def __init__(self):
        pass
    
    def generate_prompt_blocks(
        self,
        ingested_doc: Any,
        target_ai: str = "gpt-4"
    ) -> List[Dict[str, Any]]:
        """
        Generate prompt blocks optimized for specific AI models
        
        Args:
            ingested_doc: Ingested document
            target_ai: Target AI model (gpt-4, midjourney, claude, etc.)
            
        Returns:
            List of prompt blocks
        """
        blocks = []
        
        for i, schema in enumerate(ingested_doc.schemas):
            block = {
                "id": f"prompt_{i+1}",
                "source": ingested_doc.metadata.filename,
                "domain": schema.domain.value,
                "summary": schema.summary,
                "key_ideas": schema.key_ideas,
                "prompts": [],
                "tags": schema.tags,
                "confidence": schema.confidence
            }
            
            # Generate target-specific prompts
            if target_ai == "midjourney":
                block["prompts"] = self._generate_midjourney_prompts(schema)
            elif target_ai == "gpt-4":
                block["prompts"] = self._generate_gpt4_prompts(schema)
            elif target_ai == "claude":
                block["prompts"] = self._generate_claude_prompts(schema)
            else:
                block["prompts"] = schema.prompts
            
            blocks.append(block)
        
        return blocks
    
    def _generate_midjourney_prompts(self, schema: Any) -> List[str]:
        """Generate Midjourney-optimized prompts"""
        prompts = []
        
        # Extract visual descriptions
        visual_keywords = ['design', 'visual', 'color', 'style', 'aesthetic']
        
        if any(kw in schema.summary.lower() for kw in visual_keywords):
            prompt = f"{schema.summary} --ar 16:9 --v 6 --style raw"
            prompts.append(prompt)
        
        return prompts or schema.prompts
    
    def _generate_gpt4_prompts(self, schema: Any) -> List[str]:
        """Generate GPT-4-optimized prompts"""
        prompts = []
        
        # Create structured prompts
        prompt = f"Analyze the following content and provide insights:\n\n"
        prompt += f"Summary: {schema.summary}\n\n"
        
        if schema.key_ideas:
            prompt += "Key Ideas:\n"
            for idea in schema.key_ideas:
                prompt += f"- {idea}\n"
        
        prompt += "\nProvide detailed analysis and actionable recommendations."
        prompts.append(prompt)
        
        return prompts
    
    def _generate_claude_prompts(self, schema: Any) -> List[str]:
        """Generate Claude-optimized prompts"""
        prompts = []
        
        # Create conversational prompts
        prompt = f"I need your help understanding this content:\n\n{schema.summary}\n\n"
        
        if schema.key_ideas:
            prompt += "The main points are:\n"
            for idea in schema.key_ideas:
                prompt += f"- {idea}\n"
            prompt += "\n"
        
        prompt += "Can you explain this in more detail and suggest practical applications?"
        prompts.append(prompt)
        
        return prompts
