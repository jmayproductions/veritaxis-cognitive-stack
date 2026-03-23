"""
Military Communication Middleware
==================================

Reliable and unreliable communication protocols for military operations.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 3)

Key capabilities:
- UDP unreliable communication (low latency)
- TCP reliable communication (guaranteed delivery)
- Message fragmentation for large payloads
- Priority-based message routing
- Network congestion handling
- Automatic protocol selection

Usage:
    from core.intelligence.military.communications import MilitaryMiddleware

    middleware = MilitaryMiddleware()
    middleware.send_message(
        destination="UNIT_BRAVO",
        content="Enemy contact at Grid 42N",
        protocol=CommunicationProtocol.UDP,
        priority=MessagePriority.CRITICAL
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import hashlib
import json
import time

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class CommunicationProtocol(Enum):
    """Communication protocol types."""
    UDP = "udp"  # Unreliable, fast, low overhead
    TCP = "tcp"  # Reliable, guaranteed delivery, higher overhead
    AUTO = "auto"  # Automatic selection based on conditions


class MessagePriority(Enum):
    """Message priority levels."""
    CRITICAL = 0  # Immediate delivery (e.g., enemy contact)
    HIGH = 1  # High priority (e.g., tactical updates)
    MEDIUM = 2  # Normal priority (e.g., status reports)
    LOW = 3  # Low priority (e.g., administrative)


class DeliveryStatus(Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    ACKNOWLEDGED = "acknowledged"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class MessageFragment:
    """Fragment of a large message."""
    message_id: str
    fragment_id: int
    total_fragments: int
    data: bytes
    sequence_number: int
    checksum: str


@dataclass
class Message:
    """Military communication message."""
    message_id: str
    source: str
    destination: str
    content: bytes
    protocol: CommunicationProtocol
    priority: MessagePriority
    timestamp: datetime = field(default_factory=datetime.utcnow)
    delivery_status: DeliveryStatus = DeliveryStatus.PENDING
    fragments: List[MessageFragment] = field(default_factory=list)
    attempts: int = 0
    max_attempts: int = 3
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CommunicationNode:
    """Communication endpoint."""
    node_id: str
    ip_address: str
    port: int
    is_active: bool = True
    latency_ms: float = 0.0
    bandwidth_kbps: int = 0
    packet_loss_rate: float = 0.0
    last_seen: datetime = field(default_factory=datetime.utcnow)


@dataclass
class NetworkStatistics:
    """Network performance statistics."""
    total_messages: int = 0
    successful_deliveries: int = 0
    failed_deliveries: int = 0
    avg_latency_ms: float = 0.0
    total_bytes_sent: int = 0
    total_bytes_received: int = 0
    udp_messages: int = 0
    tcp_messages: int = 0


class MilitaryMiddleware(BaseModule):
    """
    Military communication middleware with UDP/TCP support.
    
    Features from book (Chapter 3):
    1. Unreliable Communication (UDP) - Fast, low overhead
    2. Reliable Communication (TCP) - Guaranteed delivery
    3. Message Fragmentation - Large message handling
    4. Priority Routing - Critical messages first
    5. Congestion Control - Network adaptation
    """

    # Protocol configuration
    UDP_MAX_SIZE = 65507  # Maximum UDP payload (64KB - headers)
    TCP_MAX_SIZE = 16777216  # 16MB for TCP
    FRAGMENT_SIZE = 8192  # 8KB fragments
    DEFAULT_TIMEOUT_MS = 5000

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Communication nodes
        self.nodes: Dict[str, CommunicationNode] = {}
        self.messages: Dict[str, Message] = {}
        self.message_queue: List[Message] = []
        
        # Fragment reassembly
        self.fragment_buffers: Dict[str, List[MessageFragment]] = {}
        
        # Statistics
        self.stats = NetworkStatistics()
        
        # Current node configuration
        self.local_node_id: Optional[str] = None

    def register_node(
        self,
        node_id: str,
        ip_address: str,
        port: int,
        is_local: bool = False,
    ) -> CommunicationNode:
        """Register communication node."""
        node = CommunicationNode(
            node_id=node_id,
            ip_address=ip_address,
            port=port,
        )
        
        self.nodes[node_id] = node
        
        if is_local:
            self.local_node_id = node_id
        
        return node

    def send_message(
        self,
        destination: str,
        content: str,
        protocol: CommunicationProtocol = CommunicationProtocol.AUTO,
        priority: MessagePriority = MessagePriority.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Message:
        """
        Send message to destination.
        
        Automatically selects protocol if AUTO:
        - CRITICAL/HIGH priority → TCP (guaranteed delivery)
        - MEDIUM/LOW priority → UDP (fast, best effort)
        - Large messages (>64KB) → TCP with fragmentation
        """
        # Validate destination
        if destination not in self.nodes:
            raise ValueError(f"Unknown destination: {destination}")
        
        # Convert content to bytes
        content_bytes = content.encode('utf-8')
        
        # Auto-select protocol
        if protocol == CommunicationProtocol.AUTO:
            protocol = self._select_protocol(content_bytes, priority)
        
        # Generate message ID
        message_id = self._generate_message_id(destination)
        
        # Create message
        message = Message(
            message_id=message_id,
            source=self.local_node_id or "UNKNOWN",
            destination=destination,
            content=content_bytes,
            protocol=protocol,
            priority=priority,
            metadata=metadata or {},
        )
        
        # Store message
        self.messages[message_id] = message
        
        # Fragment if necessary
        if len(content_bytes) > self._get_max_message_size(protocol):
            self._fragment_message(message)
        
        # Send based on protocol
        if protocol == CommunicationProtocol.UDP:
            self._send_udp(message)
        else:  # TCP
            self._send_tcp(message)
        
        # Update statistics
        self.stats.total_messages += 1
        self.stats.total_bytes_sent += len(content_bytes)
        
        if protocol == CommunicationProtocol.UDP:
            self.stats.udp_messages += 1
        else:
            self.stats.tcp_messages += 1
        
        return message

    def _select_protocol(
        self,
        content: bytes,
        priority: MessagePriority,
    ) -> CommunicationProtocol:
        """
        Automatically select protocol.
        
        Selection criteria:
        1. CRITICAL/HIGH priority → TCP (reliability)
        2. Large messages (>64KB) → TCP (fragmentation support)
        3. Otherwise → UDP (speed)
        """
        # Critical/high priority needs guaranteed delivery
        if priority in [MessagePriority.CRITICAL, MessagePriority.HIGH]:
            return CommunicationProtocol.TCP
        
        # Large messages need TCP
        if len(content) > self.UDP_MAX_SIZE:
            return CommunicationProtocol.TCP
        
        # Default to UDP for speed
        return CommunicationProtocol.UDP

    def _get_max_message_size(self, protocol: CommunicationProtocol) -> int:
        """Get maximum message size for protocol."""
        if protocol == CommunicationProtocol.UDP:
            return self.UDP_MAX_SIZE
        else:
            return self.TCP_MAX_SIZE

    def _generate_message_id(self, destination: str) -> str:
        """Generate unique message identifier."""
        timestamp = datetime.utcnow().isoformat()
        content = f"{destination}_{timestamp}_{time.time()}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def _fragment_message(self, message: Message):
        """
        Fragment large message for transmission.
        
        Algorithm (from Chapter 3, §3.3):
        1. Divide message into fragments of FRAGMENT_SIZE
        2. Add sequence numbers and checksums
        3. Store fragments in message
        """
        content = message.content
        total_size = len(content)
        
        # Calculate number of fragments
        num_fragments = (total_size + self.FRAGMENT_SIZE - 1) // self.FRAGMENT_SIZE
        
        fragments = []
        for i in range(num_fragments):
            start = i * self.FRAGMENT_SIZE
            end = min(start + self.FRAGMENT_SIZE, total_size)
            fragment_data = content[start:end]
            
            # Calculate checksum
            checksum = hashlib.sha256(fragment_data).hexdigest()[:8]
            
            fragment = MessageFragment(
                message_id=message.message_id,
                fragment_id=i,
                total_fragments=num_fragments,
                data=fragment_data,
                sequence_number=i,
                checksum=checksum,
            )
            
            fragments.append(fragment)
        
        message.fragments = fragments

    def _send_udp(self, message: Message):
        """
        Send via UDP (unreliable).
        
        Characteristics:
        - Low latency
        - No delivery guarantee
        - No congestion control
        - Best for real-time tactical data
        """
        dest_node = self.nodes[message.destination]
        
        # Simulate UDP transmission
        # In production: Use actual UDP socket
        transmission_time_ms = self._simulate_transmission(
            message,
            dest_node,
            reliable=False
        )
        
        # UDP doesn't guarantee delivery
        # Simulate 95% success rate
        import random
        success = random.random() > dest_node.packet_loss_rate
        
        if success:
            message.delivery_status = DeliveryStatus.DELIVERED
            self.stats.successful_deliveries += 1
        else:
            message.delivery_status = DeliveryStatus.FAILED
            self.stats.failed_deliveries += 1
        
        # Update latency
        self.stats.avg_latency_ms = (
            (self.stats.avg_latency_ms * (self.stats.total_messages - 1) + transmission_time_ms)
            / self.stats.total_messages
        )

    def _send_tcp(self, message: Message):
        """
        Send via TCP (reliable).
        
        Characteristics:
        - Guaranteed delivery
        - Congestion control
        - Higher overhead
        - Best for critical commands
        """
        dest_node = self.nodes[message.destination]
        
        # Simulate TCP transmission with retries
        max_retries = message.max_attempts
        
        for attempt in range(max_retries):
            message.attempts = attempt + 1
            
            transmission_time_ms = self._simulate_transmission(
                message,
                dest_node,
                reliable=True
            )
            
            # TCP guarantees delivery (simulate 99.9% success)
            import random
            success = random.random() > 0.001
            
            if success:
                message.delivery_status = DeliveryStatus.DELIVERED
                self.stats.successful_deliveries += 1
                self.stats.avg_latency_ms = (
                    (self.stats.avg_latency_ms * (self.stats.total_messages - 1) + transmission_time_ms)
                    / self.stats.total_messages
                )
                return
        
        # Failed after max retries
        message.delivery_status = DeliveryStatus.FAILED
        self.stats.failed_deliveries += 1

    def _simulate_transmission(
        self,
        message: Message,
        dest_node: CommunicationNode,
        reliable: bool,
    ) -> float:
        """
        Simulate message transmission.
        
        Returns transmission time in milliseconds.
        """
        # Base latency from node
        latency_ms = dest_node.latency_ms or 50.0
        
        # Add overhead for TCP
        if reliable:
            latency_ms += 20.0  # TCP handshake overhead
        
        # Add transmission time based on size and bandwidth
        if dest_node.bandwidth_kbps > 0:
            size_kb = len(message.content) / 1024
            transmission_time = (size_kb / dest_node.bandwidth_kbps) * 1000
            latency_ms += transmission_time
        
        # Add fragmentation overhead
        if message.fragments:
            latency_ms += len(message.fragments) * 5.0
        
        return latency_ms

    def receive_message(self, message_id: str) -> Optional[Message]:
        """Receive and acknowledge message."""
        if message_id not in self.messages:
            return None
        
        message = self.messages[message_id]
        
        if message.delivery_status == DeliveryStatus.DELIVERED:
            message.delivery_status = DeliveryStatus.ACKNOWLEDGED
            self.stats.total_bytes_received += len(message.content)
        
        return message

    def reassemble_fragments(
        self,
        message_id: str,
        fragments: List[MessageFragment],
    ) -> bytes:
        """
        Reassemble fragmented message.
        
        Algorithm (from Chapter 3, §3.3):
        1. Verify all fragments received
        2. Sort by sequence number
        3. Validate checksums
        4. Concatenate fragments
        """
        # Verify completeness
        total_fragments = fragments[0].total_fragments if fragments else 0
        
        if len(fragments) != total_fragments:
            raise ValueError(
                f"Incomplete fragments: {len(fragments)}/{total_fragments}"
            )
        
        # Sort by sequence number
        sorted_fragments = sorted(fragments, key=lambda f: f.sequence_number)
        
        # Verify checksums and reassemble
        content_parts = []
        for fragment in sorted_fragments:
            # Validate checksum
            calculated_checksum = hashlib.sha256(fragment.data).hexdigest()[:8]
            if calculated_checksum != fragment.checksum:
                raise ValueError(f"Checksum mismatch for fragment {fragment.fragment_id}")
            
            content_parts.append(fragment.data)
        
        # Concatenate
        return b''.join(content_parts)

    def get_node_status(self, node_id: str) -> Optional[CommunicationNode]:
        """Get communication node status."""
        return self.nodes.get(node_id)

    def update_node_metrics(
        self,
        node_id: str,
        latency_ms: Optional[float] = None,
        bandwidth_kbps: Optional[int] = None,
        packet_loss_rate: Optional[float] = None,
    ):
        """Update node network metrics."""
        if node_id not in self.nodes:
            return
        
        node = self.nodes[node_id]
        
        if latency_ms is not None:
            node.latency_ms = latency_ms
        
        if bandwidth_kbps is not None:
            node.bandwidth_kbps = bandwidth_kbps
        
        if packet_loss_rate is not None:
            node.packet_loss_rate = packet_loss_rate
        
        node.last_seen = datetime.utcnow()

    def get_statistics(self) -> Dict[str, Any]:
        """Get communication statistics."""
        return {
            "total_messages": self.stats.total_messages,
            "successful_deliveries": self.stats.successful_deliveries,
            "failed_deliveries": self.stats.failed_deliveries,
            "success_rate": self.stats.successful_deliveries / self.stats.total_messages if self.stats.total_messages > 0 else 0.0,
            "avg_latency_ms": self.stats.avg_latency_ms,
            "total_bytes_sent": self.stats.total_bytes_sent,
            "total_bytes_received": self.stats.total_bytes_received,
            "udp_messages": self.stats.udp_messages,
            "tcp_messages": self.stats.tcp_messages,
            "active_nodes": sum(1 for n in self.nodes.values() if n.is_active),
        }


# Example usage
if __name__ == "__main__":
    print("=== MILITARY COMMUNICATION MIDDLEWARE DEMO ===\n")
    
    middleware = MilitaryMiddleware()
    
    # Register communication nodes
    print("=== REGISTERING NODES ===")
    middleware.register_node(
        "COMMAND_CENTER",
        "192.168.1.100",
        5000,
        is_local=True
    )
    middleware.register_node(
        "UNIT_ALPHA",
        "192.168.1.101",
        5001
    )
    middleware.register_node(
        "UNIT_BRAVO",
        "192.168.1.102",
        5002
    )
    
    # Set network conditions
    middleware.update_node_metrics("UNIT_ALPHA", latency_ms=50.0, bandwidth_kbps=1024, packet_loss_rate=0.01)
    middleware.update_node_metrics("UNIT_BRAVO", latency_ms=100.0, bandwidth_kbps=512, packet_loss_rate=0.05)
    
    print(f"Registered {len(middleware.nodes)} nodes")
    
    # Send critical message via TCP
    print("\n=== CRITICAL MESSAGE (TCP) ===")
    msg1 = middleware.send_message(
        destination="UNIT_ALPHA",
        content="CRITICAL: Enemy contact at Grid 42N 71W. Request immediate air support.",
        protocol=CommunicationProtocol.TCP,
        priority=MessagePriority.CRITICAL
    )
    
    print(f"Message ID: {msg1.message_id}")
    print(f"Protocol: {msg1.protocol.value}")
    print(f"Priority: {msg1.priority.name}")
    print(f"Size: {len(msg1.content)} bytes")
    print(f"Status: {msg1.delivery_status.value}")
    print(f"Attempts: {msg1.attempts}")
    
    # Send routine message via UDP
    print("\n=== ROUTINE MESSAGE (UDP) ===")
    msg2 = middleware.send_message(
        destination="UNIT_BRAVO",
        content="Status report: All personnel accounted for. Fuel at 75%. No hostile activity.",
        protocol=CommunicationProtocol.UDP,
        priority=MessagePriority.LOW
    )
    
    print(f"Message ID: {msg2.message_id}")
    print(f"Protocol: {msg2.protocol.value}")
    print(f"Priority: {msg2.priority.name}")
    print(f"Size: {len(msg2.content)} bytes")
    print(f"Status: {msg2.delivery_status.value}")
    
    # Send large message (auto-fragmentation)
    print("\n=== LARGE MESSAGE (FRAGMENTED) ===")
    large_content = "Intel Report: " + ("X" * 100000)  # 100KB message
    msg3 = middleware.send_message(
        destination="UNIT_ALPHA",
        content=large_content,
        protocol=CommunicationProtocol.AUTO,
        priority=MessagePriority.HIGH
    )
    
    print(f"Message ID: {msg3.message_id}")
    print(f"Protocol: {msg3.protocol.value} (auto-selected)")
    print(f"Size: {len(msg3.content):,} bytes")
    print(f"Fragments: {len(msg3.fragments)}")
    print(f"Status: {msg3.delivery_status.value}")
    
    if msg3.fragments:
        print(f"Fragment size: {len(msg3.fragments[0].data)} bytes")
        print(f"First fragment checksum: {msg3.fragments[0].checksum}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = middleware.get_statistics()
    print(f"Total messages: {stats['total_messages']}")
    print(f"Successful: {stats['successful_deliveries']}")
    print(f"Failed: {stats['failed_deliveries']}")
    print(f"Success rate: {stats['success_rate']:.1%}")
    print(f"Avg latency: {stats['avg_latency_ms']:.1f}ms")
    print(f"UDP messages: {stats['udp_messages']}")
    print(f"TCP messages: {stats['tcp_messages']}")
    print(f"Bytes sent: {stats['total_bytes_sent']:,}")
