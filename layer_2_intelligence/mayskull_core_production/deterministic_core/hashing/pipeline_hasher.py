# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Pipeline Hasher
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib
import json


@dataclass
class StageHash:
    """Hash of a pipeline stage."""
    stage_id: str
    stage_name: str
    input_hash: str
    output_hash: str
    config_hash: str
    combined_hash: str


@dataclass
class PipelineHash:
    """Hash of an entire pipeline."""
    hash_id: str
    pipeline_id: str
    algorithm: str
    hash_value: str
    created_at: datetime
    stage_hashes: List[StageHash]
    chain_hash: str


class PipelineHasher:
    """
    Hashes pipelines for determinism verification.
    
    Hashes:
    - Pipeline stages
    - Stage chains
    - Full pipeline
    """
    
    def __init__(self, algorithm: str = "sha256"):
        self._algorithm = algorithm
        self._hashes: Dict[str, PipelineHash] = {}
    
    def hash_pipeline(
        self,
        pipeline_id: str,
        stages: List[Dict[str, Any]],
    ) -> PipelineHash:
        """
        Hash a pipeline.
        
        Each stage should have:
        - name: Stage name
        - inputs: Stage inputs
        - outputs: Stage outputs
        - config: Stage configuration
        """
        stage_hashes = []
        
        for stage in stages:
            stage_hash = self._hash_stage(stage)
            stage_hashes.append(stage_hash)
        
        # Compute chain hash (hash of sequential stage hashes)
        chain_hash = self._compute_chain_hash(stage_hashes)
        
        pipeline_hash = PipelineHash(
            hash_id=str(uuid.uuid4()),
            pipeline_id=pipeline_id,
            algorithm=self._algorithm,
            hash_value=chain_hash,
            created_at=datetime.now(),
            stage_hashes=stage_hashes,
            chain_hash=chain_hash,
        )
        
        self._hashes[pipeline_id] = pipeline_hash
        return pipeline_hash
    
    def _hash_stage(self, stage: Dict[str, Any]) -> StageHash:
        """Hash a single pipeline stage."""
        input_hash = self._hash_value(stage.get("inputs", {}))
        output_hash = self._hash_value(stage.get("outputs", {}))
        config_hash = self._hash_value(stage.get("config", {}))
        
        combined = f"{input_hash}:{output_hash}:{config_hash}"
        combined_hash = self._hash_string(combined)
        
        return StageHash(
            stage_id=str(uuid.uuid4()),
            stage_name=stage.get("name", "unknown"),
            input_hash=input_hash,
            output_hash=output_hash,
            config_hash=config_hash,
            combined_hash=combined_hash,
        )
    
    def _hash_value(self, value: Any) -> str:
        """Hash a single value."""
        json_str = json.dumps(value, sort_keys=True, default=str)
        return self._hash_string(json_str)
    
    def _hash_string(self, data: str) -> str:
        """Hash a string."""
        hasher = hashlib.new(self._algorithm)
        hasher.update(data.encode())
        return hasher.hexdigest()
    
    def _compute_chain_hash(self, stage_hashes: List[StageHash]) -> str:
        """Compute chain hash from stage hashes."""
        if not stage_hashes:
            return self._hash_string("")
        
        chain = ":".join(sh.combined_hash for sh in stage_hashes)
        return self._hash_string(chain)
    
    def verify(
        self,
        pipeline_id: str,
        stages: List[Dict[str, Any]],
    ) -> bool:
        """Verify a pipeline matches its stored hash."""
        if pipeline_id not in self._hashes:
            return False
        
        stored = self._hashes[pipeline_id]
        
        if len(stages) != len(stored.stage_hashes):
            return False
        
        for i, stage in enumerate(stages):
            current = self._hash_stage(stage)
            if current.combined_hash != stored.stage_hashes[i].combined_hash:
                return False
        
        return True
    
    def verify_stage(
        self,
        pipeline_id: str,
        stage_index: int,
        stage: Dict[str, Any],
    ) -> bool:
        """Verify a single stage."""
        if pipeline_id not in self._hashes:
            return False
        
        stored = self._hashes[pipeline_id]
        if stage_index >= len(stored.stage_hashes):
            return False
        
        current = self._hash_stage(stage)
        return current.combined_hash == stored.stage_hashes[stage_index].combined_hash
    
    def find_divergence(
        self,
        pipeline_id: str,
        stages: List[Dict[str, Any]],
    ) -> Optional[int]:
        """Find the first divergent stage."""
        if pipeline_id not in self._hashes:
            return None
        
        stored = self._hashes[pipeline_id]
        
        for i, stage in enumerate(stages):
            if i >= len(stored.stage_hashes):
                return i
            
            current = self._hash_stage(stage)
            if current.combined_hash != stored.stage_hashes[i].combined_hash:
                return i
        
        return None
    
    def compare_pipelines(
        self,
        pipeline_id_1: str,
        pipeline_id_2: str,
    ) -> Dict[str, Any]:
        """Compare two pipeline hashes."""
        hash1 = self._hashes.get(pipeline_id_1)
        hash2 = self._hashes.get(pipeline_id_2)
        
        if not hash1 or not hash2:
            return {"error": "Pipeline not found"}
        
        result = {
            "overall_match": hash1.hash_value == hash2.hash_value,
            "stage_count_1": len(hash1.stage_hashes),
            "stage_count_2": len(hash2.stage_hashes),
            "stage_differences": [],
        }
        
        min_stages = min(len(hash1.stage_hashes), len(hash2.stage_hashes))
        for i in range(min_stages):
            s1 = hash1.stage_hashes[i]
            s2 = hash2.stage_hashes[i]
            if s1.combined_hash != s2.combined_hash:
                result["stage_differences"].append({
                    "index": i,
                    "name_1": s1.stage_name,
                    "name_2": s2.stage_name,
                    "inputs_match": s1.input_hash == s2.input_hash,
                    "outputs_match": s1.output_hash == s2.output_hash,
                    "config_match": s1.config_hash == s2.config_hash,
                })
        
        return result
    
    def get_hash(self, pipeline_id: str) -> Optional[PipelineHash]:
        """Get hash for a pipeline."""
        return self._hashes.get(pipeline_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hasher statistics."""
        total_stages = sum(
            len(h.stage_hashes) for h in self._hashes.values()
        )
        return {
            "algorithm": self._algorithm,
            "total_pipelines": len(self._hashes),
            "total_stages": total_stages,
        }
