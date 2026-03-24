# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import copy
import uuid


@dataclass
class Snapshot:
    """Complete system state snapshot."""
    snapshot_id: str
    timestamp: datetime
    input_state: Dict[str, Any] = field(default_factory=dict)
    agents_state: Dict[str, Any] = field(default_factory=dict)
    memory_state: Dict[str, Any] = field(default_factory=dict)
    tools_state: Dict[str, Any] = field(default_factory=dict)
    model_state: Dict[str, Any] = field(default_factory=dict)
    pipeline_state: Dict[str, Any] = field(default_factory=dict)
    execution_state: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    hash: str = ""
    parent_snapshot: Optional[str] = None


class SnapshotEngine:
    """
    Captures complete system state snapshots.
    
    Every snapshot includes:
    - Input state
    - Agent states
    - Memory state
    - Tool states
    - Model states
    - Pipeline states
    - Execution context
    """
    
    def __init__(self):
        self._snapshots: Dict[str, Snapshot] = {}
        self._latest_snapshot: Optional[str] = None
        self._snapshot_chain: List[str] = []
    
    async def capture(
        self,
        context: Any,
        include_metadata: bool = True,
    ) -> Snapshot:
        """
        Capture a complete system snapshot.
        
        Args:
            context: Execution context with state accessors
            include_metadata: Whether to include metadata
            
        Returns:
            Complete Snapshot object
        """
        import hashlib
        import json
        
        snapshot_id = str(uuid.uuid4())
        timestamp = datetime.now()
        
        # Capture all state components
        input_state = self._extract_input_state(context)
        agents_state = await self._extract_agents_state(context)
        memory_state = await self._extract_memory_state(context)
        tools_state = self._extract_tools_state(context)
        model_state = self._extract_model_state(context)
        pipeline_state = self._extract_pipeline_state(context)
        execution_state = self._extract_execution_state(context)
        
        # Collect metadata
        metadata = {}
        if include_metadata:
            metadata = self._collect_metadata(context)
        
        # Create snapshot
        snapshot = Snapshot(
            snapshot_id=snapshot_id,
            timestamp=timestamp,
            input_state=input_state,
            agents_state=agents_state,
            memory_state=memory_state,
            tools_state=tools_state,
            model_state=model_state,
            pipeline_state=pipeline_state,
            execution_state=execution_state,
            metadata=metadata,
            parent_snapshot=self._latest_snapshot,
        )
        
        # Compute hash
        hash_data = {
            "input": input_state,
            "agents": agents_state,
            "memory": memory_state,
            "tools": tools_state,
            "models": model_state,
            "pipelines": pipeline_state,
            "execution": execution_state,
        }
        raw = json.dumps(hash_data, sort_keys=True, default=str).encode()
        snapshot.hash = hashlib.sha256(raw).hexdigest()
        
        # Store snapshot
        self._snapshots[snapshot_id] = snapshot
        self._latest_snapshot = snapshot_id
        self._snapshot_chain.append(snapshot_id)
        
        return snapshot
    
    def _extract_input_state(self, context: Any) -> Dict[str, Any]:
        """Extract input state from context."""
        if hasattr(context, 'input'):
            return {"input": copy.deepcopy(context.input)}
        elif hasattr(context, 'get_input'):
            return {"input": copy.deepcopy(context.get_input())}
        elif isinstance(context, dict) and 'input' in context:
            return {"input": copy.deepcopy(context['input'])}
        return {}
    
    async def _extract_agents_state(self, context: Any) -> Dict[str, Any]:
        """Extract agents state from context."""
        if hasattr(context, 'agents_state'):
            if callable(context.agents_state):
                state = context.agents_state()
                if hasattr(state, '__await__'):
                    state = await state
                return copy.deepcopy(state)
            return copy.deepcopy(context.agents_state)
        elif hasattr(context, 'get_agents_state'):
            state = context.get_agents_state()
            if hasattr(state, '__await__'):
                state = await state
            return copy.deepcopy(state)
        return {}
    
    async def _extract_memory_state(self, context: Any) -> Dict[str, Any]:
        """Extract memory state from context."""
        if hasattr(context, 'memory_state'):
            if callable(context.memory_state):
                state = context.memory_state()
                if hasattr(state, '__await__'):
                    state = await state
                return copy.deepcopy(state)
            return copy.deepcopy(context.memory_state)
        elif hasattr(context, 'get_memory_state'):
            state = context.get_memory_state()
            if hasattr(state, '__await__'):
                state = await state
            return copy.deepcopy(state)
        return {}
    
    def _extract_tools_state(self, context: Any) -> Dict[str, Any]:
        """Extract tools state from context."""
        if hasattr(context, 'tool_state'):
            if callable(context.tool_state):
                return copy.deepcopy(context.tool_state())
            return copy.deepcopy(context.tool_state)
        elif hasattr(context, 'get_tool_state'):
            return copy.deepcopy(context.get_tool_state())
        return {}
    
    def _extract_model_state(self, context: Any) -> Dict[str, Any]:
        """Extract model state from context."""
        if hasattr(context, 'model_state'):
            if callable(context.model_state):
                return copy.deepcopy(context.model_state())
            return copy.deepcopy(context.model_state)
        elif hasattr(context, 'get_model_state'):
            return copy.deepcopy(context.get_model_state())
        return {}
    
    def _extract_pipeline_state(self, context: Any) -> Dict[str, Any]:
        """Extract pipeline state from context."""
        if hasattr(context, 'pipeline_state'):
            if callable(context.pipeline_state):
                return copy.deepcopy(context.pipeline_state())
            return copy.deepcopy(context.pipeline_state)
        elif hasattr(context, 'get_pipeline_state'):
            return copy.deepcopy(context.get_pipeline_state())
        return {}
    
    def _extract_execution_state(self, context: Any) -> Dict[str, Any]:
        """Extract execution state from context."""
        state = {}
        
        if hasattr(context, 'execution_id'):
            state['execution_id'] = context.execution_id
        if hasattr(context, 'timestamp'):
            state['timestamp'] = str(context.timestamp)
        if hasattr(context, 'seed'):
            state['seed'] = context.seed
        if hasattr(context, 'mode'):
            state['mode'] = str(context.mode)
        
        return state
    
    def _collect_metadata(self, context: Any) -> Dict[str, Any]:
        """Collect execution metadata."""
        import platform
        import sys
        
        metadata = {
            "python_version": sys.version,
            "platform": platform.platform(),
            "capture_time": datetime.now().isoformat(),
        }
        
        if hasattr(context, 'metadata'):
            metadata.update(context.metadata)
        
        return metadata
    
    def get_snapshot(self, snapshot_id: str) -> Optional[Snapshot]:
        """Get a snapshot by ID."""
        return self._snapshots.get(snapshot_id)
    
    def get_latest(self) -> Optional[Snapshot]:
        """Get the latest snapshot."""
        if self._latest_snapshot:
            return self._snapshots.get(self._latest_snapshot)
        return None
    
    def get_chain(self, limit: int = 100) -> List[Snapshot]:
        """Get the snapshot chain."""
        chain_ids = self._snapshot_chain[-limit:]
        return [
            self._snapshots[sid]
            for sid in chain_ids
            if sid in self._snapshots
        ]
    
    def diff(
        self,
        snapshot_a: str,
        snapshot_b: str,
    ) -> Dict[str, Any]:
        """Compute diff between two snapshots."""
        sa = self._snapshots.get(snapshot_a)
        sb = self._snapshots.get(snapshot_b)
        
        if not sa or not sb:
            return {"error": "Snapshot not found"}
        
        diff_result = {
            "snapshot_a": snapshot_a,
            "snapshot_b": snapshot_b,
            "components": {},
        }
        
        components = [
            'input_state', 'agents_state', 'memory_state',
            'tools_state', 'model_state', 'pipeline_state',
        ]
        
        for comp in components:
            data_a = getattr(sa, comp, {})
            data_b = getattr(sb, comp, {})
            
            if data_a != data_b:
                diff_result["components"][comp] = {
                    "changed": True,
                    "keys_a": list(data_a.keys()),
                    "keys_b": list(data_b.keys()),
                }
            else:
                diff_result["components"][comp] = {"changed": False}
        
        return diff_result
    
    def clear(self, keep_latest: bool = False) -> int:
        """Clear snapshots."""
        if keep_latest and self._latest_snapshot:
            latest = self._snapshots.get(self._latest_snapshot)
            count = len(self._snapshots) - 1
            self._snapshots = {self._latest_snapshot: latest} if latest else {}
            self._snapshot_chain = [self._latest_snapshot] if latest else []
        else:
            count = len(self._snapshots)
            self._snapshots.clear()
            self._snapshot_chain.clear()
            self._latest_snapshot = None
        
        return count
