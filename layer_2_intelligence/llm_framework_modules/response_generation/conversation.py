"""
Conversation Management

Manage multi-turn conversations with context tracking.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


@dataclass
class ConversationTurn:
    """A single turn in a conversation"""
    turn_id: int
    query: str
    response: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'turn_id': self.turn_id,
            'query': self.query,
            'response': self.response,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }


@dataclass
class ContextWindow:
    """Context window for conversation"""
    max_turns: int = 5  # Maximum turns to keep
    max_tokens: int = 2000  # Maximum tokens
    include_metadata: bool = True


@dataclass
class ConversationContext:
    """Complete conversation context"""
    conversation_id: str
    turns: List[ConversationTurn] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    started_at: datetime = field(default_factory=datetime.now)
    
    def add_turn(self, query: str, response: str, metadata: Optional[Dict] = None):
        """Add a turn to conversation"""
        turn = ConversationTurn(
            turn_id=len(self.turns),
            query=query,
            response=response,
            metadata=metadata or {}
        )
        self.turns.append(turn)
    
    def get_recent_turns(self, n: int = 5) -> List[ConversationTurn]:
        """Get n most recent turns"""
        return self.turns[-n:] if self.turns else []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'conversation_id': self.conversation_id,
            'turns': [t.to_dict() for t in self.turns],
            'metadata': self.metadata,
            'started_at': self.started_at.isoformat()
        }


class ConversationManager:
    """
    Manage multi-turn conversations.
    
    Tracks conversation history, resolves references,
    and maintains context across turns.
    
    Example:
        manager = ConversationManager()
        
        # Start conversation
        conv_id = manager.start_conversation()
        
        # First turn
        context = manager.get_context(conv_id)
        response1 = generate_response(
            query="What is Redis?",
            context=context
        )
        manager.add_turn(conv_id, "What is Redis?", response1)
        
        # Second turn (with reference)
        query2 = "How do I install it?"
        resolved = manager.resolve_references(conv_id, query2)
        # "How do I install Redis?"
        
        response2 = generate_response(
            query=resolved,
            context=manager.get_context(conv_id)
        )
        manager.add_turn(conv_id, query2, response2)
    """
    
    def __init__(self, window: Optional[ContextWindow] = None):
        """
        Initialize conversation manager.
        
        Args:
            window: Context window configuration
        """
        self.window = window or ContextWindow()
        self.conversations: Dict[str, ConversationContext] = {}
    
    def start_conversation(self, conversation_id: Optional[str] = None) -> str:
        """
        Start a new conversation.
        
        Args:
            conversation_id: Optional conversation ID
            
        Returns:
            Conversation ID
        """
        import uuid
        conv_id = conversation_id or str(uuid.uuid4())
        
        self.conversations[conv_id] = ConversationContext(
            conversation_id=conv_id
        )
        
        return conv_id
    
    def add_turn(
        self,
        conversation_id: str,
        query: str,
        response: str,
        metadata: Optional[Dict] = None
    ):
        """
        Add a turn to conversation.
        
        Args:
            conversation_id: Conversation ID
            query: User query
            response: System response
            metadata: Optional metadata
        """
        if conversation_id not in self.conversations:
            self.start_conversation(conversation_id)
        
        conv = self.conversations[conversation_id]
        conv.add_turn(query, response, metadata)
    
    def get_context(
        self,
        conversation_id: str,
        format: str = "list"
    ) -> List[Dict]:
        """
        Get conversation context.
        
        Args:
            conversation_id: Conversation ID
            format: Output format ("list" or "text")
            
        Returns:
            Conversation context
        """
        if conversation_id not in self.conversations:
            return []
        
        conv = self.conversations[conversation_id]
        recent_turns = conv.get_recent_turns(self.window.max_turns)
        
        if format == "text":
            # Format as text
            lines = []
            for turn in recent_turns:
                lines.append(f"User: {turn.query}")
                lines.append(f"Assistant: {turn.response}")
            return [{"role": "system", "content": "\n".join(lines)}]
        else:
            # Format as message list
            messages = []
            for turn in recent_turns:
                messages.append({"role": "user", "content": turn.query})
                messages.append({"role": "assistant", "content": turn.response})
            return messages
    
    def resolve_references(
        self,
        conversation_id: str,
        query: str
    ) -> str:
        """
        Resolve pronouns and references in query.
        
        Args:
            conversation_id: Conversation ID
            query: Query with potential references
            
        Returns:
            Query with references resolved
        """
        if conversation_id not in self.conversations:
            return query
        
        conv = self.conversations[conversation_id]
        if not conv.turns:
            return query
        
        # Get last turn
        last_turn = conv.turns[-1]
        
        # Simple pronoun resolution
        query_lower = query.lower()
        
        # "it" -> last mentioned entity
        if ' it ' in f' {query_lower} ' or query_lower.startswith('it '):
            # Extract main entity from last query
            entity = self._extract_entity(last_turn.query)
            if entity:
                query = query.replace(' it ', f' {entity} ')
                query = query.replace('It ', f'{entity} ')
        
        # "this" -> last mentioned concept
        if ' this ' in f' {query_lower} ':
            entity = self._extract_entity(last_turn.query)
            if entity:
                query = query.replace(' this ', f' {entity} ')
                query = query.replace('This ', f'{entity} ')
        
        # "that" -> last mentioned thing
        if ' that ' in f' {query_lower} ':
            entity = self._extract_entity(last_turn.query)
            if entity:
                query = query.replace(' that ', f' {entity} ')
                query = query.replace('That ', f'{entity} ')
        
        return query
    
    def _extract_entity(self, text: str) -> Optional[str]:
        """Extract main entity from text"""
        # Simple heuristic: find capitalized words or nouns
        words = text.split()
        
        # Look for capitalized words (except first word)
        for word in words[1:]:
            if word[0].isupper() and word not in ['I', 'The', 'A', 'An']:
                return word
        
        # Look for common entity patterns
        # In production, would use NER
        import re
        
        # Pattern: "What is X"
        match = re.search(r'what is (\w+)', text, re.I)
        if match:
            return match.group(1)
        
        # Pattern: "How to X"
        match = re.search(r'how to (\w+)', text, re.I)
        if match:
            return match.group(1)
        
        return None
    
    def get_conversation(self, conversation_id: str) -> Optional[ConversationContext]:
        """Get full conversation"""
        return self.conversations.get(conversation_id)
    
    def clear_conversation(self, conversation_id: str):
        """Clear conversation history"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
    
    def export_conversation(self, conversation_id: str) -> Optional[Dict]:
        """Export conversation to dict"""
        conv = self.get_conversation(conversation_id)
        return conv.to_dict() if conv else None
    
    def import_conversation(self, data: Dict) -> str:
        """Import conversation from dict"""
        conv_id = data['conversation_id']
        
        conv = ConversationContext(
            conversation_id=conv_id,
            metadata=data.get('metadata', {}),
            started_at=datetime.fromisoformat(data['started_at'])
        )
        
        for turn_data in data['turns']:
            turn = ConversationTurn(
                turn_id=turn_data['turn_id'],
                query=turn_data['query'],
                response=turn_data['response'],
                timestamp=datetime.fromisoformat(turn_data['timestamp']),
                metadata=turn_data.get('metadata', {})
            )
            conv.turns.append(turn)
        
        self.conversations[conv_id] = conv
        return conv_id
