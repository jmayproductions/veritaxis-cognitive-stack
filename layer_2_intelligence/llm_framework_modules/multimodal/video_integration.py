"""
Video Processing Integration

Connects video frame extraction to multimodal RAG with:
- Frame extraction from videos
- Temporal analysis
- Scene detection
- Video captioning
- Frame-level search
"""

import asyncio
from typing import Union, Dict, Any, Optional, List, Tuple
from pathlib import Path
import logging

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logging.warning("OpenCV not available - install: pip install opencv-python")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

from modules.multimodal.vision_encoders import VisionEncoder, get_vision_encoder
from modules.multimodal.multimodal_rag import MultimodalRAG
from security.tenant_context import TenantContext, requires_tenant


logger = logging.getLogger(__name__)


class VideoProcessor:
    """
    Video processing for multimodal RAG
    
    Features:
    - Extract frames at intervals or keyframes
    - Scene detection
    - Frame captioning
    - Temporal embeddings
    - Video summarization
    """
    
    def __init__(
        self,
        vision_encoder: str = "clip",
        frame_interval: float = 1.0,
        max_frames: int = 100
    ):
        """
        Initialize video processor
        
        Args:
            vision_encoder: Vision encoder type (clip or blip)
            frame_interval: Seconds between frames
            max_frames: Maximum frames to extract
        """
        if not CV2_AVAILABLE:
            raise ImportError("opencv-python required. Install: pip install opencv-python")
        
        self.frame_interval = frame_interval
        self.max_frames = max_frames
        self._vision_encoder: Optional[VisionEncoder] = None
        self._vision_encoder_type = vision_encoder
    
    @property
    def vision_encoder(self) -> VisionEncoder:
        """Lazy-load vision encoder"""
        if self._vision_encoder is None:
            self._vision_encoder = get_vision_encoder(self._vision_encoder_type)
        return self._vision_encoder
    
    def extract_frames(
        self,
        video_path: Union[str, Path],
        method: str = "interval"
    ) -> List[Dict[str, Any]]:
        """
        Extract frames from video
        
        Args:
            video_path: Path to video file
            method: Extraction method ("interval", "keyframes", "uniform")
            
        Returns:
            List of frames with metadata
        """
        video_path = str(video_path)
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        logger.info(f"[INFO] Video: {total_frames} frames, {fps} fps, {duration:.2f}s")
        
        frames = []
        
        if method == "interval":
            frames = self._extract_interval_frames(cap, fps)
        elif method == "uniform":
            frames = self._extract_uniform_frames(cap, total_frames)
        elif method == "keyframes":
            frames = self._extract_keyframes(cap)
        else:
            raise ValueError(f"Unknown extraction method: {method}")
        
        cap.release()
        
        logger.info(f"[OK] Extracted {len(frames)} frames")
        return frames
    
    def _extract_interval_frames(
        self,
        cap: cv2.VideoCapture,
        fps: float
    ) -> List[Dict[str, Any]]:
        """Extract frames at fixed intervals"""
        frames = []
        frame_skip = int(fps * self.frame_interval)
        frame_count = 0
        
        while len(frames) < self.max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_skip == 0:
                timestamp = frame_count / fps
                frames.append({
                    "frame_index": frame_count,
                    "timestamp": timestamp,
                    "image": frame
                })
            
            frame_count += 1
        
        return frames
    
    def _extract_uniform_frames(
        self,
        cap: cv2.VideoCapture,
        total_frames: int
    ) -> List[Dict[str, Any]]:
        """Extract uniformly distributed frames"""
        frames = []
        step = max(1, total_frames // self.max_frames)
        
        for i in range(0, total_frames, step):
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            
            if ret:
                fps = cap.get(cv2.CAP_PROP_FPS)
                timestamp = i / fps if fps > 0 else 0
                
                frames.append({
                    "frame_index": i,
                    "timestamp": timestamp,
                    "image": frame
                })
            
            if len(frames) >= self.max_frames:
                break
        
        return frames
    
    def _extract_keyframes(
        self,
        cap: cv2.VideoCapture
    ) -> List[Dict[str, Any]]:
        """
        Extract keyframes using scene detection
        
        Uses frame difference to detect scene changes
        """
        frames = []
        prev_frame = None
        frame_count = 0
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Scene change threshold
        threshold = 30.0
        
        while len(frames) < self.max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert to grayscale for comparison
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Check if this is a scene change
            is_keyframe = False
            if prev_frame is None:
                is_keyframe = True  # First frame
            else:
                # Calculate frame difference
                diff = cv2.absdiff(gray, prev_frame)
                mean_diff = np.mean(diff)
                
                if mean_diff > threshold:
                    is_keyframe = True
            
            if is_keyframe:
                timestamp = frame_count / fps if fps > 0 else 0
                frames.append({
                    "frame_index": frame_count,
                    "timestamp": timestamp,
                    "image": frame,
                    "keyframe": True
                })
            
            prev_frame = gray
            frame_count += 1
        
        return frames
    
    async def process_video_frames(
        self,
        frames: List[Dict[str, Any]],
        caption: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Process extracted frames with vision encoder
        
        Args:
            frames: List of frames from extract_frames()
            caption: Whether to generate captions
            
        Returns:
            Frames with embeddings and captions
        """
        processed_frames = []
        
        for frame_data in frames:
            frame_img = frame_data["image"]
            
            # Generate embedding
            embedding = await self.vision_encoder.encode(frame_img)
            
            # Generate caption if requested
            frame_caption = None
            if caption:
                frame_caption = await self.vision_encoder.caption(frame_img)
            
            processed_frames.append({
                **frame_data,
                "embedding": embedding.tolist() if NUMPY_AVAILABLE else embedding,
                "caption": frame_caption
            })
        
        return processed_frames


class VideoMultimodalAdapter:
    """
    Adapter to integrate video processing with multimodal RAG
    """
    
    def __init__(
        self,
        multimodal_rag: Optional[MultimodalRAG] = None,
        video_processor: Optional[VideoProcessor] = None
    ):
        """
        Initialize video-multimodal adapter
        
        Args:
            multimodal_rag: Existing MultimodalRAG instance
            video_processor: Existing VideoProcessor instance
        """
        self.mm_rag = multimodal_rag or MultimodalRAG()
        self.video_processor = video_processor or VideoProcessor()
    
    @requires_tenant
    async def process_and_index_video(
        self,
        video_path: Union[str, Path],
        metadata: Optional[Dict[str, Any]] = None,
        collection: str = "default",
        extraction_method: str = "interval"
    ) -> Dict[str, Any]:
        """
        Extract frames from video and index in multimodal RAG
        
        Args:
            video_path: Path to video file
            metadata: Optional metadata
            collection: RAG collection name
            extraction_method: Frame extraction method
            
        Returns:
            Processing statistics
        """
        tenant = TenantContext.require()
        
        logger.info(f"[INFO] Processing video: {video_path}")
        
        # Extract frames
        frames = self.video_processor.extract_frames(
            video_path=video_path,
            method=extraction_method
        )
        
        # Process frames with vision encoder
        processed_frames = await self.video_processor.process_video_frames(
            frames=frames,
            caption=True
        )
        
        # Index each frame
        indexed_count = 0
        for frame_data in processed_frames:
            frame_metadata = {
                "source": str(video_path),
                "frame_index": frame_data["frame_index"],
                "timestamp": frame_data["timestamp"],
                "keyframe": frame_data.get("keyframe", False),
                **(metadata or {})
            }
            
            # Use caption as searchable text
            caption = frame_data.get("caption", "Video frame")
            
            # Ingest via multimodal RAG
            await self.mm_rag.ingest_image(
                image_path=video_path,  # Reference video path
                caption=caption,
                metadata=frame_metadata,
                collection=collection
            )
            
            indexed_count += 1
        
        stats = {
            "video_path": str(video_path),
            "frames_extracted": len(frames),
            "frames_indexed": indexed_count,
            "extraction_method": extraction_method
        }
        
        logger.info(f"[OK] Indexed video: {stats}")
        return stats
    
    @requires_tenant
    async def search_video_frames(
        self,
        query: str,
        collection: str = "default",
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search video frames by content
        
        Args:
            query: Search query
            collection: RAG collection name
            top_k: Number of results
            
        Returns:
            Matching video frames
        """
        # Search with image modality filter
        results = await self.mm_rag.search_multimodal(
            query=query,
            collection=collection,
            modality="image",
            top_k=top_k,
            filters={"source": "*.mp4|*.avi|*.mov"}  # Filter to video sources
        )
        
        return results


# Convenience functions
async def process_video(
    video_path: Union[str, Path],
    tenant_id: str,
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to process and index video
    
    Args:
        video_path: Path to video file
        tenant_id: Tenant ID
        **kwargs: Additional processing arguments
        
    Returns:
        Processing statistics
    """
    from security.tenant_context import TenantIdentity
    
    tenant = TenantIdentity(tenant_id=tenant_id)
    adapter = VideoMultimodalAdapter()
    
    with TenantContext.activate(tenant):
        return await adapter.process_and_index_video(
            video_path=video_path,
            **kwargs
        )
