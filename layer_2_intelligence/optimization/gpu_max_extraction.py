"""
GPU-Optimized Maximum Extraction LoRA Training
Extracts every possible learning signal from the tutorial GIF
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from max_extraction_config import MAX_EXTRACTION_CONFIG
from max_extraction_builder import MaxExtractionDatasetBuilder
from lora_trainer import PixelArtLoRATrainer
from lora_validator import LoRAValidator
import torch
import time
from datetime import datetime

class GPUOptimizedMaxExtractor:
    """GPU-optimized maximum extraction training pipeline"""
    
    def __init__(self, tutorial_path: str):
        self.tutorial_path = Path(tutorial_path)
        self.config = MAX_EXTRACTION_CONFIG
        
        # Update paths
        self.config.dataset.input_gif_path = str(self.tutorial_path)
        
        # Create experiment directory with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        experiment_name = f"max_extraction_gpu_{timestamp}"
        self.experiment_dir = Path("lora_experiments") / experiment_name
        self.config.dataset.output_dir = str(self.experiment_dir)
        
        # GPU optimizations
        self.setup_gpu_optimizations()
        
        print(f"🚀 GPU-Optimized Maximum Extraction Pipeline")
        print(f"Tutorial: {self.tutorial_path.name}")
        print(f"Experiment: {experiment_name}")
        print(f"Output: {self.experiment_dir}")
    
    def setup_gpu_optimizations(self):
        """Configure GPU-specific optimizations"""
        if not torch.cuda.is_available():
            print("⚠️  No GPU detected, falling back to CPU (will be much slower)")
            self.config.training.batch_size = 2
            self.config.training.mixed_precision = None
            self.config.training.use_cpu_offload = True
            return
        
        # GPU detected - optimize settings
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
        
        print(f"🎯 GPU Detected: {gpu_name}")
        print(f"💾 GPU Memory: {gpu_memory:.1f} GB")
        
        # Optimize based on GPU memory
        if gpu_memory >= 24:  # RTX 3090/4090, A100, etc.
            print("🔥 High-end GPU detected - Maximum settings")
            self.config.training.batch_size = 8
            self.config.lora.rank = 256
            self.config.training.gradient_accumulation_steps = 1
            
        elif gpu_memory >= 12:  # RTX 3080Ti, 4070Ti, etc.
            print("💪 High-performance GPU detected - Optimized settings")
            self.config.training.batch_size = 6
            self.config.lora.rank = 128
            self.config.training.gradient_accumulation_steps = 1
            
        elif gpu_memory >= 8:  # RTX 3070, 4060Ti, etc.
            print("👍 Good GPU detected - Balanced settings")
            self.config.training.batch_size = 4
            self.config.lora.rank = 96
            self.config.training.gradient_accumulation_steps = 2
            
        else:  # RTX 3060, older cards
            print("⚡ Entry-level GPU detected - Memory optimized settings")
            self.config.training.batch_size = 2
            self.config.lora.rank = 64
            self.config.training.gradient_accumulation_steps = 4
            self.config.training.use_cpu_offload = True
        
        # Enable all GPU optimizations
        self.config.training.mixed_precision = "fp16"
        self.config.training.enable_xformers = True
        self.config.lora.use_8bit_adam = True
        self.config.training.pin_memory = True
        self.config.training.num_workers = min(8, self.config.training.batch_size * 2)
        
        print(f"⚙️  Optimized Settings:")
        print(f"   Batch Size: {self.config.training.batch_size}")
        print(f"   LoRA Rank: {self.config.lora.rank}")
        print(f"   Gradient Accumulation: {self.config.training.gradient_accumulation_steps}")
        print(f"   Effective Batch Size: {self.config.training.batch_size * self.config.training.gradient_accumulation_steps}")
    
    def estimate_training_time(self):
        """Estimate training time based on GPU and settings"""
        base_time_per_epoch = 2.0  # minutes for RTX 3080
        
        # Adjust for GPU performance
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3) if torch.cuda.is_available() else 4
        
        if gpu_memory >= 24:
            gpu_multiplier = 0.6  # Fast GPU
        elif gpu_memory >= 12:
            gpu_multiplier = 1.0  # Reference GPU (RTX 3080)
        elif gpu_memory >= 8:
            gpu_multiplier = 1.4  # Slower GPU
        else:
            gpu_multiplier = 2.5  # Much slower GPU
        
        # Adjust for batch size and rank
        complexity_multiplier = (self.config.lora.rank / 64) * (4 / self.config.training.batch_size)
        
        estimated_minutes_per_epoch = base_time_per_epoch * gpu_multiplier * complexity_multiplier
        total_estimated_hours = (estimated_minutes_per_epoch * self.config.training.num_epochs) / 60
        
        print(f"⏱️  Estimated Training Time: {total_estimated_hours:.1f} hours")
        print(f"   ({estimated_minutes_per_epoch:.1f} minutes per epoch)")
        
        return total_estimated_hours
    
    def run_maximum_extraction(self):
        """Run the complete maximum extraction pipeline"""
        start_time = time.time()
        
        print(f"\n🎯 Starting Maximum Extraction from: {self.tutorial_path.name}")
        
        # Phase 1: Maximum dataset extraction
        print(f"\n📊 Phase 1: Maximum Dataset Extraction")
        try:
            builder = MaxExtractionDatasetBuilder(self.config)
            dataset_metadata = builder.process_gif(str(self.tutorial_path))
            
            # Create training manifest
            manifest_path = builder.create_training_manifest()
            
            # Generate preview grid
            preview_path = builder.generate_preview_grid((8, 8))  # Larger grid for more samples
            
            extraction_time = time.time() - start_time
            print(f"✅ Dataset extraction completed in {extraction_time/60:.1f} minutes")
            print(f"📈 Extracted {dataset_metadata['total_training_samples']} training samples")
            
        except Exception as e:
            print(f"❌ Dataset extraction failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Phase 2: GPU-optimized training
        print(f"\n🚀 Phase 2: GPU-Optimized LoRA Training")
        training_start = time.time()
        
        try:
            # Estimate training time
            estimated_hours = self.estimate_training_time()
            
            # Create trainer with GPU optimizations
            trainer = PixelArtLoRATrainer(self.config)
            
            # Start training
            print(f"🎯 Training Configuration:")
            print(f"   Total samples: {dataset_metadata['total_training_samples']}")
            print(f"   Epochs: {self.config.training.num_epochs}")
            print(f"   LoRA rank: {self.config.lora.rank}")
            print(f"   Batch size: {self.config.training.batch_size}")
            print(f"   Learning rate: {self.config.lora.learning_rate}")
            
            trainer.train()
            
            training_time = time.time() - training_start
            print(f"✅ Training completed in {training_time/3600:.1f} hours")
            
            # Find best checkpoint
            checkpoint_dir = self.experiment_dir / "checkpoints"
            best_checkpoint = checkpoint_dir / "best_checkpoint.pt"
            
            if not best_checkpoint.exists():
                checkpoints = list(checkpoint_dir.glob("checkpoint_epoch_*.pt"))
                if checkpoints:
                    best_checkpoint = max(checkpoints, key=lambda p: p.stat().st_mtime)
                else:
                    print("❌ No checkpoint found")
                    return False
            
        except Exception as e:
            print(f"❌ Training failed: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Phase 3: Enhanced validation
        print(f"\n🔍 Phase 3: Enhanced Model Validation")
        validation_start = time.time()
        
        try:
            validator = LoRAValidator(self.config, str(best_checkpoint))
            
            # Generate extensive samples
            tutorial_samples = validator.generate_tutorial_style_samples()
            
            # Create validation report
            report_path = validator.create_validation_report()
            
            validation_time = time.time() - validation_start
            print(f"✅ Validation completed in {validation_time/60:.1f} minutes")
            
        except Exception as e:
            print(f"❌ Validation failed: {e}")
            import traceback
            traceback.print_exc()
        
        # Final summary
        total_time = time.time() - start_time
        
        print(f"\n🎉 MAXIMUM EXTRACTION COMPLETE!")
        print(f"⏱️  Total Time: {total_time/3600:.1f} hours")
        print(f"📊 Results Summary:")
        print(f"   📁 Experiment: {self.experiment_dir}")
        print(f"   🎯 Model: {best_checkpoint}")
        print(f"   📈 Training Samples: {dataset_metadata['total_training_samples']}")
        print(f"   🔬 Extraction Techniques: {len(dataset_metadata['extraction_techniques'])}")
        print(f"   🖼️  Generated Samples: {len(tutorial_samples) if 'tutorial_samples' in locals() else 'N/A'}")
        
        # Usage instructions
        print(f"\n📝 Next Steps:")
        print(f"1. Check samples: {self.experiment_dir}/validation/samples/")
        print(f"2. Review report: {self.experiment_dir}/validation/validation_report.json")
        print(f"3. Use model checkpoint: {best_checkpoint}")
        
        # Generate usage example
        self.create_usage_example(str(best_checkpoint))
        
        return True
    
    def create_usage_example(self, checkpoint_path: str):
        """Create example usage script"""
        usage_script = f"""
# Example: Using your trained maximum extraction LoRA model

from diffusers import StableDiffusionPipeline
from peft import PeftModel
import torch

# Load the pipeline
pipeline = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
    device_map="auto"
)

# Load your trained LoRA
pipeline.unet = PeftModel.from_pretrained(
    pipeline.unet, 
    "{checkpoint_path.replace(chr(92), '/')}"
)

# Generate pixel art with learned movement principles
prompts = [
    "pixel art animation tutorial, movement principles, character walking, step 1",
    "pixel art animation tutorial, movement principles, character walking, step 2", 
    "pixel art animation tutorial, movement principles, character walking, step 3",
    "pixel art animation tutorial, movement principles, character walking, step 4"
]

for i, prompt in enumerate(prompts):
    image = pipeline(
        prompt,
        height=512, width=512,
        num_inference_steps=20,
        guidance_scale=7.5,
        generator=torch.Generator().manual_seed(42 + i)
    ).images[0]
    
    image.save(f"generated_movement_step_{{i+1}}.png")
    print(f"Generated step {{i+1}}")

print("Animation sequence generated with learned movement principles!")
"""
        
        usage_path = self.experiment_dir / "usage_example.py"
        with open(usage_path, 'w') as f:
            f.write(usage_script.strip())
        
        print(f"4. Usage example: {usage_path}")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="GPU-Optimized Maximum Extraction LoRA Training")
    parser.add_argument("--tutorial", type=str, 
                       default="training_gifs/06_tutorials_docs/1 Pixel Movement.gif",
                       help="Path to tutorial GIF file")
    
    args = parser.parse_args()
    
    # Validate tutorial file exists
    tutorial_path = Path(args.tutorial)
    if not tutorial_path.exists():
        print(f"❌ Tutorial file not found: {tutorial_path}")
        print(f"Looking in: {tutorial_path.absolute()}")
        return 1
    
    # Create and run maximum extractor
    extractor = GPUOptimizedMaxExtractor(args.tutorial)
    success = extractor.run_maximum_extraction()
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())