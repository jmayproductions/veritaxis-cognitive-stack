"""
Neural Puppet: Generative Layered Cartoon Characters
Implementation based on the research paper by Poursaeed et al.

This module implements the core Neural Puppet system for generating character
animations from minimal examples using layered 2.5D deformable templates.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import List, Tuple, Dict, Optional
import cv2
from dataclasses import dataclass
import matplotlib.pyplot as plt
from scipy.spatial import Delaunay


@dataclass
class PuppetConfig:
    """Configuration for Neural Puppet system"""
    image_size: Tuple[int, int] = (256, 256)
    mesh_subdivision_levels: int = 2
    regularization_weight: float = 2500.0
    joint_weight: float = 10000.0
    learning_rate: float = 0.0001
    batch_size: int = 4
    epochs: int = 100
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'


@dataclass
class JointConnection:
    """Represents a joint connection between mesh layers"""
    layer1_vertex: int
    layer2_vertex: int
    weight: float = 1.0


@dataclass
class MeshLayer:
    """Represents a single layer of the puppet mesh"""
    name: str
    vertices: np.ndarray  # Nx2 array of vertex coordinates
    faces: np.ndarray     # Mx3 array of triangle indices
    texture_coords: np.ndarray  # Nx2 UV coordinates
    z_order: int          # Depth ordering for rendering


class LayeredMesh:
    """Represents the complete layered puppet mesh"""
    
    def __init__(self):
        self.layers: List[MeshLayer] = []
        self.joints: List[JointConnection] = []
        self.texture_image: Optional[np.ndarray] = None
        self.rest_pose_vertices: Optional[np.ndarray] = None
        
    def add_layer(self, layer: MeshLayer):
        """Add a new mesh layer to the puppet"""
        self.layers.append(layer)
        
    def add_joint(self, joint: JointConnection):
        """Add a joint connection between layers"""
        self.joints.append(joint)
        
    def get_combined_mesh(self) -> Tuple[np.ndarray, np.ndarray]:
        """Combine all layers into a single mesh"""
        all_vertices = []
        all_faces = []
        vertex_offset = 0
        
        for layer in sorted(self.layers, key=lambda x: x.z_order):
            all_vertices.append(layer.vertices)
            # Offset face indices for this layer
            layer_faces = layer.faces + vertex_offset
            all_faces.append(layer_faces)
            vertex_offset += len(layer.vertices)
            
        combined_vertices = np.vstack(all_vertices)
        combined_faces = np.vstack(all_faces)
        
        return combined_vertices, combined_faces


class ResidualBlock(nn.Module):
    """Residual block for the neural networks"""
    
    def __init__(self, channels: int):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, 3, padding=1)
        self.conv2 = nn.Conv2d(channels, channels, 3, padding=1)
        self.norm1 = nn.BatchNorm2d(channels)
        self.norm2 = nn.BatchNorm2d(channels)
        
    def forward(self, x):
        residual = x
        x = F.relu(self.norm1(self.conv1(x)))
        x = self.norm2(self.conv2(x))
        return F.relu(x + residual)


class DeformationEncoder(nn.Module):
    """Encoder network for the deformation model"""
    
    def __init__(self, input_channels: int = 3, latent_dim: int = 512):
        super().__init__()
        
        # Encoder layers
        self.conv1 = nn.Conv2d(input_channels, 64, 7, stride=2, padding=3)
        self.norm1 = nn.BatchNorm2d(64)
        
        self.conv2 = nn.Conv2d(64, 128, 3, stride=2, padding=1)
        self.norm2 = nn.BatchNorm2d(128)
        
        self.conv3 = nn.Conv2d(128, 256, 3, stride=2, padding=1)
        self.norm3 = nn.BatchNorm2d(256)
        
        self.conv4 = nn.Conv2d(256, 512, 3, stride=2, padding=1)
        self.norm4 = nn.BatchNorm2d(512)
        
        # Residual blocks
        self.res_blocks = nn.ModuleList([
            ResidualBlock(512) for _ in range(6)
        ])
        
        # Global average pooling and final projection
        self.global_pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(512, latent_dim)
        
    def forward(self, x):
        # Encoder path
        x = F.relu(self.norm1(self.conv1(x)))
        x = F.relu(self.norm2(self.conv2(x)))
        x = F.relu(self.norm3(self.conv3(x)))
        x = F.relu(self.norm4(self.conv4(x)))
        
        # Residual blocks
        for res_block in self.res_blocks:
            x = res_block(x)
            
        # Global pooling and projection
        x = self.global_pool(x)
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        
        return x


class DeformationDecoder(nn.Module):
    """Decoder network that outputs vertex displacements"""
    
    def __init__(self, latent_dim: int = 512, num_vertices: int = 100):
        super().__init__()
        
        self.num_vertices = num_vertices
        
        # Fully connected layers
        self.fc1 = nn.Linear(latent_dim, 1024)
        self.fc2 = nn.Linear(1024, 1024)
        self.fc3 = nn.Linear(1024, 512)
        self.fc4 = nn.Linear(512, num_vertices * 2)  # 2D vertex displacements
        
        self.dropout = nn.Dropout(0.3)
        
    def forward(self, z):
        x = F.relu(self.fc1(z))
        x = self.dropout(x)
        x = F.relu(self.fc2(x))
        x = self.dropout(x)
        x = F.relu(self.fc3(x))
        x = self.fc4(x)
        
        # Reshape to vertex displacements
        vertex_displacements = x.view(-1, self.num_vertices, 2)
        
        return vertex_displacements


class DeformationNetwork(nn.Module):
    """Complete deformation network (encoder + decoder)"""
    
    def __init__(self, num_vertices: int, latent_dim: int = 512):
        super().__init__()
        
        self.encoder = DeformationEncoder(latent_dim=latent_dim)
        self.decoder = DeformationDecoder(latent_dim=latent_dim, num_vertices=num_vertices)
        
    def forward(self, image):
        latent = self.encoder(image)
        vertex_displacements = self.decoder(latent)
        return vertex_displacements, latent


class DifferentiableRenderer(nn.Module):
    """Simplified differentiable renderer for mesh rendering"""
    
    def __init__(self, image_size: Tuple[int, int] = (256, 256)):
        super().__init__()
        self.image_size = image_size
        
    def forward(self, vertices, faces, texture_image):
        """
        Render mesh with texture
        
        Args:
            vertices: [B, N, 2] vertex coordinates
            faces: [M, 3] face indices
            texture_image: [H, W, 3] texture image
            
        Returns:
            rendered_image: [B, 3, H, W] rendered images
        """
        batch_size = vertices.size(0)
        device = vertices.device
        
        # Initialize output images
        rendered_images = torch.zeros(
            batch_size, 3, self.image_size[0], self.image_size[1],
            device=device
        )
        
        # Simple rasterization (placeholder for now)
        # In practice, this would use a proper differentiable renderer
        # like Neural Mesh Renderer or SoftRas
        for b in range(batch_size):
            batch_vertices = vertices[b].detach().cpu().numpy()
            
            # Create a simple filled polygon rendering
            image = np.zeros((self.image_size[0], self.image_size[1], 3), dtype=np.uint8)
            
            # Convert normalized coordinates to pixel coordinates
            pixel_vertices = (batch_vertices + 1) * 0.5  # [-1, 1] to [0, 1]
            pixel_vertices[:, 0] *= self.image_size[1]  # width
            pixel_vertices[:, 1] *= self.image_size[0]  # height
            pixel_vertices = pixel_vertices.astype(np.int32)
            
            # Render each triangle
            for face in faces:
                pts = pixel_vertices[face].reshape((-1, 1, 2))
                cv2.fillPoly(image, [pts], (128, 128, 128))
                
            # Convert to tensor
            image_tensor = torch.from_numpy(image).permute(2, 0, 1).float() / 255.0
            rendered_images[b] = image_tensor.to(device)
            
        return rendered_images


class AppearanceRefinementGenerator(nn.Module):
    """Generator network for appearance refinement (pix2pix-style)"""
    
    def __init__(self, input_channels: int = 3, output_channels: int = 3):
        super().__init__()
        
        # Encoder
        self.enc1 = nn.Conv2d(input_channels, 64, 4, stride=2, padding=1)
        self.enc2 = nn.Conv2d(64, 128, 4, stride=2, padding=1)
        self.enc3 = nn.Conv2d(128, 256, 4, stride=2, padding=1)
        self.enc4 = nn.Conv2d(256, 512, 4, stride=2, padding=1)
        self.enc5 = nn.Conv2d(512, 512, 4, stride=2, padding=1)
        
        # Decoder
        self.dec5 = nn.ConvTranspose2d(512, 512, 4, stride=2, padding=1)
        self.dec4 = nn.ConvTranspose2d(1024, 256, 4, stride=2, padding=1)
        self.dec3 = nn.ConvTranspose2d(512, 128, 4, stride=2, padding=1)
        self.dec2 = nn.ConvTranspose2d(256, 64, 4, stride=2, padding=1)
        self.dec1 = nn.ConvTranspose2d(128, output_channels, 4, stride=2, padding=1)
        
        # Normalization layers
        self.norm_enc2 = nn.BatchNorm2d(128)
        self.norm_enc3 = nn.BatchNorm2d(256)
        self.norm_enc4 = nn.BatchNorm2d(512)
        self.norm_enc5 = nn.BatchNorm2d(512)
        
        self.norm_dec5 = nn.BatchNorm2d(512)
        self.norm_dec4 = nn.BatchNorm2d(256)
        self.norm_dec3 = nn.BatchNorm2d(128)
        self.norm_dec2 = nn.BatchNorm2d(64)
        
    def forward(self, x):
        # Encoder with skip connections
        e1 = F.leaky_relu(self.enc1(x), 0.2)
        e2 = F.leaky_relu(self.norm_enc2(self.enc2(e1)), 0.2)
        e3 = F.leaky_relu(self.norm_enc3(self.enc3(e2)), 0.2)
        e4 = F.leaky_relu(self.norm_enc4(self.enc4(e3)), 0.2)
        e5 = F.leaky_relu(self.norm_enc5(self.enc5(e4)), 0.2)
        
        # Decoder with skip connections
        d5 = F.relu(self.norm_dec5(self.dec5(e5)))
        d5 = torch.cat([d5, e4], dim=1)  # Skip connection
        
        d4 = F.relu(self.norm_dec4(self.dec4(d5)))
        d4 = torch.cat([d4, e3], dim=1)  # Skip connection
        
        d3 = F.relu(self.norm_dec3(self.dec3(d4)))
        d3 = torch.cat([d3, e2], dim=1)  # Skip connection
        
        d2 = F.relu(self.norm_dec2(self.dec2(d3)))
        d2 = torch.cat([d2, e1], dim=1)  # Skip connection
        
        d1 = torch.tanh(self.dec1(d2))
        
        return d1


class AppearanceRefinementDiscriminator(nn.Module):
    """Discriminator network for appearance refinement"""
    
    def __init__(self, input_channels: int = 6):  # 3 for input + 3 for output
        super().__init__()
        
        self.conv1 = nn.Conv2d(input_channels, 64, 4, stride=2, padding=1)
        self.conv2 = nn.Conv2d(64, 128, 4, stride=2, padding=1)
        self.conv3 = nn.Conv2d(128, 256, 4, stride=2, padding=1)
        self.conv4 = nn.Conv2d(256, 512, 4, stride=2, padding=1)
        self.conv5 = nn.Conv2d(512, 1, 4, stride=1, padding=1)
        
        self.norm2 = nn.BatchNorm2d(128)
        self.norm3 = nn.BatchNorm2d(256)
        self.norm4 = nn.BatchNorm2d(512)
        
    def forward(self, x):
        x = F.leaky_relu(self.conv1(x), 0.2)
        x = F.leaky_relu(self.norm2(self.conv2(x)), 0.2)
        x = F.leaky_relu(self.norm3(self.conv3(x)), 0.2)
        x = F.leaky_relu(self.norm4(self.conv4(x)), 0.2)
        x = self.conv5(x)
        
        return x


class NeuralPuppetSystem(nn.Module):
    """Complete Neural Puppet system"""
    
    def __init__(self, config: PuppetConfig, num_vertices: int):
        super().__init__()
        
        self.config = config
        self.num_vertices = num_vertices
        
        # Core networks
        self.deformation_net = DeformationNetwork(num_vertices)
        self.renderer = DifferentiableRenderer(config.image_size)
        self.appearance_generator = AppearanceRefinementGenerator()
        self.appearance_discriminator = AppearanceRefinementDiscriminator()
        
        # Mesh data
        self.register_buffer('rest_vertices', torch.zeros(num_vertices, 2))
        self.register_buffer('faces', torch.zeros(1, 3, dtype=torch.long))  # Placeholder
        
    def set_puppet_mesh(self, mesh: LayeredMesh):
        """Set the puppet mesh data"""
        vertices, faces = mesh.get_combined_mesh()
        
        self.rest_vertices = torch.from_numpy(vertices).float()
        self.faces = torch.from_numpy(faces).long()
        
        # Update texture if available
        if mesh.texture_image is not None:
            self.texture_image = torch.from_numpy(mesh.texture_image).float()
        
    def forward(self, target_image, training_stage='deformation'):
        """
        Forward pass through the Neural Puppet system
        
        Args:
            target_image: [B, 3, H, W] target character pose image
            training_stage: 'deformation' or 'appearance'
            
        Returns:
            dict with rendered image, vertex displacements, latent code
        """
        batch_size = target_image.size(0)
        device = target_image.device
        
        # Get vertex displacements from deformation network
        vertex_displacements, latent = self.deformation_net(target_image)
        
        # Apply displacements to rest pose
        rest_vertices_batch = self.rest_vertices.unsqueeze(0).repeat(batch_size, 1, 1)
        deformed_vertices = rest_vertices_batch + vertex_displacements
        
        # Render deformed mesh
        # Note: Using placeholder texture for now
        texture_placeholder = torch.ones(256, 256, 3, device=device)
        rendered_image = self.renderer(deformed_vertices, self.faces, texture_placeholder)
        
        result = {
            'rendered_image': rendered_image,
            'vertex_displacements': vertex_displacements,
            'deformed_vertices': deformed_vertices,
            'latent': latent
        }
        
        # Apply appearance refinement if requested
        if training_stage == 'appearance':
            refined_image = self.appearance_generator(rendered_image)
            result['refined_image'] = refined_image
            
        return result
        
    def compute_regularization_loss(self, vertices):
        """Compute ARAP (As-Rigid-As-Possible) regularization loss"""
        # Simplified ARAP loss implementation
        # In practice, this would compute proper per-triangle rigidity constraints
        
        batch_size = vertices.size(0)
        loss = torch.tensor(0.0, device=vertices.device)
        
        # For each triangle, penalize deformation from rigidity
        for face in self.faces:
            v1, v2, v3 = face
            
            # Get triangle vertices for all batches
            tri_vertices = vertices[:, [v1, v2, v3]]  # [B, 3, 2]
            
            # Compute edge vectors
            edge1 = tri_vertices[:, 1] - tri_vertices[:, 0]  # [B, 2]
            edge2 = tri_vertices[:, 2] - tri_vertices[:, 0]  # [B, 2]
            
            # Simple rigidity penalty (could be improved)
            edge1_len = torch.norm(edge1, dim=1)
            edge2_len = torch.norm(edge2, dim=1)
            
            # Penalize large deformations
            loss += torch.mean((edge1_len - 1.0) ** 2)
            loss += torch.mean((edge2_len - 1.0) ** 2)
            
        return loss / len(self.faces)
        
    def compute_joint_loss(self, vertices, joints: List[JointConnection]):
        """Compute joint constraint loss"""
        loss = torch.tensor(0.0, device=vertices.device)
        
        for joint in joints:
            v1_pos = vertices[:, joint.layer1_vertex]  # [B, 2]
            v2_pos = vertices[:, joint.layer2_vertex]  # [B, 2]
            
            joint_distance = torch.norm(v1_pos - v2_pos, dim=1)
            loss += torch.mean(joint_distance ** 2) * joint.weight
            
        return loss / max(1, len(joints))


def create_puppet_template_from_segmentation(
    reference_image: np.ndarray,
    segmentation_masks: Dict[str, np.ndarray],
    z_order: Dict[str, int]
) -> LayeredMesh:
    """
    Create a layered puppet template from segmentation masks
    
    Args:
        reference_image: Reference character image
        segmentation_masks: Dict mapping layer names to binary masks
        z_order: Dict mapping layer names to depth order
        
    Returns:
        LayeredMesh object representing the puppet
    """
    mesh = LayeredMesh()
    mesh.texture_image = reference_image
    
    for layer_name, mask in segmentation_masks.items():
        # Extract contour from mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) == 0:
            continue
            
        # Get the largest contour
        contour = max(contours, key=cv2.contourArea)
        
        # Simplify contour
        epsilon = 0.02 * cv2.arcLength(contour, True)
        simplified_contour = cv2.approxPolyDP(contour, epsilon, True)
        
        # Convert to vertices
        vertices = simplified_contour.reshape(-1, 2).astype(np.float32)
        
        # Normalize to [-1, 1] range
        h, w = mask.shape
        vertices[:, 0] = (vertices[:, 0] / w) * 2 - 1  # x coordinates
        vertices[:, 1] = (vertices[:, 1] / h) * 2 - 1  # y coordinates
        
        # Triangulate the contour
        if len(vertices) >= 3:
            try:
                tri = Delaunay(vertices)
                faces = tri.simplices
                
                # Create UV coordinates (simple mapping)
                uv_coords = (vertices + 1) * 0.5  # Map to [0, 1]
                
                layer = MeshLayer(
                    name=layer_name,
                    vertices=vertices,
                    faces=faces,
                    texture_coords=uv_coords,
                    z_order=z_order.get(layer_name, 0)
                )
                
                mesh.add_layer(layer)
                
            except Exception as e:
                print(f"Failed to triangulate layer {layer_name}: {e}")
                
    return mesh


if __name__ == "__main__":
    # Test the Neural Puppet system
    config = PuppetConfig()
    
    # Create a simple test mesh
    test_mesh = LayeredMesh()
    
    # Add a simple rectangular layer
    vertices = np.array([[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]], dtype=np.float32)
    faces = np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int32)
    uv_coords = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=np.float32)
    
    layer = MeshLayer(
        name="body",
        vertices=vertices,
        faces=faces,
        texture_coords=uv_coords,
        z_order=0
    )
    test_mesh.add_layer(layer)
    
    # Initialize Neural Puppet system
    puppet_system = NeuralPuppetSystem(config, num_vertices=4)
    puppet_system.set_puppet_mesh(test_mesh)
    
    # Test forward pass
    test_image = torch.randn(1, 3, 256, 256)
    
    with torch.no_grad():
        result = puppet_system(test_image, training_stage='deformation')
        print("Deformation test passed!")
        print(f"Rendered image shape: {result['rendered_image'].shape}")
        print(f"Vertex displacements shape: {result['vertex_displacements'].shape}")
        
        # Test appearance refinement
        result = puppet_system(test_image, training_stage='appearance')
        print("Appearance refinement test passed!")
        print(f"Refined image shape: {result['refined_image'].shape}")