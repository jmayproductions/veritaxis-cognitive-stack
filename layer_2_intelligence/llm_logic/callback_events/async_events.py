"""
Async Event Handling

Asynchronous event processing and queueing.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque
from enum import Enum
import time


class EventQueuePriority(Enum):
    """Queue priority levels"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class EventQueue:
    """Queue for async event processing"""
    queue_id: str
    max_size: int = 10000
    events: deque = field(default_factory=deque)
    priority_queues: Dict[EventQueuePriority, deque] = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize priority queues"""
        for priority in EventQueuePriority:
            self.priority_queues[priority] = deque()
    
    def enqueue(
        self,
        event: Dict[str, Any],
        priority: EventQueuePriority = EventQueuePriority.NORMAL
    ) -> bool:
        """Add event to queue"""
        if len(self.events) >= self.max_size:
            return False
        
        # Add to main queue
        self.events.append(event)
        
        # Add to priority queue
        self.priority_queues[priority].append(event)
        
        return True
    
    def dequeue(
        self,
        priority: Optional[EventQueuePriority] = None
    ) -> Optional[Dict[str, Any]]:
        """Remove and return event from queue"""
        if priority:
            # Dequeue from specific priority
            if self.priority_queues[priority]:
                event = self.priority_queues[priority].popleft()
                # Remove from main queue too
                if event in self.events:
                    self.events.remove(event)
                return event
        else:
            # Dequeue by priority (highest first)
            for p in reversed(list(EventQueuePriority)):
                if self.priority_queues[p]:
                    event = self.priority_queues[p].popleft()
                    if event in self.events:
                        self.events.remove(event)
                    return event
        
        return None
    
    def peek(self) -> Optional[Dict[str, Any]]:
        """View next event without removing"""
        # Check priority queues from highest to lowest
        for p in reversed(list(EventQueuePriority)):
            if self.priority_queues[p]:
                return self.priority_queues[p][0]
        return None
    
    def size(self) -> int:
        """Get queue size"""
        return len(self.events)
    
    def is_empty(self) -> bool:
        """Check if queue is empty"""
        return len(self.events) == 0
    
    def clear(self) -> None:
        """Clear all queues"""
        self.events.clear()
        for queue in self.priority_queues.values():
            queue.clear()


@dataclass
class EventProcessor:
    """Process events from queue"""
    processor_id: str
    event_handler: Callable
    batch_size: int = 1
    
    # Statistics
    events_processed: int = 0
    events_failed: int = 0
    total_processing_time: float = 0.0
    
    def process_event(self, event: Dict[str, Any]) -> bool:
        """Process single event"""
        start_time = time.time()
        
        try:
            self.event_handler(event)
            processing_time = time.time() - start_time
            
            self.events_processed += 1
            self.total_processing_time += processing_time
            
            return True
        
        except Exception as e:
            self.events_failed += 1
            print(f"Event processing error: {str(e)}")
            return False
    
    def process_batch(self, events: List[Dict[str, Any]]) -> Dict[str, int]:
        """Process batch of events"""
        successful = 0
        failed = 0
        
        for event in events:
            if self.process_event(event):
                successful += 1
            else:
                failed += 1
        
        return {
            'successful': successful,
            'failed': failed
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get processor statistics"""
        avg_time = 0.0
        if self.events_processed > 0:
            avg_time = self.total_processing_time / self.events_processed
        
        return {
            'processor_id': self.processor_id,
            'events_processed': self.events_processed,
            'events_failed': self.events_failed,
            'total_processing_time': self.total_processing_time,
            'average_processing_time': avg_time,
            'success_rate': self.events_processed / max(self.events_processed + self.events_failed, 1)
        }


@dataclass
class BatchEventProcessor:
    """
    Batch event processor for high-throughput scenarios.
    
    Features:
    - Batch processing for efficiency
    - Configurable batch size and timeout
    - Priority-based processing
    - Error handling and retry logic
    """
    processor_id: str
    event_queue: EventQueue
    processors: Dict[str, EventProcessor] = field(default_factory=dict)
    
    # Configuration
    batch_size: int = 10
    batch_timeout: float = 1.0  # seconds
    max_retries: int = 3
    
    # State
    is_processing: bool = False
    last_batch_time: Optional[float] = None
    
    # Statistics
    batches_processed: int = 0
    total_events_processed: int = 0
    total_events_failed: int = 0
    
    def register_processor(
        self,
        processor_id: str,
        event_handler: Callable,
        batch_size: int = 1
    ) -> EventProcessor:
        """Register event processor"""
        processor = EventProcessor(
            processor_id=processor_id,
            event_handler=event_handler,
            batch_size=batch_size
        )
        
        self.processors[processor_id] = processor
        return processor
    
    def process_next_batch(
        self,
        processor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process next batch of events"""
        if processor_id and processor_id not in self.processors:
            return {'error': 'Processor not found'}
        
        # Collect batch
        batch = []
        for _ in range(self.batch_size):
            event = self.event_queue.dequeue()
            if event is None:
                break
            batch.append(event)
        
        if not batch:
            return {'processed': 0, 'failed': 0}
        
        # Process batch
        if processor_id:
            # Use specific processor
            processor = self.processors[processor_id]
            result = processor.process_batch(batch)
        else:
            # Use first available processor
            if not self.processors:
                return {'error': 'No processors registered'}
            
            processor = next(iter(self.processors.values()))
            result = processor.process_batch(batch)
        
        # Update statistics
        self.batches_processed += 1
        self.total_events_processed += result['successful']
        self.total_events_failed += result['failed']
        self.last_batch_time = time.time()
        
        return result
    
    def process_all(
        self,
        processor_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process all events in queue"""
        total_successful = 0
        total_failed = 0
        batches = 0
        
        self.is_processing = True
        
        while not self.event_queue.is_empty():
            result = self.process_next_batch(processor_id)
            
            if 'error' in result:
                break
            
            total_successful += result.get('successful', 0)
            total_failed += result.get('failed', 0)
            batches += 1
        
        self.is_processing = False
        
        return {
            'batches_processed': batches,
            'total_successful': total_successful,
            'total_failed': total_failed
        }
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            'queue_size': self.event_queue.size(),
            'is_empty': self.event_queue.is_empty(),
            'batches_processed': self.batches_processed,
            'total_events_processed': self.total_events_processed,
            'total_events_failed': self.total_events_failed
        }


class AsyncEventHandler:
    """
    Async event handler with queue management.
    
    Features:
    - Non-blocking event processing
    - Priority-based queueing
    - Batch processing support
    - Event retry logic
    """
    
    def __init__(
        self,
        handler_id: str,
        max_queue_size: int = 10000,
        batch_size: int = 10
    ):
        self.handler_id = handler_id
        self.event_queue = EventQueue(
            queue_id=f"{handler_id}_queue",
            max_size=max_queue_size
        )
        self.batch_processor = BatchEventProcessor(
            processor_id=f"{handler_id}_batch",
            event_queue=self.event_queue,
            batch_size=batch_size
        )
    
    def submit_event(
        self,
        event: Dict[str, Any],
        priority: EventQueuePriority = EventQueuePriority.NORMAL
    ) -> bool:
        """Submit event for async processing"""
        return self.event_queue.enqueue(event, priority)
    
    def register_handler(
        self,
        handler_id: str,
        handler_function: Callable
    ) -> EventProcessor:
        """Register event handler"""
        return self.batch_processor.register_processor(
            handler_id,
            handler_function
        )
    
    def process_events(self) -> Dict[str, Any]:
        """Process all pending events"""
        return self.batch_processor.process_all()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get handler statistics"""
        queue_stats = self.batch_processor.get_queue_stats()
        
        return {
            'handler_id': self.handler_id,
            'queue_stats': queue_stats,
            'processor_count': len(self.batch_processor.processors)
        }
