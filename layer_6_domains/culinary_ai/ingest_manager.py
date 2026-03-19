"""
YES_CHEF Ingestion Manager
Handles batch ingestion with deduplication tracking and logging
"""
import json
import hashlib
import signal
import threading
from pathlib import Path
from typing import Dict, List, Optional, Set
from datetime import datetime
from dataclasses import dataclass, asdict
import logging

from engines.document_ingestion import DocumentIngestionEngine, DocumentType, ContentType
from engines.rag_engine import RAGEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TimeoutException(Exception):
    """Raised when an operation times out"""
    pass


def ingest_with_timeout(func, timeout_secs=60):
    """Execute a function with a timeout"""
    result = [None]
    exception = [None]
    
    def wrapper():
        try:
            result[0] = func()
        except Exception as e:
            exception[0] = e
    
    thread = threading.Thread(target=wrapper, daemon=True)
    thread.start()
    thread.join(timeout=timeout_secs)
    
    if thread.is_alive():
        raise TimeoutException(f"Ingestion timed out after {timeout_secs} seconds")
    
    if exception[0]:
        raise exception[0]
    
    return result[0]


@dataclass
class IngestionRecord:
    """Record of a single file ingestion"""
    file_path: str
    file_hash: str
    file_size: int
    content_type: str
    ingestion_date: str
    success: bool
    error: Optional[str] = None
    chunks_created: int = 0
    recipes_found: int = 0
    techniques_found: int = 0


class IngestionTracker:
    """Tracks ingested files to prevent duplicates"""
    
    def __init__(self, tracking_file: str = "data/.ingestion_log.json"):
        self.tracking_file = Path(tracking_file)
        self.tracking_file.parent.mkdir(parents=True, exist_ok=True)
        self.records: Dict[str, IngestionRecord] = {}
        self._load_records()
    
    def _load_records(self):
        """Load existing ingestion records"""
        if self.tracking_file.exists():
            try:
                with open(self.tracking_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.records = {
                        k: IngestionRecord(**v) for k, v in data.items()
                    }
                logger.info(f"Loaded {len(self.records)} ingestion records")
            except Exception as e:
                logger.error(f"Error loading tracking file: {e}")
                self.records = {}
        else:
            logger.info("No existing ingestion records found, starting fresh")
    
    def _save_records(self):
        """Save ingestion records to file"""
        try:
            with open(self.tracking_file, 'w', encoding='utf-8') as f:
                data = {k: asdict(v) for k, v in self.records.items()}
                json.dump(data, f, indent=2)
            logger.info(f"Saved {len(self.records)} ingestion records")
        except Exception as e:
            logger.error(f"Error saving tracking file: {e}")
    
    @staticmethod
    def compute_file_hash(file_path: Path) -> str:
        """Compute SHA256 hash of file"""
        sha256 = hashlib.sha256()
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except Exception as e:
            logger.error(f"Error hashing file {file_path}: {e}")
            return ""
    
    def is_ingested(self, file_path: Path) -> bool:
        """Check if file has been ingested"""
        file_hash = self.compute_file_hash(file_path)
        if not file_hash:
            return False
        
        # Check by hash (most reliable)
        for record in self.records.values():
            if record.file_hash == file_hash and record.success:
                return True
        
        return False
    
    def add_record(self, record: IngestionRecord):
        """Add an ingestion record"""
        self.records[record.file_hash] = record
        self._save_records()
    
    def get_stats(self) -> Dict[str, any]:
        """Get ingestion statistics"""
        total = len(self.records)
        successful = sum(1 for r in self.records.values() if r.success)
        failed = total - successful
        
        content_types = {}
        for record in self.records.values():
            if record.success:
                content_types[record.content_type] = content_types.get(record.content_type, 0) + 1
        
        return {
            "total_files": total,
            "successful": successful,
            "failed": failed,
            "content_types": content_types,
            "total_chunks": sum(r.chunks_created for r in self.records.values()),
            "total_recipes": sum(r.recipes_found for r in self.records.values()),
            "total_techniques": sum(r.techniques_found for r in self.records.values())
        }


class BatchIngestionManager:
    """Manages batch ingestion of culinary documents"""
    
    def __init__(self, base_path: str = "data"):
        self.base_path = Path(base_path)
        self.tracker = IngestionTracker()
        self.engine = DocumentIngestionEngine()
        self.rag_engine = RAGEngine()  # Add RAG engine for indexing
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def ingest_directory(
        self,
        directory: str,
        content_type: ContentType = ContentType.GENERAL,
        recursive: bool = True,
        file_extensions: Optional[List[str]] = None,
        skip_corrupted: bool = False
    ) -> Dict[str, any]:
        """
        Ingest all files in a directory
        
        Args:
            directory: Path to directory
            content_type: Default content type for files
            recursive: Whether to search recursively
            file_extensions: List of extensions to include (e.g., ['.pdf', '.epub'])
            skip_corrupted: Whether to skip files that fail to parse
        
        Returns:
            Dictionary with ingestion statistics
        """
        dir_path = Path(directory)
        if not dir_path.exists():
            self.logger.error(f"Directory not found: {directory}")
            return {"error": "Directory not found"}
        
        # Default extensions if none specified
        if file_extensions is None:
            file_extensions = ['.pdf', '.epub', '.txt', '.md', '.json', '.docx']
        
        # Find all matching files
        files = []
        if recursive:
            for ext in file_extensions:
                files.extend(dir_path.rglob(f'*{ext}'))
        else:
            for ext in file_extensions:
                files.extend(dir_path.glob(f'*{ext}'))
        
        self.logger.info(f"Found {len(files)} files in {directory}")
        
        # Process files
        stats = {
            "total_files": len(files),
            "skipped": 0,
            "processed": 0,
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        for file_path in files:
            try:
                # Check if already ingested
                if self.tracker.is_ingested(file_path):
                    self.logger.info(f"Skipping already ingested file: {file_path.name}")
                    stats["skipped"] += 1
                    continue
                
                # Ingest file
                self.logger.info(f"Ingesting: {file_path.name}")
                result = self._ingest_file(file_path, content_type)
                
                stats["processed"] += 1
                if result["success"]:
                    stats["successful"] += 1
                else:
                    stats["failed"] += 1
                    stats["errors"].append({
                        "file": str(file_path),
                        "error": result.get("error", "Unknown error")
                    })
                
            except KeyboardInterrupt:
                self.logger.warning("Ingestion interrupted by user")
                break
            except Exception as e:
                error_msg = str(e)
                self.logger.error(f"Error processing {file_path}: {error_msg}")
                
                if skip_corrupted:
                    # Log but continue
                    self.logger.info(f"Skipping corrupted file: {file_path.name}")
                    stats["skipped"] += 1
                else:
                    stats["failed"] += 1
                    stats["errors"].append({"file": str(file_path), "error": error_msg})
        
        # Save final stats
        self.logger.info(f"Ingestion complete: {stats['successful']}/{stats['total_files']} successful")
        return stats
    
    def _ingest_file(self, file_path: Path, content_type: ContentType) -> Dict[str, any]:
        """Ingest a single file with timeout protection"""
        try:
            # Compute file hash
            file_hash = self.tracker.compute_file_hash(file_path)
            if not file_hash:
                return {"success": False, "error": "Could not compute file hash"}
            
            # Detect document type
            ext = file_path.suffix.lower()
            doc_type_map = {
                '.pdf': DocumentType.PDF,
                '.epub': DocumentType.EPUB,
                '.txt': DocumentType.TEXT,
                '.md': DocumentType.MARKDOWN,
                '.json': DocumentType.JSON,
                '.docx': DocumentType.DOCX,
                '.html': DocumentType.HTML
            }
            doc_type = doc_type_map.get(ext, DocumentType.TEXT)
            
            # Ingest with engine - with timeout protection
            try:
                result = ingest_with_timeout(
                    lambda: self.engine.ingest_file(
                        str(file_path),
                        content_type=content_type  # Pass enum, not .value
                    ),
                    timeout_secs=30  # 30 second timeout per file
                )
            except TimeoutException as te:
                return {"success": False, "error": f"Ingestion timeout: {str(te)}"}
            
            # Handle both dataclass and dict returns from engine
            if hasattr(result, 'to_dict'):
                # ExtractedContent dataclass
                result_dict = result.to_dict()
                success = True
                chunks = 0
                recipes = len(result.recipes) if hasattr(result, 'recipes') else 0
                techniques = len(result.techniques) if hasattr(result, 'techniques') else 0
                error = None
                
                # **NEW: Index extracted data into RAG engine**
                try:
                    # Index recipes
                    for recipe in result.recipes:
                        # Map title -> name if needed
                        recipe_data = dict(recipe)
                        if 'title' in recipe_data and 'name' not in recipe_data:
                            recipe_data['name'] = recipe_data['title']
                        
                        # Ensure name exists before indexing
                        if recipe_data.get('name'):
                            recipe_data.update({
                                "source_document": str(file_path),
                                "doc_id": result.doc_id
                            })
                            self.rag_engine.index_recipe(recipe_data)
                    
                    # Index techniques
                    for technique in result.techniques:
                        # Ensure name field exists
                        technique_data = dict(technique)
                        if 'title' in technique_data and 'name' not in technique_data:
                            technique_data['name'] = technique_data['title']
                        
                        if technique_data.get('name'):
                            technique_data.update({
                                "source_document": str(file_path),
                                "doc_id": result.doc_id
                            })
                            self.rag_engine.index_technique(technique_data)
                    
                    self.logger.info(f"Indexed {recipes} recipes and {techniques} techniques from {file_path.name}")
                except Exception as e:
                    self.logger.error(f"Error indexing data for {file_path.name}: {e}")
                    # Don't fail the ingest, just log the error
                    
            elif isinstance(result, dict):
                result_dict = result
                success = result.get("success", True)
                chunks = result.get("chunks_created", 0)
                recipes = len(result.get("recipes", []))
                techniques = len(result.get("techniques", []))
                error = result.get("error")
            else:
                # Unknown result type
                return {"success": False, "error": f"Unknown result type: {type(result)}"}
            
            # Create record
            record = IngestionRecord(
                file_path=str(file_path),
                file_hash=file_hash,
                file_size=file_path.stat().st_size,
                content_type=content_type.value,
                ingestion_date=datetime.now().isoformat(),
                success=success,
                error=error,
                chunks_created=chunks,
                recipes_found=recipes,
                techniques_found=techniques
            )
            
            # Save record
            self.tracker.add_record(record)
            
            return {
                "success": success,
                "chunks_created": chunks,
                "recipes": recipes,
                "techniques": techniques,
                "error": error
            }
            
        except Exception as e:
            self.logger.error(f"Error ingesting {file_path}: {e}")
            
            # Save failed record
            record = IngestionRecord(
                file_path=str(file_path),
                file_hash=file_hash if 'file_hash' in locals() else "",
                file_size=file_path.stat().st_size if file_path.exists() else 0,
                content_type=content_type.value,
                ingestion_date=datetime.now().isoformat(),
                success=False,
                error=str(e)
            )
            self.tracker.add_record(record)
            
            return {"success": False, "error": str(e)}
    
    def get_ingestion_stats(self) -> Dict[str, any]:
        """Get comprehensive ingestion statistics"""
        return self.tracker.get_stats()
    
    def reset_tracking(self, confirm: bool = False):
        """Reset ingestion tracking (use with caution!)"""
        if confirm:
            self.tracker.records = {}
            self.tracker._save_records()
            self.logger.warning("Ingestion tracking has been reset")
        else:
            self.logger.warning("Reset requires confirmation flag")


def main():
    """Run batch ingestion"""
    manager = BatchIngestionManager()
    
    # Get initial stats
    initial_stats = manager.get_ingestion_stats()
    logger.info(f"Initial stats: {initial_stats}")
    
    # Ingest techniques
    logger.info("\n=== INGESTING TECHNIQUES ===")
    techniques_stats = manager.ingest_directory(
        directory="data/techniques",
        content_type=ContentType.TECHNIQUE,
        recursive=True,
        file_extensions=['.json', '.txt', '.md']
    )
    logger.info(f"Techniques ingestion: {techniques_stats}")
    
    # Ingest cookbooks
    logger.info("\n=== INGESTING COOKBOOKS ===")
    cookbooks_stats = manager.ingest_directory(
        directory="data/cookbooks",
        content_type=ContentType.GENERAL,  # Will auto-detect recipes
        recursive=True,
        file_extensions=['.pdf', '.epub']
    )
    logger.info(f"Cookbooks ingestion: {cookbooks_stats}")
    
    # Get final stats
    final_stats = manager.get_ingestion_stats()
    logger.info(f"\n=== FINAL STATISTICS ===")
    logger.info(json.dumps(final_stats, indent=2))
    
    return {
        "techniques": techniques_stats,
        "cookbooks": cookbooks_stats,
        "final_stats": final_stats
    }


if __name__ == "__main__":
    main()
