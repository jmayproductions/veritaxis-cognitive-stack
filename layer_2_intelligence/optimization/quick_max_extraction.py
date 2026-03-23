#!/usr/bin/env python3
"""
Quick Maximum Extraction for 1 Pixel Movement Tutorial
Uses essential packages only for maximum extraction from single GIF
"""

import os
import torch
import torch.nn as nn
from PIL import Image, ImageDraw
import numpy as np
from pathlib import Path
import json
from tqdm import tqdm
import time

class SimpleLoRALayer(nn.Module):
    """Simplified LoRA implementation using basic PyTorch"""
    
    def __init__(self, in_features, out_features, rank=8):
        super().__init__()
        self.rank = rank
        self.lora_A = nn.Linear(in_features, rank, bias=False)
        self.lora_B = nn.Linear(rank, out_features, bias=False)
        self.scaling = 1.0 / rank
        
        # Initialize weights
        nn.init.kaiming_uniform_(self.lora_A.weight)
        nn.init.zeros_(self.lora_B.weight)
    
    def forward(self, x):
        return self.lora_B(self.lora_A(x)) * self.scaling

class PixelMovementExtractor:
    """Extract maximum learning from 1 Pixel Movement tutorial"""
    
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.output_dir = Path("lora_output")
        self.output_dir.mkdir(exist_ok=True)
        
        print(f"🎯 Device: {self.device}")
        if self.device.type == 'cuda':
            print(f"🚀 GPU: {torch.cuda.get_device_name(0)}")
            print(f"💾 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f}GB")
    
    def load_tutorial_gif(self, gif_path):
        """Load and process tutorial GIF"""
        print(f"📁 Loading: {gif_path}")
        
        try:
            gif = Image.open(gif_path)
            frames = []
            
            for frame_idx in range(gif.n_frames):
                gif.seek(frame_idx)
                frame = gif.convert('RGBA')
                frames.append(np.array(frame))
            
            print(f"✅ Loaded {len(frames)} frames from tutorial")
            return frames
            
        except Exception as e:
            print(f"❌ Error loading GIF: {e}")
            return []
    
    def extract_pixel_movements(self, frames):
        """Extract pixel-level movement patterns"""
        movements = []
        
        print("🔍 Analyzing pixel movements...")
        
        for i in range(1, len(frames)):
            prev_frame = frames[i-1]
            curr_frame = frames[i]
            
            # Calculate frame difference
            diff = np.abs(curr_frame.astype(int) - prev_frame.astype(int))
            movement_mask = np.sum(diff, axis=2) > 10  # Threshold for movement
            
            # Find movement regions
            movement_coords = np.where(movement_mask)
            
            if len(movement_coords[0]) > 0:
                movements.append({
                    'frame': i,
                    'movement_pixels': len(movement_coords[0]),
                    'movement_area': movement_mask.sum(),
                    'diff_image': diff
                })
        
        print(f"✅ Found {len(movements)} movement frames")
        return movements
    
    def generate_training_variations(self, frames):
        """Generate maximum variations from tutorial frames"""
        variations = []
        
        print("🎨 Generating maximum variations...")
        
        # Original frames
        for i, frame in enumerate(frames):
            variations.append({
                'type': 'original',
                'frame_idx': i,
                'image': frame,
                'description': f'Original frame {i}'
            })
        
        # Frame interpolations (simple)
        for i in range(len(frames) - 1):
            # Simple blend interpolation
            alpha = 0.5
            interp = (frames[i] * (1-alpha) + frames[i+1] * alpha).astype(np.uint8)
            variations.append({
                'type': 'interpolation',
                'frame_idx': i,
                'image': interp,
                'description': f'Interpolated between frames {i} and {i+1}'
            })
        
        # Movement emphasis
        movements = self.extract_pixel_movements(frames)
        for mov in movements[:5]:  # Limit to first 5 movements
            frame_idx = mov['frame']
            emphasized = frames[frame_idx].copy()
            
            # Simple emphasis by brightening changed areas
            diff_mask = mov['diff_image'] > 20
            emphasized[diff_mask] = np.minimum(emphasized[diff_mask] + 30, 255)
            
            variations.append({
                'type': 'movement_emphasis',
                'frame_idx': frame_idx,
                'image': emphasized,
                'description': f'Movement emphasized frame {frame_idx}'
            })
        
        print(f"✅ Generated {len(variations)} training variations")
        return variations
    
    def create_simple_lora_model(self):
        """Create a simple LoRA model for pixel art"""
        print("🏗️ Creating LoRA model...")
        
        # Simple model that learns pixel patterns
        model = nn.Sequential(
            nn.Linear(256, 128),  # Input: flattened 16x16 pixel patch
            SimpleLoRALayer(128, 64, rank=8),
            nn.ReLU(),
            SimpleLoRALayer(64, 32, rank=4),
            nn.ReLU(),
            nn.Linear(32, 256)  # Output: reconstructed patch
        ).to(self.device)
        
        return model
    
    def prepare_training_data(self, variations):
        """Prepare data for training"""
        print("📊 Preparing training data...")
        
        training_data = []
        
        for var in variations:
            img = var['image']
            h, w = img.shape[:2]
            
            # Extract 16x16 patches
            patch_size = 16
            for y in range(0, h - patch_size, 8):  # 8-pixel stride
                for x in range(0, w - patch_size, 8):
                    patch = img[y:y+patch_size, x:x+patch_size]
                    
                    # Convert to tensor
                    patch_tensor = torch.from_numpy(patch[:,:,:3]).float() / 255.0
                    patch_flat = patch_tensor.view(-1)
                    
                    if patch_flat.shape[0] == 768:  # 16x16x3
                        # Pad to 256 features
                        patch_input = patch_flat[:256]
                        training_data.append(patch_input)
        
        if training_data:
            data_tensor = torch.stack(training_data).to(self.device)
            print(f"✅ Created training dataset: {data_tensor.shape}")
            return data_tensor
        
        return None
    
    def train_simple_lora(self, model, data, epochs=10):
        """Simple training loop"""
        print(f"🚂 Training LoRA for {epochs} epochs...")
        
        optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
        criterion = nn.MSELoss()
        
        model.train()
        for epoch in range(epochs):
            epoch_loss = 0
            
            # Simple batch training
            batch_size = 32
            num_batches = len(data) // batch_size
            
            with tqdm(range(num_batches), desc=f'Epoch {epoch+1}') as pbar:
                for batch_idx in pbar:
                    start_idx = batch_idx * batch_size
                    end_idx = start_idx + batch_size
                    
                    batch_data = data[start_idx:end_idx]
                    
                    optimizer.zero_grad()
                    
                    # Forward pass (autoencoder style)
                    output = model(batch_data)
                    loss = criterion(output, batch_data)
                    
                    # Backward pass
                    loss.backward()
                    optimizer.step()
                    
                    epoch_loss += loss.item()
                    pbar.set_postfix({'loss': f'{loss.item():.4f}'})
            
            avg_loss = epoch_loss / num_batches
            print(f"Epoch {epoch+1}/{epochs}, Average Loss: {avg_loss:.4f}")
        
        print("✅ Training completed!")
        return model
    
    def save_model_and_results(self, model, variations):
        """Save trained model and results"""
        print("💾 Saving results...")
        
        # Save model
        model_path = self.output_dir / "pixel_movement_lora.pth"
        torch.save(model.state_dict(), model_path)
        print(f"✅ Model saved: {model_path}")
        
        # Save training info
        info = {
            'tutorial_gif': '1 Pixel Movement.gif',
            'total_variations': len(variations),
            'device': str(self.device),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        info_path = self.output_dir / "training_info.json"
        with open(info_path, 'w') as f:
            json.dump(info, f, indent=2)
        
        # Save sample variations
        samples_dir = self.output_dir / "samples"
        samples_dir.mkdir(exist_ok=True)
        
        for i, var in enumerate(variations[:10]):  # Save first 10
            img = Image.fromarray(var['image'])
            img.save(samples_dir / f"sample_{i:03d}_{var['type']}.png")
        
        print(f"✅ Results saved to: {self.output_dir}")
        return self.output_dir

def main():
    """Main execution"""
    print("🎯 1 Pixel Movement LoRA - Maximum Extraction")
    print("=" * 50)
    
    # Initialize extractor
    extractor = PixelMovementExtractor()
    
    # Find the tutorial GIF
    gif_path = Path("training_gifs/06_tutorials_docs/1 Pixel Movement.gif")
    if not gif_path.exists():
        # Try alternative locations
        alt_paths = [
            Path("sprites/training_gifs/06_tutorials_docs/1 Pixel Movement.gif"),
            Path("assets/training_gifs/06_tutorials_docs/1 Pixel Movement.gif"),
            Path("1 Pixel Movement.gif")
        ]
        
        for alt_path in alt_paths:
            if alt_path.exists():
                gif_path = alt_path
                break
        else:
            print("❌ Tutorial GIF not found!")
            print(f"   Expected: {gif_path}")
            return
    
    # Load and process tutorial
    frames = extractor.load_tutorial_gif(gif_path)
    if not frames:
        print("❌ Failed to load tutorial frames")
        return
    
    # Generate maximum variations
    variations = extractor.generate_training_variations(frames)
    
    # Prepare training data
    training_data = extractor.prepare_training_data(variations)
    if training_data is None:
        print("❌ Failed to prepare training data")
        return
    
    # Create and train model
    model = extractor.create_simple_lora_model()
    trained_model = extractor.train_simple_lora(model, training_data, epochs=20)
    
    # Save results
    output_dir = extractor.save_model_and_results(trained_model, variations)
    
    print("\n🎉 Maximum Extraction Complete!")
    print(f"📁 Results: {output_dir}")
    print(f"🎯 Extracted {len(variations)} variations from single tutorial")
    print(f"🚀 Device used: {extractor.device}")
    
    if extractor.device.type == 'cuda':
        print(f"💾 GPU Memory used: {torch.cuda.memory_allocated() / 1e9:.2f}GB")

if __name__ == "__main__":
    main()