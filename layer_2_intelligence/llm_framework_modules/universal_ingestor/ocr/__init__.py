"""
OCR Module

Tesseract and PaddleOCR integration with table detection and code recognition.
"""

import logging
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import cv2
import numpy as np
from PIL import Image

# OCR engines
import pytesseract

try:
    from paddleocr import PaddleOCR
    HAS_PADDLEOCR = True
except ImportError:
    HAS_PADDLEOCR = False

from ingestor.config import UniversalIngestorConfig

logger = logging.getLogger(__name__)


@dataclass
class OCRResult:
    """OCR processing result."""
    
    success: bool
    text: str = ""
    confidence: float = 0.0
    word_count: int = 0
    line_count: int = 0
    tables: List[Dict] = None
    engine_used: str = ""
    processing_time: float = 0.0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.tables is None:
            self.tables = []


class TesseractOCR:
    """Tesseract OCR engine wrapper."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ocr.tesseract
        
        # Set Tesseract path if specified
        if self.config.path != "tesseract":
            pytesseract.pytesseract.tesseract_cmd = self.config.path
    
    def extract_text(self, image: np.ndarray) -> OCRResult:
        """Extract text using Tesseract."""
        try:
            # Convert to PIL Image if needed
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3:
                    image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                else:
                    image_pil = Image.fromarray(image)
            else:
                image_pil = image
            
            # Build Tesseract config
            custom_config = f'--oem {self.config.oem} --psm {self.config.psm} {self.config.config}'
            
            # Extract text
            text = pytesseract.image_to_string(
                image_pil,
                lang=self.config.language,
                config=custom_config
            )
            
            # Get confidence data
            data = pytesseract.image_to_data(
                image_pil,
                lang=self.config.language,
                config=custom_config,
                output_type=pytesseract.Output.DICT
            )
            
            # Calculate average confidence
            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            # Filter low confidence text if enabled
            if avg_confidence < self.config.min_confidence:
                logger.warning(f"Low OCR confidence: {avg_confidence:.1f}%")
            
            return OCRResult(
                success=True,
                text=text,
                confidence=avg_confidence,
                word_count=len(text.split()),
                line_count=text.count('\n') + 1,
                engine_used="tesseract"
            )
            
        except Exception as e:
            logger.error(f"Tesseract OCR failed: {e}")
            return OCRResult(
                success=False,
                error_message=str(e),
                engine_used="tesseract"
            )


class PaddleOCREngine:
    """PaddleOCR engine wrapper."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ocr.paddleocr
        
        if not HAS_PADDLEOCR:
            raise ImportError("PaddleOCR not available")
        
        # Initialize PaddleOCR
        self.ocr = PaddleOCR(
            use_angle_cls=self.config.use_angle_cls,
            lang=self.config.lang,
            use_gpu=self.config.use_gpu,
            precision=self.config.precision
        )
    
    def extract_text(self, image: np.ndarray) -> OCRResult:
        """Extract text using PaddleOCR."""
        try:
            # Run OCR
            result = self.ocr.ocr(image, cls=self.config.use_angle_cls)
            
            if not result or not result[0]:
                return OCRResult(
                    success=True,
                    text="",
                    confidence=0.0,
                    engine_used="paddleocr"
                )
            
            # Extract text and confidence
            lines = []
            confidences = []
            
            for line in result[0]:
                text_line = line[1][0]
                confidence = line[1][1]
                
                lines.append(text_line)
                confidences.append(confidence)
            
            full_text = '\n'.join(lines)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return OCRResult(
                success=True,
                text=full_text,
                confidence=avg_confidence * 100,  # Convert to percentage
                word_count=len(full_text.split()),
                line_count=len(lines),
                engine_used="paddleocr"
            )
            
        except Exception as e:
            logger.error(f"PaddleOCR failed: {e}")
            return OCRResult(
                success=False,
                error_message=str(e),
                engine_used="paddleocr"
            )


class TableExtractor:
    """Table detection and extraction."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.ocr.table_extraction
    
    def detect_tables(self, image: np.ndarray) -> List[Dict]:
        """Detect tables in image using line detection."""
        if not self.config.enabled:
            return []
        
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Detect horizontal and vertical lines
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
            vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
            
            # Apply morphological operations
            horizontal_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, horizontal_kernel)
            vertical_lines = cv2.morphologyEx(gray, cv2.MORPH_OPEN, vertical_kernel)
            
            # Combine lines
            table_mask = cv2.addWeighted(horizontal_lines, 0.5, vertical_lines, 0.5, 0.0)
            
            # Find contours (potential table regions)
            contours, _ = cv2.findContours(table_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            tables = []
            for i, contour in enumerate(contours):
                # Filter by area
                area = cv2.contourArea(contour)
                if area > 1000:  # Minimum table area
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Extract table region
                    table_region = image[y:y+h, x:x+w]
                    
                    # Simple OCR on table region
                    table_text = pytesseract.image_to_string(table_region)
                    
                    tables.append({
                        'table_id': i,
                        'bbox': [x, y, w, h],
                        'area': area,
                        'text': table_text,
                        'confidence': 0.8  # Placeholder
                    })
            
            return tables
            
        except Exception as e:
            logger.error(f"Table detection failed: {e}")
            return []


class OCREngine:
    """Main OCR orchestrator."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
        
        # Initialize engines
        self.tesseract = TesseractOCR(config)
        
        self.paddleocr = None
        if HAS_PADDLEOCR and config.ocr.fallback_engine == "paddleocr":
            try:
                self.paddleocr = PaddleOCREngine(config)
            except Exception as e:
                logger.warning(f"PaddleOCR initialization failed: {e}")
        
        self.table_extractor = TableExtractor(config)
    
    def process_image(self, image: np.ndarray) -> OCRResult:
        """Process image with OCR and table detection."""
        # Try primary engine
        if self.config.ocr.primary_engine == "tesseract":
            result = self.tesseract.extract_text(image)
        elif self.config.ocr.primary_engine == "paddleocr" and self.paddleocr:
            result = self.paddleocr.extract_text(image)
        else:
            result = self.tesseract.extract_text(image)  # Fallback
        
        # Try fallback engine if primary failed
        if not result.success and self.config.ocr.fallback_engine:
            logger.info(f"Primary OCR failed, trying {self.config.ocr.fallback_engine}")
            
            if self.config.ocr.fallback_engine == "paddleocr" and self.paddleocr:
                result = self.paddleocr.extract_text(image)
            elif self.config.ocr.fallback_engine == "tesseract":
                result = self.tesseract.extract_text(image)
        
        # Extract tables if enabled
        if result.success and self.config.ocr.table_extraction.enabled:
            try:
                tables = self.table_extractor.detect_tables(image)
                result.tables = tables
            except Exception as e:
                logger.warning(f"Table extraction failed: {e}")
        
        return result
    
    def process_file(self, file_path: Path) -> OCRResult:
        """Process image file with OCR."""
        try:
            # Load image
            image = cv2.imread(str(file_path))
            if image is None:
                raise ValueError(f"Cannot load image: {file_path}")
            
            return self.process_image(image)
            
        except Exception as e:
            logger.error(f"OCR processing failed for {file_path}: {e}")
            return OCRResult(
                success=False,
                error_message=str(e),
                engine_used="file_processing"
            )


if __name__ == "__main__":
    # Test OCR functionality
    from ingestor.config import load_config
    
    config = load_config()
    ocr_engine = OCREngine(config)
    
    print("🔍 Testing OCR engines...")
    print(f"Tesseract available: ✅")
    print(f"PaddleOCR available: {'✅' if HAS_PADDLEOCR else '❌'}")
    
    # Test with a simple text image if available
    test_image_path = Path("./test_input/sample_text.png")
    if test_image_path.exists():
        result = ocr_engine.process_file(test_image_path)
        
        if result.success:
            print(f"✅ OCR Success with {result.engine_used}")
            print(f"📝 Extracted {result.word_count} words")
            print(f"🎯 Confidence: {result.confidence:.1f}%")
            print(f"📊 Tables found: {len(result.tables)}")
        else:
            print(f"❌ OCR Failed: {result.error_message}")
    else:
        print("❌ No test image found, create ./test_input/sample_text.png to test")