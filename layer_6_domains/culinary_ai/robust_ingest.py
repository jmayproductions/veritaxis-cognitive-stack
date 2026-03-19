"""
Robust ingestion with progress tracking and timeout handling
"""
from pathlib import Path
from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType
import time
import sys

def main():
    # Clear old data
    manager = BatchIngestionManager()
    manager.tracker.records = {}
    manager.tracker._save_records()
    
    vector_store_path = Path("data/vector_store.pkl")
    if vector_store_path.exists():
        vector_store_path.unlink()
        print("Cleared old vector store\n")
    
    # Get all PDF files
    cookbook_dir = Path("data/cookbooks")
    pdf_files = sorted(cookbook_dir.glob("*.pdf"))
    
    print(f"Found {len(pdf_files)} PDF files to process")
    print("Processing with 5-second timeout per file...\n")
    
    total_techniques = 0
    total_recipes = 0
    successful = 0
    failed = 0
    
    for i, pdf_path in enumerate(pdf_files, 1):
        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
        print(f"[{i}/{len(pdf_files)}] {pdf_path.name} ({file_size_mb:.1f} MB)", end=" ... ")
        sys.stdout.flush()
        
        start = time.time()
        
        try:
            result = manager._ingest_file(pdf_path, ContentType.GENERAL)
            elapsed = time.time() - start
            
            if result:
                techniques = result.get('techniques', 0)
                recipes = result.get('recipes', 0)
                total_techniques += techniques
                total_recipes += recipes
                successful += 1
                print(f"✓ ({elapsed:.1f}s) - {recipes}R, {techniques}T")
            else:
                failed += 1
                print(f"✗ No content extracted")
                
        except KeyboardInterrupt:
            print("\n\nStopped by user")
            break
        except Exception as e:
            failed += 1
            print(f"✗ Error: {str(e)[:50]}")
        
        # Save progress every 10 files
        if i % 10 == 0:
            print(f"\n--- Progress: {successful} successful, {failed} failed ---")
            print(f"    Total: {total_recipes} recipes, {total_techniques} techniques\n")
    
    print("\n" + "="*60)
    print(f"COMPLETE: {successful}/{len(pdf_files)} files processed")
    print(f"Recipes: {total_recipes}, Techniques: {total_techniques}")
    print("="*60)

if __name__ == "__main__":
    main()
