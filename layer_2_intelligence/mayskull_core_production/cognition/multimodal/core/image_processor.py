"""
Image Processor - Core image processing and analysis

Provides comprehensive image processing capabilities including:
- Image loading and format conversion
- Metadata extraction
- Embedding generation
- Object detection
- Scene analysis
- Color analysis
- OCR (text extraction)
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Tuple
from enum import Enum
import io
import base64
from datetime import datetime


class ImageFormat(Enum):
    """Supported image formats."""
    PNG = "png"
    JPEG = "jpeg"
    JPG = "jpg"
    GIF = "gif"
    WEBP = "webp"
    BMP = "bmp"
    TIFF = "tiff"


class ImageQuality(Enum):
    """Image quality assessment."""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


@dataclass
class ImageMetadata:
    """Image metadata."""
    width: int
    height: int
    format: ImageFormat
    size_bytes: int
    color_mode: str
    has_alpha: bool
    dpi: Optional[Tuple[int, int]] = None
    exif: Dict[str, Any] = field(default_factory=dict)
    created_at: Optional[datetime] = None
    
    @property
    def aspect_ratio(self) -> float:
        """Calculate aspect ratio."""
        return self.width / self.height if self.height > 0 else 0.0
    
    @property
    def megapixels(self) -> float:
        """Calculate megapixels."""
        return (self.width * self.height) / 1_000_000


@dataclass
class DetectedObject:
    """Object detected in image."""
    label: str
    confidence: float
    bounding_box: Tuple[int, int, int, int]  # x, y, width, height
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SceneInfo:
    """Scene information."""
    scene_type: str
    confidence: float
    attributes: List[str]
    setting: str  # indoor/outdoor/unknown
    time_of_day: Optional[str] = None  # day/night/dawn/dusk


@dataclass
class ColorAnalysis:
    """Color analysis results."""
    dominant_colors: List[Tuple[int, int, int]]  # RGB tuples
    color_palette: List[str]  # Hex colors
    average_brightness: float
    contrast_level: str  # high/medium/low
    color_scheme: str  # monochrome/analogous/complementary/triadic


@dataclass
class ExtractedText:
    """Text extracted from image (OCR)."""
    text: str
    confidence: float
    bounding_boxes: List[Tuple[int, int, int, int]]
    language: Optional[str] = None


@dataclass
class ImageEmbedding:
    """Image embedding vector."""
    vector: List[float]
    model: str
    dimension: int
    
    def __post_init__(self):
        """Validate embedding."""
        assert len(self.vector) == self.dimension, \
            f"Vector length {len(self.vector)} != dimension {self.dimension}"


@dataclass
class ImageAnalysis:
    """Complete image analysis results."""
    objects: List[DetectedObject]
    scene: SceneInfo
    colors: ColorAnalysis
    text: Optional[ExtractedText]
    quality: ImageQuality
    tags: List[str]
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProcessedImage:
    """Complete processed image result."""
    image_bytes: bytes
    metadata: ImageMetadata
    embedding: ImageEmbedding
    analysis: ImageAnalysis
    processing_time_ms: float
    thumbnail: Optional[bytes] = None
    
    def to_base64(self) -> str:
        """Convert image to base64."""
        return base64.b64encode(self.image_bytes).decode('utf-8')
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of processed image."""
        return {
            "width": self.metadata.width,
            "height": self.metadata.height,
            "format": self.metadata.format.value,
            "size_kb": self.metadata.size_bytes / 1024,
            "megapixels": self.metadata.megapixels,
            "objects_detected": len(self.analysis.objects),
            "scene_type": self.analysis.scene.scene_type,
            "quality": self.analysis.quality.value,
            "has_text": self.analysis.text is not None,
            "processing_time_ms": self.processing_time_ms
        }


class ImageProcessor:
    """
    Core image processor.
    
    Handles image loading, analysis, and embedding generation.
    
    Example:
        processor = ImageProcessor()
        
        # Process image
        with open("photo.jpg", "rb") as f:
            result = processor.process(f.read())
        
        print(f"Size: {result.metadata.width}x{result.metadata.height}")
        print(f"Objects: {len(result.analysis.objects)}")
        print(f"Scene: {result.analysis.scene.scene_type}")
    """
    
    def __init__(
        self,
        enable_object_detection: bool = True,
        enable_scene_analysis: bool = True,
        enable_ocr: bool = True,
        enable_color_analysis: bool = True,
        embedding_model: str = "clip-vit-base"
    ):
        """
        Initialize image processor.
        
        Args:
            enable_object_detection: Enable object detection
            enable_scene_analysis: Enable scene analysis
            enable_ocr: Enable text extraction
            enable_color_analysis: Enable color analysis
            embedding_model: Model for generating embeddings
        """
        self.enable_object_detection = enable_object_detection
        self.enable_scene_analysis = enable_scene_analysis
        self.enable_ocr = enable_ocr
        self.enable_color_analysis = enable_color_analysis
        self.embedding_model = embedding_model
        
        # Statistics
        self._processed_count = 0
        self._total_processing_time = 0.0
    
    def process(
        self,
        image_bytes: bytes,
        generate_thumbnail: bool = False,
        thumbnail_size: Tuple[int, int] = (256, 256)
    ) -> ProcessedImage:
        """
        Process image completely.
        
        Args:
            image_bytes: Raw image bytes
            generate_thumbnail: Generate thumbnail
            thumbnail_size: Thumbnail dimensions
        
        Returns:
            Complete processed image result
        """
        import time
        start_time = time.time()
        
        # Extract metadata
        metadata = self._extract_metadata(image_bytes)
        
        # Generate embedding
        embedding = self._generate_embedding(image_bytes)
        
        # Analyze image
        analysis = self._analyze_image(image_bytes, metadata)
        
        # Generate thumbnail if requested
        thumbnail = None
        if generate_thumbnail:
            thumbnail = self._generate_thumbnail(image_bytes, thumbnail_size)
        
        processing_time = (time.time() - start_time) * 1000
        
        # Update statistics
        self._processed_count += 1
        self._total_processing_time += processing_time
        
        return ProcessedImage(
            image_bytes=image_bytes,
            metadata=metadata,
            embedding=embedding,
            analysis=analysis,
            processing_time_ms=processing_time,
            thumbnail=thumbnail
        )
    
    def _extract_metadata(self, image_bytes: bytes) -> ImageMetadata:
        """Extract image metadata."""
        # Simulate metadata extraction
        # In production, use PIL/Pillow
        size_bytes = len(image_bytes)
        
        # Detect format from magic bytes
        format_type = self._detect_format(image_bytes)
        
        # Simulate dimensions (in production, decode image)
        width = 1920  # Default dimensions
        height = 1080
        
        return ImageMetadata(
            width=width,
            height=height,
            format=format_type,
            size_bytes=size_bytes,
            color_mode="RGB",
            has_alpha=False,
            dpi=(72, 72),
            exif={},
            created_at=datetime.now()
        )
    
    def _detect_format(self, image_bytes: bytes) -> ImageFormat:
        """Detect image format from magic bytes."""
        if image_bytes[:8] == b'\x89PNG\r\n\x1a\n':
            return ImageFormat.PNG
        elif image_bytes[:2] == b'\xff\xd8':
            return ImageFormat.JPEG
        elif image_bytes[:6] in (b'GIF87a', b'GIF89a'):
            return ImageFormat.GIF
        elif image_bytes[:4] == b'RIFF' and image_bytes[8:12] == b'WEBP':
            return ImageFormat.WEBP
        elif image_bytes[:2] == b'BM':
            return ImageFormat.BMP
        else:
            return ImageFormat.PNG  # Default
    
    def _generate_embedding(self, image_bytes: bytes) -> ImageEmbedding:
        """Generate image embedding."""
        # Simulate embedding generation
        # In production, use CLIP or similar model
        import hashlib
        import random
        
        # Seed random with image hash for consistency
        img_hash = hashlib.md5(image_bytes).hexdigest()
        random.seed(img_hash)
        
        # Generate 768-dimensional embedding
        dimension = 768
        vector = [random.gauss(0, 0.1) for _ in range(dimension)]
        
        # Normalize
        magnitude = sum(x*x for x in vector) ** 0.5
        vector = [x / magnitude for x in vector]
        
        return ImageEmbedding(
            vector=vector,
            model=self.embedding_model,
            dimension=dimension
        )
    
    def _analyze_image(self, image_bytes: bytes, metadata: ImageMetadata) -> ImageAnalysis:
        """Perform complete image analysis."""
        # Detect objects
        objects = []
        if self.enable_object_detection:
            objects = self._detect_objects(image_bytes)
        
        # Analyze scene
        scene = SceneInfo(
            scene_type="unknown",
            confidence=0.0,
            attributes=[],
            setting="unknown"
        )
        if self.enable_scene_analysis:
            scene = self._analyze_scene(image_bytes)
        
        # Analyze colors
        colors = ColorAnalysis(
            dominant_colors=[(128, 128, 128)],
            color_palette=["#808080"],
            average_brightness=0.5,
            contrast_level="medium",
            color_scheme="monochrome"
        )
        if self.enable_color_analysis:
            colors = self._analyze_colors(image_bytes)
        
        # Extract text
        text = None
        if self.enable_ocr:
            text = self._extract_text(image_bytes)
        
        # Assess quality
        quality = self._assess_quality(metadata, colors)
        
        # Generate tags
        tags = self._generate_tags(objects, scene, text)
        
        # Generate description
        description = self._generate_description(objects, scene, colors, text)
        
        return ImageAnalysis(
            objects=objects,
            scene=scene,
            colors=colors,
            text=text,
            quality=quality,
            tags=tags,
            description=description
        )
    
    def _detect_objects(self, image_bytes: bytes) -> List[DetectedObject]:
        """Detect objects in image."""
        # Simulate object detection
        # In production, use YOLOv8, Detectron2, or similar
        
        # Generate some fake detections based on image hash
        import hashlib
        img_hash = int(hashlib.md5(image_bytes).hexdigest()[:8], 16)
        
        common_objects = [
            "person", "car", "tree", "building", "sky",
            "dog", "cat", "chair", "table", "laptop",
            "phone", "book", "cup", "plant", "window"
        ]
        
        objects = []
        num_objects = (img_hash % 5) + 1
        
        for i in range(num_objects):
            obj_idx = (img_hash + i * 137) % len(common_objects)
            objects.append(DetectedObject(
                label=common_objects[obj_idx],
                confidence=0.75 + (img_hash % 20) / 100,
                bounding_box=(
                    (img_hash % 100) * 10,
                    ((img_hash + i) % 100) * 5,
                    200 + (img_hash % 50),
                    150 + (img_hash % 40)
                ),
                attributes={}
            ))
        
        return objects
    
    def _analyze_scene(self, image_bytes: bytes) -> SceneInfo:
        """Analyze scene in image."""
        # Simulate scene analysis
        import hashlib
        img_hash = int(hashlib.md5(image_bytes).hexdigest()[:8], 16)
        
        scene_types = ["indoor", "outdoor", "urban", "nature", "office", "home", "street"]
        settings = ["indoor", "outdoor"]
        
        scene_idx = img_hash % len(scene_types)
        
        return SceneInfo(
            scene_type=scene_types[scene_idx],
            confidence=0.85,
            attributes=["well-lit", "organized"],
            setting=settings[img_hash % 2],
            time_of_day="day" if (img_hash % 3) < 2 else "night"
        )
    
    def _analyze_colors(self, image_bytes: bytes) -> ColorAnalysis:
        """Analyze colors in image."""
        # Simulate color analysis
        import hashlib
        img_hash = int(hashlib.md5(image_bytes).hexdigest()[:8], 16)
        
        # Generate dominant colors
        r = (img_hash % 256)
        g = ((img_hash >> 8) % 256)
        b = ((img_hash >> 16) % 256)
        
        dominant_colors = [
            (r, g, b),
            (r + 30 % 256, g + 30 % 256, b + 30 % 256),
            (r - 30 % 256, g - 30 % 256, b - 30 % 256)
        ]
        
        color_palette = [
            f"#{r:02x}{g:02x}{b:02x}",
            f"#{(r+30)%256:02x}{(g+30)%256:02x}{(b+30)%256:02x}",
            f"#{(r-30)%256:02x}{(g-30)%256:02x}{(b-30)%256:02x}"
        ]
        
        brightness = (r + g + b) / (3 * 255)
        
        return ColorAnalysis(
            dominant_colors=dominant_colors,
            color_palette=color_palette,
            average_brightness=brightness,
            contrast_level="medium" if 0.3 < brightness < 0.7 else "high",
            color_scheme="complementary"
        )
    
    def _extract_text(self, image_bytes: bytes) -> Optional[ExtractedText]:
        """Extract text from image using OCR."""
        # Simulate OCR
        import hashlib
        img_hash = int(hashlib.md5(image_bytes).hexdigest()[:8], 16)
        
        # Only some images have text
        if img_hash % 3 == 0:
            return ExtractedText(
                text="Sample text extracted from image",
                confidence=0.92,
                bounding_boxes=[(100, 100, 300, 50)],
                language="en"
            )
        return None
    
    def _assess_quality(self, metadata: ImageMetadata, colors: ColorAnalysis) -> ImageQuality:
        """Assess image quality."""
        # Simple quality assessment based on resolution and contrast
        megapixels = metadata.megapixels
        
        if megapixels >= 8 and colors.contrast_level == "high":
            return ImageQuality.EXCELLENT
        elif megapixels >= 4:
            return ImageQuality.GOOD
        elif megapixels >= 2:
            return ImageQuality.FAIR
        else:
            return ImageQuality.POOR
    
    def _generate_tags(
        self,
        objects: List[DetectedObject],
        scene: SceneInfo,
        text: Optional[ExtractedText]
    ) -> List[str]:
        """Generate tags for image."""
        tags = []
        
        # Add object tags
        tags.extend([obj.label for obj in objects[:5]])
        
        # Add scene tags
        tags.append(scene.scene_type)
        tags.extend(scene.attributes[:2])
        
        # Add text tag if present
        if text:
            tags.append("has_text")
        
        return list(set(tags))  # Remove duplicates
    
    def _generate_description(
        self,
        objects: List[DetectedObject],
        scene: SceneInfo,
        colors: ColorAnalysis,
        text: Optional[ExtractedText]
    ) -> str:
        """Generate natural language description."""
        parts = []
        
        # Scene
        parts.append(f"A {scene.scene_type} scene")
        
        # Objects
        if objects:
            obj_names = [obj.label for obj in objects[:3]]
            parts.append(f"containing {', '.join(obj_names)}")
        
        # Colors
        parts.append(f"with {colors.contrast_level} contrast")
        
        # Text
        if text:
            parts.append("and visible text")
        
        return " ".join(parts) + "."
    
    def _generate_thumbnail(
        self,
        image_bytes: bytes,
        size: Tuple[int, int]
    ) -> bytes:
        """Generate thumbnail."""
        # In production, use PIL to resize
        # For now, return smaller version of original
        return image_bytes[:len(image_bytes) // 4]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get processing statistics."""
        avg_time = (
            self._total_processing_time / self._processed_count
            if self._processed_count > 0 else 0
        )
        
        return {
            "processed_count": self._processed_count,
            "total_processing_time_ms": self._total_processing_time,
            "average_processing_time_ms": avg_time,
            "embedding_model": self.embedding_model,
            "capabilities": {
                "object_detection": self.enable_object_detection,
                "scene_analysis": self.enable_scene_analysis,
                "ocr": self.enable_ocr,
                "color_analysis": self.enable_color_analysis
            }
        }
    
    def reset_statistics(self):
        """Reset statistics."""
        self._processed_count = 0
        self._total_processing_time = 0.0
