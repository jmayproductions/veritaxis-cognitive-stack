#!/usr/bin/env python3
"""
Fallaxcore - Comprehensive Fallacy, Contradiction & Gaslighting Detection Engine
Priority 4: Integration of veritaxis_contradiction_engine.py into unified Fallaxcore

Role: NLP + rule-based detectors for logical fallacies, contradictions, and manipulation
Assets: Enhanced contradiction detection, fallacy taxonomy, gaslighting patterns
"""

import logging
import json
import sqlite3
from typing import Dict, Any, List, Optional, Union, Tuple
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
from enum import Enum
import uuid
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import NLP dependencies
try:
    from transformers import pipeline
    from sentence_transformers import SentenceTransformer, util
    import torch
except ImportError as e:
    logger.warning(f"Could not import NLP dependencies: {e}")

# Import existing contradiction engine components
try:
    from engines.veritaxis_contradiction_engine import (
        init_db, save_contradiction, generate_esa_modifier_report,
        detect_contradiction as legacy_detect_contradiction
    )
except ImportError as e:
    logger.warning(f"Could not import legacy contradiction engine: {e}")


class FallacyType(Enum):
    """Comprehensive fallacy taxonomy"""
    # Logical fallacies
    AD_HOMINEM = "ad_hominem"
    STRAW_MAN = "straw_man"
    FALSE_DICHOTOMY = "false_dichotomy"
    SLIPPERY_SLOPE = "slippery_slope"
    APPEAL_TO_AUTHORITY = "appeal_to_authority"
    APPEAL_TO_EMOTION = "appeal_to_emotion"
    CIRCULAR_REASONING = "circular_reasoning"
    
    # Contradiction types
    POLICY_DOUBLETHINK = "policy_doublethink"
    TEMPORAL_CONTRADICTION = "temporal_contradiction"
    SEMANTIC_CONTRADICTION = "semantic_contradiction"
    POSITIONAL_FLIP = "positional_flip"
    
    # Gaslighting patterns
    REALITY_DENIAL = "reality_denial"
    HISTORY_REVISION = "history_revision"
    EMOTIONAL_MANIPULATION = "emotional_manipulation"
    CREDIBILITY_UNDERMINING = "credibility_undermining"
    
    # Manipulation techniques
    DEFLECTION = "deflection"
    WHATABOUTISM = "whataboutism"
    FALSE_EQUIVALENCE = "false_equivalence"
    MOVING_GOALPOSTS = "moving_goalposts"


class SeverityLevel(Enum):
    """Fallacy severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class FallacyDetection:
    """Detected fallacy or contradiction"""
    detection_id: str
    fallacy_type: FallacyType
    severity: SeverityLevel
    confidence_score: float
    evidence_text: str
    contradicting_text: Optional[str]
    explanation: str
    esa_modifier: float
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class SpeakerTrustProfile:
    """Speaker trust profile for contextual scoring"""
    entity_name: str
    credibility_score: float
    contradiction_history: List[FallacyDetection]
    trust_modifiers: Dict[str, float]
    last_updated: datetime


class FallacyPatterns:
    """Pattern matching rules for fallacy detection"""
    
    @staticmethod
    def detect_ad_hominem(text: str) -> Optional[Dict[str, Any]]:
        """Detect ad hominem attacks"""
        ad_hominem_patterns = [
            r'\b(?:idiot|moron|stupid|liar|corrupt|evil|unfit)\b',
            r'\battack(?:s|ing)?\s+(?:the|his|her)\s+character\b',
            r'\bpersonal\s+attack\b',
            r'\bcharacter\s+assassination\b'
        ]
        
        for pattern in ad_hominem_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return {
                    'pattern_matched': pattern,
                    'confidence': 0.7,
                    'explanation': 'Personal attack detected instead of addressing argument'
                }
        return None
    
    @staticmethod
    def detect_straw_man(text: str) -> Optional[Dict[str, Any]]:
        """Detect straw man fallacies"""
        straw_man_patterns = [
            r'\bso\s+you\'re\s+saying\b',
            r'\bwhat\s+you\s+really\s+mean\b',
            r'\byou\s+(?:want|think|believe)\s+to\s+(?:destroy|eliminate|ban)\b',
            r'\bthat\'s\s+like\s+saying\b'
        ]
        
        for pattern in straw_man_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return {
                    'pattern_matched': pattern,
                    'confidence': 0.6,
                    'explanation': 'Potential misrepresentation of opponent\'s position'
                }
        return None
    
    @staticmethod
    def detect_whataboutism(text: str) -> Optional[Dict[str, Any]]:
        """Detect whataboutism/deflection"""
        whataboutism_patterns = [
            r'\bwhat\s+about\b',
            r'\bbut\s+(?:what\s+about|remember\s+when)\b',
            r'\byou\s+(?:also|too)\s+(?:did|said)\b',
            r'\bhypocrite\b.*\byou\s+(?:did|said)\b'
        ]
        
        for pattern in whataboutism_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return {
                    'pattern_matched': pattern,
                    'confidence': 0.8,
                    'explanation': 'Deflection detected - avoiding the issue by pointing to other issues'
                }
        return None
    
    @staticmethod
    def detect_gaslighting_patterns(text: str) -> Optional[Dict[str, Any]]:
        """Detect gaslighting language patterns"""
        gaslighting_patterns = [
            r'\byou\'re\s+(?:imagining|remembering\s+wrong|being\s+paranoid)\b',
            r'\bthat\s+never\s+happened\b',
            r'\byou\'re\s+(?:crazy|insane|delusional)\b',
            r'\bi\s+never\s+said\s+that\b',
            r'\byou\'re\s+being\s+(?:dramatic|emotional|irrational)\b'
        ]
        
        for pattern in gaslighting_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return {
                    'pattern_matched': pattern,
                    'confidence': 0.75,
                    'explanation': 'Gaslighting pattern detected - attempting to make target question reality'
                }
        return None


class ContradictionEngine:
    """Enhanced contradiction detection engine"""
    
    def __init__(self):
        self.nli_model = None
        self.sentence_encoder = None
        self.db_conn = None
        self._initialize_models()
        self._initialize_database()
    
    def _initialize_models(self):
        """Initialize NLP models for contradiction detection"""
        try:
            self.nli_model = pipeline("text-classification", model="facebook/bart-large-mnli")
            self.sentence_encoder = SentenceTransformer("all-mpnet-base-v2")
            logger.info("NLP models initialized for contradiction detection")
        except Exception as e:
            logger.warning(f"Could not initialize NLP models: {e}")
    
    def _initialize_database(self):
        """Initialize contradiction database"""
        try:
            self.db_conn = init_db()
            logger.info("Contradiction database initialized")
        except Exception as e:
            logger.warning(f"Could not initialize database: {e}")
    
    def detect_semantic_contradiction(self, text1: str, text2: str) -> Optional[Dict[str, Any]]:
        """Detect semantic contradictions between two texts"""
        if not self.nli_model or not self.sentence_encoder:
            return None
        
        try:
            # Calculate semantic similarity
            enc1 = self.sentence_encoder.encode(text1, convert_to_tensor=True)
            enc2 = self.sentence_encoder.encode(text2, convert_to_tensor=True)
            similarity = float(util.pytorch_cos_sim(enc1, enc2)[0])
            
            # Check for entailment/contradiction
            entailment_result = self.nli_model(f"{text1} </s> {text2}")[0]
            
            is_contradiction = (
                entailment_result["label"] == "CONTRADICTION" or 
                (similarity < 0.3 and entailment_result["score"] > 0.7)
            )
            
            if is_contradiction:
                return {
                    'similarity_score': similarity,
                    'entailment_label': entailment_result["label"],
                    'entailment_confidence': entailment_result["score"],
                    'contradiction_detected': True,
                    'explanation': f'Semantic contradiction detected (similarity: {similarity:.2f})'
                }
            
        except Exception as e:
            logger.error(f"Semantic contradiction detection error: {e}")
        
        return None
    
    def detect_temporal_contradiction(self, claims: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect contradictions across time"""
        contradictions = []
        
        # Sort claims by timestamp
        sorted_claims = sorted(claims, key=lambda x: x.get('timestamp', ''))
        
        for i in range(len(sorted_claims)):
            for j in range(i + 1, len(sorted_claims)):
                claim1 = sorted_claims[i]
                claim2 = sorted_claims[j]
                
                semantic_result = self.detect_semantic_contradiction(
                    claim1['text'], claim2['text']
                )
                
                if semantic_result and semantic_result['contradiction_detected']:
                    contradictions.append({
                        'earlier_claim': claim1,
                        'later_claim': claim2,
                        'type': 'temporal_contradiction',
                        'semantic_analysis': semantic_result,
                        'time_gap': claim2.get('timestamp', '') - claim1.get('timestamp', ''),
                        'severity': 'high' if semantic_result['similarity_score'] < 0.2 else 'medium'
                    })
        
        return contradictions


class FallaxCore:
    """
    Comprehensive Fallacy, Contradiction & Gaslighting Detection Engine
    
    Integrates:
    - Legacy contradiction engine
    - Fallacy pattern matching
    - Gaslighting detection
    - Speaker trust profiling
    - ESA modifier calculations
    """
    
    def __init__(self):
        self.contradiction_engine = ContradictionEngine()
        self.fallacy_patterns = FallacyPatterns()
        self.speaker_profiles = {}
        self.detection_history = []
        logger.info("FallaxCore initialized")
    
    def analyze_text(self, text: str, entity: str = None, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Comprehensive fallacy and contradiction analysis
        
        Args:
            text: Text to analyze
            entity: Speaker/entity name for trust profiling
            context: Additional context (previous claims, domain, etc.)
            
        Returns:
            Complete analysis with detected fallacies, contradictions, and scoring
        """
        analysis_id = str(uuid.uuid4())
        detections = []
        
        # 1. Pattern-based fallacy detection
        fallacy_results = self._detect_fallacy_patterns(text)
        detections.extend(fallacy_results)
        
        # 2. Contradiction detection (if context provided)
        if context and context.get('previous_claims'):
            contradiction_results = self._detect_contradictions(text, context['previous_claims'])
            detections.extend(contradiction_results)
        
        # 3. Gaslighting pattern detection
        gaslighting_results = self._detect_gaslighting(text)
        detections.extend(gaslighting_results)
        
        # 4. Calculate overall scores
        overall_score = self._calculate_fallacy_score(detections)
        esa_modifier = self._calculate_esa_modifier(detections)
        
        # 5. Update speaker trust profile
        if entity:
            self._update_speaker_profile(entity, detections)
        
        # 6. Compile results
        analysis = {
            'analysis_id': analysis_id,
            'entity': entity,
            'text_analyzed': text,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'detections': [asdict(detection) for detection in detections],
            'summary': {
                'total_detections': len(detections),
                'severity_distribution': self._get_severity_distribution(detections),
                'fallacy_types': [d.fallacy_type.value for d in detections],
                'overall_fallacy_score': overall_score,
                'esa_modifier': esa_modifier,
                'highest_severity': max([d.severity.value for d in detections], default='low')
            },
            'speaker_profile': self.speaker_profiles.get(entity, {}) if entity else None
        }
        
        # Store in history
        self.detection_history.append(analysis)
        
        logger.info(f"FallaxCore analysis complete: {len(detections)} detections for entity '{entity}'")
        return analysis
    
    def _detect_fallacy_patterns(self, text: str) -> List[FallacyDetection]:
        """Detect logical fallacies using pattern matching"""
        detections = []
        
        # Ad hominem detection
        ad_hominem_result = self.fallacy_patterns.detect_ad_hominem(text)
        if ad_hominem_result:
            detection = FallacyDetection(
                detection_id=str(uuid.uuid4()),
                fallacy_type=FallacyType.AD_HOMINEM,
                severity=SeverityLevel.MEDIUM,
                confidence_score=ad_hominem_result['confidence'],
                evidence_text=text,
                contradicting_text=None,
                explanation=ad_hominem_result['explanation'],
                esa_modifier=-1.5,
                timestamp=datetime.now(timezone.utc),
                metadata=ad_hominem_result
            )
            detections.append(detection)
        
        # Straw man detection
        straw_man_result = self.fallacy_patterns.detect_straw_man(text)
        if straw_man_result:
            detection = FallacyDetection(
                detection_id=str(uuid.uuid4()),
                fallacy_type=FallacyType.STRAW_MAN,
                severity=SeverityLevel.MEDIUM,
                confidence_score=straw_man_result['confidence'],
                evidence_text=text,
                contradicting_text=None,
                explanation=straw_man_result['explanation'],
                esa_modifier=-1.0,
                timestamp=datetime.now(timezone.utc),
                metadata=straw_man_result
            )
            detections.append(detection)
        
        # Whataboutism detection
        whataboutism_result = self.fallacy_patterns.detect_whataboutism(text)
        if whataboutism_result:
            detection = FallacyDetection(
                detection_id=str(uuid.uuid4()),
                fallacy_type=FallacyType.WHATABOUTISM,
                severity=SeverityLevel.HIGH,
                confidence_score=whataboutism_result['confidence'],
                evidence_text=text,
                contradicting_text=None,
                explanation=whataboutism_result['explanation'],
                esa_modifier=-2.0,
                timestamp=datetime.now(timezone.utc),
                metadata=whataboutism_result
            )
            detections.append(detection)
        
        return detections
    
    def _detect_contradictions(self, text: str, previous_claims: List[Dict[str, Any]]) -> List[FallacyDetection]:
        """Detect contradictions with previous claims"""
        detections = []
        
        for claim in previous_claims:
            contradiction = self.contradiction_engine.detect_semantic_contradiction(
                text, claim.get('text', '')
            )
            
            if contradiction and contradiction['contradiction_detected']:
                detection = FallacyDetection(
                    detection_id=str(uuid.uuid4()),
                    fallacy_type=FallacyType.SEMANTIC_CONTRADICTION,
                    severity=SeverityLevel.HIGH,
                    confidence_score=contradiction['entailment_confidence'],
                    evidence_text=text,
                    contradicting_text=claim.get('text', ''),
                    explanation=contradiction['explanation'],
                    esa_modifier=-3.0,
                    timestamp=datetime.now(timezone.utc),
                    metadata={'contradiction_analysis': contradiction, 'previous_claim': claim}
                )
                detections.append(detection)
        
        return detections
    
    def _detect_gaslighting(self, text: str) -> List[FallacyDetection]:
        """Detect gaslighting patterns"""
        detections = []
        
        gaslighting_result = self.fallacy_patterns.detect_gaslighting_patterns(text)
        if gaslighting_result:
            detection = FallacyDetection(
                detection_id=str(uuid.uuid4()),
                fallacy_type=FallacyType.REALITY_DENIAL,
                severity=SeverityLevel.CRITICAL,
                confidence_score=gaslighting_result['confidence'],
                evidence_text=text,
                contradicting_text=None,
                explanation=gaslighting_result['explanation'],
                esa_modifier=-4.0,
                timestamp=datetime.now(timezone.utc),
                metadata=gaslighting_result
            )
            detections.append(detection)
        
        return detections
    
    def _calculate_fallacy_score(self, detections: List[FallacyDetection]) -> float:
        """Calculate overall fallacy score"""
        if not detections:
            return 0.0
        
        severity_weights = {
            SeverityLevel.LOW: 1.0,
            SeverityLevel.MEDIUM: 2.0,
            SeverityLevel.HIGH: 3.0,
            SeverityLevel.CRITICAL: 5.0
        }
        
        total_score = sum(
            detection.confidence_score * severity_weights[detection.severity]
            for detection in detections
        )
        
        return min(total_score, 10.0)  # Cap at 10
    
    def _calculate_esa_modifier(self, detections: List[FallacyDetection]) -> float:
        """Calculate ESA score modifier based on detected fallacies"""
        return sum(detection.esa_modifier for detection in detections)
    
    def _get_severity_distribution(self, detections: List[FallacyDetection]) -> Dict[str, int]:
        """Get distribution of severity levels"""
        distribution = {level.value: 0 for level in SeverityLevel}
        for detection in detections:
            distribution[detection.severity.value] += 1
        return distribution
    
    def _update_speaker_profile(self, entity: str, detections: List[FallacyDetection]):
        """Update speaker trust profile"""
        if entity not in self.speaker_profiles:
            self.speaker_profiles[entity] = SpeakerTrustProfile(
                entity_name=entity,
                credibility_score=100.0,
                contradiction_history=[],
                trust_modifiers={},
                last_updated=datetime.now(timezone.utc)
            )
        
        profile = self.speaker_profiles[entity]
        profile.contradiction_history.extend(detections)
        
        # Update credibility score
        esa_modifier = self._calculate_esa_modifier(detections)
        profile.credibility_score = max(0.0, profile.credibility_score + esa_modifier)
        
        profile.last_updated = datetime.now(timezone.utc)
    
    def get_speaker_profile(self, entity: str) -> Optional[Dict[str, Any]]:
        """Get speaker trust profile"""
        profile = self.speaker_profiles.get(entity)
        return asdict(profile) if profile else None
    
    def export_analysis_history(self) -> List[Dict[str, Any]]:
        """Export complete analysis history"""
        return self.detection_history
    
    def detect_contradictions_across_entities(self, entity1: str, entity2: str) -> List[Dict[str, Any]]:
        """Detect contradictions between different entities"""
        contradictions = []
        
        entity1_history = [analysis for analysis in self.detection_history if analysis.get('entity') == entity1]
        entity2_history = [analysis for analysis in self.detection_history if analysis.get('entity') == entity2]
        
        for analysis1 in entity1_history:
            for analysis2 in entity2_history:
                text1 = analysis1.get('text_analyzed', '')
                text2 = analysis2.get('text_analyzed', '')
                
                contradiction = self.contradiction_engine.detect_semantic_contradiction(text1, text2)
                
                if contradiction and contradiction['contradiction_detected']:
                    contradictions.append({
                        'entity1': entity1,
                        'entity2': entity2,
                        'analysis1': analysis1,
                        'analysis2': analysis2,
                        'contradiction_analysis': contradiction
                    })
        
        return contradictions


# Global FallaxCore instance
fallaxcore_instance = None

def get_fallaxcore() -> FallaxCore:
    """Get global FallaxCore instance (singleton pattern)"""
    global fallaxcore_instance
    if fallaxcore_instance is None:
        fallaxcore_instance = FallaxCore()
    return fallaxcore_instance


def analyze_fallacies(text: str, entity: str = None, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Convenience function for fallacy analysis
    
    Returns comprehensive fallacy and contradiction analysis
    """
    fallaxcore = get_fallaxcore()
    return fallaxcore.analyze_text(text, entity, context)


if __name__ == "__main__":
    # Test FallaxCore functionality
    test_texts = [
        {
            'text': "You're just an idiot who doesn't understand economics. Your argument is worthless.",
            'entity': 'Politician A',
            'expected': ['ad_hominem']
        },
        {
            'text': "So you're saying we should just destroy the entire economy and let everyone starve?",
            'entity': 'Politician B', 
            'expected': ['straw_man']
        },
        {
            'text': "What about when your party did the exact same thing last year? You're all hypocrites!",
            'entity': 'Politician C',
            'expected': ['whataboutism']
        },
        {
            'text': "That never happened. You're imagining things and being completely irrational.",
            'entity': 'Politician D',
            'expected': ['gaslighting']
        }
    ]
    
    fallaxcore = FallaxCore()
    
    print("Testing FallaxCore Fallacy Detection")
    print("=" * 50)
    
    for i, test_case in enumerate(test_texts):
        print(f"\n=== Test Case {i+1}: {test_case['entity']} ===")
        result = fallaxcore.analyze_text(test_case['text'], test_case['entity'])
        
        print(f"Text: {test_case['text']}")
        print(f"Detections: {len(result['detections'])}")
        print(f"Fallacy Score: {result['summary']['overall_fallacy_score']}")
        print(f"ESA Modifier: {result['summary']['esa_modifier']}")
        print(f"Detected Types: {result['summary']['fallacy_types']}")
        
        # Check if expected fallacies were detected
        detected_types = result['summary']['fallacy_types']
        expected_detected = any(expected in ''.join(detected_types) for expected in test_case['expected'])
        print(f"Expected Detection: {'✓' if expected_detected else '✗'}")
    
    print(f"\n🎉 FallaxCore testing completed!")
    print(f"Total analyses in history: {len(fallaxcore.detection_history)}")
    print(f"Speaker profiles created: {len(fallaxcore.speaker_profiles)}")