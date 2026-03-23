"""
Neural Pixelization System - Dataset Management
================================================

Comprehensive dataset management system for aliasing-aware and cell-controllable 
pixelization including Basic Pixel Art Dataset, Aliasing Dataset with anti-aliasing 
variants, and Multi-cell Dataset with different cell sizes (2x-8x).

Dataset Components:
1. Basic Pixel Art Dataset: Original pixel art in one-cell-one-pixel format
2. Aliasing Dataset: Pixel art with various anti-aliasing effects
3. Multi-cell Dataset: Pixel art with different cell sizes (2x-8x)
4. Non-Pixel Art Dataset: Regular images for training

Data Augmentation:
- Anti-aliasing generation using Lanczos filtering
- Cell size scaling and cropping
- Color space transformations
- Geometric augmentations

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import torch
import torch.utils.data as data
from torch.utils.data import DataLoader, Dataset
import torchvision.transforms as transforms
from PIL import Image, ImageFilter
import numpy as np
import os
import glob
import json
from typing import List, Tuple, Dict, Optional, Union
from pathlib import Path
import cv2
from sklearn.model_selection import train_test_split
from dataclasses import dataclass
from enum import Enum

class DatasetType(Enum):
    """Types of datasets used in pixelization."""
    BASIC_PIXEL_ART = "basic_pixel_art"
    ALIASING = "aliasing"  
    MULTI_CELL = "multi_cell"
    NON_PIXEL_ART = "non_pixel_art"

@dataclass
class DatasetConfig:
    """Configuration for dataset management."""
    data_root: str = "data"
    image_size: int = 256
    batch_size: int = 2
    num_workers: int = 4
    train_split: float = 0.8
    val_split: float = 0.1
    test_split: float = 0.1
    
    # Aliasing parameters
    aliasing_scales: List[int] = None
    lanczos_filter: bool = True
    
    # Multi-cell parameters  
    cell_sizes: List[int] = None
    target_resolutions: List[int] = None
    
    def __post_init__(self):
        if self.aliasing_scales is None:
            self.aliasing_scales = [80, 64, 48, 32, 16]
        if self.cell_sizes is None:
            self.cell_sizes = [2, 3, 4, 5, 6, 7, 8]
        if self.target_resolutions is None:
            self.target_resolutions = [128, 86, 64, 52, 43, 37, 32]

class PixelArtTransforms:
    """Specialized transforms for pixel art processing."""
    
    @staticmethod
    def nearest_neighbor_resize(image: Image.Image, size: Tuple[int, int]) -> Image.Image:
        """Resize using nearest neighbor to preserve pixel art quality."""
        return image.resize(size, Image.NEAREST)
    
    @staticmethod
    def lanczos_resize(image: Image.Image, size: Tuple[int, int]) -> Image.Image:
        """Resize using Lanczos filter to introduce anti-aliasing."""
        return image.resize(size, Image.LANCZOS)
    
    @staticmethod
    def create_aliasing_variants(image: Image.Image, scales: List[int], 
                                final_size: int = 256) -> List[Image.Image]:
        """Create anti-aliased variants of pixel art."""
        variants = []
        
        # First upscale to larger size
        upscaled = PixelArtTransforms.nearest_neighbor_resize(image, (final_size, final_size))
        
        for scale in scales:
            # Downscale with Lanczos (introduces anti-aliasing)
            downscaled = PixelArtTransforms.lanczos_resize(upscaled, (scale, scale))
            # Upscale back with nearest neighbor
            variant = PixelArtTransforms.nearest_neighbor_resize(downscaled, (final_size, final_size))
            variants.append(variant)
            
        return variants
    
    @staticmethod
    def create_cell_size_variant(image: Image.Image, cell_size: int, 
                                target_resolution: int, final_size: int = 256) -> Image.Image:
        """Create pixel art variant with specific cell size."""
        # Resize to target resolution
        if image.size[0] < target_resolution or image.size[1] < target_resolution:
            # Pad smaller images
            new_image = Image.new('RGB', (target_resolution, target_resolution), (255, 255, 255))
            offset = ((target_resolution - image.size[0]) // 2, (target_resolution - image.size[1]) // 2)
            new_image.paste(image, offset)
            image = new_image
        else:
            # Crop larger images
            left = (image.size[0] - target_resolution) // 2
            top = (image.size[1] - target_resolution) // 2
            image = image.crop((left, top, left + target_resolution, top + target_resolution))
        
        # Scale up by cell_size factor
        scaled_size = target_resolution * cell_size
        scaled = PixelArtTransforms.nearest_neighbor_resize(image, (scaled_size, scaled_size))
        
        # Crop to final size
        if scaled_size > final_size:
            left = (scaled_size - final_size) // 2
            top = (scaled_size - final_size) // 2
            scaled = scaled.crop((left, top, left + final_size, top + final_size))
        
        return scaled

class BasicPixelArtDataset(Dataset):
    """Dataset for basic pixel art images."""
    
    def __init__(self, data_root: str, transform: Optional[transforms.Compose] = None):
        self.data_root = Path(data_root) / "basic_pixel_art"
        self.transform = transform
        
        # Supported image formats
        self.image_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.gif']
        
        # Find all image files
        self.image_paths = []
        for ext in self.image_extensions:
            self.image_paths.extend(glob.glob(str(self.data_root / f"*{ext}")))
            self.image_paths.extend(glob.glob(str(self.data_root / f"**/*{ext}"), recursive=True))
        
        self.image_paths = sorted(self.image_paths)
        
        if len(self.image_paths) == 0:
            print(f"Warning: No images found in {self.data_root}")
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        return {
            'image': image,
            'path': image_path,
            'index': idx
        }

class AliasingDataset(Dataset):
    """Dataset with pixel art and anti-aliased variants."""
    
    def __init__(self, basic_dataset: BasicPixelArtDataset, config: DatasetConfig,
                 transform: Optional[transforms.Compose] = None):
        self.basic_dataset = basic_dataset
        self.config = config
        self.transform = transform
        
        # Pre-generate aliasing variants
        self.aliasing_data = []
        self._generate_aliasing_variants()
    
    def _generate_aliasing_variants(self):
        """Generate anti-aliased variants for all basic images."""
        print("Generating aliasing variants...")
        
        for idx in range(len(self.basic_dataset)):
            basic_item = self.basic_dataset[idx]
            original_image = basic_item['image']
            
            # Convert tensor back to PIL if needed
            if isinstance(original_image, torch.Tensor):
                original_image = transforms.ToPILImage()(original_image)
            
            # Skip if image is too large
            if max(original_image.size) > 128:
                continue
                
            # Create aliasing variants
            variants = PixelArtTransforms.create_aliasing_variants(
                original_image, 
                self.config.aliasing_scales,
                final_size=self.config.image_size
            )
            
            # Store original and variants
            for variant in variants:
                self.aliasing_data.append({
                    'original': original_image,
                    'aliased': variant,
                    'source_idx': idx
                })
        
        print(f"Generated {len(self.aliasing_data)} aliasing pairs")
    
    def __len__(self):
        return len(self.aliasing_data)
    
    def __getitem__(self, idx):
        item = self.aliasing_data[idx]
        
        original = item['original']
        aliased = item['aliased']
        
        # Apply transforms
        if self.transform:
            original = self.transform(original)
            aliased = self.transform(aliased)
        
        return {
            'original': original,
            'aliased': aliased,
            'source_idx': item['source_idx']
        }

class MultiCellDataset(Dataset):
    """Dataset with pixel art in different cell sizes."""
    
    def __init__(self, basic_dataset: BasicPixelArtDataset, config: DatasetConfig,
                 transform: Optional[transforms.Compose] = None):
        self.basic_dataset = basic_dataset
        self.config = config
        self.transform = transform
        
        # Pre-generate multi-cell variants
        self.multi_cell_data = []
        self._generate_multi_cell_variants()
    
    def _generate_multi_cell_variants(self):
        """Generate multi-cell variants for all basic images."""
        print("Generating multi-cell variants...")
        
        images_per_cell_size = 1000  # Target number of images per cell size
        current_counts = {cell_size: 0 for cell_size in self.config.cell_sizes}
        
        for idx in range(len(self.basic_dataset)):
            # Check if we have enough images for all cell sizes
            if all(count >= images_per_cell_size for count in current_counts.values()):
                break
                
            basic_item = self.basic_dataset[idx]
            original_image = basic_item['image']
            
            # Convert tensor back to PIL if needed
            if isinstance(original_image, torch.Tensor):
                original_image = transforms.ToPILImage()(original_image)
            
            # Generate variants for each cell size
            for cell_size, target_res in zip(self.config.cell_sizes, self.config.target_resolutions):
                if current_counts[cell_size] >= images_per_cell_size:
                    continue
                    
                try:
                    variant = PixelArtTransforms.create_cell_size_variant(
                        original_image, 
                        cell_size,
                        target_res,
                        final_size=self.config.image_size
                    )
                    
                    self.multi_cell_data.append({
                        'image': variant,
                        'cell_size': cell_size,
                        'cell_size_idx': self.config.cell_sizes.index(cell_size),
                        'source_idx': idx
                    })
                    
                    current_counts[cell_size] += 1
                    
                except Exception as e:
                    print(f"Error generating cell size {cell_size} for image {idx}: {e}")
                    continue
        
        print(f"Generated multi-cell dataset with {len(self.multi_cell_data)} images")
        for cell_size, count in current_counts.items():
            print(f"  Cell size {cell_size}x: {count} images")
    
    def __len__(self):
        return len(self.multi_cell_data)
    
    def __getitem__(self, idx):
        item = self.multi_cell_data[idx]
        
        image = item['image']
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        return {
            'image': image,
            'cell_size': item['cell_size'],
            'cell_size_idx': item['cell_size_idx'],
            'source_idx': item['source_idx']
        }

class NonPixelArtDataset(Dataset):
    """Dataset for non-pixel art images."""
    
    def __init__(self, data_root: str, transform: Optional[transforms.Compose] = None):
        self.data_root = Path(data_root) / "non_pixel_art"
        self.transform = transform
        
        # Supported image formats
        self.image_extensions = ['.png', '.jpg', '.jpeg', '.bmp']
        
        # Find all image files
        self.image_paths = []
        for ext in self.image_extensions:
            self.image_paths.extend(glob.glob(str(self.data_root / f"*{ext}")))
            self.image_paths.extend(glob.glob(str(self.data_root / f"**/*{ext}"), recursive=True))
        
        self.image_paths = sorted(self.image_paths)
        
        if len(self.image_paths) == 0:
            print(f"Warning: No images found in {self.data_root}")
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        
        # Load image
        image = Image.open(image_path).convert('RGB')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        return {
            'image': image,
            'path': image_path,
            'index': idx
        }

class PixelizationDataModule:
    """Complete data module for pixelization training."""
    
    def __init__(self, config: DatasetConfig):
        self.config = config
        
        # Create data directories if they don't exist
        self.data_root = Path(config.data_root)
        self.data_root.mkdir(exist_ok=True)
        (self.data_root / "basic_pixel_art").mkdir(exist_ok=True)
        (self.data_root / "non_pixel_art").mkdir(exist_ok=True)
        
        # Define transforms
        self.pixel_art_transform = transforms.Compose([
            transforms.Resize((config.image_size, config.image_size), Image.NEAREST),
            transforms.ToTensor(),
            transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])  # [-1, 1]
        ])
        
        self.image_transform = transforms.Compose([
            transforms.Resize((config.image_size, config.image_size)),
            transforms.ToTensor(),
            transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])  # [-1, 1]
        ])
        
        # Initialize datasets
        self.datasets = {}
        self.dataloaders = {}
        
    def setup_datasets(self):
        """Setup all datasets."""
        print("Setting up datasets...")
        
        # Basic pixel art dataset
        self.basic_pixel_art = BasicPixelArtDataset(
            self.config.data_root,
            transform=self.pixel_art_transform
        )
        
        # Non-pixel art dataset
        self.non_pixel_art = NonPixelArtDataset(
            self.config.data_root,
            transform=self.image_transform
        )
        
        # Aliasing dataset (for AliasNet pre-training)
        self.aliasing_dataset = AliasingDataset(
            self.basic_pixel_art,
            self.config,
            transform=self.pixel_art_transform
        )
        
        # Multi-cell dataset (for main training)
        self.multi_cell_dataset = MultiCellDataset(
            self.basic_pixel_art,
            self.config,
            transform=self.pixel_art_transform
        )
        
        print(f"Dataset sizes:")
        print(f"  Basic pixel art: {len(self.basic_pixel_art)}")
        print(f"  Non-pixel art: {len(self.non_pixel_art)}")
        print(f"  Aliasing dataset: {len(self.aliasing_dataset)}")
        print(f"  Multi-cell dataset: {len(self.multi_cell_dataset)}")
        
    def get_aliasing_dataloader(self, split: str = 'train') -> DataLoader:
        """Get dataloader for AliasNet pre-training."""
        if not hasattr(self, 'aliasing_dataset'):
            self.setup_datasets()
            
        # Split dataset
        train_size = int(self.config.train_split * len(self.aliasing_dataset))
        val_size = len(self.aliasing_dataset) - train_size
        
        train_dataset, val_dataset = torch.utils.data.random_split(
            self.aliasing_dataset, [train_size, val_size]
        )
        
        dataset = train_dataset if split == 'train' else val_dataset
        shuffle = split == 'train'
        
        return DataLoader(
            dataset,
            batch_size=self.config.batch_size,
            shuffle=shuffle,
            num_workers=self.config.num_workers,
            pin_memory=True
        )
        
    def get_training_dataloader(self) -> DataLoader:
        """Get dataloader for main training (paired non-pixel art and multi-cell)."""
        if not hasattr(self, 'multi_cell_dataset') or not hasattr(self, 'non_pixel_art'):
            self.setup_datasets()
            
        # Create paired dataset
        paired_dataset = PairedPixelizationDataset(
            self.non_pixel_art,
            self.multi_cell_dataset
        )
        
        return DataLoader(
            paired_dataset,
            batch_size=self.config.batch_size,
            shuffle=True,
            num_workers=self.config.num_workers,
            pin_memory=True
        )
        
    def get_cell_size_weights(self) -> torch.Tensor:
        """Get class weights for cell size classification."""
        if not hasattr(self, 'multi_cell_dataset'):
            self.setup_datasets()
            
        # Count samples per cell size
        cell_counts = {cell_size: 0 for cell_size in self.config.cell_sizes}
        
        for item in self.multi_cell_dataset.multi_cell_data:
            cell_counts[item['cell_size']] += 1
            
        # Calculate weights (inverse frequency)
        total_samples = sum(cell_counts.values())
        weights = []
        
        for cell_size in self.config.cell_sizes:
            count = cell_counts[cell_size]
            weight = total_samples / (len(self.config.cell_sizes) * count) if count > 0 else 1.0
            weights.append(weight)
            
        return torch.tensor(weights, dtype=torch.float32)

class PairedPixelizationDataset(Dataset):
    """Dataset that pairs non-pixel art images with pixel art references."""
    
    def __init__(self, non_pixel_art_dataset: NonPixelArtDataset, 
                 multi_cell_dataset: MultiCellDataset):
        self.non_pixel_art = non_pixel_art_dataset
        self.multi_cell = multi_cell_dataset
        
        # Use the size of the smaller dataset
        self.length = min(len(self.non_pixel_art), len(self.multi_cell))
        
    def __len__(self):
        return self.length
    
    def __getitem__(self, idx):
        # Get non-pixel art image
        non_pixel_item = self.non_pixel_art[idx % len(self.non_pixel_art)]
        
        # Get random pixel art reference
        pixel_idx = torch.randint(0, len(self.multi_cell), (1,)).item()
        pixel_item = self.multi_cell[pixel_idx]
        
        return {
            'input_image': non_pixel_item['image'],
            'reference_pixel_art': pixel_item['image'],
            'cell_size': pixel_item['cell_size'],
            'cell_size_idx': pixel_item['cell_size_idx'],
            'input_path': non_pixel_item['path'],
            'pixel_source_idx': pixel_item['source_idx']
        }

class DatasetBuilder:
    """Helper class to build datasets from various sources."""
    
    @staticmethod
    def download_sample_data(data_root: str):
        """Download sample data for testing."""
        print("Creating sample data directory structure...")
        
        data_path = Path(data_root)
        data_path.mkdir(exist_ok=True)
        
        # Create subdirectories
        (data_path / "basic_pixel_art").mkdir(exist_ok=True)
        (data_path / "non_pixel_art").mkdir(exist_ok=True)
        
        print(f"Data directories created at {data_root}")
        print("Please add your pixel art images to 'basic_pixel_art' folder")
        print("Please add your regular images to 'non_pixel_art' folder")
        
    @staticmethod
    def validate_dataset(data_root: str) -> Dict[str, int]:
        """Validate dataset structure and count files."""
        data_path = Path(data_root)
        
        counts = {
            'basic_pixel_art': 0,
            'non_pixel_art': 0
        }
        
        for dataset_type in counts.keys():
            dataset_path = data_path / dataset_type
            if dataset_path.exists():
                image_files = []
                for ext in ['.png', '.jpg', '.jpeg', '.bmp', '.gif']:
                    image_files.extend(glob.glob(str(dataset_path / f"*{ext}")))
                    image_files.extend(glob.glob(str(dataset_path / f"**/*{ext}"), recursive=True))
                counts[dataset_type] = len(image_files)
                
        return counts
        
    @staticmethod
    def create_demo_images(data_root: str, num_images: int = 10):
        """Create demo images for testing."""
        import matplotlib.pyplot as plt
        
        data_path = Path(data_root)
        
        # Create basic pixel art images
        pixel_art_path = data_path / "basic_pixel_art"
        pixel_art_path.mkdir(exist_ok=True)
        
        for i in range(num_images):
            # Create simple pixel art pattern
            size = np.random.randint(16, 64)
            pattern = np.random.randint(0, 2, (size, size, 3)) * 255
            
            img = Image.fromarray(pattern.astype(np.uint8))
            img.save(pixel_art_path / f"demo_pixel_{i:03d}.png")
            
        # Create non-pixel art images
        non_pixel_path = data_path / "non_pixel_art" 
        non_pixel_path.mkdir(exist_ok=True)
        
        for i in range(num_images):
            # Create smooth gradient image
            x = np.linspace(0, 1, 256)
            y = np.linspace(0, 1, 256)
            X, Y = np.meshgrid(x, y)
            
            pattern = np.stack([
                np.sin(2 * np.pi * X) * 0.5 + 0.5,
                np.cos(2 * np.pi * Y) * 0.5 + 0.5,
                np.sin(2 * np.pi * (X + Y)) * 0.5 + 0.5
            ], axis=2) * 255
            
            img = Image.fromarray(pattern.astype(np.uint8))
            img.save(non_pixel_path / f"demo_image_{i:03d}.png")
            
        print(f"Created {num_images} demo images in each category")

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Dataset Management")
    print("=" * 60)
    
    # Test configuration
    config = DatasetConfig(
        data_root="test_data",
        image_size=256,
        batch_size=4,
        num_workers=0  # Set to 0 for testing
    )
    
    print(f"Configuration:")
    print(f"  Data root: {config.data_root}")
    print(f"  Image size: {config.image_size}")
    print(f"  Batch size: {config.batch_size}")
    print(f"  Cell sizes: {config.cell_sizes}")
    print()
    
    # Create demo data
    print("Creating demo data...")
    DatasetBuilder.create_demo_images(config.data_root, num_images=5)
    
    # Validate dataset
    counts = DatasetBuilder.validate_dataset(config.data_root)
    print(f"Dataset validation:")
    for dataset_type, count in counts.items():
        print(f"  {dataset_type}: {count} images")
    print()
    
    # Initialize data module
    data_module = PixelizationDataModule(config)
    
    print("Setting up datasets...")
    data_module.setup_datasets()
    print()
    
    # Test aliasing dataloader
    print("Testing aliasing dataloader...")
    aliasing_loader = data_module.get_aliasing_dataloader('train')
    
    if len(aliasing_loader) > 0:
        batch = next(iter(aliasing_loader))
        print(f"  Batch shapes:")
        print(f"    Original: {batch['original'].shape}")
        print(f"    Aliased: {batch['aliased'].shape}")
    else:
        print("  No aliasing data available")
    print()
    
    # Test training dataloader
    print("Testing training dataloader...")
    train_loader = data_module.get_training_dataloader()
    
    if len(train_loader) > 0:
        batch = next(iter(train_loader))
        print(f"  Batch shapes:")
        print(f"    Input image: {batch['input_image'].shape}")
        print(f"    Reference pixel art: {batch['reference_pixel_art'].shape}")
        print(f"    Cell sizes: {batch['cell_size']}")
        print(f"    Cell size indices: {batch['cell_size_idx']}")
    else:
        print("  No training data available")
    print()
    
    # Test cell size weights
    if hasattr(data_module, 'multi_cell_dataset') and len(data_module.multi_cell_dataset) > 0:
        weights = data_module.get_cell_size_weights()
        print(f"Cell size weights: {weights}")
    print()
    
    print("Dataset management system ready!")