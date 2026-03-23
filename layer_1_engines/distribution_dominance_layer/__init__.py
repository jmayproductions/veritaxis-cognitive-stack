"""
Distribution Dominance Layer (DDL v1.0)

Domain: Automated Growth & Traffic Systems

Converts MEL products into content streams, funnels, and compounding
traffic loops that drive continuous reach, leads, and sales.

Usage:
    from layer_1_engines.distribution_dominance_layer import DistributionDominanceLayer

    ddl = DistributionDominanceLayer(mode="balanced")
    result = ddl.distribute(
        products=mel_result.product_definitions,
        target_audience={"niche": "culinary"},
        platforms=["tiktok", "seo", "email"],
        content_modes=["short_form", "long_form"],
    )
    print(ddl.report(result))
"""
from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from .models import (
    DDLResult, FailSafeEvent, GrowthMetrics, GrowthMode, Platform,
)
from .core import (
    AudienceModeler, ContentEngine, DDLMemory, DistributionScheduler,
    FeedbackLoop, FunnelBuilder, PlatformOptimizer, TrafficLoopBuilder,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)

_LOW_ENGAGEMENT_THRESHOLD  = 0.04
_OVERPOST_THRESHOLD        = 50      # content pieces per platform per run
_LEADS_PER_1K_REACH        = 8       # baseline lead rate


class DistributionDominanceLayer:
    """
    7-stage Automated Growth Pipeline.

    Stages:
        1. Audience Modeler       — personas, pain points, content hooks
        2. Content Engine         — generate hooks / educational / proof / offer
        3. Platform Optimizer     — adapt content per platform algorithm
        4. Distribution Scheduler — posting calendar with time-slot optimisation
        5. Funnel Builder         — lead magnet → email → offer funnels
        6. Feedback Loop          — performance signals and hook swaps
        7. Traffic Loop Builder   — content / SEO / product compounding loops

    Modes:
        aggressive — high volume, rapid testing, fast growth
        balanced   — steady compounding, quality + quantity
        precision  — fewer high-quality posts, deep SEO authority
    """

    def __init__(
        self,
        mode:         str = "balanced",
        memory_path:  Optional[str] = None,
    ) -> None:
        self._mode = GrowthMode(mode)

        self.audience_modeler = AudienceModeler()
        self.content_engine   = ContentEngine()
        self.optimizer        = PlatformOptimizer()
        self.scheduler        = DistributionScheduler()
        self.funnels          = FunnelBuilder()
        self.feedback         = FeedbackLoop()
        self.loops            = TrafficLoopBuilder()
        self.memory           = DDLMemory(persist_path=memory_path)

    # ── Main entry point ───────────────────────────────────────────────────────

    def distribute(
        self,
        products:       List[Any],
        target_audience: Optional[Dict[str, Any]] = None,
        platforms:       Optional[List[str]]       = None,
        content_modes:   Optional[List[str]]       = None,
        brand_voice:     Optional[Dict[str, Any]]  = None,
        goals:           Optional[Dict[str, Any]]  = None,
        context:         Optional[Dict[str, Any]]  = None,
    ) -> DDLResult:
        """
        Run the full 7-stage DDL pipeline.

        Args:
            products:        list of ProductDefinition objects or dicts from MEL
            target_audience: niche, pain_points, desires override
            platforms:       list of platform strings (tiktok/instagram/youtube/twitter/seo/email)
            content_modes:   list of mode strings (short_form/long_form/threads/visuals)
            brand_voice:     tone, style, personality descriptors
            goals:           traffic/leads/revenue targets
            context:         domain, source metadata

        Returns:
            DDLResult with content_queue, schedule, funnels, loops, growth_metrics
        """
        t0     = time.perf_counter()
        run_id = str(uuid.uuid4())[:8]

        audience = target_audience or {}
        domain   = audience.get("niche", (context or {}).get("domain", "general"))
        ctx      = {**(context or {}), "domain": domain, "source_engine": "DDL"}

        raw_platforms  = platforms     or [p.value for p in Platform]
        raw_modes      = content_modes or ["short_form", "long_form", "threads", "visuals"]
        active_platforms = self._parse_platforms(raw_platforms)

        logger.info(
            "DDL [%s]: mode=%s domain=%s platforms=%s",
            run_id, self._mode.value, domain,
            [p.value for p in active_platforms],
        )

        failsafe_events: List[FailSafeEvent] = []

        # ── Stage 1: Audience Modeler ──────────────────────────────────────────
        audience_model = self.audience_modeler.model(products, audience, ctx)

        # ── Stage 2: Content Engine ────────────────────────────────────────────
        content_queue = self.content_engine.generate(
            audience_model, products, raw_modes, active_platforms, self._mode, ctx
        )

        # Fail-safe: low_engagement_guard — check if hooks are weak
        avg_reach = (
            sum(p.estimated_reach for p in content_queue) / len(content_queue)
            if content_queue else 0.0
        )
        if avg_reach < 0.3:
            failsafe_events.append(FailSafeEvent(
                trigger     = "low_engagement_guard",
                action      = "swap_content_style",
                description = f"Low avg reach ({avg_reach:.2f}) — hook refresh recommended",
            ))

        # ── Stage 3: Platform Optimizer ────────────────────────────────────────
        platform_content = self.optimizer.optimize(
            content_queue, active_platforms, self._mode, ctx
        )

        # Fail-safe: platform_burnout_guard
        for pc in platform_content:
            if len(pc.content) > _OVERPOST_THRESHOLD:
                failsafe_events.append(FailSafeEvent(
                    trigger     = "platform_burnout_guard",
                    action      = "throttle",
                    description = (
                        f"{pc.platform.value}: {len(pc.content)} pieces — "
                        f"throttled to {_OVERPOST_THRESHOLD}"
                    ),
                    platform    = pc.platform.value,
                ))
                pc.content = pc.content[:_OVERPOST_THRESHOLD]

        # ── Stage 4: Distribution Scheduler ───────────────────────────────────
        schedule = self.scheduler.schedule(platform_content, self._mode, ctx)

        # ── Stage 5: Funnel Builder ────────────────────────────────────────────
        funnel_systems = self.funnels.build(products, self._mode, ctx)

        # Fail-safe: brand_consistency_guard — flag if no brand_voice supplied
        if not brand_voice:
            failsafe_events.append(FailSafeEvent(
                trigger     = "brand_consistency_guard",
                action      = "correct_tone",
                description = "No brand_voice supplied — defaulting to professional neutral tone",
            ))

        # ── Stage 6: Feedback Loop ─────────────────────────────────────────────
        feedback_signals = self.feedback.analyze(
            content_queue, active_platforms, self._mode, ctx
        )

        # ── Stage 7: Traffic Loop Builder ─────────────────────────────────────
        traffic_loops = self.loops.build(self._mode, active_platforms, ctx)

        # ── Growth Metrics ─────────────────────────────────────────────────────
        total_pieces  = len(content_queue)
        monthly_reach = int(total_pieces * 500 * {
            GrowthMode.AGGRESSIVE: 2.0,
            GrowthMode.BALANCED:   1.0,
            GrowthMode.PRECISION:  0.7,
        }.get(self._mode, 1.0))
        monthly_leads = int(monthly_reach * _LEADS_PER_1K_REACH / 1_000)
        avg_arpu = 29.0
        cac = round(avg_arpu / max(monthly_leads, 1) * 10, 2)

        growth_metrics = GrowthMetrics(
            total_content_pieces    = total_pieces,
            platforms_active        = len(active_platforms),
            funnels_active          = len(funnel_systems),
            traffic_loops_active    = len(traffic_loops),
            estimated_monthly_reach = monthly_reach,
            estimated_monthly_leads = monthly_leads,
            estimated_cac           = cac,
        )

        # Update memory
        for pc in platform_content:
            for piece in pc.content:
                self.memory.record_content(
                    pc.platform.value,
                    piece.content_type.value,
                    piece.estimated_reach,
                    int(piece.estimated_reach * 10),
                )
        for f in funnel_systems:
            self.memory.record_funnel(
                f.funnel_id, f.funnel_type.value, f.product_id, f.estimated_cvr
            )
        self.memory.record_run(
            run_id, self._mode.value, total_pieces, monthly_reach, monthly_leads
        )
        self.memory.save()

        duration_ms = int((time.perf_counter() - t0) * 1_000)
        stats = {
            "run_id":           run_id,
            "mode":             self._mode.value,
            "domain":           domain,
            "duration_ms":      duration_ms,
            "content_pieces":   total_pieces,
            "platforms":        len(active_platforms),
            "scheduled_posts":  len(schedule),
            "funnels":          len(funnel_systems),
            "traffic_loops":    len(traffic_loops),
            "failsafe_events":  len(failsafe_events),
            "monthly_reach":    monthly_reach,
            "monthly_leads":    monthly_leads,
        }

        logger.info(
            "DDL [%s]: done in %dms — content=%d reach~%d leads~%d failsafes=%d",
            run_id, duration_ms,
            total_pieces, monthly_reach, monthly_leads, len(failsafe_events),
        )

        return DDLResult(
            run_id           = run_id,
            mode             = self._mode,
            audience_model   = audience_model,
            content_queue    = content_queue,
            platform_content = platform_content,
            schedule         = schedule,
            funnel_systems   = funnel_systems,
            feedback_signals = feedback_signals,
            traffic_loops    = traffic_loops,
            growth_metrics   = growth_metrics,
            failsafe_events  = failsafe_events,
            stats            = stats,
        )

    # ── Reporting ──────────────────────────────────────────────────────────────

    def report(self, result: DDLResult) -> str:
        """Render a human-readable growth report."""
        gm = result.growth_metrics
        lines = [
            f"DDL GROWTH REPORT — run_id={result.run_id}",
            f"Mode:    {result.mode.value}",
            f"Reach:   ~{gm.estimated_monthly_reach:,}/mo  |  "
            f"Leads: ~{gm.estimated_monthly_leads:,}/mo  |  "
            f"CAC: ~${gm.estimated_cac:.0f}",
            "",
            f"AUDIENCE ({len(result.audience_model.personas)} personas):",
        ]
        for p in result.audience_model.personas:
            lines.append(f"  ► {p.name} — {', '.join(p.pain_points[:2])}")

        lines += ["", f"CONTENT QUEUE ({gm.total_content_pieces} pieces):"]
        by_type: Dict[str, int] = {}
        for c in result.content_queue:
            by_type[c.content_type.value] = by_type.get(c.content_type.value, 0) + 1
        for ctype, count in sorted(by_type.items()):
            lines.append(f"  {ctype:12s}: {count} pieces")

        lines += ["", f"PLATFORMS ({gm.platforms_active} active):"]
        for pc in result.platform_content:
            lines.append(
                f"  [{pc.platform.value:10s}] {pc.posting_cadence:8s}  "
                f"{len(pc.content)} pieces  —  {pc.strategy[:50]}"
            )

        lines += ["", f"FUNNELS ({gm.funnels_active}):"]
        for f in result.funnel_systems:
            lines.append(
                f"  [{f.funnel_type.value:28s}] cvr~{f.estimated_cvr:.1%}  "
                f"{f.headline[:45]}"
            )

        lines += ["", f"TRAFFIC LOOPS ({gm.traffic_loops_active}):"]
        for loop in result.traffic_loops:
            lines.append(
                f"  [{loop.loop_type.value:14s}] x{loop.compounding_factor:.1f}/cycle  "
                f"results in ~{loop.time_to_results_days}d"
            )

        if result.failsafe_events:
            lines += ["", f"FAIL-SAFE EVENTS ({len(result.failsafe_events)}):"]
            for e in result.failsafe_events:
                lines.append(f"  [{e.trigger}] {e.action}: {e.description[:65]}")

        lines += [
            "",
            f"Schedule: {len(result.schedule)} posts  |  "
            f"Duration: {result.stats['duration_ms']}ms",
        ]
        return "\n".join(lines)

    # ── private ────────────────────────────────────────────────────────────────

    def _parse_platforms(self, raw: List[str]) -> List[Platform]:
        result: List[Platform] = []
        for p in raw:
            try:
                result.append(Platform(p))
            except ValueError:
                pass
        return result or list(Platform)


__all__ = [
    "DistributionDominanceLayer",
    "GrowthMode",
    "DDLResult",
]


def get_ddl_agent() -> Dict[str, Any]:
    return {
        "id":      "distribution_dominance_layer",
        "name":    "Distribution Dominance Layer",
        "version": __version__,
        "capabilities": [
            "audience_modeling", "content_generation", "platform_optimization",
            "distribution_scheduling", "funnel_building", "feedback_analysis",
            "traffic_loops", "growth_metrics",
        ],
        "engine": DistributionDominanceLayer,
    }
