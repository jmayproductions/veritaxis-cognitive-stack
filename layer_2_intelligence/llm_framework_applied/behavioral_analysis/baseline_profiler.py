"""
Baseline Profiler
=================

Establishes behavioral baselines for accurate deception detection.
Captures subject's normal behavior for comparison during interviews.

Critical for avoiding false positives - someone's natural nervousness
shouldn't be mistaken for deception.

Author: Veritaxis Framework
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
import numpy as np
from uuid import uuid4

from .body_language_analyzer import BodyLanguageCue, BehaviorCategory, EmotionalState
from .voice_stress_analyzer import BaselineVoiceProfile


@dataclass
class BehavioralFingerprint:
    """Unique behavioral signature of a subject"""
    subject_id: str = ""
    fingerprint_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    
    # Body language patterns
    typical_postures: List[str] = field(default_factory=list)
    common_gestures: List[str] = field(default_factory=list)
    baseline_stress_behaviors: List[str] = field(default_factory=list)
    
    # Behavioral frequencies (how often each behavior occurs normally)
    behavior_frequencies: Dict[str, float] = field(default_factory=dict)  # behavior -> 0-1
    
    # Emotional baseline
    dominant_emotional_state: EmotionalState = EmotionalState.COMFORTABLE
    emotional_variability: float = 0.0  # How much emotions fluctuate
    
    # Physical characteristics
    natural_fidgeting_rate: float = 0.0  # Fidgets per minute
    natural_self_touch_rate: float = 0.0  # Self-touching per minute
    natural_gesture_rate: float = 0.0  # Gestures per minute
    
    # Spatial behavior
    preferred_personal_space: float = 0.0  # Meters
    comfort_with_eye_contact: float = 0.5  # 0-1
    
    # Individual quirks
    unique_behaviors: List[str] = field(default_factory=list)  # Idiosyncratic behaviors
    nervous_tells: List[str] = field(default_factory=list)  # Known stress indicators
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BaselineProfile:
    """Complete baseline profile for a subject"""
    subject_id: str = ""
    profile_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    
    # Sub-profiles
    body_baseline: Optional[BehavioralFingerprint] = None
    voice_baseline: Optional[BaselineVoiceProfile] = None
    
    # Baseline sessions
    calibration_sessions: int = 0  # How many sessions used for baseline
    total_baseline_minutes: float = 0.0
    
    # Reliability metrics
    baseline_quality: float = 0.0  # 0-1, how good is this baseline
    consistency_score: float = 0.0  # How consistent are behaviors
    
    # Contextual baselines (behavior differs by context)
    casual_conversation_baseline: Optional[Dict] = None
    formal_interview_baseline: Optional[Dict] = None
    high_stakes_baseline: Optional[Dict] = None
    
    # Demographic context
    age: Optional[int] = None
    gender: str = ""
    occupation: str = ""
    cultural_background: str = ""
    neurodiversity: List[str] = field(default_factory=list)  # Autism, ADHD, etc.
    
    # Medical considerations
    medications: List[str] = field(default_factory=list)
    conditions: List[str] = field(default_factory=list)  # Anxiety, tremor, etc.
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaselineProfiler:
    """
    Creates and manages behavioral baselines for accurate deviation detection
    """
    
    def __init__(self):
        self.min_baseline_duration = 10.0  # Minutes
        self.ideal_baseline_duration = 20.0  # Minutes
        
    def create_baseline_from_session(
        self,
        video_frames: List[Dict],
        audio_segments: List[np.ndarray],
        transcripts: List[str],
        subject_id: str,
        session_type: str = "casual"
    ) -> BaselineProfile:
        """
        Create baseline profile from calibration session
        
        Args:
            video_frames: Video frames from non-threatening conversation
            audio_segments: Audio from conversation
            transcripts: Text transcripts
            subject_id: Subject identifier
            session_type: Type of session (casual, formal, high_stakes)
            
        Returns:
            Baseline profile
        """
        profile = BaselineProfile(subject_id=subject_id)
        
        # Create behavioral fingerprint
        profile.body_baseline = self._create_behavioral_fingerprint(
            video_frames, subject_id
        )
        
        # Create voice baseline
        from .voice_stress_analyzer import VoiceStressAnalyzer
        voice_analyzer = VoiceStressAnalyzer()
        profile.voice_baseline = voice_analyzer.establish_baseline(
            audio_segments, transcripts, subject_id
        )
        
        # Calculate baseline quality
        profile.baseline_quality = self._assess_baseline_quality(
            len(video_frames), len(audio_segments), len(transcripts)
        )
        
        # Store contextual baseline
        if session_type == "casual":
            profile.casual_conversation_baseline = self._summarize_session(
                video_frames, audio_segments
            )
        elif session_type == "formal":
            profile.formal_interview_baseline = self._summarize_session(
                video_frames, audio_segments
            )
        
        profile.calibration_sessions = 1
        profile.total_baseline_minutes = len(video_frames) / 30 / 60  # Assume 30 fps
        
        return profile
    
    def _create_behavioral_fingerprint(
        self,
        video_frames: List[Dict],
        subject_id: str
    ) -> BehavioralFingerprint:
        """Extract behavioral fingerprint from video"""
        from .body_language_analyzer import BodyLanguageAnalyzer
        
        fingerprint = BehavioralFingerprint(subject_id=subject_id)
        
        # Analyze all frames
        analyzer = BodyLanguageAnalyzer()
        all_cues = []
        
        for frame in video_frames:
            cues = analyzer.analyze_frame(frame)
            all_cues.extend(cues)
        
        # Calculate behavior frequencies
        behavior_counts = {}
        for cue in all_cues:
            behavior = cue.specific_behavior
            behavior_counts[behavior] = behavior_counts.get(behavior, 0) + 1
        
        total_cues = len(all_cues)
        for behavior, count in behavior_counts.items():
            fingerprint.behavior_frequencies[behavior] = count / total_cues if total_cues > 0 else 0
        
        # Identify common gestures (>10% frequency)
        fingerprint.common_gestures = [
            behavior for behavior, freq in fingerprint.behavior_frequencies.items()
            if freq > 0.1 and 'hand' in behavior.lower()
        ]
        
        # Identify typical postures
        fingerprint.typical_postures = [
            behavior for behavior, freq in fingerprint.behavior_frequencies.items()
            if freq > 0.15 and any(x in behavior.lower() for x in ['arm', 'leg', 'stance'])
        ]
        
        # Calculate dominant emotional state
        emotion_counts = {}
        for cue in all_cues:
            for emotion in cue.emotional_state:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        if emotion_counts:
            fingerprint.dominant_emotional_state = max(emotion_counts, key=emotion_counts.get)
        
        # Calculate emotional variability
        unique_emotions = len(set([e for cue in all_cues for e in cue.emotional_state]))
        fingerprint.emotional_variability = unique_emotions / 10.0  # Normalize to 0-1
        
        # Calculate gesture rates
        duration_minutes = len(video_frames) / 30 / 60  # Assume 30 fps
        if duration_minutes > 0:
            fidget_behaviors = [c for c in all_cues if 'finger' in c.specific_behavior.lower() 
                               or 'touch' in c.specific_behavior.lower()]
            fingerprint.natural_fidgeting_rate = len(fidget_behaviors) / duration_minutes
            
            self_touch = [c for c in all_cues if c.category == BehaviorCategory.SELF_TOUCHING]
            fingerprint.natural_self_touch_rate = len(self_touch) / duration_minutes
            
            gestures = [c for c in all_cues if c.category == BehaviorCategory.HAND_GESTURES]
            fingerprint.natural_gesture_rate = len(gestures) / duration_minutes
        
        # Identify unique behaviors (very low frequency but consistent)
        fingerprint.unique_behaviors = [
            behavior for behavior, freq in fingerprint.behavior_frequencies.items()
            if 0.02 < freq < 0.08  # 2-8% frequency = idiosyncratic
        ]
        
        return fingerprint
    
    def _assess_baseline_quality(
        self,
        num_video_frames: int,
        num_audio_segments: int,
        num_transcripts: int
    ) -> float:
        """Assess quality of baseline data"""
        quality = 0.0
        
        # Duration quality
        duration_minutes = num_video_frames / 30 / 60  # Assume 30 fps
        if duration_minutes >= self.ideal_baseline_duration:
            quality += 0.4
        elif duration_minutes >= self.min_baseline_duration:
            quality += 0.2 * (duration_minutes / self.ideal_baseline_duration)
        
        # Data completeness
        if num_video_frames > 0:
            quality += 0.3
        if num_audio_segments > 0:
            quality += 0.2
        if num_transcripts > 0:
            quality += 0.1
        
        return min(1.0, quality)
    
    def _summarize_session(
        self,
        video_frames: List[Dict],
        audio_segments: List[np.ndarray]
    ) -> Dict:
        """Create summary of baseline session"""
        return {
            'num_frames': len(video_frames),
            'num_audio_segments': len(audio_segments),
            'duration_seconds': len(video_frames) / 30 if video_frames else 0,
            'timestamp': datetime.now().isoformat()
        }
    
    def update_baseline(
        self,
        profile: BaselineProfile,
        new_video_frames: List[Dict],
        new_audio_segments: List[np.ndarray],
        new_transcripts: List[str]
    ) -> BaselineProfile:
        """Update existing baseline with new data"""
        # Create new fingerprint from new data
        new_fingerprint = self._create_behavioral_fingerprint(
            new_video_frames, profile.subject_id
        )
        
        # Merge with existing baseline (weighted average)
        if profile.body_baseline:
            # Combine behavior frequencies
            all_behaviors = set(
                list(profile.body_baseline.behavior_frequencies.keys()) +
                list(new_fingerprint.behavior_frequencies.keys())
            )
            
            weight_old = profile.calibration_sessions
            weight_new = 1
            total_weight = weight_old + weight_new
            
            merged_frequencies = {}
            for behavior in all_behaviors:
                old_freq = profile.body_baseline.behavior_frequencies.get(behavior, 0)
                new_freq = new_fingerprint.behavior_frequencies.get(behavior, 0)
                merged_frequencies[behavior] = (
                    (old_freq * weight_old + new_freq * weight_new) / total_weight
                )
            
            profile.body_baseline.behavior_frequencies = merged_frequencies
        else:
            profile.body_baseline = new_fingerprint
        
        # Update voice baseline
        if new_audio_segments and new_transcripts:
            from .voice_stress_analyzer import VoiceStressAnalyzer
            voice_analyzer = VoiceStressAnalyzer()
            new_voice_baseline = voice_analyzer.establish_baseline(
                new_audio_segments, new_transcripts, profile.subject_id
            )
            
            if profile.voice_baseline:
                # Merge voice baselines
                profile.voice_baseline = self._merge_voice_baselines(
                    profile.voice_baseline, new_voice_baseline, profile.calibration_sessions
                )
            else:
                profile.voice_baseline = new_voice_baseline
        
        # Update metadata
        profile.calibration_sessions += 1
        profile.total_baseline_minutes += len(new_video_frames) / 30 / 60
        profile.last_updated = datetime.now()
        
        # Recalculate quality
        profile.baseline_quality = min(1.0, profile.baseline_quality + 0.1)
        
        return profile
    
    def _merge_voice_baselines(
        self,
        old_baseline: BaselineVoiceProfile,
        new_baseline: BaselineVoiceProfile,
        old_weight: int
    ) -> BaselineVoiceProfile:
        """Merge two voice baselines with weighting"""
        merged = BaselineVoiceProfile(subject_id=old_baseline.subject_id)
        
        total_weight = old_weight + 1
        
        merged.baseline_pitch_hz = (
            (old_baseline.baseline_pitch_hz * old_weight + new_baseline.baseline_pitch_hz) / 
            total_weight
        )
        merged.baseline_pitch_std = (
            (old_baseline.baseline_pitch_std * old_weight + new_baseline.baseline_pitch_std) / 
            total_weight
        )
        merged.baseline_speech_rate = (
            (old_baseline.baseline_speech_rate * old_weight + new_baseline.baseline_speech_rate) / 
            total_weight
        )
        merged.baseline_intensity = (
            (old_baseline.baseline_intensity * old_weight + new_baseline.baseline_intensity) / 
            total_weight
        )
        
        return merged
    
    def compare_to_baseline(
        self,
        current_behaviors: List[BodyLanguageCue],
        baseline: BaselineProfile
    ) -> Dict[str, Any]:
        """Compare current behaviors to baseline"""
        if not baseline.body_baseline:
            return {'deviation_score': 0.0, 'deviations': []}
        
        deviations = []
        
        # Check each behavior against baseline frequency
        behavior_counts = {}
        for cue in current_behaviors:
            behavior = cue.specific_behavior
            behavior_counts[behavior] = behavior_counts.get(behavior, 0) + 1
        
        total_cues = len(current_behaviors)
        
        for behavior, count in behavior_counts.items():
            current_freq = count / total_cues if total_cues > 0 else 0
            baseline_freq = baseline.body_baseline.behavior_frequencies.get(behavior, 0)
            
            deviation = abs(current_freq - baseline_freq)
            
            if deviation > 0.15:  # Significant deviation (>15%)
                deviations.append({
                    'behavior': behavior,
                    'baseline_frequency': baseline_freq,
                    'current_frequency': current_freq,
                    'deviation_magnitude': deviation,
                    'deviation_direction': 'increase' if current_freq > baseline_freq else 'decrease'
                })
        
        # Calculate overall deviation score
        deviation_score = np.mean([d['deviation_magnitude'] for d in deviations]) if deviations else 0.0
        
        return {
            'deviation_score': deviation_score,
            'deviations': sorted(deviations, key=lambda x: x['deviation_magnitude'], reverse=True),
            'num_significant_deviations': len(deviations)
        }


class DeviationDetector:
    """Detects deviations from baseline behavior"""
    
    def __init__(self, sensitivity: float = 0.7):
        """
        Args:
            sensitivity: Detection sensitivity (0-1), higher = more sensitive
        """
        self.sensitivity = sensitivity
        self.deviation_threshold = 1.0 - sensitivity  # Lower threshold = more sensitive
    
    def detect_deviations(
        self,
        current_cues: List[BodyLanguageCue],
        baseline: BaselineProfile
    ) -> List[Dict]:
        """Detect significant deviations from baseline"""
        if not baseline or not baseline.body_baseline:
            return []
        
        deviations = []
        
        # Behavioral frequency deviations
        behavior_counts = {}
        for cue in current_cues:
            behavior_counts[cue.specific_behavior] = behavior_counts.get(cue.specific_behavior, 0) + 1
        
        for behavior, count in behavior_counts.items():
            baseline_freq = baseline.body_baseline.behavior_frequencies.get(behavior, 0)
            current_freq = count / len(current_cues) if current_cues else 0
            
            deviation_magnitude = abs(current_freq - baseline_freq)
            
            if deviation_magnitude > self.deviation_threshold * 0.2:  # Adjusted threshold
                deviations.append({
                    'type': 'frequency_deviation',
                    'behavior': behavior,
                    'magnitude': deviation_magnitude,
                    'confidence': min(1.0, deviation_magnitude / 0.5)
                })
        
        # New behaviors (not in baseline)
        new_behaviors = [
            behavior for behavior in behavior_counts.keys()
            if behavior not in baseline.body_baseline.behavior_frequencies
        ]
        
        for behavior in new_behaviors:
            deviations.append({
                'type': 'new_behavior',
                'behavior': behavior,
                'magnitude': 0.8,  # High magnitude for completely new behaviors
                'confidence': 0.9
            })
        
        return sorted(deviations, key=lambda x: x['magnitude'], reverse=True)
