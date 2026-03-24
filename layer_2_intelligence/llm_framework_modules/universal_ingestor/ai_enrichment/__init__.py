"""
AI Enrichment Module

NER, language detection, keyphrase extraction, object detection, and image captioning.
"""

import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path
import json

# Core ML libraries
import numpy as np
from PIL import Image

# NLP libraries
try:
    import spacy
    HAS_SPACY = True
except ImportError:
    HAS_SPACY = False

try:
    from transformers import pipeline, BlipProcessor, BlipForConditionalGeneration
    import torch
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

# Language detection
try:
    from langdetect import detect, DetectorFactory
    DetectorFactory.seed = 0  # Deterministic results
    HAS_LANGDETECT = True
except ImportError:
    HAS_LANGDETECT = False

# Computer vision
try:
    import cv2
    HAS_OPENCV = True
except ImportError:
    HAS_OPENCV = False

from ingestor.config import UniversalIngestorConfig

logger = logging.getLogger(__name__)


@dataclass
class EnrichmentResult:
    """AI enrichment processing result."""
    
    success: bool
    language: Optional[str] = None
    entities: List[Dict] = None
    keyphrases: List[str] = None
    topics: List[str] = None
    objects: List[Dict] = None
    caption: Optional[str] = None
    sentiment: Optional[Dict] = None
    processing_time: float = 0.0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.entities is None:
            self.entities = []
        if self.keyphrases is None:
            self.keyphrases = []
        if self.topics is None:
            self.topics = []
        if self.objects is None:
            self.objects = []


class LanguageDetector:
    """Language detection service."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ai_enrichment.language_detection
        
    def detect_language(self, text: str) -> Optional[str]:
        """Detect language of text."""
        if not self.config.enabled or not HAS_LANGDETECT:
            return None
        
        try:
            # Need minimum text length
            if len(text.strip()) < 10:
                return None
            
            detected = detect(text)
            
            # Only return if confidence is reasonable
            return detected if detected in self.config.supported_languages else None
            
        except Exception as e:
            logger.debug(f"Language detection failed: {e}")
            return None


class NamedEntityRecognizer:
    """Named Entity Recognition using spaCy."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ai_enrichment.ner
        self.nlp = None
        
        if self.config.enabled and HAS_SPACY:
            try:
                # Load spaCy model
                self.nlp = spacy.load(self.config.model)
            except OSError:
                logger.warning(f"spaCy model '{self.config.model}' not found")
                self.nlp = None
    
    def extract_entities(self, text: str) -> List[Dict]:
        """Extract named entities from text."""
        if not self.config.enabled or not self.nlp:
            return []
        
        try:
            # Process text
            doc = self.nlp(text)
            
            entities = []
            for ent in doc.ents:
                if ent.label_ in self.config.entity_types:
                    entities.append({
                        'text': ent.text,
                        'label': ent.label_,
                        'start': ent.start_char,
                        'end': ent.end_char,
                        'confidence': getattr(ent, 'score', 0.9)  # Default confidence
                    })
            
            return entities
            
        except Exception as e:
            logger.error(f"NER extraction failed: {e}")
            return []


class KeyphraseExtractor:
    """Keyphrase extraction service."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ai_enrichment.keyphrase_extraction
        
        # Load keyphrase extraction model if available
        self.extractor = None
        if self.config.enabled and HAS_TRANSFORMERS:
            try:
                self.extractor = pipeline(
                    "token-classification",
                    model=self.config.model,
                    aggregation_strategy="simple"
                )
            except Exception as e:
                logger.warning(f"Keyphrase model loading failed: {e}")
    
    def extract_keyphrases(self, text: str) -> List[str]:
        """Extract keyphrases from text."""
        if not self.config.enabled:
            return []
        
        try:
            # Simple frequency-based extraction if no model
            if not self.extractor:
                return self._simple_keyphrase_extraction(text)
            
            # Use transformer model
            results = self.extractor(text)
            
            keyphrases = []
            for result in results:
                if result['score'] > self.config.min_confidence:
                    keyphrases.append(result['word'])
            
            return keyphrases[:self.config.max_keyphrases]
            
        except Exception as e:
            logger.error(f"Keyphrase extraction failed: {e}")
            return []
    
    def _simple_keyphrase_extraction(self, text: str) -> List[str]:
        """Simple frequency-based keyphrase extraction."""
        import re
        from collections import Counter
        
        # Clean and tokenize
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'by', 'this', 'that', 'is', 'are', 'was',
            'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did'
        }
        
        filtered_words = [w for w in words if w not in stop_words and len(w) > 3]
        
        # Count frequencies
        word_freq = Counter(filtered_words)
        
        # Return top words
        return [word for word, count in word_freq.most_common(self.config.max_keyphrases)]


class ImageCaptioner:
    """Image captioning using BLIP."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ai_enrichment.image_captioning
        
        self.processor = None
        self.model = None
        
        if self.config.enabled and HAS_TRANSFORMERS:
            try:
                self.processor = BlipProcessor.from_pretrained(self.config.model)
                self.model = BlipForConditionalGeneration.from_pretrained(self.config.model)
                
                # Move to GPU if available
                if torch.cuda.is_available() and self.config.use_gpu:
                    self.model = self.model.cuda()
                    
            except Exception as e:
                logger.warning(f"Image captioning model loading failed: {e}")
    
    def generate_caption(self, image: np.ndarray) -> Optional[str]:
        """Generate caption for image."""
        if not self.config.enabled or not self.model:
            return None
        
        try:
            # Convert to PIL Image
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3:
                    image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                else:
                    image_pil = Image.fromarray(image)
            else:
                image_pil = image
            
            # Process image
            inputs = self.processor(image_pil, return_tensors="pt")
            
            if torch.cuda.is_available() and self.config.use_gpu:
                inputs = {k: v.cuda() for k, v in inputs.items()}
            
            # Generate caption
            out = self.model.generate(**inputs, max_length=self.config.max_length)
            caption = self.processor.decode(out[0], skip_special_tokens=True)
            
            return caption
            
        except Exception as e:
            logger.error(f"Image captioning failed: {e}")
            return None


class ObjectDetector:
    """Object detection in images."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ai_enrichment.object_detection
        
        self.detector = None
        if self.config.enabled and HAS_TRANSFORMERS:
            try:
                self.detector = pipeline(
                    "object-detection",
                    model=self.config.model
                )
            except Exception as e:
                logger.warning(f"Object detection model loading failed: {e}")
    
    def detect_objects(self, image: np.ndarray) -> List[Dict]:
        """Detect objects in image."""
        if not self.config.enabled or not self.detector:
            return []
        
        try:
            # Convert to PIL Image
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3:
                    image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                else:
                    image_pil = Image.fromarray(image)
            else:
                image_pil = image
            
            # Detect objects
            results = self.detector(image_pil)
            
            objects = []
            for result in results:
                if result['score'] > self.config.min_confidence:
                    objects.append({
                        'label': result['label'],
                        'confidence': result['score'],
                        'bbox': result['box']
                    })
            
            return objects[:self.config.max_objects]
            
        except Exception as e:
            logger.error(f"Object detection failed: {e}")
            return []


class AIEnrichmentEngine:
    """Main AI enrichment orchestrator."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
        
        # Initialize services
        self.language_detector = LanguageDetector(config)
        self.ner = NamedEntityRecognizer(config)
        self.keyphrase_extractor = KeyphraseExtractor(config)
        self.image_captioner = ImageCaptioner(config)
        self.object_detector = ObjectDetector(config)
    
    def enrich_text(self, text: str) -> EnrichmentResult:
        """Enrich text content with AI analysis."""
        start_time = time.time()
        
        try:
            result = EnrichmentResult(success=True)
            
            # Language detection
            if self.config.ai_enrichment.language_detection.enabled:
                result.language = self.language_detector.detect_language(text)
            
            # Named entity recognition
            if self.config.ai_enrichment.ner.enabled:
                result.entities = self.ner.extract_entities(text)
            
            # Keyphrase extraction
            if self.config.ai_enrichment.keyphrase_extraction.enabled:
                result.keyphrases = self.keyphrase_extractor.extract_keyphrases(text)
            
            result.processing_time = time.time() - start_time
            return result
            
        except Exception as e:
            logger.error(f"Text enrichment failed: {e}")
            return EnrichmentResult(
                success=False,
                error_message=str(e),
                processing_time=time.time() - start_time
            )
    
    def enrich_image(self, image: np.ndarray) -> EnrichmentResult:
        """Enrich image content with AI analysis."""
        start_time = time.time()
        
        try:
            result = EnrichmentResult(success=True)
            
            # Image captioning
            if self.config.ai_enrichment.image_captioning.enabled:
                result.caption = self.image_captioner.generate_caption(image)
            
            # Object detection
            if self.config.ai_enrichment.object_detection.enabled:
                result.objects = self.object_detector.detect_objects(image)
            
            result.processing_time = time.time() - start_time
            return result
            
        except Exception as e:
            logger.error(f"Image enrichment failed: {e}")
            return EnrichmentResult(
                success=False,
                error_message=str(e),
                processing_time=time.time() - start_time
            )
    
    def enrich_content(self, content: str, image: Optional[np.ndarray] = None) -> EnrichmentResult:
        """Enrich mixed content (text + optional image)."""
        # Start with text enrichment
        result = self.enrich_text(content)
        
        # Add image enrichment if provided
        if image is not None:
            image_result = self.enrich_image(image)
            
            if image_result.success:
                result.caption = image_result.caption
                result.objects = image_result.objects
                result.processing_time += image_result.processing_time
        
        return result


if __name__ == "__main__":
    # Test AI enrichment functionality
    from ingestor.config import load_config
    
    config = load_config()
    ai_engine = AIEnrichmentEngine(config)
    
    print("🤖 Testing AI enrichment services...")
    print(f"spaCy available: {'✅' if HAS_SPACY else '❌'}")
    print(f"Transformers available: {'✅' if HAS_TRANSFORMERS else '❌'}")
    print(f"Language detection available: {'✅' if HAS_LANGDETECT else '❌'}")
    
    # Test text enrichment
    test_text = "Apple Inc. is an American multinational technology company founded by Steve Jobs in Cupertino, California."
    
    result = ai_engine.enrich_text(test_text)
    
    if result.success:
        print(f"✅ Text enrichment success")
        print(f"🌍 Language: {result.language}")
        print(f"🏷️ Entities: {len(result.entities)}")
        print(f"🔑 Keyphrases: {len(result.keyphrases)}")
        print(f"⏱️ Processing time: {result.processing_time:.2f}s")
        
        if result.entities:
            print("📝 Found entities:")
            for entity in result.entities:
                print(f"  - {entity['text']} ({entity['label']})")
    else:
        print(f"❌ Text enrichment failed: {result.error_message}")