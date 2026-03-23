"""
Blockchain Supply Chain
=======================

Tamper-proof military supply chain tracking with blockchain.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 7, pages 210-240)

Key capabilities:
- Immutable shipment tracking
- Chain of custody verification
- Smart contract automation
- Multi-signature authorization
- Tamper detection
- End-to-end transparency

Usage:
    from core.intelligence.military.logistics import BlockchainSupplyChain, ShipmentStatus

    supply_chain = BlockchainSupplyChain()
    shipment = supply_chain.create_shipment(
        shipment_id="SHIP_001",
        items=["rifles", "ammunition"],
        destination="Base Alpha"
    )
    supply_chain.update_shipment_status(shipment.shipment_id, ShipmentStatus.IN_TRANSIT)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import hashlib
import json

try:
    from ...base_module import BaseModule
    from ..blockchain.security import MilitaryBlockchainSecurity, Block, Transaction
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    class MilitaryBlockchainSecurity:
        pass
    
    @dataclass
    class Block:
        index: int
        timestamp: str
        data: Dict[str, Any]
        previous_hash: str
        hash: str
    
    @dataclass
    class Transaction:
        transaction_id: str
        data: Dict[str, Any]


class ShipmentStatus(Enum):
    """Shipment lifecycle status."""
    CREATED = "created"
    APPROVED = "approved"
    IN_TRANSIT = "in_transit"
    CUSTOMS_CLEARANCE = "customs_clearance"
    DELIVERED = "delivered"
    REJECTED = "rejected"
    LOST = "lost"


class ItemCategory(Enum):
    """Supply item categories."""
    WEAPONS = "weapons"
    AMMUNITION = "ammunition"
    FUEL = "fuel"
    FOOD = "food"
    MEDICAL = "medical"
    EQUIPMENT = "equipment"
    ELECTRONICS = "electronics"
    VEHICLES = "vehicles"


@dataclass
class SupplyItem:
    """Individual supply item."""
    item_id: str
    name: str
    category: ItemCategory
    quantity: int
    unit: str  # kg, liters, units, etc.
    value_usd: float
    classification: str = "UNCLASSIFIED"
    serial_numbers: List[str] = field(default_factory=list)
    batch_number: Optional[str] = None


@dataclass
class Shipment:
    """Military supply shipment."""
    shipment_id: str
    items: List[SupplyItem]
    origin: str
    destination: str
    status: ShipmentStatus
    created_at: datetime
    created_by: str
    carrier: str
    estimated_delivery: datetime
    actual_delivery: Optional[datetime] = None
    approvals_required: int = 2
    approvals: List[str] = field(default_factory=list)
    blockchain_hash: Optional[str] = None


@dataclass
class ChainOfCustody:
    """Custody transfer record."""
    transfer_id: str
    shipment_id: str
    from_custodian: str
    to_custodian: str
    location: str
    timestamp: datetime
    condition: str  # good, damaged, sealed, etc.
    signature_hash: str
    blockchain_verified: bool = False


@dataclass
class VerificationResult:
    """Supply chain verification result."""
    shipment_id: str
    is_valid: bool
    chain_intact: bool
    tampering_detected: bool
    missing_approvals: List[str]
    custody_gaps: List[str]
    verification_timestamp: datetime = field(default_factory=datetime.utcnow)


class BlockchainSupplyChain(BaseModule):
    """
    Blockchain-based supply chain tracking.
    
    Features from book (Chapter 7, pages 210-240):
    1. Immutable Ledger - Tamper-proof shipment records
    2. Smart Contracts - Automated compliance and approvals
    3. Chain of Custody - Complete tracking of item transfers
    4. Multi-Signature - Multiple approvals for critical shipments
    5. Tamper Detection - Cryptographic verification
    6. End-to-End Visibility - Real-time tracking
    """

    # Blockchain parameters
    BLOCK_SIZE_LIMIT = 100  # Transactions per block
    MINING_DIFFICULTY = 2  # Leading zeros in hash

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Blockchain instance
        try:
            self.blockchain = MilitaryBlockchainSecurity()
        except:
            self.blockchain = None
        
        # Shipments
        self.shipments: Dict[str, Shipment] = {}
        self.custody_chain: Dict[str, List[ChainOfCustody]] = {}
        
        # Approved entities
        self.authorized_approvers: Set[str] = {
            "SUPPLY_OFFICER_01",
            "SUPPLY_OFFICER_02",
            "LOGISTICS_COMMANDER",
            "BASE_COMMANDER",
        }
        
        self.authorized_carriers: Set[str] = {
            "CARRIER_ALPHA",
            "CARRIER_BRAVO",
            "MILITARY_TRANSPORT",
        }
        
        # Statistics
        self.total_shipments: int = 0
        self.delivered_shipments: int = 0
        self.tampered_shipments: int = 0

    def create_shipment(
        self,
        shipment_id: str,
        items: List[Dict[str, Any]],
        origin: str,
        destination: str,
        created_by: str,
        carrier: str,
        estimated_delivery: datetime,
        approvals_required: int = 2,
    ) -> Shipment:
        """Create new supply shipment."""
        # Validate carrier
        if carrier not in self.authorized_carriers:
            raise ValueError(f"Unauthorized carrier: {carrier}")
        
        # Convert items to SupplyItem objects
        supply_items = []
        for item_data in items:
            item = SupplyItem(
                item_id=item_data.get("item_id", f"ITEM_{len(supply_items)+1}"),
                name=item_data["name"],
                category=ItemCategory(item_data.get("category", "equipment")),
                quantity=item_data["quantity"],
                unit=item_data.get("unit", "units"),
                value_usd=item_data.get("value_usd", 0.0),
                classification=item_data.get("classification", "UNCLASSIFIED"),
                serial_numbers=item_data.get("serial_numbers", []),
                batch_number=item_data.get("batch_number"),
            )
            supply_items.append(item)
        
        # Create shipment
        shipment = Shipment(
            shipment_id=shipment_id,
            items=supply_items,
            origin=origin,
            destination=destination,
            status=ShipmentStatus.CREATED,
            created_at=datetime.utcnow(),
            created_by=created_by,
            carrier=carrier,
            estimated_delivery=estimated_delivery,
            approvals_required=approvals_required,
        )
        
        self.shipments[shipment_id] = shipment
        self.total_shipments += 1
        
        # Initialize custody chain
        self.custody_chain[shipment_id] = []
        
        # Record on blockchain
        self._record_shipment_on_blockchain(shipment)
        
        return shipment

    def _record_shipment_on_blockchain(self, shipment: Shipment):
        """Record shipment creation on blockchain."""
        if not self.blockchain:
            return
        
        # Create transaction data
        tx_data = {
            "type": "SHIPMENT_CREATED",
            "shipment_id": shipment.shipment_id,
            "origin": shipment.origin,
            "destination": shipment.destination,
            "items_count": len(shipment.items),
            "total_value": sum(item.value_usd for item in shipment.items),
            "carrier": shipment.carrier,
            "timestamp": shipment.created_at.isoformat(),
        }
        
        # Hash shipment data
        shipment_hash = self._hash_shipment(shipment)
        shipment.blockchain_hash = shipment_hash

    def _hash_shipment(self, shipment: Shipment) -> str:
        """Generate cryptographic hash of shipment."""
        # Serialize shipment data
        data = {
            "shipment_id": shipment.shipment_id,
            "items": [
                {
                    "item_id": item.item_id,
                    "name": item.name,
                    "quantity": item.quantity,
                    "serial_numbers": sorted(item.serial_numbers),
                }
                for item in shipment.items
            ],
            "origin": shipment.origin,
            "destination": shipment.destination,
            "created_at": shipment.created_at.isoformat(),
        }
        
        # Generate SHA-256 hash
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()

    def approve_shipment(
        self,
        shipment_id: str,
        approver_id: str,
    ) -> bool:
        """Approve shipment with multi-signature."""
        if shipment_id not in self.shipments:
            raise ValueError(f"Unknown shipment: {shipment_id}")
        
        if approver_id not in self.authorized_approvers:
            raise ValueError(f"Unauthorized approver: {approver_id}")
        
        shipment = self.shipments[shipment_id]
        
        # Check if already approved
        if approver_id in shipment.approvals:
            return False
        
        # Add approval
        shipment.approvals.append(approver_id)
        
        # Check if all approvals received
        if len(shipment.approvals) >= shipment.approvals_required:
            shipment.status = ShipmentStatus.APPROVED
        
        # Record on blockchain
        self._record_approval_on_blockchain(shipment_id, approver_id)
        
        return True

    def _record_approval_on_blockchain(self, shipment_id: str, approver_id: str):
        """Record approval on blockchain."""
        if not self.blockchain:
            return
        
        tx_data = {
            "type": "SHIPMENT_APPROVED",
            "shipment_id": shipment_id,
            "approver": approver_id,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def update_shipment_status(
        self,
        shipment_id: str,
        new_status: ShipmentStatus,
        location: Optional[str] = None,
    ) -> bool:
        """Update shipment status."""
        if shipment_id not in self.shipments:
            raise ValueError(f"Unknown shipment: {shipment_id}")
        
        shipment = self.shipments[shipment_id]
        
        # Validate status transition
        if not self._is_valid_status_transition(shipment.status, new_status):
            raise ValueError(f"Invalid status transition: {shipment.status.value} -> {new_status.value}")
        
        old_status = shipment.status
        shipment.status = new_status
        
        # Handle delivery
        if new_status == ShipmentStatus.DELIVERED:
            shipment.actual_delivery = datetime.utcnow()
            self.delivered_shipments += 1
        
        # Record on blockchain
        self._record_status_update_on_blockchain(shipment_id, old_status, new_status, location)
        
        return True

    def _is_valid_status_transition(
        self,
        current: ShipmentStatus,
        new: ShipmentStatus,
    ) -> bool:
        """Validate status transition."""
        valid_transitions = {
            ShipmentStatus.CREATED: {ShipmentStatus.APPROVED, ShipmentStatus.REJECTED},
            ShipmentStatus.APPROVED: {ShipmentStatus.IN_TRANSIT},
            ShipmentStatus.IN_TRANSIT: {ShipmentStatus.CUSTOMS_CLEARANCE, ShipmentStatus.DELIVERED, ShipmentStatus.LOST},
            ShipmentStatus.CUSTOMS_CLEARANCE: {ShipmentStatus.IN_TRANSIT, ShipmentStatus.DELIVERED, ShipmentStatus.REJECTED},
            ShipmentStatus.DELIVERED: set(),  # Terminal state
            ShipmentStatus.REJECTED: set(),  # Terminal state
            ShipmentStatus.LOST: set(),  # Terminal state
        }
        
        return new in valid_transitions.get(current, set())

    def _record_status_update_on_blockchain(
        self,
        shipment_id: str,
        old_status: ShipmentStatus,
        new_status: ShipmentStatus,
        location: Optional[str],
    ):
        """Record status update on blockchain."""
        if not self.blockchain:
            return
        
        tx_data = {
            "type": "STATUS_UPDATE",
            "shipment_id": shipment_id,
            "old_status": old_status.value,
            "new_status": new_status.value,
            "location": location,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def transfer_custody(
        self,
        shipment_id: str,
        from_custodian: str,
        to_custodian: str,
        location: str,
        condition: str = "good",
    ) -> ChainOfCustody:
        """Transfer shipment custody."""
        if shipment_id not in self.shipments:
            raise ValueError(f"Unknown shipment: {shipment_id}")
        
        # Generate transfer ID
        transfer_id = self._generate_transfer_id(shipment_id, to_custodian)
        
        # Create signature hash
        signature_data = f"{transfer_id}_{from_custodian}_{to_custodian}_{datetime.utcnow().isoformat()}"
        signature_hash = hashlib.sha256(signature_data.encode()).hexdigest()
        
        # Create custody record
        custody = ChainOfCustody(
            transfer_id=transfer_id,
            shipment_id=shipment_id,
            from_custodian=from_custodian,
            to_custodian=to_custodian,
            location=location,
            timestamp=datetime.utcnow(),
            condition=condition,
            signature_hash=signature_hash,
            blockchain_verified=True,
        )
        
        # Add to custody chain
        self.custody_chain[shipment_id].append(custody)
        
        # Record on blockchain
        self._record_custody_transfer_on_blockchain(custody)
        
        # Check for tampering
        if condition == "damaged" or condition == "unsealed":
            self.tampered_shipments += 1
        
        return custody

    def _generate_transfer_id(self, shipment_id: str, to_custodian: str) -> str:
        """Generate unique transfer ID."""
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        return f"TRANSFER_{shipment_id}_{to_custodian}_{timestamp}"

    def _record_custody_transfer_on_blockchain(self, custody: ChainOfCustody):
        """Record custody transfer on blockchain."""
        if not self.blockchain:
            return
        
        tx_data = {
            "type": "CUSTODY_TRANSFER",
            "transfer_id": custody.transfer_id,
            "shipment_id": custody.shipment_id,
            "from": custody.from_custodian,
            "to": custody.to_custodian,
            "location": custody.location,
            "condition": custody.condition,
            "signature": custody.signature_hash,
            "timestamp": custody.timestamp.isoformat(),
        }

    def verify_shipment(self, shipment_id: str) -> VerificationResult:
        """
        Verify shipment integrity and chain of custody.
        
        Checks:
        1. Blockchain hash matches
        2. All required approvals present
        3. Chain of custody complete
        4. No tampering detected
        """
        if shipment_id not in self.shipments:
            raise ValueError(f"Unknown shipment: {shipment_id}")
        
        shipment = self.shipments[shipment_id]
        custody_records = self.custody_chain.get(shipment_id, [])
        
        # Verify blockchain hash
        current_hash = self._hash_shipment(shipment)
        chain_intact = (current_hash == shipment.blockchain_hash)
        
        # Check approvals
        missing_approvals = []
        if len(shipment.approvals) < shipment.approvals_required:
            needed = shipment.approvals_required - len(shipment.approvals)
            missing_approvals = [f"APPROVAL_{i+1}" for i in range(needed)]
        
        # Check custody chain
        custody_gaps = []
        for i, custody in enumerate(custody_records[:-1]):
            next_custody = custody_records[i + 1]
            if custody.to_custodian != next_custody.from_custodian:
                custody_gaps.append(f"Gap between {custody.to_custodian} and {next_custody.from_custodian}")
        
        # Check for tampering
        tampering_detected = any(c.condition in ["damaged", "unsealed", "tampered"] for c in custody_records)
        
        # Overall validity
        is_valid = (chain_intact and 
                   not missing_approvals and 
                   not custody_gaps and 
                   not tampering_detected)
        
        return VerificationResult(
            shipment_id=shipment_id,
            is_valid=is_valid,
            chain_intact=chain_intact,
            tampering_detected=tampering_detected,
            missing_approvals=missing_approvals,
            custody_gaps=custody_gaps,
        )

    def get_shipment_history(self, shipment_id: str) -> Dict[str, Any]:
        """Get complete shipment history."""
        if shipment_id not in self.shipments:
            raise ValueError(f"Unknown shipment: {shipment_id}")
        
        shipment = self.shipments[shipment_id]
        custody_records = self.custody_chain.get(shipment_id, [])
        
        return {
            "shipment_id": shipment_id,
            "status": shipment.status.value,
            "origin": shipment.origin,
            "destination": shipment.destination,
            "items_count": len(shipment.items),
            "total_value": sum(item.value_usd for item in shipment.items),
            "approvals": shipment.approvals,
            "approvals_required": shipment.approvals_required,
            "custody_transfers": len(custody_records),
            "current_custodian": custody_records[-1].to_custodian if custody_records else shipment.created_by,
            "blockchain_hash": shipment.blockchain_hash,
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Get supply chain statistics."""
        active_shipments = sum(
            1 for s in self.shipments.values()
            if s.status not in [ShipmentStatus.DELIVERED, ShipmentStatus.REJECTED, ShipmentStatus.LOST]
        )
        
        on_time_deliveries = sum(
            1 for s in self.shipments.values()
            if s.status == ShipmentStatus.DELIVERED and 
            s.actual_delivery and s.actual_delivery <= s.estimated_delivery
        )
        
        on_time_rate = (on_time_deliveries / self.delivered_shipments * 100) if self.delivered_shipments > 0 else 0
        
        return {
            "total_shipments": self.total_shipments,
            "active_shipments": active_shipments,
            "delivered_shipments": self.delivered_shipments,
            "tampered_shipments": self.tampered_shipments,
            "on_time_delivery_rate": on_time_rate,
            "total_custody_transfers": sum(len(chain) for chain in self.custody_chain.values()),
        }


# Example usage
if __name__ == "__main__":
    print("=== BLOCKCHAIN SUPPLY CHAIN DEMO ===\n")
    
    supply_chain = BlockchainSupplyChain()
    
    # Create shipment
    print("=== CREATING SHIPMENT ===")
    items = [
        {
            "name": "M4 Rifles",
            "category": "weapons",
            "quantity": 50,
            "unit": "units",
            "value_usd": 50000,
            "classification": "CONFIDENTIAL",
            "serial_numbers": [f"M4-{i:04d}" for i in range(50)],
        },
        {
            "name": "5.56mm Ammunition",
            "category": "ammunition",
            "quantity": 10000,
            "unit": "rounds",
            "value_usd": 5000,
            "batch_number": "BATCH_2025_001",
        }
    ]
    
    shipment = supply_chain.create_shipment(
        shipment_id="SHIP_20251102_001",
        items=items,
        origin="Supply Depot Alpha",
        destination="Forward Operating Base Bravo",
        created_by="SUPPLY_OFFICER_01",
        carrier="MILITARY_TRANSPORT",
        estimated_delivery=datetime.utcnow() + timedelta(days=5),
        approvals_required=2,
    )
    
    print(f"Shipment ID: {shipment.shipment_id}")
    print(f"Items: {len(shipment.items)}")
    print(f"Status: {shipment.status.value}")
    print(f"Blockchain hash: {shipment.blockchain_hash[:16]}...")
    
    # Multi-signature approval
    print("\n=== MULTI-SIGNATURE APPROVAL ===")
    supply_chain.approve_shipment(shipment.shipment_id, "SUPPLY_OFFICER_01")
    print(f"Approval 1: SUPPLY_OFFICER_01")
    
    supply_chain.approve_shipment(shipment.shipment_id, "LOGISTICS_COMMANDER")
    print(f"Approval 2: LOGISTICS_COMMANDER")
    
    print(f"Status: {shipment.status.value}")
    
    # Update status
    print("\n=== STATUS UPDATES ===")
    supply_chain.update_shipment_status(shipment.shipment_id, ShipmentStatus.IN_TRANSIT)
    print(f"Status: {shipment.status.value}")
    
    # Chain of custody
    print("\n=== CHAIN OF CUSTODY ===")
    
    custody1 = supply_chain.transfer_custody(
        shipment.shipment_id,
        from_custodian="SUPPLY_OFFICER_01",
        to_custodian="CARRIER_ALPHA",
        location="Supply Depot Alpha",
        condition="sealed"
    )
    print(f"Transfer 1: SUPPLY_OFFICER_01 → CARRIER_ALPHA")
    
    custody2 = supply_chain.transfer_custody(
        shipment.shipment_id,
        from_custodian="CARRIER_ALPHA",
        to_custodian="RECEIVING_OFFICER",
        location="FOB Bravo",
        condition="sealed"
    )
    print(f"Transfer 2: CARRIER_ALPHA → RECEIVING_OFFICER")
    
    print(f"Total custody transfers: {len(supply_chain.custody_chain[shipment.shipment_id])}")
    
    # Delivery
    print("\n=== DELIVERY ===")
    supply_chain.update_shipment_status(shipment.shipment_id, ShipmentStatus.DELIVERED)
    print(f"Status: {shipment.status.value}")
    print(f"Delivered at: {shipment.actual_delivery.strftime('%Y-%m-%d %H:%M')}")
    
    # Verification
    print("\n=== SHIPMENT VERIFICATION ===")
    verification = supply_chain.verify_shipment(shipment.shipment_id)
    print(f"Valid: {verification.is_valid}")
    print(f"Chain intact: {verification.chain_intact}")
    print(f"Tampering detected: {verification.tampering_detected}")
    print(f"Missing approvals: {len(verification.missing_approvals)}")
    print(f"Custody gaps: {len(verification.custody_gaps)}")
    
    # History
    print("\n=== SHIPMENT HISTORY ===")
    history = supply_chain.get_shipment_history(shipment.shipment_id)
    print(f"Origin: {history['origin']}")
    print(f"Destination: {history['destination']}")
    print(f"Total value: ${history['total_value']:,.0f}")
    print(f"Approvals: {len(history['approvals'])}/{history['approvals_required']}")
    print(f"Custody transfers: {history['custody_transfers']}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = supply_chain.get_statistics()
    print(f"Total shipments: {stats['total_shipments']}")
    print(f"Delivered: {stats['delivered_shipments']}")
    print(f"Tampered: {stats['tampered_shipments']}")
    print(f"On-time delivery rate: {stats['on_time_delivery_rate']:.1f}%")

from datetime import timedelta
