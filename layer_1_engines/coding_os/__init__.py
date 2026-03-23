"""
CodingOS v1.0 — Coding Intelligence Operating System

A production-grade code change management layer for the Veritaxis stack.
Ported and extended from CodeSkull/Parmenion.

Four operating modes (hard-enforced):
  ASK   — read-only exploration
  EDIT  — scoped diffs with approval workflow
  AUDIT — issue identification, no changes
  AGENT — multi-agent coordination with task graphs

Three core engines:
  ModeController  — blocks violations at the gate
  DiffEngine      — generates, applies, and reverts proposals
  SymbolIndexer   — workspace-wide symbol navigation

Usage::

    from layer_1_engines.coding_os import CodingOS, Mode

    cos = CodingOS(workspace_root="s:/my_project")

    # Explore safely
    result = cos.validate("read_file", "src/main.py")

    # Switch to edit with approved scope
    cos.set_mode(Mode.EDIT, scope=["src/main.py"])

    # Propose a change
    original = open("src/main.py").read()
    modified = original.replace("old_func", "new_func")
    proposal = cos.propose("src/main.py", original, modified, reason="rename")

    # Apply it
    cos.apply(proposal.id)

    # Index the whole workspace
    stats = cos.index_workspace()
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from .models import (
    ApplyResult, ChangeProposal, ChangeStatus, CodingOSStats,
    Mode, OperationType, Symbol, ValidationResult,
)
from .core import DiffEngine, ModeController, SymbolIndexer

__version__ = "1.0.0"
logger = logging.getLogger(__name__)


class CodingOS:
    """
    Unified Coding Intelligence Operating System.

    Wraps ModeController + DiffEngine + SymbolIndexer behind one coherent API.
    """

    def __init__(
        self,
        workspace_root: str,
        state_dir:      Optional[str] = None,
    ) -> None:
        self.workspace_root = Path(workspace_root)
        _state = state_dir or str(self.workspace_root / ".coding_os")

        self.mode_ctrl = ModeController(state_dir=_state)
        self.diff      = DiffEngine(workspace_root=workspace_root)
        self.symbols   = SymbolIndexer()

        logger.info(
            "CodingOS v%s initialised — workspace=%s  mode=%s",
            __version__, workspace_root,
            self.mode_ctrl.get_current_mode()["context"]["mode"],
        )

    # ── Mode management ───────────────────────────────────────────────────────

    def set_mode(
        self,
        mode:          Mode,
        scope:         Optional[List[str]] = None,
        task_graph_id: Optional[str]       = None,
        initiated_by:  str                 = "user",
    ) -> Dict[str, Any]:
        """Switch operating mode. Returns result dict with success/error."""
        return self.mode_ctrl.set_mode(
            mode=mode, scope=scope,
            task_graph_id=task_graph_id, initiated_by=initiated_by,
        )

    def current_mode(self) -> Dict[str, Any]:
        return self.mode_ctrl.get_current_mode()

    def validate(self, operation: str, target: str = "") -> ValidationResult:
        """Gate-check an operation against the current mode."""
        op = OperationType(operation)
        return self.mode_ctrl.validate_operation(op, target)

    # ── Change proposal workflow ──────────────────────────────────────────────

    def propose(
        self,
        file_path:  str,
        original:   str,
        modified:   str,
        reason:     str,
        scope_symbol: Optional[str] = None,
        force_full: bool = False,
    ) -> ChangeProposal:
        """Generate a ChangeProposal. Does NOT write to disk."""
        return self.diff.generate_proposal(
            file_path=file_path,
            original_content=original,
            modified_content=modified,
            reason=reason,
            scope_symbol=scope_symbol,
            force_full=force_full,
        )

    def approve(self, proposal_id: str, approved_by: str = "user") -> bool:
        """Mark proposal as approved."""
        return self.diff.approve_proposal(proposal_id, approved_by)

    def apply(self, proposal_id: str, dry_run: bool = False) -> ApplyResult:
        """Apply a proposal (validates mode + scope first)."""
        proposal = self.diff.get_proposal(proposal_id)
        if not proposal:
            return ApplyResult(False, proposal_id, "Proposal not found", error="NOT_FOUND")
        check = self.mode_ctrl.validate_operation(OperationType.APPLY_DIFF, target=proposal.file_path)
        if not check.allowed:
            return ApplyResult(
                success=False,
                proposal_id=proposal_id,
                message=check.reason,
                error="MODE_BLOCKED",
            )
        return self.diff.apply_proposal(proposal_id, dry_run=dry_run)

    def revert(self, proposal_id: str) -> ApplyResult:
        """Revert an applied proposal from backup."""
        return self.diff.revert_proposal(proposal_id)

    def reject(self, proposal_id: str) -> bool:
        return self.diff.reject_proposal(proposal_id)

    def list_proposals(
        self,
        status:    Optional[ChangeStatus] = None,
        file_path: Optional[str]          = None,
    ) -> List[ChangeProposal]:
        return self.diff.list_proposals(status=status, file_path=file_path)

    def get_proposal(self, proposal_id: str) -> Optional[ChangeProposal]:
        return self.diff.get_proposal(proposal_id)

    # ── Symbol navigation ─────────────────────────────────────────────────────

    def index_workspace(self) -> Dict[str, Any]:
        """Index all source files in the workspace for symbol navigation."""
        total = self.symbols.index_workspace(self.workspace_root)
        return {"total_symbols": total, **self.symbols.stats()}

    def find_symbol(self, name: str) -> List[Symbol]:
        return self.symbols.find_symbol(name)

    def get_definition(self, name: str, file_path: Optional[str] = None) -> Optional[Symbol]:
        return self.symbols.get_definition(name, file_path)

    def search_symbols(self, query: str, max_results: int = 20) -> List[Symbol]:
        return self.symbols.search(query, max_results)

    # ── Diagnostics ───────────────────────────────────────────────────────────

    def stats(self) -> CodingOSStats:
        mode_info   = self.mode_ctrl.get_current_mode()
        diff_stats  = self.diff.get_stats()
        sym_stats   = self.symbols.stats()
        mode_stats  = self.mode_ctrl.get_stats()

        return CodingOSStats(
            mode              = mode_info["context"]["mode"],
            files_indexed     = sym_stats["files_indexed"],
            symbols_indexed   = sym_stats["total_symbols"],
            proposals_pending = diff_stats["by_status"].get("proposed", 0)
                              + diff_stats["by_status"].get("approved", 0),
            proposals_applied = diff_stats["by_status"].get("applied", 0),
            violations_logged = mode_stats["total_violations"],
        )

    def violations(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self.mode_ctrl.get_violations(limit=limit)

    def report(self) -> str:
        s = self.stats()
        lines = [
            f"CodingOS v{__version__} — workspace={self.workspace_root}",
            f"",
            f"MODE:      {s.mode.upper()}",
            f"",
            f"SYMBOLS:   {s.symbols_indexed} indexed across {s.files_indexed} files",
            f"PROPOSALS: {s.proposals_pending} pending  |  {s.proposals_applied} applied",
            f"VIOLATIONS:{s.violations_logged} logged",
        ]
        return "\n".join(lines)


# ── Agent registry hook ───────────────────────────────────────────────────────

def get_coding_os_agent() -> Dict[str, Any]:
    return {
        "id":      "coding_os",
        "name":    "Coding Intelligence OS",
        "version": __version__,
        "capabilities": [
            "mode_enforcement",       # ASK / EDIT / AUDIT / AGENT hard modes
            "diff_proposal",          # Generate unified diffs with reason + risk
            "blast_radius_analysis",  # Impact analysis before any change
            "change_approval",        # Gated apply workflow
            "auto_revert",            # Instant rollback from backup
            "symbol_indexing",        # AST-based go-to-definition (Python)
            "workspace_navigation",   # Cross-language symbol search
            "violation_tracking",     # Audit trail of blocked operations
        ],
        "engine": CodingOS,
    }


__all__ = ["CodingOS", "Mode", "get_coding_os_agent"]
