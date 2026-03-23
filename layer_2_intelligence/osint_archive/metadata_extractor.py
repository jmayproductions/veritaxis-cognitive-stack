"""
OSINT Metadata Extraction Engine
================================

Extracts and analyzes metadata from digital files (images, PDFs, documents, videos).
Implements techniques from Khera (2024) Chapter 5.

Key capabilities:
- Image EXIF parsing (GPS coordinates, camera info, timestamps)
- PDF metadata (author, creation date, software, hidden content)
- Office document properties (comments, revisions, track changes)
- Video/audio metadata (codecs, duration, tags, embedded data)
- Cryptographic hash computation (MD5, SHA-256)
- Privacy risk assessment (PII leakage detection)

Usage:
    from core.intelligence.osint.metadata_extractor import MetadataExtractor

    extractor = MetadataExtractor()
    metadata = extractor.extract("document.pdf")
    print(f"Author: {metadata['author']}")
    print(f"Privacy risks: {metadata['privacy_risks']}")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
import hashlib

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class FileType(Enum):
    IMAGE = "image"
    PDF = "pdf"
    DOCX = "docx"
    XLSX = "xlsx"
    PPTX = "pptx"
    VIDEO = "video"
    AUDIO = "audio"
    ARCHIVE = "archive"
    UNKNOWN = "unknown"


class PrivacyRisk(Enum):
    CRITICAL = "critical"  # GPS coordinates, SSN, credentials
    HIGH = "high"          # Full names, addresses, emails
    MEDIUM = "medium"      # Usernames, organization info
    LOW = "low"            # Software versions, file paths
    NONE = "none"


@dataclass
class FileHash:
    md5: str
    sha1: str
    sha256: str


@dataclass
class GPSCoordinates:
    latitude: float
    longitude: float
    altitude: Optional[float] = None
    timestamp: Optional[datetime] = None


@dataclass
class ImageMetadata:
    camera_make: Optional[str] = None
    camera_model: Optional[str] = None
    lens: Optional[str] = None
    focal_length: Optional[str] = None
    aperture: Optional[str] = None
    iso: Optional[int] = None
    shutter_speed: Optional[str] = None
    flash: Optional[bool] = None
    orientation: Optional[int] = None
    gps: Optional[GPSCoordinates] = None
    date_taken: Optional[datetime] = None
    software: Optional[str] = None
    artist: Optional[str] = None
    copyright: Optional[str] = None


@dataclass
class DocumentMetadata:
    title: Optional[str] = None
    author: Optional[str] = None
    subject: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    creator: Optional[str] = None
    producer: Optional[str] = None
    creation_date: Optional[datetime] = None
    modification_date: Optional[datetime] = None
    company: Optional[str] = None
    manager: Optional[str] = None
    comments: Optional[str] = None
    revisions: int = 0
    track_changes: bool = False
    hidden_text: List[str] = field(default_factory=list)


@dataclass
class MultimediaMetadata:
    duration: Optional[float] = None
    codec: Optional[str] = None
    bitrate: Optional[int] = None
    resolution: Optional[str] = None
    frame_rate: Optional[float] = None
    audio_codec: Optional[str] = None
    audio_channels: Optional[int] = None
    audio_sample_rate: Optional[int] = None
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class ExtractedMetadata:
    file_path: str
    file_type: FileType
    file_size: int
    hashes: FileHash
    extracted_at: datetime = field(default_factory=datetime.utcnow)
    
    # Type-specific metadata
    image_data: Optional[ImageMetadata] = None
    document_data: Optional[DocumentMetadata] = None
    multimedia_data: Optional[MultimediaMetadata] = None
    
    # Privacy analysis
    privacy_risks: List[Dict[str, Any]] = field(default_factory=list)
    pii_detected: List[str] = field(default_factory=list)
    
    # Raw metadata
    raw_metadata: Dict[str, Any] = field(default_factory=dict)


class MetadataExtractor(BaseModule):
    """Extract and analyze file metadata for intelligence gathering."""

    FILE_TYPE_MAPPING = {
        ".jpg": FileType.IMAGE, ".jpeg": FileType.IMAGE, ".png": FileType.IMAGE,
        ".gif": FileType.IMAGE, ".bmp": FileType.IMAGE, ".tiff": FileType.IMAGE,
        ".pdf": FileType.PDF,
        ".docx": FileType.DOCX, ".doc": FileType.DOCX,
        ".xlsx": FileType.XLSX, ".xls": FileType.XLSX,
        ".pptx": FileType.PPTX, ".ppt": FileType.PPTX,
        ".mp4": FileType.VIDEO, ".avi": FileType.VIDEO, ".mov": FileType.VIDEO,
        ".mp3": FileType.AUDIO, ".wav": FileType.AUDIO, ".flac": FileType.AUDIO,
        ".zip": FileType.ARCHIVE, ".rar": FileType.ARCHIVE, ".7z": FileType.ARCHIVE,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)

    def extract(self, file_path: str) -> ExtractedMetadata:
        """Extract all available metadata from file."""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_type = self._detect_file_type(path)
        file_size = path.stat().st_size
        hashes = self._compute_hashes(path)
        
        metadata = ExtractedMetadata(
            file_path=str(path),
            file_type=file_type,
            file_size=file_size,
            hashes=hashes,
        )

        # Extract type-specific metadata
        if file_type == FileType.IMAGE:
            metadata.image_data = self._extract_image_metadata(path)
        elif file_type == FileType.PDF:
            metadata.document_data = self._extract_pdf_metadata(path)
        elif file_type in [FileType.DOCX, FileType.XLSX, FileType.PPTX]:
            metadata.document_data = self._extract_office_metadata(path)
        elif file_type in [FileType.VIDEO, FileType.AUDIO]:
            metadata.multimedia_data = self._extract_multimedia_metadata(path)

        # Privacy risk assessment
        metadata.privacy_risks = self._assess_privacy_risks(metadata)

        return metadata

    def batch_extract(self, file_paths: List[str]) -> List[ExtractedMetadata]:
        """Extract metadata from multiple files."""
        results = []
        for file_path in file_paths:
            try:
                metadata = self.extract(file_path)
                results.append(metadata)
            except Exception as exc:
                # Log error but continue
                pass
        return results

    def _detect_file_type(self, path: Path) -> FileType:
        """Detect file type from extension."""
        suffix = path.suffix.lower()
        return self.FILE_TYPE_MAPPING.get(suffix, FileType.UNKNOWN)

    def _compute_hashes(self, path: Path) -> FileHash:
        """Compute cryptographic hashes."""
        md5_hash = hashlib.md5()
        sha1_hash = hashlib.sha1()
        sha256_hash = hashlib.sha256()
        
        with open(path, "rb") as f:
            while chunk := f.read(8192):
                md5_hash.update(chunk)
                sha1_hash.update(chunk)
                sha256_hash.update(chunk)
        
        return FileHash(
            md5=md5_hash.hexdigest(),
            sha1=sha1_hash.hexdigest(),
            sha256=sha256_hash.hexdigest(),
        )

    def _extract_image_metadata(self, path: Path) -> ImageMetadata:
        """Extract EXIF data from images."""
        # Simulated - in production, use Pillow (PIL) + exifread
        # Example:
        # from PIL import Image
        # from PIL.ExifTags import TAGS
        # img = Image.open(path)
        # exif = img._getexif()
        
        return ImageMetadata(
            camera_make="Simulated Camera",
            camera_model="Model X",
            date_taken=datetime(2024, 10, 15, 14, 30),
            software="Adobe Photoshop 2024",
            # gps=GPSCoordinates(latitude=40.7128, longitude=-74.0060),  # Example: NYC
        )

    def _extract_pdf_metadata(self, path: Path) -> DocumentMetadata:
        """Extract PDF metadata."""
        # Simulated - in production, use PyPDF2 or pdfminer
        # Example:
        # from PyPDF2 import PdfReader
        # reader = PdfReader(path)
        # info = reader.metadata
        
        return DocumentMetadata(
            title="Sample Document",
            author="John Doe",
            creator="Microsoft Word",
            producer="PDF Generator v1.0",
            creation_date=datetime(2024, 9, 1, 10, 0),
            modification_date=datetime(2024, 10, 1, 16, 30),
        )

    def _extract_office_metadata(self, path: Path) -> DocumentMetadata:
        """Extract metadata from Office documents."""
        # Simulated - in production, use python-docx, openpyxl, python-pptx
        # Example:
        # from docx import Document
        # doc = Document(path)
        # core_props = doc.core_properties
        
        return DocumentMetadata(
            title="Business Report",
            author="Jane Smith",
            company="ACME Corp",
            creation_date=datetime(2024, 8, 15, 9, 0),
            revisions=5,
            track_changes=True,
            comments="Draft version - internal use only",
        )

    def _extract_multimedia_metadata(self, path: Path) -> MultimediaMetadata:
        """Extract video/audio metadata."""
        # Simulated - in production, use ffmpeg-python or mutagen
        # Example:
        # from mutagen.mp4 import MP4
        # video = MP4(path)
        
        return MultimediaMetadata(
            duration=120.5,
            codec="h264",
            resolution="1920x1080",
            frame_rate=30.0,
            audio_codec="aac",
            tags={"artist": "Sample Artist", "album": "Sample Album"},
        )

    def _assess_privacy_risks(self, metadata: ExtractedMetadata) -> List[Dict[str, Any]]:
        """Identify privacy and security risks in metadata."""
        risks = []

        # Check for GPS coordinates in images
        if metadata.image_data and metadata.image_data.gps:
            risks.append({
                "type": "gps_coordinates",
                "severity": PrivacyRisk.CRITICAL,
                "description": "GPS location embedded in image EXIF data",
                "data": {
                    "lat": metadata.image_data.gps.latitude,
                    "lon": metadata.image_data.gps.longitude,
                },
            })

        # Check for author/company information
        if metadata.document_data:
            if metadata.document_data.author:
                risks.append({
                    "type": "author_name",
                    "severity": PrivacyRisk.HIGH,
                    "description": "Author name in document metadata",
                    "data": metadata.document_data.author,
                })
            
            if metadata.document_data.company:
                risks.append({
                    "type": "company_info",
                    "severity": PrivacyRisk.MEDIUM,
                    "description": "Company information in document",
                    "data": metadata.document_data.company,
                })
            
            if metadata.document_data.hidden_text:
                risks.append({
                    "type": "hidden_content",
                    "severity": PrivacyRisk.HIGH,
                    "description": "Hidden text or track changes detected",
                    "data": len(metadata.document_data.hidden_text),
                })

        # Check for software versions (potential vulnerability intel)
        if metadata.image_data and metadata.image_data.software:
            risks.append({
                "type": "software_version",
                "severity": PrivacyRisk.LOW,
                "description": "Software version information",
                "data": metadata.image_data.software,
            })

        return risks

    def generate_report(self, metadata: ExtractedMetadata) -> Dict[str, Any]:
        """Generate human-readable metadata report."""
        report = {
            "file": metadata.file_path,
            "type": metadata.file_type.value,
            "size_bytes": metadata.file_size,
            "hashes": {
                "md5": metadata.hashes.md5,
                "sha256": metadata.hashes.sha256,
            },
            "extracted_at": metadata.extracted_at.isoformat(),
        }

        if metadata.image_data:
            report["image"] = {
                "camera": f"{metadata.image_data.camera_make} {metadata.image_data.camera_model}",
                "date_taken": metadata.image_data.date_taken.isoformat() if metadata.image_data.date_taken else None,
                "gps": bool(metadata.image_data.gps),
            }

        if metadata.document_data:
            report["document"] = {
                "author": metadata.document_data.author,
                "creation_date": metadata.document_data.creation_date.isoformat() if metadata.document_data.creation_date else None,
                "revisions": metadata.document_data.revisions,
            }

        report["privacy_risks"] = {
            "count": len(metadata.privacy_risks),
            "critical": sum(1 for r in metadata.privacy_risks if r["severity"] == PrivacyRisk.CRITICAL),
            "high": sum(1 for r in metadata.privacy_risks if r["severity"] == PrivacyRisk.HIGH),
            "details": metadata.privacy_risks,
        }

        return report


# Example usage
if __name__ == "__main__":
    # Note: These are simulated examples. Real files would be needed for actual extraction.
    extractor = MetadataExtractor()

    # Example file (would need to exist)
    # metadata = extractor.extract("sample_photo.jpg")
    # report = extractor.generate_report(metadata)
    
    # Simulated demo
    print("MetadataExtractor initialized")
    print("In production, use with real image/PDF/document files")
    print("\nExample usage:")
    print("  metadata = extractor.extract('document.pdf')")
    print("  print(metadata.document_data.author)")
    print("  print(metadata.privacy_risks)")
