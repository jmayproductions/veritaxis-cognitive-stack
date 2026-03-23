"""
Audit Logger

Records all operations to audit trail in trace.jsonl format.
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import logging
from threading import Lock


@dataclass
class AuditMetadata:
    """Metadata for audit entries"""
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    location: Optional[str] = None
    device_id: Optional[str] = None
    application: Optional[str] = None
    version: Optional[str] = None


@dataclass
class AuditEntry:
    """Individual audit log entry"""
    entry_id: str
    timestamp: datetime
    event_type: str
    user_id: Optional[str]
    session_id: Optional[str]
    operation_id: str
    operation_type: str
    
    # Data
    input_hash: str  # Hash of input data (for integrity)
    output_hash: str  # Hash of output data
    
    # Compliance flags
    pii_detected: bool = False
    pii_redacted: bool = False
    policy_violations: List[str] = field(default_factory=list)
    
    # Metadata
    metadata: AuditMetadata = field(default_factory=AuditMetadata)
    custom_metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_jsonl(self) -> str:
        """Convert to JSONL format"""
        data = {
            'entry_id': self.entry_id,
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'operation_id': self.operation_id,
            'operation_type': self.operation_type,
            'input_hash': self.input_hash,
            'output_hash': self.output_hash,
            'pii_detected': self.pii_detected,
            'pii_redacted': self.pii_redacted,
            'policy_violations': self.policy_violations,
            'metadata': {
                'user_agent': self.metadata.user_agent,
                'ip_address': self.metadata.ip_address,
                'location': self.metadata.location,
                'device_id': self.metadata.device_id,
                'application': self.metadata.application,
                'version': self.metadata.version,
            },
            'custom_metadata': self.custom_metadata,
        }
        return json.dumps(data)


class AuditLogger:
    """
    Audit trail logger writing to trace.jsonl format.
    
    Features:
    - Append-only logging to JSONL files
    - Daily log rotation
    - Hash-based integrity verification
    - Thread-safe writing
    - Retention policy enforcement
    """
    
    def __init__(
        self,
        storage_path: str = "./audit_logs",
        retention_days: int = 365,
        enable_hashing: bool = True,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.retention_days = retention_days
        self.enable_hashing = enable_hashing
        
        # Thread safety
        self._write_lock = Lock()
        
        # Statistics
        self.total_entries = 0
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Audit logger initialized: {storage_path}")
    
    def log_record(self, record) -> AuditEntry:
        """
        Log an audit record.
        
        Args:
            record: AuditRecord to log
            
        Returns:
            entry: AuditEntry created
        """
        import hashlib
        
        # Create entry
        entry = AuditEntry(
            entry_id=record.record_id,
            timestamp=record.timestamp,
            event_type=record.event_type.value,
            user_id=record.user_id,
            session_id=record.session_id,
            operation_id=record.operation_id,
            operation_type=record.operation_type,
            input_hash=self._hash_data(record.input_data) if self.enable_hashing else "",
            output_hash=self._hash_data(record.output_data) if self.enable_hashing else "",
            pii_detected=record.pii_detected,
            pii_redacted=record.pii_redacted,
            policy_violations=record.policy_violations,
            custom_metadata=record.metadata,
        )
        
        # Write to log file
        self._write_entry(entry)
        
        self.total_entries += 1
        return entry
    
    def _hash_data(self, data: Any) -> str:
        """Create SHA-256 hash of data for integrity verification"""
        import hashlib
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()
    
    def _write_entry(self, entry: AuditEntry):
        """Write entry to JSONL file"""
        # Daily log file
        date_str = entry.timestamp.strftime("%Y-%m-%d")
        log_file = self.storage_path / f"trace_{date_str}.jsonl"
        
        # Thread-safe write
        with self._write_lock:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(entry.to_jsonl() + '\n')
    
    def query_logs(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        user_id: Optional[str] = None,
        event_type: Optional[str] = None,
        limit: int = 1000,
    ) -> List[Dict]:
        """
        Query audit logs.
        
        Args:
            start_date: Start date filter
            end_date: End date filter
            user_id: User ID filter
            event_type: Event type filter
            limit: Maximum results
            
        Returns:
            entries: Matching audit entries
        """
        entries = []
        
        # Determine date range
        if not start_date:
            start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        if not end_date:
            end_date = datetime.now()
        
        # Read log files in date range
        current_date = start_date
        while current_date <= end_date and len(entries) < limit:
            date_str = current_date.strftime("%Y-%m-%d")
            log_file = self.storage_path / f"trace_{date_str}.jsonl"
            
            if log_file.exists():
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if len(entries) >= limit:
                            break
                        
                        try:
                            entry = json.loads(line.strip())
                            
                            # Apply filters
                            if user_id and entry.get('user_id') != user_id:
                                continue
                            if event_type and entry.get('event_type') != event_type:
                                continue
                            
                            entries.append(entry)
                        except json.JSONDecodeError:
                            continue
            
            # Next day
            from datetime import timedelta
            current_date += timedelta(days=1)
        
        return entries
    
    def cleanup_old_logs(self):
        """Remove logs older than retention period"""
        from datetime import timedelta
        
        cutoff_date = datetime.now() - timedelta(days=self.retention_days)
        removed = 0
        
        for log_file in self.storage_path.glob("trace_*.jsonl"):
            try:
                # Extract date from filename
                date_str = log_file.stem.replace("trace_", "")
                file_date = datetime.strptime(date_str, "%Y-%m-%d")
                
                if file_date < cutoff_date:
                    log_file.unlink()
                    removed += 1
            except (ValueError, OSError) as e:
                self.logger.error(f"Error cleaning up {log_file}: {e}")
        
        if removed > 0:
            self.logger.info(f"Cleaned up {removed} old audit log files")
        
        return removed
