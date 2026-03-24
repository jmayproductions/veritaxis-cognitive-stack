"""
MaySkull Video Processor

Video processing with frame extraction and multimodal analysis.
"""

from typing import Any, Optional, Dict, List
from uuid import UUID
import logging
import time

import numpy as np

from .modal_processor import ModalProcessor
from .modality import ModalityType, ModalityCapability
from .schemas import (
    ProcessedModal,
    ModalEmbedding,
    ModalityMetadata,
    ModalityConfig
)

logger = logging.getLogger(__name__)


class VideoProcessor(ModalProcessor):
    """
    Video processor with frame extraction and temporal analysis.
    
    Capabilities:
    - Frame extraction at specified FPS
    - Video metadata extraction
    - Temporal segmentation
    - Multi-frame embeddings
    - (Optional) Audio track extraction
    """
    
    def __init__(
        self,
        config: Optional[ModalityConfig] = None,
        modality_type: ModalityType = ModalityType.VIDEO
    ):
        super().__init__(config, modality_type)
        
        self._capabilities = {
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.SEGMENT,
            ModalityCapability.EXTRACT_FEATURES,
            ModalityCapability.COMPRESS,
            ModalityCapability.GENERATE_SUMMARY,
        }
        
        # Supported formats
        self.supported_formats = {
            'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv'
        }
        
        self._image_processor = None
    
    def initialize(self) -> bool:
        """Initialize video processing capabilities"""
        if self._initialized:
            return True
        
        try:
            # Try to import cv2 for video processing
            try:
                import cv2
                logger.info("OpenCV available for video processing")
            except ImportError:
                logger.warning("OpenCV not installed, video processing limited")
            
            # Initialize image processor for frame embeddings
            try:
                from .image_processor import ImageProcessor
                self._image_processor = ImageProcessor(config=self.config)
                self._image_processor.initialize()
                logger.info("Image processor initialized for frame analysis")
            except Exception as e:
                logger.warning(f"Failed to initialize image processor: {e}")
            
            self._initialized = True
            logger.info("Video processor initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize video processor: {e}")
            return False
    
    def can_process(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata] = None
    ) -> bool:
        """Check if data can be processed as video"""
        # Check if file path
        if isinstance(data, str):
            ext = data.lower().split('.')[-1]
            return ext in self.supported_formats
        
        # Check if bytes
        if isinstance(data, bytes):
            return True
        
        # Check metadata
        if metadata:
            return metadata.modality_type == ModalityType.VIDEO
        
        return False
    
    def process(
        self,
        data: Any,
        input_id: UUID,
        metadata: Optional[ModalityMetadata] = None
    ) -> ProcessedModal:
        """Process video and extract features"""
        start_time = time.time()
        
        result = ProcessedModal(
            input_id=input_id,
            modality_type=ModalityType.VIDEO,
            processor_name="VideoProcessor",
            processor_version="1.0",
            gpu_used=False
        )
        
        try:
            # Validate input
            is_valid, error_msg = self.validate_input(data, metadata)
            if not is_valid:
                result.errors.append(f"Validation failed: {error_msg}")
                return result
            
            # Extract frames
            frames, fps = self._extract_frames(data)
            if not frames:
                result.errors.append("Failed to extract video frames")
                return result
            
            # Extract features
            result.features = self.extract_features(frames, fps)
            
            # Generate embedding from frames
            embedding = self.embed(frames)
            if embedding:
                result.embedding = embedding
            else:
                result.warnings.append("Failed to generate embedding")
            
            # Segment video
            try:
                segments = self._segment_video(frames, fps)
                result.segments = segments
            except Exception as e:
                result.warnings.append(f"Segmentation failed: {e}")
            
        except Exception as e:
            logger.error(f"Error processing video: {e}")
            result.errors.append(str(e))
        
        result.processing_time_ms = (time.time() - start_time) * 1000
        return result
    
    def embed(self, data: Any) -> Optional[ModalEmbedding]:
        """Generate video embedding from frames"""
        if not self._initialized:
            if not self.initialize():
                return None
        
        try:
            # Extract frames if needed
            if isinstance(data, list):
                frames = data
            else:
                frames, _ = self._extract_frames(data)
            
            if not frames:
                return None
            
            # Generate embeddings for each frame
            if self._image_processor:
                frame_embeddings = []
                
                for frame in frames[:self.config.video_max_frames]:
                    emb = self._image_processor.embed(frame)
                    if emb:
                        frame_embeddings.append(emb.vector)
                
                if frame_embeddings:
                    # Average frame embeddings
                    embedding_vector = np.mean(frame_embeddings, axis=0)
                    
                    return ModalEmbedding(
                        modality_type=ModalityType.VIDEO,
                        vector=embedding_vector,
                        dimension=len(embedding_vector),
                        model_name="video-frame-average",
                        model_version="1.0",
                        normalized=False,
                        metadata={'num_frames': len(frame_embeddings)}
                    ).normalize()
            
            # Dummy embedding
            logger.warning("Using dummy video embedding")
            embedding_vector = np.random.randn(512) * 0.1
            
            return ModalEmbedding(
                modality_type=ModalityType.VIDEO,
                vector=embedding_vector,
                dimension=len(embedding_vector),
                model_name="dummy",
                model_version="1.0",
                normalized=False
            )
            
        except Exception as e:
            logger.error(f"Failed to generate video embedding: {e}")
            return None
    
    def extract_features(
        self,
        frames: List[np.ndarray],
        fps: float
    ) -> Dict[str, Any]:
        """Extract video features"""
        try:
            if not frames:
                return {}
            
            duration = len(frames) / fps if fps > 0 else 0
            
            features = {
                'num_frames': len(frames),
                'fps': fps,
                'duration_seconds': duration,
                'frame_width': frames[0].shape[1] if frames else 0,
                'frame_height': frames[0].shape[0] if frames else 0,
                'frame_channels': frames[0].shape[2] if len(frames[0].shape) > 2 else 1,
            }
            
            # Motion analysis (simple frame difference)
            if len(frames) > 1:
                frame_diffs = []
                for i in range(len(frames) - 1):
                    diff = np.mean(np.abs(
                        frames[i+1].astype(float) - frames[i].astype(float)
                    ))
                    frame_diffs.append(diff)
                
                features['mean_motion'] = float(np.mean(frame_diffs))
                features['max_motion'] = float(np.max(frame_diffs))
            
            return features
            
        except Exception as e:
            logger.error(f"Failed to extract video features: {e}")
            return {}
    
    def _extract_frames(
        self,
        data: Any
    ) -> tuple[List[np.ndarray], float]:
        """Extract frames from video"""
        try:
            import cv2
            
            # Open video
            if isinstance(data, str):
                cap = cv2.VideoCapture(data)
            elif isinstance(data, bytes):
                # Write to temp file
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
                    f.write(data)
                    temp_path = f.name
                cap = cv2.VideoCapture(temp_path)
            else:
                logger.error(f"Unsupported video data type: {type(data)}")
                return [], 0.0
            
            if not cap.isOpened():
                logger.error("Failed to open video")
                return [], 0.0
            
            # Get video properties
            video_fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Calculate frame skip
            target_fps = self.config.video_fps
            frame_skip = max(1, int(video_fps / target_fps))
            
            # Extract frames
            frames = []
            frame_count = 0
            
            while len(frames) < self.config.video_max_frames:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if frame_count % frame_skip == 0:
                    # Convert BGR to RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frames.append(frame_rgb)
                
                frame_count += 1
            
            cap.release()
            
            logger.info(f"Extracted {len(frames)} frames from video")
            return frames, video_fps
            
        except ImportError:
            logger.error("OpenCV not installed, cannot extract video frames")
            return [], 0.0
        except Exception as e:
            logger.error(f"Failed to extract video frames: {e}")
            return [], 0.0
    
    def _segment_video(
        self,
        frames: List[np.ndarray],
        fps: float
    ) -> List[Dict[str, Any]]:
        """Segment video into temporal segments based on motion"""
        segments = []
        
        if len(frames) < 2:
            return segments
        
        try:
            # Simple segmentation based on motion
            segment_start = 0
            threshold = 10.0  # Motion threshold
            
            for i in range(1, len(frames)):
                motion = np.mean(np.abs(
                    frames[i].astype(float) - frames[i-1].astype(float)
                ))
                
                # High motion indicates scene change
                if motion > threshold:
                    segments.append({
                        'start_frame': segment_start,
                        'end_frame': i - 1,
                        'start_time_seconds': segment_start / fps,
                        'end_time_seconds': (i - 1) / fps,
                        'num_frames': i - segment_start,
                    })
                    segment_start = i
            
            # Add final segment
            segments.append({
                'start_frame': segment_start,
                'end_frame': len(frames) - 1,
                'start_time_seconds': segment_start / fps,
                'end_time_seconds': (len(frames) - 1) / fps,
                'num_frames': len(frames) - segment_start,
            })
            
            return segments
            
        except Exception as e:
            logger.error(f"Video segmentation failed: {e}")
            return []
    
    def cleanup(self):
        """Cleanup video processing resources"""
        if self._image_processor:
            self._image_processor.cleanup()
        super().cleanup()
