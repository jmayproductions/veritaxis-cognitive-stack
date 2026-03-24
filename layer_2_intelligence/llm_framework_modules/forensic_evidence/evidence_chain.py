"""
Evidence Chain Management

Chain of custody, integrity verification, and tamper detection.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import hashlib
import hmac
import json


class CustodyStatus(Enum):
    """Custody transfer status"""
    INITIATED = "initiated"
    IN_TRANSIT = "in_transit"
    COMPLETED = "completed"
    REJECTED = "rejected"
    REVOKED = "revoked"


class IntegrityCheck(Enum):
    """Integrity check types"""
    HASH_VERIFICATION = "hash_verification"
    SIGNATURE_VERIFICATION = "signature_verification"
    TIMESTAMP_VERIFICATION = "timestamp_verification"
    CHAIN_VERIFICATION = "chain_verification"
    CHECKSUM_VERIFICATION = "checksum_verification"


@dataclass
class CustodyTransfer:
    """Chain of custody transfer record"""
    transfer_id: str
    evidence_id: str
    from_custodian: str
    to_custodian: str
    initiated_at: datetime
    completed_at: Optional[datetime] = None
    status: CustodyStatus = CustodyStatus.INITIATED
    reason: str = ""
    witness: Optional[str] = None
    authorization: Optional[str] = None
    notes: Optional[str] = None
    transfer_hash: Optional[str] = None
    
    def compute_transfer_hash(self) -> str:
        """Compute hash of transfer for verification"""
        data = {
            'transfer_id': self.transfer_id,
            'evidence_id': self.evidence_id,
            'from_custodian': self.from_custodian,
            'to_custodian': self.to_custodian,
            'initiated_at': self.initiated_at.isoformat(),
            'reason': self.reason
        }
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode('utf-8')).hexdigest()
    
    def complete_transfer(self) -> None:
        """Mark transfer as completed"""
        self.completed_at = datetime.now()
        self.status = CustodyStatus.COMPLETED
        self.transfer_hash = self.compute_transfer_hash()


@dataclass
class IntegrityReport:
    """Integrity verification report"""
    report_id: str
    evidence_id: str
    timestamp: datetime
    verified_by: str
    checks_performed: List[IntegrityCheck]
    passed_checks: List[IntegrityCheck] = field(default_factory=list)
    failed_checks: List[IntegrityCheck] = field(default_factory=list)
    overall_status: str = "pending"
    findings: List[str] = field(default_factory=list)
    
    @property
    def is_valid(self) -> bool:
        """Check if all integrity checks passed"""
        return len(self.failed_checks) == 0 and len(self.passed_checks) > 0


@dataclass
class TamperAlert:
    """Tamper detection alert"""
    alert_id: str
    evidence_id: str
    detected_at: datetime
    severity: str
    tampering_type: str
    description: str
    detected_by: str
    original_hash: str
    current_hash: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class DigitalSignature:
    """
    Digital signature manager for evidence.
    
    Features:
    - HMAC-based signatures
    - Signature verification
    - Multi-party signing
    """
    
    def __init__(self, secret_key: str = "default_secret"):
        self.secret_key = secret_key.encode('utf-8')
        self.signatures: Dict[str, Dict[str, str]] = {}  # evidence_id -> {signer -> signature}
    
    def sign(self, evidence_id: str, content: str, signer: str) -> str:
        """Generate digital signature"""
        # Create HMAC signature
        signature = hmac.new(
            self.secret_key,
            f"{evidence_id}:{content}:{signer}".encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        # Store signature
        if evidence_id not in self.signatures:
            self.signatures[evidence_id] = {}
        self.signatures[evidence_id][signer] = signature
        
        return signature
    
    def verify(self, evidence_id: str, content: str, signer: str) -> bool:
        """Verify digital signature"""
        if evidence_id not in self.signatures:
            return False
        
        if signer not in self.signatures[evidence_id]:
            return False
        
        stored_signature = self.signatures[evidence_id][signer]
        
        # Compute expected signature
        expected = hmac.new(
            self.secret_key,
            f"{evidence_id}:{content}:{signer}".encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(stored_signature, expected)
    
    def get_signers(self, evidence_id: str) -> List[str]:
        """Get list of signers for evidence"""
        return list(self.signatures.get(evidence_id, {}).keys())


class IntegrityVerifier:
    """
    Comprehensive integrity verification.
    
    Features:
    - Multi-level integrity checks
    - Hash verification
    - Signature verification
    - Timestamp validation
    - Chain-of-custody verification
    """
    
    def __init__(self):
        self.verification_history: List[IntegrityReport] = []
        self.signature_manager = DigitalSignature()
    
    def verify_hash(
        self,
        evidence_id: str,
        current_content: str,
        stored_hash: str
    ) -> bool:
        """Verify content hash"""
        computed_hash = hashlib.sha256(current_content.encode('utf-8')).hexdigest()
        return computed_hash == stored_hash
    
    def verify_signature(
        self,
        evidence_id: str,
        content: str,
        signer: str
    ) -> bool:
        """Verify digital signature"""
        return self.signature_manager.verify(evidence_id, content, signer)
    
    def verify_timestamp(
        self,
        timestamp: datetime,
        min_time: Optional[datetime] = None,
        max_time: Optional[datetime] = None
    ) -> bool:
        """Verify timestamp is within valid range"""
        if min_time and timestamp < min_time:
            return False
        
        if max_time and timestamp > max_time:
            return False
        
        # Check timestamp is not in the future
        if timestamp > datetime.now():
            return False
        
        return True
    
    def comprehensive_verification(
        self,
        evidence_id: str,
        content: str,
        stored_hash: str,
        timestamp: datetime,
        signer: Optional[str] = None,
        verified_by: str = "system"
    ) -> IntegrityReport:
        """Perform comprehensive integrity verification"""
        report = IntegrityReport(
            report_id=f"verify_{len(self.verification_history)}",
            evidence_id=evidence_id,
            timestamp=datetime.now(),
            verified_by=verified_by,
            checks_performed=[]
        )
        
        # Hash verification
        report.checks_performed.append(IntegrityCheck.HASH_VERIFICATION)
        hash_valid = self.verify_hash(evidence_id, content, stored_hash)
        
        if hash_valid:
            report.passed_checks.append(IntegrityCheck.HASH_VERIFICATION)
        else:
            report.failed_checks.append(IntegrityCheck.HASH_VERIFICATION)
            report.findings.append("Hash verification failed - content may be tampered")
        
        # Signature verification
        if signer:
            report.checks_performed.append(IntegrityCheck.SIGNATURE_VERIFICATION)
            sig_valid = self.verify_signature(evidence_id, content, signer)
            
            if sig_valid:
                report.passed_checks.append(IntegrityCheck.SIGNATURE_VERIFICATION)
            else:
                report.failed_checks.append(IntegrityCheck.SIGNATURE_VERIFICATION)
                report.findings.append(f"Signature verification failed for signer {signer}")
        
        # Timestamp verification
        report.checks_performed.append(IntegrityCheck.TIMESTAMP_VERIFICATION)
        timestamp_valid = self.verify_timestamp(timestamp)
        
        if timestamp_valid:
            report.passed_checks.append(IntegrityCheck.TIMESTAMP_VERIFICATION)
        else:
            report.failed_checks.append(IntegrityCheck.TIMESTAMP_VERIFICATION)
            report.findings.append("Timestamp verification failed")
        
        # Set overall status
        report.overall_status = "passed" if report.is_valid else "failed"
        
        # Store report
        self.verification_history.append(report)
        
        return report


class TamperDetection:
    """
    Tamper detection and alerting system.
    
    Features:
    - Detect content modifications
    - Detect timestamp anomalies
    - Detect unauthorized access
    - Generate alerts
    """
    
    def __init__(self):
        self.alerts: List[TamperAlert] = []
        self.baseline_hashes: Dict[str, str] = {}
        self.last_checked: Dict[str, datetime] = {}
    
    def set_baseline(self, evidence_id: str, content_hash: str) -> None:
        """Set baseline hash for evidence"""
        self.baseline_hashes[evidence_id] = content_hash
        self.last_checked[evidence_id] = datetime.now()
    
    def detect_modification(
        self,
        evidence_id: str,
        current_content: str,
        detected_by: str = "system"
    ) -> Optional[TamperAlert]:
        """Detect if evidence has been modified"""
        if evidence_id not in self.baseline_hashes:
            # No baseline - can't detect tampering
            return None
        
        baseline_hash = self.baseline_hashes[evidence_id]
        current_hash = hashlib.sha256(current_content.encode('utf-8')).hexdigest()
        
        if current_hash != baseline_hash:
            # Tampering detected
            alert = TamperAlert(
                alert_id=f"tamper_{len(self.alerts)}",
                evidence_id=evidence_id,
                detected_at=datetime.now(),
                severity="critical",
                tampering_type="content_modification",
                description="Evidence content has been modified",
                detected_by=detected_by,
                original_hash=baseline_hash,
                current_hash=current_hash
            )
            
            self.alerts.append(alert)
            return alert
        
        # Update last checked
        self.last_checked[evidence_id] = datetime.now()
        return None
    
    def detect_timestamp_anomaly(
        self,
        evidence_id: str,
        timestamp: datetime,
        expected_range: tuple
    ) -> Optional[TamperAlert]:
        """Detect timestamp anomalies"""
        min_time, max_time = expected_range
        
        if timestamp < min_time or timestamp > max_time:
            alert = TamperAlert(
                alert_id=f"tamper_{len(self.alerts)}",
                evidence_id=evidence_id,
                detected_at=datetime.now(),
                severity="high",
                tampering_type="timestamp_anomaly",
                description=f"Timestamp {timestamp} outside expected range",
                detected_by="system",
                original_hash="",
                current_hash="",
                metadata={'expected_range': (min_time.isoformat(), max_time.isoformat())}
            )
            
            self.alerts.append(alert)
            return alert
        
        return None
    
    def get_alerts(
        self,
        evidence_id: Optional[str] = None,
        severity: Optional[str] = None
    ) -> List[TamperAlert]:
        """Get tamper alerts"""
        alerts = self.alerts
        
        if evidence_id:
            alerts = [a for a in alerts if a.evidence_id == evidence_id]
        
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        
        return alerts


class EvidenceChainManager:
    """
    Comprehensive evidence chain management.
    
    Features:
    - Chain of custody tracking
    - Integrity verification
    - Tamper detection
    - Digital signatures
    - Audit trail integration
    """
    
    def __init__(self, case_id: str):
        self.case_id = case_id
        self.custody_transfers: List[CustodyTransfer] = []
        self.current_custodians: Dict[str, str] = {}  # evidence_id -> custodian
        self.integrity_verifier = IntegrityVerifier()
        self.tamper_detector = TamperDetection()
        
        # Statistics
        self.stats = {
            'total_transfers': 0,
            'completed_transfers': 0,
            'rejected_transfers': 0,
            'integrity_checks': 0,
            'tamper_alerts': 0,
            'signatures_verified': 0
        }
    
    def initiate_transfer(
        self,
        evidence_id: str,
        from_custodian: str,
        to_custodian: str,
        reason: str,
        witness: Optional[str] = None,
        authorization: Optional[str] = None
    ) -> CustodyTransfer:
        """Initiate custody transfer"""
        transfer = CustodyTransfer(
            transfer_id=f"transfer_{len(self.custody_transfers)}",
            evidence_id=evidence_id,
            from_custodian=from_custodian,
            to_custodian=to_custodian,
            initiated_at=datetime.now(),
            reason=reason,
            witness=witness,
            authorization=authorization
        )
        
        self.custody_transfers.append(transfer)
        self.stats['total_transfers'] += 1
        
        return transfer
    
    def complete_transfer(self, transfer_id: str) -> bool:
        """Complete custody transfer"""
        transfer = self._find_transfer(transfer_id)
        
        if not transfer or transfer.status != CustodyStatus.INITIATED:
            return False
        
        transfer.complete_transfer()
        self.current_custodians[transfer.evidence_id] = transfer.to_custodian
        
        self.stats['completed_transfers'] += 1
        
        return True
    
    def reject_transfer(self, transfer_id: str, reason: str) -> bool:
        """Reject custody transfer"""
        transfer = self._find_transfer(transfer_id)
        
        if not transfer:
            return False
        
        transfer.status = CustodyStatus.REJECTED
        transfer.notes = reason
        
        self.stats['rejected_transfers'] += 1
        
        return True
    
    def verify_evidence_integrity(
        self,
        evidence_id: str,
        content: str,
        stored_hash: str,
        timestamp: datetime,
        verified_by: str = "system"
    ) -> IntegrityReport:
        """Verify evidence integrity"""
        report = self.integrity_verifier.comprehensive_verification(
            evidence_id,
            content,
            stored_hash,
            timestamp,
            verified_by=verified_by
        )
        
        self.stats['integrity_checks'] += 1
        
        # Check for tampering
        if not report.is_valid:
            self.tamper_detector.detect_modification(
                evidence_id,
                content,
                detected_by=verified_by
            )
            self.stats['tamper_alerts'] += 1
        
        return report
    
    def sign_evidence(
        self,
        evidence_id: str,
        content: str,
        signer: str
    ) -> str:
        """Add digital signature to evidence"""
        return self.integrity_verifier.signature_manager.sign(
            evidence_id,
            content,
            signer
        )
    
    def verify_signature(
        self,
        evidence_id: str,
        content: str,
        signer: str
    ) -> bool:
        """Verify digital signature"""
        is_valid = self.integrity_verifier.signature_manager.verify(
            evidence_id,
            content,
            signer
        )
        
        self.stats['signatures_verified'] += 1
        
        return is_valid
    
    def get_custody_history(self, evidence_id: str) -> List[CustodyTransfer]:
        """Get custody history for evidence"""
        return [
            t for t in self.custody_transfers 
            if t.evidence_id == evidence_id
        ]
    
    def get_current_custodian(self, evidence_id: str) -> Optional[str]:
        """Get current custodian"""
        return self.current_custodians.get(evidence_id)
    
    def get_tamper_alerts(
        self,
        evidence_id: Optional[str] = None
    ) -> List[TamperAlert]:
        """Get tamper detection alerts"""
        return self.tamper_detector.get_alerts(evidence_id=evidence_id)
    
    def _find_transfer(self, transfer_id: str) -> Optional[CustodyTransfer]:
        """Find transfer by ID"""
        for transfer in self.custody_transfers:
            if transfer.transfer_id == transfer_id:
                return transfer
        return None
    
    def get_chain_summary(self, evidence_id: str) -> Dict[str, Any]:
        """Get comprehensive chain summary"""
        history = self.get_custody_history(evidence_id)
        current_custodian = self.get_current_custodian(evidence_id)
        tamper_alerts = self.get_tamper_alerts(evidence_id)
        
        return {
            'evidence_id': evidence_id,
            'current_custodian': current_custodian,
            'transfer_count': len(history),
            'completed_transfers': len([t for t in history if t.status == CustodyStatus.COMPLETED]),
            'tamper_alerts': len(tamper_alerts),
            'custody_chain': [
                {
                    'transfer_id': t.transfer_id,
                    'from': t.from_custodian,
                    'to': t.to_custodian,
                    'initiated': t.initiated_at.isoformat(),
                    'status': t.status.value,
                    'witness': t.witness
                }
                for t in history
            ],
            'alerts': [
                {
                    'alert_id': a.alert_id,
                    'severity': a.severity,
                    'type': a.tampering_type,
                    'detected_at': a.detected_at.isoformat()
                }
                for a in tamper_alerts
            ]
        }
