"""
Vision Encoders for Multimodal Intelligence

Provides unified interface for vision-language models (CLIP, BLIP) to convert
images into embeddings compatible with the framework's RAG system.

Key Features:
- CLIP: Zero-shot image classification and text-image matching
- BLIP: Image captioning and visual question answering
- Unified embedding space for cross-modal retrieval
- Support for multiple input formats (path, bytes, numpy, PIL)
"""

import torch
import numpy as np
from typing import Union, List, Dict, Any, Optional
from pathlib import Path
from PIL import Image
from abc import ABC, abstractmethod
import logging
from io import BytesIO
import base64

try:
    from transformers import CLIPProcessor, CLIPModel, BlipProcessor, BlipForConditionalGeneration
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("transformers not available - vision encoders will be limited")


logger = logging.getLogger(__name__)


class VisionEncoder(ABC):
    """
    Abstract base class for vision encoders
    
    All vision encoders must implement:
    - encode(): Convert image to embedding vector
    - encode_text(): Convert text to embedding vector (for cross-modal search)
    - caption(): Generate text description of image
    """
    
    def __init__(self, device: Optional[str] = None):
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"[INFO] Vision encoder initialized on device: {self.device}")
    
    @abstractmethod
    async def encode(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> np.ndarray:
        """
        Encode image to embedding vector
        
        Args:
            image: Image as path, bytes, numpy array, or PIL Image
            
        Returns:
            Embedding vector as numpy array
        """
        pass
    
    @abstractmethod
    async def encode_text(self, text: str) -> np.ndarray:
        """
        Encode text to embedding vector (for cross-modal retrieval)
        
        Args:
            text: Text string
            
        Returns:
            Embedding vector as numpy array
        """
        pass
    
    @abstractmethod
    async def caption(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> str:
        """
        Generate caption for image
        
        Args:
            image: Image as path, bytes, numpy array, or PIL Image
            
        Returns:
            Caption text
        """
        pass
    
    def _load_image(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> Image.Image:
        """
        Load image from various formats into PIL Image
        
        Args:
            image: Image in various formats
            
        Returns:
            PIL Image object
        """
        if isinstance(image, Image.Image):
            return image
        elif isinstance(image, str):
            # File path or base64
            if image.startswith('data:image'):
                # Base64 encoded
                image_data = image.split(',')[1]
                image_bytes = base64.b64decode(image_data)
                return Image.open(BytesIO(image_bytes))
            else:
                # File path
                return Image.open(image)
        elif isinstance(image, bytes):
            return Image.open(BytesIO(image))
        elif isinstance(image, np.ndarray):
            return Image.fromarray(image)
        else:
            raise ValueError(f"Unsupported image type: {type(image)}")


class CLIPVisionEncoder(VisionEncoder):
    """
    CLIP-based vision encoder
    
    Uses OpenAI's CLIP model for:
    - Image encoding to embedding space
    - Text encoding for cross-modal retrieval
    - Zero-shot image classification
    
    Model: openai/clip-vit-base-patch32
    """
    
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32", device: Optional[str] = None):
        super().__init__(device)
        
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers library required for CLIP. Install: pip install transformers")
        
        self.model_name = model_name
        logger.info(f"[INFO] Loading CLIP model: {model_name}")
        
        # Load model and processor
        self.processor = CLIPProcessor.from_pretrained(model_name)
        self.model = CLIPModel.from_pretrained(model_name).to(self.device)
        self.model.eval()
        
        logger.info(f"[OK] CLIP encoder ready")
    
    async def encode(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> np.ndarray:
        """
        Encode image using CLIP vision encoder
        
        Args:
            image: Image in supported format
            
        Returns:
            512-dimensional embedding vector
        """
        pil_image = self._load_image(image)
        
        with torch.no_grad():
            inputs = self.processor(images=pil_image, return_tensors="pt").to(self.device)
            image_features = self.model.get_image_features(**inputs)
            
            # Normalize embeddings (standard for CLIP)
            image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            
        return image_features.cpu().numpy()[0]
    
    async def encode_text(self, text: str) -> np.ndarray:
        """
        Encode text using CLIP text encoder
        
        Args:
            text: Text string
            
        Returns:
            512-dimensional embedding vector
        """
        with torch.no_grad():
            inputs = self.processor(text=[text], return_tensors="pt", padding=True).to(self.device)
            text_features = self.model.get_text_features(**inputs)
            
            # Normalize embeddings
            text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            
        return text_features.cpu().numpy()[0]
    
    async def caption(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> str:
        """
        Generate caption using zero-shot classification
        
        Note: CLIP doesn't generate captions natively, so we use zero-shot
        classification with common caption templates. For true captioning,
        use BLIPVisionEncoder.
        
        Args:
            image: Image in supported format
            
        Returns:
            Best matching caption template
        """
        pil_image = self._load_image(image)
        
        # Common caption templates
        templates = [
            "a photo of a person",
            "a photo of an animal",
            "a photo of a building",
            "a photo of nature",
            "a photo of food",
            "a photo of a vehicle",
            "a photo of an object",
            "a screenshot",
            "a diagram",
            "a chart or graph"
        ]
        
        with torch.no_grad():
            inputs = self.processor(
                text=templates,
                images=pil_image,
                return_tensors="pt",
                padding=True
            ).to(self.device)
            
            outputs = self.model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)
            
        best_idx = probs.argmax().item()
        return templates[best_idx]
    
    async def classify(self, image: Union[str, bytes, np.ndarray, Image.Image], 
                      classes: List[str]) -> Dict[str, float]:
        """
        Zero-shot image classification
        
        Args:
            image: Image in supported format
            classes: List of class labels
            
        Returns:
            Dictionary mapping class labels to probabilities
        """
        pil_image = self._load_image(image)
        
        with torch.no_grad():
            inputs = self.processor(
                text=classes,
                images=pil_image,
                return_tensors="pt",
                padding=True
            ).to(self.device)
            
            outputs = self.model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1)
            
        return {cls: prob.item() for cls, prob in zip(classes, probs[0])}


class BLIPVisionEncoder(VisionEncoder):
    """
    BLIP-based vision encoder
    
    Uses Salesforce's BLIP model for:
    - Image encoding to embedding space
    - Image captioning
    - Visual question answering
    
    Model: Salesforce/blip-image-captioning-base
    """
    
    def __init__(self, model_name: str = "Salesforce/blip-image-captioning-base", device: Optional[str] = None):
        super().__init__(device)
        
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers library required for BLIP. Install: pip install transformers")
        
        self.model_name = model_name
        logger.info(f"[INFO] Loading BLIP model: {model_name}")
        
        # Load model and processor
        self.processor = BlipProcessor.from_pretrained(model_name)
        self.model = BlipForConditionalGeneration.from_pretrained(model_name).to(self.device)
        self.model.eval()
        
        logger.info(f"[OK] BLIP encoder ready")
    
    async def encode(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> np.ndarray:
        """
        Encode image using BLIP vision encoder
        
        Args:
            image: Image in supported format
            
        Returns:
            768-dimensional embedding vector
        """
        pil_image = self._load_image(image)
        
        with torch.no_grad():
            inputs = self.processor(images=pil_image, return_tensors="pt").to(self.device)
            # Use vision model to get image features
            vision_outputs = self.model.vision_model(**inputs.pixel_values)
            image_features = vision_outputs.pooler_output
            
        return image_features.cpu().numpy()[0]
    
    async def encode_text(self, text: str) -> np.ndarray:
        """
        Encode text using BLIP text encoder
        
        Args:
            text: Text string
            
        Returns:
            768-dimensional embedding vector
        """
        with torch.no_grad():
            inputs = self.processor(text=[text], return_tensors="pt", padding=True).to(self.device)
            text_outputs = self.model.text_encoder(**inputs)
            text_features = text_outputs.pooler_output
            
        return text_features.cpu().numpy()[0]
    
    async def caption(self, image: Union[str, bytes, np.ndarray, Image.Image]) -> str:
        """
        Generate caption using BLIP
        
        Args:
            image: Image in supported format
            
        Returns:
            Generated caption
        """
        pil_image = self._load_image(image)
        
        with torch.no_grad():
            inputs = self.processor(images=pil_image, return_tensors="pt").to(self.device)
            generated_ids = self.model.generate(**inputs, max_length=50)
            caption = self.processor.decode(generated_ids[0], skip_special_tokens=True)
            
        return caption
    
    async def vqa(self, image: Union[str, bytes, np.ndarray, Image.Image], 
                  question: str) -> str:
        """
        Visual Question Answering
        
        Args:
            image: Image in supported format
            question: Question about the image
            
        Returns:
            Answer to the question
        """
        pil_image = self._load_image(image)
        
        with torch.no_grad():
            inputs = self.processor(
                images=pil_image,
                text=question,
                return_tensors="pt"
            ).to(self.device)
            
            generated_ids = self.model.generate(**inputs, max_length=50)
            answer = self.processor.decode(generated_ids[0], skip_special_tokens=True)
            
        return answer


def get_vision_encoder(encoder_type: str = "clip", **kwargs) -> VisionEncoder:
    """
    Factory function to get vision encoder
    
    Args:
        encoder_type: "clip" or "blip"
        **kwargs: Additional arguments for encoder
        
    Returns:
        VisionEncoder instance
    """
    if encoder_type.lower() == "clip":
        return CLIPVisionEncoder(**kwargs)
    elif encoder_type.lower() == "blip":
        return BLIPVisionEncoder(**kwargs)
    else:
        raise ValueError(f"Unknown encoder type: {encoder_type}. Use 'clip' or 'blip'")
