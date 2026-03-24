"""
State Persistence Backends

Storage backends for conversation state and history.
"""

from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from datetime import datetime
import json
import pickle
from pathlib import Path
from .core import ConversationThread, Message, MessageRole


class PersistenceBackend(ABC):
    """Abstract persistence backend"""
    
    @abstractmethod
    def save_thread(self, thread: ConversationThread) -> bool:
        """Save conversation thread"""
        pass
    
    @abstractmethod
    def load_thread(self, thread_id: str) -> Optional[ConversationThread]:
        """Load conversation thread"""
        pass
    
    @abstractmethod
    def delete_thread(self, thread_id: str) -> bool:
        """Delete conversation thread"""
        pass
    
    @abstractmethod
    def list_threads(self, user_id: Optional[str] = None) -> List[str]:
        """List thread IDs"""
        pass


class MemoryBackend(PersistenceBackend):
    """
    In-memory persistence backend.
    
    Features:
    - Fast access
    - No disk I/O
    - Volatile storage (lost on restart)
    """
    
    def __init__(self):
        self.storage: Dict[str, ConversationThread] = {}
    
    def save_thread(self, thread: ConversationThread) -> bool:
        """Save thread to memory"""
        self.storage[thread.thread_id] = thread
        return True
    
    def load_thread(self, thread_id: str) -> Optional[ConversationThread]:
        """Load thread from memory"""
        return self.storage.get(thread_id)
    
    def delete_thread(self, thread_id: str) -> bool:
        """Delete thread from memory"""
        if thread_id in self.storage:
            del self.storage[thread_id]
            return True
        return False
    
    def list_threads(self, user_id: Optional[str] = None) -> List[str]:
        """List thread IDs"""
        if user_id:
            return [
                tid for tid, thread in self.storage.items()
                if thread.user_id == user_id
            ]
        return list(self.storage.keys())
    
    def clear_all(self) -> None:
        """Clear all threads"""
        self.storage.clear()
    
    def get_thread_count(self) -> int:
        """Get total thread count"""
        return len(self.storage)


class FileBackend(PersistenceBackend):
    """
    File-based persistence backend.
    
    Features:
    - JSON or pickle serialization
    - Persistent storage
    - Directory-based organization
    """
    
    def __init__(
        self,
        storage_dir: str = "./conversation_storage",
        use_pickle: bool = False
    ):
        self.storage_dir = Path(storage_dir)
        self.use_pickle = use_pickle
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def save_thread(self, thread: ConversationThread) -> bool:
        """Save thread to file"""
        try:
            file_path = self._get_file_path(thread.thread_id)
            
            if self.use_pickle:
                with open(file_path, 'wb') as f:
                    pickle.dump(thread, f)
            else:
                # Serialize to JSON
                data = self._thread_to_dict(thread)
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)
            
            return True
        
        except Exception as e:
            print(f"Error saving thread: {e}")
            return False
    
    def load_thread(self, thread_id: str) -> Optional[ConversationThread]:
        """Load thread from file"""
        try:
            file_path = self._get_file_path(thread_id)
            
            if not file_path.exists():
                return None
            
            if self.use_pickle:
                with open(file_path, 'rb') as f:
                    return pickle.load(f)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return self._dict_to_thread(data)
        
        except Exception as e:
            print(f"Error loading thread: {e}")
            return None
    
    def delete_thread(self, thread_id: str) -> bool:
        """Delete thread file"""
        try:
            file_path = self._get_file_path(thread_id)
            
            if file_path.exists():
                file_path.unlink()
                return True
            
            return False
        
        except Exception as e:
            print(f"Error deleting thread: {e}")
            return False
    
    def list_threads(self, user_id: Optional[str] = None) -> List[str]:
        """List thread IDs"""
        thread_ids = []
        
        extension = '.pkl' if self.use_pickle else '.json'
        
        for file_path in self.storage_dir.glob(f"*{extension}"):
            thread_id = file_path.stem
            
            if user_id:
                # Load and check user_id
                thread = self.load_thread(thread_id)
                if thread and thread.user_id == user_id:
                    thread_ids.append(thread_id)
            else:
                thread_ids.append(thread_id)
        
        return thread_ids
    
    def _get_file_path(self, thread_id: str) -> Path:
        """Get file path for thread"""
        extension = '.pkl' if self.use_pickle else '.json'
        return self.storage_dir / f"{thread_id}{extension}"
    
    def _thread_to_dict(self, thread: ConversationThread) -> Dict[str, Any]:
        """Convert thread to dictionary"""
        return {
            'thread_id': thread.thread_id,
            'user_id': thread.user_id,
            'messages': [
                {
                    'role': m.role.value,
                    'content': m.content,
                    'timestamp': m.timestamp.isoformat(),
                    'metadata': m.metadata,
                    'token_count': m.token_count
                }
                for m in thread.messages
            ],
            'state': thread.state,
            'created_at': thread.created_at.isoformat(),
            'updated_at': thread.updated_at.isoformat(),
            'metadata': thread.metadata
        }
    
    def _dict_to_thread(self, data: Dict[str, Any]) -> ConversationThread:
        """Convert dictionary to thread"""
        messages = [
            Message(
                role=MessageRole(m['role']),
                content=m['content'],
                timestamp=datetime.fromisoformat(m['timestamp']),
                metadata=m.get('metadata', {}),
                token_count=m.get('token_count')
            )
            for m in data['messages']
        ]
        
        thread = ConversationThread(
            thread_id=data['thread_id'],
            user_id=data['user_id'],
            messages=messages,
            state=data['state'],
            created_at=datetime.fromisoformat(data['created_at']),
            updated_at=datetime.fromisoformat(data['updated_at']),
            metadata=data.get('metadata', {})
        )
        
        return thread


class DatabaseBackend(PersistenceBackend):
    """
    Database persistence backend.
    
    Features:
    - Scalable storage
    - Query capabilities
    - Transaction support
    - Mock implementation (extend for real DB)
    """
    
    def __init__(self, connection_string: str = "mock://localhost"):
        self.connection_string = connection_string
        self.mock_storage: Dict[str, ConversationThread] = {}
        
    def save_thread(self, thread: ConversationThread) -> bool:
        """Save thread to database"""
        try:
            # Mock: In production, use actual DB operations
            self.mock_storage[thread.thread_id] = thread
            return True
        
        except Exception as e:
            print(f"Database error: {e}")
            return False
    
    def load_thread(self, thread_id: str) -> Optional[ConversationThread]:
        """Load thread from database"""
        return self.mock_storage.get(thread_id)
    
    def delete_thread(self, thread_id: str) -> bool:
        """Delete thread from database"""
        if thread_id in self.mock_storage:
            del self.mock_storage[thread_id]
            return True
        return False
    
    def list_threads(self, user_id: Optional[str] = None) -> List[str]:
        """List thread IDs"""
        if user_id:
            return [
                tid for tid, thread in self.mock_storage.items()
                if thread.user_id == user_id
            ]
        return list(self.mock_storage.keys())
    
    def query_threads(
        self,
        user_id: Optional[str] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None,
        min_messages: Optional[int] = None
    ) -> List[ConversationThread]:
        """Query threads with filters"""
        results = []
        
        for thread in self.mock_storage.values():
            # Apply filters
            if user_id and thread.user_id != user_id:
                continue
            
            if created_after and thread.created_at < created_after:
                continue
            
            if created_before and thread.created_at > created_before:
                continue
            
            if min_messages and len(thread.messages) < min_messages:
                continue
            
            results.append(thread)
        
        return results


class StatePersistence:
    """
    State persistence manager with multiple backends.
    
    Features:
    - Pluggable backends
    - Auto-save on updates
    - Batch operations
    - Backup and restore
    """
    
    def __init__(
        self,
        backend: Optional[PersistenceBackend] = None,
        auto_save: bool = True
    ):
        self.backend = backend or MemoryBackend()
        self.auto_save = auto_save
        self.cache: Dict[str, ConversationThread] = {}
    
    def save(self, thread: ConversationThread) -> bool:
        """Save conversation thread"""
        success = self.backend.save_thread(thread)
        
        if success:
            self.cache[thread.thread_id] = thread
        
        return success
    
    def load(self, thread_id: str, use_cache: bool = True) -> Optional[ConversationThread]:
        """Load conversation thread"""
        # Check cache first
        if use_cache and thread_id in self.cache:
            return self.cache[thread_id]
        
        # Load from backend
        thread = self.backend.load_thread(thread_id)
        
        if thread and use_cache:
            self.cache[thread_id] = thread
        
        return thread
    
    def delete(self, thread_id: str) -> bool:
        """Delete conversation thread"""
        success = self.backend.delete_thread(thread_id)
        
        if success and thread_id in self.cache:
            del self.cache[thread_id]
        
        return success
    
    def list_all(self, user_id: Optional[str] = None) -> List[str]:
        """List all thread IDs"""
        return self.backend.list_threads(user_id)
    
    def save_batch(self, threads: List[ConversationThread]) -> Dict[str, bool]:
        """Save multiple threads"""
        results = {}
        
        for thread in threads:
            results[thread.thread_id] = self.save(thread)
        
        return results
    
    def load_batch(self, thread_ids: List[str]) -> Dict[str, Optional[ConversationThread]]:
        """Load multiple threads"""
        results = {}
        
        for thread_id in thread_ids:
            results[thread_id] = self.load(thread_id)
        
        return results
    
    def clear_cache(self) -> None:
        """Clear thread cache"""
        self.cache.clear()
    
    def get_cache_size(self) -> int:
        """Get cache size"""
        return len(self.cache)
    
    def create_backup(self, backup_path: str) -> bool:
        """Create backup of all threads"""
        try:
            all_thread_ids = self.backend.list_threads()
            threads = []
            
            for thread_id in all_thread_ids:
                thread = self.load(thread_id, use_cache=False)
                if thread:
                    threads.append(thread)
            
            # Save to backup file
            backup_file = Path(backup_path)
            with open(backup_file, 'wb') as f:
                pickle.dump(threads, f)
            
            return True
        
        except Exception as e:
            print(f"Backup error: {e}")
            return False
    
    def restore_backup(self, backup_path: str) -> bool:
        """Restore threads from backup"""
        try:
            backup_file = Path(backup_path)
            
            with open(backup_file, 'rb') as f:
                threads = pickle.load(f)
            
            # Save all threads
            results = self.save_batch(threads)
            
            return all(results.values())
        
        except Exception as e:
            print(f"Restore error: {e}")
            return False
