"""
Micro-Expression Detector
==========================

Detects micro-expressions (1/25 to 1/5 second facial expressions) that reveal
true emotions. Based on Paul Ekman's FACS (Facial Action Coding System).

Micro-expressions are involuntary and nearly impossible to fake, making them
highly reliable for deception detection and emotional assessment.

Author: Veritaxis Framework  
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from uuid import uuid4


class FacialExpression(Enum):
    """Universal facial expressions (Ekman's 7 + extensions)"""
    HAPPINESS = "happiness"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    DISGUST = "disgust"
    SURPRISE = "surprise"
    CONTEMPT = "contempt"
    
    # Additional expressions
    CONFUSION = "confusion"
    CONCENTRATION = "concentration"
    INTEREST = "interest"
    BOREDOM = "boredom"
    EMBARRASSMENT = "embarrassment"
    GUILT = "guilt"
    SHAME = "shame"
    PRIDE = "pride"


class ExpressionIntensity(Enum):
    """Intensity levels for expressions"""
    MICRO = "micro"  # <200ms, involuntary
    SUBTLE = "subtle"  # 200ms-500ms, partially controlled
    MODERATE = "moderate"  # 500ms-4s, controlled
    STRONG = "strong"  # >4s, sustained


class FACS_ActionUnit(Enum):
    """
    Facial Action Coding System - Action Units
    Specific muscle movements that create expressions
    """
    # Upper face
    AU1_INNER_BROW_RAISE = "AU1"  # Frontalis, pars medialis
    AU2_OUTER_BROW_RAISE = "AU2"  # Frontalis, pars lateralis
    AU4_BROW_LOWER = "AU4"  # Corrugator supercilii, depressor supercilii
    AU5_UPPER_LID_RAISE = "AU5"  # Levator palpebrae superioris
    AU6_CHEEK_RAISE = "AU6"  # Orbicularis oculi, pars orbitalis
    AU7_LID_TIGHTEN = "AU7"  # Orbicularis oculi, pars palpebralis
    
    # Lower face
    AU9_NOSE_WRINKLE = "AU9"  # Levator labii superioris alaeque nasi
    AU10_UPPER_LIP_RAISE = "AU10"  # Levator labii superioris
    AU11_NASOLABIAL_DEEPENER = "AU11"  # Zygomaticus minor
    AU12_LIP_CORNER_PULL = "AU12"  # Zygomaticus major (smile)
    AU13_CHEEK_PUFF = "AU13"  # Levator anguli oris
    AU14_DIMPLER = "AU14"  # Buccinator
    AU15_LIP_CORNER_DEPRESS = "AU15"  # Depressor anguli oris (frown)
    AU16_LOWER_LIP_DEPRESS = "AU16"  # Depressor labii inferioris
    AU17_CHIN_RAISE = "AU17"  # Mentalis
    AU18_LIP_PUCKER = "AU18"  # Incisivii labii superioris and inferioris
    AU20_LIP_STRETCH = "AU20"  # Risorius
    AU22_LIP_FUNNELER = "AU22"  # Orbicularis oris
    AU23_LIP_TIGHTEN = "AU23"  # Orbicularis oris
    AU24_LIP_PRESS = "AU24"  # Orbicularis oris
    AU25_LIPS_PART = "AU25"  # Depressor labii inferioris, relaxed
    AU26_JAW_DROP = "AU26"  # Masseter, relaxed
    AU27_MOUTH_STRETCH = "AU27"  # Pterygoids, digastric
    
    # Head and eye movements
    AU51_HEAD_TURN_LEFT = "AU51"
    AU52_HEAD_TURN_RIGHT = "AU52"
    AU53_HEAD_UP = "AU53"
    AU54_HEAD_DOWN = "AU54"
    AU61_EYES_LEFT = "AU61"
    AU62_EYES_RIGHT = "AU62"
    AU63_EYES_UP = "AU63"
    AU64_EYES_DOWN = "AU64"


@dataclass
class MicroExpression:
    """Single micro-expression detection"""
    expression_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Expression details
    expression_type: FacialExpression = FacialExpression.HAPPINESS
    intensity: ExpressionIntensity = ExpressionIntensity.MICRO
    duration_ms: float = 0.0  # Milliseconds
    
    # FACS coding
    action_units: List[FACS_ActionUnit] = field(default_factory=list)
    au_intensities: Dict[FACS_ActionUnit, float] = field(default_factory=dict)  # 0-1
    
    # Authenticity
    is_genuine: bool = True  # Duchenne vs non-Duchenne
    confidence: float = 0.5  # Detection confidence
    
    # Context
    during_statement: str = ""
    topic: str = ""
    
    # Conflict analysis
    conflicts_with_statement: bool = False  # Expression contradicts words
    conflicts_with_macro: bool = False  # Micro differs from sustained expression
    
    # Deception markers
    deception_indicator: bool = False
    masked_emotion: Optional[FacialExpression] = None  # What they're hiding
    
    # Video data
    frame_id: Optional[str] = None
    face_landmarks: Optional[Dict] = None
    bounding_box: Optional[Tuple[int, int, int, int]] = None
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class MicroExpressionDetector:
    """
    Detects micro-expressions using high-speed facial analysis
    
    Requires:
    - High frame rate video (60+ fps ideal, minimum 30 fps)
    - Face detection and landmark tracking
    - FACS AU detection model
    """
    
    def __init__(self, fps: int = 30, sensitivity: float = 0.7):
        """
        Args:
            fps: Video frame rate
            sensitivity: Detection sensitivity (0-1), higher = more sensitive
        """
        self.fps = fps
        self.sensitivity = sensitivity
        self.frame_time_ms = 1000.0 / fps
        
        # Expression signatures (AU combinations)
        self.expression_signatures = self._initialize_expression_signatures()
        
        # Buffer for temporal analysis
        self.face_buffer: List[Dict] = []
        self.buffer_size = max(20, int(fps * 0.5))  # 500ms buffer
    
    def _initialize_expression_signatures(self) -> Dict[FacialExpression, List[FACS_ActionUnit]]:
        """Define AU combinations for each expression"""
        return {
            FacialExpression.HAPPINESS: {
                'required': [FACS_ActionUnit.AU12_LIP_CORNER_PULL],
                'genuine': [FACS_ActionUnit.AU6_CHEEK_RAISE],  # Duchenne marker
                'optional': [FACS_ActionUnit.AU25_LIPS_PART]
            },
            FacialExpression.SADNESS: {
                'required': [FACS_ActionUnit.AU1_INNER_BROW_RAISE, FACS_ActionUnit.AU4_BROW_LOWER, 
                            FACS_ActionUnit.AU15_LIP_CORNER_DEPRESS],
                'optional': [FACS_ActionUnit.AU17_CHIN_RAISE]
            },
            FacialExpression.ANGER: {
                'required': [FACS_ActionUnit.AU4_BROW_LOWER, FACS_ActionUnit.AU7_LID_TIGHTEN,
                            FACS_ActionUnit.AU23_LIP_TIGHTEN],
                'optional': [FACS_ActionUnit.AU24_LIP_PRESS, FACS_ActionUnit.AU26_JAW_DROP]
            },
            FacialExpression.FEAR: {
                'required': [FACS_ActionUnit.AU1_INNER_BROW_RAISE, FACS_ActionUnit.AU2_OUTER_BROW_RAISE,
                            FACS_ActionUnit.AU4_BROW_LOWER, FACS_ActionUnit.AU5_UPPER_LID_RAISE,
                            FACS_ActionUnit.AU20_LIP_STRETCH],
                'optional': [FACS_ActionUnit.AU26_JAW_DROP, FACS_ActionUnit.AU27_MOUTH_STRETCH]
            },
            FacialExpression.DISGUST: {
                'required': [FACS_ActionUnit.AU9_NOSE_WRINKLE, FACS_ActionUnit.AU15_LIP_CORNER_DEPRESS],
                'optional': [FACS_ActionUnit.AU16_LOWER_LIP_DEPRESS, FACS_ActionUnit.AU10_UPPER_LIP_RAISE]
            },
            FacialExpression.SURPRISE: {
                'required': [FACS_ActionUnit.AU1_INNER_BROW_RAISE, FACS_ActionUnit.AU2_OUTER_BROW_RAISE,
                            FACS_ActionUnit.AU5_UPPER_LID_RAISE, FACS_ActionUnit.AU26_JAW_DROP],
                'optional': [FACS_ActionUnit.AU27_MOUTH_STRETCH]
            },
            FacialExpression.CONTEMPT: {
                'required': [FACS_ActionUnit.AU12_LIP_CORNER_PULL],  # Unilateral (one side only)
                'note': 'Only asymmetric expression',
                'asymmetry_required': True
            },
            FacialExpression.CONFUSION: {
                'required': [FACS_ActionUnit.AU4_BROW_LOWER],
                'optional': [FACS_ActionUnit.AU24_LIP_PRESS, FACS_ActionUnit.AU17_CHIN_RAISE]
            },
            FacialExpression.EMBARRASSMENT: {
                'required': [FACS_ActionUnit.AU12_LIP_CORNER_PULL, FACS_ActionUnit.AU54_HEAD_DOWN],
                'optional': [FACS_ActionUnit.AU64_EYES_DOWN]
            },
            FacialExpression.GUILT: {
                'required': [FACS_ActionUnit.AU1_INNER_BROW_RAISE, FACS_ActionUnit.AU4_BROW_LOWER,
                            FACS_ActionUnit.AU54_HEAD_DOWN, FACS_ActionUnit.AU64_EYES_DOWN],
                'optional': [FACS_ActionUnit.AU15_LIP_CORNER_DEPRESS]
            }
        }
    
    def detect_micro_expressions(
        self,
        face_frames: List[Dict],
        context: Optional[Dict] = None
    ) -> List[MicroExpression]:
        """
        Detect micro-expressions from sequence of face frames
        
        Args:
            face_frames: List of face landmark dicts with timestamps
            context: Interview context (statement, question, etc.)
            
        Returns:
            List of detected micro-expressions
        """
        micro_expressions = []
        
        # Analyze frame-by-frame for rapid changes
        for i in range(1, len(face_frames)):
            prev_frame = face_frames[i-1]
            curr_frame = face_frames[i]
            
            # Detect action units in both frames
            prev_aus = self._detect_action_units(prev_frame)
            curr_aus = self._detect_action_units(curr_frame)
            
            # Find rapid onset/offset (micro-expression signature)
            onset_aus = self._detect_rapid_onset(prev_aus, curr_aus)
            
            if onset_aus:
                # Check if AU combination matches known expression
                expression = self._classify_expression(onset_aus)
                
                if expression:
                    # Calculate duration
                    duration = self._calculate_expression_duration(face_frames, i, onset_aus)
                    
                    # Determine intensity based on duration
                    intensity = self._determine_intensity(duration)
                    
                    # Create micro-expression record
                    micro_exp = MicroExpression(
                        expression_type=expression,
                        intensity=intensity,
                        duration_ms=duration,
                        action_units=list(onset_aus.keys()),
                        au_intensities=onset_aus,
                        confidence=self._calculate_confidence(onset_aus, expression),
                        during_statement=context.get('statement', '') if context else '',
                        topic=context.get('topic', '') if context else '',
                        frame_id=curr_frame.get('frame_id'),
                        face_landmarks=curr_frame.get('landmarks')
                    )
                    
                    # Check for genuineness (Duchenne markers)
                    micro_exp.is_genuine = self._check_genuineness(micro_exp)
                    
                    # Check for conflict with verbal statement
                    if context and 'statement' in context:
                        micro_exp.conflicts_with_statement = self._check_verbal_conflict(
                            micro_exp, context['statement']
                        )
                        if micro_exp.conflicts_with_statement:
                            micro_exp.deception_indicator = True
                    
                    micro_expressions.append(micro_exp)
        
        # Detect masked expressions (micro differs from macro)
        micro_expressions = self._detect_masked_emotions(micro_expressions, face_frames)
        
        return micro_expressions
    
    def _detect_action_units(self, face_frame: Dict) -> Dict[FACS_ActionUnit, float]:
        """
        Detect FACS Action Units from face landmarks
        
        In production, this would use:
        - OpenFace (AU detection)
        - PyFeat
        - Custom trained AU detector
        """
        aus = {}
        
        landmarks = face_frame.get('landmarks', {})
        if not landmarks:
            return aus
        
        # Placeholder AU detection logic
        # In real implementation, use geometric analysis or trained models
        
        # Example: Detect AU12 (smile) from lip corner position
        if 'mouth_left' in landmarks and 'mouth_right' in landmarks:
            lip_corners_raised = self._calculate_lip_corner_elevation(landmarks)
            if lip_corners_raised > self.sensitivity:
                aus[FACS_ActionUnit.AU12_LIP_CORNER_PULL] = lip_corners_raised
        
        # Example: Detect AU4 (brow lower) from eyebrow position
        if 'eyebrow_left' in landmarks and 'eyebrow_right' in landmarks:
            brow_lowered = self._calculate_brow_lowering(landmarks)
            if brow_lowered > self.sensitivity:
                aus[FACS_ActionUnit.AU4_BROW_LOWER] = brow_lowered
        
        # Example: Detect AU6 (cheek raise - Duchenne marker)
        if 'eye_left' in landmarks and 'eye_right' in landmarks:
            cheek_raised = self._calculate_cheek_raise(landmarks)
            if cheek_raised > self.sensitivity:
                aus[FACS_ActionUnit.AU6_CHEEK_RAISE] = cheek_raised
        
        return aus
    
    def _detect_rapid_onset(
        self,
        prev_aus: Dict[FACS_ActionUnit, float],
        curr_aus: Dict[FACS_ActionUnit, float],
        threshold: float = 0.3
    ) -> Dict[FACS_ActionUnit, float]:
        """Detect rapid AU activation (micro-expression marker)"""
        rapid_onset = {}
        
        for au, intensity in curr_aus.items():
            prev_intensity = prev_aus.get(au, 0.0)
            change = intensity - prev_intensity
            
            # Rapid increase indicates micro-expression onset
            if change >= threshold:
                rapid_onset[au] = intensity
        
        return rapid_onset
    
    def _classify_expression(self, aus: Dict[FACS_ActionUnit, float]) -> Optional[FacialExpression]:
        """Classify expression from AU combination"""
        best_match = None
        best_score = 0.0
        
        for expression, signature in self.expression_signatures.items():
            score = 0.0
            required_aus = signature.get('required', [])
            optional_aus = signature.get('optional', [])
            
            # Check required AUs
            required_present = sum(1 for au in required_aus if au in aus)
            required_ratio = required_present / len(required_aus) if required_aus else 0
            
            if required_ratio < 0.7:  # Need at least 70% of required AUs
                continue
            
            score += required_ratio * 0.7
            
            # Check optional AUs
            if optional_aus:
                optional_present = sum(1 for au in optional_aus if au in aus)
                optional_ratio = optional_present / len(optional_aus)
                score += optional_ratio * 0.3
            
            # Check asymmetry requirement (for contempt)
            if signature.get('asymmetry_required') and not self._check_asymmetry(aus):
                continue
            
            if score > best_score:
                best_score = score
                best_match = expression
        
        return best_match if best_score >= self.sensitivity else None
    
    def _calculate_expression_duration(
        self,
        face_frames: List[Dict],
        start_idx: int,
        onset_aus: Dict[FACS_ActionUnit, float]
    ) -> float:
        """Calculate how long expression persists"""
        duration_frames = 1
        
        # Look ahead to see how long AUs remain active
        for i in range(start_idx + 1, min(start_idx + 20, len(face_frames))):
            curr_aus = self._detect_action_units(face_frames[i])
            
            # Check if onset AUs still present
            still_present = sum(1 for au in onset_aus if au in curr_aus)
            if still_present / len(onset_aus) < 0.5:  # Less than 50% remain
                break
            
            duration_frames += 1
        
        return duration_frames * self.frame_time_ms
    
    def _determine_intensity(self, duration_ms: float) -> ExpressionIntensity:
        """Classify intensity based on duration"""
        if duration_ms < 200:
            return ExpressionIntensity.MICRO
        elif duration_ms < 500:
            return ExpressionIntensity.SUBTLE
        elif duration_ms < 4000:
            return ExpressionIntensity.MODERATE
        else:
            return ExpressionIntensity.STRONG
    
    def _calculate_confidence(
        self,
        aus: Dict[FACS_ActionUnit, float],
        expression: FacialExpression
    ) -> float:
        """Calculate detection confidence"""
        signature = self.expression_signatures.get(expression, {})
        required_aus = signature.get('required', [])
        
        if not required_aus:
            return 0.5
        
        # Confidence based on AU intensity and completeness
        present_required = [au for au in required_aus if au in aus]
        completeness = len(present_required) / len(required_aus)
        
        avg_intensity = np.mean([aus[au] for au in present_required]) if present_required else 0.0
        
        return (completeness * 0.6 + avg_intensity * 0.4)
    
    def _check_genuineness(self, micro_exp: MicroExpression) -> bool:
        """
        Check if expression is genuine using Duchenne markers
        
        Genuine smile: AU6 (crow's feet) + AU12 (lip corners)
        Fake smile: AU12 only
        """
        if micro_exp.expression_type == FacialExpression.HAPPINESS:
            has_au12 = FACS_ActionUnit.AU12_LIP_CORNER_PULL in micro_exp.action_units
            has_au6 = FACS_ActionUnit.AU6_CHEEK_RAISE in micro_exp.action_units
            return has_au12 and has_au6  # Duchenne smile
        
        # For other expressions, genuineness determined by micro duration
        return micro_exp.intensity == ExpressionIntensity.MICRO
    
    def _check_verbal_conflict(self, micro_exp: MicroExpression, statement: str) -> bool:
        """Check if micro-expression conflicts with verbal statement"""
        # Placeholder for NLP sentiment analysis
        # In production, analyze statement sentiment and compare to expression
        
        negative_expressions = [
            FacialExpression.ANGER, FacialExpression.DISGUST,
            FacialExpression.CONTEMPT, FacialExpression.SADNESS,
            FacialExpression.FEAR
        ]
        
        positive_expressions = [
            FacialExpression.HAPPINESS, FacialExpression.PRIDE
        ]
        
        # Simple keyword-based conflict detection (replace with NLP)
        positive_keywords = ['happy', 'glad', 'excited', 'pleased', 'great', 'wonderful']
        negative_keywords = ['angry', 'upset', 'sad', 'disappointed', 'hate', 'terrible']
        
        statement_lower = statement.lower()
        
        has_positive = any(word in statement_lower for word in positive_keywords)
        has_negative = any(word in statement_lower for word in negative_keywords)
        
        # Conflict if positive words with negative expression (or vice versa)
        if has_positive and micro_exp.expression_type in negative_expressions:
            return True
        if has_negative and micro_exp.expression_type in positive_expressions:
            return True
        
        return False
    
    def _detect_masked_emotions(
        self,
        micro_expressions: List[MicroExpression],
        face_frames: List[Dict]
    ) -> List[MicroExpression]:
        """Detect when micro-expressions differ from sustained macro-expressions"""
        # Analyze sustained expressions (macro)
        macro_expression = self._detect_dominant_expression(face_frames)
        
        for micro_exp in micro_expressions:
            if micro_exp.intensity == ExpressionIntensity.MICRO:
                # Check if micro differs from macro
                if macro_expression and micro_exp.expression_type != macro_expression:
                    micro_exp.conflicts_with_macro = True
                    micro_exp.masked_emotion = macro_expression
                    micro_exp.deception_indicator = True
        
        return micro_expressions
    
    def _detect_dominant_expression(self, face_frames: List[Dict]) -> Optional[FacialExpression]:
        """Detect the sustained (macro) expression across frames"""
        expression_counts = {}
        
        for frame in face_frames:
            aus = self._detect_action_units(frame)
            expression = self._classify_expression(aus)
            if expression:
                expression_counts[expression] = expression_counts.get(expression, 0) + 1
        
        if not expression_counts:
            return None
        
        # Return most frequent expression
        return max(expression_counts, key=expression_counts.get)
    
    def _check_asymmetry(self, aus: Dict[FACS_ActionUnit, float]) -> bool:
        """Check for facial asymmetry (important for contempt)"""
        # Placeholder - requires bilateral AU detection
        return False
    
    # Geometric calculation helpers
    def _calculate_lip_corner_elevation(self, landmarks: Dict) -> float:
        """Calculate lip corner elevation (AU12)"""
        # Placeholder - implement using landmark geometry
        return 0.0
    
    def _calculate_brow_lowering(self, landmarks: Dict) -> float:
        """Calculate brow lowering (AU4)"""
        # Placeholder - implement using landmark geometry
        return 0.0
    
    def _calculate_cheek_raise(self, landmarks: Dict) -> float:
        """Calculate cheek raising (AU6 - Duchenne marker)"""
        # Placeholder - implement using landmark geometry
        return 0.0
    
    def analyze_interview_segment(
        self,
        video_path: str,
        start_time: float,
        end_time: float,
        statement: str = ""
    ) -> Dict[str, Any]:
        """
        Analyze video segment for micro-expressions
        
        Args:
            video_path: Path to interview video
            start_time: Start time in seconds
            end_time: End time in seconds
            statement: What subject said during this time
            
        Returns:
            Analysis with detected micro-expressions and deception indicators
        """
        # Placeholder for video processing
        # In production: extract frames, detect faces, run analysis
        
        return {
            'micro_expressions': [],
            'deception_indicators': 0,
            'genuine_expressions': 0,
            'masked_emotions': [],
            'conflicts_with_verbal': []
        }
