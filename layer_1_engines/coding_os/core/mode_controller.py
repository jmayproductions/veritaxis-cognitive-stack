"""
CodingOS Mode Controller — HARD LAW ENFORCEMENT.

Modes are not suggestions. They are hard constraints.
Adapted from CodeSkull/Parmenion for the Veritaxis stack.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional

from ..models import (
    Mode, ModeConfig, ModeContext, ModeViolation,
    OperationType, ValidationResult, ViolationType,
)

logger = logging.getLogger(__name__)

# Per-mode operation allowlists
_MODE_CONFIGS: Dict[Mode, ModeConfig] = {
    Mode.ASK: ModeConfig(
        mode=Mode.ASK,
        allowed_operations={
            OperationType.READ_FILE,
            OperationType.EXPLANATION,
            OperationType.NAVIGATION,
        },
        description="Read-only exploration and explanation",
    ),
    Mode.EDIT: ModeConfig(
        mode=Mode.EDIT,
        allowed_operations={
            OperationType.READ_FILE,
            OperationType.GENERATE_DIFF,
            OperationType.APPLY_DIFF,
            OperationType.EXPLANATION,
        },
        requires_scope=True,
        requires_approval=True,
        description="Scoped write operations (diffs only)",
    ),
    Mode.AUDIT: ModeConfig(
        mode=Mode.AUDIT,
        allowed_operations={
            OperationType.READ_FILE,
            OperationType.CREATE_ISSUE,
            OperationType.EXPLANATION,
        },
        description="Issue identification (no modifications)",
    ),
    Mode.AGENT: ModeConfig(
        mode=Mode.AGENT,
        allowed_operations={
            OperationType.READ_FILE,
            OperationType.GENERATE_DIFF,
            OperationType.APPLY_DIFF,
            OperationType.EXECUTE_COMMAND,
            OperationType.START_SWARM,
            OperationType.AGENT_MESSAGE,
        },
        requires_scope=True,
        requires_approval=True,
        requires_task_graph=True,
        description="Multi-agent coordination with task graph",
    ),
}


class ModeController:
    """
    Hard mode enforcement with violation tracking.

    Violations are BLOCKED, not warned. This is not a suggestion system.
    State is persisted to `<state_dir>/mode_state.json` when a state_dir is given.
    """

    def __init__(self, state_dir: Optional[str] = None) -> None:
        self._lock            = Lock()
        self._current_context: Optional[ModeContext] = None
        self._violations:      List[ModeViolation]   = []

        # Optional persistence paths
        self._state_path:      Optional[Path] = None
        self._violations_path: Optional[Path] = None
        if state_dir:
            d = Path(state_dir)
            d.mkdir(parents=True, exist_ok=True)
            self._state_path      = d / "mode_state.json"
            self._violations_path = d / "mode_violations.json"
            self._load_state()

        # Default to safest mode
        if not self._current_context:
            self.set_mode(Mode.ASK)

        logger.info("ModeController initialized — mode=%s", self._current_context.mode.value)

    # ── Public API ────────────────────────────────────────────────────────────

    def set_mode(
        self,
        mode:           Mode,
        scope:          Optional[List[str]] = None,
        task_graph_id:  Optional[str]       = None,
        initiated_by:   str                 = "user",
    ) -> Dict[str, Any]:
        config = _MODE_CONFIGS[mode]

        if config.requires_scope and not scope:
            return {"success": False, "error": f"{mode.value} mode requires scope"}
        if config.requires_task_graph and not task_graph_id:
            return {"success": False, "error": f"{mode.value} mode requires task_graph_id"}

        with self._lock:
            self._current_context = ModeContext(
                mode=mode,
                scope=scope,
                task_graph_id=task_graph_id,
                initiated_by=initiated_by,
            )
            self._save_state()

        logger.info("Mode → %s", mode.value)
        return {
            "success": True,
            "mode":    mode.value,
            "config":  config.to_dict(),
            "context": self._current_context.to_dict(),
        }

    def validate_operation(
        self,
        operation: OperationType,
        target:    str = "",
        metadata:  Optional[Dict[str, Any]] = None,
    ) -> ValidationResult:
        """Gatekeeper — ALL operations must pass through here."""
        with self._lock:
            if not self._current_context:
                return ValidationResult(allowed=False, reason="No mode context (internal error)")

            mode   = self._current_context.mode
            config = _MODE_CONFIGS[mode]

            if operation not in config.allowed_operations:
                v = self._record_violation(
                    violation_type=self._violation_type(mode, operation),
                    operation=operation,
                    target=target,
                    reason=f"{operation.value} not allowed in {mode.value} mode",
                )
                return ValidationResult(
                    allowed=False,
                    reason=f"Mode violation: {operation.value} not allowed in {mode.value} mode",
                    violation=v,
                )

            # EDIT scope check
            if mode == Mode.EDIT and config.requires_scope:
                if operation in (OperationType.WRITE_FILE, OperationType.APPLY_DIFF):
                    if not self._in_scope(target):
                        v = self._record_violation(
                            violation_type=ViolationType.OUT_OF_SCOPE,
                            operation=operation,
                            target=target,
                            reason=f"{target} not in approved scope",
                        )
                        return ValidationResult(
                            allowed=False,
                            reason=f"Scope violation: {target} not in approved scope",
                            violation=v,
                        )

            # AGENT task-graph check
            if mode == Mode.AGENT and not self._current_context.task_graph_id:
                v = self._record_violation(
                    violation_type=ViolationType.NO_TASK_GRAPH,
                    operation=operation,
                    target=target,
                    reason="AGENT mode requires active task graph",
                )
                return ValidationResult(
                    allowed=False,
                    reason="Agent mode violation: no active task graph",
                    violation=v,
                )

            return ValidationResult(
                allowed=True,
                reason=f"{operation.value} allowed in {mode.value} mode",
            )

    def get_current_mode(self) -> Dict[str, Any]:
        if not self._current_context:
            return {"mode": None, "error": "No mode context"}
        return {
            "context": self._current_context.to_dict(),
            "config":  _MODE_CONFIGS[self._current_context.mode].to_dict(),
        }

    def get_violations(
        self,
        mode:           Optional[Mode]          = None,
        violation_type: Optional[ViolationType] = None,
        limit:          int                     = 100,
    ) -> List[Dict[str, Any]]:
        filtered = list(self._violations)
        if mode:
            filtered = [v for v in filtered if v.attempted_mode == mode]
        if violation_type:
            filtered = [v for v in filtered if v.violation_type == violation_type]
        return [v.to_dict() for v in reversed(filtered[-limit:])]

    def get_stats(self) -> Dict[str, Any]:
        counts: Dict[str, int] = {}
        for v in self._violations:
            counts[v.violation_type.value] = counts.get(v.violation_type.value, 0) + 1
        return {
            "current_mode":     self._current_context.mode.value if self._current_context else None,
            "total_violations": len(self._violations),
            "by_type":          counts,
            "scope_items":      len(self._current_context.scope or []) if self._current_context else 0,
        }

    def clear_violations(self) -> int:
        count = len(self._violations)
        self._violations = []
        self._save_violations()
        return count

    # ── Private helpers ───────────────────────────────────────────────────────

    def _in_scope(self, target: str) -> bool:
        if not self._current_context or not self._current_context.scope:
            return False
        t = Path(target).as_posix()
        for item in self._current_context.scope:
            s = Path(item).as_posix()
            if t == s or t.startswith(s + "/"):
                return True
        return False

    def _violation_type(self, mode: Mode, op: OperationType) -> ViolationType:
        if mode == Mode.ASK:
            if op in (OperationType.WRITE_FILE, OperationType.APPLY_DIFF):
                return ViolationType.WRITE_IN_ASK
            if op == OperationType.EXECUTE_COMMAND:
                return ViolationType.EXECUTE_IN_ASK
        if mode == Mode.AUDIT:
            if op in (OperationType.WRITE_FILE, OperationType.APPLY_DIFF):
                return ViolationType.MODIFY_IN_AUDIT
        return ViolationType.OUT_OF_SCOPE

    def _record_violation(
        self,
        violation_type: ViolationType,
        operation:      OperationType,
        target:         str,
        reason:         str,
    ) -> ModeViolation:
        v = ModeViolation(
            id=f"v{len(self._violations):04d}",
            timestamp=datetime.now().isoformat(),
            violation_type=violation_type,
            attempted_mode=self._current_context.mode,
            attempted_operation=operation,
            target=target,
            reason=reason,
        )
        self._violations.append(v)
        self._save_violations()
        logger.warning("VIOLATION %s: %s", violation_type.value, reason)
        return v

    def _load_state(self) -> None:
        if self._state_path and self._state_path.exists():
            try:
                with open(self._state_path, encoding="utf-8") as f:
                    d = json.load(f)
                self._current_context = ModeContext(
                    mode=Mode(d["mode"]),
                    scope=d.get("scope"),
                    task_graph_id=d.get("task_graph_id"),
                    initiated_by=d.get("initiated_by", "user"),
                    initiated_at=d.get("initiated_at", datetime.now().isoformat()),
                )
            except Exception as e:
                logger.warning("Failed to load mode state: %s", e)

        if self._violations_path and self._violations_path.exists():
            try:
                with open(self._violations_path, encoding="utf-8") as f:
                    data = json.load(f)
                self._violations = [
                    ModeViolation(
                        id=v["id"],
                        timestamp=v["timestamp"],
                        violation_type=ViolationType(v["violation_type"]),
                        attempted_mode=Mode(v["attempted_mode"]),
                        attempted_operation=OperationType(v["attempted_operation"]),
                        target=v["target"],
                        reason=v["reason"],
                        blocked=v.get("blocked", True),
                    )
                    for v in data
                ]
            except Exception as e:
                logger.warning("Failed to load violations: %s", e)

    def _save_state(self) -> None:
        if self._state_path and self._current_context:
            self._state_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._state_path, "w", encoding="utf-8") as f:
                json.dump(self._current_context.to_dict(), f, indent=2)

    def _save_violations(self) -> None:
        if self._violations_path:
            self._violations_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._violations_path, "w", encoding="utf-8") as f:
                json.dump([v.to_dict() for v in self._violations], f, indent=2)
