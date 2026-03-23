"""
Animation Orchestrator - Central Animation Control System
========================================================
Unified orchestrator that integrates ANIMLOGICLAWS, Golden Era Animation,
and AI generation pipeline for complete animation production.

This is the missing "frame-by-frame orchestration layer" referenced in pixelogicnew.py
"""

import os
import time
import asyncio
from typing import List, Dict, Any, Optional, Callable, Union
from pathlib import Path
import numpy as np
from dataclasses import dataclass, field
import logging

# Import our animation systems
from scripts.animation_tools.animlogiclaws_system import (
    ANIMLOGICLAWSCore, 
    AnimationSequence, 
    AnimationFrame,
    FrameValidationResult
)

# Import existing animation framework
try:
    from scripts.animation.core.animation_framework_part1 import AnimationType, EasingType, AnimationState
except ImportError:
    # Define basic types if framework not available
    from enum import Enum
    class AnimationType(Enum):
        FRAME_BY_FRAME = "frame_by_frame"
        TWEEN = "tween"
    class EasingType(Enum):
        LINEAR = "linear"
        EASE_IN_OUT = "ease_in_out"
    class AnimationState(Enum):
        STOPPED = "stopped"
        PLAYING = "playing"

logger = logging.getLogger(__name__)

@dataclass
class GenerationParams:
    """Parameters for AI frame generation"""
    prompt: str
    negative_prompt: str = ""
    strength: float = 0.7
    guidance_scale: float = 7.5
    num_inference_steps: int = 20
    seed: Optional[int] = None
    reference_image: Optional[np.ndarray] = None
    mask: Optional[np.ndarray] = None

@dataclass
class AnimationJob:
    """Complete animation generation job"""
    job_id: str
    sequence: AnimationSequence
    generation_params: GenerationParams
    output_path: Path
    status: AnimationState = AnimationState.STOPPED
    current_frame: int = 0
    total_frames: int = 0
    generated_frames: List[AnimationFrame] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    start_time: Optional[float] = None
    completion_time: Optional[float] = None

class AIGeneratorInterface:
    """
    Abstract interface for AI image generators
    Allows integration with different generation backends
    """
    
    def generate_image(self, params: GenerationParams) -> np.ndarray:
        """Generate a single image from parameters"""
        raise NotImplementedError("Subclass must implement generate_image")
    
    def generate_with_reference(self, 
                               params: GenerationParams, 
                               reference_frame: AnimationFrame) -> np.ndarray:
        """Generate image using reference frame (img2img)"""
        raise NotImplementedError("Subclass must implement generate_with_reference")

class DummyAIGenerator(AIGeneratorInterface):
    """
    Dummy generator for testing - creates colored noise patterns
    Replace this with actual AI generator integration
    """
    
    def __init__(self, width: int = 512, height: int = 512):
        self.width = width
        self.height = height
    
    def generate_image(self, params: GenerationParams) -> np.ndarray:
        """Generate dummy image - colored noise"""
        np.random.seed(params.seed or int(time.time()))
        return np.random.randint(0, 256, (self.height, self.width, 3), dtype=np.uint8)
    
    def generate_with_reference(self, 
                               params: GenerationParams, 
                               reference_frame: AnimationFrame) -> np.ndarray:
        """Generate image with slight variation from reference"""
        base_image = reference_frame.image_data.copy()
        noise = np.random.randint(-20, 21, base_image.shape, dtype=np.int16)
        result = np.clip(base_image.astype(np.int16) + noise, 0, 255)
        return result.astype(np.uint8)

class AnimationOrchestrator:
    """
    Central orchestrator for complete animation generation pipeline
    
    Integrates:
    - ANIMLOGICLAWS frame consistency system
    - AI generation pipeline 
    - Golden Era animation logic (when implemented)
    - YAML configuration loading
    - Quality validation and retry logic
    """
    
    def __init__(self, ai_generator: Optional[AIGeneratorInterface] = None):
        self.animlogiclaws = ANIMLOGICLAWSCore()
        self.ai_generator = ai_generator or DummyAIGenerator()
        self.active_jobs: Dict[str, AnimationJob] = {}
        self.max_retries = 3
        self.retry_delay = 1.0  # seconds
        
        # Callbacks for monitoring
        self.on_frame_generated: Optional[Callable[[AnimationJob, AnimationFrame], None]] = None
        self.on_frame_failed: Optional[Callable[[AnimationJob, str], None]] = None
        self.on_animation_complete: Optional[Callable[[AnimationJob], None]] = None
        
    def create_animation_job(self, 
                           config_path: Union[str, Path],
                           generation_params: GenerationParams,
                           output_path: Union[str, Path],
                           job_id: Optional[str] = None) -> AnimationJob:
        """Create a new animation generation job"""
        
        if job_id is None:
            job_id = f"anim_{int(time.time())}"
        
        # Load animation sequence
        sequence = self.animlogiclaws.load_animation_config(config_path)
        
        # Create job
        job = AnimationJob(
            job_id=job_id,
            sequence=sequence,
            generation_params=generation_params,
            output_path=Path(output_path),
            total_frames=len(sequence.frames)
        )
        
        self.active_jobs[job_id] = job
        logger.info(f"Created animation job: {job_id} ({job.total_frames} frames)")
        
        return job
    
    async def generate_animation(self, job_id: str) -> AnimationJob:
        """
        Generate complete animation sequence
        
        This implements the core ANIMLOGICLAWS workflow:
        1. Load anchor frame
        2. Build locked prompt  
        3. Generate frame with reference
        4. Validate consistency
        5. Move to next frame (or retry if validation fails)
        """
        
        if job_id not in self.active_jobs:
            raise ValueError(f"Job not found: {job_id}")
        
        job = self.active_jobs[job_id]
        job.status = AnimationState.PLAYING
        job.start_time = time.time()
        
        # Initialize ANIMLOGICLAWS for this sequence
        self.animlogiclaws.start_animation_sequence(job.sequence)
        
        logger.info(f"Starting animation generation: {job_id}")
        
        try:
            for frame_index, frame_name in enumerate(job.sequence.frames):
                job.current_frame = frame_index
                
                success = await self._generate_single_frame(job, frame_index, frame_name)
                
                if not success:
                    job.errors.append(f"Failed to generate frame {frame_index} after {self.max_retries} retries")
                    job.status = AnimationState.STOPPED
                    return job
                
                # Brief delay between frames
                await asyncio.sleep(0.1)
            
            # Animation complete
            job.status = AnimationState.COMPLETED
            job.completion_time = time.time()
            
            # Export final animation data
            await self._finalize_animation(job)
            
            if self.on_animation_complete:
                self.on_animation_complete(job)
            
            logger.info(f"Animation generation complete: {job_id} "
                       f"({len(job.generated_frames)} frames in "
                       f"{job.completion_time - job.start_time:.2f}s)")
            
        except Exception as e:
            job.errors.append(f"Animation generation failed: {str(e)}")
            job.status = AnimationState.STOPPED
            logger.error(f"Animation generation failed: {job_id} - {str(e)}")
        
        return job
    
    async def _generate_single_frame(self, 
                                   job: AnimationJob, 
                                   frame_index: int, 
                                   frame_name: str) -> bool:
        """
        Generate a single frame with validation and retry logic
        
        Implements the ANIMLOGICLAWS PPFCS workflow
        """
        
        for attempt in range(self.max_retries):
            try:
                # Get reference frame for chaining
                reference_frame = self.animlogiclaws.get_reference_for_next_frame()
                
                # Prepare generation parameters
                gen_params = self._prepare_generation_params(
                    job.generation_params, 
                    frame_index, 
                    frame_name
                )
                
                # Generate frame
                if reference_frame and job.sequence.reference_chaining:
                    frame_data = self.ai_generator.generate_with_reference(gen_params, reference_frame)
                else:
                    frame_data = self.ai_generator.generate_image(gen_params)
                
                # Process through ANIMLOGICLAWS
                validation_result = self.animlogiclaws.process_frame(
                    frame_data, 
                    frame_name,
                    gen_params.__dict__
                )
                
                # Check if frame should be regenerated
                if self.animlogiclaws.should_regenerate_frame(validation_result):
                    if attempt < self.max_retries - 1:
                        logger.warning(f"Frame {frame_name} failed validation, retrying "
                                     f"(attempt {attempt + 1}/{self.max_retries})")
                        await asyncio.sleep(self.retry_delay)
                        continue
                    else:
                        logger.error(f"Frame {frame_name} failed validation after all retries")
                        if self.on_frame_failed:
                            self.on_frame_failed(job, f"Validation failed: {validation_result.error_message}")
                        return False
                
                # Frame generation successful
                generated_frame = self.animlogiclaws.generated_frames[-1]
                job.generated_frames.append(generated_frame)
                
                if self.on_frame_generated:
                    self.on_frame_generated(job, generated_frame)
                
                logger.info(f"Generated frame {frame_name} "
                           f"(consistency: {validation_result.consistency_score:.3f})")
                return True
                
            except Exception as e:
                logger.error(f"Error generating frame {frame_name}, attempt {attempt + 1}: {str(e)}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    if self.on_frame_failed:
                        self.on_frame_failed(job, str(e))
                    return False
        
        return False
    
    def _prepare_generation_params(self, 
                                 base_params: GenerationParams,
                                 frame_index: int,
                                 frame_name: str) -> GenerationParams:
        """Prepare generation parameters for specific frame"""
        
        # Create copy of base parameters
        params = GenerationParams(
            prompt=base_params.prompt,
            negative_prompt=base_params.negative_prompt,
            strength=base_params.strength,
            guidance_scale=base_params.guidance_scale,
            num_inference_steps=base_params.num_inference_steps,
            seed=base_params.seed,
            reference_image=base_params.reference_image,
            mask=base_params.mask
        )
        
        # Modify prompt for frame specificity
        if "{frame_name}" in params.prompt:
            params.prompt = params.prompt.replace("{frame_name}", frame_name)
        
        if "{frame_index}" in params.prompt:
            params.prompt = params.prompt.replace("{frame_index}", str(frame_index))
        
        # Adjust seed for variation
        if params.seed is not None:
            params.seed = params.seed + frame_index
        
        return params
    
    async def _finalize_animation(self, job: AnimationJob) -> None:
        """Finalize animation and export results"""
        
        # Create output directory
        job.output_path.mkdir(parents=True, exist_ok=True)
        
        # Export animation data
        data_path = job.output_path / f"{job.job_id}_data.yaml"
        animation_data = self.animlogiclaws.export_animation_data(data_path)
        
        # Save individual frames
        frames_dir = job.output_path / "frames"
        frames_dir.mkdir(exist_ok=True)
        
        for i, frame in enumerate(job.generated_frames):
            frame_path = frames_dir / f"frame_{i:04d}.png"
            from PIL import Image
            Image.fromarray(frame.image_data).save(frame_path)
        
        # Create animation report
        report = {
            'job_id': job.job_id,
            'sequence_name': job.sequence.name,
            'total_frames': len(job.generated_frames),
            'generation_time': job.completion_time - job.start_time if job.completion_time else 0,
            'errors': job.errors,
            'animation_data': animation_data
        }
        
        import yaml
        report_path = job.output_path / f"{job.job_id}_report.yaml"
        with open(report_path, 'w') as f:
            yaml.dump(report, f, default_flow_style=False, indent=2)
        
        logger.info(f"Animation finalized: {job.output_path}")
    
    def get_job_status(self, job_id: str) -> Optional[AnimationJob]:
        """Get current status of animation job"""
        return self.active_jobs.get(job_id)
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel an active animation job"""
        if job_id in self.active_jobs:
            job = self.active_jobs[job_id]
            job.status = AnimationState.STOPPED
            logger.info(f"Cancelled animation job: {job_id}")
            return True
        return False
    
    def list_active_jobs(self) -> List[str]:
        """List all active job IDs"""
        return list(self.active_jobs.keys())

# Convenience functions for easy integration
async def generate_animation_from_config(config_path: str, 
                                       prompt: str,
                                       output_path: str,
                                       ai_generator: Optional[AIGeneratorInterface] = None) -> AnimationJob:
    """
    High-level function to generate animation from config
    """
    
    orchestrator = AnimationOrchestrator(ai_generator)
    
    generation_params = GenerationParams(
        prompt=prompt,
        negative_prompt="blurry, low quality, distorted",
        strength=0.7,
        guidance_scale=7.5
    )
    
    job = orchestrator.create_animation_job(config_path, generation_params, output_path)
    result = await orchestrator.generate_animation(job.job_id)
    
    return result

def create_sample_animation_workflow():
    """Create sample files for testing the complete workflow"""
    
    # Create sample config
    from animlogiclaws_system import create_sample_animation_config
    create_sample_animation_config()
    
    # Create sample usage script
    sample_script = '''"""
Sample Animation Generation Script
"""
import asyncio
from scripts.animation.core.animation_orchestrator import generate_animation_from_config

async def main():
    print("Generating sample animation...")
    
    result = await generate_animation_from_config(
        config_path="animation_configs/sample_walk_cycle.yaml",
        prompt="pixel art character walking, 8-bit style, {frame_name}",
        output_path="output/sample_animation"
    )
    
    print(f"Animation complete! Status: {result.status}")
    print(f"Generated {len(result.generated_frames)} frames")
    print(f"Output saved to: {result.output_path}")

if __name__ == "__main__":
    asyncio.run(main())
'''
    
    with open("sample_animation_generation.py", "w") as f:
        f.write(sample_script)
    
    print("Sample animation workflow created!")
    print("   - animation_configs/sample_walk_cycle.yaml")
    print("   - sample_animation_generation.py")

if __name__ == "__main__":
    print("Animation Orchestrator System Initialized")
    print("Creating sample workflow...")
    create_sample_animation_workflow()
    print("Animation Orchestrator ready for production!")