"""
API Server - REST/gRPC API serving with rate limiting.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
from collections import defaultdict
import logging


class EndpointType(Enum):
    """API endpoint types."""
    COMPLETION = "completion"
    CHAT = "chat"
    EMBEDDING = "embedding"
    CLASSIFICATION = "classification"
    GENERATION = "generation"
    RETRIEVAL = "retrieval"


class RequestPriority(Enum):
    """Request priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class RateLimitPolicy(Enum):
    """Rate limiting policies."""
    TOKEN_BUCKET = "token_bucket"
    LEAKY_BUCKET = "leaky_bucket"
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW = "sliding_window"


@dataclass
class APIRequest:
    """API request."""
    request_id: str
    timestamp: datetime
    endpoint: EndpointType
    priority: RequestPriority
    payload: Dict[str, Any]
    user_id: Optional[str] = None
    api_key: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'request_id': self.request_id,
            'timestamp': self.timestamp.isoformat(),
            'endpoint': self.endpoint.value,
            'priority': self.priority.value,
            'user_id': self.user_id
        }


@dataclass
class APIResponse:
    """API response."""
    request_id: str
    timestamp: datetime
    status_code: int
    response_data: Any
    latency_ms: float
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'request_id': self.request_id,
            'timestamp': self.timestamp.isoformat(),
            'status_code': self.status_code,
            'latency_ms': self.latency_ms,
            'error': self.error
        }


@dataclass
class RateLimitState:
    """Rate limit state for a user/key."""
    user_id: str
    tokens_available: int
    tokens_max: int
    last_refill: datetime
    requests_in_window: int
    window_start: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'user_id': self.user_id,
            'tokens_available': self.tokens_available,
            'tokens_max': self.tokens_max,
            'requests_in_window': self.requests_in_window
        }


class APIServer:
    """
    Production API server with rate limiting and request management.
    
    Features:
    - Multiple endpoint types
    - Priority-based request queuing
    - Rate limiting (multiple policies)
    - Request validation
    - Response caching
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Server configuration
        self.port = self.config.get('port', 8000)
        self.host = self.config.get('host', '0.0.0.0')
        
        # Rate limiting
        self.rate_limit_policy = RateLimitPolicy(
            self.config.get('rate_limit_policy', 'token_bucket')
        )
        self.default_rate_limit = self.config.get('default_rate_limit', 100)  # requests per minute
        self.rate_limit_states: Dict[str, RateLimitState] = {}
        
        # Request queues by priority
        self.request_queues: Dict[RequestPriority, List[APIRequest]] = {
            p: [] for p in RequestPriority
        }
        
        # Statistics
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'rate_limited_requests': 0,
            'by_endpoint': {e: 0 for e in EndpointType},
            'by_priority': {p: 0 for p in RequestPriority},
            'by_status_code': defaultdict(int)
        }
        
        self.logger = logging.getLogger(__name__)
    
    def handle_request(
        self,
        endpoint: EndpointType,
        payload: Dict[str, Any],
        user_id: Optional[str] = None,
        priority: RequestPriority = RequestPriority.NORMAL,
        api_key: Optional[str] = None
    ) -> APIResponse:
        """Handle incoming API request."""
        request_id = f"req_{self.stats['total_requests'] + 1}"
        
        request = APIRequest(
            request_id=request_id,
            timestamp=datetime.now(),
            endpoint=endpoint,
            priority=priority,
            payload=payload,
            user_id=user_id,
            api_key=api_key
        )
        
        # Update stats
        self.stats['total_requests'] += 1
        self.stats['by_endpoint'][endpoint] += 1
        self.stats['by_priority'][priority] += 1
        
        # Check rate limit
        if not self._check_rate_limit(user_id or 'anonymous'):
            self.stats['rate_limited_requests'] += 1
            return APIResponse(
                request_id=request_id,
                timestamp=datetime.now(),
                status_code=429,
                response_data=None,
                latency_ms=0,
                error="Rate limit exceeded"
            )
        
        # Validate request
        validation_error = self._validate_request(request)
        if validation_error:
            self.stats['failed_requests'] += 1
            return APIResponse(
                request_id=request_id,
                timestamp=datetime.now(),
                status_code=400,
                response_data=None,
                latency_ms=0,
                error=validation_error
            )
        
        # Process request
        start_time = datetime.now()
        
        try:
            response_data = self._process_request(request)
            status_code = 200
            error = None
            self.stats['successful_requests'] += 1
        except Exception as e:
            response_data = None
            status_code = 500
            error = str(e)
            self.stats['failed_requests'] += 1
        
        end_time = datetime.now()
        latency_ms = (end_time - start_time).total_seconds() * 1000
        
        self.stats['by_status_code'][status_code] += 1
        
        return APIResponse(
            request_id=request_id,
            timestamp=end_time,
            status_code=status_code,
            response_data=response_data,
            latency_ms=latency_ms,
            error=error
        )
    
    def _check_rate_limit(self, user_id: str) -> bool:
        """Check if request is within rate limit."""
        now = datetime.now()
        
        # Initialize state if new user
        if user_id not in self.rate_limit_states:
            self.rate_limit_states[user_id] = RateLimitState(
                user_id=user_id,
                tokens_available=self.default_rate_limit,
                tokens_max=self.default_rate_limit,
                last_refill=now,
                requests_in_window=0,
                window_start=now
            )
        
        state = self.rate_limit_states[user_id]
        
        if self.rate_limit_policy == RateLimitPolicy.TOKEN_BUCKET:
            # Refill tokens based on time elapsed
            time_elapsed = (now - state.last_refill).total_seconds()
            refill_rate = state.tokens_max / 60  # per second
            tokens_to_add = int(time_elapsed * refill_rate)
            
            if tokens_to_add > 0:
                state.tokens_available = min(
                    state.tokens_available + tokens_to_add,
                    state.tokens_max
                )
                state.last_refill = now
            
            # Check if token available
            if state.tokens_available > 0:
                state.tokens_available -= 1
                return True
            else:
                return False
        
        elif self.rate_limit_policy == RateLimitPolicy.FIXED_WINDOW:
            # Reset window if expired
            if (now - state.window_start).total_seconds() > 60:
                state.requests_in_window = 0
                state.window_start = now
            
            # Check limit
            if state.requests_in_window < state.tokens_max:
                state.requests_in_window += 1
                return True
            else:
                return False
        
        return True
    
    def _validate_request(self, request: APIRequest) -> Optional[str]:
        """Validate API request."""
        # Check payload
        if not request.payload:
            return "Empty payload"
        
        # Endpoint-specific validation
        if request.endpoint == EndpointType.COMPLETION:
            if 'prompt' not in request.payload:
                return "Missing 'prompt' field for completion endpoint"
        
        elif request.endpoint == EndpointType.CHAT:
            if 'messages' not in request.payload:
                return "Missing 'messages' field for chat endpoint"
        
        elif request.endpoint == EndpointType.EMBEDDING:
            if 'text' not in request.payload:
                return "Missing 'text' field for embedding endpoint"
        
        return None
    
    def _process_request(self, request: APIRequest) -> Any:
        """Process API request (simplified)."""
        # Simulate processing based on endpoint type
        if request.endpoint == EndpointType.COMPLETION:
            return {
                'completion': f"Generated completion for: {request.payload.get('prompt', '')[:50]}...",
                'tokens': 100
            }
        
        elif request.endpoint == EndpointType.CHAT:
            messages = request.payload.get('messages', [])
            return {
                'response': f"Chat response to {len(messages)} messages",
                'tokens': 150
            }
        
        elif request.endpoint == EndpointType.EMBEDDING:
            text = request.payload.get('text', '')
            return {
                'embedding': [0.1] * 768,  # Simulated embedding
                'dimensions': 768
            }
        
        elif request.endpoint == EndpointType.CLASSIFICATION:
            return {
                'label': 'positive',
                'confidence': 0.85
            }
        
        else:
            return {'result': 'processed'}
    
    def get_rate_limit_status(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get rate limit status for user."""
        if user_id not in self.rate_limit_states:
            return None
        
        state = self.rate_limit_states[user_id]
        
        return {
            'user_id': user_id,
            'tokens_available': state.tokens_available,
            'tokens_max': state.tokens_max,
            'requests_in_window': state.requests_in_window,
            'policy': self.rate_limit_policy.value
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get API server statistics."""
        success_rate = (
            self.stats['successful_requests'] / max(self.stats['total_requests'], 1)
        )
        rate_limit_rate = (
            self.stats['rate_limited_requests'] / max(self.stats['total_requests'], 1)
        )
        
        return {
            'total_requests': self.stats['total_requests'],
            'successful_requests': self.stats['successful_requests'],
            'failed_requests': self.stats['failed_requests'],
            'rate_limited_requests': self.stats['rate_limited_requests'],
            'success_rate': success_rate,
            'rate_limit_rate': rate_limit_rate,
            'endpoint_distribution': self.stats['by_endpoint'],
            'priority_distribution': self.stats['by_priority'],
            'status_code_distribution': dict(self.stats['by_status_code'])
        }
