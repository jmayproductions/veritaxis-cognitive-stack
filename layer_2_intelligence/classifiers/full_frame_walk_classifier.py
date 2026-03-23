#!/usr/bin/env python3
"""
Full Frame Walk Cycle Classifier
===============================

Extract ALL frames from the 12-frame walk cycle GIF to train on the complete
animation sequence instead of just the smart-sampled frames.
"""

import json
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from PIL import Image, ImageSequence
import numpy as np
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import cv2


class WalkCycle12CNN(nn.Module):
    """CNN for 12-frame walk cycle classification."""
    
    def __init__(self, num_classes):
        super(WalkCycle12CNN, self).__init__()
        
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        
        self.adaptive_pool = nn.AdaptiveAvgPool2d((4, 4))
        
        self.fc1 = nn.Linear(128 * 4 * 4, 256)
        self.dropout1 = nn.Dropout(0.3)
        self.fc2 = nn.Linear(256, 128)
        self.dropout2 = nn.Dropout(0.2)
        self.fc3 = nn.Linear(128, num_classes)
        
    def forward(self, x):
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.max_pool2d(x, 2)
        
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.max_pool2d(x, 2)
        
        x = F.relu(self.bn3(self.conv3(x)))
        x = self.adaptive_pool(x)
        
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout1(x)
        x = F.relu(self.fc2(x))
        x = self.dropout2(x)
        x = self.fc3(x)
        
        return x


class FullFrameDataset(Dataset):
    """Dataset for all frames from walk cycle."""
    
    def __init__(self, sprite_paths, labels, transform=None):
        self.sprite_paths = sprite_paths
        self.labels = labels
        self.transform = transform
        
    def __len__(self):
        return len(self.sprite_paths)
        
    def __getitem__(self, idx):
        image_path = self.sprite_paths[idx]
        image = Image.open(image_path).convert('RGB')
        
        # Resize to standard size
        image = image.resize((64, 64), Image.Resampling.LANCZOS)
        image = np.array(image) / 255.0
        image = torch.FloatTensor(image).permute(2, 0, 1)
        
        label = self.labels[idx]
        return image, label


class FullFrameWalkClassifier:
    """Classifier that extracts ALL frames from the walk cycle GIF."""
    
    def __init__(self, gif_path: str, output_dir: str = "full_walk_classifier"):
        self.gif_path = Path(gif_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.model = None
        self.label_encoder = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        print(f"Full Frame Walk Cycle Classifier")
        print(f"Target GIF: {self.gif_path.name}")
        print(f"Device: {self.device}")
        
    def extract_all_frames_and_sprites(self):
        """Extract ALL frames from the GIF and detect sprites in each."""
        
        if not self.gif_path.exists():
            raise FileNotFoundError(f"GIF not found: {self.gif_path}")
        
        print(f"Extracting all frames from: {self.gif_path.name}")
        
        # Open GIF and extract all frames
        with Image.open(self.gif_path) as gif:
            frames = []
            frame_count = 0
            
            for frame in ImageSequence.Iterator(gif):
                # Convert to RGB and save frame info
                frame_rgb = frame.convert('RGB')
                frames.append(frame_rgb)
                frame_count += 1
                
            print(f"Extracted {frame_count} frames from GIF")
        
        # Now detect sprites in each frame
        all_sprites = []
        sprite_labels = []
        
        for frame_idx, frame in enumerate(frames):
            print(f"Processing frame {frame_idx + 1}/{frame_count}")
            
            # Convert PIL to CV2 for sprite detection
            frame_cv = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
            
            # Simple sprite detection (you can use your existing sprite detection)
            sprites_in_frame = self.detect_sprites_in_frame(frame_cv, frame_idx)
            
            for sprite_idx, sprite_img in enumerate(sprites_in_frame):
                all_sprites.append(sprite_img)
                
                # Create labels based on the 12-frame walk cycle
                label = self.create_12_frame_label(frame_idx, frame_count)
                sprite_labels.append(label)
        
        print(f"Total sprites extracted: {len(all_sprites)}")
        print(f"Frame distribution: {Counter(sprite_labels)}")
        
        return all_sprites, sprite_labels
    
    def detect_sprites_in_frame(self, frame_cv, frame_idx):
        """Detect sprites in a single frame using basic contour detection."""
        
        # Convert to grayscale for sprite detection
        gray = cv2.cvtColor(frame_cv, cv2.COLOR_BGR2GRAY)
        
        # Threshold to find sprites (adjust based on your GIF background)
        _, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        sprites = []
        for contour in contours:
            # Filter by area
            area = cv2.contourArea(contour)
            if 100 < area < 10000:  # Adjust based on your sprite sizes
                x, y, w, h = cv2.boundingRect(contour)
                
                # Extract sprite region
                sprite_region = frame_cv[y:y+h, x:x+w]
                if sprite_region.size > 0:
                    # Convert back to PIL
                    sprite_pil = Image.fromarray(cv2.cvtColor(sprite_region, cv2.COLOR_BGR2RGB))
                    sprites.append(sprite_pil)
        
        # If no sprites found, use the whole frame
        if not sprites:
            sprites.append(Image.fromarray(cv2.cvtColor(frame_cv, cv2.COLOR_BGR2RGB)))
        
        return sprites
    
    def create_12_frame_label(self, frame_idx, total_frames):
        """Create labels for 12-frame walk cycle based on tutorial."""
        
        # Map frame index to walk cycle phase
        cycle_12_phases = [
            "contact_right",        # Frame 0: Right leg contact
            "down_right",          # Frame 1: Impact, body goes down
            "down_plus_right",     # Frame 2: Lowest point, compression
            "prepare_passing",     # Frame 3: Prepare for leg passing
            "passing_right_up",    # Frame 4: Right leg passing, moving up
            "up_right",           # Frame 5: Highest point, right leg up
            "contact_left",       # Frame 6: Left leg contact  
            "down_left",          # Frame 7: Impact, body goes down
            "down_plus_left",     # Frame 8: Lowest point, compression
            "prepare_passing_back", # Frame 9: Prepare for leg passing
            "passing_left_up",    # Frame 10: Left leg passing, moving up
            "up_left"            # Frame 11: Highest point, left leg up
        ]
        
        # Handle cases where total_frames != 12
        if total_frames == 12:
            return cycle_12_phases[frame_idx % 12]
        else:
            # Scale frame index to 12-frame cycle
            scaled_idx = int((frame_idx / total_frames) * 12)
            return cycle_12_phases[scaled_idx % 12]
    
    def train_from_gif(self, epochs: int = 30, batch_size: int = 8):
        """Train classifier by extracting all frames from the GIF."""
        
        print("FULL 12-FRAME WALK CYCLE TRAINING")
        print("=" * 50)
        
        # Extract all frames and sprites
        all_sprites, sprite_labels = self.extract_all_frames_and_sprites()
        
        if len(all_sprites) < 12:
            print(f"Warning: Only found {len(all_sprites)} sprites. Need more for good training.")
            return None
        
        # Save sprites as temporary files for dataset
        temp_sprite_dir = self.output_dir / "temp_sprites"
        temp_sprite_dir.mkdir(exist_ok=True)
        
        sprite_paths = []
        for i, sprite in enumerate(all_sprites):
            sprite_path = temp_sprite_dir / f"sprite_{i:04d}.png"
            sprite.save(sprite_path)
            sprite_paths.append(str(sprite_path))
        
        # Encode labels
        self.label_encoder = LabelEncoder()
        encoded_labels = self.label_encoder.fit_transform(sprite_labels)
        
        print(f"\n12-Frame Walk Cycle Phases: {list(self.label_encoder.classes_)}")
        print(f"Total sprites: {len(sprite_paths)}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            sprite_paths, encoded_labels, test_size=0.2, random_state=42,
            stratify=encoded_labels if len(set(encoded_labels)) > 1 else None
        )
        
        # Create datasets
        train_dataset = FullFrameDataset(X_train, y_train)
        test_dataset = FullFrameDataset(X_test, y_test)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        # Create model
        num_classes = len(self.label_encoder.classes_)
        self.model = WalkCycle12CNN(num_classes).to(self.device)
        
        # Training setup
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.5)
        
        print(f"\nTraining Setup:")
        print(f"  Training sprites: {len(X_train)}")
        print(f"  Testing sprites: {len(X_test)}")
        print(f"  Walk phases: {num_classes}")
        print(f"  Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
        
        # Training loop
        best_accuracy = 0
        train_losses = []
        test_accuracies = []
        
        for epoch in range(epochs):
            # Training
            self.model.train()
            running_loss = 0.0
            correct_train = 0
            total_train = 0
            
            for batch_idx, (images, labels_batch) in enumerate(train_loader):
                images, labels_batch = images.to(self.device), labels_batch.to(self.device)
                
                optimizer.zero_grad()
                outputs = self.model(images)
                loss = criterion(outputs, labels_batch)
                loss.backward()
                optimizer.step()
                
                running_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                total_train += labels_batch.size(0)
                correct_train += (predicted == labels_batch).sum().item()
            
            train_accuracy = 100 * correct_train / total_train
            avg_loss = running_loss / len(train_loader)
            train_losses.append(avg_loss)
            
            # Testing
            self.model.eval()
            correct_test = 0
            total_test = 0
            
            with torch.no_grad():
                for images, labels_batch in test_loader:
                    images, labels_batch = images.to(self.device), labels_batch.to(self.device)
                    outputs = self.model(images)
                    _, predicted = torch.max(outputs.data, 1)
                    total_test += labels_batch.size(0)
                    correct_test += (predicted == labels_batch).sum().item()
            
            test_accuracy = 100 * correct_test / total_test if total_test > 0 else 0
            test_accuracies.append(test_accuracy)
            
            if test_accuracy > best_accuracy:
                best_accuracy = test_accuracy
                # Save best model
                best_model_path = self.output_dir / "best_12frame_walk_model.pth"
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'label_encoder_classes': self.label_encoder.classes_,
                    'num_classes': num_classes,
                    'best_accuracy': best_accuracy,
                    'epoch': epoch + 1
                }, best_model_path)
            
            scheduler.step()
            current_lr = optimizer.param_groups[0]['lr']
            
            print(f"Epoch {epoch+1:2d}/{epochs}: Loss={avg_loss:.4f}, Train={train_accuracy:5.1f}%, Test={test_accuracy:5.1f}%, LR={current_lr:.6f}")
        
        print(f"\n" + "="*60)
        print(f"🎉 12-FRAME WALK CYCLE TRAINING COMPLETE!")
        print(f"🎯 Best Accuracy: {best_accuracy:.1f}%")
        print(f"📊 Phases Learned: {num_classes}")
        
        # Show learned phases
        print(f"\n🔍 Walk Cycle Phases:")
        for i, phase in enumerate(self.label_encoder.classes_):
            print(f"  {i:2d}: {phase}")
        
        return best_accuracy


def main():
    """Train on the full 12-frame walk cycle."""
    
    # Path to the male walk cycle GIF
    gif_path = "S:/dev/pixelloop/assets/training_gifs/06_tutorials_docs/142-Male_Walk_Clothed_Long.gif"
    
    # Create classifier
    classifier = FullFrameWalkClassifier(gif_path)
    
    try:
        best_accuracy = classifier.train_from_gif(epochs=25, batch_size=6)
        
        if best_accuracy and best_accuracy > 70:
            print(f"\n🚀 Outstanding! 12-frame classifier achieved {best_accuracy:.1f}%!")
            print(f"Now you have a classifier that understands the full walk cycle!")
        elif best_accuracy and best_accuracy > 40:
            print(f"\n✅ Good progress! {best_accuracy:.1f}% is much better than 20%!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()