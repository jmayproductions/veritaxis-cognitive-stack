"""
PCGML Autoencoder Training and Generation System
Advanced autoencoder implementations for sprite compression, generation, and style transfer.

This module provides specialized autoencoder architectures for game content generation
including Variational Autoencoders, Convolutional Autoencoders, and style transfer networks.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional, Any
import logging
from pathlib import Path
import json
import os

# Project imports
from pcgml_core import PCGMLAutoEncoder
from pcgml_data_pipeline import PCGMLDataPipeline, ContentType

logger = logging.getLogger(__name__)


class ConvolutionalAutoEncoder(nn.Module):
    """Convolutional Autoencoder for image-based content"""
    
    def __init__(self, input_channels: int = 3, latent_dim: int = 128, 
                 image_size: int = 32):
        super().__init__()
        
        self.input_channels = input_channels
        self.latent_dim = latent_dim
        self.image_size = image_size
        
        # Calculate dimensions for flattening
        self.conv_output_size = self._get_conv_output_size()
        
        # Encoder
        self.encoder_conv = nn.Sequential(
            # 32x32 -> 16x16
            nn.Conv2d(input_channels, 32, 4, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            
            # 16x16 -> 8x8
            nn.Conv2d(32, 64, 4, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            
            # 8x8 -> 4x4
            nn.Conv2d(64, 128, 4, stride=2, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            
            # 4x4 -> 2x2
            nn.Conv2d(128, 256, 4, stride=2, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
        )
        
        self.encoder_fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(self.conv_output_size, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, latent_dim),
        )
        
        # Decoder
        self.decoder_fc = nn.Sequential(
            nn.Linear(latent_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, self.conv_output_size),
            nn.ReLU(),
        )
        
        self.decoder_conv = nn.Sequential(
            # 2x2 -> 4x4
            nn.ConvTranspose2d(256, 128, 4, stride=2, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            
            # 4x4 -> 8x8
            nn.ConvTranspose2d(128, 64, 4, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            
            # 8x8 -> 16x16
            nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            
            # 16x16 -> 32x32
            nn.ConvTranspose2d(32, input_channels, 4, stride=2, padding=1),
            nn.Sigmoid(),
        )
        
    def _get_conv_output_size(self):
        """Calculate the flattened size after conv layers"""
        # For 32x32 input: 32->16->8->4->2, with 256 channels at the end
        final_size = self.image_size // (2**4)  # 4 conv layers with stride 2
        return 256 * final_size * final_size
        
    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """Encode input to latent space"""
        conv_out = self.encoder_conv(x)
        latent = self.encoder_fc(conv_out)
        return latent
        
    def decode(self, z: torch.Tensor) -> torch.Tensor:
        """Decode from latent space"""
        fc_out = self.decoder_fc(z)
        # Reshape for conv layers
        final_size = self.image_size // (2**4)
        conv_input = fc_out.view(-1, 256, final_size, final_size)
        reconstructed = self.decoder_conv(conv_input)
        return reconstructed
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Forward pass through autoencoder"""
        latent = self.encode(x)
        reconstructed = self.decode(latent)
        return reconstructed, latent


class VariationalAutoEncoder(nn.Module):
    """Variational Autoencoder for generative modeling"""
    
    def __init__(self, input_channels: int = 3, latent_dim: int = 128, 
                 image_size: int = 32):
        super().__init__()
        
        self.input_channels = input_channels
        self.latent_dim = latent_dim
        self.image_size = image_size
        
        # Shared encoder
        self.encoder = ConvolutionalAutoEncoder(input_channels, latent_dim * 2, image_size).encoder_conv
        self.conv_output_size = ConvolutionalAutoEncoder(input_channels, latent_dim, image_size).conv_output_size
        
        # Latent space parameterization
        self.fc_mu = nn.Linear(self.conv_output_size, latent_dim)
        self.fc_logvar = nn.Linear(self.conv_output_size, latent_dim)
        
        # Decoder (reuse from ConvolutionalAutoEncoder)
        self.decoder_fc = nn.Sequential(
            nn.Linear(latent_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, self.conv_output_size),
            nn.ReLU(),
        )
        
        self.decoder_conv = ConvolutionalAutoEncoder(input_channels, latent_dim, image_size).decoder_conv
        
    def encode(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Encode input to latent parameters"""
        conv_out = self.encoder(x)
        conv_flat = torch.flatten(conv_out, 1)
        
        mu = self.fc_mu(conv_flat)
        logvar = self.fc_logvar(conv_flat)
        
        return mu, logvar
        
    def reparameterize(self, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
        """Reparameterization trick for VAE"""
        if self.training:
            std = torch.exp(0.5 * logvar)
            eps = torch.randn_like(std)
            return mu + eps * std
        else:
            return mu
            
    def decode(self, z: torch.Tensor) -> torch.Tensor:
        """Decode from latent space"""
        fc_out = self.decoder_fc(z)
        final_size = self.image_size // (2**4)
        conv_input = fc_out.view(-1, 256, final_size, final_size)
        reconstructed = self.decoder_conv(conv_input)
        return reconstructed
        
    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Forward pass through VAE"""
        mu, logvar = self.encode(x)
        z = self.reparameterize(mu, logvar)
        reconstructed = self.decode(z)
        
        return {
            'reconstructed': reconstructed,
            'mu': mu,
            'logvar': logvar,
            'z': z
        }
        
    def sample(self, num_samples: int, device: torch.device) -> torch.Tensor:
        """Generate samples from prior"""
        z = torch.randn(num_samples, self.latent_dim, device=device)
        return self.decode(z)


class StyleTransferAutoEncoder(nn.Module):
    """AutoEncoder with style transfer capabilities"""
    
    def __init__(self, input_channels: int = 3, latent_dim: int = 128, 
                 style_dim: int = 64, image_size: int = 32):
        super().__init__()
        
        self.input_channels = input_channels
        self.latent_dim = latent_dim
        self.style_dim = style_dim
        self.image_size = image_size
        
        # Content encoder
        self.content_encoder = ConvolutionalAutoEncoder(input_channels, latent_dim, image_size).encoder_conv
        self.conv_output_size = ConvolutionalAutoEncoder(input_channels, latent_dim, image_size).conv_output_size
        
        # Style encoder
        self.style_encoder = nn.Sequential(
            nn.Conv2d(input_channels, 32, 3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d(8),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d(4),
            nn.Conv2d(64, 128, 3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(128, style_dim)
        )
        
        # Content projection
        self.content_fc = nn.Linear(self.conv_output_size, latent_dim)
        
        # Combined decoder
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim + style_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, self.conv_output_size),
            nn.ReLU(),
        )
        
        self.decoder_conv = ConvolutionalAutoEncoder(input_channels, latent_dim, image_size).decoder_conv
        
    def encode_content(self, x: torch.Tensor) -> torch.Tensor:
        """Encode content features"""
        conv_out = self.content_encoder(x)
        conv_flat = torch.flatten(conv_out, 1)
        content = self.content_fc(conv_flat)
        return content
        
    def encode_style(self, x: torch.Tensor) -> torch.Tensor:
        """Encode style features"""
        style = self.style_encoder(x)
        return style
        
    def decode(self, content: torch.Tensor, style: torch.Tensor) -> torch.Tensor:
        """Decode from content and style features"""
        combined = torch.cat([content, style], dim=1)
        fc_out = self.decoder(combined)
        
        final_size = self.image_size // (2**4)
        conv_input = fc_out.view(-1, 256, final_size, final_size)
        reconstructed = self.decoder_conv(conv_input)
        
        return reconstructed
        
    def forward(self, content_img: torch.Tensor, 
               style_img: Optional[torch.Tensor] = None) -> Dict[str, torch.Tensor]:
        """Forward pass through style transfer autoencoder"""
        
        content_features = self.encode_content(content_img)
        
        if style_img is None:
            style_img = content_img
            
        style_features = self.encode_style(style_img)
        
        reconstructed = self.decode(content_features, style_features)
        
        return {
            'reconstructed': reconstructed,
            'content_features': content_features,
            'style_features': style_features
        }


class SpriteDataset(Dataset):
    """PyTorch Dataset for sprite data"""
    
    def __init__(self, data: np.ndarray, transform=None):
        self.data = torch.FloatTensor(data)
        self.transform = transform
        
        # Ensure correct shape: (N, C, H, W)
        if self.data.dim() == 4 and self.data.shape[1] != 3:
            # Assume (N, H, W, C) -> (N, C, H, W)
            self.data = self.data.permute(0, 3, 1, 2)
            
    def __len__(self):
        return len(self.data)
        
    def __getitem__(self, idx):
        sample = self.data[idx]
        
        if self.transform:
            sample = self.transform(sample)
            
        return sample


class PCGMLAutoEncoderTrainer:
    """Training system for PCGML autoencoders"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.device = torch.device(config.get('device', 'cuda' if torch.cuda.is_available() else 'cpu'))
        
        # Training parameters
        self.learning_rate = config.get('learning_rate', 0.001)
        self.batch_size = config.get('batch_size', 32)
        self.epochs = config.get('epochs', 100)
        self.save_interval = config.get('save_interval', 10)
        
        # Models
        self.models = {}
        self.optimizers = {}
        self.training_history = {}
        
    def add_model(self, model_name: str, model: nn.Module) -> str:
        """Add model to trainer"""
        
        model = model.to(self.device)
        self.models[model_name] = model
        
        # Setup optimizer
        self.optimizers[model_name] = optim.Adam(
            model.parameters(), 
            lr=self.learning_rate,
            weight_decay=1e-5
        )
        
        # Initialize training history
        self.training_history[model_name] = {
            'train_loss': [],
            'val_loss': [],
            'epoch': []
        }
        
        logger.info(f"Added model {model_name} with {sum(p.numel() for p in model.parameters())} parameters")
        return model_name
        
    def create_conv_autoencoder(self, model_name: str, input_channels: int = 3, 
                              latent_dim: int = 128, image_size: int = 32) -> str:
        """Create and add convolutional autoencoder"""
        
        model = ConvolutionalAutoEncoder(input_channels, latent_dim, image_size)
        return self.add_model(model_name, model)
        
    def create_vae(self, model_name: str, input_channels: int = 3, 
                  latent_dim: int = 128, image_size: int = 32) -> str:
        """Create and add variational autoencoder"""
        
        model = VariationalAutoEncoder(input_channels, latent_dim, image_size)
        return self.add_model(model_name, model)
        
    def create_style_transfer_model(self, model_name: str, input_channels: int = 3, 
                                  latent_dim: int = 128, style_dim: int = 64, 
                                  image_size: int = 32) -> str:
        """Create and add style transfer autoencoder"""
        
        model = StyleTransferAutoEncoder(input_channels, latent_dim, style_dim, image_size)
        return self.add_model(model_name, model)
        
    def prepare_data(self, training_data: np.ndarray, 
                    validation_split: float = 0.2) -> Tuple[DataLoader, DataLoader]:
        """Prepare data loaders"""
        
        # Split data
        n_samples = len(training_data)
        n_val = int(n_samples * validation_split)
        n_train = n_samples - n_val
        
        indices = np.random.permutation(n_samples)
        train_indices = indices[:n_train]
        val_indices = indices[n_train:]
        
        train_data = training_data[train_indices]
        val_data = training_data[val_indices]
        
        # Create datasets
        train_dataset = SpriteDataset(train_data)
        val_dataset = SpriteDataset(val_data)
        
        # Create data loaders
        train_loader = DataLoader(
            train_dataset, 
            batch_size=self.batch_size, 
            shuffle=True,
            num_workers=2 if self.device.type == 'cuda' else 0
        )
        
        val_loader = DataLoader(
            val_dataset, 
            batch_size=self.batch_size, 
            shuffle=False,
            num_workers=2 if self.device.type == 'cuda' else 0
        )
        
        logger.info(f"Training set: {len(train_dataset)} samples")
        logger.info(f"Validation set: {len(val_dataset)} samples")
        
        return train_loader, val_loader
        
    def compute_vae_loss(self, outputs: Dict[str, torch.Tensor], 
                        targets: torch.Tensor, beta: float = 1.0) -> torch.Tensor:
        """Compute VAE loss with KL divergence"""
        
        # Reconstruction loss
        recon_loss = F.mse_loss(outputs['reconstructed'], targets, reduction='sum')
        
        # KL divergence
        mu = outputs['mu']
        logvar = outputs['logvar']
        kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        
        # Combined loss
        total_loss = recon_loss + beta * kl_loss
        
        return total_loss / targets.size(0)  # Average over batch
        
    def compute_style_transfer_loss(self, outputs: Dict[str, torch.Tensor], 
                                  content_targets: torch.Tensor,
                                  style_targets: torch.Tensor,
                                  content_weight: float = 1.0,
                                  style_weight: float = 0.1) -> torch.Tensor:
        """Compute style transfer loss"""
        
        # Reconstruction loss
        recon_loss = F.mse_loss(outputs['reconstructed'], content_targets)
        
        # Content preservation loss (optional)
        content_loss = F.mse_loss(outputs['content_features'], 
                                 outputs['content_features'].detach())
        
        # Style loss (encourage style diversity)
        style_loss = F.mse_loss(outputs['style_features'], 
                               outputs['style_features'].detach())
        
        total_loss = (content_weight * recon_loss + 
                     content_weight * content_loss + 
                     style_weight * style_loss)
        
        return total_loss
        
    def train_model(self, model_name: str, train_loader: DataLoader, 
                   val_loader: DataLoader, model_type: str = 'standard') -> Dict[str, List]:
        """Train autoencoder model"""
        
        if model_name not in self.models:
            raise ValueError(f"Model not found: {model_name}")
            
        model = self.models[model_name]
        optimizer = self.optimizers[model_name]
        history = self.training_history[model_name]
        
        logger.info(f"Training {model_name} ({model_type}) for {self.epochs} epochs")
        
        best_val_loss = float('inf')
        
        for epoch in range(self.epochs):
            # Training phase
            model.train()
            train_loss = 0.0
            
            for batch_idx, batch_data in enumerate(train_loader):
                batch_data = batch_data.to(self.device)
                
                optimizer.zero_grad()
                
                # Forward pass
                if model_type == 'vae':
                    outputs = model(batch_data)
                    loss = self.compute_vae_loss(outputs, batch_data)
                elif model_type == 'style_transfer':
                    outputs = model(batch_data, batch_data)  # Self-reconstruction
                    loss = self.compute_style_transfer_loss(outputs, batch_data, batch_data)
                else:  # Standard autoencoder
                    reconstructed, _ = model(batch_data)
                    loss = F.mse_loss(reconstructed, batch_data)
                
                # Backward pass
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                
            train_loss /= len(train_loader)
            
            # Validation phase
            model.eval()
            val_loss = 0.0
            
            with torch.no_grad():
                for batch_data in val_loader:
                    batch_data = batch_data.to(self.device)
                    
                    if model_type == 'vae':
                        outputs = model(batch_data)
                        loss = self.compute_vae_loss(outputs, batch_data)
                    elif model_type == 'style_transfer':
                        outputs = model(batch_data, batch_data)
                        loss = self.compute_style_transfer_loss(outputs, batch_data, batch_data)
                    else:
                        reconstructed, _ = model(batch_data)
                        loss = F.mse_loss(reconstructed, batch_data)
                    
                    val_loss += loss.item()
                    
            val_loss /= len(val_loader)
            
            # Update history
            history['train_loss'].append(train_loss)
            history['val_loss'].append(val_loss)
            history['epoch'].append(epoch)
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                self.save_model(model_name, f"best_{model_name}.pth")
                
            # Progress logging
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch:3d}: Train Loss: {train_loss:.6f}, Val Loss: {val_loss:.6f}")
                
            # Periodic saving
            if epoch % self.save_interval == 0:
                self.save_model(model_name, f"{model_name}_epoch_{epoch}.pth")
                
        logger.info(f"Training complete. Best validation loss: {best_val_loss:.6f}")
        return history
        
    def generate_samples(self, model_name: str, num_samples: int = 16, 
                        latent_vectors: Optional[torch.Tensor] = None) -> np.ndarray:
        """Generate samples from trained model"""
        
        if model_name not in self.models:
            raise ValueError(f"Model not found: {model_name}")
            
        model = self.models[model_name]
        model.eval()
        
        with torch.no_grad():
            if isinstance(model, VariationalAutoEncoder):
                samples = model.sample(num_samples, self.device)
            else:
                # For standard autoencoders, use random latent vectors
                if latent_vectors is None:
                    latent_dim = model.latent_dim
                    latent_vectors = torch.randn(num_samples, latent_dim, device=self.device)
                    
                samples = model.decode(latent_vectors)
                
        # Convert to numpy
        samples = samples.cpu().numpy()
        
        # Convert from CHW to HWC for visualization
        if samples.ndim == 4 and samples.shape[1] == 3:
            samples = samples.transpose(0, 2, 3, 1)
            
        return samples
        
    def interpolate_latent(self, model_name: str, start_latent: torch.Tensor, 
                          end_latent: torch.Tensor, steps: int = 10) -> np.ndarray:
        """Interpolate between latent vectors"""
        
        model = self.models[model_name]
        model.eval()
        
        # Create interpolation
        alphas = np.linspace(0, 1, steps)
        interpolated = []
        
        with torch.no_grad():
            for alpha in alphas:
                latent = alpha * end_latent + (1 - alpha) * start_latent
                sample = model.decode(latent.unsqueeze(0))
                interpolated.append(sample.cpu().numpy())
                
        interpolated = np.concatenate(interpolated, axis=0)
        
        # Convert from CHW to HWC
        if interpolated.ndim == 4 and interpolated.shape[1] == 3:
            interpolated = interpolated.transpose(0, 2, 3, 1)
            
        return interpolated
        
    def save_model(self, model_name: str, filename: str):
        """Save model state"""
        
        save_dir = Path(self.config.get('save_directory', 'checkpoints/pcgml_autoencoders'))
        save_dir.mkdir(parents=True, exist_ok=True)
        
        model = self.models[model_name]
        
        torch.save({
            'model_state_dict': model.state_dict(),
            'optimizer_state_dict': self.optimizers[model_name].state_dict(),
            'training_history': self.training_history[model_name],
            'config': self.config
        }, save_dir / filename)
        
        logger.info(f"Model {model_name} saved to {save_dir / filename}")
        
    def load_model(self, model_name: str, filename: str):
        """Load model state"""
        
        load_dir = Path(self.config.get('save_directory', 'checkpoints/pcgml_autoencoders'))
        checkpoint = torch.load(load_dir / filename, map_location=self.device)
        
        if model_name in self.models:
            self.models[model_name].load_state_dict(checkpoint['model_state_dict'])
            self.optimizers[model_name].load_state_dict(checkpoint['optimizer_state_dict'])
            self.training_history[model_name] = checkpoint['training_history']
            
        logger.info(f"Model {model_name} loaded from {load_dir / filename}")
        
    def plot_training_history(self, model_name: str, save_path: Optional[str] = None):
        """Plot training curves"""
        
        if model_name not in self.training_history:
            raise ValueError(f"No training history found for {model_name}")
            
        history = self.training_history[model_name]
        
        plt.figure(figsize=(10, 6))
        plt.plot(history['epoch'], history['train_loss'], label='Training Loss')
        plt.plot(history['epoch'], history['val_loss'], label='Validation Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.title(f'Training History - {model_name}')
        plt.legend()
        plt.grid(True)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            
        plt.show()
        
    def visualize_samples(self, samples: np.ndarray, title: str = "Generated Samples", 
                         save_path: Optional[str] = None):
        """Visualize generated samples"""
        
        n_samples = len(samples)
        n_cols = min(8, n_samples)
        n_rows = (n_samples + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(n_cols * 2, n_rows * 2))
        
        if n_rows == 1:
            axes = axes.reshape(1, -1)
            
        for i in range(n_samples):
            row = i // n_cols
            col = i % n_cols
            
            if n_rows == 1 and n_cols == 1:
                ax = axes
            elif n_rows == 1:
                ax = axes[col]
            else:
                ax = axes[row, col]
                
            # Ensure values are in [0, 1]
            sample = np.clip(samples[i], 0, 1)
            
            if sample.shape[-1] == 3:  # RGB
                ax.imshow(sample)
            else:  # Grayscale
                ax.imshow(sample.squeeze(), cmap='gray')
                
            ax.axis('off')
            
        # Hide unused subplots
        for i in range(n_samples, n_rows * n_cols):
            row = i // n_cols
            col = i % n_cols
            if n_rows == 1:
                axes[col].axis('off')
            else:
                axes[row, col].axis('off')
                
        plt.suptitle(title)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            
        plt.show()


def create_default_autoencoder_config() -> Dict[str, Any]:
    """Create default autoencoder training configuration"""
    
    return {
        'device': 'cuda' if torch.cuda.is_available() else 'cpu',
        'learning_rate': 0.001,
        'batch_size': 32,
        'epochs': 100,
        'save_interval': 10,
        'save_directory': 'checkpoints/pcgml_autoencoders',
        'image_size': 32,
        'latent_dim': 128,
        'style_dim': 64,
        'validation_split': 0.2
    }


if __name__ == "__main__":
    # Example usage
    config = create_default_autoencoder_config()
    trainer = PCGMLAutoEncoderTrainer(config)
    
    # Create models
    trainer.create_conv_autoencoder('sprite_ae', input_channels=3, latent_dim=128)
    trainer.create_vae('sprite_vae', input_channels=3, latent_dim=64)
    trainer.create_style_transfer_model('sprite_style', input_channels=3, latent_dim=128, style_dim=64)
    
    print("PCGML Autoencoder System initialized")
    print(f"Available models: {list(trainer.models.keys())}")
    print("Ready for training with game sprite datasets")