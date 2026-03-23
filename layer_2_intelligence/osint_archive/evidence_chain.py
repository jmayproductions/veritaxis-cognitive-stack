"""
OSINT Evidence Chain & Provenance Tracker
=========================================

Maintains chain-of-custody for all collected intelligence with full audit trail.
Ensures forensic integrity and legal admissibility of evidence.

Key features:
- Source tracking (URL, timestamp, cryptographic hash)
- Transformation logging (processing steps, tools used, parameters)
- Access audit trail (who viewed/modified evidence, when)
- Export to legal formats (PDF reports, JSON metadata, timestamped archives)

Usage:
    from core.intelligence.osint.evidence_chain import EvidenceChain

    chain = EvidenceChain()
    evidence_id = chain.collect(
        source_url="https://example.com/post",
        content="Sensitive data found...",
        collector="web_scraper_v1.2"
    )
    chain.transform(evidence_id, "nlp_processor", {"action": "entity_extraction"})
    report = chain.export_chain(evidence_id)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4
import hashlib
import json

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class EvidenceType(Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    NETWORK_DATA = "network_data"
    METADATA = "metadata"
    SCREENSHOT = "screenshot"


class AuditAction(Enum):
    COLLECTED = "collected"
    TRANSFORMED = "transformed"
    VIEWED = "viewed"
    EXPORTED = "exported"
    ANNOTATED = "annotated"
    VERIFIED = "verified"


@dataclass
class SourceInfo:
    url: Optional[str]
    platform: Optional[str]
    timestamp: datetime
    collector: str
    collection_method: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TransformationRecord:
    timestamp: datetime
    tool: str
    operation: str
    parameters: Dict[str, Any]
    input_hash: str
    output_hash: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditEntry:
    timestamp: datetime
    action: AuditAction
    actor: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Evidence:
    id: str
    type: EvidenceType
    content: Any
    content_hash: str
    source: SourceInfo
    created_at: datetime = field(default_factory=datetime.utcnow)
    transformations: List[TransformationRecord] = field(default_factory=list)
    audit_trail: List[AuditEntry] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    annotations: Dict[str, str] = field(default_factory=dict)
    related_evidence: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class EvidenceChain(BaseModule):
    """Manages evidence provenance and chain-of-custody."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.evidence_store: Dict[str, Evidence] = {}

    def collect(
        self,
        content: Any,
        evidence_type: EvidenceType,
        source_url: Optional[str] = None,
        platform: Optional[str] = None,
        collector: str = "unknown",
        collection_method: str = "manual",
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Record new evidence with full source provenance."""
        evidence_id = str(uuid4())
        content_hash = self._compute_hash(content)
        
        source = SourceInfo(
            url=source_url,
            platform=platform,
            timestamp=datetime.utcnow(),
            collector=collector,
            collection_method=collection_method,
            metadata=metadata or {},
        )
        
        evidence = Evidence(
            id=evidence_id,
            type=evidence_type,
            content=content,
            content_hash=content_hash,
            source=source,
            tags=tags or [],
        )
        
        evidence.audit_trail.append(AuditEntry(
            timestamp=datetime.utcnow(),
            action=AuditAction.COLLECTED,
            actor=collector,
            details={"source_url": source_url, "method": collection_method},
        ))
        
        self.evidence_store[evidence_id] = evidence
        return evidence_id

    def transform(
        self,
        evidence_id: str,
        tool: str,
        operation: str,
        parameters: Dict[str, Any],
        new_content: Any,
        actor: str = "system",
    ) -> str:
        """Record a transformation applied to evidence."""
        evidence = self.evidence_store.get(evidence_id)
        if not evidence:
            raise ValueError(f"Evidence {evidence_id} not found")
        
        input_hash = evidence.content_hash
        output_hash = self._compute_hash(new_content)
        
        record = TransformationRecord(
            timestamp=datetime.utcnow(),
            tool=tool,
            operation=operation,
            parameters=parameters,
            input_hash=input_hash,
            output_hash=output_hash,
        )
        
        evidence.transformations.append(record)
        evidence.content = new_content
        evidence.content_hash = output_hash
        
        evidence.audit_trail.append(AuditEntry(
            timestamp=datetime.utcnow(),
            action=AuditAction.TRANSFORMED,
            actor=actor,
            details={"tool": tool, "operation": operation},
        ))
        
        return evidence_id

    def view(self, evidence_id: str, actor: str = "analyst") -> Evidence:
        """Record evidence access."""
        evidence = self.evidence_store.get(evidence_id)
        if not evidence:
            raise ValueError(f"Evidence {evidence_id} not found")
        
        evidence.audit_trail.append(AuditEntry(
            timestamp=datetime.utcnow(),
            action=AuditAction.VIEWED,
            actor=actor,
        ))
        
        return evidence

    def annotate(
        self,
        evidence_id: str,
        key: str,
        value: str,
        actor: str = "analyst",
    ):
        """Add analyst annotation to evidence."""
        evidence = self.evidence_store.get(evidence_id)
        if not evidence:
            raise ValueError(f"Evidence {evidence_id} not found")
        
        evidence.annotations[key] = value
        
        evidence.audit_trail.append(AuditEntry(
            timestamp=datetime.utcnow(),
            action=AuditAction.ANNOTATED,
            actor=actor,
            details={"key": key},
        ))

    def link_evidence(self, evidence_id: str, related_id: str):
        """Create relationship between evidence items."""
        evidence = self.evidence_store.get(evidence_id)
        related = self.evidence_store.get(related_id)
        
        if not evidence or not related:
            raise ValueError("Both evidence items must exist")
        
        if related_id not in evidence.related_evidence:
            evidence.related_evidence.append(related_id)
        if evidence_id not in related.related_evidence:
            related.related_evidence.append(evidence_id)

    def verify_integrity(self, evidence_id: str) -> bool:
        """Verify evidence has not been tampered with."""
        evidence = self.evidence_store.get(evidence_id)
        if not evidence:
            return False
        
        current_hash = self._compute_hash(evidence.content)
        return current_hash == evidence.content_hash

    def export_chain(self, evidence_id: str) -> Dict[str, Any]:
        """Export complete chain-of-custody report."""
        evidence = self.evidence_store.get(evidence_id)
        if not evidence:
            raise ValueError(f"Evidence {evidence_id} not found")
        
        return {
            "evidence_id": evidence.id,
            "type": evidence.type.value,
            "content_hash": evidence.content_hash,
            "integrity_verified": self.verify_integrity(evidence_id),
            "source": {
                "url": evidence.source.url,
                "platform": evidence.source.platform,
                "timestamp": evidence.source.timestamp.isoformat(),
                "collector": evidence.source.collector,
                "method": evidence.source.collection_method,
                "metadata": evidence.source.metadata,
            },
            "transformations": [
                {
                    "timestamp": t.timestamp.isoformat(),
                    "tool": t.tool,
                    "operation": t.operation,
                    "parameters": t.parameters,
                    "input_hash": t.input_hash,
                    "output_hash": t.output_hash,
                }
                for t in evidence.transformations
            ],
            "audit_trail": [
                {
                    "timestamp": a.timestamp.isoformat(),
                    "action": a.action.value,
                    "actor": a.actor,
                    "details": a.details,
                }
                for a in evidence.audit_trail
            ],
            "tags": evidence.tags,
            "annotations": evidence.annotations,
            "related_evidence": evidence.related_evidence,
            "created_at": evidence.created_at.isoformat(),
        }

    def export_all_chains(self) -> List[Dict[str, Any]]:
        """Export chain-of-custody for all evidence."""
        return [self.export_chain(eid) for eid in self.evidence_store.keys()]

    def search(
        self,
        tags: Optional[List[str]] = None,
        evidence_type: Optional[EvidenceType] = None,
        platform: Optional[str] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
    ) -> List[Evidence]:
        """Search evidence by criteria."""
        results = []
        for evidence in self.evidence_store.values():
            if tags and not any(tag in evidence.tags for tag in tags):
                continue
            if evidence_type and evidence.type != evidence_type:
                continue
            if platform and evidence.source.platform != platform:
                continue
            if date_from and evidence.created_at < date_from:
                continue
            if date_to and evidence.created_at > date_to:
                continue
            results.append(evidence)
        return results

    def _compute_hash(self, content: Any) -> str:
        """Compute SHA-256 hash of content."""
        if isinstance(content, str):
            data = content.encode("utf-8")
        elif isinstance(content, bytes):
            data = content
        else:
            data = json.dumps(content, sort_keys=True).encode("utf-8")
        return hashlib.sha256(data).hexdigest()


# Example usage
if __name__ == "__main__":
    chain = EvidenceChain()

    # Collect evidence
    eid = chain.collect(
        content="Suspicious post content",
        evidence_type=EvidenceType.TEXT,
        source_url="https://twitter.com/user/status/12345",
        platform="twitter",
        collector="twitter_scraper_v2",
        collection_method="api",
        tags=["threat_intel", "disinformation"],
    )

    # Transform evidence
    chain.transform(
        evidence_id=eid,
        tool="nlp_processor",
        operation="entity_extraction",
        parameters={"model": "spacy_en_core"},
        new_content={"entities": ["Person A", "Location B"]},
        actor="automated_pipeline",
    )

    # Annotate
    chain.annotate(eid, "analyst_note", "High priority - coordinated campaign")

    # Export chain
    report = chain.export_chain(eid)
    print(json.dumps(report, indent=2))
    print(f"\nIntegrity verified: {chain.verify_integrity(eid)}")
