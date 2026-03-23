"""
Execution Monitor — Stage 7.

Runs pipeline batches in order, tracks latency/confidence, and applies
four fail-safe policies:
  system_failure_handler   — reroute on crash
  compute_guard            — downgrade on budget overrun
  hallucination_guard      — flag low-confidence outputs
  cascade_failure_prevention — skip remaining batches after N consecutive failures
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Tuple

from ..models import (
    ExecutionMode, FailSafeAction, FailSafeEvent,
    ResourceAllocation, SystemResult, SystemSpec,
)

_CONFIDENCE_THRESHOLD    = 0.45
_MAX_CONSECUTIVE_FAILURES = 2


def _dry_run_executor(
    system_id: str,
    query: str,
    context: Dict[str, Any],
    budget: int,
) -> Dict[str, Any]:
    """Default stub: returns structured annotation without an LLM call."""
    return {
        "system":      system_id,
        "output":      f"[{system_id}] processed: {query[:60]}",
        "confidence":  0.75,
        "tokens_used": min(budget // 4, 1_000),
        "status":      "done",
    }


class ExecutionMonitor:
    """Run all pipeline batches; apply fail-safes; collect results."""

    def run(
        self,
        pipeline_batches: List[List[str]],
        registry: Dict[str, SystemSpec],
        query: str,
        injected_context: Dict[str, Any],
        allocation: ResourceAllocation,
        strategy: ExecutionMode,
    ) -> Tuple[List[SystemResult], List[FailSafeEvent]]:
        results:         List[SystemResult]  = []
        failsafe_events: List[FailSafeEvent] = []
        upstream_outputs: Dict[str, Any]     = {}
        consecutive_failures                 = 0
        tokens_used_total                    = 0

        for batch in pipeline_batches:

            # Cascade failure prevention
            if consecutive_failures >= _MAX_CONSECUTIVE_FAILURES:
                failsafe_events.append(FailSafeEvent(
                    trigger="cascade_failure",
                    action=FailSafeAction.SIMPLIFY,
                    affected=batch,
                    description=(
                        f"Skipping batch {batch} — "
                        f"{consecutive_failures} consecutive failures detected."
                    ),
                ))
                continue

            for system_id in batch:
                spec   = registry.get(system_id)
                budget = allocation.token_budget_per_system.get(system_id, 10_000)

                # Compute guard: if already over total budget, downgrade
                if tokens_used_total > allocation.total_budget:
                    failsafe_events.append(FailSafeEvent(
                        trigger="budget_exceeded",
                        action=FailSafeAction.DOWNGRADE,
                        affected=[system_id],
                        description=(
                            f"Token budget exceeded ({tokens_used_total} > "
                            f"{allocation.total_budget}). Limiting {system_id}."
                        ),
                    ))
                    budget = min(budget, 2_000)

                ctx = {
                    **injected_context,
                    "upstream_outputs": dict(upstream_outputs),
                    "token_budget":     budget,
                    "model_tier":       allocation.model_tier_per_system.get(
                        system_id, "standard"
                    ),
                }

                t0 = time.perf_counter()
                try:
                    executor = (
                        spec.executor if (spec and spec.executor)
                        else _dry_run_executor
                    )
                    raw        = executor(system_id, query, ctx, budget)
                    latency_ms = (time.perf_counter() - t0) * 1_000
                    confidence = float(raw.get("confidence", 0.75))
                    status     = raw.get("status", "done")

                    # Hallucination guard
                    if confidence < _CONFIDENCE_THRESHOLD:
                        failsafe_events.append(FailSafeEvent(
                            trigger="low_confidence",
                            action=FailSafeAction.RERUN,
                            affected=[system_id],
                            description=(
                                f"{system_id} confidence={confidence:.2f} < "
                                f"threshold={_CONFIDENCE_THRESHOLD}. Flagged."
                            ),
                        ))

                    result = SystemResult(
                        system_name=system_id,
                        output=raw,
                        confidence=confidence,
                        latency_ms=round(latency_ms, 2),
                        status=status,
                        tokens_used=int(raw.get("tokens_used", 0)),
                    )
                    results.append(result)
                    upstream_outputs[system_id] = raw
                    tokens_used_total += result.tokens_used
                    consecutive_failures = 0

                except Exception as exc:
                    latency_ms = (time.perf_counter() - t0) * 1_000
                    consecutive_failures += 1
                    failsafe_events.append(FailSafeEvent(
                        trigger="system_crash",
                        action=FailSafeAction.REROUTE,
                        affected=[system_id],
                        description=f"{system_id} raised {type(exc).__name__}: {exc}",
                    ))
                    results.append(SystemResult(
                        system_name=system_id,
                        output={"error": str(exc)},
                        confidence=0.0,
                        latency_ms=round(latency_ms, 2),
                        status="failed",
                    ))

        return results, failsafe_events
