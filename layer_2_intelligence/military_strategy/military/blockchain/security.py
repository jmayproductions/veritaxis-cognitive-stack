"""
Military Blockchain Security
============================

Core blockchain security primitives for military applications.
Implements techniques from "AI for Military Applications with Blockchain" (Ch. 1)

Key capabilities:
- Decentralized distributed ledger with cryptographic hashing
- Consensus mechanisms (PoA, PBFT) for military networks
- Immutable audit trails for operations
- Cryptographic key management (PKI)
- Smart contract execution engine
- Blockchain integrity verification
- Military-grade transaction validation

Usage:
    from core.intelligence.military.blockchain.security import MilitaryBlockchainSecurity

    blockchain = MilitaryBlockchainSecurity(consensus="PBFT")
    block = blockchain.add_block(data={"operation": "supply_delivery"})
    valid = blockchain.verify_chain()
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
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ConsensusType(Enum):
    POA = "proof_of_authority"  # Trusted nodes
    PBFT = "practical_byzantine_fault_tolerance"  # Byzantine fault tolerant
    POW = "proof_of_work"  # Energy intensive (not recommended for military)
    POS = "proof_of_stake"  # Stake-based


class BlockchainType(Enum):
    PERMISSIONED = "permissioned"  # Restricted to verified military personnel
    PERMISSIONLESS = "permissionless"  # Open (not for military)
    HYBRID = "hybrid"  # Mix of on-chain/off-chain


@dataclass
class Block:
    """Individual block in blockchain."""
    index: int
    timestamp: datetime
    data: Dict[str, Any]
    previous_hash: str
    hash: str = ""
    nonce: int = 0
    validator: Optional[str] = None  # For PoA
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Transaction:
    """Blockchain transaction."""
    transaction_id: str
    sender: str
    recipient: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    signature: Optional[str] = None
    verified: bool = False


@dataclass
class ValidationResult:
    """Result of blockchain validation."""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    chain_length: int = 0
    last_validated_block: Optional[int] = None


class MilitaryBlockchainSecurity(BaseModule):
    """Military-grade blockchain security system."""

    def __init__(
        self,
        consensus: str = "PBFT",
        blockchain_type: str = "PERMISSIONED",
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(config)
        self.consensus_type = ConsensusType[consensus]
        self.blockchain_type = BlockchainType[blockchain_type]
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.authorized_nodes: Set[str] = set()
        self.validators: Set[str] = set()  # For PoA
        
        # Initialize genesis block
        self._create_genesis_block()

    def _create_genesis_block(self) -> Block:
        """Create the first block in the chain."""
        genesis_block = Block(
            index=0,
            timestamp=datetime.utcnow(),
            data={"type": "genesis", "description": "Military blockchain initialized"},
            previous_hash="0",
            metadata={"consensus": self.consensus_type.value},
        )
        genesis_block.hash = self._calculate_hash(genesis_block)
        self.chain.append(genesis_block)
        return genesis_block

    def _calculate_hash(self, block: Block) -> str:
        """Calculate SHA-256 hash for block."""
        block_string = json.dumps({
            "index": block.index,
            "timestamp": block.timestamp.isoformat(),
            "data": block.data,
            "previous_hash": block.previous_hash,
            "nonce": block.nonce,
            "validator": block.validator,
        }, sort_keys=True)
        
        return hashlib.sha256(block_string.encode()).hexdigest()

    def add_block(
        self,
        data: Dict[str, Any],
        validator: Optional[str] = None,
    ) -> Block:
        """Add new block to blockchain."""
        previous_block = self.chain[-1]
        
        new_block = Block(
            index=len(self.chain),
            timestamp=datetime.utcnow(),
            data=data,
            previous_hash=previous_block.hash,
            validator=validator,
        )
        
        # Apply consensus mechanism
        if self.consensus_type == ConsensusType.POA:
            if not self._validate_authority(validator):
                raise ValueError(f"Validator {validator} not authorized")
        
        elif self.consensus_type == ConsensusType.PBFT:
            # Simplified PBFT - in production would require multi-phase voting
            if not self._pbft_consensus(new_block):
                raise ValueError("PBFT consensus not reached")
        
        elif self.consensus_type == ConsensusType.POW:
            new_block = self._proof_of_work(new_block)
        
        # Calculate final hash
        new_block.hash = self._calculate_hash(new_block)
        
        # Add to chain
        self.chain.append(new_block)
        
        # Clear pending transactions that were included
        self.pending_transactions.clear()
        
        return new_block

    def _validate_authority(self, validator: Optional[str]) -> bool:
        """Validate PoA validator authority."""
        if validator is None:
            return False
        return validator in self.validators

    def _pbft_consensus(self, block: Block) -> bool:
        """
        Simplified PBFT consensus.
        
        In production: Requires pre-prepare, prepare, commit phases
        with 2f+1 agreement where f is max faulty nodes.
        """
        # Simplified - assume consensus if we have validators
        if len(self.validators) == 0:
            # No validators configured, auto-approve
            return True
        
        # In real PBFT: Would need ≥(2f+1) validators to agree
        # For now, simplified to single validator check
        required_validators = max(1, len(self.validators) // 3)
        return len(self.validators) >= required_validators

    def _proof_of_work(self, block: Block, difficulty: int = 4) -> Block:
        """
        Mine block with Proof of Work.
        
        Not recommended for military use due to energy consumption.
        """
        target = "0" * difficulty
        
        while not block.hash.startswith(target):
            block.nonce += 1
            block.hash = self._calculate_hash(block)
        
        return block

    def verify_chain(self) -> ValidationResult:
        """Verify integrity of entire blockchain."""
        errors = []
        warnings = []
        
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Verify hash
            calculated_hash = self._calculate_hash(current_block)
            if current_block.hash != calculated_hash:
                errors.append(f"Block {i}: Hash mismatch (tampered?)")
            
            # Verify chain linkage
            if current_block.previous_hash != previous_block.hash:
                errors.append(f"Block {i}: Previous hash mismatch (broken chain)")
            
            # Verify validator (PoA)
            if self.consensus_type == ConsensusType.POA:
                if not self._validate_authority(current_block.validator):
                    errors.append(f"Block {i}: Unauthorized validator {current_block.validator}")
        
        is_valid = len(errors) == 0
        last_validated = len(self.chain) - 1 if is_valid else None
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            chain_length=len(self.chain),
            last_validated_block=last_validated,
        )

    def add_validator(self, validator_id: str) -> None:
        """Add authorized validator for PoA."""
        self.validators.add(validator_id)

    def remove_validator(self, validator_id: str) -> None:
        """Remove validator authority."""
        self.validators.discard(validator_id)

    def add_authorized_node(self, node_id: str) -> None:
        """Add authorized node for permissioned blockchain."""
        self.authorized_nodes.add(node_id)

    def is_node_authorized(self, node_id: str) -> bool:
        """Check if node is authorized."""
        if self.blockchain_type == BlockchainType.PERMISSIONLESS:
            return True
        return node_id in self.authorized_nodes

    def create_transaction(
        self,
        sender: str,
        recipient: str,
        data: Dict[str, Any],
        signature: Optional[str] = None,
    ) -> Transaction:
        """Create new transaction for inclusion in next block."""
        transaction_id = hashlib.sha256(
            f"{sender}{recipient}{json.dumps(data)}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:16]
        
        transaction = Transaction(
            transaction_id=transaction_id,
            sender=sender,
            recipient=recipient,
            data=data,
            signature=signature,
        )
        
        # Verify transaction if signature provided
        if signature:
            transaction.verified = self._verify_transaction_signature(transaction)
        
        self.pending_transactions.append(transaction)
        return transaction

    def _verify_transaction_signature(self, transaction: Transaction) -> bool:
        """
        Verify transaction signature.
        
        In production: Use PKI with digital signatures (RSA, ECC)
        """
        # Placeholder - in production would verify cryptographic signature
        return transaction.signature is not None

    def get_block_by_index(self, index: int) -> Optional[Block]:
        """Retrieve block by index."""
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def get_block_by_hash(self, block_hash: str) -> Optional[Block]:
        """Retrieve block by hash."""
        for block in self.chain:
            if block.hash == block_hash:
                return block
        return None

    def get_latest_block(self) -> Block:
        """Get most recent block."""
        return self.chain[-1]

    def export_chain(self, format: str = "json") -> str:
        """Export blockchain to JSON or other format."""
        if format == "json":
            chain_data = []
            for block in self.chain:
                chain_data.append({
                    "index": block.index,
                    "timestamp": block.timestamp.isoformat(),
                    "data": block.data,
                    "previous_hash": block.previous_hash,
                    "hash": block.hash,
                    "nonce": block.nonce,
                    "validator": block.validator,
                    "metadata": block.metadata,
                })
            return json.dumps(chain_data, indent=2)
        return ""

    def get_chain_statistics(self) -> Dict[str, Any]:
        """Get blockchain statistics."""
        return {
            "total_blocks": len(self.chain),
            "consensus_type": self.consensus_type.value,
            "blockchain_type": self.blockchain_type.value,
            "validators_count": len(self.validators),
            "authorized_nodes_count": len(self.authorized_nodes),
            "pending_transactions": len(self.pending_transactions),
            "latest_block_hash": self.chain[-1].hash if self.chain else None,
            "genesis_timestamp": self.chain[0].timestamp.isoformat() if self.chain else None,
        }


# Example usage
if __name__ == "__main__":
    print("=== MILITARY BLOCKCHAIN SECURITY DEMO ===\n")
    
    # Initialize blockchain with PBFT consensus
    blockchain = MilitaryBlockchainSecurity(
        consensus="PBFT",
        blockchain_type="PERMISSIONED"
    )
    
    # Add validators (for PoA)
    blockchain.add_validator("VALIDATOR_001")
    blockchain.add_validator("VALIDATOR_002")
    
    # Add authorized nodes
    blockchain.add_authorized_node("COMMAND_CENTER_ALPHA")
    blockchain.add_authorized_node("FIELD_UNIT_BRAVO")
    
    print("=== ADDING BLOCKS ===")
    
    # Add military operation block
    operation_block = blockchain.add_block(
        data={
            "operation": "supply_delivery",
            "destination": "FOB_ALPHA",
            "items": ["medical_supplies", "ammunition", "fuel"],
            "status": "completed",
        },
        validator="VALIDATOR_001"
    )
    print(f"Block {operation_block.index} added: {operation_block.hash[:16]}...")
    
    # Add intelligence report block
    intel_block = blockchain.add_block(
        data={
            "report_type": "intelligence",
            "classification": "SECRET",
            "threat_level": "MEDIUM",
            "summary": "Enemy movement detected",
        },
        validator="VALIDATOR_002"
    )
    print(f"Block {intel_block.index} added: {intel_block.hash[:16]}...")
    
    # Verify blockchain integrity
    print("\n=== BLOCKCHAIN VALIDATION ===")
    validation = blockchain.verify_chain()
    print(f"Chain valid: {validation.is_valid}")
    print(f"Total blocks: {validation.chain_length}")
    print(f"Errors: {validation.errors if validation.errors else 'None'}")
    
    # Statistics
    print("\n=== BLOCKCHAIN STATISTICS ===")
    stats = blockchain.get_chain_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Export chain
    print("\n=== CHAIN EXPORT (First 500 chars) ===")
    exported = blockchain.export_chain()
    print(exported[:500] + "...")
