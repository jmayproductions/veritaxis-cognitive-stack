"""
Callback Handlers

Specialized handlers for different LLM operations.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
import time


@dataclass
class LLMCallbackHandler:
    """Callback handler for LLM events"""
    handler_id: str
    on_start: Optional[Callable] = None
    on_new_token: Optional[Callable] = None
    on_end: Optional[Callable] = None
    on_error: Optional[Callable] = None
    
    # Tracking
    total_tokens: int = 0
    total_calls: int = 0
    total_latency: float = 0.0
    errors: int = 0
    
    def handle_start(self, event: Dict[str, Any]) -> None:
        """Handle LLM start"""
        self.total_calls += 1
        if self.on_start:
            self.on_start(event)
    
    def handle_new_token(self, event: Dict[str, Any]) -> None:
        """Handle new token"""
        self.total_tokens += 1
        if self.on_new_token:
            self.on_new_token(event)
    
    def handle_end(self, event: Dict[str, Any]) -> None:
        """Handle LLM end"""
        if self.on_end:
            self.on_end(event)
    
    def handle_error(self, event: Dict[str, Any]) -> None:
        """Handle LLM error"""
        self.errors += 1
        if self.on_error:
            self.on_error(event)


@dataclass
class ChainCallbackHandler:
    """Callback handler for chain execution"""
    handler_id: str
    on_chain_start: Optional[Callable] = None
    on_chain_end: Optional[Callable] = None
    on_chain_error: Optional[Callable] = None
    
    # Tracking
    active_chains: Dict[str, float] = field(default_factory=dict)
    completed_chains: int = 0
    failed_chains: int = 0
    total_execution_time: float = 0.0
    
    def handle_chain_start(self, event: Dict[str, Any]) -> None:
        """Handle chain start"""
        chain_name = event.get('data', {}).get('chain_name', 'unknown')
        self.active_chains[chain_name] = time.time()
        
        if self.on_chain_start:
            self.on_chain_start(event)
    
    def handle_chain_end(self, event: Dict[str, Any]) -> None:
        """Handle chain end"""
        chain_name = event.get('data', {}).get('chain_name', 'unknown')
        
        if chain_name in self.active_chains:
            start_time = self.active_chains.pop(chain_name)
            execution_time = time.time() - start_time
            self.total_execution_time += execution_time
        
        self.completed_chains += 1
        
        if self.on_chain_end:
            self.on_chain_end(event)
    
    def handle_chain_error(self, event: Dict[str, Any]) -> None:
        """Handle chain error"""
        self.failed_chains += 1
        
        if self.on_chain_error:
            self.on_chain_error(event)


@dataclass
class ToolCallbackHandler:
    """Callback handler for tool execution"""
    handler_id: str
    on_tool_start: Optional[Callable] = None
    on_tool_end: Optional[Callable] = None
    on_tool_error: Optional[Callable] = None
    
    # Tracking
    tool_usage: Dict[str, int] = field(default_factory=dict)
    tool_latency: Dict[str, List[float]] = field(default_factory=dict)
    tool_errors: Dict[str, int] = field(default_factory=dict)
    active_tools: Dict[str, float] = field(default_factory=dict)
    
    def handle_tool_start(self, event: Dict[str, Any]) -> None:
        """Handle tool start"""
        tool_name = event.get('data', {}).get('tool_name', 'unknown')
        
        # Track usage
        if tool_name not in self.tool_usage:
            self.tool_usage[tool_name] = 0
        self.tool_usage[tool_name] += 1
        
        # Track start time
        self.active_tools[tool_name] = time.time()
        
        if self.on_tool_start:
            self.on_tool_start(event)
    
    def handle_tool_end(self, event: Dict[str, Any]) -> None:
        """Handle tool end"""
        tool_name = event.get('data', {}).get('tool_name', 'unknown')
        
        # Track latency
        if tool_name in self.active_tools:
            start_time = self.active_tools.pop(tool_name)
            latency = time.time() - start_time
            
            if tool_name not in self.tool_latency:
                self.tool_latency[tool_name] = []
            self.tool_latency[tool_name].append(latency)
        
        if self.on_tool_end:
            self.on_tool_end(event)
    
    def handle_tool_error(self, event: Dict[str, Any]) -> None:
        """Handle tool error"""
        tool_name = event.get('data', {}).get('tool_name', 'unknown')
        
        if tool_name not in self.tool_errors:
            self.tool_errors[tool_name] = 0
        self.tool_errors[tool_name] += 1
        
        if self.on_tool_error:
            self.on_tool_error(event)
    
    def get_tool_stats(self, tool_name: str) -> Dict[str, Any]:
        """Get statistics for a tool"""
        latencies = self.tool_latency.get(tool_name, [])
        
        return {
            'tool_name': tool_name,
            'total_calls': self.tool_usage.get(tool_name, 0),
            'errors': self.tool_errors.get(tool_name, 0),
            'avg_latency': sum(latencies) / len(latencies) if latencies else 0.0,
            'min_latency': min(latencies) if latencies else 0.0,
            'max_latency': max(latencies) if latencies else 0.0
        }


@dataclass
class CustomCallbackHandler:
    """Custom callback handler with flexible event handling"""
    handler_id: str
    name: str
    event_handlers: Dict[str, Callable] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Tracking
    events_handled: int = 0
    last_event_time: Optional[datetime] = None
    
    def register_event_handler(
        self,
        event_name: str,
        handler: Callable
    ) -> None:
        """Register handler for custom event"""
        self.event_handlers[event_name] = handler
    
    def handle_event(self, event: Dict[str, Any]) -> Any:
        """Handle custom event"""
        event_type = event.get('type')
        
        if event_type and event_type.value in self.event_handlers:
            handler = self.event_handlers[event_type.value]
            result = handler(event)
            
            self.events_handled += 1
            self.last_event_time = datetime.now()
            
            return result
        
        return None
    
    def add_metadata(self, key: str, value: Any) -> None:
        """Add metadata to handler"""
        self.metadata[key] = value
    
    def get_metadata(self, key: str) -> Any:
        """Get metadata value"""
        return self.metadata.get(key)
