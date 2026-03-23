"""
Audio Intelligence Module

Provides audio/speech analysis capabilities for OSINT operations.
Based on Trummer I. "Data Analysis with LLMs: Text, tables, images and sound" (2025)

Key Capabilities:
- Speech-to-text transcription (Whisper API)
- Audio metadata extraction and forensics
- Voice analysis and speaker identification
- LLM-based table extraction from documents
- Integration with Political and Financial Intelligence modules

Use Cases:
- Political speech analysis
- Earnings call transcription
- Voice stress detection
- Audio authenticity verification
- Document table extraction

Author: Veritaxis OSINT Suite
Date: November 2025
Source: Trummer 2025 (233 pages, Chapter 7: Audio Data Analysis)
"""

# Speech Transcription
from .speech_transcription import (
    SpeechTranscriber,
    TranscriptionResult,
    SpeakerSegment,
    AudioFormat,
    LanguageCode,
    TranscriptionQuality,
)

# Audio Metadata
from .audio_metadata import (
    AudioMetadataExtractor,
    AudioMetadata,
    AudioCodec,
    RecordingDevice,
    EditDetection,
    ForensicAnalysis,
)

# Voice Analysis
from .voice_analysis import (
    VoiceAnalyzer,
    VoiceProfile,
    EmotionDetection,
    StressAnalysis,
    SpeakerVerification,
    AuthenticityAssessment,
    VoiceEmotion,
    StressLevel,
)

# Table Extraction
from .table_extraction import (
    LLMTableExtractor,
    ExtractedTable,
    TableStructure,
    CellData,
    TableType,
    ExtractionConfidence,
)

# Integration
from .integration import (
    AudioIntelligenceIntegrator,
    PoliticalSpeechAnalyzer,
    FinancialAudioAnalyzer,
    AudioOSINTEngine,
)

__all__ = [
    # Speech Transcription
    "SpeechTranscriber",
    "TranscriptionResult",
    "SpeakerSegment",
    "AudioFormat",
    "LanguageCode",
    "TranscriptionQuality",
    
    # Audio Metadata
    "AudioMetadataExtractor",
    "AudioMetadata",
    "AudioCodec",
    "RecordingDevice",
    "EditDetection",
    "ForensicAnalysis",
    
    # Voice Analysis
    "VoiceAnalyzer",
    "VoiceProfile",
    "EmotionDetection",
    "StressAnalysis",
    "SpeakerVerification",
    "AuthenticityAssessment",
    "VoiceEmotion",
    "StressLevel",
    
    # Table Extraction
    "LLMTableExtractor",
    "ExtractedTable",
    "TableStructure",
    "CellData",
    "TableType",
    "ExtractionConfidence",
    
    # Integration
    "AudioIntelligenceIntegrator",
    "PoliticalSpeechAnalyzer",
    "FinancialAudioAnalyzer",
    "AudioOSINTEngine",
]

__version__ = "1.0.0"
__author__ = "Veritaxis OSINT Suite"
__source__ = "Trummer I. 2025 - Data Analysis with LLMs"
