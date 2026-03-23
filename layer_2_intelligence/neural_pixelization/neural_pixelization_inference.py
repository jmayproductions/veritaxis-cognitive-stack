"""
Neural Pixelization System - Inference and Evaluation
======================================================

Comprehensive inference system for real-time pixelization with batch processing,
video support, quality metrics evaluation, and performance benchmarking.

Features:
1. Real-time single image pixelization
2. Batch processing for multiple images
3. Video frame-by-frame processing
4. Quality metrics and evaluation
5. Performance benchmarking
6. Interactive demos and GUI

Quality Metrics:
- PSNR (Peak Signal-to-Noise Ratio)
- SSIM (Structural Similarity Index)
- LPIPS (Learned Perceptual Image Patch Similarity)
- FID (Fréchet Inception Distance)
- Custom pixel art quality metrics

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as transforms
from torch.cuda.amp import autocast
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import os
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union, Any
from dataclasses import dataclass, asdict
import matplotlib.pyplot as plt
import seaborn as sns
from tqdm import tqdm
import warnings
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
import lpips
from scipy import linalg
from torchvision.models import inception_v3

# Import our modules
from neural_pixelization_core import PixelizationNetwork
from neural_pixelization_trainer import TrainingConfig, DatasetConfig

@dataclass
class InferenceConfig:
    """Configuration for inference and evaluation."""
    # Model settings
    model_path: str = "training_output/best_model.pth"
    device: str = 'cuda' if torch.cuda.is_available() else 'cpu'
    use_amp: bool = True
    
    # Image processing
    input_size: int = 256
    output_size: int = 256
    cell_sizes: List[int] = None
    
    # Batch processing
    batch_size: int = 8
    num_workers: int = 4
    
    # Video processing
    video_fps: int = 30
    video_quality: int = 23  # CRF for x264
    
    # Quality evaluation
    calculate_metrics: bool = True
    save_comparisons: bool = True
    
    # Performance benchmarking
    benchmark_iterations: int = 100
    warmup_iterations: int = 10
    
    def __post_init__(self):
        if self.cell_sizes is None:
            self.cell_sizes = [2, 3, 4, 5, 6, 7, 8]

class QualityMetrics:
    """Comprehensive quality metrics for pixelization evaluation."""
    
    def __init__(self, device: str = 'cpu'):
        self.device = device
        
        # Initialize LPIPS network
        try:
            self.lpips_net = lpips.LPIPS(net='alex').to(device)
            self.lpips_available = True
        except:
            self.lpips_available = False
            print("Warning: LPIPS not available, skipping perceptual metrics")
        
        # Initialize Inception for FID
        try:
            self.inception = inception_v3(pretrained=True, transform_input=False).to(device)
            self.inception.eval()
            self.fid_available = True
        except:
            self.fid_available = False
            print("Warning: Inception not available, skipping FID calculation")
    
    def calculate_psnr(self, img1: np.ndarray, img2: np.ndarray) -> float:
        """Calculate Peak Signal-to-Noise Ratio."""
        return peak_signal_noise_ratio(img1, img2, data_range=1.0)
    
    def calculate_ssim(self, img1: np.ndarray, img2: np.ndarray) -> float:
        """Calculate Structural Similarity Index."""
        return structural_similarity(img1, img2, multichannel=True, channel_axis=2, data_range=1.0)
    
    def calculate_lpips(self, img1: torch.Tensor, img2: torch.Tensor) -> float:
        """Calculate Learned Perceptual Image Patch Similarity."""
        if not self.lpips_available:
            return 0.0
            
        with torch.no_grad():
            # Normalize to [-1, 1] if needed
            if img1.max() > 1.0:
                img1 = (img1 / 255.0) * 2.0 - 1.0
                img2 = (img2 / 255.0) * 2.0 - 1.0
            
            distance = self.lpips_net(img1, img2)
            return distance.mean().item()
    
    def calculate_fid(self, real_images: torch.Tensor, fake_images: torch.Tensor) -> float:
        """Calculate Fréchet Inception Distance."""
        if not self.fid_available:
            return 0.0
            
        def get_inception_features(images):
            with torch.no_grad():
                # Resize to 299x299 for Inception
                images = F.interpolate(images, size=(299, 299), mode='bilinear', align_corners=False)
                
                # Normalize to [0, 1] if needed
                if images.max() > 1.0:
                    images = images / 255.0
                
                # Inception expects [0, 1] range
                features = self.inception(images)
                return features.cpu().numpy()
        
        # Get features
        real_features = get_inception_features(real_images)
        fake_features = get_inception_features(fake_images)
        
        # Calculate statistics
        mu1, sigma1 = real_features.mean(axis=0), np.cov(real_features, rowvar=False)
        mu2, sigma2 = fake_features.mean(axis=0), np.cov(fake_features, rowvar=False)
        
        # Calculate FID
        ssdiff = np.sum((mu1 - mu2) ** 2.0)
        covmean = linalg.sqrtm(sigma1.dot(sigma2))
        
        if np.iscomplexobj(covmean):
            covmean = covmean.real
            
        fid = ssdiff + np.trace(sigma1 + sigma2 - 2.0 * covmean)
        return fid
    
    def calculate_pixel_art_metrics(self, original: np.ndarray, pixelized: np.ndarray) -> Dict[str, float]:
        """Calculate pixel art specific quality metrics."""
        metrics = {}
        
        # Color reduction quality (how well colors are preserved)
        original_colors = self._count_unique_colors(original)
        pixelized_colors = self._count_unique_colors(pixelized)
        
        metrics['color_preservation'] = min(pixelized_colors / max(original_colors, 1), 1.0)
        metrics['color_reduction_ratio'] = pixelized_colors / max(original_colors, 1)
        
        # Edge preservation (how well edges are maintained)
        original_edges = cv2.Canny((original * 255).astype(np.uint8), 50, 150)
        pixelized_edges = cv2.Canny((pixelized * 255).astype(np.uint8), 50, 150)
        
        edge_similarity = np.sum(original_edges == pixelized_edges) / original_edges.size
        metrics['edge_preservation'] = edge_similarity
        
        # Blockiness measurement (higher = more pixelated)
        metrics['blockiness'] = self._measure_blockiness(pixelized)
        
        return metrics
    
    def _count_unique_colors(self, image: np.ndarray) -> int:
        """Count unique colors in image."""
        # Convert to integer representation
        image_int = (image * 255).astype(np.uint8)
        
        # Reshape to list of colors
        colors = image_int.reshape(-1, 3)
        
        # Count unique colors
        unique_colors = len(np.unique(colors.view(np.dtype((np.void, colors.dtype.itemsize * colors.shape[1])))))
        
        return unique_colors
    
    def _measure_blockiness(self, image: np.ndarray) -> float:
        """Measure blockiness of pixelized image."""
        # Convert to grayscale
        gray = cv2.cvtColor((image * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
        
        # Calculate horizontal and vertical gradients
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate total variation (inverse of blockiness)
        total_variation = np.mean(np.abs(grad_x)) + np.mean(np.abs(grad_y))
        
        # Return blockiness (inverse of total variation, normalized)
        blockiness = 1.0 / (1.0 + total_variation / 100.0)
        
        return blockiness
    
    def evaluate_batch(self, original_images: torch.Tensor, 
                      pixelized_images: torch.Tensor) -> Dict[str, float]:
        """Evaluate a batch of images with comprehensive metrics."""
        batch_size = original_images.size(0)
        
        # Convert to numpy for some metrics
        original_np = original_images.cpu().numpy().transpose(0, 2, 3, 1)
        pixelized_np = pixelized_images.cpu().numpy().transpose(0, 2, 3, 1)
        
        # Normalize to [0, 1] if needed
        if original_np.max() > 1.0:
            original_np = original_np / 255.0
            pixelized_np = pixelized_np / 255.0
        
        metrics = {
            'psnr': [],
            'ssim': [],
            'lpips': [],
            'color_preservation': [],
            'edge_preservation': [],
            'blockiness': []
        }
        
        # Calculate per-image metrics
        for i in range(batch_size):
            orig_img = original_np[i]
            pixel_img = pixelized_np[i]
            
            # Standard metrics
            metrics['psnr'].append(self.calculate_psnr(orig_img, pixel_img))
            metrics['ssim'].append(self.calculate_ssim(orig_img, pixel_img))
            
            # Pixel art specific metrics
            pixel_metrics = self.calculate_pixel_art_metrics(orig_img, pixel_img)
            metrics['color_preservation'].append(pixel_metrics['color_preservation'])
            metrics['edge_preservation'].append(pixel_metrics['edge_preservation'])
            metrics['blockiness'].append(pixel_metrics['blockiness'])
        
        # LPIPS for the whole batch
        if self.lpips_available:
            lpips_score = self.calculate_lpips(original_images, pixelized_images)
            metrics['lpips'] = [lpips_score] * batch_size
        else:
            metrics['lpips'] = [0.0] * batch_size
        
        # Calculate averages
        avg_metrics = {key: np.mean(values) for key, values in metrics.items()}
        avg_metrics['fid'] = self.calculate_fid(original_images, pixelized_images)
        
        return avg_metrics

class PixelizationInference:
    """Main inference class for neural pixelization."""
    
    def __init__(self, config: InferenceConfig):
        self.config = config
        self.device = torch.device(config.device)
        
        # Load model
        self.model = self._load_model()
        
        # Initialize quality metrics
        self.quality_metrics = QualityMetrics(self.device)
        
        # Setup transforms
        self.transform = transforms.Compose([
            transforms.Resize((config.input_size, config.input_size)),
            transforms.ToTensor(),
            transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])  # [-1, 1]
        ])
        
        self.inverse_transform = transforms.Compose([
            transforms.Normalize([-1, -1, -1], [2, 2, 2]),  # [0, 1]
            transforms.ToPILImage()
        ])
        
        print(f"Pixelization inference initialized on {self.device}")
        
    def _load_model(self) -> PixelizationNetwork:
        """Load trained model from checkpoint."""
        print(f"Loading model from {self.config.model_path}")
        
        if not os.path.exists(self.config.model_path):
            raise FileNotFoundError(f"Model not found: {self.config.model_path}")
        
        # Load checkpoint
        checkpoint = torch.load(self.config.model_path, map_location=self.device)
        
        # Initialize model
        model = PixelizationNetwork()
        model.load_state_dict(checkpoint['pixelization_net'])
        model.to(self.device)
        model.eval()
        
        print(f"Model loaded from epoch {checkpoint.get('epoch', 'unknown')}")
        return model
    
    def pixelize_image(self, image: Union[str, Image.Image, np.ndarray], 
                      cell_size: int = 4) -> Image.Image:
        """Pixelize a single image."""
        # Convert input to PIL Image
        if isinstance(image, str):
            image = Image.open(image).convert('RGB')
        elif isinstance(image, np.ndarray):
            if image.max() <= 1.0:
                image = (image * 255).astype(np.uint8)
            image = Image.fromarray(image)
        
        # Get cell size index
        if cell_size not in self.config.cell_sizes:
            raise ValueError(f"Cell size {cell_size} not supported. Available: {self.config.cell_sizes}")
        
        cell_size_idx = self.config.cell_sizes.index(cell_size)
        
        # Transform image
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        cell_tensor = torch.tensor([cell_size_idx], dtype=torch.long).to(self.device)
        
        # Generate pixel art
        with torch.no_grad():
            with autocast(enabled=self.config.use_amp):
                pixel_art = self.model.image_to_pixel_art(input_tensor, cell_tensor)
        
        # Convert back to PIL
        output_image = self.inverse_transform(pixel_art.squeeze(0).cpu())
        
        return output_image
    
    def pixelize_batch(self, images: List[Union[str, Image.Image]], 
                      cell_sizes: List[int]) -> List[Image.Image]:
        """Pixelize a batch of images with different cell sizes."""
        if len(images) != len(cell_sizes):
            raise ValueError("Number of images must match number of cell sizes")
        
        # Process in batches
        results = []
        
        for i in range(0, len(images), self.config.batch_size):
            batch_images = images[i:i + self.config.batch_size]
            batch_cell_sizes = cell_sizes[i:i + self.config.batch_size]
            
            # Load and transform images
            batch_tensors = []
            cell_indices = []
            
            for img, cell_size in zip(batch_images, batch_cell_sizes):
                # Convert to PIL if needed
                if isinstance(img, str):
                    img = Image.open(img).convert('RGB')
                
                # Transform
                tensor = self.transform(img)
                batch_tensors.append(tensor)
                
                # Get cell size index
                cell_idx = self.config.cell_sizes.index(cell_size)
                cell_indices.append(cell_idx)
            
            # Stack tensors
            batch_tensor = torch.stack(batch_tensors).to(self.device)
            cell_tensor = torch.tensor(cell_indices, dtype=torch.long).to(self.device)
            
            # Generate pixel art
            with torch.no_grad():
                with autocast(enabled=self.config.use_amp):
                    pixel_arts = self.model.image_to_pixel_art(batch_tensor, cell_tensor)
            
            # Convert back to PIL
            for j in range(pixel_arts.size(0)):
                output_image = self.inverse_transform(pixel_arts[j].cpu())
                results.append(output_image)
        
        return results
    
    def process_video(self, input_path: str, output_path: str, 
                     cell_size: int = 4, max_frames: Optional[int] = None) -> Dict[str, Any]:
        """Process video frame by frame."""
        print(f"Processing video: {input_path}")
        
        # Open video
        cap = cv2.VideoCapture(input_path)
        
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {input_path}")
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        if max_frames:
            total_frames = min(total_frames, max_frames)
        
        print(f"Video properties: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (self.config.output_size, self.config.output_size))
        
        # Process frames
        processed_frames = 0
        start_time = time.time()
        
        with tqdm(total=total_frames, desc="Processing frames") as pbar:
            while True:
                ret, frame = cap.read()
                
                if not ret or (max_frames and processed_frames >= max_frames):
                    break
                
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb)
                
                # Pixelize frame
                pixelized_pil = self.pixelize_image(frame_pil, cell_size)
                
                # Convert back to BGR for video writer
                pixelized_np = np.array(pixelized_pil)
                pixelized_bgr = cv2.cvtColor(pixelized_np, cv2.COLOR_RGB2BGR)
                
                # Write frame
                out.write(pixelized_bgr)
                
                processed_frames += 1
                pbar.update(1)
        
        # Cleanup
        cap.release()
        out.release()
        
        processing_time = time.time() - start_time
        fps_processed = processed_frames / processing_time
        
        result = {
            'input_path': input_path,
            'output_path': output_path,
            'processed_frames': processed_frames,
            'processing_time': processing_time,
            'fps_processed': fps_processed,
            'cell_size': cell_size
        }
        
        print(f"Video processing completed: {processed_frames} frames in {processing_time:.2f}s ({fps_processed:.2f} FPS)")
        
        return result
    
    def evaluate_quality(self, input_images: List[Union[str, Image.Image]], 
                        cell_sizes: List[int], save_dir: Optional[str] = None) -> Dict[str, Any]:
        """Comprehensive quality evaluation."""
        print("Starting quality evaluation...")
        
        # Pixelize images
        pixelized_images = self.pixelize_batch(input_images, cell_sizes)
        
        # Convert to tensors for metrics calculation
        original_tensors = []
        pixelized_tensors = []
        
        for i, (orig_img, pixel_img) in enumerate(zip(input_images, pixelized_images)):
            # Load original
            if isinstance(orig_img, str):
                orig_img = Image.open(orig_img).convert('RGB')
            
            # Convert to tensors
            orig_tensor = self.transform(orig_img)
            pixel_tensor = self.transform(pixel_img)
            
            original_tensors.append(orig_tensor)
            pixelized_tensors.append(pixel_tensor)
        
        # Stack tensors
        original_batch = torch.stack(original_tensors)
        pixelized_batch = torch.stack(pixelized_tensors)
        
        # Calculate metrics
        metrics = self.quality_metrics.evaluate_batch(original_batch, pixelized_batch)
        
        # Add cell size analysis
        cell_size_metrics = {}
        for cell_size in set(cell_sizes):
            indices = [i for i, cs in enumerate(cell_sizes) if cs == cell_size]
            if indices:
                cell_original = original_batch[indices]
                cell_pixelized = pixelized_batch[indices]
                cell_metrics = self.quality_metrics.evaluate_batch(cell_original, cell_pixelized)
                cell_size_metrics[f"cell_size_{cell_size}"] = cell_metrics
        
        # Combine results
        evaluation_result = {
            'overall_metrics': metrics,
            'cell_size_metrics': cell_size_metrics,
            'num_images': len(input_images),
            'cell_sizes_used': list(set(cell_sizes))
        }
        
        # Save results
        if save_dir:
            save_dir = Path(save_dir)
            save_dir.mkdir(exist_ok=True)
            
            # Save metrics as JSON
            metrics_path = save_dir / "evaluation_metrics.json"
            with open(metrics_path, 'w') as f:
                json.dump(evaluation_result, f, indent=2)
            
            # Save comparison images
            if self.config.save_comparisons:
                self._save_comparison_grid(input_images, pixelized_images, cell_sizes, save_dir)
            
            print(f"Evaluation results saved to {save_dir}")
        
        return evaluation_result
    
    def _save_comparison_grid(self, original_images: List[Image.Image], 
                             pixelized_images: List[Image.Image],
                             cell_sizes: List[int], save_dir: Path):
        """Save comparison grid of original and pixelized images."""
        num_images = min(len(original_images), 8)  # Limit for display
        
        fig, axes = plt.subplots(2, num_images, figsize=(num_images * 3, 6))
        
        if num_images == 1:
            axes = axes.reshape(2, 1)
        
        for i in range(num_images):
            # Load original if path
            orig_img = original_images[i]
            if isinstance(orig_img, str):
                orig_img = Image.open(orig_img).convert('RGB')
            
            pixel_img = pixelized_images[i]
            cell_size = cell_sizes[i]
            
            # Original image
            axes[0, i].imshow(orig_img)
            axes[0, i].set_title(f"Original {i+1}")
            axes[0, i].axis('off')
            
            # Pixelized image
            axes[1, i].imshow(pixel_img)
            axes[1, i].set_title(f"Pixelized {i+1} (Cell: {cell_size}x)")
            axes[1, i].axis('off')
        
        plt.tight_layout()
        plt.savefig(save_dir / "comparison_grid.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def benchmark_performance(self) -> Dict[str, float]:
        """Benchmark inference performance."""
        print("Running performance benchmark...")
        
        # Create dummy input
        dummy_input = torch.randn(1, 3, self.config.input_size, self.config.input_size).to(self.device)
        dummy_cell_size = torch.tensor([2], dtype=torch.long).to(self.device)
        
        # Warmup
        for _ in range(self.config.warmup_iterations):
            with torch.no_grad():
                with autocast(enabled=self.config.use_amp):
                    _ = self.model.image_to_pixel_art(dummy_input, dummy_cell_size)
        
        # Benchmark
        torch.cuda.synchronize() if self.device.type == 'cuda' else None
        start_time = time.time()
        
        for _ in range(self.config.benchmark_iterations):
            with torch.no_grad():
                with autocast(enabled=self.config.use_amp):
                    _ = self.model.image_to_pixel_art(dummy_input, dummy_cell_size)
        
        torch.cuda.synchronize() if self.device.type == 'cuda' else None
        end_time = time.time()
        
        # Calculate metrics
        total_time = end_time - start_time
        avg_time = total_time / self.config.benchmark_iterations
        fps = 1.0 / avg_time
        
        benchmark_result = {
            'average_inference_time_ms': avg_time * 1000,
            'fps': fps,
            'total_benchmark_time_s': total_time,
            'iterations': self.config.benchmark_iterations,
            'device': str(self.device),
            'mixed_precision': self.config.use_amp
        }
        
        print(f"Benchmark results:")
        print(f"  Average inference time: {avg_time * 1000:.2f} ms")
        print(f"  FPS: {fps:.2f}")
        print(f"  Device: {self.device}")
        
        return benchmark_result

class InteractiveDemo:
    """Interactive demo interface for pixelization."""
    
    def __init__(self, inference_engine: PixelizationInference):
        self.inference = inference_engine
        
    def create_demo_ui(self, demo_dir: str = "demo_output"):
        """Create demo interface with sample images."""
        demo_path = Path(demo_dir)
        demo_path.mkdir(exist_ok=True)
        
        print(f"Creating demo in {demo_path}")
        
        # Create sample images if they don't exist
        sample_dir = demo_path / "samples"
        sample_dir.mkdir(exist_ok=True)
        
        self._create_sample_images(sample_dir)
        
        # Process samples with different cell sizes
        sample_files = list(sample_dir.glob("*.png"))
        
        if sample_files:
            print("Processing demo samples...")
            
            results_dir = demo_path / "results"
            results_dir.mkdir(exist_ok=True)
            
            for img_path in sample_files[:3]:  # Process first 3 samples
                img_name = img_path.stem
                
                for cell_size in [2, 4, 6, 8]:
                    pixelized = self.inference.pixelize_image(str(img_path), cell_size)
                    
                    output_path = results_dir / f"{img_name}_cell_{cell_size}x.png"
                    pixelized.save(output_path)
            
            print(f"Demo samples processed and saved to {results_dir}")
        
        # Create comparison grid
        self._create_demo_comparison(demo_path)
    
    def _create_sample_images(self, sample_dir: Path):
        """Create sample images for demo."""
        if len(list(sample_dir.glob("*.png"))) > 0:
            return  # Samples already exist
        
        print("Creating sample images...")
        
        # Sample 1: Gradient pattern
        img = Image.new('RGB', (128, 128))
        draw = ImageDraw.Draw(img)
        
        for i in range(128):
            color = int(255 * i / 127)
            draw.line([(i, 0), (i, 127)], fill=(color, 100, 255-color))
        
        img.save(sample_dir / "gradient_sample.png")
        
        # Sample 2: Geometric pattern
        img = Image.new('RGB', (128, 128), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw circles
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
        for i, color in enumerate(colors):
            x = (i % 2) * 64 + 32
            y = (i // 2) * 64 + 32
            draw.ellipse([x-20, y-20, x+20, y+20], fill=color)
        
        img.save(sample_dir / "geometric_sample.png")
        
        # Sample 3: Text pattern
        img = Image.new('RGB', (128, 128), color='lightblue')
        draw = ImageDraw.Draw(img)
        
        try:
            # Try to use a font, fall back to default if not available
            font = ImageFont.load_default()
        except:
            font = None
        
        draw.text((20, 50), "PIXEL", fill='black', font=font)
        draw.text((30, 70), "ART", fill='red', font=font)
        
        img.save(sample_dir / "text_sample.png")
        
        print("Sample images created")
    
    def _create_demo_comparison(self, demo_path: Path):
        """Create comparison visualization for demo."""
        sample_dir = demo_path / "samples"
        results_dir = demo_path / "results"
        
        sample_files = list(sample_dir.glob("*.png"))[:3]
        
        if not sample_files:
            return
        
        fig, axes = plt.subplots(len(sample_files), 5, figsize=(15, len(sample_files) * 3))
        
        if len(sample_files) == 1:
            axes = axes.reshape(1, -1)
        
        for i, img_path in enumerate(sample_files):
            img_name = img_path.stem
            
            # Original
            original = Image.open(img_path)
            axes[i, 0].imshow(original)
            axes[i, 0].set_title(f"Original\n{img_name}")
            axes[i, 0].axis('off')
            
            # Pixelized versions
            for j, cell_size in enumerate([2, 4, 6, 8]):
                result_path = results_dir / f"{img_name}_cell_{cell_size}x.png"
                
                if result_path.exists():
                    pixelized = Image.open(result_path)
                    axes[i, j+1].imshow(pixelized)
                    axes[i, j+1].set_title(f"Cell {cell_size}x")
                    axes[i, j+1].axis('off')
        
        plt.tight_layout()
        plt.savefig(demo_path / "demo_comparison.png", dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"Demo comparison saved to {demo_path / 'demo_comparison.png'}")

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Inference and Evaluation")
    print("=" * 60)
    
    # Configuration
    config = InferenceConfig(
        model_path="training_output/best_model.pth",  # Update with actual path
        device='cuda' if torch.cuda.is_available() else 'cpu',
        input_size=256,
        batch_size=4,
        use_amp=True
    )
    
    print(f"Inference configuration:")
    print(f"  Device: {config.device}")
    print(f"  Model path: {config.model_path}")
    print(f"  Input size: {config.input_size}")
    print(f"  Batch size: {config.batch_size}")
    print(f"  Cell sizes: {config.cell_sizes}")
    print()
    
    # Check if model exists
    if not os.path.exists(config.model_path):
        print(f"Warning: Model not found at {config.model_path}")
        print("Creating dummy model for testing...")
        
        # Create dummy model for testing
        os.makedirs("training_output", exist_ok=True)
        
        dummy_model = PixelizationNetwork()
        dummy_checkpoint = {
            'pixelization_net': dummy_model.state_dict(),
            'epoch': 100,
            'config': {},
            'data_config': {}
        }
        
        torch.save(dummy_checkpoint, config.model_path)
        print(f"Dummy model saved to {config.model_path}")
    
    try:
        # Initialize inference engine
        print("Initializing inference engine...")
        inference = PixelizationInference(config)
        
        print("Inference engine initialized successfully!")
        
        # Test performance benchmark
        print("\nRunning performance benchmark...")
        benchmark_results = inference.benchmark_performance()
        
        print(f"Benchmark completed:")
        print(f"  Average inference time: {benchmark_results['average_inference_time_ms']:.2f} ms")
        print(f"  FPS: {benchmark_results['fps']:.2f}")
        
        # Create interactive demo
        print("\nCreating interactive demo...")
        demo = InteractiveDemo(inference)
        demo.create_demo_ui("demo_output")
        
        print("Demo created successfully!")
        
        # Test single image pixelization (if sample exists)
        sample_path = "demo_output/samples/gradient_sample.png"
        if os.path.exists(sample_path):
            print(f"\nTesting single image pixelization...")
            
            for cell_size in [2, 4, 8]:
                pixelized = inference.pixelize_image(sample_path, cell_size)
                output_path = f"demo_output/test_output_cell_{cell_size}x.png"
                pixelized.save(output_path)
                print(f"  Cell size {cell_size}x saved to {output_path}")
        
        print("\nInference system ready!")
        print("Available methods:")
        print("  - pixelize_image(): Single image pixelization")
        print("  - pixelize_batch(): Batch processing")
        print("  - process_video(): Video frame-by-frame processing")
        print("  - evaluate_quality(): Comprehensive quality evaluation")
        print("  - benchmark_performance(): Performance testing")
        
    except Exception as e:
        print(f"Error during inference initialization: {e}")
        import traceback
        traceback.print_exc()
        
    print("\nInference system test completed!")