"""
CodingOS Models — shared types for the Coding Intelligence Operating System.

Ported and unified from CodeSkull (Parmenion) for Veritaxis stack integration.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


# ── Operating Modes ───────────────────────────────────────────────────────────

class Mode(str, Enum):
    """Hard-enforced operating mode for all code operations."""
    ASK   = "ask"    # Read-only: explanation, exploration, reasoning
    EDIT  = "edit"   # Scoped write: diffs only, approved files/symbols
    AUDIT = "audit"  # Issue identification: no code changes
    AGENT = "agent"  # Multi-agent: requires task graph + budget


class OperationType(str, Enum):
    READ_FILE       = "read_file"
    WRITE_FILE      = "write_file"
    DELETE_FILE     = "delete_file"
    EXECUTE_COMMAND = "execute_command"
    GENERATE_DIFF   = "generate_diff"
    APPLY_DIFF      = "apply_diff"
    CREATE_ISSUE    = "create_issue"
    START_SWARM     = "start_swarm"
    AGENT_MESSAGE   = "agent_message"
    EXPLANATION     = "explanation"
    NAVIGATION      = "navigation"


class ViolationType(str, Enum):
    WRITE_IN_ASK      = "write_in_ask_mode"
    EXECUTE_IN_ASK    = "execute_in_ask_mode"
    MODIFY_IN_AUDIT   = "modify_in_audit_mode"
    OUT_OF_SCOPE      = "out_of_scope"
    NO_TASK_GRAPH     = "no_task_graph_in_agent_mode"
    BUDGET_EXCEEDED   = "budget_exceeded"
    UNAUTHORIZED_FILE = "unauthorized_file"


# ── Change Management ─────────────────────────────────────────────────────────

class RiskLevel(str, Enum):
    LOW      = "low"       # Cosmetic, comments, formatting
    MEDIUM   = "medium"    # Logic changes, single function
    HIGH     = "high"      # Multiple functions, API changes
    CRITICAL = "critical"  # Core systems, security, data


class ChangeStatus(str, Enum):
    PROPOSED = "proposed"   # Generated, awaiting review
    APPROVED = "approved"   # User approved
    APPLIED  = "applied"    # Successfully applied
    REJECTED = "rejected"   # User rejected
    REVERTED = "reverted"   # Applied then reverted
    FAILED   = "failed"     # Apply failed


class RevertStrategy(str, Enum):
    AUTO   = "auto"    # Auto-revert from backup
    GIT    = "git"     # Use git checkout
    MANUAL = "manual"  # Requires manual intervention


# ── Mode Data Structures ──────────────────────────────────────────────────────

@dataclass
class ModeConfig:
    mode:                Mode
    allowed_operations:  set
    requires_scope:      bool = False
    requires_approval:   bool = False
    requires_task_graph: bool = False
    description:         str  = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode":                self.mode.value,
            "allowed_operations":  [op.value for op in self.allowed_operations],
            "requires_scope":      self.requires_scope,
            "requires_approval":   self.requires_approval,
            "requires_task_graph": self.requires_task_graph,
            "description":         self.description,
        }


@dataclass
class ModeContext:
    mode:           Mode
    scope:          Optional[List[str]] = None
    task_graph_id:  Optional[str]       = None
    initiated_by:   str                 = "user"
    initiated_at:   str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode":          self.mode.value,
            "scope":         self.scope,
            "task_graph_id": self.task_graph_id,
            "initiated_by":  self.initiated_by,
            "initiated_at":  self.initiated_at,
        }


@dataclass
class ModeViolation:
    id:                  str
    timestamp:           str
    violation_type:      ViolationType
    attempted_mode:      Mode
    attempted_operation: OperationType
    target:              str
    reason:              str
    blocked:             bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id":                  self.id,
            "timestamp":           self.timestamp,
            "violation_type":      self.violation_type.value,
            "attempted_mode":      self.attempted_mode.value,
            "attempted_operation": self.attempted_operation.value,
            "target":              self.target,
            "reason":              self.reason,
            "blocked":             self.blocked,
        }


@dataclass
class ValidationResult:
    allowed:   bool
    reason:    str
    violation: Optional[ModeViolation] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "allowed":   self.allowed,
            "reason":    self.reason,
            "violation": self.violation.to_dict() if self.violation else None,
        }


# ── Change Proposal Structures ────────────────────────────────────────────────

@dataclass
class BlastRadius:
    files_touched:        int
    symbols_affected:     List[str]
    dependencies_affected: List[str]
    dependents_affected:  List[str]
    estimated_risk:       RiskLevel
    explanation:          str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "files_touched":         self.files_touched,
            "symbols_affected":      self.symbols_affected,
            "dependencies_affected": self.dependencies_affected,
            "dependents_affected":   self.dependents_affected,
            "estimated_risk":        self.estimated_risk.value,
            "explanation":           self.explanation,
        }


@dataclass
class ChangeProposal:
    id:               str
    file_path:        str
    reason:           str
    risk:             RiskLevel
    diff:             str
    symbols_affected: List[str]
    blast_radius:     Optional[BlastRadius]
    revert_strategy:  RevertStrategy
    scope_symbol:     Optional[str]  = None
    created_at:       str = field(default_factory=lambda: datetime.utcnow().isoformat())
    created_by:       str  = "agent"
    status:           ChangeStatus = ChangeStatus.PROPOSED
    approved_at:      Optional[str] = None
    approved_by:      Optional[str] = None
    applied_at:       Optional[str] = None
    reverted_at:      Optional[str] = None
    original_hash:    Optional[str] = None
    backup_path:      Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["risk"]            = self.risk.value
        d["status"]          = self.status.value
        d["revert_strategy"] = self.revert_strategy.value
        if self.blast_radius:
            d["blast_radius"] = self.blast_radius.to_dict()
        return d


@dataclass
class ApplyResult:
    success:     bool
    proposal_id: str
    message:     str
    backup_path: Optional[str] = None
    error:       Optional[str] = None


# ── Symbol Structures ─────────────────────────────────────────────────────────

@dataclass
class Symbol:
    name:      str
    type:      str   # function, class, variable, method, import
    file_path: str
    line:      int
    col:       int            = 0
    end_line:  Optional[int]  = None
    docstring: Optional[str]  = None
    parent:    Optional[str]  = None
    signature: Optional[str]  = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ── Top-Level Result ──────────────────────────────────────────────────────────

@dataclass
class CodingOSStats:
    mode:              str
    files_indexed:     int = 0
    symbols_indexed:   int = 0
    proposals_pending: int = 0
    proposals_applied: int = 0
    violations_logged: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


__all__ = [
    "Mode", "OperationType", "ViolationType",
    "RiskLevel", "ChangeStatus", "RevertStrategy",
    "ModeConfig", "ModeContext", "ModeViolation", "ValidationResult",
    "BlastRadius", "ChangeProposal", "ApplyResult",
    "Symbol", "CodingOSStats",
]
