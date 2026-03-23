#!/usr/bin/env python3
"""
Animation Type Classifier System
===============================

Create specialized classifiers for different types of character animations:
- Walk cycles
- Idle animations  
- Attack animations (sword, punch, kick)
- Special/energy attacks
- Jump/movement animations

Each classifier understands the specific animation domain and frame sequences.
"""

import json
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import numpy as np
from pathlib import Path
from collections import Counter, defaultdict
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import re


class AnimationCNN(nn.Module):
    """CNN architecture optimized for animation frame classification."""
    
    def __init__(self, num_classes):
        super(AnimationCNN, self).__init__()
        
        # Focused architecture for animation sequences
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        
        # Adaptive pooling
        self.adaptive_pool = nn.AdaptiveAvgPool2d((4, 4))
        
        # Classification layers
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


class AnimationDataset(Dataset):
    """Dataset for animation frames."""
    
    def __init__(self, sprite_paths, labels, transform=None):
        self.sprite_paths = sprite_paths
        self.labels = labels
        self.transform = transform
        
    def __len__(self):
        return len(self.sprite_paths)
        
    def __getitem__(self, idx):
        image_path = self.sprite_paths[idx]
        image = Image.open(image_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
        else:
            # Basic transform
            image = np.array(image)
            image = image / 255.0
            image = torch.FloatTensor(image).permute(2, 0, 1)
        
        label = self.labels[idx]
        return image, label


class AnimationTypeClassifier:
    """Classifier for specific animation types."""
    
    def __init__(self, animation_type: str, output_dir: str = "animation_classifiers"):
        self.animation_type = animation_type
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.model = None
        self.label_encoder = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Animation type patterns
        self.type_patterns = {
            'walk': ['walk', 'walking', 'step', 'stride'],
            'idle': ['idle', 'breathing', 'standing', 'wait'],
            'attack': ['attack', 'strike', 'slash', 'hit'],
            'sword_attack': ['sword', 'blade', 'slash', 'cut'],
            'punch': ['punch', 'fist', 'jab', 'hook'],
            'kick': ['kick', 'boot', 'leg'],
            'energy_attack': ['magic', 'spell', 'energy', 'blast', 'fire', 'lightning'],
            'jump': ['jump', 'leap', 'hop', 'bounce'],
            'run': ['run', 'running', 'sprint', 'dash']
        }
        
        print(f"Animation Classifier: {animation_type}")
        print(f"Device: {self.device}")
        
    def find_matching_gifs(self, dataset_path: str):
        """Find GIFs that match this animation type."""
        
        with open(dataset_path, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        
        patterns = self.type_patterns.get(self.animation_type, [self.animation_type])
        matching_gifs = []
        
        for record in dataset['records']:
            gif_name = record['gif_file'].lower()
            
            # Check if any pattern matches
            if any(pattern in gif_name for pattern in patterns):
                matching_gifs.append(record)
                
        print(f"Found {len(matching_gifs)} GIFs matching '{self.animation_type}' animation type:")
        for gif in matching_gifs[:10]:  # Show first 10
            print(f"  - {gif['gif_file']} ({len(gif['sprites'])} sprites)")
        
        if len(matching_gifs) > 10:
            print(f"  ... and {len(matching_gifs) - 10} more")
            
        return matching_gifs
    
    def extract_animation_data(self, dataset_path: str, sprites_dir: str):
        """Extract sprites for this animation type."""
        
        matching_gifs = self.find_matching_gifs(dataset_path)
        
        if not matching_gifs:
            raise ValueError(f"No GIFs found for animation type: {self.animation_type}")
        
        sprites_path = Path(sprites_dir)
        sprite_paths = []
        labels = []
        
        for gif_record in matching_gifs:
            gif_name = gif_record['gif_file']
            
            for sprite_info in gif_record['sprites']:
                sprite_path = sprites_path / sprite_info['filename']
                
                if sprite_path.exists():
                    sprite_paths.append(str(sprite_path))
                    
                    # Create meaningful labels based on animation type
                    frame_idx = sprite_info.get('frame_index', 0)
                    sprite_idx = sprite_info.get('sprite_index', 0)
                    
                    # Animation-specific labeling
                    label = self.create_animation_label(gif_name, frame_idx, sprite_idx)
                    labels.append(label)
        
        print(f"Extracted {len(sprite_paths)} sprites with {len(set(labels))} unique labels")
        print(f"Label distribution: {Counter(labels)}")
        
        return sprite_paths, labels
    
    def create_animation_label(self, gif_name: str, frame_idx: int, sprite_idx: int):
        """Create meaningful labels based on animation type."""
        
        if self.animation_type == 'walk':
            # Walk cycle phases
            cycle_length = 8  # Typical walk cycle
            phase = frame_idx % cycle_length
            phases = ['contact_right', 'recoil_right', 'passing', 'high_point', 
                     'contact_left', 'recoil_left', 'passing_back', 'high_point_back']
            return phases[phase] if phase < len(phases) else f'frame_{phase}'
            
        elif self.animation_type == 'idle':
            # Idle breathing cycle
            cycle_length = 6
            phase = frame_idx % cycle_length
            phases = ['inhale_start', 'inhale_peak', 'exhale_start', 
                     'exhale_mid', 'exhale_end', 'rest']
            return phases[phase] if phase < len(phases) else f'frame_{phase}'
            
        elif self.animation_type in ['attack', 'sword_attack', 'punch', 'kick']:
            # Attack phases
            if frame_idx <= 2:
                return 'windup'
            elif frame_idx <= 4:
                return 'strike'
            else:
                return 'recovery'
                
        elif self.animation_type == 'energy_attack':
            # Magic/energy attack phases
            if frame_idx <= 3:
                return 'charge'
            elif frame_idx <= 6:
                return 'cast'
            elif frame_idx <= 10:
                return 'effect'
            else:
                return 'recovery'
                
        else:
            # Generic frame-based labeling
            return f'frame_{frame_idx:02d}'
    
    def train(self, dataset_path: str, sprites_dir: str, epochs: int = 25, batch_size: int = 16):
        """Train the animation classifier."""
        
        # Extract data
        sprite_paths, labels = self.extract_animation_data(dataset_path, sprites_dir)
        
        if len(sprite_paths) < 20:
            print(f"Warning: Only {len(sprite_paths)} sprites found. Need more data.")
            return None
        
        # Encode labels
        self.label_encoder = LabelEncoder()
        encoded_labels = self.label_encoder.fit_transform(labels)
        
        print(f"\nAnimation Type: {self.animation_type}")
        print(f"Classes: {list(self.label_encoder.classes_)}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            sprite_paths, encoded_labels, test_size=0.2, random_state=42,
            stratify=encoded_labels if len(set(encoded_labels)) > 1 else None
        )
        
        # Create datasets
        train_dataset = AnimationDataset(X_train, y_train)
        test_dataset = AnimationDataset(X_test, y_test)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        # Create model
        num_classes = len(self.label_encoder.classes_)
        self.model = AnimationCNN(num_classes).to(self.device)
        
        # Training setup
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        
        print(f"\nTraining: {len(X_train)} sprites, Testing: {len(X_test)} sprites")
        print(f"Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
        
        # Training loop
        best_accuracy = 0
        train_losses = []
        test_accuracies = []
        
        for epoch in range(epochs):
            # Training
            self.model.train()
            running_loss = 0.0
            
            for batch_idx, (images, labels_batch) in enumerate(train_loader):
                images, labels_batch = images.to(self.device), labels_batch.to(self.device)
                
                optimizer.zero_grad()
                outputs = self.model(images)
                loss = criterion(outputs, labels_batch)
                loss.backward()
                optimizer.step()
                
                running_loss += loss.item()
            
            avg_loss = running_loss / len(train_loader)
            train_losses.append(avg_loss)
            
            # Testing
            self.model.eval()
            correct = 0
            total = 0
            
            with torch.no_grad():
                for images, labels_batch in test_loader:
                    images, labels_batch = images.to(self.device), labels_batch.to(self.device)
                    outputs = self.model(images)
                    _, predicted = torch.max(outputs.data, 1)
                    total += labels_batch.size(0)
                    correct += (predicted == labels_batch).sum().item()
            
            accuracy = 100 * correct / total
            test_accuracies.append(accuracy)
            
            if accuracy > best_accuracy:
                best_accuracy = accuracy
            
            print(f"Epoch {epoch+1}/{epochs}: Loss = {avg_loss:.4f}, Accuracy = {accuracy:.2f}%")
        
        # Save model
        model_path = self.output_dir / f"{self.animation_type}_classifier.pth"
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'label_encoder_classes': self.label_encoder.classes_,
            'animation_type': self.animation_type,
            'num_classes': num_classes,
            'best_accuracy': best_accuracy
        }, model_path)
        
        print(f"\nModel saved: {model_path}")
        print(f"Best accuracy: {best_accuracy:.2f}%")
        
        return best_accuracy


def train_all_animation_classifiers(dataset_path: str, sprites_dir: str):
    """Train classifiers for all animation types."""
    
    animation_types = ['walk', 'idle', 'attack', 'sword_attack', 'punch', 'kick', 'energy_attack', 'run']
    results = {}
    
    print("ANIMATION TYPE CLASSIFIER TRAINING")
    print("=" * 50)
    
    for anim_type in animation_types:
        print(f"\n{'='*20} {anim_type.upper()} {'='*20}")
        
        try:
            classifier = AnimationTypeClassifier(anim_type)
            accuracy = classifier.train(dataset_path, sprites_dir, epochs=20)
            results[anim_type] = accuracy
            
        except Exception as e:
            print(f"Error training {anim_type} classifier: {e}")
            results[anim_type] = None
    
    # Summary
    print(f"\n{'='*20} RESULTS SUMMARY {'='*20}")
    for anim_type, accuracy in results.items():
        if accuracy:
            print(f"{anim_type:15}: {accuracy:6.2f}%")
        else:
            print(f"{anim_type:15}: Failed")
    
    return results


def main():
    """Main training function."""
    
    dataset_path = "output/fast_pixel_art_dataset.json"
    sprites_dir = "output/sprites"
    
    # Train all animation classifiers
    results = train_all_animation_classifiers(dataset_path, sprites_dir)
    
    print(f"\nTraining complete! Check the 'animation_classifiers' directory for saved models.")


if __name__ == "__main__":
    main()