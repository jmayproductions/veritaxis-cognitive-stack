"""
znie_pipeline_stage.py — ZNIE as a Veritaxis Pipeline Evidence Stage
=====================================================================

Bridges the ZNIE intelligence subsystem into the Veritaxis 8-stage pipeline
as a drop-in ``PipelineStage`` that:

  1. Runs a configurable subset of ZNIE subsystems against the query
  2. Extracts key signals (narrative_integrity, delegitimization_risk,
     dominant_failure_modes, confidence)
  3. Appends structured ZNIE evidence to ``ctx.evidence``
  4. Adds an audit entry; never halts (enrichment-only, not a gate)

Usage — standalone (general pipeline):
    import sys; sys.path.insert(0, ".")
    from pipeline import Pipeline, PipelineContext
    from layer_2_intelligence.znie.znie_pipeline_stage import ZNIEEvidenceStage

    pipeline = Pipeline(extra_stages=[ZNIEEvidenceStage()])
    result = pipeline.run("Analyze the narrative around Hamas's October 7 attack")

Usage — coding pipeline (injects geopolitical context for requests that
         touch politically sensitive domains):
    from coding_fusion import UltraCoderPipeline, CodeRequest
    from layer_2_intelligence.znie.znie_pipeline_stage import ZNIEEvidenceStage

    pipe = UltraCoderPipeline(extra_stages=[ZNIEEvidenceStage(before="code_scope")])
    result = pipe.run_coding_task(CodeRequest(...))

Default subsystem selection (fast, high-signal):
    ["hasbara", "icc_war_crimes", "mossad_mindset", "cia_mindset"]

Full run → pass systems=None to ZNIEEvidenceStage (uses all available).
"""

from __future__ import annotations

import logging
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Path bootstrap (mirrors poc_pipeline.py pattern)
# ---------------------------------------------------------------------------

_HERE        = Path(os.path.abspath(__file__)).parent.parent.parent      # thinking_types/
_MODULE_BENCH = _HERE.parent.parent                                        # module_bench/

for _p in [str(_HERE), str(_MODULE_BENCH)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ---------------------------------------------------------------------------
# Pipeline base class (from thinking_types root)
# ---------------------------------------------------------------------------

from pipeline import PipelineContext, PipelineStage  # noqa: E402

# ---------------------------------------------------------------------------
# ZNIE minimal signal keys extracted from ZNIEOutput / orchestrator result
# ---------------------------------------------------------------------------

_SIGNAL_KEYS = (
    "narrative_integrity_score",
    "delegitimization_risk",
    "industrial_war_complex_score",
    "antisemitism_flag",
    "bad_actor_probability",
    "dominant_failure_modes",
    "recommended_actions",
)

_DEFAULT_SYSTEMS = [
    "hasbara",
    "icc_war_crimes",
    "mossad_mindset",
    "cia_mindset",
]


# ---------------------------------------------------------------------------
# Stage implementation
# ---------------------------------------------------------------------------


class ZNIEEvidenceStage(PipelineStage):
    """
    Veritaxis PipelineStage that runs ZNIE geopolitical intelligence analysis
    and appends the result to ``ctx.evidence``.

    Parameters
    ----------
    systems : list[str] | None
        ZNIE subsystem names to run.  Defaults to ``_DEFAULT_SYSTEMS``.
        Pass ``None`` to run all available subsystems.
    timeout : int
        Per-subsystem timeout in seconds (default 15).
    min_query_words : int
        Skip if the query is shorter than this (avoids running ZNIE on
        trivial/one-word inputs).  Default 4.
    """

    name = "znie_evidence"

    def __init__(
        self,
        systems: Optional[List[str]] = _DEFAULT_SYSTEMS,
        timeout: int = 15,
        min_query_words: int = 4,
    ):
        self._systems      = systems     # None = all available
        self._timeout      = timeout
        self._min_words    = min_query_words
        self._orchestrator = None        # lazy-loaded on first use

    # ---- Lazy loader --------------------------------------------------------

    def _get_orchestrator(self):
        if self._orchestrator is None:
            from layer_2_intelligence.znie.znie_master_consolidation import (
                ZNIEMasterOrchestrator,
            )
            self._orchestrator = ZNIEMasterOrchestrator()
            logger.info(
                "[ZNIEEvidenceStage] Orchestrator loaded: %d subsystems available",
                len(self._orchestrator.available_systems),
            )
        return self._orchestrator

    # ---- Main stage logic ---------------------------------------------------

    def process(self, ctx: PipelineContext) -> None:
        query = ctx.sanitized_query or ctx.query

        # Skip trivially short queries
        if len(query.split()) < self._min_words:
            ctx.add_audit("znie_evidence", {"skipped": True, "reason": "query too short"})
            logger.debug("[ZNIEEvidenceStage] skipped (query < %d words)", self._min_words)
            return

        t0 = time.perf_counter()
        try:
            orch   = self._get_orchestrator()
            result = orch.analyze(
                text    = query,
                systems = self._systems,   # None = all available
                timeout = self._timeout,
            )
            elapsed_ms = (time.perf_counter() - t0) * 1000

            # Extract signals from ZNIEResult.data
            raw = result.data or {}
            # orchestrator wraps subsystem outputs under result.data["results"]
            subsystems_out = raw.get("results", raw)

            # Build a compact signal summary
            signals: Dict[str, Any] = {
                "znie_confidence":     result.confidence,
                "systems_run":         list(subsystems_out.keys()),
                "subsystem_results":   subsystems_out,
                "load_warnings":       orch.unavailable_systems,
            }

            # Append to ctx.evidence for downstream stages to consume
            ctx.evidence.append({
                "source":     "ZNIE",
                "source_type": "geopolitical_intelligence",
                "confidence": result.confidence,
                "signals":    signals,
                "duration_ms": elapsed_ms,
            })

            ctx.add_audit("znie_evidence", {
                "systems_run":   signals["systems_run"],
                "confidence":    result.confidence,
                "duration_ms":   elapsed_ms,
                "load_warnings": orch.unavailable_systems,
            })

            logger.info(
                "[ZNIEEvidenceStage] %d subsystems ran, confidence=%.0f%% (%.0f ms)",
                len(signals["systems_run"]),
                result.confidence * 100,
                elapsed_ms,
            )

        except Exception as exc:
            elapsed_ms = (time.perf_counter() - t0) * 1000
            logger.warning(
                "[ZNIEEvidenceStage] analysis failed (%.0f ms): %s",
                elapsed_ms, exc,
            )
            # Non-fatal: log and continue (enrichment stage, not a gate)
            ctx.add_audit("znie_evidence", {
                "error":       str(exc),
                "duration_ms": elapsed_ms,
            })
            ctx.evidence.append({
                "source":      "ZNIE",
                "source_type": "geopolitical_intelligence",
                "error":       str(exc),
                "confidence":  0.0,
            })
