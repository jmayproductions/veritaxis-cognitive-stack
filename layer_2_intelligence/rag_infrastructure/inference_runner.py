import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
import csv
import numpy as np
import librosa
import joblib
from tqdm import tqdm
from transformers import ClapProcessor, ClapModel

def embed_audio(filepath, processor, model):
    try:
        y, sr = librosa.load(filepath, sr=48000, mono=True)
        inputs = processor(audios=y, sampling_rate=sr, return_tensors="pt")
        with torch.no_grad():
            embedding = model.get_audio_features(**inputs).cpu().numpy().squeeze()
        return embedding
    except Exception as e:
        print(f"❌ Failed to embed {filepath}: {e}")
        return None

def classify_audio_folder(audio_folder, model_path, encoder_path, output_csv):
    from transformers import ClapProcessor, ClapModel
    import torch

    print("📦 Loading model and encoder...")
    clf = joblib.load(model_path)
    le = joblib.load(encoder_path)

    print("🧠 Loading CLAP model...")
    processor = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
    model = ClapModel.from_pretrained("laion/clap-htsat-unfused")

    results = []

    for filename in tqdm(os.listdir(audio_folder), desc="🔍 Classifying"):
        if not filename.lower().endswith(('.wav', '.mp3', '.aif', '.flac', '.ogg')):
            continue
        full_path = os.path.join(audio_folder, filename)
        embedding = embed_audio(full_path, processor, model)
        if embedding is not None:
            pred = clf.predict([embedding])[0]
            label = le.inverse_transform([pred])[0]
            results.append({'filename': filename, 'full_path': full_path, 'predicted_label': label})

    # Save to CSV
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"✅ Predictions saved to {output_csv}")

if __name__ == "__main__":
    print("🎯 Inference Runner")
    audio_folder = input("Enter path to audio folder: ").strip()
    model_path = input("Enter path to trained model (.joblib): ").strip()
    encoder_path = input("Enter path to label encoder (.joblib): ").strip()
    output_csv = input("Enter path to save predictions CSV: ").strip()

    classify_audio_folder(audio_folder, model_path, encoder_path, output_csv)
