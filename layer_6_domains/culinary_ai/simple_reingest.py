"""
Simple re-ingestion - just process all files
"""
from pathlib import Path
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType

# Clear old data
manager = BatchIngestionManager()
manager.tracker.records = {}
manager.tracker._save_records()

vector_store_path = Path("data/vector_store.pkl")
if vector_store_path.exists():
    vector_store_path.unlink()

print("Starting ingestion of all cookbooks...")
print("This will take 5-10 minutes\n")

# Ingest
result = manager.ingest_directory("data/cookbooks", ContentType.GENERAL)

print(f"\nComplete! Processed {result['processed']} files")
print(f"Successful: {result['successful']}, Failed: {result['failed']}")
