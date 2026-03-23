# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Tool Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
import uuid
import copy


@dataclass
class ToolExecution:
    """Record of a tool execution."""
    execution_id: str
    tool_id: str
    tool_name: str
    inputs: Dict[str, Any]
    output: Any
    started_at: datetime
    completed_at: datetime
    success: bool
    error: Optional[str] = None


@dataclass
class ToolMock:
    """Mock configuration for a tool."""
    mock_id: str
    tool_id: str
    response: Any
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    call_count: int = 0


class ToolBridge:
    """
    Bridge for tool integration.
    
    Provides:
    - Tool execution tracking
    - Tool mocking
    - Deterministic tool execution
    """
    
    def __init__(self):
        self._tools: Dict[str, Any] = {}
        self._executions: List[ToolExecution] = []
        self._mocks: Dict[str, ToolMock] = {}
        self._cached_outputs: Dict[str, Any] = {}
    
    def register_tool(
        self,
        tool_id: str,
        tool_func: Callable,
        tool_name: Optional[str] = None,
    ) -> None:
        """Register a tool."""
        self._tools[tool_id] = {
            "func": tool_func,
            "name": tool_name or tool_id,
        }
    
    def unregister_tool(self, tool_id: str) -> bool:
        """Unregister a tool."""
        if tool_id in self._tools:
            del self._tools[tool_id]
            return True
        return False
    
    async def execute(
        self,
        tool_id: str,
        inputs: Dict[str, Any],
        use_mock: bool = True,
        use_cache: bool = False,
    ) -> ToolExecution:
        """Execute a tool with tracking."""
        started_at = datetime.now()
        tool_name = self._tools.get(tool_id, {}).get("name", tool_id)
        
        execution = ToolExecution(
            execution_id=str(uuid.uuid4()),
            tool_id=tool_id,
            tool_name=tool_name,
            inputs=copy.deepcopy(inputs),
            output=None,
            started_at=started_at,
            completed_at=started_at,
            success=False,
        )
        
        try:
            # Check for mock
            if use_mock and tool_id in self._mocks:
                mock = self._mocks[tool_id]
                if mock.condition is None or mock.condition(inputs):
                    mock.call_count += 1
                    execution.output = copy.deepcopy(mock.response)
                    execution.success = True
                    execution.completed_at = datetime.now()
                    self._executions.append(execution)
                    return execution
            
            # Check cache
            if use_cache:
                cache_key = f"{tool_id}:{str(sorted(inputs.items()))}"
                if cache_key in self._cached_outputs:
                    execution.output = copy.deepcopy(self._cached_outputs[cache_key])
                    execution.success = True
                    execution.completed_at = datetime.now()
                    self._executions.append(execution)
                    return execution
            
            # Execute tool
            if tool_id not in self._tools:
                raise ValueError(f"Tool not found: {tool_id}")
            
            tool_func = self._tools[tool_id]["func"]
            
            import asyncio
            if asyncio.iscoroutinefunction(tool_func):
                result = await tool_func(**inputs)
            else:
                result = tool_func(**inputs)
            
            execution.output = result
            execution.success = True
            
            # Cache result
            if use_cache:
                cache_key = f"{tool_id}:{str(sorted(inputs.items()))}"
                self._cached_outputs[cache_key] = copy.deepcopy(result)
            
        except Exception as e:
            execution.error = str(e)
            execution.success = False
        
        execution.completed_at = datetime.now()
        self._executions.append(execution)
        return execution
    
    def mock_tool(
        self,
        tool_id: str,
        response: Any,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
    ) -> ToolMock:
        """Mock a tool's response."""
        mock = ToolMock(
            mock_id=str(uuid.uuid4()),
            tool_id=tool_id,
            response=response,
            condition=condition,
        )
        self._mocks[tool_id] = mock
        return mock
    
    def unmock_tool(self, tool_id: str) -> bool:
        """Remove a tool mock."""
        if tool_id in self._mocks:
            del self._mocks[tool_id]
            return True
        return False
    
    def clear_mocks(self) -> int:
        """Clear all mocks."""
        count = len(self._mocks)
        self._mocks.clear()
        return count
    
    def wrap_tool(
        self,
        tool_id: str,
        use_mock: bool = True,
        use_cache: bool = False,
    ) -> Callable:
        """Wrap a tool for deterministic execution."""
        async def wrapped(**inputs):
            execution = await self.execute(
                tool_id=tool_id,
                inputs=inputs,
                use_mock=use_mock,
                use_cache=use_cache,
            )
            if not execution.success:
                raise RuntimeError(execution.error or "Tool execution failed")
            return execution.output
        
        return wrapped
    
    def get_executions(
        self,
        tool_id: Optional[str] = None,
        success: Optional[bool] = None,
        limit: int = 100,
    ) -> List[ToolExecution]:
        """Get tool executions."""
        execs = self._executions
        
        if tool_id:
            execs = [e for e in execs if e.tool_id == tool_id]
        if success is not None:
            execs = [e for e in execs if e.success == success]
        
        return execs[-limit:]
    
    def replay_executions(
        self,
        executions: List[ToolExecution],
    ) -> List[ToolExecution]:
        """Replay a sequence of executions using mocks."""
        results = []
        
        # Set up mocks from execution history
        for exec in executions:
            self.mock_tool(exec.tool_id, exec.output)
        
        # Re-execute with mocks
        import asyncio
        for exec in executions:
            result = asyncio.get_event_loop().run_until_complete(
                self.execute(exec.tool_id, exec.inputs, use_mock=True)
            )
            results.append(result)
        
        return results
    
    def clear_cache(self, tool_id: Optional[str] = None) -> int:
        """Clear cached outputs."""
        if tool_id:
            prefix = f"{tool_id}:"
            keys_to_remove = [k for k in self._cached_outputs if k.startswith(prefix)]
            for k in keys_to_remove:
                del self._cached_outputs[k]
            return len(keys_to_remove)
        else:
            count = len(self._cached_outputs)
            self._cached_outputs.clear()
            return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        successful = sum(1 for e in self._executions if e.success)
        
        return {
            "registered_tools": len(self._tools),
            "total_executions": len(self._executions),
            "successful_executions": successful,
            "active_mocks": len(self._mocks),
            "cached_outputs": len(self._cached_outputs),
        }
