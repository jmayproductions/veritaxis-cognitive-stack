"""
Neural Pixelization System - Loss Functions
============================================

Comprehensive loss function system for aliasing-aware and cell-controllable 
pixelization including adversarial loss, cycle consistency loss, L1 loss, 
identity loss, and Large Margin Cosine Loss (LMCL) for cell size enforcement.

Loss Components:
1. Adversarial Loss: Min-max game between generators and discriminators
2. Cycle Consistency Loss: Ensures bi-directional reconstruction
3. L1 Loss: Preserves color information during conversion
4. Identity Loss: Maintains domain consistency
5. Large Margin Cosine Loss: Enforces cell size similarity

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
from typing import Dict, Tuple, Optional
import numpy as np

class PerceptualLoss(nn.Module):
    """Perceptual loss using VGG19 features."""
    
    def __init__(self, layers: list = ['conv_4_4']):
        super().__init__()
        
        # Load pre-trained VGG19
        vgg19 = models.vgg19(pretrained=True).features
        self.vgg19 = vgg19.eval()
        
        # Freeze VGG19 parameters
        for param in self.vgg19.parameters():
            param.requires_grad = False
            
        self.layers = layers
        self.layer_name_mapping = {
            'conv_1_1': 0, 'conv_1_2': 2,
            'conv_2_1': 5, 'conv_2_2': 7,
            'conv_3_1': 10, 'conv_3_2': 12, 'conv_3_3': 14, 'conv_3_4': 16,
            'conv_4_1': 19, 'conv_4_2': 21, 'conv_4_3': 23, 'conv_4_4': 25,
            'conv_5_1': 28, 'conv_5_2': 30, 'conv_5_3': 32, 'conv_5_4': 34
        }
        
    def forward(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        """Compute perceptual loss between prediction and target."""
        loss = 0.0
        
        # Extract features from both images
        pred_features = self.extract_features(pred)
        target_features = self.extract_features(target)
        
        # Compute L1 loss between features
        for layer in self.layers:
            if layer in pred_features and layer in target_features:
                loss += F.l1_loss(pred_features[layer], target_features[layer])
                
        return loss
        
    def extract_features(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Extract VGG19 features."""
        features = {}
        
        for layer_name, layer_idx in self.layer_name_mapping.items():
            if layer_name in self.layers:
                for i, layer in enumerate(self.vgg19):
                    x = layer(x)
                    if i == layer_idx:
                        features[layer_name] = x
                        break
                        
        return features

class LargeMarginCosineLoss(nn.Module):
    """Large Margin Cosine Loss (LMCL) for cell size classification."""
    
    def __init__(self, num_classes: int, feature_dim: int, margin: float = 0.4, scale: float = 30.0):
        super().__init__()
        
        self.num_classes = num_classes
        self.feature_dim = feature_dim
        self.margin = margin
        self.scale = scale
        
        # Learnable weight vectors for each class
        self.weight = nn.Parameter(torch.randn(num_classes, feature_dim))
        nn.init.xavier_normal_(self.weight)
        
    def forward(self, features: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        """Compute LMCL loss."""
        # Normalize features and weights
        features_norm = F.normalize(features, p=2, dim=1)
        weight_norm = F.normalize(self.weight, p=2, dim=1)
        
        # Compute cosine similarity
        cosine = F.linear(features_norm, weight_norm)  # [batch_size, num_classes]
        
        # Apply margin penalty to target class
        batch_size = features.size(0)
        target_logits = cosine[range(batch_size), targets]
        target_logits_margin = target_logits - self.margin
        
        # Create new logits with margin applied
        cosine_margin = cosine.clone()
        cosine_margin[range(batch_size), targets] = target_logits_margin
        
        # Apply scale factor
        scaled_logits = cosine_margin * self.scale
        
        # Compute cross-entropy loss
        loss = F.cross_entropy(scaled_logits, targets)
        
        return loss

class AdversarialLoss(nn.Module):
    """Adversarial loss for GAN training."""
    
    def __init__(self, loss_type: str = 'lsgan'):
        super().__init__()
        self.loss_type = loss_type
        
        if loss_type == 'lsgan':
            self.loss_fn = nn.MSELoss()
        elif loss_type == 'vanilla':
            self.loss_fn = nn.BCEWithLogitsLoss()
        else:
            raise ValueError(f"Unsupported loss type: {loss_type}")
            
    def discriminator_loss(self, real_pred: torch.Tensor, fake_pred: torch.Tensor) -> torch.Tensor:
        """Compute discriminator loss."""
        if self.loss_type == 'lsgan':
            real_loss = self.loss_fn(real_pred, torch.ones_like(real_pred))
            fake_loss = self.loss_fn(fake_pred, torch.zeros_like(fake_pred))
        else:
            real_loss = self.loss_fn(real_pred, torch.ones_like(real_pred))
            fake_loss = self.loss_fn(fake_pred, torch.zeros_like(fake_pred))
            
        return (real_loss + fake_loss) * 0.5
        
    def generator_loss(self, fake_pred: torch.Tensor) -> torch.Tensor:
        """Compute generator loss."""
        if self.loss_type == 'lsgan':
            return self.loss_fn(fake_pred, torch.ones_like(fake_pred))
        else:
            return self.loss_fn(fake_pred, torch.ones_like(fake_pred))

class PixelizationLossSystem(nn.Module):
    """Complete loss system for neural pixelization."""
    
    def __init__(self, config):
        super().__init__()
        
        self.config = config
        
        # Loss components
        self.adversarial_loss = AdversarialLoss(loss_type='lsgan')
        self.perceptual_loss = PerceptualLoss(layers=['conv_4_4'])
        self.lmcl_loss = LargeMarginCosineLoss(
            num_classes=7,  # Cell sizes 2x-8x
            feature_dim=256,  # NumEnc cell feature dimension
            margin=0.4,
            scale=30.0
        )
        
        # Loss weights
        self.lambda_gan = 1.0
        self.lambda_cycle = 10.0
        self.lambda_identity = 10.0
        self.lambda_l1 = 8.0  # Increased to 10 after 80 epochs
        self.lambda_lmcl = 1.0
        self.lambda_perceptual = 1.0
        
    def forward(self, forward_results: Dict, backward_results: Dict, 
                discriminator_outputs: Dict, cell_size_targets: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Compute all loss components."""
        
        losses = {}
        
        # 1. Adversarial Loss
        losses['adv_loss'] = self.compute_adversarial_loss(discriminator_outputs)
        
        # 2. Cycle Consistency Loss
        losses['cycle_loss'] = self.compute_cycle_consistency_loss(forward_results, backward_results)
        
        # 3. L1 Loss
        losses['l1_loss'] = self.compute_l1_loss(forward_results)
        
        # 4. Identity Loss
        losses['identity_loss'] = self.compute_identity_loss(forward_results, backward_results)
        
        # 5. Large Margin Cosine Loss
        losses['lmcl_loss'] = self.compute_lmcl_loss(discriminator_outputs, cell_size_targets)
        
        # 6. Perceptual Loss (for AliasNet pre-training)
        if 'perceptual_target' in forward_results:
            losses['perceptual_loss'] = self.compute_perceptual_loss(
                forward_results['final_pixel_art'], 
                forward_results['perceptual_target']
            )
        
        # Total loss
        total_loss = (
            self.lambda_gan * losses['adv_loss'] +
            self.lambda_cycle * losses['cycle_loss'] +
            self.lambda_l1 * losses['l1_loss'] +
            self.lambda_identity * losses['identity_loss'] +
            self.lambda_lmcl * losses['lmcl_loss']
        )
        
        if 'perceptual_loss' in losses:
            total_loss += self.lambda_perceptual * losses['perceptual_loss']
            
        losses['total_loss'] = total_loss
        
        return losses
        
    def compute_adversarial_loss(self, discriminator_outputs: Dict) -> torch.Tensor:
        """Compute adversarial loss for generators."""
        loss = 0.0
        
        # Pixel art discriminator loss
        if 'pixel_art_fake_pred' in discriminator_outputs:
            loss += self.adversarial_loss.generator_loss(discriminator_outputs['pixel_art_fake_pred'])
            
        # Image discriminator loss
        if 'image_fake_pred' in discriminator_outputs:
            loss += self.adversarial_loss.generator_loss(discriminator_outputs['image_fake_pred'])
            
        return loss
        
    def compute_cycle_consistency_loss(self, forward_results: Dict, backward_results: Dict) -> torch.Tensor:
        """Compute cycle consistency loss."""
        loss = 0.0
        
        # Forward cycle: original_image -> pixel_art -> reconstructed_image
        if 'original_image' in forward_results and 'reconstructed_image' in forward_results:
            loss += F.l1_loss(forward_results['reconstructed_image'], forward_results['original_image'])
            
        # Backward cycle: original_pixel_art -> image -> reconstructed_pixel_art
        if 'original_pixel_art' in backward_results and 'reconstructed_pixel_art' in backward_results:
            loss += F.l1_loss(backward_results['reconstructed_pixel_art'], backward_results['original_pixel_art'])
            
        return loss
        
    def compute_l1_loss(self, forward_results: Dict) -> torch.Tensor:
        """Compute L1 loss to preserve colors."""
        if 'original_image' in forward_results and 'final_pixel_art' in forward_results:
            return F.l1_loss(forward_results['final_pixel_art'], forward_results['original_image'])
        return torch.tensor(0.0, device=next(self.parameters()).device)
        
    def compute_identity_loss(self, forward_results: Dict, backward_results: Dict) -> torch.Tensor:
        """Compute identity loss to maintain domain consistency."""
        loss = 0.0
        
        # When feeding pixel art to P2INet, it should remain unchanged
        if 'identity_pixel_art_input' in forward_results and 'identity_pixel_art_output' in forward_results:
            loss += F.l1_loss(forward_results['identity_pixel_art_output'], forward_results['identity_pixel_art_input'])
            
        # When feeding image to I2PNet+AliasNet, it should remain unchanged
        if 'identity_image_input' in backward_results and 'identity_image_output' in backward_results:
            loss += F.l1_loss(backward_results['identity_image_output'], backward_results['identity_image_input'])
            
        return loss
        
    def compute_lmcl_loss(self, discriminator_outputs: Dict, cell_size_targets: torch.Tensor) -> torch.Tensor:
        """Compute Large Margin Cosine Loss for cell size classification."""
        loss = 0.0
        
        # Cell size classification for generated pixel art
        if 'generated_cell_features' in discriminator_outputs:
            loss += self.lmcl_loss(discriminator_outputs['generated_cell_features'], cell_size_targets)
            
        # Cell size classification for reference pixel art
        if 'reference_cell_features' in discriminator_outputs:
            loss += self.lmcl_loss(discriminator_outputs['reference_cell_features'], cell_size_targets)
            
        return loss
        
    def compute_perceptual_loss(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        """Compute perceptual loss using VGG19 features."""
        return self.perceptual_loss(pred, target)
        
    def compute_discriminator_losses(self, real_pred: torch.Tensor, fake_pred: torch.Tensor) -> torch.Tensor:
        """Compute discriminator losses separately."""
        return self.adversarial_loss.discriminator_loss(real_pred, fake_pred)
        
    def update_l1_weight(self, epoch: int):
        """Update L1 loss weight during training."""
        if epoch >= 80:
            self.lambda_l1 = 10.0

class AliasNetPretrainingLoss(nn.Module):
    """Specialized loss for AliasNet pre-training."""
    
    def __init__(self):
        super().__init__()
        
        self.adversarial_loss = AdversarialLoss(loss_type='lsgan')
        self.perceptual_loss = PerceptualLoss(layers=['conv_3_4', 'conv_4_4'])
        
        # Loss weights for pre-training
        self.lambda_l1 = 100.0
        self.lambda_gan = 1.0
        self.lambda_perceptual = 10.0
        
    def forward(self, pred: torch.Tensor, target: torch.Tensor, 
                discriminator_pred: Optional[torch.Tensor] = None) -> Dict[str, torch.Tensor]:
        """Compute AliasNet pre-training losses."""
        losses = {}
        
        # L1 reconstruction loss
        losses['l1_loss'] = F.l1_loss(pred, target)
        
        # Perceptual loss
        losses['perceptual_loss'] = self.perceptual_loss(pred, target)
        
        # Adversarial loss (if discriminator is used)
        if discriminator_pred is not None:
            losses['gan_loss'] = self.adversarial_loss.generator_loss(discriminator_pred)
        else:
            losses['gan_loss'] = torch.tensor(0.0, device=pred.device)
            
        # Total loss
        total_loss = (
            self.lambda_l1 * losses['l1_loss'] +
            self.lambda_perceptual * losses['perceptual_loss'] +
            self.lambda_gan * losses['gan_loss']
        )
        
        losses['total_loss'] = total_loss
        
        return losses

class GradientPenalty(nn.Module):
    """Gradient penalty for WGAN-GP training."""
    
    def __init__(self, lambda_gp: float = 10.0):
        super().__init__()
        self.lambda_gp = lambda_gp
        
    def forward(self, discriminator: nn.Module, real_data: torch.Tensor, 
                fake_data: torch.Tensor) -> torch.Tensor:
        """Compute gradient penalty."""
        batch_size = real_data.size(0)
        
        # Random interpolation between real and fake data
        alpha = torch.rand(batch_size, 1, 1, 1, device=real_data.device)
        interpolated = alpha * real_data + (1 - alpha) * fake_data
        interpolated.requires_grad_(True)
        
        # Get discriminator output for interpolated data
        disc_interpolated, _ = discriminator(interpolated)
        
        # Compute gradients
        gradients = torch.autograd.grad(
            outputs=disc_interpolated,
            inputs=interpolated,
            grad_outputs=torch.ones_like(disc_interpolated),
            create_graph=True,
            retain_graph=True,
            only_inputs=True
        )[0]
        
        # Reshape gradients
        gradients = gradients.view(batch_size, -1)
        
        # Compute gradient penalty
        gradient_penalty = ((gradients.norm(2, dim=1) - 1) ** 2).mean()
        
        return self.lambda_gp * gradient_penalty

class LossTracker:
    """Track and log loss values during training."""
    
    def __init__(self):
        self.losses = {}
        self.history = {}
        
    def update(self, losses: Dict[str, torch.Tensor]):
        """Update loss values."""
        for key, value in losses.items():
            if isinstance(value, torch.Tensor):
                value = value.item()
                
            if key not in self.losses:
                self.losses[key] = []
                self.history[key] = []
                
            self.losses[key].append(value)
            
    def get_average(self, window: int = 100) -> Dict[str, float]:
        """Get average loss values over specified window."""
        averages = {}
        for key, values in self.losses.items():
            if len(values) > 0:
                recent_values = values[-window:] if len(values) >= window else values
                averages[key] = sum(recent_values) / len(recent_values)
            else:
                averages[key] = 0.0
        return averages
        
    def reset_current(self):
        """Reset current epoch losses."""
        for key in self.losses:
            if self.losses[key]:
                # Move current epoch average to history
                avg = sum(self.losses[key]) / len(self.losses[key])
                self.history[key].append(avg)
                # Clear current epoch
                self.losses[key] = []
                
    def get_summary(self) -> str:
        """Get formatted loss summary."""
        averages = self.get_average()
        summary_lines = []
        
        # Group related losses
        main_losses = ['total_loss', 'adv_loss', 'cycle_loss', 'l1_loss', 'identity_loss', 'lmcl_loss']
        
        for loss_name in main_losses:
            if loss_name in averages:
                summary_lines.append(f"{loss_name}: {averages[loss_name]:.4f}")
                
        return " | ".join(summary_lines)

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Loss Functions")
    print("=" * 60)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Test configurations
    batch_size = 4
    image_size = 256
    
    # Initialize loss system
    class MockConfig:
        pass
    
    config = MockConfig()
    loss_system = PixelizationLossSystem(config).to(device)
    
    print("Testing loss components:")
    
    # Test LMCL loss
    lmcl = LargeMarginCosineLoss(num_classes=7, feature_dim=256).to(device)
    features = torch.randn(batch_size, 256).to(device)
    targets = torch.randint(0, 7, (batch_size,)).to(device)
    lmcl_loss = lmcl(features, targets)
    print(f"✓ LMCL Loss: {lmcl_loss.item():.4f}")
    
    # Test adversarial loss
    adv_loss = AdversarialLoss().to(device)
    real_pred = torch.randn(batch_size, 1, 16, 16).to(device)
    fake_pred = torch.randn(batch_size, 1, 16, 16).to(device)
    
    d_loss = adv_loss.discriminator_loss(real_pred, fake_pred)
    g_loss = adv_loss.generator_loss(fake_pred)
    print(f"✓ Adversarial Loss - D: {d_loss.item():.4f}, G: {g_loss.item():.4f}")
    
    # Test perceptual loss
    perceptual = PerceptualLoss().to(device)
    img1 = torch.randn(batch_size, 3, image_size, image_size).to(device)
    img2 = torch.randn(batch_size, 3, image_size, image_size).to(device)
    perc_loss = perceptual(img1, img2)
    print(f"✓ Perceptual Loss: {perc_loss.item():.4f}")
    
    # Test AliasNet pre-training loss
    alias_loss = AliasNetPretrainingLoss().to(device)
    pred = torch.randn(batch_size, 3, image_size, image_size).to(device)
    target = torch.randn(batch_size, 3, image_size, image_size).to(device)
    disc_pred = torch.randn(batch_size, 1, 16, 16).to(device)
    
    alias_losses = alias_loss(pred, target, disc_pred)
    print(f"✓ AliasNet Pre-training Loss: {alias_losses['total_loss'].item():.4f}")
    
    # Test loss tracker
    tracker = LossTracker()
    for i in range(10):
        test_losses = {
            'total_loss': torch.tensor(1.0 + 0.1 * i),
            'adv_loss': torch.tensor(0.5 + 0.05 * i),
            'cycle_loss': torch.tensor(0.3 + 0.02 * i)
        }
        tracker.update(test_losses)
        
    averages = tracker.get_average(window=5)
    print(f"✓ Loss Tracker - Recent averages: {averages}")
    
    summary = tracker.get_summary()
    print(f"✓ Loss Summary: {summary}")
    
    print()
    print("Loss system ready for training!")