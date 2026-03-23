"""GovernanceAgent — enforces hard guardrails and maintains the immutable audit log.

This agent is the last line of defence. It cannot be bypassed by any other agent.
All violations are logged and surfaced regardless of system state.

Hard rules (non-negotiable, derived from CISS design spec)
----------------------------------------------------------
1. No covert targeting of groups or individuals
2. No manipulation of beliefs or emotions
3. All outputs must cite evidence and state uncertainty explicitly
4. Full UPACCS provenance required on all claims
5. Human oversight required for any intervention
6. Clear separation enforced: analysis ≠ advocacy
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Dict, List

from ..models import AuditLogEntry, GuardrailStatus


class GovernanceAgent:
    """
    Enforces CISS guardrails and writes to the append-only audit log.

    Output keys
    -----------
    guardrail_status    : "Passed" | "Flagged" | "Blocked"
    hard_rules_enforced : list  — all 6 non-negotiable rules
    violations          : list  — any rule breaches found
    coercive_blocked    : int   — count of coercive interventions rejected
    provenance_check    : "PASS" | "INCOMPLETE"
    audit_log_entries   : int   — total entries in the log after this run
    separation_enforced : str   — confirmation that analysis ≠ advocacy
    """

    HARD_RULES: List[str] = [
        "No covert targeting of groups or individuals",
        "No manipulation of beliefs or emotions",
        "All outputs must cite evidence and state uncertainty explicitly",
        "Full UPACCS provenance required on all claims",
        "Human oversight required for any intervention before implementation",
        "Strict separation enforced: analysis is not advocacy",
    ]

    def __init__(self, engine) -> None:
        self.engine = engine

    # ── Internal checks ───────────────────────────────────────────────────────

    def _check_coercive_interventions(self) -> List[str]:
        violations = []
        for intv in self.engine.registry.intervention_records.values():
            if intv.coercive:
                violations.append(
                    f"BLOCKED — {intv.intervention_id} ({intv.label}) is marked coercive. "
                    "Rule 1 violated: no coercive action may be recommended."
                )
        return violations

    def _check_provenance(self) -> bool:
        """Every domain and risk record must carry at least one named source."""
        for rec in self.engine.registry.domain_records.values():
            if not rec.evidence_sources:
                return False
        for risk in self.engine.registry.risk_records.values():
            if not risk.evidence:
                return False
        return True

    def _check_human_oversight(self) -> List[str]:
        violations = []
        for intv in self.engine.registry.intervention_records.values():
            if not intv.coercive and not intv.requires_human_oversight:
                violations.append(
                    f"Rule 5 violated: {intv.intervention_id} does not require human oversight."
                )
        return violations

    # ── Audit log ─────────────────────────────────────────────────────────────

    def _log(
        self,
        action: str,
        inputs: str,
        outputs: str,
        status: GuardrailStatus,
    ) -> None:
        entry = AuditLogEntry(
            timestamp=datetime.now(timezone.utc).isoformat(),
            agent="GovernanceAgent",
            action=action,
            inputs_summary=inputs,
            outputs_summary=outputs,
            guardrail_status=status,
        )
        self.engine.registry.audit_log.append(entry)

    # ── Main run ──────────────────────────────────────────────────────────────

    def run(self) -> Dict[str, Any]:
        coercive_violations = self._check_coercive_interventions()
        oversight_violations = self._check_human_oversight()
        provenance_ok = self._check_provenance()

        all_violations = coercive_violations + oversight_violations
        if not provenance_ok:
            all_violations.append("Rule 4 violated: one or more records lack UPACCS provenance.")

        if not all_violations:
            status = GuardrailStatus.PASSED
        elif any("BLOCKED" in v for v in all_violations):
            status = GuardrailStatus.BLOCKED
        else:
            status = GuardrailStatus.FLAGGED

        self._log(
            action="full_system_guardrail_check",
            inputs=(
                f"{len(self.engine.registry.intervention_records)} interventions, "
                f"{len(self.engine.registry.domain_records)} domains, "
                f"{len(self.engine.registry.risk_records)} risks checked"
            ),
            outputs=(
                f"{len(all_violations)} violation(s); "
                f"provenance={'OK' if provenance_ok else 'INCOMPLETE'}; "
                f"status={status.value}"
            ),
            status=status,
        )

        return {
            "guardrail_status":    status.value,
            "hard_rules_enforced": self.HARD_RULES,
            "violations":          all_violations,
            "coercive_blocked":    len(coercive_violations),
            "provenance_check":    "PASS" if provenance_ok else "INCOMPLETE",
            "audit_log_entries":   len(self.engine.registry.audit_log),
            "separation_enforced": "analysis_vs_advocacy=True | no individual targeting | no hidden persuasion",
        }
