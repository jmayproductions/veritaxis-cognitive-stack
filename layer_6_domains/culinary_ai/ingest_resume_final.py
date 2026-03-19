"""
Resume and complete remaining ingestion after interruption
"""
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

from ingest_manager import BatchIngestionManager
from engines.document_ingestion import ContentType

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Known corrupted files to skip
SKIP_FILES = {
    "Baking and Pastry- The Culinary Institute of America.pdf",
}

def ingest_single_file(manager, file_path, content_type):
    """Ingest a single file"""
    try:
        file_name = file_path.name
        if file_name in SKIP_FILES:
            logger.info(f"Skipping known corrupted file: {file_name}")
            return {"file": file_name, "skipped": True}
        
        # Use the manager's internal method
        result = manager._ingest_file(file_path, content_type)
        return {"file": file_name, "result": result}
    except Exception as e:
        logger.error(f"Error processing {file_path.name}: {e}")
        return {"file": file_path.name, "error": str(e)}

def resume_ingestion():
    """Resume ingestion of remaining files"""
    manager = BatchIngestionManager()
    cookbook_dir = Path("data/cookbooks")
    
    # Get all PDF files
    pdf_files = sorted(cookbook_dir.glob("*.pdf"))
    
    # Filter out already ingested files
    files_to_process = []
    for pdf_file in pdf_files:
        file_hash = manager.tracker.compute_file_hash(pdf_file)
        if not manager.tracker.is_ingested(file_hash):
            files_to_process.append(pdf_file)
    
    logger.info(f"Found {len(files_to_process)} remaining files to process out of {len(pdf_files)} total")
    
    if len(files_to_process) == 0:
        logger.info("All files already processed!")
        final = manager.get_ingestion_stats()
        print("\n=== FINAL STATISTICS ===")
        print(json.dumps(final, indent=2))
        return
    
    # Process in parallel (limited threads to avoid overwhelming the system)
    processed = 0
    successful = 0
    failed = 0
    skipped = 0
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {
            executor.submit(ingest_single_file, manager, f, ContentType.GENERAL): f 
            for f in files_to_process
        }
        
        for i, future in enumerate(as_completed(futures), 1):
            try:
                result = future.result(timeout=35)  # 35 second timeout per file
                
                if result.get("skipped"):
                    skipped += 1
                    logger.info(f"[{i}/{len(files_to_process)}] Skipped: {result['file']}")
                elif "error" in result:
                    failed += 1
                    logger.error(f"[{i}/{len(files_to_process)}] Failed: {result['file']}")
                else:
                    res = result.get("result", {})
                    if res.get("success", False):
                        successful += 1
                        logger.info(f"[{i}/{len(files_to_process)}] Success: {result['file']}")
                    else:
                        failed += 1
                        logger.error(f"[{i}/{len(files_to_process)}] Failed: {result['file']}")
                
                processed += 1
            except Exception as e:
                failed += 1
                logger.error(f"[{i}/{len(files_to_process)}] Timeout/Error: {futures[future].name}: {e}")
                processed += 1
    
    # Final stats
    final = manager.get_ingestion_stats()
    
    print("\n=== RESUME INGESTION COMPLETE ===")
    print(f"Processed in this run: {processed}/{len(files_to_process)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")
    print()
    print("=== CUMULATIVE FINAL STATISTICS ===")
    print(json.dumps(final, indent=2))

if __name__ == "__main__":
    resume_ingestion()
