"""
Military Document Management Package
====================================

Blockchain-based tamper-proof document management for military operations.

Group 2: Document Management
- blockchain_document_mgmt: Ethereum-based document sharing with gas optimization
- ownership_transfer: Digital asset ownership protocols
- ipfs_integration: Distributed storage for military documents
"""

from __future__ import annotations

# Import all Group 2 modules
from .blockchain_document_mgmt import (
    BlockchainDocumentManager,
    MilitaryDocument,
    DocumentStatus,
    DocumentClassification,
    DocumentOperation,
)

from .ownership_transfer import (
    OwnershipTransfer,
    OwnershipRecord,
    TransferStatus,
    TransferType,
    OwnershipChain,
)

from .ipfs_integration import (
    IPFSIntegration,
    IPFSDocument,
    StorageStatus,
    RetrievalMethod,
    DistributionNode,
)

__all__ = [
    # Document Management
    "BlockchainDocumentManager",
    "MilitaryDocument",
    "DocumentStatus",
    "DocumentClassification",
    "DocumentOperation",
    
    # Ownership Transfer
    "OwnershipTransfer",
    "OwnershipRecord",
    "TransferStatus",
    "TransferType",
    "OwnershipChain",
    
    # IPFS Integration
    "IPFSIntegration",
    "IPFSDocument",
    "StorageStatus",
    "RetrievalMethod",
    "DistributionNode",
]
