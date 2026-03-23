"""
Main animation analysis pipeline that integrates all components with optimizations.
Provides a unified interface for sprite animation processing and metadata generation.
"""

import asyncio
from pathlib import Path
from typing import List, Dict, Optional, Union
import numpy as np
import cv2
from loguru import logger
from fastapi import FastAPI, HTTPException, BackgroundTasks
import json
from datetime import datetime

from scripts.animation.pipeline.animation_pipeline import AnimationPipelineOrchestrator
from scripts.animation.pipeline.animation_optimization import ComputeOptimizer, ResultCache, BatchProcessor
from scripts.animation.choreography.dance_factory import DanceFactory
from loop_verifier import LoopVerifier
from hue_ramp_engine import HueRampEngine
from game_view_projection_system import GameViewProjectionSystem
from loop_cycle_engine import LoopCycleEngine

class PixelLoopPipeline:
    """
    Main pipeline class integrating all components with optimizations.
    """
    
    def __init__(self, batch_size: int = 32):
        # Initialize core components
        self.dance_factory = DanceFactory()
        self.loop_verifier = LoopVerifier()
        self.hue_ramp_engine = HueRampEngine()
        self.view_system = GameViewProjectionSystem()
        self.loop_engine = LoopCycleEngine()
        
        # Initialize optimization components
        self.optimizer = ComputeOptimizer()
        self.result_cache = ResultCache()
        self.batch_processor = BatchProcessor(batch_size)
        
        # Initialize orchestrator
        self.orchestrator = AnimationPipelineOrchestrator(
            self.dance_factory,
            self.loop_verifier,
            self.hue_ramp_engine,
            self.view_system
        )
        
        # Setup FastAPI
        self.app = FastAPI(title="PixelLoop Analysis API")
        self.setup_api_routes()
        self.setup_logging()

    def setup_logging(self):
        """Configure logging for the pipeline"""
        log_path = Path("logs")
        log_path.mkdir(exist_ok=True)
        
        logger.add(
            log_path / "pipeline.log",
            rotation="1 day",
            retention="30 days",
            level="INFO"
        )
        
        logger.add(
            log_path / "errors.log",
            rotation="1 day",
            retention="30 days",
            level="ERROR"
        )

    def setup_api_routes(self):
        """Configure FastAPI endpoints"""
        
        @self.app.post("/analyze/single")
        async def analyze_single_animation(
            input_path: str,
            background_tasks: BackgroundTasks
        ):
            """Analyze a single animation sequence"""
            try:
                metadata = await self.process_single_animation(input_path)
                
                # Log low confidence predictions for review
                if metadata.ml_metadata["confidence"] < 0.7:
                    background_tasks.add_task(
                        self._log_for_review,
                        input_path,
                        metadata
                    )
                
                return {
                    "status": "success",
                    "metadata": metadata.dict(),
                    "captions": self.loop_engine._generate_captions(
                        metadata,
                        Path(input_path).stem,
                        metadata.validation.file_integrity
                    )
                }
                
            except Exception as e:
                logger.error(f"Error processing {input_path}: {str(e)}")
                raise HTTPException(
                    status_code=500,
                    detail=str(e)
                )

        @self.app.post("/analyze/batch")
        async def analyze_batch(
            input_paths: List[str],
            background_tasks: BackgroundTasks
        ):
            """Analyze a batch of animations"""
            try:
                results = await self.process_batch(input_paths)
                
                # Log low confidence predictions
                for path, metadata in zip(input_paths, results):
                    if metadata.ml_metadata["confidence"] < 0.7:
                        background_tasks.add_task(
                            self._log_for_review,
                            path,
                            metadata
                        )
                
                return {
                    "status": "success",
                    "count": len(results),
                    "results": [
                        {
                            "path": path,
                            "metadata": metadata.dict(),
                            "captions": self.loop_engine._generate_captions(
                                metadata,
                                Path(path).stem,
                                metadata.validation.file_integrity
                            )
                        }
                        for path, metadata in zip(input_paths, results)
                    ]
                }
                
            except Exception as e:
                logger.error(f"Batch processing error: {str(e)}")
                raise HTTPException(
                    status_code=500,
                    detail=str(e)
                )

    async def process_single_animation(self, input_path: str):
        """
        Process a single animation with full optimization
        """
        try:
            # Generate cache key
            cache_key = f"single_{Path(input_path).stem}"
            
            # Try to get cached result
            cached_result = self.result_cache.get_cached_result(
                cache_key,
                self.orchestrator.process_animation,
                input_path
            )
            
            if cached_result:
                logger.info(f"Using cached result for {input_path}")
                return cached_result
            
            # Process animation with GPU acceleration
            frames = self._load_frames(input_path)
            
            # Run parallel analysis tasks
            metadata = await self.orchestrator.process_animation(input_path)
            
            # Cache result
            self.result_cache.cache[cache_key] = metadata
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error processing {input_path}: {str(e)}")
            raise

    async def process_batch(self, input_paths: List[str]):
        """
        Process a batch of animations efficiently
        """
        try:
            # Load all frame sequences
            frames_batch = [
                self._load_frames(path)
                for path in input_paths
            ]
            
            # Process batch with GPU acceleration
            results = self.batch_processor.process_batch(frames_batch)
            
            # Generate metadata for each result
            metadata_list = []
            for path, result in zip(input_paths, results):
                if result:
                    metadata = await self.orchestrator.process_animation(
                        path,
                        precomputed_results=result
                    )
                    metadata_list.append(metadata)
                else:
                    logger.warning(f"Failed to process {path}")
                    metadata_list.append(None)
            
            return metadata_list
            
        except Exception as e:
            logger.error(f"Batch processing error: {str(e)}")
            raise

    def _load_frames(self, input_path: str) -> List[np.ndarray]:
        """Load and validate input frames"""
        try:
            frames = []
            path = Path(input_path)
            
            if path.is_file():
                frames = [cv2.imread(str(path))]
            else:
                frame_files = sorted(path.glob("*.png"))
                frames = [cv2.imread(str(f)) for f in frame_files]
            
            if not frames:
                raise ValueError(f"No valid frames found in {input_path}")
            
            return frames
            
        except Exception as e:
            logger.error(f"Error loading frames from {input_path}: {str(e)}")
            raise

    def _log_for_review(self, input_path: str, metadata: dict):
        """Log low confidence predictions for review"""
        try:
            review_data = {
                "file": input_path,
                "metadata": metadata,
                "timestamp": datetime.now().isoformat(),
                "review_status": "pending"
            }
            
            review_path = Path("review_queue")
            review_path.mkdir(exist_ok=True)
            
            with open(review_path / f"{Path(input_path).stem}_review.json", "w") as f:
                json.dump(review_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error logging review data: {str(e)}")

def create_pipeline(batch_size: int = 32) -> PixelLoopPipeline:
    """Create and configure the pipeline"""
    return PixelLoopPipeline(batch_size)