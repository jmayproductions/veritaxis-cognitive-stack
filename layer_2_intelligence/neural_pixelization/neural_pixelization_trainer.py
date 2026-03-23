"""
Neural Pixelization System - Training Pipeline
===============================================

Comprehensive training pipeline for aliasing-aware and cell-controllable pixelization
including AliasNet pre-training, bi-directional training cycles, unpaired data training,
and cell size control with LMCL loss enforcement.

Training Phases:
1. AliasNet Pre-training: Train anti-aliasing removal network
2. Main Training: Bi-directional cycles with cell size control
3. Fine-tuning: Advanced techniques and quality refinement

Training Strategies:
- Unpaired training with cycle consistency
- Cell size classification with LMCL loss
- Adversarial training with gradient penalty
- Progressive training with increasing complexity

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import torch.nn.functional as F
from torch.cuda.amp import GradScaler, autocast
import numpy as np
import os
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from tqdm import tqdm
import matplotlib.pyplot as plt
from PIL import Image
import torchvision.transforms as transforms
import warnings

# Import our modules
from neural_pixelization_core import (
    PixelizationNetwork, CellStructureEncoder, ImageToPixelArtNet, 
    AliasNet, PixelArtToImageNet, NumericalEncoder
)
from neural_pixelization_losses import (
    PixelizationLossSystem, LargeMarginCosineLoss, AdversarialLoss,
    PerceptualLoss, AliasNetPretrainingLoss, LossTracker, GradientPenalty
)
from neural_pixelization_data import (
    PixelizationDataModule, DatasetConfig, DatasetBuilder
)

@dataclass
class TrainingConfig:
    """Configuration for training pipeline."""
    # General training
    num_epochs: int = 100
    batch_size: int = 2
    learning_rate: float = 0.0002
    beta1: float = 0.5
    beta2: float = 0.999
    weight_decay: float = 1e-4
    
    # Training phases
    aliasnet_pretrain_epochs: int = 20
    main_training_epochs: int = 80
    
    # Loss weights
    adversarial_weight: float = 1.0
    cycle_weight: float = 10.0
    l1_weight: float = 8.0
    identity_weight: float = 10.0
    lmcl_weight: float = 1.0
    
    # Gradient penalty
    gradient_penalty_weight: float = 10.0
    
    # Training schedule
    warmup_epochs: int = 5
    lr_decay_epochs: List[int] = None
    lr_decay_factor: float = 0.5
    
    # Mixed precision
    use_amp: bool = True
    
    # Model checkpointing
    save_every: int = 5
    save_best: bool = True
    save_last: bool = True
    
    # Logging and visualization
    log_every: int = 100
    visualize_every: int = 500
    num_vis_samples: int = 4
    
    # Device and workers
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
    num_workers: int = 4
    pin_memory: bool = True
    
    def __post_init__(self):
        if self.lr_decay_epochs is None:
            self.lr_decay_epochs = [40, 70, 90]

class PixelizationTrainer:
    """Main trainer for neural pixelization system."""
    
    def __init__(self, config: TrainingConfig, data_config: DatasetConfig, 
                 save_dir: str = "training_output"):
        self.config = config
        self.data_config = data_config
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)
        
        # Training state
        self.current_epoch = 0
        self.global_step = 0
        self.best_loss = float('inf')
        self.training_phase = "initialization"
        
        # Device setup
        self.device = torch.device(config.device)
        print(f"Using device: {self.device}")
        
        # Initialize components
        self._init_models()
        self._init_optimizers()
        self._init_loss_systems()
        self._init_data()
        
        # Mixed precision
        self.scaler = GradScaler() if config.use_amp else None
        
        # Training metrics
        self.train_losses = []
        self.val_losses = []
        
        # Save config
        self._save_config()
        
    def _init_models(self):
        """Initialize all neural network models."""
        print("Initializing models...")
        
        # Main pixelization network
        self.pixelization_net = PixelizationNetwork().to(self.device)
        
        # Individual components for specific training
        self.csenc = self.pixelization_net.csenc
        self.i2pnet = self.pixelization_net.i2pnet
        self.aliasnet = self.pixelization_net.aliasnet
        self.p2inet = self.pixelization_net.p2inet
        self.numenc = self.pixelization_net.numenc
        
        # Model summary
        total_params = sum(p.numel() for p in self.pixelization_net.parameters())
        trainable_params = sum(p.numel() for p in self.pixelization_net.parameters() if p.requires_grad)
        
        print(f"Model initialized:")
        print(f"  Total parameters: {total_params:,}")
        print(f"  Trainable parameters: {trainable_params:,}")
        
    def _init_optimizers(self):
        """Initialize optimizers for different components."""
        print("Initializing optimizers...")
        
        # Main optimizers
        self.optimizer_G = optim.Adam(
            list(self.i2pnet.parameters()) + list(self.p2inet.parameters()),
            lr=self.config.learning_rate,
            betas=(self.config.beta1, self.config.beta2),
            weight_decay=self.config.weight_decay
        )
        
        self.optimizer_D = optim.Adam(
            self.numenc.parameters(),
            lr=self.config.learning_rate,
            betas=(self.config.beta1, self.config.beta2),
            weight_decay=self.config.weight_decay
        )
        
        # AliasNet optimizer (for pre-training)
        self.optimizer_alias = optim.Adam(
            self.aliasnet.parameters(),
            lr=self.config.learning_rate,
            betas=(self.config.beta1, self.config.beta2),
            weight_decay=self.config.weight_decay
        )
        
        # Cell Structure Encoder optimizer
        self.optimizer_csenc = optim.Adam(
            self.csenc.parameters(),
            lr=self.config.learning_rate * 0.1,  # Lower LR for pre-trained features
            betas=(self.config.beta1, self.config.beta2),
            weight_decay=self.config.weight_decay
        )
        
        # Learning rate schedulers
        self.scheduler_G = optim.lr_scheduler.MultiStepLR(
            self.optimizer_G, 
            milestones=self.config.lr_decay_epochs,
            gamma=self.config.lr_decay_factor
        )
        
        self.scheduler_D = optim.lr_scheduler.MultiStepLR(
            self.optimizer_D,
            milestones=self.config.lr_decay_epochs, 
            gamma=self.config.lr_decay_factor
        )
        
    def _init_loss_systems(self):
        """Initialize loss calculation systems."""
        print("Initializing loss systems...")
        
        # Main pixelization loss system
        self.pixelization_loss = PixelizationLossSystem(
            adversarial_weight=self.config.adversarial_weight,
            cycle_weight=self.config.cycle_weight,
            l1_weight=self.config.l1_weight,
            identity_weight=self.config.identity_weight,
            lmcl_weight=self.config.lmcl_weight
        ).to(self.device)
        
        # AliasNet pre-training loss
        self.alias_loss = AliasNetPretrainingLoss().to(self.device)
        
        # Gradient penalty for discriminator
        self.gradient_penalty = GradientPenalty(self.config.gradient_penalty_weight)
        
        # Loss tracker
        self.loss_tracker = LossTracker()
        
    def _init_data(self):
        """Initialize data loading."""
        print("Initializing data...")
        
        # Data module
        self.data_module = PixelizationDataModule(self.data_config)
        self.data_module.setup_datasets()
        
        # Get cell size weights for LMCL loss
        self.cell_size_weights = self.data_module.get_cell_size_weights().to(self.device)
        
        # Update LMCL loss with weights
        if hasattr(self.pixelization_loss, 'lmcl_loss'):
            self.pixelization_loss.lmcl_loss.update_class_weights(self.cell_size_weights)
        
    def _save_config(self):
        """Save training configuration."""
        config_path = self.save_dir / "config.json"
        
        config_dict = {
            'training_config': asdict(self.config),
            'data_config': asdict(self.data_config)
        }
        
        with open(config_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        
        print(f"Configuration saved to {config_path}")
        
    def train(self):
        """Main training loop."""
        print("Starting neural pixelization training...")
        print(f"Training phases:")
        print(f"  1. AliasNet pre-training: {self.config.aliasnet_pretrain_epochs} epochs")
        print(f"  2. Main training: {self.config.main_training_epochs} epochs")
        print(f"  Total: {self.config.num_epochs} epochs")
        print()
        
        # Phase 1: AliasNet pre-training
        if self.config.aliasnet_pretrain_epochs > 0:
            self.training_phase = "aliasnet_pretrain"
            print("=" * 60)
            print("PHASE 1: AliasNet Pre-training")
            print("=" * 60)
            
            self._pretrain_aliasnet()
            
        # Phase 2: Main training  
        self.training_phase = "main_training"
        print("=" * 60)
        print("PHASE 2: Main Training")
        print("=" * 60)
        
        self._main_training()
        
        print("Training completed!")
        self._save_final_results()
        
    def _pretrain_aliasnet(self):
        """Pre-train AliasNet for anti-aliasing removal."""
        print("Pre-training AliasNet...")
        
        # Get aliasing dataloader
        train_loader = self.data_module.get_aliasing_dataloader('train')
        val_loader = self.data_module.get_aliasing_dataloader('val')
        
        if len(train_loader) == 0:
            print("Warning: No aliasing data available, skipping AliasNet pre-training")
            return
            
        self.aliasnet.train()
        
        for epoch in range(self.config.aliasnet_pretrain_epochs):
            epoch_loss = 0.0
            num_batches = 0
            
            pbar = tqdm(train_loader, desc=f"AliasNet Epoch {epoch+1}")
            
            for batch_idx, batch in enumerate(pbar):
                self.optimizer_alias.zero_grad()
                
                original = batch['original'].to(self.device)
                aliased = batch['aliased'].to(self.device)
                
                with autocast(enabled=self.config.use_amp):
                    # AliasNet: aliased -> original
                    dealiased = self.aliasnet(aliased)
                    
                    # Calculate loss
                    loss = self.alias_loss(dealiased, original)
                
                # Backward pass
                if self.config.use_amp:
                    self.scaler.scale(loss).backward()
                    self.scaler.step(self.optimizer_alias)
                    self.scaler.update()
                else:
                    loss.backward()
                    self.optimizer_alias.step()
                
                epoch_loss += loss.item()
                num_batches += 1
                
                # Update progress bar
                pbar.set_postfix({'Loss': f"{loss.item():.4f}"})
                
                self.global_step += 1
                
                # Log training
                if self.global_step % self.config.log_every == 0:
                    self.loss_tracker.update('aliasnet_pretrain', {
                        'loss': loss.item(),
                        'epoch': epoch,
                        'step': self.global_step
                    })
            
            # Validation
            val_loss = self._validate_aliasnet(val_loader)
            
            # Epoch summary
            avg_loss = epoch_loss / num_batches if num_batches > 0 else 0
            print(f"AliasNet Epoch {epoch+1}: Train Loss = {avg_loss:.4f}, Val Loss = {val_loss:.4f}")
            
            # Save checkpoint
            if (epoch + 1) % self.config.save_every == 0:
                self._save_checkpoint(epoch + 1, phase="aliasnet")
        
        print("AliasNet pre-training completed!")
        
    def _validate_aliasnet(self, val_loader: DataLoader) -> float:
        """Validate AliasNet performance."""
        if len(val_loader) == 0:
            return 0.0
            
        self.aliasnet.eval()
        total_loss = 0.0
        num_batches = 0
        
        with torch.no_grad():
            for batch in val_loader:
                original = batch['original'].to(self.device)
                aliased = batch['aliased'].to(self.device)
                
                with autocast(enabled=self.config.use_amp):
                    dealiased = self.aliasnet(aliased)
                    loss = self.alias_loss(dealiased, original)
                
                total_loss += loss.item()
                num_batches += 1
        
        self.aliasnet.train()
        return total_loss / num_batches if num_batches > 0 else 0.0
        
    def _main_training(self):
        """Main bi-directional training with cell size control."""
        print("Starting main training...")
        
        # Get training dataloader
        train_loader = self.data_module.get_training_dataloader()
        
        if len(train_loader) == 0:
            print("Warning: No training data available")
            return
            
        start_epoch = self.config.aliasnet_pretrain_epochs
        end_epoch = self.config.num_epochs
        
        for epoch in range(start_epoch, end_epoch):
            self.current_epoch = epoch
            
            # Training step
            train_metrics = self._train_epoch(train_loader, epoch)
            
            # Update learning rates
            self.scheduler_G.step()
            self.scheduler_D.step()
            
            # Validation step
            val_metrics = self._validate_epoch(train_loader, epoch)
            
            # Epoch summary
            print(f"Epoch {epoch+1}/{end_epoch}:")
            print(f"  Train - G_loss: {train_metrics['G_loss']:.4f}, D_loss: {train_metrics['D_loss']:.4f}")
            print(f"  Val   - G_loss: {val_metrics['G_loss']:.4f}, D_loss: {val_metrics['D_loss']:.4f}")
            
            # Save checkpoint
            if (epoch + 1) % self.config.save_every == 0:
                self._save_checkpoint(epoch + 1, phase="main")
                
            # Save best model
            if self.config.save_best and val_metrics['total_loss'] < self.best_loss:
                self.best_loss = val_metrics['total_loss']
                self._save_checkpoint(epoch + 1, phase="best")
                print(f"  New best model saved (loss: {self.best_loss:.4f})")
            
            # Generate visualization samples
            if (epoch + 1) % (self.config.visualize_every // self.config.log_every) == 0:
                self._generate_samples(epoch + 1)
        
        print("Main training completed!")
        
    def _train_epoch(self, train_loader: DataLoader, epoch: int) -> Dict[str, float]:
        """Train for one epoch."""
        self.pixelization_net.train()
        
        epoch_metrics = {
            'G_loss': 0.0,
            'D_loss': 0.0,
            'total_loss': 0.0
        }
        num_batches = 0
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}")
        
        for batch_idx, batch in enumerate(pbar):
            # Move data to device
            input_image = batch['input_image'].to(self.device)
            reference_pixel_art = batch['reference_pixel_art'].to(self.device)
            cell_size = batch['cell_size'].to(self.device)
            cell_size_idx = batch['cell_size_idx'].to(self.device)
            
            batch_size = input_image.size(0)
            
            # ==========================================
            # Train Discriminator (NumEnc)
            # ==========================================
            self.optimizer_D.zero_grad()
            
            with autocast(enabled=self.config.use_amp):
                # Forward pass through generators
                with torch.no_grad():
                    pixel_art_pred = self.pixelization_net.image_to_pixel_art(
                        input_image, cell_size_idx
                    )
                
                # Discriminator predictions
                real_pred, real_cell_pred = self.numenc(reference_pixel_art)
                fake_pred, fake_cell_pred = self.numenc(pixel_art_pred.detach())
                
                # Adversarial loss for discriminator
                d_loss_real = F.mse_loss(real_pred, torch.ones_like(real_pred))
                d_loss_fake = F.mse_loss(fake_pred, torch.zeros_like(fake_pred))
                d_loss_adv = (d_loss_real + d_loss_fake) * 0.5
                
                # Cell size classification loss
                d_loss_cell = F.cross_entropy(real_cell_pred, cell_size_idx)
                
                # Gradient penalty
                gp_loss = self.gradient_penalty(
                    self.numenc, reference_pixel_art, pixel_art_pred, self.device
                )
                
                # Total discriminator loss
                d_loss = d_loss_adv + d_loss_cell + gp_loss
            
            # Backward pass for discriminator
            if self.config.use_amp:
                self.scaler.scale(d_loss).backward()
                self.scaler.step(self.optimizer_D)
            else:
                d_loss.backward()
                self.optimizer_D.step()
            
            # ==========================================
            # Train Generators (I2PNet, P2INet, CSEnc)
            # ==========================================
            self.optimizer_G.zero_grad()
            self.optimizer_csenc.zero_grad()
            
            with autocast(enabled=self.config.use_amp):
                # Forward cycle: input_image -> pixel_art -> reconstructed_image
                pixel_art_pred = self.pixelization_net.image_to_pixel_art(
                    input_image, cell_size_idx
                )
                reconstructed_image = self.pixelization_net.pixel_art_to_image(pixel_art_pred)
                
                # Backward cycle: reference_pixel_art -> image -> reconstructed_pixel_art
                image_pred = self.pixelization_net.pixel_art_to_image(reference_pixel_art)
                reconstructed_pixel_art = self.pixelization_net.image_to_pixel_art(
                    image_pred, cell_size_idx
                )
                
                # Calculate comprehensive loss
                loss_dict = self.pixelization_loss(
                    input_images=input_image,
                    generated_pixel_arts=pixel_art_pred,
                    reconstructed_images=reconstructed_image,
                    reference_pixel_arts=reference_pixel_art,
                    generated_images=image_pred,
                    reconstructed_pixel_arts=reconstructed_pixel_art,
                    discriminator=self.numenc,
                    cell_size_indices=cell_size_idx
                )
                
                g_loss = loss_dict['total_loss']
            
            # Backward pass for generators
            if self.config.use_amp:
                self.scaler.scale(g_loss).backward()
                self.scaler.step(self.optimizer_G)
                self.scaler.step(self.optimizer_csenc)
                self.scaler.update()
            else:
                g_loss.backward()
                self.optimizer_G.step()
                self.optimizer_csenc.step()
            
            # Update metrics
            epoch_metrics['G_loss'] += g_loss.item()
            epoch_metrics['D_loss'] += d_loss.item()
            epoch_metrics['total_loss'] += (g_loss.item() + d_loss.item())
            num_batches += 1
            
            # Update progress bar
            pbar.set_postfix({
                'G_loss': f"{g_loss.item():.4f}",
                'D_loss': f"{d_loss.item():.4f}"
            })
            
            self.global_step += 1
            
            # Log detailed metrics
            if self.global_step % self.config.log_every == 0:
                log_dict = {
                    'G_loss': g_loss.item(),
                    'D_loss': d_loss.item(),
                    'epoch': epoch,
                    'step': self.global_step
                }
                log_dict.update({k: v.item() if torch.is_tensor(v) else v 
                               for k, v in loss_dict.items()})
                
                self.loss_tracker.update('main_training', log_dict)
        
        # Average metrics
        for key in epoch_metrics:
            epoch_metrics[key] /= num_batches if num_batches > 0 else 1
            
        return epoch_metrics
        
    def _validate_epoch(self, val_loader: DataLoader, epoch: int) -> Dict[str, float]:
        """Validate for one epoch."""
        self.pixelization_net.eval()
        
        epoch_metrics = {
            'G_loss': 0.0,
            'D_loss': 0.0,
            'total_loss': 0.0
        }
        num_batches = 0
        
        with torch.no_grad():
            # Use a subset of training data for validation
            val_batches = min(10, len(val_loader))
            
            for batch_idx, batch in enumerate(val_loader):
                if batch_idx >= val_batches:
                    break
                    
                # Move data to device
                input_image = batch['input_image'].to(self.device)
                reference_pixel_art = batch['reference_pixel_art'].to(self.device)
                cell_size_idx = batch['cell_size_idx'].to(self.device)
                
                with autocast(enabled=self.config.use_amp):
                    # Forward pass
                    pixel_art_pred = self.pixelization_net.image_to_pixel_art(
                        input_image, cell_size_idx
                    )
                    reconstructed_image = self.pixelization_net.pixel_art_to_image(pixel_art_pred)
                    
                    image_pred = self.pixelization_net.pixel_art_to_image(reference_pixel_art)
                    reconstructed_pixel_art = self.pixelization_net.image_to_pixel_art(
                        image_pred, cell_size_idx
                    )
                    
                    # Calculate losses
                    loss_dict = self.pixelization_loss(
                        input_images=input_image,
                        generated_pixel_arts=pixel_art_pred,
                        reconstructed_images=reconstructed_image,
                        reference_pixel_arts=reference_pixel_art,
                        generated_images=image_pred,
                        reconstructed_pixel_arts=reconstructed_pixel_art,
                        discriminator=self.numenc,
                        cell_size_indices=cell_size_idx
                    )
                    
                    g_loss = loss_dict['total_loss']
                    
                    # Discriminator loss
                    real_pred, real_cell_pred = self.numenc(reference_pixel_art)
                    fake_pred, fake_cell_pred = self.numenc(pixel_art_pred)
                    
                    d_loss_real = F.mse_loss(real_pred, torch.ones_like(real_pred))
                    d_loss_fake = F.mse_loss(fake_pred, torch.zeros_like(fake_pred))
                    d_loss_adv = (d_loss_real + d_loss_fake) * 0.5
                    
                    d_loss_cell = F.cross_entropy(real_cell_pred, cell_size_idx)
                    d_loss = d_loss_adv + d_loss_cell
                
                # Update metrics
                epoch_metrics['G_loss'] += g_loss.item()
                epoch_metrics['D_loss'] += d_loss.item()
                epoch_metrics['total_loss'] += (g_loss.item() + d_loss.item())
                num_batches += 1
        
        # Average metrics
        for key in epoch_metrics:
            epoch_metrics[key] /= num_batches if num_batches > 0 else 1
            
        self.pixelization_net.train()
        return epoch_metrics
        
    def _generate_samples(self, epoch: int):
        """Generate sample outputs for visualization."""
        self.pixelization_net.eval()
        
        # Get a batch of data
        train_loader = self.data_module.get_training_dataloader()
        if len(train_loader) == 0:
            return
            
        batch = next(iter(train_loader))
        
        input_image = batch['input_image'][:self.config.num_vis_samples].to(self.device)
        reference_pixel_art = batch['reference_pixel_art'][:self.config.num_vis_samples].to(self.device)
        cell_size_idx = batch['cell_size_idx'][:self.config.num_vis_samples].to(self.device)
        
        with torch.no_grad():
            with autocast(enabled=self.config.use_amp):
                # Generate pixel art from images
                pixel_art_pred = self.pixelization_net.image_to_pixel_art(
                    input_image, cell_size_idx
                )
                
                # Reconstruct images from pixel art
                reconstructed_image = self.pixelization_net.pixel_art_to_image(pixel_art_pred)
        
        # Save visualization
        save_path = self.save_dir / f"samples_epoch_{epoch:03d}.png"
        self._save_sample_grid(
            input_image, pixel_art_pred, reconstructed_image, 
            reference_pixel_art, save_path
        )
        
        self.pixelization_net.train()
        
    def _save_sample_grid(self, input_images: torch.Tensor, pixel_arts: torch.Tensor,
                         reconstructed: torch.Tensor, references: torch.Tensor, 
                         save_path: Path):
        """Save a grid of sample images."""
        # Denormalize images (from [-1, 1] to [0, 1])
        def denorm(x):
            return (x + 1) / 2
        
        fig, axes = plt.subplots(4, len(input_images), figsize=(len(input_images) * 3, 12))
        
        for i in range(len(input_images)):
            # Input image
            img = denorm(input_images[i]).cpu().permute(1, 2, 0).numpy()
            axes[0, i].imshow(img)
            axes[0, i].set_title(f"Input {i+1}")
            axes[0, i].axis('off')
            
            # Generated pixel art
            img = denorm(pixel_arts[i]).cpu().permute(1, 2, 0).numpy()
            axes[1, i].imshow(img)
            axes[1, i].set_title(f"Generated Pixel Art {i+1}")
            axes[1, i].axis('off')
            
            # Reconstructed image
            img = denorm(reconstructed[i]).cpu().permute(1, 2, 0).numpy()
            axes[2, i].imshow(img)
            axes[2, i].set_title(f"Reconstructed {i+1}")
            axes[2, i].axis('off')
            
            # Reference pixel art
            img = denorm(references[i]).cpu().permute(1, 2, 0).numpy()
            axes[3, i].imshow(img)
            axes[3, i].set_title(f"Reference {i+1}")
            axes[3, i].axis('off')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
    def _save_checkpoint(self, epoch: int, phase: str = "main"):
        """Save model checkpoint."""
        checkpoint = {
            'epoch': epoch,
            'global_step': self.global_step,
            'phase': phase,
            'best_loss': self.best_loss,
            
            # Model states
            'pixelization_net': self.pixelization_net.state_dict(),
            
            # Optimizer states
            'optimizer_G': self.optimizer_G.state_dict(),
            'optimizer_D': self.optimizer_D.state_dict(),
            'optimizer_alias': self.optimizer_alias.state_dict(),
            'optimizer_csenc': self.optimizer_csenc.state_dict(),
            
            # Scheduler states
            'scheduler_G': self.scheduler_G.state_dict(),
            'scheduler_D': self.scheduler_D.state_dict(),
            
            # Scaler state (if using AMP)
            'scaler': self.scaler.state_dict() if self.scaler else None,
            
            # Configuration
            'config': asdict(self.config),
            'data_config': asdict(self.data_config),
            
            # Training metrics
            'train_losses': self.train_losses,
            'val_losses': self.val_losses,
            'loss_tracker': self.loss_tracker.get_history()
        }
        
        # Save checkpoint
        if phase == "best":
            save_path = self.save_dir / "best_model.pth"
        else:
            save_path = self.save_dir / f"checkpoint_epoch_{epoch:03d}.pth"
            
        torch.save(checkpoint, save_path)
        
        # Also save as latest
        latest_path = self.save_dir / "latest_checkpoint.pth"
        torch.save(checkpoint, latest_path)
        
        print(f"Checkpoint saved: {save_path}")
        
    def _save_final_results(self):
        """Save final training results."""
        results = {
            'training_completed': True,
            'total_epochs': self.current_epoch + 1,
            'total_steps': self.global_step,
            'best_loss': self.best_loss,
            'final_phase': self.training_phase,
            'loss_history': self.loss_tracker.get_history()
        }
        
        results_path = self.save_dir / "training_results.json"
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
            
        print(f"Training results saved: {results_path}")
        
        # Plot training curves
        self._plot_training_curves()
        
    def _plot_training_curves(self):
        """Plot training loss curves."""
        history = self.loss_tracker.get_history()
        
        if not history:
            return
            
        # Extract loss values
        epochs = []
        g_losses = []
        d_losses = []
        
        for phase, records in history.items():
            if phase == 'main_training':
                for record in records:
                    epochs.append(record.get('epoch', 0))
                    g_losses.append(record.get('G_loss', 0))
                    d_losses.append(record.get('D_loss', 0))
        
        if not epochs:
            return
            
        # Plot curves
        plt.figure(figsize=(12, 5))
        
        plt.subplot(1, 2, 1)
        plt.plot(epochs, g_losses, label='Generator Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.title('Generator Training Loss')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.subplot(1, 2, 2)
        plt.plot(epochs, d_losses, label='Discriminator Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.title('Discriminator Training Loss')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.save_dir / "training_curves.png", dpi=150, bbox_inches='tight')
        plt.close()
        
    def load_checkpoint(self, checkpoint_path: str):
        """Load model from checkpoint."""
        print(f"Loading checkpoint: {checkpoint_path}")
        
        checkpoint = torch.load(checkpoint_path, map_location=self.device)
        
        # Load model state
        self.pixelization_net.load_state_dict(checkpoint['pixelization_net'])
        
        # Load optimizer states
        self.optimizer_G.load_state_dict(checkpoint['optimizer_G'])
        self.optimizer_D.load_state_dict(checkpoint['optimizer_D'])
        self.optimizer_alias.load_state_dict(checkpoint['optimizer_alias'])
        self.optimizer_csenc.load_state_dict(checkpoint['optimizer_csenc'])
        
        # Load scheduler states
        self.scheduler_G.load_state_dict(checkpoint['scheduler_G'])
        self.scheduler_D.load_state_dict(checkpoint['scheduler_D'])
        
        # Load scaler state
        if self.scaler and checkpoint.get('scaler'):
            self.scaler.load_state_dict(checkpoint['scaler'])
        
        # Load training state
        self.current_epoch = checkpoint['epoch']
        self.global_step = checkpoint['global_step']
        self.best_loss = checkpoint['best_loss']
        self.training_phase = checkpoint.get('phase', 'main_training')
        
        # Load training metrics
        self.train_losses = checkpoint.get('train_losses', [])
        self.val_losses = checkpoint.get('val_losses', [])
        
        if 'loss_tracker' in checkpoint:
            self.loss_tracker.load_history(checkpoint['loss_tracker'])
        
        print(f"Checkpoint loaded from epoch {self.current_epoch}")

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Training Pipeline")
    print("=" * 60)
    
    # Configuration
    training_config = TrainingConfig(
        num_epochs=20,  # Reduced for testing
        batch_size=2,
        aliasnet_pretrain_epochs=5,
        main_training_epochs=15,
        save_every=5,
        log_every=10,
        visualize_every=50,
        use_amp=True,
        device='cuda' if torch.cuda.is_available() else 'cpu'
    )
    
    data_config = DatasetConfig(
        data_root="test_data",
        image_size=256,
        batch_size=training_config.batch_size,
        num_workers=0  # Set to 0 for testing
    )
    
    print(f"Training configuration:")
    print(f"  Device: {training_config.device}")
    print(f"  Epochs: {training_config.num_epochs}")
    print(f"  Batch size: {training_config.batch_size}")
    print(f"  Mixed precision: {training_config.use_amp}")
    print()
    
    # Ensure data exists
    if not os.path.exists(data_config.data_root):
        print("Creating demo data...")
        DatasetBuilder.create_demo_images(data_config.data_root, num_images=10)
    
    # Validate data
    counts = DatasetBuilder.validate_dataset(data_config.data_root)
    print(f"Dataset validation:")
    for dataset_type, count in counts.items():
        print(f"  {dataset_type}: {count} images")
    
    if all(count > 0 for count in counts.values()):
        print("\nInitializing trainer...")
        
        try:
            # Initialize trainer
            trainer = PixelizationTrainer(
                training_config,
                data_config,
                save_dir="training_test_output"
            )
            
            print("Trainer initialized successfully!")
            print(f"  Models loaded on {trainer.device}")
            print(f"  Save directory: {trainer.save_dir}")
            
            # Test data loading
            print("\nTesting data loading...")
            train_loader = trainer.data_module.get_training_dataloader()
            print(f"  Training batches: {len(train_loader)}")
            
            if len(train_loader) > 0:
                print("\nTesting training step...")
                batch = next(iter(train_loader))
                print(f"  Batch shapes:")
                print(f"    Input: {batch['input_image'].shape}")
                print(f"    Reference: {batch['reference_pixel_art'].shape}")
                print(f"    Cell sizes: {batch['cell_size']}")
                
                # Test forward pass
                trainer.pixelization_net.eval()
                with torch.no_grad():
                    input_img = batch['input_image'][:1].to(trainer.device)
                    cell_idx = batch['cell_size_idx'][:1].to(trainer.device)
                    
                    pixel_art = trainer.pixelization_net.image_to_pixel_art(input_img, cell_idx)
                    reconstructed = trainer.pixelization_net.pixel_art_to_image(pixel_art)
                    
                    print(f"    Generated pixel art: {pixel_art.shape}")
                    print(f"    Reconstructed image: {reconstructed.shape}")
                
                print("\nForward pass successful!")
                print("Training pipeline ready!")
                
                # Uncomment to run actual training
                # print("\nStarting training...")
                # trainer.train()
                
            else:
                print("No training data available")
                
        except Exception as e:
            print(f"Error during trainer initialization: {e}")
            import traceback
            traceback.print_exc()
            
    else:
        print("Insufficient data for training")
        
    print("\nTraining pipeline test completed!")