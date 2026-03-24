"""
Document Adapter Plugin
======================

Document processing for PDF, DOCX, Markdown, and other formats.

Features:
- PDF extraction (text, images, tables)
- Word document processing (DOCX)
- Markdown parsing and rendering
- HTML conversion
- Document metadata extraction
- OCR for scanned documents
- Document chunking for RAG
- Multi-format export

Requirements:
- pypdf>=4.0.0
- python-docx>=1.1.0
- markdown>=3.5.0
- beautifulsoup4>=4.12.0
- pytesseract>=0.3.10 (optional OCR)
- pillow>=10.0.0

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union, BinaryIO
from dataclasses import dataclass
from pathlib import Path
from enum import Enum
import json

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class DocumentFormat(Enum):
    """Supported document formats."""
    PDF = "pdf"
    DOCX = "docx"
    MARKDOWN = "md"
    HTML = "html"
    TEXT = "txt"
    RTF = "rtf"


@dataclass
class DocumentMetadata:
    """Document metadata."""
    title: Optional[str] = None
    author: Optional[str] = None
    subject: Optional[str] = None
    created: Optional[str] = None
    modified: Optional[str] = None
    pages: Optional[int] = None
    words: Optional[int] = None
    format: Optional[str] = None


@dataclass
class DocumentChunk:
    """Document chunk for RAG systems."""
    text: str
    page: Optional[int] = None
    chunk_id: int = 0
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ExtractedTable:
    """Table extracted from document."""
    headers: List[str]
    rows: List[List[str]]
    page: Optional[int] = None


class DocumentAdapter(Plugin):
    """
    Document processing adapter for PDF, DOCX, Markdown, and more.
    
    Supports:
    - Text extraction
    - Metadata extraction
    - Table extraction
    - Image extraction
    - Format conversion
    - Document chunking
    - OCR for scanned documents
    """
    
    metadata = PluginMetadata(
        id="document_processor",
        name="Document Processor",
        version="1.0.0",
        description="Process PDF, DOCX, Markdown, and other document formats",
        category=PluginCategory.DATA,
        tier=PluginTier.PRO,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["documents", "pdf", "docx", "markdown", "extraction", "ocr"],
        documentation_url="https://docs.llm-framework.io/adapters/document",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize document adapter."""
        super().__init__()
        self.supported_formats = [".pdf", ".docx", ".md", ".html", ".txt", ".rtf"]
        self._loaded = False
        self._ocr_available = False
    
    def load(self) -> None:
        """Load document processing libraries."""
        if self._loaded:
            logger.info("Document Adapter already loaded")
            return
        
        logger.info("Loading Document Adapter...")
        
        try:
            # Import core libraries
            import pypdf
            import docx
            import markdown
            from bs4 import BeautifulSoup
            
            logger.info("Core document libraries loaded")
            
            # Try to load OCR
            try:
                import pytesseract
                from PIL import Image
                self._ocr_available = True
                logger.info("OCR support available")
            except ImportError:
                logger.info("OCR support not available (install pytesseract and pillow)")
            
            self._loaded = True
            logger.info("✓ Document Adapter loaded successfully")
            
        except ImportError as e:
            logger.error(f"Failed to import document libraries: {e}")
            raise RuntimeError(
                "Document processing libraries not installed. "
                "Run: pip install pypdf python-docx markdown beautifulsoup4"
            )
        except Exception as e:
            logger.error(f"Failed to load Document Adapter: {e}")
            raise
    
    def unload(self) -> None:
        """Unload document adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading Document Adapter...")
        self._loaded = False
        self._ocr_available = False
        logger.info("✓ Document Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if document adapter is healthy."""
        return self._loaded
    
    # ========================================================================
    # PDF METHODS
    # ========================================================================
    
    def extract_pdf_text(
        self,
        pdf_path: str,
        pages: Optional[List[int]] = None
    ) -> str:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            pages: List of page numbers to extract (0-indexed), or None for all
        
        Returns:
            Extracted text
        
        Example:
            >>> doc = DocumentAdapter()
            >>> text = doc.extract_pdf_text("document.pdf")
            >>> print(text)
        """
        if not self._loaded:
            raise RuntimeError("Document Adapter not loaded")
        
        from pypdf import PdfReader
        
        logger.info(f"Extracting text from PDF: {pdf_path}")
        
        try:
            reader = PdfReader(pdf_path)
            
            text_parts = []
            page_count = len(reader.pages)
            
            # Determine which pages to process
            if pages is None:
                pages = range(page_count)
            
            for page_num in pages:
                if page_num < page_count:
                    page = reader.pages[page_num]
                    text = page.extract_text()
                    text_parts.append(text)
            
            full_text = "\n\n".join(text_parts)
            
            logger.info(f"✓ Extracted {len(full_text)} characters from {len(pages)} pages")
            return full_text
            
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            raise RuntimeError(f"Failed to extract PDF text: {e}")
    
    def extract_pdf_metadata(self, pdf_path: str) -> DocumentMetadata:
        """
        Extract metadata from PDF file.
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            DocumentMetadata object
        
        Example:
            >>> metadata = doc.extract_pdf_metadata("document.pdf")
            >>> print(f"Title: {metadata.title}")
            >>> print(f"Author: {metadata.author}")
        """
        from pypdf import PdfReader
        
        logger.info(f"Extracting PDF metadata: {pdf_path}")
        
        try:
            reader = PdfReader(pdf_path)
            info = reader.metadata
            
            metadata = DocumentMetadata(
                title=info.title if info and info.title else None,
                author=info.author if info and info.author else None,
                subject=info.subject if info and info.subject else None,
                created=str(info.creation_date) if info and info.creation_date else None,
                modified=str(info.modification_date) if info and info.modification_date else None,
                pages=len(reader.pages),
                format="PDF"
            )
            
            logger.info(f"✓ Metadata extracted: {metadata.pages} pages")
            return metadata
            
        except Exception as e:
            logger.error(f"Metadata extraction failed: {e}")
            raise RuntimeError(f"Failed to extract PDF metadata: {e}")
    
    def extract_pdf_images(
        self,
        pdf_path: str,
        output_dir: str,
        pages: Optional[List[int]] = None
    ) -> List[str]:
        """
        Extract images from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save extracted images
            pages: List of page numbers to extract from
        
        Returns:
            List of paths to extracted images
        """
        from pypdf import PdfReader
        from PIL import Image
        import io
        
        logger.info(f"Extracting images from PDF: {pdf_path}")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            reader = PdfReader(pdf_path)
            image_paths = []
            image_count = 0
            
            if pages is None:
                pages = range(len(reader.pages))
            
            for page_num in pages:
                if page_num < len(reader.pages):
                    page = reader.pages[page_num]
                    
                    if "/XObject" in page["/Resources"]:
                        xobjects = page["/Resources"]["/XObject"].get_object()
                        
                        for obj_name in xobjects:
                            obj = xobjects[obj_name]
                            
                            if obj["/Subtype"] == "/Image":
                                # Extract image data
                                data = obj.get_data()
                                
                                # Save image
                                image_path = output_dir / f"image_{page_num}_{image_count}.png"
                                
                                try:
                                    img = Image.open(io.BytesIO(data))
                                    img.save(image_path)
                                    image_paths.append(str(image_path))
                                    image_count += 1
                                except Exception as e:
                                    logger.warning(f"Failed to save image: {e}")
            
            logger.info(f"✓ Extracted {len(image_paths)} images")
            return image_paths
            
        except Exception as e:
            logger.error(f"Image extraction failed: {e}")
            raise RuntimeError(f"Failed to extract PDF images: {e}")
    
    # ========================================================================
    # DOCX METHODS
    # ========================================================================
    
    def extract_docx_text(self, docx_path: str) -> str:
        """
        Extract text from DOCX file.
        
        Args:
            docx_path: Path to DOCX file
        
        Returns:
            Extracted text
        
        Example:
            >>> text = doc.extract_docx_text("document.docx")
        """
        if not self._loaded:
            raise RuntimeError("Document Adapter not loaded")
        
        from docx import Document
        
        logger.info(f"Extracting text from DOCX: {docx_path}")
        
        try:
            document = Document(docx_path)
            
            # Extract paragraphs
            paragraphs = [p.text for p in document.paragraphs]
            
            # Extract text from tables
            for table in document.tables:
                for row in table.rows:
                    for cell in row.cells:
                        paragraphs.append(cell.text)
            
            text = "\n\n".join(paragraphs)
            
            logger.info(f"✓ Extracted {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
            raise RuntimeError(f"Failed to extract DOCX text: {e}")
    
    def extract_docx_metadata(self, docx_path: str) -> DocumentMetadata:
        """Extract metadata from DOCX file."""
        from docx import Document
        
        logger.info(f"Extracting DOCX metadata: {docx_path}")
        
        try:
            document = Document(docx_path)
            props = document.core_properties
            
            # Count words
            word_count = sum(len(p.text.split()) for p in document.paragraphs)
            
            metadata = DocumentMetadata(
                title=props.title,
                author=props.author,
                subject=props.subject,
                created=str(props.created) if props.created else None,
                modified=str(props.modified) if props.modified else None,
                words=word_count,
                format="DOCX"
            )
            
            logger.info(f"✓ Metadata extracted: {word_count} words")
            return metadata
            
        except Exception as e:
            logger.error(f"Metadata extraction failed: {e}")
            raise RuntimeError(f"Failed to extract DOCX metadata: {e}")
    
    def extract_docx_tables(self, docx_path: str) -> List[ExtractedTable]:
        """
        Extract tables from DOCX file.
        
        Args:
            docx_path: Path to DOCX file
        
        Returns:
            List of extracted tables
        """
        from docx import Document
        
        logger.info(f"Extracting tables from DOCX: {docx_path}")
        
        try:
            document = Document(docx_path)
            tables = []
            
            for table in document.tables:
                # Extract headers (first row)
                headers = [cell.text for cell in table.rows[0].cells]
                
                # Extract data rows
                rows = []
                for row in table.rows[1:]:
                    row_data = [cell.text for cell in row.cells]
                    rows.append(row_data)
                
                tables.append(ExtractedTable(
                    headers=headers,
                    rows=rows
                ))
            
            logger.info(f"✓ Extracted {len(tables)} tables")
            return tables
            
        except Exception as e:
            logger.error(f"Table extraction failed: {e}")
            raise RuntimeError(f"Failed to extract DOCX tables: {e}")
    
    # ========================================================================
    # MARKDOWN METHODS
    # ========================================================================
    
    def parse_markdown(self, markdown_path: str) -> Dict[str, Any]:
        """
        Parse Markdown file to HTML and metadata.
        
        Args:
            markdown_path: Path to Markdown file
        
        Returns:
            Dictionary with 'html' and 'metadata'
        """
        import markdown
        
        logger.info(f"Parsing Markdown: {markdown_path}")
        
        try:
            with open(markdown_path, 'r', encoding='utf-8') as f:
                md_text = f.read()
            
            # Convert to HTML
            md = markdown.Markdown(extensions=['meta', 'tables', 'fenced_code'])
            html = md.convert(md_text)
            
            # Extract metadata
            metadata = getattr(md, 'Meta', {})
            
            logger.info(f"✓ Markdown parsed: {len(html)} characters")
            return {
                "html": html,
                "metadata": metadata,
                "text": md_text
            }
            
        except Exception as e:
            logger.error(f"Markdown parsing failed: {e}")
            raise RuntimeError(f"Failed to parse Markdown: {e}")
    
    def markdown_to_html(self, markdown_path: str, output_path: str) -> str:
        """
        Convert Markdown file to HTML.
        
        Args:
            markdown_path: Path to Markdown file
            output_path: Path to save HTML file
        
        Returns:
            Path to HTML file
        """
        result = self.parse_markdown(markdown_path)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(result['html'])
        
        logger.info(f"✓ HTML saved: {output_path}")
        return output_path
    
    # ========================================================================
    # DOCUMENT CHUNKING FOR RAG
    # ========================================================================
    
    def chunk_document(
        self,
        text: str,
        chunk_size: int = 1000,
        overlap: int = 200,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[DocumentChunk]:
        """
        Split document into chunks for RAG systems.
        
        Args:
            text: Document text
            chunk_size: Maximum characters per chunk
            overlap: Overlap between chunks
            metadata: Optional metadata to attach to chunks
        
        Returns:
            List of document chunks
        
        Example:
            >>> text = doc.extract_pdf_text("document.pdf")
            >>> chunks = doc.chunk_document(text, chunk_size=500)
            >>> print(f"Created {len(chunks)} chunks")
        """
        logger.info(f"Chunking document: {len(text)} characters")
        
        chunks = []
        chunk_id = 0
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            # Try to end at sentence boundary
            if end < len(text):
                last_period = chunk_text.rfind('.')
                last_newline = chunk_text.rfind('\n')
                boundary = max(last_period, last_newline)
                
                if boundary > chunk_size // 2:  # If boundary is reasonable
                    chunk_text = chunk_text[:boundary + 1]
                    end = start + boundary + 1
            
            chunk = DocumentChunk(
                text=chunk_text.strip(),
                chunk_id=chunk_id,
                metadata=metadata
            )
            chunks.append(chunk)
            
            chunk_id += 1
            start = end - overlap
        
        logger.info(f"✓ Created {len(chunks)} chunks")
        return chunks
    
    def chunk_pdf_by_page(self, pdf_path: str) -> List[DocumentChunk]:
        """
        Chunk PDF document by pages.
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            List of chunks (one per page)
        """
        from pypdf import PdfReader
        
        reader = PdfReader(pdf_path)
        chunks = []
        
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            
            chunk = DocumentChunk(
                text=text,
                page=page_num,
                chunk_id=page_num
            )
            chunks.append(chunk)
        
        logger.info(f"✓ Created {len(chunks)} page-based chunks")
        return chunks
    
    # ========================================================================
    # FORMAT CONVERSION
    # ========================================================================
    
    def convert_to_text(self, file_path: str) -> str:
        """
        Convert any supported document format to plain text.
        
        Args:
            file_path: Path to document
        
        Returns:
            Plain text content
        """
        path = Path(file_path)
        extension = path.suffix.lower()
        
        if extension == '.pdf':
            return self.extract_pdf_text(file_path)
        elif extension == '.docx':
            return self.extract_docx_text(file_path)
        elif extension in ['.md', '.markdown']:
            result = self.parse_markdown(file_path)
            return result['text']
        elif extension in ['.txt', '.text']:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported format: {extension}")
    
    def batch_convert(
        self,
        input_dir: str,
        output_dir: str,
        output_format: str = "txt"
    ) -> List[str]:
        """
        Convert all documents in directory to specified format.
        
        Args:
            input_dir: Input directory
            output_dir: Output directory
            output_format: Target format (txt, md, html)
        
        Returns:
            List of output file paths
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        output_files = []
        
        for file_path in input_path.glob("**/*"):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                logger.info(f"Converting: {file_path.name}")
                
                try:
                    text = self.convert_to_text(str(file_path))
                    
                    output_file = output_path / f"{file_path.stem}.{output_format}"
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(text)
                    
                    output_files.append(str(output_file))
                    
                except Exception as e:
                    logger.error(f"Failed to convert {file_path.name}: {e}")
        
        logger.info(f"✓ Converted {len(output_files)} files")
        return output_files
    
    # ========================================================================
    # OCR METHODS
    # ========================================================================
    
    def ocr_image(self, image_path: str, language: str = "eng") -> str:
        """
        Perform OCR on image file.
        
        Args:
            image_path: Path to image
            language: OCR language code
        
        Returns:
            Extracted text
        """
        if not self._ocr_available:
            raise RuntimeError("OCR not available. Install: pip install pytesseract pillow")
        
        import pytesseract
        from PIL import Image
        
        logger.info(f"Performing OCR on: {image_path}")
        
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang=language)
            
            logger.info(f"✓ OCR extracted {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            raise RuntimeError(f"Failed to perform OCR: {e}")
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        ocr = " with OCR" if self._ocr_available else ""
        return f"<DocumentAdapter {status}{ocr}>"
