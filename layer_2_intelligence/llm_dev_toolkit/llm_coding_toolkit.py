
"""LLM Coding Toolkit: algorithms & schemas extracted from Hall (2024).

This module ships opinionated, copy-ready building blocks for:
  - Planning LLM-powered coding projects (schemas + helpers)
  - Debugging & refactoring workflow scaffolds
  - Readability & documentation utilities
  - Bias/risk auditing helpers (framework + stubs)
  - Lightweight profiling utility

Dependencies: standard library only.
"""

from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional, Tuple, Callable
import inspect
import json
import time
import functools
import statistics

# -----------------------------
# 1) PLANNING SCHEMAS & HELPERS
# -----------------------------

PLANNING_SCHEMA_V1: Dict[str, Any] = {
    "system_name": "LLMProjectPlanning",
    "version": "1.0",
    "inputs": ["purpose", "audience", "environment", "interaction", "data_sources", "data_format", "data_plumbing", "interface_visualization"],
    "output_type": "project_plan",
    "rules": [
        "Articulate purpose and success criteria clearly.",
        "Tailor for audience skill level and expectations.",
        "Specify deployment environment constraints (web, mobile, local).",
        "Define interaction style (GUI, CLI, voice).",
        "Enumerate data sources, formats, and integration method.",
        "Sketch the interface at least at wireframe fidelity."
    ],
    "fail_safes": [
        "If unknowns remain, log assumptions and mark for validation.",
        "Prefer widely supported formats (CSV/JSON) unless a strong reason exists otherwise."
    ],
    "log_destination": "planning_log.md",
}

@dataclass
class ProjectPlan:
    purpose: str
    audience: str
    environment: str
    interaction: str
    data_sources: List[str] = field(default_factory=list)
    data_format: str = "JSON"
    data_plumbing: str = "TBD"
    interface_visualization: str = "wireframe: TBD"
    notes: List[str] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)

def make_project_plan(**kwargs) -> ProjectPlan:
    """Create a project plan adhering to PLANNING_SCHEMA_V1."""
    keys = {k for k in PLANNING_SCHEMA_V1["inputs"]}
    missing = [k for k in PLANNING_SCHEMA_V1["inputs"] if k not in kwargs]
    if missing:
        raise ValueError(f"Missing required fields: {missing}")
    return ProjectPlan(**kwargs)  # type: ignore[arg-type]

# ---------------------------------------
# 2) DEBUGGING/REFACTORING WORKFLOW (DRW)
# ---------------------------------------

DEBUG_WORKFLOW_V1: Dict[str, Any] = {
    "system_name": "DebugRefactorWorkflow",
    "version": "1.0",
    "stages": [
        "Reproduce error and capture minimal case",
        "Read error message & stack; hypothesize causes",
        "Instrument with prints/asserts or a debugger",
        "Ask LLM with concrete context (code, error, goal)",
        "Apply fix; rerun; document change",
        "Refactor for clarity without altering behavior",
        "Add/extend tests to prevent regression"
    ],
    "fail_safes": [
        "If code runs only in a complex env, build a small repro script.",
        "Prefer small, reversible changes with commit granularity."
    ],
    "log_destination": "debug_refactor_log.md",
}

def minimal_reproducer(func: Callable, *args, **kwargs) -> Tuple[bool, Any]:
    """Run a function safely and return (ok, result_or_exception)."""
    try:
        return True, func(*args, **kwargs)
    except Exception as e:  # pylint: disable=broad-except
        return False, e

# ----------------------------
# 3) READABILITY & DOCUMENTING
# ----------------------------

READABILITY_CHECKLIST_V1: List[str] = [
    "Prefer descriptive names; avoid needless abbreviations.",
    "Keep functions short & single-purpose.",
    "Use early guard-clauses to reduce nesting.",
    "Replace magic numbers with named constants.",
    "Comment WHY (intent/contract), not WHAT (obvious steps).",
    "Provide minimal runnable examples for public APIs."
]

def docstring_from_signature(fn: Callable, summary: str = "") -> str:
    """Generate a docstring skeleton from a function signature."""
    sig = inspect.signature(fn)
    params = "\n".join([f"    {name}: {param.annotation if param.annotation != inspect._empty else 'Any'}"
                         for name, param in sig.parameters.items()])
    ret = sig.return_annotation if sig.return_annotation != inspect._empty else "Any"
    return dedent(f"""
    {summary}

    Args:
    {params}

    Returns:
        {ret}
    """)

# -----------------------------
# 4) BIAS / ETHICS AUDIT FRAMING
# -----------------------------

BIAS_AUDIT_SCHEMA_V1: Dict[str, Any] = {
    "system_name": "BiasAudit",
    "version": "1.1",
    "inputs": ["code", "data_description", "thresholds", "transformations", "assumptions", "metrics"],
    "output_type": "bias_audit_report",
    "rules": [
        "Classify potential biases (gender/race/age/disability/etc.).",
        "Review assumptions, thresholds, and hardcoded values.",
        "Assess data representation & historical/measurement bias.",
        "Compute fairness metrics when labels available (accuracy/recall/precision parity).",
        "Prefer explainable components and thorough documentation."
    ],
    "fail_safes": [
        "If training data opaque, emphasize code-path review and runtime monitoring.",
        "Require human review by diverse stakeholders for high-impact systems."
    ],
    "log_destination": "bias_audit_log.md",
}

@dataclass
class BiasAuditInput:
    code: str
    data_description: str = "N/A"
    thresholds: Dict[str, float] = field(default_factory=dict)
    transformations: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    metrics: List[str] = field(default_factory=lambda: ["accuracy_parity","recall_parity","precision_parity"])

def run_bias_checks(audit: BiasAuditInput) -> Dict[str, Any]:
    """Static checks (lightweight); returns findings and recommendations.
    NOTE: This is not a substitute for full fairness testing; it's a scaffold.
    """
    findings: List[str] = []
    recs: List[str] = []

    # Thresholds heuristic
    if audit.thresholds:
        findings.append("Thresholds present; verify they do not disproportionately affect groups.")
        recs.append("Perform sensitivity analysis across demographic slices.")

    # Transformations heuristic
    if audit.transformations:
        findings.append("Data transformations detected; review for unintended skew.")
        recs.append("Validate transformations maintain relative distributions across groups.")

    # Magic numbers in code (naive)
    if any(ch.isdigit() for ch in audit.code):
        findings.append("Potential magic numbers found; replace with named constants & document.")
        recs.append("Centralize constants with rationale.")

    # Assumptions
    if audit.assumptions:
        findings.append("Assumptions documented; ensure they are validated in tests.")
        recs.append("Add invariants & assertions to enforce assumptions.")

    return {
        "schema": BIAS_AUDIT_SCHEMA_V1["system_name"],
        "findings": findings,
        "recommendations": recs,
    }

# -----------------------------
# 5) LIGHTWEIGHT PROFILING
# -----------------------------

def profile(func: Callable) -> Callable:
    """Decorator to report elapsed wall time for a call."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        result = func(*args, **kwargs)
        dt = time.perf_counter() - t0
        print(f"[profile] {func.__name__} took {dt:.6f}s")
        return result
    return wrapper

# --------------------------------
# 6) UTIL: HEALTH AUDIT OF A MODULE
# --------------------------------

@dataclass
class HealthReport:
    functions: int
    avg_params: float
    long_functions: List[str]
    magic_numbers_suspect: bool
    readability_flags: List[str]

    def as_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

def audit_module_health(obj: Any, long_fn_threshold: int = 50) -> HealthReport:
    """Heuristic health audit for a module or object containing functions."""
    functions = [getattr(obj, name) for name in dir(obj) if callable(getattr(obj, name)) and not name.startswith("_")]
    lens = []
    long_functions = []
    magic_numbers = False
    for fn in functions:
        try:
            src = inspect.getsource(fn)
        except OSError:
            continue
        lines = src.splitlines()
        lens.append(len(lines))
        if len(lines) > long_fn_threshold:
            long_functions.append(fn.__name__)
        if any(ch.isdigit() for ch in src):
            magic_numbers = True
    avg_params = statistics.mean([len(inspect.signature(f).parameters) for f in functions]) if functions else 0.0
    readability_flags = []
    if magic_numbers:
        readability_flags.append("Magic numbers suspected")
    if long_functions:
        readability_flags.append("Functions exceeding length threshold")
    return HealthReport(len(functions), avg_params, long_functions, magic_numbers, readability_flags)
