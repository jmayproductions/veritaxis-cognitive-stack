"""
Memory Management Strategies

Advanced memory strategies for conversation management.
"""

from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from .core import Message, MessageRole, ConversationThread
from .message_history import MessageBuffer, SlidingWindowBuffer, TokenLimitBuffer


class MemoryStrategyBase(ABC):
    """Abstract memory strategy"""
    
    @abstractmethod
    def add_message(self, message: Message) -> None:
        """Add message to memory"""
        pass
    
    @abstractmethod
    def get_context(self) -> List[Message]:
        """Get context for LLM"""
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Clear memory"""
        pass


class BufferMemory(MemoryStrategyBase):
    """
    Simple buffer memory strategy.
    
    Features:
    - Keep full conversation history
    - Size-limited buffer
    - Fast access to all messages
    """
    
    def __init__(self, max_messages: int = 100):
        self.buffer = MessageBuffer(max_size=max_messages)
    
    def add_message(self, message: Message) -> None:
        """Add message to buffer"""
        self.buffer.add(message)
    
    def get_context(self) -> List[Message]:
        """Get all messages in buffer"""
        return self.buffer.get_all()
    
    def get_recent(self, n: int) -> List[Message]:
        """Get n recent messages"""
        return self.buffer.get_recent(n)
    
    def clear(self) -> None:
        """Clear buffer"""
        self.buffer.clear()
    
    def count(self) -> int:
        """Get message count"""
        return self.buffer.count()


class SummaryMemory(MemoryStrategyBase):
    """
    Summary-based memory strategy.
    
    Features:
    - Summarize old conversations
    - Keep recent messages in full
    - Reduce context size while preserving information
    """
    
    def __init__(
        self,
        max_recent: int = 10,
        summary_threshold: int = 20,
        summarizer: Optional[callable] = None
    ):
        self.max_recent = max_recent
        self.summary_threshold = summary_threshold
        self.summarizer = summarizer or self._default_summarizer
        
        self.messages: List[Message] = []
        self.summary: Optional[str] = None
        self.summary_message_count = 0
    
    def add_message(self, message: Message) -> None:
        """Add message and trigger summarization if needed"""
        self.messages.append(message)
        
        # Summarize if threshold exceeded
        if len(self.messages) > self.summary_threshold:
            self._create_summary()
    
    def get_context(self) -> List[Message]:
        """Get context with summary + recent messages"""
        context = []
        
        # Add summary as system message if exists
        if self.summary:
            context.append(Message(
                role=MessageRole.SYSTEM,
                content=f"Conversation summary: {self.summary}",
                metadata={'type': 'summary', 'message_count': self.summary_message_count}
            ))
        
        # Add recent messages
        context.extend(self.messages[-self.max_recent:])
        
        return context
    
    def get_summary(self) -> Optional[str]:
        """Get current summary"""
        return self.summary
    
    def clear(self) -> None:
        """Clear memory and summary"""
        self.messages = []
        self.summary = None
        self.summary_message_count = 0
    
    def _create_summary(self) -> None:
        """Create summary of old messages"""
        # Messages to summarize (all except recent)
        to_summarize = self.messages[:-self.max_recent]
        
        if to_summarize:
            # Generate summary
            self.summary = self.summarizer(to_summarize)
            self.summary_message_count = len(to_summarize)
            
            # Keep only recent messages
            self.messages = self.messages[-self.max_recent:]
    
    @staticmethod
    def _default_summarizer(messages: List[Message]) -> str:
        """Default summarization (simple extraction)"""
        # Extract key points from messages
        key_points = []
        
        for message in messages:
            if message.role == MessageRole.USER:
                # User questions/requests
                key_points.append(f"User asked: {message.content[:100]}")
            elif message.role == MessageRole.ASSISTANT:
                # Assistant responses
                key_points.append(f"Assistant: {message.content[:100]}")
        
        return " | ".join(key_points[:10])  # Keep top 10 points


class VectorMemory(MemoryStrategyBase):
    """
    Vector-based memory with semantic search.
    
    Features:
    - Semantic similarity search
    - Retrieve relevant past messages
    - Efficient context building
    """
    
    def __init__(
        self,
        max_context_messages: int = 10,
        similarity_threshold: float = 0.7,
        embedding_fn: Optional[callable] = None
    ):
        self.max_context_messages = max_context_messages
        self.similarity_threshold = similarity_threshold
        self.embedding_fn = embedding_fn or self._mock_embedding
        
        self.messages: List[Message] = []
        self.embeddings: List[List[float]] = []
    
    def add_message(self, message: Message) -> None:
        """Add message and compute embedding"""
        self.messages.append(message)
        
        # Compute embedding
        embedding = self.embedding_fn(message.content)
        self.embeddings.append(embedding)
    
    def get_context(self, query: Optional[str] = None) -> List[Message]:
        """Get context based on semantic similarity"""
        if not query:
            # Return recent messages if no query
            return self.messages[-self.max_context_messages:]
        
        # Compute query embedding
        query_embedding = self.embedding_fn(query)
        
        # Find similar messages
        similarities = [
            (i, self._cosine_similarity(query_embedding, emb))
            for i, emb in enumerate(self.embeddings)
        ]
        
        # Filter by threshold and sort by similarity
        relevant = [
            (i, score) for i, score in similarities
            if score >= self.similarity_threshold
        ]
        relevant.sort(key=lambda x: x[1], reverse=True)
        
        # Get top messages
        indices = [i for i, _ in relevant[:self.max_context_messages]]
        return [self.messages[i] for i in sorted(indices)]
    
    def search(self, query: str, top_k: int = 5) -> List[Message]:
        """Search for similar messages"""
        query_embedding = self.embedding_fn(query)
        
        similarities = [
            (i, self._cosine_similarity(query_embedding, emb))
            for i, emb in enumerate(self.embeddings)
        ]
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        return [self.messages[i] for i, _ in similarities[:top_k]]
    
    def clear(self) -> None:
        """Clear memory and embeddings"""
        self.messages = []
        self.embeddings = []
    
    @staticmethod
    def _mock_embedding(text: str) -> List[float]:
        """Mock embedding function (replace with real embeddings)"""
        # Simple character-based embedding for demo
        embedding = [0.0] * 128
        
        for i, char in enumerate(text[:128]):
            embedding[i] = float(ord(char)) / 1000.0
        
        return embedding
    
    @staticmethod
    def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity"""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        mag1 = sum(a * a for a in vec1) ** 0.5
        mag2 = sum(b * b for b in vec2) ** 0.5
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot_product / (mag1 * mag2)


class EntityMemory(MemoryStrategyBase):
    """
    Entity-based memory strategy.
    
    Features:
    - Extract and track entities
    - Remember entity information
    - Build entity-aware context
    """
    
    def __init__(
        self,
        max_recent: int = 10,
        entity_extractor: Optional[callable] = None
    ):
        self.max_recent = max_recent
        self.entity_extractor = entity_extractor or self._simple_entity_extractor
        
        self.messages: List[Message] = []
        self.entities: Dict[str, Dict[str, Any]] = {}  # entity -> info
    
    def add_message(self, message: Message) -> None:
        """Add message and extract entities"""
        self.messages.append(message)
        
        # Extract entities from message
        extracted = self.entity_extractor(message.content)
        
        # Update entity store
        for entity, info in extracted.items():
            if entity not in self.entities:
                self.entities[entity] = {
                    'mentions': 0,
                    'first_seen': message.timestamp,
                    'last_seen': message.timestamp,
                    'attributes': {}
                }
            
            self.entities[entity]['mentions'] += 1
            self.entities[entity]['last_seen'] = message.timestamp
            self.entities[entity]['attributes'].update(info)
    
    def get_context(self, include_entities: bool = True) -> List[Message]:
        """Get context with entity information"""
        context = []
        
        # Add entity summary if requested
        if include_entities and self.entities:
            entity_summary = self._build_entity_summary()
            context.append(Message(
                role=MessageRole.SYSTEM,
                content=f"Known entities: {entity_summary}",
                metadata={'type': 'entity_summary'}
            ))
        
        # Add recent messages
        context.extend(self.messages[-self.max_recent:])
        
        return context
    
    def get_entity_info(self, entity: str) -> Optional[Dict[str, Any]]:
        """Get information about specific entity"""
        return self.entities.get(entity)
    
    def get_all_entities(self) -> Dict[str, Dict[str, Any]]:
        """Get all tracked entities"""
        return self.entities.copy()
    
    def clear(self) -> None:
        """Clear memory and entities"""
        self.messages = []
        self.entities = {}
    
    def _build_entity_summary(self) -> str:
        """Build summary of entities"""
        summaries = []
        
        for entity, info in self.entities.items():
            mentions = info['mentions']
            summaries.append(f"{entity} (mentioned {mentions}x)")
        
        return ", ".join(summaries[:10])  # Top 10 entities
    
    @staticmethod
    def _simple_entity_extractor(text: str) -> Dict[str, Dict[str, Any]]:
        """Simple entity extraction (replace with NER)"""
        entities = {}
        
        # Very simple: extract capitalized words as potential entities
        words = text.split()
        
        for word in words:
            if word and word[0].isupper() and len(word) > 2:
                # Remove punctuation
                clean_word = word.strip('.,!?;:')
                
                if clean_word:
                    entities[clean_word] = {
                        'type': 'unknown',
                        'context': text[:100]
                    }
        
        return entities


class HybridMemory(MemoryStrategyBase):
    """
    Hybrid memory combining multiple strategies.
    
    Features:
    - Buffer for recent messages
    - Summary for old messages
    - Vector search for relevant context
    - Entity tracking
    """
    
    def __init__(
        self,
        max_recent: int = 10,
        summary_threshold: int = 50,
        enable_vector: bool = False,
        enable_entities: bool = False
    ):
        self.buffer = SlidingWindowBuffer(window_size=max_recent)
        self.summary = SummaryMemory(max_recent=max_recent, summary_threshold=summary_threshold)
        
        self.enable_vector = enable_vector
        self.enable_entities = enable_entities
        
        if enable_vector:
            self.vector = VectorMemory(max_context_messages=max_recent)
        
        if enable_entities:
            self.entity = EntityMemory(max_recent=max_recent)
    
    def add_message(self, message: Message) -> None:
        """Add message to all enabled strategies"""
        self.buffer.add(message)
        self.summary.add_message(message)
        
        if self.enable_vector:
            self.vector.add_message(message)
        
        if self.enable_entities:
            self.entity.add_message(message)
    
    def get_context(
        self,
        use_summary: bool = True,
        query: Optional[str] = None
    ) -> List[Message]:
        """Get context from multiple strategies"""
        if use_summary:
            # Use summary for long conversations
            return self.summary.get_context()
        elif query and self.enable_vector:
            # Use vector search if query provided
            return self.vector.get_context(query)
        else:
            # Use buffer for recent messages
            return self.buffer.get_all()
    
    def get_entities(self) -> Dict[str, Dict[str, Any]]:
        """Get tracked entities"""
        if self.enable_entities:
            return self.entity.get_all_entities()
        return {}
    
    def search_similar(self, query: str, top_k: int = 5) -> List[Message]:
        """Search for similar messages"""
        if self.enable_vector:
            return self.vector.search(query, top_k)
        return []
    
    def clear(self) -> None:
        """Clear all strategies"""
        self.buffer.clear()
        self.summary.clear()
        
        if self.enable_vector:
            self.vector.clear()
        
        if self.enable_entities:
            self.entity.clear()
