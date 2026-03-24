"""
Modality Classification

Automatically detects input modalities and analyzes content types.
Enables intelligent routing to modality-capable models.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set
from enum import Enum
import base64
import mimetypes
from pathlib import Path


class ContentType(Enum):
    """Content types for classification."""
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    DOCUMENT = "document"
    CODE = "code"
    UNKNOWN = "unknown"


class ModalityFeatures(Enum):
    """Modality features detected in content."""
    # Text features
    NATURAL_LANGUAGE = "natural_language"
    CODE = "code"
    STRUCTURED_DATA = "structured_data"
    
    # Visual features
    STATIC_IMAGE = "static_image"
    ANIMATED_IMAGE = "animated_image"
    VIDEO_FRAMES = "video_frames"
    
    # Audio features
    SPEECH = "speech"
    MUSIC = "music"
    SOUND_EFFECTS = "sound_effects"
    
    # Document features
    PDF = "pdf"
    SPREADSHEET = "spreadsheet"
    PRESENTATION = "presentation"


@dataclass
class ModalityInfo:
    """Information about detected modalities."""
    content_type: ContentType
    mime_type: Optional[str]
    features: Set[ModalityFeatures]
    confidence: float
    metadata: Dict[str, Any]
    
    @property
    def requires_vision(self) -> bool:
        """Check if content requires vision capabilities."""
        return self.content_type in {
            ContentType.IMAGE,
            ContentType.VIDEO,
            ContentType.DOCUMENT
        }
    
    @property
    def requires_audio(self) -> bool:
        """Check if content requires audio capabilities."""
        return self.content_type == ContentType.AUDIO
    
    @property
    def is_multimodal(self) -> bool:
        """Check if content spans multiple modalities."""
        return len(self.features) > 1


@dataclass
class ClassificationResult:
    """Result of modality classification."""
    primary_modality: ModalityInfo
    secondary_modalities: List[ModalityInfo]
    raw_content: Any
    
    @property
    def all_modalities(self) -> List[ModalityInfo]:
        """Get all detected modalities."""
        return [self.primary_modality] + self.secondary_modalities
    
    @property
    def requires_vision(self) -> bool:
        """Check if any modality requires vision."""
        return any(m.requires_vision for m in self.all_modalities)
    
    @property
    def requires_audio(self) -> bool:
        """Check if any modality requires audio."""
        return any(m.requires_audio for m in self.all_modalities)
    
    @property
    def is_multimodal(self) -> bool:
        """Check if content is multimodal."""
        return len(self.all_modalities) > 1 or self.primary_modality.is_multimodal


class ModalityClassifier:
    """
    Automatic modality detection and classification.
    
    Analyzes input content to determine:
    - Content type (text, image, audio, video, etc.)
    - Modality features (speech, code, natural language)
    - Required capabilities (vision, audio processing)
    
    Example:
        classifier = ModalityClassifier()
        
        # Classify image
        result = classifier.classify(image_bytes, mime_type="image/jpeg")
        print(result.primary_modality.content_type)  # ContentType.IMAGE
        print(result.requires_vision)  # True
        
        # Classify mixed content
        result = classifier.classify_batch([
            ("What is in this image?", None),
            (image_bytes, "image/jpeg")
        ])
        print(result.is_multimodal)  # True
    """
    
    # MIME type mappings
    IMAGE_MIMES = {
        "image/jpeg", "image/png", "image/gif", "image/webp",
        "image/bmp", "image/tiff", "image/svg+xml"
    }
    
    AUDIO_MIMES = {
        "audio/mpeg", "audio/wav", "audio/ogg", "audio/webm",
        "audio/flac", "audio/aac", "audio/m4a"
    }
    
    VIDEO_MIMES = {
        "video/mp4", "video/webm", "video/ogg", "video/quicktime",
        "video/x-msvideo", "video/x-matroska"
    }
    
    DOCUMENT_MIMES = {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "application/msword",
        "application/vnd.ms-excel",
        "application/vnd.ms-powerpoint"
    }
    
    def __init__(self):
        """Initialize classifier."""
        self._text_patterns = self._build_text_patterns()
    
    def classify(
        self,
        content: Any,
        mime_type: Optional[str] = None,
        filename: Optional[str] = None
    ) -> ClassificationResult:
        """
        Classify a single content item.
        
        Args:
            content: Content to classify (str, bytes, etc.)
            mime_type: Optional MIME type hint
            filename: Optional filename hint
        
        Returns:
            ClassificationResult with detected modalities
        """
        # Detect MIME type if not provided
        if mime_type is None and filename:
            mime_type, _ = mimetypes.guess_type(filename)
        
        # Classify based on content type
        if isinstance(content, str):
            modality = self._classify_text(content, mime_type)
        elif isinstance(content, bytes):
            modality = self._classify_bytes(content, mime_type)
        elif isinstance(content, dict) and "type" in content:
            # Handle structured input
            modality = self._classify_structured(content)
        else:
            modality = ModalityInfo(
                content_type=ContentType.UNKNOWN,
                mime_type=mime_type,
                features=set(),
                confidence=0.0,
                metadata={"error": "Unable to classify content type"}
            )
        
        return ClassificationResult(
            primary_modality=modality,
            secondary_modalities=[],
            raw_content=content
        )
    
    def classify_batch(
        self,
        items: List[tuple[Any, Optional[str]]]
    ) -> ClassificationResult:
        """
        Classify multiple content items.
        
        Args:
            items: List of (content, mime_type) tuples
        
        Returns:
            ClassificationResult with all detected modalities
        """
        if not items:
            raise ValueError("No items to classify")
        
        results = [self.classify(content, mime_type) for content, mime_type in items]
        
        # Determine primary modality (highest confidence)
        primary_idx = max(range(len(results)), key=lambda i: results[i].primary_modality.confidence)
        primary = results[primary_idx].primary_modality
        
        # Collect secondary modalities
        secondary = [
            r.primary_modality for i, r in enumerate(results)
            if i != primary_idx
        ]
        
        return ClassificationResult(
            primary_modality=primary,
            secondary_modalities=secondary,
            raw_content=[item[0] for item in items]
        )
    
    def _classify_text(self, text: str, mime_type: Optional[str]) -> ModalityInfo:
        """Classify text content."""
        features = set()
        metadata = {"length": len(text)}
        
        # Detect code patterns
        if self._is_code(text):
            features.add(ModalityFeatures.CODE)
            content_type = ContentType.CODE
            confidence = 0.9
        # Detect structured data
        elif self._is_structured_data(text):
            features.add(ModalityFeatures.STRUCTURED_DATA)
            content_type = ContentType.TEXT
            confidence = 0.85
        # Natural language
        else:
            features.add(ModalityFeatures.NATURAL_LANGUAGE)
            content_type = ContentType.TEXT
            confidence = 0.95
        
        return ModalityInfo(
            content_type=content_type,
            mime_type=mime_type or "text/plain",
            features=features,
            confidence=confidence,
            metadata=metadata
        )
    
    def _classify_bytes(self, data: bytes, mime_type: Optional[str]) -> ModalityInfo:
        """Classify binary content."""
        metadata = {"size": len(data)}
        
        # Classify by MIME type
        if mime_type:
            if mime_type in self.IMAGE_MIMES:
                return self._classify_image(data, mime_type, metadata)
            elif mime_type in self.AUDIO_MIMES:
                return self._classify_audio(data, mime_type, metadata)
            elif mime_type in self.VIDEO_MIMES:
                return self._classify_video(data, mime_type, metadata)
            elif mime_type in self.DOCUMENT_MIMES:
                return self._classify_document(data, mime_type, metadata)
        
        # Try to detect from magic bytes
        mime_type = self._detect_mime_from_bytes(data)
        if mime_type in self.IMAGE_MIMES:
            return self._classify_image(data, mime_type, metadata)
        elif mime_type in self.AUDIO_MIMES:
            return self._classify_audio(data, mime_type, metadata)
        elif mime_type in self.VIDEO_MIMES:
            return self._classify_video(data, mime_type, metadata)
        
        # Unknown binary
        return ModalityInfo(
            content_type=ContentType.UNKNOWN,
            mime_type=mime_type,
            features=set(),
            confidence=0.5,
            metadata=metadata
        )
    
    def _classify_image(self, data: bytes, mime_type: str, metadata: Dict) -> ModalityInfo:
        """Classify image content."""
        features = {ModalityFeatures.STATIC_IMAGE}
        
        # Check for animated formats
        if mime_type == "image/gif" and b"NETSCAPE2.0" in data:
            features.add(ModalityFeatures.ANIMATED_IMAGE)
        
        return ModalityInfo(
            content_type=ContentType.IMAGE,
            mime_type=mime_type,
            features=features,
            confidence=0.95,
            metadata=metadata
        )
    
    def _classify_audio(self, data: bytes, mime_type: str, metadata: Dict) -> ModalityInfo:
        """Classify audio content."""
        # Default to generic audio
        features = {ModalityFeatures.SPEECH}  # Assume speech by default
        
        return ModalityInfo(
            content_type=ContentType.AUDIO,
            mime_type=mime_type,
            features=features,
            confidence=0.85,
            metadata=metadata
        )
    
    def _classify_video(self, data: bytes, mime_type: str, metadata: Dict) -> ModalityInfo:
        """Classify video content."""
        features = {ModalityFeatures.VIDEO_FRAMES, ModalityFeatures.SPEECH}
        
        return ModalityInfo(
            content_type=ContentType.VIDEO,
            mime_type=mime_type,
            features=features,
            confidence=0.9,
            metadata=metadata
        )
    
    def _classify_document(self, data: bytes, mime_type: str, metadata: Dict) -> ModalityInfo:
        """Classify document content."""
        features = set()
        
        if "pdf" in mime_type:
            features.add(ModalityFeatures.PDF)
        elif "spreadsheet" in mime_type or "excel" in mime_type:
            features.add(ModalityFeatures.SPREADSHEET)
        elif "presentation" in mime_type or "powerpoint" in mime_type:
            features.add(ModalityFeatures.PRESENTATION)
        
        return ModalityInfo(
            content_type=ContentType.DOCUMENT,
            mime_type=mime_type,
            features=features,
            confidence=0.9,
            metadata=metadata
        )
    
    def _classify_structured(self, data: Dict) -> ModalityInfo:
        """Classify structured input (API format)."""
        content_type_str = data.get("type", "unknown")
        
        # Map string types to enum
        type_map = {
            "text": ContentType.TEXT,
            "image": ContentType.IMAGE,
            "audio": ContentType.AUDIO,
            "video": ContentType.VIDEO,
            "document": ContentType.DOCUMENT,
            "code": ContentType.CODE
        }
        
        content_type = type_map.get(content_type_str, ContentType.UNKNOWN)
        
        return ModalityInfo(
            content_type=content_type,
            mime_type=data.get("mime_type"),
            features=set(),
            confidence=1.0 if content_type != ContentType.UNKNOWN else 0.5,
            metadata=data.get("metadata", {})
        )
    
    def _detect_mime_from_bytes(self, data: bytes) -> Optional[str]:
        """Detect MIME type from magic bytes."""
        if len(data) < 8:
            return None
        
        # Common magic bytes
        if data[:2] == b'\xff\xd8':
            return "image/jpeg"
        elif data[:4] == b'\x89PNG':
            return "image/png"
        elif data[:3] == b'GIF':
            return "image/gif"
        elif data[:4] == b'RIFF' and data[8:12] == b'WEBP':
            return "image/webp"
        elif data[:4] == b'%PDF':
            return "application/pdf"
        elif data[:4] in (b'ftyp', b'moov') or data[4:8] == b'ftyp':
            return "video/mp4"
        
        return None
    
    def _is_code(self, text: str) -> bool:
        """Check if text contains code."""
        code_indicators = [
            'def ', 'class ', 'function ', 'import ', 'from ',
            'const ', 'let ', 'var ', 'public ', 'private ',
            '{', '}', '(', ')', ';', '->', '=>'
        ]
        
        # Count code indicators
        count = sum(1 for ind in code_indicators if ind in text)
        
        # Also check for indentation patterns
        lines = text.split('\n')
        indented = sum(1 for line in lines if line.startswith(('    ', '\t')))
        
        return count >= 3 or (indented / max(len(lines), 1)) > 0.3
    
    def _is_structured_data(self, text: str) -> bool:
        """Check if text is structured data (JSON, XML, YAML)."""
        stripped = text.strip()
        
        # JSON
        if (stripped.startswith('{') and stripped.endswith('}')) or \
           (stripped.startswith('[') and stripped.endswith(']')):
            return True
        
        # XML
        if stripped.startswith('<') and stripped.endswith('>'):
            return True
        
        # YAML (heuristic)
        if ':' in text and '\n' in text:
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            colon_lines = sum(1 for l in lines if ':' in l and not l.startswith('#'))
            if colon_lines / max(len(lines), 1) > 0.5:
                return True
        
        return False
    
    def _build_text_patterns(self) -> Dict[str, List[str]]:
        """Build text classification patterns."""
        return {
            "code": [
                r'\bdef\s+\w+\s*\(',
                r'\bclass\s+\w+',
                r'\bfunction\s+\w+\s*\(',
                r'import\s+\w+',
                r'from\s+\w+\s+import'
            ],
            "structured": [
                r'^\s*\{.*\}\s*$',
                r'^\s*\[.*\]\s*$',
                r'^\s*<\w+>.*</\w+>\s*$'
            ]
        }
