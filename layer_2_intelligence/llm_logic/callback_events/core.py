"""
Core Callback & Event System Module

Event-driven architecture for LLM lifecycle management.
"""

from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time
from collections import deque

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


class EventType(Enum):
    """Types of system events"""
    # LLM Events
    LLM_START = "llm_start"
    LLM_NEW_TOKEN = "llm_new_token"
    LLM_END = "llm_end"
    LLM_ERROR = "llm_error"
    
    # Chain Events
    CHAIN_START = "chain_start"
    CHAIN_END = "chain_end"
    CHAIN_ERROR = "chain_error"
    
    # Tool Events
    TOOL_START = "tool_start"
    TOOL_END = "tool_end"
    TOOL_ERROR = "tool_error"
    
    # Agent Events
    AGENT_ACTION = "agent_action"
    AGENT_FINISH = "agent_finish"
    
    # Retrieval Events
    RETRIEVER_START = "retriever_start"
    RETRIEVER_END = "retriever_end"
    
    # Custom Events
    CUSTOM_EVENT = "custom_event"


class EventPriority(Enum):
    """Event processing priority"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class CallbackResult:
    """Result from callback execution"""
    callback_id: str
    event_type: EventType
    success: bool
    execution_time: float
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EventStream:
    """Stream of events"""
    stream_id: str
    events: deque = field(default_factory=deque)
    max_size: int = 1000
    active: bool = True
    
    def add_event(self, event: Dict[str, Any]) -> None:
        """Add event to stream"""
        if len(self.events) >= self.max_size:
            self.events.popleft()
        self.events.append(event)
    
    def get_events(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get events from stream"""
        if limit:
            return list(self.events)[-limit:]
        return list(self.events)


@dataclass
class CallbackHandler:
    """Base callback handler"""
    handler_id: str
    name: str
    event_types: List[EventType]
    callback_function: Callable
    priority: EventPriority = EventPriority.NORMAL
    enabled: bool = True
    execution_count: int = 0
    total_execution_time: float = 0.0


class CallbackEventModule(BaseModule):
    """
    Callback and event system for LLM operations.
    
    Features:
    - Multi-event type handling (LLM, chain, tool, agent, retrieval)
    - Priority-based event processing
    - Event streaming and buffering
    - Async event handling support
    - Custom callback registration
    - Event filtering and routing
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.handlers: Dict[str, CallbackHandler] = {}
        self.event_streams: Dict[str, EventStream] = {}
        self.callback_results: List[CallbackResult] = []
        
        # Configuration
        self.enable_streaming = config.get('enable_streaming', True) if config else True
        self.buffer_size = config.get('buffer_size', 1000) if config else 1000
        self.async_processing = config.get('async_processing', False) if config else False
        self.log_all_events = config.get('log_all_events', False) if config else False
        
        # Statistics
        self.stats = {
            'total_events_processed': 0,
            'total_callbacks_executed': 0,
            'total_execution_time': 0.0,
            'by_event_type': {},
            'by_priority': {},
            'errors': 0
        }
        
        # Create default event stream
        self.default_stream = self.create_event_stream('default')
    
    def register_callback(
        self,
        handler_id: str,
        name: str,
        event_types: List[EventType],
        callback_function: Callable,
        priority: EventPriority = EventPriority.NORMAL
    ) -> CallbackHandler:
        """Register a new callback handler"""
        handler = CallbackHandler(
            handler_id=handler_id,
            name=name,
            event_types=event_types,
            callback_function=callback_function,
            priority=priority
        )
        
        self.handlers[handler_id] = handler
        return handler
    
    def create_event_stream(
        self,
        stream_id: str,
        max_size: int = 1000
    ) -> EventStream:
        """Create a new event stream"""
        stream = EventStream(
            stream_id=stream_id,
            max_size=max_size
        )
        
        self.event_streams[stream_id] = stream
        return stream
    
    def emit_event(
        self,
        event_type: EventType,
        event_data: Dict[str, Any],
        stream_id: str = 'default',
        priority: EventPriority = EventPriority.NORMAL
    ) -> List[CallbackResult]:
        """Emit an event and trigger callbacks"""
        event = {
            'type': event_type,
            'data': event_data,
            'timestamp': datetime.now(),
            'priority': priority
        }
        
        # Add to event stream
        if self.enable_streaming and stream_id in self.event_streams:
            self.event_streams[stream_id].add_event(event)
        
        # Log if enabled
        if self.log_all_events:
            self._log_event(event)
        
        # Find matching handlers
        matching_handlers = self._get_matching_handlers(event_type, priority)
        
        # Execute callbacks
        results = []
        for handler in matching_handlers:
            result = self._execute_callback(handler, event)
            results.append(result)
        
        # Update statistics
        self._update_stats(event_type, priority, results)
        
        return results
    
    def on_llm_start(
        self,
        llm_name: str,
        prompts: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[CallbackResult]:
        """Handle LLM start event"""
        return self.emit_event(
            EventType.LLM_START,
            {
                'llm_name': llm_name,
                'prompts': prompts,
                'metadata': metadata or {}
            }
        )
    
    def on_llm_new_token(
        self,
        token: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[CallbackResult]:
        """Handle new token event"""
        return self.emit_event(
            EventType.LLM_NEW_TOKEN,
            {
                'token': token,
                'metadata': metadata or {}
            },
            priority=EventPriority.HIGH
        )
    
    def on_llm_end(
        self,
        response: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[CallbackResult]:
        """Handle LLM end event"""
        return self.emit_event(
            EventType.LLM_END,
            {
                'response': response,
                'metadata': metadata or {}
            }
        )
    
    def on_chain_start(
        self,
        chain_name: str,
        inputs: Dict[str, Any]
    ) -> List[CallbackResult]:
        """Handle chain start event"""
        return self.emit_event(
            EventType.CHAIN_START,
            {
                'chain_name': chain_name,
                'inputs': inputs
            }
        )
    
    def on_chain_end(
        self,
        chain_name: str,
        outputs: Dict[str, Any]
    ) -> List[CallbackResult]:
        """Handle chain end event"""
        return self.emit_event(
            EventType.CHAIN_END,
            {
                'chain_name': chain_name,
                'outputs': outputs
            }
        )
    
    def on_tool_start(
        self,
        tool_name: str,
        tool_input: str
    ) -> List[CallbackResult]:
        """Handle tool start event"""
        return self.emit_event(
            EventType.TOOL_START,
            {
                'tool_name': tool_name,
                'tool_input': tool_input
            }
        )
    
    def on_tool_end(
        self,
        tool_name: str,
        tool_output: str
    ) -> List[CallbackResult]:
        """Handle tool end event"""
        return self.emit_event(
            EventType.TOOL_END,
            {
                'tool_name': tool_name,
                'tool_output': tool_output
            }
        )
    
    def _get_matching_handlers(
        self,
        event_type: EventType,
        priority: EventPriority
    ) -> List[CallbackHandler]:
        """Get handlers matching event type and priority"""
        matching = []
        
        for handler in self.handlers.values():
            if not handler.enabled:
                continue
            
            if event_type in handler.event_types:
                # Check priority
                if handler.priority.value >= priority.value:
                    matching.append(handler)
        
        # Sort by priority (highest first)
        matching.sort(key=lambda h: h.priority.value, reverse=True)
        
        return matching
    
    def _execute_callback(
        self,
        handler: CallbackHandler,
        event: Dict[str, Any]
    ) -> CallbackResult:
        """Execute a callback handler"""
        start_time = time.time()
        
        try:
            handler.callback_function(event)
            
            execution_time = time.time() - start_time
            
            # Update handler stats
            handler.execution_count += 1
            handler.total_execution_time += execution_time
            
            result = CallbackResult(
                callback_id=handler.handler_id,
                event_type=event['type'],
                success=True,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            result = CallbackResult(
                callback_id=handler.handler_id,
                event_type=event['type'],
                success=False,
                execution_time=execution_time,
                error_message=str(e)
            )
        
        self.callback_results.append(result)
        return result
    
    def _log_event(self, event: Dict[str, Any]) -> None:
        """Log event details"""
        # Placeholder for logging
        pass
    
    def _update_stats(
        self,
        event_type: EventType,
        priority: EventPriority,
        results: List[CallbackResult]
    ) -> None:
        """Update statistics"""
        self.stats['total_events_processed'] += 1
        self.stats['total_callbacks_executed'] += len(results)
        
        # By event type
        event_type_str = event_type.value
        if event_type_str not in self.stats['by_event_type']:
            self.stats['by_event_type'][event_type_str] = 0
        self.stats['by_event_type'][event_type_str] += 1
        
        # By priority
        priority_str = priority.name
        if priority_str not in self.stats['by_priority']:
            self.stats['by_priority'][priority_str] = 0
        self.stats['by_priority'][priority_str] += 1
        
        # Execution time and errors
        for result in results:
            self.stats['total_execution_time'] += result.execution_time
            if not result.success:
                self.stats['errors'] += 1
    
    def get_stream_events(
        self,
        stream_id: str = 'default',
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Get events from stream"""
        if stream_id in self.event_streams:
            return self.event_streams[stream_id].get_events(limit)
        return []
    
    def clear_stream(self, stream_id: str = 'default') -> None:
        """Clear event stream"""
        if stream_id in self.event_streams:
            self.event_streams[stream_id].events.clear()
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute callback system"""
        action = inputs.get('action', 'emit_event')
        
        if action == 'emit_event':
            event_type = inputs.get('event_type')
            event_data = inputs.get('event_data', {})
            results = self.emit_event(event_type, event_data)
            return {'results': results}
        
        elif action == 'get_events':
            stream_id = inputs.get('stream_id', 'default')
            limit = inputs.get('limit')
            events = self.get_stream_events(stream_id, limit)
            return {'events': events}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'results': 'List[CallbackResult]',
            'events': 'List[Dict[str, Any]]',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_callbacks': lambda handler_id: observability_module.create_trace(
                f"callback_{handler_id}"
            ),
            'log_events': lambda event: observability_module.log_event({
                'event_type': event['type'].value,
                'timestamp': event['timestamp']
            }),
            'track_callback_metrics': lambda: observability_module.record_metrics({
                'total_callbacks': self.stats['total_callbacks_executed'],
                'callback_errors': self.stats['errors']
            }),
            'alert_on_callback_error': lambda result: observability_module.create_alert(
                f"Callback error: {result.callback_id}"
            ) if not result.success else None
        }
    
    def integrate_with_agentic_workflows(self, agentic_module) -> Dict[str, Any]:
        """Integration with Agentic Workflows Module"""
        return {
            'register_agent_callbacks': lambda agent_id: self.register_callback(
                f"agent_{agent_id}",
                f"Agent {agent_id} Callback",
                [EventType.AGENT_ACTION, EventType.AGENT_FINISH],
                lambda e: agentic_module.handle_agent_event(e)
            ),
            'stream_agent_actions': lambda agent_id: self.create_event_stream(
                f"agent_{agent_id}_stream"
            ),
            'on_agent_decision': lambda decision: self.emit_event(
                EventType.AGENT_ACTION,
                {'decision': decision}
            ),
            'track_agent_lifecycle': lambda agent_id: self.get_stream_events(
                f"agent_{agent_id}_stream"
            )
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor"""
        return {
            'monitor_callback_health': lambda: monitor_module.track_metric(
                'callback_health',
                1.0 - (self.stats['errors'] / max(self.stats['total_callbacks_executed'], 1))
            ),
            'track_event_volume': lambda: monitor_module.track_metric(
                'events_per_minute',
                self.stats['total_events_processed']
            ),
            'alert_on_slow_callbacks': lambda threshold: [
                monitor_module.create_alert(f"Slow callback: {r.callback_id}")
                for r in self.callback_results
                if r.execution_time > threshold
            ],
            'monitor_stream_size': lambda stream_id: monitor_module.track_metric(
                f"stream_{stream_id}_size",
                len(self.event_streams[stream_id].events)
            ) if stream_id in self.event_streams else None
        }
    
    def integrate_with_inference_optimization(self, inference_module) -> Dict[str, Any]:
        """Integration with Inference Optimization"""
        return {
            'track_token_generation': lambda: self.register_callback(
                'token_tracker',
                'Token Generation Tracker',
                [EventType.LLM_NEW_TOKEN],
                lambda e: inference_module.track_token_latency(e)
            ),
            'optimize_callback_execution': lambda: [
                handler for handler in self.handlers.values()
                if handler.total_execution_time / max(handler.execution_count, 1) > 0.01
            ],
            'cache_callback_results': lambda event_type: self.callback_results[-10:],
            'batch_callback_processing': lambda events: [
                self.emit_event(e['type'], e['data'])
                for e in events
            ]
        }
    
    def integrate_with_prompt_engineering(self, prompt_module) -> Dict[str, Any]:
        """Integration with Prompt Engineering"""
        return {
            'track_prompt_execution': lambda: self.register_callback(
                'prompt_tracker',
                'Prompt Execution Tracker',
                [EventType.LLM_START, EventType.LLM_END],
                lambda e: prompt_module.log_prompt_performance(e)
            ),
            'capture_prompt_variations': lambda: [
                e for e in self.get_stream_events()
                if e['type'] == EventType.LLM_START
            ],
            'analyze_response_patterns': lambda: [
                e for e in self.get_stream_events()
                if e['type'] == EventType.LLM_END
            ],
            'optimize_based_on_callbacks': lambda: prompt_module.optimize_from_history(
                self.get_stream_events(limit=100)
            )
        }
