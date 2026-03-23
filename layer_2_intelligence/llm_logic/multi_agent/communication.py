"""
Agent Communication
===================

Communication protocols and message passing between agents.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class MessageType(Enum):
    """Types of messages"""
    INFORM = "inform"  # Share information
    REQUEST = "request"  # Request action
    QUERY = "query"  # Ask question
    PROPOSE = "propose"  # Suggest action
    ACCEPT = "accept"  # Accept proposal
    REJECT = "reject"  # Reject proposal
    CONFIRM = "confirm"  # Confirm action
    CANCEL = "cancel"  # Cancel request
    BROADCAST = "broadcast"  # Broadcast to all


class MessagePriority(Enum):
    """Message priority levels"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5


@dataclass
class Message:
    """Message between agents"""
    message_id: str
    
    # Sender and receiver
    sender: str  # Agent ID
    receiver: str  # Agent ID or "broadcast"
    
    # Message content
    message_type: MessageType
    content: Dict[str, Any]
    
    # Priority
    priority: MessagePriority = MessagePriority.NORMAL
    
    # Conversation tracking
    conversation_id: Optional[str] = None
    in_reply_to: Optional[str] = None
    
    # Timing
    timestamp: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    
    # Status
    is_read: bool = False
    is_processed: bool = False
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def mark_read(self):
        """Mark message as read"""
        self.is_read = True
    
    def mark_processed(self):
        """Mark message as processed"""
        self.is_processed = True
    
    def is_expired(self) -> bool:
        """Check if message has expired"""
        if self.expires_at:
            return datetime.now() > self.expires_at
        return False
    
    def create_reply(
        self,
        sender: str,
        message_type: MessageType,
        content: Dict[str, Any]
    ) -> 'Message':
        """Create reply to this message"""
        return Message(
            message_id=f"msg_{uuid.uuid4().hex[:8]}",
            sender=sender,
            receiver=self.sender,  # Reply to original sender
            message_type=message_type,
            content=content,
            conversation_id=self.conversation_id,
            in_reply_to=self.message_id
        )


@dataclass
class Conversation:
    """Conversation between agents"""
    conversation_id: str
    
    # Participants
    participants: Set[str] = field(default_factory=set)
    
    # Messages
    messages: List[Message] = field(default_factory=list)
    
    # Topic
    topic: str = ""
    
    # Status
    is_active: bool = True
    
    # Timing
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    
    def add_message(self, message: Message):
        """Add message to conversation"""
        self.messages.append(message)
        message.conversation_id = self.conversation_id
        
        # Add participants
        self.participants.add(message.sender)
        if message.receiver != "broadcast":
            self.participants.add(message.receiver)
    
    def get_messages_from(self, agent_id: str) -> List[Message]:
        """Get messages from specific agent"""
        return [
            msg for msg in self.messages
            if msg.sender == agent_id
        ]
    
    def get_recent_messages(self, n: int = 10) -> List[Message]:
        """Get n most recent messages"""
        return self.messages[-n:]
    
    def end_conversation(self):
        """End conversation"""
        self.is_active = False
        self.ended_at = datetime.now()


class DirectMessaging:
    """
    Direct messaging between agents
    
    Point-to-point communication
    """
    
    def __init__(self):
        # Message queues per agent
        self.queues: Dict[str, List[Message]] = {}
        
        # Message history
        self.history: List[Message] = []
        
        # Statistics
        self.stats = {
            'total_messages': 0,
            'messages_by_type': {}
        }
    
    def send_message(
        self,
        sender: str,
        receiver: str,
        message_type: MessageType,
        content: Dict[str, Any],
        priority: MessagePriority = MessagePriority.NORMAL,
        **kwargs
    ) -> Message:
        """Send message from sender to receiver"""
        message = Message(
            message_id=f"msg_{uuid.uuid4().hex[:8]}",
            sender=sender,
            receiver=receiver,
            message_type=message_type,
            content=content,
            priority=priority,
            **kwargs
        )
        
        # Add to receiver's queue
        if receiver not in self.queues:
            self.queues[receiver] = []
        
        self.queues[receiver].append(message)
        
        # Add to history
        self.history.append(message)
        
        # Update statistics
        self.stats['total_messages'] += 1
        msg_type = message_type.value
        self.stats['messages_by_type'][msg_type] = (
            self.stats['messages_by_type'].get(msg_type, 0) + 1
        )
        
        return message
    
    def get_messages(
        self,
        agent_id: str,
        unread_only: bool = False
    ) -> List[Message]:
        """Get messages for agent"""
        if agent_id not in self.queues:
            return []
        
        messages = self.queues[agent_id]
        
        if unread_only:
            messages = [msg for msg in messages if not msg.is_read]
        
        return messages
    
    def get_priority_messages(
        self,
        agent_id: str,
        min_priority: MessagePriority = MessagePriority.HIGH
    ) -> List[Message]:
        """Get high-priority messages"""
        messages = self.get_messages(agent_id)
        
        return [
            msg for msg in messages
            if msg.priority.value >= min_priority.value
        ]
    
    def clear_queue(self, agent_id: str):
        """Clear message queue for agent"""
        if agent_id in self.queues:
            self.queues[agent_id] = []


class BroadcastChannel:
    """
    Broadcast channel for multi-agent communication
    
    One-to-many messaging
    """
    
    def __init__(self, channel_name: str = "default"):
        self.channel_name = channel_name
        
        # Subscribers
        self.subscribers: Set[str] = set()
        
        # Message history
        self.messages: List[Message] = []
        
        # Statistics
        self.total_broadcasts = 0
    
    def subscribe(self, agent_id: str):
        """Subscribe agent to channel"""
        self.subscribers.add(agent_id)
    
    def unsubscribe(self, agent_id: str):
        """Unsubscribe agent from channel"""
        self.subscribers.discard(agent_id)
    
    def broadcast(
        self,
        sender: str,
        message_type: MessageType,
        content: Dict[str, Any],
        priority: MessagePriority = MessagePriority.NORMAL
    ) -> Message:
        """Broadcast message to all subscribers"""
        message = Message(
            message_id=f"msg_{uuid.uuid4().hex[:8]}",
            sender=sender,
            receiver="broadcast",
            message_type=message_type,
            content=content,
            priority=priority
        )
        
        self.messages.append(message)
        self.total_broadcasts += 1
        
        return message
    
    def get_messages(
        self,
        since: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Message]:
        """Get broadcast messages"""
        messages = self.messages
        
        if since:
            messages = [
                msg for msg in messages
                if msg.timestamp >= since
            ]
        
        return messages[-limit:]


class CommunicationProtocol:
    """
    Agent communication protocol
    
    Manages all agent communication
    """
    
    def __init__(self):
        # Direct messaging
        self.direct = DirectMessaging()
        
        # Broadcast channels
        self.channels: Dict[str, BroadcastChannel] = {
            'default': BroadcastChannel('default')
        }
        
        # Conversations
        self.conversations: Dict[str, Conversation] = {}
        
        # Statistics
        self.stats = {
            'total_conversations': 0,
            'active_conversations': 0,
            'total_messages': 0
        }
    
    def send_direct_message(
        self,
        sender: str,
        receiver: str,
        message_type: MessageType,
        content: Dict[str, Any],
        **kwargs
    ) -> Message:
        """Send direct message"""
        message = self.direct.send_message(
            sender, receiver, message_type, content, **kwargs
        )
        
        self.stats['total_messages'] += 1
        
        return message
    
    def create_channel(self, channel_name: str) -> BroadcastChannel:
        """Create broadcast channel"""
        if channel_name not in self.channels:
            self.channels[channel_name] = BroadcastChannel(channel_name)
        
        return self.channels[channel_name]
    
    def broadcast(
        self,
        sender: str,
        message_type: MessageType,
        content: Dict[str, Any],
        channel: str = "default",
        **kwargs
    ) -> Message:
        """Broadcast message on channel"""
        if channel not in self.channels:
            self.create_channel(channel)
        
        message = self.channels[channel].broadcast(
            sender, message_type, content, **kwargs
        )
        
        self.stats['total_messages'] += 1
        
        return message
    
    def start_conversation(
        self,
        participants: List[str],
        topic: str = ""
    ) -> Conversation:
        """Start new conversation"""
        conversation = Conversation(
            conversation_id=f"conv_{uuid.uuid4().hex[:8]}",
            participants=set(participants),
            topic=topic
        )
        
        self.conversations[conversation.conversation_id] = conversation
        
        self.stats['total_conversations'] += 1
        self.stats['active_conversations'] += 1
        
        return conversation
    
    def send_in_conversation(
        self,
        conversation_id: str,
        sender: str,
        message_type: MessageType,
        content: Dict[str, Any],
        receiver: Optional[str] = None
    ) -> Optional[Message]:
        """Send message in conversation"""
        if conversation_id not in self.conversations:
            return None
        
        conversation = self.conversations[conversation_id]
        
        # Default to broadcast within conversation
        if receiver is None:
            receiver = "broadcast"
        
        message = Message(
            message_id=f"msg_{uuid.uuid4().hex[:8]}",
            sender=sender,
            receiver=receiver,
            message_type=message_type,
            content=content,
            conversation_id=conversation_id
        )
        
        conversation.add_message(message)
        self.stats['total_messages'] += 1
        
        return message
    
    def end_conversation(self, conversation_id: str):
        """End conversation"""
        if conversation_id in self.conversations:
            self.conversations[conversation_id].end_conversation()
            self.stats['active_conversations'] -= 1
    
    def get_agent_messages(
        self,
        agent_id: str,
        unread_only: bool = False
    ) -> List[Message]:
        """Get all messages for agent"""
        # Direct messages
        direct_messages = self.direct.get_messages(agent_id, unread_only)
        
        # Messages from conversations
        conversation_messages = []
        for conversation in self.conversations.values():
            if agent_id in conversation.participants:
                for msg in conversation.messages:
                    if msg.receiver == agent_id or msg.receiver == "broadcast":
                        if not unread_only or not msg.is_read:
                            conversation_messages.append(msg)
        
        # Combine and sort by timestamp
        all_messages = direct_messages + conversation_messages
        all_messages.sort(key=lambda m: m.timestamp)
        
        return all_messages
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get communication statistics"""
        return {
            **self.stats,
            'direct_messaging': self.direct.stats,
            'channels': len(self.channels),
            'subscribers': sum(
                len(ch.subscribers) for ch in self.channels.values()
            )
        }
