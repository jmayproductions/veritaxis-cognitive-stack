#!/usr/bin/env python3
"""
MemoryCore - System Memory
==========================

Platform-level persistent knowledge and configuration.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
import json
from pathlib import Path

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    MemoryPriority,
    StorageBackend,
)


class SystemMemory:
    """
    System-level memory implementation.
    
    Features:
    - Platform configuration
    - Global knowledge base
    - System state persistence
    - Administrative settings
    - Cross-session data
    - Backup/restore
    """
    
    def __init__(self, storage_path: str = "system_memory.json"):
        """
        Initialize system memory.
        
        Args:
            storage_path: Path for persistent storage
        """
        self.storage_path = Path(storage_path)
        
        # System storage
        self._system_memory: Dict[str, MemoryEntry] = {}
        
        # Categories
        self._categories: Dict[str, List[str]] = {}
        
        # Load from disk
        self._load()
    
    async def store(
        self,
        key: str,
        content: Any,
        category: str = "general",
        priority: MemoryPriority = MemoryPriority.HIGH,
        persistent: bool = True,
        **kwargs
    ) -> MemoryEntry:
        """
        Store system-level entry.
        
        Args:
            key: Memory key
            content: Content to store
            category: Memory category
            priority: Memory priority
            persistent: Whether to persist to disk
            
        Returns:
            Created memory entry
        """
        metadata = MemoryMetadata(
            memory_type=MemoryType.SYSTEM,
            scope=MemoryScope.SYSTEM,
            priority=priority,
            storage_backend=StorageBackend.SQLITE if persistent else StorageBackend.MEMORY,
            categories=[category],
        )
        
        entry = MemoryEntry(
            metadata=metadata,
            content=content,
            **kwargs
        )
        
        self._system_memory[key] = entry
        
        # Update category index
        if category not in self._categories:
            self._categories[category] = []
        if key not in self._categories[category]:
            self._categories[category].append(key)
        
        # Persist if needed
        if persistent:
            self._save()
        
        return entry
    
    async def retrieve(self, key: str) -> Optional[MemoryEntry]:
        """
        Retrieve system entry.
        
        Args:
            key: Memory key
            
        Returns:
            Memory entry if found
        """
        entry = self._system_memory.get(key)
        
        if entry:
            entry.metadata.accessed_at = datetime.utcnow()
            entry.metadata.access_count += 1
        
        return entry
    
    async def get_category(self, category: str) -> Dict[str, MemoryEntry]:
        """
        Get all entries in category.
        
        Args:
            category: Category name
            
        Returns:
            Dictionary of entries
        """
        if category not in self._categories:
            return {}
        
        return {
            key: self._system_memory[key]
            for key in self._categories[category]
            if key in self._system_memory
        }
    
    async def list_categories(self) -> List[str]:
        """List all categories."""
        return list(self._categories.keys())
    
    async def delete(self, key: str, persistent: bool = True) -> bool:
        """
        Delete system entry.
        
        Args:
            key: Memory key
            persistent: Whether to persist deletion
            
        Returns:
            True if deleted
        """
        if key not in self._system_memory:
            return False
        
        entry = self._system_memory[key]
        
        # Remove from categories
        for category in entry.metadata.categories:
            if category in self._categories:
                if key in self._categories[category]:
                    self._categories[category].remove(key)
        
        # Delete
        del self._system_memory[key]
        
        # Persist
        if persistent:
            self._save()
        
        return True
    
    async def backup(self, backup_path: Optional[str] = None) -> str:
        """
        Create backup of system memory.
        
        Args:
            backup_path: Optional backup path
            
        Returns:
            Backup file path
        """
        if not backup_path:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            backup_path = str(self.storage_path.with_suffix(f".{timestamp}.backup"))
        
        backup_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "entries": self._serialize_entries(),
            "categories": self._categories,
        }
        
        with open(backup_path, 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        return backup_path
    
    async def restore(self, backup_path: str):
        """
        Restore from backup.
        
        Args:
            backup_path: Backup file path
        """
        with open(backup_path, 'r') as f:
            backup_data = json.load(f)
        
        # Clear current
        self._system_memory.clear()
        self._categories.clear()
        
        # Restore
        self._deserialize_entries(backup_data["entries"])
        self._categories = backup_data["categories"]
        
        # Persist
        self._save()
    
    def get_statistics(self) -> Dict:
        """Get system memory statistics."""
        total_size = sum(e.size_bytes for e in self._system_memory.values())
        
        return {
            "total_entries": len(self._system_memory),
            "total_size_bytes": total_size,
            "categories": len(self._categories),
            "storage_path": str(self.storage_path),
        }
    
    # Internal methods
    
    def _save(self):
        """Save to disk."""
        data = {
            "entries": self._serialize_entries(),
            "categories": self._categories,
        }
        
        with open(self.storage_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _load(self):
        """Load from disk."""
        if not self.storage_path.exists():
            return
        
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
            
            self._deserialize_entries(data.get("entries", {}))
            self._categories = data.get("categories", {})
        
        except Exception as e:
            # Log error but continue
            pass
    
    def _serialize_entries(self) -> Dict:
        """Serialize entries for storage."""
        serialized = {}
        
        for key, entry in self._system_memory.items():
            serialized[key] = {
                "metadata": {
                    "memory_id": entry.metadata.memory_id,
                    "created_at": entry.metadata.created_at.isoformat(),
                    "accessed_at": entry.metadata.accessed_at.isoformat(),
                    "access_count": entry.metadata.access_count,
                    "priority": entry.metadata.priority.value,
                    "categories": entry.metadata.categories,
                    "tags": entry.metadata.tags,
                },
                "content": entry.content,
                "content_type": entry.content_type,
                "summary": entry.summary,
                "keywords": entry.keywords,
            }
        
        return serialized
    
    def _deserialize_entries(self, serialized: Dict):
        """Deserialize entries from storage."""
        for key, data in serialized.items():
            metadata = MemoryMetadata(
                memory_id=data["metadata"]["memory_id"],
                memory_type=MemoryType.SYSTEM,
                scope=MemoryScope.SYSTEM,
                priority=MemoryPriority(data["metadata"]["priority"]),
                created_at=datetime.fromisoformat(data["metadata"]["created_at"]),
                accessed_at=datetime.fromisoformat(data["metadata"]["accessed_at"]),
                access_count=data["metadata"]["access_count"],
                categories=data["metadata"]["categories"],
                tags=data["metadata"]["tags"],
            )
            
            entry = MemoryEntry(
                metadata=metadata,
                content=data["content"],
                content_type=data.get("content_type", "text"),
                summary=data.get("summary"),
                keywords=data.get("keywords", []),
            )
            
            self._system_memory[key] = entry
