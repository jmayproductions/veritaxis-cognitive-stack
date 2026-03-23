#!/usr/bin/env python3
"""
Human Walk Cycle Classifier
==========================

Build a specialized classifier for human walk cycles only.
Excludes: dogs, sneaking, running - focuses on clean walking animations.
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


class WalkCycleCNN(nn.Module):
    """CNN optimized for walk cycle frame classification."""
    
    def __init__(self, num_classes):
        super(WalkCycleCNN, self).__init__()
        
        # Architecture focused on walk cycle patterns
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        
        # Adaptive pooling for variable sizes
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


class WalkDataset(Dataset):
    """Dataset for walk cycle frames."""
    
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
            # Resize to standard size to fix tensor batching issues
            image = image.resize((64, 64), Image.Resampling.LANCZOS)
            
            # Basic transform
            image = np.array(image)
            image = image / 255.0
            image = torch.FloatTensor(image).permute(2, 0, 1)
        
        label = self.labels[idx]
        return image, label


class HumanWalkClassifier:
    """Classifier specifically for human walk cycles."""
    
    def __init__(self, output_dir: str = "walk_classifiers"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.model = None
        self.label_encoder = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Clean human walk GIF patterns (no dogs, no sneaking, no running)
        self.walk_patterns = [
            '140-male_walk_dummy_long.gif',
            '141-female_walk_dummy_long.gif', 
            '142-male_walk_clothed_long.gif',
            '143-female_walk_clothed_long.gif',
            '63-human_walk.gif',
            'human_walk.gif',
            'human_walk_03.gif',
            'man_walk_1.gif',
            'man_walk_1_4.gif',
            'topdownwalkcycle.gif',
            'walk cycle.gif',
            'walk.gif',
            'walk_1.gif'
        ]
        
        print(f"Human Walk Cycle Classifier")
        print(f"Device: {self.device}")
        print(f"Targeting clean human walk cycles only")
        
    def find_walk_gifs(self, dataset_path: str):
        """Find human walk cycle GIFs (excluding dogs, sneaking, running)."""
        
        with open(dataset_path, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        
        walk_gifs = []
        excluded_gifs = []
        
        for record in dataset['records']:
            gif_name = record['gif_file'].lower()
            
            # Exclude unwanted types
            if any(exclude in gif_name for exclude in ['dog', 'sneak', 'run', '4legs']):
                excluded_gifs.append(record['gif_file'])
                continue
            
            # Include human walk patterns
            if any(pattern in gif_name for pattern in ['walk', 'Walk']):
                walk_gifs.append(record)
        
        print(f"\nFound {len(walk_gifs)} human walk cycle GIFs:")
        for gif in walk_gifs:
            print(f"  ✓ {gif['gif_file']} ({len(gif['sprites'])} sprites)")
            
        if excluded_gifs:
            print(f"\nExcluded {len(excluded_gifs)} non-human/non-walk GIFs:")
            for gif in excluded_gifs:
                print(f"  ✗ {gif}")
        
        return walk_gifs
    
    def create_walk_cycle_labels(self, gif_name: str, frame_idx: int, total_frames: int):
        """Create meaningful walk cycle labels based on frame position."""
        
        # Estimate walk cycle length based on GIF characteristics
        if 'long' in gif_name.lower():
            # Long walk cycles typically have 12-16 frames
            cycle_length = 12
        elif 'dummy' in gif_name.lower():
            # Basic dummy walks usually 8 frames
            cycle_length = 8
        else:
            # Standard walk cycles are typically 8 frames
            cycle_length = 8
        
        # Calculate position in cycle
        cycle_position = frame_idx % cycle_length
        progress = cycle_position / cycle_length
        
        # Classic walk cycle phases
        if progress < 0.125:  # 0-12.5%
            return "contact_right"
        elif progress < 0.25:  # 12.5-25%
            return "recoil_right"
        elif progress < 0.375:  # 25-37.5%
            return "passing_right"
        elif progress < 0.5:   # 37.5-50%
            return "high_point"
        elif progress < 0.625:  # 50-62.5%
            return "contact_left"
        elif progress < 0.75:   # 62.5-75%
            return "recoil_left"
        elif progress < 0.875:  # 75-87.5%
            return "passing_left"
        else:  # 87.5-100%
            return "high_point_back"
    
    def extract_walk_data(self, dataset_path: str, sprites_dir: str):
        """Extract sprites from human walk cycle GIFs."""
        
        walk_gifs = self.find_walk_gifs(dataset_path)
        
        if not walk_gifs:
            raise ValueError("No human walk cycle GIFs found in dataset!")
        
        sprites_path = Path(sprites_dir)
        sprite_paths = []
        labels = []
        gif_sources = []
        
        for gif_record in walk_gifs:
            gif_name = gif_record['gif_file']
            sprites_in_gif = gif_record['sprites']
            
            print(f"\nProcessing: {gif_name}")
            
            for sprite_info in sprites_in_gif:
                sprite_path = sprites_path / sprite_info['filename']
                
                if sprite_path.exists():
                    sprite_paths.append(str(sprite_path))
                    gif_sources.append(gif_name)
                    
                    # Create walk cycle labels
                    frame_idx = sprite_info.get('frame_index', 0)
                    total_frames = len(sprites_in_gif)
                    
                    label = self.create_walk_cycle_labels(gif_name, frame_idx, total_frames)
                    labels.append(label)
            
            print(f"  → {len([s for s in gif_sources if s == gif_name])} sprites extracted")
        
        print(f"\nTotal extracted: {len(sprite_paths)} sprites")
        print(f"Walk cycle phases: {sorted(set(labels))}")
        print(f"Phase distribution: {Counter(labels)}")
        
        return sprite_paths, labels, gif_sources
    
    def train(self, dataset_path: str, sprites_dir: str, epochs: int = 30, batch_size: int = 16):
        """Train the human walk cycle classifier."""
        
        print("HUMAN WALK CYCLE CLASSIFIER TRAINING")
        print("=" * 50)
        
        # Extract walk data
        sprite_paths, labels, gif_sources = self.extract_walk_data(dataset_path, sprites_dir)
        
        if len(sprite_paths) < 50:
            print(f"Warning: Only {len(sprite_paths)} sprites found. Need more data for good training.")
            if len(sprite_paths) < 20:
                print("Not enough data to train. Need at least 20 sprites.")
                return None
        
        # Encode labels
        self.label_encoder = LabelEncoder()
        encoded_labels = self.label_encoder.fit_transform(labels)
        
        print(f"\nWalk Cycle Phases: {list(self.label_encoder.classes_)}")
        print(f"Total sprites: {len(sprite_paths)}")
        
        # Split data (stratified by label)
        try:
            X_train, X_test, y_train, y_test = train_test_split(
                sprite_paths, encoded_labels, test_size=0.2, random_state=42,
                stratify=encoded_labels
            )
        except ValueError:
            # If stratification fails, do regular split
            X_train, X_test, y_train, y_test = train_test_split(
                sprite_paths, encoded_labels, test_size=0.2, random_state=42
            )
        
        # Create datasets
        train_dataset = WalkDataset(X_train, y_train)
        test_dataset = WalkDataset(X_test, y_test)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        # Create model
        num_classes = len(self.label_encoder.classes_)
        self.model = WalkCycleCNN(num_classes).to(self.device)
        
        # Training setup
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.5)
        
        print(f"\nTraining Setup:")
        print(f"  Training sprites: {len(X_train)}")
        print(f"  Testing sprites: {len(X_test)}")
        print(f"  Walk cycle phases: {num_classes}")
        print(f"  Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
        print(f"  Device: {self.device}")
        
        # Training loop
        best_accuracy = 0
        train_losses = []
        test_accuracies = []
        
        for epoch in range(epochs):
            # Training phase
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
                
                if batch_idx % 3 == 0:
                    print(f"  Epoch {epoch+1}/{epochs}, Batch {batch_idx+1}/{len(train_loader)}, Loss: {loss.item():.4f}")
            
            train_accuracy = 100 * correct_train / total_train
            avg_loss = running_loss / len(train_loader)
            train_losses.append(avg_loss)
            
            # Testing phase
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
            
            test_accuracy = 100 * correct_test / total_test
            test_accuracies.append(test_accuracy)
            
            if test_accuracy > best_accuracy:
                best_accuracy = test_accuracy
                # Save best model
                best_model_path = self.output_dir / "best_walk_classifier.pth"
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'label_encoder_classes': self.label_encoder.classes_,
                    'num_classes': num_classes,
                    'best_accuracy': best_accuracy,
                    'epoch': epoch + 1
                }, best_model_path)
            
            scheduler.step()
            current_lr = optimizer.param_groups[0]['lr']
            
            print(f"Epoch {epoch+1}/{epochs}: Loss={avg_loss:.4f}, Train Acc={train_accuracy:.2f}%, Test Acc={test_accuracy:.2f}%, LR={current_lr:.6f}")
        
        # Final model save
        final_model_path = self.output_dir / "human_walk_classifier_final.pth"
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'label_encoder_classes': self.label_encoder.classes_,
            'num_classes': num_classes,
            'final_accuracy': test_accuracies[-1],
            'best_accuracy': best_accuracy,
            'training_complete': True
        }, final_model_path)
        
        print(f"\n" + "="*50)
        print(f"TRAINING COMPLETE!")
        print(f"Final Test Accuracy: {test_accuracies[-1]:.2f}%")
        print(f"Best Test Accuracy: {best_accuracy:.2f}%")
        print(f"Model saved to: {final_model_path}")
        print(f"Best model saved to: {best_model_path}")
        
        # Show walk cycle phases learned
        print(f"\nWalk Cycle Phases Learned:")
        for i, phase in enumerate(self.label_encoder.classes_):
            print(f"  {i}: {phase}")
        
        self.plot_training_results(train_losses, test_accuracies)
        
        return best_accuracy
    
    def plot_training_results(self, train_losses, test_accuracies):
        """Plot training progress."""
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Loss plot
        ax1.plot(train_losses, 'b-', label='Training Loss')
        ax1.set_title('Training Loss Over Time')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.grid(True)
        ax1.legend()
        
        # Accuracy plot
        ax2.plot(test_accuracies, 'r-', label='Test Accuracy')
        ax2.set_title('Test Accuracy Over Time')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy (%)')
        ax2.grid(True)
        ax2.legend()
        
        plt.tight_layout()
        plot_path = self.output_dir / "walk_classifier_training_progress.png"
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.show()
        
        print(f"Training plots saved to: {plot_path}")


def main():
    """Train the human walk cycle classifier."""
    
    dataset_path = "output/fast_pixel_art_dataset.json"
    sprites_dir = "output/sprites"
    
    # Create and train the classifier
    classifier = HumanWalkClassifier()
    
    try:
        best_accuracy = classifier.train(dataset_path, sprites_dir, epochs=25, batch_size=12)
        
        if best_accuracy:
            print(f"\n🎉 Human Walk Cycle Classifier trained successfully!")
            print(f"🎯 Best accuracy: {best_accuracy:.2f}%")
            print(f"📁 Models saved in: walk_classifiers/")
            print(f"\nThis classifier can now identify walk cycle phases:")
            print(f"  • contact_right/left - foot touches ground")
            print(f"  • recoil_right/left - leg compresses")  
            print(f"  • passing_right/left - legs cross")
            print(f"  • high_point/high_point_back - leg extended")
        
    except Exception as e:
        print(f"❌ Error training classifier: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()