# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - RAG Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import copy


@dataclass
class RAGSnapshot:
    """Snapshot of RAG state."""
    snapshot_id: str
    rag_id: str
    captured_at: datetime
    document_count: int
    index_state: Dict[str, Any]
    config: Dict[str, Any]


@dataclass
class RetrievalRecord:
    """Record of a retrieval operation."""
    record_id: str
    rag_id: str
    query: str
    results: List[Dict[str, Any]]
    timestamp: datetime
    latency_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)


class RAGBridge:
    """
    Bridge for RAG system integration.
    
    Provides:
    - RAG state capture
    - Retrieval logging
    - Deterministic retrieval
    """
    
    def __init__(self):
        self._rag_systems: Dict[str, Any] = {}
        self._snapshots: Dict[str, List[RAGSnapshot]] = {}
        self._retrievals: List[RetrievalRecord] = []
        self._cached_results: Dict[str, List[Dict[str, Any]]] = {}
    
    def register_rag(
        self,
        rag_id: str,
        rag_instance: Any,
    ) -> None:
        """Register a RAG system."""
        self._rag_systems[rag_id] = rag_instance
        self._snapshots[rag_id] = []
    
    def unregister_rag(self, rag_id: str) -> bool:
        """Unregister a RAG system."""
        if rag_id in self._rag_systems:
            del self._rag_systems[rag_id]
            return True
        return False
    
    def capture(self, rag_id: str) -> Optional[RAGSnapshot]:
        """Capture RAG state."""
        if rag_id not in self._rag_systems:
            return None
        
        rag = self._rag_systems[rag_id]
        
        # Get state
        document_count = 0
        index_state = {}
        config = {}
        
        if hasattr(rag, "document_count"):
            document_count = rag.document_count
        elif hasattr(rag, "get_document_count"):
            document_count = rag.get_document_count()
        
        if hasattr(rag, "get_index_state"):
            index_state = rag.get_index_state()
        
        if hasattr(rag, "config"):
            config = copy.deepcopy(rag.config) if isinstance(rag.config, dict) else {}
        
        snapshot = RAGSnapshot(
            snapshot_id=str(uuid.uuid4()),
            rag_id=rag_id,
            captured_at=datetime.now(),
            document_count=document_count,
            index_state=index_state,
            config=config,
        )
        
        self._snapshots[rag_id].append(snapshot)
        return snapshot
    
    def log_retrieval(
        self,
        rag_id: str,
        query: str,
        results: List[Dict[str, Any]],
        latency_ms: float,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RetrievalRecord:
        """Log a retrieval operation."""
        record = RetrievalRecord(
            record_id=str(uuid.uuid4()),
            rag_id=rag_id,
            query=query,
            results=copy.deepcopy(results),
            timestamp=datetime.now(),
            latency_ms=latency_ms,
            metadata=metadata or {},
        )
        
        self._retrievals.append(record)
        
        # Cache for deterministic replay
        cache_key = f"{rag_id}:{query}"
        self._cached_results[cache_key] = copy.deepcopy(results)
        
        return record
    
    def get_cached_results(
        self,
        rag_id: str,
        query: str,
    ) -> Optional[List[Dict[str, Any]]]:
        """Get cached retrieval results."""
        cache_key = f"{rag_id}:{query}"
        results = self._cached_results.get(cache_key)
        return copy.deepcopy(results) if results else None
    
    def wrap_retrieval(
        self,
        rag_id: str,
        retrieval_func: callable,
        use_cache: bool = True,
    ) -> callable:
        """Wrap a retrieval function for determinism."""
        async def wrapped(query: str, *args, **kwargs):
            # Check cache first
            if use_cache:
                cached = self.get_cached_results(rag_id, query)
                if cached is not None:
                    return cached
            
            # Execute retrieval
            start = datetime.now()
            
            import asyncio
            if asyncio.iscoroutinefunction(retrieval_func):
                results = await retrieval_func(query, *args, **kwargs)
            else:
                results = retrieval_func(query, *args, **kwargs)
            
            latency = (datetime.now() - start).total_seconds() * 1000
            
            # Log and cache
            self.log_retrieval(
                rag_id=rag_id,
                query=query,
                results=results,
                latency_ms=latency,
            )
            
            return results
        
        return wrapped
    
    def get_retrievals(
        self,
        rag_id: Optional[str] = None,
        query_contains: Optional[str] = None,
        limit: int = 100,
    ) -> List[RetrievalRecord]:
        """Get retrieval records."""
        records = self._retrievals
        
        if rag_id:
            records = [r for r in records if r.rag_id == rag_id]
        if query_contains:
            records = [r for r in records if query_contains.lower() in r.query.lower()]
        
        return records[-limit:]
    
    def get_snapshots(
        self,
        rag_id: str,
        limit: int = 50,
    ) -> List[RAGSnapshot]:
        """Get snapshots for a RAG system."""
        return self._snapshots.get(rag_id, [])[-limit:]
    
    def clear_cache(self, rag_id: Optional[str] = None) -> int:
        """Clear cached results."""
        if rag_id:
            prefix = f"{rag_id}:"
            keys_to_remove = [k for k in self._cached_results if k.startswith(prefix)]
            for k in keys_to_remove:
                del self._cached_results[k]
            return len(keys_to_remove)
        else:
            count = len(self._cached_results)
            self._cached_results.clear()
            return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        avg_latency = 0
        if self._retrievals:
            avg_latency = sum(r.latency_ms for r in self._retrievals) / len(self._retrievals)
        
        return {
            "registered_rags": len(self._rag_systems),
            "total_snapshots": sum(len(s) for s in self._snapshots.values()),
            "total_retrievals": len(self._retrievals),
            "cached_queries": len(self._cached_results),
            "avg_latency_ms": avg_latency,
        }
