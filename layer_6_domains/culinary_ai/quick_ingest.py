#!/usr/bin/env python3
"""
Quick ingestion test with first 10 files
"""
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType
from pathlib import Path

manager = BatchIngestionManager()

# Reset tracking
manager.tracker.records = {}
manager.tracker._save_records()

# Ingest first 10 files only
cookbook_dir = Path("data/cookbooks")
files = sorted(list(cookbook_dir.glob("*.pdf")))[:10]

print(f"Ingesting {len(files)} files...")
for file_path in files:
    print(f"  {file_path.name}")
    result = manager._ingest_file(file_path, ContentType.GENERAL)
    print(f"    -> {result['chunks_created']} chunks, {result['recipes']} recipes, {result['techniques']} techniques")

print("\nIngestion complete!")
stats = manager.tracker.get_stats()
print(f"Total techniques indexed: {stats['total_techniques']}")
print(f"Total recipes indexed: {stats['total_recipes']}")
