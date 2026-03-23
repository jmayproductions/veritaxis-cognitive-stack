"""
Core Forensic Evidence Module

Evidence tracking and chain of custody for forensic research.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import hashlib
import json

# Try to import BaseModule from relative path, fallback to absolute imports
try:
    from ...base_module import BaseModule
except (ImportError, ValueError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except ImportError:
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class EvidenceType(Enum):
    """Types of forensic evidence"""
    DOCUMENT = "document"
    QUERY = "query"
    RESPONSE = "response"
    ARTIFACT = "artifact"
    LOG = "log"
    TRACE = "trace"
    MODEL_OUTPUT = "model_output"
    DATA_SOURCE = "data_source"


class EvidenceStatus(Enum):
    """Evidence status"""
    COLLECTED = "collected"
    VERIFIED = "verified"
    ANALYZED = "analyzed"
    ARCHIVED = "archived"
    DISPUTED = "disputed"
    SEALED = "sealed"


@dataclass
class EvidenceItem:
    """Forensic evidence item"""
    evidence_id: str
    evidence_type: EvidenceType
    content: Any
    collected_at: datetime
    collected_by: str
    source: str
    hash: str
    status: EvidenceStatus = EvidenceStatus.COLLECTED
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    
    @staticmethod
    def compute_hash(content: Any) -> str:
        """Compute SHA-256 hash of content"""
        if isinstance(content, str):
            data = content.encode('utf-8')
        else:
            data = json.dumps(content, sort_keys=True).encode('utf-8')
        return hashlib.sha256(data).hexdigest()
    
    def verify_integrity(self) -> bool:
        """Verify evidence hasn't been tampered with"""
        current_hash = self.compute_hash(self.content)
        return current_hash == self.hash


@dataclass
class CustodyTransfer:
    """Chain of custody transfer record"""
    transfer_id: str
    evidence_id: str
    from_custodian: str
    to_custodian: str
    transferred_at: datetime
    reason: str
    witness: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class ProvenanceRecord:
    """Data provenance record"""
    record_id: str
    entity_id: str
    activity: str
    timestamp: datetime
    agent: str
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ChainOfCustody:
    """
    Chain of custody tracker.
    
    Features:
    - Track evidence handling
    - Record transfers
    - Maintain custody log
    - Verify integrity
    """
    
    def __init__(self, case_id: str):
        self.case_id = case_id
        self.custody_log: List[CustodyTransfer] = []
        self.current_custodian: Dict[str, str] = {}  # evidence_id -> custodian
    
    def initial_custody(self, evidence_id: str, custodian: str) -> None:
        """Record initial custody"""
        self.current_custodian[evidence_id] = custodian
    
    def transfer_custody(
        self,
        evidence_id: str,
        to_custodian: str,
        reason: str,
        witness: Optional[str] = None
    ) -> CustodyTransfer:
        """Transfer custody to new custodian"""
        from_custodian = self.current_custodian.get(evidence_id, "unknown")
        
        transfer = CustodyTransfer(
            transfer_id=f"transfer_{len(self.custody_log)}",
            evidence_id=evidence_id,
            from_custodian=from_custodian,
            to_custodian=to_custodian,
            transferred_at=datetime.now(),
            reason=reason,
            witness=witness
        )
        
        self.custody_log.append(transfer)
        self.current_custodian[evidence_id] = to_custodian
        
        return transfer
    
    def get_custody_history(self, evidence_id: str) -> List[CustodyTransfer]:
        """Get custody history for evidence"""
        return [t for t in self.custody_log if t.evidence_id == evidence_id]
    
    def get_current_custodian(self, evidence_id: str) -> Optional[str]:
        """Get current custodian"""
        return self.current_custodian.get(evidence_id)


class ForensicEvidenceModule(BaseModule):
    """
    Forensic evidence tracking and chain of custody framework.
    
    Features:
    - Evidence collection and cataloging
    - Chain of custody tracking
    - Data provenance
    - Integrity verification
    - Audit trail generation
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Configuration
        self.case_id = config.get('case_id', 'default_case') if config else 'default_case'
        self.enable_auto_hash = config.get('enable_auto_hash', True) if config else True
        self.seal_on_archive = config.get('seal_on_archive', True) if config else True
        
        # Evidence storage
        self.evidence_items: Dict[str, EvidenceItem] = {}
        self.chain_of_custody = ChainOfCustody(self.case_id)
        self.provenance_records: List[ProvenanceRecord] = []
        
        # Statistics
        self.stats = {
            'total_evidence': 0,
            'by_type': {},
            'by_status': {},
            'custody_transfers': 0,
            'integrity_checks': 0,
            'failed_verifications': 0
        }
    
    def collect_evidence(
        self,
        evidence_id: str,
        evidence_type: EvidenceType,
        content: Any,
        source: str,
        collected_by: str,
        tags: Optional[List[str]] = None
    ) -> EvidenceItem:
        """Collect and catalog evidence"""
        # Compute hash
        content_hash = EvidenceItem.compute_hash(content) if self.enable_auto_hash else ""
        
        # Create evidence item
        evidence = EvidenceItem(
            evidence_id=evidence_id,
            evidence_type=evidence_type,
            content=content,
            collected_at=datetime.now(),
            collected_by=collected_by,
            source=source,
            hash=content_hash,
            tags=tags or []
        )
        
        # Store evidence
        self.evidence_items[evidence_id] = evidence
        
        # Initialize custody
        self.chain_of_custody.initial_custody(evidence_id, collected_by)
        
        # Update stats
        self.stats['total_evidence'] += 1
        type_key = evidence_type.value
        self.stats['by_type'][type_key] = self.stats['by_type'].get(type_key, 0) + 1
        self.stats['by_status']['collected'] = self.stats['by_status'].get('collected', 0) + 1
        
        # Create provenance record
        self._record_provenance(
            entity_id=evidence_id,
            activity="evidence_collection",
            agent=collected_by,
            outputs=[evidence_id]
        )
        
        return evidence
    
    def transfer_custody(
        self,
        evidence_id: str,
        to_custodian: str,
        reason: str,
        witness: Optional[str] = None
    ) -> Optional[CustodyTransfer]:
        """Transfer evidence custody"""
        if evidence_id not in self.evidence_items:
            return None
        
        transfer = self.chain_of_custody.transfer_custody(
            evidence_id,
            to_custodian,
            reason,
            witness
        )
        
        self.stats['custody_transfers'] += 1
        
        # Record provenance
        self._record_provenance(
            entity_id=evidence_id,
            activity="custody_transfer",
            agent=to_custodian,
            inputs=[evidence_id]
        )
        
        return transfer
    
    def verify_evidence_integrity(self, evidence_id: str) -> bool:
        """Verify evidence integrity"""
        evidence = self.evidence_items.get(evidence_id)
        
        if not evidence:
            return False
        
        self.stats['integrity_checks'] += 1
        
        is_valid = evidence.verify_integrity()
        
        if not is_valid:
            self.stats['failed_verifications'] += 1
            evidence.status = EvidenceStatus.DISPUTED
        
        return is_valid
    
    def update_evidence_status(
        self,
        evidence_id: str,
        new_status: EvidenceStatus
    ) -> bool:
        """Update evidence status"""
        evidence = self.evidence_items.get(evidence_id)
        
        if not evidence:
            return False
        
        old_status = evidence.status.value
        evidence.status = new_status
        
        # Update stats
        self.stats['by_status'][old_status] = self.stats['by_status'].get(old_status, 0) - 1
        self.stats['by_status'][new_status.value] = self.stats['by_status'].get(new_status.value, 0) + 1
        
        # Seal evidence if archiving
        if new_status == EvidenceStatus.ARCHIVED and self.seal_on_archive:
            evidence.status = EvidenceStatus.SEALED
        
        return True
    
    def search_evidence(
        self,
        evidence_type: Optional[EvidenceType] = None,
        tags: Optional[List[str]] = None,
        status: Optional[EvidenceStatus] = None,
        collected_by: Optional[str] = None
    ) -> List[EvidenceItem]:
        """Search evidence by criteria"""
        results = []
        
        for evidence in self.evidence_items.values():
            # Apply filters
            if evidence_type and evidence.evidence_type != evidence_type:
                continue
            
            if tags and not any(tag in evidence.tags for tag in tags):
                continue
            
            if status and evidence.status != status:
                continue
            
            if collected_by and evidence.collected_by != collected_by:
                continue
            
            results.append(evidence)
        
        return results
    
    def get_custody_chain(self, evidence_id: str) -> Dict[str, Any]:
        """Get complete custody chain for evidence"""
        evidence = self.evidence_items.get(evidence_id)
        
        if not evidence:
            return {}
        
        history = self.chain_of_custody.get_custody_history(evidence_id)
        current = self.chain_of_custody.get_current_custodian(evidence_id)
        
        return {
            'evidence_id': evidence_id,
            'current_custodian': current,
            'transfer_count': len(history),
            'custody_history': history,
            'collected_at': evidence.collected_at,
            'collected_by': evidence.collected_by
        }
    
    def get_provenance(self, entity_id: str) -> List[ProvenanceRecord]:
        """Get provenance records for entity"""
        return [r for r in self.provenance_records if r.entity_id == entity_id]
    
    def _record_provenance(
        self,
        entity_id: str,
        activity: str,
        agent: str,
        inputs: Optional[List[str]] = None,
        outputs: Optional[List[str]] = None
    ) -> None:
        """Record provenance"""
        record = ProvenanceRecord(
            record_id=f"prov_{len(self.provenance_records)}",
            entity_id=entity_id,
            activity=activity,
            timestamp=datetime.now(),
            agent=agent,
            inputs=inputs or [],
            outputs=outputs or []
        )
        
        self.provenance_records.append(record)
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute forensic evidence operations"""
        action = inputs.get('action', 'collect_evidence')
        
        if action == 'collect_evidence':
            evidence_id = inputs.get('evidence_id')
            evidence_type = EvidenceType[inputs.get('type', 'DOCUMENT')]
            content = inputs.get('content')
            source = inputs.get('source', 'unknown')
            collected_by = inputs.get('collected_by', 'system')
            tags = inputs.get('tags', [])
            
            evidence = self.collect_evidence(
                evidence_id,
                evidence_type,
                content,
                source,
                collected_by,
                tags
            )
            return {'evidence': evidence, 'success': True}
        
        elif action == 'transfer_custody':
            evidence_id = inputs.get('evidence_id')
            to_custodian = inputs.get('to_custodian')
            reason = inputs.get('reason', '')
            witness = inputs.get('witness')
            
            transfer = self.transfer_custody(evidence_id, to_custodian, reason, witness)
            return {'transfer': transfer, 'success': transfer is not None}
        
        elif action == 'verify_integrity':
            evidence_id = inputs.get('evidence_id')
            is_valid = self.verify_evidence_integrity(evidence_id)
            return {'is_valid': is_valid, 'evidence_id': evidence_id}
        
        elif action == 'search':
            evidence_type = EvidenceType[inputs.get('type')] if inputs.get('type') else None
            tags = inputs.get('tags')
            results = self.search_evidence(evidence_type=evidence_type, tags=tags)
            return {'results': results, 'count': len(results)}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'evidence': 'EvidenceItem',
            'transfer': 'CustodyTransfer',
            'is_valid': 'bool',
            'results': 'List[EvidenceItem]',
            'count': 'int',
            'success': 'bool',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_evidence_collection': lambda evidence_id: observability_module.create_trace(
                f"evidence_{evidence_id}"
            ),
            'log_custody_transfer': lambda transfer: observability_module.log_event({
                'type': 'custody_transfer',
                'evidence_id': transfer.evidence_id,
                'to_custodian': transfer.to_custodian
            }),
            'monitor_integrity_checks': lambda: observability_module.record_metrics({
                'total_checks': self.stats['integrity_checks'],
                'failed_verifications': self.stats['failed_verifications']
            }),
            'audit_evidence_access': lambda evidence_id, accessor: observability_module.log_event({
                'type': 'evidence_access',
                'evidence_id': evidence_id,
                'accessor': accessor,
                'timestamp': datetime.now()
            })
        }
    
    def integrate_with_rag_indexing(self, rag_module) -> Dict[str, Any]:
        """Integration with RAG Indexing"""
        return {
            'index_evidence': lambda evidence_id: rag_module.add_document(
                self.evidence_items[evidence_id].content,
                metadata={'evidence_id': evidence_id}
            ) if evidence_id in self.evidence_items else None,
            'search_evidence_semantically': lambda query: rag_module.search(query),
            'track_source_attribution': lambda doc_id, evidence_id: self._record_provenance(
                entity_id=doc_id,
                activity="rag_indexing",
                agent="rag_module",
                inputs=[evidence_id]
            ),
            'verify_indexed_content': lambda evidence_id: self.verify_evidence_integrity(evidence_id)
        }
    
    def integrate_with_data_quality(self, quality_module) -> Dict[str, Any]:
        """Integration with Data Quality Module"""
        return {
            'validate_evidence': lambda evidence_id: quality_module.validate(
                self.evidence_items[evidence_id].content
            ) if evidence_id in self.evidence_items else None,
            'check_completeness': lambda evidence_id: quality_module.check_completeness(
                self.evidence_items[evidence_id]
            ) if evidence_id in self.evidence_items else None,
            'detect_anomalies': lambda evidence_id: quality_module.detect_anomalies(
                self.evidence_items[evidence_id].content
            ) if evidence_id in self.evidence_items else None,
            'quality_seal_evidence': lambda evidence_id, quality_score: self.update_evidence_status(
                evidence_id,
                EvidenceStatus.VERIFIED if quality_score > 0.8 else EvidenceStatus.COLLECTED
            )
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor"""
        return {
            'monitor_evidence_pipeline': lambda: monitor_module.track_components(
                list(self.evidence_items.keys())
            ),
            'alert_on_tampering': lambda evidence_id: monitor_module.create_alert(
                f"Evidence {evidence_id} failed integrity check"
            ) if not self.verify_evidence_integrity(evidence_id) else None,
            'track_collection_rate': lambda: monitor_module.record_metrics({
                'evidence_per_hour': self.stats['total_evidence'] / max(1, (datetime.now().hour + 1))
            }),
            'compliance_monitoring': lambda: monitor_module.record_metrics(self.stats)
        }
    
    def integrate_with_guardrails(self, guardrails_module) -> Dict[str, Any]:
        """Integration with Guardrails Module"""
        return {
            'validate_evidence_content': lambda evidence_id: guardrails_module.validate_content(
                self.evidence_items[evidence_id].content
            ) if evidence_id in self.evidence_items else None,
            'check_compliance': lambda evidence_id: guardrails_module.check_compliance(
                self.evidence_items[evidence_id]
            ) if evidence_id in self.evidence_items else None,
            'enforce_retention_policy': lambda evidence_id, days: self.update_evidence_status(
                evidence_id,
                EvidenceStatus.ARCHIVED
            ),
            'access_control_check': lambda evidence_id, user: guardrails_module.check_access(
                user,
                self.evidence_items[evidence_id]
            ) if evidence_id in self.evidence_items else False
        }
