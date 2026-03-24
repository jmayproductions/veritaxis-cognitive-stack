"""
Input Discovery Module

Recursive file scanning, hashing for deduplication, file type detection, and metadata extraction.
Handles large datasets (77GB+) with efficient scanning and progress tracking.
"""

import hashlib
import logging
import mimetypes
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Generator, List, Optional, Set, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime

try:
    import magic
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False

from PIL import Image
from PIL.ExifTags import TAGS
import psutil
from rich.progress import Progress, TaskID, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from tqdm import tqdm

from ingestor.config import UniversalIngestorConfig

logger = logging.getLogger(__name__)


@dataclass
class FileMetadata:
    """Comprehensive file metadata structure."""
    
    # Basic file information
    path: str
    filename: str
    size: int
    created_time: datetime
    modified_time: datetime
    accessed_time: datetime
    
    # File type and format
    extension: str
    mime_type: Optional[str] = None
    detected_type: Optional[str] = None  # From python-magic if available
    
    # Content hashes for deduplication
    content_hash: Optional[str] = None  # SHA256 of full content
    fast_hash: Optional[str] = None     # Hash of first/last chunks for quick comparison
    
    # Media-specific metadata
    image_metadata: Optional[Dict] = None
    video_metadata: Optional[Dict] = None
    audio_metadata: Optional[Dict] = None
    
    # Processing metadata
    scan_time: datetime = None
    is_duplicate: bool = False
    duplicate_of: Optional[str] = None
    processing_priority: int = 1  # 1=low, 5=high
    
    def __post_init__(self):
        if self.scan_time is None:
            self.scan_time = datetime.now()


class FileScanner:
    """High-performance file scanner with deduplication and metadata extraction."""
    
    def __init__(self, config: UniversalIngestorConfig):
        self.config = config
        self.seen_hashes: Dict[str, str] = {}  # hash -> original file path
        self.total_files_found = 0
        self.total_size_bytes = 0
        self.duplicates_found = 0
        
        # Supported file types
        self.image_extensions = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.bmp', '.tiff', '.tga'}
        self.video_extensions = {'.mp4', '.webm', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
        self.audio_extensions = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'}
        self.document_extensions = {'.pdf', '.txt', '.md', '.docx', '.doc', '.rtf'}
        self.code_extensions = {'.py', '.js', '.html', '.css', '.json', '.xml', '.yaml', '.yml'}
        
        # Initialize mime types
        mimetypes.init()
        
    def should_include_file(self, file_path: Path) -> bool:
        """
        Check if file should be included based on patterns and size limits.
        
        Args:
            file_path: Path to file to check
            
        Returns:
            True if file should be processed
        """
        try:
            # Check size limits
            if not file_path.is_file():
                return False
                
            file_size = file_path.stat().st_size
            if file_size < self.config.input.min_file_size:
                return False
            if file_size > self.config.input.max_file_size:
                logger.warning(f"Skipping large file ({file_size:,} bytes): {file_path}")
                return False
            
            # Check include patterns
            file_str = str(file_path)
            include_match = any(file_path.match(pattern) for pattern in self.config.input.include_patterns)
            if not include_match:
                return False
            
            # Check exclude patterns
            exclude_match = any(file_path.match(pattern) for pattern in self.config.input.exclude_patterns)
            if exclude_match:
                return False
            
            return True
            
        except (OSError, PermissionError) as e:
            logger.warning(f"Cannot access file {file_path}: {e}")
            return False
    
    def compute_file_hash(self, file_path: Path, hash_type: str = "sha256") -> Optional[str]:
        """
        Compute hash of file content.
        
        Args:
            file_path: Path to file
            hash_type: Hash algorithm (sha256, md5, etc.)
            
        Returns:
            Hex digest of file hash or None on error
        """
        try:
            hash_obj = hashlib.new(hash_type)
            
            with open(file_path, 'rb') as f:
                # Read in chunks to handle large files
                chunk_size = 8192
                while chunk := f.read(chunk_size):
                    hash_obj.update(chunk)
            
            return hash_obj.hexdigest()
            
        except (OSError, PermissionError) as e:
            logger.warning(f"Cannot hash file {file_path}: {e}")
            return None
    
    def compute_fast_hash(self, file_path: Path, chunk_size: int = 8192) -> Optional[str]:
        """
        Compute fast hash using first and last chunks of file for quick duplicate detection.
        
        Args:
            file_path: Path to file
            chunk_size: Size of chunks to read from start and end
            
        Returns:
            Hash of first and last chunks
        """
        try:
            file_size = file_path.stat().st_size
            if file_size <= chunk_size * 2:
                # Small file, just hash the whole thing
                return self.compute_file_hash(file_path)
            
            hash_obj = hashlib.sha256()
            
            with open(file_path, 'rb') as f:
                # Read first chunk
                first_chunk = f.read(chunk_size)
                hash_obj.update(first_chunk)
                
                # Seek to end and read last chunk
                f.seek(-chunk_size, 2)
                last_chunk = f.read(chunk_size)
                hash_obj.update(last_chunk)
                
                # Include file size in hash to avoid false positives
                hash_obj.update(str(file_size).encode())
            
            return hash_obj.hexdigest()
            
        except (OSError, PermissionError) as e:
            logger.warning(f"Cannot compute fast hash for {file_path}: {e}")
            return None
    
    def detect_file_type(self, file_path: Path) -> Tuple[Optional[str], Optional[str]]:
        """
        Detect file type using multiple methods.
        
        Args:
            file_path: Path to file
            
        Returns:
            Tuple of (mime_type, detected_type)
        """
        mime_type = None
        detected_type = None
        
        try:
            # Use mimetypes library
            mime_type, _ = mimetypes.guess_type(str(file_path))
            
            # Use python-magic if available (more accurate)
            if HAS_MAGIC:
                try:
                    detected_type = magic.from_file(str(file_path))
                except Exception as e:
                    logger.debug(f"Magic detection failed for {file_path}: {e}")
            
            return mime_type, detected_type
            
        except Exception as e:
            logger.debug(f"File type detection failed for {file_path}: {e}")
            return None, None
    
    def extract_image_metadata(self, file_path: Path) -> Optional[Dict]:
        """
        Extract metadata from image files.
        
        Args:
            file_path: Path to image file
            
        Returns:
            Dictionary of image metadata or None
        """
        try:
            with Image.open(file_path) as img:
                metadata = {
                    'width': img.width,
                    'height': img.height,
                    'mode': img.mode,
                    'format': img.format,
                    'has_transparency': img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
                
                # Extract EXIF data if available
                if hasattr(img, '_getexif') and img._getexif():
                    exif_data = {}
                    for tag_id, value in img._getexif().items():
                        tag = TAGS.get(tag_id, tag_id)
                        # Convert complex types to strings
                        if isinstance(value, (bytes, tuple)):
                            value = str(value)
                        exif_data[tag] = value
                    metadata['exif'] = exif_data
                
                return metadata
                
        except Exception as e:
            logger.debug(f"Cannot extract image metadata from {file_path}: {e}")
            return None
    
    def extract_video_metadata(self, file_path: Path) -> Optional[Dict]:
        """
        Extract basic video metadata (placeholder - would use ffprobe in production).
        
        Args:
            file_path: Path to video file
            
        Returns:
            Dictionary of video metadata or None
        """
        try:
            # This is a placeholder - in production, you'd use ffprobe or similar
            stat = file_path.stat()
            metadata = {
                'size_bytes': stat.st_size,
                'duration_estimate': None,  # Would extract with ffprobe
                'format': file_path.suffix.lower(),
                'estimated_frame_count': None  # Would calculate from duration and fps
            }
            
            return metadata
            
        except Exception as e:
            logger.debug(f"Cannot extract video metadata from {file_path}: {e}")
            return None
    
    def create_file_metadata(self, file_path: Path) -> Optional[FileMetadata]:
        """
        Create comprehensive metadata for a file.
        
        Args:
            file_path: Path to file
            
        Returns:
            FileMetadata object or None on error
        """
        try:
            stat = file_path.stat()
            
            # Basic file information
            metadata = FileMetadata(
                path=str(file_path.absolute()),
                filename=file_path.name,
                size=stat.st_size,
                created_time=datetime.fromtimestamp(stat.st_ctime),
                modified_time=datetime.fromtimestamp(stat.st_mtime),
                accessed_time=datetime.fromtimestamp(stat.st_atime),
                extension=file_path.suffix.lower()
            )
            
            # File type detection
            metadata.mime_type, metadata.detected_type = self.detect_file_type(file_path)
            
            # Compute hashes for deduplication
            if self.config.storage.deduplication.enabled:
                if self.config.storage.deduplication.method == "content_hash":
                    metadata.content_hash = self.compute_file_hash(
                        file_path, 
                        self.config.storage.deduplication.hash_algorithm
                    )
                elif self.config.storage.deduplication.method == "fuzzy_hash":
                    metadata.fast_hash = self.compute_fast_hash(file_path)
            
            # Extract format-specific metadata
            if metadata.extension in self.image_extensions:
                metadata.image_metadata = self.extract_image_metadata(file_path)
                metadata.processing_priority = 3  # Medium priority for images
            elif metadata.extension in self.video_extensions:
                metadata.video_metadata = self.extract_video_metadata(file_path)
                metadata.processing_priority = 4  # High priority for videos (more complex)
            elif metadata.extension in self.document_extensions:
                metadata.processing_priority = 5  # Highest priority for documents
            
            # Check for duplicates
            if metadata.content_hash and metadata.content_hash in self.seen_hashes:
                metadata.is_duplicate = True
                metadata.duplicate_of = self.seen_hashes[metadata.content_hash]
                self.duplicates_found += 1
                logger.debug(f"Duplicate found: {file_path} -> {metadata.duplicate_of}")
            elif metadata.content_hash:
                self.seen_hashes[metadata.content_hash] = str(file_path)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error creating metadata for {file_path}: {e}")
            return None
    
    def scan_directory(self, base_path: Union[str, Path]) -> Generator[FileMetadata, None, None]:
        """
        Recursively scan directory for files with progress tracking.
        
        Args:
            base_path: Directory to scan
            
        Yields:
            FileMetadata objects for discovered files
        """
        base_path = Path(base_path)
        
        if not base_path.exists():
            logger.error(f"Directory does not exist: {base_path}")
            return
        
        logger.info(f"Starting directory scan: {base_path}")
        
        # First pass: count total files for progress tracking
        logger.info("Counting files...")
        total_files = 0
        
        for file_path in base_path.rglob("*"):
            if file_path.is_file() and self.should_include_file(file_path):
                total_files += 1
        
        logger.info(f"Found {total_files:,} files to process")
        
        # Second pass: process files with progress bar
        processed = 0
        skipped = 0
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("•"),
            TextColumn("{task.completed:,}/{task.total:,} files"),
            TimeElapsedColumn(),
            refresh_per_second=10
        ) as progress:
            
            task = progress.add_task("Scanning files...", total=total_files)
            
            for file_path in base_path.rglob("*"):
                if not file_path.is_file():
                    continue
                    
                if not self.should_include_file(file_path):
                    skipped += 1
                    continue
                
                # Create metadata
                metadata = self.create_file_metadata(file_path)
                if metadata:
                    self.total_files_found += 1
                    self.total_size_bytes += metadata.size
                    
                    yield metadata
                    processed += 1
                else:
                    skipped += 1
                
                progress.update(task, advance=1)
                
                # Memory management
                if processed % self.config.processing.garbage_collect_interval == 0:
                    import gc
                    gc.collect()
        
        logger.info(f"Scan complete: {processed:,} files processed, {skipped:,} skipped")
        logger.info(f"Total size: {self.total_size_bytes / (1024**3):.2f} GB")
        logger.info(f"Duplicates found: {self.duplicates_found:,}")
    
    def scan_parallel(self, base_path: Union[str, Path], max_workers: Optional[int] = None) -> List[FileMetadata]:
        """
        Parallel file scanning for improved performance on large datasets.
        
        Args:
            base_path: Directory to scan
            max_workers: Number of worker threads
            
        Returns:
            List of FileMetadata objects
        """
        base_path = Path(base_path)
        max_workers = max_workers or self.config.processing.max_workers or os.cpu_count()
        
        # Collect all file paths first
        logger.info("Collecting file paths...")
        file_paths = []
        
        for file_path in base_path.rglob("*"):
            if file_path.is_file() and self.should_include_file(file_path):
                file_paths.append(file_path)
        
        logger.info(f"Processing {len(file_paths):,} files with {max_workers} workers")
        
        # Process files in parallel
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_path = {
                executor.submit(self.create_file_metadata, path): path 
                for path in file_paths
            }
            
            # Collect results with progress bar
            with tqdm(total=len(file_paths), desc="Processing files") as pbar:
                for future in as_completed(future_to_path):
                    try:
                        metadata = future.result()
                        if metadata:
                            results.append(metadata)
                            self.total_files_found += 1
                            self.total_size_bytes += metadata.size
                    except Exception as e:
                        path = future_to_path[future]
                        logger.error(f"Error processing {path}: {e}")
                    
                    pbar.update(1)
        
        logger.info(f"Parallel scan complete: {len(results):,} files processed")
        return results
    
    def get_scan_statistics(self) -> Dict:
        """
        Get statistics about the scanning process.
        
        Returns:
            Dictionary of scan statistics
        """
        return {
            'total_files_found': self.total_files_found,
            'total_size_bytes': self.total_size_bytes,
            'total_size_gb': self.total_size_bytes / (1024**3),
            'duplicates_found': self.duplicates_found,
            'unique_files': self.total_files_found - self.duplicates_found,
            'deduplication_ratio': self.duplicates_found / max(self.total_files_found, 1),
            'memory_usage_mb': psutil.Process().memory_info().rss / (1024**2)
        }


def discover_files(config: UniversalIngestorConfig, 
                  base_path: Optional[str] = None,
                  parallel: bool = True) -> List[FileMetadata]:
    """
    Main function to discover and catalog files.
    
    Args:
        config: Configuration object
        base_path: Directory to scan (defaults to config.input.base_path)
        parallel: Whether to use parallel processing
        
    Returns:
        List of FileMetadata objects
    """
    base_path = base_path or config.input.base_path
    scanner = FileScanner(config)
    
    start_time = time.time()
    
    if parallel and config.processing.max_workers and config.processing.max_workers > 1:
        results = scanner.scan_parallel(base_path)
    else:
        results = list(scanner.scan_directory(base_path))
    
    elapsed_time = time.time() - start_time
    stats = scanner.get_scan_statistics()
    
    logger.info(f"File discovery completed in {elapsed_time:.2f} seconds")
    logger.info(f"Statistics: {stats}")
    
    return results


def save_file_catalog(metadata_list: List[FileMetadata], 
                     output_path: Union[str, Path],
                     format: str = "json") -> None:
    """
    Save file catalog to disk.
    
    Args:
        metadata_list: List of FileMetadata objects
        output_path: Output file path
        format: Output format (json, csv, parquet)
    """
    import json
    
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if format.lower() == "json":
        # Convert to JSON-serializable format
        data = []
        for metadata in metadata_list:
            item = asdict(metadata)
            # Convert datetime objects to ISO strings
            for key, value in item.items():
                if isinstance(value, datetime):
                    item[key] = value.isoformat()
            data.append(item)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
    elif format.lower() == "csv":
        import pandas as pd
        
        # Convert to DataFrame
        data = []
        for metadata in metadata_list:
            item = asdict(metadata)
            # Flatten nested dictionaries
            if item.get('image_metadata'):
                for k, v in item['image_metadata'].items():
                    item[f'image_{k}'] = v
                del item['image_metadata']
            
            if item.get('video_metadata'):
                for k, v in item['video_metadata'].items():
                    item[f'video_{k}'] = v
                del item['video_metadata']
                
            data.append(item)
        
        df = pd.DataFrame(data)
        df.to_csv(output_path, index=False)
        
    else:
        raise ValueError(f"Unsupported format: {format}")
    
    logger.info(f"Saved file catalog ({len(metadata_list):,} files) to {output_path}")


if __name__ == "__main__":
    # Test the file scanner
    from ingestor.config import load_config
    
    config = load_config()
    
    # Test with a small directory
    test_path = Path("./test_input")
    if test_path.exists():
        print("🔍 Testing file discovery...")
        results = discover_files(config, str(test_path))
        
        print(f"✅ Found {len(results)} files")
        for metadata in results[:5]:  # Show first 5
            print(f"  📄 {metadata.filename} ({metadata.size:,} bytes)")
            
        # Save catalog
        save_file_catalog(results, "./test_catalog.json")
        print("💾 Saved test catalog")
    else:
        print("❌ Test directory not found, create ./test_input with some files to test")