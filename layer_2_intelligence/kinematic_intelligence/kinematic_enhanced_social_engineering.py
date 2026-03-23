"""
Kinematic-Enhanced Social Engineering Detection

Integrates advanced motion pattern analysis with social engineering detection
to identify manipulation attempts through micro-movement analysis and
behavioral indicators of deception.

Author: Veritaxis Kinematic Intelligence
Version: 1.0
Domain: Social Engineering Detection / Behavioral Manipulation Analysis
"""

import numpy as np
import cv2
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import json
import math
from datetime import datetime, timedelta

# Import kinematic frameworks
try:
    from kinematic_analysis_core import (
        BiomechanicalValidator, TemporalDynamicsAnalyzer,
        MovementSignature, KinematicViolation
    )
    from motion_pattern_analyzer import (
        AdvancedMotionPatternAnalyzer, BehavioralIndicator,
        DeceptionType, BehavioralProfile, DeceptionAnalysis
    )
    KINEMATIC_FRAMEWORK_AVAILABLE = True
except ImportError:
    KINEMATIC_FRAMEWORK_AVAILABLE = False

# Import existing social engineering systems
try:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    # Will attempt to import existing SE systems
    EXISTING_SE_AVAILABLE = False
except ImportError:
    EXISTING_SE_AVAILABLE = False

class SEManipulationVector(Enum):
    """Social engineering manipulation vectors enhanced with kinematic indicators"""
    AUTHORITY_EXPLOITATION = "authority_exploitation"
    URGENCY_PRESSURE = "urgency_pressure"
    EMOTIONAL_MANIPULATION = "emotional_manipulation"
    TRUST_BUILDING = "trust_building"
    FEAR_INTIMIDATION = "fear_intimidation"
    RECIPROCITY_ABUSE = "reciprocity_abuse"
    SOCIAL_PROOF_FAKE = "social_proof_fake"
    CONFUSION_TACTICS = "confusion_tactics"

class KinematicSEIndicator(Enum):
    """Kinematic indicators specific to social engineering attempts"""
    REHEARSED_GESTURES = "rehearsed_gestures"
    STRESS_LEAKAGE = "stress_leakage"
    COGNITIVE_OVERLOAD = "cognitive_overload"
    DECEPTIVE_TIMING = "deceptive_timing"
    MICRO_EXPRESSIONS_SUPPRESSION = "micro_expressions_suppression"
    POSTURAL_DOMINANCE = "postural_dominance"
    ANXIETY_DISPLACEMENT = "anxiety_displacement"
    ARTIFICIAL_CONFIDENCE = "artificial_confidence"

@dataclass
class SEKinematicProfile:
    """Kinematic profile of social engineering attempt"""
    manipulation_vector: SEManipulationVector
    confidence_score: float  # 0-1
    detected_indicators: List[KinematicSEIndicator]
    stress_level: float  # 0-1
    deception_probability: float  # 0-1
    authenticity_score: float  # 0-1
    behavioral_anomalies: List[str]
    timing_analysis: Dict[str, Any]
    micro_tells: List[Dict[str, Any]]

@dataclass
class SEDetectionResult:
    """Result of kinematic-enhanced SE detection"""
    se_detected: bool
    manipulation_type: Optional[SEManipulationVector]
    confidence: float  # 0-1
    kinematic_evidence: List[str]
    behavioral_indicators: List[BehavioralIndicator]
    stress_markers: List[str]
    deception_signals: List[str]
    recommendation: str
    countermeasures: List[str]

@dataclass
class SEVictimVulnerability:
    """Assessment of victim vulnerability to SE based on behavioral patterns"""
    vulnerability_score: float  # 0-1
    susceptibility_factors: List[str]
    behavioral_patterns: List[str]
    stress_indicators: List[str]
    confidence_markers: List[str]
    recommended_training: List[str]

class KinematicSocialEngineering:
    """Enhanced social engineering detection with kinematic analysis"""
    
    def __init__(self):
        if KINEMATIC_FRAMEWORK_AVAILABLE:
            self.motion_analyzer = AdvancedMotionPatternAnalyzer()
            self.validator = BiomechanicalValidator()
            self.temporal_analyzer = TemporalDynamicsAnalyzer()
        else:
            self.motion_analyzer = None
            self.validator = None
            self.temporal_analyzer = None
        
        # Initialize SE detection patterns
        self._initialize_se_patterns()
        
        self.detection_thresholds = {
            "se_confidence": 0.7,
            "stress_threshold": 0.6,
            "deception_threshold": 0.65,
            "authenticity_minimum": 0.4
        }
        
    def _initialize_se_patterns(self):
        """Initialize social engineering kinematic patterns"""
        
        self.se_patterns = {
            "authority_exploitation": {
                "postural_expansion": 0.8,  # Dominant posture
                "gesture_amplitude": 0.7,   # Large, commanding gestures
                "eye_contact_intensity": 0.9,  # Intense eye contact
                "vocal_gesture_sync": 0.6,  # Slightly off sync (rehearsed)
                "stress_leakage": 0.3,      # Low stress (confident)
                "micro_expression_control": 0.8  # Controlled expressions
            },
            "urgency_pressure": {
                "gesture_acceleration": 0.8,  # Fast, urgent gestures
                "fidgeting_increase": 0.7,     # Increased movement
                "postural_forward_lean": 0.7,  # Leaning in aggressively
                "stress_markers": 0.8,         # High stress signals
                "time_pressure_indicators": 0.9,  # Rushed movements
                "cognitive_load": 0.6           # Mental strain
            },
            "emotional_manipulation": {
                "artificial_empathy": 0.7,     # Forced empathetic gestures
                "emotional_mismatch": 0.6,     # Expression-gesture mismatch
                "micro_expression_leakage": 0.5,  # True emotions leaking
                "postural_mimicry": 0.8,       # Copying victim posture
                "gesture_timing_delay": 0.4,   # Delayed emotional responses
                "authenticity_deficit": 0.7    # Unnatural emotional display
            },
            "trust_building": {
                "mirroring_behavior": 0.8,     # Excessive mirroring
                "proximity_manipulation": 0.6,  # Strategic positioning
                "gesture_synchronization": 0.7, # Forced synchronization
                "artificial_relaxation": 0.5,   # Performed casualness
                "eye_contact_optimization": 0.7, # Calculated eye contact
                "stress_suppression": 0.4       # Hidden stress
            }
        }
    
    def detect_se_attempt(self, video_path: str, 
                         audio_path: Optional[str] = None,
                         context_info: Optional[Dict] = None) -> SEDetectionResult:
        """Detect social engineering attempt through kinematic analysis"""
        
        if not KINEMATIC_FRAMEWORK_AVAILABLE:
            return self._fallback_se_detection()
        
        # Extract comprehensive behavioral data
        behavioral_data = self._extract_se_behavioral_data(video_path)
        
        if not behavioral_data:
            return SEDetectionResult(
                se_detected=False,
                manipulation_type=None,
                confidence=0.0,
                kinematic_evidence=[],
                behavioral_indicators=[],
                stress_markers=[],
                deception_signals=[],
                recommendation="Insufficient data for SE analysis",
                countermeasures=[]
            )
        
        # Analyze for SE patterns
        se_analysis = self._analyze_se_patterns(behavioral_data)
        
        # Detect manipulation vector
        manipulation_type = self._identify_manipulation_vector(behavioral_data, se_analysis)
        
        # Calculate SE probability
        se_probability = self._calculate_se_probability(behavioral_data, se_analysis)
        
        # Extract kinematic evidence
        kinematic_evidence = self._extract_kinematic_evidence(behavioral_data, se_analysis)
        
        # Identify behavioral indicators
        behavioral_indicators = behavioral_data.get("behavioral_profile", {}).get("dominant_behaviors", [])
        
        # Extract stress markers
        stress_markers = self._identify_se_stress_markers(behavioral_data)
        
        # Extract deception signals
        deception_signals = self._identify_se_deception_signals(behavioral_data)
        
        # Determine final detection
        se_detected = se_probability > self.detection_thresholds["se_confidence"]
        
        # Generate recommendation
        recommendation = self._generate_se_recommendation(
            se_detected, manipulation_type, se_probability, kinematic_evidence
        )
        
        # Generate countermeasures
        countermeasures = self._generate_se_countermeasures(
            manipulation_type, behavioral_indicators, stress_markers
        )
        
        return SEDetectionResult(
            se_detected=se_detected,
            manipulation_type=manipulation_type,
            confidence=se_probability,
            kinematic_evidence=kinematic_evidence,
            behavioral_indicators=behavioral_indicators,
            stress_markers=stress_markers,
            deception_signals=deception_signals,
            recommendation=recommendation,
            countermeasures=countermeasures
        )
    
    def assess_victim_vulnerability(self, video_path: str,
                                  baseline_video: Optional[str] = None) -> SEVictimVulnerability:
        """Assess victim's vulnerability to social engineering"""
        
        if not KINEMATIC_FRAMEWORK_AVAILABLE:
            return self._fallback_vulnerability_assessment()
        
        # Analyze victim behavioral patterns
        behavioral_profile = self.motion_analyzer.analyze_behavioral_patterns(
            video_path, baseline_video
        )
        
        # Extract vulnerability indicators
        vulnerability_factors = self._extract_vulnerability_factors(behavioral_profile)
        
        # Calculate vulnerability score
        vulnerability_score = self._calculate_vulnerability_score(vulnerability_factors)
        
        # Identify susceptibility factors
        susceptibility_factors = self._identify_susceptibility_factors(behavioral_profile)
        
        # Extract behavioral patterns
        behavioral_patterns = self._extract_behavioral_patterns(behavioral_profile)
        
        # Identify stress indicators
        stress_indicators = self._identify_victim_stress_indicators(behavioral_profile)
        
        # Identify confidence markers
        confidence_markers = self._identify_confidence_markers(behavioral_profile)
        
        # Generate training recommendations
        recommended_training = self._generate_training_recommendations(
            vulnerability_score, susceptibility_factors, behavioral_patterns
        )
        
        return SEVictimVulnerability(
            vulnerability_score=vulnerability_score,
            susceptibility_factors=susceptibility_factors,
            behavioral_patterns=behavioral_patterns,
            stress_indicators=stress_indicators,
            confidence_markers=confidence_markers,
            recommended_training=recommended_training
        )
    
    def analyze_se_interaction(self, attacker_video: str, victim_video: str,
                              interaction_context: Optional[Dict] = None) -> Dict[str, Any]:
        """Analyze SE interaction between attacker and victim"""
        
        if not KINEMATIC_FRAMEWORK_AVAILABLE:
            return {"status": "kinematic_framework_unavailable"}
        
        # Analyze attacker behavior
        attacker_analysis = self.detect_se_attempt(attacker_video)
        
        # Analyze victim vulnerability
        victim_analysis = self.assess_victim_vulnerability(victim_video)
        
        # Analyze interaction dynamics
        interaction_dynamics = self._analyze_interaction_dynamics(
            attacker_video, victim_video, interaction_context
        )
        
        # Calculate manipulation effectiveness
        effectiveness_score = self._calculate_manipulation_effectiveness(
            attacker_analysis, victim_analysis, interaction_dynamics
        )
        
        # Generate interaction insights
        insights = self._generate_interaction_insights(
            attacker_analysis, victim_analysis, interaction_dynamics, effectiveness_score
        )
        
        return {
            "attacker_analysis": attacker_analysis,
            "victim_analysis": victim_analysis,
            "interaction_dynamics": interaction_dynamics,
            "manipulation_effectiveness": effectiveness_score,
            "insights": insights,
            "risk_assessment": self._assess_interaction_risk(
                attacker_analysis, victim_analysis, effectiveness_score
            )
        }
    
    def _extract_se_behavioral_data(self, video_path: str) -> Dict[str, Any]:
        """Extract behavioral data relevant to SE detection"""
        
        # Get comprehensive behavioral profile
        behavioral_profile = self.motion_analyzer.analyze_behavioral_patterns(video_path)
        
        # Get deception analysis
        deception_analysis = self.motion_analyzer.detect_deception_indicators(video_path)
        
        # Extract motion data for detailed analysis
        motion_data = self.motion_analyzer._extract_comprehensive_motion_data(video_path)
        
        return {
            "behavioral_profile": behavioral_profile,
            "deception_analysis": deception_analysis,
            "motion_data": motion_data,
            "video_path": video_path
        }
    
    def _analyze_se_patterns(self, behavioral_data: Dict[str, Any]) -> Dict[str, float]:
        """Analyze behavioral data for SE patterns"""
        
        motion_data = behavioral_data.get("motion_data", {})
        features = motion_data.get("motion_features", {})
        behavioral_profile = behavioral_data.get("behavioral_profile", {})
        
        se_scores = {}
        
        # Authority exploitation pattern
        authority_score = 0.0
        if features.get("postural_stability", 0) > 0.8:  # Dominant posture
            authority_score += 0.3
        if behavioral_profile.get("confidence_level", 0) > 0.8:  # High confidence
            authority_score += 0.3
        if features.get("movement_fluidity", 0) > 0.7:  # Controlled movements
            authority_score += 0.2
        if behavioral_profile.get("stress_level", 0) < 0.3:  # Low stress
            authority_score += 0.2
        
        se_scores["authority_exploitation"] = authority_score
        
        # Urgency pressure pattern
        urgency_score = 0.0
        if features.get("fidgeting_rate", 0) > 0.6:  # High activity
            urgency_score += 0.3
        if behavioral_profile.get("stress_level", 0) > 0.7:  # High stress
            urgency_score += 0.3
        if len(motion_data.get("micro_movements", [])) > 5:  # Restless behavior
            urgency_score += 0.2
        temporal_anomalies = motion_data.get("temporal_analysis", {}).get("temporal_anomalies", [])
        if len(temporal_anomalies) > 3:  # Rushed movements
            urgency_score += 0.2
        
        se_scores["urgency_pressure"] = urgency_score
        
        # Emotional manipulation pattern
        emotional_score = 0.0
        deception_prob = behavioral_profile.get("deception_probability", 0)
        authenticity_score = behavioral_profile.get("authenticity_score", 0.5)
        
        if deception_prob > 0.6:  # High deception
            emotional_score += 0.4
        if authenticity_score < 0.4:  # Low authenticity
            emotional_score += 0.3
        if features.get("bilateral_coordination", 0) < 0.5:  # Poor coordination (stress)
            emotional_score += 0.3
        
        se_scores["emotional_manipulation"] = emotional_score
        
        # Trust building pattern
        trust_score = 0.0
        if features.get("movement_fluidity", 0) > 0.8:  # Smooth movements
            trust_score += 0.3
        if behavioral_profile.get("confidence_level", 0) > 0.7:  # Confident
            trust_score += 0.2
        if 0.3 < behavioral_profile.get("stress_level", 0) < 0.6:  # Moderate stress (hidden)
            trust_score += 0.3
        if authenticity_score < 0.6:  # Performed behavior
            trust_score += 0.2
        
        se_scores["trust_building"] = trust_score
        
        return se_scores
    
    def _identify_manipulation_vector(self, behavioral_data: Dict[str, Any],
                                    se_analysis: Dict[str, float]) -> Optional[SEManipulationVector]:
        """Identify the primary manipulation vector"""
        
        if not se_analysis:
            return None
        
        # Find highest scoring pattern
        max_score = max(se_analysis.values())
        
        if max_score < 0.5:  # Minimum threshold for detection
            return None
        
        for pattern, score in se_analysis.items():
            if score == max_score:
                if pattern == "authority_exploitation":
                    return SEManipulationVector.AUTHORITY_EXPLOITATION
                elif pattern == "urgency_pressure":
                    return SEManipulationVector.URGENCY_PRESSURE
                elif pattern == "emotional_manipulation":
                    return SEManipulationVector.EMOTIONAL_MANIPULATION
                elif pattern == "trust_building":
                    return SEManipulationVector.TRUST_BUILDING
        
        return None
    
    def _calculate_se_probability(self, behavioral_data: Dict[str, Any],
                                se_analysis: Dict[str, float]) -> float:
        """Calculate overall SE attempt probability"""
        
        # Base SE probability from pattern analysis
        pattern_score = max(se_analysis.values()) if se_analysis else 0.0
        
        # Factor in deception indicators
        behavioral_profile = behavioral_data.get("behavioral_profile", {})
        deception_prob = behavioral_profile.get("deception_probability", 0.0)
        
        # Factor in stress level (SE attempts often create stress)
        stress_level = behavioral_profile.get("stress_level", 0.0)
        
        # Factor in authenticity (SE involves performance)
        authenticity_score = behavioral_profile.get("authenticity_score", 0.5)
        authenticity_penalty = max(0.0, 0.7 - authenticity_score)
        
        # Combined SE probability
        se_probability = (pattern_score * 0.4 + deception_prob * 0.3 + 
                         stress_level * 0.15 + authenticity_penalty * 0.15)
        
        return min(1.0, se_probability)
    
    def _extract_kinematic_evidence(self, behavioral_data: Dict[str, Any],
                                  se_analysis: Dict[str, float]) -> List[str]:
        """Extract specific kinematic evidence of SE attempt"""
        
        evidence = []
        
        behavioral_profile = behavioral_data.get("behavioral_profile", {})
        motion_data = behavioral_data.get("motion_data", {})
        features = motion_data.get("motion_features", {})
        
        # Check for rehearsed gestures
        naturalness = motion_data.get("temporal_analysis", {}).get("movement_signature", {}).get("naturalness_score", 0.5)
        if naturalness < 0.4:
            evidence.append("Unnatural movement patterns suggesting rehearsed behavior")
        
        # Check for stress leakage
        if behavioral_profile.get("stress_level", 0) > 0.6:
            evidence.append("Elevated stress levels inconsistent with claimed emotional state")
        
        # Check for cognitive overload
        temporal_anomalies = motion_data.get("temporal_analysis", {}).get("temporal_anomalies", [])
        if len(temporal_anomalies) > 3:
            evidence.append("Multiple temporal inconsistencies indicating cognitive load")
        
        # Check for micro-movement patterns
        micro_movements = motion_data.get("micro_movements", [])
        fidgeting_micro = [m for m in micro_movements if m.get("type") == "micro_fidgeting"]
        if len(fidgeting_micro) > 2:
            evidence.append("Excessive micro-fidgeting patterns indicating anxiety/deception")
        
        # Check for postural dominance
        if features.get("postural_stability", 0) > 0.8 and se_analysis.get("authority_exploitation", 0) > 0.6:
            evidence.append("Artificially dominant posture suggesting authority exploitation")
        
        # Check for gesture-speech timing issues
        if behavioral_profile.get("deception_probability", 0) > 0.6:
            evidence.append("Gesture timing inconsistencies suggesting deceptive communication")
        
        return evidence
    
    def _identify_se_stress_markers(self, behavioral_data: Dict[str, Any]) -> List[str]:
        """Identify stress markers specific to SE attempts"""
        
        stress_markers = []
        
        behavioral_profile = behavioral_data.get("behavioral_profile", {})
        motion_data = behavioral_data.get("motion_data", {})
        features = motion_data.get("motion_features", {})
        
        # Hand tremor/fidgeting
        if features.get("left_hand_tremor", 0) > 0.4 or features.get("right_hand_tremor", 0) > 0.4:
            stress_markers.append("Hand tremor indicating nervousness")
        
        # Postural asymmetry
        if features.get("shoulder_asymmetry", 0) > 0.3:
            stress_markers.append("Shoulder tension asymmetry")
        
        # Excessive micro-movements
        micro_movements = motion_data.get("micro_movements", [])
        if len(micro_movements) > 5:
            stress_markers.append("Excessive micro-movements indicating anxiety")
        
        # Movement coordination issues
        if features.get("bilateral_coordination", 0) < 0.5:
            stress_markers.append("Poor bilateral coordination suggesting stress")
        
        return stress_markers
    
    def _identify_se_deception_signals(self, behavioral_data: Dict[str, Any]) -> List[str]:
        """Identify deception signals specific to SE"""
        
        deception_signals = []
        
        deception_analysis = behavioral_data.get("deception_analysis", {})
        behavioral_profile = behavioral_data.get("behavioral_profile", {})
        
        # Deception indicators from analysis
        if deception_analysis.get("deception_detected", False):
            deception_type = deception_analysis.get("deception_type")
            if deception_type:
                deception_signals.append(f"Detected {deception_type.value} pattern")
        
        # Behavioral indicators
        behavioral_indicators = deception_analysis.get("behavioral_indicators", [])
        for indicator in behavioral_indicators:
            if indicator == BehavioralIndicator.STRESS_RESPONSE:
                deception_signals.append("Stress response patterns during interaction")
            elif indicator == BehavioralIndicator.ANXIETY_MARKERS:
                deception_signals.append("Anxiety markers suggesting hidden agenda")
        
        # Cognitive load indicators
        cognitive_load = deception_analysis.get("cognitive_load_score", 0)
        if cognitive_load > 0.6:
            deception_signals.append("High cognitive load suggesting mental effort to deceive")
        
        return deception_signals
    
    def _generate_se_recommendation(self, se_detected: bool, manipulation_type: Optional[SEManipulationVector],
                                  se_probability: float, kinematic_evidence: List[str]) -> str:
        """Generate recommendation based on SE analysis"""
        
        if se_detected:
            if se_probability > 0.9:
                severity = "HIGH CONFIDENCE"
            elif se_probability > 0.7:
                severity = "MODERATE CONFIDENCE"
            else:
                severity = "LOW CONFIDENCE"
            
            if manipulation_type:
                return (f"{severity}: Social engineering attempt detected using {manipulation_type.value}. "
                       f"Evidence includes: {'; '.join(kinematic_evidence[:3])}. Immediate defensive measures recommended.")
            else:
                return (f"{severity}: Social engineering attempt detected. "
                       f"Evidence includes: {'; '.join(kinematic_evidence[:3])}. Further analysis recommended.")
        else:
            if se_probability > 0.5:
                return "Possible social engineering indicators present but inconclusive. Monitor interaction."
            else:
                return "No significant social engineering indicators detected in kinematic analysis."
    
    def _generate_se_countermeasures(self, manipulation_type: Optional[SEManipulationVector],
                                   behavioral_indicators: List[BehavioralIndicator],
                                   stress_markers: List[str]) -> List[str]:
        """Generate specific countermeasures for detected SE attempt"""
        
        countermeasures = []
        
        if manipulation_type == SEManipulationVector.AUTHORITY_EXPLOITATION:
            countermeasures.extend([
                "Verify claimed authority through independent channels",
                "Request formal credentials and documentation",
                "Escalate to supervisor for authority verification",
                "Document all authority claims for later verification"
            ])
        
        elif manipulation_type == SEManipulationVector.URGENCY_PRESSURE:
            countermeasures.extend([
                "Resist artificial time pressure - ask for deadline justification",
                "Request additional time for proper verification",
                "Escalate urgent requests to management",
                "Document pressure tactics being used"
            ])
        
        elif manipulation_type == SEManipulationVector.EMOTIONAL_MANIPULATION:
            countermeasures.extend([
                "Recognize emotional appeals as potential manipulation",
                "Focus on facts rather than emotional content",
                "Take time to process emotional requests separately",
                "Seek third-party perspective on emotional claims"
            ])
        
        elif manipulation_type == SEManipulationVector.TRUST_BUILDING:
            countermeasures.extend([
                "Verify trust-building claims independently",
                "Maintain professional skepticism despite rapport",
                "Document relationship-building attempts",
                "Follow standard verification procedures regardless of rapport"
            ])
        
        # Add general countermeasures based on behavioral indicators
        if BehavioralIndicator.STRESS_RESPONSE in behavioral_indicators:
            countermeasures.append("Monitor for signs of attacker stress indicating deception")
        
        if BehavioralIndicator.ANXIETY_MARKERS in behavioral_indicators:
            countermeasures.append("Note anxiety markers suggesting hidden agenda")
        
        # Add countermeasures based on stress markers
        if len(stress_markers) > 2:
            countermeasures.append("Multiple stress indicators suggest deceptive intent - increase vigilance")
        
        return countermeasures
    
    def _fallback_se_detection(self) -> SEDetectionResult:
        """Fallback SE detection when kinematic framework unavailable"""
        return SEDetectionResult(
            se_detected=False,
            manipulation_type=None,
            confidence=0.0,
            kinematic_evidence=["Kinematic framework unavailable"],
            behavioral_indicators=[],
            stress_markers=[],
            deception_signals=[],
            recommendation="Kinematic analysis unavailable - cannot assess SE probability",
            countermeasures=[]
        )
    
    def _fallback_vulnerability_assessment(self) -> SEVictimVulnerability:
        """Fallback vulnerability assessment when framework unavailable"""
        return SEVictimVulnerability(
            vulnerability_score=0.5,
            susceptibility_factors=["Analysis unavailable"],
            behavioral_patterns=[],
            stress_indicators=[],
            confidence_markers=[],
            recommended_training=["Kinematic analysis unavailable"]
        )
    
    # Additional helper methods for vulnerability assessment and interaction analysis
    def _extract_vulnerability_factors(self, behavioral_profile: Dict[str, Any]) -> Dict[str, float]:
        """Extract factors that indicate vulnerability to SE"""
        
        factors = {}
        
        # High stress makes people more vulnerable
        factors["stress_vulnerability"] = behavioral_profile.get("stress_level", 0.5)
        
        # Low confidence increases vulnerability
        factors["confidence_deficit"] = 1.0 - behavioral_profile.get("confidence_level", 0.5)
        
        # Anxiety markers increase vulnerability
        anxiety_indicators = [b for b in behavioral_profile.get("dominant_behaviors", []) 
                            if b == BehavioralIndicator.ANXIETY_MARKERS]
        factors["anxiety_vulnerability"] = len(anxiety_indicators) / 3.0  # Normalize
        
        return factors
    
    def _calculate_vulnerability_score(self, vulnerability_factors: Dict[str, float]) -> float:
        """Calculate overall vulnerability score"""
        
        if not vulnerability_factors:
            return 0.5
        
        # Weighted combination of vulnerability factors
        score = (vulnerability_factors.get("stress_vulnerability", 0) * 0.4 +
                vulnerability_factors.get("confidence_deficit", 0) * 0.4 +
                vulnerability_factors.get("anxiety_vulnerability", 0) * 0.2)
        
        return min(1.0, score)
    
    def _identify_susceptibility_factors(self, behavioral_profile: Dict[str, Any]) -> List[str]:
        """Identify specific factors that increase SE susceptibility"""
        
        factors = []
        
        if behavioral_profile.get("stress_level", 0) > 0.6:
            factors.append("High stress levels increase susceptibility to pressure tactics")
        
        if behavioral_profile.get("confidence_level", 0) < 0.4:
            factors.append("Low confidence increases vulnerability to authority exploitation")
        
        anxiety_behaviors = [b for b in behavioral_profile.get("dominant_behaviors", []) 
                           if b == BehavioralIndicator.ANXIETY_MARKERS]
        if anxiety_behaviors:
            factors.append("Anxiety markers suggest vulnerability to emotional manipulation")
        
        return factors

def example_kinematic_se_analysis():
    """Example usage of kinematic-enhanced SE detection"""
    
    se_analyzer = KinematicSocialEngineering()
    
    # Detect SE attempt
    se_result = se_analyzer.detect_se_attempt("suspected_se_video.mp4")
    
    print("SE Detection Results:")
    print(f"  SE Detected: {se_result.se_detected}")
    print(f"  Manipulation Type: {se_result.manipulation_type.value if se_result.manipulation_type else 'None'}")
    print(f"  Confidence: {se_result.confidence:.3f}")
    print(f"  Evidence: {se_result.kinematic_evidence[:2]}")
    print(f"  Countermeasures: {se_result.countermeasures[:2]}")
    
    # Assess victim vulnerability
    vulnerability = se_analyzer.assess_victim_vulnerability("victim_video.mp4")
    
    print(f"\nVictim Vulnerability:")
    print(f"  Vulnerability Score: {vulnerability.vulnerability_score:.3f}")
    print(f"  Susceptibility Factors: {vulnerability.susceptibility_factors[:2]}")
    print(f"  Recommended Training: {vulnerability.recommended_training[:2]}")

if __name__ == "__main__":
    example_kinematic_se_analysis()