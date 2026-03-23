#!/usr/bin/env python3
"""
Single Tutorial Classifier
=========================

Train a classifier on frames from a single GIF tutorial to understand
animation sequences and frame types within that specific tutorial.

This approach is much more focused than mixing all tutorials together.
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
from collections import Counter
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder


class SingleTutorialCNN(nn.Module):
    """CNN optimized for classifying frames within a single animation tutorial."""
    
    def __init__(self, num_classes):
        super(SingleTutorialCNN, self).__init__()
        
        # Smaller, more focused architecture since we're dealing with
        # frames from the same animation sequence
        self.conv1 = nn.Conv2d(3, 16, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(16)
        self.conv2 = nn.Conv2d(16, 32, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(32)
        self.conv3 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(64)
        
        # Adaptive pooling to handle variable input sizes
        self.adaptive_pool = nn.AdaptiveAvgPool2d((4, 4))
        
        # Smaller fully connected layers
        self.fc1 = nn.Linear(64 * 4 * 4, 128)
        self.dropout1 = nn.Dropout(0.3)
        self.fc2 = nn.Linear(128, 64)
        self.dropout2 = nn.Dropout(0.2)
        self.fc3 = nn.Linear(64, num_classes)
        
    def forward(self, x):
        # Convolutional layers
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.max_pool2d(x, 2)
        
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.max_pool2d(x, 2)
        
        x = F.relu(self.bn3(self.conv3(x)))
        x = self.adaptive_pool(x)
        
        # Flatten and fully connected layers
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout1(x)
        x = F.relu(self.fc2(x))
        x = self.dropout2(x)
        x = self.fc3(x)
        
        return x


class SingleTutorialDataset(Dataset):
    """Dataset for sprites from a single tutorial."""
    
    def __init__(self, sprite_paths, labels, transform=None):
        self.sprite_paths = sprite_paths
        self.labels = labels
        self.transform = transform
        
    def __len__(self):
        return len(self.sprite_paths)
        
    def __getitem__(self, idx):
        # Load image
        image_path = self.sprite_paths[idx]
        image = Image.open(image_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
        else:
            # Basic transform
            image = np.array(image)
            image = image / 255.0  # Normalize
            image = torch.FloatTensor(image).permute(2, 0, 1)  # HWC to CHW
        
        label = self.labels[idx]
        return image, label


class SingleTutorialClassifier:
    """Classifier for frames within a single animation tutorial."""
    
    def __init__(self, tutorial_name: str, output_dir: str = "single_tutorial_models"):
        self.tutorial_name = tutorial_name
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.model = None
        self.label_encoder = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        print(f"Single Tutorial Classifier: {tutorial_name}")
        print(f"Device: {self.device}")
        
    def extract_tutorial_data(self, dataset_path: str, sprites_dir: str):
        """Extract sprites from a specific tutorial."""
        
        print(f"Extracting data for tutorial: {self.tutorial_name}")
        
        # Load dataset
        with open(dataset_path, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        
        # Find the specific tutorial
        tutorial_record = None
        for record in dataset['records']:
            if record['gif_file'].lower() == self.tutorial_name.lower():
                tutorial_record = record
                break
        
        if not tutorial_record:
            # Try partial matching
            for record in dataset['records']:
                if self.tutorial_name.lower() in record['gif_file'].lower():
                    tutorial_record = record
                    print(f"Found partial match: {record['gif_file']}")
                    break
        
        if not tutorial_record:
            raise ValueError(f"Tutorial '{self.tutorial_name}' not found in dataset")
        
        # Extract sprite paths and create frame-based labels
        sprites_path = Path(sprites_dir)
        sprite_paths = []
        labels = []
        
        for sprite_info in tutorial_record['sprites']:
            sprite_path = sprites_path / sprite_info['filename']
            if sprite_path.exists():
                sprite_paths.append(str(sprite_path))
                
                # Create label based on frame index (animation sequence position)
                frame_idx = sprite_info.get('frame_index', 0)
                labels.append(f"frame_{frame_idx:02d}")
        
        print(f"Found {len(sprite_paths)} sprites from {len(set(labels))} different frames")
        
        return sprite_paths, labels
    
    def train(self, dataset_path: str, sprites_dir: str, epochs: int = 20, batch_size: int = 16):
        """Train the classifier on a single tutorial."""
        
        # Extract tutorial data
        sprite_paths, labels = self.extract_tutorial_data(dataset_path, sprites_dir)
        
        if len(sprite_paths) < 10:
            print(f"Warning: Only {len(sprite_paths)} sprites found. Need more data for training.")
            return
        
        # Encode labels
        self.label_encoder = LabelEncoder()
        encoded_labels = self.label_encoder.fit_transform(labels)
        
        print(f"Classes: {list(self.label_encoder.classes_)}")
        print(f"Class distribution: {Counter(labels)}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            sprite_paths, encoded_labels, test_size=0.2, random_state=42, stratify=encoded_labels
        )
        
        # Create datasets
        train_dataset = SingleTutorialDataset(X_train, y_train)
        test_dataset = SingleTutorialDataset(X_test, y_test)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        # Create model
        num_classes = len(self.label_encoder.classes_)
        self.model = SingleTutorialCNN(num_classes).to(self.device)
        
        # Training setup
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        
        print(f"\nTraining on {len(X_train)} sprites, testing on {len(X_test)}")
        print(f"Model parameters: {sum(p.numel() for p in self.model.parameters()):,}")
        
        # Training loop
        train_losses = []
        test_accuracies = []
        
        for epoch in range(epochs):
            # Training
            self.model.train()
            running_loss = 0.0
            
            for batch_idx, (images, labels) in enumerate(train_loader):
                images, labels = images.to(self.device), labels.to(self.device)
                
                optimizer.zero_grad()
                outputs = self.model(images)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()
                
                running_loss += loss.item()
                
                if batch_idx % 5 == 0:
                    print(f"Epoch {epoch+1}/{epochs}, Batch {batch_idx+1}/{len(train_loader)}, Loss: {loss.item():.4f}")
            
            avg_loss = running_loss / len(train_loader)
            train_losses.append(avg_loss)
            
            # Testing
            self.model.eval()
            correct = 0
            total = 0
            
            with torch.no_grad():
                for images, labels in test_loader:
                    images, labels = images.to(self.device), labels.to(self.device)
                    outputs = self.model(images)
                    _, predicted = torch.max(outputs.data, 1)
                    total += labels.size(0)
                    correct += (predicted == labels).sum().item()
            
            accuracy = 100 * correct / total
            test_accuracies.append(accuracy)
            
            print(f"Epoch {epoch+1}/{epochs}: Loss = {avg_loss:.4f}, Test Accuracy = {accuracy:.2f}%")
        
        # Save model
        model_path = self.output_dir / f"{self.tutorial_name.replace('.gif', '')}_model.pth"
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'label_encoder_classes': self.label_encoder.classes_,
            'tutorial_name': self.tutorial_name,
            'num_classes': num_classes
        }, model_path)
        
        print(f"\nModel saved to: {model_path}")
        print(f"Final accuracy: {test_accuracies[-1]:.2f}%")
        
        # Plot results
        self.plot_training_results(train_losses, test_accuracies)
        
        return test_accuracies[-1]
    
    def plot_training_results(self, train_losses, test_accuracies):
        """Plot training progress."""
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Loss plot
        ax1.plot(train_losses)
        ax1.set_title('Training Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.grid(True)
        
        # Accuracy plot
        ax2.plot(test_accuracies)
        ax2.set_title('Test Accuracy')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy (%)')
        ax2.grid(True)
        
        plt.tight_layout()
        plot_path = self.output_dir / f"{self.tutorial_name.replace('.gif', '')}_training.png"
        plt.savefig(plot_path)
        plt.show()
        
        print(f"Training plot saved to: {plot_path}")


def main():
    """Train a classifier on a specific walk cycle tutorial."""
    
    # Choose a specific tutorial
    tutorial_name = "Human_Walk.gif"  # Change this to any tutorial you want
    
    # Paths
    dataset_path = "output/fast_pixel_art_dataset.json"
    sprites_dir = "output/sprites"
    
    # Create and train classifier
    classifier = SingleTutorialClassifier(tutorial_name)
    
    try:
        accuracy = classifier.train(dataset_path, sprites_dir, epochs=30, batch_size=8)
        print(f"\nFinal accuracy for {tutorial_name}: {accuracy:.2f}%")
        
    except Exception as e:
        print(f"Error training classifier: {e}")
        # List available tutorials
        print("\nAvailable tutorials in dataset:")
        with open(dataset_path, 'r', encoding='utf-8') as f:
            dataset = json.load(f)
        
        for i, record in enumerate(dataset['records'][:10]):
            print(f"{i+1}. {record['gif_file']} ({len(record['sprites'])} sprites)")


if __name__ == "__main__":
    main()