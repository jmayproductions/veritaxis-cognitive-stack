#!/usr/bin/env python3
"""
Test script to verify Kitchen Copilot RAG indexing works
"""
from ingest_manager import BatchIngestionManager
from pathlib import Path

# Initialize manager
manager = BatchIngestionManager()

# Reset tracking to allow fresh ingestion
print("Resetting ingestion tracking...")
manager.tracker.records = {}
manager.tracker._save_records()

# Ingest a single cookbook file to test
cookbook_dir = Path("data/cookbooks")
if cookbook_dir.exists():
    print(f"\nTesting ingestion from: {cookbook_dir}")
    print(f"{'='*60}")
    
    # Use ingest_directory to test the integration
    result = manager.ingest_directory(str(cookbook_dir))
    
    print(f"\n{'='*60}")
    print("INGESTION COMPLETE")
    print(f"{'='*60}")
    print(f"Result: {result}")
else:
    print("data/cookbooks/ directory not found")

# Print stats
print(f"\n{'='*60}")
print("INGESTION STATS")
print(f"{'='*60}")
stats = manager.tracker.get_stats()
for key, value in stats.items():
    print(f"{key}: {value}")

