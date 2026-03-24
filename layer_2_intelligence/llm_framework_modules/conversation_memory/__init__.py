"""
Conversation Memory & State Persistence Module

Manage conversation history and persistent state:
- Conversation memory with message history
- State persistence across sessions
- Thread-based conversation management
- Memory strategies (buffer, summary, vector)
- Multi-user conversation tracking
"""

from .core import (
    ConversationMemoryModule,
    ConversationMemory,
    Message,
    MessageRole,
    ConversationThread,
    MemoryStrategy
)
from .message_history import (
    MessageHistory,
    MessageBuffer,
    SlidingWindowBuffer,
    TokenLimitBuffer
)
from .persistence import (
    StatePersistence,
    PersistenceBackend,
    MemoryBackend,
    FileBackend,
    DatabaseBackend
)
from .memory_strategies import (
    BufferMemory,
    SummaryMemory,
    VectorMemory,
    EntityMemory
)

__all__ = [
    'ConversationMemoryModule',
    'ConversationMemory',
    'Message',
    'MessageRole',
    'ConversationThread',
    'MemoryStrategy',
    'MessageHistory',
    'MessageBuffer',
    'SlidingWindowBuffer',
    'TokenLimitBuffer',
    'StatePersistence',
    'PersistenceBackend',
    'MemoryBackend',
    'FileBackend',
    'DatabaseBackend',
    'BufferMemory',
    'SummaryMemory',
    'VectorMemory',
    'EntityMemory'
]
