"""
Re-ingest all cookbooks WITHOUT OCR
This will work with the PDFs that have embedded text
"""
from pathlib import Path
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType
import time

def main():
    print("=" * 60)
    print("STANDARD INGESTION (NO OCR)")
    print("=" * 60)
    print("Processing all cookbooks with standard PDF extraction")
    print("Image-based PDFs will have limited extraction")
    print("=" * 60)
    
    manager = BatchIngestionManager()
    
    # Clear old data
    print("\nClearing old ingestion records...")
    manager.tracker.records = {}
    manager.tracker._save_records()
    
    # Delete old vector store
    vector_store_path = Path("data/vector_store.pkl")
    if vector_store_path.exists():
        vector_store_path.unlink()
        print("Deleted old vector store")
    
    # Start fresh ingestion
    print("\nStarting standard ingestion...")
    print("This will be faster than OCR but may miss image-based content\n")
    
    start_time = time.time()
    
    try:
        result = manager.ingest_directory(
            "data/cookbooks",
            ContentType.GENERAL
        )
        
        elapsed = time.time() - start_time
        
        print("\n" + "=" * 60)
        print("INGESTION COMPLETE")
        print("=" * 60)
        print(f"Time elapsed: {elapsed/60:.1f} minutes")
        print(f"Files processed: {result['processed']}")
        print(f"Successful: {result['successful']}")
        print(f"Failed: {result['failed']}")
        print()
        
        # Get stats
        stats = manager.get_statistics()
        print(f"Total Techniques: {stats['total_techniques']}")
        print(f"Total Recipes: {stats['total_recipes']}")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\nIngestion interrupted by user")
        stats = manager.get_statistics()
        print(f"Partial stats - Techniques: {stats['total_techniques']}, Recipes: {stats['total_recipes']}")

if __name__ == "__main__":
    main()
