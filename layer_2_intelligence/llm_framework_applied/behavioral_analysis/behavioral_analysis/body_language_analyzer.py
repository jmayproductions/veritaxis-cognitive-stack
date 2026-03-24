"""
Body Language Analyzer
======================

Comprehensive nonverbal behavior analysis using "The Dictionary of Body Language"
and scientific research on kinesics, proxemics, and nonverbal communication.

Analyzes 400+ body language cues across cultural contexts for:
- Deception detection
- Emotional state assessment
- Stress and anxiety markers
- Confidence and dominance signals
- Interpersonal dynamics

Author: Veritaxis Framework
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from uuid import uuid4


class BehaviorCategory(Enum):
    """Body language behavior categories"""
    # Upper body
    HEAD_MOVEMENT = "head_movement"
    FACE_TOUCHING = "face_touching"
    EYE_BEHAVIOR = "eye_behavior"
    MOUTH_GESTURES = "mouth_gestures"
    NECK_TOUCHING = "neck_touching"
    
    # Arms and hands
    HAND_GESTURES = "hand_gestures"
    ARM_POSITION = "arm_position"
    SELF_TOUCHING = "self_touching"
    GROOMING = "grooming"
    BARRIER_SIGNALS = "barrier_signals"
    
    # Lower body
    LEG_POSITION = "leg_position"
    FOOT_BEHAVIOR = "foot_behavior"
    STANCE = "stance"
    
    # Spatial
    PROXEMICS = "proxemics"
    ORIENTATION = "orientation"
    TERRITORIAL = "territorial"
    
    # Clusters
    DEFENSIVE_CLUSTER = "defensive_cluster"
    AGGRESSIVE_CLUSTER = "aggressive_cluster"
    DECEPTIVE_CLUSTER = "deceptive_cluster"
    CONFIDENT_CLUSTER = "confident_cluster"
    NERVOUS_CLUSTER = "nervous_cluster"


class EmotionalState(Enum):
    """Emotional states derived from body language"""
    CONFIDENT = "confident"
    ANXIOUS = "anxious"
    DEFENSIVE = "defensive"
    AGGRESSIVE = "aggressive"
    DECEPTIVE = "deceptive"
    COMFORTABLE = "comfortable"
    UNCOMFORTABLE = "uncomfortable"
    DOMINANT = "dominant"
    SUBMISSIVE = "submissive"
    ENGAGED = "engaged"
    DISENGAGED = "disengaged"
    THREATENED = "threatened"
    RELAXED = "relaxed"
    AROUSED = "aroused"
    CONTEMPLATIVE = "contemplative"


class DeceptionIndicator(Enum):
    """Specific deception markers"""
    # Face
    EYE_BLOCKING = "eye_blocking"  # Hand over eyes, rubbing eyes
    NOSE_TOUCHING = "nose_touching"  # Increased during lies
    MOUTH_COVERING = "mouth_covering"  # Subconscious concealment
    LIP_COMPRESSION = "lip_compression"  # Stress, withheld information
    MICRO_EXPRESSION = "micro_expression"  # Fleeting true emotion
    
    # Neck/throat
    NECK_TOUCHING = "neck_touching"  # Suprasternal notch = high stress
    THROAT_CLEARING = "throat_clearing"  # Nervous tension
    COLLAR_PULLING = "collar_pulling"  # Discomfort with statement
    
    # Hands
    HAND_TO_FACE = "hand_to_face"  # Self-soothing during deception
    FINGER_INTERLACING = "finger_interlacing"  # Increased tension
    THUMB_HIDING = "thumb_hiding"  # Low confidence in statement
    PALM_HIDING = "palm_hiding"  # Concealing truth
    HAND_WRINGING = "hand_wringing"  # High anxiety
    
    # Arms/torso
    ARM_CROSSING = "arm_crossing"  # Defensive barrier
    TORSO_SHIELDING = "torso_shielding"  # Protecting vital organs
    VENTILATING = "ventilating"  # Cooling from stress (collar pull)
    
    # Legs/feet
    LEG_CROSSING_CHANGE = "leg_crossing_change"  # Discomfort with topic
    FOOT_WITHDRAWAL = "foot_withdrawal"  # Desire to escape
    ANKLE_LOCKING = "ankle_locking"  # Restraining true response
    HAPPY_FEET = "happy_feet_absent"  # Lack of positive foot movement
    
    # Spatial
    DISTANCING = "distancing"  # Moving away from questioner
    ORIENTATION_CHANGE = "orientation_change"  # Turning body away
    BARRIER_CREATION = "barrier_creation"  # Placing objects between
    
    # Timing
    DELAYED_RESPONSE = "delayed_response"  # Processing fabrication
    RESPONSE_LATENCY = "response_latency"  # Unusual hesitation
    BASELINE_DEVIATION = "baseline_deviation"  # Change from normal


class CulturalContext(Enum):
    """Cultural contexts affecting interpretation"""
    WESTERN = "western"
    EASTERN = "eastern"
    MIDDLE_EASTERN = "middle_eastern"
    LATIN_AMERICAN = "latin_american"
    AFRICAN = "african"
    SOUTH_ASIAN = "south_asian"
    NORDIC = "nordic"
    MEDITERRANEAN = "mediterranean"


@dataclass
class BodyLanguageCue:
    """Single body language observation"""
    cue_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Cue details
    category: BehaviorCategory = BehaviorCategory.HAND_GESTURES
    specific_behavior: str = ""  # e.g., "hand to face", "eye blocking"
    description: str = ""
    
    # Context
    during_question: str = ""  # What was being asked
    during_topic: str = ""  # Subject matter being discussed
    questioner: str = ""
    
    # Analysis
    emotional_state: List[EmotionalState] = field(default_factory=list)
    deception_indicators: List[DeceptionIndicator] = field(default_factory=list)
    confidence_score: float = 0.5  # 0-1, how confident in interpretation
    
    # Cultural adjustment
    cultural_context: CulturalContext = CulturalContext.WESTERN
    cultural_modifier: float = 1.0  # Adjusts interpretation weight
    
    # Baseline comparison
    baseline_behavior: bool = False  # Is this normal for subject?
    deviation_magnitude: float = 0.0  # How much deviation from baseline
    
    # Integration
    video_frame_id: Optional[str] = None
    body_pose_keypoints: Optional[Dict[str, Tuple[float, float]]] = None
    
    # Dictionary reference
    dictionary_page: Optional[int] = None  # Reference to body language book
    scientific_basis: str = ""  # Research supporting interpretation
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BehaviorCluster:
    """Group of related behaviors indicating a state"""
    cluster_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    behaviors: List[BodyLanguageCue] = field(default_factory=list)
    cluster_type: BehaviorCategory = BehaviorCategory.DEFENSIVE_CLUSTER
    
    # Interpretation
    primary_emotion: EmotionalState = EmotionalState.NEUTRAL
    secondary_emotions: List[EmotionalState] = field(default_factory=list)
    deception_probability: float = 0.0  # 0-1
    stress_level: float = 0.0  # 0-1
    
    # Context
    trigger_question: str = ""
    topic: str = ""
    duration_seconds: float = 0.0
    
    # Confidence
    cluster_confidence: float = 0.5  # How reliable is this cluster


class BodyLanguageAnalyzer:
    """
    Analyzes nonverbal behavior from video/images to detect emotional states,
    deception, stress, and interpersonal dynamics.
    
    Based on:
    - "The Dictionary of Body Language" by Joe Navarro (FBI)
    - FACS (Facial Action Coding System)
    - Kinesics research (Ray Birdwhistell)
    - Proxemics research (Edward T. Hall)
    """
    
    def __init__(self, rag_retriever=None, cultural_context: CulturalContext = CulturalContext.WESTERN):
        """
        Args:
            rag_retriever: RAG system with body language dictionary indexed
            cultural_context: Default cultural interpretation context
        """
        self.rag_retriever = rag_retriever
        self.cultural_context = cultural_context
        
        # Body language knowledge base (from dictionary)
        self.behavior_database = self._initialize_behavior_database()
        
        # Deception patterns
        self.deception_patterns = self._initialize_deception_patterns()
        
        # Cultural modifiers
        self.cultural_modifiers = self._initialize_cultural_modifiers()
        
    def _initialize_behavior_database(self) -> Dict[str, Dict]:
        """Initialize comprehensive body language behavior database"""
        return {
            # HEAD BEHAVIORS
            "head_tilt": {
                "category": BehaviorCategory.HEAD_MOVEMENT,
                "meanings": {
                    "to_side": "Interest, listening, openness",
                    "back": "Confidence, superiority",
                    "down": "Submission, shame, negative emotion"
                },
                "deception_relevance": 0.3,
                "dictionary_ref": "pg 41-43"
            },
            "head_nod": {
                "category": BehaviorCategory.HEAD_MOVEMENT,
                "meanings": {
                    "slow": "Agreement, understanding",
                    "fast_repetitive": "Impatience, trying to speed speaker",
                    "while_speaking": "Self-affirmation, convincing"
                },
                "deception_relevance": 0.4,
                "dictionary_ref": "pg 44"
            },
            "head_shake": {
                "category": BehaviorCategory.HEAD_MOVEMENT,
                "meanings": {
                    "while_saying_yes": "Internal conflict, possible deception",
                    "micro_shake": "Subconscious disagreement"
                },
                "deception_relevance": 0.8,
                "dictionary_ref": "pg 45"
            },
            
            # EYE BEHAVIORS
            "eye_blocking": {
                "category": BehaviorCategory.EYE_BEHAVIOR,
                "meanings": {
                    "hand_over_eyes": "Blocking disturbing visual, high stress",
                    "rubbing_eyes": "Disbelief, trying to not see",
                    "prolonged_closing": "Wishing to block reality"
                },
                "deception_relevance": 0.9,
                "deception_type": DeceptionIndicator.EYE_BLOCKING,
                "dictionary_ref": "pg 93-95"
            },
            "gaze_aversion": {
                "category": BehaviorCategory.EYE_BEHAVIOR,
                "meanings": {
                    "looking_down": "Submission, shame, guilt",
                    "looking_away": "Discomfort with topic, processing",
                    "looking_up": "Recall, accessing memory"
                },
                "deception_relevance": 0.6,
                "cultural_variation": "high",  # Eye contact norms vary greatly
                "dictionary_ref": "pg 89-92"
            },
            "pupil_dilation": {
                "category": BehaviorCategory.EYE_BEHAVIOR,
                "meanings": {
                    "dilation": "Arousal, interest, attraction, fear",
                    "constriction": "Negative emotion, disgust"
                },
                "deception_relevance": 0.5,
                "requires_closeup": True,
                "dictionary_ref": "pg 88"
            },
            "eye_dart": {
                "category": BehaviorCategory.EYE_BEHAVIOR,
                "meanings": {
                    "rapid_scanning": "Threat assessment, escape planning",
                    "seeking_exits": "Desire to escape situation"
                },
                "deception_relevance": 0.7,
                "dictionary_ref": "pg 96"
            },
            
            # FACE TOUCHING
            "nose_touch": {
                "category": BehaviorCategory.FACE_TOUCHING,
                "meanings": {
                    "during_speaking": "Possible deception, stress",
                    "quick_touch": "Discomfort with own statement"
                },
                "deception_relevance": 0.85,
                "deception_type": DeceptionIndicator.NOSE_TOUCHING,
                "note": "Pinocchio effect - increased blood flow during lying",
                "dictionary_ref": "pg 127-128"
            },
            "mouth_cover": {
                "category": BehaviorCategory.MOUTH_GESTURES,
                "meanings": {
                    "hand_over_mouth": "Subconscious suppression of words",
                    "finger_on_lips": "Considering words carefully",
                    "full_palm_cover": "Shock, disbelief, hiding expression"
                },
                "deception_relevance": 0.8,
                "deception_type": DeceptionIndicator.MOUTH_COVERING,
                "dictionary_ref": "pg 124-126"
            },
            "lip_compression": {
                "category": BehaviorCategory.MOUTH_GESTURES,
                "meanings": {
                    "tight_lips": "Stress, withheld information, disagreement",
                    "disappearing_lips": "High stress, suppressing emotion"
                },
                "deception_relevance": 0.75,
                "deception_type": DeceptionIndicator.LIP_COMPRESSION,
                "dictionary_ref": "pg 129-130"
            },
            "lip_licking": {
                "category": BehaviorCategory.MOUTH_GESTURES,
                "meanings": {
                    "rapid_licking": "Dry mouth from stress",
                    "slow_licking": "Contemplation, pacification"
                },
                "deception_relevance": 0.6,
                "dictionary_ref": "pg 131"
            },
            
            # NECK/THROAT
            "neck_touch_suprasternal": {
                "category": BehaviorCategory.NECK_TOUCHING,
                "meanings": {
                    "touching_notch": "Very high stress, discomfort",
                    "covering_notch": "Feeling threatened, vulnerable"
                },
                "deception_relevance": 0.9,
                "deception_type": DeceptionIndicator.NECK_TOUCHING,
                "gender_note": "More common in women",
                "dictionary_ref": "pg 157-159"
            },
            "collar_pull": {
                "category": BehaviorCategory.NECK_TOUCHING,
                "meanings": {
                    "pulling_collar": "Ventilating, stress cooling",
                    "loosening_tie": "Discomfort with situation/statement"
                },
                "deception_relevance": 0.75,
                "deception_type": DeceptionIndicator.COLLAR_PULLING,
                "dictionary_ref": "pg 160"
            },
            "throat_clear": {
                "category": BehaviorCategory.NECK_TOUCHING,
                "meanings": {
                    "repeated_clearing": "Nervous tension, stress",
                    "before_speaking": "Preparing to say something difficult"
                },
                "deception_relevance": 0.6,
                "deception_type": DeceptionIndicator.THROAT_CLEARING,
                "dictionary_ref": "pg 161"
            },
            
            # HAND GESTURES
            "steepling": {
                "category": BehaviorCategory.HAND_GESTURES,
                "meanings": {
                    "high_steeple": "Very high confidence",
                    "low_steeple": "Confidence while listening",
                    "broken_steeple": "Loss of confidence"
                },
                "deception_relevance": 0.2,
                "confidence_indicator": True,
                "dictionary_ref": "pg 193-195"
            },
            "thumb_display": {
                "category": BehaviorCategory.HAND_GESTURES,
                "meanings": {
                    "thumbs_up": "Confidence, positivity",
                    "thumbs_in_pockets": "High confidence, comfort",
                    "thumb_hiding": "Low confidence, insecurity"
                },
                "deception_relevance": 0.5,
                "deception_type": DeceptionIndicator.THUMB_HIDING,
                "dictionary_ref": "pg 196-198"
            },
            "palm_up": {
                "category": BehaviorCategory.HAND_GESTURES,
                "meanings": {
                    "open_palms": "Honesty, openness, supplication",
                    "palms_down": "Authority, dominance, suppression"
                },
                "deception_relevance": 0.7,  # Hiding palms = higher deception
                "deception_type": DeceptionIndicator.PALM_HIDING,
                "dictionary_ref": "pg 199-201"
            },
            "hand_wringing": {
                "category": BehaviorCategory.HAND_GESTURES,
                "meanings": {
                    "intense_wringing": "High stress, worry, anxiety",
                    "finger_interlacing_tight": "Restraining negative emotion"
                },
                "deception_relevance": 0.65,
                "deception_type": DeceptionIndicator.HAND_WRINGING,
                "dictionary_ref": "pg 202-203"
            },
            "finger_drumming": {
                "category": BehaviorCategory.HAND_GESTURES,
                "meanings": {
                    "rapid_drumming": "Impatience, boredom, irritation",
                    "rhythmic_tapping": "Self-soothing, thinking"
                },
                "deception_relevance": 0.3,
                "dictionary_ref": "pg 204"
            },
            
            # ARM POSITIONS
            "arm_cross": {
                "category": BehaviorCategory.ARM_POSITION,
                "meanings": {
                    "high_cross": "Strong defensive barrier, disagreement",
                    "low_cross": "Comfort, self-hug",
                    "grip_arms": "Restraining self, high stress"
                },
                "deception_relevance": 0.7,
                "deception_type": DeceptionIndicator.ARM_CROSSING,
                "dictionary_ref": "pg 171-173"
            },
            "arm_withdrawal": {
                "category": BehaviorCategory.ARM_POSITION,
                "meanings": {
                    "pulling_back": "Distancing from uncomfortable stimulus",
                    "close_to_body": "Defensive, feeling threatened"
                },
                "deception_relevance": 0.65,
                "dictionary_ref": "pg 174"
            },
            
            # SELF-TOUCHING (Pacifying behaviors)
            "face_stroke": {
                "category": BehaviorCategory.SELF_TOUCHING,
                "meanings": {
                    "stroking_face": "Self-soothing, calming anxiety",
                    "during_deception": "Comforting self after lying"
                },
                "deception_relevance": 0.75,
                "deception_type": DeceptionIndicator.HAND_TO_FACE,
                "dictionary_ref": "pg 209-211"
            },
            "hair_touching": {
                "category": BehaviorCategory.GROOMING,
                "meanings": {
                    "playing_with_hair": "Nervousness, flirtation, or boredom",
                    "fixing_hair": "Preening, self-consciousness"
                },
                "deception_relevance": 0.4,
                "gender_note": "More common in women",
                "dictionary_ref": "pg 212"
            },
            "arm_stroking": {
                "category": BehaviorCategory.SELF_TOUCHING,
                "meanings": {
                    "stroking_arms": "Self-comfort, pacification",
                    "rubbing_arms": "Feeling cold or seeking comfort"
                },
                "deception_relevance": 0.6,
                "dictionary_ref": "pg 213"
            },
            
            # LEG BEHAVIORS
            "leg_cross": {
                "category": BehaviorCategory.LEG_POSITION,
                "meanings": {
                    "crossed_toward": "Interest, engagement",
                    "crossed_away": "Discomfort, disengagement",
                    "ankle_on_knee": "Confidence, dominance (Western males)"
                },
                "deception_relevance": 0.5,
                "cultural_variation": "high",
                "dictionary_ref": "pg 241-243"
            },
            "leg_cross_change": {
                "category": BehaviorCategory.LEG_POSITION,
                "meanings": {
                    "sudden_change": "Discomfort with topic, shift in emotion",
                    "uncrossing": "Preparing to leave or engage"
                },
                "deception_relevance": 0.7,
                "deception_type": DeceptionIndicator.LEG_CROSSING_CHANGE,
                "dictionary_ref": "pg 244"
            },
            "ankle_lock": {
                "category": BehaviorCategory.LEG_POSITION,
                "meanings": {
                    "locked_ankles": "Restraining true feelings, stress",
                    "tight_lock": "Very high stress, holding back"
                },
                "deception_relevance": 0.75,
                "deception_type": DeceptionIndicator.ANKLE_LOCKING,
                "dictionary_ref": "pg 245-246"
            },
            
            # FOOT BEHAVIORS
            "happy_feet": {
                "category": BehaviorCategory.FOOT_BEHAVIOR,
                "meanings": {
                    "bouncing_feet": "Excitement, joy, positive emotion",
                    "wiggling_toes": "Comfort, happiness",
                    "absence_of": "Lack of positive emotion (deception marker)"
                },
                "deception_relevance": 0.6,
                "deception_type": DeceptionIndicator.HAPPY_FEET_ABSENT,
                "dictionary_ref": "pg 251-252"
            },
            "foot_withdrawal": {
                "category": BehaviorCategory.FOOT_BEHAVIOR,
                "meanings": {
                    "pulling_feet_back": "Desire to escape, discomfort",
                    "under_chair": "Negative emotion, defensiveness"
                },
                "deception_relevance": 0.7,
                "deception_type": DeceptionIndicator.FOOT_WITHDRAWAL,
                "dictionary_ref": "pg 253"
            },
            "foot_pointing": {
                "category": BehaviorCategory.FOOT_BEHAVIOR,
                "meanings": {
                    "toward_exit": "Desire to leave",
                    "toward_person": "Interest, engagement",
                    "away_from_person": "Disinterest, discomfort"
                },
                "deception_relevance": 0.5,
                "note": "Feet are most honest - hard to consciously control",
                "dictionary_ref": "pg 254-255"
            },
            
            # SPATIAL BEHAVIORS
            "lean_in": {
                "category": BehaviorCategory.ORIENTATION,
                "meanings": {
                    "leaning_forward": "Interest, engagement, aggression",
                    "leaning_back": "Discomfort, superiority, disengagement"
                },
                "deception_relevance": 0.5,
                "dictionary_ref": "pg 267-268"
            },
            "torso_turn": {
                "category": BehaviorCategory.ORIENTATION,
                "meanings": {
                    "turning_away": "Disengagement, desire to leave",
                    "blade_stance": "Defensive, preparing for conflict",
                    "frontal_exposure": "Openness, trust"
                },
                "deception_relevance": 0.65,
                "deception_type": DeceptionIndicator.ORIENTATION_CHANGE,
                "dictionary_ref": "pg 269-270"
            },
            "distance_increase": {
                "category": BehaviorCategory.PROXEMICS,
                "meanings": {
                    "moving_back": "Discomfort, creating safety distance",
                    "sudden_distance": "Threat response, negative emotion"
                },
                "deception_relevance": 0.7,
                "deception_type": DeceptionIndicator.DISTANCING,
                "dictionary_ref": "pg 271-273"
            },
            "barrier_creation": {
                "category": BehaviorCategory.TERRITORIAL,
                "meanings": {
                    "placing_objects": "Creating psychological barrier",
                    "using_furniture": "Protection, defensive positioning"
                },
                "deception_relevance": 0.65,
                "deception_type": DeceptionIndicator.BARRIER_CREATION,
                "dictionary_ref": "pg 274"
            },
            
            # VENTILATING (Stress cooling)
            "ventilate_neck": {
                "category": BehaviorCategory.NECK_TOUCHING,
                "meanings": {
                    "pulling_collar": "Stress cooling, discomfort",
                    "fanning_neck": "High stress, need to cool down"
                },
                "deception_relevance": 0.8,
                "deception_type": DeceptionIndicator.VENTILATING,
                "dictionary_ref": "pg 162-163"
            },
        }
    
    def _initialize_deception_patterns(self) -> Dict[str, List[str]]:
        """Initialize multi-cue deception patterns (clusters)"""
        return {
            "high_confidence_deception": [
                "nose_touch", "eye_blocking", "neck_touch_suprasternal",
                "lip_compression", "palm_hiding", "distance_increase"
            ],
            "verbal_deception": [
                "mouth_cover", "nose_touch", "throat_clear",
                "hand_to_face", "eye_blocking"
            ],
            "stress_deception": [
                "collar_pull", "neck_touch", "hand_wringing",
                "ankle_lock", "foot_withdrawal", "ventilate_neck"
            ],
            "defensive_deception": [
                "arm_cross", "torso_turn", "barrier_creation",
                "leg_cross_away", "distance_increase"
            ],
            "cognitive_load_deception": [
                "delayed_response", "eye_dart", "lip_compression",
                "finger_interlacing", "response_latency"
            ]
        }
    
    def _initialize_cultural_modifiers(self) -> Dict[CulturalContext, Dict]:
        """Cultural interpretation adjustments"""
        return {
            CulturalContext.WESTERN: {
                "eye_contact": 1.0,  # Direct eye contact expected
                "personal_space": 1.0,  # ~2 feet for strangers
                "touching": 0.5,  # Less touch than Mediterranean
                "expressiveness": 0.7
            },
            CulturalContext.EASTERN: {
                "eye_contact": 0.4,  # Prolonged eye contact can be rude
                "personal_space": 1.2,  # More space preferred
                "touching": 0.3,  # Minimal touch
                "expressiveness": 0.5,  # More reserved
                "respect_hierarchy": 1.5  # Strong deference to authority
            },
            CulturalContext.MIDDLE_EASTERN: {
                "eye_contact": 0.8,
                "personal_space": 0.7,  # Closer proximity
                "touching": 0.8,  # More same-sex touching
                "hand_gestures": 1.3,  # Very expressive with hands
                "expressiveness": 1.0
            },
            CulturalContext.LATIN_AMERICAN: {
                "eye_contact": 1.0,
                "personal_space": 0.6,  # Very close proximity
                "touching": 1.3,  # Much more touch
                "expressiveness": 1.4,  # Very expressive
                "time_flexibility": 1.3
            },
            CulturalContext.AFRICAN: {
                "eye_contact": 0.6,  # Varies by region/ethnicity
                "personal_space": 0.8,
                "touching": 0.9,
                "expressiveness": 1.1,
                "regional_variation": "very_high"
            },
            CulturalContext.SOUTH_ASIAN: {
                "eye_contact": 0.5,  # Limited with elders/authority
                "personal_space": 1.0,
                "touching": 0.4,
                "head_shake": "different_meaning",  # Head wobble = yes
                "respect_hierarchy": 1.4
            },
            CulturalContext.NORDIC: {
                "eye_contact": 1.0,
                "personal_space": 1.5,  # Very large personal space
                "touching": 0.2,  # Minimal touch
                "expressiveness": 0.4,  # Very reserved
                "silence_comfort": 1.5  # Comfortable with silence
            },
            CulturalContext.MEDITERRANEAN: {
                "eye_contact": 1.2,  # Intense eye contact
                "personal_space": 0.5,  # Very close
                "touching": 1.5,  # Very tactile
                "expressiveness": 1.5,  # Very expressive
                "hand_gestures": 1.4
            }
        }
    
    def analyze_frame(
        self,
        frame_data: Dict[str, Any],
        baseline_profile: Optional['BaselineProfile'] = None,
        context: Optional[Dict] = None
    ) -> List[BodyLanguageCue]:
        """
        Analyze single video frame for body language cues
        
        Args:
            frame_data: Dict with keys: 'pose_keypoints', 'face_landmarks', 
                       'hand_landmarks', 'timestamp', 'frame_id'
            baseline_profile: Subject's normal behavior baseline
            context: Interview context (question, topic, etc.)
            
        Returns:
            List of detected body language cues
        """
        cues = []
        
        # Extract different body regions
        if 'pose_keypoints' in frame_data:
            cues.extend(self._analyze_body_pose(frame_data['pose_keypoints'], context))
        
        if 'face_landmarks' in frame_data:
            cues.extend(self._analyze_face(frame_data['face_landmarks'], context))
        
        if 'hand_landmarks' in frame_data:
            cues.extend(self._analyze_hands(frame_data['hand_landmarks'], context))
        
        # Compare to baseline if available
        if baseline_profile:
            cues = self._compare_to_baseline(cues, baseline_profile)
        
        # Apply cultural modifiers
        cues = self._apply_cultural_context(cues)
        
        # Check for behavior clusters
        clusters = self._detect_clusters(cues)
        
        return cues
    
    def _analyze_body_pose(self, pose_keypoints: Dict, context: Optional[Dict]) -> List[BodyLanguageCue]:
        """Analyze full body posture and positioning"""
        cues = []
        
        # Analyze arm positions
        if self._detect_arms_crossed(pose_keypoints):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.ARM_POSITION,
                specific_behavior="arm_cross",
                description="Arms crossed over chest",
                emotional_state=[EmotionalState.DEFENSIVE],
                deception_indicators=[DeceptionIndicator.ARM_CROSSING],
                confidence_score=0.7,
                during_question=context.get('question', '') if context else '',
                dictionary_page=171
            ))
        
        # Analyze torso orientation
        torso_angle = self._calculate_torso_orientation(pose_keypoints)
        if abs(torso_angle) > 20:  # Turned away significantly
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.ORIENTATION,
                specific_behavior="torso_turn",
                description=f"Torso turned {torso_angle}° from interviewer",
                emotional_state=[EmotionalState.DISENGAGED, EmotionalState.UNCOMFORTABLE],
                deception_indicators=[DeceptionIndicator.ORIENTATION_CHANGE],
                confidence_score=0.75,
                during_question=context.get('question', '') if context else '',
                dictionary_page=269
            ))
        
        # Analyze leg crossing
        if self._detect_leg_cross(pose_keypoints):
            direction = self._leg_cross_direction(pose_keypoints)
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.LEG_POSITION,
                specific_behavior="leg_cross",
                description=f"Legs crossed {direction}",
                emotional_state=[EmotionalState.COMFORTABLE if direction == "toward" else EmotionalState.DISENGAGED],
                confidence_score=0.6,
                cultural_variation=True,
                dictionary_page=241
            ))
        
        # Analyze ankle locking
        if self._detect_ankle_lock(pose_keypoints):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.LEG_POSITION,
                specific_behavior="ankle_lock",
                description="Ankles locked together",
                emotional_state=[EmotionalState.ANXIOUS],
                deception_indicators=[DeceptionIndicator.ANKLE_LOCKING],
                confidence_score=0.75,
                during_question=context.get('question', '') if context else '',
                dictionary_page=245
            ))
        
        # Analyze stance and weight distribution
        stance_analysis = self._analyze_stance(pose_keypoints)
        if stance_analysis['lean'] != 'neutral':
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.STANCE,
                specific_behavior=f"lean_{stance_analysis['lean']}",
                description=f"Leaning {stance_analysis['lean']}",
                emotional_state=stance_analysis['emotions'],
                confidence_score=0.65,
                dictionary_page=267
            ))
        
        return cues
    
    def _analyze_face(self, face_landmarks: Dict, context: Optional[Dict]) -> List[BodyLanguageCue]:
        """Analyze facial expressions and face-touching"""
        cues = []
        
        # Detect eye blocking
        if self._detect_hand_near_eyes(face_landmarks):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.EYE_BEHAVIOR,
                specific_behavior="eye_blocking",
                description="Hand covering or rubbing eyes",
                emotional_state=[EmotionalState.UNCOMFORTABLE],
                deception_indicators=[DeceptionIndicator.EYE_BLOCKING],
                confidence_score=0.9,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Limbic system response to disturbing visual stimulus",
                dictionary_page=93
            ))
        
        # Detect nose touching
        if self._detect_nose_touch(face_landmarks):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.FACE_TOUCHING,
                specific_behavior="nose_touch",
                description="Touching or rubbing nose",
                emotional_state=[EmotionalState.DECEPTIVE],
                deception_indicators=[DeceptionIndicator.NOSE_TOUCHING],
                confidence_score=0.85,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Increased blood flow to nose during deception (Pinocchio effect)",
                dictionary_page=127
            ))
        
        # Detect mouth covering
        if self._detect_mouth_cover(face_landmarks):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.MOUTH_GESTURES,
                specific_behavior="mouth_cover",
                description="Hand covering mouth while speaking",
                emotional_state=[EmotionalState.DECEPTIVE],
                deception_indicators=[DeceptionIndicator.MOUTH_COVERING],
                confidence_score=0.8,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Subconscious suppression of deceptive words",
                dictionary_page=124
            ))
        
        # Detect lip compression
        lip_compression = self._detect_lip_compression(face_landmarks)
        if lip_compression > 0.5:  # Threshold for compression
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.MOUTH_GESTURES,
                specific_behavior="lip_compression",
                description="Lips compressed or disappearing",
                emotional_state=[EmotionalState.ANXIOUS],
                deception_indicators=[DeceptionIndicator.LIP_COMPRESSION],
                confidence_score=0.75,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Stress response, withheld information",
                dictionary_page=129
            ))
        
        # Detect neck touching (suprasternal notch)
        if self._detect_neck_touch(face_landmarks):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.NECK_TOUCHING,
                specific_behavior="neck_touch_suprasternal",
                description="Touching suprasternal notch (neck dimple)",
                emotional_state=[EmotionalState.ANXIOUS, EmotionalState.THREATENED],
                deception_indicators=[DeceptionIndicator.NECK_TOUCHING],
                confidence_score=0.9,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Limbic response - protecting vulnerable area",
                dictionary_page=157,
                metadata={'gender_note': 'More common in women'}
            ))
        
        return cues
    
    def _analyze_hands(self, hand_landmarks: Dict, context: Optional[Dict]) -> List[BodyLanguageCue]:
        """Analyze hand gestures and positions"""
        cues = []
        
        # Detect steepling
        if self._detect_steepling(hand_landmarks):
            steeple_height = self._calculate_steeple_height(hand_landmarks)
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.HAND_GESTURES,
                specific_behavior="steepling",
                description=f"{'High' if steeple_height > 0.7 else 'Low'} steepling gesture",
                emotional_state=[EmotionalState.CONFIDENT],
                confidence_score=0.8,
                deception_relevance=0.2,  # Confidence suggests truth, but can be faked
                dictionary_page=193
            ))
        
        # Detect palm orientation
        palm_visibility = self._calculate_palm_visibility(hand_landmarks)
        if palm_visibility < 0.3:  # Palms mostly hidden
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.HAND_GESTURES,
                specific_behavior="palm_hiding",
                description="Palms concealed (fists, palms down)",
                emotional_state=[EmotionalState.DECEPTIVE],
                deception_indicators=[DeceptionIndicator.PALM_HIDING],
                confidence_score=0.7,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Open palms = honesty signal; hiding palms = concealment",
                dictionary_page=199
            ))
        
        # Detect hand wringing
        if self._detect_hand_wringing(hand_landmarks):
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.HAND_GESTURES,
                specific_behavior="hand_wringing",
                description="Hands wringing or fingers tightly interlaced",
                emotional_state=[EmotionalState.ANXIOUS],
                deception_indicators=[DeceptionIndicator.HAND_WRINGING],
                confidence_score=0.65,
                during_question=context.get('question', '') if context else '',
                scientific_basis="Restraining negative emotion, high stress",
                dictionary_page=202
            ))
        
        # Detect thumb hiding
        thumb_visibility = self._calculate_thumb_visibility(hand_landmarks)
        if thumb_visibility < 0.4:
            cues.append(BodyLanguageCue(
                category=BehaviorCategory.HAND_GESTURES,
                specific_behavior="thumb_hiding",
                description="Thumbs hidden in fists or pockets",
                emotional_state=[EmotionalState.SUBMISSIVE],
                deception_indicators=[DeceptionIndicator.THUMB_HIDING],
                confidence_score=0.5,
                scientific_basis="Low confidence in statement or situation",
                dictionary_page=196
            ))
        
        return cues
    
    def _detect_clusters(self, cues: List[BodyLanguageCue]) -> List[BehaviorCluster]:
        """Detect clusters of related behaviors that strengthen interpretation"""
        clusters = []
        
        # Group cues by timewindow (e.g., within 2 seconds)
        # Check for deception clusters
        deception_cues = [c for c in cues if c.deception_indicators]
        if len(deception_cues) >= 3:  # Multiple deception indicators
            cluster = BehaviorCluster(
                behaviors=deception_cues,
                cluster_type=BehaviorCategory.DECEPTIVE_CLUSTER,
                primary_emotion=EmotionalState.DECEPTIVE,
                deception_probability=min(0.95, len(deception_cues) * 0.25),
                cluster_confidence=0.85
            )
            clusters.append(cluster)
        
        # Check for stress clusters
        stress_cues = [c for c in cues if EmotionalState.ANXIOUS in c.emotional_state]
        if len(stress_cues) >= 3:
            cluster = BehaviorCluster(
                behaviors=stress_cues,
                cluster_type=BehaviorCategory.NERVOUS_CLUSTER,
                primary_emotion=EmotionalState.ANXIOUS,
                stress_level=min(1.0, len(stress_cues) * 0.3),
                cluster_confidence=0.8
            )
            clusters.append(cluster)
        
        # Check for defensive clusters
        defensive_cues = [c for c in cues if EmotionalState.DEFENSIVE in c.emotional_state]
        if len(defensive_cues) >= 2:
            cluster = BehaviorCluster(
                behaviors=defensive_cues,
                cluster_type=BehaviorCategory.DEFENSIVE_CLUSTER,
                primary_emotion=EmotionalState.DEFENSIVE,
                cluster_confidence=0.75
            )
            clusters.append(cluster)
        
        return clusters
    
    def _compare_to_baseline(
        self,
        cues: List[BodyLanguageCue],
        baseline: 'BaselineProfile'
    ) -> List[BodyLanguageCue]:
        """Compare current behaviors to subject's baseline"""
        for cue in cues:
            # Check if this behavior is baseline for this subject
            baseline_frequency = baseline.get_behavior_frequency(cue.specific_behavior)
            
            if baseline_frequency > 0.7:  # Common behavior for this person
                cue.baseline_behavior = True
                cue.deviation_magnitude = 0.0
                cue.confidence_score *= 0.5  # Reduce confidence if it's normal for them
            else:
                cue.baseline_behavior = False
                cue.deviation_magnitude = 1.0 - baseline_frequency
                cue.confidence_score *= (1.0 + cue.deviation_magnitude * 0.5)
        
        return cues
    
    def _apply_cultural_context(self, cues: List[BodyLanguageCue]) -> List[BodyLanguageCue]:
        """Apply cultural interpretation modifiers"""
        modifiers = self.cultural_modifiers.get(self.cultural_context, {})
        
        for cue in cues:
            # Adjust interpretation based on cultural norms
            if 'eye' in cue.specific_behavior.lower():
                cue.cultural_modifier = modifiers.get('eye_contact', 1.0)
                cue.confidence_score *= cue.cultural_modifier
            
            elif 'touch' in cue.specific_behavior.lower():
                cue.cultural_modifier = modifiers.get('touching', 1.0)
                cue.confidence_score *= cue.cultural_modifier
            
            elif 'space' in cue.specific_behavior.lower() or 'distance' in cue.specific_behavior.lower():
                cue.cultural_modifier = modifiers.get('personal_space', 1.0)
                cue.confidence_score *= cue.cultural_modifier
        
        return cues
    
    # Computer vision detection methods (to be implemented with actual CV)
    def _detect_arms_crossed(self, pose_keypoints: Dict) -> bool:
        """Detect if arms are crossed - placeholder for CV implementation"""
        # Implement using pose estimation (MediaPipe, OpenPose, etc.)
        return False
    
    def _calculate_torso_orientation(self, pose_keypoints: Dict) -> float:
        """Calculate torso angle relative to camera/interviewer"""
        # Implement using shoulder and hip keypoints
        return 0.0
    
    def _detect_leg_cross(self, pose_keypoints: Dict) -> bool:
        """Detect leg crossing"""
        return False
    
    def _leg_cross_direction(self, pose_keypoints: Dict) -> str:
        """Determine direction of leg cross (toward/away from interviewer)"""
        return "neutral"
    
    def _detect_ankle_lock(self, pose_keypoints: Dict) -> bool:
        """Detect locked ankles"""
        return False
    
    def _analyze_stance(self, pose_keypoints: Dict) -> Dict:
        """Analyze standing/sitting posture"""
        return {'lean': 'neutral', 'emotions': []}
    
    def _detect_hand_near_eyes(self, face_landmarks: Dict) -> bool:
        """Detect hand covering/touching eyes"""
        return False
    
    def _detect_nose_touch(self, face_landmarks: Dict) -> bool:
        """Detect nose touching"""
        return False
    
    def _detect_mouth_cover(self, face_landmarks: Dict) -> bool:
        """Detect mouth covering"""
        return False
    
    def _detect_lip_compression(self, face_landmarks: Dict) -> float:
        """Calculate lip compression amount (0-1)"""
        return 0.0
    
    def _detect_neck_touch(self, face_landmarks: Dict) -> bool:
        """Detect neck touching (especially suprasternal notch)"""
        return False
    
    def _detect_steepling(self, hand_landmarks: Dict) -> bool:
        """Detect steepling hand gesture"""
        return False
    
    def _calculate_steeple_height(self, hand_landmarks: Dict) -> float:
        """Calculate steeple height (0-1)"""
        return 0.0
    
    def _calculate_palm_visibility(self, hand_landmarks: Dict) -> float:
        """Calculate how visible palms are (0-1)"""
        return 0.5
    
    def _detect_hand_wringing(self, hand_landmarks: Dict) -> bool:
        """Detect hand wringing"""
        return False
    
    def _calculate_thumb_visibility(self, hand_landmarks: Dict) -> float:
        """Calculate thumb visibility (0-1)"""
        return 0.5
    
    def query_behavior_meaning(self, behavior: str, context: str = "") -> Dict[str, Any]:
        """
        Query RAG system for behavior interpretation from body language dictionary
        
        Args:
            behavior: Specific behavior observed (e.g., "nose touching")
            context: Additional context (culture, situation, etc.)
            
        Returns:
            Dict with interpretation, deception relevance, cultural notes
        """
        if self.rag_retriever:
            query = f"Body language meaning of {behavior}"
            if context:
                query += f" in context of {context}"
            
            # RAG retrieval from indexed body language dictionary
            results = self.rag_retriever.retrieve(query, top_k=3)
            return {
                'interpretations': results,
                'confidence': 0.8,
                'source': 'RAG - Body Language Dictionary'
            }
        else:
            # Fallback to internal database
            return self.behavior_database.get(behavior, {
                'meanings': {},
                'deception_relevance': 0.5,
                'note': 'Behavior not in database'
            })
    
    def generate_analysis_report(
        self,
        cues: List[BodyLanguageCue],
        clusters: List[BehaviorCluster],
        subject_name: str
    ) -> str:
        """Generate human-readable analysis report"""
        report = f"Body Language Analysis Report - {subject_name}\n"
        report += "=" * 60 + "\n\n"
        
        # Overall assessment
        deception_score = self._calculate_deception_score(cues, clusters)
        stress_level = self._calculate_stress_level(cues)
        
        report += f"Overall Deception Probability: {deception_score:.1%}\n"
        report += f"Overall Stress Level: {stress_level:.1%}\n\n"
        
        # Key findings
        report += "Key Behavioral Indicators:\n"
        for cue in sorted(cues, key=lambda x: x.confidence_score, reverse=True)[:10]:
            report += f"  • {cue.specific_behavior}: {cue.description}\n"
            if cue.deception_indicators:
                report += f"    Deception markers: {', '.join([d.value for d in cue.deception_indicators])}\n"
            if cue.during_question:
                report += f"    During: \"{cue.during_question}\"\n"
        
        # Clusters
        if clusters:
            report += "\nBehavior Clusters Detected:\n"
            for cluster in clusters:
                report += f"  • {cluster.cluster_type.value}: {len(cluster.behaviors)} behaviors\n"
                report += f"    Primary emotion: {cluster.primary_emotion.value}\n"
                if cluster.deception_probability > 0.5:
                    report += f"    Deception probability: {cluster.deception_probability:.1%}\n"
        
        return report
    
    def _calculate_deception_score(
        self,
        cues: List[BodyLanguageCue],
        clusters: List[BehaviorCluster]
    ) -> float:
        """Calculate overall deception probability"""
        if not cues:
            return 0.0
        
        # Weight individual cues
        cue_scores = [
            len(c.deception_indicators) * c.confidence_score 
            for c in cues if c.deception_indicators
        ]
        
        # Weight clusters more heavily
        cluster_scores = [
            c.deception_probability * 2.0 
            for c in clusters if c.deception_probability > 0.0
        ]
        
        all_scores = cue_scores + cluster_scores
        if not all_scores:
            return 0.0
        
        return min(1.0, sum(all_scores) / (len(all_scores) * 2))
    
    def _calculate_stress_level(self, cues: List[BodyLanguageCue]) -> float:
        """Calculate overall stress level"""
        if not cues:
            return 0.0
        
        stress_cues = [
            c for c in cues 
            if EmotionalState.ANXIOUS in c.emotional_state 
            or EmotionalState.UNCOMFORTABLE in c.emotional_state
        ]
        
        return min(1.0, len(stress_cues) / len(cues) * 2)
    
    def query_behavior_meaning(
        self,
        behavior: str,
        context: str = "",
        cultural_context: Optional[CulturalContext] = None
    ) -> Dict[str, Any]:
        """
        Query body language dictionary via RAG for detailed interpretation.
        
        Args:
            behavior: Behavior name (e.g., "nose_touching", "crossed_arms")
            context: Context of behavior (e.g., "during alibi statement", "when asked about finances")
            cultural_context: Override default cultural context
        
        Returns:
            Dictionary with interpretation, deception relevance, sources
        """
        cultural_ctx = cultural_context or self.cultural_context
        
        # First check local database
        local_info = self.behavior_database.get(behavior, {})
        
        result = {
            "behavior": behavior,
            "context": context,
            "cultural_context": cultural_ctx.value,
            "local_database": local_info.get("meanings", {}),
            "deception_relevance": local_info.get("deception_relevance", 0.0),
            "dictionary_reference": local_info.get("dictionary_ref", ""),
            "rag_enhanced": False
        }
        
        # If RAG available, get enriched interpretation
        if self.rag_retriever:
            try:
                # Construct query for RAG
                rag_query = f"What does {behavior.replace('_', ' ')} mean in body language?"
                if context:
                    rag_query += f" Context: {context}"
                if cultural_ctx != CulturalContext.WESTERN:
                    rag_query += f" Cultural context: {cultural_ctx.value}"
                
                # Retrieve from indexed body language dictionary
                rag_results = self.rag_retriever.retrieve(
                    query=rag_query,
                    top_k=3,
                    metadata_filters={"type": "body_language_dictionary"}
                )
                
                if rag_results:
                    result["rag_enhanced"] = True
                    result["rag_interpretation"] = rag_results[0].get("text", "")
                    result["rag_sources"] = [
                        {
                            "page": r.get("metadata", {}).get("page_number", ""),
                            "chunk_id": r.get("chunk_id", ""),
                            "similarity": r.get("similarity_score", 0.0)
                        }
                        for r in rag_results[:3]
                    ]
                    result["confidence"] = rag_results[0].get("similarity_score", 0.5)
                else:
                    result["rag_note"] = "No matching content in dictionary"
                    
            except Exception as e:
                result["rag_error"] = str(e)
        else:
            result["rag_note"] = "RAG retriever not configured"
        
        # Apply cultural modifiers
        if cultural_ctx in self.cultural_modifiers:
            modifiers = self.cultural_modifiers[cultural_ctx]
            result["cultural_notes"] = modifiers.get("notes", "")
        
        return result
    
    def get_behavior_recommendations(
        self,
        detected_behaviors: List[str],
        investigation_goal: str = "deception_detection"
    ) -> List[str]:
        """
        Get follow-up recommendations based on detected behaviors.
        
        Args:
            detected_behaviors: List of behavior names detected
            investigation_goal: 'deception_detection', 'stress_assessment', 'credibility'
        
        Returns:
            List of recommended follow-up actions
        """
        recommendations = []
        
        # Check for high-deception behaviors
        high_deception = [
            b for b in detected_behaviors
            if self.behavior_database.get(b, {}).get("deception_relevance", 0) > 0.7
        ]
        
        if high_deception:
            recommendations.append(
                f"HIGH PRIORITY: Focus on {', '.join(high_deception[:3])} - "
                f"These behaviors show {len(high_deception)} strong deception indicators"
            )
            recommendations.append(
                "Recommendation: Ask follow-up questions about specific details when these behaviors occur"
            )
        
        # Check for defensive clusters
        defensive_behaviors = [
            b for b in detected_behaviors
            if any(keyword in b for keyword in ["crossed", "barrier", "blocking", "covering"])
        ]
        
        if len(defensive_behaviors) >= 2:
            recommendations.append(
                f"Defensive cluster detected: {len(defensive_behaviors)} barrier signals. "
                "Subject may be feeling threatened. Consider rapport-building techniques."
            )
        
        # Check for stress indicators
        stress_behaviors = [
            b for b in detected_behaviors
            if any(keyword in b for keyword in ["neck_touching", "eye_blocking", "hand_wringing", "lip_compression"])
        ]
        
        if len(stress_behaviors) >= 3:
            recommendations.append(
                f"High stress detected: {len(stress_behaviors)} anxiety markers. "
                "This could indicate truthful distress OR deceptive stress. Establish baseline for comparison."
            )
        
        # Investigation-specific recommendations
        if investigation_goal == "deception_detection":
            recommendations.append(
                "Best practice: Establish behavioral baseline during non-threatening questions, "
                "then compare to responses about critical incident details."
            )
        elif investigation_goal == "credibility":
            recommendations.append(
                "Assess consistency: Compare body language across multiple statements. "
                "Truthful accounts typically show consistent nonverbal patterns."
            )
        
        return recommendations if recommendations else ["Insufficient behavioral data for recommendations"]

