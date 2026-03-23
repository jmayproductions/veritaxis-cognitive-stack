import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
import csv
import numpy as np
from tqdm import tqdm
import torch
from transformers import ClapProcessor, ClapModel
import librosa

# Load CLAP model once
print("🧠 Loading CLAP model...")
processor = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
model = ClapModel.from_pretrained("laion/clap-htsat-unfused")

def embed_audio(path):
    try:
        y, sr = librosa.load(path, sr=48000, mono=True)
        inputs = processor(audios=y, sampling_rate=sr, return_tensors="pt")
        with torch.no_grad():
            embeddings = model.get_audio_features(**inputs).cpu().numpy()
        return embeddings.squeeze()
    except Exception as e:
        print(f"❌ Failed to embed {path}: {e}")
        return None

def embed_dataset(input_csv, output_csv, embed_dir="embeddings"):
    os.makedirs(embed_dir, exist_ok=True)
    rows = []

    with open(input_csv, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in tqdm(reader, desc="🔄 Embedding audio"):
            full_path = row['full_path']
            file_id = os.path.splitext(os.path.basename(full_path))[0]
            embed_path = os.path.join(embed_dir, f"{file_id}.npy")

            if not os.path.exists(embed_path):
                embedding = embed_audio(full_path)
                if embedding is not None:
                    np.save(embed_path, embedding)
                    row['embedding_path'] = embed_path
                else:
                    row['embedding_path'] = ''
            else:
                row['embedding_path'] = embed_path

            rows.append(row)

    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"✅ Embedding index saved to: {output_csv}")

if __name__ == "__main__":
    print("🎙️ Audio Embedder")
    input_csv = input("Enter validated CSV path: ").strip()
    output_csv = input("Enter output CSV path (with embedding paths): ").strip()
    embed_dir = input("Enter embedding directory path: ").strip()
    embed_dataset(input_csv, output_csv, embed_dir)
