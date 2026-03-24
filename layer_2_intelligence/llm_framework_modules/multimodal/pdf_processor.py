"""
PDF Processing Module

Comprehensive PDF extraction capabilities including:
- Text extraction (pypdf)
- Table extraction (pdfplumber)
- Image extraction
- Metadata parsing
- Multi-page processing with chunking

Integrates with multimodal RAG for unified document search.

Uses capability registry for explicit dependency management.
"""

import io
import logging
from typing import List, Dict, Any, Optional, Union, BinaryIO
from pathlib import Path
from dataclasses import dataclass
import base64

# NEW: Use capability registry instead of try/except ImportError
from core.capability_registry import capabilities

# Check if multimodal capabilities are available
# This provides clear error messages instead of silent None assignments
if not capabilities.has('multimodal'):
    logger = logging.getLogger(__name__)
    logger.warning(
        "Multimodal capability not available. "
        "Install with: pip install llm-framework[multimodal]"
    )
    # Define placeholder flag for backwards compatibility
    PYPDF_AVAILABLE = False
    PDFPLUMBER_AVAILABLE = False
    PIL_AVAILABLE = False
else:
    # Guaranteed: multimodal packages are available
    import pypdf
    import pdfplumber
    from PIL import Image
    
    PYPDF_AVAILABLE = True
    PDFPLUMBER_AVAILABLE = True
    PIL_AVAILABLE = True


logger = logging.getLogger(__name__)


@dataclass
class PDFPage:
    """Represents a single PDF page"""
    page_number: int
    text: str
    tables: List[Dict[str, Any]]
    images: List[Dict[str, Any]]
    metadata: Dict[str, Any]


@dataclass
class PDFDocument:
    """Represents a complete PDF document"""
    filepath: str
    num_pages: int
    pages: List[PDFPage]
    metadata: Dict[str, Any]
    full_text: str


class PDFProcessor:
    """
    PDF processing with text, table, and image extraction
    
    Features:
    - Extract text from all pages
    - Extract tables with structure preservation
    - Extract embedded images
    - Parse metadata (title, author, creation date, etc.)
    - Handle multi-page documents
    - Chunk text for RAG ingestion
    """
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize PDF processor
        
        Args:
            chunk_size: Size of text chunks for RAG
            chunk_overlap: Overlap between chunks
        """
        if not PYPDF_AVAILABLE:
            raise ImportError("pypdf required for PDF processing. Install: pip install pypdf")
        
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        logger.info("[OK] PDF processor initialized")
    
    def process_pdf(self, pdf_path: Union[str, Path, BinaryIO]) -> PDFDocument:
        """
        Process entire PDF document
        
        Args:
            pdf_path: Path to PDF file or file-like object
            
        Returns:
            PDFDocument with all extracted content
        """
        if isinstance(pdf_path, (str, Path)):
            pdf_path_str = str(pdf_path)
            with open(pdf_path, 'rb') as f:
                return self._process_pdf_file(f, pdf_path_str)
        else:
            return self._process_pdf_file(pdf_path, "stream")
    
    def _process_pdf_file(self, pdf_file: BinaryIO, filepath: str) -> PDFDocument:
        """Internal method to process PDF file object"""
        
        # Extract metadata
        metadata = self.extract_metadata(pdf_file)
        pdf_file.seek(0)
        
        # Extract pages
        pages = []
        reader = pypdf.PdfReader(pdf_file)
        num_pages = len(reader.pages)
        
        for page_num in range(num_pages):
            page = self._process_page(reader, page_num, pdf_file)
            pages.append(page)
        
        # Combine all text
        full_text = "\n\n".join(page.text for page in pages)
        
        logger.info(f"[OK] Processed PDF: {num_pages} pages, {len(full_text)} chars")
        
        return PDFDocument(
            filepath=filepath,
            num_pages=num_pages,
            pages=pages,
            metadata=metadata,
            full_text=full_text
        )
    
    def _process_page(self, reader: pypdf.PdfReader, page_num: int, pdf_file: BinaryIO) -> PDFPage:
        """Process a single PDF page"""
        
        page = reader.pages[page_num]
        
        # Extract text
        text = page.extract_text() or ""
        
        # Extract tables (if pdfplumber available)
        tables = []
        if PDFPLUMBER_AVAILABLE:
            pdf_file.seek(0)
            with pdfplumber.open(pdf_file) as pdf:
                plumber_page = pdf.pages[page_num]
                extracted_tables = plumber_page.extract_tables()
                
                for table_idx, table_data in enumerate(extracted_tables or []):
                    if table_data:
                        tables.append({
                            'table_id': f"page{page_num+1}_table{table_idx+1}",
                            'data': table_data,
                            'num_rows': len(table_data),
                            'num_cols': len(table_data[0]) if table_data else 0
                        })
        
        # Extract images
        images = self._extract_images_from_page(page, page_num)
        
        # Page metadata
        page_metadata = {
            'page_number': page_num + 1,
            'has_text': len(text.strip()) > 0,
            'num_tables': len(tables),
            'num_images': len(images)
        }
        
        return PDFPage(
            page_number=page_num + 1,
            text=text,
            tables=tables,
            images=images,
            metadata=page_metadata
        )
    
    def _extract_images_from_page(self, page: pypdf.PageObject, page_num: int) -> List[Dict[str, Any]]:
        """Extract images from PDF page"""
        images = []
        
        if not PIL_AVAILABLE:
            return images
        
        try:
            if '/XObject' in page['/Resources']:
                xobjects = page['/Resources']['/XObject'].get_object()
                
                for obj_name in xobjects:
                    obj = xobjects[obj_name]
                    
                    if obj['/Subtype'] == '/Image':
                        try:
                            # Extract image data
                            if '/Filter' in obj:
                                if obj['/Filter'] == '/FlateDecode':
                                    data = obj.get_data()
                                    width = obj['/Width']
                                    height = obj['/Height']
                                    
                                    # Create PIL Image
                                    if '/ColorSpace' in obj:
                                        color_space = obj['/ColorSpace']
                                        if color_space == '/DeviceRGB':
                                            mode = 'RGB'
                                        elif color_space == '/DeviceGray':
                                            mode = 'L'
                                        else:
                                            mode = 'RGB'
                                    else:
                                        mode = 'RGB'
                                    
                                    try:
                                        img = Image.frombytes(mode, (width, height), data)
                                        
                                        # Convert to base64
                                        buffer = io.BytesIO()
                                        img.save(buffer, format='PNG')
                                        img_base64 = base64.b64encode(buffer.getvalue()).decode()
                                        
                                        images.append({
                                            'image_id': f"page{page_num+1}_{obj_name}",
                                            'width': width,
                                            'height': height,
                                            'format': mode,
                                            'data': img_base64
                                        })
                                    except Exception as e:
                                        logger.warning(f"[WARN] Failed to decode image: {e}")
                        except Exception as e:
                            logger.warning(f"[WARN] Failed to extract image {obj_name}: {e}")
        except Exception as e:
            logger.warning(f"[WARN] Error extracting images from page {page_num}: {e}")
        
        return images
    
    def extract_metadata(self, pdf_file: BinaryIO) -> Dict[str, Any]:
        """
        Extract PDF metadata
        
        Args:
            pdf_file: PDF file object
            
        Returns:
            Dictionary with metadata fields
        """
        pdf_file.seek(0)
        reader = pypdf.PdfReader(pdf_file)
        
        metadata = {}
        if reader.metadata:
            for key, value in reader.metadata.items():
                # Remove leading slash from keys
                clean_key = key.lstrip('/')
                metadata[clean_key] = value
        
        return metadata
    
    def extract_text(self, pdf_path: Union[str, Path, BinaryIO]) -> str:
        """
        Extract all text from PDF
        
        Args:
            pdf_path: Path to PDF file or file-like object
            
        Returns:
            Full text content
        """
        doc = self.process_pdf(pdf_path)
        return doc.full_text
    
    def extract_tables(self, pdf_path: Union[str, Path, BinaryIO]) -> List[Dict[str, Any]]:
        """
        Extract all tables from PDF
        
        Args:
            pdf_path: Path to PDF file or file-like object
            
        Returns:
            List of tables with metadata
        """
        if not PDFPLUMBER_AVAILABLE:
            logger.warning("[WARN] pdfplumber not available - tables will be empty")
            return []
        
        doc = self.process_pdf(pdf_path)
        
        all_tables = []
        for page in doc.pages:
            all_tables.extend(page.tables)
        
        return all_tables
    
    def extract_images(self, pdf_path: Union[str, Path, BinaryIO]) -> List[Dict[str, Any]]:
        """
        Extract all images from PDF
        
        Args:
            pdf_path: Path to PDF file or file-like object
            
        Returns:
            List of images with metadata
        """
        doc = self.process_pdf(pdf_path)
        
        all_images = []
        for page in doc.pages:
            all_images.extend(page.images)
        
        return all_images
    
    def chunk_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Chunk text for RAG ingestion
        
        Args:
            text: Full text to chunk
            
        Returns:
            List of chunks with metadata
        """
        chunks = []
        
        # Simple word-based chunking
        words = text.split()
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunks.append({
                'text': chunk_text,
                'chunk_id': len(chunks),
                'start_word': i,
                'end_word': i + len(chunk_words),
                'num_words': len(chunk_words)
            })
        
        logger.info(f"[INFO] Created {len(chunks)} chunks from {len(words)} words")
        return chunks
    
    def extract_for_rag(self, pdf_path: Union[str, Path, BinaryIO]) -> Dict[str, Any]:
        """
        Extract and prepare PDF content for RAG ingestion
        
        Returns structured data ready for vector database:
        - Text chunks
        - Table summaries
        - Image descriptions (placeholders for vision encoder)
        
        Args:
            pdf_path: Path to PDF file or file-like object
            
        Returns:
            Dictionary with RAG-ready content
        """
        doc = self.process_pdf(pdf_path)
        
        # Chunk text
        text_chunks = self.chunk_text(doc.full_text)
        
        # Prepare tables
        table_summaries = []
        for page in doc.pages:
            for table in page.tables:
                # Create text representation of table
                table_text = f"Table from page {page.page_number}:\n"
                for row in table['data']:
                    table_text += " | ".join(str(cell) for cell in row) + "\n"
                
                table_summaries.append({
                    'table_id': table['table_id'],
                    'page': page.page_number,
                    'text': table_text,
                    'num_rows': table['num_rows'],
                    'num_cols': table['num_cols']
                })
        
        # Prepare images (placeholders for vision encoding)
        image_placeholders = []
        for page in doc.pages:
            for img in page.images:
                image_placeholders.append({
                    'image_id': img['image_id'],
                    'page': page.page_number,
                    'width': img['width'],
                    'height': img['height'],
                    'data': img['data']  # Base64 encoded
                })
        
        return {
            'document_id': doc.filepath,
            'num_pages': doc.num_pages,
            'metadata': doc.metadata,
            'text_chunks': text_chunks,
            'tables': table_summaries,
            'images': image_placeholders
        }
