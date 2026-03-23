"""
Streaming Handlers

Handlers for real-time token streaming and chunk processing.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque
import time


@dataclass
class StreamBuffer:
    """Buffer for streaming data"""
    buffer_id: str
    max_size: int = 1000
    data: deque = field(default_factory=deque)
    
    def add(self, item: Any) -> None:
        """Add item to buffer"""
        if len(self.data) >= self.max_size:
            self.data.popleft()
        self.data.append(item)
    
    def get_all(self) -> List[Any]:
        """Get all buffered items"""
        return list(self.data)
    
    def get_recent(self, n: int) -> List[Any]:
        """Get n most recent items"""
        return list(self.data)[-n:] if n < len(self.data) else list(self.data)
    
    def clear(self) -> None:
        """Clear buffer"""
        self.data.clear()


@dataclass
class TokenStreamHandler:
    """Handler for streaming tokens"""
    handler_id: str
    buffer: StreamBuffer = field(default_factory=lambda: StreamBuffer("token_buffer"))
    on_token: Optional[Callable] = None
    
    # Statistics
    total_tokens: int = 0
    tokens_per_second: float = 0.0
    start_time: Optional[float] = None
    last_token_time: Optional[float] = None
    
    def handle_token(self, token: str) -> None:
        """Handle incoming token"""
        current_time = time.time()
        
        if self.start_time is None:
            self.start_time = current_time
        
        # Add to buffer
        self.buffer.add({
            'token': token,
            'timestamp': current_time,
            'position': self.total_tokens
        })
        
        # Update stats
        self.total_tokens += 1
        
        # Calculate tokens per second
        if self.start_time:
            elapsed = current_time - self.start_time
            if elapsed > 0:
                self.tokens_per_second = self.total_tokens / elapsed
        
        self.last_token_time = current_time
        
        # Call custom handler
        if self.on_token:
            self.on_token(token)
    
    def get_tokens(self, limit: Optional[int] = None) -> List[str]:
        """Get buffered tokens"""
        buffered = self.buffer.get_all() if limit is None else self.buffer.get_recent(limit)
        return [item['token'] for item in buffered]
    
    def get_text(self, limit: Optional[int] = None) -> str:
        """Get buffered tokens as text"""
        tokens = self.get_tokens(limit)
        return ''.join(tokens)
    
    def reset(self) -> None:
        """Reset handler state"""
        self.buffer.clear()
        self.total_tokens = 0
        self.tokens_per_second = 0.0
        self.start_time = None
        self.last_token_time = None


@dataclass
class ChunkProcessor:
    """Process streaming chunks of data"""
    processor_id: str
    chunk_size: int = 100
    chunks: List[List[Any]] = field(default_factory=list)
    current_chunk: List[Any] = field(default_factory=list)
    on_chunk_complete: Optional[Callable] = None
    
    # Statistics
    total_items: int = 0
    total_chunks: int = 0
    
    def add_item(self, item: Any) -> Optional[List[Any]]:
        """Add item to current chunk"""
        self.current_chunk.append(item)
        self.total_items += 1
        
        # Check if chunk is complete
        if len(self.current_chunk) >= self.chunk_size:
            return self.finalize_chunk()
        
        return None
    
    def finalize_chunk(self) -> List[Any]:
        """Finalize current chunk"""
        if not self.current_chunk:
            return []
        
        completed_chunk = self.current_chunk.copy()
        self.chunks.append(completed_chunk)
        self.total_chunks += 1
        
        # Call completion handler
        if self.on_chunk_complete:
            self.on_chunk_complete(completed_chunk)
        
        # Reset current chunk
        self.current_chunk = []
        
        return completed_chunk
    
    def get_all_chunks(self) -> List[List[Any]]:
        """Get all completed chunks"""
        return self.chunks
    
    def get_current_chunk(self) -> List[Any]:
        """Get current incomplete chunk"""
        return self.current_chunk


@dataclass
class StreamingHandler:
    """
    Comprehensive streaming handler.
    
    Features:
    - Token-by-token streaming
    - Chunk-based processing
    - Buffering and aggregation
    - Real-time statistics
    """
    handler_id: str
    token_handler: Optional[TokenStreamHandler] = None
    chunk_processor: Optional[ChunkProcessor] = None
    
    # Configuration
    enable_buffering: bool = True
    buffer_size: int = 1000
    chunk_size: int = 100
    
    # Callbacks
    on_stream_start: Optional[Callable] = None
    on_stream_end: Optional[Callable] = None
    on_data: Optional[Callable] = None
    
    # State
    is_streaming: bool = False
    stream_start_time: Optional[float] = None
    stream_end_time: Optional[float] = None
    
    def __post_init__(self):
        """Initialize handlers"""
        if self.token_handler is None:
            self.token_handler = TokenStreamHandler(
                handler_id=f"{self.handler_id}_tokens"
            )
        
        if self.chunk_processor is None:
            self.chunk_processor = ChunkProcessor(
                processor_id=f"{self.handler_id}_chunks",
                chunk_size=self.chunk_size
            )
    
    def start_stream(self) -> None:
        """Start streaming"""
        self.is_streaming = True
        self.stream_start_time = time.time()
        
        if self.on_stream_start:
            self.on_stream_start()
    
    def process_data(self, data: Any) -> None:
        """Process streaming data"""
        if not self.is_streaming:
            self.start_stream()
        
        # Handle token if string
        if isinstance(data, str) and self.token_handler:
            self.token_handler.handle_token(data)
        
        # Add to chunk processor
        if self.chunk_processor:
            self.chunk_processor.add_item(data)
        
        # Call data callback
        if self.on_data:
            self.on_data(data)
    
    def end_stream(self) -> Dict[str, Any]:
        """End streaming and return summary"""
        self.is_streaming = False
        self.stream_end_time = time.time()
        
        # Finalize any remaining chunk
        if self.chunk_processor:
            self.chunk_processor.finalize_chunk()
        
        # Calculate summary
        duration = 0.0
        if self.stream_start_time and self.stream_end_time:
            duration = self.stream_end_time - self.stream_start_time
        
        summary = {
            'duration': duration,
            'total_tokens': self.token_handler.total_tokens if self.token_handler else 0,
            'tokens_per_second': self.token_handler.tokens_per_second if self.token_handler else 0.0,
            'total_chunks': self.chunk_processor.total_chunks if self.chunk_processor else 0,
            'total_items': self.chunk_processor.total_items if self.chunk_processor else 0
        }
        
        if self.on_stream_end:
            self.on_stream_end(summary)
        
        return summary
    
    def get_streamed_text(self) -> str:
        """Get all streamed text"""
        if self.token_handler:
            return self.token_handler.get_text()
        return ""
    
    def reset(self) -> None:
        """Reset handler state"""
        if self.token_handler:
            self.token_handler.reset()
        
        if self.chunk_processor:
            self.chunk_processor.chunks = []
            self.chunk_processor.current_chunk = []
            self.chunk_processor.total_items = 0
            self.chunk_processor.total_chunks = 0
        
        self.is_streaming = False
        self.stream_start_time = None
        self.stream_end_time = None
