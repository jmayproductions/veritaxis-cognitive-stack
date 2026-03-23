"""
MemoryBus - Central Memory Transport Layer

Unified message bus for memory operations across all memory types.
Provides async message passing, priority queues, and event-driven architecture.
"""

import asyncio
from collections import deque, defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable, Set
from enum import Enum
import logging

from .schemas import (
    MemoryBusMessage,
    MemoryType,
    MemoryEntry,
    MemoryStats,
)


class MessagePriority(int, Enum):
    """Message priority levels."""
    CRITICAL = 1
    HIGH = 3
    NORMAL = 5
    LOW = 7
    BACKGROUND = 9


class MemoryBus:
    """
    Central transport layer for memory operations.
    
    Features:
    - Async message passing
    - Priority-based routing
    - Publisher/subscriber pattern
    - Message queuing and buffering
    - Dead letter queue
    - Message persistence (optional)
    - Cross-module synchronization
    
    Architecture:
    - All memory operations flow through the bus
    - Decouples memory types from consumers
    - Enables monitoring and auditing
    - Supports replay and debugging
    """
    
    def __init__(
        self,
        max_queue_size: int = 10000,
        enable_persistence: bool = False,
        dead_letter_retention: int = 1000,
    ):
        """
        Initialize memory bus.
        
        Args:
            max_queue_size: Maximum messages per priority queue
            enable_persistence: Persist messages to disk
            dead_letter_retention: Max dead letter messages
        """
        self._max_queue_size = max_queue_size
        self._enable_persistence = enable_persistence
        self._dead_letter_retention = dead_letter_retention
        
        # Priority queues for each memory operation type
        self._queues: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_queue_size))
        
        # Subscribers by operation type
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        
        # Dead letter queue for failed messages
        self._dead_letters: deque = deque(maxlen=dead_letter_retention)
        
        # Message tracking
        self._in_flight: Dict[str, MemoryBusMessage] = {}
        self._completed: deque = deque(maxlen=1000)
        
        # Statistics
        self._stats = {
            "messages_sent": 0,
            "messages_delivered": 0,
            "messages_failed": 0,
            "messages_in_flight": 0,
        }
        
        # Locks
        self._lock = asyncio.Lock()
        self._running = False
        self._workers: List[asyncio.Task] = []
        
        self._logger = logging.getLogger(__name__)
    
    async def start(self, num_workers: int = 4) -> None:
        """
        Start the memory bus workers.
        
        Args:
            num_workers: Number of worker tasks
        """
        if self._running:
            return
        
        self._running = True
        
        # Start worker tasks
        for i in range(num_workers):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self._workers.append(worker)
        
        self._logger.info(f"MemoryBus started with {num_workers} workers")
    
    async def stop(self) -> None:
        """Stop the memory bus and workers."""
        self._running = False
        
        # Cancel all workers
        for worker in self._workers:
            worker.cancel()
        
        # Wait for workers to finish
        await asyncio.gather(*self._workers, return_exceptions=True)
        
        self._workers.clear()
        self._logger.info("MemoryBus stopped")
    
    async def publish(
        self,
        operation: str,
        memory_type: MemoryType,
        payload: Dict[str, Any],
        priority: int = MessagePriority.NORMAL,
        source: str = "unknown",
        target: Optional[str] = None,
    ) -> str:
        """
        Publish a message to the bus.
        
        Args:
            operation: Operation type (store, retrieve, update, delete, etc.)
            memory_type: Target memory type
            payload: Message payload
            priority: Message priority (1-10, lower = higher priority)
            source: Message source
            target: Optional target module
            
        Returns:
            Message ID
        """
        message = MemoryBusMessage(
            operation=operation,
            memory_type=memory_type,
            payload=payload,
            priority=priority,
            source=source,
            target=target,
        )
        
        async with self._lock:
            # Add to appropriate queue based on priority
            queue_key = f"{operation}:{priority}"
            self._queues[queue_key].append(message)
            
            # Track in-flight
            self._in_flight[message.message_id] = message
            
            # Update stats
            self._stats["messages_sent"] += 1
            self._stats["messages_in_flight"] = len(self._in_flight)
        
        self._logger.debug(f"Published message {message.message_id} [{operation}]")
        
        return message.message_id
    
    async def subscribe(
        self,
        operation: str,
        handler: Callable[[MemoryBusMessage], Any],
    ) -> None:
        """
        Subscribe to messages for an operation.
        
        Args:
            operation: Operation type to subscribe to
            handler: Async callback function
        """
        async with self._lock:
            self._subscribers[operation].append(handler)
        
        self._logger.debug(f"Subscribed handler to operation: {operation}")
    
    async def unsubscribe(
        self,
        operation: str,
        handler: Callable[[MemoryBusMessage], Any],
    ) -> None:
        """
        Unsubscribe from operation messages.
        
        Args:
            operation: Operation type
            handler: Handler to remove
        """
        async with self._lock:
            if handler in self._subscribers[operation]:
                self._subscribers[operation].remove(handler)
    
    async def _worker(self, worker_id: str) -> None:
        """
        Worker task that processes messages from queues.
        
        Args:
            worker_id: Worker identifier
        """
        self._logger.debug(f"Worker {worker_id} started")
        
        while self._running:
            try:
                # Get next message from queues (priority order)
                message = await self._get_next_message()
                
                if message is None:
                    await asyncio.sleep(0.1)  # No messages, wait
                    continue
                
                # Process message
                await self._process_message(message, worker_id)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Worker {worker_id} error: {e}")
                await asyncio.sleep(1)
        
        self._logger.debug(f"Worker {worker_id} stopped")
    
    async def _get_next_message(self) -> Optional[MemoryBusMessage]:
        """Get next message from queues (priority order)."""
        async with self._lock:
            # Check queues in priority order (1-10)
            for priority in range(1, 11):
                for operation in list(self._subscribers.keys()):
                    queue_key = f"{operation}:{priority}"
                    if queue_key in self._queues and self._queues[queue_key]:
                        return self._queues[queue_key].popleft()
            
            return None
    
    async def _process_message(
        self,
        message: MemoryBusMessage,
        worker_id: str,
    ) -> None:
        """
        Process a message by calling subscribers.
        
        Args:
            message: Message to process
            worker_id: Worker processing the message
        """
        operation = message.operation
        
        # Check TTL
        age = (datetime.utcnow() - message.timestamp).total_seconds()
        if age > message.ttl_seconds:
            self._logger.warning(f"Message {message.message_id} expired (age: {age}s)")
            await self._move_to_dead_letter(message, "expired")
            return
        
        # Get subscribers for this operation
        handlers = self._subscribers.get(operation, [])
        
        if not handlers:
            self._logger.warning(f"No handlers for operation: {operation}")
            await self._move_to_dead_letter(message, "no_handlers")
            return
        
        # Call all handlers
        success = True
        for handler in handlers:
            try:
                result = handler(message)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                self._logger.error(f"Handler error for {message.message_id}: {e}")
                success = False
        
        # Update tracking
        async with self._lock:
            if message.message_id in self._in_flight:
                del self._in_flight[message.message_id]
            
            if success:
                self._completed.append(message)
                self._stats["messages_delivered"] += 1
            else:
                await self._move_to_dead_letter(message, "handler_error")
                self._stats["messages_failed"] += 1
            
            self._stats["messages_in_flight"] = len(self._in_flight)
    
    async def _move_to_dead_letter(
        self,
        message: MemoryBusMessage,
        reason: str,
    ) -> None:
        """
        Move message to dead letter queue.
        
        Args:
            message: Failed message
            reason: Failure reason
        """
        message.payload["dead_letter_reason"] = reason
        message.payload["dead_letter_time"] = datetime.utcnow().isoformat()
        
        self._dead_letters.append(message)
        self._logger.warning(f"Message {message.message_id} -> dead letter ({reason})")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get bus statistics."""
        async with self._lock:
            queue_sizes = {
                key: len(queue) for key, queue in self._queues.items()
            }
            
            return {
                **self._stats,
                "queue_sizes": queue_sizes,
                "dead_letter_count": len(self._dead_letters),
                "subscriber_count": sum(len(v) for v in self._subscribers.values()),
                "running": self._running,
                "worker_count": len(self._workers),
            }
    
    async def get_dead_letters(
        self,
        limit: int = 100,
    ) -> List[MemoryBusMessage]:
        """
        Get messages from dead letter queue.
        
        Args:
            limit: Maximum messages to return
            
        Returns:
            List of dead letter messages
        """
        async with self._lock:
            return list(self._dead_letters)[-limit:]
    
    async def replay_dead_letter(
        self,
        message_id: str,
    ) -> bool:
        """
        Replay a message from dead letter queue.
        
        Args:
            message_id: Message to replay
            
        Returns:
            True if message was found and replayed
        """
        async with self._lock:
            for i, message in enumerate(self._dead_letters):
                if message.message_id == message_id:
                    # Remove dead letter metadata
                    message.payload.pop("dead_letter_reason", None)
                    message.payload.pop("dead_letter_time", None)
                    
                    # Re-add to queue
                    queue_key = f"{message.operation}:{message.priority}"
                    self._queues[queue_key].append(message)
                    
                    # Remove from dead letters
                    del self._dead_letters[i]
                    
                    self._logger.info(f"Replayed message {message_id}")
                    return True
            
            return False
    
    async def clear_dead_letters(self) -> int:
        """
        Clear dead letter queue.
        
        Returns:
            Number of messages cleared
        """
        async with self._lock:
            count = len(self._dead_letters)
            self._dead_letters.clear()
            return count
