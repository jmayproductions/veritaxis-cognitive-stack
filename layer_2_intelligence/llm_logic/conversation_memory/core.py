"""
Core Conversation Memory Module

Manage conversation history and state persistence.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

# Try to import BaseModule from relative path, fallback to absolute imports
try:
    from ...base_module import BaseModule
except (ImportError, ValueError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except ImportError:
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class MessageRole(Enum):
    """Message roles in conversation"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    FUNCTION = "function"
    TOOL = "tool"


class MemoryStrategy(Enum):
    """Memory management strategies"""
    BUFFER = "buffer"
    SLIDING_WINDOW = "sliding_window"
    TOKEN_LIMIT = "token_limit"
    SUMMARY = "summary"
    VECTOR = "vector"
    ENTITY = "entity"


@dataclass
class Message:
    """Single message in conversation"""
    role: MessageRole
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    token_count: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'role': self.role.value,
            'content': self.content,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }


@dataclass
class ConversationThread:
    """Thread of conversation with persistent state"""
    thread_id: str
    user_id: str
    messages: List[Message] = field(default_factory=list)
    state: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_message(self, message: Message) -> None:
        """Add message to thread"""
        self.messages.append(message)
        self.updated_at = datetime.now()
    
    def get_recent_messages(self, n: int = 10) -> List[Message]:
        """Get n most recent messages"""
        return self.messages[-n:] if n < len(self.messages) else self.messages
    
    def update_state(self, updates: Dict[str, Any]) -> None:
        """Update thread state"""
        self.state.update(updates)
        self.updated_at = datetime.now()
    
    def get_message_count(self) -> int:
        """Get total message count"""
        return len(self.messages)


class ConversationMemory:
    """
    Conversation memory with message management.
    
    Features:
    - Message history tracking
    - State persistence
    - Token-aware buffering
    - Configurable memory strategies
    """
    
    def __init__(
        self,
        strategy: MemoryStrategy = MemoryStrategy.BUFFER,
        max_messages: int = 100,
        max_tokens: Optional[int] = None
    ):
        self.strategy = strategy
        self.max_messages = max_messages
        self.max_tokens = max_tokens
        self.messages: List[Message] = []
        self.state: Dict[str, Any] = {}
    
    def add_message(
        self,
        role: MessageRole,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Message:
        """Add message to memory"""
        message = Message(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        
        self.messages.append(message)
        
        # Apply strategy
        self._apply_strategy()
        
        return message
    
    def get_messages(
        self,
        limit: Optional[int] = None,
        role_filter: Optional[MessageRole] = None
    ) -> List[Message]:
        """Get messages from memory"""
        messages = self.messages
        
        # Filter by role
        if role_filter:
            messages = [m for m in messages if m.role == role_filter]
        
        # Apply limit
        if limit:
            messages = messages[-limit:]
        
        return messages
    
    def _apply_strategy(self) -> None:
        """Apply memory management strategy"""
        if self.strategy == MemoryStrategy.BUFFER:
            # Keep only max_messages
            if len(self.messages) > self.max_messages:
                self.messages = self.messages[-self.max_messages:]
        
        elif self.strategy == MemoryStrategy.SLIDING_WINDOW:
            # Keep sliding window of messages
            if len(self.messages) > self.max_messages:
                self.messages = self.messages[-self.max_messages:]
        
        elif self.strategy == MemoryStrategy.TOKEN_LIMIT:
            # Keep messages within token limit
            if self.max_tokens:
                total_tokens = sum(
                    m.token_count for m in self.messages
                    if m.token_count
                )
                
                # Remove oldest messages until under limit
                while total_tokens > self.max_tokens and self.messages:
                    removed = self.messages.pop(0)
                    if removed.token_count:
                        total_tokens -= removed.token_count
    
    def clear(self) -> None:
        """Clear all messages"""
        self.messages = []
        self.state = {}
    
    def get_context(self) -> str:
        """Get conversation context as string"""
        context_parts = []
        
        for message in self.messages:
            role_prefix = message.role.value.upper()
            context_parts.append(f"{role_prefix}: {message.content}")
        
        return "\n".join(context_parts)


class ConversationMemoryModule(BaseModule):
    """
    Conversation memory and state persistence framework.
    
    Features:
    - Multi-thread conversation management
    - Persistent state across sessions
    - Multiple memory strategies
    - User-specific conversation tracking
    - Message search and filtering
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.threads: Dict[str, ConversationThread] = {}
        self.user_threads: Dict[str, List[str]] = {}  # user_id -> thread_ids
        
        # Configuration
        self.default_strategy = MemoryStrategy[config.get('default_strategy', 'BUFFER')] if config else MemoryStrategy.BUFFER
        self.max_messages_per_thread = config.get('max_messages_per_thread', 100) if config else 100
        self.auto_save = config.get('auto_save', True) if config else True
        
        # Statistics
        self.stats = {
            'total_threads': 0,
            'total_messages': 0,
            'active_threads': 0,
            'by_user': {}
        }
    
    def create_thread(
        self,
        thread_id: str,
        user_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ConversationThread:
        """Create new conversation thread"""
        thread = ConversationThread(
            thread_id=thread_id,
            user_id=user_id,
            metadata=metadata or {}
        )
        
        self.threads[thread_id] = thread
        
        # Track user threads
        if user_id not in self.user_threads:
            self.user_threads[user_id] = []
        self.user_threads[user_id].append(thread_id)
        
        # Update stats
        self.stats['total_threads'] += 1
        self.stats['active_threads'] = len(self.threads)
        
        if user_id not in self.stats['by_user']:
            self.stats['by_user'][user_id] = {'threads': 0, 'messages': 0}
        self.stats['by_user'][user_id]['threads'] += 1
        
        return thread
    
    def get_thread(self, thread_id: str) -> Optional[ConversationThread]:
        """Get conversation thread"""
        return self.threads.get(thread_id)
    
    def add_message(
        self,
        thread_id: str,
        role: MessageRole,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[Message]:
        """Add message to thread"""
        thread = self.threads.get(thread_id)
        
        if not thread:
            return None
        
        message = Message(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        
        thread.add_message(message)
        
        # Update stats
        self.stats['total_messages'] += 1
        user_id = thread.user_id
        if user_id in self.stats['by_user']:
            self.stats['by_user'][user_id]['messages'] += 1
        
        # Apply memory strategy
        if len(thread.messages) > self.max_messages_per_thread:
            thread.messages = thread.messages[-self.max_messages_per_thread:]
        
        return message
    
    def get_thread_state(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Get thread state"""
        thread = self.threads.get(thread_id)
        return thread.state if thread else None
    
    def update_thread_state(
        self,
        thread_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update thread state"""
        thread = self.threads.get(thread_id)
        
        if thread:
            thread.update_state(updates)
            return True
        
        return False
    
    def get_user_threads(self, user_id: str) -> List[ConversationThread]:
        """Get all threads for user"""
        thread_ids = self.user_threads.get(user_id, [])
        return [self.threads[tid] for tid in thread_ids if tid in self.threads]
    
    def search_messages(
        self,
        thread_id: str,
        query: str,
        role_filter: Optional[MessageRole] = None
    ) -> List[Message]:
        """Search messages in thread"""
        thread = self.threads.get(thread_id)
        
        if not thread:
            return []
        
        results = []
        query_lower = query.lower()
        
        for message in thread.messages:
            # Apply role filter
            if role_filter and message.role != role_filter:
                continue
            
            # Search content
            if query_lower in message.content.lower():
                results.append(message)
        
        return results
    
    def get_conversation_summary(self, thread_id: str) -> Dict[str, Any]:
        """Get summary of conversation thread"""
        thread = self.threads.get(thread_id)
        
        if not thread:
            return {}
        
        # Count by role
        role_counts = {}
        for message in thread.messages:
            role = message.role.value
            if role not in role_counts:
                role_counts[role] = 0
            role_counts[role] += 1
        
        return {
            'thread_id': thread_id,
            'user_id': thread.user_id,
            'total_messages': len(thread.messages),
            'by_role': role_counts,
            'created_at': thread.created_at.isoformat(),
            'updated_at': thread.updated_at.isoformat(),
            'state_keys': list(thread.state.keys())
        }
    
    def delete_thread(self, thread_id: str) -> bool:
        """Delete conversation thread"""
        if thread_id in self.threads:
            thread = self.threads[thread_id]
            user_id = thread.user_id
            
            # Remove from threads
            del self.threads[thread_id]
            
            # Remove from user threads
            if user_id in self.user_threads:
                self.user_threads[user_id].remove(thread_id)
            
            # Update stats
            self.stats['active_threads'] = len(self.threads)
            
            return True
        
        return False
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute conversation memory operations"""
        action = inputs.get('action', 'add_message')
        
        if action == 'create_thread':
            thread_id = inputs.get('thread_id')
            user_id = inputs.get('user_id')
            thread = self.create_thread(thread_id, user_id)
            return {'thread': thread}
        
        elif action == 'add_message':
            thread_id = inputs.get('thread_id')
            role = MessageRole[inputs.get('role', 'USER')]
            content = inputs.get('content', '')
            message = self.add_message(thread_id, role, content)
            return {'message': message}
        
        elif action == 'get_thread_state':
            thread_id = inputs.get('thread_id')
            state = self.get_thread_state(thread_id)
            return {'state': state}
        
        elif action == 'update_state':
            thread_id = inputs.get('thread_id')
            updates = inputs.get('updates', {})
            success = self.update_thread_state(thread_id, updates)
            return {'success': success}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'thread': 'ConversationThread',
            'message': 'Message',
            'state': 'Dict[str, Any]',
            'success': 'bool',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_agentic_workflows(self, agentic_module) -> Dict[str, Any]:
        """Integration with Agentic Workflows"""
        return {
            'track_agent_conversations': lambda agent_id: self.create_thread(
                f"agent_{agent_id}_{int(time.time())}",
                agent_id
            ),
            'store_agent_decisions': lambda thread_id, decision: self.add_message(
                thread_id,
                MessageRole.ASSISTANT,
                f"Decision: {decision}"
            ),
            'retrieve_agent_context': lambda thread_id: self.get_thread(thread_id),
            'persist_agent_state': lambda thread_id, state: self.update_thread_state(
                thread_id,
                state
            )
        }
    
    def integrate_with_prompt_engineering(self, prompt_module) -> Dict[str, Any]:
        """Integration with Prompt Engineering"""
        return {
            'inject_conversation_history': lambda thread_id: [
                m.to_dict() for m in self.get_thread(thread_id).messages
            ] if thread_id in self.threads else [],
            'format_messages_for_prompt': lambda thread_id: self._format_for_prompt(thread_id),
            'extract_context_window': lambda thread_id, n: self.get_thread(thread_id).get_recent_messages(n) if thread_id in self.threads else [],
            'build_few_shot_examples': lambda thread_id: self._extract_examples(thread_id)
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_conversations': lambda thread_id: observability_module.create_trace(
                f"conversation_{thread_id}"
            ),
            'log_messages': lambda message: observability_module.log_event({
                'event_type': 'message_added',
                'role': message.role.value,
                'content_length': len(message.content)
            }),
            'track_conversation_metrics': lambda: observability_module.record_metrics({
                'active_threads': self.stats['active_threads'],
                'total_messages': self.stats['total_messages']
            }),
            'monitor_thread_activity': lambda thread_id: observability_module.track_metric(
                f"thread_{thread_id}_messages",
                len(self.get_thread(thread_id).messages)
            ) if thread_id in self.threads else None
        }
    
    def integrate_with_callback_events(self, callback_module) -> Dict[str, Any]:
        """Integration with Callback & Event System"""
        return {
            'emit_message_events': lambda thread_id, role: callback_module.emit_event(
                callback_module.EventType.CUSTOM_EVENT,
                {'thread_id': thread_id, 'role': role.value}
            ),
            'stream_conversation': lambda thread_id: callback_module.create_event_stream(
                f"conversation_{thread_id}"
            ),
            'on_message_added': lambda message: callback_module.emit_event(
                callback_module.EventType.CUSTOM_EVENT,
                {'type': 'message_added', 'role': message.role.value}
            ),
            'track_conversation_flow': lambda thread_id: [
                callback_module.emit_event(callback_module.EventType.CUSTOM_EVENT, {'msg': m.to_dict()})
                for m in self.get_thread(thread_id).messages
            ] if thread_id in self.threads else []
        }
    
    def integrate_with_state_machine(self, state_machine_module) -> Dict[str, Any]:
        """Integration with State Machine Module"""
        return {
            'persist_graph_state': lambda graph_id, state: self.update_thread_state(
                graph_id,
                state
            ),
            'restore_graph_state': lambda graph_id: self.get_thread_state(graph_id),
            'track_state_transitions': lambda graph_id, node_id: self.add_message(
                graph_id,
                MessageRole.SYSTEM,
                f"Transitioned to node: {node_id}"
            ),
            'create_stateful_conversation': lambda graph_id, user_id: self.create_thread(
                graph_id,
                user_id,
                {'type': 'state_machine'}
            )
        }
    
    def _format_for_prompt(self, thread_id: str) -> str:
        """Format messages for prompt injection"""
        thread = self.threads.get(thread_id)
        if not thread:
            return ""
        
        formatted = []
        for message in thread.messages:
            formatted.append(f"{message.role.value}: {message.content}")
        
        return "\n".join(formatted)
    
    def _extract_examples(self, thread_id: str) -> List[Dict[str, str]]:
        """Extract user-assistant pairs as examples"""
        thread = self.threads.get(thread_id)
        if not thread:
            return []
        
        examples = []
        messages = thread.messages
        
        for i in range(len(messages) - 1):
            if messages[i].role == MessageRole.USER and messages[i + 1].role == MessageRole.ASSISTANT:
                examples.append({
                    'input': messages[i].content,
                    'output': messages[i + 1].content
                })
        
        return examples
