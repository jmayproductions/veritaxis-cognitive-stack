"""
MaySkull Audio LoRA Training Module
Fine-tune audio classification models using LoRA on wav2vec2
"""
import os
import sys
import torch
import torchaudio
from pathlib import Path
from typing import Optional

try:
    from transformers import Wav2Vec2Processor, Wav2Vec2Model
    from peft import LoraConfig, get_peft_model, TaskType
    from torch.utils.data import Dataset, DataLoader
    from sklearn.preprocessing import LabelEncoder
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Install required packages:")
    print("  pip install transformers peft torchaudio scikit-learn")
    sys.exit(1)

# === CONFIG ===
MAYSKULL_ROOT = Path(__file__).parent.parent.parent
DATA_ROOT = MAYSKULL_ROOT / ".data" / "audio_genres"
MODEL_OUTPUT = MAYSKULL_ROOT / ".data" / "models" / "audio_genre_lora.pt"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 8
EPOCHS = 5
LEARNING_RATE = 1e-4

print(f"🧠 MaySkull Audio LoRA Trainer")
print(f"📍 Data: {DATA_ROOT}")
print(f"💾 Output: {MODEL_OUTPUT}")
print(f"⚡ Device: {DEVICE}")


class GenreAudioDataset(Dataset):
    """Audio genre dataset with automatic label encoding"""
    
    def __init__(self, root_dir: Path, processor):
        self.files = []
        self.labels = []
        self.processor = processor

        if not root_dir.exists():
            raise FileNotFoundError(f"Dataset directory not found: {root_dir}")

        # Scan directory for audio files organized by genre
        for genre_dir in root_dir.iterdir():
            if genre_dir.is_dir():
                genre_name = genre_dir.name
                for audio_file in genre_dir.glob("*.wav"):
                    self.files.append(audio_file)
                    self.labels.append(genre_name)

        if not self.files:
            raise ValueError(f"No .wav files found in {root_dir}")

        # Encode labels
        self.encoder = LabelEncoder()
        self.labels = self.encoder.fit_transform(self.labels)
        
        print(f"📦 Loaded {len(self.files)} audio files")
        print(f"🏷️  Genres: {', '.join(self.encoder.classes_)}")

    def __len__(self):
        return len(self.files)

    def __getitem__(self, idx):
        # Load and resample audio
        waveform, sr = torchaudio.load(self.files[idx])
        resampled = torchaudio.transforms.Resample(sr, 16000)(waveform)
        
        # Process for wav2vec2
        input_values = self.processor(
            resampled.squeeze().numpy(), 
            sampling_rate=16000, 
            return_tensors="pt"
        ).input_values
        
        return input_values.squeeze(0), torch.tensor(self.labels[idx])


def get_lora_model():
    """Create wav2vec2 model with LoRA adapters"""
    base = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base").to(DEVICE)
    
    config = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["q_proj", "v_proj"],  # Attention projection layers
        lora_dropout=0.1,
        bias="none",
        task_type=TaskType.FEATURE_EXTRACTION
    )
    
    return get_peft_model(base, config)


def train():
    """Main training loop"""
    print("\n🚀 Starting training...")
    
    # Setup
    processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base")
    dataset = GenreAudioDataset(DATA_ROOT, processor)
    loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    # Model
    model = get_lora_model()
    num_classes = len(dataset.encoder.classes_)
    classifier = torch.nn.Linear(model.config.hidden_size, num_classes).to(DEVICE)
    
    # Training components
    loss_fn = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        list(model.parameters()) + list(classifier.parameters()), 
        lr=LEARNING_RATE
    )

    # Train
    model.train()
    for epoch in range(EPOCHS):
        total_loss = 0
        correct = 0
        total = 0
        
        for batch_idx, (inputs, labels) in enumerate(loader):
            inputs, labels = inputs.to(DEVICE), labels.to(DEVICE)

            # Forward pass
            with torch.no_grad():
                features = model(inputs).last_hidden_state.mean(dim=1)
            
            logits = classifier(features)
            loss = loss_fn(logits, labels)

            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            # Metrics
            total_loss += loss.item()
            predictions = torch.argmax(logits, dim=1)
            correct += (predictions == labels).sum().item()
            total += labels.size(0)

        # Epoch summary
        avg_loss = total_loss / len(loader)
        accuracy = 100 * correct / total
        print(f"Epoch {epoch + 1}/{EPOCHS}: Loss = {avg_loss:.4f}, Accuracy = {accuracy:.2f}%")

    # Save checkpoint
    MODEL_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "encoder": model.state_dict(),
        "classifier": classifier.state_dict(),
        "label_encoder": dataset.encoder,
        "config": {
            "base_model": "facebook/wav2vec2-base",
            "num_classes": num_classes,
            "hidden_size": model.config.hidden_size
        }
    }, MODEL_OUTPUT)
    
    print(f"\n✅ Training complete!")
    print(f"💾 Model saved to: {MODEL_OUTPUT}")


if __name__ == "__main__":
    try:
        train()
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
