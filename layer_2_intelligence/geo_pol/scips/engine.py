"""
SCIPS Engine
============
Top-level orchestrator for the Self-Learning Country Intelligence Profiling System.

``SCIPSEngine`` is the single entry point for all SCIPS operations.  It:

  • Builds ``DynamicIntelligenceObject`` instances from the nations registry
  • Runs the full 11-agent initialisation sweep on each DIO
  • Anchors scores with the existing ``GLSEngine`` baseline
  • Orchestrates learning cycles via ``SCIPSLearningLoop``
  • Provides multi-nation comparison and ranking reports
  • Caches DIOs so repeat queries are instant

Typical usage
-------------
::

    from layer_2_intelligence.geo_pol.scips.engine import SCIPSEngine

    engine = SCIPSEngine()

    # Build and profile a single nation
    dio = engine.build_dio("united_states")
    print(dio.summary())

    # Push an intelligence update
    from layer_2_intelligence.geo_pol.scips.learning_loop import DataSignal
    update = engine.run_learning_cycle("china", [
        DataSignal("acled", "china", "political_event",
                   {"current_state.political_crisis_flag": False,
                    "political.regime_stability_index": 0.72},
                   confidence=0.8),
    ])
    print(update)

    # Compare nations
    report = engine.compare_nations(["united_states", "china", "russia"])
    print(report)
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..gls_engine import GLSEngine
from ..nations_registry import get as _registry_get, list_all as _registry_list
from .agents import SCIPSAgent, build_default_stack
from .dio import DynamicIntelligenceObject, SCIPSScores
from .learning_loop import SCIPSLearningLoop, SignalBus, DataSignal, DIOUpdate


# ---------------------------------------------------------------------------
# ComparisonReport
# ---------------------------------------------------------------------------

@dataclass
class ComparisonReport:
    """
    Multi-nation comparison produced by ``SCIPSEngine.compare_nations()``.
    """

    nations:       List[str]
    scores:        Dict[str, Dict[str, float]]  # nation → {css, pci, irs, ifs, sis, composite}
    rankings:      Dict[str, List[str]]          # score_name → nations ranked descending
    insights:      List[str]                     # auto-generated textual observations
    generated_at:  datetime = field(default_factory=datetime.now)

    def __str__(self) -> str:
        lines = [
            f"╔═══ SCIPS Comparison Report ════════════════════",
            f"║  Nations  : {', '.join(self.nations)}",
            f"║  Generated: {self.generated_at.strftime('%Y-%m-%d %H:%M')}",
            f"╠═══ SCORE TABLE ════════════════════════════════",
            f"║  {'Nation':<22} {'CSS':>6} {'PCI':>6} {'IRS':>6} {'IFS':>6} {'SIS':>6} {'COMP':>6}",
            f"║  {'─'*22} {'─'*6} {'─'*6} {'─'*6} {'─'*6} {'─'*6} {'─'*6}",
        ]
        for n in self.nations:
            s = self.scores.get(n, {})
            lines.append(
                f"║  {n:<22} "
                f"{s.get('css', 0.0):>6.1f} "
                f"{s.get('pci', 0.0):>6.1f} "
                f"{s.get('irs', 0.0):>6.1f} "
                f"{s.get('ifs', 0.0):>6.1f} "
                f"{s.get('sis', 0.0):>6.1f} "
                f"{s.get('composite', 0.0):>6.1f}"
            )

        for rank_key in ("css", "irs", "sis"):
            ranked = self.rankings.get(rank_key, [])
            lines.append(f"╠═══ Top {rank_key.upper()} ══════════════════════════════════")
            for i, n in enumerate(ranked, 1):
                sc = self.scores.get(n, {}).get(rank_key, 0.0)
                lines.append(f"║  {i}. {n:<22} {sc:>6.1f}")

        lines += ["╠═══ INSIGHTS ══════════════════════════════════"]
        for ins in self.insights:
            lines.append(f"║  • {ins}")
        lines.append("╚═══════════════════════════════════════════════")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# SCIPSEngine
# ---------------------------------------------------------------------------

class SCIPSEngine:
    """
    Self-Learning Country Intelligence Profiling System — main engine.

    Parameters
    ----------
    enable_gls_baseline:
        If True (default), anchors each DIO's scores with ``GLSEngine``.
    agent_stack:
        Custom list of ``SCIPSAgent`` instances.  Defaults to ``build_default_stack()``.
    """

    def __init__(
        self,
        enable_gls_baseline: bool                      = True,
        agent_stack:         Optional[List[SCIPSAgent]] = None,
    ) -> None:
        self._gls           = GLSEngine() if enable_gls_baseline else None
        self._loop          = SCIPSLearningLoop()
        self.signal_bus     = SignalBus()
        self._agents        = agent_stack or build_default_stack()
        self._cache:         Dict[str, DynamicIntelligenceObject] = {}
        self._build_times:   Dict[str, float] = {}

    # ------------------------------------------------------------------
    # DIO construction
    # ------------------------------------------------------------------

    def build_dio(self, nation_name: str) -> DynamicIntelligenceObject:
        """
        Build a fully-initialised DIO for *nation_name*.

        Steps:
          1. Fetch ``GeopoliticalEntity`` from the registry
          2. Construct DIO (seeds layers from entity fields)
          3. Run GLS baseline if enabled
          4. Run full 11-agent sweep to enrich all layers
          5. Recompute SCIPS scores
          6. Cache and return

        Parameters
        ----------
        nation_name:
            Registry key (e.g. ``"united_states"``, ``"us"``, ``"china"``).

        Raises
        ------
        KeyError
            If *nation_name* is not found in the registry.
        """
        t0 = time.monotonic()

        entity = _registry_get(nation_name)
        if entity is None:
            raise KeyError(
                f"Nation {nation_name!r} not found in the registry.  "
                f"Check `list_all()` for available keys."
            )

        dio = DynamicIntelligenceObject.from_entity(entity)

        # GLS anchor
        if self._gls is not None:
            try:
                gls_report = self._gls.score(entity)
                dio.scores.gls = gls_report.gls_score
                # Populate trajectory with GLS scenario predictions
                if gls_report.scenario_predictions:
                    futures = [sp.label for sp in gls_report.scenario_predictions]
                    dio.trajectory.probable_futures = futures[:4]
                # GLS strengths → notes
                if gls_report.strengths:
                    dio.trajectory.key_leading_indicators = gls_report.strengths[:3]
            except Exception:
                pass   # GLS failure is non-fatal

        # Agent sweep
        self._run_agents(dio)

        # Final score computation (agents may have changed layer values)
        dio.recompute_scores(gls_score=dio.scores.gls)

        # Initial snapshot
        dio.snapshot(notes="initial_build")

        key = nation_name.lower()
        self._cache[key] = dio
        self._build_times[key] = round(time.monotonic() - t0, 3)

        return dio

    def get_or_build_dio(self, nation_name: str) -> DynamicIntelligenceObject:
        """Return cached DIO if available, otherwise build it."""
        key = nation_name.lower()
        if key not in self._cache:
            return self.build_dio(nation_name)
        return self._cache[key]

    def rebuild_dio(self, nation_name: str) -> DynamicIntelligenceObject:
        """Force a fresh rebuild of the DIO, discarding the cached version."""
        key = nation_name.lower()
        self._cache.pop(key, None)
        return self.build_dio(nation_name)

    # ------------------------------------------------------------------
    # Learning cycles
    # ------------------------------------------------------------------

    def run_learning_cycle(
        self,
        nation_name: str,
        signals:     Optional[List[DataSignal]] = None,
    ) -> DIOUpdate:
        """
        Run a complete SCIPS learning cycle for *nation_name*.

        If *signals* is None, signals are drained from `self.signal_bus`
        for this nation.

        Parameters
        ----------
        nation_name:
            Registry key or alias.
        signals:
            Explicit list of DataSignals.  If not provided, drains the bus.
        """
        dio = self.get_or_build_dio(nation_name)

        if signals is None:
            signals = self.signal_bus.drain(nation_name)

        return self._loop.run_cycle(dio, signals)

    def push_signal(self, signal: DataSignal) -> None:
        """Publish a signal to the bus for later processing."""
        self.signal_bus.publish(signal)

    def push_signals(self, signals: List[DataSignal]) -> None:
        """Publish multiple signals to the bus."""
        self.signal_bus.publish_batch(signals)

    # ------------------------------------------------------------------
    # Comparison & ranking
    # ------------------------------------------------------------------

    def compare_nations(self, names: List[str]) -> ComparisonReport:
        """
        Compare any number of nations across all SCIPS scores.

        Builds DIOs for any nation not yet cached.

        Parameters
        ----------
        names:
            List of registry keys / aliases.
        """
        scores:   Dict[str, Dict[str, float]] = {}
        insights: List[str]                   = []

        for name in names:
            try:
                dio = self.get_or_build_dio(name)
                s   = dio.scores
                scores[name] = {
                    "css":       s.css,
                    "pci":       s.pci,
                    "irs":       s.irs,
                    "ifs":       s.ifs,
                    "sis":       s.sis,
                    "composite": s.composite,
                    "gls":       s.gls or 0.0,
                }
            except KeyError as exc:
                insights.append(f"Warning: {exc}")
                scores[name] = {"css": 0, "pci": 0, "irs": 0, "ifs": 0, "sis": 0, "composite": 0, "gls": 0}

        # Generate rankings (descending)
        rankings: Dict[str, List[str]] = {}
        for metric in ("css", "irs", "sis", "composite"):
            rankings[metric] = sorted(
                [n for n in names if scores[n].get(metric, 0) > 0],
                key=lambda n: scores[n].get(metric, 0),
                reverse=True,
            )

        # IFS ranking: ascending (lower = less fractured = better)
        rankings["ifs"] = sorted(
            [n for n in names if scores[n].get("ifs", 0) > 0],
            key=lambda n: scores[n].get("ifs", 0),
        )

        # Auto-insights
        top_css = rankings.get("css", [])
        top_ifs = rankings.get("ifs", [])  # most stable (lowest IFS)
        top_irs = rankings.get("irs", [])
        top_sis = rankings.get("sis", [])

        if top_css:
            insights.append(f"Most stable: {top_css[0]} (CSS={scores[top_css[0]]['css']:.1f})")
        if top_ifs and top_ifs[-1] != top_ifs[0]:
            most_fractured = top_ifs[-1]
            insights.append(f"Most fractured: {most_fractured} (IFS={scores[most_fractured]['ifs']:.1f})")
        if top_irs:
            insights.append(f"Highest global reach: {top_irs[0]} (IRS={scores[top_irs[0]]['irs']:.1f})")
        if top_sis:
            insights.append(f"Most strategically important: {top_sis[0]} (SIS={scores[top_sis[0]]['sis']:.1f})")

        # Stability-influence imbalance warning
        for n in names:
            s = scores[n]
            if s["css"] < 40 and s["irs"] > 55:
                insights.append(
                    f"⚠ {n}: Low stability (CSS={s['css']:.1f}) + High reach (IRS={s['irs']:.1f}) — "
                    f"fragile power projection risk."
                )
            if s["pci"] > 75:
                insights.append(
                    f"⚠ {n}: High authoritarian centralisation (PCI={s['pci']:.1f})."
                )

        return ComparisonReport(
            nations    = names,
            scores     = scores,
            rankings   = rankings,
            insights   = insights,
        )

    # ------------------------------------------------------------------
    # Bulk operations
    # ------------------------------------------------------------------

    def score_all_registered(
        self,
        limit: Optional[int] = None,
    ) -> Dict[str, Dict[str, float]]:
        """
        Build and score every nation in the registry.

        Returns ``{nation_name: {css, pci, irs, ifs, sis, composite}}``.

        Parameters
        ----------
        limit:
            Optional cap on the number of nations to process (for quick testing).
        """
        results: Dict[str, Dict[str, float]] = {}
        all_names = _registry_list()
        if limit:
            all_names = all_names[:limit]

        for name in all_names:
            try:
                dio = self.get_or_build_dio(name)
                s   = dio.scores
                results[name] = {
                    "css":       s.css,
                    "pci":       s.pci,
                    "irs":       s.irs,
                    "ifs":       s.ifs,
                    "sis":       s.sis,
                    "composite": s.composite,
                }
            except Exception as exc:
                results[name] = {"error": str(exc)}  # type: ignore[assignment]

        return results

    def top_n(
        self,
        metric:  str  = "composite",
        n:       int  = 10,
        ascending: bool = False,
    ) -> List[tuple]:
        """
        Return the top-N cached nations by *metric*.

        Parameters
        ----------
        metric:
            One of ``'css'``, ``'pci'``, ``'irs'``, ``'ifs'``, ``'sis'``, ``'composite'``.
        n:
            How many results to return.
        ascending:
            If True, return lowest values first (useful for IFS).
        """
        scores: List[tuple] = []
        for name, dio in self._cache.items():
            val = getattr(dio.scores, metric, None)
            if val is not None:
                scores.append((name, val))
        scores.sort(key=lambda x: x[1], reverse=not ascending)
        return scores[:n]

    # ------------------------------------------------------------------
    # Cache management
    # ------------------------------------------------------------------

    def list_cached_nations(self) -> List[str]:
        """Return names of all nations currently in the DIO cache."""
        return list(self._cache.keys())

    def flush_cache(self, nation_name: Optional[str] = None) -> None:
        """
        Clear the DIO cache.

        Parameters
        ----------
        nation_name:
            If specified, evict only this nation.  Otherwise flush all.
        """
        if nation_name is not None:
            self._cache.pop(nation_name.lower(), None)
        else:
            self._cache.clear()

    def get_dio(self, nation_name: str) -> Optional[DynamicIntelligenceObject]:
        """Return cached DIO or None if not built yet."""
        return self._cache.get(nation_name.lower())

    # ------------------------------------------------------------------
    # Agent management
    # ------------------------------------------------------------------

    def replace_agent(self, agent: SCIPSAgent) -> None:
        """
        Replace the agent in the stack that shares the same class name.

        If no matching agent is found the new agent is appended.
        """
        for i, existing in enumerate(self._agents):
            if type(existing).__name__ == type(agent).__name__:
                self._agents[i] = agent
                return
        self._agents.append(agent)

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _run_agents(self, dio: DynamicIntelligenceObject) -> None:
        """Run every agent in the stack against *dio* in order."""
        for agent in self._agents:
            try:
                agent.run_and_fuse(dio)
            except Exception:
                pass   # individual agent failures are non-fatal

    # ------------------------------------------------------------------
    # String representation
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"<SCIPSEngine "
            f"cached={len(self._cache)} "
            f"agents={len(self._agents)} "
            f"gls={'on' if self._gls else 'off'}>"
        )
