"""
Preprocessing Pipeline

Image preprocessing, video frame extraction, audio preprocessing, and file validation.
Includes de-skewing, de-noising, auto-rotation, EXIF extraction, and format standardization.
"""

import logging
import math
import os
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union, Any
from dataclasses import dataclass
from datetime import datetime

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageOps, ImageFilter
from PIL.ExifTags import TAGS
import imagehash

# Video processing
try:
    import ffmpeg
    HAS_FFMPEG = True
except ImportError:
    HAS_FFMPEG = False

# Audio processing
try:
    import librosa
    HAS_LIBROSA = True
except ImportError:
    HAS_LIBROSA = False

from ingestor.config import UniversalIngestorConfig

logger = logging.getLogger(__name__)


@dataclass
class PreprocessingResult:
    """Result of preprocessing operation."""
    
    success: bool
    input_path: str
    output_path: Optional[str] = None
    operations_applied: List[str] = None
    metadata: Dict[str, Any] = None
    error_message: Optional[str] = None
    processing_time: float = 0.0
    
    def __post_init__(self):
        if self.operations_applied is None:
            self.operations_applied = []
        if self.metadata is None:
            self.metadata = {}


class ImagePreprocessor:
    """Advanced image preprocessing with quality enhancement."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.preprocessing.image
        self.preserve_original = self.config.preserve_original
        
    def detect_and_correct_skew(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Detect and correct skew in image using Hough line detection.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Tuple of (corrected_image, skew_angle)
        """
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Apply edge detection
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            
            # Detect lines using Hough transform
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
            
            if lines is None:
                return image, 0.0
            
            # Calculate angles of detected lines
            angles = []
            for rho, theta in lines[:20]:  # Use first 20 lines
                angle = np.degrees(theta) - 90
                angles.append(angle)
            
            # Find most common angle (median)
            if not angles:
                return image, 0.0
            
            skew_angle = np.median(angles)
            
            # Only correct if angle is significant
            if abs(skew_angle) < self.config.deskew_angle_threshold:
                return image, skew_angle
            
            # Correct the skew
            height, width = image.shape[:2]
            center = (width // 2, height // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, skew_angle, 1.0)
            
            corrected = cv2.warpAffine(
                image, rotation_matrix, (width, height),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )
            
            return corrected, skew_angle
            
        except Exception as e:
            logger.warning(f"Skew correction failed: {e}")
            return image, 0.0
    
    def auto_rotate_from_exif(self, image: Image.Image) -> Tuple[Image.Image, str]:
        """
        Auto-rotate image based on EXIF orientation data.
        
        Args:
            image: PIL Image object
            
        Returns:
            Tuple of (rotated_image, operation_description)
        """
        try:
            # Get EXIF data
            if hasattr(image, '_getexif'):
                exif = image._getexif()
                if exif is not None:
                    orientation_tag = 274  # EXIF orientation tag
                    if orientation_tag in exif:
                        orientation = exif[orientation_tag]
                        
                        if orientation == 2:
                            image = image.transpose(Image.FLIP_LEFT_RIGHT)
                            return image, "flipped_horizontal"
                        elif orientation == 3:
                            image = image.rotate(180, expand=True)
                            return image, "rotated_180"
                        elif orientation == 4:
                            image = image.transpose(Image.FLIP_TOP_BOTTOM)
                            return image, "flipped_vertical"
                        elif orientation == 5:
                            image = image.transpose(Image.FLIP_LEFT_RIGHT).rotate(90, expand=True)
                            return image, "flipped_and_rotated_90"
                        elif orientation == 6:
                            image = image.rotate(270, expand=True)
                            return image, "rotated_270"
                        elif orientation == 7:
                            image = image.transpose(Image.FLIP_LEFT_RIGHT).rotate(270, expand=True)
                            return image, "flipped_and_rotated_270"
                        elif orientation == 8:
                            image = image.rotate(90, expand=True)
                            return image, "rotated_90"
            
            return image, "no_rotation_needed"
            
        except Exception as e:
            logger.warning(f"EXIF auto-rotation failed: {e}")
            return image, "rotation_failed"
    
    def denoise_image(self, image: np.ndarray) -> np.ndarray:
        """
        Apply noise reduction to image.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Denoised image
        """
        try:
            if len(image.shape) == 3:
                # Color image - use Non-local Means Denoising
                denoised = cv2.fastNlMeansDenoisingColored(
                    image, None, 
                    h=self.config.denoise_strength,
                    hColor=self.config.denoise_strength,
                    templateWindowSize=7,
                    searchWindowSize=21
                )
            else:
                # Grayscale image
                denoised = cv2.fastNlMeansDenoising(
                    image, None,
                    h=self.config.denoise_strength,
                    templateWindowSize=7,
                    searchWindowSize=21
                )
            
            return denoised
            
        except Exception as e:
            logger.warning(f"Denoising failed: {e}")
            return image
    
    def enhance_contrast_and_brightness(self, image: Image.Image) -> Image.Image:
        """
        Auto-enhance contrast and brightness.
        
        Args:
            image: PIL Image object
            
        Returns:
            Enhanced image
        """
        try:
            # Auto contrast
            if self.config.auto_contrast:
                image = ImageOps.autocontrast(image, cutoff=1)
            
            # Calculate optimal brightness/contrast adjustments
            if self.config.auto_white_balance:
                # Convert to numpy for analysis
                np_image = np.array(image)
                
                # Calculate mean brightness
                if len(np_image.shape) == 3:
                    brightness = np.mean(np_image)
                    target_brightness = 128  # Target middle gray
                    
                    if brightness < 100:  # Too dark
                        enhancer = ImageEnhance.Brightness(image)
                        image = enhancer.enhance(1.2)
                    elif brightness > 180:  # Too bright
                        enhancer = ImageEnhance.Brightness(image)
                        image = enhancer.enhance(0.8)
            
            return image
            
        except Exception as e:
            logger.warning(f"Contrast enhancement failed: {e}")
            return image
    
    def upscale_if_needed(self, image: Image.Image) -> Tuple[Image.Image, bool]:
        """
        Upscale image if resolution is below minimum.
        
        Args:
            image: PIL Image object
            
        Returns:
            Tuple of (image, was_upscaled)
        """
        try:
            width, height = image.size
            
            # Calculate current DPI (assume 72 DPI if not specified)
            dpi = image.info.get('dpi', (72, 72))[0]
            
            if dpi < self.config.min_resolution:
                # Calculate scale factor needed
                scale_factor = self.config.min_resolution / dpi
                
                # Don't upscale beyond max resolution
                max_scale = self.config.max_resolution / dpi
                scale_factor = min(scale_factor, max_scale)
                
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                
                # Use high-quality resampling
                image = image.resize((new_width, new_height), Image.LANCZOS)
                
                return image, True
            
            return image, False
            
        except Exception as e:
            logger.warning(f"Upscaling failed: {e}")
            return image, False
    
    def standardize_format(self, image: Image.Image) -> Image.Image:
        """
        Standardize image format (convert to RGB, etc.).
        
        Args:
            image: PIL Image object
            
        Returns:
            Standardized image
        """
        try:
            if self.config.convert_to_rgb and image.mode != 'RGB':
                # Handle different modes appropriately
                if image.mode in ('RGBA', 'LA'):
                    # Create white background for transparency
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    if image.mode == 'RGBA':
                        background.paste(image, mask=image.split()[-1])
                    else:
                        background.paste(image, mask=image.split()[-1])
                    image = background
                else:
                    image = image.convert('RGB')
            
            return image
            
        except Exception as e:
            logger.warning(f"Format standardization failed: {e}")
            return image
    
    def process_image(self, input_path: Path, output_path: Optional[Path] = None) -> PreprocessingResult:
        """
        Apply full preprocessing pipeline to an image.
        
        Args:
            input_path: Path to input image
            output_path: Path for output image (optional)
            
        Returns:
            PreprocessingResult object
        """
        start_time = datetime.now()
        operations = []
        
        try:
            # Load image
            with Image.open(input_path) as pil_image:
                original_image = pil_image.copy()
            
            # Auto-rotate based on EXIF
            if self.config.auto_rotate:
                original_image, rotation_op = self.auto_rotate_from_exif(original_image)
                if rotation_op != "no_rotation_needed":
                    operations.append(f"auto_rotate_{rotation_op}")
            
            # Convert to numpy for OpenCV operations
            cv_image = cv2.cvtColor(np.array(original_image), cv2.COLOR_RGB2BGR)
            
            # Deskew if enabled
            skew_angle = 0.0
            if self.config.deskew:
                cv_image, skew_angle = self.detect_and_correct_skew(cv_image)
                if abs(skew_angle) > self.config.deskew_angle_threshold:
                    operations.append(f"deskew_{skew_angle:.2f}deg")
            
            # Denoise if enabled
            if self.config.denoise:
                cv_image = self.denoise_image(cv_image)
                operations.append(f"denoise_strength_{self.config.denoise_strength}")
            
            # Convert back to PIL
            processed_image = Image.fromarray(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
            
            # Enhance contrast and brightness
            if self.config.auto_contrast or self.config.auto_white_balance:
                processed_image = self.enhance_contrast_and_brightness(processed_image)
                operations.append("auto_enhance")
            
            # Upscale if needed
            if self.config.upscale_small_images:
                processed_image, was_upscaled = self.upscale_if_needed(processed_image)
                if was_upscaled:
                    operations.append("upscale")
            
            # Standardize format
            processed_image = self.standardize_format(processed_image)
            if processed_image.mode == 'RGB' and original_image.mode != 'RGB':
                operations.append("convert_to_rgb")
            
            # Save processed image
            if output_path:
                output_path.parent.mkdir(parents=True, exist_ok=True)
                processed_image.save(output_path, quality=95, optimize=True)
                saved_path = str(output_path)
            else:
                saved_path = None
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Collect metadata
            metadata = {
                'original_size': original_image.size,
                'processed_size': processed_image.size,
                'original_mode': original_image.mode,
                'processed_mode': processed_image.mode,
                'skew_angle_corrected': skew_angle,
                'operations_count': len(operations),
                'file_size_before': input_path.stat().st_size,
                'file_size_after': output_path.stat().st_size if output_path and output_path.exists() else None
            }
            
            return PreprocessingResult(
                success=True,
                input_path=str(input_path),
                output_path=saved_path,
                operations_applied=operations,
                metadata=metadata,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Image preprocessing failed for {input_path}: {e}")
            
            return PreprocessingResult(
                success=False,
                input_path=str(input_path),
                error_message=str(e),
                processing_time=processing_time
            )


class VideoPreprocessor:
    """Video frame extraction and preprocessing."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config.preprocessing.video
        self.image_preprocessor = ImagePreprocessor(config)
    
    def extract_frames(self, video_path: Path, output_dir: Path) -> PreprocessingResult:
        """
        Extract frames from video with deduplication.
        
        Args:
            video_path: Path to video file
            output_dir: Directory to save extracted frames
            
        Returns:
            PreprocessingResult object
        """
        start_time = datetime.now()
        operations = []
        
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Open video
            cap = cv2.VideoCapture(str(video_path))
            
            if not cap.isOpened():
                raise ValueError(f"Cannot open video: {video_path}")
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            
            # Calculate frame extraction parameters
            if self.config.extract_keyframes_only and HAS_FFMPEG:
                # Use ffmpeg for keyframe extraction (more efficient)
                extracted_frames = self._extract_keyframes_ffmpeg(video_path, output_dir)
            else:
                # Manual frame extraction
                extracted_frames = self._extract_frames_manual(cap, output_dir, fps)
            
            cap.release()
            
            # Deduplicate frames if enabled
            if self.config.deduplicate_frames and extracted_frames:
                unique_frames = self._deduplicate_frames(extracted_frames)
                operations.append(f"deduplicated_{len(extracted_frames)-len(unique_frames)}_frames")
                extracted_frames = unique_frames
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            metadata = {
                'video_fps': fps,
                'video_duration_seconds': duration,
                'total_video_frames': total_frames,
                'extracted_frame_count': len(extracted_frames),
                'extraction_rate': len(extracted_frames) / max(total_frames, 1),
                'frame_paths': extracted_frames[:100]  # Limit for JSON serialization
            }
            
            return PreprocessingResult(
                success=True,
                input_path=str(video_path),
                output_path=str(output_dir),
                operations_applied=operations + [f"extracted_{len(extracted_frames)}_frames"],
                metadata=metadata,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Video preprocessing failed for {video_path}: {e}")
            
            return PreprocessingResult(
                success=False,
                input_path=str(video_path),
                error_message=str(e),
                processing_time=processing_time
            )
    
    def _extract_frames_manual(self, cap: cv2.VideoCapture, output_dir: Path, fps: float) -> List[str]:
        """Manually extract frames from video."""
        extracted_frames = []
        frame_count = 0
        saved_count = 0
        
        # Calculate frame skip interval
        frame_interval = max(1, int(fps * self.config.frame_sample_rate))
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Skip frames based on sample rate
            if frame_count % frame_interval == 0:
                # Check resolution limits
                height, width = frame.shape[:2]
                
                if (height >= self.config.min_frame_resolution and 
                    height <= self.config.max_frame_resolution):
                    
                    # Save frame
                    frame_filename = f"frame_{saved_count:06d}.jpg"
                    frame_path = output_dir / frame_filename
                    
                    cv2.imwrite(str(frame_path), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    extracted_frames.append(str(frame_path))
                    saved_count += 1
                    
                    # Limit total frames
                    if saved_count >= self.config.max_frames_per_video:
                        break
            
            frame_count += 1
        
        return extracted_frames
    
    def _extract_keyframes_ffmpeg(self, video_path: Path, output_dir: Path) -> List[str]:
        """Extract keyframes using ffmpeg (more efficient)."""
        if not HAS_FFMPEG:
            raise ValueError("ffmpeg-python not available")
        
        try:
            # Use ffmpeg to extract keyframes
            output_pattern = str(output_dir / "keyframe_%06d.jpg")
            
            stream = ffmpeg.input(str(video_path))
            stream = ffmpeg.filter(stream, 'select', 'eq(pict_type,I)')
            stream = ffmpeg.output(stream, output_pattern, vsync='vfr', q=2)
            ffmpeg.run(stream, quiet=True, overwrite_output=True)
            
            # Collect extracted frame paths
            extracted_frames = sorted([
                str(f) for f in output_dir.glob("keyframe_*.jpg")
            ])
            
            # Limit number of frames
            if len(extracted_frames) > self.config.max_frames_per_video:
                # Keep evenly distributed frames
                indices = np.linspace(0, len(extracted_frames)-1, 
                                    self.config.max_frames_per_video, dtype=int)
                extracted_frames = [extracted_frames[i] for i in indices]
                
                # Remove unused frames
                all_frames = list(output_dir.glob("keyframe_*.jpg"))
                for frame_path in all_frames:
                    if str(frame_path) not in extracted_frames:
                        frame_path.unlink()
            
            return extracted_frames
            
        except Exception as e:
            logger.warning(f"ffmpeg keyframe extraction failed: {e}")
            return []
    
    def _deduplicate_frames(self, frame_paths: List[str]) -> List[str]:
        """Remove duplicate frames using perceptual hashing."""
        if not frame_paths:
            return []
        
        unique_frames = []
        seen_hashes = set()
        
        for frame_path in frame_paths:
            try:
                # Calculate perceptual hash
                with Image.open(frame_path) as img:
                    img_hash = imagehash.dhash(img)
                
                # Check if similar frame already exists
                is_duplicate = False
                for seen_hash in seen_hashes:
                    if abs(img_hash - seen_hash) < (1 - self.config.similarity_threshold) * 64:
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    unique_frames.append(frame_path)
                    seen_hashes.add(img_hash)
                else:
                    # Remove duplicate frame
                    Path(frame_path).unlink()
                    
            except Exception as e:
                logger.warning(f"Error processing frame {frame_path}: {e}")
                continue
        
        return unique_frames


class AudioPreprocessor:
    """Audio preprocessing and analysis."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
    
    def extract_audio_features(self, audio_path: Path) -> PreprocessingResult:
        """
        Extract audio features and metadata.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            PreprocessingResult with audio features
        """
        if not HAS_LIBROSA:
            return PreprocessingResult(
                success=False,
                input_path=str(audio_path),
                error_message="librosa not available for audio processing"
            )
        
        start_time = datetime.now()
        
        try:
            # Load audio file
            y, sr = librosa.load(str(audio_path), sr=None)
            
            # Extract basic features
            duration = librosa.duration(y=y, sr=sr)
            tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
            zero_crossing_rate = librosa.feature.zero_crossing_rate(y)[0]
            
            # MFCCs
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            metadata = {
                'duration_seconds': float(duration),
                'sample_rate': int(sr),
                'tempo_bpm': float(tempo),
                'beat_count': len(beats),
                'spectral_centroid_mean': float(np.mean(spectral_centroids)),
                'spectral_rolloff_mean': float(np.mean(spectral_rolloff)),
                'zero_crossing_rate_mean': float(np.mean(zero_crossing_rate)),
                'mfcc_features': mfccs.tolist()[:5]  # First 5 MFCCs for storage
            }
            
            return PreprocessingResult(
                success=True,
                input_path=str(audio_path),
                operations_applied=["audio_feature_extraction"],
                metadata=metadata,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Audio preprocessing failed for {audio_path}: {e}")
            
            return PreprocessingResult(
                success=False,
                input_path=str(audio_path),
                error_message=str(e),
                processing_time=processing_time
            )


class PreprocessingPipeline:
    """Main preprocessing pipeline coordinator."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
        self.image_preprocessor = ImagePreprocessor(config)
        self.video_preprocessor = VideoPreprocessor(config)
        self.audio_preprocessor = AudioPreprocessor(config)
        
        # File type mapping
        self.image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp'}
        self.video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv'}
        self.audio_extensions = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'}
    
    def process_file(self, input_path: Path, output_dir: Optional[Path] = None) -> PreprocessingResult:
        """
        Process a file using appropriate preprocessor.
        
        Args:
            input_path: Path to input file
            output_dir: Directory for output files
            
        Returns:
            PreprocessingResult object
        """
        file_ext = input_path.suffix.lower()
        
        if output_dir is None:
            output_dir = input_path.parent / "preprocessed"
        
        try:
            if file_ext in self.image_extensions:
                output_path = output_dir / f"processed_{input_path.name}"
                return self.image_preprocessor.process_image(input_path, output_path)
            
            elif file_ext in self.video_extensions:
                frame_output_dir = output_dir / f"frames_{input_path.stem}"
                return self.video_preprocessor.extract_frames(input_path, frame_output_dir)
            
            elif file_ext in self.audio_extensions:
                return self.audio_preprocessor.extract_audio_features(input_path)
            
            else:
                return PreprocessingResult(
                    success=False,
                    input_path=str(input_path),
                    error_message=f"Unsupported file type: {file_ext}"
                )
                
        except Exception as e:
            logger.error(f"Preprocessing failed for {input_path}: {e}")
            return PreprocessingResult(
                success=False,
                input_path=str(input_path),
                error_message=str(e)
            )


if __name__ == "__main__":
    # Test the preprocessing pipeline
    from ingestor.config import load_config
    
    config = load_config()
    pipeline = PreprocessingPipeline(config)
    
    # Test with sample files if available
    test_dir = Path("./test_input")
    if test_dir.exists():
        print("🔧 Testing preprocessing pipeline...")
        
        for file_path in test_dir.iterdir():
            if file_path.is_file():
                print(f"\n📄 Processing {file_path.name}...")
                result = pipeline.process_file(file_path)
                
                if result.success:
                    print(f"  ✅ Success: {len(result.operations_applied)} operations applied")
                    print(f"  ⏱️  Processing time: {result.processing_time:.2f}s")
                    if result.metadata:
                        print(f"  📊 Metadata keys: {list(result.metadata.keys())}")
                else:
                    print(f"  ❌ Failed: {result.error_message}")
        
        print("\n✅ Preprocessing tests complete")
    else:
        print("❌ Test directory not found, create ./test_input with files to test")