"""
Multimodal Tools

High-level tools for vision, audio, and video processing.

This module provides:
- Vision tools: OCR, object detection, image analysis
- Audio tools: Transcription, TTS, audio analysis
- Video tools: Frame extraction, scene detection, video analysis
- Modal conversion: Concrete implementations for modality conversions

Example:
    from mayskull.tools.multimodal import VisionTools, AudioTools, VideoTools
    
    # Vision tools
    vision = VisionTools()
    ocr_result = vision.extract_text(image_bytes)
    print(ocr_result.text)
    
    objects = vision.detect_objects(image_bytes)
    for obj in objects:
        print(f"{obj.label}: {obj.confidence:.2f}")
    
    analysis = vision.analyze_image(image_bytes)
    print(f"Scene: {analysis.scene}")
    
    # Audio tools
    audio = AudioTools()
    transcription = audio.transcribe(audio_bytes)
    print(transcription.text)
    
    speech = audio.synthesize("Hello world")
    
    # Video tools
    video = VideoTools()
    frames = video.extract_frames(video_bytes, fps=1)
    scenes = video.detect_scenes(video_bytes)
    
    # Modal conversion
    from mayskull.tools.multimodal import ModalityConverter
    
    converter = ModalityConverter()
    result = converter.image_to_text(image_bytes)
    print(result.text)
"""

from .vision_tools import (
    VisionTools,
    ImageAnalysis,
    OCRResult,
    DetectedObject,
    BoundingBox,
    ImageFormat,
    DetectionConfidence
)

from .audio_tools import (
    AudioTools,
    AudioAnalysis,
    TranscriptionResult,
    TranscriptionSegment,
    SpeakerInfo,
    AudioFormat,
    AudioQuality,
    SpeakerGender
)

from .video_tools import (
    VideoTools,
    VideoAnalysis,
    VideoFrame,
    VideoSegment,
    VideoMetadata,
    SceneDetection,
    VideoFormat,
    FrameType
)

from .modal_conversion import (
    ModalityConverter,
    ConversionConfig,
    ConversionOutput
)


__all__ = [
    # Vision Tools
    "VisionTools",
    "ImageAnalysis",
    "OCRResult",
    "DetectedObject",
    "BoundingBox",
    "ImageFormat",
    "DetectionConfidence",
    
    # Audio Tools
    "AudioTools",
    "AudioAnalysis",
    "TranscriptionResult",
    "TranscriptionSegment",
    "SpeakerInfo",
    "AudioFormat",
    "AudioQuality",
    "SpeakerGender",
    
    # Video Tools
    "VideoTools",
    "VideoAnalysis",
    "VideoFrame",
    "VideoSegment",
    "VideoMetadata",
    "SceneDetection",
    "VideoFormat",
    "FrameType",
    
    # Modal Conversion
    "ModalityConverter",
    "ConversionConfig",
    "ConversionOutput",
]


# Version info
__version__ = "1.0.0"
__author__ = "MaySkull Core Team"
__description__ = "Multimodal processing tools for MaySkull"
