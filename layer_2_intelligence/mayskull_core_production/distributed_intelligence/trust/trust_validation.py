# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Validation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust validation.

Validates trust claims and evidence.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ValidationResult(Enum):
    """Validation results."""
    VALID = "valid"
    INVALID = "invalid"
    EXPIRED = "expired"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    REVOKED = "revoked"


class EvidenceType(Enum):
    """Evidence types."""
    ATTESTATION = "attestation"
    CERTIFICATE = "certificate"
    BEHAVIOR = "behavior"
    REPUTATION = "reputation"
    CREDENTIAL = "credential"


@dataclass
class TrustClaim:
    """Trust claim to validate."""
    id: str
    claimant: str
    subject: str
    claim_type: str
    value: Any
    evidence: List[Dict[str, Any]]
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ValidationReport:
    """Validation report."""
    claim_id: str
    result: ValidationResult
    confidence: float
    details: Dict[str, Any]
    validated_at: datetime = field(default_factory=datetime.now)


class TrustValidation:
    """
    Trust validation engine.
    
    Validates trust claims and evidence.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._claims: Dict[str, TrustClaim] = {}
        self._reports: Dict[str, ValidationReport] = {}
        
        # Validation settings
        self._min_evidence = 1
        self._required_confidence = 0.7
        
        # Trusted attesters
        self._trusted_attesters: set = set()
        
        # Statistics
        self._stats = {
            "claims_validated": 0,
            "claims_valid": 0,
            "claims_invalid": 0,
        }
    
    def submit_claim(
        self,
        subject: str,
        claim_type: str,
        value: Any,
        evidence: List[Dict[str, Any]],
        claimant: Optional[str] = None,
    ) -> TrustClaim:
        """Submit trust claim for validation."""
        claim = TrustClaim(
            id=f"CLAIM-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            claimant=claimant or self._node_id,
            subject=subject,
            claim_type=claim_type,
            value=value,
            evidence=evidence,
        )
        
        self._claims[claim.id] = claim
        
        return claim
    
    def validate(
        self,
        claim_id: str,
    ) -> ValidationReport:
        """Validate a trust claim."""
        if claim_id not in self._claims:
            return ValidationReport(
                claim_id=claim_id,
                result=ValidationResult.INVALID,
                confidence=0.0,
                details={"error": "claim_not_found"},
            )
        
        claim = self._claims[claim_id]
        self._stats["claims_validated"] += 1
        
        # Check evidence sufficiency
        if len(claim.evidence) < self._min_evidence:
            report = ValidationReport(
                claim_id=claim_id,
                result=ValidationResult.INSUFFICIENT_EVIDENCE,
                confidence=0.0,
                details={
                    "evidence_count": len(claim.evidence),
                    "min_required": self._min_evidence,
                },
            )
            self._reports[claim_id] = report
            self._stats["claims_invalid"] += 1
            return report
        
        # Validate evidence
        validation_scores = []
        
        for evidence in claim.evidence:
            score = self._validate_evidence(evidence)
            validation_scores.append(score)
        
        # Compute overall confidence
        if validation_scores:
            confidence = sum(validation_scores) / len(validation_scores)
        else:
            confidence = 0.0
        
        # Determine result
        if confidence >= self._required_confidence:
            result = ValidationResult.VALID
            self._stats["claims_valid"] += 1
        else:
            result = ValidationResult.INVALID
            self._stats["claims_invalid"] += 1
        
        report = ValidationReport(
            claim_id=claim_id,
            result=result,
            confidence=confidence,
            details={
                "evidence_scores": validation_scores,
                "threshold": self._required_confidence,
            },
        )
        
        self._reports[claim_id] = report
        
        return report
    
    def _validate_evidence(
        self,
        evidence: Dict[str, Any],
    ) -> float:
        """Validate single piece of evidence."""
        evidence_type = evidence.get("type")
        
        if evidence_type == EvidenceType.ATTESTATION.value:
            return self._validate_attestation(evidence)
        elif evidence_type == EvidenceType.CERTIFICATE.value:
            return self._validate_certificate(evidence)
        elif evidence_type == EvidenceType.BEHAVIOR.value:
            return self._validate_behavior(evidence)
        else:
            return 0.5  # Unknown evidence type
    
    def _validate_attestation(
        self,
        evidence: Dict[str, Any],
    ) -> float:
        """Validate attestation evidence."""
        attester = evidence.get("attester")
        
        # Higher score if from trusted attester
        if attester in self._trusted_attesters:
            return 0.9
        
        return 0.5
    
    def _validate_certificate(
        self,
        evidence: Dict[str, Any],
    ) -> float:
        """Validate certificate evidence."""
        # Check expiration
        expires = evidence.get("expires_at")
        if expires:
            try:
                exp_date = datetime.fromisoformat(expires)
                if exp_date < datetime.now():
                    return 0.0
            except ValueError:
                return 0.3
        
        return 0.8
    
    def _validate_behavior(
        self,
        evidence: Dict[str, Any],
    ) -> float:
        """Validate behavioral evidence."""
        # Based on observation count and recency
        observations = evidence.get("observations", 0)
        
        if observations >= 100:
            return 0.9
        elif observations >= 10:
            return 0.6
        else:
            return 0.3
    
    def add_trusted_attester(self, attester: str) -> None:
        """Add trusted attester."""
        self._trusted_attesters.add(attester)
    
    def remove_trusted_attester(self, attester: str) -> None:
        """Remove trusted attester."""
        self._trusted_attesters.discard(attester)
    
    def get_claim(
        self,
        claim_id: str,
    ) -> Optional[TrustClaim]:
        """Get claim by ID."""
        return self._claims.get(claim_id)
    
    def get_report(
        self,
        claim_id: str,
    ) -> Optional[ValidationReport]:
        """Get validation report."""
        return self._reports.get(claim_id)
    
    def get_valid_claims(
        self,
        subject: Optional[str] = None,
    ) -> List[TrustClaim]:
        """Get valid claims."""
        valid = []
        
        for claim_id, claim in self._claims.items():
            report = self._reports.get(claim_id)
            if report and report.result == ValidationResult.VALID:
                if subject is None or claim.subject == subject:
                    valid.append(claim)
        
        return valid
    
    def set_confidence_threshold(self, threshold: float) -> None:
        """Set required confidence threshold."""
        self._required_confidence = max(0.0, min(1.0, threshold))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validation statistics."""
        return {
            "node_id": self._node_id,
            "total_claims": len(self._claims),
            "trusted_attesters": len(self._trusted_attesters),
            **self._stats,
        }
