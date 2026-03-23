import os
import random
from typing import List, Tuple
from PIL import Image, ImageOps

def split_dataset(frames: List[str], labels: List[str], split_ratios: Tuple[float, float, float] = (0.7, 0.2, 0.1)) -> Tuple[List[str], List[str], List[str]]:
    """Split dataset into train, validation, and test sets."""
    combined = list(zip(frames, labels))
    random.shuffle(combined)
    frames, labels = zip(*combined)

    train_size = int(len(frames) * split_ratios[0])
    val_size = int(len(frames) * split_ratios[1])

    train_frames = frames[:train_size]
    train_labels = labels[:train_size]
    val_frames = frames[train_size:train_size + val_size]
    val_labels = labels[train_size:train_size + val_size]
    test_frames = frames[train_size + val_size:]
    test_labels = labels[train_size + val_size:]

    return (train_frames, train_labels), (val_frames, val_labels), (test_frames, test_labels)

def augment_frame(frame_path: str, output_dir: str):
    """Apply data augmentation to a single frame."""
    os.makedirs(output_dir, exist_ok=True)
    frame = Image.open(frame_path)

    # Original
    frame.save(os.path.join(output_dir, os.path.basename(frame_path)))

    # Flipped
    flipped = ImageOps.mirror(frame)
    flipped.save(os.path.join(output_dir, f"flipped_{os.path.basename(frame_path)}"))

    # Rotated
    for angle in [90, 180, 270]:
        rotated = frame.rotate(angle)
        rotated.save(os.path.join(output_dir, f"rotated_{angle}_{os.path.basename(frame_path)}"))

# Example usage
if __name__ == "__main__":
    frames = ["frame_001.png", "frame_002.png", "frame_003.png"]
    labels = ["walk", "idle", "attack"]

    # Split dataset
    (train_frames, train_labels), (val_frames, val_labels), (test_frames, test_labels) = split_dataset(frames, labels)
    print("Train:", train_frames)
    print("Validation:", val_frames)
    print("Test:", test_frames)

    # Augment a frame
    augment_frame("frame_001.png", "output/augmented")
