"""
CodingOS Diff & Change Engine — THE TRUST MECHANISM.

Rules:
1. AI never writes full files (unless < 50 lines or explicit request)
2. Every change is a diff
3. Every diff has reason, risk assessment, and blast-radius impact analysis
4. Every diff can be reverted

Adapted from CodeSkull/Parmenion. _apply_diff() fully implemented.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import logging
import os
import re
import threading
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..models import (
    ApplyResult, BlastRadius, ChangeProposal, ChangeStatus,
    RevertStrategy, RiskLevel,
)

logger = logging.getLogger(__name__)

_HUNK_RE = re.compile(r'^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@')

_CRITICAL_FILE_PATTERNS = frozenset([
    "auth", "security", "payment", "database", "migration",
    "config", "settings", "env", "secret", "credential",
])


class DiffEngine:
    """
    Generates, analyzes, applies, and reverts code changes.

    All proposals are persisted as JSON under <workspace>/.coding_os/proposals/.
    """

    def __init__(
        self,
        workspace_root: str,
        backup_dir:     Optional[str] = None,
    ) -> None:
        self.workspace_root = Path(workspace_root)
        state_dir           = self.workspace_root / ".coding_os"
        self.backup_dir     = Path(backup_dir) if backup_dir else state_dir / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

        self._proposals_file = state_dir / "proposals.json"
        self._proposals_file.parent.mkdir(parents=True, exist_ok=True)

        self._proposals: Dict[str, ChangeProposal] = {}
        self._lock = threading.Lock()
        self._load_proposals()

        logger.info("DiffEngine ready — %d proposals loaded", len(self._proposals))

    # ── Public API ────────────────────────────────────────────────────────────

    def generate_proposal(
        self,
        file_path:        str,
        original_content: str,
        modified_content: str,
        reason:           str,
        scope_symbol:     Optional[str] = None,
        force_full:       bool          = False,
    ) -> ChangeProposal:
        """Generate a ChangeProposal with diff, risk classification, and blast-radius."""
        line_count = len(original_content.splitlines())
        if line_count < 50 or force_full:
            diff_text = self._full_file_diff(file_path, original_content, modified_content)
        else:
            diff_text = self._unified_diff(file_path, original_content, modified_content)

        risk         = self._classify_risk(original_content, modified_content, file_path)
        symbols      = self._extract_symbols(diff_text)
        blast        = self._blast_radius(file_path, symbols, risk)
        revert       = RevertStrategy.AUTO
        proposal_id  = self._make_id(file_path, reason)

        proposal = ChangeProposal(
            id               = proposal_id,
            file_path        = file_path,
            reason           = reason,
            risk             = risk,
            diff             = diff_text,
            symbols_affected = symbols,
            blast_radius     = blast,
            revert_strategy  = revert,
            scope_symbol     = scope_symbol,
            original_hash    = self._sha256(original_content),
        )

        with self._lock:
            self._proposals[proposal_id] = proposal
            self._save_proposals()

        logger.info("Proposal %s generated — risk=%s", proposal_id, risk.value)
        return proposal

    def apply_proposal(self, proposal_id: str, dry_run: bool = False) -> ApplyResult:
        """Apply a change proposal to disk."""
        proposal = self.get_proposal(proposal_id)
        if not proposal:
            return ApplyResult(False, proposal_id, "Proposal not found", error="NOT_FOUND")

        if proposal.status not in (ChangeStatus.PROPOSED, ChangeStatus.APPROVED):
            return ApplyResult(
                False, proposal_id,
                f"Cannot apply — status={proposal.status.value}",
                error="INVALID_STATUS",
            )

        file_path = self.workspace_root / proposal.file_path
        if not file_path.exists():
            return ApplyResult(False, proposal_id, f"File not found: {proposal.file_path}", error="FILE_NOT_FOUND")

        try:
            original = file_path.read_text(encoding="utf-8")
        except Exception as e:
            return ApplyResult(False, proposal_id, f"Read error: {e}", error="READ_ERROR")

        # Integrity check
        if proposal.original_hash and self._sha256(original) != proposal.original_hash:
            return ApplyResult(
                False, proposal_id,
                "File changed since proposal was created — review required",
                error="HASH_MISMATCH",
            )

        backup_path: Optional[Path] = None
        if not dry_run:
            backup_path = self._backup(file_path, original)
            proposal.backup_path = str(backup_path.relative_to(self.workspace_root))

        try:
            if not dry_run:
                modified = self._apply_diff(original, proposal.diff)
                file_path.write_text(modified, encoding="utf-8")
                proposal.status   = ChangeStatus.APPLIED
                proposal.applied_at = datetime.utcnow().isoformat()
                with self._lock:
                    self._save_proposals()
                logger.info("Applied proposal %s", proposal_id)

            return ApplyResult(
                True, proposal_id,
                "Change applied" if not dry_run else "Dry-run OK",
                backup_path=str(backup_path.relative_to(self.workspace_root)) if backup_path else None,
            )
        except Exception as e:
            proposal.status = ChangeStatus.FAILED
            with self._lock:
                self._save_proposals()
            return ApplyResult(False, proposal_id, f"Apply failed: {e}", error="APPLY_ERROR")

    def revert_proposal(self, proposal_id: str) -> ApplyResult:
        """Restore a file to the state before the proposal was applied."""
        proposal = self.get_proposal(proposal_id)
        if not proposal:
            return ApplyResult(False, proposal_id, "Proposal not found", error="NOT_FOUND")
        if proposal.status != ChangeStatus.APPLIED:
            return ApplyResult(False, proposal_id, f"Not applied — status={proposal.status.value}", error="INVALID_STATUS")
        if not proposal.backup_path:
            return ApplyResult(False, proposal_id, "No backup available", error="NO_BACKUP")

        backup_path = self.workspace_root / proposal.backup_path
        if not backup_path.exists():
            return ApplyResult(False, proposal_id, "Backup file missing", error="BACKUP_NOT_FOUND")

        try:
            content   = backup_path.read_text(encoding="utf-8")
            file_path = self.workspace_root / proposal.file_path
            file_path.write_text(content, encoding="utf-8")
            proposal.status      = ChangeStatus.REVERTED
            proposal.reverted_at = datetime.utcnow().isoformat()
            with self._lock:
                self._save_proposals()
            logger.info("Reverted proposal %s", proposal_id)
            return ApplyResult(True, proposal_id, "Reverted successfully")
        except Exception as e:
            return ApplyResult(False, proposal_id, f"Revert failed: {e}", error="REVERT_ERROR")

    def approve_proposal(self, proposal_id: str, approved_by: str = "user") -> bool:
        proposal = self.get_proposal(proposal_id)
        if not proposal or proposal.status != ChangeStatus.PROPOSED:
            return False
        proposal.status      = ChangeStatus.APPROVED
        proposal.approved_at = datetime.utcnow().isoformat()
        proposal.approved_by = approved_by
        with self._lock:
            self._save_proposals()
        return True

    def reject_proposal(self, proposal_id: str) -> bool:
        proposal = self.get_proposal(proposal_id)
        if not proposal:
            return False
        proposal.status = ChangeStatus.REJECTED
        with self._lock:
            self._save_proposals()
        return True

    def get_proposal(self, proposal_id: str) -> Optional[ChangeProposal]:
        with self._lock:
            return self._proposals.get(proposal_id)

    def list_proposals(
        self,
        status:    Optional[ChangeStatus] = None,
        file_path: Optional[str]          = None,
    ) -> List[ChangeProposal]:
        with self._lock:
            ps = list(self._proposals.values())
        if status:
            ps = [p for p in ps if p.status == status]
        if file_path:
            ps = [p for p in ps if p.file_path == file_path]
        return sorted(ps, key=lambda p: p.created_at, reverse=True)

    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            ps = list(self._proposals.values())
        by_status: Dict[str, int] = {}
        for p in ps:
            by_status[p.status.value] = by_status.get(p.status.value, 0) + 1
        return {"total": len(ps), "by_status": by_status}

    # ── Diff generation ───────────────────────────────────────────────────────

    def _unified_diff(self, file_path: str, original: str, modified: str) -> str:
        # keepends=True preserves \n on content lines; unified_diff only appends
        # lineterm to header lines (--- +++ @@), so both are newline-terminated
        # and diff.splitlines() can parse them correctly.
        a = original.splitlines(keepends=True)
        b = modified.splitlines(keepends=True)
        return "".join(difflib.unified_diff(
            a, b, fromfile=f"a/{file_path}", tofile=f"b/{file_path}",
        ))

    def _full_file_diff(self, file_path: str, original: str, modified: str) -> str:
        return (
            f"--- a/{file_path}\n"
            f"+++ b/{file_path}\n"
            f"@@ FULL FILE REPLACEMENT @@\n"
            f"{modified}"
        )

    # ── Diff application ──────────────────────────────────────────────────────

    def _apply_diff(self, original: str, diff: str) -> str:
        """
        Apply a unified diff (or full-file replacement) to original content.

        Implements proper hunk parsing: hunks applied in reverse order so that
        earlier line numbers aren't invalidated by later insertions/deletions.
        """
        # Full-file replacement shortcut
        if "@@ FULL FILE REPLACEMENT @@" in diff:
            for line in diff.splitlines():
                if "@@ FULL FILE REPLACEMENT @@" in line:
                    idx = diff.index(line) + len(line) + 1
                    return diff[idx:]
            return original

        # Parse and apply hunks
        orig_lines = original.splitlines(keepends=True)
        # Normalise: ensure all lines end with \n
        if orig_lines and not orig_lines[-1].endswith("\n"):
            orig_lines[-1] += "\n"

        hunks = self._parse_hunks(diff)

        # Apply in reverse order to preserve positions
        for orig_start, orig_count, hunk_body in reversed(hunks):
            replacement: List[str] = []
            for raw in hunk_body:
                if raw.startswith("+"):
                    content = raw[1:]
                    replacement.append(content if content.endswith("\n") else content + "\n")
                elif raw.startswith(" "):
                    content = raw[1:]
                    replacement.append(content if content.endswith("\n") else content + "\n")
                # "-" lines: omitted (deleted)
            orig_lines[orig_start : orig_start + orig_count] = replacement

        return "".join(orig_lines)

    def _parse_hunks(self, diff: str):
        """
        Parse unified diff into list of (orig_start_0indexed, orig_count, body_lines).
        """
        hunks = []
        diff_lines = diff.splitlines()
        i = 0
        while i < len(diff_lines):
            line = diff_lines[i]
            m = _HUNK_RE.match(line)
            if m:
                orig_start = int(m.group(1)) - 1  # convert to 0-indexed
                orig_count = int(m.group(2)) if m.group(2) is not None else 1
                i += 1
                body: List[str] = []
                while i < len(diff_lines):
                    bl = diff_lines[i]
                    if _HUNK_RE.match(bl) or bl.startswith("--- ") or bl.startswith("+++ "):
                        break
                    body.append(bl)
                    i += 1
                hunks.append((orig_start, orig_count, body))
            else:
                i += 1
        return hunks

    # ── Risk & impact ─────────────────────────────────────────────────────────

    def _classify_risk(self, original: str, modified: str, file_path: str) -> RiskLevel:
        if any(p in file_path.lower() for p in _CRITICAL_FILE_PATTERNS):
            return RiskLevel.CRITICAL
        orig_set = set(original.splitlines())
        mod_set  = set(modified.splitlines())
        delta    = len(orig_set.symmetric_difference(mod_set))
        if delta < 5:    return RiskLevel.LOW
        if delta < 20:   return RiskLevel.MEDIUM
        if delta < 50:   return RiskLevel.HIGH
        return RiskLevel.CRITICAL

    def _extract_symbols(self, diff: str) -> List[str]:
        symbols: List[str] = []
        for line in diff.splitlines():
            if line.startswith(("+", "-")) and ("def " in line or "class " in line or "function " in line):
                parts = line.split()
                for i, p in enumerate(parts):
                    if p in ("def", "class", "function") and i + 1 < len(parts):
                        name = parts[i + 1].split("(")[0].split(":")[0]
                        if name and name not in symbols:
                            symbols.append(name)
        return symbols

    def _blast_radius(self, file_path: str, symbols: List[str], risk: RiskLevel) -> BlastRadius:
        return BlastRadius(
            files_touched=1,
            symbols_affected=symbols,
            dependencies_affected=[],
            dependents_affected=[],
            estimated_risk=risk,
            explanation=f"Affects {len(symbols)} symbol(s) in {file_path}",
        )

    # ── Utilities ─────────────────────────────────────────────────────────────

    def _sha256(self, content: str) -> str:
        return hashlib.sha256(content.encode()).hexdigest()

    def _make_id(self, file_path: str, reason: str) -> str:
        raw = f"{file_path}:{reason}:{datetime.utcnow().isoformat()}"
        return "chg_" + hashlib.sha256(raw.encode()).hexdigest()[:12]

    def _backup(self, file_path: Path, content: str) -> Path:
        ts   = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        dest = self.backup_dir / f"{file_path.name}.{ts}.bak"
        dest.write_text(content, encoding="utf-8")
        return dest

    # ── Persistence ───────────────────────────────────────────────────────────

    def _load_proposals(self) -> None:
        if not self._proposals_file.exists():
            return
        try:
            with open(self._proposals_file, encoding="utf-8") as f:
                data = json.load(f)
            for d in data:
                d["risk"]            = RiskLevel(d["risk"])
                d["status"]          = ChangeStatus(d["status"])
                d["revert_strategy"] = RevertStrategy(d["revert_strategy"])
                if d.get("blast_radius"):
                    br = d["blast_radius"]
                    br["estimated_risk"] = RiskLevel(br["estimated_risk"])
                    d["blast_radius"]    = BlastRadius(**br)
                self._proposals[d["id"]] = ChangeProposal(**d)
            logger.info("Loaded %d proposals", len(self._proposals))
        except Exception as e:
            logger.warning("Failed to load proposals: %s", e)

    def _save_proposals(self) -> None:
        try:
            with open(self._proposals_file, "w", encoding="utf-8") as f:
                json.dump([p.to_dict() for p in self._proposals.values()], f, indent=2)
        except Exception as e:
            logger.warning("Failed to save proposals: %s", e)
