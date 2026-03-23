import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# audio_auditor.py — Updated with One-Shot Mode + Multi-Preset + Junk Filter
import os, argparse, logging
from pathlib import Path
from typing import Dict
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import librosa

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

SUPPORTED_AUDIO = (".wav", ".mp3", ".flac", ".ogg", ".aiff", ".aac", ".m4a", ".wma")
JUNK_EXTENSIONS = (".asd", ".nfo", ".txt", ".jpg", ".jpeg", ".png", ".DS_Store", ".url", ".lnk")

PRESETS = {
    "808":         {"min_dur": 1.0, "max_dur": 3.0, "rms": 0.005},
    "bass":        {"min_dur": 0.5, "max_dur": 2.0, "rms": 0.005},
    "clap":        {"min_dur": 0.1, "max_dur": 0.3, "rms": 0.005},
    "closed_hat":  {"min_dur": 0.01, "max_dur": 0.1, "rms": 0.005},
    "crash":       {"min_dur": 1.0, "max_dur": 3.0, "rms": 0.005},
    "cymbal":      {"min_dur": 1.0, "max_dur": 5.0, "rms": 0.005},
    "kick":        {"min_dur": 0.1, "max_dur": 0.5, "rms": 0.005},
    "open_hat":    {"min_dur": 0.2, "max_dur": 1.0, "rms": 0.005},
    "perc":        {"min_dur": 0.1, "max_dur": 0.5, "rms": 0.005},
    "rim":         {"min_dur": 0.1, "max_dur": 0.3, "rms": 0.005},
    "riser":       {"min_dur": 2.0, "max_dur": 10.0, "rms": 0.005},
    "shaker":      {"min_dur": 0.1, "max_dur": 0.5, "rms": 0.005},
    "sweep":       {"min_dur": 1.0, "max_dur": 5.0, "rms": 0.005},
    "synth":       {"min_dur": 0.5, "max_dur": 2.0, "rms": 0.005},
}

def analyze_audio(file_path: Path):
    try:
        y, sr = librosa.load(str(file_path), mono=True)
        duration = librosa.get_duration(y=y, sr=sr)
        rms = np.sqrt(np.mean(y**2))
        return {"duration": duration, "rms": rms}
    except Exception as e:
        logging.warning(f"⚠️ Could not read: {file_path.name} → {e}")
        return {"duration": 0, "rms": 0}

def file_passes(file_path: Path, min_dur: float, max_dur: float, rms_threshold: float):
    features = analyze_audio(file_path)
    return (min_dur <= features["duration"] <= max_dur) and (features["rms"] >= rms_threshold)

def clean_folder(folder: Path, min_dur: float, max_dur: float, rms_threshold: float, dry_run: bool):
    bad_folder = folder / "_BAD_FILES"
    bad_folder.mkdir(exist_ok=True)

    files = list(folder.glob("*"))
    for f in files:
        # Skip subfolders
        if f.is_dir():
            continue
        # Junk file filter
        if f.suffix.lower() in JUNK_EXTENSIONS:
            logging.info(f"🗑️ Junk file: {f.name}")
            if not dry_run:
                f.rename(bad_folder / f.name)
            continue
        # Audio check
        if f.suffix.lower() not in SUPPORTED_AUDIO:
            logging.info(f"❌ Unsupported: {f.name}")
            if not dry_run:
                f.rename(bad_folder / f.name)
            continue
        # Audio analysis
        if not file_passes(f, min_dur, max_dur, rms_threshold):
            logging.info(f"🚫 Flagged: {f.name}")
            if not dry_run:
                f.rename(bad_folder / f.name)
        else:
            logging.debug(f"✅ Passed: {f.name}")

def match_preset(folder_name: str) -> str:
    name = folder_name.strip().lower().replace(" ", "_").replace("-", "_")
    for preset in PRESETS.keys():
        if preset in name:
            return preset
    return None

def scan_base_dir(base_dir: Path, dry_run: bool):
    logging.info(f"\n🎯 Scanning One-Shots Base Directory: {base_dir}")
    for subfolder in base_dir.iterdir():
        if subfolder.is_dir():
            preset_key = match_preset(subfolder.name)
            if not preset_key:
                logging.warning(f"❌ No matching preset for {subfolder.name}, skipping.")
                continue
            settings = PRESETS[preset_key]
            logging.info(f"\n📂 Folder: {subfolder.name} → Preset: {preset_key} → {settings}")
            clean_folder(subfolder, settings["min_dur"], settings["max_dur"], settings["rms"], dry_run)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", help="Run on single folder with custom or preset settings")
    parser.add_argument("--preset", help="Apply preset (e.g., 808, clap, kick)")
    parser.add_argument("--base_dir", help="Scan a base one_shots directory and apply preset by subfolder")
    parser.add_argument("--dry_run", action="store_true", help="Do not move files, just log")
    args = parser.parse_args()

    if args.base_dir:
        base_path = Path(args.base_dir)
        if not base_path.exists():
            logging.error("❌ Base directory does not exist.")
            return
        scan_base_dir(base_path, args.dry_run)

    elif args.folder:
        folder_path = Path(args.folder)
        if not folder_path.exists():
            logging.error("❌ Folder does not exist.")
            return
        if args.preset:
            preset_key = args.preset.lower()
            if preset_key not in PRESETS:
                logging.error("❌ Invalid preset.")
                return
            p = PRESETS[preset_key]
            logging.info(f"🎯 Running on {args.folder} using preset {preset_key}")
            clean_folder(folder_path, p["min_dur"], p["max_dur"], p["rms"], args.dry_run)
        else:
            logging.warning("⚠️ No preset set — using default settings.")
            clean_folder(folder_path, 0.1, 2.5, 0.005, args.dry_run)

    else:
        print("❗ Use --folder or --base_dir to run this tool.")

if __name__ == "__main__":
    main()
