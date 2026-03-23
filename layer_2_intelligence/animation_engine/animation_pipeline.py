"""
Unified Animation Pipeline Orchestrator

Provides centralized coordination of animation analysis components with:
- Parallel processing
- Standardized metadata schemas
- Input validation
- Advanced principle detection
- Real-time API endpoints
"""

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Union
import asyncio
import logging
from enum import Enum
from pydantic import BaseModel, validator
import numpy as np
from fastapi import FastAPI, HTTPException

try:
    from scripts.animation.choreography.dance_factory import DanceFactory, AnimationSequence
except ImportError:
    # Fallback stubs if scripts.animation not available
    class DanceFactory:
        @staticmethod
        def create_sequence(name, frames):
            return {"name": name, "frames": frames}
    
    class AnimationSequence:
        def __init__(self, frames):
            self.frames = frames

try:
    from loop_verifier import LoopVerifier, LoopMetrics
except ImportError:
    class LoopVerifier:
        pass
    class LoopMetrics:
        pass

try:
    from hue_ramp_engine import HueRampEngine, PaletteProfile
except ImportError:
    class HueRampEngine:
        pass
    class PaletteProfile:
        pass

try:
    from game_view_projection_system import GameViewProjectionSystem, ViewAngle
except ImportError:
    class GameViewProjectionSystem:
        pass
    class ViewAngle:
        pass

try:
    from loop_cycle_engine import LoopCycleEngine, AnimationMetadata, CaptionComponents
except ImportError:
    from codebase.loop_cycle_engine import LoopCycleEngine
    class AnimationMetadata:
        pass
    class CaptionComponents:
        pass

# Enhanced metadata schemas with validation
class QualityTier(str, Enum):
    MASTERPIECE = "masterpiece"
    HIGH = "high_quality" 
    MEDIUM = "medium_quality"
    LOW = "low_quality"

class ViewAngleEnum(str, Enum):
    FRONT = "front"
    BACK = "back"
    LEFT = "left"
    RIGHT = "right"
    THREE_QUARTER = "three_quarter"

class ValidationMetadata(BaseModel):
    frame_count: int
    fps: float
    resolution: Tuple[int, int]
    color_depth: int
    file_integrity: bool
    warnings: List[str]

    @validator('frame_count')
    def validate_frame_count(cls, v):
        if v < 1:
            raise ValueError("Frame count must be positive")
        return v

    @validator('fps')
    def validate_fps(cls, v):
        if v <= 0 or v > 120:
            raise ValueError("FPS must be between 0 and 120")
        return v

class PrincipleScores(BaseModel):
    squash_stretch: float
    anticipation: float
    follow_through: float
    arcs: float
    secondary_action: float
    timing: float
    
    @validator('*')
    def validate_scores(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("Principle scores must be between 0 and 1")
        return v

class ExtendedMetadata(BaseModel):
    """Enhanced metadata with strict validation"""
    animation_type: str
    view_angle: ViewAngleEnum
    validation: ValidationMetadata
    quality_tier: QualityTier
    principles: PrincipleScores
    confidence: float
    style_markers: Dict[str, float]
    review_required: bool

class PrincipleAnalyzer:
    """Advanced animation principle detection"""
    
    def __init__(self):
        self.motion_threshold = 0.1
        self.setup_logging()

    def setup_logging(self):
        logging.basicConfig(
            filename='principle_analyzer.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    def analyze_squash_stretch(
        self, 
        frames: List[np.ndarray]
    ) -> Tuple[float, List[str]]:
        """
        Detect squash and stretch by analyzing scale changes
        """
        try:
            heights = []
            widths = []
            suggestions = []
            
            # Calculate frame dimensions over time
            for frame in frames:
                h, w = frame.shape[:2]
                heights.append(h)
                widths.append(w)
            
            # Analyze scale changes
            height_changes = np.diff(heights)
            width_changes = np.diff(widths)
            
            max_scale_change = max(
                np.max(np.abs(height_changes)),
                np.max(np.abs(width_changes))
            )
            
            score = min(max_scale_change / self.motion_threshold, 1.0)
            
            if score < 0.5:
                suggestions.append(
                    "Consider adding more squash/stretch for impact moments"
                )
            
            return score, suggestions
            
        except Exception as e:
            logging.error(f"Error in squash/stretch analysis: {str(e)}")
            return 0.0, ["Error analyzing squash/stretch"]

    def analyze_secondary_action(
        self, 
        sequence: AnimationSequence
    ) -> Tuple[float, List[str]]:
        """
        Detect secondary motion and overlapping action
        """
        try:
            suggestions = []
            motion_areas = []
            
            # Analyze motion in different regions
            for i in range(len(sequence.frames) - 1):
                diff = cv2.absdiff(
                    sequence.frames[i],
                    sequence.frames[i + 1]
                )
                motion_areas.append(np.mean(diff, axis=(0,1)))
            
            motion_areas = np.array(motion_areas)
            
            # Check for overlapping motion
            concurrent_motion = np.sum(
                motion_areas > self.motion_threshold,
                axis=1
            )
            
            score = min(
                np.mean(concurrent_motion > 1) * 2,
                1.0
            )
            
            if score < 0.5:
                suggestions.append(
                    "Add secondary elements that move independently"
                )
            
            return score, suggestions
            
        except Exception as e:
            logging.error(f"Error in secondary action analysis: {str(e)}")
            return 0.0, ["Error analyzing secondary action"]

class PreprocessorValidator:
    """Input validation and preprocessing"""
    
    def __init__(self):
        self.min_frame_count = 2
        self.max_frame_count = 64
        self.min_fps = 1
        self.max_fps = 60
        self.setup_logging()

    def setup_logging(self):
        logging.basicConfig(
            filename='preprocessor.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    async def validate_input(
        self,
        frames: List[np.ndarray],
        fps: float
    ) -> Tuple[bool, ValidationMetadata]:
        """
        Validate input frames and parameters
        """
        try:
            warnings = []
            
            # Check frame count
            frame_count = len(frames)
            if frame_count < self.min_frame_count:
                warnings.append(f"Too few frames: {frame_count}")
            if frame_count > self.max_frame_count:
                warnings.append(f"Excessive frames: {frame_count}")
                
            # Validate FPS
            if fps < self.min_fps or fps > self.max_fps:
                warnings.append(f"Invalid FPS: {fps}")
                fps = max(min(fps, self.max_fps), self.min_fps)
            
            # Check frame consistency
            heights = []
            widths = []
            depths = []
            
            for frame in frames:
                h, w = frame.shape[:2]
                heights.append(h)
                widths.append(w)
                depths.append(frame.dtype.itemsize * 8)
            
            if len(set(heights)) > 1 or len(set(widths)) > 1:
                warnings.append("Inconsistent frame dimensions")
                
            if len(set(depths)) > 1:
                warnings.append("Inconsistent color depth")
            
            metadata = ValidationMetadata(
                frame_count=frame_count,
                fps=fps,
                resolution=(int(np.mean(widths)), int(np.mean(heights))),
                color_depth=depths[0],
                file_integrity=len(warnings) == 0,
                warnings=warnings
            )
            
            return len(warnings) == 0, metadata
            
        except Exception as e:
            logging.error(f"Error in input validation: {str(e)}")
            return False, None

class AnimationPipelineOrchestrator:
    """
    Unified orchestration of animation analysis components
    """
    
    def __init__(self):
        self.dance_factory = DanceFactory()
        self.loop_verifier = LoopVerifier()
        self.hue_ramp_engine = HueRampEngine()
        self.view_system = GameViewProjectionSystem()
        self.loop_engine = LoopCycleEngine()
        self.principle_analyzer = PrincipleAnalyzer()
        self.preprocessor = PreprocessorValidator()
        self.app = FastAPI()
        self.setup_endpoints()
        self.setup_logging()

    def setup_logging(self):
        logging.basicConfig(
            filename='pipeline.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    def setup_endpoints(self):
        """Configure FastAPI endpoints"""
        
        @self.app.post("/analyze")
        async def analyze_animation(
            input_path: str,
            return_captions: bool = True
        ):
            try:
                metadata = await self.process_animation(input_path)
                
                if return_captions:
                    captions = self.loop_engine._generate_captions(
                        metadata,
                        Path(input_path).stem,
                        metadata.validation.file_integrity
                    )
                    return {
                        "metadata": metadata.dict(),
                        "captions": asdict(captions)
                    }
                return {"metadata": metadata.dict()}
                
            except Exception as e:
                raise HTTPException(
                    status_code=500,
                    detail=f"Analysis failed: {str(e)}"
                )

    async def process_animation(
        self,
        input_path: str
    ) -> ExtendedMetadata:
        """
        Orchestrate parallel analysis across components
        """
        try:
            # Load frames
            frames = self._load_frames(input_path)
            if not frames:
                raise ValueError("Failed to load frames")
                
            # Run parallel validation and analysis
            tasks = [
                self.preprocessor.validate_input(frames, 30.0),
                self._analyze_dance(frames),
                self._analyze_loop(frames),
                self._analyze_colors(frames),
                self._analyze_view(frames),
                self._analyze_principles(frames)
            ]
            
            results = await asyncio.gather(*tasks)
            
            # Unpack results
            is_valid, validation = results[0]
            dance_results = results[1]
            loop_results = results[2] 
            color_results = results[3]
            view_results = results[4]
            principle_results = results[5]
            
            # Generate enhanced metadata
            metadata = ExtendedMetadata(
                animation_type=dance_results.sequence_type,
                view_angle=view_results.angle,
                validation=validation,
                quality_tier=self._determine_quality_tier(
                    dance_results,
                    loop_results,
                    principle_results
                ),
                principles=principle_results,
                confidence=dance_results.confidence,
                style_markers=color_results.style_markers,
                review_required=not is_valid or dance_results.confidence < 0.7
            )
            
            # Log low confidence predictions
            if metadata.review_required:
                self._log_for_review(input_path, metadata)
            
            return metadata
            
        except Exception as e:
            logging.error(f"Pipeline error: {str(e)}")
            raise

    async def _analyze_dance(
        self,
        frames: List[np.ndarray]
    ) -> AnimationSequence:
        """Run dance factory analysis"""
        return self.dance_factory.analyze_sprite_sequence(frames)

    async def _analyze_loop(
        self,
        frames: List[np.ndarray]
    ) -> LoopMetrics:
        """Run loop verification"""
        return self.loop_verifier.verify_loop(frames)

    async def _analyze_colors(
        self,
        frames: List[np.ndarray]
    ) -> PaletteProfile:
        """Run color analysis"""
        return self.hue_ramp_engine.analyze_color_transitions(frames)

    async def _analyze_view(
        self,
        frames: List[np.ndarray]
    ) -> ViewAngle:
        """Run view angle detection"""
        return self.view_system.analyze_view_angle(frames[0])

    async def _analyze_principles(
        self,
        frames: List[np.ndarray]
    ) -> PrincipleScores:
        """Run advanced principle analysis"""
        try:
            ss_score, _ = self.principle_analyzer.analyze_squash_stretch(frames)
            
            sequence = self.dance_factory.analyze_sprite_sequence(frames)
            sa_score, _ = self.principle_analyzer.analyze_secondary_action(sequence)
            
            # Get base principles from loop verifier
            base_scores = self.loop_verifier.analyze_principles(frames)
            
            return PrincipleScores(
                squash_stretch=ss_score,
                secondary_action=sa_score,
                **base_scores
            )
            
        except Exception as e:
            logging.error(f"Principle analysis error: {str(e)}")
            return None

    def _determine_quality_tier(
        self,
        dance_results: AnimationSequence,
        loop_results: LoopMetrics,
        principle_results: PrincipleScores
    ) -> QualityTier:
        """
        Determine overall quality tier based on multiple metrics
        """
        try:
            # Calculate weighted quality score
            weights = {
                'smoothness': 0.3,
                'loop_quality': 0.3,
                'principles': 0.4
            }
            
            smoothness = dance_results.smoothness_score
            loop_quality = loop_results.overall_quality
            principle_avg = np.mean([
                principle_results.squash_stretch,
                principle_results.anticipation,
                principle_results.follow_through,
                principle_results.arcs,
                principle_results.secondary_action,
                principle_results.timing
            ])
            
            total_score = (
                weights['smoothness'] * smoothness +
                weights['loop_quality'] * loop_quality +
                weights['principles'] * principle_avg
            )
            
            # Map score to tier
            if total_score >= 0.8:
                return QualityTier.MASTERPIECE
            elif total_score >= 0.7:
                return QualityTier.HIGH
            elif total_score >= 0.5:
                return QualityTier.MEDIUM
            else:
                return QualityTier.LOW
                
        except Exception as e:
            logging.error(f"Error determining quality tier: {str(e)}")
            return QualityTier.LOW

    def _log_for_review(
        self,
        input_path: str,
        metadata: ExtendedMetadata
    ):
        """Log low confidence predictions for review"""
        try:
            review_data = {
                'file': input_path,
                'metadata': metadata.dict(),
                'timestamp': datetime.now().isoformat()
            }
            
            with open('review_queue.json', 'a') as f:
                json.dump(review_data, f)
                f.write('\n')
                
        except Exception as e:
            logging.error(f"Error logging for review: {str(e)}")

    def _load_frames(self, input_path: str) -> List[np.ndarray]:
        """Load and validate input frames"""
        try:
            frames = []
            path = Path(input_path)
            
            if path.is_file():
                # Single file input
                frames = [cv2.imread(str(path))]
            else:
                # Directory of frames
                frame_files = sorted(path.glob('*.png'))
                frames = [cv2.imread(str(f)) for f in frame_files]
            
            if not frames:
                raise ValueError(f"No valid frames found in {input_path}")
                
            return frames
            
        except Exception as e:
            logging.error(f"Error loading frames: {str(e)}")
            return None