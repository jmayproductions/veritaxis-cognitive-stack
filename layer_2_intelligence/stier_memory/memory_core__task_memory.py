#!/usr/bin/env python3
"""
MemoryCore - Task Memory
========================

Per-task isolated memory for execution context.
"""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import uuid

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    MemoryPriority,
)


class TaskMemory:
    """
    Task-scoped memory implementation.
    
    Features:
    - Per-task isolation
    - Execution context storage
    - Task lifecycle tracking
    - Automatic cleanup on completion
    - Parent-child task relationships
    """
    
    def __init__(self, default_ttl_hours: int = 24):
        """
        Initialize task memory.
        
        Args:
            default_ttl_hours: Default TTL for completed tasks
        """
        self.default_ttl_hours = default_ttl_hours
        
        # Task storage
        self._task_memories: Dict[str, Dict[str, MemoryEntry]] = defaultdict(dict)
        
        # Task metadata
        self._task_info: Dict[str, Dict] = {}
        
        # Task relationships
        self._task_children: Dict[str, List[str]] = defaultdict(list)
        self._task_parent: Dict[str, str] = {}
    
    async def create_task(
        self,
        task_name: str,
        parent_task_id: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> str:
        """
        Create new task context.
        
        Args:
            task_name: Task name
            parent_task_id: Optional parent task
            metadata: Optional task metadata
            
        Returns:
            Task ID
        """
        task_id = str(uuid.uuid4())
        
        self._task_info[task_id] = {
            "task_id": task_id,
            "task_name": task_name,
            "created_at": datetime.utcnow(),
            "status": "active",
            "metadata": metadata or {},
            "parent_id": parent_task_id,
        }
        
        # Track parent-child relationship
        if parent_task_id:
            self._task_parent[task_id] = parent_task_id
            self._task_children[parent_task_id].append(task_id)
        
        return task_id
    
    async def store(
        self,
        task_id: str,
        key: str,
        content: any,
        priority: MemoryPriority = MemoryPriority.MEDIUM,
        **kwargs
    ) -> MemoryEntry:
        """
        Store entry in task memory.
        
        Args:
            task_id: Task identifier
            key: Memory key within task
            content: Content to store
            priority: Memory priority
            
        Returns:
            Created memory entry
        """
        if task_id not in self._task_info:
            raise ValueError(f"Task {task_id} does not exist")
        
        metadata = MemoryMetadata(
            memory_type=MemoryType.TASK,
            scope=MemoryScope.TASK,
            priority=priority,
            task_id=task_id,
        )
        
        entry = MemoryEntry(
            metadata=metadata,
            content=content,
            **kwargs
        )
        
        self._task_memories[task_id][key] = entry
        
        return entry
    
    async def retrieve(
        self,
        task_id: str,
        key: str,
    ) -> Optional[MemoryEntry]:
        """
        Retrieve entry from task memory.
        
        Args:
            task_id: Task identifier
            key: Memory key
            
        Returns:
            Memory entry if found
        """
        if task_id not in self._task_memories:
            return None
        
        entry = self._task_memories[task_id].get(key)
        
        if entry:
            entry.metadata.accessed_at = datetime.utcnow()
            entry.metadata.access_count += 1
        
        return entry
    
    async def get_all_task_memories(self, task_id: str) -> Dict[str, MemoryEntry]:
        """Get all memories for a task."""
        return dict(self._task_memories.get(task_id, {}))
    
    async def complete_task(
        self,
        task_id: str,
        result: Optional[any] = None,
    ):
        """
        Mark task as complete.
        
        Args:
            task_id: Task identifier
            result: Optional task result
        """
        if task_id not in self._task_info:
            return
        
        self._task_info[task_id]["status"] = "completed"
        self._task_info[task_id]["completed_at"] = datetime.utcnow()
        self._task_info[task_id]["result"] = result
        
        # Store result in memory
        if result is not None:
            await self.store(
                task_id,
                "__result__",
                result,
                priority=MemoryPriority.HIGH
            )
    
    async def fail_task(
        self,
        task_id: str,
        error: Optional[str] = None,
    ):
        """
        Mark task as failed.
        
        Args:
            task_id: Task identifier
            error: Optional error message
        """
        if task_id not in self._task_info:
            return
        
        self._task_info[task_id]["status"] = "failed"
        self._task_info[task_id]["failed_at"] = datetime.utcnow()
        self._task_info[task_id]["error"] = error
    
    async def clear_task(self, task_id: str) -> int:
        """
        Clear all memories for a task.
        
        Args:
            task_id: Task identifier
            
        Returns:
            Number of entries cleared
        """
        if task_id not in self._task_memories:
            return 0
        
        count = len(self._task_memories[task_id])
        del self._task_memories[task_id]
        
        # Clear info
        if task_id in self._task_info:
            del self._task_info[task_id]
        
        # Clear children
        if task_id in self._task_children:
            # Recursively clear children
            for child_id in list(self._task_children[task_id]):
                await self.clear_task(child_id)
            del self._task_children[task_id]
        
        # Remove from parent
        if task_id in self._task_parent:
            parent_id = self._task_parent[task_id]
            if parent_id in self._task_children:
                if task_id in self._task_children[parent_id]:
                    self._task_children[parent_id].remove(task_id)
            del self._task_parent[task_id]
        
        return count
    
    async def get_task_tree(self, task_id: str) -> Dict:
        """
        Get task and all its children.
        
        Args:
            task_id: Root task identifier
            
        Returns:
            Task tree
        """
        if task_id not in self._task_info:
            return {}
        
        info = dict(self._task_info[task_id])
        info["children"] = []
        
        for child_id in self._task_children.get(task_id, []):
            child_tree = await self.get_task_tree(child_id)
            if child_tree:
                info["children"].append(child_tree)
        
        return info
    
    def get_statistics(self) -> Dict:
        """Get task memory statistics."""
        total_entries = sum(len(memories) for memories in self._task_memories.values())
        
        status_counts = defaultdict(int)
        for info in self._task_info.values():
            status_counts[info["status"]] += 1
        
        return {
            "total_tasks": len(self._task_info),
            "total_entries": total_entries,
            "active_tasks": status_counts.get("active", 0),
            "completed_tasks": status_counts.get("completed", 0),
            "failed_tasks": status_counts.get("failed", 0),
        }
