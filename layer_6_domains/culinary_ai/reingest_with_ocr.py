#!/usr/bin/env python3
"""
Re-ingest all files with OCR-enhanced extraction
This will update the vector store with better text from image-based PDFs
"""
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType
from pathlib import Path
import time

print("="*60)
print("ENHANCED INGESTION WITH OCR")
print("="*60)
print("This will re-process all cookbooks with OCR support")
print("Image-based PDFs will be converted and text extracted")
print("="*60)

# Clear old tracking and vector store
manager = BatchIngestionManager()
print("\nClearing old ingestion records...")
manager.tracker.records = {}
manager.tracker._save_records()

# Delete old vector store
vector_store_path = Path("data/vector_store.pkl")
if vector_store_path.exists():
    vector_store_path.unlink()
    print("Deleted old vector store")

print("\nStarting OCR-enhanced ingestion...")
print("This will take longer but extract MUCH more content\n")

start_time = time.time()

# Ingest all cookbooks
result = manager.ingest_directory(
    "data/cookbooks",
    content_type=ContentType.GENERAL,
    recursive=False
)

elapsed = time.time() - start_time

print(f"\n{'='*60}")
print("INGESTION COMPLETE")
print(f"{'='*60}")
print(f"Time elapsed: {elapsed/60:.1f} minutes")
print(f"Files processed: {result.get('processed', 0)}")
print(f"Successful: {result.get('successful', 0)}")
print(f"Failed: {result.get('failed', 0)}")

stats = manager.tracker.get_stats()
print(f"\nTotal Techniques: {stats['total_techniques']}")
print(f"Total Recipes: {stats['total_recipes']}")
print(f"{'='*60}")
