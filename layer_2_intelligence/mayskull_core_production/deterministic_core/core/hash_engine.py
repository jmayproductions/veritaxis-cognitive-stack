# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Hash Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum


class HashAlgorithm(str, Enum):
    """Supported hash algorithms."""
    SHA256 = "sha256"
    SHA512 = "sha512"
    SHA3_256 = "sha3_256"
    BLAKE2B = "blake2b"


@dataclass
class HashRecord:
    """Record of a hash computation."""
    hash_id: str
    hash_value: str
    algorithm: HashAlgorithm
    timestamp: datetime
    data_type: str
    data_size: int


class HashEngine:
    """
    Cryptographic hashing for execution states.
    
    Every cognition now has a cryptographic identity:
    - Content-addressable execution states
    - Tamper-evident audit trails
    - Determinism verification
    """
    
    def __init__(self, algorithm: HashAlgorithm = HashAlgorithm.SHA256):
        self._algorithm = algorithm
        self._hash_history: Dict[str, HashRecord] = {}
        self._hash_count = 0
    
    def hash(
        self,
        data: Any,
        algorithm: Optional[HashAlgorithm] = None,
    ) -> str:
        """
        Hash any data structure.
        
        Args:
            data: Data to hash (dict, list, string, Snapshot, etc.)
            algorithm: Optional algorithm override
            
        Returns:
            Hex digest of hash
        """
        import uuid
        
        algo = algorithm or self._algorithm
        
        # Serialize data
        if hasattr(data, '__dict__'):
            # Handle objects
            serialized = self._serialize_object(data)
        elif isinstance(data, (dict, list)):
            serialized = json.dumps(data, sort_keys=True, default=str)
        else:
            serialized = str(data)
        
        raw = serialized.encode('utf-8')
        
        # Compute hash
        if algo == HashAlgorithm.SHA256:
            hash_value = hashlib.sha256(raw).hexdigest()
        elif algo == HashAlgorithm.SHA512:
            hash_value = hashlib.sha512(raw).hexdigest()
        elif algo == HashAlgorithm.SHA3_256:
            hash_value = hashlib.sha3_256(raw).hexdigest()
        elif algo == HashAlgorithm.BLAKE2B:
            hash_value = hashlib.blake2b(raw).hexdigest()
        else:
            hash_value = hashlib.sha256(raw).hexdigest()
        
        # Record hash
        hash_id = str(uuid.uuid4())
        record = HashRecord(
            hash_id=hash_id,
            hash_value=hash_value,
            algorithm=algo,
            timestamp=datetime.now(),
            data_type=type(data).__name__,
            data_size=len(raw),
        )
        self._hash_history[hash_id] = record
        self._hash_count += 1
        
        return hash_value
    
    def _serialize_object(self, obj: Any) -> str:
        """Serialize an object for hashing."""
        if hasattr(obj, 'to_dict'):
            return json.dumps(obj.to_dict(), sort_keys=True, default=str)
        elif hasattr(obj, '__dict__'):
            return json.dumps(obj.__dict__, sort_keys=True, default=str)
        else:
            return str(obj)
    
    def hash_execution(
        self,
        execution_state: Dict[str, Any],
    ) -> str:
        """Hash an execution state."""
        return self.hash(execution_state)
    
    def hash_snapshot(
        self,
        snapshot: Any,
    ) -> str:
        """Hash a snapshot."""
        if hasattr(snapshot, 'snapshot_id'):
            # Extract relevant fields
            data = {
                "input": getattr(snapshot, 'input_state', {}),
                "agents": getattr(snapshot, 'agents_state', {}),
                "memory": getattr(snapshot, 'memory_state', {}),
                "tools": getattr(snapshot, 'tools_state', {}),
                "models": getattr(snapshot, 'model_state', {}),
                "pipelines": getattr(snapshot, 'pipeline_state', {}),
            }
            return self.hash(data)
        return self.hash(snapshot)
    
    def hash_pipeline(
        self,
        pipeline_state: Dict[str, Any],
    ) -> str:
        """Hash a pipeline state."""
        return self.hash(pipeline_state)
    
    def verify(
        self,
        data: Any,
        expected_hash: str,
        algorithm: Optional[HashAlgorithm] = None,
    ) -> bool:
        """Verify data matches expected hash."""
        computed = self.hash(data, algorithm)
        return computed == expected_hash
    
    def compute_merkle_root(
        self,
        hashes: List[str],
    ) -> str:
        """Compute Merkle root from list of hashes."""
        if not hashes:
            return self.hash("")
        
        if len(hashes) == 1:
            return hashes[0]
        
        # Pad to even number
        if len(hashes) % 2 == 1:
            hashes.append(hashes[-1])
        
        # Compute next level
        next_level = []
        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            next_level.append(self.hash(combined))
        
        return self.compute_merkle_root(next_level)
    
    def get_history(self, limit: int = 100) -> List[HashRecord]:
        """Get hash computation history."""
        records = list(self._hash_history.values())
        records.sort(key=lambda r: r.timestamp, reverse=True)
        return records[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hashing statistics."""
        if not self._hash_history:
            return {"total_hashes": 0}
        
        records = list(self._hash_history.values())
        total_size = sum(r.data_size for r in records)
        
        return {
            "total_hashes": self._hash_count,
            "total_data_size": total_size,
            "algorithm": self._algorithm.value,
            "unique_records": len(self._hash_history),
        }
    
    def set_algorithm(self, algorithm: HashAlgorithm) -> None:
        """Set default hash algorithm."""
        self._algorithm = algorithm
    
    @property
    def algorithm(self) -> HashAlgorithm:
        """Current hash algorithm."""
        return self._algorithm
