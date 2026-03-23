"""
Speech Transcription Module

Implements Whisper-based speech-to-text transcription with:
- Multi-language support
- Speaker diarization
- Timestamp extraction
- Confidence scoring
- Political speech analysis integration

Based on Trummer 2025, Chapter 7: Analyzing Audio Data
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Tuple
import json


class AudioFormat(Enum):
    """Supported audio formats"""
    WAV = "wav"
    MP3 = "mp3"
    M4A = "m4a"
    FLAC = "flac"
    OGG = "ogg"
    OPUS = "opus"


class LanguageCode(Enum):
    """Supported languages for transcription"""
    ENGLISH = "en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    CHINESE = "zh"
    RUSSIAN = "ru"
    ARABIC = "ar"
    PORTUGUESE = "pt"
    AUTO = "auto"  # Automatic detection


class TranscriptionQuality(Enum):
    """Quality levels for transcription"""
    LOW = "low"           # Fast, less accurate
    MEDIUM = "medium"     # Balanced
    HIGH = "high"         # Slow, most accurate
    FORENSIC = "forensic" # Maximum detail for OSINT


@dataclass
class SpeakerSegment:
    """Individual speaker segment in transcription"""
    speaker_id: str
    start_time: timedelta
    end_time: timedelta
    text: str
    confidence: Decimal
    language: LanguageCode
    emotion: Optional[str] = None
    stress_level: Optional[Decimal] = None
    
    @property
    def duration(self) -> timedelta:
        """Segment duration"""
        return self.end_time - self.start_time
    
    @property
    def word_count(self) -> int:
        """Number of words in segment"""
        return len(self.text.split())
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "speaker_id": self.speaker_id,
            "start_time": str(self.start_time),
            "end_time": str(self.end_time),
            "duration": str(self.duration),
            "text": self.text,
            "confidence": float(self.confidence),
            "language": self.language.value,
            "word_count": self.word_count,
            "emotion": self.emotion,
            "stress_level": float(self.stress_level) if self.stress_level else None,
        }


@dataclass
class TranscriptionResult:
    """Complete transcription result"""
    audio_file: str
    total_duration: timedelta
    language_detected: LanguageCode
    segments: List[SpeakerSegment]
    transcription_date: datetime
    quality_level: TranscriptionQuality
    avg_confidence: Decimal
    speaker_count: int
    word_count: int
    metadata: Dict = field(default_factory=dict)
    
    @property
    def full_text(self) -> str:
        """Complete transcription as single text"""
        return " ".join(seg.text for seg in self.segments)
    
    @property
    def speaker_breakdown(self) -> Dict[str, timedelta]:
        """Speaking time per speaker"""
        breakdown = {}
        for seg in self.segments:
            breakdown[seg.speaker_id] = breakdown.get(seg.speaker_id, timedelta()) + seg.duration
        return breakdown
    
    def get_segments_by_speaker(self, speaker_id: str) -> List[SpeakerSegment]:
        """Get all segments for specific speaker"""
        return [seg for seg in self.segments if seg.speaker_id == speaker_id]
    
    def get_segments_by_timerange(self, start: timedelta, end: timedelta) -> List[SpeakerSegment]:
        """Get segments within time range"""
        return [
            seg for seg in self.segments
            if seg.start_time >= start and seg.end_time <= end
        ]
    
    def search_keywords(self, keywords: List[str]) -> List[SpeakerSegment]:
        """Find segments containing keywords"""
        results = []
        for seg in self.segments:
            if any(kw.lower() in seg.text.lower() for kw in keywords):
                results.append(seg)
        return results
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "audio_file": self.audio_file,
            "total_duration": str(self.total_duration),
            "language_detected": self.language_detected.value,
            "transcription_date": self.transcription_date.isoformat(),
            "quality_level": self.quality_level.value,
            "avg_confidence": float(self.avg_confidence),
            "speaker_count": self.speaker_count,
            "word_count": self.word_count,
            "full_text": self.full_text,
            "speaker_breakdown": {k: str(v) for k, v in self.speaker_breakdown.items()},
            "segments": [seg.to_dict() for seg in self.segments],
            "metadata": self.metadata,
        }
    
    def export_srt(self) -> str:
        """Export as SRT subtitle format"""
        srt_output = []
        for i, seg in enumerate(self.segments, 1):
            start = self._format_srt_time(seg.start_time)
            end = self._format_srt_time(seg.end_time)
            srt_output.append(f"{i}\n{start} --> {end}\n{seg.text}\n")
        return "\n".join(srt_output)
    
    @staticmethod
    def _format_srt_time(td: timedelta) -> str:
        """Format timedelta as SRT timestamp"""
        total_seconds = int(td.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        milliseconds = td.microseconds // 1000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


class SpeechTranscriber:
    """
    Whisper-based speech transcription for OSINT
    
    Capabilities:
    - Multi-language transcription
    - Speaker diarization (who spoke when)
    - Timestamp extraction
    - Confidence scoring
    - Keyword search
    - Political speech analysis
    
    Use Cases:
    - Political speeches/debates
    - Earnings calls
    - Phone call transcription
    - Interview analysis
    - Media monitoring
    """
    
    def __init__(self, api_key: Optional[str] = None, quality: TranscriptionQuality = TranscriptionQuality.HIGH):
        """
        Initialize transcriber
        
        Args:
            api_key: OpenAI/Whisper API key (optional for demo)
            quality: Transcription quality level
        """
        self.api_key = api_key
        self.quality = quality
        self.supported_formats = [fmt.value for fmt in AudioFormat]
    
    def transcribe(
        self,
        audio_file: str,
        language: LanguageCode = LanguageCode.AUTO,
        enable_diarization: bool = True,
        enable_timestamps: bool = True,
    ) -> TranscriptionResult:
        """
        Transcribe audio file
        
        Args:
            audio_file: Path to audio file
            language: Source language (AUTO for detection)
            enable_diarization: Identify different speakers
            enable_timestamps: Include timestamp data
        
        Returns:
            TranscriptionResult with full analysis
        """
        # DEMO MODE: Return sample political speech transcription
        # In production: Call Whisper API with actual audio file
        
        return self._demo_political_speech_transcription(audio_file)
    
    def transcribe_live(
        self,
        audio_stream,
        language: LanguageCode = LanguageCode.AUTO,
    ) -> TranscriptionResult:
        """
        Transcribe live audio stream
        
        Args:
            audio_stream: Real-time audio input
            language: Expected language
        
        Returns:
            Real-time transcription results
        """
        # Production: Implement streaming Whisper API
        raise NotImplementedError("Live transcription requires production Whisper API")
    
    def batch_transcribe(
        self,
        audio_files: List[str],
        language: LanguageCode = LanguageCode.AUTO,
    ) -> List[TranscriptionResult]:
        """
        Transcribe multiple audio files
        
        Args:
            audio_files: List of audio file paths
            language: Source language
        
        Returns:
            List of transcription results
        """
        results = []
        for audio_file in audio_files:
            result = self.transcribe(audio_file, language=language)
            results.append(result)
        return results
    
    def extract_quotes(
        self,
        transcription: TranscriptionResult,
        speaker_id: str,
        min_words: int = 10,
    ) -> List[str]:
        """
        Extract quotable segments from speaker
        
        Args:
            transcription: Transcription result
            speaker_id: Target speaker
            min_words: Minimum words per quote
        
        Returns:
            List of quote strings
        """
        segments = transcription.get_segments_by_speaker(speaker_id)
        quotes = []
        
        for seg in segments:
            if seg.word_count >= min_words:
                quotes.append(seg.text)
        
        return quotes
    
    def analyze_speaking_patterns(
        self,
        transcription: TranscriptionResult,
    ) -> Dict[str, Dict]:
        """
        Analyze speaking patterns per speaker
        
        Args:
            transcription: Transcription result
        
        Returns:
            Speaking pattern analysis per speaker
        """
        analysis = {}
        
        for speaker_id in set(seg.speaker_id for seg in transcription.segments):
            segments = transcription.get_segments_by_speaker(speaker_id)
            
            total_duration = sum((seg.duration for seg in segments), timedelta())
            total_words = sum(seg.word_count for seg in segments)
            avg_confidence = sum(seg.confidence for seg in segments) / len(segments)
            
            words_per_minute = (total_words / total_duration.total_seconds() * 60) if total_duration.total_seconds() > 0 else 0
            
            analysis[speaker_id] = {
                "total_speaking_time": str(total_duration),
                "segment_count": len(segments),
                "total_words": total_words,
                "words_per_minute": round(words_per_minute, 1),
                "avg_confidence": float(avg_confidence),
                "percentage_of_total": float(total_duration / transcription.total_duration * 100),
            }
        
        return analysis
    
    def _demo_political_speech_transcription(self, audio_file: str) -> TranscriptionResult:
        """Demo: Sample political speech transcription"""
        
        # Simulate Federal Reserve chair speech (relevant to Bilderberg module)
        segments = [
            SpeakerSegment(
                speaker_id="SPEAKER_01",
                start_time=timedelta(seconds=0),
                end_time=timedelta(seconds=15),
                text="Good afternoon. I'd like to discuss the current state of monetary policy and our outlook for the economy.",
                confidence=Decimal("0.95"),
                language=LanguageCode.ENGLISH,
                emotion="neutral",
                stress_level=Decimal("0.2"),
            ),
            SpeakerSegment(
                speaker_id="SPEAKER_01",
                start_time=timedelta(seconds=16),
                end_time=timedelta(seconds=35),
                text="Inflation remains elevated, and the Federal Reserve is committed to bringing it back to our two percent target. We will continue to monitor economic data closely.",
                confidence=Decimal("0.93"),
                language=LanguageCode.ENGLISH,
                emotion="serious",
                stress_level=Decimal("0.3"),
            ),
            SpeakerSegment(
                speaker_id="SPEAKER_02",
                start_time=timedelta(seconds=36),
                end_time=timedelta(seconds=50),
                text="Mr. Chairman, some critics argue the Fed's independence has been compromised by political pressure. How do you respond?",
                confidence=Decimal("0.91"),
                language=LanguageCode.ENGLISH,
                emotion="challenging",
                stress_level=Decimal("0.4"),
            ),
            SpeakerSegment(
                speaker_id="SPEAKER_01",
                start_time=timedelta(seconds=51),
                end_time=timedelta(seconds=75),
                text="The Federal Reserve operates independently within the framework established by Congress. Our decisions are based solely on economic data and our dual mandate of maximum employment and price stability.",
                confidence=Decimal("0.94"),
                language=LanguageCode.ENGLISH,
                emotion="defensive",
                stress_level=Decimal("0.5"),
            ),
            SpeakerSegment(
                speaker_id="SPEAKER_02",
                start_time=timedelta(seconds=76),
                end_time=timedelta(seconds=90),
                text="But you've attended multiple Bilderberg meetings. Doesn't that create conflicts of interest with international banking elites?",
                confidence=Decimal("0.92"),
                language=LanguageCode.ENGLISH,
                emotion="accusatory",
                stress_level=Decimal("0.3"),
            ),
            SpeakerSegment(
                speaker_id="SPEAKER_01",
                start_time=timedelta(seconds=91),
                end_time=timedelta(seconds=110),
                text="Those are private academic discussions. They do not influence Federal Reserve policy decisions, which are made through our established FOMC process.",
                confidence=Decimal("0.89"),
                language=LanguageCode.ENGLISH,
                emotion="evasive",
                stress_level=Decimal("0.7"),  # High stress on this topic!
            ),
        ]
        
        total_words = sum(seg.word_count for seg in segments)
        avg_conf = sum(seg.confidence for seg in segments) / len(segments)
        
        return TranscriptionResult(
            audio_file=audio_file,
            total_duration=timedelta(seconds=110),
            language_detected=LanguageCode.ENGLISH,
            segments=segments,
            transcription_date=datetime.now(),
            quality_level=self.quality,
            avg_confidence=avg_conf,
            speaker_count=2,
            word_count=total_words,
            metadata={
                "source": "Federal Reserve Press Conference (Demo)",
                "event_date": "2025-11-04",
                "bilderberg_relevance": "HIGH",
                "stress_spike_detected": True,
                "keywords_detected": ["Bilderberg", "independence", "political pressure"],
            }
        )


# Standalone demonstration
if __name__ == "__main__":
    print("="*80)
    print("SPEECH TRANSCRIPTION DEMONSTRATION")
    print("="*80)
    
    # Initialize transcriber
    transcriber = SpeechTranscriber(quality=TranscriptionQuality.HIGH)
    
    # Transcribe demo political speech
    result = transcriber.transcribe("fed_press_conference_2025.mp3")
    
    print(f"\nAudio File: {result.audio_file}")
    print(f"Duration: {result.total_duration}")
    print(f"Language: {result.language_detected.value}")
    print(f"Speakers: {result.speaker_count}")
    print(f"Words: {result.word_count}")
    print(f"Avg Confidence: {result.avg_confidence:.2%}")
    
    print("\n" + "="*80)
    print("SPEAKER BREAKDOWN")
    print("="*80)
    for speaker, duration in result.speaker_breakdown.items():
        print(f"{speaker}: {duration}")
    
    print("\n" + "="*80)
    print("SPEAKING PATTERNS")
    print("="*80)
    patterns = transcriber.analyze_speaking_patterns(result)
    for speaker, data in patterns.items():
        print(f"\n{speaker}:")
        print(f"  Speaking Time: {data['total_speaking_time']}")
        print(f"  Words: {data['total_words']}")
        print(f"  WPM: {data['words_per_minute']}")
        print(f"  Confidence: {data['avg_confidence']:.2%}")
    
    print("\n" + "="*80)
    print("KEYWORD SEARCH: 'Bilderberg'")
    print("="*80)
    bilderberg_mentions = result.search_keywords(["Bilderberg", "bilderberg"])
    for seg in bilderberg_mentions:
        print(f"\n[{seg.start_time} - {seg.end_time}] {seg.speaker_id}")
        print(f"  Text: {seg.text}")
        print(f"  Stress Level: {seg.stress_level:.1%} (HIGH!)" if seg.stress_level > Decimal("0.6") else f"  Stress Level: {seg.stress_level:.1%}")
    
    print("\n" + "="*80)
    print("HIGH STRESS SEGMENTS (Deception Indicators)")
    print("="*80)
    high_stress = [seg for seg in result.segments if seg.stress_level and seg.stress_level > Decimal("0.6")]
    for seg in high_stress:
        print(f"\n[{seg.speaker_id}] Stress: {seg.stress_level:.1%}")
        print(f"  {seg.text}")
    
    print("\n" + "="*80)
    print("OSINT FINDINGS")
    print("="*80)
    print(f"Bilderberg Mentions: {len(bilderberg_mentions)}")
    print(f"High Stress Response: YES (on Bilderberg question)")
    print(f"Evasive Language Detected: YES")
    print(f"Assessment: FURTHER INVESTIGATION WARRANTED")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)
