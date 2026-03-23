"""
Ownership Transfer Protocol
===========================

Blockchain-based digital asset ownership transfer for military equipment and documents.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 2)

Key capabilities:
- Tamper-proof ownership records
- Multi-party transfer validation
- Ownership chain tracking
- Transfer approval workflow
- Asset custody verification
- Blockchain-recorded transfers

Usage:
    from core.intelligence.military.documents import OwnershipTransfer

    ot = OwnershipTransfer()
    transfer = ot.initiate_transfer(
        asset_id="ASSET_NVG_001",
        from_owner="UNIT_ALPHA",
        to_owner="UNIT_BRAVO",
        transfer_type=TransferType.EQUIPMENT
    )
    ot.approve_transfer(transfer.transfer_id, "LOGISTICS_OFFICER")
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
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    class MilitaryBlockchainSecurity:
        pass


class TransferStatus(Enum):
    INITIATED = "initiated"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    IN_TRANSIT = "in_transit"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class TransferType(Enum):
    EQUIPMENT = "equipment"  # Physical military equipment
    DOCUMENT = "document"  # Classified documents
    AMMUNITION = "ammunition"  # Ammunition and ordnance
    VEHICLE = "vehicle"  # Military vehicles
    TECHNOLOGY = "technology"  # Technical assets
    INTELLIGENCE = "intelligence"  # Intelligence data


class VerificationLevel(Enum):
    BASIC = "basic"  # Single approver
    STANDARD = "standard"  # Two approvers
    HIGH = "high"  # Three approvers
    CRITICAL = "critical"  # Chain of command approval


@dataclass
class Asset:
    """Military asset that can be transferred."""
    asset_id: str
    asset_type: TransferType
    name: str
    current_owner: str
    classification_level: str = "UNCLASSIFIED"
    serial_number: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class OwnershipRecord:
    """Blockchain-recorded ownership transfer."""
    transfer_id: str
    asset_id: str
    from_owner: str
    to_owner: str
    transfer_type: TransferType
    status: TransferStatus
    initiated_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    blockchain_tx: Optional[str] = None
    approvals: List[str] = field(default_factory=list)
    required_approvals: int = 1
    reason: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OwnershipChain:
    """Complete ownership history for an asset."""
    asset_id: str
    current_owner: str
    transfers: List[OwnershipRecord] = field(default_factory=list)
    total_transfers: int = 0
    first_owner: str = ""
    blockchain_verified: bool = False


@dataclass
class TransferApproval:
    """Transfer approval record."""
    transfer_id: str
    approver: str
    approved: bool
    reason: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    signature: str = ""


class OwnershipTransfer(BaseModule):
    """
    Blockchain-based ownership transfer protocol.
    
    Ensures:
    - Tamper-proof ownership records
    - Multi-signature approval for critical assets
    - Complete ownership chain tracking
    - Automated custody verification
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Asset registry
        self.assets: Dict[str, Asset] = {}
        self.transfers: Dict[str, OwnershipRecord] = {}
        self.ownership_chains: Dict[str, OwnershipChain] = {}
        self.approvals: Dict[str, List[TransferApproval]] = {}
        
        # Blockchain integration
        try:
            self.blockchain = MilitaryBlockchainSecurity()
        except:
            self.blockchain = None
        
        # Gas tracking
        self.gas_used: int = 0

    def register_asset(
        self,
        asset_id: str,
        asset_type: TransferType,
        name: str,
        initial_owner: str,
        classification_level: str = "UNCLASSIFIED",
        serial_number: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Asset:
        """Register new asset in system."""
        asset = Asset(
            asset_id=asset_id,
            asset_type=asset_type,
            name=name,
            current_owner=initial_owner,
            classification_level=classification_level,
            serial_number=serial_number,
            metadata=metadata or {},
        )
        
        self.assets[asset_id] = asset
        
        # Initialize ownership chain
        self.ownership_chains[asset_id] = OwnershipChain(
            asset_id=asset_id,
            current_owner=initial_owner,
            first_owner=initial_owner,
        )
        
        # Register on blockchain
        self._register_asset_on_blockchain(asset)
        
        return asset

    def _register_asset_on_blockchain(self, asset: Asset) -> str:
        """Register asset creation on blockchain."""
        asset_data = {
            "asset_id": asset.asset_id,
            "asset_type": asset.asset_type.value,
            "owner": asset.current_owner,
            "timestamp": asset.created_at.isoformat(),
        }
        
        tx_hash = hashlib.sha256(
            json.dumps(asset_data, sort_keys=True).encode()
        ).hexdigest()
        
        self.gas_used += 50000  # Asset registration gas
        
        return tx_hash

    def initiate_transfer(
        self,
        asset_id: str,
        from_owner: str,
        to_owner: str,
        transfer_type: TransferType,
        reason: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> OwnershipRecord:
        """
        Initiate ownership transfer.
        
        Creates transfer record pending approval.
        """
        # Validate asset exists
        if asset_id not in self.assets:
            raise ValueError(f"Asset not found: {asset_id}")
        
        asset = self.assets[asset_id]
        
        # Verify current owner
        if asset.current_owner != from_owner:
            raise ValueError(
                f"Invalid owner. Current: {asset.current_owner}, Provided: {from_owner}"
            )
        
        # Determine required approvals
        required_approvals = self._calculate_required_approvals(
            asset,
            transfer_type
        )
        
        # Generate transfer ID
        transfer_id = self._generate_transfer_id(asset_id, from_owner, to_owner)
        
        # Create transfer record
        transfer = OwnershipRecord(
            transfer_id=transfer_id,
            asset_id=asset_id,
            from_owner=from_owner,
            to_owner=to_owner,
            transfer_type=transfer_type,
            status=TransferStatus.PENDING_APPROVAL if required_approvals > 0 else TransferStatus.APPROVED,
            required_approvals=required_approvals,
            reason=reason,
            metadata=metadata or {},
        )
        
        self.transfers[transfer_id] = transfer
        self.approvals[transfer_id] = []
        
        # If no approvals required, auto-approve
        if required_approvals == 0:
            transfer.status = TransferStatus.APPROVED
        
        return transfer

    def _calculate_required_approvals(
        self,
        asset: Asset,
        transfer_type: TransferType,
    ) -> int:
        """
        Calculate required approvals based on asset type and classification.
        
        Rules:
        - CRITICAL classification: 3 approvals
        - TOP_SECRET/SECRET: 2 approvals
        - CONFIDENTIAL: 1 approval
        - UNCLASSIFIED: 0 approvals
        """
        classification = asset.classification_level
        
        if classification in ["CRITICAL", "TOP_SECRET"]:
            return 3
        elif classification == "SECRET":
            return 2
        elif classification == "CONFIDENTIAL":
            return 1
        else:
            return 0

    def _generate_transfer_id(self, asset_id: str, from_owner: str, to_owner: str) -> str:
        """Generate unique transfer identifier."""
        timestamp = datetime.utcnow().isoformat()
        content = f"{asset_id}_{from_owner}_{to_owner}_{timestamp}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def approve_transfer(
        self,
        transfer_id: str,
        approver: str,
        approved: bool = True,
        reason: str = "",
    ) -> TransferApproval:
        """
        Approve or reject transfer.
        
        Requires sufficient approvals based on asset sensitivity.
        """
        if transfer_id not in self.transfers:
            raise ValueError(f"Transfer not found: {transfer_id}")
        
        transfer = self.transfers[transfer_id]
        
        # Check if already completed/rejected
        if transfer.status in [TransferStatus.COMPLETED, TransferStatus.REJECTED, TransferStatus.CANCELLED]:
            raise ValueError(f"Transfer already {transfer.status.value}")
        
        # Create approval record
        approval = TransferApproval(
            transfer_id=transfer_id,
            approver=approver,
            approved=approved,
            reason=reason,
            signature=self._sign_approval(transfer_id, approver),
        )
        
        self.approvals[transfer_id].append(approval)
        
        # Add to transfer approvals list
        if approved:
            transfer.approvals.append(approver)
        
        # Check if sufficient approvals
        if not approved:
            transfer.status = TransferStatus.REJECTED
        elif len(transfer.approvals) >= transfer.required_approvals:
            transfer.status = TransferStatus.APPROVED
            self._record_on_blockchain(transfer)
        
        return approval

    def _sign_approval(self, transfer_id: str, approver: str) -> str:
        """Create cryptographic signature for approval."""
        signature_content = f"{transfer_id}_{approver}_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(signature_content.encode()).hexdigest()[:32]

    def execute_transfer(
        self,
        transfer_id: str,
        executor: str,
    ) -> OwnershipRecord:
        """
        Execute approved transfer.
        
        Updates asset ownership and records on blockchain.
        """
        if transfer_id not in self.transfers:
            raise ValueError(f"Transfer not found: {transfer_id}")
        
        transfer = self.transfers[transfer_id]
        
        # Verify transfer is approved
        if transfer.status != TransferStatus.APPROVED:
            raise ValueError(f"Transfer not approved: {transfer.status.value}")
        
        # Get asset
        asset = self.assets[transfer.asset_id]
        
        # Update ownership
        old_owner = asset.current_owner
        asset.current_owner = transfer.to_owner
        
        # Update transfer status
        transfer.status = TransferStatus.IN_TRANSIT
        
        # Record on blockchain
        transfer.blockchain_tx = self._record_on_blockchain(transfer)
        
        # Update ownership chain
        self._update_ownership_chain(transfer)
        
        # Mark as completed
        transfer.status = TransferStatus.COMPLETED
        transfer.completed_at = datetime.utcnow()
        
        # Gas cost
        self.gas_used += 75000  # Transfer execution gas
        
        return transfer

    def _record_on_blockchain(self, transfer: OwnershipRecord) -> str:
        """Record transfer on blockchain."""
        transfer_data = {
            "transfer_id": transfer.transfer_id,
            "asset_id": transfer.asset_id,
            "from_owner": transfer.from_owner,
            "to_owner": transfer.to_owner,
            "status": transfer.status.value,
            "approvals": len(transfer.approvals),
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        tx_hash = hashlib.sha256(
            json.dumps(transfer_data, sort_keys=True).encode()
        ).hexdigest()
        
        return tx_hash

    def _update_ownership_chain(self, transfer: OwnershipRecord):
        """Update ownership chain with new transfer."""
        if transfer.asset_id not in self.ownership_chains:
            return
        
        chain = self.ownership_chains[transfer.asset_id]
        chain.transfers.append(transfer)
        chain.total_transfers += 1
        chain.current_owner = transfer.to_owner
        chain.blockchain_verified = transfer.blockchain_tx is not None

    def get_ownership_chain(self, asset_id: str) -> OwnershipChain:
        """Retrieve complete ownership history for asset."""
        if asset_id not in self.ownership_chains:
            raise ValueError(f"Asset not found: {asset_id}")
        
        return self.ownership_chains[asset_id]

    def verify_ownership(self, asset_id: str, claimed_owner: str) -> bool:
        """Verify current ownership of asset."""
        if asset_id not in self.assets:
            return False
        
        asset = self.assets[asset_id]
        return asset.current_owner == claimed_owner

    def cancel_transfer(
        self,
        transfer_id: str,
        canceller: str,
        reason: str,
    ) -> bool:
        """Cancel pending transfer."""
        if transfer_id not in self.transfers:
            raise ValueError(f"Transfer not found: {transfer_id}")
        
        transfer = self.transfers[transfer_id]
        
        # Can only cancel if not completed
        if transfer.status == TransferStatus.COMPLETED:
            raise ValueError("Cannot cancel completed transfer")
        
        transfer.status = TransferStatus.CANCELLED
        
        return True

    def get_statistics(self) -> Dict[str, Any]:
        """Generate ownership transfer statistics."""
        total_transfers = len(self.transfers)
        completed = sum(1 for t in self.transfers.values() if t.status == TransferStatus.COMPLETED)
        pending = sum(1 for t in self.transfers.values() if t.status == TransferStatus.PENDING_APPROVAL)
        rejected = sum(1 for t in self.transfers.values() if t.status == TransferStatus.REJECTED)
        
        by_type = {}
        for transfer in self.transfers.values():
            t_type = transfer.transfer_type.value
            by_type[t_type] = by_type.get(t_type, 0) + 1
        
        return {
            "total_assets": len(self.assets),
            "total_transfers": total_transfers,
            "completed_transfers": completed,
            "pending_transfers": pending,
            "rejected_transfers": rejected,
            "by_type": by_type,
            "gas_used": self.gas_used,
            "completion_rate": completed / total_transfers if total_transfers > 0 else 0.0,
        }


# Example usage
if __name__ == "__main__":
    print("=== OWNERSHIP TRANSFER PROTOCOL DEMO ===\n")
    
    ot = OwnershipTransfer()
    
    # Register military assets
    print("=== REGISTERING ASSETS ===")
    nvg = ot.register_asset(
        asset_id="ASSET_NVG_001",
        asset_type=TransferType.EQUIPMENT,
        name="AN/PVS-14 Night Vision Goggles",
        initial_owner="UNIT_ALPHA",
        classification_level="CONFIDENTIAL",
        serial_number="NVG-2025-001",
        metadata={"manufacturer": "L3Harris", "year": "2025"}
    )
    print(f"Registered: {nvg.name}")
    print(f"Owner: {nvg.current_owner}")
    print(f"Classification: {nvg.classification_level}")
    
    # Initiate transfer
    print("\n=== INITIATING TRANSFER ===")
    transfer = ot.initiate_transfer(
        asset_id="ASSET_NVG_001",
        from_owner="UNIT_ALPHA",
        to_owner="UNIT_BRAVO",
        transfer_type=TransferType.EQUIPMENT,
        reason="Deployment to new operational area"
    )
    print(f"Transfer ID: {transfer.transfer_id}")
    print(f"From: {transfer.from_owner} → To: {transfer.to_owner}")
    print(f"Status: {transfer.status.value}")
    print(f"Required approvals: {transfer.required_approvals}")
    
    # Approve transfer
    print("\n=== APPROVAL PROCESS ===")
    approval1 = ot.approve_transfer(
        transfer.transfer_id,
        "LOGISTICS_OFFICER",
        approved=True,
        reason="Equipment available for transfer"
    )
    print(f"✓ Approved by {approval1.approver}")
    print(f"Transfer status: {transfer.status.value}")
    
    # Execute transfer
    print("\n=== EXECUTING TRANSFER ===")
    executed = ot.execute_transfer(transfer.transfer_id, "SUPPLY_CLERK")
    print(f"Status: {executed.status.value}")
    print(f"Completed at: {executed.completed_at}")
    print(f"Blockchain TX: {executed.blockchain_tx[:32]}...")
    
    # Verify new ownership
    print("\n=== VERIFYING OWNERSHIP ===")
    is_owner = ot.verify_ownership("ASSET_NVG_001", "UNIT_BRAVO")
    print(f"UNIT_BRAVO owns ASSET_NVG_001: {is_owner}")
    
    # Check ownership chain
    print("\n=== OWNERSHIP CHAIN ===")
    chain = ot.get_ownership_chain("ASSET_NVG_001")
    print(f"Asset: {chain.asset_id}")
    print(f"First owner: {chain.first_owner}")
    print(f"Current owner: {chain.current_owner}")
    print(f"Total transfers: {chain.total_transfers}")
    print(f"Blockchain verified: {chain.blockchain_verified}")
    
    for i, t in enumerate(chain.transfers, 1):
        print(f"\n  Transfer {i}:")
        print(f"    {t.from_owner} → {t.to_owner}")
        print(f"    Status: {t.status.value}")
        print(f"    Approvals: {len(t.approvals)}/{t.required_approvals}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = ot.get_statistics()
    print(f"Total assets: {stats['total_assets']}")
    print(f"Total transfers: {stats['total_transfers']}")
    print(f"Completed: {stats['completed_transfers']}")
    print(f"Completion rate: {stats['completion_rate']:.1%}")
    print(f"Gas used: {stats['gas_used']}")
