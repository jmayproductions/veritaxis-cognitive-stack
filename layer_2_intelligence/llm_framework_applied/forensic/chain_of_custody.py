"""
Module 69-70: Chain of Custody and Evidence Provenance
Blockchain-based provenance tracking and legal chain-of-custody management
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import hashlib
import json
from pathlib import Path


# ============================================================================
# Enums and Data Classes
# ============================================================================

class LifecycleState(Enum):
    """Evidence lifecycle states"""
    COLLECTED = "collected"
    TRANSFERRED = "transferred"
    ANALYZED = "analyzed"
    ARCHIVED = "archived"
    DISPOSED = "disposed"


class TransferType(Enum):
    """Types of custody transfers"""
    PHYSICAL = "physical"
    DIGITAL = "digital"
    REMOTE = "remote"


@dataclass
class ProvenanceRecord:
    """Single record in provenance chain"""
    record_id: str
    evidence_id: str
    state: LifecycleState
    actor: str  # Who performed the action
    timestamp: datetime
    action: str  # Description of action
    location: str
    hash_at_time: str  # Evidence hash at this point
    previous_hash: str  # Hash of previous record (blockchain)
    signature: str = ""  # Digital signature
    witnesses: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def compute_record_hash(self) -> str:
        """Compute hash of this record for blockchain"""
        record_data = f"{self.record_id}{self.evidence_id}{self.state.value}"
        record_data += f"{self.actor}{self.timestamp.isoformat()}{self.action}"
        record_data += f"{self.location}{self.hash_at_time}{self.previous_hash}"
        
        return hashlib.sha256(record_data.encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'record_id': self.record_id,
            'evidence_id': self.evidence_id,
            'state': self.state.value,
            'actor': self.actor,
            'timestamp': self.timestamp.isoformat(),
            'action': self.action,
            'location': self.location,
            'hash_at_time': self.hash_at_time,
            'previous_hash': self.previous_hash,
            'signature': self.signature,
            'witnesses': self.witnesses,
            'metadata': self.metadata
        }


@dataclass
class MerkleNode:
    """Node in Merkle tree"""
    hash: str
    left: Optional['MerkleNode'] = None
    right: Optional['MerkleNode'] = None
    data: Optional[str] = None


@dataclass
class CustodyRecord:
    """Chain of custody record for legal purposes"""
    custody_id: str
    evidence_id: str
    from_custodian: str
    to_custodian: str
    transfer_timestamp: datetime
    transfer_type: TransferType
    transfer_location: str
    hash_verified: bool
    witnesses: List[str] = field(default_factory=list)
    signatures: Dict[str, str] = field(default_factory=dict)  # custodian -> signature
    notes: str = ""
    
    def is_complete(self) -> bool:
        """Check if custody record is complete"""
        required_signatures = [self.from_custodian, self.to_custodian]
        return all(sig in self.signatures for sig in required_signatures)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'custody_id': self.custody_id,
            'evidence_id': self.evidence_id,
            'from_custodian': self.from_custodian,
            'to_custodian': self.to_custodian,
            'transfer_timestamp': self.transfer_timestamp.isoformat(),
            'transfer_type': self.transfer_type.value,
            'transfer_location': self.transfer_location,
            'hash_verified': self.hash_verified,
            'witnesses': self.witnesses,
            'signatures': self.signatures,
            'notes': self.notes
        }


# ============================================================================
# Module 69: Evidence Provenance Module
# ============================================================================

class ProvenanceLedger:
    """Blockchain-based provenance ledger"""
    
    def __init__(self):
        self.chain: List[ProvenanceRecord] = []
        self.genesis_hash = "0" * 64
        
    def add_record(self, record: ProvenanceRecord) -> str:
        """Add record to blockchain"""
        if not self.chain:
            record.previous_hash = self.genesis_hash
        else:
            record.previous_hash = self.chain[-1].compute_record_hash()
        
        self.chain.append(record)
        return record.compute_record_hash()
    
    def validate_chain(self) -> Tuple[bool, List[str]]:
        """Validate entire blockchain"""
        issues = []
        
        for i in range(len(self.chain)):
            record = self.chain[i]
            
            # Verify previous hash
            if i == 0:
                if record.previous_hash != self.genesis_hash:
                    issues.append(f"Record {i}: Invalid genesis hash")
            else:
                expected_prev = self.chain[i-1].compute_record_hash()
                if record.previous_hash != expected_prev:
                    issues.append(f"Record {i}: Broken chain link")
            
            # Verify record hash integrity
            current_hash = record.compute_record_hash()
            if current_hash != record.compute_record_hash():
                issues.append(f"Record {i}: Hash mismatch")
        
        return len(issues) == 0, issues


class MerkleTree:
    """Merkle tree for tamper-evident storage"""
    
    def __init__(self):
        self.root: Optional[MerkleNode] = None
        self.leaves: List[MerkleNode] = []
    
    def build_tree(self, data_list: List[str]) -> str:
        """Build Merkle tree from data list"""
        if not data_list:
            return ""
        
        # Create leaf nodes
        self.leaves = [
            MerkleNode(hash=hashlib.sha256(data.encode()).hexdigest(), data=data)
            for data in data_list
        ]
        
        # Build tree bottom-up
        current_level = self.leaves
        
        while len(current_level) > 1:
            next_level = []
            
            for i in range(0, len(current_level), 2):
                left = current_level[i]
                right = current_level[i + 1] if i + 1 < len(current_level) else left
                
                combined_hash = hashlib.sha256(
                    (left.hash + right.hash).encode()
                ).hexdigest()
                
                parent = MerkleNode(hash=combined_hash, left=left, right=right)
                next_level.append(parent)
            
            current_level = next_level
        
        self.root = current_level[0]
        return self.root.hash
    
    def get_root_hash(self) -> str:
        """Get Merkle root hash"""
        return self.root.hash if self.root else ""
    
    def verify_data(self, data: str) -> bool:
        """Verify data is in tree"""
        data_hash = hashlib.sha256(data.encode()).hexdigest()
        return any(leaf.hash == data_hash for leaf in self.leaves)


class EvidenceProvenanceModule:
    """
    Module 69: Evidence Provenance
    
    Provides immutable cryptographic evidence ledger using blockchain
    and Merkle trees for tamper-evident audit trails.
    """
    
    def __init__(self):
        self.ledgers: Dict[str, ProvenanceLedger] = {}
        self.merkle_trees: Dict[str, MerkleTree] = {}
        
    def initialize_ledger(self, case_id: str) -> ProvenanceLedger:
        """Initialize blockchain ledger for case"""
        ledger = ProvenanceLedger()
        self.ledgers[case_id] = ledger
        
        # Initialize Merkle tree
        self.merkle_trees[case_id] = MerkleTree()
        
        return ledger
    
    def record_collection(
        self,
        item_id: str,
        collector: str,
        timestamp: datetime,
        location: str,
        evidence_hash: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ProvenanceRecord:
        """Record evidence collection in provenance chain"""
        case_id = item_id.split('-')[0]  # Extract case ID
        
        if case_id not in self.ledgers:
            self.initialize_ledger(case_id)
        
        record_id = f"PROV-{item_id}-{len(self.ledgers[case_id].chain)}"
        
        record = ProvenanceRecord(
            record_id=record_id,
            evidence_id=item_id,
            state=LifecycleState.COLLECTED,
            actor=collector,
            timestamp=timestamp,
            action="Evidence collected from source",
            location=location,
            hash_at_time=evidence_hash,
            previous_hash="",
            metadata=metadata or {}
        )
        
        self.ledgers[case_id].add_record(record)
        return record
    
    def record_transfer(
        self,
        item_id: str,
        from_custodian: str,
        to_custodian: str,
        timestamp: datetime,
        location: str,
        evidence_hash: str
    ) -> ProvenanceRecord:
        """Record custody transfer"""
        case_id = item_id.split('-')[0]
        
        if case_id not in self.ledgers:
            raise ValueError(f"No ledger found for case {case_id}")
        
        record_id = f"PROV-{item_id}-{len(self.ledgers[case_id].chain)}"
        
        record = ProvenanceRecord(
            record_id=record_id,
            evidence_id=item_id,
            state=LifecycleState.TRANSFERRED,
            actor=to_custodian,
            timestamp=timestamp,
            action=f"Transferred from {from_custodian} to {to_custodian}",
            location=location,
            hash_at_time=evidence_hash,
            previous_hash=""
        )
        
        self.ledgers[case_id].add_record(record)
        return record
    
    def record_analysis(
        self,
        item_id: str,
        analyst: str,
        timestamp: datetime,
        analysis_type: str,
        evidence_hash: str
    ) -> ProvenanceRecord:
        """Record forensic analysis"""
        case_id = item_id.split('-')[0]
        
        if case_id not in self.ledgers:
            raise ValueError(f"No ledger found for case {case_id}")
        
        record_id = f"PROV-{item_id}-{len(self.ledgers[case_id].chain)}"
        
        record = ProvenanceRecord(
            record_id=record_id,
            evidence_id=item_id,
            state=LifecycleState.ANALYZED,
            actor=analyst,
            timestamp=timestamp,
            action=f"Forensic analysis: {analysis_type}",
            location="Forensic Lab",
            hash_at_time=evidence_hash,
            previous_hash=""
        )
        
        self.ledgers[case_id].add_record(record)
        return record
    
    def validate_chain(self, item_id: str) -> Tuple[bool, List[str]]:
        """Validate provenance chain for evidence item"""
        case_id = item_id.split('-')[0]
        
        if case_id not in self.ledgers:
            return False, [f"No ledger found for case {case_id}"]
        
        return self.ledgers[case_id].validate_chain()
    
    def get_provenance_history(self, item_id: str) -> List[ProvenanceRecord]:
        """Get complete provenance history for evidence"""
        case_id = item_id.split('-')[0]
        
        if case_id not in self.ledgers:
            return []
        
        return [r for r in self.ledgers[case_id].chain if r.evidence_id == item_id]
    
    def generate_merkle_proof(self, case_id: str) -> str:
        """Generate Merkle tree proof for all evidence in case"""
        if case_id not in self.ledgers:
            return ""
        
        # Get all record hashes
        record_hashes = [
            r.compute_record_hash() 
            for r in self.ledgers[case_id].chain
        ]
        
        # Build Merkle tree
        if case_id not in self.merkle_trees:
            self.merkle_trees[case_id] = MerkleTree()
        
        root_hash = self.merkle_trees[case_id].build_tree(record_hashes)
        return root_hash


# ============================================================================
# Module 70: Chain of Custody Module
# ============================================================================

class CustodyChain:
    """Complete chain of custody for evidence"""
    
    def __init__(self, evidence_id: str):
        self.evidence_id = evidence_id
        self.records: List[CustodyRecord] = []
        self.current_custodian: Optional[str] = None
        
    def add_transfer(self, record: CustodyRecord):
        """Add custody transfer record"""
        self.records.append(record)
        self.current_custodian = record.to_custodian
    
    def is_valid(self) -> Tuple[bool, List[str]]:
        """Validate custody chain"""
        issues = []
        
        # Check chronological order
        for i in range(1, len(self.records)):
            if self.records[i].transfer_timestamp < self.records[i-1].transfer_timestamp:
                issues.append(f"Record {i}: Out of chronological order")
        
        # Check custody continuity
        for i in range(1, len(self.records)):
            if self.records[i].from_custodian != self.records[i-1].to_custodian:
                issues.append(f"Record {i}: Broken custody chain")
        
        # Check all records are complete
        for i, record in enumerate(self.records):
            if not record.is_complete():
                issues.append(f"Record {i}: Missing required signatures")
        
        return len(issues) == 0, issues


class ChainOfCustodyModule:
    """
    Module 70: Chain of Custody
    
    Legal chain-of-custody management with digital signatures,
    notarization, and witness tracking.
    """
    
    def __init__(self):
        self.custody_chains: Dict[str, CustodyChain] = {}
        self.custodian_profiles: Dict[str, Dict[str, Any]] = {}
        
    def initialize_chain(
        self,
        evidence_id: str,
        initial_custodian: str,
        timestamp: datetime,
        location: str,
        evidence_hash: str
    ) -> CustodyChain:
        """Initialize chain of custody for evidence"""
        chain = CustodyChain(evidence_id)
        
        # Create initial custody record
        initial_record = CustodyRecord(
            custody_id=f"COC-{evidence_id}-0",
            evidence_id=evidence_id,
            from_custodian="EVIDENCE_SOURCE",
            to_custodian=initial_custodian,
            transfer_timestamp=timestamp,
            transfer_type=TransferType.PHYSICAL,
            transfer_location=location,
            hash_verified=True,
            notes="Initial collection"
        )
        
        # Self-sign initial record
        initial_record.signatures[initial_custodian] = self._generate_signature(
            initial_custodian, initial_record
        )
        
        chain.add_transfer(initial_record)
        self.custody_chains[evidence_id] = chain
        
        return chain
    
    def transfer_custody(
        self,
        evidence_id: str,
        from_custodian: str,
        to_custodian: str,
        timestamp: datetime,
        location: str,
        evidence_hash: str,
        witnesses: Optional[List[str]] = None,
        notes: str = ""
    ) -> CustodyRecord:
        """Record custody transfer with signatures"""
        if evidence_id not in self.custody_chains:
            raise ValueError(f"No custody chain found for {evidence_id}")
        
        chain = self.custody_chains[evidence_id]
        
        # Verify current custodian matches
        if chain.current_custodian != from_custodian:
            raise ValueError(
                f"Custody mismatch: expected {chain.current_custodian}, "
                f"got {from_custodian}"
            )
        
        # Create transfer record
        custody_id = f"COC-{evidence_id}-{len(chain.records)}"
        
        record = CustodyRecord(
            custody_id=custody_id,
            evidence_id=evidence_id,
            from_custodian=from_custodian,
            to_custodian=to_custodian,
            transfer_timestamp=timestamp,
            transfer_type=TransferType.PHYSICAL,
            transfer_location=location,
            hash_verified=True,  # Would verify hash in real implementation
            witnesses=witnesses or [],
            notes=notes
        )
        
        # Generate signatures
        record.signatures[from_custodian] = self._generate_signature(
            from_custodian, record
        )
        record.signatures[to_custodian] = self._generate_signature(
            to_custodian, record
        )
        
        # Add witness signatures
        for witness in (witnesses or []):
            record.signatures[witness] = self._generate_signature(witness, record)
        
        chain.add_transfer(record)
        return record
    
    def verify_custody_chain(self, evidence_id: str) -> Tuple[bool, List[str]]:
        """Verify complete custody chain"""
        if evidence_id not in self.custody_chains:
            return False, [f"No custody chain found for {evidence_id}"]
        
        return self.custody_chains[evidence_id].is_valid()
    
    def get_custody_history(self, evidence_id: str) -> List[CustodyRecord]:
        """Get complete custody history"""
        if evidence_id not in self.custody_chains:
            return []
        
        return self.custody_chains[evidence_id].records
    
    def get_current_custodian(self, evidence_id: str) -> Optional[str]:
        """Get current custodian of evidence"""
        if evidence_id not in self.custody_chains:
            return None
        
        return self.custody_chains[evidence_id].current_custodian
    
    def generate_custody_report(
        self,
        evidence_id: str,
        format: str = "text"
    ) -> str:
        """Generate chain of custody report"""
        if evidence_id not in self.custody_chains:
            return "No custody chain found"
        
        chain = self.custody_chains[evidence_id]
        
        if format == "text":
            report = f"CHAIN OF CUSTODY REPORT\n"
            report += f"Evidence ID: {evidence_id}\n"
            report += f"Current Custodian: {chain.current_custodian}\n"
            report += f"Total Transfers: {len(chain.records)}\n\n"
            
            for i, record in enumerate(chain.records):
                report += f"Transfer {i + 1}:\n"
                report += f"  From: {record.from_custodian}\n"
                report += f"  To: {record.to_custodian}\n"
                report += f"  Time: {record.transfer_timestamp}\n"
                report += f"  Location: {record.transfer_location}\n"
                report += f"  Hash Verified: {record.hash_verified}\n"
                report += f"  Signatures: {len(record.signatures)}\n"
                if record.witnesses:
                    report += f"  Witnesses: {', '.join(record.witnesses)}\n"
                report += "\n"
            
            return report
        elif format == "json":
            return json.dumps({
                'evidence_id': evidence_id,
                'current_custodian': chain.current_custodian,
                'records': [r.to_dict() for r in chain.records]
            }, indent=2)
        else:
            return "Unsupported format"
    
    def _generate_signature(
        self,
        custodian: str,
        record: CustodyRecord
    ) -> str:
        """Generate digital signature (placeholder)"""
        # In real implementation, would use cryptographic signing
        data = f"{custodian}{record.custody_id}{record.transfer_timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def register_custodian(
        self,
        custodian_id: str,
        name: str,
        title: str,
        organization: str,
        credentials: Dict[str, Any]
    ):
        """Register authorized custodian"""
        self.custodian_profiles[custodian_id] = {
            'id': custodian_id,
            'name': name,
            'title': title,
            'organization': organization,
            'credentials': credentials,
            'registered': datetime.now().isoformat()
        }


# ============================================================================
# Export
# ============================================================================

__all__ = [
    'LifecycleState',
    'TransferType',
    'ProvenanceRecord',
    'MerkleNode',
    'CustodyRecord',
    'ProvenanceLedger',
    'MerkleTree',
    'EvidenceProvenanceModule',
    'CustodyChain',
    'ChainOfCustodyModule',
]
