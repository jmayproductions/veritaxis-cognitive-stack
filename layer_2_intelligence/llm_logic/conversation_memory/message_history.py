"""
Message History Management

Buffer and window strategies for conversation history.
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from collections import deque
from .core import Message, MessageRole


class MessageHistory:
    """
    Base message history manager.
    
    Features:
    - Add and retrieve messages
    - Message counting
    - Clear history
    """
    
    def __init__(self):
        self.messages: List[Message] = []
    
    def add(self, message: Message) -> None:
        """Add message to history"""
        self.messages.append(message)
    
    def get_all(self) -> List[Message]:
        """Get all messages"""
        return self.messages.copy()
    
    def get_recent(self, n: int) -> List[Message]:
        """Get n most recent messages"""
        return self.messages[-n:] if n < len(self.messages) else self.messages
    
    def count(self) -> int:
        """Get message count"""
        return len(self.messages)
    
    def clear(self) -> None:
        """Clear all messages"""
        self.messages = []
    
    def filter_by_role(self, role: MessageRole) -> List[Message]:
        """Get messages by role"""
        return [m for m in self.messages if m.role == role]


class MessageBuffer:
    """
    Simple message buffer with max capacity.
    
    Features:
    - Fixed size buffer
    - Auto-eviction of oldest messages
    - Efficient deque-based storage
    """
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.buffer: deque = deque(maxlen=max_size)
    
    def add(self, message: Message) -> None:
        """Add message to buffer"""
        self.buffer.append(message)
    
    def get_all(self) -> List[Message]:
        """Get all messages in buffer"""
        return list(self.buffer)
    
    def get_recent(self, n: int) -> List[Message]:
        """Get n most recent messages"""
        all_messages = list(self.buffer)
        return all_messages[-n:] if n < len(all_messages) else all_messages
    
    def count(self) -> int:
        """Get buffer size"""
        return len(self.buffer)
    
    def clear(self) -> None:
        """Clear buffer"""
        self.buffer.clear()
    
    def is_full(self) -> bool:
        """Check if buffer is full"""
        return len(self.buffer) >= self.max_size


class SlidingWindowBuffer:
    """
    Sliding window buffer for conversation history.
    
    Features:
    - Maintains fixed window of recent messages
    - System messages always preserved
    - Efficient window sliding
    """
    
    def __init__(self, window_size: int = 10, preserve_system: bool = True):
        self.window_size = window_size
        self.preserve_system = preserve_system
        self.system_messages: List[Message] = []
        self.window: deque = deque(maxlen=window_size)
    
    def add(self, message: Message) -> None:
        """Add message to window"""
        if self.preserve_system and message.role == MessageRole.SYSTEM:
            # Keep system messages separate
            self.system_messages.append(message)
        else:
            self.window.append(message)
    
    def get_all(self) -> List[Message]:
        """Get all messages (system + window)"""
        if self.preserve_system:
            return self.system_messages + list(self.window)
        return list(self.window)
    
    def get_window(self) -> List[Message]:
        """Get current window (excluding system messages)"""
        return list(self.window)
    
    def get_system_messages(self) -> List[Message]:
        """Get preserved system messages"""
        return self.system_messages.copy()
    
    def count(self) -> int:
        """Get total message count"""
        return len(self.system_messages) + len(self.window)
    
    def count_window(self) -> int:
        """Get window message count"""
        return len(self.window)
    
    def clear(self) -> None:
        """Clear all messages"""
        self.system_messages = []
        self.window.clear()
    
    def clear_window(self) -> None:
        """Clear window only (preserve system messages)"""
        self.window.clear()


class TokenLimitBuffer:
    """
    Token-aware buffer for managing conversation history.
    
    Features:
    - Respects token limits
    - Auto-removal of oldest messages when limit exceeded
    - Token counting per message
    - Efficient token tracking
    """
    
    def __init__(
        self,
        max_tokens: int = 4096,
        preserve_recent: int = 2,
        token_estimator: Optional[callable] = None
    ):
        self.max_tokens = max_tokens
        self.preserve_recent = preserve_recent  # Always keep N recent messages
        self.token_estimator = token_estimator or self._default_token_estimator
        self.messages: List[Message] = []
        self.total_tokens = 0
    
    def add(self, message: Message) -> None:
        """Add message to buffer"""
        # Estimate tokens if not provided
        if message.token_count is None:
            message.token_count = self.token_estimator(message.content)
        
        self.messages.append(message)
        self.total_tokens += message.token_count
        
        # Remove old messages if over limit
        self._trim_to_limit()
    
    def get_all(self) -> List[Message]:
        """Get all messages"""
        return self.messages.copy()
    
    def get_recent(self, n: int) -> List[Message]:
        """Get n most recent messages"""
        return self.messages[-n:] if n < len(self.messages) else self.messages
    
    def count(self) -> int:
        """Get message count"""
        return len(self.messages)
    
    def get_token_count(self) -> int:
        """Get total token count"""
        return self.total_tokens
    
    def clear(self) -> None:
        """Clear all messages"""
        self.messages = []
        self.total_tokens = 0
    
    def _trim_to_limit(self) -> None:
        """Remove oldest messages to stay under token limit"""
        # Always preserve recent messages
        preserve_count = min(self.preserve_recent, len(self.messages))
        
        # Calculate removable range
        while self.total_tokens > self.max_tokens and len(self.messages) > preserve_count:
            # Remove oldest non-preserved message
            removed = self.messages.pop(0)
            if removed.token_count:
                self.total_tokens -= removed.token_count
    
    @staticmethod
    def _default_token_estimator(text: str) -> int:
        """Simple token estimation (rough approximation)"""
        # Very rough: ~4 characters per token on average
        return max(1, len(text) // 4)
    
    def get_available_tokens(self) -> int:
        """Get remaining token capacity"""
        return max(0, self.max_tokens - self.total_tokens)
    
    def can_fit(self, text: str) -> bool:
        """Check if text can fit in available tokens"""
        estimated_tokens = self.token_estimator(text)
        return estimated_tokens <= self.get_available_tokens()


class ConversationBuffer:
    """
    Advanced conversation buffer with multiple strategies.
    
    Features:
    - Hybrid buffering (size + token limits)
    - Role-based filtering
    - Conversation pair extraction
    - Summary generation support
    """
    
    def __init__(
        self,
        max_messages: int = 50,
        max_tokens: Optional[int] = None,
        preserve_system: bool = True
    ):
        self.max_messages = max_messages
        self.max_tokens = max_tokens
        self.preserve_system = preserve_system
        
        self.system_messages: List[Message] = []
        self.conversation_messages: List[Message] = []
    
    def add(self, message: Message) -> None:
        """Add message to buffer"""
        if self.preserve_system and message.role == MessageRole.SYSTEM:
            self.system_messages.append(message)
        else:
            self.conversation_messages.append(message)
            self._apply_limits()
    
    def get_all(self) -> List[Message]:
        """Get all messages"""
        return self.system_messages + self.conversation_messages
    
    def get_conversation_pairs(self) -> List[Dict[str, Message]]:
        """Extract user-assistant pairs"""
        pairs = []
        messages = self.conversation_messages
        
        for i in range(len(messages) - 1):
            if messages[i].role == MessageRole.USER:
                # Find next assistant message
                for j in range(i + 1, len(messages)):
                    if messages[j].role == MessageRole.ASSISTANT:
                        pairs.append({
                            'user': messages[i],
                            'assistant': messages[j]
                        })
                        break
        
        return pairs
    
    def get_by_role(self, role: MessageRole) -> List[Message]:
        """Get messages by role"""
        if role == MessageRole.SYSTEM:
            return self.system_messages.copy()
        return [m for m in self.conversation_messages if m.role == role]
    
    def count(self) -> int:
        """Get total message count"""
        return len(self.system_messages) + len(self.conversation_messages)
    
    def count_tokens(self) -> int:
        """Get total token count"""
        total = 0
        for message in self.get_all():
            if message.token_count:
                total += message.token_count
        return total
    
    def clear(self) -> None:
        """Clear all messages"""
        self.system_messages = []
        self.conversation_messages = []
    
    def _apply_limits(self) -> None:
        """Apply size and token limits"""
        # Apply message count limit
        if len(self.conversation_messages) > self.max_messages:
            self.conversation_messages = self.conversation_messages[-self.max_messages:]
        
        # Apply token limit if set
        if self.max_tokens:
            while self._count_conversation_tokens() > self.max_tokens:
                if not self.conversation_messages:
                    break
                self.conversation_messages.pop(0)
    
    def _count_conversation_tokens(self) -> int:
        """Count tokens in conversation messages"""
        total = 0
        for message in self.conversation_messages:
            if message.token_count:
                total += message.token_count
        return total
    
    def get_context_window(
        self,
        max_messages: Optional[int] = None,
        max_tokens: Optional[int] = None
    ) -> List[Message]:
        """Get context window with limits"""
        messages = self.system_messages.copy()
        
        # Add conversation messages within limits
        conv_messages = self.conversation_messages.copy()
        
        if max_messages:
            conv_messages = conv_messages[-(max_messages - len(messages)):]
        
        if max_tokens:
            token_count = sum(m.token_count for m in messages if m.token_count)
            
            # Add messages until token limit
            filtered = []
            for message in reversed(conv_messages):
                if message.token_count:
                    if token_count + message.token_count <= max_tokens:
                        filtered.insert(0, message)
                        token_count += message.token_count
                    else:
                        break
            
            conv_messages = filtered
        
        messages.extend(conv_messages)
        return messages
