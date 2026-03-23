"""
Military Communications Package
================================

Secure, resilient communication infrastructure for military operations.

Group 3: Communications Infrastructure
- military_middleware: Reliable/unreliable communication protocols (UDP/TCP)
- secure_messaging: End-to-end encrypted messaging with zero-knowledge proofs
- network_adaptation: Dynamic network environment handling and optimization
"""

from __future__ import annotations

# Import all Group 3 modules
from .military_middleware import (
    MilitaryMiddleware,
    CommunicationProtocol,
    MessagePriority,
    MessageFragment,
    DeliveryStatus,
)

from .secure_messaging import (
    SecureMessaging,
    EncryptionScheme,
    SecureMessage,
    MessageVerification,
    KeyExchange,
)

from .network_adaptation import (
    NetworkAdaptation,
    NetworkCondition,
    AdaptationStrategy,
    NetworkMetrics,
    RouteOptimization,
)

__all__ = [
    # Military Middleware
    "MilitaryMiddleware",
    "CommunicationProtocol",
    "MessagePriority",
    "MessageFragment",
    "DeliveryStatus",
    
    # Secure Messaging
    "SecureMessaging",
    "EncryptionScheme",
    "SecureMessage",
    "MessageVerification",
    "KeyExchange",
    
    # Network Adaptation
    "NetworkAdaptation",
    "NetworkCondition",
    "AdaptationStrategy",
    "NetworkMetrics",
    "RouteOptimization",
]
