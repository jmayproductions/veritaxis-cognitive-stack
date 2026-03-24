# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Verifier
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit verification engine.

Verifies audit trail integrity and authenticity.
"""

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class IntegrityStatus(Enum):
    """Integrity verification status."""
    VERIFIED = "verified"
    TAMPERED = "tampered"
    INCOMPLETE = "incomplete"
    UNKNOWN = "unknown"


class VerificationType(Enum):
    """Types of verification."""
    CHAIN = "chain"
    HASH = "hash"
    SIGNATURE = "signature"
    TIMESTAMP = "timestamp"
    COMPLETENESS = "completeness"


@dataclass
class VerificationResult:
    """Result of verification."""
    verified: bool
    status: IntegrityStatus
    verification_type: VerificationType
    details: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    errors: List[str] = field(default_factory=list)


class AuditVerifier:
    """
    Audit verification engine.
    
    Ensures audit trail integrity and authenticity.
    """
    
    def __init__(self):
        self._verification_history: List[VerificationResult] = []
        
        # Statistics
        self._stats = {
            "total_verifications": 0,
            "passed": 0,
            "failed": 0,
        }
    
    def verify_chain(
        self,
        entries: List[Dict[str, Any]],
        genesis_hash: str,
    ) -> VerificationResult:
        """Verify hash chain integrity."""
        self._stats["total_verifications"] += 1
        
        errors = []
        
        if not entries:
            result = VerificationResult(
                verified=True,
                status=IntegrityStatus.VERIFIED,
                verification_type=VerificationType.CHAIN,
                details={"entries_verified": 0},
            )
            self._stats["passed"] += 1
            self._verification_history.append(result)
            return result
        
        previous_hash = genesis_hash
        
        for i, entry in enumerate(entries):
            # Verify previous hash link
            if entry.get("previous_hash") != previous_hash:
                errors.append(f"Entry {i}: previous_hash mismatch")
            
            # Verify entry hash
            computed = self._compute_hash(
                entry.get("action", ""),
                entry.get("timestamp", ""),
                entry.get("details", {}),
                entry.get("previous_hash", ""),
            )
            
            if entry.get("entry_hash") != computed:
                errors.append(f"Entry {i}: entry_hash mismatch")
            
            previous_hash = entry.get("entry_hash", "")
        
        verified = len(errors) == 0
        
        result = VerificationResult(
            verified=verified,
            status=IntegrityStatus.VERIFIED if verified else IntegrityStatus.TAMPERED,
            verification_type=VerificationType.CHAIN,
            details={"entries_verified": len(entries)},
            errors=errors,
        )
        
        if verified:
            self._stats["passed"] += 1
        else:
            self._stats["failed"] += 1
        
        self._verification_history.append(result)
        return result
    
    def _compute_hash(
        self,
        action: str,
        timestamp: str,
        details: Dict[str, Any],
        previous: str,
    ) -> str:
        """Compute expected hash."""
        payload = json.dumps({
            "action": action,
            "timestamp": timestamp,
            "details": details,
            "previous": previous,
        }, sort_keys=True)
        
        return hashlib.sha256(payload.encode()).hexdigest()
    
    def verify_completeness(
        self,
        entries: List[Dict[str, Any]],
        expected_start: datetime,
        expected_end: datetime,
        max_gap_seconds: int = 300,
    ) -> VerificationResult:
        """Verify audit completeness (no gaps)."""
        self._stats["total_verifications"] += 1
        
        errors = []
        
        if not entries:
            result = VerificationResult(
                verified=False,
                status=IntegrityStatus.INCOMPLETE,
                verification_type=VerificationType.COMPLETENESS,
                details={"reason": "no_entries"},
                errors=["No entries in range"],
            )
            self._stats["failed"] += 1
            self._verification_history.append(result)
            return result
        
        # Check start boundary
        first_time = datetime.fromisoformat(entries[0]["timestamp"])
        if first_time > expected_start:
            gap = (first_time - expected_start).total_seconds()
            if gap > max_gap_seconds:
                errors.append(f"Gap at start: {gap}s")
        
        # Check gaps between entries
        for i in range(1, len(entries)):
            prev_time = datetime.fromisoformat(entries[i - 1]["timestamp"])
            curr_time = datetime.fromisoformat(entries[i]["timestamp"])
            gap = (curr_time - prev_time).total_seconds()
            
            if gap > max_gap_seconds:
                errors.append(f"Gap between entries {i-1} and {i}: {gap}s")
        
        # Check end boundary
        last_time = datetime.fromisoformat(entries[-1]["timestamp"])
        if last_time < expected_end:
            gap = (expected_end - last_time).total_seconds()
            if gap > max_gap_seconds:
                errors.append(f"Gap at end: {gap}s")
        
        verified = len(errors) == 0
        
        result = VerificationResult(
            verified=verified,
            status=IntegrityStatus.VERIFIED if verified else IntegrityStatus.INCOMPLETE,
            verification_type=VerificationType.COMPLETENESS,
            details={
                "entries_checked": len(entries),
                "time_range": {
                    "expected_start": expected_start.isoformat(),
                    "expected_end": expected_end.isoformat(),
                    "actual_start": entries[0]["timestamp"],
                    "actual_end": entries[-1]["timestamp"],
                },
            },
            errors=errors,
        )
        
        if verified:
            self._stats["passed"] += 1
        else:
            self._stats["failed"] += 1
        
        self._verification_history.append(result)
        return result
    
    def verify_timestamp_order(
        self,
        entries: List[Dict[str, Any]],
    ) -> VerificationResult:
        """Verify timestamps are in order."""
        self._stats["total_verifications"] += 1
        
        errors = []
        
        for i in range(1, len(entries)):
            prev_time = datetime.fromisoformat(entries[i - 1]["timestamp"])
            curr_time = datetime.fromisoformat(entries[i]["timestamp"])
            
            if curr_time < prev_time:
                errors.append(f"Out of order: entry {i} before entry {i-1}")
        
        verified = len(errors) == 0
        
        result = VerificationResult(
            verified=verified,
            status=IntegrityStatus.VERIFIED if verified else IntegrityStatus.TAMPERED,
            verification_type=VerificationType.TIMESTAMP,
            details={"entries_checked": len(entries)},
            errors=errors,
        )
        
        if verified:
            self._stats["passed"] += 1
        else:
            self._stats["failed"] += 1
        
        self._verification_history.append(result)
        return result
    
    def verify_entry(
        self,
        entry: Dict[str, Any],
        expected_hash: Optional[str] = None,
    ) -> VerificationResult:
        """Verify single entry."""
        self._stats["total_verifications"] += 1
        
        errors = []
        
        # Verify hash if expected provided
        if expected_hash:
            if entry.get("entry_hash") != expected_hash:
                errors.append("Entry hash does not match expected")
        
        # Recompute hash
        computed = self._compute_hash(
            entry.get("action", ""),
            entry.get("timestamp", ""),
            entry.get("details", {}),
            entry.get("previous_hash", ""),
        )
        
        if entry.get("entry_hash") != computed:
            errors.append("Entry hash failed recomputation")
        
        verified = len(errors) == 0
        
        result = VerificationResult(
            verified=verified,
            status=IntegrityStatus.VERIFIED if verified else IntegrityStatus.TAMPERED,
            verification_type=VerificationType.HASH,
            details={
                "entry_id": entry.get("id"),
                "computed_hash": computed,
                "stored_hash": entry.get("entry_hash"),
            },
            errors=errors,
        )
        
        if verified:
            self._stats["passed"] += 1
        else:
            self._stats["failed"] += 1
        
        self._verification_history.append(result)
        return result
    
    def get_verification_history(
        self,
        limit: int = 100,
    ) -> List[VerificationResult]:
        """Get verification history."""
        return self._verification_history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get verifier statistics."""
        return {
            **self._stats,
            "pass_rate": (
                self._stats["passed"] / self._stats["total_verifications"]
                if self._stats["total_verifications"] > 0
                else 0
            ),
        }
