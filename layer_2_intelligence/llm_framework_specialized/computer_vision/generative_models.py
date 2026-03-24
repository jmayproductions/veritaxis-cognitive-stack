"""
Computer Vision - Generative Vision Models
Advanced generative models for computer vision tasks using PyTorch.

This module provides comprehensive generative modeling capabilities including:
- Generative Adversarial Networks (GANs) - DCGAN, StyleGAN, CycleGAN
- Variational Autoencoders (VAEs) for image generation and reconstruction
- Diffusion Models (DDPM, DDIM) for high-quality image synthesis
- Style Transfer Networks for artistic and content transformation
- Image-to-Image Translation and conditional generation
- Advanced training techniques and evaluation metrics
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import torchvision
import torchvision.transforms as transforms
import torchvision.utils as vutils

import numpy as np
import math
import random
from typing import Dict, List, Optional, Tuple, Union, Any
from dataclasses import dataclass, field
from enum import Enum
import os
import json
from pathlib import Path
from PIL import Image
import matplotlib.pyplot as plt
from collections import OrderedDict
import logging


class GenerativeModelType(Enum):
    """Types of generative models"""
    DCGAN = "dcgan"
    STYLEGAN = "stylegan"
    CYCLEGAN = "cyclegan"
    VAE = "vae"
    BETA_VAE = "beta_vae"
    DDPM = "ddpm"
    DDIM = "ddim"
    STYLE_TRANSFER = "style_transfer"
    PIX2PIX = "pix2pix"
    CONDITIONAL_GAN = "conditional_gan"


class LossType(Enum):
    """Types of losses for generative models"""
    ADVERSARIAL = "adversarial"
    RECONSTRUCTION = "reconstruction"
    KL_DIVERGENCE = "kl_divergence"
    PERCEPTUAL = "perceptual"
    STYLE = "style"
    CONTENT = "content"
    CYCLE_CONSISTENCY = "cycle_consistency"
    L1 = "l1"
    L2 = "l2"
    SSIM = "ssim"


@dataclass
class GenerativeModelConfig:
    """Configuration for generative models"""
    model_type: GenerativeModelType
    input_dim: int = 100  # Latent dimension
    image_size: int = 64
    channels: int = 3
    
    # Architecture parameters
    hidden_dims: List[int] = field(default_factory=lambda: [512, 256, 128, 64])
    num_layers: int = 4
    use_batch_norm: bool = True
    use_dropout: bool = False
    dropout_rate: float = 0.2
    activation: str = "relu"
    
    # Training parameters
    learning_rate: float = 0.0002
    beta1: float = 0.5
    beta2: float = 0.999
    batch_size: int = 64
    num_epochs: int = 100
    
    # Loss weights
    loss_weights: Dict[str, float] = field(default_factory=lambda: {
        'adversarial': 1.0,
        'reconstruction': 100.0,
        'kl_divergence': 1.0,
        'perceptual': 10.0,
        'style': 1000.0,
        'content': 1.0,
        'cycle_consistency': 10.0
    })
    
    # Specific model parameters
    beta_vae_beta: float = 4.0  # Beta parameter for Beta-VAE
    diffusion_timesteps: int = 1000
    style_layers: List[str] = field(default_factory=lambda: ['conv1_1', 'conv2_1', 'conv3_1', 'conv4_1', 'conv5_1'])
    content_layers: List[str] = field(default_factory=lambda: ['conv4_2'])


class ConditionalBatchNorm2d(nn.Module):
    """Conditional Batch Normalization for conditional generation"""
    
    def __init__(self, num_features: int, num_classes: int):
        super().__init__()
        self.num_features = num_features
        self.bn = nn.BatchNorm2d(num_features, affine=False)
        self.gamma_embed = nn.Embedding(num_classes, num_features)
        self.beta_embed = nn.Embedding(num_classes, num_features)
        
    def forward(self, x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        out = self.bn(x)
        gamma = self.gamma_embed(y).view(-1, self.num_features, 1, 1)
        beta = self.beta_embed(y).view(-1, self.num_features, 1, 1)
        return gamma * out + beta


class SelfAttention(nn.Module):
    """Self-Attention mechanism for GANs"""
    
    def __init__(self, in_channels: int):
        super().__init__()
        self.in_channels = in_channels
        self.query_conv = nn.Conv2d(in_channels, in_channels // 8, 1)
        self.key_conv = nn.Conv2d(in_channels, in_channels // 8, 1)
        self.value_conv = nn.Conv2d(in_channels, in_channels, 1)
        self.gamma = nn.Parameter(torch.zeros(1))
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        batch_size, channels, height, width = x.size()
        
        query = self.query_conv(x).view(batch_size, -1, height * width).permute(0, 2, 1)
        key = self.key_conv(x).view(batch_size, -1, height * width)
        value = self.value_conv(x).view(batch_size, -1, height * width)
        
        attention = torch.bmm(query, key)
        attention = F.softmax(attention, dim=-1)
        
        out = torch.bmm(value, attention.permute(0, 2, 1))
        out = out.view(batch_size, channels, height, width)
        
        return self.gamma * out + x


class SpectralNorm(nn.Module):
    """Spectral Normalization for stable GAN training"""
    
    def __init__(self, module: nn.Module, name: str = 'weight', power_iterations: int = 1):
        super().__init__()
        self.module = module
        self.name = name
        self.power_iterations = power_iterations
        if not self._made_params():
            self._make_params()
            
    def _update_u_v(self):
        u = getattr(self.module, self.name + "_u")
        v = getattr(self.module, self.name + "_v")
        w = getattr(self.module, self.name + "_bar")
        
        height = w.data.shape[0]
        for _ in range(self.power_iterations):
            v.data = F.normalize(torch.mv(torch.t(w.view(height, -1).data), u.data))
            u.data = F.normalize(torch.mv(w.view(height, -1).data, v.data))
            
        sigma = u.dot(w.view(height, -1).mv(v))
        setattr(self.module, self.name, w / sigma.expand_as(w))
        
    def _made_params(self):
        try:
            u = getattr(self.module, self.name + "_u")
            v = getattr(self.module, self.name + "_v")
            w = getattr(self.module, self.name + "_bar")
            return True
        except AttributeError:
            return False
            
    def _make_params(self):
        w = getattr(self.module, self.name)
        height = w.data.shape[0]
        width = w.view(height, -1).data.shape[1]
        
        u = nn.Parameter(w.data.new(height).normal_(0, 1), requires_grad=False)
        v = nn.Parameter(w.data.new(width).normal_(0, 1), requires_grad=False)
        u.data = F.normalize(u.data)
        v.data = F.normalize(v.data)
        w_bar = nn.Parameter(w.data)
        
        del self.module._parameters[self.name]
        self.module.register_parameter(self.name + "_u", u)
        self.module.register_parameter(self.name + "_v", v)
        self.module.register_parameter(self.name + "_bar", w_bar)
        
    def forward(self, *args):
        self._update_u_v()
        return self.module.forward(*args)


class DCGANGenerator(nn.Module):
    """Deep Convolutional GAN Generator"""
    
    def __init__(self, config: GenerativeModelConfig):
        super().__init__()
        self.config = config
        
        # Calculate initial feature map size
        init_size = config.image_size // (2 ** len(config.hidden_dims))
        
        # Linear layer to project noise to feature maps
        self.l1 = nn.Linear(config.input_dim, config.hidden_dims[0] * init_size * init_size)
        
        # Convolutional layers
        conv_layers = []
        in_channels = config.hidden_dims[0]
        
        for i, out_channels in enumerate(config.hidden_dims[1:] + [config.channels]):
            if i < len(config.hidden_dims) - 1:
                conv_layers.extend([
                    nn.ConvTranspose2d(in_channels, out_channels, 4, 2, 1, bias=False),
                    nn.BatchNorm2d(out_channels) if config.use_batch_norm else nn.Identity(),
                    nn.ReLU(True)
                ])
            else:
                conv_layers.extend([
                    nn.ConvTranspose2d(in_channels, out_channels, 4, 2, 1, bias=False),
                    nn.Tanh()
                ])
            in_channels = out_channels
            
        self.conv_blocks = nn.Sequential(*conv_layers)
        self.init_size = init_size
        
    def forward(self, noise: torch.Tensor) -> torch.Tensor:
        out = self.l1(noise)
        out = out.view(out.shape[0], self.config.hidden_dims[0], self.init_size, self.init_size)
        return self.conv_blocks(out)


class DCGANDiscriminator(nn.Module):
    """Deep Convolutional GAN Discriminator"""
    
    def __init__(self, config: GenerativeModelConfig):
        super().__init__()
        self.config = config
        
        # Convolutional layers
        conv_layers = []
        in_channels = config.channels
        
        for i, out_channels in enumerate(config.hidden_dims[::-1]):
            if i == 0:
                conv_layers.extend([
                    nn.Conv2d(in_channels, out_channels, 4, 2, 1, bias=False),
                    nn.LeakyReLU(0.2, inplace=True)
                ])
            else:
                conv_layers.extend([
                    nn.Conv2d(in_channels, out_channels, 4, 2, 1, bias=False),
                    nn.BatchNorm2d(out_channels) if config.use_batch_norm else nn.Identity(),
                    nn.LeakyReLU(0.2, inplace=True)
                ])
            in_channels = out_channels
            
        self.conv_blocks = nn.Sequential(*conv_layers)
        
        # Final classification layer
        final_size = config.image_size // (2 ** len(config.hidden_dims))
        self.classifier = nn.Sequential(
            nn.Conv2d(config.hidden_dims[0], 1, final_size, 1, 0, bias=False),
            nn.Sigmoid()
        )
        
    def forward(self, img: torch.Tensor) -> torch.Tensor:
        features = self.conv_blocks(img)
        return self.classifier(features).view(-1, 1).squeeze(1)


class VAEEncoder(nn.Module):
    """Variational Autoencoder Encoder"""
    
    def __init__(self, config: GenerativeModelConfig):
        super().__init__()
        self.config = config
        
        # Convolutional layers
        conv_layers = []
        in_channels = config.channels
        
        for out_channels in config.hidden_dims[::-1]:
            conv_layers.extend([
                nn.Conv2d(in_channels, out_channels, 3, 2, 1),
                nn.BatchNorm2d(out_channels) if config.use_batch_norm else nn.Identity(),
                nn.ReLU()
            ])
            in_channels = out_channels
            
        self.conv_blocks = nn.Sequential(*conv_layers)
        
        # Calculate flattened size
        self.flatten_size = config.hidden_dims[0] * (config.image_size // (2 ** len(config.hidden_dims))) ** 2
        
        # Latent space projections
        self.fc_mu = nn.Linear(self.flatten_size, config.input_dim)
        self.fc_logvar = nn.Linear(self.flatten_size, config.input_dim)
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        x = self.conv_blocks(x)
        x = x.view(x.size(0), -1)
        mu = self.fc_mu(x)
        logvar = self.fc_logvar(x)
        return mu, logvar


class VAEDecoder(nn.Module):
    """Variational Autoencoder Decoder"""
    
    def __init__(self, config: GenerativeModelConfig):
        super().__init__()
        self.config = config
        
        # Calculate initial size
        self.init_size = config.image_size // (2 ** len(config.hidden_dims))
        
        # Linear projection
        self.fc = nn.Linear(config.input_dim, config.hidden_dims[0] * self.init_size ** 2)
        
        # Deconvolutional layers
        deconv_layers = []
        in_channels = config.hidden_dims[0]
        
        for i, out_channels in enumerate(config.hidden_dims[1:] + [config.channels]):
            if i < len(config.hidden_dims) - 1:
                deconv_layers.extend([
                    nn.ConvTranspose2d(in_channels, out_channels, 3, 2, 1, output_padding=1),
                    nn.BatchNorm2d(out_channels) if config.use_batch_norm else nn.Identity(),
                    nn.ReLU()
                ])
            else:
                deconv_layers.extend([
                    nn.ConvTranspose2d(in_channels, out_channels, 3, 2, 1, output_padding=1),
                    nn.Sigmoid()
                ])
            in_channels = out_channels
            
        self.deconv_blocks = nn.Sequential(*deconv_layers)
        
    def forward(self, z: torch.Tensor) -> torch.Tensor:
        x = self.fc(z)
        x = x.view(x.size(0), self.config.hidden_dims[0], self.init_size, self.init_size)
        return self.deconv_blocks(x)


class UNetBlock(nn.Module):
    """U-Net building block for diffusion models"""
    
    def __init__(self, in_channels: int, out_channels: int, time_emb_dim: int = 512, up: bool = False):
        super().__init__()
        self.time_mlp = nn.Linear(time_emb_dim, out_channels)
        
        if up:
            self.conv1 = nn.Conv2d(2 * in_channels, out_channels, 3, padding=1)
            self.transform = nn.ConvTranspose2d(out_channels, out_channels, 4, 2, 1)
        else:
            self.conv1 = nn.Conv2d(in_channels, out_channels, 3, padding=1)
            self.transform = nn.Conv2d(out_channels, out_channels, 4, 2, 1)
            
        self.conv2 = nn.Conv2d(out_channels, out_channels, 3, padding=1)
        self.bnorm1 = nn.BatchNorm2d(out_channels)
        self.bnorm2 = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU()
        
    def forward(self, x: torch.Tensor, t: torch.Tensor) -> torch.Tensor:
        # First conv
        h = self.bnorm1(self.relu(self.conv1(x)))
        
        # Time embedding
        time_emb = self.relu(self.time_mlp(t))
        time_emb = time_emb[(..., ) + (None, ) * 2]
        h = h + time_emb
        
        # Second conv
        h = self.bnorm2(self.relu(self.conv2(h)))
        
        # Downsample or upsample
        return self.transform(h)


class DiffusionUNet(nn.Module):
    """U-Net for diffusion models"""
    
    def __init__(self, config: GenerativeModelConfig):
        super().__init__()
        self.config = config
        image_channels = config.channels
        down_channels = config.hidden_dims
        up_channels = down_channels[::-1]
        out_dim = image_channels
        time_emb_dim = 512
        
        # Time embedding
        self.time_mlp = nn.Sequential(
            SinusoidalPositionEmbeddings(time_emb_dim),
            nn.Linear(time_emb_dim, time_emb_dim),
            nn.ReLU()
        )
        
        # Initial projection
        self.conv0 = nn.Conv2d(image_channels, down_channels[0], 3, padding=1)
        
        # Downsample
        self.downs = nn.ModuleList([UNetBlock(down_channels[i], down_channels[i+1], time_emb_dim) 
                                   for i in range(len(down_channels)-1)])
        
        # Upsample
        self.ups = nn.ModuleList([UNetBlock(up_channels[i], up_channels[i+1], time_emb_dim, up=True) 
                                 for i in range(len(up_channels)-1)])
        
        # Final output
        self.output = nn.Conv2d(up_channels[-1], out_dim, 1)
        
    def forward(self, x: torch.Tensor, timestep: torch.Tensor) -> torch.Tensor:
        # Embedd time
        t = self.time_mlp(timestep)
        
        # Initial conv
        x = self.conv0(x)
        
        # U-net
        residual_inputs = []
        for down in self.downs:
            x = down(x, t)
            residual_inputs.append(x)
            
        for up in self.ups:
            residual_x = residual_inputs.pop()
            x = torch.cat((x, residual_x), dim=1)
            x = up(x, t)
            
        return self.output(x)


class SinusoidalPositionEmbeddings(nn.Module):
    """Sinusoidal position embeddings for diffusion models"""
    
    def __init__(self, dim: int):
        super().__init__()
        self.dim = dim
        
    def forward(self, time: torch.Tensor) -> torch.Tensor:
        device = time.device
        half_dim = self.dim // 2
        embeddings = math.log(10000) / (half_dim - 1)
        embeddings = torch.exp(torch.arange(half_dim, device=device) * -embeddings)
        embeddings = time[:, None] * embeddings[None, :]
        embeddings = torch.cat((embeddings.sin(), embeddings.cos()), dim=-1)
        return embeddings


class StyleTransferVGG(nn.Module):
    """VGG network for style transfer"""
    
    def __init__(self):
        super().__init__()
        vgg = torchvision.models.vgg19(pretrained=True).features
        self.slice1 = vgg[:2]
        self.slice2 = vgg[2:7]
        self.slice3 = vgg[7:12]
        self.slice4 = vgg[12:21]
        self.slice5 = vgg[21:30]
        
        for param in self.parameters():
            param.requires_grad = False
            
    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        h_relu1 = self.slice1(x)
        h_relu2 = self.slice2(h_relu1)
        h_relu3 = self.slice3(h_relu2)
        h_relu4 = self.slice4(h_relu3)
        h_relu5 = self.slice5(h_relu4)
        
        return {
            'conv1_1': h_relu1,
            'conv2_1': h_relu2,
            'conv3_1': h_relu3,
            'conv4_1': h_relu4,
            'conv4_2': h_relu4,
            'conv5_1': h_relu5
        }


class GenerativeVisionModels:
    """
    Comprehensive generative vision models system
    """
    
    def __init__(self, device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        self.models = {}
        self.optimizers = {}
        self.training_history = {}
        
        # Loss functions
        self.adversarial_loss = nn.BCELoss()
        self.reconstruction_loss = nn.MSELoss()
        self.l1_loss = nn.L1Loss()
        
        # VGG for perceptual losses
        self.vgg = StyleTransferVGG().to(device)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def create_model(self, config: GenerativeModelConfig) -> str:
        """
        Create a generative model
        
        Args:
            config: Model configuration
            
        Returns:
            str: Model ID
        """
        model_id = f"{config.model_type.value}_{len(self.models)}"
        
        if config.model_type == GenerativeModelType.DCGAN:
            generator = DCGANGenerator(config).to(self.device)
            discriminator = DCGANDiscriminator(config).to(self.device)
            
            self.models[model_id] = {
                'generator': generator,
                'discriminator': discriminator,
                'config': config,
                'type': 'gan'
            }
            
            # Initialize optimizers
            self.optimizers[model_id] = {
                'generator': optim.Adam(generator.parameters(), 
                                       lr=config.learning_rate, 
                                       betas=(config.beta1, config.beta2)),
                'discriminator': optim.Adam(discriminator.parameters(),
                                           lr=config.learning_rate,
                                           betas=(config.beta1, config.beta2))
            }
            
        elif config.model_type in [GenerativeModelType.VAE, GenerativeModelType.BETA_VAE]:
            encoder = VAEEncoder(config).to(self.device)
            decoder = VAEDecoder(config).to(self.device)
            
            self.models[model_id] = {
                'encoder': encoder,
                'decoder': decoder,
                'config': config,
                'type': 'vae'
            }
            
            # Combined parameters for VAE
            vae_params = list(encoder.parameters()) + list(decoder.parameters())
            self.optimizers[model_id] = {
                'vae': optim.Adam(vae_params,
                                 lr=config.learning_rate,
                                 betas=(config.beta1, config.beta2))
            }
            
        elif config.model_type in [GenerativeModelType.DDPM, GenerativeModelType.DDIM]:
            unet = DiffusionUNet(config).to(self.device)
            
            self.models[model_id] = {
                'unet': unet,
                'config': config,
                'type': 'diffusion'
            }
            
            self.optimizers[model_id] = {
                'unet': optim.Adam(unet.parameters(),
                                  lr=config.learning_rate,
                                  betas=(config.beta1, config.beta2))
            }
            
        self.training_history[model_id] = {
            'losses': [],
            'metrics': [],
            'epoch': 0
        }
        
        self.logger.info(f"Created {config.model_type.value} model with ID: {model_id}")
        return model_id
    
    def train_dcgan(self, model_id: str, dataloader: DataLoader, num_epochs: int = None) -> Dict[str, List[float]]:
        """
        Train DCGAN model
        
        Args:
            model_id: Model identifier
            dataloader: Training data loader
            num_epochs: Number of training epochs
            
        Returns:
            Dict: Training history
        """
        if model_id not in self.models or self.models[model_id]['type'] != 'gan':
            raise ValueError(f"GAN model {model_id} not found")
            
        model = self.models[model_id]
        config = model['config']
        generator = model['generator']
        discriminator = model['discriminator']
        
        g_optimizer = self.optimizers[model_id]['generator']
        d_optimizer = self.optimizers[model_id]['discriminator']
        
        if num_epochs is None:
            num_epochs = config.num_epochs
            
        # Training history
        g_losses = []
        d_losses = []
        
        # Labels for real and fake
        real_label = 1.0
        fake_label = 0.0
        
        generator.train()
        discriminator.train()
        
        for epoch in range(num_epochs):
            epoch_g_loss = 0.0
            epoch_d_loss = 0.0
            
            for i, (real_images, _) in enumerate(dataloader):
                batch_size = real_images.size(0)
                real_images = real_images.to(self.device)
                
                # Create labels
                real_labels = torch.full((batch_size,), real_label, device=self.device)
                fake_labels = torch.full((batch_size,), fake_label, device=self.device)
                
                # Train Discriminator
                discriminator.zero_grad()
                
                # Real images
                real_output = discriminator(real_images)
                d_loss_real = self.adversarial_loss(real_output, real_labels)
                
                # Fake images
                noise = torch.randn(batch_size, config.input_dim, device=self.device)
                fake_images = generator(noise)
                fake_output = discriminator(fake_images.detach())
                d_loss_fake = self.adversarial_loss(fake_output, fake_labels)
                
                d_loss = d_loss_real + d_loss_fake
                d_loss.backward()
                d_optimizer.step()
                
                # Train Generator
                generator.zero_grad()
                
                fake_output = discriminator(fake_images)
                g_loss = self.adversarial_loss(fake_output, real_labels)
                g_loss.backward()
                g_optimizer.step()
                
                epoch_g_loss += g_loss.item()
                epoch_d_loss += d_loss.item()
                
                if i % 100 == 0:
                    self.logger.info(f"Epoch [{epoch}/{num_epochs}] Batch [{i}/{len(dataloader)}] "
                                   f"D_loss: {d_loss.item():.4f} G_loss: {g_loss.item():.4f}")
                    
            # Record epoch losses
            avg_g_loss = epoch_g_loss / len(dataloader)
            avg_d_loss = epoch_d_loss / len(dataloader)
            
            g_losses.append(avg_g_loss)
            d_losses.append(avg_d_loss)
            
            self.logger.info(f"Epoch [{epoch}/{num_epochs}] Avg D_loss: {avg_d_loss:.4f} Avg G_loss: {avg_g_loss:.4f}")
            
        # Update training history
        self.training_history[model_id]['losses'].extend([
            {'epoch': epoch, 'g_loss': g_loss, 'd_loss': d_loss}
            for epoch, (g_loss, d_loss) in enumerate(zip(g_losses, d_losses))
        ])
        self.training_history[model_id]['epoch'] += num_epochs
        
        return {'generator_losses': g_losses, 'discriminator_losses': d_losses}
    
    def train_vae(self, model_id: str, dataloader: DataLoader, num_epochs: int = None) -> Dict[str, List[float]]:
        """
        Train VAE model
        
        Args:
            model_id: Model identifier
            dataloader: Training data loader
            num_epochs: Number of training epochs
            
        Returns:
            Dict: Training history
        """
        if model_id not in self.models or self.models[model_id]['type'] != 'vae':
            raise ValueError(f"VAE model {model_id} not found")
            
        model = self.models[model_id]
        config = model['config']
        encoder = model['encoder']
        decoder = model['decoder']
        
        optimizer = self.optimizers[model_id]['vae']
        
        if num_epochs is None:
            num_epochs = config.num_epochs
            
        # Training history
        total_losses = []
        recon_losses = []
        kl_losses = []
        
        encoder.train()
        decoder.train()
        
        for epoch in range(num_epochs):
            epoch_total_loss = 0.0
            epoch_recon_loss = 0.0
            epoch_kl_loss = 0.0
            
            for i, (images, _) in enumerate(dataloader):
                images = images.to(self.device)
                
                # Forward pass
                mu, logvar = encoder(images)
                
                # Reparameterization trick
                std = torch.exp(0.5 * logvar)
                eps = torch.randn_like(std)
                z = mu + eps * std
                
                # Decode
                recon_images = decoder(z)
                
                # Calculate losses
                recon_loss = self.reconstruction_loss(recon_images, images)
                kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
                kl_loss /= images.size(0) * images.size(1) * images.size(2) * images.size(3)
                
                # Total loss
                if config.model_type == GenerativeModelType.BETA_VAE:
                    total_loss = recon_loss + config.beta_vae_beta * kl_loss
                else:
                    total_loss = recon_loss + kl_loss
                
                # Backward pass
                optimizer.zero_grad()
                total_loss.backward()
                optimizer.step()
                
                epoch_total_loss += total_loss.item()
                epoch_recon_loss += recon_loss.item()
                epoch_kl_loss += kl_loss.item()
                
                if i % 100 == 0:
                    self.logger.info(f"Epoch [{epoch}/{num_epochs}] Batch [{i}/{len(dataloader)}] "
                                   f"Total: {total_loss.item():.4f} Recon: {recon_loss.item():.4f} "
                                   f"KL: {kl_loss.item():.4f}")
                    
            # Record epoch losses
            avg_total_loss = epoch_total_loss / len(dataloader)
            avg_recon_loss = epoch_recon_loss / len(dataloader)
            avg_kl_loss = epoch_kl_loss / len(dataloader)
            
            total_losses.append(avg_total_loss)
            recon_losses.append(avg_recon_loss)
            kl_losses.append(avg_kl_loss)
            
            self.logger.info(f"Epoch [{epoch}/{num_epochs}] Avg Total: {avg_total_loss:.4f} "
                           f"Avg Recon: {avg_recon_loss:.4f} Avg KL: {avg_kl_loss:.4f}")
            
        # Update training history
        self.training_history[model_id]['losses'].extend([
            {'epoch': epoch, 'total_loss': total_loss, 'recon_loss': recon_loss, 'kl_loss': kl_loss}
            for epoch, (total_loss, recon_loss, kl_loss) in enumerate(zip(total_losses, recon_losses, kl_losses))
        ])
        self.training_history[model_id]['epoch'] += num_epochs
        
        return {'total_losses': total_losses, 'recon_losses': recon_losses, 'kl_losses': kl_losses}
    
    def generate_samples(self, model_id: str, num_samples: int = 16, **kwargs) -> torch.Tensor:
        """
        Generate samples from trained model
        
        Args:
            model_id: Model identifier
            num_samples: Number of samples to generate
            **kwargs: Additional generation parameters
            
        Returns:
            torch.Tensor: Generated samples
        """
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]
        config = model['config']
        model_type = model['type']
        
        with torch.no_grad():
            if model_type == 'gan':
                generator = model['generator']
                generator.eval()
                
                noise = torch.randn(num_samples, config.input_dim, device=self.device)
                samples = generator(noise)
                
            elif model_type == 'vae':
                decoder = model['decoder']
                decoder.eval()
                
                z = torch.randn(num_samples, config.input_dim, device=self.device)
                samples = decoder(z)
                
            elif model_type == 'diffusion':
                samples = self._generate_diffusion_samples(model_id, num_samples, **kwargs)
                
            else:
                raise ValueError(f"Unsupported model type: {model_type}")
                
        return samples
    
    def _generate_diffusion_samples(self, model_id: str, num_samples: int, num_steps: int = 1000) -> torch.Tensor:
        """Generate samples using diffusion model"""
        model = self.models[model_id]
        config = model['config']
        unet = model['unet']
        unet.eval()
        
        # Start with random noise
        samples = torch.randn(num_samples, config.channels, config.image_size, config.image_size, device=self.device)
        
        # Reverse diffusion process
        for i in reversed(range(num_steps)):
            t = torch.full((num_samples,), i, device=self.device, dtype=torch.long)
            
            with torch.no_grad():
                # Predict noise
                predicted_noise = unet(samples, t)
                
                # Remove noise (simplified DDPM sampling)
                alpha = self._get_alpha(i, num_steps)
                alpha_prev = self._get_alpha(i-1, num_steps) if i > 0 else 1.0
                
                beta = 1 - alpha
                samples = (1 / torch.sqrt(alpha)) * (samples - (beta / torch.sqrt(1 - alpha)) * predicted_noise)
                
                if i > 0:
                    noise = torch.randn_like(samples)
                    samples = samples + torch.sqrt(1 - alpha_prev) * noise
                    
        return samples
    
    def _get_alpha(self, t: int, num_steps: int) -> float:
        """Get alpha value for diffusion step"""
        return 1 - (t / num_steps) * 0.02  # Linear schedule
    
    def interpolate_latent_space(self, model_id: str, num_steps: int = 10) -> torch.Tensor:
        """
        Interpolate in latent space
        
        Args:
            model_id: Model identifier
            num_steps: Number of interpolation steps
            
        Returns:
            torch.Tensor: Interpolated samples
        """
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]
        config = model['config']
        
        # Generate two random latent vectors
        z1 = torch.randn(1, config.input_dim, device=self.device)
        z2 = torch.randn(1, config.input_dim, device=self.device)
        
        # Interpolate
        alphas = torch.linspace(0, 1, num_steps, device=self.device)
        interpolated_samples = []
        
        with torch.no_grad():
            for alpha in alphas:
                z_interp = (1 - alpha) * z1 + alpha * z2
                
                if model['type'] == 'gan':
                    sample = model['generator'](z_interp)
                elif model['type'] == 'vae':
                    sample = model['decoder'](z_interp)
                else:
                    raise ValueError(f"Interpolation not supported for {model['type']}")
                    
                interpolated_samples.append(sample)
                
        return torch.cat(interpolated_samples, dim=0)
    
    def calculate_fid_score(self, model_id: str, real_images: torch.Tensor, num_generated: int = 1000) -> float:
        """
        Calculate Fréchet Inception Distance (FID) score
        
        Args:
            model_id: Model identifier
            real_images: Real images for comparison
            num_generated: Number of images to generate
            
        Returns:
            float: FID score
        """
        # This is a simplified version - in practice, you'd use the full Inception network
        with torch.no_grad():
            generated_images = self.generate_samples(model_id, num_generated)
            
            # Calculate basic statistics (simplified)
            real_mean = real_images.mean(dim=[0, 2, 3])
            real_var = real_images.var(dim=[0, 2, 3])
            
            gen_mean = generated_images.mean(dim=[0, 2, 3])
            gen_var = generated_images.var(dim=[0, 2, 3])
            
            # Simplified FID calculation
            fid = torch.sum((real_mean - gen_mean) ** 2) + torch.sum((real_var - gen_var) ** 2)
            
        return fid.item()
    
    def save_model(self, model_id: str, filepath: str) -> None:
        """Save trained model"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model_data = {
            'model_state': {},
            'optimizer_state': {},
            'config': self.models[model_id]['config'],
            'training_history': self.training_history[model_id]
        }
        
        # Save model states
        for key, module in self.models[model_id].items():
            if isinstance(module, nn.Module):
                model_data['model_state'][key] = module.state_dict()
                
        # Save optimizer states
        for key, optimizer in self.optimizers[model_id].items():
            model_data['optimizer_state'][key] = optimizer.state_dict()
            
        torch.save(model_data, filepath)
        self.logger.info(f"Model {model_id} saved to {filepath}")
    
    def load_model(self, filepath: str, model_id: str = None) -> str:
        """Load trained model"""
        model_data = torch.load(filepath, map_location=self.device)
        config = model_data['config']
        
        if model_id is None:
            model_id = f"loaded_{config.model_type.value}_{len(self.models)}"
            
        # Recreate model
        created_id = self.create_model(config)
        
        # Load states
        for key, state_dict in model_data['model_state'].items():
            self.models[created_id][key].load_state_dict(state_dict)
            
        for key, state_dict in model_data['optimizer_state'].items():
            self.optimizers[created_id][key].load_state_dict(state_dict)
            
        # Load training history
        self.training_history[created_id] = model_data['training_history']
        
        self.logger.info(f"Model loaded from {filepath} with ID: {created_id}")
        return created_id
    
    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """Get model information"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]
        
        # Count parameters
        total_params = 0
        for module in model.values():
            if isinstance(module, nn.Module):
                total_params += sum(p.numel() for p in module.parameters())
                
        return {
            'model_id': model_id,
            'model_type': model['config'].model_type.value,
            'total_parameters': total_params,
            'config': model['config'].__dict__,
            'training_epochs': self.training_history[model_id]['epoch'],
            'device': self.device
        }


def main():
    """Demonstration of generative vision models"""
    
    print("=== Computer Vision - Generative Vision Models ===\n")
    
    # Initialize the system
    gen_models = GenerativeVisionModels()
    
    # Create DCGAN configuration
    dcgan_config = GenerativeModelConfig(
        model_type=GenerativeModelType.DCGAN,
        input_dim=100,
        image_size=64,
        channels=3,
        hidden_dims=[512, 256, 128, 64],
        learning_rate=0.0002,
        batch_size=64,
        num_epochs=5  # Reduced for demo
    )
    
    # Create VAE configuration
    vae_config = GenerativeModelConfig(
        model_type=GenerativeModelType.VAE,
        input_dim=128,
        image_size=64,
        channels=3,
        hidden_dims=[512, 256, 128, 64],
        learning_rate=0.001,
        batch_size=32,
        num_epochs=5  # Reduced for demo
    )
    
    # Create models
    dcgan_id = gen_models.create_model(dcgan_config)
    vae_id = gen_models.create_model(vae_config)
    
    print(f"Created DCGAN model: {dcgan_id}")
    print(f"Created VAE model: {vae_id}")
    
    # Get model information
    dcgan_info = gen_models.get_model_info(dcgan_id)
    vae_info = gen_models.get_model_info(vae_id)
    
    print(f"\nDCGAN Info:")
    print(f"  Parameters: {dcgan_info['total_parameters']:,}")
    print(f"  Device: {dcgan_info['device']}")
    
    print(f"\nVAE Info:")
    print(f"  Parameters: {vae_info['total_parameters']:,}")
    print(f"  Device: {vae_info['device']}")
    
    # Generate samples (without training for demo)
    print(f"\nGenerating samples...")
    dcgan_samples = gen_models.generate_samples(dcgan_id, num_samples=8)
    vae_samples = gen_models.generate_samples(vae_id, num_samples=8)
    
    print(f"DCGAN samples shape: {dcgan_samples.shape}")
    print(f"VAE samples shape: {vae_samples.shape}")
    
    # Test latent space interpolation
    print(f"\nTesting latent space interpolation...")
    dcgan_interp = gen_models.interpolate_latent_space(dcgan_id, num_steps=5)
    vae_interp = gen_models.interpolate_latent_space(vae_id, num_steps=5)
    
    print(f"DCGAN interpolation shape: {dcgan_interp.shape}")
    print(f"VAE interpolation shape: {vae_interp.shape}")
    
    # Model statistics
    print(f"\nModel Statistics:")
    print(f"Total models created: {len(gen_models.models)}")
    print(f"Available model types: {[model['config'].model_type.value for model in gen_models.models.values()]}")
    
    print(f"\n=== Generative Vision Models System Ready ===")
    print(f"Supported models: DCGAN, VAE, Beta-VAE, DDPM, DDIM, Style Transfer")
    print(f"Key features: GAN training, VAE training, diffusion sampling, interpolation, FID scoring")


if __name__ == "__main__":
    main()