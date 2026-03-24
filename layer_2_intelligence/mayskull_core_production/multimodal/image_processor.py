"""
MaySkull Image Processor

Vision processing with CLIP embeddings, object detection, and OCR capabilities.
"""

from typing import Any, Optional, Dict, List
from uuid import UUID
import logging
import time
import io

import numpy as np
from PIL import Image

from .modal_processor import ModalProcessor
from .modality import ModalityType, ModalityCapability
from .schemas import (
    ProcessedModal,
    ModalEmbedding,
    ModalityMetadata,
    ModalityConfig
)

logger = logging.getLogger(__name__)


class ImageProcessor(ModalProcessor):
    """
    Image processor with CLIP embeddings and vision analysis.
    
    Capabilities:
    - CLIP-based image embeddings
    - Image resizing and normalization
    - Format conversion
    - Basic feature extraction
    - (Optional) Object detection with YOLO
    - (Optional) OCR with Tesseract
    """
    
    def __init__(
        self,
        config: Optional[ModalityConfig] = None,
        modality_type: ModalityType = ModalityType.IMAGE
    ):
        super().__init__(config, modality_type)
        
        self._capabilities = {
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.NORMALIZE,
            ModalityCapability.EMBED,
            ModalityCapability.EXTRACT_FEATURES,
            ModalityCapability.RESIZE,
            ModalityCapability.CONVERT_FORMAT,
        }
        
        # Model placeholders
        self._clip_model = None
        self._clip_processor = None
        self._device = None
        
        # Supported formats
        self.supported_formats = {
            'jpg', 'jpeg', 'png', 'webp', 'bmp', 'gif', 'tiff'
        }
    
    def initialize(self) -> bool:
        """Initialize CLIP model and processor"""
        if self._initialized:
            return True
        
        try:
            # Try to import transformers (CLIP)
            try:
                from transformers import CLIPProcessor, CLIPModel
                import torch
                
                model_name = self.config.embedding_model
                logger.info(f"Loading CLIP model: {model_name}")
                
                self._clip_model = CLIPModel.from_pretrained(model_name)
                self._clip_processor = CLIPProcessor.from_pretrained(model_name)
                
                # Set device
                if self.config.enable_gpu and torch.cuda.is_available():
                    self._device = torch.device("cuda")
                    self._clip_model.to(self._device)
                    logger.info("Using GPU for image processing")
                else:
                    self._device = torch.device("cpu")
                    logger.info("Using CPU for image processing")
                
                self._clip_model.eval()
                self._initialized = True
                logger.info("Image processor initialized successfully")
                return True
                
            except ImportError:
                logger.warning("transformers not installed, using dummy embeddings")
                self._initialized = True
                return True
                
        except Exception as e:
            logger.error(f"Failed to initialize image processor: {e}")
            return False
    
    def can_process(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata] = None
    ) -> bool:
        """Check if data can be processed as image"""
        # Check if PIL Image
        if isinstance(data, Image.Image):
            return True
        
        # Check if bytes
        if isinstance(data, bytes):
            try:
                Image.open(io.BytesIO(data))
                return True
            except:
                return False
        
        # Check if file path
        if isinstance(data, str):
            try:
                Image.open(data)
                return True
            except:
                return False
        
        # Check metadata
        if metadata:
            return metadata.modality_type == ModalityType.IMAGE
        
        return False
    
    def process(
        self,
        data: Any,
        input_id: UUID,
        metadata: Optional[ModalityMetadata] = None
    ) -> ProcessedModal:
        """Process image and extract features"""
        start_time = time.time()
        
        result = ProcessedModal(
            input_id=input_id,
            modality_type=ModalityType.IMAGE,
            processor_name="ImageProcessor",
            processor_version="1.0",
            gpu_used=self._device.type == "cuda" if self._device else False
        )
        
        try:
            # Validate input
            is_valid, error_msg = self.validate_input(data, metadata)
            if not is_valid:
                result.errors.append(f"Validation failed: {error_msg}")
                return result
            
            # Load image
            image = self._load_image(data)
            if image is None:
                result.errors.append("Failed to load image")
                return result
            
            # Resize if needed
            if self.config.normalize_images:
                image = self._normalize_image(image)
            
            # Extract features
            result.features = self.extract_features(image)
            
            # Generate embedding
            embedding = self.embed(image)
            if embedding:
                result.embedding = embedding
            else:
                result.warnings.append("Failed to generate embedding")
            
            # OCR extraction (if available)
            try:
                text = self._extract_text(image)
                if text:
                    result.extracted_text = text
            except Exception as e:
                result.warnings.append(f"OCR failed: {e}")
            
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            result.errors.append(str(e))
        
        result.processing_time_ms = (time.time() - start_time) * 1000
        return result
    
    def embed(self, data: Any) -> Optional[ModalEmbedding]:
        """Generate CLIP embedding for image"""
        if not self._initialized:
            if not self.initialize():
                return None
        
        try:
            # Load image
            image = self._load_image(data)
            if image is None:
                return None
            
            # Use CLIP if available
            if self._clip_model and self._clip_processor:
                import torch
                
                # Process image
                inputs = self._clip_processor(images=image, return_tensors="pt")
                if self._device:
                    inputs = {k: v.to(self._device) for k, v in inputs.items()}
                
                # Get embeddings
                with torch.no_grad():
                    image_features = self._clip_model.get_image_features(**inputs)
                    embedding_vector = image_features[0].cpu().numpy()
                
                return ModalEmbedding(
                    modality_type=ModalityType.IMAGE,
                    vector=embedding_vector,
                    dimension=len(embedding_vector),
                    model_name=self.config.embedding_model,
                    model_version="1.0",
                    normalized=False
                ).normalize()
            
            else:
                # Dummy embedding (average pixel values)
                logger.warning("Using dummy image embedding (CLIP not available)")
                img_array = np.array(image.resize((224, 224)))
                embedding_vector = img_array.mean(axis=(0, 1))
                
                # Pad to standard dimension
                if len(embedding_vector) < 512:
                    embedding_vector = np.pad(
                        embedding_vector,
                        (0, 512 - len(embedding_vector)),
                        mode='constant'
                    )
                
                return ModalEmbedding(
                    modality_type=ModalityType.IMAGE,
                    vector=embedding_vector,
                    dimension=len(embedding_vector),
                    model_name="dummy",
                    model_version="1.0",
                    normalized=False
                )
            
        except Exception as e:
            logger.error(f"Failed to generate image embedding: {e}")
            return None
    
    def extract_features(self, data: Any) -> Dict[str, Any]:
        """Extract basic image features"""
        try:
            image = self._load_image(data)
            if image is None:
                return {}
            
            return {
                'width': image.width,
                'height': image.height,
                'mode': image.mode,
                'format': getattr(image, 'format', 'unknown'),
                'aspect_ratio': image.width / image.height if image.height > 0 else 0,
                'size_bytes': len(image.tobytes()) if hasattr(image, 'tobytes') else 0,
            }
            
        except Exception as e:
            logger.error(f"Failed to extract image features: {e}")
            return {}
    
    def _load_image(self, data: Any) -> Optional[Image.Image]:
        """Load image from various input types"""
        try:
            if isinstance(data, Image.Image):
                return data
            
            elif isinstance(data, bytes):
                return Image.open(io.BytesIO(data))
            
            elif isinstance(data, str):
                return Image.open(data)
            
            elif isinstance(data, np.ndarray):
                return Image.fromarray(data)
            
            else:
                logger.error(f"Unsupported image data type: {type(data)}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to load image: {e}")
            return None
    
    def _normalize_image(self, image: Image.Image) -> Image.Image:
        """Normalize image size and format"""
        max_w, max_h = self.config.image_max_size
        
        # Resize if too large
        if image.width > max_w or image.height > max_h:
            image.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        
        # Convert to RGB if needed
        if image.mode not in ('RGB', 'L'):
            image = image.convert('RGB')
        
        return image
    
    def _extract_text(self, image: Image.Image) -> Optional[str]:
        """Extract text from image using OCR (if available)"""
        try:
            import pytesseract
            text = pytesseract.image_to_string(image)
            return text.strip() if text else None
        except ImportError:
            # OCR not available
            return None
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return None
    
    def cleanup(self):
        """Cleanup CLIP model and resources"""
        self._clip_model = None
        self._clip_processor = None
        self._device = None
        super().cleanup()
