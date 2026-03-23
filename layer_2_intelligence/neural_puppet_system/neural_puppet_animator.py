"""
Neural Puppet Animation Generator
Implementation of animation features including in-betweening, user-constrained
deformation, and correspondence estimation.

Based on the Neural Puppet research paper for character animation generation.
"""

import torch
import torch.nn.functional as F
import numpy as np
import cv2
from typing import List, Tuple, Dict, Optional, Union
from dataclasses import dataclass
import matplotlib.pyplot as plt
from scipy.optimize import minimize

from scripts.ai.neural_puppet.neural_puppet_core import NeuralPuppetSystem, LayeredMesh, JointConnection
from scripts.ai.neural_puppet.neural_puppet_trainer import TrainingConfig


@dataclass
class AnimationConfig:
    """Configuration for animation generation"""
    interpolation_steps: int = 10
    optimization_steps: int = 50
    optimization_lr: float = 0.0003
    constraint_weight: float = 1.0
    smoothness_weight: float = 0.1
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'


@dataclass
class ControlPoint:
    """Represents a user control point for deformation"""
    x: float  # Normalized x coordinate [-1, 1]
    y: float  # Normalized y coordinate [-1, 1]
    target_x: float  # Target x coordinate
    target_y: float  # Target y coordinate
    weight: float = 1.0  # Constraint weight


class NeuralPuppetAnimator:
    """Neural Puppet animation generation system"""
    
    def __init__(self, puppet_system: NeuralPuppetSystem, config: AnimationConfig):
        self.puppet_system = puppet_system
        self.config = config
        self.puppet_system.eval()  # Set to evaluation mode
        
    def interpolate_poses(self, image1: torch.Tensor, image2: torch.Tensor, 
                         num_steps: int = None) -> List[torch.Tensor]:
        """
        Generate in-between frames between two character poses
        
        Args:
            image1: Starting pose image [1, 3, H, W]
            image2: Ending pose image [1, 3, H, W]
            num_steps: Number of interpolation steps
            
        Returns:
            List of interpolated images
        """
        if num_steps is None:
            num_steps = self.config.interpolation_steps
            
        device = self.config.device
        image1 = image1.to(device)
        image2 = image2.to(device)
        
        with torch.no_grad():
            # Encode both images to latent space
            output1 = self.puppet_system(image1, training_stage='deformation')
            output2 = self.puppet_system(image2, training_stage='deformation')
            
            latent1 = output1['latent']
            latent2 = output2['latent']
            
            # Linear interpolation in latent space
            interpolated_images = []
            
            for i in range(num_steps + 2):  # Include start and end
                alpha = i / (num_steps + 1)
                
                # Interpolate latent codes
                interpolated_latent = (1 - alpha) * latent1 + alpha * latent2
                
                # Decode to vertex displacements
                vertex_displacements = self.puppet_system.deformation_net.decoder(interpolated_latent)
                
                # Apply displacements to get deformed vertices
                batch_size = 1
                rest_vertices_batch = self.puppet_system.rest_vertices.unsqueeze(0).repeat(batch_size, 1, 1)
                deformed_vertices = rest_vertices_batch + vertex_displacements
                
                # Render the deformed mesh
                texture_placeholder = torch.ones(256, 256, 3, device=device)
                rendered_image = self.puppet_system.renderer(
                    deformed_vertices, self.puppet_system.faces, texture_placeholder
                )
                
                # Apply appearance refinement
                refined_image = self.puppet_system.appearance_generator(rendered_image)
                
                interpolated_images.append(refined_image)
                
        return interpolated_images
        
    def user_constrained_deformation(self, input_image: torch.Tensor, 
                                   control_points: List[ControlPoint]) -> torch.Tensor:
        """
        Generate character deformation based on user control points
        
        Args:
            input_image: Input character pose [1, 3, H, W]
            control_points: List of user-specified control points
            
        Returns:
            Deformed character image
        """
        device = self.config.device
        input_image = input_image.to(device)
        
        # Get initial latent encoding
        with torch.no_grad():
            initial_output = self.puppet_system(input_image, training_stage='deformation')
            initial_latent = initial_output['latent'].clone().detach()
            
        # Setup optimization
        latent_var = initial_latent.clone().requires_grad_(True)
        optimizer = torch.optim.Adam([latent_var], lr=self.config.optimization_lr)
        
        for step in range(self.config.optimization_steps):
            optimizer.zero_grad()
            
            # Decode latent to get vertex positions
            vertex_displacements = self.puppet_system.deformation_net.decoder(latent_var)
            rest_vertices_batch = self.puppet_system.rest_vertices.unsqueeze(0)
            deformed_vertices = rest_vertices_batch + vertex_displacements
            
            # Compute constraint loss
            constraint_loss = self.compute_control_point_loss(deformed_vertices, control_points)
            
            # Compute regularization losses
            reg_loss = self.puppet_system.compute_regularization_loss(deformed_vertices)
            joint_loss = self.puppet_system.compute_joint_loss(deformed_vertices, self.puppet_system.puppet_mesh.joints)
            
            # Smoothness loss (keep latent close to original)
            smoothness_loss = F.mse_loss(latent_var, initial_latent)
            
            # Total loss
            total_loss = (
                self.config.constraint_weight * constraint_loss +
                0.1 * reg_loss +
                0.1 * joint_loss +
                self.config.smoothness_weight * smoothness_loss
            )
            
            total_loss.backward()
            optimizer.step()
            
        # Generate final result
        with torch.no_grad():
            vertex_displacements = self.puppet_system.deformation_net.decoder(latent_var)
            rest_vertices_batch = self.puppet_system.rest_vertices.unsqueeze(0)
            deformed_vertices = rest_vertices_batch + vertex_displacements
            
            # Render deformed mesh
            texture_placeholder = torch.ones(256, 256, 3, device=device)
            rendered_image = self.puppet_system.renderer(
                deformed_vertices, self.puppet_system.faces, texture_placeholder
            )
            
            # Apply appearance refinement
            refined_image = self.puppet_system.appearance_generator(rendered_image)
            
        return refined_image
        
    def compute_control_point_loss(self, vertices: torch.Tensor, 
                                 control_points: List[ControlPoint]) -> torch.Tensor:
        """
        Compute loss for user control point constraints
        
        Args:
            vertices: Current vertex positions [1, N, 2]
            control_points: List of control point constraints
            
        Returns:
            Constraint loss
        """
        if not control_points:
            return torch.tensor(0.0, device=vertices.device)
            
        total_loss = torch.tensor(0.0, device=vertices.device)
        
        for cp in control_points:
            # Find closest vertex to control point
            cp_pos = torch.tensor([cp.x, cp.y], device=vertices.device)
            target_pos = torch.tensor([cp.target_x, cp.target_y], device=vertices.device)
            
            # Compute distances to all vertices
            distances = torch.norm(vertices[0] - cp_pos.unsqueeze(0), dim=1)
            closest_vertex_idx = torch.argmin(distances)
            
            # Get position of closest vertex
            closest_vertex_pos = vertices[0, closest_vertex_idx]
            
            # Constraint loss (distance to target)
            constraint_loss = torch.norm(closest_vertex_pos - target_pos) ** 2
            total_loss += cp.weight * constraint_loss
            
        return total_loss / len(control_points)
        
    def estimate_correspondences(self, image1: torch.Tensor, image2: torch.Tensor) -> np.ndarray:
        """
        Estimate correspondences between two character poses
        
        Args:
            image1: First character pose [1, 3, H, W]
            image2: Second character pose [1, 3, H, W]
            
        Returns:
            Correspondence matrix [N, 4] where each row is [x1, y1, x2, y2]
        """
        device = self.config.device
        image1 = image1.to(device)
        image2 = image2.to(device)
        
        with torch.no_grad():
            # Get vertex positions for both poses
            output1 = self.puppet_system(image1, training_stage='deformation')
            output2 = self.puppet_system(image2, training_stage='deformation')
            
            vertices1 = output1['deformed_vertices'][0].cpu().numpy()  # [N, 2]
            vertices2 = output2['deformed_vertices'][0].cpu().numpy()  # [N, 2]
            
            # Create correspondence matrix
            correspondences = np.hstack([vertices1, vertices2])  # [N, 4]
            
        return correspondences
        
    def generate_animation_sequence(self, keyframes: List[torch.Tensor], 
                                  frames_per_transition: int = 10) -> List[torch.Tensor]:
        """
        Generate a complete animation sequence from keyframes
        
        Args:
            keyframes: List of keyframe images
            frames_per_transition: Number of interpolated frames between keyframes
            
        Returns:
            Complete animation sequence
        """
        if len(keyframes) < 2:
            raise ValueError("Need at least 2 keyframes for animation")
            
        animation_frames = []
        
        for i in range(len(keyframes) - 1):
            start_frame = keyframes[i]
            end_frame = keyframes[i + 1]
            
            # Generate interpolated frames
            interpolated = self.interpolate_poses(
                start_frame, end_frame, frames_per_transition
            )
            
            # Add frames (skip duplicate start frame for subsequent transitions)
            if i == 0:
                animation_frames.extend(interpolated)
            else:
                animation_frames.extend(interpolated[1:])  # Skip first frame (duplicate)
                
        return animation_frames
        
    def create_looping_animation(self, image: torch.Tensor, 
                               num_deformation_steps: int = 20) -> List[torch.Tensor]:
        """
        Create a looping animation by applying cyclic deformations
        
        Args:
            image: Base character pose
            num_deformation_steps: Number of steps in the loop
            
        Returns:
            Looping animation frames
        """
        device = self.config.device
        image = image.to(device)
        
        # Get base latent encoding
        with torch.no_grad():
            base_output = self.puppet_system(image, training_stage='deformation')
            base_latent = base_output['latent']
            
        animation_frames = []
        
        for step in range(num_deformation_steps):
            # Create cyclic variation
            phase = 2 * np.pi * step / num_deformation_steps
            
            # Add sinusoidal variation to latent code
            variation = 0.1 * torch.sin(torch.tensor(phase, device=device))
            modified_latent = base_latent + variation
            
            with torch.no_grad():
                # Decode to vertex displacements
                vertex_displacements = self.puppet_system.deformation_net.decoder(modified_latent)
                rest_vertices_batch = self.puppet_system.rest_vertices.unsqueeze(0)
                deformed_vertices = rest_vertices_batch + vertex_displacements
                
                # Render and refine
                texture_placeholder = torch.ones(256, 256, 3, device=device)
                rendered_image = self.puppet_system.renderer(
                    deformed_vertices, self.puppet_system.faces, texture_placeholder
                )
                refined_image = self.puppet_system.appearance_generator(rendered_image)
                
                animation_frames.append(refined_image)
                
        return animation_frames
        
    def visualize_correspondences(self, image1: torch.Tensor, image2: torch.Tensor, 
                                correspondences: np.ndarray, max_points: int = 20) -> np.ndarray:
        """
        Visualize correspondences between two images
        
        Args:
            image1: First image
            image2: Second image 
            correspondences: Correspondence matrix [N, 4]
            max_points: Maximum number of correspondences to show
            
        Returns:
            Visualization image
        """
        # Convert images to numpy
        img1_np = (image1[0].permute(1, 2, 0).cpu().numpy() + 1) * 127.5
        img2_np = (image2[0].permute(1, 2, 0).cpu().numpy() + 1) * 127.5
        img1_np = img1_np.astype(np.uint8)
        img2_np = img2_np.astype(np.uint8)
        
        h, w = img1_np.shape[:2]
        
        # Create side-by-side visualization
        vis_img = np.zeros((h, w * 2, 3), dtype=np.uint8)
        vis_img[:, :w] = img1_np
        vis_img[:, w:] = img2_np
        
        # Sample correspondences to visualize
        if len(correspondences) > max_points:
            indices = np.random.choice(len(correspondences), max_points, replace=False)
            correspondences = correspondences[indices]
            
        # Draw correspondences
        for i, (x1, y1, x2, y2) in enumerate(correspondences):
            # Convert normalized coordinates to pixel coordinates
            px1 = int((x1 + 1) * w / 2)
            py1 = int((y1 + 1) * h / 2)
            px2 = int((x2 + 1) * w / 2) + w  # Offset for second image
            py2 = int((y2 + 1) * h / 2)
            
            # Random color for this correspondence
            color = tuple(np.random.randint(0, 255, 3).tolist())
            
            # Draw points and line
            cv2.circle(vis_img, (px1, py1), 3, color, -1)
            cv2.circle(vis_img, (px2, py2), 3, color, -1)
            cv2.line(vis_img, (px1, py1), (px2, py2), color, 1)
            
        return vis_img
        
    def save_animation_gif(self, frames: List[torch.Tensor], output_path: str, fps: int = 10):
        """
        Save animation frames as a GIF
        
        Args:
            frames: List of animation frames
            output_path: Output GIF file path
            fps: Frames per second
        """
        try:
            from PIL import Image
            import imageio
            
            # Convert frames to PIL images
            pil_frames = []
            for frame in frames:
                # Convert to numpy
                frame_np = (frame[0].permute(1, 2, 0).cpu().numpy() + 1) * 127.5
                frame_np = frame_np.astype(np.uint8)
                
                # Convert to PIL Image
                pil_frame = Image.fromarray(frame_np)
                pil_frames.append(pil_frame)
                
            # Save as GIF
            duration = 1000 // fps  # Duration in milliseconds
            pil_frames[0].save(
                output_path,
                save_all=True,
                append_images=pil_frames[1:],
                duration=duration,
                loop=0
            )
            
            print(f"Animation saved to: {output_path}")
            
        except ImportError:
            print("PIL and/or imageio not available. Cannot save GIF.")
        except Exception as e:
            print(f"Error saving animation: {e}")


def create_control_points_from_clicks(click_positions: List[Tuple[float, float]], 
                                    target_positions: List[Tuple[float, float]]) -> List[ControlPoint]:
    """
    Create control points from user click positions
    
    Args:
        click_positions: List of (x, y) click positions in normalized coordinates
        target_positions: List of (x, y) target positions in normalized coordinates
        
    Returns:
        List of ControlPoint objects
    """
    if len(click_positions) != len(target_positions):
        raise ValueError("Number of click positions must match target positions")
        
    control_points = []
    for (x, y), (tx, ty) in zip(click_positions, target_positions):
        cp = ControlPoint(x=x, y=y, target_x=tx, target_y=ty)
        control_points.append(cp)
        
    return control_points


if __name__ == "__main__":
    # Test the animation system
    from neural_puppet_core import PuppetConfig
    
    # Create test configuration
    config = AnimationConfig()
    puppet_config = PuppetConfig()
    
    print("Neural Puppet Animation System initialized!")
    print(f"Device: {config.device}")
    print(f"Interpolation steps: {config.interpolation_steps}")
    print(f"Optimization steps: {config.optimization_steps}")
    
    # Test control point creation
    clicks = [(0.0, 0.0), (0.5, 0.5)]
    targets = [(0.2, 0.1), (0.3, 0.7)]
    control_points = create_control_points_from_clicks(clicks, targets)
    
    print(f"Created {len(control_points)} control points")
    for i, cp in enumerate(control_points):
        print(f"  CP {i}: ({cp.x:.2f}, {cp.y:.2f}) -> ({cp.target_x:.2f}, {cp.target_y:.2f})")