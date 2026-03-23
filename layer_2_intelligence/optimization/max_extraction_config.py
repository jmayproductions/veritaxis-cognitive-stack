"""
Maximum Extraction LoRA Configuration
Designed to extract every possible learning signal from a single tutorial GIF
"""

from lora_training_config import CompletePipelineConfig, LoRAConfig, TrainingConfig, DatasetConfig, ModelConfig, TutorialType
from dataclasses import dataclass

# GPU-optimized maximum extraction configuration
MAX_EXTRACTION_CONFIG = CompletePipelineConfig(
    lora=LoRAConfig(
        rank=128,                    # High rank for maximum detail capture
        alpha=64.0,                  # Strong adaptation scaling
        dropout=0.05,                # Lower dropout for more learning
        learning_rate=8e-5,          # Careful learning rate for deep understanding
        weight_decay=0.005,          # Light regularization
        use_8bit_adam=True,          # GPU memory optimization
        gradient_checkpointing=True   # More memory efficient
    ),
    
    dataset=DatasetConfig(
        # Extract everything possible
        target_resolution=(512, 512),        # High resolution for detail
        extract_frames=True,                 # All individual frames
        frame_step=1,                        # Don't skip any frames
        max_frames=0,                        # No frame limit - use all
        
        # Advanced extraction techniques
        extract_before_after=True,           # Transformation pairs
        extract_progressions=True,           # Sequence understanding
        
        # Rich caption generation
        generate_captions=True,
        detailed_captions=True,
        caption_prefix="pixel art animation tutorial, movement principles, timing and spacing, ",
        
        # No augmentation to preserve tutorial accuracy
        enable_augmentation=False,
        horizontal_flip=False,
        rotation_range=0,
        
        tutorial_type=TutorialType.MOVEMENT
    ),
    
    training=TrainingConfig(
        experiment_name="pixel_movement_max_extraction",
        
        # Extended training for deep learning
        num_epochs=200,                      # More epochs for thorough learning
        batch_size=4,                        # GPU-optimized batch size
        
        # Advanced learning schedule
        lr_scheduler="cosine",
        lr_warmup_steps=200,
        lr_min_ratio=0.05,
        
        # Gradient optimization
        gradient_accumulation_steps=2,       # Effective batch size 8
        max_grad_norm=0.5,                   # Tighter gradient clipping
        
        # GPU optimizations
        mixed_precision="fp16",              # Half precision for speed
        use_cpu_offload=False,               # Keep on GPU for speed
        enable_xformers=True,                # Memory efficient attention
        
        # Frequent validation and sampling
        validation_split=0.15,               # Smaller val set, more training data
        validation_every_n_steps=50,         # Frequent validation
        generate_samples_every_n_steps=100,  # More sample generation
        save_every_n_epochs=10,              # Regular checkpoints
        
        # GPU settings
        device="auto",
        num_workers=6,                       # More data loading threads
        pin_memory=True
    ),
    
    model=ModelConfig(
        base_model="runwayml/stable-diffusion-v1-5",
        
        # Pixel art optimizations
        enable_pixel_art_optimization=True,
        preserve_sharp_edges=True,
        color_quantization=False,            # Keep full color range for learning
        
        # Enhanced conditioning
        use_text_conditioning=True,
        use_timestep_conditioning=True,
        use_class_conditioning=False,
        
        # Focus on mid-level features for pixel art
        attention_resolutions=[16, 8, 4]     # Multi-scale attention
    ),
    
    # Maximum extraction features
    enable_tutorial_processing=True,
    enable_progression_learning=True,
    enable_before_after_learning=True,
    save_intermediate_steps=True,
    generate_comparison_grids=True,
    export_safetensors=True
)

# Register this configuration
from lora_training_config import PRESET_CONFIGS
PRESET_CONFIGS["pixel_movement_max_extraction"] = MAX_EXTRACTION_CONFIG