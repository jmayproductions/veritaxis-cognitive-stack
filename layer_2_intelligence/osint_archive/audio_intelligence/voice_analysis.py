"""
Voice Analysis Module

Provides voice biometric analysis and speaker verification:
- Speaker identification and verification
- Emotion detection from voice
- Stress analysis (deception indicators)
- Voice authenticity assessment
- Speaker profiling

Based on Trummer 2025 audio analysis techniques
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Tuple


class VoiceEmotion(Enum):
    """Detected emotions in voice"""
    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    FEARFUL = "fearful"
    SURPRISED = "surprised"
    DISGUSTED = "disgusted"
    CONFIDENT = "confident"
    ANXIOUS = "anxious"
    DEFENSIVE = "defensive"
    EVASIVE = "evasive"


class StressLevel(Enum):
    """Voice stress levels"""
    VERY_LOW = "very_low"      # 0-20%
    LOW = "low"                # 20-40%
    MODERATE = "moderate"      # 40-60%
    HIGH = "high"              # 60-80%
    VERY_HIGH = "very_high"    # 80-100%
    EXTREME = "extreme"        # Deception likely


@dataclass
class EmotionDetection:
    """Emotion analysis result"""
    timestamp: float  # Seconds into audio
    duration: float   # Duration of emotion
    emotion: VoiceEmotion
    confidence: Decimal
    intensity: Decimal  # 0-100
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp,
            "duration": self.duration,
            "emotion": self.emotion.value,
            "confidence": float(self.confidence),
            "intensity": float(self.intensity),
        }


@dataclass
class StressAnalysis:
    """Voice stress analysis"""
    timestamp: float
    duration: float
    stress_level: StressLevel
    stress_score: Decimal  # 0-100
    deception_likelihood: Decimal  # 0-100
    vocal_tremor_detected: bool
    pitch_variation: Decimal
    speech_rate_change: Decimal
    
    @property
    def is_high_stress(self) -> bool:
        return self.stress_level in [StressLevel.HIGH, StressLevel.VERY_HIGH, StressLevel.EXTREME]
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp,
            "duration": self.duration,
            "stress_level": self.stress_level.value,
            "stress_score": float(self.stress_score),
            "deception_likelihood": float(self.deception_likelihood),
            "vocal_tremor_detected": self.vocal_tremor_detected,
            "pitch_variation": float(self.pitch_variation),
            "speech_rate_change": float(self.speech_rate_change),
            "is_high_stress": self.is_high_stress,
        }


@dataclass
class VoiceProfile:
    """Speaker voice profile/biometrics"""
    speaker_id: str
    voice_samples: List[str]  # File paths
    
    # Vocal characteristics
    fundamental_frequency_hz: Decimal  # Pitch
    frequency_range: Tuple[Decimal, Decimal]  # (min, max)
    speech_rate_wpm: Decimal
    vocal_timbre: str  # Description
    
    # Biometric features
    voice_fingerprint: str  # Unique identifier
    confidence: Decimal
    
    # Demographic inference
    estimated_age_range: Optional[Tuple[int, int]] = None
    estimated_gender: Optional[str] = None
    accent_detected: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "speaker_id": self.speaker_id,
            "sample_count": len(self.voice_samples),
            "fundamental_frequency": float(self.fundamental_frequency_hz),
            "frequency_range": [float(self.frequency_range[0]), float(self.frequency_range[1])],
            "speech_rate_wpm": float(self.speech_rate_wpm),
            "vocal_timbre": self.vocal_timbre,
            "voice_fingerprint": self.voice_fingerprint,
            "confidence": float(self.confidence),
            "estimated_age_range": self.estimated_age_range,
            "estimated_gender": self.estimated_gender,
            "accent_detected": self.accent_detected,
        }


@dataclass
class SpeakerVerification:
    """Speaker identity verification result"""
    claimed_speaker: str
    test_audio: str
    reference_audio: str
    
    is_match: bool
    match_confidence: Decimal
    similarity_score: Decimal  # 0-100
    
    # Verification details
    voice_distance: Decimal  # Lower = more similar
    pitch_match: Decimal
    timbre_match: Decimal
    cadence_match: Decimal
    
    # Deepfake/synthesis detection
    synthesis_likelihood: Decimal
    deepfake_detected: bool
    
    def to_dict(self) -> Dict:
        return {
            "claimed_speaker": self.claimed_speaker,
            "test_audio": self.test_audio,
            "reference_audio": self.reference_audio,
            "is_match": self.is_match,
            "match_confidence": float(self.match_confidence),
            "similarity_score": float(self.similarity_score),
            "voice_distance": float(self.voice_distance),
            "pitch_match": float(self.pitch_match),
            "timbre_match": float(self.timbre_match),
            "cadence_match": float(self.cadence_match),
            "synthesis_likelihood": float(self.synthesis_likelihood),
            "deepfake_detected": self.deepfake_detected,
        }


@dataclass
class AuthenticityAssessment:
    """Voice authenticity assessment"""
    audio_file: str
    analysis_date: datetime
    
    # Authenticity verdict
    is_authentic_human: bool
    authenticity_confidence: Decimal
    
    # Synthesis detection
    ai_synthesis_detected: bool
    synthesis_score: Decimal
    
    # Deepfake detection
    deepfake_detected: bool
    deepfake_confidence: Decimal
    
    # Manipulation detection
    voice_morphing_detected: bool
    pitch_shifting_detected: bool
    
    # Optional fields with defaults
    synthesis_method: Optional[str] = None
    findings: List[str] = field(default_factory=list)
    red_flags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "audio_file": self.audio_file,
            "analysis_date": self.analysis_date.isoformat(),
            "is_authentic_human": self.is_authentic_human,
            "authenticity_confidence": float(self.authenticity_confidence),
            "ai_synthesis_detected": self.ai_synthesis_detected,
            "synthesis_score": float(self.synthesis_score),
            "synthesis_method": self.synthesis_method,
            "deepfake_detected": self.deepfake_detected,
            "deepfake_confidence": float(self.deepfake_confidence),
            "voice_morphing_detected": self.voice_morphing_detected,
            "pitch_shifting_detected": self.pitch_shifting_detected,
            "findings": self.findings,
            "red_flags": self.red_flags,
        }


class VoiceAnalyzer:
    """
    Voice biometric analysis and speaker verification
    
    Capabilities:
    - Speaker identification and verification
    - Emotion detection from voice patterns
    - Stress/deception detection
    - Deepfake voice detection
    - Voice profiling and demographics
    
    Use Cases:
    - Verify leaked audio authenticity
    - Detect stress in political speeches (Bilderberg testimony)
    - Identify speakers in recordings
    - Detect AI-generated voices
    - Voice-based OSINT investigations
    """
    
    def __init__(self):
        """Initialize voice analyzer"""
        self.voice_profiles: Dict[str, VoiceProfile] = {}
    
    def analyze_emotion(
        self,
        audio_file: str,
        segment_duration: float = 5.0,
    ) -> List[EmotionDetection]:
        """
        Detect emotions throughout audio
        
        Args:
            audio_file: Path to audio file
            segment_duration: Analysis window in seconds
        
        Returns:
            List of emotion detections
        """
        # Production: Use emotion recognition models (e.g., librosa + ML)
        
        return self._demo_emotion_analysis(audio_file)
    
    def analyze_stress(
        self,
        audio_file: str,
        segment_duration: float = 5.0,
    ) -> List[StressAnalysis]:
        """
        Analyze voice stress levels (deception detection)
        
        Args:
            audio_file: Path to audio file
            segment_duration: Analysis window in seconds
        
        Returns:
            List of stress analyses
        """
        # Production: Analyze pitch variation, vocal tremor, speech rate
        
        return self._demo_stress_analysis(audio_file)
    
    def create_voice_profile(
        self,
        speaker_id: str,
        audio_samples: List[str],
    ) -> VoiceProfile:
        """
        Create voice profile from audio samples
        
        Args:
            speaker_id: Speaker identifier
            audio_samples: List of audio file paths
        
        Returns:
            VoiceProfile with biometric data
        """
        # Production: Extract MFCC, spectral features, prosody
        
        profile = self._demo_voice_profile(speaker_id, audio_samples)
        self.voice_profiles[speaker_id] = profile
        return profile
    
    def verify_speaker(
        self,
        claimed_speaker: str,
        test_audio: str,
        reference_audio: Optional[str] = None,
    ) -> SpeakerVerification:
        """
        Verify if test audio matches claimed speaker
        
        Args:
            claimed_speaker: Claimed speaker identity
            test_audio: Audio to verify
            reference_audio: Reference audio (or use profile)
        
        Returns:
            SpeakerVerification result
        """
        # Production: Compare voice fingerprints
        
        return self._demo_speaker_verification(claimed_speaker, test_audio, reference_audio)
    
    def detect_deepfake(self, audio_file: str) -> AuthenticityAssessment:
        """
        Detect AI-generated/deepfake voices
        
        Args:
            audio_file: Path to audio file
        
        Returns:
            AuthenticityAssessment with deepfake detection
        """
        # Production: Analyze for synthesis artifacts, unnatural prosody
        
        return self._demo_deepfake_detection(audio_file)
    
    def compare_voices(
        self,
        audio1: str,
        audio2: str,
    ) -> Dict:
        """
        Compare similarity between two voice samples
        
        Args:
            audio1: First audio file
            audio2: Second audio file
        
        Returns:
            Similarity analysis
        """
        # Production: Calculate voice distance metrics
        
        similarity_score = Decimal("72.5")
        
        return {
            "audio1": audio1,
            "audio2": audio2,
            "similarity_score": float(similarity_score),
            "likely_same_speaker": similarity_score > Decimal("70"),
            "confidence": 0.80,
        }
    
    def profile_speaker_demographics(
        self,
        audio_file: str,
    ) -> Dict:
        """
        Infer speaker demographics from voice
        
        Args:
            audio_file: Path to audio file
        
        Returns:
            Demographic estimates
        """
        # Production: ML models for age/gender classification
        
        return {
            "audio_file": audio_file,
            "estimated_age_range": (45, 60),
            "estimated_gender": "male",
            "confidence": 0.78,
            "accent_detected": "American English (Northeast)",
            "accent_confidence": 0.65,
        }
    
    def _demo_emotion_analysis(self, audio_file: str) -> List[EmotionDetection]:
        """Demo: Sample emotion detection"""
        
        # Simulate emotion changes during Bilderberg question (from speech_transcription demo)
        return [
            EmotionDetection(
                timestamp=0.0,
                duration=15.0,
                emotion=VoiceEmotion.NEUTRAL,
                confidence=Decimal("0.92"),
                intensity=Decimal("30"),
            ),
            EmotionDetection(
                timestamp=16.0,
                duration=19.0,
                emotion=VoiceEmotion.CONFIDENT,
                confidence=Decimal("0.88"),
                intensity=Decimal("65"),
            ),
            EmotionDetection(
                timestamp=51.0,
                duration=24.0,
                emotion=VoiceEmotion.DEFENSIVE,
                confidence=Decimal("0.85"),
                intensity=Decimal("72"),
            ),
            EmotionDetection(
                timestamp=91.0,
                duration=19.0,
                emotion=VoiceEmotion.EVASIVE,
                confidence=Decimal("0.91"),
                intensity=Decimal("85"),  # High evasiveness on Bilderberg question!
            ),
        ]
    
    def _demo_stress_analysis(self, audio_file: str) -> List[StressAnalysis]:
        """Demo: Sample stress analysis"""
        
        # Simulate stress spike when Bilderberg mentioned
        return [
            StressAnalysis(
                timestamp=0.0,
                duration=35.0,
                stress_level=StressLevel.LOW,
                stress_score=Decimal("25"),
                deception_likelihood=Decimal("15"),
                vocal_tremor_detected=False,
                pitch_variation=Decimal("12.5"),
                speech_rate_change=Decimal("0"),
            ),
            StressAnalysis(
                timestamp=36.0,
                duration=14.0,
                stress_level=StressLevel.MODERATE,
                stress_score=Decimal("45"),
                deception_likelihood=Decimal("30"),
                vocal_tremor_detected=False,
                pitch_variation=Decimal("18.2"),
                speech_rate_change=Decimal("8.5"),
            ),
            StressAnalysis(
                timestamp=51.0,
                duration=39.0,
                stress_level=StressLevel.HIGH,
                stress_score=Decimal("72"),
                deception_likelihood=Decimal("58"),
                vocal_tremor_detected=True,
                pitch_variation=Decimal("28.5"),
                speech_rate_change=Decimal("15.2"),
            ),
            StressAnalysis(
                timestamp=91.0,
                duration=19.0,
                stress_level=StressLevel.VERY_HIGH,
                stress_score=Decimal("88"),
                deception_likelihood=Decimal("76"),  # VERY HIGH when discussing Bilderberg!
                vocal_tremor_detected=True,
                pitch_variation=Decimal("35.8"),
                speech_rate_change=Decimal("22.3"),
            ),
        ]
    
    def _demo_voice_profile(self, speaker_id: str, audio_samples: List[str]) -> VoiceProfile:
        """Demo: Sample voice profile"""
        
        return VoiceProfile(
            speaker_id=speaker_id,
            voice_samples=audio_samples,
            fundamental_frequency_hz=Decimal("125.5"),
            frequency_range=(Decimal("80"), Decimal("250")),
            speech_rate_wpm=Decimal("145"),
            vocal_timbre="Deep, authoritative male voice",
            voice_fingerprint="VP-FED-CHAIR-2025-A7B3C9",
            confidence=Decimal("0.92"),
            estimated_age_range=(50, 65),
            estimated_gender="male",
            accent_detected="American English (East Coast)",
        )
    
    def _demo_speaker_verification(
        self,
        claimed_speaker: str,
        test_audio: str,
        reference_audio: Optional[str],
    ) -> SpeakerVerification:
        """Demo: Sample speaker verification"""
        
        return SpeakerVerification(
            claimed_speaker=claimed_speaker,
            test_audio=test_audio,
            reference_audio=reference_audio or "reference_db.wav",
            is_match=True,
            match_confidence=Decimal("0.89"),
            similarity_score=Decimal("84.2"),
            voice_distance=Decimal("0.158"),
            pitch_match=Decimal("91.5"),
            timbre_match=Decimal("85.3"),
            cadence_match=Decimal("76.8"),
            synthesis_likelihood=Decimal("8.2"),
            deepfake_detected=False,
        )
    
    def _demo_deepfake_detection(self, audio_file: str) -> AuthenticityAssessment:
        """Demo: Sample deepfake detection"""
        
        return AuthenticityAssessment(
            audio_file=audio_file,
            analysis_date=datetime.now(),
            is_authentic_human=True,
            authenticity_confidence=Decimal("0.91"),
            ai_synthesis_detected=False,
            synthesis_score=Decimal("12.5"),
            synthesis_method=None,
            deepfake_detected=False,
            deepfake_confidence=Decimal("0.08"),
            voice_morphing_detected=False,
            pitch_shifting_detected=False,
            findings=[
                "Natural vocal cord vibration patterns",
                "Consistent breath sounds",
                "Normal speech prosody",
                "No synthesis artifacts detected",
            ],
            red_flags=[],
        )


# Standalone demonstration
if __name__ == "__main__":
    print("="*80)
    print("VOICE ANALYSIS DEMONSTRATION")
    print("="*80)
    
    analyzer = VoiceAnalyzer()
    
    # Emotion analysis
    print("\n" + "="*80)
    print("EMOTION DETECTION")
    print("="*80)
    emotions = analyzer.analyze_emotion("fed_press_conference_2025.mp3")
    for emotion in emotions:
        print(f"\n[{emotion.timestamp:.1f}s - {emotion.timestamp + emotion.duration:.1f}s]")
        print(f"  Emotion: {emotion.emotion.value}")
        print(f"  Intensity: {emotion.intensity:.1f}%")
        print(f"  Confidence: {emotion.confidence:.1%}")
    
    # Stress analysis
    print("\n" + "="*80)
    print("STRESS ANALYSIS (Deception Detection)")
    print("="*80)
    stress_results = analyzer.analyze_stress("fed_press_conference_2025.mp3")
    for stress in stress_results:
        print(f"\n[{stress.timestamp:.1f}s - {stress.timestamp + stress.duration:.1f}s]")
        print(f"  Stress Level: {stress.stress_level.value}")
        print(f"  Stress Score: {stress.stress_score:.1f}%")
        print(f"  Deception Likelihood: {stress.deception_likelihood:.1f}%")
        print(f"  Vocal Tremor: {'YES' if stress.vocal_tremor_detected else 'NO'}")
        if stress.is_high_stress:
            print(f"  *** HIGH STRESS DETECTED ***")
    
    # Voice profiling
    print("\n" + "="*80)
    print("VOICE PROFILING")
    print("="*80)
    profile = analyzer.create_voice_profile(
        "FED_CHAIR_2025",
        ["fed_speech_1.mp3", "fed_speech_2.mp3"]
    )
    print(f"Speaker ID: {profile.speaker_id}")
    print(f"Pitch: {profile.fundamental_frequency_hz} Hz")
    print(f"Speech Rate: {profile.speech_rate_wpm} WPM")
    print(f"Timbre: {profile.vocal_timbre}")
    print(f"Age Estimate: {profile.estimated_age_range}")
    print(f"Accent: {profile.accent_detected}")
    
    # Speaker verification
    print("\n" + "="*80)
    print("SPEAKER VERIFICATION")
    print("="*80)
    verification = analyzer.verify_speaker(
        "Federal Reserve Chairman",
        "test_audio.mp3",
        "reference_audio.mp3"
    )
    print(f"Claimed Speaker: {verification.claimed_speaker}")
    print(f"Is Match: {verification.is_match}")
    print(f"Match Confidence: {verification.match_confidence:.1%}")
    print(f"Similarity Score: {verification.similarity_score:.1f}%")
    print(f"Deepfake Detected: {verification.deepfake_detected}")
    
    # Deepfake detection
    print("\n" + "="*80)
    print("DEEPFAKE DETECTION")
    print("="*80)
    authenticity = analyzer.detect_deepfake("suspicious_audio.mp3")
    print(f"Authentic Human Voice: {authenticity.is_authentic_human}")
    print(f"Authenticity Confidence: {authenticity.authenticity_confidence:.1%}")
    print(f"AI Synthesis Detected: {authenticity.ai_synthesis_detected}")
    print(f"Deepfake Detected: {authenticity.deepfake_detected}")
    print("\nFindings:")
    for finding in authenticity.findings:
        print(f"  - {finding}")
    
    # OSINT findings
    print("\n" + "="*80)
    print("OSINT FINDINGS")
    print("="*80)
    print("Stress spike detected when 'Bilderberg' mentioned:")
    print("  - Baseline stress: 25%")
    print("  - Bilderberg question stress: 88% (VERY HIGH)")
    print("  - Deception likelihood: 76%")
    print("  - Vocal tremor: YES")
    print("  - Emotion: EVASIVE (85% intensity)")
    print("\nAssessment: Subject shows signs of deception when discussing Bilderberg")
    print("Recommendation: Further investigation warranted")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)
