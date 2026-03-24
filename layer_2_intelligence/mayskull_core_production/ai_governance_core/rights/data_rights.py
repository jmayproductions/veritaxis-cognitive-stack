# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Data Rights
# ═══════════════════════════════════════════════════════════════════════════════

"""
Data rights management.

Manages data subject rights and requests.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional


class DataRightType(Enum):
    """Types of data rights."""
    ACCESS = "access"
    RECTIFICATION = "rectification"
    ERASURE = "erasure"
    PORTABILITY = "portability"
    RESTRICTION = "restriction"
    OBJECTION = "objection"
    AUTOMATED_DECISION = "automated_decision"


class RequestStatus(Enum):
    """Status of data rights request."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DENIED = "denied"
    PARTIALLY_COMPLETED = "partially_completed"


@dataclass
class DataRight:
    """Data right definition."""
    right_type: DataRightType
    description: str
    deadline_days: int
    conditions: List[str] = field(default_factory=list)
    exemptions: List[str] = field(default_factory=list)


@dataclass
class RightRequest:
    """Data rights request."""
    id: str
    subject_id: str
    right_type: DataRightType
    status: RequestStatus
    created: datetime
    deadline: datetime
    details: Dict[str, Any] = field(default_factory=dict)
    completed: Optional[datetime] = None
    response: Optional[str] = None


class DataRights:
    """
    Data rights management.
    
    Handles data subject rights requests.
    """
    
    def __init__(self):
        self._rights: Dict[str, DataRight] = {}
        self._requests: Dict[str, RightRequest] = {}
        self._request_counter = 0
        
        # Initialize default rights
        self._init_default_rights()
        
        # Statistics
        self._stats = {
            "total_requests": 0,
            "pending": 0,
            "completed": 0,
            "denied": 0,
            "overdue": 0,
        }
    
    def _init_default_rights(self) -> None:
        """Initialize default data rights (GDPR-aligned)."""
        defaults = [
            DataRight(
                right_type=DataRightType.ACCESS,
                description="Right to access personal data",
                deadline_days=30,
            ),
            DataRight(
                right_type=DataRightType.RECTIFICATION,
                description="Right to correct inaccurate data",
                deadline_days=30,
            ),
            DataRight(
                right_type=DataRightType.ERASURE,
                description="Right to be forgotten",
                deadline_days=30,
                exemptions=["legal_obligation", "public_interest", "legal_claims"],
            ),
            DataRight(
                right_type=DataRightType.PORTABILITY,
                description="Right to receive data in portable format",
                deadline_days=30,
                conditions=["consent_based", "contract_based", "automated_processing"],
            ),
            DataRight(
                right_type=DataRightType.RESTRICTION,
                description="Right to restrict processing",
                deadline_days=30,
            ),
            DataRight(
                right_type=DataRightType.OBJECTION,
                description="Right to object to processing",
                deadline_days=30,
            ),
            DataRight(
                right_type=DataRightType.AUTOMATED_DECISION,
                description="Right not to be subject to automated decisions",
                deadline_days=30,
                exemptions=["contract_necessity", "legal_authorization", "explicit_consent"],
            ),
        ]
        
        for right in defaults:
            self._rights[right.right_type.value] = right
    
    def submit_request(
        self,
        subject_id: str,
        right_type: DataRightType,
        details: Optional[Dict[str, Any]] = None,
    ) -> RightRequest:
        """Submit a data rights request."""
        self._request_counter += 1
        self._stats["total_requests"] += 1
        self._stats["pending"] += 1
        
        right = self._rights.get(right_type.value)
        deadline_days = right.deadline_days if right else 30
        
        request = RightRequest(
            id=f"DRR-{self._request_counter:06d}",
            subject_id=subject_id,
            right_type=right_type,
            status=RequestStatus.PENDING,
            created=datetime.now(),
            deadline=datetime.now() + timedelta(days=deadline_days),
            details=details or {},
        )
        
        self._requests[request.id] = request
        return request
    
    def process_request(
        self,
        request_id: str,
        action: str = "approve",
        response: Optional[str] = None,
    ) -> Optional[RightRequest]:
        """Process a data rights request."""
        if request_id not in self._requests:
            return None
        
        request = self._requests[request_id]
        
        if request.status != RequestStatus.PENDING:
            return request
        
        self._stats["pending"] -= 1
        
        if action == "approve":
            request.status = RequestStatus.IN_PROGRESS
        elif action == "deny":
            request.status = RequestStatus.DENIED
            request.completed = datetime.now()
            request.response = response
            self._stats["denied"] += 1
        
        return request
    
    def complete_request(
        self,
        request_id: str,
        response: str,
        partial: bool = False,
    ) -> Optional[RightRequest]:
        """Complete a data rights request."""
        if request_id not in self._requests:
            return None
        
        request = self._requests[request_id]
        request.completed = datetime.now()
        request.response = response
        
        if partial:
            request.status = RequestStatus.PARTIALLY_COMPLETED
        else:
            request.status = RequestStatus.COMPLETED
        
        self._stats["completed"] += 1
        
        return request
    
    def check_overdue(self) -> List[RightRequest]:
        """Check for overdue requests."""
        overdue = []
        now = datetime.now()
        
        for request in self._requests.values():
            if request.status in (RequestStatus.PENDING, RequestStatus.IN_PROGRESS):
                if request.deadline < now:
                    overdue.append(request)
        
        self._stats["overdue"] = len(overdue)
        return overdue
    
    def verify_right(
        self,
        right_type: DataRightType,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Verify if a right can be exercised."""
        right = self._rights.get(right_type.value)
        
        if not right:
            return {"can_exercise": False, "reason": "Right not recognized"}
        
        # Check conditions
        if right.conditions:
            conditions_met = any(context.get(c) for c in right.conditions)
            if not conditions_met:
                return {
                    "can_exercise": False,
                    "reason": f"Conditions not met: {right.conditions}",
                }
        
        # Check exemptions
        for exemption in right.exemptions:
            if context.get(exemption):
                return {
                    "can_exercise": False,
                    "reason": f"Exemption applies: {exemption}",
                }
        
        return {
            "can_exercise": True,
            "deadline_days": right.deadline_days,
            "description": right.description,
        }
    
    def get_request(self, request_id: str) -> Optional[RightRequest]:
        """Get a request by ID."""
        return self._requests.get(request_id)
    
    def get_requests_by_subject(self, subject_id: str) -> List[RightRequest]:
        """Get all requests for a subject."""
        return [r for r in self._requests.values() if r.subject_id == subject_id]
    
    def get_pending_requests(self) -> List[RightRequest]:
        """Get all pending requests."""
        return [
            r for r in self._requests.values()
            if r.status in (RequestStatus.PENDING, RequestStatus.IN_PROGRESS)
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get data rights statistics."""
        self.check_overdue()  # Update overdue count
        
        return {
            **self._stats,
            "by_type": {
                t.value: len([r for r in self._requests.values() if r.right_type == t])
                for t in DataRightType
            },
            "compliance_rate": (
                1 - self._stats["overdue"] / self._stats["total_requests"]
                if self._stats["total_requests"] > 0
                else 1.0
            ),
        }
