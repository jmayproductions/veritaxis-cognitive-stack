"""
Network Adaptation
==================

Dynamic network environment adaptation for military communications.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 3)

Key capabilities:
- Real-time network condition monitoring
- Adaptive protocol selection
- Bandwidth optimization
- Multi-path routing
- Congestion avoidance
- Resilience to network degradation

Usage:
    from core.intelligence.military.communications import NetworkAdaptation

    na = NetworkAdaptation()
    na.monitor_network_conditions()
    strategy = na.adapt_to_conditions(
        current_bandwidth=512,
        packet_loss=0.05,
        latency_ms=150
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import statistics

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class NetworkCondition(Enum):
    """Network quality levels."""
    EXCELLENT = "excellent"  # >10Mbps, <20ms latency, <0.1% loss
    GOOD = "good"  # >1Mbps, <50ms latency, <1% loss
    FAIR = "fair"  # >256Kbps, <150ms latency, <5% loss
    POOR = "poor"  # >64Kbps, <500ms latency, <15% loss
    CRITICAL = "critical"  # <64Kbps or >500ms latency or >15% loss


class AdaptationStrategy(Enum):
    """Network adaptation strategies."""
    MAXIMIZE_THROUGHPUT = "maximize_throughput"  # Use all available bandwidth
    MINIMIZE_LATENCY = "minimize_latency"  # Prioritize speed
    ENSURE_RELIABILITY = "ensure_reliability"  # Guarantee delivery
    CONSERVE_BANDWIDTH = "conserve_bandwidth"  # Minimize data usage
    MULTI_PATH = "multi_path"  # Use multiple routes


@dataclass
class NetworkMetrics:
    """Real-time network performance metrics."""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    bandwidth_kbps: int = 0
    latency_ms: float = 0.0
    jitter_ms: float = 0.0  # Latency variation
    packet_loss_rate: float = 0.0
    throughput_kbps: int = 0
    connection_quality: NetworkCondition = NetworkCondition.GOOD
    congestion_level: float = 0.0  # 0.0 to 1.0


@dataclass
class Route:
    """Network route option."""
    route_id: str
    nodes: List[str]
    total_latency_ms: float
    bandwidth_kbps: int
    reliability_score: float  # 0.0 to 1.0
    congestion: float  # 0.0 to 1.0
    is_active: bool = True


@dataclass
class RouteOptimization:
    """Route optimization result."""
    selected_route: Route
    alternative_routes: List[Route]
    optimization_criteria: str
    confidence: float  # 0.0 to 1.0
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AdaptationDecision:
    """Network adaptation decision."""
    strategy: AdaptationStrategy
    recommended_protocol: str  # UDP, TCP, SCTP
    recommended_fragment_size: int
    recommended_compression: bool
    recommended_priority_queue: bool
    confidence: float
    reasoning: str


class NetworkAdaptation(BaseModule):
    """
    Intelligent network adaptation for military communications.
    
    Adapts to:
    1. Bandwidth variations (satellite, cellular, mesh)
    2. Latency changes (long-haul, tactical networks)
    3. Packet loss (hostile jamming, terrain)
    4. Network congestion (shared infrastructure)
    5. Connection resilience (failover, multi-path)
    """

    # Network quality thresholds
    THRESHOLDS = {
        NetworkCondition.EXCELLENT: {
            "min_bandwidth_kbps": 10000,
            "max_latency_ms": 20,
            "max_packet_loss": 0.001,
        },
        NetworkCondition.GOOD: {
            "min_bandwidth_kbps": 1000,
            "max_latency_ms": 50,
            "max_packet_loss": 0.01,
        },
        NetworkCondition.FAIR: {
            "min_bandwidth_kbps": 256,
            "max_latency_ms": 150,
            "max_packet_loss": 0.05,
        },
        NetworkCondition.POOR: {
            "min_bandwidth_kbps": 64,
            "max_latency_ms": 500,
            "max_packet_loss": 0.15,
        },
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Network monitoring
        self.current_metrics: Optional[NetworkMetrics] = None
        self.metrics_history: List[NetworkMetrics] = []
        self.max_history_size: int = 1000
        
        # Route management
        self.routes: Dict[str, Route] = {}
        self.active_routes: List[str] = []
        
        # Adaptation state
        self.current_strategy: Optional[AdaptationStrategy] = None
        self.adaptation_history: List[AdaptationDecision] = []

    def monitor_network_conditions(
        self,
        bandwidth_kbps: int,
        latency_ms: float,
        packet_loss_rate: float,
        jitter_ms: float = 0.0,
    ) -> NetworkMetrics:
        """
        Monitor and record network conditions.
        
        Tracks:
        - Bandwidth availability
        - Round-trip latency
        - Packet loss rate
        - Jitter (latency variation)
        """
        # Classify network condition
        condition = self._classify_network_condition(
            bandwidth_kbps,
            latency_ms,
            packet_loss_rate
        )
        
        # Calculate congestion level
        congestion = self._calculate_congestion(
            bandwidth_kbps,
            packet_loss_rate,
            jitter_ms
        )
        
        # Create metrics
        metrics = NetworkMetrics(
            bandwidth_kbps=bandwidth_kbps,
            latency_ms=latency_ms,
            jitter_ms=jitter_ms,
            packet_loss_rate=packet_loss_rate,
            throughput_kbps=int(bandwidth_kbps * (1 - packet_loss_rate)),
            connection_quality=condition,
            congestion_level=congestion,
        )
        
        # Store metrics
        self.current_metrics = metrics
        self.metrics_history.append(metrics)
        
        # Trim history if needed
        if len(self.metrics_history) > self.max_history_size:
            self.metrics_history = self.metrics_history[-self.max_history_size:]
        
        return metrics

    def _classify_network_condition(
        self,
        bandwidth_kbps: int,
        latency_ms: float,
        packet_loss_rate: float,
    ) -> NetworkCondition:
        """Classify network quality based on metrics."""
        # Check against thresholds (best to worst)
        for condition in [
            NetworkCondition.EXCELLENT,
            NetworkCondition.GOOD,
            NetworkCondition.FAIR,
            NetworkCondition.POOR,
        ]:
            thresholds = self.THRESHOLDS[condition]
            
            if (bandwidth_kbps >= thresholds["min_bandwidth_kbps"] and
                latency_ms <= thresholds["max_latency_ms"] and
                packet_loss_rate <= thresholds["max_packet_loss"]):
                return condition
        
        return NetworkCondition.CRITICAL

    def _calculate_congestion(
        self,
        bandwidth_kbps: int,
        packet_loss_rate: float,
        jitter_ms: float,
    ) -> float:
        """
        Calculate network congestion level.
        
        Indicators:
        - High packet loss
        - High jitter
        - Reduced throughput
        """
        # Normalize metrics to 0-1 scale
        loss_factor = min(packet_loss_rate * 10, 1.0)  # 0-10% loss → 0-1
        jitter_factor = min(jitter_ms / 100, 1.0)  # 0-100ms jitter → 0-1
        bandwidth_factor = max(0, 1 - (bandwidth_kbps / 10000))  # Less bandwidth = more congestion
        
        # Weighted average
        congestion = (loss_factor * 0.5 + jitter_factor * 0.3 + bandwidth_factor * 0.2)
        
        return min(congestion, 1.0)

    def adapt_to_conditions(
        self,
        priority: str = "balanced",
    ) -> AdaptationDecision:
        """
        Adapt communication strategy to current network conditions.
        
        Priorities:
        - speed: Minimize latency
        - reliability: Ensure delivery
        - efficiency: Conserve bandwidth
        - balanced: Balance all factors
        """
        if not self.current_metrics:
            raise ValueError("No network metrics available")
        
        metrics = self.current_metrics
        condition = metrics.connection_quality
        
        # Select strategy based on conditions and priority
        if priority == "speed":
            strategy = self._adapt_for_speed(metrics)
        elif priority == "reliability":
            strategy = self._adapt_for_reliability(metrics)
        elif priority == "efficiency":
            strategy = self._adapt_for_efficiency(metrics)
        else:  # balanced
            strategy = self._adapt_balanced(metrics)
        
        # Store decision
        self.current_strategy = strategy.strategy
        self.adaptation_history.append(strategy)
        
        return strategy

    def _adapt_for_speed(self, metrics: NetworkMetrics) -> AdaptationDecision:
        """Adapt for minimum latency."""
        if metrics.connection_quality in [NetworkCondition.EXCELLENT, NetworkCondition.GOOD]:
            # Use UDP for speed
            return AdaptationDecision(
                strategy=AdaptationStrategy.MINIMIZE_LATENCY,
                recommended_protocol="UDP",
                recommended_fragment_size=8192,
                recommended_compression=False,  # Compression adds latency
                recommended_priority_queue=True,
                confidence=0.9,
                reasoning="Good conditions - UDP provides lowest latency"
            )
        else:
            # Poor conditions - use TCP but optimize for speed
            return AdaptationDecision(
                strategy=AdaptationStrategy.MINIMIZE_LATENCY,
                recommended_protocol="TCP",
                recommended_fragment_size=4096,  # Smaller fragments
                recommended_compression=False,
                recommended_priority_queue=True,
                confidence=0.6,
                reasoning="Poor conditions require reliability, minimize fragment size"
            )

    def _adapt_for_reliability(self, metrics: NetworkMetrics) -> AdaptationDecision:
        """Adapt for guaranteed delivery."""
        # Always use TCP for reliability
        if metrics.packet_loss_rate > 0.1:
            # High loss - use aggressive retransmission
            return AdaptationDecision(
                strategy=AdaptationStrategy.ENSURE_RELIABILITY,
                recommended_protocol="TCP",
                recommended_fragment_size=2048,  # Small fragments
                recommended_compression=True,  # Reduce retransmission overhead
                recommended_priority_queue=True,
                confidence=0.95,
                reasoning="High packet loss - small fragments with compression"
            )
        else:
            return AdaptationDecision(
                strategy=AdaptationStrategy.ENSURE_RELIABILITY,
                recommended_protocol="TCP",
                recommended_fragment_size=8192,
                recommended_compression=False,
                recommended_priority_queue=True,
                confidence=0.9,
                reasoning="TCP ensures delivery with standard fragment size"
            )

    def _adapt_for_efficiency(self, metrics: NetworkMetrics) -> AdaptationDecision:
        """Adapt to conserve bandwidth."""
        return AdaptationDecision(
            strategy=AdaptationStrategy.CONSERVE_BANDWIDTH,
            recommended_protocol="TCP",  # Avoid UDP retransmissions
            recommended_fragment_size=16384,  # Larger fragments = less overhead
            recommended_compression=True,  # Compress to save bandwidth
            recommended_priority_queue=False,  # Batch messages
            confidence=0.85,
            reasoning="Compression and large fragments minimize bandwidth usage"
        )

    def _adapt_balanced(self, metrics: NetworkMetrics) -> AdaptationDecision:
        """Balanced adaptation strategy."""
        condition = metrics.connection_quality
        
        if condition in [NetworkCondition.EXCELLENT, NetworkCondition.GOOD]:
            return AdaptationDecision(
                strategy=AdaptationStrategy.MAXIMIZE_THROUGHPUT,
                recommended_protocol="UDP",
                recommended_fragment_size=8192,
                recommended_compression=False,
                recommended_priority_queue=True,
                confidence=0.85,
                reasoning="Good conditions - maximize throughput with UDP"
            )
        elif condition == NetworkCondition.FAIR:
            return AdaptationDecision(
                strategy=AdaptationStrategy.MAXIMIZE_THROUGHPUT,
                recommended_protocol="TCP",
                recommended_fragment_size=8192,
                recommended_compression=True,
                confidence=0.75,
                reasoning="Fair conditions - TCP with compression balances reliability and efficiency"
            )
        else:
            return AdaptationDecision(
                strategy=AdaptationStrategy.ENSURE_RELIABILITY,
                recommended_protocol="TCP",
                recommended_fragment_size=4096,
                recommended_compression=True,
                recommended_priority_queue=True,
                confidence=0.6,
                reasoning="Poor conditions - prioritize reliability with small fragments"
            )

    def register_route(
        self,
        route_id: str,
        nodes: List[str],
        latency_ms: float,
        bandwidth_kbps: int,
        reliability_score: float = 1.0,
    ) -> Route:
        """Register network route."""
        route = Route(
            route_id=route_id,
            nodes=nodes,
            total_latency_ms=latency_ms,
            bandwidth_kbps=bandwidth_kbps,
            reliability_score=reliability_score,
            congestion=0.0,
        )
        
        self.routes[route_id] = route
        return route

    def optimize_route(
        self,
        source: str,
        destination: str,
        priority: str = "balanced",
    ) -> RouteOptimization:
        """
        Select optimal route based on current conditions.
        
        Optimization criteria:
        - latency: Minimize end-to-end delay
        - bandwidth: Maximize throughput
        - reliability: Highest success rate
        - balanced: Best overall score
        """
        # Filter routes from source to destination
        candidate_routes = [
            r for r in self.routes.values()
            if r.nodes[0] == source and r.nodes[-1] == destination and r.is_active
        ]
        
        if not candidate_routes:
            raise ValueError(f"No routes available from {source} to {destination}")
        
        # Score routes based on priority
        scored_routes = []
        for route in candidate_routes:
            if priority == "latency":
                score = 1.0 / (route.total_latency_ms + 1)
            elif priority == "bandwidth":
                score = route.bandwidth_kbps / 10000
            elif priority == "reliability":
                score = route.reliability_score * (1 - route.congestion)
            else:  # balanced
                latency_score = 1.0 / (route.total_latency_ms + 1)
                bandwidth_score = route.bandwidth_kbps / 10000
                reliability_score = route.reliability_score * (1 - route.congestion)
                score = (latency_score + bandwidth_score + reliability_score) / 3
            
            scored_routes.append((score, route))
        
        # Sort by score
        scored_routes.sort(key=lambda x: x[0], reverse=True)
        
        # Select best route
        best_route = scored_routes[0][1]
        alternative_routes = [r for s, r in scored_routes[1:4]]  # Top 3 alternatives
        
        return RouteOptimization(
            selected_route=best_route,
            alternative_routes=alternative_routes,
            optimization_criteria=priority,
            confidence=scored_routes[0][0],
        )

    def get_network_trends(self, window_minutes: int = 10) -> Dict[str, Any]:
        """Analyze network trends over time window."""
        if not self.metrics_history:
            return {}
        
        # Filter to time window
        cutoff = datetime.utcnow() - timedelta(minutes=window_minutes)
        recent_metrics = [m for m in self.metrics_history if m.timestamp >= cutoff]
        
        if not recent_metrics:
            return {}
        
        # Calculate trends
        bandwidths = [m.bandwidth_kbps for m in recent_metrics]
        latencies = [m.latency_ms for m in recent_metrics]
        losses = [m.packet_loss_rate for m in recent_metrics]
        
        return {
            "window_minutes": window_minutes,
            "samples": len(recent_metrics),
            "bandwidth": {
                "avg": statistics.mean(bandwidths),
                "min": min(bandwidths),
                "max": max(bandwidths),
                "stdev": statistics.stdev(bandwidths) if len(bandwidths) > 1 else 0,
            },
            "latency": {
                "avg": statistics.mean(latencies),
                "min": min(latencies),
                "max": max(latencies),
                "stdev": statistics.stdev(latencies) if len(latencies) > 1 else 0,
            },
            "packet_loss": {
                "avg": statistics.mean(losses),
                "min": min(losses),
                "max": max(losses),
            },
            "condition": recent_metrics[-1].connection_quality.value,
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Get network adaptation statistics."""
        if not self.current_metrics:
            return {}
        
        strategy_counts = {}
        for decision in self.adaptation_history:
            strategy = decision.strategy.value
            strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1
        
        return {
            "current_condition": self.current_metrics.connection_quality.value,
            "current_bandwidth_kbps": self.current_metrics.bandwidth_kbps,
            "current_latency_ms": self.current_metrics.latency_ms,
            "current_packet_loss": self.current_metrics.packet_loss_rate,
            "current_congestion": self.current_metrics.congestion_level,
            "current_strategy": self.current_strategy.value if self.current_strategy else None,
            "total_adaptations": len(self.adaptation_history),
            "strategy_distribution": strategy_counts,
            "total_routes": len(self.routes),
            "active_routes": sum(1 for r in self.routes.values() if r.is_active),
        }


# Example usage
if __name__ == "__main__":
    print("=== NETWORK ADAPTATION DEMO ===\n")
    
    na = NetworkAdaptation()
    
    # Simulate excellent network conditions
    print("=== SCENARIO 1: EXCELLENT CONDITIONS ===")
    metrics1 = na.monitor_network_conditions(
        bandwidth_kbps=15000,
        latency_ms=15,
        packet_loss_rate=0.0001,
        jitter_ms=2
    )
    
    print(f"Bandwidth: {metrics1.bandwidth_kbps} Kbps")
    print(f"Latency: {metrics1.latency_ms}ms")
    print(f"Packet loss: {metrics1.packet_loss_rate:.2%}")
    print(f"Condition: {metrics1.connection_quality.value}")
    print(f"Congestion: {metrics1.congestion_level:.2%}")
    
    decision1 = na.adapt_to_conditions(priority="speed")
    print(f"\nAdaptation Strategy: {decision1.strategy.value}")
    print(f"Protocol: {decision1.recommended_protocol}")
    print(f"Fragment size: {decision1.recommended_fragment_size}")
    print(f"Compression: {decision1.recommended_compression}")
    print(f"Reasoning: {decision1.reasoning}")
    
    # Simulate poor network conditions
    print("\n=== SCENARIO 2: POOR CONDITIONS (DEGRADED) ===")
    metrics2 = na.monitor_network_conditions(
        bandwidth_kbps=128,
        latency_ms=450,
        packet_loss_rate=0.12,
        jitter_ms=80
    )
    
    print(f"Bandwidth: {metrics2.bandwidth_kbps} Kbps")
    print(f"Latency: {metrics2.latency_ms}ms")
    print(f"Packet loss: {metrics2.packet_loss_rate:.2%}")
    print(f"Condition: {metrics2.connection_quality.value}")
    print(f"Congestion: {metrics2.congestion_level:.2%}")
    
    decision2 = na.adapt_to_conditions(priority="reliability")
    print(f"\nAdaptation Strategy: {decision2.strategy.value}")
    print(f"Protocol: {decision2.recommended_protocol}")
    print(f"Fragment size: {decision2.recommended_fragment_size}")
    print(f"Compression: {decision2.recommended_compression}")
    print(f"Reasoning: {decision2.reasoning}")
    
    # Route optimization
    print("\n=== ROUTE OPTIMIZATION ===")
    na.register_route(
        "ROUTE_SATELLITE",
        ["COMMAND", "SAT_1", "UNIT_ALPHA"],
        latency_ms=500,
        bandwidth_kbps=2048,
        reliability_score=0.95
    )
    na.register_route(
        "ROUTE_TERRESTRIAL",
        ["COMMAND", "RELAY_1", "RELAY_2", "UNIT_ALPHA"],
        latency_ms=100,
        bandwidth_kbps=10000,
        reliability_score=0.99
    )
    na.register_route(
        "ROUTE_MESH",
        ["COMMAND", "NODE_A", "NODE_B", "NODE_C", "UNIT_ALPHA"],
        latency_ms=250,
        bandwidth_kbps=512,
        reliability_score=0.85
    )
    
    optimization = na.optimize_route("COMMAND", "UNIT_ALPHA", priority="latency")
    print(f"Selected route: {optimization.selected_route.route_id}")
    print(f"Latency: {optimization.selected_route.total_latency_ms}ms")
    print(f"Bandwidth: {optimization.selected_route.bandwidth_kbps} Kbps")
    print(f"Reliability: {optimization.selected_route.reliability_score:.1%}")
    print(f"Confidence: {optimization.confidence:.2f}")
    
    # Network trends
    print("\n=== NETWORK TRENDS ===")
    trends = na.get_network_trends(window_minutes=10)
    if trends:
        print(f"Samples: {trends['samples']}")
        print(f"Avg bandwidth: {trends['bandwidth']['avg']:.0f} Kbps")
        print(f"Avg latency: {trends['latency']['avg']:.1f}ms")
        print(f"Avg packet loss: {trends['packet_loss']['avg']:.2%}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = na.get_statistics()
    print(f"Current condition: {stats['current_condition']}")
    print(f"Current bandwidth: {stats['current_bandwidth_kbps']} Kbps")
    print(f"Current latency: {stats['current_latency_ms']}ms")
    print(f"Current congestion: {stats['current_congestion']:.1%}")
    print(f"Total adaptations: {stats['total_adaptations']}")
    print(f"Active routes: {stats['active_routes']}/{stats['total_routes']}")
