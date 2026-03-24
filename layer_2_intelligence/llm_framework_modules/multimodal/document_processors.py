"""
Document Format Processors

Support for office documents:
- DOCX (Word documents)
- XLSX (Excel spreadsheets)  
- PPTX (PowerPoint presentations)

Extracts text, tables, images, and metadata for multimodal RAG.
"""

import logging
from typing import Dict, Any, List, Optional, Union, BinaryIO
from pathlib import Path
from dataclasses import dataclass

try:
    from docx import Document as DocxDocument
    from docx.table import Table as DocxTable
    from docx.text.paragraph import Paragraph
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logging.warning("python-docx not available - install: pip install python-docx")

try:
    from openpyxl import load_workbook
    from openpyxl.worksheet.worksheet import Worksheet
    XLSX_AVAILABLE = True
except ImportError:
    XLSX_AVAILABLE = False
    logging.warning("openpyxl not available - install: pip install openpyxl")

try:
    from pptx import Presentation
    from pptx.slide import Slide
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False
    logging.warning("python-pptx not available - install: pip install python-pptx")


logger = logging.getLogger(__name__)


@dataclass
class DocumentContent:
    """Extracted document content"""
    filepath: str
    text: str
    tables: List[Dict[str, Any]]
    images: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    sections: List[Dict[str, Any]]


class DOCXProcessor:
    """
    Microsoft Word document processor
    
    Extracts:
    - Text from paragraphs
    - Tables with structure
    - Images
    - Document properties
    """
    
    def __init__(self, chunk_size: int = 1000):
        """
        Initialize DOCX processor
        
        Args:
            chunk_size: Size of text chunks for RAG
        """
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx required. Install: pip install python-docx")
        
        self.chunk_size = chunk_size
    
    def process_docx(self, docx_path: Union[str, Path]) -> DocumentContent:
        """
        Process Word document
        
        Args:
            docx_path: Path to .docx file
            
        Returns:
            DocumentContent with extracted data
        """
        doc = DocxDocument(str(docx_path))
        
        # Extract text
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append({
                    "text": para.text,
                    "style": para.style.name if para.style else None
                })
        
        full_text = "\n\n".join(p["text"] for p in paragraphs)
        
        # Extract tables
        tables = []
        for i, table in enumerate(doc.tables):
            table_data = []
            for row in table.rows:
                row_data = [cell.text for cell in row.cells]
                table_data.append(row_data)
            
            tables.append({
                "table_id": f"table_{i+1}",
                "data": table_data,
                "num_rows": len(table_data),
                "num_cols": len(table_data[0]) if table_data else 0
            })
        
        # Extract metadata
        metadata = {
            "author": doc.core_properties.author,
            "title": doc.core_properties.title,
            "subject": doc.core_properties.subject,
            "created": doc.core_properties.created,
            "modified": doc.core_properties.modified,
            "num_paragraphs": len(paragraphs),
            "num_tables": len(tables)
        }
        
        # Create sections
        sections = []
        current_section = []
        for para in paragraphs:
            # Detect section headers (Heading styles)
            if para["style"] and "Heading" in para["style"]:
                if current_section:
                    sections.append({
                        "text": "\n".join(p["text"] for p in current_section),
                        "paragraphs": len(current_section)
                    })
                    current_section = []
            
            current_section.append(para)
        
        # Add final section
        if current_section:
            sections.append({
                "text": "\n".join(p["text"] for p in current_section),
                "paragraphs": len(current_section)
            })
        
        # Extract images from DOCX
        images = []
        try:
            for rel in doc.part.rels.values():
                if "image" in rel.target_ref:
                    image_part = rel.target_part
                    images.append({
                        "image_id": rel.rId,
                        "content_type": image_part.content_type,
                        "size_bytes": len(image_part.blob),
                    })
        except Exception as e:
            logger.warning(f"Failed to extract images from DOCX: {e}")
            images = []
        
        logger.info(f"[OK] Processed DOCX: {len(paragraphs)} paragraphs, {len(tables)} tables, {len(images)} images")
        
        return DocumentContent(
            filepath=str(docx_path),
            text=full_text,
            tables=tables,
            images=images,
            metadata=metadata,
            sections=sections
        )


class XLSXProcessor:
    """
    Microsoft Excel spreadsheet processor
    
    Extracts:
    - Data from all sheets
    - Table structures
    - Cell formulas
    - Sheet metadata
    """
    
    def __init__(self):
        """Initialize XLSX processor"""
        if not XLSX_AVAILABLE:
            raise ImportError("openpyxl required. Install: pip install openpyxl")
    
    def process_xlsx(self, xlsx_path: Union[str, Path]) -> DocumentContent:
        """
        Process Excel spreadsheet
        
        Args:
            xlsx_path: Path to .xlsx file
            
        Returns:
            DocumentContent with extracted data
        """
        workbook = load_workbook(str(xlsx_path), data_only=True)
        
        # Extract all sheets
        tables = []
        all_text = []
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            
            # Extract sheet data
            sheet_data = []
            for row in sheet.iter_rows(values_only=True):
                # Convert to strings and filter empty rows
                row_data = [str(cell) if cell is not None else "" for cell in row]
                if any(cell.strip() for cell in row_data):
                    sheet_data.append(row_data)
            
            if sheet_data:
                # Store as table
                tables.append({
                    "table_id": f"sheet_{sheet_name}",
                    "sheet_name": sheet_name,
                    "data": sheet_data,
                    "num_rows": len(sheet_data),
                    "num_cols": len(sheet_data[0]) if sheet_data else 0
                })
                
                # Create text representation
                sheet_text = f"Sheet: {sheet_name}\n"
                for row in sheet_data[:100]:  # Limit for text
                    sheet_text += " | ".join(row) + "\n"
                all_text.append(sheet_text)
        
        full_text = "\n\n".join(all_text)
        
        # Metadata
        metadata = {
            "num_sheets": len(workbook.sheetnames),
            "sheet_names": workbook.sheetnames,
            "total_tables": len(tables)
        }
        
        logger.info(f"[OK] Processed XLSX: {len(tables)} sheets")
        
        return DocumentContent(
            filepath=str(xlsx_path),
            text=full_text,
            tables=tables,
            images=[],
            metadata=metadata,
            sections=[]
        )


class PPTXProcessor:
    """
    Microsoft PowerPoint presentation processor
    
    Extracts:
    - Text from slides
    - Slide titles
    - Notes
    - Speaker notes
    """
    
    def __init__(self):
        """Initialize PPTX processor"""
        if not PPTX_AVAILABLE:
            raise ImportError("python-pptx required. Install: pip install python-pptx")
    
    def process_pptx(self, pptx_path: Union[str, Path]) -> DocumentContent:
        """
        Process PowerPoint presentation
        
        Args:
            pptx_path: Path to .pptx file
            
        Returns:
            DocumentContent with extracted data
        """
        prs = Presentation(str(pptx_path))
        
        # Extract slides
        slides_data = []
        all_text = []
        
        for i, slide in enumerate(prs.slides):
            slide_text = []
            slide_title = None
            
            # Extract text from shapes
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text = shape.text.strip()
                    if text:
                        if slide_title is None and shape.has_text_frame:
                            # First text is usually title
                            slide_title = text
                        slide_text.append(text)
            
            # Extract notes
            notes_text = ""
            if slide.has_notes_slide:
                notes_shape = slide.notes_slide.notes_text_frame
                if notes_shape:
                    notes_text = notes_shape.text
            
            slide_content = "\n".join(slide_text)
            
            slides_data.append({
                "slide_number": i + 1,
                "title": slide_title or f"Slide {i+1}",
                "content": slide_content,
                "notes": notes_text
            })
            
            # Build full text
            slide_full = f"Slide {i+1}: {slide_title or 'Untitled'}\n"
            slide_full += slide_content
            if notes_text:
                slide_full += f"\nNotes: {notes_text}"
            all_text.append(slide_full)
        
        full_text = "\n\n---\n\n".join(all_text)
        
        # Metadata
        metadata = {
            "num_slides": len(prs.slides),
            "slide_titles": [s["title"] for s in slides_data]
        }
        
        logger.info(f"[OK] Processed PPTX: {len(slides_data)} slides")
        
        return DocumentContent(
            filepath=str(pptx_path),
            text=full_text,
            tables=[],
            images=[],
            metadata=metadata,
            sections=slides_data  # Use slides as sections
        )


class DocumentFormatProcessor:
    """
    Unified processor for all document formats
    
    Automatically detects format and routes to appropriate processor
    """
    
    def __init__(self, chunk_size: int = 1000):
        """
        Initialize document processor
        
        Args:
            chunk_size: Size of text chunks for RAG
        """
        self.chunk_size = chunk_size
        self.processors = {
            ".docx": DOCXProcessor(chunk_size) if DOCX_AVAILABLE else None,
            ".xlsx": XLSXProcessor() if XLSX_AVAILABLE else None,
            ".pptx": PPTXProcessor() if PPTX_AVAILABLE else None
        }
    
    def process_document(self, doc_path: Union[str, Path]) -> DocumentContent:
        """
        Process document (auto-detects format)
        
        Args:
            doc_path: Path to document
            
        Returns:
            DocumentContent with extracted data
        """
        path = Path(doc_path)
        ext = path.suffix.lower()
        
        if ext not in self.processors:
            raise ValueError(f"Unsupported document format: {ext}")
        
        processor = self.processors[ext]
        if processor is None:
            raise ImportError(f"Processor for {ext} not available. Install required library.")
        
        if ext == ".docx":
            return processor.process_docx(path)
        elif ext == ".xlsx":
            return processor.process_xlsx(path)
        elif ext == ".pptx":
            return processor.process_pptx(path)
        else:
            raise ValueError(f"No processor for {ext}")
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Chunk text for RAG ingestion
        
        Args:
            text: Full text to chunk
            
        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size):
            chunk = " ".join(words[i:i + self.chunk_size])
            chunks.append(chunk)
        
        return chunks
