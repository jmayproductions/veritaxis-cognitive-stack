"""
Full system ingestion - PDFs + JSONs + Techniques
"""
from pathlib import Path
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType
import time

def main():
    manager = BatchIngestionManager()
    
    print("="*60)
    print("FULL SYSTEM INGESTION")
    print("="*60)
    
    # Clear old data
    print("\nClearing old vector store...")
    vector_store_path = Path("data/vector_store.pkl")
    if vector_store_path.exists():
        vector_store_path.unlink()
    
    manager.tracker.records = {}
    manager.tracker._save_records()
    
    start = time.time()
    
    # 1. Ingest cookbooks (PDFs)
    print("\n[1/3] Ingesting cookbooks...")
    result1 = manager.ingest_directory("data/cookbooks", ContentType.GENERAL)
    print(f"  Processed: {result1['processed']}, Successful: {result1['successful']}")
    
    # 2. Ingest recipes (JSON)
    print("\n[2/3] Ingesting recipes...")
    result2 = manager.ingest_directory("data/recipes", ContentType.RECIPE)
    print(f"  Processed: {result2['processed']}, Successful: {result2['successful']}")
    
    # 3. Ingest techniques
    print("\n[3/3] Ingesting techniques...")
    result3 = manager.ingest_directory("data/techniques", ContentType.TECHNIQUE)
    print(f"  Processed: {result3['processed']}, Successful: {result3['successful']}")
    
    elapsed = time.time() - start
    
    print("\n" + "="*60)
    print("INGESTION COMPLETE")
    print("="*60)
    print(f"Time: {elapsed/60:.1f} minutes")
    print(f"\nTotal files processed: {result1['processed'] + result2['processed'] + result3['processed']}")
    print(f"Total successful: {result1['successful'] + result2['successful'] + result3['successful']}")
    print("="*60)

if __name__ == "__main__":
    main()
