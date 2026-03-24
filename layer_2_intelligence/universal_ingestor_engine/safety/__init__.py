"""
Safety and Governance Module

PII/PHI detection, watermark detection, NSFW filtering, and copyright analysis.
"""

import logging
import re
import hashlib
from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass
from pathlib import Path
import json

# Core libraries
import numpy as np
from PIL import Image

# Computer vision
try:
    import cv2
    HAS_OPENCV = True
except ImportError:
    HAS_OPENCV = False

# ML libraries for NSFW detection
try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

from ingestor.config import UniversalIngestorConfig

logger = logging.getLogger(__name__)


@dataclass
class SafetyResult:
    """Safety analysis result."""
    
    success: bool
    is_safe: bool = True
    pii_detected: List[Dict] = None
    phi_detected: List[Dict] = None
    watermarks_detected: List[Dict] = None
    nsfw_score: float = 0.0
    copyright_issues: List[Dict] = None
    blocked_reason: Optional[str] = None
    confidence: float = 0.0
    processing_time: float = 0.0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.pii_detected is None:
            self.pii_detected = []
        if self.phi_detected is None:
            self.phi_detected = []
        if self.watermarks_detected is None:
            self.watermarks_detected = []
        if self.copyright_issues is None:
            self.copyright_issues = []


class PIIDetector:
    """Personally Identifiable Information detector."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.safety.pii_detection
        
        # Compile regex patterns
        self.patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'),
            'ssn': re.compile(r'\b\d{3}-?\d{2}-?\d{4}\b'),
            'credit_card': re.compile(r'\b(?:\d{4}[-\s]?){3}\d{4}\b'),
            'ip_address': re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'),
            'address': re.compile(r'\d+\s+[A-Za-z0-9\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Place|Pl)\b', re.IGNORECASE),
        }
    
    def detect_pii(self, text: str) -> List[Dict]:
        """Detect PII in text."""
        if not self.config.enabled:
            return []
        
        detected_pii = []
        
        for pii_type, pattern in self.patterns.items():
            if pii_type in self.config.types:
                matches = pattern.finditer(text)
                
                for match in matches:
                    detected_pii.append({
                        'type': pii_type,
                        'text': match.group(),
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': 0.9  # High confidence for regex matches
                    })
        
        return detected_pii
    
    def mask_pii(self, text: str, pii_detections: List[Dict]) -> str:
        """Mask detected PII in text."""
        if not pii_detections:
            return text
        
        # Sort by start position (reverse order for replacement)
        sorted_pii = sorted(pii_detections, key=lambda x: x['start'], reverse=True)
        
        masked_text = text
        for pii in sorted_pii:
            mask = '[REDACTED]'
            masked_text = masked_text[:pii['start']] + mask + masked_text[pii['end']:]
        
        return masked_text


class PHIDetector:
    """Protected Health Information detector."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.safety.phi_detection
        
        # Medical terms and patterns
        self.medical_terms = {
            'conditions', 'diagnosis', 'patient', 'medical', 'health', 'prescription',
            'medication', 'treatment', 'therapy', 'surgery', 'hospital', 'clinic',
            'doctor', 'physician', 'nurse', 'symptoms', 'disease', 'illness'
        }
        
        # Date patterns that might indicate medical records
        self.date_pattern = re.compile(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b')
        
        # Medical ID patterns
        self.medical_id_pattern = re.compile(r'\b(?:MRN|DOB|Patient ID):\s*\w+\b', re.IGNORECASE)
    
    def detect_phi(self, text: str) -> List[Dict]:
        """Detect PHI in text."""
        if not self.config.enabled:
            return []
        
        detected_phi = []
        text_lower = text.lower()
        
        # Check for medical context
        medical_score = sum(1 for term in self.medical_terms if term in text_lower) / len(self.medical_terms)
        
        if medical_score > 0.1:  # Threshold for medical context
            # Look for dates in medical context
            date_matches = self.date_pattern.finditer(text)
            for match in date_matches:
                detected_phi.append({
                    'type': 'medical_date',
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': medical_score
                })
            
            # Look for medical IDs
            id_matches = self.medical_id_pattern.finditer(text)
            for match in id_matches:
                detected_phi.append({
                    'type': 'medical_id',
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'confidence': 0.9
                })
        
        return detected_phi


class WatermarkDetector:
    """Watermark detection in images."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.safety.watermark_detection
    
    def detect_watermarks(self, image: np.ndarray) -> List[Dict]:
        """Detect watermarks in image."""
        if not self.config.enabled or not HAS_OPENCV:
            return []
        
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Look for semi-transparent overlays (potential watermarks)
            # This is a simplified approach - real watermark detection is more complex
            
            # Edge detection to find overlay boundaries
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            watermarks = []
            for i, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                
                # Filter by size (watermarks are usually medium-sized)
                if 1000 < area < 50000:
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Check if it's in typical watermark locations
                    h_img, w_img = gray.shape
                    center_x, center_y = x + w//2, y + h//2
                    
                    # Common watermark positions: corners, center
                    is_corner = (center_x < w_img * 0.2 or center_x > w_img * 0.8) and \
                               (center_y < h_img * 0.2 or center_y > h_img * 0.8)
                    
                    is_center = abs(center_x - w_img//2) < w_img * 0.2 and \
                               abs(center_y - h_img//2) < h_img * 0.2
                    
                    if is_corner or is_center:
                        watermarks.append({
                            'bbox': [x, y, w, h],
                            'area': area,
                            'position': 'corner' if is_corner else 'center',
                            'confidence': 0.7  # Medium confidence for this simple method
                        })
            
            return watermarks
            
        except Exception as e:
            logger.error(f"Watermark detection failed: {e}")
            return []


class NSFWDetector:
    """NSFW content detector."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.safety.nsfw_detection
        
        self.classifier = None
        if self.config.enabled and HAS_TRANSFORMERS:
            try:
                self.classifier = pipeline(
                    "image-classification",
                    model=self.config.model
                )
            except Exception as e:
                logger.warning(f"NSFW detector loading failed: {e}")
    
    def check_nsfw(self, image: np.ndarray) -> float:
        """Check if image contains NSFW content."""
        if not self.config.enabled or not self.classifier:
            return 0.0
        
        try:
            # Convert to PIL Image
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3:
                    image_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                else:
                    image_pil = Image.fromarray(image)
            else:
                image_pil = image
            
            # Classify image
            results = self.classifier(image_pil)
            
            # Look for NSFW labels
            nsfw_score = 0.0
            for result in results:
                if any(label in result['label'].lower() for label in ['nsfw', 'adult', 'explicit']):
                    nsfw_score = max(nsfw_score, result['score'])
            
            return nsfw_score
            
        except Exception as e:
            logger.error(f"NSFW detection failed: {e}")
            return 0.0


class CopyrightAnalyzer:
    """Copyright and licensing analysis."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.safety.copyright_detection
        
        # Common copyright indicators
        self.copyright_patterns = [
            re.compile(r'©\s*\d{4}', re.IGNORECASE),
            re.compile(r'copyright\s+\d{4}', re.IGNORECASE),
            re.compile(r'\(c\)\s*\d{4}', re.IGNORECASE),
            re.compile(r'all rights reserved', re.IGNORECASE),
            re.compile(r'proprietary', re.IGNORECASE),
            re.compile(r'confidential', re.IGNORECASE),
        ]
        
        # Known license patterns
        self.license_patterns = {
            'MIT': re.compile(r'MIT License', re.IGNORECASE),
            'GPL': re.compile(r'GNU General Public License', re.IGNORECASE),
            'Apache': re.compile(r'Apache License', re.IGNORECASE),
            'BSD': re.compile(r'BSD License', re.IGNORECASE),
            'Creative Commons': re.compile(r'Creative Commons|CC BY', re.IGNORECASE),
        }
    
    def analyze_copyright(self, text: str) -> List[Dict]:
        """Analyze text for copyright issues."""
        if not self.config.enabled:
            return []
        
        issues = []
        
        # Check for copyright notices
        for pattern in self.copyright_patterns:
            matches = pattern.finditer(text)
            for match in matches:
                issues.append({
                    'type': 'copyright_notice',
                    'text': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'severity': 'medium'
                })
        
        # Check for known licenses
        for license_name, pattern in self.license_patterns.items():
            if pattern.search(text):
                issues.append({
                    'type': 'license_detected',
                    'license': license_name,
                    'severity': 'info'
                })
        
        return issues


class SafetyEngine:
    """Main safety and governance orchestrator."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
        
        # Initialize detectors
        self.pii_detector = PIIDetector(config)
        self.phi_detector = PHIDetector(config)
        self.watermark_detector = WatermarkDetector(config)
        self.nsfw_detector = NSFWDetector(config)
        self.copyright_analyzer = CopyrightAnalyzer(config)
    
    def analyze_safety(self, text: str, image: Optional[np.ndarray] = None) -> SafetyResult:
        """Perform comprehensive safety analysis."""
        try:
            result = SafetyResult(success=True)
            
            # Text analysis
            if text:
                # PII detection
                result.pii_detected = self.pii_detector.detect_pii(text)
                
                # PHI detection
                result.phi_detected = self.phi_detector.detect_phi(text)
                
                # Copyright analysis
                result.copyright_issues = self.copyright_analyzer.analyze_copyright(text)
            
            # Image analysis
            if image is not None:
                # Watermark detection
                result.watermarks_detected = self.watermark_detector.detect_watermarks(image)
                
                # NSFW detection
                result.nsfw_score = self.nsfw_detector.check_nsfw(image)
            
            # Determine if content is safe
            result.is_safe = self._determine_safety(result)
            
            return result
            
        except Exception as e:
            logger.error(f"Safety analysis failed: {e}")
            return SafetyResult(
                success=False,
                is_safe=False,
                error_message=str(e)
            )
    
    def _determine_safety(self, result: SafetyResult) -> bool:
        """Determine if content is safe based on analysis."""
        # Check PII
        if result.pii_detected and self.config.safety.pii_detection.block_on_detection:
            result.blocked_reason = "PII detected"
            return False
        
        # Check PHI
        if result.phi_detected and self.config.safety.phi_detection.block_on_detection:
            result.blocked_reason = "PHI detected"
            return False
        
        # Check NSFW
        if result.nsfw_score > self.config.safety.nsfw_detection.threshold:
            result.blocked_reason = f"NSFW content (score: {result.nsfw_score:.2f})"
            return False
        
        # Check watermarks
        if result.watermarks_detected and self.config.safety.watermark_detection.block_on_detection:
            result.blocked_reason = "Watermarks detected"
            return False
        
        return True


if __name__ == "__main__":
    # Test safety functionality
    from ingestor.config import load_config
    
    config = load_config()
    safety_engine = SafetyEngine(config)
    
    print("🛡️ Testing safety and governance...")
    print(f"OpenCV available: {'✅' if HAS_OPENCV else '❌'}")
    print(f"Transformers available: {'✅' if HAS_TRANSFORMERS else '❌'}")
    
    # Test PII detection
    test_text = "Contact me at john.doe@email.com or call 555-123-4567. My SSN is 123-45-6789."
    
    result = safety_engine.analyze_safety(test_text)
    
    if result.success:
        print(f"✅ Safety analysis complete")
        print(f"🔒 Content is safe: {result.is_safe}")
        print(f"🆔 PII detected: {len(result.pii_detected)}")
        print(f"🏥 PHI detected: {len(result.phi_detected)}")
        print(f"©️ Copyright issues: {len(result.copyright_issues)}")
        
        if result.pii_detected:
            print("📝 Found PII:")
            for pii in result.pii_detected:
                print(f"  - {pii['type']}: {pii['text']}")
    else:
        print(f"❌ Safety analysis failed: {result.error_message}")