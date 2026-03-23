"""
🌊 Streaming Response Generator
Real-time token-by-token streaming for LLM responses, RAG queries, and multi-agent conversations

Based on: Oshin M. Learning LangChain 2025 (Streaming patterns)

Integration: PII Detection + Audit Logging for real-time stream security
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Any, Optional, Callable, AsyncIterator, Union, Literal
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import deque
import uuid

try:
    from .pii_detection import PIIDetector, RedactionStrategy
except ImportError:
    class PIIDetector:
        pass
    class RedactionStrategy:
        pass

try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    class AuditTrail:
        pass
    class EventType:
        pass

logger = logging.getLogger(__name__)


class StreamType(Enum):
    """Type of streaming content"""
    TOKEN = "token"                    # Individual tokens
    CHUNK = "chunk"                    # Text chunks
    EVENT = "event"                    # Discrete events
    PROGRESS = "progress"              # Progress updates
    AGENT_MESSAGE = "agent_message"    # Multi-agent messages
    TOOL_CALL = "tool_call"           # Tool execution updates
    ERROR = "error"                    # Error messages
    METADATA = "metadata"              # Metadata updates


class StreamStatus(Enum):
    """Status of streaming operation"""
    STARTING = "starting"
    STREAMING = "streaming"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class StreamEvent:
    """A single streaming event"""
    event_id: str
    stream_type: StreamType
    content: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    sequence_number: int = 0
    is_final: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "event_id": self.event_id,
            "stream_type": self.stream_type.value,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "sequence_number": self.sequence_number,
            "is_final": self.is_final
        }
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict())


@dataclass
class StreamStats:
    """Statistics for a streaming session"""
    stream_id: str
    total_events: int = 0
    total_tokens: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_seconds: float = 0.0
    tokens_per_second: float = 0.0
    errors_count: int = 0
    status: StreamStatus = StreamStatus.STARTING
    
    def update_completion(self) -> None:
        """Update stats on stream completion"""
        if self.start_time and not self.end_time:
            self.end_time = datetime.now()
            self.duration_seconds = (self.end_time - self.start_time).total_seconds()
            if self.duration_seconds > 0:
                self.tokens_per_second = self.total_tokens / self.duration_seconds
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "stream_id": self.stream_id,
            "total_events": self.total_events,
            "total_tokens": self.total_tokens,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self.duration_seconds,
            "tokens_per_second": self.tokens_per_second,
            "errors_count": self.errors_count,
            "status": self.status.value
        }


class StreamBuffer:
    """Buffer for managing streaming content"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.buffer: deque = deque(maxlen=max_size)
        self.complete_content: List[Any] = []
        
    def add(self, content: Any) -> None:
        """Add content to buffer"""
        self.buffer.append(content)
        self.complete_content.append(content)
    
    def get_recent(self, n: int = 10) -> List[Any]:
        """Get n most recent items"""
        return list(self.buffer)[-n:]
    
    def get_all(self) -> List[Any]:
        """Get all buffered content"""
        return self.complete_content.copy()
    
    def get_text(self) -> str:
        """Get all content as concatenated text"""
        return "".join(str(item) for item in self.complete_content)
    
    def clear(self) -> None:
        """Clear buffer"""
        self.buffer.clear()
        self.complete_content.clear()


class TokenStreamHandler:
    """
    Handles token-by-token streaming from LLM responses
    
    Features:
    - Real-time token emission
    - Buffering for network efficiency
    - Backpressure handling
    - Token counting
    """
    
    def __init__(
        self,
        stream_id: Optional[str] = None,
        buffer_size: int = 5,  # Emit every N tokens
        callback: Optional[Callable[[StreamEvent], None]] = None,
        enable_pii_detection: bool = True,
        enable_audit: bool = True
    ):
        self.stream_id = stream_id or str(uuid.uuid4())
        self.buffer_size = buffer_size
        self.callback = callback
        self.enable_pii_detection = enable_pii_detection
        self.enable_audit = enable_audit
        
        self.stats = StreamStats(stream_id=self.stream_id)
        self.buffer = StreamBuffer()
        self.token_buffer: List[str] = []
        self.sequence_number = 0
        
        # Security components
        self.pii_detector = PIIDetector() if enable_pii_detection else None
        self.audit = AuditTrail() if enable_audit else None
        
    async def stream_tokens(
        self,
        tokens: AsyncIterator[str]
    ) -> AsyncIterator[StreamEvent]:
        """
        Stream tokens with buffering
        
        Args:
            tokens: Async iterator of token strings
            
        Yields:
            StreamEvent for each token or buffer flush
        """
        self.stats.start_time = datetime.now()
        self.stats.status = StreamStatus.STREAMING
        
        # Audit stream start
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.LLM_CALL,
                component="streaming_handlers",
                details={
                    "action": "stream_start",
                    "stream_id": self.stream_id,
                    "stream_type": "token",
                    "buffer_size": self.buffer_size
                }
            )
        
        try:
            accumulated_text = ""
            async for token in tokens:
                self.token_buffer.append(token)
                self.buffer.add(token)
                self.stats.total_tokens += 1
                accumulated_text += token
                
                # Emit when buffer is full
                if len(self.token_buffer) >= self.buffer_size:
                    chunk_text = "".join(self.token_buffer)
                    
                    # PII detection on chunk
                    pii_found = False
                    if self.enable_pii_detection:
                        pii_result = self.pii_detector.detect(chunk_text)
                        pii_found = len(pii_result.findings) > 0
                        
                        if pii_found and self.enable_audit:
                            self.audit.log_event(
                                event_type=EventType.PII_DETECTED,
                                component="streaming_handlers",
                                details={
                                    "stream_id": self.stream_id,
                                    "pii_types": [f.pii_type.value for f in pii_result.findings],
                                    "chunk_length": len(chunk_text)
                                }
                            )
                    
                    event = self._create_event(chunk_text, is_final=False)
                    self.token_buffer.clear()
                    
                    if self.callback:
                        await self._call_callback(event)
                    
                    yield event
            
            # Emit remaining tokens
            if self.token_buffer:
                chunk_text = "".join(self.token_buffer)
                
                # Final PII check
                if self.enable_pii_detection:
                    pii_result = self.pii_detector.detect(chunk_text)
                    if len(pii_result.findings) > 0 and self.enable_audit:
                        self.audit.log_event(
                            event_type=EventType.PII_DETECTED,
                            component="streaming_handlers",
                            details={
                                "stream_id": self.stream_id,
                                "pii_types": [f.pii_type.value for f in pii_result.findings],
                                "is_final": True
                            }
                        )
                
                event = self._create_event(chunk_text, is_final=True)
                self.token_buffer.clear()
                
                if self.callback:
                    await self._call_callback(event)
                
                yield event
            
            self.stats.status = StreamStatus.COMPLETED
            self.stats.update_completion()
            
            # Audit stream completion with final PII check
            if self.enable_audit:
                final_pii_result = self.pii_detector.detect(accumulated_text) if self.enable_pii_detection else None
                self.audit.log_event(
                    event_type=EventType.COMPLETION,
                    component="streaming_handlers",
                    details={
                        "action": "stream_complete",
                        "stream_id": self.stream_id,
                        "total_tokens": self.stats.total_tokens,
                        "duration_seconds": self.stats.duration_seconds,
                        "pii_found": len(final_pii_result.findings) > 0 if final_pii_result else False,
                        "total_length": len(accumulated_text)
                    }
                )
            
        except Exception as e:
            logger.error(f"Token streaming error: {e}")
            self.stats.status = StreamStatus.FAILED
            self.stats.errors_count += 1
            
            # Audit error
            if self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.ERROR,
                    component="streaming_handlers",
                    details={
                        "action": "stream_error",
                        "stream_id": self.stream_id,
                        "error": str(e)
                    }
                )
            
            error_event = StreamEvent(
                event_id=str(uuid.uuid4()),
                stream_type=StreamType.ERROR,
                content=str(e),
                sequence_number=self.sequence_number,
                is_final=True
            )
            
            if self.callback:
                await self._call_callback(error_event)
            
            yield error_event
            raise
    
    def _create_event(self, content: str, is_final: bool = False) -> StreamEvent:
        """Create a stream event"""
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.TOKEN,
            content=content,
            sequence_number=self.sequence_number,
            is_final=is_final,
            metadata={
                "stream_id": self.stream_id,
                "total_tokens": self.stats.total_tokens
            }
        )
        self.sequence_number += 1
        self.stats.total_events += 1
        return event
    
    async def _call_callback(self, event: StreamEvent) -> None:
        """Call callback function"""
        try:
            if asyncio.iscoroutinefunction(self.callback):
                await self.callback(event)
            else:
                self.callback(event)
        except Exception as e:
            logger.error(f"Callback error: {e}")
    
    def get_stats(self) -> StreamStats:
        """Get streaming statistics"""
        return self.stats
    
    def get_complete_text(self) -> str:
        """Get complete streamed text"""
        return self.buffer.get_text()


class ProgressStreamHandler:
    """
    Handles progress updates for long-running operations
    
    Use cases:
    - RAG retrieval progress
    - Document processing
    - Multi-step agent workflows
    """
    
    def __init__(
        self,
        stream_id: Optional[str] = None,
        total_steps: Optional[int] = None,
        callback: Optional[Callable[[StreamEvent], None]] = None
    ):
        self.stream_id = stream_id or str(uuid.uuid4())
        self.total_steps = total_steps
        self.callback = callback
        
        self.current_step = 0
        self.sequence_number = 0
        self.stats = StreamStats(stream_id=self.stream_id)
        
    async def emit_progress(
        self,
        step: int,
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> StreamEvent:
        """Emit a progress update"""
        self.current_step = step
        
        progress_data = {
            "step": step,
            "total_steps": self.total_steps,
            "percentage": (step / self.total_steps * 100) if self.total_steps else None,
            "description": description
        }
        
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.PROGRESS,
            content=progress_data,
            metadata=metadata or {},
            sequence_number=self.sequence_number,
            is_final=(step == self.total_steps) if self.total_steps else False
        )
        
        self.sequence_number += 1
        self.stats.total_events += 1
        
        if self.callback:
            await self._call_callback(event)
        
        return event
    
    async def _call_callback(self, event: StreamEvent) -> None:
        """Call callback function"""
        try:
            if asyncio.iscoroutinefunction(self.callback):
                await self.callback(event)
            else:
                self.callback(event)
        except Exception as e:
            logger.error(f"Callback error: {e}")


class MultiAgentStreamHandler:
    """
    Handles streaming from multiple agents in real-time
    
    Features:
    - Multi-agent message streaming
    - Agent identification
    - Conversation threading
    - Concurrent agent streams
    """
    
    def __init__(
        self,
        stream_id: Optional[str] = None,
        callback: Optional[Callable[[StreamEvent], None]] = None,
        enable_pii_detection: bool = True,
        enable_audit: bool = True
    ):
        self.stream_id = stream_id or str(uuid.uuid4())
        self.callback = callback
        self.enable_pii_detection = enable_pii_detection
        self.enable_audit = enable_audit
        
        self.stats = StreamStats(stream_id=self.stream_id)
        self.agent_buffers: Dict[str, StreamBuffer] = {}
        self.sequence_number = 0
        
        # Security components
        self.pii_detector = PIIDetector() if enable_pii_detection else None
        self.audit = AuditTrail() if enable_audit else None
        
    async def emit_agent_message(
        self,
        agent_id: str,
        agent_role: str,
        message: str,
        message_type: str = "response",
        metadata: Optional[Dict[str, Any]] = None
    ) -> StreamEvent:
        """Emit a message from an agent"""
        
        # Ensure buffer exists for agent
        if agent_id not in self.agent_buffers:
            self.agent_buffers[agent_id] = StreamBuffer()
        
        self.agent_buffers[agent_id].add(message)
        
        # PII detection on agent message
        pii_found = False
        if self.enable_pii_detection and isinstance(message, str):
            pii_result = self.pii_detector.detect(message)
            pii_found = len(pii_result.findings) > 0
            
            if pii_found and self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.PII_DETECTED,
                    component="streaming_handlers",
                    details={
                        "stream_id": self.stream_id,
                        "agent_id": agent_id,
                        "agent_role": agent_role,
                        "pii_types": [f.pii_type.value for f in pii_result.findings],
                        "message_type": message_type
                    }
                )
        
        # Audit agent message
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.LLM_CALL,
                component="streaming_handlers",
                details={
                    "action": "agent_message",
                    "stream_id": self.stream_id,
                    "agent_id": agent_id,
                    "agent_role": agent_role,
                    "message_type": message_type,
                    "message_length": len(message),
                    "pii_found": pii_found
                }
            )
        
        message_data = {
            "agent_id": agent_id,
            "agent_role": agent_role,
            "message": message,
            "message_type": message_type
        }
        
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.AGENT_MESSAGE,
            content=message_data,
            metadata=metadata or {},
            sequence_number=self.sequence_number
        )
        
        self.sequence_number += 1
        self.stats.total_events += 1
        
        if self.callback:
            await self._call_callback(event)
        
        return event
    
    async def stream_agent_conversation(
        self,
        agent_messages: AsyncIterator[Dict[str, Any]]
    ) -> AsyncIterator[StreamEvent]:
        """Stream a conversation between multiple agents"""
        
        self.stats.start_time = datetime.now()
        self.stats.status = StreamStatus.STREAMING
        
        try:
            async for msg_data in agent_messages:
                event = await self.emit_agent_message(
                    agent_id=msg_data["agent_id"],
                    agent_role=msg_data["agent_role"],
                    message=msg_data["message"],
                    message_type=msg_data.get("message_type", "response"),
                    metadata=msg_data.get("metadata")
                )
                yield event
            
            self.stats.status = StreamStatus.COMPLETED
            self.stats.update_completion()
            
        except Exception as e:
            logger.error(f"Agent conversation streaming error: {e}")
            self.stats.status = StreamStatus.FAILED
            self.stats.errors_count += 1
            raise
    
    async def _call_callback(self, event: StreamEvent) -> None:
        """Call callback function"""
        try:
            if asyncio.iscoroutinefunction(self.callback):
                await self.callback(event)
            else:
                self.callback(event)
        except Exception as e:
            logger.error(f"Callback error: {e}")
    
    def get_agent_history(self, agent_id: str) -> List[str]:
        """Get message history for a specific agent"""
        if agent_id in self.agent_buffers:
            return self.agent_buffers[agent_id].get_all()
        return []
    
    def get_conversation_transcript(self) -> str:
        """Get complete conversation transcript"""
        transcript = []
        for agent_id, buffer in self.agent_buffers.items():
            messages = buffer.get_all()
            for msg in messages:
                transcript.append(f"{agent_id}: {msg}")
        return "\n".join(transcript)


class RAGStreamHandler:
    """
    Handles streaming for RAG (Retrieval-Augmented Generation) operations
    
    Features:
    - Document retrieval progress
    - Chunk processing updates
    - Generation streaming
    - Source attribution
    """
    
    def __init__(
        self,
        stream_id: Optional[str] = None,
        callback: Optional[Callable[[StreamEvent], None]] = None,
        enable_pii_detection: bool = True,
        enable_audit: bool = True
    ):
        self.stream_id = stream_id or str(uuid.uuid4())
        self.callback = callback
        self.enable_pii_detection = enable_pii_detection
        self.enable_audit = enable_audit
        
        self.stats = StreamStats(stream_id=self.stream_id)
        self.sequence_number = 0
        self.retrieved_chunks: List[Dict[str, Any]] = []
        
        # Security components
        self.pii_detector = PIIDetector() if enable_pii_detection else None
        self.audit = AuditTrail() if enable_audit else None
        
    async def emit_retrieval_progress(
        self,
        phase: Literal["searching", "retrieving", "ranking", "generating"],
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> StreamEvent:
        """Emit RAG retrieval progress"""
        
        progress_data = {
            "phase": phase,
            "description": description,
            "chunks_retrieved": len(self.retrieved_chunks)
        }
        
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.PROGRESS,
            content=progress_data,
            metadata=metadata or {},
            sequence_number=self.sequence_number
        )
        
        self.sequence_number += 1
        self.stats.total_events += 1
        
        if self.callback:
            await self._call_callback(event)
        
        return event
    
    async def emit_retrieved_chunk(
        self,
        chunk_text: str,
        source: str,
        relevance_score: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> StreamEvent:
        """Emit a retrieved document chunk"""
        
        # PII detection on retrieved chunk
        pii_found = False
        if self.enable_pii_detection and isinstance(chunk_text, str):
            pii_result = self.pii_detector.detect(chunk_text)
            pii_found = len(pii_result.findings) > 0
            
            if pii_found and self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.PII_DETECTED,
                    component="streaming_handlers",
                    details={
                        "stream_id": self.stream_id,
                        "source": source,
                        "pii_types": [f.pii_type.value for f in pii_result.findings],
                        "chunk_index": len(self.retrieved_chunks),
                        "relevance_score": relevance_score
                    }
                )
        
        chunk_data = {
            "chunk_text": chunk_text,
            "source": source,
            "relevance_score": relevance_score,
            "chunk_index": len(self.retrieved_chunks)
        }
        
        self.retrieved_chunks.append(chunk_data)
        
        # Audit chunk retrieval
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.LLM_CALL,
                component="streaming_handlers",
                details={
                    "action": "chunk_retrieved",
                    "stream_id": self.stream_id,
                    "source": source,
                    "relevance_score": relevance_score,
                    "chunk_length": len(chunk_text),
                    "pii_found": pii_found
                }
            )
        
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.CHUNK,
            content=chunk_data,
            metadata=metadata or {},
            sequence_number=self.sequence_number
        )
        
        self.sequence_number += 1
        self.stats.total_events += 1
        
        if self.callback:
            await self._call_callback(event)
        
        return event
    
    async def stream_rag_pipeline(
        self,
        query: str,
        retrieval_iterator: AsyncIterator[Dict[str, Any]],
        generation_iterator: AsyncIterator[str]
    ) -> AsyncIterator[StreamEvent]:
        """
        Stream complete RAG pipeline
        
        1. Retrieval phase (emit chunks as they're retrieved)
        2. Generation phase (stream tokens)
        """
        
        self.stats.start_time = datetime.now()
        self.stats.status = StreamStatus.STREAMING
        
        try:
            # Phase 1: Retrieval
            yield await self.emit_retrieval_progress(
                "searching",
                f"Searching for relevant chunks for query: {query[:50]}..."
            )
            
            async for chunk_data in retrieval_iterator:
                event = await self.emit_retrieved_chunk(
                    chunk_text=chunk_data["text"],
                    source=chunk_data["source"],
                    relevance_score=chunk_data["score"],
                    metadata=chunk_data.get("metadata")
                )
                yield event
            
            yield await self.emit_retrieval_progress(
                "generating",
                f"Retrieved {len(self.retrieved_chunks)} chunks. Generating response..."
            )
            
            # Phase 2: Generation
            token_handler = TokenStreamHandler(
                stream_id=f"{self.stream_id}_generation"
            )
            
            async for token_event in token_handler.stream_tokens(generation_iterator):
                yield token_event
            
            self.stats.status = StreamStatus.COMPLETED
            self.stats.update_completion()
            
        except Exception as e:
            logger.error(f"RAG streaming error: {e}")
            self.stats.status = StreamStatus.FAILED
            self.stats.errors_count += 1
            raise
    
    async def _call_callback(self, event: StreamEvent) -> None:
        """Call callback function"""
        try:
            if asyncio.iscoroutinefunction(self.callback):
                await self.callback(event)
            else:
                self.callback(event)
        except Exception as e:
            logger.error(f"Callback error: {e}")


class ToolExecutionStreamHandler:
    """
    Handles streaming for tool execution updates
    
    Features:
    - Tool call notifications
    - Real-time execution progress
    - Result streaming
    """
    
    def __init__(
        self,
        stream_id: Optional[str] = None,
        callback: Optional[Callable[[StreamEvent], None]] = None,
        enable_pii_detection: bool = True,
        enable_audit: bool = True
    ):
        self.stream_id = stream_id or str(uuid.uuid4())
        self.callback = callback
        self.enable_pii_detection = enable_pii_detection
        self.enable_audit = enable_audit
        
        self.stats = StreamStats(stream_id=self.stream_id)
        self.sequence_number = 0
        self.tool_executions: List[Dict[str, Any]] = []
        
        # Security components
        self.pii_detector = PIIDetector() if enable_pii_detection else None
        self.audit = AuditTrail() if enable_audit else None
        
    async def emit_tool_call(
        self,
        tool_name: str,
        tool_args: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> StreamEvent:
        """Emit tool call start event"""
        
        tool_data = {
            "tool_name": tool_name,
            "tool_args": tool_args,
            "status": "executing",
            "execution_id": str(uuid.uuid4())
        }
        
        self.tool_executions.append(tool_data)
        
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.TOOL_CALL,
            content=tool_data,
            metadata=metadata or {},
            sequence_number=self.sequence_number
        )
        
        self.sequence_number += 1
        self.stats.total_events += 1
        
        if self.callback:
            await self._call_callback(event)
        
        return event
    
    async def emit_tool_result(
        self,
        tool_name: str,
        result: Any,
        success: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> StreamEvent:
        """Emit tool execution result"""
        
        # PII detection on tool result
        pii_found = False
        if self.enable_pii_detection and isinstance(result, str):
            pii_result = self.pii_detector.detect(result)
            pii_found = len(pii_result.findings) > 0
            
            if pii_found and self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.PII_DETECTED,
                    component="streaming_handlers",
                    details={
                        "stream_id": self.stream_id,
                        "tool_name": tool_name,
                        "pii_types": [f.pii_type.value for f in pii_result.findings],
                        "success": success
                    }
                )
        
        # Audit tool execution
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.COMPLETION if success else EventType.ERROR,
                component="streaming_handlers",
                details={
                    "action": "tool_result",
                    "stream_id": self.stream_id,
                    "tool_name": tool_name,
                    "success": success,
                    "result_length": len(str(result)),
                    "pii_found": pii_found
                }
            )
        
        result_data = {
            "tool_name": tool_name,
            "result": result,
            "success": success,
            "status": "completed" if success else "failed"
        }
        
        event = StreamEvent(
            event_id=str(uuid.uuid4()),
            stream_type=StreamType.TOOL_CALL,
            content=result_data,
            metadata=metadata or {},
            sequence_number=self.sequence_number
        )
        
        self.sequence_number += 1
        self.stats.total_events += 1
        
        if self.callback:
            await self._call_callback(event)
        
        return event
    
    async def _call_callback(self, event: StreamEvent) -> None:
        """Call callback function"""
        try:
            if asyncio.iscoroutinefunction(self.callback):
                await self.callback(event)
            else:
                self.callback(event)
        except Exception as e:
            logger.error(f"Callback error: {e}")


# Helper functions for common streaming patterns

async def simulate_token_stream(text: str, delay: float = 0.05) -> AsyncIterator[str]:
    """
    Simulate token-by-token streaming (for testing)
    
    Args:
        text: Text to stream
        delay: Delay between tokens in seconds
    """
    words = text.split()
    for word in words:
        await asyncio.sleep(delay)
        yield word + " "


async def simulate_agent_conversation(
    agents: List[Dict[str, str]],
    messages_per_agent: int = 3
) -> AsyncIterator[Dict[str, Any]]:
    """
    Simulate multi-agent conversation (for testing)
    
    Args:
        agents: List of agent dicts with 'id' and 'role'
        messages_per_agent: Number of messages each agent sends
    """
    for i in range(messages_per_agent):
        for agent in agents:
            await asyncio.sleep(0.1)
            yield {
                "agent_id": agent["id"],
                "agent_role": agent["role"],
                "message": f"Message {i+1} from {agent['role']}",
                "message_type": "response"
            }


async def simulate_rag_retrieval(num_chunks: int = 5) -> AsyncIterator[Dict[str, Any]]:
    """Simulate RAG chunk retrieval (for testing)"""
    for i in range(num_chunks):
        await asyncio.sleep(0.1)
        yield {
            "text": f"Retrieved chunk {i+1} with relevant content...",
            "source": f"document_{i+1}.pdf",
            "score": 0.9 - (i * 0.1),
            "metadata": {"page": i+1}
        }


if __name__ == "__main__":
    # Example usage
    async def main():
        print("=" * 80)
        print("STREAMING HANDLERS - EXAMPLES")
        print("=" * 80)
        
        # Example 1: Token streaming
        print("\n1. Token Streaming:")
        print("-" * 40)
        
        token_handler = TokenStreamHandler(buffer_size=3)
        text = "This is a simulated streaming response from an LLM model."
        token_stream = simulate_token_stream(text, delay=0.05)
        
        async for event in token_handler.stream_tokens(token_stream):
            print(f"  [{event.sequence_number}] {event.content}")
        
        print(f"\n  Stats: {token_handler.get_stats().total_tokens} tokens in "
              f"{token_handler.get_stats().duration_seconds:.2f}s")
        
        # Example 2: Progress streaming
        print("\n2. Progress Streaming:")
        print("-" * 40)
        
        progress_handler = ProgressStreamHandler(total_steps=5)
        
        for step in range(1, 6):
            event = await progress_handler.emit_progress(
                step, f"Processing step {step}/5"
            )
            print(f"  {event.content['description']} - "
                  f"{event.content['percentage']:.0f}%")
            await asyncio.sleep(0.2)
        
        # Example 3: Multi-agent streaming
        print("\n3. Multi-Agent Streaming:")
        print("-" * 40)
        
        agent_handler = MultiAgentStreamHandler()
        agents = [
            {"id": "agent_1", "role": "evidence_collector"},
            {"id": "agent_2", "role": "timeline_analyst"}
        ]
        
        conversation = simulate_agent_conversation(agents, messages_per_agent=2)
        
        async for event in agent_handler.stream_agent_conversation(conversation):
            msg = event.content
            print(f"  [{msg['agent_role']}]: {msg['message']}")
        
        print("\n✅ All streaming examples completed!")
    
    asyncio.run(main())
