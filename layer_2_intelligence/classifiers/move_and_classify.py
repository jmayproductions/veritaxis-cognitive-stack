import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import json
import shutil
from pathlib import Path

def move_files(metadata_path, sample_dest, preset_dest):
    metadata_path = Path(metadata_path)
    sample_dest = Path(sample_dest)
    preset_dest = Path(preset_dest)

    moved, skipped = 0, 0

    if not metadata_path.exists():
        print(f"[ERROR] Metadata not found: {metadata_path}")
        return

    with metadata_path.open("r", encoding="utf-8") as f:
        entries = [json.loads(line.strip()) for line in f if line.strip()]

    for entry in entries:
        source = Path(entry["new_name"])
        if not source.exists():
            print(f"[SKIP] Source not found: {source}")
            skipped += 1
            continue

        if entry["type"] == "preset":
            plugin = entry.get("plugin", "unknown").replace("/", "_")
            dest = preset_dest / plugin / source.name
        else:
            tag = entry["tags"][0] if entry["tags"] else "misc"
            sample_type = "loops" if "loop" in entry["tags"] else "one_shots"
            dest = sample_dest / sample_type / tag / source.name

        dest.parent.mkdir(parents=True, exist_ok=True)

        try:
            shutil.move(str(source), str(dest))
            print(f"[MOVE] {source.name} → {dest}")
            moved += 1
        except Exception as e:
            print(f"[ERROR] Could not move {source}: {e}")
            skipped += 1

    print(f"\n✅ Moved: {moved} files")
    print(f"❌ Skipped: {skipped} files")

if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    metadata = base / "data/staging/metadata/ingest_log.jsonl"
    clean_samples = base / "data/clean"
    clean_presets = base / "data/presets"

    move_files(metadata, clean_samples, clean_presets)
