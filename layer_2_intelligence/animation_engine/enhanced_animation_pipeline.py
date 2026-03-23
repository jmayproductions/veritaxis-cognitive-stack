"""
Enhanced Animation Pipeline Orchestrator

Comprehensive animation analysis system with:
- Multi-modal input support (WebP, GIF, MP4, SVG)
- Context-aware classification
- Performance monitoring and telemetry
- Automated animation repair
- Model drift detection
- Real-time API with Prometheus metrics
"""

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Union
import asyncio
import logging
import time
from enum import Enum
from pydantic import BaseModel, validator
import numpy as np
from fastapi import FastAPI, HTTPException, BackgroundTasks
import uvicorn

# Import existing components
from scripts.animation.choreography.dance_factory import DanceFactory, AnimationSequence
from loop_verifier import LoopVerifier, LoopMetrics
from hue_ramp_engine import HueRampEngine, PaletteProfile
from game_view_projection_system import GameViewProjectionSystem, ViewAngle
from loop_cycle_engine import LoopCycleEngine, AnimationMetadata, CaptionComponents

# Import new enhanced components
from multimodal_input_adapter import MultiModalInputAdapter
from context_aware_classifier import ContextAwareClassifier, GameContext, AnimationType, ContextFeatures
from performance_monitor import PerformanceMonitor, PerformanceMetrics
from scripts.animation.pipeline.animation_repair_module import AnimationRepairModule, RepairResult

# Style classification support
import json

# Enhanced metadata schemas
class QualityTier(str, Enum):
    MASTERPIECE = "masterpiece"
    HIGH = "high_quality" 
    MEDIUM = "medium_quality"
    LOW = "low_quality"

class ValidationMetadata(BaseModel):
    frame_count: int
    fps: float
    resolution: Tuple[int, int]
    color_depth: int
    file_integrity: bool
    warnings: List[str]
    input_format: str
    pseudo_3d_detected: bool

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

class EnhancedAnimationMetadata(BaseModel):
    """Comprehensive metadata with all enhancements"""
    # Core classification
    animation_type: AnimationType
    base_type: str  # Original classification before context refinement
    game_context: GameContext
    context_confidence: float
    
    # View and spatial
    view_angle: str
    validation: ValidationMetadata
    
    # Quality assessment
    quality_tier: QualityTier
    principles: Dict[str, float]
    confidence: float
    
    # Style and aesthetics
    style_markers: Dict[str, float]
    palette_info: Dict
    pixel_art_style: Optional[Dict] = None
    
    # Processing metadata
    review_required: bool
    repair_suggestions: List[str]
    repair_applied: List[str]
    
    # Performance tracking
    processing_time_seconds: float
    memory_usage_mb: float
    
    # Feature vectors for drift detection
    feature_vector: Optional[List[float]] = None

class EnhancedAnimationPipelineOrchestrator:
    """
    Next-generation animation analysis orchestrator with comprehensive features
    """
    
    def __init__(self, 
                 enable_monitoring: bool = True,
                 enable_repair: bool = True,
                 prometheus_port: int = 8000):
        
        # Core components
        self.dance_factory = DanceFactory()
        self.loop_verifier = LoopVerifier()
        self.hue_ramp_engine = HueRampEngine()
        self.view_system = GameViewProjectionSystem()
        self.loop_engine = LoopCycleEngine()
        
        # Enhanced components
        self.multimodal_adapter = MultiModalInputAdapter()
        self.context_classifier = ContextAwareClassifier()
        self.performance_monitor = PerformanceMonitor(prometheus_port=prometheus_port) if enable_monitoring else None
        self.repair_module = AnimationRepairModule() if enable_repair else None
        
        # Load style classification schema
        self.style_schema = self.load_style_schema()
        
        # FastAPI app
        self.app = FastAPI(
            title="Enhanced Animation Pipeline API",
            description="Comprehensive pixel art animation analysis with context awareness",
            version="2.0.0"
        )
        
        self.setup_endpoints()
        self.setup_logging()

    def load_style_schema(self) -> Dict:
        """Load the enhanced game system styles schema"""
        schema_path = Path(__file__).parent / "schemas" / "enhanced_game_system_styles_schema.json"
        try:
            with open(schema_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning(f"Style schema not found at {schema_path}, using default classification")
            return {"game_systems": [], "classification_rules": {}}

    def setup_logging(self):
        """Enhanced logging configuration"""
        from loguru import logger
        
        logger.add(
            "enhanced_pipeline.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
            rotation="100 MB",
            retention="30 days",
            level="INFO"
        )
        
        # Performance logging
        logger.add(
            "performance.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | PERF | {message}",
            rotation="50 MB",
            retention="7 days",
            level="INFO",
            filter=lambda record: "PERF" in record["message"]
        )

    def setup_endpoints(self):
        """Configure enhanced FastAPI endpoints"""
        
        @self.app.post("/analyze", response_model=Dict)
        async def analyze_animation(
            input_path: str,
            return_captions: bool = True,
            apply_repairs: bool = False,
            background_tasks: BackgroundTasks = None
        ):
            """Enhanced animation analysis endpoint"""
            try:
                # Start performance monitoring
                request_id = self.performance_monitor.start_classification() if self.performance_monitor else None
                start_time = time.time()
                
                # Process animation with full pipeline
                metadata = await self.process_animation_enhanced(
                    input_path, 
                    apply_repairs=apply_repairs
                )
                
                response_data = {"metadata": metadata.dict()}
                
                # Generate captions if requested
                if return_captions:
                    captions = self._generate_enhanced_captions(metadata)
                    response_data["captions"] = captions
                
                # Background performance logging
                if self.performance_monitor and background_tasks:
                    background_tasks.add_task(
                        self._log_performance_async,
                        request_id, start_time, metadata
                    )
                
                return response_data
                
            except Exception as e:
                logging.error(f"Analysis failed: {str(e)}")
                raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
        
        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "timestamp": time.time(),
                "components": {
                    "dance_factory": "active",
                    "loop_verifier": "active", 
                    "hue_ramp_engine": "active",
                    "view_system": "active",
                    "multimodal_adapter": "active",
                    "context_classifier": "active",
                    "performance_monitor": "active" if self.performance_monitor else "disabled",
                    "repair_module": "active" if self.repair_module else "disabled"
                }
            }
        
        @self.app.get("/metrics/summary")
        async def get_metrics_summary(days: int = 7):
            """Get performance metrics summary"""
            if not self.performance_monitor:
                raise HTTPException(status_code=404, detail="Performance monitoring disabled")
            
            return self.performance_monitor.get_performance_summary(days)
        
        @self.app.post("/repair")
        async def repair_animation(
            input_path: str,
            suggestions: List[str],
            principle_scores: Dict[str, float]
        ):
            """Standalone animation repair endpoint"""
            if not self.repair_module:
                raise HTTPException(status_code=404, detail="Repair module disabled")
            
            try:
                # Load frames
                success, frames, _ = self.multimodal_adapter.load_animation(input_path)
                if not success:
                    raise HTTPException(status_code=400, detail="Failed to load animation")
                
                # Apply repairs
                repair_results = self.repair_module.analyze_and_repair(
                    frames, suggestions, principle_scores
                )
                
                return {
                    "repairs_applied": len(repair_results),
                    "results": [asdict(result) for result in repair_results]
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Repair failed: {str(e)}")

    async def process_animation_enhanced(
        self,
        input_path: str,
        apply_repairs: bool = False
    ) -> EnhancedAnimationMetadata:
        """
        Enhanced animation processing with all new features
        """
        try:
            start_time = time.time()
            
            # 1. Multi-modal input loading
            success, frames, input_metadata = self.multimodal_adapter.load_animation(input_path)
            if not success:
                raise ValueError(f"Failed to load animation from {input_path}")
            
            # 2. Detect pseudo-3D characteristics
            pseudo_3d_info = self.multimodal_adapter.detect_pseudo_3d(frames)
            
            # 3. Enhanced validation
            validation = await self._validate_input_enhanced(frames, input_metadata, pseudo_3d_info)
            
            # 4. Parallel analysis with all components
            analysis_tasks = [
                self._analyze_dance(frames),
                self._analyze_loop(frames),
                self._analyze_colors(frames),
                self._analyze_view(frames)
            ]
            
            results = await asyncio.gather(*analysis_tasks)
            dance_results, loop_results, color_results, view_results = results
            
            # 5. Context-aware classification
            context_features = self._extract_context_features(
                frames, dance_results, view_results, color_results
            )
            
            game_context, context_confidence = self.context_classifier.detect_game_context(
                context_features, frames
            )
            
            refined_type, refinement_confidence = self.context_classifier.refine_animation_type(
                dance_results.sequence_type, game_context, context_features, frames
            )
            
            # 6. Style classification using enhanced schema
            style_classification = self._classify_pixel_art_style(
                frames, color_results, context_features, game_context
            )
            
            # 7. Generate principle scores
            principle_scores = await self._analyze_principles_enhanced(frames, dance_results, loop_results)
            
            # 7. Determine quality tier
            quality_tier = self._determine_quality_tier_enhanced(
                dance_results, loop_results, principle_scores, context_confidence
            )
            
            # 8. Generate repair suggestions
            repair_suggestions = self._generate_repair_suggestions(
                loop_results, principle_scores, quality_tier
            )
            
            # 9. Apply repairs if requested
            repair_applied = []
            if apply_repairs and self.repair_module and repair_suggestions:
                repair_results = self.repair_module.analyze_and_repair(
                    frames, repair_suggestions, principle_scores
                )
                repair_applied = [result.repair_applied.value for result in repair_results if result.success]
            
            # 10. Extract feature vector for drift detection
            feature_vector = self._extract_feature_vector(
                dance_results, loop_results, color_results, context_features
            )
            
            # 11. Calculate processing metrics
            processing_time = time.time() - start_time
            memory_usage = self._get_memory_usage()
            
            # 12. Create enhanced metadata
            metadata = EnhancedAnimationMetadata(
                animation_type=refined_type,
                base_type=dance_results.sequence_type,
                game_context=game_context,
                context_confidence=context_confidence,
                view_angle=view_results.angle.value if hasattr(view_results.angle, 'value') else str(view_results.angle),
                validation=validation,
                quality_tier=quality_tier,
                principles=principle_scores,
                confidence=dance_results.confidence * refinement_confidence,
                style_markers=color_results.style_markers,
                palette_info=asdict(color_results) if hasattr(color_results, '__dict__') else {},
                pixel_art_style=style_classification,
                review_required=dance_results.confidence < 0.7 or context_confidence < 0.6,
                repair_suggestions=repair_suggestions,
                repair_applied=repair_applied,
                processing_time_seconds=processing_time,
                memory_usage_mb=memory_usage,
                feature_vector=feature_vector.tolist() if isinstance(feature_vector, np.ndarray) else feature_vector
            )
            
            # 13. Log for review if needed
            if metadata.review_required:
                self._log_for_review_enhanced(input_path, metadata)
            
            return metadata
            
        except Exception as e:
            logging.error(f"Enhanced processing error: {str(e)}")
            raise

    async def _validate_input_enhanced(
        self, 
        frames: List[np.ndarray], 
        input_metadata: Dict, 
        pseudo_3d_info: Dict
    ) -> ValidationMetadata:
        """Enhanced input validation with multi-modal support"""
        
        warnings = []
        
        # Frame count validation
        frame_count = len(frames)
        if frame_count < 2:
            warnings.append(f"Very few frames: {frame_count}")
        elif frame_count > 64:
            warnings.append(f"Many frames: {frame_count}")
        
        # FPS validation
        fps = input_metadata.get('fps', 30.0)
        if fps < 1 or fps > 120:
            warnings.append(f"Unusual FPS: {fps}")
        
        # Resolution consistency
        if frames:
            first_shape = frames[0].shape
            inconsistent_shapes = [i for i, frame in enumerate(frames) if frame.shape != first_shape]
            if inconsistent_shapes:
                warnings.append(f"Inconsistent frame sizes at frames: {inconsistent_shapes[:5]}")
        
        # Format-specific warnings
        input_format = input_metadata.get('format', 'unknown')
        if input_format == 'svg':
            warnings.append("SVG converted to raster - vector information lost")
        elif input_format == 'video':
            warnings.append("Video format - may have compression artifacts")
        
        # Pseudo-3D detection warnings
        if pseudo_3d_info.get('is_pseudo_3d', False):
            warnings.append("Pseudo-3D characteristics detected - may need special handling")
        
        return ValidationMetadata(
            frame_count=frame_count,
            fps=fps,
            resolution=frames[0].shape[:2] if frames else (0, 0),
            color_depth=frames[0].dtype.itemsize * 8 if frames else 8,
            file_integrity=len(warnings) == 0,
            warnings=warnings,
            input_format=input_format,
            pseudo_3d_detected=pseudo_3d_info.get('is_pseudo_3d', False)
        )

    def _extract_context_features(
        self,
        frames: List[np.ndarray],
        dance_results: AnimationSequence,
        view_results: ViewAngle,
        color_results: PaletteProfile
    ) -> ContextFeatures:
        """Extract features for context classification"""
        
        return ContextFeatures(
            motion_energy=getattr(dance_results, 'motion_energy', 0.5),
            frame_count=len(frames),
            view_angle=str(view_results.angle) if hasattr(view_results, 'angle') else str(view_results),
            sprite_size=frames[0].shape[:2] if frames else (64, 64),
            color_complexity=len(getattr(color_results, 'palette', [])),
            movement_pattern=getattr(dance_results, 'movement_pattern', 'unknown'),
            impact_frames=getattr(dance_results, 'impact_frames', 0),
            loop_type="cyclical" if getattr(dance_results, 'is_cyclical', False) else "one-shot"
        )

    def _extract_feature_vector(
        self,
        dance_results: AnimationSequence,
        loop_results: LoopMetrics,
        color_results: PaletteProfile,
        context_features: ContextFeatures
    ) -> np.ndarray:
        """Extract feature vector for model drift detection"""
        
        features = [
            getattr(dance_results, 'smoothness_score', 0.5),
            getattr(dance_results, 'confidence', 0.5),
            getattr(dance_results, 'motion_energy', 0.5),
            getattr(loop_results, 'overall_quality', 0.5),
            context_features.motion_energy,
            context_features.frame_count / 64.0,  # Normalized
            context_features.color_complexity / 256.0,  # Normalized
            context_features.sprite_size[0] / 128.0,  # Normalized width
            context_features.sprite_size[1] / 128.0,  # Normalized height
        ]
        
        return np.array(features, dtype=np.float32)

    def _generate_enhanced_captions(self, metadata: EnhancedAnimationMetadata) -> Dict[str, str]:
        """Generate enhanced captions with context awareness"""
        
        main_description = (
            f"{metadata.animation_type.value.replace('_', ' ').title()} animation "
            f"({metadata.view_angle} view, {metadata.game_context.value} context) "
            f"with {metadata.validation.frame_count} frames. "
            f"Quality: {metadata.quality_tier.value}, "
            f"Confidence: {metadata.confidence:.2f}. "
        )
        
        if metadata.validation.pseudo_3d_detected:
            main_description += "Pseudo-3D characteristics detected. "
        
        if metadata.repair_applied:
            main_description += f"Repairs applied: {', '.join(metadata.repair_applied)}. "
        
        if metadata.review_required:
            main_description += "[Manual review recommended] "
        
        return {
            "main_description": main_description,
            "technical_summary": f"Format: {metadata.validation.input_format}, "
                               f"Processing time: {metadata.processing_time_seconds:.2f}s, "
                               f"Memory: {metadata.memory_usage_mb:.1f}MB",
            "context_analysis": f"Game context: {metadata.game_context.value} "
                              f"(confidence: {metadata.context_confidence:.2f})",
            "quality_analysis": f"Quality tier: {metadata.quality_tier.value}, "
                              f"Principles avg: {np.mean(list(metadata.principles.values())):.2f}",
            "repair_status": f"Suggestions: {len(metadata.repair_suggestions)}, "
                           f"Applied: {len(metadata.repair_applied)}"
        }

    async def _log_performance_async(
        self, 
        request_id: str, 
        start_time: float, 
        metadata: EnhancedAnimationMetadata
    ):
        """Asynchronous performance logging"""
        if self.performance_monitor:
            self.performance_monitor.record_classification(
                request_id=request_id,
                start_time=start_time,
                animation_type=metadata.animation_type.value,
                confidence=metadata.confidence,
                context=metadata.game_context.value,
                quality_tier=metadata.quality_tier.value,
                frame_count=metadata.validation.frame_count,
                resolution=metadata.validation.resolution,
                processing_stages={
                    "total": metadata.processing_time_seconds
                },
                features=np.array(metadata.feature_vector) if metadata.feature_vector else None
            )

    def run_server(self, host: str = "0.0.0.0", port: int = 8080):
        """Run the enhanced FastAPI server"""
        uvicorn.run(
            self.app,
            host=host,
            port=port,
            log_level="info",
            access_log=True
        )

    # Keep existing helper methods but enhance them
    async def _analyze_dance(self, frames: List[np.ndarray]) -> AnimationSequence:
        """Enhanced dance factory analysis"""
        return self.dance_factory.analyze_sprite_sequence(frames)

    async def _analyze_loop(self, frames: List[np.ndarray]) -> LoopMetrics:
        """Enhanced loop verification"""
        return self.loop_verifier.verify_loop(frames)

    async def _analyze_colors(self, frames: List[np.ndarray]) -> PaletteProfile:
        """Enhanced color analysis"""
        return self.hue_ramp_engine.analyze_color_transitions(frames)

    async def _analyze_view(self, frames: List[np.ndarray]) -> ViewAngle:
        """Enhanced view angle detection"""
        return self.view_system.analyze_view_angle(frames[0] if frames else None)

    async def _analyze_principles_enhanced(
        self,
        frames: List[np.ndarray],
        dance_results: AnimationSequence,
        loop_results: LoopMetrics
    ) -> Dict[str, float]:
        """Enhanced animation principle analysis"""
        
        base_principles = self.loop_verifier.analyze_principles(frames)
        
        # Add enhanced principle detection here
        enhanced_principles = {
            "squash_stretch": base_principles.get("squash_stretch", 0.5),
            "anticipation": base_principles.get("anticipation", 0.5),
            "follow_through": base_principles.get("follow_through", 0.5),
            "arcs": base_principles.get("arcs", 0.5),
            "secondary_action": base_principles.get("secondary_action", 0.5),
            "timing": base_principles.get("timing", 0.5),
            "ease_in_out": getattr(dance_results, 'smoothness_score', 0.5),
            "overlapping_action": base_principles.get("secondary_action", 0.5) * 0.8
        }
        
        return enhanced_principles

    def _determine_quality_tier_enhanced(
        self,
        dance_results: AnimationSequence,
        loop_results: LoopMetrics,
        principle_scores: Dict[str, float],
        context_confidence: float
    ) -> QualityTier:
        """Enhanced quality tier determination with context awareness"""
        
        # Base quality score
        smoothness = getattr(dance_results, 'smoothness_score', 0.5)
        loop_quality = getattr(loop_results, 'overall_quality', 0.5)
        principle_avg = np.mean(list(principle_scores.values()))
        confidence = getattr(dance_results, 'confidence', 0.5)
        
        # Weighted score with context confidence
        weights = {
            'smoothness': 0.25,
            'loop_quality': 0.25,
            'principles': 0.3,
            'confidence': 0.1,
            'context_confidence': 0.1
        }
        
        total_score = (
            weights['smoothness'] * smoothness +
            weights['loop_quality'] * loop_quality +
            weights['principles'] * principle_avg +
            weights['confidence'] * confidence +
            weights['context_confidence'] * context_confidence
        )
        
        # Enhanced tier mapping
        if total_score >= 0.85:
            return QualityTier.MASTERPIECE
        elif total_score >= 0.7:
            return QualityTier.HIGH
        elif total_score >= 0.5:
            return QualityTier.MEDIUM
        else:
            return QualityTier.LOW

    def _generate_repair_suggestions(
        self,
        loop_results: LoopMetrics,
        principle_scores: Dict[str, float],
        quality_tier: QualityTier
    ) -> List[str]:
        """Generate repair suggestions based on analysis"""
        
        suggestions = []
        
        # Low principle scores
        if principle_scores.get('anticipation', 1.0) < 0.5:
            suggestions.append("Add anticipation frame at start")
        
        if principle_scores.get('follow_through', 1.0) < 0.5:
            suggestions.append("Add follow-through frames at end")
        
        if principle_scores.get('squash_stretch', 1.0) < 0.4:
            suggestions.append("Enhance squash and stretch effects")
        
        # Loop quality issues
        loop_quality = getattr(loop_results, 'overall_quality', 1.0)
        if loop_quality < 0.6:
            suggestions.append("Improve loop closure")
        
        # Overall quality issues
        if quality_tier == QualityTier.LOW:
            suggestions.append("Smooth motion transitions")
        
        return suggestions

    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        try:
            import psutil
            return psutil.Process().memory_info().rss / (1024 * 1024)
        except:
            return 0.0

    def _log_for_review_enhanced(self, input_path: str, metadata: EnhancedAnimationMetadata):
        """Enhanced logging for manual review"""
        import json
        from datetime import datetime
        
        try:
            review_data = {
                'file': input_path,
                'metadata': metadata.dict(),
                'timestamp': datetime.now().isoformat(),
                'priority': 'high' if metadata.confidence < 0.5 else 'medium'
            }
            
            with open('enhanced_review_queue.json', 'a') as f:
                json.dump(review_data, f)
                f.write('\n')
                
        except Exception as e:
            logging.error(f"Error logging for review: {str(e)}")

    def _classify_pixel_art_style(
        self, 
        frames: List[np.ndarray], 
        color_results: any,
        context_features: ContextFeatures,
        game_context: GameContext
    ) -> Dict[str, any]:
        """
        Classify pixel art style using enhanced game system schema
        """
        try:
            if not self.style_schema or "game_systems" not in self.style_schema:
                return {"style_id": "unknown", "confidence": 0.0, "classification_method": "schema_not_loaded"}
            
            style_scores = {}
            
            # Analyze frames for style characteristics
            frame_analysis = self._analyze_style_characteristics(frames)
            palette_analysis = self._analyze_palette_characteristics(color_results)
            technical_analysis = self._analyze_technical_constraints(frames, context_features)
            
            # Score each game system style
            for game_system in self.style_schema["game_systems"]:
                style_id = game_system["style_id"]
                
                # Calculate weighted score based on detection algorithms
                color_score = self._score_color_palette_match(
                    palette_analysis, game_system.get("visual_style", {})
                )
                
                sprite_score = self._score_sprite_characteristics(
                    frame_analysis, game_system.get("pixel_art_signature", {})
                )
                
                animation_score = self._score_animation_patterns(
                    frame_analysis, game_system.get("pixel_art_signature", {}).get("animation_characteristics", {})
                )
                
                hardware_score = self._score_hardware_constraints(
                    technical_analysis, game_system.get("hardware_specs", {})
                )
                
                # Use weights from classification rules
                rules = self.style_schema.get("classification_rules", {}).get("detection_algorithms", {})
                color_weight = rules.get("color_palette_analysis", {}).get("weight", 0.3)
                sprite_weight = rules.get("sprite_size_detection", {}).get("weight", 0.25)
                animation_weight = rules.get("animation_pattern_analysis", {}).get("weight", 0.25)
                hardware_weight = rules.get("hardware_constraint_matching", {}).get("weight", 0.20)
                
                total_score = (
                    color_score * color_weight +
                    sprite_score * sprite_weight +
                    animation_score * animation_weight +
                    hardware_score * hardware_weight
                )
                
                style_scores[style_id] = {
                    "total_score": total_score,
                    "color_score": color_score,
                    "sprite_score": sprite_score,
                    "animation_score": animation_score,
                    "hardware_score": hardware_score,
                    "game_system": game_system
                }
            
            # Find best match
            if style_scores:
                best_style_id = max(style_scores.keys(), key=lambda k: style_scores[k]["total_score"])
                best_match = style_scores[best_style_id]
                
                return {
                    "style_id": best_style_id,
                    "confidence": best_match["total_score"],
                    "display_name": best_match["game_system"].get("display_name", best_style_id),
                    "era": best_match["game_system"].get("era", "unknown"),
                    "classification_scores": {
                        "color_palette": best_match["color_score"],
                        "sprite_characteristics": best_match["sprite_score"], 
                        "animation_patterns": best_match["animation_score"],
                        "hardware_constraints": best_match["hardware_score"]
                    },
                    "style_characteristics": best_match["game_system"].get("pixel_art_signature", {}),
                    "classification_method": "enhanced_schema_analysis",
                    "all_scores": {k: v["total_score"] for k, v in style_scores.items()}
                }
            else:
                return {"style_id": "unknown", "confidence": 0.0, "classification_method": "no_matching_styles"}
                
        except Exception as e:
            logging.error(f"Error in style classification: {str(e)}")
            return {"style_id": "error", "confidence": 0.0, "error": str(e)}

    def _analyze_style_characteristics(self, frames: List[np.ndarray]) -> Dict:
        """Analyze visual characteristics of frames for style classification"""
        if not frames:
            return {}
            
        # Sample analysis on first few frames
        sample_frames = frames[:min(5, len(frames))]
        
        characteristics = {
            "average_resolution": tuple(np.mean([f.shape[:2] for f in sample_frames], axis=0).astype(int)),
            "pixel_density": np.mean([f.size for f in sample_frames]),
            "color_complexity": np.mean([len(np.unique(f.reshape(-1, f.shape[-1]), axis=0)) for f in sample_frames]),
            "edge_sharpness": self._calculate_edge_sharpness(sample_frames[0]) if sample_frames else 0.0
        }
        
        return characteristics

    def _analyze_palette_characteristics(self, color_results: any) -> Dict:
        """Extract palette characteristics from color analysis"""
        try:
            return {
                "palette_size": getattr(color_results, 'palette_size', 0),
                "dominant_colors": getattr(color_results, 'dominant_colors', []),
                "color_distribution": getattr(color_results, 'color_distribution', {}),
                "has_gradients": getattr(color_results, 'has_gradients', False)
            }
        except:
            return {"palette_size": 0, "dominant_colors": [], "color_distribution": {}}

    def _analyze_technical_constraints(self, frames: List[np.ndarray], context_features: ContextFeatures) -> Dict:
        """Analyze technical constraints that might indicate specific hardware"""
        if not frames:
            return {}
            
        frame = frames[0]
        
        return {
            "resolution": frame.shape[:2],
            "aspect_ratio": frame.shape[1] / frame.shape[0] if frame.shape[0] > 0 else 1.0,
            "color_depth": frame.shape[2] if len(frame.shape) > 2 else 1,
            "sprite_count_estimate": getattr(context_features, 'sprite_count', 0),
            "has_transparency": len(frame.shape) > 2 and frame.shape[2] == 4
        }

    def _score_color_palette_match(self, palette_analysis: Dict, visual_style: Dict) -> float:
        """Score how well the palette matches a game system's visual style"""
        score = 0.0
        
        # Check palette size constraints
        palette_restrictions = visual_style.get("palette_restrictions", {})
        if "four_shades_only" in palette_restrictions and palette_restrictions["four_shades_only"]:
            if palette_analysis.get("palette_size", 0) <= 4:
                score += 0.3
        
        # Check for gradients vs sharp colors
        if palette_analysis.get("has_gradients", False):
            if visual_style.get("texture_patterns", []):
                if "smooth_gradients" in visual_style["texture_patterns"]:
                    score += 0.3
        else:
            if "clean_pixels" in visual_style.get("texture_patterns", []):
                score += 0.3
                
        return min(score, 1.0)

    def _score_sprite_characteristics(self, frame_analysis: Dict, pixel_art_signature: Dict) -> float:
        """Score sprite characteristics match"""
        score = 0.0
        
        # Resolution matching
        resolution = frame_analysis.get("average_resolution", (0, 0))
        if resolution[0] > 0 and resolution[1] > 0:
            # Check for typical resolutions
            if 160 <= resolution[0] <= 180 and 144 <= resolution[1] <= 200:  # Game Boy-like
                score += 0.2
            elif 256 <= resolution[0] <= 320 and 224 <= resolution[1] <= 240:  # NES/SNES-like
                score += 0.2
                
        # Color complexity
        color_complexity = frame_analysis.get("color_complexity", 0)
        if color_complexity <= 16:  # Limited palette
            score += 0.3
        elif color_complexity <= 256:  # Medium palette
            score += 0.2
            
        return min(score, 1.0)

    def _score_animation_patterns(self, frame_analysis: Dict, animation_characteristics: Dict) -> float:
        """Score animation pattern characteristics"""
        score = 0.0
        
        # Basic scoring based on available characteristics
        if animation_characteristics:
            score += 0.5  # Has defined animation characteristics
            
        return min(score, 1.0)

    def _score_hardware_constraints(self, technical_analysis: Dict, hardware_specs: Dict) -> float:
        """Score how well technical analysis matches hardware constraints"""
        score = 0.0
        
        # Resolution matching
        if "resolution" in hardware_specs:
            expected_res = hardware_specs["resolution"]
            actual_res = technical_analysis.get("resolution", (0, 0))
            
            # Parse expected resolution if it's a string like "160x192"
            if isinstance(expected_res, str) and "x" in expected_res:
                try:
                    expected_width, expected_height = map(int, expected_res.split("x"))
                    if (abs(actual_res[1] - expected_width) <= 20 and 
                        abs(actual_res[0] - expected_height) <= 20):
                        score += 0.4
                except ValueError:
                    pass
        
        # Color depth matching
        if "colors" in hardware_specs:
            expected_colors = hardware_specs["colors"]
            if isinstance(expected_colors, int):
                if expected_colors <= 64:  # Limited color systems
                    score += 0.3
                elif expected_colors <= 256:  # Medium color systems
                    score += 0.2
                    
        return min(score, 1.0)

    def _calculate_edge_sharpness(self, frame: np.ndarray) -> float:
        """Calculate edge sharpness to detect pixel art characteristics"""
        try:
            from scipy import ndimage
            # Convert to grayscale if needed
            if len(frame.shape) > 2:
                gray = np.mean(frame, axis=2)
            else:
                gray = frame
                
            # Calculate gradients
            dx = ndimage.sobel(gray, axis=1)
            dy = ndimage.sobel(gray, axis=0)
            magnitude = np.sqrt(dx**2 + dy**2)
            
            # Sharp pixels will have high gradient magnitudes
            return np.mean(magnitude)
        except:
            return 0.0

# Factory function for easy instantiation
def create_enhanced_pipeline(
    enable_monitoring: bool = True,
    enable_repair: bool = True,
    prometheus_port: int = 8000
) -> EnhancedAnimationPipelineOrchestrator:
    """Create and configure enhanced animation pipeline"""
    return EnhancedAnimationPipelineOrchestrator(
        enable_monitoring=enable_monitoring,
        enable_repair=enable_repair,
        prometheus_port=prometheus_port
    )