# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Degradation Handler
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class HandlerMode(str, Enum):
    """Handler operating modes."""
    AGGRESSIVE = "aggressive"    # Quick response, may over-correct
    BALANCED = "balanced"        # Balance between speed and accuracy
    CONSERVATIVE = "conservative"  # Careful, minimal changes
    MONITORING = "monitoring"    # Observe only, no action


class ResponseType(str, Enum):
    """Types of degradation responses."""
    THROTTLE = "throttle"        # Reduce load
    SHED = "shed"                # Drop non-essential work
    FALLBACK = "fallback"        # Use fallback logic
    CACHE = "cache"              # Return cached results
    REDIRECT = "redirect"        # Route to healthy component


@dataclass
class DegradationResponse:
    """A degradation response action."""
    response_id: str
    response_type: ResponseType
    target: str
    parameters: Dict[str, Any]
    triggered_at: datetime = field(default_factory=datetime.now)
    duration_seconds: Optional[float] = None
    effectiveness: float = 0.0


class DegradationHandler:
    """
    Handler for graceful degradation.
    
    Implements:
    - Load shedding
    - Throttling
    - Fallback activation
    - Service degradation
    """
    
    def __init__(self, mode: HandlerMode = HandlerMode.BALANCED):
        self._mode = mode
        self._responses: List[DegradationResponse] = []
        self._fallbacks: Dict[str, Callable] = {}
        self._thresholds: Dict[str, float] = {}
        self._active_responses: Dict[str, DegradationResponse] = {}
    
    def set_mode(self, mode: HandlerMode) -> None:
        """Set the handler mode."""
        self._mode = mode
    
    def register_fallback(
        self,
        component: str,
        fallback: Callable[[], Any],
    ) -> None:
        """Register a fallback for a component."""
        self._fallbacks[component] = fallback
    
    def set_threshold(
        self,
        metric: str,
        threshold: float,
    ) -> None:
        """Set a degradation threshold."""
        self._thresholds[metric] = threshold
    
    def check_degradation(
        self,
        metrics: Dict[str, float],
    ) -> List[str]:
        """Check for degradation based on metrics."""
        violations = []
        
        for metric, value in metrics.items():
            if metric in self._thresholds:
                if value > self._thresholds[metric]:
                    violations.append(metric)
        
        return violations
    
    def handle(
        self,
        target: str,
        degradation_type: str,
        severity: float,
    ) -> DegradationResponse:
        """Handle a degradation event."""
        # Select response type based on mode and severity
        response_type = self._select_response(degradation_type, severity)
        
        # Build parameters
        parameters = self._build_parameters(response_type, severity)
        
        response = DegradationResponse(
            response_id=str(uuid.uuid4()),
            response_type=response_type,
            target=target,
            parameters=parameters,
        )
        
        # Execute response
        self._execute_response(response)
        
        self._responses.append(response)
        self._active_responses[target] = response
        
        return response
    
    def _select_response(
        self,
        degradation_type: str,
        severity: float,
    ) -> ResponseType:
        """Select appropriate response type."""
        if self._mode == HandlerMode.MONITORING:
            return ResponseType.CACHE  # Minimal intervention
        
        if self._mode == HandlerMode.AGGRESSIVE:
            if severity > 0.7:
                return ResponseType.SHED
            elif severity > 0.4:
                return ResponseType.THROTTLE
            else:
                return ResponseType.CACHE
        
        elif self._mode == HandlerMode.CONSERVATIVE:
            if severity > 0.9:
                return ResponseType.FALLBACK
            elif severity > 0.6:
                return ResponseType.CACHE
            else:
                return ResponseType.THROTTLE
        
        else:  # BALANCED
            if severity > 0.8:
                return ResponseType.SHED
            elif severity > 0.5:
                return ResponseType.FALLBACK
            elif severity > 0.3:
                return ResponseType.THROTTLE
            else:
                return ResponseType.CACHE
    
    def _build_parameters(
        self,
        response_type: ResponseType,
        severity: float,
    ) -> Dict[str, Any]:
        """Build response parameters."""
        params: Dict[str, Any] = {"severity": severity}
        
        if response_type == ResponseType.THROTTLE:
            # Reduce capacity proportionally
            params["rate_limit"] = max(0.1, 1.0 - severity)
            params["queue_size"] = max(1, int(100 * (1.0 - severity)))
        
        elif response_type == ResponseType.SHED:
            # Determine what to shed
            params["shed_percentage"] = min(0.9, severity)
            params["priority_threshold"] = "high" if severity > 0.7 else "medium"
        
        elif response_type == ResponseType.CACHE:
            params["cache_ttl"] = int(300 * severity)  # Longer cache under stress
        
        return params
    
    def _execute_response(self, response: DegradationResponse) -> None:
        """Execute a degradation response."""
        if response.response_type == ResponseType.FALLBACK:
            if response.target in self._fallbacks:
                try:
                    self._fallbacks[response.target]()
                    response.effectiveness = 0.8
                except Exception:
                    response.effectiveness = 0.0
        else:
            # Other responses are configuration changes
            response.effectiveness = 0.7
    
    def recover(self, target: str) -> bool:
        """Recover from degradation for a target."""
        if target not in self._active_responses:
            return False
        
        response = self._active_responses[target]
        response.duration_seconds = (datetime.now() - response.triggered_at).total_seconds()
        
        del self._active_responses[target]
        return True
    
    def get_active_degradations(self) -> Dict[str, DegradationResponse]:
        """Get all active degradation responses."""
        return dict(self._active_responses)
    
    def get_response_history(
        self,
        target: Optional[str] = None,
        limit: int = 50,
    ) -> List[DegradationResponse]:
        """Get response history."""
        responses = self._responses
        
        if target:
            responses = [r for r in responses if r.target == target]
        
        return responses[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get degradation handler statistics."""
        by_type = {}
        total_duration = 0.0
        total_effectiveness = 0.0
        
        for resp in self._responses:
            by_type[resp.response_type.value] = by_type.get(resp.response_type.value, 0) + 1
            if resp.duration_seconds:
                total_duration += resp.duration_seconds
            total_effectiveness += resp.effectiveness
        
        return {
            "total_responses": len(self._responses),
            "active_degradations": len(self._active_responses),
            "current_mode": self._mode.value,
            "fallbacks_registered": len(self._fallbacks),
            "thresholds_set": len(self._thresholds),
            "by_type": by_type,
            "avg_effectiveness": total_effectiveness / len(self._responses) if self._responses else 0.0,
        }
