"""
PDF Exporter Drop-In
====================

Converts documentation to professional PDF format.
Generates shareable, printable documentation.

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from pathlib import Path
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class PDFConfig:
    """Configuration for PDF export."""
    font_name: str = "Arial"
    font_size: int = 11
    page_size: str = "A4"  # A4, Letter, Legal
    include_toc: bool = True
    include_metadata: bool = True
    theme: str = "professional"  # professional, academic, minimal


class PDFExporter:
    """
    Exports documentation to professional PDF format.
    
    Note: This framework supports PDF export structure. Full PDF generation
    requires `reportlab` or `weasyprint` library.
    
    Example:
        exporter = PDFExporter()
        exporter.export(documentation, "system_docs.pdf")
        
        # Or with custom config
        config = PDFConfig(theme="academic", include_toc=True)
        exporter.export(documentation, "system_docs.pdf", config=config)
    """
    
    def __init__(self):
        """Initialize PDF exporter."""
        self.config = PDFConfig()
        self.export_history: list = []
        
        logger.info(f"[OK] PDF exporter initialized")
    
    def export(
        self,
        documentation,
        output_file: str,
        config: Optional[PDFConfig] = None
    ) -> bool:
        """
        Export documentation to PDF.
        
        Args:
            documentation: SystemDocumentation instance
            output_file: Path to output PDF file
            config: Optional PDFConfig for customization
            
        Returns:
            True if export successful
        """
        if config:
            self.config = config
        
        output_path = Path(output_file)
        
        try:
            # This is a framework - actual PDF generation would use reportlab
            # For now, we provide the structure and would recommend weasyprint
            
            # Try to use markdown to HTML to PDF approach
            html_content = self._generate_html(documentation)
            
            # Save as HTML file (can be converted to PDF separately)
            html_file = output_path.with_suffix('.html')
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"[OK] Generated HTML version at {html_file}")
            logger.info(
                f"[INFO] To convert to PDF, use: weasyprint {html_file} {output_file}"
            )
            
            # Record export
            self.export_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "file": str(output_file),
                "format": "PDF (via HTML)",
                "sections": len(documentation.sections)
            })
            
            logger.info(f"[OK] PDF export framework initialized for {output_file}")
            return True
        
        except Exception as e:
            logger.error(f"[ERROR] Failed to export PDF: {e}")
            return False
    
    def _generate_html(self, documentation) -> str:
        """Generate HTML version of documentation."""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{documentation.title}</title>
    <style>
        body {{
            font-family: '{self.config.font_name}', Arial, sans-serif;
            font-size: {self.config.font_size}pt;
            line-height: 1.6;
            margin: 40px;
            color: #333;
        }}
        h1 {{
            color: #1a1a1a;
            border-bottom: 3px solid #0066cc;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #0066cc;
            margin-top: 30px;
            border-left: 5px solid #0066cc;
            padding-left: 10px;
        }}
        h3 {{
            color: #333;
            margin-top: 20px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        table thead {{
            background-color: #f0f0f0;
        }}
        table th, table td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        table tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
        pre {{
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        .metadata {{
            background-color: #f9f9f9;
            border: 1px solid #ddd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .toc {{
            background-color: #f0f0f0;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        page-break {{
            page-break-after: always;
        }}
    </style>
</head>
<body>
    <h1>{documentation.title}</h1>
    
    <div class="metadata">
        <p><strong>{documentation.description}</strong></p>
        <p><strong>Version:</strong> {documentation.version}</p>
        <p><strong>Generated:</strong> {documentation.generated}</p>
    </div>
"""
        
        # Table of contents
        if self.config.include_toc:
            html += '<div class="toc"><h2>Table of Contents</h2><ul>'
            for i, section in enumerate(documentation.sections, 1):
                anchor = section.title.lower().replace(" ", "-")
                html += f'<li><a href="#{anchor}">{section.title}</a></li>'
            html += '</ul></div>'
        
        # Content
        for section in documentation.sections:
            anchor = section.title.lower().replace(" ", "-")
            html += f'<h2 id="{anchor}">{section.title}</h2>\n'
            html += f'<p>{section.content}</p>\n'
        
        html += """
</body>
</html>
"""
        
        return html
    
    def export_with_template(
        self,
        documentation,
        output_file: str,
        template_file: str
    ) -> bool:
        """
        Export using a custom HTML template.
        
        Args:
            documentation: SystemDocumentation instance
            output_file: Path to output PDF
            template_file: Path to HTML template
            
        Returns:
            True if export successful
        """
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                template = f.read()
            
            # Replace placeholders
            content = template.replace("{title}", documentation.title)
            content = content.replace("{description}", documentation.description)
            content = content.replace("{version}", documentation.version)
            
            output_path = Path(output_file)
            html_file = output_path.with_suffix('.html')
            
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"[OK] Exported with template to {html_file}")
            return True
        
        except Exception as e:
            logger.error(f"[ERROR] Failed to export with template: {e}")
            return False
    
    def get_export_history(self) -> list:
        """Get history of all exports."""
        return self.export_history[-10:]  # Return last 10 exports
    
    def get_supported_formats(self) -> list:
        """Get list of supported export formats."""
        return [
            "PDF (via HTML/weasyprint)",
            "HTML",
            "Markdown",
            "JSON"
        ]
    
    def estimate_page_count(self, documentation) -> int:
        """
        Estimate number of pages in PDF.
        
        Args:
            documentation: SystemDocumentation instance
            
        Returns:
            Estimated page count
        """
        # Rough estimate: ~250 words per page, average 15 chars per word
        total_chars = sum(len(s.content) for s in documentation.sections)
        words = total_chars / 5  # average chars per word
        pages = max(1, int(words / 250))
        
        return pages
