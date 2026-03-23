#!/usr/bin/env python3
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

"""
core/auditor.py

🧹 SONIKLASH AUDIO AUDITOR
Combines length filtering, silence detection, and junk flagging.
Fully interactive with dry run and progress bar.
"""

import os
import shutil
import numpy as np
import librosa
from pathlib import Path
from tqdm import tqdm

SUPPORTED_AUDIO = {".wav", ".mp3", ".flac", ".aiff", ".ogg"}


def is_silent(y, rms_thresh=0.01):
    rms = librosa.feature.rms(y=y)
    silence_ratio = np.sum(rms < rms_thresh) / rms.shape[1]
    return silence_ratio > 0.9


def audit_audio_file(file_path, min_dur, max_dur, rms_thresh):
    try:
        y, sr = librosa.load(file_path, sr=48000)
        duration = librosa.get_duration(y=y, sr=sr)
        if duration < min_dur or duration > max_dur:
            return "length"
        if is_silent(y, rms_thresh):
            return "silent"
        return "ok"
    except Exception:
        return "corrupt"


def process_folder(folder_path, min_dur, max_dur, rms_thresh, move_bad, dry_run):
    folder_path = Path(folder_path)
    bad_dir = folder_path / "_BAD_FILES"
    bad_dir.mkdir(exist_ok=True)

    files = [f for f in folder_path.rglob("*") if f.suffix.lower() in SUPPORTED_AUDIO]
    print(f"\n🔍 Scanning {len(files)} audio files...\n")

    for file in tqdm(files, desc="Auditing"):
        result = audit_audio_file(file, min_dur, max_dur, rms_thresh)
        if result != "ok":
            if dry_run:
                print(f"[DRY RUN] Flagged {file.name} as {result}")
            elif move_bad:
                target = bad_dir / file.name
                shutil.move(str(file), str(target))
                print(f"[MOVED] {file.name} -> _BAD_FILES ({result})")
            else:
                print(f"[FLAGGED] {file.name} ({result})")


def interactive_audit():
    print("\n🧹 SONIKLASH AUDIO AUDITOR")
    folder = input("Folder to audit: ").strip()
    min_dur = float(input("Minimum duration in seconds (e.g. 0.2): ").strip())
    max_dur = float(input("Maximum duration in seconds (e.g. 30): ").strip())
    rms_thresh = float(input("Silence RMS threshold (default = 0.01): ").strip() or 0.01)
    move_bad = input("Move flagged files to _BAD_FILES? (y/n): ").strip().lower().startswith("y")
    dry_run = input("Dry run only (no move)? (y/n): ").strip().lower().startswith("y")

    process_folder(folder, min_dur, max_dur, rms_thresh, move_bad, dry_run)


if __name__ == "__main__":
    interactive_audit()