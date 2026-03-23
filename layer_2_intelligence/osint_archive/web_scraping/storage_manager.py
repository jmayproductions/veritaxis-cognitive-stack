"""
Storage Manager
===============

Data storage with MongoDB/PostgreSQL integration:
- Scraped data persistence
- Duplicate detection
- Data validation
- Incremental updates
- Change detection

Based on: Python Web Scraping 2E, Chapter 9
"""

from typing import Optional, List, Dict, Any, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime
import hashlib
import json
import logging
from abc import ABC, abstractmethod


logger = logging.getLogger(__name__)


class StorageBackend(Enum):
    """Storage backend types"""
    MONGODB = "mongodb"
    POSTGRESQL = "postgresql"
    JSON_FILE = "json_file"
    CSV_FILE = "csv_file"


class ValidationSeverity(Enum):
    """Data validation severity levels"""
    ERROR = "error"  # Invalid, reject
    WARNING = "warning"  # Questionable, accept with flag
    INFO = "info"  # Informational only


@dataclass
class ValidationResult:
    """Result of data validation"""
    
    is_valid: bool
    severity: ValidationSeverity
    messages: List[str] = field(default_factory=list)
    field_errors: Dict[str, List[str]] = field(default_factory=dict)
    
    def add_error(self, field: str, message: str):
        """Add field-specific error"""
        if field not in self.field_errors:
            self.field_errors[field] = []
        self.field_errors[field].append(message)
        self.messages.append(f"{field}: {message}")
        self.is_valid = False
        self.severity = ValidationSeverity.ERROR
    
    def add_warning(self, field: str, message: str):
        """Add field-specific warning"""
        if field not in self.field_errors:
            self.field_errors[field] = []
        self.field_errors[field].append(message)
        self.messages.append(f"{field}: {message}")
        if self.severity != ValidationSeverity.ERROR:
            self.severity = ValidationSeverity.WARNING


@dataclass
class ScrapedData:
    """Container for scraped data"""
    
    # Identity
    url: str
    content_hash: str
    
    # Content
    title: Optional[str] = None
    content: Optional[str] = None
    html: Optional[str] = None
    extracted_data: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    scraped_at: datetime = field(default_factory=datetime.now)
    status_code: int = 200
    content_type: Optional[str] = None
    encoding: Optional[str] = None
    
    # Crawl metadata
    depth: int = 0
    referer: Optional[str] = None
    
    # Custom metadata
    tags: List[str] = field(default_factory=list)
    category: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Change tracking
    version: int = 1
    previous_hash: Optional[str] = None
    changed_fields: List[str] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ScrapedData':
        """Create from dictionary"""
        # Handle datetime deserialization
        if 'scraped_at' in data and isinstance(data['scraped_at'], str):
            data['scraped_at'] = datetime.fromisoformat(data['scraped_at'])
        
        return cls(**data)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        
        # Convert datetime to ISO format
        if isinstance(data.get('scraped_at'), datetime):
            data['scraped_at'] = data['scraped_at'].isoformat()
        
        return data
    
    def compute_content_hash(self, content: Optional[str] = None) -> str:
        """Compute hash of content for change detection"""
        content_to_hash = content or self.content or self.html or ''
        return hashlib.sha256(content_to_hash.encode('utf-8')).hexdigest()


class DataValidator:
    """
    Validates scraped data before storage.
    
    Checks for required fields, data types, value constraints, etc.
    """
    
    def __init__(
        self,
        required_fields: Optional[List[str]] = None,
        min_content_length: int = 10,
        max_content_length: int = 10_000_000
    ):
        """
        Initialize validator.
        
        Args:
            required_fields: Fields that must be present
            min_content_length: Minimum content length
            max_content_length: Maximum content length
        """
        self.required_fields = required_fields or ['url', 'content_hash']
        self.min_content_length = min_content_length
        self.max_content_length = max_content_length
    
    def validate(self, data: ScrapedData) -> ValidationResult:
        """
        Validate scraped data.
        
        Args:
            data: Data to validate
        
        Returns:
            ValidationResult with errors/warnings
        """
        result = ValidationResult(
            is_valid=True,
            severity=ValidationSeverity.INFO
        )
        
        # Check required fields
        data_dict = data.to_dict()
        for field in self.required_fields:
            if field not in data_dict or data_dict[field] is None:
                result.add_error(field, "Required field is missing")
        
        # Validate URL
        if data.url:
            if not data.url.startswith(('http://', 'https://')):
                result.add_error('url', "URL must start with http:// or https://")
            
            if len(data.url) > 2048:
                result.add_warning('url', "URL is unusually long")
        
        # Validate content
        if data.content:
            content_length = len(data.content)
            
            if content_length < self.min_content_length:
                result.add_warning(
                    'content',
                    f"Content is very short ({content_length} chars)"
                )
            
            if content_length > self.max_content_length:
                result.add_error(
                    'content',
                    f"Content exceeds maximum length ({content_length} > {self.max_content_length})"
                )
        
        # Validate content hash
        if data.content_hash:
            if len(data.content_hash) != 64:  # SHA-256 hex length
                result.add_error('content_hash', "Invalid content hash format")
        else:
            result.add_error('content_hash', "Content hash is required")
        
        # Validate status code
        if data.status_code:
            if data.status_code < 100 or data.status_code >= 600:
                result.add_warning('status_code', f"Unusual status code: {data.status_code}")
        
        # Validate depth
        if data.depth < 0:
            result.add_error('depth', "Depth cannot be negative")
        
        if data.depth > 100:
            result.add_warning('depth', f"Unusually deep crawl depth: {data.depth}")
        
        return result


class StorageInterface(ABC):
    """Abstract interface for storage backends"""
    
    @abstractmethod
    def save(self, data: ScrapedData) -> bool:
        """Save scraped data"""
        pass
    
    @abstractmethod
    def get(self, url: str) -> Optional[ScrapedData]:
        """Retrieve data by URL"""
        pass
    
    @abstractmethod
    def exists(self, url: str) -> bool:
        """Check if URL exists in storage"""
        pass
    
    @abstractmethod
    def update(self, data: ScrapedData) -> bool:
        """Update existing data"""
        pass
    
    @abstractmethod
    def delete(self, url: str) -> bool:
        """Delete data by URL"""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        pass


class JSONFileStorage(StorageInterface):
    """
    Simple JSON file storage backend.
    
    Suitable for small-scale scraping or development.
    """
    
    def __init__(self, file_path: str = "scraped_data.json"):
        """
        Initialize JSON file storage.
        
        Args:
            file_path: Path to JSON file
        """
        self.file_path = file_path
        self.data: Dict[str, Dict[str, Any]] = {}
        self._load()
        
        logger.info(f"JSONFileStorage initialized: {file_path}")
    
    def _load(self):
        """Load data from file"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            logger.info(f"Loaded {len(self.data)} items from {self.file_path}")
        except FileNotFoundError:
            logger.info(f"Creating new storage file: {self.file_path}")
            self.data = {}
        except Exception as e:
            logger.error(f"Error loading storage: {e}")
            self.data = {}
    
    def _save_to_disk(self):
        """Save data to file"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving storage: {e}")
    
    def save(self, data: ScrapedData) -> bool:
        """Save scraped data"""
        try:
            self.data[data.url] = data.to_dict()
            self._save_to_disk()
            logger.debug(f"Saved: {data.url}")
            return True
        except Exception as e:
            logger.error(f"Error saving data: {e}")
            return False
    
    def get(self, url: str) -> Optional[ScrapedData]:
        """Retrieve data by URL"""
        if url in self.data:
            return ScrapedData.from_dict(self.data[url])
        return None
    
    def exists(self, url: str) -> bool:
        """Check if URL exists"""
        return url in self.data
    
    def update(self, data: ScrapedData) -> bool:
        """Update existing data"""
        return self.save(data)  # Same as save for JSON
    
    def delete(self, url: str) -> bool:
        """Delete data by URL"""
        if url in self.data:
            del self.data[url]
            self._save_to_disk()
            logger.debug(f"Deleted: {url}")
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        total_size = sum(
            len(json.dumps(item)) for item in self.data.values()
        )
        
        return {
            'backend': 'json_file',
            'file_path': self.file_path,
            'total_items': len(self.data),
            'estimated_size_bytes': total_size
        }


class MongoDBStorage(StorageInterface):
    """
    MongoDB storage backend.
    
    Suitable for production-scale scraping.
    Requires: pymongo
    """
    
    def __init__(
        self,
        connection_string: str = "mongodb://localhost:27017/",
        database: str = "veritaxis_osint",
        collection: str = "scraped_data"
    ):
        """
        Initialize MongoDB storage.
        
        Args:
            connection_string: MongoDB connection string
            database: Database name
            collection: Collection name
        """
        try:
            from pymongo import MongoClient
            
            self.client = MongoClient(connection_string)
            self.db = self.client[database]
            self.collection = self.db[collection]
            
            # Create indexes
            self.collection.create_index("url", unique=True)
            self.collection.create_index("content_hash")
            self.collection.create_index("scraped_at")
            self.collection.create_index("tags")
            
            logger.info(f"MongoDBStorage initialized: {database}.{collection}")
        
        except ImportError:
            logger.error("pymongo not installed. Install with: pip install pymongo")
            raise
        except Exception as e:
            logger.error(f"Error connecting to MongoDB: {e}")
            raise
    
    def save(self, data: ScrapedData) -> bool:
        """Save scraped data"""
        try:
            doc = data.to_dict()
            doc['_id'] = data.url  # Use URL as document ID
            
            self.collection.insert_one(doc)
            logger.debug(f"Saved to MongoDB: {data.url}")
            return True
        
        except Exception as e:
            # Try update if already exists
            try:
                return self.update(data)
            except Exception as update_error:
                logger.error(f"Error saving to MongoDB: {e}, update also failed: {update_error}")
                return False
    
    def get(self, url: str) -> Optional[ScrapedData]:
        """Retrieve data by URL"""
        try:
            doc = self.collection.find_one({"_id": url})
            if doc:
                doc['url'] = doc['_id']  # Restore url field
                return ScrapedData.from_dict(doc)
            return None
        except Exception as e:
            logger.error(f"Error retrieving from MongoDB: {e}")
            return None
    
    def exists(self, url: str) -> bool:
        """Check if URL exists"""
        try:
            return self.collection.count_documents({"_id": url}) > 0
        except Exception as e:
            logger.error(f"Error checking existence in MongoDB: {e}")
            return False
    
    def update(self, data: ScrapedData) -> bool:
        """Update existing data"""
        try:
            doc = data.to_dict()
            doc['_id'] = data.url
            
            self.collection.replace_one(
                {"_id": data.url},
                doc,
                upsert=True
            )
            logger.debug(f"Updated in MongoDB: {data.url}")
            return True
        
        except Exception as e:
            logger.error(f"Error updating in MongoDB: {e}")
            return False
    
    def delete(self, url: str) -> bool:
        """Delete data by URL"""
        try:
            result = self.collection.delete_one({"_id": url})
            logger.debug(f"Deleted from MongoDB: {url}")
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting from MongoDB: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        try:
            stats = self.db.command("collStats", self.collection.name)
            
            return {
                'backend': 'mongodb',
                'database': self.db.name,
                'collection': self.collection.name,
                'total_items': stats.get('count', 0),
                'total_size_bytes': stats.get('size', 0),
                'avg_size_bytes': stats.get('avgObjSize', 0),
                'indexes': stats.get('nindexes', 0)
            }
        except Exception as e:
            logger.error(f"Error getting MongoDB stats: {e}")
            return {'backend': 'mongodb', 'error': str(e)}


class StorageManager:
    """
    High-level storage manager with validation and change detection.
    
    Example:
        # JSON file storage
        manager = StorageManager(
            backend=StorageBackend.JSON_FILE,
            validate=True
        )
        
        # Save data
        data = ScrapedData(
            url="https://example.com",
            title="Example",
            content="Page content...",
            content_hash=compute_hash("Page content...")
        )
        
        success = manager.save(data)
        
        # Check for changes
        if manager.has_changed(data.url, new_content_hash):
            print("Content has changed!")
    """
    
    def __init__(
        self,
        backend: StorageBackend = StorageBackend.JSON_FILE,
        backend_config: Optional[Dict[str, Any]] = None,
        validate: bool = True,
        detect_duplicates: bool = True,
        track_changes: bool = True
    ):
        """
        Initialize storage manager.
        
        Args:
            backend: Storage backend type
            backend_config: Backend-specific configuration
            validate: Enable data validation
            detect_duplicates: Enable duplicate detection
            track_changes: Enable change tracking
        """
        self.backend_type = backend
        self.validate = validate
        self.detect_duplicates = detect_duplicates
        self.track_changes = track_changes
        
        # Initialize backend
        backend_config = backend_config or {}
        
        if backend == StorageBackend.JSON_FILE:
            self.backend = JSONFileStorage(**backend_config)
        elif backend == StorageBackend.MONGODB:
            self.backend = MongoDBStorage(**backend_config)
        else:
            raise ValueError(f"Unsupported backend: {backend}")
        
        # Initialize validator
        self.validator = DataValidator() if validate else None
        
        # Statistics
        self.stats = {
            'items_saved': 0,
            'items_updated': 0,
            'items_skipped': 0,
            'validation_errors': 0,
            'duplicates_detected': 0,
            'changes_detected': 0
        }
        
        logger.info(
            f"StorageManager initialized: backend={backend.value}, "
            f"validate={validate}, detect_changes={track_changes}"
        )
    
    def save(
        self,
        data: ScrapedData,
        skip_if_exists: bool = False,
        update_if_changed: bool = True
    ) -> bool:
        """
        Save scraped data with validation and deduplication.
        
        Args:
            data: Data to save
            skip_if_exists: Skip if URL already exists
            update_if_changed: Update if content has changed
        
        Returns:
            True if saved successfully
        """
        # Validate data
        if self.validate and self.validator:
            validation = self.validator.validate(data)
            
            if not validation.is_valid:
                logger.warning(
                    f"Validation failed for {data.url}: {validation.messages}"
                )
                self.stats['validation_errors'] += 1
                return False
            
            if validation.severity == ValidationSeverity.WARNING:
                logger.warning(f"Validation warnings for {data.url}: {validation.messages}")
        
        # Check for duplicates
        if self.detect_duplicates:
            exists = self.backend.exists(data.url)
            
            if exists:
                self.stats['duplicates_detected'] += 1
                
                if skip_if_exists:
                    logger.debug(f"Skipping duplicate: {data.url}")
                    self.stats['items_skipped'] += 1
                    return False
                
                # Check for changes
                if self.track_changes and update_if_changed:
                    existing = self.backend.get(data.url)
                    
                    if existing and existing.content_hash != data.content_hash:
                        # Content has changed
                        logger.info(f"Content changed for {data.url}")
                        data.previous_hash = existing.content_hash
                        data.version = existing.version + 1
                        self.stats['changes_detected'] += 1
                        
                        # Update
                        success = self.backend.update(data)
                        if success:
                            self.stats['items_updated'] += 1
                        return success
                    else:
                        # No change
                        logger.debug(f"No change detected for {data.url}")
                        self.stats['items_skipped'] += 1
                        return False
        
        # Save new item
        success = self.backend.save(data)
        if success:
            self.stats['items_saved'] += 1
        
        return success
    
    def get(self, url: str) -> Optional[ScrapedData]:
        """Retrieve data by URL"""
        return self.backend.get(url)
    
    def exists(self, url: str) -> bool:
        """Check if URL exists"""
        return self.backend.exists(url)
    
    def has_changed(self, url: str, new_content_hash: str) -> bool:
        """
        Check if content has changed.
        
        Args:
            url: URL to check
            new_content_hash: Hash of new content
        
        Returns:
            True if content has changed
        """
        existing = self.backend.get(url)
        if not existing:
            return True  # New content
        
        return existing.content_hash != new_content_hash
    
    def delete(self, url: str) -> bool:
        """Delete data by URL"""
        return self.backend.delete(url)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        stats = dict(self.stats)
        stats['backend_stats'] = self.backend.get_stats()
        return stats


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Example: JSON file storage
    print("=== JSON File Storage Example ===")
    manager = StorageManager(
        backend=StorageBackend.JSON_FILE,
        backend_config={'file_path': 'example_scraped_data.json'},
        validate=True,
        track_changes=True
    )
    
    # Save some data
    data1 = ScrapedData(
        url="https://example.com/page1",
        title="Example Page 1",
        content="This is the content of page 1",
        content_hash=hashlib.sha256(b"This is the content of page 1").hexdigest(),
        tags=["example", "test"]
    )
    
    print(f"\nSaving: {data1.url}")
    success = manager.save(data1)
    print(f"  Success: {success}")
    
    # Try to save duplicate
    print(f"\nSaving duplicate: {data1.url}")
    success = manager.save(data1, skip_if_exists=True)
    print(f"  Success: {success} (should be False)")
    
    # Save with changed content
    data1_modified = ScrapedData(
        url="https://example.com/page1",
        title="Example Page 1 (Updated)",
        content="This is the UPDATED content of page 1",
        content_hash=hashlib.sha256(b"This is the UPDATED content of page 1").hexdigest(),
        tags=["example", "test", "updated"]
    )
    
    print(f"\nSaving updated version: {data1_modified.url}")
    success = manager.save(data1_modified, update_if_changed=True)
    print(f"  Success: {success}")
    
    # Retrieve data
    print(f"\nRetrieving: {data1.url}")
    retrieved = manager.get(data1.url)
    if retrieved:
        print(f"  Title: {retrieved.title}")
        print(f"  Version: {retrieved.version}")
        print(f"  Hash: {retrieved.content_hash[:16]}...")
    
    # Print statistics
    print("\n=== Storage Statistics ===")
    stats = manager.get_stats()
    for key, value in stats.items():
        if key != 'backend_stats':
            print(f"{key}: {value}")
    
    print("\nBackend Stats:")
    for key, value in stats['backend_stats'].items():
        print(f"  {key}: {value}")
