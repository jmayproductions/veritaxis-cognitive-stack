"""
Neural Puppet Training System
Implementation of the training pipeline for the Neural Puppet system.

This module handles the training of both the deformation network and
appearance refinement components based on the research paper methodology.
"""

import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
import os
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import matplotlib.pyplot as plt
from tqdm import tqdm
import yaml
import logging

from scripts.ai.neural_puppet.neural_puppet_core import (
    NeuralPuppetSystem, 
    PuppetConfig, 
    LayeredMesh, 
    JointConnection,
    create_puppet_template_from_segmentation
)


@dataclass
class TrainingConfig:
    """Training configuration for Neural Puppet"""
    # Data
    dataset_path: str = "data/characters"
    character_name: str = "character_1"
    train_split: float = 0.7
    
    # Training parameters
    num_epochs_deformation: int = 100
    num_epochs_appearance: int = 50
    batch_size: int = 4
    learning_rate_deformation: float = 0.0001
    learning_rate_appearance: float = 0.0002
    
    # Loss weights
    reconstruction_weight: float = 1.0
    regularization_weight: float = 2500.0
    joint_weight: float = 10000.0
    adversarial_weight: float = 1.0
    l1_weight: float = 100.0
    
    # Optimization
    beta1: float = 0.5
    beta2: float = 0.999
    
    # Checkpoints
    save_frequency: int = 10
    checkpoint_dir: str = "checkpoints/neural_puppet"
    
    # Device
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'


class CharacterPoseDataset(Dataset):
    """Dataset for character pose images"""
    
    def __init__(self, image_paths: List[str], image_size: Tuple[int, int] = (256, 256)):
        self.image_paths = image_paths
        self.image_size = image_size
        
    def __len__(self):
        return len(self.image_paths)
        
    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
            
        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Resize
        image = cv2.resize(image, self.image_size)
        
        # Normalize to [-1, 1]
        image = image.astype(np.float32) / 127.5 - 1.0
        
        # Convert to tensor
        image = torch.from_numpy(image).permute(2, 0, 1)  # HWC -> CHW
        
        return {
            'image': image,
            'path': image_path
        }


class NeuralPuppetTrainer:
    """Main trainer for the Neural Puppet system"""
    
    def __init__(self, config: TrainingConfig, puppet_mesh: LayeredMesh):
        self.config = config
        self.puppet_mesh = puppet_mesh
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Create checkpoint directory
        os.makedirs(config.checkpoint_dir, exist_ok=True)
        
        # Initialize puppet system
        vertices, _ = puppet_mesh.get_combined_mesh()
        num_vertices = len(vertices)
        
        puppet_config = PuppetConfig(
            image_size=(256, 256),
            device=config.device
        )
        
        self.puppet_system = NeuralPuppetSystem(puppet_config, num_vertices)
        self.puppet_system.set_puppet_mesh(puppet_mesh)
        self.puppet_system.to(config.device)
        
        # Setup optimizers
        self.setup_optimizers()
        
        # Training history
        self.train_history = {
            'deformation_loss': [],
            'appearance_loss': [],
            'reconstruction_loss': [],
            'regularization_loss': [],
            'joint_loss': [],
            'adversarial_loss': [],
            'discriminator_loss': []
        }
        
    def setup_optimizers(self):
        """Setup optimizers for training"""
        # Deformation network optimizer
        self.optimizer_deformation = optim.Adam(
            self.puppet_system.deformation_net.parameters(),
            lr=self.config.learning_rate_deformation,
            betas=(self.config.beta1, self.config.beta2)
        )
        
        # Appearance generator optimizer
        self.optimizer_generator = optim.Adam(
            self.puppet_system.appearance_generator.parameters(),
            lr=self.config.learning_rate_appearance,
            betas=(self.config.beta1, self.config.beta2)
        )
        
        # Appearance discriminator optimizer
        self.optimizer_discriminator = optim.Adam(
            self.puppet_system.appearance_discriminator.parameters(),
            lr=self.config.learning_rate_appearance,
            betas=(self.config.beta1, self.config.beta2)
        )
        
    def load_dataset(self) -> Tuple[DataLoader, DataLoader]:
        """Load and split the character pose dataset"""
        character_dir = os.path.join(self.config.dataset_path, self.config.character_name)
        
        if not os.path.exists(character_dir):
            raise ValueError(f"Character directory not found: {character_dir}")
            
        # Get all image files
        image_extensions = ['.png', '.jpg', '.jpeg']
        image_paths = []
        
        for file in os.listdir(character_dir):
            if any(file.lower().endswith(ext) for ext in image_extensions):
                image_paths.append(os.path.join(character_dir, file))
                
        if len(image_paths) == 0:
            raise ValueError(f"No images found in {character_dir}")
            
        # Split dataset
        split_idx = int(len(image_paths) * self.config.train_split)
        train_paths = image_paths[:split_idx]
        val_paths = image_paths[split_idx:]
        
        self.logger.info(f"Found {len(image_paths)} images")
        self.logger.info(f"Train: {len(train_paths)}, Val: {len(val_paths)}")
        
        # Create datasets
        train_dataset = CharacterPoseDataset(train_paths)
        val_dataset = CharacterPoseDataset(val_paths)
        
        # Create data loaders
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.config.batch_size,
            shuffle=True,
            num_workers=2
        )
        
        val_loader = DataLoader(
            val_dataset,
            batch_size=self.config.batch_size,
            shuffle=False,
            num_workers=2
        )
        
        return train_loader, val_loader
        
    def compute_deformation_loss(self, output, target_image, joints: List[JointConnection]):
        """Compute the complete deformation loss"""
        rendered_image = output['rendered_image']
        deformed_vertices = output['deformed_vertices']
        
        # Reconstruction loss
        reconstruction_loss = F.mse_loss(rendered_image, target_image)
        
        # Regularization loss (ARAP)
        regularization_loss = self.puppet_system.compute_regularization_loss(deformed_vertices)
        
        # Joint constraint loss
        joint_loss = self.puppet_system.compute_joint_loss(deformed_vertices, joints)
        
        # Total deformation loss
        total_loss = (
            self.config.reconstruction_weight * reconstruction_loss +
            self.config.regularization_weight * regularization_loss +
            self.config.joint_weight * joint_loss
        )
        
        return {
            'total_loss': total_loss,
            'reconstruction_loss': reconstruction_loss,
            'regularization_loss': regularization_loss,
            'joint_loss': joint_loss
        }
        
    def compute_appearance_loss(self, refined_image, target_image, discriminator_output):
        """Compute appearance refinement loss"""
        # L1 loss for pixel-level similarity
        l1_loss = F.l1_loss(refined_image, target_image)
        
        # Adversarial loss (generator tries to fool discriminator)
        adversarial_loss = -torch.mean(discriminator_output)
        
        # Total generator loss
        total_loss = (
            self.config.l1_weight * l1_loss +
            self.config.adversarial_weight * adversarial_loss
        )
        
        return {
            'total_loss': total_loss,
            'l1_loss': l1_loss,
            'adversarial_loss': adversarial_loss
        }
        
    def compute_discriminator_loss(self, real_output, fake_output):
        """Compute discriminator loss (Wasserstein GAN with gradient penalty)"""
        # Basic Wasserstein loss
        loss = torch.mean(fake_output) - torch.mean(real_output)
        
        return loss
        
    def train_deformation_stage(self, train_loader, val_loader):
        """Train the deformation network"""
        self.logger.info("Starting deformation network training...")
        
        # Get joint connections from puppet mesh
        joints = self.puppet_mesh.joints
        
        for epoch in range(self.config.num_epochs_deformation):
            self.puppet_system.train()
            epoch_losses = []
            
            progress_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{self.config.num_epochs_deformation}")
            
            for batch in progress_bar:
                target_images = batch['image'].to(self.config.device)
                
                # Forward pass
                output = self.puppet_system(target_images, training_stage='deformation')
                
                # Compute loss
                loss_dict = self.compute_deformation_loss(output, target_images, joints)
                
                # Backward pass
                self.optimizer_deformation.zero_grad()
                loss_dict['total_loss'].backward()
                self.optimizer_deformation.step()
                
                # Record losses
                epoch_losses.append({
                    'total_loss': loss_dict['total_loss'].item(),
                    'reconstruction_loss': loss_dict['reconstruction_loss'].item(),
                    'regularization_loss': loss_dict['regularization_loss'].item(),
                    'joint_loss': loss_dict['joint_loss'].item()
                })
                
                # Update progress bar
                progress_bar.set_postfix({
                    'Loss': f"{loss_dict['total_loss'].item():.4f}",
                    'Recon': f"{loss_dict['reconstruction_loss'].item():.4f}",
                    'Reg': f"{loss_dict['regularization_loss'].item():.4f}"
                })
                
            # Average epoch losses
            avg_losses = {}
            for key in epoch_losses[0].keys():
                avg_losses[key] = np.mean([loss[key] for loss in epoch_losses])
                
            # Log epoch results
            self.logger.info(f"Epoch {epoch+1} - Loss: {avg_losses['total_loss']:.4f}")
            
            # Save history
            self.train_history['deformation_loss'].append(avg_losses['total_loss'])
            self.train_history['reconstruction_loss'].append(avg_losses['reconstruction_loss'])
            self.train_history['regularization_loss'].append(avg_losses['regularization_loss'])
            self.train_history['joint_loss'].append(avg_losses['joint_loss'])
            
            # Validation
            if val_loader:
                val_loss = self.validate_deformation(val_loader, joints)
                self.logger.info(f"Validation Loss: {val_loss:.4f}")
                
            # Save checkpoint
            if (epoch + 1) % self.config.save_frequency == 0:
                self.save_checkpoint(epoch + 1, stage='deformation')
                
    def train_appearance_stage(self, train_loader, val_loader):
        """Train the appearance refinement network"""
        self.logger.info("Starting appearance refinement training...")
        
        for epoch in range(self.config.num_epochs_appearance):
            self.puppet_system.train()
            epoch_g_losses = []
            epoch_d_losses = []
            
            progress_bar = tqdm(train_loader, desc=f"Appearance Epoch {epoch+1}/{self.config.num_epochs_appearance}")
            
            for batch in progress_bar:
                target_images = batch['image'].to(self.config.device)
                
                # Get rendered images from deformation network
                with torch.no_grad():
                    deformation_output = self.puppet_system(target_images, training_stage='deformation')
                    rendered_images = deformation_output['rendered_image']
                
                # Train discriminator
                self.optimizer_discriminator.zero_grad()
                
                # Real images
                real_input = torch.cat([rendered_images, target_images], dim=1)
                real_output = self.puppet_system.appearance_discriminator(real_input)
                
                # Fake images
                refined_images = self.puppet_system.appearance_generator(rendered_images)
                fake_input = torch.cat([rendered_images, refined_images.detach()], dim=1)
                fake_output = self.puppet_system.appearance_discriminator(fake_input)
                
                # Discriminator loss
                d_loss = self.compute_discriminator_loss(real_output, fake_output)
                d_loss.backward()
                self.optimizer_discriminator.step()
                
                # Train generator
                self.optimizer_generator.zero_grad()
                
                # Generate refined images
                refined_images = self.puppet_system.appearance_generator(rendered_images)
                fake_input = torch.cat([rendered_images, refined_images], dim=1)
                fake_output = self.puppet_system.appearance_discriminator(fake_input)
                
                # Generator loss
                g_loss_dict = self.compute_appearance_loss(refined_images, target_images, fake_output)
                g_loss_dict['total_loss'].backward()
                self.optimizer_generator.step()
                
                # Record losses
                epoch_g_losses.append(g_loss_dict['total_loss'].item())
                epoch_d_losses.append(d_loss.item())
                
                # Update progress bar
                progress_bar.set_postfix({
                    'G_Loss': f"{g_loss_dict['total_loss'].item():.4f}",
                    'D_Loss': f"{d_loss.item():.4f}"
                })
                
            # Average epoch losses
            avg_g_loss = np.mean(epoch_g_losses)
            avg_d_loss = np.mean(epoch_d_losses)
            
            # Log epoch results
            self.logger.info(f"Appearance Epoch {epoch+1} - G_Loss: {avg_g_loss:.4f}, D_Loss: {avg_d_loss:.4f}")
            
            # Save history
            self.train_history['appearance_loss'].append(avg_g_loss)
            self.train_history['discriminator_loss'].append(avg_d_loss)
            
            # Save checkpoint
            if (epoch + 1) % self.config.save_frequency == 0:
                self.save_checkpoint(epoch + 1, stage='appearance')
                
    def validate_deformation(self, val_loader, joints: List[JointConnection]) -> float:
        """Validate the deformation network"""
        self.puppet_system.eval()
        total_loss = 0.0
        num_batches = 0
        
        with torch.no_grad():
            for batch in val_loader:
                target_images = batch['image'].to(self.config.device)
                
                output = self.puppet_system(target_images, training_stage='deformation')
                loss_dict = self.compute_deformation_loss(output, target_images, joints)
                
                total_loss += loss_dict['total_loss'].item()
                num_batches += 1
                
        return total_loss / num_batches
        
    def save_checkpoint(self, epoch: int, stage: str):
        """Save model checkpoint"""
        checkpoint = {
            'epoch': epoch,
            'stage': stage,
            'puppet_system_state_dict': self.puppet_system.state_dict(),
            'optimizer_deformation_state_dict': self.optimizer_deformation.state_dict(),
            'optimizer_generator_state_dict': self.optimizer_generator.state_dict(),
            'optimizer_discriminator_state_dict': self.optimizer_discriminator.state_dict(),
            'train_history': self.train_history,
            'config': self.config
        }
        
        checkpoint_path = os.path.join(
            self.config.checkpoint_dir,
            f"{self.config.character_name}_{stage}_epoch_{epoch}.pt"
        )
        
        torch.save(checkpoint, checkpoint_path)
        self.logger.info(f"Checkpoint saved: {checkpoint_path}")
        
    def load_checkpoint(self, checkpoint_path: str):
        """Load model checkpoint"""
        checkpoint = torch.load(checkpoint_path, map_location=self.config.device)
        
        self.puppet_system.load_state_dict(checkpoint['puppet_system_state_dict'])
        self.optimizer_deformation.load_state_dict(checkpoint['optimizer_deformation_state_dict'])
        self.optimizer_generator.load_state_dict(checkpoint['optimizer_generator_state_dict'])
        self.optimizer_discriminator.load_state_dict(checkpoint['optimizer_discriminator_state_dict'])
        self.train_history = checkpoint['train_history']
        
        self.logger.info(f"Checkpoint loaded: {checkpoint_path}")
        return checkpoint['epoch'], checkpoint['stage']
        
    def plot_training_history(self):
        """Plot training loss curves"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Deformation losses
        if self.train_history['deformation_loss']:
            axes[0, 0].plot(self.train_history['deformation_loss'], label='Total Deformation Loss')
            axes[0, 0].set_title('Deformation Loss')
            axes[0, 0].set_xlabel('Epoch')
            axes[0, 0].set_ylabel('Loss')
            axes[0, 0].legend()
            
        # Component losses
        if self.train_history['reconstruction_loss']:
            axes[0, 1].plot(self.train_history['reconstruction_loss'], label='Reconstruction')
            axes[0, 1].plot(self.train_history['regularization_loss'], label='Regularization')
            axes[0, 1].plot(self.train_history['joint_loss'], label='Joint')
            axes[0, 1].set_title('Component Losses')
            axes[0, 1].set_xlabel('Epoch')
            axes[0, 1].set_ylabel('Loss')
            axes[0, 1].legend()
            
        # Appearance losses
        if self.train_history['appearance_loss']:
            axes[1, 0].plot(self.train_history['appearance_loss'], label='Generator Loss')
            axes[1, 0].plot(self.train_history['discriminator_loss'], label='Discriminator Loss')
            axes[1, 0].set_title('Appearance Losses')
            axes[1, 0].set_xlabel('Epoch')
            axes[1, 0].set_ylabel('Loss')
            axes[1, 0].legend()
            
        # Overall progress
        total_epochs = len(self.train_history['deformation_loss']) + len(self.train_history['appearance_loss'])
        if total_epochs > 0:
            combined_loss = (self.train_history['deformation_loss'] + 
                           self.train_history['appearance_loss'])
            axes[1, 1].plot(combined_loss, label='Combined Training Loss')
            axes[1, 1].set_title('Overall Training Progress')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('Loss')
            axes[1, 1].legend()
            
        plt.tight_layout()
        plt.savefig(os.path.join(self.config.checkpoint_dir, 'training_history.png'))
        plt.show()
        
    def train(self):
        """Run the complete training pipeline"""
        # Load dataset
        train_loader, val_loader = self.load_dataset()
        
        # Train deformation network
        self.train_deformation_stage(train_loader, val_loader)
        
        # Train appearance refinement
        self.train_appearance_stage(train_loader, val_loader)
        
        # Plot training history
        self.plot_training_history()
        
        self.logger.info("Training completed!")


def create_training_config(character_name: str, dataset_path: str) -> TrainingConfig:
    """Create a training configuration for a character"""
    return TrainingConfig(
        dataset_path=dataset_path,
        character_name=character_name,
        checkpoint_dir=f"checkpoints/neural_puppet/{character_name}"
    )


if __name__ == "__main__":
    # Example usage
    
    # Create a simple test puppet mesh
    from neural_puppet_core import MeshLayer
    
    test_mesh = LayeredMesh()
    
    # Add body layer
    body_vertices = np.array([
        [-0.3, -0.5], [0.3, -0.5], [0.3, 0.5], [-0.3, 0.5]
    ], dtype=np.float32)
    body_faces = np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int32)
    body_uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=np.float32)
    
    body_layer = MeshLayer(
        name="body",
        vertices=body_vertices,
        faces=body_faces,
        texture_coords=body_uv,
        z_order=0
    )
    test_mesh.add_layer(body_layer)
    
    # Add head layer
    head_vertices = np.array([
        [-0.2, 0.3], [0.2, 0.3], [0.2, 0.7], [-0.2, 0.7]
    ], dtype=np.float32)
    head_faces = np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int32)
    head_uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=np.float32)
    
    head_layer = MeshLayer(
        name="head",
        vertices=head_vertices,
        faces=head_faces,
        texture_coords=head_uv,
        z_order=1
    )
    test_mesh.add_layer(head_layer)
    
    # Add joint connection
    neck_joint = JointConnection(layer1_vertex=2, layer2_vertex=4, weight=1.0)
    test_mesh.add_joint(neck_joint)
    
    # Create training configuration
    config = TrainingConfig(
        dataset_path="data/characters",
        character_name="test_character",
        num_epochs_deformation=10,
        num_epochs_appearance=5,
        batch_size=2
    )
    
    print("Neural Puppet Training System initialized!")
    print(f"Device: {config.device}")
    print(f"Puppet mesh layers: {len(test_mesh.layers)}")
    print(f"Total vertices: {len(test_mesh.get_combined_mesh()[0])}")