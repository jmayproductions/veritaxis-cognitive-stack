"""
coding_fusion.py — Ultra Coder: Veritaxis Cognitive Stack + Coding Agents
=========================================================================

Fuses the 8-stage Veritaxis pipeline with the 6-agent coding governance
pipeline to produce a governed, multi-paradigm code generation system.

Core stages (8):
  L0  RealityAnchorStage         [existing]  Validates non-empty request
  L1  PowerControlStage          [existing]  Blocks unsafe requests
  L2  IdentityStage              [existing]  Session identity
  L3  SecurityStage              [existing]  Input sanitisation + injection detection
  L4  CodeScopeStage             [CODING]    CodeScope gatekeeper: scope/intent lock
  L5  CodeThinkingStage          [CODING]    Multi-paradigm reasoning on the problem
  L6  CodePlannerStage           [CODING]    CodePlanner: generates execution plan
  L7  CodeAuthorValidationStage  [CODING]    Author -> Review -> Test -> Integrate

Optional ZNIE Intelligence stage (inject before CodeScope for geopolitical enrichment):
  from coding_fusion import UltraCoderPipeline, CodeRequest
  from layer_2_intelligence.znie.znie_pipeline_stage import ZNIEEvidenceStage

  pipe = UltraCoderPipeline(extra_stages=[ZNIEEvidenceStage()])

Usage (plain):
    from coding_fusion import UltraCoderPipeline, CodeRequest

    pipe = UltraCoderPipeline()
    result = pipe.run_coding_task(CodeRequest(
        user_request="Add rate limiting to the /api/chat endpoint",
        repo_context={"language": "python", "version": "1.0.0"},
    ))
    print(result.audit_summary())
"""

from __future__ import annotations

import importlib.util
import logging
import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
# thinking_types/ must be on sys.path for flat imports (pipeline, layer_3_agents)
# module_bench/ must be on sys.path so layer_0_thinking uses its relative
# imports correctly (from ..core.base → thinking_module.thinking_types.core.base)
# See poc_pipeline.py for the authoritative pattern.

_HERE        = Path(os.path.abspath(__file__)).parent          # thinking_types/
_THINKING_MODULE = _HERE.parent                                 # thinking_module/
_MODULE_BENCH    = _THINKING_MODULE.parent                      # module_bench/

for _p in [str(_HERE), str(_MODULE_BENCH)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ---------------------------------------------------------------------------
# Resolve coding_agents path
# ---------------------------------------------------------------------------

_CODING_AGENTS_PATH = Path(r"S:\MaySkull\coding_agents")

# ---------------------------------------------------------------------------
# Local pipeline imports (thinking_types/ on sys.path -> flat imports)
# ---------------------------------------------------------------------------

from pipeline import (  # noqa: E402
    PipelineContext,
    PipelineStage,
    StageResult,
    RealityAnchorStage,
    PowerControlStage,
    IdentityStage,
    SecurityStage,
)
from layer_3_agents.event_bus import get_bus  # noqa: E402

# ---------------------------------------------------------------------------
# Thinking module imports
# Use fully-qualified paths (thinking_module.thinking_types.*) so that
# the relative import 'from ..core.base import ...' resolves correctly.
# ---------------------------------------------------------------------------

from thinking_module.thinking_types.layer_0_thinking.advanced_thinking import (  # noqa: E402
    CriticalThinkingModule,
)
from thinking_module.thinking_types.layer_0_thinking.bayesian_thinking import (  # noqa: E402
    BayesianThinkingModule,
)
from thinking_module.thinking_types.layer_0_thinking.forensic_thinking import (  # noqa: E402
    AdversarialThinkingModule,
)

# ---------------------------------------------------------------------------
# Lazy coding agent loader
# ---------------------------------------------------------------------------

def _load_coding_agents() -> Dict[str, Any]:
    """
    Load all 6 coding agent classes from S:\\MaySkull\\coding_agents.
    Raises ImportError with a clear message if the path is missing.
    """
    base = _CODING_AGENTS_PATH
    if not base.is_dir():
        raise ImportError(
            f"coding_fusion: coding_agents directory not found at {base}. "
            "Please ensure s:\\MaySkull\\coding_agents exists."
        )

    def _load_module(name: str, rel: str):
        path = base / rel
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod

    scope_mod       = _load_module("codescope",      "codescope.py")
    planner_mod     = _load_module("codeplanner",    "codeplanner.py")
    author_mod      = _load_module("codeauthor",     "codeauthor.py")
    reviewer_mod    = _load_module("codereviewer",   "codereviewer.py")
    tester_mod      = _load_module("codetester",     "codetester.py")
    integrator_mod  = _load_module("codeintegrator", "codeintegrator.py")

    return {
        "CodeScope":      scope_mod.CodeScope,
        "CodePlanner":    planner_mod.CodePlanner,
        "CodeAuthor":     author_mod.CodeAuthor,
        "CodeReviewer":   reviewer_mod.CodeReviewer,
        "CodeTester":     tester_mod.CodeTester,
        "CodeIntegrator": integrator_mod.CodeIntegrator,
    }


# ---------------------------------------------------------------------------
# Data contracts
# ---------------------------------------------------------------------------

@dataclass
class CodeRequest:
    """Input to UltraCoderPipeline.run_coding_task()."""
    user_request: str
    repo_context: Dict[str, Any] = field(default_factory=dict)
    existing_code: str = ""
    session_id: Optional[str] = None


@dataclass
class UltraCoderResult:
    """Full result from the ultra-coder pipeline."""
    integration_status: str          # "merged" | "blocked" | "failed"
    blocking_reason: Optional[str]
    commit_message: Optional[str]

    scope: Optional[Dict[str, Any]]
    thinking_insights: List[str]
    plan: Optional[Dict[str, Any]]
    authored_code: Optional[Dict[str, Any]]
    review: Optional[Dict[str, Any]]
    tests: Optional[Dict[str, Any]]
    integration: Optional[Dict[str, Any]]

    session_id: str
    total_duration_ms: float
    stage_durations: Dict[str, float]
    audit_trail: List[Dict[str, Any]]
    confidence: float
    response: Optional[str] = None   # ctx.response from the final stage

    def passed(self) -> bool:
        return self.integration_status == "merged"

    def audit_summary(self) -> str:
        lines = [
            "=== UltraCoder Audit ===",
            f"Status          : {self.integration_status.upper()}",
            f"Confidence      : {self.confidence:.0%}",
            f"Total time      : {self.total_duration_ms:.0f} ms",
            f"Session         : {self.session_id}",
        ]
        if self.blocking_reason:
            lines.append(f"Blocked because : {self.blocking_reason}")
        if self.commit_message:
            lines.append(f"Commit message  : {self.commit_message}")
        lines.append("")
        for stage, dur in self.stage_durations.items():
            lines.append(f"  {stage:<38} {dur:>8.1f} ms")
        if self.thinking_insights:
            lines.append("\nCognitive insights:")
            for ins in self.thinking_insights[:5]:
                lines.append(f"  - {ins}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Coding-specific pipeline stages
# ---------------------------------------------------------------------------

class CodeScopeStage(PipelineStage):
    """
    L4 -- CodeScope gatekeeper.

    Calls CodeScope.analyze() to:
      - Detect frozen path violations  -> halt REFUSE
      - Detect vague/ambiguous asks    -> halt CLARIFY
      - Lock scope boundary and risk level

    Stores result in ctx.metadata["scope"].
    """
    name = "code_scope"

    def __init__(self, agents: Dict[str, Any]):
        self._scope = agents["CodeScope"]()

    def process(self, ctx: PipelineContext) -> None:
        req = ctx.metadata.get("code_request", {})
        payload = {
            "user_request": req.get("user_request", ctx.query),
            "repo_context":  req.get("repo_context", {}),
            "existing_code": req.get("existing_code", ""),
        }

        t0 = time.perf_counter()
        result = self._scope.analyze(payload)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        ctx.metadata["scope"] = result
        ctx.metadata.setdefault("stage_durations", {})["code_scope"] = elapsed_ms

        # CodeScope returns "status" (lowercase); normalise to uppercase "decision"
        raw = result.get("status") or result.get("decision") or "refuse"
        decision = raw.upper()

        ctx.add_audit("code_scope", {
            "decision":    decision,
            "risk_level":  result.get("risk_level", "unknown"),
            "duration_ms": elapsed_ms,
        })

        if decision == "REFUSE":
            reason = result.get("reason") or result.get("rationale", "no reason given")
            ctx.halt(f"CodeScope REFUSED: {reason}")
        elif decision == "CLARIFY":
            questions = result.get("questions", [])
            detail = ("; ".join(questions) if questions
                      else result.get("reason") or result.get("rationale", ""))
            ctx.halt("CodeScope needs CLARIFICATION: " + detail)
        # PROCEED falls through

        logger.info(
            "[CodeScopeStage] decision=%s risk=%s (%.1f ms)",
            decision, result.get("risk_level"), elapsed_ms,
        )


class CodeThinkingStage(PipelineStage):
    """
    L5 -- Multi-paradigm cognitive analysis.

    Runs three thinking paradigms on the code request:
      - CriticalThinking    : evidence-based, detects biases
      - BayesianThinking    : probabilistic confidence on approaches
      - AdversarialThinking : red-team "what can go wrong?"

    Insights flow into CodePlannerStage as richer context.
    """
    name = "code_thinking"

    def __init__(self):
        self._critical    = CriticalThinkingModule(name="CriticalCoder")
        self._bayesian    = BayesianThinkingModule(name="BayesianCoder")
        self._adversarial = AdversarialThinkingModule(name="AdversarialCoder")

    def process(self, ctx: PipelineContext) -> None:
        req       = ctx.metadata.get("code_request", {})
        user_req  = req.get("user_request", ctx.query)
        repo_ctx  = req.get("repo_context", {})
        scope_out = ctx.metadata.get("scope", {})
        durations = ctx.metadata.setdefault("stage_durations", {})
        risk      = scope_out.get("risk_level", "unknown")

        # Critical Thinking
        t0 = time.perf_counter()
        self._critical.ingest({
            "claims": [{
                "claim":    user_req,
                "evidence": [
                    f"language: {repo_ctx.get('language', 'unknown')}",
                    f"framework: {repo_ctx.get('framework', 'unknown')}",
                    f"risk: {risk}",
                    f"frozen_paths: {repo_ctx.get('frozen_paths', [])}",
                ],
                "source": "user+scope_context",
            }]
        })
        critical_out = self._critical.think({"query": user_req})
        durations["code_thinking_critical"] = (time.perf_counter() - t0) * 1000

        # Bayesian Thinking
        t0 = time.perf_counter()
        self._bayesian.ingest({
            "hypotheses": [
                {"id": "H1", "description": "Targeted minimal change is sufficient", "prior": 0.60},
                {"id": "H2", "description": "Architectural refactoring is needed",   "prior": 0.25},
                {"id": "H3", "description": "Hidden security implications exist",     "prior": 0.15},
            ],
            "observations": [{
                "description": f"Risk level is {risk}",
                "likelihood_updates": {"H1": 0.6, "H2": 0.3, "H3": 0.5},
            }],
        })
        bayesian_out = self._bayesian.think({"query": user_req})
        durations["code_thinking_bayesian"] = (time.perf_counter() - t0) * 1000

        # Adversarial Thinking
        t0 = time.perf_counter()
        self._adversarial.ingest({"target": user_req, "context": repo_ctx})
        adversarial_out = self._adversarial.think({"query": user_req})
        durations["code_thinking_adversarial"] = (time.perf_counter() - t0) * 1000

        # Synthesise
        insights: List[str] = []
        for out in [critical_out, bayesian_out, adversarial_out]:
            if out and hasattr(out, "insights") and out.insights:
                insights.extend(out.insights)

        confidences = [
            float(out.confidence)
            for out in [critical_out, bayesian_out, adversarial_out]
            if out and hasattr(out, "confidence")
        ]
        ctx.confidence = sum(confidences) / len(confidences) if confidences else 0.6
        ctx.reasoning_outputs = [
            {"source": "critical",    "output": _obj_to_dict(critical_out)},
            {"source": "bayesian",    "output": _obj_to_dict(bayesian_out)},
            {"source": "adversarial", "output": _obj_to_dict(adversarial_out)},
        ]
        ctx.metadata["thinking_insights"] = insights

        ctx.add_audit("code_thinking", {
            "paradigms_run":    3,
            "insights_produced": len(insights),
            "confidence":       ctx.confidence,
        })

        logger.info(
            "[CodeThinkingStage] %d insights, confidence=%.0f%%",
            len(insights), ctx.confidence * 100,
        )


class CodePlannerStage(PipelineStage):
    """
    L6 -- CodePlanner execution plan.

    Takes scope output + cognitive insights and calls CodePlanner.plan()
    to produce a concrete execution plan (file list, order, rollback, risk).

    Stores plan in ctx.metadata["plan"].
    Halts if plan is rejected.
    """
    name = "code_planner"

    def __init__(self, agents: Dict[str, Any]):
        self._planner = agents["CodePlanner"]()

    def process(self, ctx: PipelineContext) -> None:
        scope_out = ctx.metadata.get("scope", {})
        insights  = ctx.metadata.get("thinking_insights", [])
        req       = ctx.metadata.get("code_request", {})

        # CodePlanner.plan() is designed to receive a scope dict with the shape:
        #   {"decision": "PROCEED", "scope": {"task": str, "constraints": dict}, ...}
        # CodeScope.analyze() returns a flatter dict:
        #   {"status": "proceed", "task": str, "scope": [file_list], "constraints": [list]}
        # We normalise here so CodePlanner's gate check and field access both work.
        enriched_scope = {
            # Gate key CodePlanner checks first
            "decision":     "PROCEED",
            # Nested scope dict CodePlanner reads for task + constraints
            "scope": {
                "task":        scope_out.get("task", ctx.query),
                "scope_targets": scope_out.get("scope", []),
                "constraints": {
                    "assumptions": scope_out.get("assumptions", []),
                },
            },
            # Extra metadata useful downstream
            "repo_context":      req.get("repo_context", {}),
            "risk_level":        scope_out.get("risk_level", "medium"),
            "cognitive_insights": insights,
            "confidence":        ctx.confidence,
        }

        t0 = time.perf_counter()
        plan_result = self._planner.plan(enriched_scope)
        elapsed_ms  = (time.perf_counter() - t0) * 1000

        ctx.metadata.setdefault("stage_durations", {})["code_planner"] = elapsed_ms
        ctx.metadata["plan"] = plan_result
        ctx.decision = {
            "outcome":    plan_result.get("status", "rejected"),
            "plan":       plan_result.get("plan"),
            "confidence": ctx.confidence,
            "insights":   insights,
        }

        ctx.add_audit("code_planner", {
            "status":      plan_result.get("status"),
            "risk":        (plan_result.get("plan") or {}).get("risk_level"),
            "duration_ms": elapsed_ms,
        })

        if plan_result.get("status") != "approved":
            ctx.halt(
                "CodePlannerStage: " + plan_result.get("reason", "plan rejected")
            )
            return

        logger.info(
            "[CodePlannerStage] approved, risk=%s files=%d (%.1f ms)",
            (plan_result.get("plan") or {}).get("risk_level"),
            (plan_result.get("plan") or {}).get("total_files", 0),
            elapsed_ms,
        )


class CodeAuthorValidationStage(PipelineStage):
    """
    L7 -- Full 4-agent coding governance pipeline.

    Sequence: CodeAuthor -> CodeReviewer -> CodeTester -> CodeIntegrator

    Any agent can BLOCK and halt the pipeline with a clear reason.
    On full success: stores commit message, assembles final response.
    """
    name = "code_author_validation"

    def __init__(self, agents: Dict[str, Any]):
        self._author     = agents["CodeAuthor"]()
        self._reviewer   = agents["CodeReviewer"]()
        self._tester     = agents["CodeTester"]()
        self._integrator = agents["CodeIntegrator"]()

    def process(self, ctx: PipelineContext) -> None:
        plan_out  = ctx.metadata.get("plan", {})
        scope_out = ctx.metadata.get("scope", {})
        req       = ctx.metadata.get("code_request", {})
        durations = ctx.metadata.setdefault("stage_durations", {})
        repo_ctx  = req.get("repo_context", {})

        # CodeAuthor
        t0         = time.perf_counter()
        author_out = self._author.author(plan_out)
        durations["code_author"] = (time.perf_counter() - t0) * 1000
        ctx.metadata["authored"] = author_out

        if author_out.get("status") != "complete":
            reason = author_out.get("reason", "no reason")
            ctx.add_audit("code_author", {"status": "blocked", "reason": reason})
            ctx.halt(f"CodeAuthor BLOCKED: {reason}")
            return

        n_changes = len((author_out.get("authored") or {}).get("changes", []))
        ctx.add_audit("code_author", {"status": "complete", "changes": n_changes})
        logger.info("[CodeAuthorValidationStage] authored %d changes", n_changes)

        # CodeReviewer
        t0         = time.perf_counter()
        review_out = self._reviewer.review(plan_out, author_out)
        durations["code_reviewer"] = (time.perf_counter() - t0) * 1000
        ctx.metadata["review"] = review_out

        if review_out.get("status") != "pass":
            reason = (review_out.get("review") or {}).get("blocking_reason", "review failed")
            ctx.add_audit("code_reviewer", {"status": "blocked", "reason": reason})
            ctx.halt(f"CodeReviewer BLOCKED: {reason}")
            return

        n_findings = len((review_out.get("review") or {}).get("findings", []))
        ctx.add_audit("code_reviewer", {"status": "pass", "findings": n_findings})
        logger.info("[CodeAuthorValidationStage] review PASSED (%d findings)", n_findings)

        # CodeTester (method is .generate, not .generate_tests)
        t0       = time.perf_counter()
        test_out = self._tester.generate(plan_out, review_out, repo_context=repo_ctx)
        durations["code_tester"] = (time.perf_counter() - t0) * 1000
        ctx.metadata["tests"] = test_out

        if test_out.get("status") != "tests_written":
            reason = (test_out.get("result") or {}).get("blocking_reason", "test gen failed")
            ctx.add_audit("code_tester", {"status": "blocked", "reason": reason})
            ctx.halt(f"CodeTester BLOCKED: {reason}")
            return

        test_count = sum(
            tf.get("test_count", 0)
            for tf in (test_out.get("result") or {}).get("test_files", [])
        )
        ctx.add_audit("code_tester", {"status": "tests_written", "test_count": test_count})
        logger.info("[CodeAuthorValidationStage] %d tests generated", test_count)

        # CodeIntegrator
        modified_files = [
            c.get("file_path", "")
            for c in (author_out.get("authored") or {}).get("changes", [])
        ]
        t0            = time.perf_counter()
        integrate_out = self._integrator.integrate(
            codescope_output    = scope_out,
            codeplanner_output  = plan_out,
            codeauthor_output   = author_out,
            codereviewer_output = review_out,
            codetester_output   = test_out,
            modified_files      = modified_files,
            repo_context        = repo_ctx,
            change_metadata     = {
                "task_summary": (plan_out.get("plan") or {}).get("task_summary", ""),
                "test_count":   test_count,
                "confidence":   ctx.confidence,
            },
        )
        durations["code_integrator"] = (time.perf_counter() - t0) * 1000
        ctx.metadata["integration"] = integrate_out

        int_status = integrate_out.get("status", "blocked")
        int_result = integrate_out.get("result") or {}

        ctx.add_audit("code_integrator", {
            "status":      int_status,
            "new_version": int_result.get("new_version"),
        })

        if int_status != "merged":
            reason = int_result.get("blocking_reason", "integration rejected")
            ctx.halt(f"CodeIntegrator BLOCKED: {reason}")
            return

        # Assemble final success response
        commit_msg    = int_result.get("commit_message", "")
        authored      = author_out.get("authored") or {}
        lines_changed = authored.get("total_lines_changed", 0)
        new_version   = int_result.get("new_version", "N/A")
        insights      = ctx.metadata.get("thinking_insights", [])

        summary = [
            f"SHIP IT -- {commit_msg}",
            "",
            f"Files changed   : {len(modified_files)}",
            f"Lines changed   : {lines_changed}",
            f"Tests generated : {test_count}",
            f"New version     : {new_version}",
        ]
        if insights:
            summary.append("\nCognitive insights applied:")
            summary.extend(f"  - {i}" for i in insights[:3])

        ctx.response   = "\n".join(summary)
        ctx.confidence = min(ctx.confidence + 0.1, 1.0)

        logger.info(
            "[CodeAuthorValidationStage] MERGED -> v%s (%d tests)",
            new_version, test_count,
        )


# ---------------------------------------------------------------------------
# UltraCoderPipeline
# ---------------------------------------------------------------------------

class UltraCoderPipeline:
    """
    Full-stack ultra-coding pipeline.

    Fuses:
      - Veritaxis security/reasoning pipeline (L0-L3)
      - Optional ZNIE geopolitical intelligence (L3.5, enriches ctx.evidence)
      - Multi-paradigm cognitive analysis (L5: Critical + Bayesian + Adversarial)
      - 6-agent coding governance (L4 CodeScope + L6 CodePlanner + L7 Author/Review/Test/Integrate)

    Parameters
    ----------
    repo_context : dict
        Project-level context merged into every CodeRequest.
    extra_stages : list[PipelineStage]
        Additional stages injected **before** CodeScopeStage (i.e. after
        SecurityStage at position 4).  Use this to add ZNIEEvidenceStage
        or any other enrichment/gate stage.

        Example::

            from layer_2_intelligence.znie.znie_pipeline_stage import ZNIEEvidenceStage
            pipe = UltraCoderPipeline(extra_stages=[ZNIEEvidenceStage()])

    Runs stages directly (not via Pipeline.run()) so ctx.metadata is
    fully accessible for result extraction without data loss.
    """

    def __init__(
        self,
        repo_context:  Optional[Dict[str, Any]] = None,
        extra_stages:  Optional[List[PipelineStage]] = None,
    ):
        self._repo_ctx = repo_context or {}
        self._agents   = _load_coding_agents()
        extra          = extra_stages or []

        base = [
            RealityAnchorStage(),
            PowerControlStage(),
            IdentityStage(system_identity={
                "system":  "UltraCoder",
                "version": "1.0.0",
                "mission": "Governed, multi-paradigm code generation",
            }),
            SecurityStage(),
        ]
        coding = [
            CodeScopeStage(self._agents),
            CodeThinkingStage(),
            CodePlannerStage(self._agents),
            CodeAuthorValidationStage(self._agents),
        ]
        # extra_stages slot in between SecurityStage and CodeScopeStage
        self._stages: List[PipelineStage] = base + extra + coding

    def run_coding_task(self, request: CodeRequest) -> UltraCoderResult:
        """
        Run a coding task through the full ultra-coder pipeline.

        ctx.metadata is directly captured after the run so all
        intermediate agent outputs are available in UltraCoderResult.
        """
        session_id = request.session_id or str(uuid.uuid4())
        t_total    = time.perf_counter()

        ctx = PipelineContext(
            query      = request.user_request,
            session_id = session_id,
            metadata   = {
                "code_request": {
                    "user_request": request.user_request,
                    "repo_context": {**self._repo_ctx, **request.repo_context},
                    "existing_code": request.existing_code,
                }
            },
        )

        for stage in self._stages:
            if ctx.halted:
                break
            try:
                stage(ctx)
            except Exception as exc:
                logger.exception("Stage '%s' raised unexpectedly: %s", stage.name, exc)
                ctx.halt(f"{stage.name}: {type(exc).__name__}: {exc}")

        total_ms = (time.perf_counter() - t_total) * 1000

        meta        = ctx.metadata
        integration = meta.get("integration") or {}
        int_result  = integration.get("result") or {}

        if ctx.halted:
            int_status = "blocked"
        elif integration.get("status") == "merged":
            int_status = "merged"
        else:
            int_status = integration.get("status") or "failed"

        return UltraCoderResult(
            integration_status = int_status,
            blocking_reason    = ctx.halt_reason or int_result.get("blocking_reason"),
            commit_message     = int_result.get("commit_message") if int_status == "merged" else None,
            scope             = meta.get("scope"),
            thinking_insights = meta.get("thinking_insights") or [],
            plan              = (meta.get("plan") or {}).get("plan"),
            authored_code     = meta.get("authored"),
            review            = meta.get("review"),
            tests             = meta.get("tests"),
            integration       = integration,
            session_id        = session_id,
            total_duration_ms = total_ms,
            stage_durations   = meta.get("stage_durations") or {},
            audit_trail       = ctx.audit_trail,
            confidence        = ctx.confidence,
            response          = ctx.response,
        )

    def run_bulk(self, requests: List[CodeRequest]) -> List[UltraCoderResult]:
        """Run multiple coding tasks sequentially."""
        return [self.run_coding_task(r) for r in requests]


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def _obj_to_dict(obj: Any) -> Any:
    """Safely convert ThinkingOutput / dataclass to plain dict."""
    if obj is None:
        return None
    if hasattr(obj, "__dict__"):
        return {
            k: _obj_to_dict(v)
            for k, v in obj.__dict__.items()
            if not k.startswith("_")
        }
    if isinstance(obj, (list, tuple)):
        return [_obj_to_dict(i) for i in obj]
    return obj


# ---------------------------------------------------------------------------
# Standalone smoke test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(
        level  = logging.INFO,
        format = "%(levelname)-8s  %(name)s  %(message)s",
    )

    pipeline = UltraCoderPipeline()

    task = CodeRequest(
        user_request=(
            "Add token-bucket rate limiting middleware to the /api/chat "
            "endpoint so it accepts max 10 requests per second per user."
        ),
        repo_context={
            "language":     "python",
            "framework":    "fastapi",
            "version":      "1.0.0",
            "frozen_paths": ["mayskull/core/"],
        },
    )

    print("Running UltraCoder pipeline...\n")
    result = pipeline.run_coding_task(task)
    print(result.audit_summary())
    if result.response:
        print("\nFinal response:\n", result.response)
