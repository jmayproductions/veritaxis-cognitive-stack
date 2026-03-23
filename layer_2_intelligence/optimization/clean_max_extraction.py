#!/usr/bin/env python3
"""
Complete Maximum Extraction Training for 1 Pixel Movement Tutorial
"""

import os
import torch
import torch.nn as nn
from PIL import Image
import numpy as np
from pathlib import Path
import json
from tqdm import tqdm
import time

print("1 Pixel Movement LoRA - Maximum Extraction")
print("=" * 60)

# Initialize
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
output_dir = Path("lora_output")
output_dir.mkdir(exist_ok=True)

print(f"Device: {device}")
if device.type == 'cuda':
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f}GB")

# Load tutorial GIF
gif_path = "training_gifs/06_tutorials_docs/1 Pixel Movement.gif"
print(f"\nLoading tutorial: {gif_path}")

gif = Image.open(gif_path)
frames = []

for frame_idx in range(gif.n_frames):
    gif.seek(frame_idx)
    frame = gif.convert('RGBA')
    frames.append(np.array(frame))

print(f"Loaded {len(frames)} frames from tutorial")

# Extract pixel movements
movements = []
print(f"\nAnalyzing pixel movements...")

for i in range(1, len(frames)):
    prev_frame = frames[i-1]
    curr_frame = frames[i]
    
    # Calculate frame difference
    diff = np.abs(curr_frame.astype(int) - prev_frame.astype(int))
    movement_mask = np.sum(diff, axis=2) > 10
    
    # Find movement regions
    movement_coords = np.where(movement_mask)
    
    if len(movement_coords[0]) > 0:
        movements.append({
            'frame': i,
            'movement_pixels': len(movement_coords[0]),
            'movement_area': movement_mask.sum(),
            'diff_image': diff
        })

print(f"Found {len(movements)} movement frames")

# Generate maximum variations
variations = []
print(f"\nGenerating maximum variations...")

# Original frames
for i, frame in enumerate(frames):
    variations.append({
        'type': 'original',
        'frame_idx': i,
        'image': frame,
        'description': f'Original frame {i}'
    })

# Frame interpolations
for i in range(len(frames) - 1):
    alpha = 0.5
    interp = (frames[i] * (1-alpha) + frames[i+1] * alpha).astype(np.uint8)
    variations.append({
        'type': 'interpolation',
        'frame_idx': i,
        'image': interp,
        'description': f'Interpolated between frames {i} and {i+1}'
    })

# Movement emphasis (limit to first 5)
for mov in movements[:5]:
    frame_idx = mov['frame']
    emphasized = frames[frame_idx].copy()
    
    # Emphasize changed areas
    diff_mask = mov['diff_image'] > 20
    emphasized[diff_mask] = np.minimum(emphasized[diff_mask] + 30, 255)
    
    variations.append({
        'type': 'movement_emphasis',
        'frame_idx': frame_idx,
        'image': emphasized,
        'description': f'Movement emphasized frame {frame_idx}'
    })

print(f"Generated {len(variations)} training variations")

# Simple LoRA Layer
class SimpleLoRALayer(nn.Module):
    def __init__(self, in_features, out_features, rank=8):
        super().__init__()
        self.rank = rank
        self.lora_A = nn.Linear(in_features, rank, bias=False)
        self.lora_B = nn.Linear(rank, out_features, bias=False)
        self.scaling = 1.0 / rank
        
        nn.init.kaiming_uniform_(self.lora_A.weight)
        nn.init.zeros_(self.lora_B.weight)
    
    def forward(self, x):
        return self.lora_B(self.lora_A(x)) * self.scaling

# Create model
print(f"\nCreating LoRA model...")
model = nn.Sequential(
    nn.Linear(256, 128),
    SimpleLoRALayer(128, 64, rank=8),
    nn.ReLU(),
    SimpleLoRALayer(64, 32, rank=4),
    nn.ReLU(),
    nn.Linear(32, 256)
).to(device)

total_params = sum(p.numel() for p in model.parameters())
print(f"Model created with {total_params:,} parameters")

# Prepare training data
print(f"\nPreparing training data...")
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
            
            if patch_flat.shape[0] >= 256:
                # Take first 256 features
                patch_input = patch_flat[:256]
                training_data.append(patch_input)

if training_data:
    data_tensor = torch.stack(training_data).to(device)
    print(f"Training dataset: {data_tensor.shape}")
    
    # Training
    print(f"\nTraining LoRA...")
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.MSELoss()
    
    model.train()
    epochs = 20
    batch_size = min(64, len(data_tensor))
    
    for epoch in range(epochs):
        epoch_loss = 0
        num_batches = len(data_tensor) // batch_size
        
        with tqdm(range(num_batches), desc=f'Epoch {epoch+1}/{epochs}') as pbar:
            for batch_idx in pbar:
                start_idx = batch_idx * batch_size
                end_idx = start_idx + batch_size
                
                batch_data = data_tensor[start_idx:end_idx]
                
                optimizer.zero_grad()
                output = model(batch_data)
                loss = criterion(output, batch_data)
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item()
                pbar.set_postfix({'loss': f'{loss.item():.4f}'})
        
        avg_loss = epoch_loss / num_batches if num_batches > 0 else 0
        print(f"Epoch {epoch+1}/{epochs}, Average Loss: {avg_loss:.4f}")
    
    # Save results
    print(f"\nSaving results...")
    
    # Save model
    model_path = output_dir / "pixel_movement_lora.pth"
    torch.save(model.state_dict(), model_path)
    
    # Save training info
    info = {
        'tutorial_gif': '1 Pixel Movement.gif',
        'total_variations': len(variations),
        'training_samples': len(training_data),
        'device': str(device),
        'model_parameters': total_params,
        'epochs': epochs,
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }
    
    info_path = output_dir / "training_info.json"
    with open(info_path, 'w') as f:
        json.dump(info, f, indent=2)
    
    # Save sample variations
    samples_dir = output_dir / "samples"
    samples_dir.mkdir(exist_ok=True)
    
    for i, var in enumerate(variations[:10]):
        img = Image.fromarray(var['image'])
        img.save(samples_dir / f"sample_{i:03d}_{var['type']}.png")
    
    print(f"\nMaximum Extraction Complete!")
    print(f"Results saved to: {output_dir}")
    print(f"Extracted {len(variations)} variations from single tutorial")
    print(f"Created {len(training_data)} training samples")
    print(f"Device used: {device}")
    
    if device.type == 'cuda':
        print(f"GPU Memory used: {torch.cuda.memory_allocated() / 1e9:.2f}GB")
        
else:
    print("No training data generated")

print("Training complete!")