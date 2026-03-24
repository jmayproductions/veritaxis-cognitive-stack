"""
Voice Stress Analyzer
=====================

Analyzes vocal characteristics for stress, deception, and emotional state.

Methods:
- VSA (Voice Stress Analysis) - Micro-tremors in voice
- PSE (Psychological Stress Evaluator)
- Pitch/frequency analysis
- Speech rate and hesitation patterns
- Vocal quality changes

Author: Veritaxis Framework
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from uuid import uuid4


class StressLevel(Enum):
    """Voice stress levels"""
    VERY_LOW = "very_low"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"
    EXTREME = "extreme"


class DeceptionVoiceMarkers(Enum):
    """Voice-based deception indicators"""
    PITCH_ELEVATION = "pitch_elevation"  # Higher pitch under stress
    PITCH_VARIABILITY = "pitch_variability"  # Less variation when lying
    SPEECH_RATE_INCREASE = "speech_rate_increase"  # Talking faster
    SPEECH_RATE_DECREASE = "speech_rate_decrease"  # Talking slower (cognitive load)
    HESITATION_INCREASE = "hesitation_increase"  # More pauses
    FILLER_WORDS = "filler_words"  # Um, uh, like, you know
    RESPONSE_LATENCY = "response_latency"  # Delay before answering
    VOICE_TREMOR = "voice_tremor"  # Micro-tremors from stress
    THROAT_CLEARING = "throat_clearing"  # Nervous behavior
    VOLUME_DROP = "volume_drop"  # Quieter voice (lack of confidence)
    VOCAL_TENSION = "vocal_tension"  # Strained voice quality
    ARTICULATION_ERRORS = "articulation_errors"  # Slurred/unclear speech


@dataclass
class VoiceMetrics:
    """Voice analysis metrics for a speech segment"""
    segment_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Timing
    duration_seconds: float = 0.0
    speech_rate_wpm: float = 0.0  # Words per minute
    articulation_rate: float = 0.0  # Syllables per second (excluding pauses)
    
    # Pauses
    pause_count: int = 0
    total_pause_time: float = 0.0
    avg_pause_duration: float = 0.0
    filled_pauses: int = 0  # Um, uh, etc.
    
    # Pitch
    mean_pitch_hz: float = 0.0
    pitch_std: float = 0.0  # Standard deviation
    pitch_range_hz: float = 0.0
    pitch_min: float = 0.0
    pitch_max: float = 0.0
    
    # Intensity/volume
    mean_intensity_db: float = 0.0
    intensity_std: float = 0.0
    intensity_range: float = 0.0
    
    # Voice quality
    jitter: float = 0.0  # Pitch period variability
    shimmer: float = 0.0  # Amplitude variability
    harmonics_noise_ratio: float = 0.0  # Voice clarity
    
    # Stress indicators
    f0_micro_tremor: float = 0.0  # 8-12 Hz tremor
    voice_stress_score: float = 0.0  # 0-1
    
    # Speech characteristics
    word_count: int = 0
    unique_words: int = 0
    filler_word_ratio: float = 0.0
    
    # Response timing
    response_latency_ms: float = 0.0  # Time to start answering
    
    # Emotional indicators
    stress_level: StressLevel = StressLevel.MODERATE
    confidence_level: float = 0.5  # 0-1
    
    # Deception markers
    deception_markers: List[DeceptionVoiceMarkers] = field(default_factory=list)
    deception_score: float = 0.0  # 0-1
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BaselineVoiceProfile:
    """Subject's normal voice characteristics for comparison"""
    subject_id: str = ""
    
    # Baseline metrics (from non-stressful conversation)
    baseline_pitch_hz: float = 0.0
    baseline_pitch_std: float = 0.0
    baseline_speech_rate: float = 0.0
    baseline_pause_rate: float = 0.0
    baseline_intensity: float = 0.0
    baseline_jitter: float = 0.0
    baseline_shimmer: float = 0.0
    
    # Individual vocal characteristics
    vocal_range_hz: Tuple[float, float] = (0.0, 0.0)
    natural_speech_pattern: str = ""  # Fast/slow/moderate talker
    baseline_filler_rate: float = 0.0
    
    # Demographic factors
    age: Optional[int] = None
    gender: str = ""
    native_language: str = ""
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class VoiceStressAnalyzer:
    """
    Analyzes voice for stress and deception markers
    
    Based on research in:
    - Voice Stress Analysis (VSA)
    - Psychological Stress Evaluator (PSE) 
    - Acoustic-phonetic analysis
    - Prosodic analysis
    """
    
    def __init__(self, sample_rate: int = 16000):
        """
        Args:
            sample_rate: Audio sample rate (Hz)
        """
        self.sample_rate = sample_rate
        
        # Deception detection thresholds
        self.deception_thresholds = {
            'pitch_increase': 0.15,  # 15% increase from baseline
            'pitch_variability_decrease': 0.20,  # 20% less variation
            'speech_rate_change': 0.25,  # 25% change
            'pause_increase': 0.30,  # 30% more pauses
            'response_latency': 2000,  # >2 seconds to answer
            'filler_ratio': 0.10,  # >10% filler words
            'stress_tremor': 0.30  # Tremor magnitude threshold
        }
    
    def analyze_audio_segment(
        self,
        audio_data: np.ndarray,
        transcript: str = "",
        question: str = "",
        baseline: Optional[BaselineVoiceProfile] = None
    ) -> VoiceMetrics:
        """
        Analyze audio segment for voice stress and deception
        
        Args:
            audio_data: Audio waveform (numpy array)
            transcript: Text transcript of speech
            question: Question that was asked
            baseline: Subject's baseline voice profile
            
        Returns:
            Voice metrics with stress and deception analysis
        """
        metrics = VoiceMetrics()
        
        # Timing analysis
        metrics.duration_seconds = len(audio_data) / self.sample_rate
        
        # Pitch analysis
        pitch_contour = self._extract_pitch(audio_data)
        metrics.mean_pitch_hz = np.mean(pitch_contour)
        metrics.pitch_std = np.std(pitch_contour)
        metrics.pitch_min = np.min(pitch_contour)
        metrics.pitch_max = np.max(pitch_contour)
        metrics.pitch_range_hz = metrics.pitch_max - metrics.pitch_min
        
        # Intensity analysis
        intensity_contour = self._extract_intensity(audio_data)
        metrics.mean_intensity_db = np.mean(intensity_contour)
        metrics.intensity_std = np.std(intensity_contour)
        metrics.intensity_range = np.max(intensity_contour) - np.min(intensity_contour)
        
        # Voice quality
        metrics.jitter = self._calculate_jitter(audio_data)
        metrics.shimmer = self._calculate_shimmer(audio_data)
        metrics.harmonics_noise_ratio = self._calculate_hnr(audio_data)
        
        # Micro-tremor detection (8-12 Hz modulation)
        metrics.f0_micro_tremor = self._detect_microtremor(pitch_contour)
        
        # Speech rate and pauses (requires transcript or VAD)
        if transcript:
            metrics.word_count = len(transcript.split())
            metrics.speech_rate_wpm = (metrics.word_count / metrics.duration_seconds) * 60
            
            # Analyze filler words
            filler_count = self._count_filler_words(transcript)
            metrics.filled_pauses = filler_count
            metrics.filler_word_ratio = filler_count / metrics.word_count if metrics.word_count > 0 else 0
        
        # Pause detection
        pauses = self._detect_pauses(audio_data)
        metrics.pause_count = len(pauses)
        metrics.total_pause_time = sum(p['duration'] for p in pauses)
        metrics.avg_pause_duration = metrics.total_pause_time / metrics.pause_count if metrics.pause_count > 0 else 0
        
        # Calculate overall stress score
        metrics.voice_stress_score = self._calculate_stress_score(metrics)
        metrics.stress_level = self._classify_stress_level(metrics.voice_stress_score)
        
        # Compare to baseline if available
        if baseline:
            metrics = self._compare_to_baseline(metrics, baseline)
            metrics.deception_score = self._calculate_deception_score(metrics, baseline)
        
        return metrics
    
    def _extract_pitch(self, audio: np.ndarray) -> np.ndarray:
        """
        Extract pitch (F0) contour from audio
        
        Methods:
        - Autocorrelation
        - YIN algorithm
        - SWIPE
        - PYIN (probabilistic YIN)
        """
        # Placeholder - implement with librosa, parselmouth, or custom
        # In production, use: librosa.pyin(), parselmouth (Praat), or PyAudioAnalysis
        
        # Simulate pitch contour
        duration_sec = len(audio) / self.sample_rate
        num_frames = int(duration_sec * 100)  # 100 Hz frame rate
        
        # Typical pitch ranges: Male 85-180 Hz, Female 165-255 Hz
        base_pitch = 150.0
        pitch_contour = base_pitch + np.random.randn(num_frames) * 20
        
        return np.maximum(pitch_contour, 0)  # No negative pitch
    
    def _extract_intensity(self, audio: np.ndarray) -> np.ndarray:
        """Extract intensity (loudness) contour"""
        # Placeholder - implement RMS energy calculation
        # In production: calculate RMS in short windows
        
        window_size = int(self.sample_rate * 0.025)  # 25ms windows
        hop_size = int(self.sample_rate * 0.010)  # 10ms hop
        
        num_frames = (len(audio) - window_size) // hop_size + 1
        intensity = np.zeros(num_frames)
        
        for i in range(num_frames):
            start = i * hop_size
            end = start + window_size
            window = audio[start:end]
            rms = np.sqrt(np.mean(window**2))
            intensity[i] = 20 * np.log10(rms + 1e-10)  # Convert to dB
        
        return intensity
    
    def _calculate_jitter(self, audio: np.ndarray) -> float:
        """
        Calculate jitter (pitch period perturbation)
        Indicator of voice instability/stress
        """
        # Placeholder - requires pitch period extraction
        # In production: use Praat algorithm
        return 0.0
    
    def _calculate_shimmer(self, audio: np.ndarray) -> float:
        """
        Calculate shimmer (amplitude perturbation)
        Indicator of voice quality issues
        """
        # Placeholder - requires peak amplitude tracking
        return 0.0
    
    def _calculate_hnr(self, audio: np.ndarray) -> float:
        """
        Calculate Harmonics-to-Noise Ratio
        Higher = clearer voice, Lower = hoarse/stressed voice
        """
        # Placeholder - requires harmonic/noise separation
        return 0.0
    
    def _detect_microtremor(self, pitch_contour: np.ndarray) -> float:
        """
        Detect 8-12 Hz micro-tremor in voice (stress indicator)
        
        VSA theory: Stress causes micro-tremors in vocal muscles
        """
        # Apply bandpass filter to isolate 8-12 Hz
        # In production: use scipy.signal or custom FFT
        
        # Placeholder: Check for oscillations in pitch
        if len(pitch_contour) < 10:
            return 0.0
        
        # Detrend
        detrended = pitch_contour - np.mean(pitch_contour)
        
        # Calculate power in 8-12 Hz band (simplified)
        fft = np.fft.fft(detrended)
        freqs = np.fft.fftfreq(len(detrended), d=0.01)  # Assuming 100 Hz sampling
        
        # Find power in 8-12 Hz range
        tremor_band = (freqs >= 8) & (freqs <= 12)
        tremor_power = np.sum(np.abs(fft[tremor_band])**2)
        total_power = np.sum(np.abs(fft)**2)
        
        tremor_ratio = tremor_power / (total_power + 1e-10)
        
        return float(tremor_ratio)
    
    def _detect_pauses(self, audio: np.ndarray, threshold_db: float = -40) -> List[Dict]:
        """Detect pauses/silences in speech"""
        # Voice Activity Detection (VAD)
        window_size = int(self.sample_rate * 0.025)  # 25ms
        hop_size = int(self.sample_rate * 0.010)  # 10ms
        
        pauses = []
        in_pause = False
        pause_start = 0
        
        for i in range(0, len(audio) - window_size, hop_size):
            window = audio[i:i+window_size]
            rms = np.sqrt(np.mean(window**2))
            db = 20 * np.log10(rms + 1e-10)
            
            if db < threshold_db:  # Below threshold = pause
                if not in_pause:
                    pause_start = i / self.sample_rate
                    in_pause = True
            else:  # Above threshold = speech
                if in_pause:
                    pause_end = i / self.sample_rate
                    duration = pause_end - pause_start
                    if duration > 0.2:  # Only count pauses > 200ms
                        pauses.append({
                            'start': pause_start,
                            'end': pause_end,
                            'duration': duration
                        })
                    in_pause = False
        
        return pauses
    
    def _count_filler_words(self, transcript: str) -> int:
        """Count filler words (um, uh, like, you know, etc.)"""
        fillers = [
            'um', 'uh', 'uhm', 'hmm', 'ah',
            'like', 'you know', 'i mean', 'sort of', 'kind of',
            'basically', 'actually', 'literally', 'well',
            'so', 'right', 'okay'
        ]
        
        transcript_lower = transcript.lower()
        count = 0
        
        for filler in fillers:
            count += transcript_lower.count(f' {filler} ')
            if transcript_lower.startswith(f'{filler} '):
                count += 1
            if transcript_lower.endswith(f' {filler}'):
                count += 1
        
        return count
    
    def _calculate_stress_score(self, metrics: VoiceMetrics) -> float:
        """Calculate overall voice stress score (0-1)"""
        stress_indicators = []
        
        # High pitch variability (jitter) = stress
        if metrics.jitter > 0.01:
            stress_indicators.append(min(1.0, metrics.jitter / 0.03))
        
        # High shimmer = stress
        if metrics.shimmer > 0.05:
            stress_indicators.append(min(1.0, metrics.shimmer / 0.15))
        
        # Micro-tremor = stress
        if metrics.f0_micro_tremor > 0.1:
            stress_indicators.append(min(1.0, metrics.f0_micro_tremor / 0.5))
        
        # Many pauses = stress/cognitive load
        pause_rate = metrics.pause_count / metrics.duration_seconds if metrics.duration_seconds > 0 else 0
        if pause_rate > 2:  # More than 2 pauses per second
            stress_indicators.append(min(1.0, pause_rate / 5))
        
        # High filler word ratio = stress
        if metrics.filler_word_ratio > 0.05:
            stress_indicators.append(min(1.0, metrics.filler_word_ratio / 0.2))
        
        return np.mean(stress_indicators) if stress_indicators else 0.0
    
    def _classify_stress_level(self, stress_score: float) -> StressLevel:
        """Classify stress level from score"""
        if stress_score < 0.15:
            return StressLevel.VERY_LOW
        elif stress_score < 0.30:
            return StressLevel.LOW
        elif stress_score < 0.50:
            return StressLevel.MODERATE
        elif stress_score < 0.70:
            return StressLevel.HIGH
        elif stress_score < 0.85:
            return StressLevel.VERY_HIGH
        else:
            return StressLevel.EXTREME
    
    def _compare_to_baseline(
        self,
        metrics: VoiceMetrics,
        baseline: BaselineVoiceProfile
    ) -> VoiceMetrics:
        """Compare current metrics to baseline and flag deviations"""
        deception_markers = []
        
        # Pitch elevation (stress/deception indicator)
        pitch_change_ratio = (metrics.mean_pitch_hz - baseline.baseline_pitch_hz) / baseline.baseline_pitch_hz
        if pitch_change_ratio > self.deception_thresholds['pitch_increase']:
            deception_markers.append(DeceptionVoiceMarkers.PITCH_ELEVATION)
        
        # Pitch variability decrease (rehearsed/deceptive speech)
        pitch_var_change = (metrics.pitch_std - baseline.baseline_pitch_std) / baseline.baseline_pitch_std
        if pitch_var_change < -self.deception_thresholds['pitch_variability_decrease']:
            deception_markers.append(DeceptionVoiceMarkers.PITCH_VARIABILITY)
        
        # Speech rate changes
        rate_change_ratio = abs(metrics.speech_rate_wpm - baseline.baseline_speech_rate) / baseline.baseline_speech_rate
        if rate_change_ratio > self.deception_thresholds['speech_rate_change']:
            if metrics.speech_rate_wpm > baseline.baseline_speech_rate:
                deception_markers.append(DeceptionVoiceMarkers.SPEECH_RATE_INCREASE)
            else:
                deception_markers.append(DeceptionVoiceMarkers.SPEECH_RATE_DECREASE)
        
        # Increased pausing
        baseline_pause_rate = baseline.baseline_pause_rate
        current_pause_rate = metrics.pause_count / metrics.duration_seconds if metrics.duration_seconds > 0 else 0
        if baseline_pause_rate > 0:
            pause_increase = (current_pause_rate - baseline_pause_rate) / baseline_pause_rate
            if pause_increase > self.deception_thresholds['pause_increase']:
                deception_markers.append(DeceptionVoiceMarkers.HESITATION_INCREASE)
        
        # Filler word increase
        filler_increase = metrics.filler_word_ratio - baseline.baseline_filler_rate
        if filler_increase > self.deception_thresholds['filler_ratio']:
            deception_markers.append(DeceptionVoiceMarkers.FILLER_WORDS)
        
        # Voice tremor (stress)
        if metrics.f0_micro_tremor > self.deception_thresholds['stress_tremor']:
            deception_markers.append(DeceptionVoiceMarkers.VOICE_TREMOR)
        
        # High jitter/shimmer (vocal tension)
        if metrics.jitter > baseline.baseline_jitter * 1.5:
            deception_markers.append(DeceptionVoiceMarkers.VOCAL_TENSION)
        
        metrics.deception_markers = deception_markers
        
        return metrics
    
    def _calculate_deception_score(
        self,
        metrics: VoiceMetrics,
        baseline: BaselineVoiceProfile
    ) -> float:
        """Calculate deception probability from voice markers"""
        # Weight different markers
        marker_weights = {
            DeceptionVoiceMarkers.PITCH_ELEVATION: 0.15,
            DeceptionVoiceMarkers.PITCH_VARIABILITY: 0.12,
            DeceptionVoiceMarkers.SPEECH_RATE_INCREASE: 0.10,
            DeceptionVoiceMarkers.SPEECH_RATE_DECREASE: 0.12,
            DeceptionVoiceMarkers.HESITATION_INCREASE: 0.15,
            DeceptionVoiceMarkers.FILLER_WORDS: 0.10,
            DeceptionVoiceMarkers.VOICE_TREMOR: 0.18,
            DeceptionVoiceMarkers.VOCAL_TENSION: 0.08
        }
        
        score = 0.0
        for marker in metrics.deception_markers:
            score += marker_weights.get(marker, 0.05)
        
        # Also factor in stress score
        score += metrics.voice_stress_score * 0.3
        
        return min(1.0, score)
    
    def establish_baseline(
        self,
        audio_segments: List[np.ndarray],
        transcripts: List[str],
        subject_id: str
    ) -> BaselineVoiceProfile:
        """
        Establish baseline voice profile from non-threatening conversation
        
        Args:
            audio_segments: Multiple audio samples of normal speech
            transcripts: Transcripts of each segment
            subject_id: Subject identifier
            
        Returns:
            Baseline voice profile
        """
        all_metrics = [
            self.analyze_audio_segment(audio, transcript)
            for audio, transcript in zip(audio_segments, transcripts)
        ]
        
        baseline = BaselineVoiceProfile(subject_id=subject_id)
        
        # Average metrics across samples
        baseline.baseline_pitch_hz = np.mean([m.mean_pitch_hz for m in all_metrics])
        baseline.baseline_pitch_std = np.mean([m.pitch_std for m in all_metrics])
        baseline.baseline_speech_rate = np.mean([m.speech_rate_wpm for m in all_metrics])
        baseline.baseline_intensity = np.mean([m.mean_intensity_db for m in all_metrics])
        baseline.baseline_jitter = np.mean([m.jitter for m in all_metrics])
        baseline.baseline_shimmer = np.mean([m.shimmer for m in all_metrics])
        baseline.baseline_filler_rate = np.mean([m.filler_word_ratio for m in all_metrics])
        
        # Calculate pause rate
        pause_rates = [
            m.pause_count / m.duration_seconds if m.duration_seconds > 0 else 0
            for m in all_metrics
        ]
        baseline.baseline_pause_rate = np.mean(pause_rates)
        
        # Vocal range
        all_pitches = [m.mean_pitch_hz for m in all_metrics]
        baseline.vocal_range_hz = (min(all_pitches), max(all_pitches))
        
        return baseline
    
    def analyze_response_latency(
        self,
        audio: np.ndarray,
        question_end_time: float
    ) -> float:
        """
        Analyze delay between question and response
        Longer latency may indicate deception (time to fabricate)
        
        Args:
            audio: Audio containing the response
            question_end_time: When question ended (seconds from audio start)
            
        Returns:
            Response latency in milliseconds
        """
        # Detect when speech starts
        pauses = self._detect_pauses(audio)
        
        # Find first speech after question
        speech_start = question_end_time
        for i, pause in enumerate(pauses):
            if pause['start'] > question_end_time:
                speech_start = pause['end']
                break
        
        latency_ms = (speech_start - question_end_time) * 1000
        
        return latency_ms
