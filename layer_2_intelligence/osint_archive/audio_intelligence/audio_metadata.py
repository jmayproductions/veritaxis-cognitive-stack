"""
Audio Metadata Extraction and Forensics Module

Provides:
- Audio file format analysis
- Codec identification
- Recording device fingerprinting
- Edit detection and authenticity verification
- EXIF-like metadata extraction

Based on Trummer 2025 audio analysis techniques
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Tuple


class AudioCodec(Enum):
    """Common audio codecs"""
    PCM = "pcm"           # Uncompressed
    MP3 = "mp3"           # MPEG Layer 3
    AAC = "aac"           # Advanced Audio Coding
    OPUS = "opus"         # Opus codec
    VORBIS = "vorbis"     # Ogg Vorbis
    FLAC = "flac"         # Free Lossless
    ALAC = "alac"         # Apple Lossless
    WAV = "wav"           # Waveform
    UNKNOWN = "unknown"


class RecordingDevice(Enum):
    """Recording device types"""
    SMARTPHONE = "smartphone"
    PROFESSIONAL_MIC = "professional_microphone"
    LAPTOP = "laptop"
    PHONE_LINE = "phone_line"
    SURVEILLANCE = "surveillance_device"
    STUDIO = "studio_equipment"
    UNKNOWN = "unknown"


@dataclass
class EditDetection:
    """Audio editing detection results"""
    edits_detected: bool
    edit_count: int
    edit_locations: List[Tuple[float, float]]  # (start_sec, end_sec)
    edit_types: List[str]  # ["cut", "splice", "filter", "noise_reduction"]
    authenticity_score: Decimal  # 0-100, lower = more editing
    forensic_markers: List[str]
    
    @property
    def is_authentic(self) -> bool:
        """Quick authenticity check"""
        return self.authenticity_score > Decimal("80") and not self.edits_detected


@dataclass
class AudioMetadata:
    """Complete audio file metadata"""
    file_path: str
    file_size_bytes: int
    format: str
    codec: AudioCodec
    duration_seconds: Decimal
    sample_rate: int  # Hz
    bit_rate: int  # bps
    channels: int  # 1=mono, 2=stereo
    bit_depth: Optional[int] = None
    
    # Recording metadata
    recording_date: Optional[datetime] = None
    recording_device: RecordingDevice = RecordingDevice.UNKNOWN
    device_signature: Optional[str] = None
    
    # Quality metrics
    signal_to_noise_ratio: Optional[Decimal] = None
    dynamic_range: Optional[Decimal] = None
    clipping_detected: bool = False
    
    # Forensics
    edit_detection: Optional[EditDetection] = None
    
    # EXIF-like data
    metadata_tags: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "file_path": self.file_path,
            "file_size_mb": round(self.file_size_bytes / 1024 / 1024, 2),
            "format": self.format,
            "codec": self.codec.value,
            "duration_seconds": float(self.duration_seconds),
            "sample_rate_hz": self.sample_rate,
            "bit_rate_kbps": self.bit_rate // 1000,
            "channels": self.channels,
            "bit_depth": self.bit_depth,
            "recording_date": self.recording_date.isoformat() if self.recording_date else None,
            "recording_device": self.recording_device.value,
            "device_signature": self.device_signature,
            "snr_db": float(self.signal_to_noise_ratio) if self.signal_to_noise_ratio else None,
            "dynamic_range_db": float(self.dynamic_range) if self.dynamic_range else None,
            "clipping_detected": self.clipping_detected,
            "edits_detected": self.edit_detection.edits_detected if self.edit_detection else False,
            "authenticity_score": float(self.edit_detection.authenticity_score) if self.edit_detection else None,
            "metadata_tags": self.metadata_tags,
        }


@dataclass
class ForensicAnalysis:
    """Comprehensive audio forensics result"""
    audio_file: str
    analysis_date: datetime
    metadata: AudioMetadata
    
    # Authenticity assessment
    is_authentic: bool
    authenticity_confidence: Decimal
    manipulation_likelihood: Decimal
    
    # Detailed findings
    findings: List[str]
    red_flags: List[str]
    forensic_score: Decimal  # 0-100
    
    # Source identification
    likely_source: str
    source_confidence: Decimal
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "audio_file": self.audio_file,
            "analysis_date": self.analysis_date.isoformat(),
            "is_authentic": self.is_authentic,
            "authenticity_confidence": float(self.authenticity_confidence),
            "manipulation_likelihood": float(self.manipulation_likelihood),
            "forensic_score": float(self.forensic_score),
            "findings": self.findings,
            "red_flags": self.red_flags,
            "likely_source": self.likely_source,
            "source_confidence": float(self.source_confidence),
            "metadata": self.metadata.to_dict(),
        }


class AudioMetadataExtractor:
    """
    Audio metadata extraction and forensic analysis
    
    Capabilities:
    - File format and codec identification
    - Recording device fingerprinting
    - Edit detection (cuts, splices, filters)
    - Authenticity verification
    - EXIF metadata extraction
    
    Use Cases:
    - Verify leaked audio authenticity
    - Identify recording devices
    - Detect audio manipulation
    - Chain of custody validation
    - OSINT source verification
    """
    
    def __init__(self):
        """Initialize metadata extractor"""
        self.device_signatures = self._load_device_signatures()
    
    def extract_metadata(self, audio_file: str) -> AudioMetadata:
        """
        Extract complete metadata from audio file
        
        Args:
            audio_file: Path to audio file
        
        Returns:
            AudioMetadata object
        """
        # DEMO MODE: Return sample metadata
        # Production: Use ffprobe, mutagen, or similar library
        
        return self._demo_metadata_extraction(audio_file)
    
    def detect_edits(self, audio_file: str) -> EditDetection:
        """
        Detect audio editing and manipulation
        
        Args:
            audio_file: Path to audio file
        
        Returns:
            EditDetection with forensic findings
        """
        # Production: Analyze waveform discontinuities, spectral anomalies
        
        return self._demo_edit_detection(audio_file)
    
    def identify_recording_device(self, audio_file: str) -> Tuple[RecordingDevice, Decimal]:
        """
        Identify recording device from audio fingerprint
        
        Args:
            audio_file: Path to audio file
        
        Returns:
            (Device type, Confidence score)
        """
        # Production: Analyze noise floor, frequency response, codec artifacts
        
        metadata = self.extract_metadata(audio_file)
        return metadata.recording_device, Decimal("0.75")
    
    def perform_forensic_analysis(self, audio_file: str) -> ForensicAnalysis:
        """
        Complete forensic analysis of audio file
        
        Args:
            audio_file: Path to audio file
        
        Returns:
            ForensicAnalysis with authenticity assessment
        """
        metadata = self.extract_metadata(audio_file)
        edit_detection = self.detect_edits(audio_file)
        
        # Calculate authenticity
        authenticity_score = edit_detection.authenticity_score
        is_authentic = authenticity_score > Decimal("80")
        manipulation_likelihood = Decimal("100") - authenticity_score
        
        # Identify findings
        findings = []
        red_flags = []
        
        if edit_detection.edits_detected:
            findings.append(f"Detected {edit_detection.edit_count} edits")
            red_flags.append("Multiple splice points detected")
        
        if metadata.clipping_detected:
            findings.append("Audio clipping detected")
            red_flags.append("Possible volume manipulation")
        
        if metadata.signal_to_noise_ratio and metadata.signal_to_noise_ratio < Decimal("40"):
            findings.append("Low SNR - poor recording quality")
        
        if metadata.recording_device == RecordingDevice.UNKNOWN:
            red_flags.append("Unknown recording device")
        
        # Calculate forensic score
        forensic_score = self._calculate_forensic_score(metadata, edit_detection)
        
        # Identify likely source
        likely_source, source_confidence = self._identify_source(metadata)
        
        return ForensicAnalysis(
            audio_file=audio_file,
            analysis_date=datetime.now(),
            metadata=metadata,
            is_authentic=is_authentic,
            authenticity_confidence=authenticity_score,
            manipulation_likelihood=manipulation_likelihood,
            findings=findings,
            red_flags=red_flags,
            forensic_score=forensic_score,
            likely_source=likely_source,
            source_confidence=source_confidence,
        )
    
    def batch_analyze(self, audio_files: List[str]) -> List[ForensicAnalysis]:
        """
        Perform forensic analysis on multiple files
        
        Args:
            audio_files: List of audio file paths
        
        Returns:
            List of forensic analyses
        """
        return [self.perform_forensic_analysis(f) for f in audio_files]
    
    def compare_recordings(
        self,
        audio_file1: str,
        audio_file2: str,
    ) -> Dict:
        """
        Compare two audio recordings for similarities
        
        Args:
            audio_file1: First audio file
            audio_file2: Second audio file
        
        Returns:
            Comparison analysis
        """
        meta1 = self.extract_metadata(audio_file1)
        meta2 = self.extract_metadata(audio_file2)
        
        same_device = meta1.recording_device == meta2.recording_device
        same_codec = meta1.codec == meta2.codec
        similar_quality = abs(meta1.bit_rate - meta2.bit_rate) < 10000
        
        similarity_score = Decimal("0")
        if same_device:
            similarity_score += Decimal("40")
        if same_codec:
            similarity_score += Decimal("30")
        if similar_quality:
            similarity_score += Decimal("30")
        
        return {
            "file1": audio_file1,
            "file2": audio_file2,
            "same_device": same_device,
            "same_codec": same_codec,
            "similar_quality": similar_quality,
            "similarity_score": float(similarity_score),
            "likely_same_source": similarity_score > Decimal("70"),
        }
    
    def _demo_metadata_extraction(self, audio_file: str) -> AudioMetadata:
        """Demo: Sample metadata extraction"""
        
        # Simulate leaked phone call recording
        return AudioMetadata(
            file_path=audio_file,
            file_size_bytes=2_450_000,  # ~2.5 MB
            format="mp3",
            codec=AudioCodec.MP3,
            duration_seconds=Decimal("185.3"),
            sample_rate=44100,
            bit_rate=128000,
            channels=1,  # Mono phone call
            bit_depth=16,
            recording_date=datetime(2025, 10, 15, 14, 30),
            recording_device=RecordingDevice.PHONE_LINE,
            device_signature="VOIP-Codec-G.711",
            signal_to_noise_ratio=Decimal("45.2"),
            dynamic_range=Decimal("38.5"),
            clipping_detected=False,
            metadata_tags={
                "title": "Confidential Discussion",
                "comment": "Leaked recording",
                "encoder": "Lame 3.99.5",
            },
        )
    
    def _demo_edit_detection(self, audio_file: str) -> EditDetection:
        """Demo: Sample edit detection"""
        
        # Simulate detection of edited audio
        return EditDetection(
            edits_detected=True,
            edit_count=3,
            edit_locations=[
                (45.2, 45.8),  # 0.6 second cut
                (98.5, 99.1),  # 0.6 second cut
                (152.3, 153.0),  # 0.7 second cut
            ],
            edit_types=["splice", "splice", "noise_reduction"],
            authenticity_score=Decimal("62.5"),  # Low due to edits
            forensic_markers=[
                "Spectral discontinuity at 45.2s",
                "Phase mismatch at 98.5s",
                "Unnatural noise floor reduction 152-160s",
                "Waveform amplitude mismatch",
            ],
        )
    
    def _calculate_forensic_score(
        self,
        metadata: AudioMetadata,
        edit_detection: EditDetection,
    ) -> Decimal:
        """Calculate overall forensic score"""
        
        score = Decimal("100")
        
        # Deduct for edits
        if edit_detection.edits_detected:
            score -= Decimal(str(edit_detection.edit_count * 10))
        
        # Deduct for quality issues
        if metadata.clipping_detected:
            score -= Decimal("15")
        
        if metadata.signal_to_noise_ratio and metadata.signal_to_noise_ratio < Decimal("40"):
            score -= Decimal("10")
        
        # Deduct for unknown source
        if metadata.recording_device == RecordingDevice.UNKNOWN:
            score -= Decimal("20")
        
        return max(score, Decimal("0"))
    
    def _identify_source(self, metadata: AudioMetadata) -> Tuple[str, Decimal]:
        """Identify likely recording source"""
        
        if metadata.recording_device == RecordingDevice.PHONE_LINE:
            return "VOIP or landline phone call", Decimal("0.85")
        elif metadata.recording_device == RecordingDevice.SMARTPHONE:
            return "Smartphone voice recorder", Decimal("0.80")
        elif metadata.recording_device == RecordingDevice.PROFESSIONAL_MIC:
            return "Professional recording studio", Decimal("0.90")
        elif metadata.recording_device == RecordingDevice.SURVEILLANCE:
            return "Surveillance/covert device", Decimal("0.75")
        else:
            return "Unknown source", Decimal("0.30")
    
    def _load_device_signatures(self) -> Dict:
        """Load known device signatures"""
        return {
            "VOIP-G.711": RecordingDevice.PHONE_LINE,
            "iPhone-AAC": RecordingDevice.SMARTPHONE,
            "Android-OPUS": RecordingDevice.SMARTPHONE,
            "Zoom-H6": RecordingDevice.PROFESSIONAL_MIC,
        }


# Standalone demonstration
if __name__ == "__main__":
    print("="*80)
    print("AUDIO METADATA & FORENSICS DEMONSTRATION")
    print("="*80)
    
    # Initialize extractor
    extractor = AudioMetadataExtractor()
    
    # Analyze sample audio file
    result = extractor.perform_forensic_analysis("leaked_phone_call_2025.mp3")
    
    print(f"\nAudio File: {result.audio_file}")
    print(f"Analysis Date: {result.analysis_date}")
    
    print("\n" + "="*80)
    print("AUTHENTICITY ASSESSMENT")
    print("="*80)
    print(f"Is Authentic: {result.is_authentic}")
    print(f"Authenticity Confidence: {result.authenticity_confidence:.1f}%")
    print(f"Manipulation Likelihood: {result.manipulation_likelihood:.1f}%")
    print(f"Forensic Score: {result.forensic_score:.1f}/100")
    
    print("\n" + "="*80)
    print("METADATA")
    print("="*80)
    meta = result.metadata
    print(f"Format: {meta.format} ({meta.codec.value})")
    print(f"Duration: {meta.duration_seconds}s")
    print(f"Sample Rate: {meta.sample_rate} Hz")
    print(f"Bit Rate: {meta.bit_rate // 1000} kbps")
    print(f"Channels: {meta.channels} (mono)")
    print(f"Recording Date: {meta.recording_date}")
    print(f"Recording Device: {meta.recording_device.value}")
    print(f"Device Signature: {meta.device_signature}")
    print(f"SNR: {meta.signal_to_noise_ratio} dB")
    
    print("\n" + "="*80)
    print("EDIT DETECTION")
    print("="*80)
    if meta.edit_detection:
        ed = meta.edit_detection
        print(f"Edits Detected: {ed.edits_detected}")
        print(f"Edit Count: {ed.edit_count}")
        print(f"Edit Locations:")
        for start, end in ed.edit_locations:
            print(f"  {start:.1f}s - {end:.1f}s ({(end-start):.1f}s removed)")
        print(f"\nForensic Markers:")
        for marker in ed.forensic_markers:
            print(f"  - {marker}")
    
    print("\n" + "="*80)
    print("FINDINGS & RED FLAGS")
    print("="*80)
    print("Findings:")
    for finding in result.findings:
        print(f"  - {finding}")
    print("\nRed Flags:")
    for flag in result.red_flags:
        print(f"  ! {flag}")
    
    print("\n" + "="*80)
    print("SOURCE IDENTIFICATION")
    print("="*80)
    print(f"Likely Source: {result.likely_source}")
    print(f"Source Confidence: {result.source_confidence:.1%}")
    
    print("\n" + "="*80)
    print("OSINT ASSESSMENT")
    print("="*80)
    print("Audio has been edited (3 splice points)")
    print("Approximately 1.9 seconds of content removed")
    print("Source: VOIP phone call")
    print("Recommendation: TREAT AS PARTIALLY MANIPULATED")
    print("Use Case: Can verify broad claims, but specific quotes may be out of context")
    
    print("\n" + "="*80)
    print("DEMONSTRATION COMPLETE")
    print("="*80)
