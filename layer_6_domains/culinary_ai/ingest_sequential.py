"""
Ingest remaining 5 files with extended timeout for large files
"""
import json
from pathlib import Path
import logging

from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

SKIP_FILES = {
    "Baking and Pastry- The Culinary Institute of America.pdf",
}

def ingest_files_sequential():
    """Ingest remaining files one by one with extended timeout"""
    manager = BatchIngestionManager()
    cookbook_dir = Path("data/cookbooks")
    
    # Load the ingestion log
    log_path = Path("data/.ingestion_log.json")
    ingested_names = set()
    if log_path.exists():
        with open(log_path) as f:
            log = json.load(f)
        for record in log.values():
            ingested_names.add(Path(record['file_path']).name)
    
    # Get remaining files
    all_pdfs = sorted(cookbook_dir.glob("*.pdf"))
    files_to_process = [pdf for pdf in all_pdfs if pdf.name not in ingested_names]
    
    logger.info(f"Found {len(files_to_process)} remaining files to ingest")
    
    if len(files_to_process) == 0:
        print("\n✓ All files already ingested!")
        return
    
    successful = 0
    skipped = 0
    failed = 0
    
    for i, file_path in enumerate(files_to_process, 1):
        if file_path.name in SKIP_FILES:
            logger.info(f"[{i}/{len(files_to_process)}] SKIPPED (corrupted): {file_path.name}")
            skipped += 1
            continue
        
        try:
            logger.info(f"[{i}/{len(files_to_process)}] Starting ingestion: {file_path.name}")
            result = manager._ingest_file(file_path, ContentType.GENERAL)
            
            if result.get("success", False):
                techniques = result.get("techniques_found", 0)
                recipes = result.get("recipes_found", 0)
                logger.info(f"[{i}/{len(files_to_process)}] ✓ SUCCESS: {file_path.name} ({techniques} techniques, {recipes} recipes)")
                successful += 1
            else:
                logger.error(f"[{i}/{len(files_to_process)}] ✗ FAILED: {file_path.name}")
                failed += 1
        except Exception as e:
            logger.error(f"[{i}/{len(files_to_process)}] ✗ ERROR: {file_path.name} - {str(e)[:100]}")
            failed += 1
    
    # Final stats
    final = manager.get_ingestion_stats()
    
    print("\n" + "=" * 60)
    print("FINAL INGESTION SUMMARY")
    print("=" * 60)
    print(f"Total files processed: {len(files_to_process)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")
    print()
    print(f"Total records in log: {final['total_files']}")
    print(f"Total techniques extracted: {final['total_techniques_found']}")
    print(f"Total recipes extracted: {final['total_recipes_found']}")
    print("=" * 60)

if __name__ == "__main__":
    ingest_files_sequential()
