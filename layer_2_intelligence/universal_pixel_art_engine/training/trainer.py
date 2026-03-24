"""
UPAS LoRA Training System

Comprehensive LoRA training system with accelerate support for sprite datasets.
Supports multiple gaming consoles and advanced training features.
"""

import json
import torch
import torch.nn as nn
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import asdict
import time
from datetime import datetime

from PIL import Image
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
import numpy as np
from tqdm import tqdm

# ML imports
from diffusers import StableDiffusionPipeline, UNet2DConditionModel, DDPMScheduler
from transformers import CLIPTextModel, CLIPTokenizer
from peft import LoraConfig, get_peft_model
from accelerate import Accelerator

from universal_pixel_art_system.core.config import UPASConfig, TrainingConfig
from universal_pixel_art_system.core.logger import get_logger
from universal_pixel_art_system.dataset.processor import SpriteMetadata

logger = get_logger("training.trainer")


class SpriteDataset(Dataset):
    """Dataset class for sprite training"""
    
    def __init__(
        self,
        metadata_file: Path,
        resolution: int = 256,
        console_filter: Optional[str] = None,
        max_samples: Optional[int] = None
    ):
        self.resolution = resolution
        self.console_filter = console_filter
        
        # Load metadata
        with open(metadata_file, 'r') as f:
            metadata_list = json.load(f)
        
        # Filter by console if specified
        if console_filter:
            metadata_list = [m for m in metadata_list if m['console'].lower() == console_filter.lower()]
        
        # Limit samples if specified
        if max_samples:
            metadata_list = metadata_list[:max_samples]
        
        self.metadata = [SpriteMetadata(**m) for m in metadata_list]
        
        # Image transforms
        self.transform = transforms.Compose([
            transforms.Resize((resolution, resolution)),
            transforms.ToTensor(),
            transforms.Normalize([0.5], [0.5])
        ])
        
        logger.info(f"📊 Dataset loaded: {len(self.metadata)} sprites")
        if console_filter:
            logger.info(f"🎮 Console filter: {console_filter}")
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        sprite = self.metadata[idx]
        
        # Load image
        try:
            image = Image.open(sprite.file_path).convert('RGB')
            image = self.transform(image)
        except Exception as e:
            logger.warning(f"Failed to load image {sprite.file_path}: {e}")
            # Return a blank image if loading fails
            image = torch.zeros(3, self.resolution, self.resolution)
        
        return {
            'image': image,
            'caption': sprite.caption,
            'sprite_type': sprite.sprite_type,
            'console': sprite.console,
            'tags': sprite.tags
        }


class LoRATrainer:
    """Comprehensive LoRA trainer for sprite datasets"""
    
    def __init__(self, config: UPASConfig):
        self.config = config
        self.training_config = config.training_config
        
        # Initialize accelerator
        self.accelerator = Accelerator(
            mixed_precision=self.training_config.mixed_precision,
            gradient_accumulation_steps=self.training_config.gradient_accumulation_steps
        )
        
        # Training state
        self.global_step = 0
        self.best_loss = float('inf')
        self.training_history = []
        
        logger.info("🚀 LoRA Trainer initialized")
    
    def setup_model(self) -> None:
        """Setup the base model and LoRA configuration"""
        logger.info("🔧 Setting up model and LoRA configuration...")
        
        # Load base Stable Diffusion model
        self.pipeline = StableDiffusionPipeline.from_pretrained(
            self.training_config.base_model,
            torch_dtype=torch.float32,  # Use float32 for stability
            safety_checker=None,
            requires_safety_checker=False
        )
        
        # Configure LoRA
        lora_config = LoraConfig(
            r=self.training_config.lora_rank,
            lora_alpha=self.training_config.lora_alpha,
            target_modules=self.training_config.target_modules,
            lora_dropout=self.training_config.lora_dropout,
        )
        
        # Apply LoRA to UNet
        self.unet = get_peft_model(self.pipeline.unet, lora_config)
        self.vae = self.pipeline.vae
        self.text_encoder = self.pipeline.text_encoder
        self.tokenizer = self.pipeline.tokenizer
        
        # Setup noise scheduler
        self.noise_scheduler = DDPMScheduler.from_pretrained(
            self.training_config.base_model,
            subfolder="scheduler"
        )
        
        logger.info(f"✅ Model setup complete:")
        logger.info(f"   🎯 Base model: {self.training_config.base_model}")
        logger.info(f"   📐 LoRA rank: {self.training_config.lora_rank}")
        logger.info(f"   📈 LoRA alpha: {self.training_config.lora_alpha}")
    
    def setup_datasets(
        self,
        metadata_file: Path,
        console_filter: Optional[str] = None
    ) -> Tuple[DataLoader, Optional[DataLoader]]:
        """Setup training and validation datasets"""
        logger.info("📚 Setting up datasets...")
        
        # Create full dataset
        full_dataset = SpriteDataset(
            metadata_file=metadata_file,
            resolution=self.training_config.resolution,
            console_filter=console_filter,
            max_samples=self.training_config.max_train_samples
        )
        
        # Split into train/validation
        if self.training_config.validation_split > 0:
            total_size = len(full_dataset)
            val_size = int(total_size * self.training_config.validation_split)
            train_size = total_size - val_size
            
            train_dataset, val_dataset = torch.utils.data.random_split(
                full_dataset, [train_size, val_size]
            )
            
            # Create data loaders
            train_loader = DataLoader(
                train_dataset,
                batch_size=self.training_config.train_batch_size,
                shuffle=True,
                num_workers=0  # Avoid multiprocessing issues
            )
            
            val_loader = DataLoader(
                val_dataset,
                batch_size=self.training_config.train_batch_size,
                shuffle=False,
                num_workers=0
            )
            
            logger.info(f"📊 Training samples: {len(train_dataset)}")
            logger.info(f"📊 Validation samples: {len(val_dataset)}")
            
            return train_loader, val_loader
        else:
            # No validation split
            train_loader = DataLoader(
                full_dataset,
                batch_size=self.training_config.train_batch_size,
                shuffle=True,
                num_workers=0
            )
            
            logger.info(f"📊 Training samples: {len(full_dataset)}")
            
            return train_loader, None
    
    def setup_training_components(self, train_loader: DataLoader, val_loader: Optional[DataLoader]):
        """Setup optimizer and training components"""
        logger.info("⚙️  Setting up training components...")
        
        # Optimizer (only train LoRA parameters)
        self.optimizer = torch.optim.AdamW(
            self.unet.parameters(),
            lr=self.training_config.learning_rate,
            weight_decay=self.training_config.weight_decay
        )
        
        # Learning rate scheduler
        self.lr_scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            self.optimizer,
            T_max=len(train_loader) * self.training_config.num_train_epochs
        )
        
        # Prepare for accelerator
        self.unet, self.optimizer, train_loader, self.lr_scheduler = self.accelerator.prepare(
            self.unet, self.optimizer, train_loader, self.lr_scheduler
        )
        
        if val_loader:
            val_loader = self.accelerator.prepare(val_loader)
        
        logger.info("✅ Training components ready")
        
        return train_loader, val_loader
    
    def train(
        self,
        metadata_file: Path,
        output_dir: Path,
        console_filter: Optional[str] = None,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute complete LoRA training pipeline.
        
        Args:
            metadata_file: Path to sprite metadata JSON
            output_dir: Directory for saving models and logs
            console_filter: Optional console filter
            model_name: Optional custom model name
            
        Returns:
            Training results and metrics
        """
        start_time = time.time()
        
        if not model_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            console_suffix = f"_{console_filter}" if console_filter else ""
            model_name = f"upas_lora{console_suffix}_{timestamp}"
        
        logger.info("🎯 Starting UPAS LoRA Training")
        logger.info("=" * 80)
        logger.info(f"🎮 Console: {console_filter or 'All'}")
        logger.info(f"📁 Output: {output_dir}")
        logger.info(f"🏷️  Model: {model_name}")
        logger.info("=" * 80)
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup model
        self.setup_model()
        
        # Setup datasets
        train_loader, val_loader = self.setup_datasets(metadata_file, console_filter)
        
        # Setup training components
        train_loader, val_loader = self.setup_training_components(train_loader, val_loader)
        
        # Training loop
        for epoch in range(self.training_config.num_train_epochs):
            epoch_start = time.time()
            
            # Training phase
            train_loss = self._train_epoch(train_loader, epoch)
            
            # Validation phase
            val_loss = None
            if val_loader:
                val_loss = self._validate_epoch(val_loader, epoch)
            
            # Save checkpoint
            if train_loss < self.best_loss:
                self.best_loss = train_loss
                self._save_checkpoint(output_dir, model_name, epoch, train_loss, is_best=True)
            
            # Regular checkpoint
            if (epoch + 1) % 5 == 0:
                self._save_checkpoint(output_dir, model_name, epoch, train_loss)
            
            # Log epoch results
            epoch_time = time.time() - epoch_start
            logger.info(f"🏁 Epoch {epoch + 1}/{self.training_config.num_train_epochs}")
            logger.info(f"   📊 Train Loss: {train_loss:.6f}")
            if val_loss:
                logger.info(f"   📊 Val Loss: {val_loss:.6f}")
            logger.info(f"   ⏱️  Time: {epoch_time:.1f}s")
        
        # Final save
        final_path = self._save_checkpoint(output_dir, f"{model_name}_final", 
                                         self.training_config.num_train_epochs - 1, 
                                         self.best_loss, is_best=True)
        
        # Training complete
        total_time = time.time() - start_time
        minutes, seconds = divmod(total_time, 60)
        
        logger.info("🎉 Training Complete!")
        logger.info("=" * 80)
        logger.info(f"⏱️  Total time: {int(minutes)}:{int(seconds):02d}")
        logger.info(f"🎯 Best loss: {self.best_loss:.6f}")
        logger.info(f"💾 Final model: {final_path}")
        logger.info("=" * 80)
        
        # Generate training report
        report = self._generate_training_report(output_dir, model_name, total_time)
        
        return report
    
    def _train_epoch(self, train_loader: DataLoader, epoch: int) -> float:
        """Train for one epoch"""
        self.unet.train()
        total_loss = 0.0
        num_batches = 0
        
        progress_bar = tqdm(
            train_loader,
            desc=f"Epoch {epoch + 1} Training",
            leave=False
        )
        
        for step, batch in enumerate(progress_bar):
            with self.accelerator.accumulate(self.unet):
                # Encode images to latent space
                latents = self.vae.encode(batch['image']).latent_dist.sample()
                latents = latents * self.vae.config.scaling_factor
                
                # Sample noise
                noise = torch.randn_like(latents)
                timesteps = torch.randint(
                    0, self.noise_scheduler.config.num_train_timesteps,
                    (latents.shape[0],), device=latents.device
                )
                
                # Add noise to latents
                noisy_latents = self.noise_scheduler.add_noise(latents, noise, timesteps)
                
                # Encode text
                text_inputs = self.tokenizer(
                    batch['caption'],
                    padding=True,
                    truncation=True,
                    return_tensors='pt'
                ).to(self.accelerator.device)
                
                encoder_hidden_states = self.text_encoder(text_inputs.input_ids)[0]
                
                # Predict noise
                noise_pred = self.unet(noisy_latents, timesteps, encoder_hidden_states).sample
                
                # Calculate loss
                loss = nn.functional.mse_loss(noise_pred, noise)
                
                # Backward pass
                self.accelerator.backward(loss)
                
                if self.accelerator.sync_gradients:
                    self.accelerator.clip_grad_norm_(self.unet.parameters(), 1.0)
                
                self.optimizer.step()
                self.lr_scheduler.step()
                self.optimizer.zero_grad()
                
                total_loss += loss.item()
                num_batches += 1
                self.global_step += 1
                
                # Update progress bar
                progress_bar.set_postfix({
                    'loss': f"{loss.item():.6f}",
                    'avg_loss': f"{total_loss/num_batches:.6f}",
                    'lr': f"{self.lr_scheduler.get_last_lr()[0]:.2e}"
                })
                
                # Periodic logging
                if self.global_step % self.training_config.logging_steps == 0:
                    logger.info(f"Step {self.global_step}: loss = {loss.item():.6f}")
        
        return total_loss / num_batches if num_batches > 0 else 0.0
    
    def _validate_epoch(self, val_loader: DataLoader, epoch: int) -> float:
        """Validate for one epoch"""
        self.unet.eval()
        total_loss = 0.0
        num_batches = 0
        
        with torch.no_grad():
            for batch in tqdm(val_loader, desc=f"Epoch {epoch + 1} Validation", leave=False):
                # Same forward pass as training but without gradients
                latents = self.vae.encode(batch['image']).latent_dist.sample()
                latents = latents * self.vae.config.scaling_factor
                
                noise = torch.randn_like(latents)
                timesteps = torch.randint(
                    0, self.noise_scheduler.config.num_train_timesteps,
                    (latents.shape[0],), device=latents.device
                )
                
                noisy_latents = self.noise_scheduler.add_noise(latents, noise, timesteps)
                
                text_inputs = self.tokenizer(
                    batch['caption'],
                    padding=True,
                    truncation=True,
                    return_tensors='pt'
                ).to(self.accelerator.device)
                
                encoder_hidden_states = self.text_encoder(text_inputs.input_ids)[0]
                noise_pred = self.unet(noisy_latents, timesteps, encoder_hidden_states).sample
                
                loss = nn.functional.mse_loss(noise_pred, noise)
                total_loss += loss.item()
                num_batches += 1
        
        return total_loss / num_batches if num_batches > 0 else 0.0
    
    def _save_checkpoint(
        self,
        output_dir: Path,
        model_name: str,
        epoch: int,
        loss: float,
        is_best: bool = False
    ) -> Path:
        """Save model checkpoint"""
        suffix = "_best" if is_best else f"_epoch_{epoch}"
        checkpoint_name = f"{model_name}{suffix}"
        checkpoint_path = output_dir / checkpoint_name
        
        # Save LoRA weights
        self.unet.save_pretrained(checkpoint_path)
        
        # Save training metadata
        metadata = {
            "epoch": epoch,
            "global_step": self.global_step,
            "loss": loss,
            "best_loss": self.best_loss,
            "model_name": model_name,
            "training_config": asdict(self.training_config),
            "timestamp": datetime.now().isoformat()
        }
        
        metadata_file = checkpoint_path / "training_metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        if is_best:
            logger.info(f"💾 Best model saved: {checkpoint_path}")
        else:
            logger.info(f"💾 Checkpoint saved: {checkpoint_path}")
        
        return checkpoint_path
    
    def _generate_training_report(
        self,
        output_dir: Path,
        model_name: str,
        total_time: float
    ) -> Dict[str, Any]:
        """Generate comprehensive training report"""
        report = {
            "model_name": model_name,
            "training_config": asdict(self.training_config),
            "training_results": {
                "total_time_seconds": total_time,
                "total_epochs": self.training_config.num_train_epochs,
                "global_steps": self.global_step,
                "best_loss": self.best_loss,
                "final_lr": self.lr_scheduler.get_last_lr()[0] if hasattr(self, 'lr_scheduler') else None
            },
            "system_info": {
                "device": str(self.accelerator.device),
                "mixed_precision": self.training_config.mixed_precision,
                "gradient_accumulation": self.training_config.gradient_accumulation_steps
            },
            "timestamp": datetime.now().isoformat()
        }
        
        # Save report
        report_file = output_dir / f"{model_name}_training_report.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"📊 Training report saved: {report_file}")
        
        return report