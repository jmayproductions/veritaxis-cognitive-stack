"""
Military Blockchain Package
===========================

Military-grade blockchain security systems for defense applications.
Based on "AI for Military Applications with Blockchain" (Gururaj H., 2025)

Modules:
- security: Core blockchain security primitives
- double_encryption: Military-grade double encryption system
- smart_contracts_compliance: Automated compliance verification
- decentralized_command: Decentralized command & control
- document_mgmt: Tamper-proof document management
- ownership_transfer: Digital asset ownership protocols
- ipfs_integration: Distributed storage integration

Usage:
    from core.intelligence.military.blockchain import MilitaryBlockchainSecurity
    
    security = MilitaryBlockchainSecurity()
    encrypted = security.double_encrypt(data, private_key, shared_key)
"""

from __future__ import annotations

# Import all Group 1 modules
from .security import (
    MilitaryBlockchainSecurity,
    Block,
    Transaction,
    ConsensusType,
)

from .double_encryption import (
    DoubleEncryption,
    KeyType,
    EncryptedData,
    KeyMaterial,
)

from .smart_contracts_compliance import (
    SmartContractCompliance,
    SmartContract,
    ComplianceRule,
    ComplianceResult,
    RegulationType,
    ComplianceStatus,
    ActionType,
)

from .decentralized_command import (
    DecentralizedCommand,
    CommandNode,
    MilitaryOrder,
    OrderStatus,
    OrderPriority,
    CommandRank,
)

__all__ = [
    # Blockchain Security
    "MilitaryBlockchainSecurity",
    "Block",
    "Transaction",
    "ConsensusType",
    
    # Double Encryption
    "DoubleEncryption",
    "KeyType",
    "EncryptedData",
    "KeyMaterial",
    
    # Smart Contracts
    "SmartContractCompliance",
    "SmartContract",
    "ComplianceRule",
    "ComplianceResult",
    "RegulationType",
    "ComplianceStatus",
    "ActionType",
    
    # Decentralized Command
    "DecentralizedCommand",
    "CommandNode",
    "MilitaryOrder",
    "OrderStatus",
    "OrderPriority",
    "CommandRank",
]
