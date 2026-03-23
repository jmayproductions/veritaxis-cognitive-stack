#!/usr/bin/env python3
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

"""
core/audio_utils.py

Enhanced interactive CLI for audio feature extraction with overwriting,
quarantine support, and robust feature saving (JSON + NPY).
"""

import warnings
import json
import shutil
import numpy as np
import sys
from pathlib import Path

try:
    import librosa
except ImportError:
    print("Error: librosa is not installed. Please install it with 'pip install librosa'")
    sys.exit(1)

def to_python_types(d):
    """Convert NumPy values in a dictionary to native Python types."""
    out = {}
    for k, v in d.items():
        if isinstance(v, np.generic):
            out[k] = v.item()
        else:
            out[k] = v
    return out

def load_audio(file_path, sr=22050, mono=True, res_type=None):
    try:
        y, orig_sr = librosa.load(file_path, sr=None, mono=mono, dtype=np.float32)
        if sr and orig_sr != sr:
            res_type = res_type or "soxr_hq"
            y = librosa.resample(y, orig_sr, sr, res_type=res_type)
            orig_sr = sr
        return y, orig_sr
    except Exception as e:
        warnings.warn(f"Failed loading {file_path}: {e}")
        return None, None

def extract_core_features(y, sr):
    duration = librosa.get_duration(y=y, sr=sr)
    rms = np.mean(librosa.feature.rms(y=y))
    zcr = np.mean(librosa.feature.zero_crossing_rate(y))
    return {"duration": duration, "rms": rms, "zcr": zcr}

def extract_beat_features(y, sr):
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    onsets = librosa.onset.onset_detect(y=y, sr=sr)
    return {"tempo": tempo, "onsets": len(onsets)}

def extract_spectral_features(y, sr):
    centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
    bandwidth = np.mean(librosa.feature.spectral_bandwidth(y=y, sr=sr))
    flatness = np.mean(librosa.feature.spectral_flatness(y=y))
    return {"centroid": centroid, "bandwidth": bandwidth, "flatness": flatness}

def extract_mfcc_features(y, sr, n_mfcc=13):
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
    return {f"mfcc_{i+1}": float(np.mean(mfcc[i])) for i in range(n_mfcc)}

def extract_audio_features(
    file_path, sr=22050, save_json=False, save_npy=False,
    out_dir=None, debug=False, quarantine=False, dry_run=False, overwrite_npy=False
):
    file_path = Path(file_path)
    try:
        if not file_path.suffix.lower() == '.wav':
            raise ValueError("Not a .wav file")

        base = file_path.stem
        output_directory = Path(out_dir) if out_dir else file_path.parent
        json_path = output_directory / f"{base}.features.json"
        npy_path = output_directory / f"{base}.features.npy"

        if not overwrite_npy and (json_path.exists() or npy_path.exists()):
            print(f"[SKIP] Already processed: {file_path.name}")
            return {}

        if dry_run:
            print(f"[DRY RUN] Would process: {file_path.name}")
            return {}

        y, actual_sr = load_audio(file_path, sr=sr)
        if y is None:
            raise ValueError("Failed to load audio")

        features = {}
        features.update(extract_core_features(y, actual_sr))
        features.update(extract_beat_features(y, actual_sr))
        features.update(extract_spectral_features(y, actual_sr))
        features.update(extract_mfcc_features(y, actual_sr))

        features_clean = to_python_types(features)

        if debug:
            print(f"[DEBUG] Features for {file_path.name}:")
            for k, v in features_clean.items():
                print(f"  {k}: {v}")

        output_directory.mkdir(parents=True, exist_ok=True)
        if save_json:
            with open(json_path, "w") as f:
                json.dump(features_clean, f, indent=2)
        if save_npy:
            np.save(npy_path, np.array(list(features_clean.values()), dtype=np.float32))

        return features_clean

    except Exception as e:
        if quarantine:
            quarantine_dir = file_path.parent / "_QUARANTINE"
            quarantine_dir.mkdir(exist_ok=True)
            shutil.move(str(file_path), str(quarantine_dir / file_path.name))
            print(f"[QUARANTINE] {file_path.name} -> _QUARANTINE ({e})")
        elif debug:
            print(f"[ERROR] Failed to extract features from {file_path}: {e}")
        return {}

def main():
    print("\n--- Soniklash Audio Feature Extractor ---")
    input_path = Path(input("Enter file or directory path: ").strip())
    sr = int(input("Target sample rate [22050]: ").strip() or "22050")
    save_json = input("Save JSON features? (y/n): ").lower().startswith('y')
    save_npy = input("Save NPY features? (y/n): ").lower().startswith('y')
    out_dir = input("Output directory (leave blank for same dir as input): ").strip()
    debug = input("Enable debug mode? (y/n): ").lower().startswith('y')
    quarantine = input("Quarantine broken files? (y/n): ").lower().startswith('y')
    dry_run = input("Dry run (simulate actions)? (y/n): ").lower().startswith('y')
    overwrite_npy = input("Overwrite existing NPY/JSON files? (y/n): ").lower().startswith('y')

    audio_extensions = {".wav"}

    if input_path.is_dir():
        audio_files = [f for f in input_path.rglob("*") if f.suffix.lower() in audio_extensions]
    elif input_path.is_file() and input_path.suffix.lower() in audio_extensions:
        audio_files = [input_path]
    else:
        print("[ERROR] Invalid path or unsupported file format.")
        sys.exit(1)

    print(f"Found {len(audio_files)} file(s). Processing...")

    for file in audio_files:
        extract_audio_features(
            file, sr=sr, save_json=save_json, save_npy=save_npy,
            out_dir=out_dir, debug=debug, quarantine=quarantine, dry_run=dry_run, overwrite_npy=overwrite_npy
        )
    
    print("\n✅ Finished processing.")

if __name__ == "__main__":
    main()
