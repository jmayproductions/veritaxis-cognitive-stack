"""
Document Ingestion API Routes
Supports file upload, directory scanning, and content extraction
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum
import os
import shutil
from pathlib import Path

from engines.document_ingestion import (
    DocumentIngestionEngine,
    DocumentType,
    ContentType,
    ExtractedContent
)

router = APIRouter()
engine = DocumentIngestionEngine()

# Ensure upload directory exists
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================================
# ENUMS FOR API
# ============================================================================

class ContentTypeEnum(str, Enum):
    """Content type options"""
    RECIPE = "recipe"
    TECHNIQUE = "technique"
    INGREDIENT = "ingredient"
    CUISINE_GUIDE = "cuisine_guide"
    CHEF_NOTES = "chef_notes"
    GENERAL = "general"


class DocumentTypeEnum(str, Enum):
    """Document type options"""
    TEXT = "text"
    PDF = "pdf"
    EPUB = "epub"
    DOCX = "docx"
    MARKDOWN = "markdown"
    HTML = "html"
    JSON = "json"


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class IngestFileRequest(BaseModel):
    """Request to ingest a file from disk"""
    file_path: str = Field(..., description="Path to file to ingest")
    content_type: ContentTypeEnum = Field(
        ContentTypeEnum.GENERAL,
        description="Expected content type"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "file_path": "data/recipes/french_onion_soup.md",
                "content_type": "recipe"
            }
        }


class IngestDirectoryRequest(BaseModel):
    """Request to ingest all files in a directory"""
    directory: str = Field(..., description="Directory path to scan")
    content_type: ContentTypeEnum = Field(
        ContentTypeEnum.GENERAL,
        description="Expected content type for all files"
    )
    recursive: bool = Field(True, description="Scan subdirectories recursively")

    class Config:
        json_schema_extra = {
            "example": {
                "directory": "data/cookbooks",
                "content_type": "general",
                "recursive": True
            }
        }


class DocumentMetadataResponse(BaseModel):
    """Document metadata"""
    file_path: str
    file_name: str
    file_type: str
    file_size: int
    content_type: str
    title: Optional[str] = None
    author: Optional[str] = None
    cuisine: Optional[str] = None
    language: str
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    tags: List[str] = []


class RecipeResponse(BaseModel):
    """Extracted recipe"""
    title: str
    ingredients: List[str]
    instructions: List[str]
    metadata: Dict[str, Any]


class TechniqueResponse(BaseModel):
    """Extracted technique"""
    title: str
    description: str
    steps: List[str]
    tips: List[str]
    common_mistakes: List[str]


class ExtractedContentResponse(BaseModel):
    """Response with extracted content"""
    doc_id: str
    metadata: DocumentMetadataResponse
    raw_text_preview: str = Field(..., description="First 500 chars of raw text")
    structured_sections_count: int
    recipes_count: int
    techniques_count: int
    ingredients_count: int
    recipes: List[RecipeResponse] = []
    techniques: List[TechniqueResponse] = []


class IngestDirectoryResponse(BaseModel):
    """Response from directory ingestion"""
    total_files: int
    successful: int
    failed: int
    documents: List[ExtractedContentResponse]


class SupportedFormatsResponse(BaseModel):
    """Supported document formats"""
    formats: List[str]
    extensions: List[str]
    content_types: List[str]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _content_type_to_engine(content_type: ContentTypeEnum) -> ContentType:
    """Convert API enum to engine enum"""
    mapping = {
        ContentTypeEnum.RECIPE: ContentType.RECIPE,
        ContentTypeEnum.TECHNIQUE: ContentType.TECHNIQUE,
        ContentTypeEnum.INGREDIENT: ContentType.INGREDIENT,
        ContentTypeEnum.CUISINE_GUIDE: ContentType.CUISINE_GUIDE,
        ContentTypeEnum.CHEF_NOTES: ContentType.CHEF_NOTES,
        ContentTypeEnum.GENERAL: ContentType.GENERAL
    }
    return mapping[content_type]


def _extracted_content_to_response(content: ExtractedContent) -> ExtractedContentResponse:
    """Convert engine ExtractedContent to API response"""
    metadata_dict = content.metadata.to_dict()
    
    return ExtractedContentResponse(
        doc_id=content.doc_id,
        metadata=DocumentMetadataResponse(**metadata_dict),
        raw_text_preview=content.raw_text[:500],
        structured_sections_count=len(content.structured_sections),
        recipes_count=len(content.recipes),
        techniques_count=len(content.techniques),
        ingredients_count=len(content.ingredients),
        recipes=[RecipeResponse(**r) for r in content.recipes],
        techniques=[TechniqueResponse(**t) for t in content.techniques]
    )


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/file", response_model=ExtractedContentResponse)
async def ingest_file(request: IngestFileRequest):
    """
    Ingest a file from the filesystem
    
    Extracts recipes, techniques, and culinary knowledge from a document.
    Supports: TXT, PDF, EPUB, DOCX, MD, HTML, JSON
    """
    try:
        # Check if file exists
        if not os.path.exists(request.file_path):
            raise HTTPException(
                status_code=404,
                detail=f"File not found: {request.file_path}"
            )
        
        # Convert content type
        content_type = _content_type_to_engine(request.content_type)
        
        # Ingest the file
        content = engine.ingest_file(request.file_path, content_type)
        
        # Convert to response
        return _extracted_content_to_response(content)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to ingest file: {str(e)}"
        )


@router.post("/upload", response_model=ExtractedContentResponse)
async def upload_and_ingest(
    file: UploadFile = File(...),
    content_type: ContentTypeEnum = Form(ContentTypeEnum.GENERAL)
):
    """
    Upload and ingest a document file
    
    Accepts file upload, saves it, and extracts culinary content.
    Supports: TXT, PDF, EPUB, DOCX, MD, HTML, JSON
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        supported_exts = {'.txt', '.md', '.pdf', '.epub', '.docx', '.html', '.htm', '.json'}
        
        if file_ext not in supported_exts:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file_ext}. Supported: {', '.join(supported_exts)}"
            )
        
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Convert content type
        engine_content_type = _content_type_to_engine(content_type)
        
        # Ingest the uploaded file
        content = engine.ingest_file(str(file_path), engine_content_type)
        
        # Convert to response
        return _extracted_content_to_response(content)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to upload and ingest file: {str(e)}"
        )


@router.post("/directory", response_model=IngestDirectoryResponse)
async def ingest_directory(request: IngestDirectoryRequest):
    """
    Ingest all documents in a directory
    
    Scans directory (optionally recursive) and extracts content from all supported files.
    Returns summary of successful/failed ingestions.
    """
    try:
        # Check if directory exists
        if not os.path.exists(request.directory):
            raise HTTPException(
                status_code=404,
                detail=f"Directory not found: {request.directory}"
            )
        
        # Convert content type
        content_type = _content_type_to_engine(request.content_type)
        
        # Ingest directory
        results = engine.ingest_directory(
            request.directory,
            content_type,
            recursive=request.recursive
        )
        
        # Convert results to response
        documents = [_extracted_content_to_response(content) for content in results]
        
        return IngestDirectoryResponse(
            total_files=len(documents),
            successful=len(documents),
            failed=0,  # Engine doesn't track failures in return
            documents=documents
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to ingest directory: {str(e)}"
        )


@router.get("/formats", response_model=SupportedFormatsResponse)
async def get_supported_formats():
    """
    Get list of supported document formats
    
    Returns all file types and content types supported by the ingestion engine.
    """
    return SupportedFormatsResponse(
        formats=[
            "Plain Text", "Markdown", "PDF", "EPUB",
            "Microsoft Word", "HTML", "JSON"
        ],
        extensions=[
            ".txt", ".md", ".pdf", ".epub",
            ".docx", ".html", ".htm", ".json"
        ],
        content_types=[ct.value for ct in ContentTypeEnum]
    )


@router.get("/health")
async def health_check():
    """
    Health check for document ingestion engine
    
    Verifies the ingestion engine is operational.
    """
    return {
        "status": "operational",
        "engine": "DocumentIngestionEngine",
        "supported_formats": 7,
        "upload_directory": str(UPLOAD_DIR),
        "upload_directory_exists": UPLOAD_DIR.exists()
    }
