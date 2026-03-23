# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Cognition Protocol
# ═══════════════════════════════════════════════════════════════════════════════

"""
Cognition protocol.

Protocol for distributed cognitive processing.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class CognitionMessageType(Enum):
    """Cognition message types."""
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    REASONING_CHAIN = "reasoning_chain"
    KNOWLEDGE_QUERY = "knowledge_query"
    KNOWLEDGE_RESPONSE = "knowledge_response"
    SYNTHESIS_REQUEST = "synthesis_request"
    SYNTHESIS_RESULT = "synthesis_result"


class ProcessingMode(Enum):
    """Processing modes."""
    SYNCHRONOUS = "synchronous"
    ASYNCHRONOUS = "asynchronous"
    STREAMING = "streaming"


@dataclass
class CognitionMessage:
    """Cognition protocol message."""
    id: str
    type: CognitionMessageType
    source: str
    target: str
    task_id: str
    payload: Dict[str, Any]
    mode: ProcessingMode = ProcessingMode.ASYNCHRONOUS
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CognitionSession:
    """Cognition session."""
    id: str
    participants: List[str]
    task_type: str
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None


class CognitionProtocol:
    """
    Cognition protocol.
    
    Handles distributed cognitive processing.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._sessions: Dict[str, CognitionSession] = {}
        self._messages: List[CognitionMessage] = []
        
        # Task tracking
        self._pending_tasks: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "tasks_requested": 0,
            "tasks_completed": 0,
            "sessions_created": 0,
        }
    
    def create_session(
        self,
        participants: List[str],
        task_type: str,
    ) -> CognitionSession:
        """Create cognition session."""
        session = CognitionSession(
            id=f"cog-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            participants=participants,
            task_type=task_type,
        )
        
        self._sessions[session.id] = session
        self._stats["sessions_created"] += 1
        
        return session
    
    def request_task(
        self,
        target: str,
        task_type: str,
        payload: Dict[str, Any],
        mode: ProcessingMode = ProcessingMode.ASYNCHRONOUS,
    ) -> CognitionMessage:
        """Request cognitive task."""
        task_id = f"task-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        message = CognitionMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=CognitionMessageType.TASK_REQUEST,
            source=self._node_id,
            target=target,
            task_id=task_id,
            payload={
                "task_type": task_type,
                **payload,
            },
            mode=mode,
        )
        
        self._messages.append(message)
        self._pending_tasks[task_id] = {"status": "pending"}
        self._stats["tasks_requested"] += 1
        
        return message
    
    def respond_to_task(
        self,
        task_id: str,
        target: str,
        result: Dict[str, Any],
    ) -> CognitionMessage:
        """Respond to cognitive task."""
        message = CognitionMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=CognitionMessageType.TASK_RESPONSE,
            source=self._node_id,
            target=target,
            task_id=task_id,
            payload={"result": result},
        )
        
        self._messages.append(message)
        
        return message
    
    def send_reasoning_chain(
        self,
        target: str,
        task_id: str,
        chain: List[Dict[str, Any]],
    ) -> CognitionMessage:
        """Send reasoning chain."""
        message = CognitionMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=CognitionMessageType.REASONING_CHAIN,
            source=self._node_id,
            target=target,
            task_id=task_id,
            payload={"chain": chain},
        )
        
        self._messages.append(message)
        
        return message
    
    def query_knowledge(
        self,
        target: str,
        query: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> CognitionMessage:
        """Query distributed knowledge."""
        message = CognitionMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=CognitionMessageType.KNOWLEDGE_QUERY,
            source=self._node_id,
            target=target,
            task_id=f"query-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            payload={
                "query": query,
                "context": context or {},
            },
        )
        
        self._messages.append(message)
        
        return message
    
    def request_synthesis(
        self,
        targets: List[str],
        task_id: str,
        components: List[Dict[str, Any]],
    ) -> List[CognitionMessage]:
        """Request synthesis from multiple nodes."""
        messages = []
        
        for target in targets:
            message = CognitionMessage(
                id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                type=CognitionMessageType.SYNTHESIS_REQUEST,
                source=self._node_id,
                target=target,
                task_id=task_id,
                payload={"components": components},
            )
            
            self._messages.append(message)
            messages.append(message)
        
        return messages
    
    def receive_message(
        self,
        message_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive and process message."""
        msg_type = CognitionMessageType(message_data.get("type"))
        
        if msg_type == CognitionMessageType.TASK_RESPONSE:
            task_id = message_data.get("task_id")
            if task_id in self._pending_tasks:
                self._pending_tasks[task_id]["status"] = "completed"
                self._pending_tasks[task_id]["result"] = message_data.get("payload", {}).get("result")
                self._stats["tasks_completed"] += 1
        
        return {"received": True, "type": msg_type.value}
    
    def get_pending_tasks(self) -> Dict[str, Dict[str, Any]]:
        """Get pending tasks."""
        return {
            k: v for k, v in self._pending_tasks.items()
            if v.get("status") == "pending"
        }
    
    def end_session(
        self,
        session_id: str,
    ) -> Dict[str, Any]:
        """End cognition session."""
        if session_id not in self._sessions:
            return {"ended": False, "reason": "not_found"}
        
        self._sessions[session_id].ended_at = datetime.now()
        
        return {"ended": True, "session_id": session_id}
    
    def get_session(
        self,
        session_id: str,
    ) -> Optional[CognitionSession]:
        """Get session."""
        return self._sessions.get(session_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protocol statistics."""
        return {
            "node_id": self._node_id,
            "active_sessions": len([s for s in self._sessions.values() if not s.ended_at]),
            "pending_tasks": len(self.get_pending_tasks()),
            **self._stats,
        }
