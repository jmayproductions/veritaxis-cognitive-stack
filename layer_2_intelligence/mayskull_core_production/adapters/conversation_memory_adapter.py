"""
Conversation Memory Adapter
============================

Adapter for conversation memory and state persistence capabilities.

This adapter wraps llm_logic.conversation_memory module and provides:
- Conversation thread management
- Message history tracking
- State persistence across sessions
- Memory strategies (buffer, sliding window, token limit, summary)
- Multi-user conversation tracking

Usage:
    adapter = ConversationMemoryAdapter()
    
    # Create conversation thread
    thread = adapter.create_thread("thread_123", "user_alice")
    
    # Add messages
    adapter.add_message("thread_123", "user", "Hello!")
    adapter.add_message("thread_123", "assistant", "Hi! How can I help?")
    
    # Get conversation history
    messages = adapter.get_messages("thread_123")
    
    # Update thread state
    adapter.update_state("thread_123", {"user_context": "support_ticket"})
    
    # Save and load threads
    adapter.save_thread("thread_123")
    adapter.load_thread("thread_123")
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any, TYPE_CHECKING
import sys
from pathlib import Path

# Add llm_logic to path
llm_logic_path = Path(__file__).parent.parent.parent / "llm_logic"
if str(llm_logic_path) not in sys.path:
    sys.path.insert(0, str(llm_logic_path))

try:
    from conversation_memory import (
        ConversationMemoryModule,
        ConversationMemory,
        Message,
        MessageRole,
        ConversationThread,
        MemoryStrategy,
        MessageHistory,
        MessageBuffer,
        SlidingWindowBuffer,
        TokenLimitBuffer,
        StatePersistence,
        PersistenceBackend,
        MemoryBackend,
        FileBackend,
        BufferMemory,
        SummaryMemory
    )
    CONVERSATION_MEMORY_AVAILABLE = True
except ImportError:
    CONVERSATION_MEMORY_AVAILABLE = False
    # Create stub types for type checking
    if TYPE_CHECKING:
        ConversationThread = Any
        Message = Any
        MessageRole = Any
        BufferMemory = Any
        SummaryMemory = Any


class ConversationMemoryAdapter:
    """
    Adapter for conversation memory and state persistence.
    
    Provides unified interface to:
    - Conversation threads with message history
    - Multiple memory strategies (buffer, sliding window, token limit, summary)
    - State persistence (in-memory, file-based)
    - Multi-user conversation tracking
    - Message filtering and search
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize conversation memory adapter"""
        if not CONVERSATION_MEMORY_AVAILABLE:
            raise ImportError(
                "llm_logic.conversation_memory module not available. "
                "Please ensure llm_logic is installed and accessible."
            )
        
        # Core module
        self.module = ConversationMemoryModule(config)
        
        # Persistence backend
        backend_type = config.get('backend', 'memory') if config else 'memory'
        if backend_type == 'file':
            storage_dir = config.get('storage_dir', './conversation_storage') if config else './conversation_storage'
            self.persistence = StatePersistence(FileBackend(storage_dir))
        else:
            self.persistence = StatePersistence(MemoryBackend())
        
        # Statistics
        self.stats = {
            'threads_created': 0,
            'messages_added': 0,
            'threads_saved': 0,
            'threads_loaded': 0,
            'state_updates': 0
        }
    
    # ============================================================================
    # Thread Management
    # ============================================================================
    
    def create_thread(
        self,
        thread_id: str,
        user_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> 'ConversationThread':
        """
        Create new conversation thread.
        
        Args:
            thread_id: Unique thread identifier
            user_id: User identifier
            metadata: Optional thread metadata
            
        Returns:
            ConversationThread instance
        """
        thread = self.module.create_thread(thread_id, user_id, metadata)
        self.stats['threads_created'] += 1
        return thread
    
    def get_thread(self, thread_id: str) -> Optional['ConversationThread']:
        """
        Get conversation thread.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            ConversationThread instance or None
        """
        return self.module.get_thread(thread_id)
    
    def list_user_threads(self, user_id: str) -> List[str]:
        """
        List all thread IDs for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of thread IDs
        """
        return self.module.user_threads.get(user_id, [])
    
    def delete_thread(self, thread_id: str) -> bool:
        """
        Delete conversation thread.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            True if deleted, False if not found
        """
        if thread_id in self.module.threads:
            thread = self.module.threads[thread_id]
            user_id = thread.user_id
            
            # Remove from module
            del self.module.threads[thread_id]
            
            # Remove from user tracking
            if user_id in self.module.user_threads:
                self.module.user_threads[user_id] = [
                    tid for tid in self.module.user_threads[user_id]
                    if tid != thread_id
                ]
            
            # Delete from persistence
            self.persistence.backend.delete_thread(thread_id)
            
            return True
        
        return False
    
    # ============================================================================
    # Message Management
    # ============================================================================
    
    def add_message(
        self,
        thread_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        token_count: Optional[int] = None
    ) -> Optional['Message']:
        """
        Add message to conversation thread.
        
        Args:
            thread_id: Thread identifier
            role: Message role (system, user, assistant, function, tool)
            content: Message content
            metadata: Optional message metadata
            token_count: Optional token count for the message
            
        Returns:
            Message instance or None if thread not found
        """
        role_enum = MessageRole[role.upper()]
        message = self.module.add_message(thread_id, role_enum, content, metadata)
        
        if message and token_count is not None:
            message.token_count = token_count
        
        if message:
            self.stats['messages_added'] += 1
        
        return message
    
    def get_messages(
        self,
        thread_id: str,
        limit: Optional[int] = None,
        role_filter: Optional[str] = None
    ) -> List['Message']:
        """
        Get messages from conversation thread.
        
        Args:
            thread_id: Thread identifier
            limit: Maximum number of messages to return (most recent)
            role_filter: Filter by role (system, user, assistant, etc.)
            
        Returns:
            List of Message instances
        """
        thread = self.module.get_thread(thread_id)
        
        if not thread:
            return []
        
        messages = thread.messages
        
        # Apply role filter
        if role_filter:
            role_enum = MessageRole[role_filter.upper()]
            messages = [m for m in messages if m.role == role_enum]
        
        # Apply limit
        if limit:
            messages = messages[-limit:]
        
        return messages
    
    def get_message_count(self, thread_id: str) -> int:
        """
        Get total message count for thread.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            Message count
        """
        thread = self.module.get_thread(thread_id)
        return thread.get_message_count() if thread else 0
    
    def get_context(
        self,
        thread_id: str,
        max_messages: Optional[int] = None
    ) -> str:
        """
        Get conversation context as formatted string.
        
        Args:
            thread_id: Thread identifier
            max_messages: Maximum messages to include (most recent)
            
        Returns:
            Formatted conversation context
        """
        messages = self.get_messages(thread_id, limit=max_messages)
        
        context_parts = []
        for message in messages:
            role_prefix = message.role.value.upper()
            context_parts.append(f"{role_prefix}: {message.content}")
        
        return "\n".join(context_parts)
    
    def clear_messages(self, thread_id: str) -> bool:
        """
        Clear all messages from thread.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            True if cleared, False if thread not found
        """
        thread = self.module.get_thread(thread_id)
        
        if thread:
            thread.messages.clear()
            return True
        
        return False
    
    # ============================================================================
    # State Management
    # ============================================================================
    
    def get_state(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """
        Get thread state.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            State dictionary or None
        """
        return self.module.get_thread_state(thread_id)
    
    def update_state(
        self,
        thread_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """
        Update thread state.
        
        Args:
            thread_id: Thread identifier
            updates: State updates to apply
            
        Returns:
            True if updated, False if thread not found
        """
        result = self.module.update_thread_state(thread_id, updates)
        
        if result:
            self.stats['state_updates'] += 1
        
        return result
    
    def set_state_value(
        self,
        thread_id: str,
        key: str,
        value: Any
    ) -> bool:
        """
        Set individual state value.
        
        Args:
            thread_id: Thread identifier
            key: State key
            value: State value
            
        Returns:
            True if set, False if thread not found
        """
        return self.update_state(thread_id, {key: value})
    
    def get_state_value(
        self,
        thread_id: str,
        key: str,
        default: Any = None
    ) -> Any:
        """
        Get individual state value.
        
        Args:
            thread_id: Thread identifier
            key: State key
            default: Default value if key not found
            
        Returns:
            State value or default
        """
        state = self.get_state(thread_id)
        
        if state is None:
            return default
        
        return state.get(key, default)
    
    # ============================================================================
    # Persistence Operations
    # ============================================================================
    
    def save_thread(self, thread_id: str) -> bool:
        """
        Save thread to persistence backend.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            True if saved, False if thread not found
        """
        thread = self.module.get_thread(thread_id)
        
        if thread:
            result = self.persistence.save(thread)
            if result:
                self.stats['threads_saved'] += 1
            return result
        
        return False
    
    def load_thread(self, thread_id: str) -> Optional['ConversationThread']:
        """
        Load thread from persistence backend.
        
        Args:
            thread_id: Thread identifier
            
        Returns:
            ConversationThread instance or None
        """
        thread = self.persistence.load(thread_id)
        
        if thread:
            # Add to module
            self.module.threads[thread_id] = thread
            
            # Track user thread
            user_id = thread.user_id
            if user_id not in self.module.user_threads:
                self.module.user_threads[user_id] = []
            if thread_id not in self.module.user_threads[user_id]:
                self.module.user_threads[user_id].append(thread_id)
            
            self.stats['threads_loaded'] += 1
        
        return thread
    
    def list_saved_threads(self, user_id: Optional[str] = None) -> List[str]:
        """
        List saved thread IDs from persistence backend.
        
        Args:
            user_id: Optional user filter
            
        Returns:
            List of thread IDs
        """
        return self.persistence.list_all(user_id)
    
    # ============================================================================
    # Memory Strategy Operations
    # ============================================================================
    
    def create_buffer_memory(self, max_messages: int = 100) -> 'BufferMemory':
        """
        Create buffer memory strategy.
        
        Args:
            max_messages: Maximum messages to keep
            
        Returns:
            BufferMemory instance
        """
        return BufferMemory(max_messages=max_messages)
    
    def create_summary_memory(
        self,
        max_recent: int = 10,
        summary_threshold: int = 20
    ) -> 'SummaryMemory':
        """
        Create summary memory strategy.
        
        Args:
            max_recent: Number of recent messages to keep in full
            summary_threshold: Trigger summarization after this many messages
            
        Returns:
            SummaryMemory instance
        """
        return SummaryMemory(
            max_recent=max_recent,
            summary_threshold=summary_threshold
        )
    
    # ============================================================================
    # Utility Operations
    # ============================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get adapter statistics.
        
        Returns:
            Dictionary with statistics
        """
        # Combine adapter stats with module stats
        combined_stats = self.stats.copy()
        combined_stats.update({
            'module_threads': self.module.stats['total_threads'],
            'module_messages': self.module.stats['total_messages'],
            'active_threads': self.module.stats['active_threads']
        })
        
        return combined_stats
    
    def get_module_stats(self) -> Dict[str, Any]:
        """
        Get module-level statistics.
        
        Returns:
            Module statistics dictionary
        """
        return self.module.stats.copy()
