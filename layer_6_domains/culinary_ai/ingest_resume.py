"""
YES_CHEF Batch Ingestion - Resume Mode
Resumes interrupted ingestion and provides status
"""
import json
from pathlib import Path
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType

def resume_ingestion():
    """Resume batch ingestion from where it left off"""
    manager = BatchIngestionManager()
    
    # Get current stats
    current = manager.get_ingestion_stats()
    print("=== CURRENT INGESTION STATUS ===")
    print(json.dumps(current, indent=2))
    print()
    
    # Ingest techniques if not done
    techniques_done = current['successful'] > 0 and current['content_types'].get('technique', 0) > 0
    if not techniques_done:
        print("=== RESUMING TECHNIQUE INGESTION ===")
        result = manager.ingest_directory(
            directory="data/techniques",
            content_type=ContentType.TECHNIQUE,
            recursive=True,
            file_extensions=['.json', '.txt', '.md']
        )
        print(json.dumps(result, indent=2))
    
    # Ingest cookbooks
    print("\n=== RESUMING COOKBOOK INGESTION ===")
    result = manager.ingest_directory(
        directory="data/cookbooks",
        content_type=ContentType.GENERAL,
        recursive=True,
        file_extensions=['.pdf', '.epub'],
        skip_corrupted=True  # Skip files with errors
    )
    print(json.dumps(result, indent=2))
    
    # Final stats
    final = manager.get_ingestion_stats()
    print("\n=== FINAL STATISTICS ===")
    print(json.dumps(final, indent=2))
    
    # Summary
    print("\n=== SUMMARY ===")
    print(f"Total files processed: {final['total_files']}")
    print(f"Successful: {final['successful']}")
    print(f"Failed: {final['failed']}")
    print(f"Total techniques extracted: {final['total_techniques']}")
    print(f"Total recipes extracted: {final['total_recipes']}")
    print(f"Ingestion log: {manager.tracker.tracking_file}")

if __name__ == "__main__":
    resume_ingestion()
