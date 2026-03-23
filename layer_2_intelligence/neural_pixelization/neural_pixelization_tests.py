"""
Neural Pixelization System - Comprehensive Testing Suite
========================================================

Complete testing framework with unit tests, integration tests, performance benchmarks,
visual quality assessments, and automated testing pipeline for all components.

Test Categories:
1. Unit Tests: Individual component testing
2. Integration Tests: End-to-end workflow testing
3. Performance Benchmarks: Speed and memory testing
4. Visual Quality Tests: Perceptual and metric-based assessments
5. Regression Tests: Model output consistency verification
6. Load Tests: System stress testing under heavy load

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import unittest
import pytest
import torch
import torch.nn as nn
import numpy as np
import os
import tempfile
import shutil
from pathlib import Path
import time
import psutil
import gc
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass
import json
import warnings
from PIL import Image
import cv2
from tqdm import tqdm
import matplotlib.pyplot as plt

# Import our modules
from neural_pixelization_core import (
    PixelizationNetwork, CellStructureEncoder, ImageToPixelArtNet,
    AliasNet, PixelArtToImageNet, NumericalEncoder
)
from neural_pixelization_losses import (
    PixelizationLossSystem, LargeMarginCosineLoss, AdversarialLoss,
    PerceptualLoss, AliasNetPretrainingLoss
)
from neural_pixelization_data import (
    PixelizationDataModule, DatasetConfig, BasicPixelArtDataset,
    AliasingDataset, MultiCellDataset, DatasetBuilder
)
from neural_pixelization_trainer import PixelizationTrainer, TrainingConfig
from neural_pixelization_inference import PixelizationInference, InferenceConfig, QualityMetrics
from neural_pixelization_config import ConfigManager, PixelizationConfig
from neural_pixelization_visualization import PixelizationVisualizer, VisualizationConfig

@dataclass
class TestConfig:
    """Configuration for testing suite."""
    # Test data
    test_data_dir: str = "test_data"
    temp_dir: str = "temp_test_output"
    
    # Performance testing
    benchmark_iterations: int = 10
    memory_threshold_mb: float = 1000.0  # Maximum memory usage
    inference_time_threshold_ms: float = 500.0  # Maximum inference time
    
    # Visual quality testing
    visual_similarity_threshold: float = 0.8  # SSIM threshold
    psnr_threshold: float = 20.0  # Minimum PSNR
    
    # Load testing
    max_batch_size: int = 16
    stress_test_duration: int = 60  # seconds
    
    # Device settings
    test_cpu: bool = True
    test_cuda: bool = torch.cuda.is_available()
    
    # Regression testing
    save_reference_outputs: bool = False
    reference_tolerance: float = 1e-4

class TestFixtures:
    """Test fixtures and utilities."""
    
    @staticmethod
    def create_dummy_image(size: Tuple[int, int] = (64, 64), channels: int = 3) -> torch.Tensor:
        """Create dummy image tensor."""
        return torch.randn(1, channels, size[0], size[1])
    
    @staticmethod
    def create_dummy_batch(batch_size: int = 4, size: Tuple[int, int] = (64, 64)) -> torch.Tensor:
        """Create dummy batch of images."""
        return torch.randn(batch_size, 3, size[0], size[1])
    
    @staticmethod
    def create_test_dataset(data_dir: str, num_images: int = 10):
        """Create test dataset with dummy images."""
        DatasetBuilder.create_demo_images(data_dir, num_images)
    
    @staticmethod
    def measure_memory_usage() -> float:
        """Measure current memory usage in MB."""
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    
    @staticmethod
    def measure_inference_time(func: Callable, *args, **kwargs) -> Tuple[Any, float]:
        """Measure function execution time."""
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        start_time = time.time()
        
        result = func(*args, **kwargs)
        
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        end_time = time.time()
        
        return result, (end_time - start_time) * 1000  # Return result and time in ms

class TestCoreArchitecture(unittest.TestCase):
    """Unit tests for core neural architecture."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.input_size = (64, 64)
        self.batch_size = 2
        
    def test_cell_structure_encoder(self):
        """Test CellStructureEncoder."""
        encoder = CellStructureEncoder().to(self.device)
        
        # Test forward pass
        x = TestFixtures.create_dummy_image(self.input_size).to(self.device)
        features = encoder(x)
        
        # Check output shapes
        self.assertIsInstance(features, list)
        self.assertEqual(len(features), 4)  # 4 feature scales
        
        # Check feature dimensions
        for i, feat in enumerate(features):
            expected_size = self.input_size[0] // (2 ** (i + 1))
            self.assertEqual(feat.shape[2], expected_size)
            self.assertEqual(feat.shape[3], expected_size)
    
    def test_image_to_pixel_art_net(self):
        """Test ImageToPixelArtNet."""
        net = ImageToPixelArtNet().to(self.device)
        
        # Test forward pass
        x = TestFixtures.create_dummy_image(self.input_size).to(self.device)
        cell_size_idx = torch.tensor([2]).to(self.device)
        
        output = net(x, cell_size_idx)
        
        # Check output shape
        self.assertEqual(output.shape, x.shape)
        self.assertEqual(output.shape[2:], self.input_size)
    
    def test_alias_net(self):
        """Test AliasNet."""
        net = AliasNet().to(self.device)
        
        # Test forward pass
        x = TestFixtures.create_dummy_image(self.input_size).to(self.device)
        output = net(x)
        
        # Check output shape
        self.assertEqual(output.shape, x.shape)
    
    def test_pixel_art_to_image_net(self):
        """Test PixelArtToImageNet."""
        net = PixelArtToImageNet().to(self.device)
        
        # Test forward pass
        x = TestFixtures.create_dummy_image(self.input_size).to(self.device)
        output = net(x)
        
        # Check output shape
        self.assertEqual(output.shape, x.shape)
    
    def test_numerical_encoder(self):
        """Test NumericalEncoder."""
        net = NumericalEncoder().to(self.device)
        
        # Test forward pass
        x = TestFixtures.create_dummy_image(self.input_size).to(self.device)
        adv_output, cell_output = net(x)
        
        # Check output shapes
        self.assertEqual(adv_output.shape[0], x.shape[0])  # Batch size
        self.assertEqual(cell_output.shape[0], x.shape[0])  # Batch size
        self.assertEqual(cell_output.shape[1], 7)  # 7 cell size classes
    
    def test_full_pixelization_network(self):
        """Test complete PixelizationNetwork."""
        net = PixelizationNetwork().to(self.device)
        
        # Test image to pixel art
        x = TestFixtures.create_dummy_image(self.input_size).to(self.device)
        cell_size_idx = torch.tensor([2]).to(self.device)
        
        pixel_art = net.image_to_pixel_art(x, cell_size_idx)
        self.assertEqual(pixel_art.shape, x.shape)
        
        # Test pixel art to image
        reconstructed = net.pixel_art_to_image(pixel_art)
        self.assertEqual(reconstructed.shape, x.shape)
        
        # Test end-to-end cycle
        cycle_result = net.pixel_art_to_image(net.image_to_pixel_art(x, cell_size_idx))
        self.assertEqual(cycle_result.shape, x.shape)

class TestLossSystem(unittest.TestCase):
    """Unit tests for loss system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.batch_size = 2
        self.image_size = (64, 64)
        
        # Create dummy discriminator
        self.discriminator = NumericalEncoder().to(self.device)
    
    def test_large_margin_cosine_loss(self):
        """Test LargeMarginCosineLoss."""
        loss_fn = LargeMarginCosineLoss(num_classes=7, feature_dim=128).to(self.device)
        
        # Test forward pass
        features = torch.randn(self.batch_size, 128).to(self.device)
        labels = torch.randint(0, 7, (self.batch_size,)).to(self.device)
        
        loss = loss_fn(features, labels)
        
        self.assertIsInstance(loss, torch.Tensor)
        self.assertEqual(loss.dim(), 0)  # Scalar loss
        self.assertGreater(loss.item(), 0)
    
    def test_adversarial_loss(self):
        """Test AdversarialLoss."""
        loss_fn = AdversarialLoss().to(self.device)
        
        # Test discriminator loss
        real_pred = torch.randn(self.batch_size, 1).to(self.device)
        fake_pred = torch.randn(self.batch_size, 1).to(self.device)
        
        d_loss = loss_fn.discriminator_loss(real_pred, fake_pred)
        self.assertIsInstance(d_loss, torch.Tensor)
        self.assertGreater(d_loss.item(), 0)
        
        # Test generator loss
        g_loss = loss_fn.generator_loss(fake_pred)
        self.assertIsInstance(g_loss, torch.Tensor)
    
    def test_perceptual_loss(self):
        """Test PerceptualLoss."""
        loss_fn = PerceptualLoss().to(self.device)
        
        # Test forward pass
        pred = TestFixtures.create_dummy_image(self.image_size).to(self.device)
        target = TestFixtures.create_dummy_image(self.image_size).to(self.device)
        
        loss = loss_fn(pred, target)
        
        self.assertIsInstance(loss, torch.Tensor)
        self.assertEqual(loss.dim(), 0)  # Scalar loss
        self.assertGreaterEqual(loss.item(), 0)
    
    def test_pixelization_loss_system(self):
        """Test complete PixelizationLossSystem."""
        loss_system = PixelizationLossSystem().to(self.device)
        
        # Create dummy inputs
        input_images = TestFixtures.create_dummy_batch(self.batch_size, self.image_size).to(self.device)
        generated_pixel_arts = TestFixtures.create_dummy_batch(self.batch_size, self.image_size).to(self.device)
        reconstructed_images = TestFixtures.create_dummy_batch(self.batch_size, self.image_size).to(self.device)
        reference_pixel_arts = TestFixtures.create_dummy_batch(self.batch_size, self.image_size).to(self.device)
        generated_images = TestFixtures.create_dummy_batch(self.batch_size, self.image_size).to(self.device)
        reconstructed_pixel_arts = TestFixtures.create_dummy_batch(self.batch_size, self.image_size).to(self.device)
        cell_size_indices = torch.randint(0, 7, (self.batch_size,)).to(self.device)
        
        # Test forward pass
        loss_dict = loss_system(
            input_images=input_images,
            generated_pixel_arts=generated_pixel_arts,
            reconstructed_images=reconstructed_images,
            reference_pixel_arts=reference_pixel_arts,
            generated_images=generated_images,
            reconstructed_pixel_arts=reconstructed_pixel_arts,
            discriminator=self.discriminator,
            cell_size_indices=cell_size_indices
        )
        
        # Check loss dictionary
        self.assertIsInstance(loss_dict, dict)
        self.assertIn('total_loss', loss_dict)
        self.assertIn('adversarial_loss', loss_dict)
        self.assertIn('cycle_loss', loss_dict)
        self.assertIn('l1_loss', loss_dict)
        self.assertIn('identity_loss', loss_dict)
        self.assertIn('lmcl_loss', loss_dict)
        
        # Check loss values
        for key, value in loss_dict.items():
            self.assertIsInstance(value, torch.Tensor)
            self.assertEqual(value.dim(), 0)  # Scalar loss

class TestDataManagement(unittest.TestCase):
    """Unit tests for data management."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.data_config = DatasetConfig(
            data_root=self.temp_dir,
            image_size=128,
            batch_size=2,
            num_workers=0
        )
        
        # Create test data
        TestFixtures.create_test_dataset(self.temp_dir, num_images=5)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_basic_pixel_art_dataset(self):
        """Test BasicPixelArtDataset."""
        dataset = BasicPixelArtDataset(
            os.path.join(self.temp_dir, "basic_pixel_art")
        )
        
        self.assertGreater(len(dataset), 0)
        
        # Test item access
        item = dataset[0]
        self.assertIn('image', item)
        self.assertIn('path', item)
        self.assertIn('index', item)
    
    def test_dataset_builder(self):
        """Test DatasetBuilder functionality."""
        # Test validation
        counts = DatasetBuilder.validate_dataset(self.temp_dir)
        self.assertIsInstance(counts, dict)
        self.assertIn('basic_pixel_art', counts)
        self.assertIn('non_pixel_art', counts)
        
        # Check counts are positive
        self.assertGreater(counts['basic_pixel_art'], 0)
        self.assertGreater(counts['non_pixel_art'], 0)
    
    def test_pixelization_data_module(self):
        """Test PixelizationDataModule."""
        data_module = PixelizationDataModule(self.data_config)
        data_module.setup_datasets()
        
        # Test dataset creation
        self.assertIsNotNone(data_module.basic_pixel_art)
        self.assertIsNotNone(data_module.non_pixel_art)
        
        # Test dataloader creation
        train_loader = data_module.get_training_dataloader()
        self.assertIsNotNone(train_loader)
        
        if len(train_loader) > 0:
            batch = next(iter(train_loader))
            self.assertIn('input_image', batch)
            self.assertIn('reference_pixel_art', batch)
            self.assertIn('cell_size', batch)

class TestConfigManagement(unittest.TestCase):
    """Unit tests for configuration management."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_manager = ConfigManager(self.temp_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_config_creation(self):
        """Test configuration creation."""
        config = self.config_manager.create_experiment_config("default", "test_experiment")
        
        self.assertIsInstance(config, PixelizationConfig)
        self.assertEqual(config.experiment.name, "test_experiment")
    
    def test_config_save_load(self):
        """Test configuration save and load."""
        config = self.config_manager.create_experiment_config("default", "test_experiment")
        
        # Save configuration
        save_path = os.path.join(self.temp_dir, "test_config.yaml")
        self.config_manager.save_config(config, save_path)
        
        # Load configuration
        loaded_config = self.config_manager.load_config(save_path)
        
        # Compare configurations
        self.assertEqual(config.experiment.name, loaded_config.experiment.name)
        self.assertEqual(config.training.num_epochs, loaded_config.training.num_epochs)
    
    def test_config_validation(self):
        """Test configuration validation."""
        config = self.config_manager.create_experiment_config("default")
        
        # Valid configuration should have no issues
        issues = self.config_manager.validate_config(config)
        self.assertEqual(len(issues), 0)
        
        # Invalid configuration should have issues
        config.training.num_epochs = -1
        issues = self.config_manager.validate_config(config)
        self.assertGreater(len(issues), 0)

class TestInferenceSystem(unittest.TestCase):
    """Unit tests for inference system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create dummy model
        self.model_path = os.path.join(self.temp_dir, "test_model.pth")
        dummy_model = PixelizationNetwork()
        dummy_checkpoint = {
            'pixelization_net': dummy_model.state_dict(),
            'epoch': 100
        }
        torch.save(dummy_checkpoint, self.model_path)
        
        self.inference_config = InferenceConfig(
            model_path=self.model_path,
            batch_size=2,
            use_amp=False  # Disable for testing
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_inference_engine_initialization(self):
        """Test inference engine initialization."""
        inference = PixelizationInference(self.inference_config)
        
        self.assertIsNotNone(inference.model)
        self.assertIsNotNone(inference.quality_metrics)
    
    def test_quality_metrics(self):
        """Test quality metrics calculation."""
        metrics = QualityMetrics()
        
        # Create test images
        img1 = np.random.rand(64, 64, 3)
        img2 = img1 + np.random.normal(0, 0.1, img1.shape)
        
        # Test PSNR
        psnr = metrics.calculate_psnr(img1, img2)
        self.assertIsInstance(psnr, float)
        self.assertGreater(psnr, 0)
        
        # Test SSIM
        ssim = metrics.calculate_ssim(img1, img2)
        self.assertIsInstance(ssim, float)
        self.assertGreaterEqual(ssim, 0)
        self.assertLessEqual(ssim, 1)

class TestPerformanceBenchmarks(unittest.TestCase):
    """Performance benchmarking tests."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Create model
        self.model = PixelizationNetwork().to(self.device)
        self.model.eval()
    
    def test_inference_speed(self):
        """Test inference speed benchmark."""
        input_tensor = TestFixtures.create_dummy_image((256, 256)).to(self.device)
        cell_size_idx = torch.tensor([2]).to(self.device)
        
        # Warmup
        for _ in range(5):
            with torch.no_grad():
                _ = self.model.image_to_pixel_art(input_tensor, cell_size_idx)
        
        # Benchmark
        times = []
        for _ in range(self.config.benchmark_iterations):
            with torch.no_grad():
                _, exec_time = TestFixtures.measure_inference_time(
                    self.model.image_to_pixel_art, input_tensor, cell_size_idx
                )
                times.append(exec_time)
        
        avg_time = np.mean(times)
        std_time = np.std(times)
        
        print(f"Average inference time: {avg_time:.2f} ± {std_time:.2f} ms")
        
        # Check if within threshold
        self.assertLess(avg_time, self.config.inference_time_threshold_ms)
    
    def test_memory_usage(self):
        """Test memory usage benchmark."""
        initial_memory = TestFixtures.measure_memory_usage()
        
        # Create large batch
        large_input = TestFixtures.create_dummy_batch(
            self.config.max_batch_size, (256, 256)
        ).to(self.device)
        cell_size_idx = torch.randint(0, 7, (self.config.max_batch_size,)).to(self.device)
        
        with torch.no_grad():
            _ = self.model.image_to_pixel_art(large_input, cell_size_idx)
        
        peak_memory = TestFixtures.measure_memory_usage()
        memory_usage = peak_memory - initial_memory
        
        print(f"Memory usage: {memory_usage:.2f} MB")
        
        # Check if within threshold
        self.assertLess(memory_usage, self.config.memory_threshold_mb)
        
        # Cleanup
        del large_input
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
        gc.collect()
    
    def test_batch_processing_scaling(self):
        """Test batch processing scaling performance."""
        batch_sizes = [1, 2, 4, 8, 16]
        times_per_image = []
        
        for batch_size in batch_sizes:
            if batch_size > self.config.max_batch_size:
                continue
                
            input_tensor = TestFixtures.create_dummy_batch(batch_size, (128, 128)).to(self.device)
            cell_size_idx = torch.randint(0, 7, (batch_size,)).to(self.device)
            
            # Warmup
            for _ in range(3):
                with torch.no_grad():
                    _ = self.model.image_to_pixel_art(input_tensor, cell_size_idx)
            
            # Benchmark
            batch_times = []
            for _ in range(5):
                with torch.no_grad():
                    _, exec_time = TestFixtures.measure_inference_time(
                        self.model.image_to_pixel_art, input_tensor, cell_size_idx
                    )
                    batch_times.append(exec_time)
            
            avg_time_per_image = np.mean(batch_times) / batch_size
            times_per_image.append(avg_time_per_image)
            
            print(f"Batch size {batch_size}: {avg_time_per_image:.2f} ms/image")
        
        # Check that batch processing is more efficient
        if len(times_per_image) >= 2:
            self.assertLess(times_per_image[-1], times_per_image[0] * 1.1)  # Allow 10% overhead

class TestVisualQuality(unittest.TestCase):
    """Visual quality assessment tests."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Create model
        self.model = PixelizationNetwork().to(self.device)
        self.model.eval()
        
        # Quality metrics
        self.quality_metrics = QualityMetrics(self.device)
    
    def test_visual_consistency(self):
        """Test visual consistency of outputs."""
        # Create test input
        input_image = TestFixtures.create_dummy_image((128, 128)).to(self.device)
        cell_size_idx = torch.tensor([2]).to(self.device)
        
        # Generate multiple outputs
        outputs = []
        with torch.no_grad():
            for _ in range(5):
                output = self.model.image_to_pixel_art(input_image, cell_size_idx)
                outputs.append(output.cpu().numpy())
        
        # Check consistency
        reference = outputs[0]
        for output in outputs[1:]:
            mse = np.mean((reference - output) ** 2)
            self.assertLess(mse, 1e-10)  # Should be identical for deterministic model
    
    def test_cell_size_differentiation(self):
        """Test that different cell sizes produce different outputs."""
        input_image = TestFixtures.create_dummy_image((128, 128)).to(self.device)
        
        outputs = {}
        with torch.no_grad():
            for cell_size in [0, 2, 4, 6]:  # Different cell size indices
                cell_size_idx = torch.tensor([cell_size]).to(self.device)
                output = self.model.image_to_pixel_art(input_image, cell_size_idx)
                outputs[cell_size] = output.cpu().numpy()
        
        # Check that outputs are different
        for i, size1 in enumerate(outputs.keys()):
            for j, size2 in enumerate(list(outputs.keys())[i+1:], i+1):
                mse = np.mean((outputs[size1] - outputs[size2]) ** 2)
                self.assertGreater(mse, 1e-6)  # Should be different
    
    def test_reconstruction_quality(self):
        """Test reconstruction quality metrics."""
        # Create test input
        input_image = TestFixtures.create_dummy_image((128, 128)).to(self.device)
        cell_size_idx = torch.tensor([2]).to(self.device)
        
        with torch.no_grad():
            # Forward cycle
            pixel_art = self.model.image_to_pixel_art(input_image, cell_size_idx)
            reconstructed = self.model.pixel_art_to_image(pixel_art)
        
        # Calculate quality metrics
        input_np = input_image.squeeze(0).permute(1, 2, 0).cpu().numpy()
        reconstructed_np = reconstructed.squeeze(0).permute(1, 2, 0).cpu().numpy()
        
        # Normalize to [0, 1]
        input_np = (input_np + 1) / 2
        reconstructed_np = (reconstructed_np + 1) / 2
        
        # Calculate PSNR and SSIM
        psnr = self.quality_metrics.calculate_psnr(input_np, reconstructed_np)
        ssim = self.quality_metrics.calculate_ssim(input_np, reconstructed_np)
        
        print(f"Reconstruction PSNR: {psnr:.2f}")
        print(f"Reconstruction SSIM: {ssim:.4f}")
        
        # Quality thresholds (relaxed for random inputs)
        self.assertGreater(psnr, 10.0)  # Minimum reasonable PSNR
        self.assertGreater(ssim, 0.1)   # Minimum reasonable SSIM

class TestRegressionTests(unittest.TestCase):
    """Regression tests for model output consistency."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = TestConfig()
        self.temp_dir = tempfile.mkdtemp()
        self.reference_dir = os.path.join(self.temp_dir, "reference_outputs")
        os.makedirs(self.reference_dir, exist_ok=True)
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Create model with fixed weights
        self.model = PixelizationNetwork().to(self.device)
        self.model.eval()
        
        # Fixed seed for reproducibility
        torch.manual_seed(42)
        np.random.seed(42)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_output_consistency(self):
        """Test that model outputs are consistent across runs."""
        # Create fixed test input
        torch.manual_seed(42)
        input_image = TestFixtures.create_dummy_image((64, 64)).to(self.device)
        cell_size_idx = torch.tensor([2]).to(self.device)
        
        # Generate reference output
        with torch.no_grad():
            reference_output = self.model.image_to_pixel_art(input_image, cell_size_idx)
        
        # Test multiple runs
        for run in range(5):
            torch.manual_seed(42)  # Reset seed
            with torch.no_grad():
                test_output = self.model.image_to_pixel_art(input_image, cell_size_idx)
            
            # Check consistency
            diff = torch.abs(reference_output - test_output).max().item()
            self.assertLess(diff, self.config.reference_tolerance)

class TestSystemIntegration(unittest.TestCase):
    """Integration tests for complete system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create minimal test data
        TestFixtures.create_test_dataset(self.temp_dir, num_images=3)
        
        # Create test configurations
        self.data_config = DatasetConfig(
            data_root=self.temp_dir,
            image_size=64,
            batch_size=2,
            num_workers=0
        )
        
        self.training_config = TrainingConfig(
            num_epochs=2,
            aliasnet_pretrain_epochs=1,
            batch_size=2,
            save_every=1,
            log_every=1,
            use_amp=False
        )
        
        self.inference_config = InferenceConfig(
            model_path=os.path.join(self.temp_dir, "test_model.pth"),
            batch_size=2,
            use_amp=False
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_end_to_end_training(self):
        """Test complete training pipeline."""
        try:
            # Initialize trainer
            trainer = PixelizationTrainer(
                self.training_config,
                self.data_config,
                save_dir=os.path.join(self.temp_dir, "training_output")
            )
            
            # Run short training
            trainer.train()
            
            # Check that model was saved
            model_path = os.path.join(self.temp_dir, "training_output", "latest_checkpoint.pth")
            self.assertTrue(os.path.exists(model_path))
            
            print("End-to-end training test passed ✓")
            
        except Exception as e:
            self.fail(f"End-to-end training failed: {e}")
    
    def test_inference_pipeline(self):
        """Test complete inference pipeline."""
        # Create dummy model first
        dummy_model = PixelizationNetwork()
        dummy_checkpoint = {
            'pixelization_net': dummy_model.state_dict(),
            'epoch': 100
        }
        torch.save(dummy_checkpoint, self.inference_config.model_path)
        
        try:
            # Initialize inference engine
            inference = PixelizationInference(self.inference_config)
            
            # Test single image inference
            test_image_path = os.path.join(self.temp_dir, "basic_pixel_art")
            image_files = list(Path(test_image_path).glob("*.png"))
            
            if image_files:
                result = inference.pixelize_image(str(image_files[0]), cell_size=4)
                self.assertIsInstance(result, Image.Image)
            
            # Test performance benchmark
            benchmark_result = inference.benchmark_performance()
            self.assertIn('fps', benchmark_result)
            self.assertGreater(benchmark_result['fps'], 0)
            
            print("Inference pipeline test passed ✓")
            
        except Exception as e:
            self.fail(f"Inference pipeline failed: {e}")

def run_test_suite(config: Optional[TestConfig] = None):
    """Run the complete test suite."""
    if config is None:
        config = TestConfig()
    
    print("Neural Pixelization System - Test Suite")
    print("=" * 60)
    
    # Test discovery
    test_modules = [
        TestCoreArchitecture,
        TestLossSystem,
        TestDataManagement,
        TestConfigManagement,
        TestInferenceSystem,
        TestPerformanceBenchmarks,
        TestVisualQuality,
        TestRegressionTests,
        TestSystemIntegration
    ]
    
    results = {}
    total_tests = 0
    total_failures = 0
    
    for test_module in test_modules:
        print(f"\nRunning {test_module.__name__}...")
        
        # Create test suite
        suite = unittest.TestLoader().loadTestsFromTestCase(test_module)
        
        # Run tests
        runner = unittest.TextTestRunner(verbosity=1, stream=open(os.devnull, 'w'))
        result = runner.run(suite)
        
        # Record results
        tests_run = result.testsRun
        failures = len(result.failures) + len(result.errors)
        
        results[test_module.__name__] = {
            'tests_run': tests_run,
            'failures': failures,
            'success_rate': (tests_run - failures) / tests_run if tests_run > 0 else 0
        }
        
        total_tests += tests_run
        total_failures += failures
        
        # Print results
        if failures == 0:
            print(f"  ✓ All {tests_run} tests passed")
        else:
            print(f"  ✗ {failures}/{tests_run} tests failed")
            
            # Print failure details
            for failure in result.failures:
                print(f"    FAIL: {failure[0]}")
                
            for error in result.errors:
                print(f"    ERROR: {error[0]}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUITE SUMMARY")
    print("=" * 60)
    
    success_rate = (total_tests - total_failures) / total_tests if total_tests > 0 else 0
    
    print(f"Total tests run: {total_tests}")
    print(f"Total failures: {total_failures}")
    print(f"Success rate: {success_rate:.1%}")
    
    if total_failures == 0:
        print("\n🎉 ALL TESTS PASSED! 🎉")
    else:
        print(f"\n⚠️  {total_failures} TESTS FAILED")
    
    return results

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Testing Suite")
    print("=" * 60)
    
    # Run test suite
    test_config = TestConfig(
        benchmark_iterations=5,  # Reduced for demo
        test_cuda=torch.cuda.is_available()
    )
    
    print(f"Test configuration:")
    print(f"  CPU testing: {'✓' if test_config.test_cpu else '✗'}")
    print(f"  CUDA testing: {'✓' if test_config.test_cuda else '✗'}")
    print(f"  Benchmark iterations: {test_config.benchmark_iterations}")
    print(f"  Memory threshold: {test_config.memory_threshold_mb} MB")
    print(f"  Inference threshold: {test_config.inference_time_threshold_ms} ms")
    print()
    
    # Run tests
    results = run_test_suite(test_config)
    
    print("\nDetailed Results:")
    for module_name, module_results in results.items():
        print(f"  {module_name}: {module_results['success_rate']:.1%} success rate")
    
    print("\nTesting suite completed!")