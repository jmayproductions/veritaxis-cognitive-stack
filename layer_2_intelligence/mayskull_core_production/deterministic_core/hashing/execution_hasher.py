# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Hasher
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib
import json


@dataclass
class ExecutionHash:
    """Hash of an execution."""
    hash_id: str
    execution_id: str
    algorithm: str
    hash_value: str
    created_at: datetime
    inputs_hash: str
    outputs_hash: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExecutionHasher:
    """
    Hashes executions for determinism verification.
    
    Hashes:
    - Execution inputs
    - Execution outputs
    - Execution metadata
    """
    
    def __init__(self, algorithm: str = "sha256"):
        self._algorithm = algorithm
        self._hashes: Dict[str, ExecutionHash] = {}
    
    def hash_execution(
        self,
        execution_id: str,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ExecutionHash:
        """Hash an execution."""
        inputs_hash = self._hash_dict(inputs)
        outputs_hash = self._hash_dict(outputs)
        
        # Combine for overall hash
        combined = f"{inputs_hash}:{outputs_hash}"
        overall_hash = self._hash_string(combined)
        
        exec_hash = ExecutionHash(
            hash_id=str(uuid.uuid4()),
            execution_id=execution_id,
            algorithm=self._algorithm,
            hash_value=overall_hash,
            created_at=datetime.now(),
            inputs_hash=inputs_hash,
            outputs_hash=outputs_hash,
            metadata=metadata or {},
        )
        
        self._hashes[execution_id] = exec_hash
        return exec_hash
    
    def _hash_dict(self, data: Dict[str, Any]) -> str:
        """Hash a dictionary."""
        json_str = json.dumps(data, sort_keys=True, default=str)
        return self._hash_string(json_str)
    
    def _hash_string(self, data: str) -> str:
        """Hash a string."""
        hasher = hashlib.new(self._algorithm)
        hasher.update(data.encode())
        return hasher.hexdigest()
    
    def verify(
        self,
        execution_id: str,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
    ) -> bool:
        """Verify an execution matches its stored hash."""
        if execution_id not in self._hashes:
            return False
        
        stored = self._hashes[execution_id]
        
        inputs_hash = self._hash_dict(inputs)
        outputs_hash = self._hash_dict(outputs)
        
        return (
            stored.inputs_hash == inputs_hash and
            stored.outputs_hash == outputs_hash
        )
    
    def compare_executions(
        self,
        execution_id_1: str,
        execution_id_2: str,
    ) -> Dict[str, Any]:
        """Compare two executions."""
        hash1 = self._hashes.get(execution_id_1)
        hash2 = self._hashes.get(execution_id_2)
        
        if not hash1 or not hash2:
            return {"error": "Execution not found"}
        
        return {
            "inputs_match": hash1.inputs_hash == hash2.inputs_hash,
            "outputs_match": hash1.outputs_hash == hash2.outputs_hash,
            "overall_match": hash1.hash_value == hash2.hash_value,
        }
    
    def get_hash(self, execution_id: str) -> Optional[ExecutionHash]:
        """Get hash for an execution."""
        return self._hashes.get(execution_id)
    
    def set_algorithm(self, algorithm: str) -> None:
        """Set the hash algorithm."""
        # Validate algorithm
        hashlib.new(algorithm)
        self._algorithm = algorithm
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hasher statistics."""
        return {
            "algorithm": self._algorithm,
            "total_hashes": len(self._hashes),
        }
