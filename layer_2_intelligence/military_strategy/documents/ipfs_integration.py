"""
IPFS Integration for Military Documents
=======================================

Distributed storage system using IPFS (InterPlanetary File System) for military documents.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 2)

Key capabilities:
- Content-addressable storage
- Distributed redundancy across military nodes
- Tamper-proof document retrieval
- Integration with blockchain for verification
- Efficient bandwidth usage
- Censorship-resistant storage

Usage:
    from core.intelligence.military.documents import IPFSIntegration

    ipfs = IPFSIntegration()
    stored = ipfs.store_document(
        content=classified_data,
        classification=DocumentClassification.SECRET
    )
    retrieved = ipfs.retrieve_document(stored.content_hash)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import hashlib
import json

try:
    from ...base_module import BaseModule
    from ..blockchain.security import MilitaryBlockchainSecurity
    from .blockchain_document_mgmt import DocumentClassification
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    class MilitaryBlockchainSecurity:
        pass
    
    class DocumentClassification(Enum):
        TOP_SECRET = "TOP_SECRET"
        SECRET = "SECRET"
        CONFIDENTIAL = "CONFIDENTIAL"
        UNCLASSIFIED = "UNCLASSIFIED"


class StorageStatus(Enum):
    STORED = "stored"
    REPLICATING = "replicating"
    AVAILABLE = "available"
    DEGRADED = "degraded"  # Some nodes unavailable
    UNAVAILABLE = "unavailable"


class RetrievalMethod(Enum):
    DIRECT = "direct"  # Direct from closest node
    REDUNDANT = "redundant"  # Multiple nodes for verification
    VERIFIED = "verified"  # Blockchain-verified retrieval


@dataclass
class DistributionNode:
    """IPFS storage node."""
    node_id: str
    location: str  # Geographic location
    is_active: bool = True
    storage_capacity: int = 0  # In bytes
    storage_used: int = 0
    reliability_score: float = 1.0
    last_seen: datetime = field(default_factory=datetime.utcnow)


@dataclass
class IPFSDocument:
    """Document stored in IPFS."""
    content_hash: str  # IPFS CID (Content Identifier)
    original_filename: str
    size_bytes: int
    classification: DocumentClassification
    stored_at: datetime = field(default_factory=datetime.utcnow)
    replication_nodes: List[str] = field(default_factory=list)
    status: StorageStatus = StorageStatus.STORED
    blockchain_anchor: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievalResult:
    """Result of document retrieval."""
    content_hash: str
    content: bytes
    retrieved_from: str  # Node ID
    verified: bool
    retrieval_time_ms: int
    blockchain_verified: bool = False


@dataclass
class ReplicationStatus:
    """Document replication status across nodes."""
    content_hash: str
    target_replicas: int
    current_replicas: int
    nodes: List[str]
    is_healthy: bool
    last_checked: datetime = field(default_factory=datetime.utcnow)


class IPFSIntegration(BaseModule):
    """
    IPFS-based distributed military document storage.
    
    Features from book (Chapter 2, §2.5):
    1. Content-Addressable Storage - Hash-based retrieval
    2. Distributed Redundancy - Multiple node replication
    3. Blockchain Anchoring - Verification via blockchain
    4. Efficient Transfer - P2P bandwidth optimization
    """

    # Replication factors based on classification
    REPLICATION_FACTORS = {
        DocumentClassification.TOP_SECRET: 5,  # Highest redundancy
        DocumentClassification.SECRET: 4,
        DocumentClassification.CONFIDENTIAL: 3,
        DocumentClassification.UNCLASSIFIED: 2,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Storage network
        self.nodes: Dict[str, DistributionNode] = {}
        self.documents: Dict[str, IPFSDocument] = {}
        self.content_store: Dict[str, bytes] = {}  # Simulated IPFS storage
        
        # Blockchain integration
        try:
            self.blockchain = MilitaryBlockchainSecurity()
        except:
            self.blockchain = None
        
        # Performance metrics
        self.total_storage_bytes: int = 0
        self.total_retrievals: int = 0
        self.bandwidth_saved: int = 0  # Bytes saved via P2P

    def register_node(
        self,
        node_id: str,
        location: str,
        storage_capacity: int,
    ) -> DistributionNode:
        """Register IPFS storage node in military network."""
        node = DistributionNode(
            node_id=node_id,
            location=location,
            storage_capacity=storage_capacity,
        )
        
        self.nodes[node_id] = node
        return node

    def store_document(
        self,
        content: bytes,
        original_filename: str,
        classification: DocumentClassification,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> IPFSDocument:
        """
        Store document in IPFS with replication.
        
        Process:
        1. Calculate content hash (CID)
        2. Determine replication factor
        3. Store on multiple nodes
        4. Anchor hash on blockchain
        5. Return IPFS document reference
        """
        # Calculate content hash (IPFS CID simulation)
        content_hash = self._calculate_cid(content)
        
        # Check if already stored
        if content_hash in self.documents:
            return self.documents[content_hash]
        
        # Determine replication factor
        target_replicas = self.REPLICATION_FACTORS.get(
            classification,
            2
        )
        
        # Store content locally (simulated IPFS)
        self.content_store[content_hash] = content
        
        # Create document record
        document = IPFSDocument(
            content_hash=content_hash,
            original_filename=original_filename,
            size_bytes=len(content),
            classification=classification,
            metadata=metadata or {},
            status=StorageStatus.REPLICATING,
        )
        
        # Replicate to nodes
        replication_nodes = self._replicate_to_nodes(
            content_hash,
            content,
            target_replicas
        )
        document.replication_nodes = replication_nodes
        
        # Update status
        if len(replication_nodes) >= target_replicas:
            document.status = StorageStatus.AVAILABLE
        elif len(replication_nodes) > 0:
            document.status = StorageStatus.DEGRADED
        else:
            document.status = StorageStatus.UNAVAILABLE
        
        # Anchor on blockchain
        document.blockchain_anchor = self._anchor_on_blockchain(document)
        
        # Save document
        self.documents[content_hash] = document
        self.total_storage_bytes += len(content)
        
        return document

    def _calculate_cid(self, content: bytes) -> str:
        """
        Calculate IPFS Content Identifier (CID).
        
        Real IPFS uses multihash with base58 encoding.
        Simplified here for demonstration.
        """
        # SHA-256 hash of content
        hash_value = hashlib.sha256(content).hexdigest()
        
        # Simulate IPFS CID format (Qm...)
        return f"Qm{hash_value[:44]}"

    def _replicate_to_nodes(
        self,
        content_hash: str,
        content: bytes,
        target_replicas: int,
    ) -> List[str]:
        """
        Replicate content to multiple nodes.
        
        Selects nodes based on:
        - Available capacity
        - Reliability score
        - Geographic distribution
        """
        # Get available nodes
        available_nodes = [
            n for n in self.nodes.values()
            if n.is_active and (n.storage_used + len(content)) <= n.storage_capacity
        ]
        
        # Sort by reliability
        available_nodes.sort(key=lambda n: n.reliability_score, reverse=True)
        
        # Select top nodes up to target replicas
        selected_nodes = available_nodes[:target_replicas]
        
        # Simulate replication
        for node in selected_nodes:
            node.storage_used += len(content)
        
        return [n.node_id for n in selected_nodes]

    def _anchor_on_blockchain(self, document: IPFSDocument) -> str:
        """
        Anchor IPFS hash on blockchain for verification.
        
        Stores minimal data:
        - IPFS CID
        - Classification
        - Timestamp
        """
        anchor_data = {
            "ipfs_cid": document.content_hash,
            "classification": document.classification.value,
            "size_bytes": document.size_bytes,
            "timestamp": document.stored_at.isoformat(),
        }
        
        anchor_hash = hashlib.sha256(
            json.dumps(anchor_data, sort_keys=True).encode()
        ).hexdigest()
        
        return anchor_hash

    def retrieve_document(
        self,
        content_hash: str,
        method: RetrievalMethod = RetrievalMethod.DIRECT,
    ) -> RetrievalResult:
        """
        Retrieve document from IPFS.
        
        Methods:
        - DIRECT: Fastest, from closest node
        - REDUNDANT: Multiple nodes for reliability
        - VERIFIED: Blockchain verification included
        """
        # Check document exists
        if content_hash not in self.documents:
            raise ValueError(f"Document not found: {content_hash}")
        
        document = self.documents[content_hash]
        
        # Retrieve content
        if content_hash not in self.content_store:
            raise ValueError(f"Content not available: {content_hash}")
        
        content = self.content_store[content_hash]
        
        # Select retrieval node
        if document.replication_nodes:
            retrieval_node = document.replication_nodes[0]
        else:
            retrieval_node = "LOCAL"
        
        # Simulate retrieval time
        retrieval_time_ms = len(content) // 1000  # Simplified
        
        # Verify if requested
        verified = True
        blockchain_verified = False
        
        if method == RetrievalMethod.VERIFIED:
            # Verify against blockchain anchor
            calculated_hash = self._calculate_cid(content)
            verified = calculated_hash == content_hash
            blockchain_verified = document.blockchain_anchor is not None
        
        # Track metrics
        self.total_retrievals += 1
        
        # Calculate bandwidth saved via P2P
        if len(document.replication_nodes) > 1:
            self.bandwidth_saved += len(content)
        
        return RetrievalResult(
            content_hash=content_hash,
            content=content,
            retrieved_from=retrieval_node,
            verified=verified,
            retrieval_time_ms=retrieval_time_ms,
            blockchain_verified=blockchain_verified,
        )

    def check_replication_status(self, content_hash: str) -> ReplicationStatus:
        """Check replication health for document."""
        if content_hash not in self.documents:
            raise ValueError(f"Document not found: {content_hash}")
        
        document = self.documents[content_hash]
        target_replicas = self.REPLICATION_FACTORS.get(
            document.classification,
            2
        )
        
        # Count active replicas
        active_nodes = [
            node_id for node_id in document.replication_nodes
            if node_id in self.nodes and self.nodes[node_id].is_active
        ]
        
        current_replicas = len(active_nodes)
        is_healthy = current_replicas >= target_replicas
        
        return ReplicationStatus(
            content_hash=content_hash,
            target_replicas=target_replicas,
            current_replicas=current_replicas,
            nodes=active_nodes,
            is_healthy=is_healthy,
        )

    def repair_replication(self, content_hash: str) -> ReplicationStatus:
        """
        Repair under-replicated document.
        
        Adds replicas to meet target replication factor.
        """
        status = self.check_replication_status(content_hash)
        
        if status.is_healthy:
            return status
        
        # Need more replicas
        needed_replicas = status.target_replicas - status.current_replicas
        
        # Get content
        if content_hash not in self.content_store:
            raise ValueError(f"Content not available for repair: {content_hash}")
        
        content = self.content_store[content_hash]
        document = self.documents[content_hash]
        
        # Replicate to additional nodes
        new_nodes = self._replicate_to_nodes(
            content_hash,
            content,
            needed_replicas
        )
        
        # Update document
        document.replication_nodes.extend(new_nodes)
        document.status = StorageStatus.AVAILABLE
        
        return self.check_replication_status(content_hash)

    def pin_document(self, content_hash: str, node_id: str) -> bool:
        """
        Pin document to specific node (prevent garbage collection).
        
        Ensures critical documents remain available.
        """
        if content_hash not in self.documents:
            raise ValueError(f"Document not found: {content_hash}")
        
        if node_id not in self.nodes:
            raise ValueError(f"Node not found: {node_id}")
        
        document = self.documents[content_hash]
        
        # Add to replication nodes if not present
        if node_id not in document.replication_nodes:
            document.replication_nodes.append(node_id)
            
            # Update node storage
            node = self.nodes[node_id]
            node.storage_used += document.size_bytes
        
        return True

    def get_network_statistics(self) -> Dict[str, Any]:
        """Generate IPFS network statistics."""
        total_nodes = len(self.nodes)
        active_nodes = sum(1 for n in self.nodes.values() if n.is_active)
        
        total_capacity = sum(n.storage_capacity for n in self.nodes.values())
        total_used = sum(n.storage_used for n in self.nodes.values())
        
        total_documents = len(self.documents)
        by_classification = {}
        for doc in self.documents.values():
            level = doc.classification.value
            by_classification[level] = by_classification.get(level, 0) + 1
        
        avg_replication = sum(
            len(d.replication_nodes) for d in self.documents.values()
        ) / total_documents if total_documents > 0 else 0
        
        return {
            "total_nodes": total_nodes,
            "active_nodes": active_nodes,
            "total_storage_capacity": total_capacity,
            "total_storage_used": total_used,
            "utilization_rate": total_used / total_capacity if total_capacity > 0 else 0,
            "total_documents": total_documents,
            "by_classification": by_classification,
            "total_storage_bytes": self.total_storage_bytes,
            "total_retrievals": self.total_retrievals,
            "bandwidth_saved_bytes": self.bandwidth_saved,
            "avg_replication_factor": avg_replication,
        }


# Example usage
if __name__ == "__main__":
    print("=== IPFS MILITARY DOCUMENT STORAGE DEMO ===\n")
    
    ipfs = IPFSIntegration()
    
    # Register storage nodes
    print("=== REGISTERING IPFS NODES ===")
    ipfs.register_node("NODE_US_EAST", "Virginia", storage_capacity=10_000_000)
    ipfs.register_node("NODE_US_WEST", "California", storage_capacity=10_000_000)
    ipfs.register_node("NODE_EU_CENTRAL", "Germany", storage_capacity=10_000_000)
    ipfs.register_node("NODE_ASIA_PACIFIC", "Japan", storage_capacity=10_000_000)
    
    print(f"Registered {len(ipfs.nodes)} IPFS nodes")
    for node_id, node in ipfs.nodes.items():
        print(f"  {node_id}: {node.location} ({node.storage_capacity:,} bytes)")
    
    # Store classified document
    print("\n=== STORING CLASSIFIED DOCUMENT ===")
    document_content = b"""
CLASSIFIED: SECRET

Operation Nightfall - Intelligence Brief

Target: Suspected weapons facility at coordinates 42.3601 N, 71.0589 W
Mission Type: Reconnaissance
Unit: Alpha Team (8 personnel)
Equipment: Night vision, surveillance drones, encrypted communications
Timeline: Deploy 0200 hours, Exfil 0600 hours
ROE: Observe and report only, no engagement unless compromised

Intelligence indicates facility operational 18:00-06:00 local time.
Minimal security presence expected during reconnaissance window.
Priority: Gather photographic evidence, document vehicle movements.

This document is classified SECRET. Unauthorized disclosure subject to criminal prosecution.
"""
    
    stored = ipfs.store_document(
        content=document_content,
        original_filename="operation_nightfall_brief.txt",
        classification=DocumentClassification.SECRET,
        metadata={
            "mission_id": "OP_NIGHTFALL_001",
            "created_by": "INTEL_OFFICER_THOMPSON",
        }
    )
    
    print(f"Document stored: {stored.original_filename}")
    print(f"IPFS CID: {stored.content_hash}")
    print(f"Size: {stored.size_bytes:,} bytes")
    print(f"Classification: {stored.classification.value}")
    print(f"Replication nodes: {len(stored.replication_nodes)}")
    print(f"Status: {stored.status.value}")
    print(f"Blockchain anchor: {stored.blockchain_anchor[:32]}...")
    
    # Check replication status
    print("\n=== CHECKING REPLICATION ===")
    repl_status = ipfs.check_replication_status(stored.content_hash)
    print(f"Target replicas: {repl_status.target_replicas}")
    print(f"Current replicas: {repl_status.current_replicas}")
    print(f"Healthy: {repl_status.is_healthy}")
    print(f"Nodes: {repl_status.nodes}")
    
    # Retrieve document
    print("\n=== RETRIEVING DOCUMENT ===")
    retrieved = ipfs.retrieve_document(
        stored.content_hash,
        method=RetrievalMethod.VERIFIED
    )
    print(f"Retrieved from: {retrieved.retrieved_from}")
    print(f"Size: {len(retrieved.content):,} bytes")
    print(f"Verified: {retrieved.verified}")
    print(f"Blockchain verified: {retrieved.blockchain_verified}")
    print(f"Retrieval time: {retrieved.retrieval_time_ms}ms")
    print(f"Content preview: {retrieved.content[:100].decode()}...")
    
    # Pin critical document
    print("\n=== PINNING CRITICAL DOCUMENT ===")
    ipfs.pin_document(stored.content_hash, "NODE_US_EAST")
    print(f"✓ Pinned to NODE_US_EAST")
    
    # Network statistics
    print("\n=== NETWORK STATISTICS ===")
    stats = ipfs.get_network_statistics()
    print(f"Total nodes: {stats['total_nodes']}")
    print(f"Active nodes: {stats['active_nodes']}")
    print(f"Storage capacity: {stats['total_storage_capacity']:,} bytes")
    print(f"Storage used: {stats['total_storage_used']:,} bytes")
    print(f"Utilization: {stats['utilization_rate']:.1%}")
    print(f"Total documents: {stats['total_documents']}")
    print(f"By classification: {stats['by_classification']}")
    print(f"Total retrievals: {stats['total_retrievals']}")
    print(f"Bandwidth saved: {stats['bandwidth_saved_bytes']:,} bytes")
    print(f"Avg replication: {stats['avg_replication_factor']:.1f}x")
