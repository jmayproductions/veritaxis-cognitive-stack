"""
Neural Puppet Integration System
Complete CLI interface and pipeline orchestration for the Neural Puppet system.

This module provides the main entry point for training, inference, and animation
generation using the Neural Puppet methodology.
"""

import os
import sys
import argparse
import yaml
import torch
import numpy as np
import cv2
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
from dataclasses import dataclass

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from scripts.ai.neural_puppet.neural_puppet_core import (
    NeuralPuppetSystem, 
    PuppetConfig, 
    LayeredMesh, 
    MeshLayer, 
    JointConnection
)
from scripts.ai.neural_puppet.neural_puppet_trainer import NeuralPuppetTrainer, TrainingConfig
from scripts.ai.neural_puppet.neural_puppet_animator import NeuralPuppetAnimator, AnimationConfig, ControlPoint
from scripts.ai.neural_puppet.neural_puppet_template_creator import PuppetTemplateCreator


@dataclass
class NeuralPuppetPipelineConfig:
    """Configuration for the Neural Puppet pipeline"""
    config_path: str = "configs/neural_puppet_config.yaml"
    character_name: str = "default_character"
    data_path: str = "data/characters"
    checkpoint_dir: str = "checkpoints/neural_puppet"
    output_dir: str = "output/neural_puppet"
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
    verbose: bool = True


class NeuralPuppetPipeline:
    """Main Neural Puppet pipeline orchestrator"""
    
    def __init__(self, config: NeuralPuppetPipelineConfig):
        self.config = config
        self.setup_logging()
        
        # Load configuration
        self.system_config = self.load_system_config()
        
        # Initialize components
        self.puppet_system: Optional[NeuralPuppetSystem] = None
        self.trainer: Optional[NeuralPuppetTrainer] = None
        self.animator: Optional[NeuralPuppetAnimator] = None
        self.puppet_mesh: Optional[LayeredMesh] = None
        
        # Ensure directories exist
        os.makedirs(config.checkpoint_dir, exist_ok=True)
        os.makedirs(config.output_dir, exist_ok=True)
        
    def setup_logging(self):
        """Setup logging configuration"""
        level = logging.INFO if self.config.verbose else logging.WARNING
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler(f"{self.config.character_name}_neural_puppet.log")
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_system_config(self) -> Dict:
        """Load system configuration from YAML file"""
        config_path = Path(self.config.config_path)
        
        if not config_path.exists():
            self.logger.warning(f"Config file not found: {config_path}")
            return self.get_default_config()
            
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            self.logger.info(f"Loaded configuration from {config_path}")
            return config
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return self.get_default_config()
            
    def get_default_config(self) -> Dict:
        """Get default system configuration"""
        return {
            'neural_puppet_config': {
                'model': {
                    'latent_dim': 512,
                    'image_size': [256, 256],
                    'input_channels': 3,
                    'output_channels': 3
                },
                'training': {
                    'deformation_epochs': 100,
                    'appearance_epochs': 50,
                    'deformation_lr': 0.0001,
                    'appearance_lr': 0.0002,
                    'deformation_batch_size': 4,
                    'appearance_batch_size': 4,
                    'reconstruction_weight': 1.0,
                    'regularization_weight': 2500.0,
                    'joint_weight': 10000.0,
                    'adversarial_weight': 1.0,
                    'l1_weight': 100.0
                },
                'animation': {
                    'interpolation_steps': 10,
                    'optimization_steps': 50,
                    'optimization_lr': 0.0003,
                    'constraint_weight': 1.0,
                    'smoothness_weight': 0.1
                }
            }
        }
        
    def load_puppet_mesh(self, template_path: str) -> LayeredMesh:
        """Load puppet mesh from template file"""
        template_path = Path(template_path)
        
        if not template_path.exists():
            raise FileNotFoundError(f"Template file not found: {template_path}")
            
        try:
            import json
            with open(template_path, 'r') as f:
                template_data = json.load(f)
                
            # Create layered mesh
            mesh = LayeredMesh()
            
            # Load layers
            for layer_name, layer_data in template_data['layers'].items():
                if layer_data.get('mask'):
                    mask = np.array(layer_data['mask'], dtype=np.uint8)
                    
                    # Extract contour and create mesh layer
                    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    
                    if len(contours) > 0:
                        contour = max(contours, key=cv2.contourArea)
                        epsilon = 0.02 * cv2.arcLength(contour, True)
                        simplified_contour = cv2.approxPolyDP(contour, epsilon, True)
                        
                        vertices = simplified_contour.reshape(-1, 2).astype(np.float32)
                        
                        # Normalize vertices
                        h, w = mask.shape
                        vertices[:, 0] = (vertices[:, 0] / w) * 2 - 1
                        vertices[:, 1] = (vertices[:, 1] / h) * 2 - 1
                        
                        # Simple triangulation
                        if len(vertices) >= 3:
                            from scipy.spatial import Delaunay
                            tri = Delaunay(vertices)
                            faces = tri.simplices
                            
                            uv_coords = (vertices + 1) * 0.5
                            
                            layer = MeshLayer(
                                name=layer_name,
                                vertices=vertices,
                                faces=faces,
                                texture_coords=uv_coords,
                                z_order=layer_data['z_order']
                            )
                            
                            mesh.add_layer(layer)
                            
            # Load joints
            for layer1, layer2, x, y in template_data.get('joints', []):
                joint = JointConnection(
                    layer1_vertex=0,  # Simplified
                    layer2_vertex=0,  # Simplified
                    weight=1.0
                )
                mesh.add_joint(joint)
                
            self.logger.info(f"Loaded puppet mesh with {len(mesh.layers)} layers")
            return mesh
            
        except Exception as e:
            raise RuntimeError(f"Failed to load puppet mesh: {e}")
            
    def initialize_system(self, template_path: Optional[str] = None):
        """Initialize the Neural Puppet system"""
        if template_path:
            self.puppet_mesh = self.load_puppet_mesh(template_path)
        else:
            # Create a simple default mesh
            self.puppet_mesh = self.create_default_mesh()
            
        # Get vertex count
        vertices, _ = self.puppet_mesh.get_combined_mesh()
        num_vertices = len(vertices)
        
        # Create puppet config
        model_config = self.system_config['neural_puppet_config']['model']
        puppet_config = PuppetConfig(
            image_size=tuple(model_config['image_size']),
            device=self.config.device
        )
        
        # Initialize system
        self.puppet_system = NeuralPuppetSystem(puppet_config, num_vertices)
        self.puppet_system.set_puppet_mesh(self.puppet_mesh)
        self.puppet_system.to(self.config.device)
        
        self.logger.info(f"Initialized Neural Puppet system with {num_vertices} vertices")
        
    def create_default_mesh(self) -> LayeredMesh:
        """Create a simple default mesh for testing"""
        mesh = LayeredMesh()
        
        # Body layer
        body_vertices = np.array([
            [-0.3, -0.5], [0.3, -0.5], [0.3, 0.3], [-0.3, 0.3]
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
        mesh.add_layer(body_layer)
        
        # Head layer
        head_vertices = np.array([
            [-0.15, 0.2], [0.15, 0.2], [0.15, 0.5], [-0.15, 0.5]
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
        mesh.add_layer(head_layer)
        
        # Joint connection
        joint = JointConnection(layer1_vertex=2, layer2_vertex=4, weight=1.0)
        mesh.add_joint(joint)
        
        return mesh
        
    def setup_trainer(self) -> NeuralPuppetTrainer:
        """Setup the training system"""
        if not self.puppet_system:
            raise RuntimeError("Puppet system not initialized")
            
        training_config = self.system_config['neural_puppet_config']['training']
        
        config = TrainingConfig(
            dataset_path=self.config.data_path,
            character_name=self.config.character_name,
            num_epochs_deformation=training_config['deformation_epochs'],
            num_epochs_appearance=training_config['appearance_epochs'],
            batch_size=training_config['deformation_batch_size'],
            learning_rate_deformation=training_config['deformation_lr'],
            learning_rate_appearance=training_config['appearance_lr'],
            reconstruction_weight=training_config['reconstruction_weight'],
            regularization_weight=training_config['regularization_weight'],
            joint_weight=training_config['joint_weight'],
            adversarial_weight=training_config['adversarial_weight'],
            l1_weight=training_config['l1_weight'],
            checkpoint_dir=self.config.checkpoint_dir,
            device=self.config.device
        )
        
        self.trainer = NeuralPuppetTrainer(config, self.puppet_mesh)
        return self.trainer
        
    def setup_animator(self) -> NeuralPuppetAnimator:
        """Setup the animation system"""
        if not self.puppet_system:
            raise RuntimeError("Puppet system not initialized")
            
        animation_config = self.system_config['neural_puppet_config']['animation']
        
        config = AnimationConfig(
            interpolation_steps=animation_config['interpolation_steps'],
            optimization_steps=animation_config['optimization_steps'],
            optimization_lr=animation_config['optimization_lr'],
            constraint_weight=animation_config['constraint_weight'],
            smoothness_weight=animation_config['smoothness_weight'],
            device=self.config.device
        )
        
        self.animator = NeuralPuppetAnimator(self.puppet_system, config)
        return self.animator
        
    def train(self, template_path: Optional[str] = None):
        """Train the Neural Puppet system"""
        self.logger.info("Starting Neural Puppet training...")
        
        # Initialize system
        self.initialize_system(template_path)
        
        # Setup trainer
        trainer = self.setup_trainer()
        
        # Run training
        trainer.train()
        
        self.logger.info("Training completed!")
        
    def load_checkpoint(self, checkpoint_path: str):
        """Load a trained model checkpoint"""
        if not self.puppet_system:
            raise RuntimeError("Puppet system not initialized")
            
        checkpoint = torch.load(checkpoint_path, map_location=self.config.device)
        self.puppet_system.load_state_dict(checkpoint['puppet_system_state_dict'])
        
        self.logger.info(f"Loaded checkpoint: {checkpoint_path}")
        
    def generate_interpolation(self, image1_path: str, image2_path: str, 
                             output_path: str, num_steps: int = 10):
        """Generate interpolation between two poses"""
        if not self.animator:
            self.setup_animator()
            
        # Load images
        image1 = self.load_image(image1_path)
        image2 = self.load_image(image2_path)
        
        # Generate interpolation
        interpolated_frames = self.animator.interpolate_poses(image1, image2, num_steps)
        
        # Save as GIF
        self.animator.save_animation_gif(interpolated_frames, output_path)
        
        self.logger.info(f"Generated interpolation: {output_path}")
        
    def generate_user_deformation(self, image_path: str, control_points: List[Tuple[float, float, float, float]], 
                                output_path: str):
        """Generate deformation based on user control points"""
        if not self.animator:
            self.setup_animator()
            
        # Load image
        image = self.load_image(image_path)
        
        # Create control points
        control_point_objects = []
        for x, y, tx, ty in control_points:
            cp = ControlPoint(x=x, y=y, target_x=tx, target_y=ty)
            control_point_objects.append(cp)
            
        # Generate deformation
        deformed_image = self.animator.user_constrained_deformation(image, control_point_objects)
        
        # Save result
        self.save_image(deformed_image, output_path)
        
        self.logger.info(f"Generated deformation: {output_path}")
        
    def estimate_correspondences(self, image1_path: str, image2_path: str, output_path: str):
        """Estimate correspondences between two poses"""
        if not self.animator:
            self.setup_animator()
            
        # Load images
        image1 = self.load_image(image1_path)
        image2 = self.load_image(image2_path)
        
        # Estimate correspondences
        correspondences = self.animator.estimate_correspondences(image1, image2)
        
        # Visualize correspondences
        vis_image = self.animator.visualize_correspondences(image1, image2, correspondences)
        
        # Save visualization
        cv2.imwrite(output_path, cv2.cvtColor(vis_image, cv2.COLOR_RGB2BGR))
        
        self.logger.info(f"Generated correspondence visualization: {output_path}")
        
    def create_template_gui(self):
        """Launch the template creation GUI"""
        self.logger.info("Launching template creation GUI...")
        creator = PuppetTemplateCreator()
        creator.run()
        
    def load_image(self, image_path: str) -> torch.Tensor:
        """Load and preprocess an image"""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
            
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image = cv2.resize(image, (256, 256))
        
        # Normalize to [-1, 1]
        image = image.astype(np.float32) / 127.5 - 1.0
        
        # Convert to tensor
        image = torch.from_numpy(image).permute(2, 0, 1).unsqueeze(0)
        
        return image.to(self.config.device)
        
    def save_image(self, image_tensor: torch.Tensor, output_path: str):
        """Save a tensor image to file"""
        # Convert to numpy
        image_np = (image_tensor[0].permute(1, 2, 0).cpu().numpy() + 1) * 127.5
        image_np = image_np.astype(np.uint8)
        
        # Convert RGB to BGR for OpenCV
        image_bgr = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
        
        # Save
        cv2.imwrite(output_path, image_bgr)
        
    def show_system_info(self):
        """Display system information"""
        print("=" * 60)
        print("NEURAL PUPPET SYSTEM INFORMATION")
        print("=" * 60)
        print(f"Character: {self.config.character_name}")
        print(f"Device: {self.config.device}")
        print(f"Data Path: {self.config.data_path}")
        print(f"Checkpoint Dir: {self.config.checkpoint_dir}")
        print(f"Output Dir: {self.config.output_dir}")
        print()
        
        if self.puppet_mesh:
            vertices, faces = self.puppet_mesh.get_combined_mesh()
            print(f"Puppet Mesh:")
            print(f"  Layers: {len(self.puppet_mesh.layers)}")
            print(f"  Total Vertices: {len(vertices)}")
            print(f"  Total Faces: {len(faces)}")
            print(f"  Joints: {len(self.puppet_mesh.joints)}")
            print()
            
        # Configuration summary
        config = self.system_config['neural_puppet_config']
        print(f"Model Configuration:")
        print(f"  Latent Dim: {config['model']['latent_dim']}")
        print(f"  Image Size: {config['model']['image_size']}")
        print()
        
        print(f"Training Configuration:")
        print(f"  Deformation Epochs: {config['training']['deformation_epochs']}")
        print(f"  Appearance Epochs: {config['training']['appearance_epochs']}")
        print(f"  Batch Size: {config['training']['deformation_batch_size']}")
        print()
        
        print(f"Animation Configuration:")
        print(f"  Interpolation Steps: {config['animation']['interpolation_steps']}")
        print(f"  Optimization Steps: {config['animation']['optimization_steps']}")
        print("=" * 60)


def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(description="Neural Puppet System")
    parser.add_argument("--config", type=str, default="configs/neural_puppet_config.yaml",
                       help="Path to configuration file")
    parser.add_argument("--character", type=str, default="default_character",
                       help="Character name")
    parser.add_argument("--data-path", type=str, default="data/characters",
                       help="Path to character data")
    parser.add_argument("--checkpoint-dir", type=str, default="checkpoints/neural_puppet",
                       help="Checkpoint directory")
    parser.add_argument("--output-dir", type=str, default="output/neural_puppet",
                       help="Output directory")
    parser.add_argument("--device", type=str, default="auto",
                       help="Device to use (auto, cuda, cpu)")
    parser.add_argument("--verbose", action="store_true",
                       help="Verbose output")
    
    # Actions
    parser.add_argument("--action", type=str, required=True,
                       choices=["info", "train", "interpolate", "deform", "correspondences", "template"],
                       help="Action to perform")
    
    # Action-specific arguments
    parser.add_argument("--template", type=str,
                       help="Path to puppet template file")
    parser.add_argument("--checkpoint", type=str,
                       help="Path to model checkpoint")
    parser.add_argument("--image1", type=str,
                       help="First input image")
    parser.add_argument("--image2", type=str,
                       help="Second input image")
    parser.add_argument("--output", type=str,
                       help="Output file path")
    parser.add_argument("--steps", type=int, default=10,
                       help="Number of interpolation steps")
    parser.add_argument("--control-points", type=str,
                       help="Control points as comma-separated values: x1,y1,tx1,ty1,x2,y2,tx2,ty2,...")
    
    args = parser.parse_args()
    
    # Setup device
    if args.device == "auto":
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
    else:
        device = args.device
        
    # Create pipeline config
    config = NeuralPuppetPipelineConfig(
        config_path=args.config,
        character_name=args.character,
        data_path=args.data_path,
        checkpoint_dir=args.checkpoint_dir,
        output_dir=args.output_dir,
        device=device,
        verbose=args.verbose
    )
    
    # Create pipeline
    pipeline = NeuralPuppetPipeline(config)
    
    try:
        if args.action == "info":
            pipeline.initialize_system(args.template)
            pipeline.show_system_info()
            
        elif args.action == "train":
            pipeline.train(args.template)
            
        elif args.action == "interpolate":
            if not all([args.image1, args.image2, args.output]):
                parser.error("interpolate requires --image1, --image2, and --output")
            if args.checkpoint:
                pipeline.initialize_system(args.template)
                pipeline.load_checkpoint(args.checkpoint)
            pipeline.generate_interpolation(args.image1, args.image2, args.output, args.steps)
            
        elif args.action == "deform":
            if not all([args.image1, args.output, args.control_points]):
                parser.error("deform requires --image1, --output, and --control-points")
            if args.checkpoint:
                pipeline.initialize_system(args.template)
                pipeline.load_checkpoint(args.checkpoint)
            
            # Parse control points
            cp_values = [float(x) for x in args.control_points.split(',')]
            if len(cp_values) % 4 != 0:
                parser.error("control-points must be groups of 4 values (x,y,tx,ty)")
            control_points = [(cp_values[i], cp_values[i+1], cp_values[i+2], cp_values[i+3])
                            for i in range(0, len(cp_values), 4)]
            
            pipeline.generate_user_deformation(args.image1, control_points, args.output)
            
        elif args.action == "correspondences":
            if not all([args.image1, args.image2, args.output]):
                parser.error("correspondences requires --image1, --image2, and --output")
            if args.checkpoint:
                pipeline.initialize_system(args.template)
                pipeline.load_checkpoint(args.checkpoint)
            pipeline.estimate_correspondences(args.image1, args.image2, args.output)
            
        elif args.action == "template":
            pipeline.create_template_gui()
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()