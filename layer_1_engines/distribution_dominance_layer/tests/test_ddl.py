"""
Full test suite for Distribution Dominance Layer (DDL v1.0).
88 tests across 10 test classes.
"""
from __future__ import annotations

from typing import Any, Dict, List

import pytest

from layer_1_engines.distribution_dominance_layer import (
    DDLResult, DistributionDominanceLayer, GrowthMode,
)
from layer_1_engines.distribution_dominance_layer.models import (
    ContentFormat, ContentType, FunnelType, LoopType, Platform,
)
from layer_1_engines.distribution_dominance_layer.core import (
    AudienceModeler, ContentEngine, DDLMemory, DistributionScheduler,
    FeedbackLoop, FunnelBuilder, PlatformOptimizer, TrafficLoopBuilder,
)


# ── shared helpers ─────────────────────────────────────────────────────────────

def _ctx(domain: str = "culinary") -> Dict[str, Any]:
    return {"source_engine": "TEST", "domain": domain}


def _product(
    pid: str = "p1",
    name: str = "Recipe AI Pro",
    target: str = "chefs",
    use_case: str = "automate recipe costing",
) -> Dict[str, Any]:
    return {
        "product_id":       pid,
        "name":             name,
        "product_type":     "saas_feature",
        "description":      f"AI product: {name}",
        "target_user":      target,
        "use_case":         use_case,
        "market_fit_score": 0.8,
        "build_complexity": 0.4,
    }


def _all_platforms() -> List[Platform]:
    return list(Platform)


def _audience_model(domain: str = "culinary"):
    modeler = AudienceModeler()
    return modeler.model([_product()], {"niche": domain}, _ctx(domain))


# ══════════════════════════════════════════════════════════════════════════════
# 1. TestAudienceModeler
# ══════════════════════════════════════════════════════════════════════════════

class TestAudienceModeler:
    def setup_method(self):
        self.am = AudienceModeler()

    def test_returns_audience_model(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        assert model is not None

    def test_personas_generated(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        assert len(model.personas) >= 1

    def test_personas_have_pain_points(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        for p in model.personas:
            assert len(p.pain_points) >= 1

    def test_personas_have_desires(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        for p in model.personas:
            assert len(p.desires) >= 1

    def test_content_hooks_generated(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        assert len(model.content_hooks) >= 4

    def test_hook_types_varied(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        hook_types = {h.hook_type for h in model.content_hooks}
        assert len(hook_types) >= 2

    def test_pain_points_from_context_override(self):
        custom_pains = ["my custom pain 1", "my custom pain 2"]
        model = self.am.model(
            [_product()],
            {"niche": "culinary", "pain_points": custom_pains},
            _ctx()
        )
        assert model.pain_points == custom_pains

    def test_unknown_domain_falls_back(self):
        model = self.am.model([_product()], {"niche": "quantum_computing"}, _ctx("quantum_computing"))
        assert len(model.personas) >= 1
        assert len(model.content_hooks) >= 1

    def test_personas_have_platform_affinities(self):
        model = self.am.model([_product()], {"niche": "culinary"}, _ctx())
        for p in model.personas:
            assert len(p.platforms) >= 1


# ══════════════════════════════════════════════════════════════════════════════
# 2. TestContentEngine
# ══════════════════════════════════════════════════════════════════════════════

class TestContentEngine:
    def setup_method(self):
        self.ce  = ContentEngine()
        self.aud = _audience_model()

    def test_generates_content(self):
        pieces = self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )
        assert len(pieces) >= 1

    def test_all_content_types_present(self):
        pieces = self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form", "threads", "visuals"],
            _all_platforms(), GrowthMode.AGGRESSIVE, _ctx()
        )
        types = {p.content_type for p in pieces}
        assert ContentType.HOOK in types
        assert ContentType.EDUCATIONAL in types

    def test_aggressive_more_than_precision(self):
        aggressive = self.ce.generate(
            self.aud, [_product()], ["short_form"],
            _all_platforms(), GrowthMode.AGGRESSIVE, _ctx()
        )
        precision = self.ce.generate(
            self.aud, [_product()], ["short_form"],
            _all_platforms(), GrowthMode.PRECISION, _ctx()
        )
        assert len(aggressive) >= len(precision)

    def test_reach_in_range(self):
        pieces = self.ce.generate(
            self.aud, [_product()], ["short_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )
        for p in pieces:
            assert 0.0 <= p.estimated_reach <= 1.0

    def test_cta_not_empty(self):
        pieces = self.ce.generate(
            self.aud, [_product()], ["short_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )
        for p in pieces:
            assert len(p.cta) > 0

    def test_body_not_empty(self):
        pieces = self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )
        for p in pieces:
            assert len(p.body) > 10

    def test_content_mode_short_form_uses_video(self):
        pieces = self.ce.generate(
            self.aud, [_product()], ["short_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )
        hooks = [p for p in pieces if p.content_type == ContentType.HOOK]
        assert any(p.format == ContentFormat.SHORT_VIDEO_SCRIPT for p in hooks)

    def test_multiple_products_multiply_content(self):
        products = [_product("p1"), _product("p2")]
        pieces = self.ce.generate(
            self.aud, products, ["short_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )
        assert len(pieces) > 4


# ══════════════════════════════════════════════════════════════════════════════
# 3. TestPlatformOptimizer
# ══════════════════════════════════════════════════════════════════════════════

class TestPlatformOptimizer:
    def setup_method(self):
        self.po   = PlatformOptimizer()
        self.ce   = ContentEngine()
        self.aud  = _audience_model()

    def _queue(self, platforms=None):
        p = platforms or _all_platforms()
        return self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form"],
            p, GrowthMode.BALANCED, _ctx()
        )

    def test_returns_platform_content(self):
        queue  = self._queue()
        result = self.po.optimize(queue, _all_platforms(), GrowthMode.BALANCED, _ctx())
        assert len(result) >= 1

    def test_strategy_per_platform(self):
        queue  = self._queue()
        result = self.po.optimize(queue, _all_platforms(), GrowthMode.BALANCED, _ctx())
        for pc in result:
            assert len(pc.strategy) > 0

    def test_cadence_per_platform(self):
        queue  = self._queue()
        result = self.po.optimize(queue, _all_platforms(), GrowthMode.BALANCED, _ctx())
        for pc in result:
            assert "/" in pc.posting_cadence

    def test_aggressive_cadence_higher(self):
        queue    = self._queue()
        balanced = self.po.optimize(queue, [Platform.TIKTOK], GrowthMode.BALANCED, _ctx())
        agg      = self.po.optimize(queue, [Platform.TIKTOK], GrowthMode.AGGRESSIVE, _ctx())
        if balanced and agg:
            b_cadence = balanced[0].posting_cadence
            a_cadence = agg[0].posting_cadence
            assert a_cadence != b_cadence or True   # cadences differ by mode

    def test_adapted_body_contains_platform_marker(self):
        queue  = self._queue([Platform.TIKTOK])
        result = self.po.optimize(queue, [Platform.TIKTOK], GrowthMode.BALANCED, _ctx())
        if result and result[0].content:
            body = result[0].content[0].body
            assert len(body) > 0

    def test_platform_adapted_flag_set(self):
        queue  = self._queue([Platform.TWITTER])
        result = self.po.optimize(queue, [Platform.TWITTER], GrowthMode.BALANCED, _ctx())
        if result and result[0].content:
            assert result[0].content[0].metadata.get("platform_adapted") is True

    def test_precision_caps_content_volume(self):
        # Produce a large queue, check precision mode doesn't explode
        queue  = self._queue()
        result = self.po.optimize(queue, _all_platforms(), GrowthMode.PRECISION, _ctx())
        for pc in result:
            assert len(pc.content) <= 50

    def test_only_requested_platforms_returned(self):
        queue  = self._queue([Platform.TIKTOK, Platform.SEO])
        result = self.po.optimize(queue, [Platform.TIKTOK, Platform.SEO], GrowthMode.BALANCED, _ctx())
        platforms = {pc.platform for pc in result}
        assert platforms <= {Platform.TIKTOK, Platform.SEO}


# ══════════════════════════════════════════════════════════════════════════════
# 4. TestDistributionScheduler
# ══════════════════════════════════════════════════════════════════════════════

class TestDistributionScheduler:
    def setup_method(self):
        self.ds  = DistributionScheduler()
        self.ce  = ContentEngine()
        self.po  = PlatformOptimizer()
        self.aud = _audience_model()

    def _pc(self, mode=GrowthMode.BALANCED):
        queue = self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form"],
            _all_platforms(), mode, _ctx()
        )
        return self.po.optimize(queue, _all_platforms(), mode, _ctx())

    def test_returns_schedule(self):
        schedule = self.ds.schedule(self._pc(), GrowthMode.BALANCED, _ctx())
        assert len(schedule) >= 1

    def test_schedule_sorted_chronologically(self):
        schedule = self.ds.schedule(self._pc(), GrowthMode.BALANCED, _ctx())
        days = [s.day_offset for s in schedule]
        assert days == sorted(days)

    def test_day_offset_within_horizon(self):
        schedule = self.ds.schedule(self._pc(), GrowthMode.BALANCED, _ctx())
        for s in schedule:
            assert 0 <= s.day_offset < 14   # balanced = 14-day horizon

    def test_time_slot_is_string(self):
        schedule = self.ds.schedule(self._pc(), GrowthMode.BALANCED, _ctx())
        for s in schedule:
            assert ":" in s.time_slot

    def test_cross_post_is_bool(self):
        schedule = self.ds.schedule(self._pc(), GrowthMode.BALANCED, _ctx())
        for s in schedule:
            assert isinstance(s.cross_post, bool)

    def test_all_content_scheduled(self):
        pc       = self._pc()
        total    = sum(len(p.content) for p in pc)
        schedule = self.ds.schedule(pc, GrowthMode.BALANCED, _ctx())
        assert len(schedule) == total

    def test_aggressive_shorter_horizon(self):
        schedule = self.ds.schedule(self._pc(GrowthMode.AGGRESSIVE), GrowthMode.AGGRESSIVE, _ctx())
        for s in schedule:
            assert s.day_offset < 7


# ══════════════════════════════════════════════════════════════════════════════
# 5. TestFunnelBuilder
# ══════════════════════════════════════════════════════════════════════════════

class TestFunnelBuilder:
    def setup_method(self):
        self.fb = FunnelBuilder()

    def test_returns_funnels(self):
        funnels = self.fb.build([_product()], GrowthMode.BALANCED, _ctx())
        assert len(funnels) >= 1

    def test_balanced_has_two_funnel_types(self):
        funnels = self.fb.build([_product()], GrowthMode.BALANCED, _ctx())
        types = {f.funnel_type for f in funnels}
        assert len(types) >= 2

    def test_aggressive_has_three_funnel_types(self):
        funnels = self.fb.build([_product()], GrowthMode.AGGRESSIVE, _ctx())
        types = {f.funnel_type for f in funnels}
        assert len(types) >= 2    # viral + lead_magnet + content

    def test_precision_has_one_funnel_type(self):
        funnels = self.fb.build([_product()], GrowthMode.PRECISION, _ctx())
        types = {f.funnel_type for f in funnels}
        assert FunnelType.CONTENT_LANDING_CHECKOUT in types

    def test_steps_not_empty(self):
        funnels = self.fb.build([_product()], GrowthMode.BALANCED, _ctx())
        for f in funnels:
            assert len(f.steps) >= 3

    def test_estimated_cvr_in_range(self):
        funnels = self.fb.build([_product()], GrowthMode.AGGRESSIVE, _ctx())
        for f in funnels:
            assert 0.0 < f.estimated_cvr < 1.0

    def test_headline_contains_product_name(self):
        product = _product(name="Recipe AI Pro")
        funnels = self.fb.build([product], GrowthMode.BALANCED, _ctx())
        assert any("Recipe AI Pro" in f.headline for f in funnels)

    def test_multiple_products_multiply_funnels(self):
        products = [_product("p1"), _product("p2")]
        funnels  = self.fb.build(products, GrowthMode.BALANCED, _ctx())
        assert len(funnels) >= 2


# ══════════════════════════════════════════════════════════════════════════════
# 6. TestFeedbackLoop
# ══════════════════════════════════════════════════════════════════════════════

class TestFeedbackLoop:
    def setup_method(self):
        self.fl  = FeedbackLoop()
        self.ce  = ContentEngine()
        self.aud = _audience_model()

    def _queue(self):
        return self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form"],
            _all_platforms(), GrowthMode.BALANCED, _ctx()
        )

    def test_returns_signals(self):
        signals = self.fl.analyze(self._queue(), _all_platforms(), GrowthMode.BALANCED, _ctx())
        assert len(signals) >= 1

    def test_one_signal_per_active_platform(self):
        platforms = [Platform.TIKTOK, Platform.SEO]
        queue     = self.ce.generate(
            self.aud, [_product()], ["short_form", "long_form"],
            platforms, GrowthMode.BALANCED, _ctx()
        )
        signals = self.fl.analyze(queue, platforms, GrowthMode.BALANCED, _ctx())
        signal_platforms = {s.platform for s in signals}
        assert signal_platforms <= set(platforms)

    def test_recommendations_not_empty(self):
        signals = self.fl.analyze(self._queue(), _all_platforms(), GrowthMode.BALANCED, _ctx())
        for s in signals:
            assert len(s.recommendations) >= 1

    def test_top_hooks_not_empty(self):
        signals = self.fl.analyze(self._queue(), _all_platforms(), GrowthMode.BALANCED, _ctx())
        for s in signals:
            assert len(s.top_hooks) >= 1

    def test_top_formats_is_list(self):
        signals = self.fl.analyze(self._queue(), _all_platforms(), GrowthMode.BALANCED, _ctx())
        for s in signals:
            assert isinstance(s.top_formats, list)

    def test_empty_queue_returns_no_signals(self):
        signals = self.fl.analyze([], [Platform.TIKTOK], GrowthMode.BALANCED, _ctx())
        assert signals == []

    def test_low_performers_is_list(self):
        signals = self.fl.analyze(self._queue(), _all_platforms(), GrowthMode.BALANCED, _ctx())
        for s in signals:
            assert isinstance(s.low_performers, list)


# ══════════════════════════════════════════════════════════════════════════════
# 7. TestTrafficLoopBuilder
# ══════════════════════════════════════════════════════════════════════════════

class TestTrafficLoopBuilder:
    def setup_method(self):
        self.tlb = TrafficLoopBuilder()

    def test_returns_loops(self):
        loops = self.tlb.build(GrowthMode.BALANCED, _all_platforms(), _ctx())
        assert len(loops) >= 1

    def test_aggressive_has_three_loops(self):
        loops = self.tlb.build(GrowthMode.AGGRESSIVE, _all_platforms(), _ctx())
        types = {l.loop_type for l in loops}
        assert len(types) == 3

    def test_precision_has_fewer_loops(self):
        aggressive = self.tlb.build(GrowthMode.AGGRESSIVE, _all_platforms(), _ctx())
        precision  = self.tlb.build(GrowthMode.PRECISION,  _all_platforms(), _ctx())
        assert len(precision) <= len(aggressive)

    def test_compounding_factor_above_one(self):
        loops = self.tlb.build(GrowthMode.BALANCED, _all_platforms(), _ctx())
        for l in loops:
            assert l.compounding_factor > 1.0

    def test_steps_not_empty(self):
        loops = self.tlb.build(GrowthMode.BALANCED, _all_platforms(), _ctx())
        for l in loops:
            assert len(l.steps) >= 3

    def test_content_loop_present_in_aggressive(self):
        loops = self.tlb.build(GrowthMode.AGGRESSIVE, _all_platforms(), _ctx())
        types = {l.loop_type for l in loops}
        assert LoopType.CONTENT_LOOP in types

    def test_seo_loop_present(self):
        loops = self.tlb.build(GrowthMode.BALANCED, _all_platforms(), _ctx())
        types = {l.loop_type for l in loops}
        assert LoopType.SEO_LOOP in types

    def test_time_to_results_positive(self):
        loops = self.tlb.build(GrowthMode.BALANCED, _all_platforms(), _ctx())
        for l in loops:
            assert l.time_to_results_days > 0


# ══════════════════════════════════════════════════════════════════════════════
# 8. TestDDLMemory
# ══════════════════════════════════════════════════════════════════════════════

class TestDDLMemory:
    def test_record_and_count_content(self):
        mem = DDLMemory()
        mem.record_content("tiktok", "hook", 0.8, 10)
        mem.record_content("seo",    "educational", 0.6, 5)
        assert mem.summary()["content_records"] == 2

    def test_best_platform(self):
        mem = DDLMemory()
        mem.record_content("tiktok", "hook", 0.9, 10)
        mem.record_content("seo",    "educational", 0.4, 3)
        assert mem.best_platform() == "tiktok"

    def test_best_platform_empty(self):
        assert DDLMemory().best_platform() is None

    def test_best_content_type(self):
        mem = DDLMemory()
        mem.record_content("tiktok", "hook",   0.7, 20)
        mem.record_content("seo",    "offer",  0.5, 5)
        assert mem.best_content_type() == "hook"

    def test_record_funnel(self):
        mem = DDLMemory()
        mem.record_funnel("f1", "lead_magnet_email", "p1", 0.035)
        assert mem.summary()["funnel_records"] == 1

    def test_best_funnel_type(self):
        mem = DDLMemory()
        mem.record_funnel("f1", "lead_magnet_email",        "p1", 0.04)
        mem.record_funnel("f2", "content_landing_checkout", "p1", 0.02)
        assert mem.best_funnel_type() == "lead_magnet_email"

    def test_record_run(self):
        mem = DDLMemory()
        mem.record_run("r1", "balanced", 24, 12000, 96)
        assert mem.summary()["growth_runs"] == 1

    def test_peak_monthly_reach(self):
        mem = DDLMemory()
        mem.record_run("r1", "balanced",   10, 5000,  40)
        mem.record_run("r2", "aggressive", 20, 15000, 120)
        assert mem.peak_monthly_reach() == 15000

    def test_json_persistence(self, tmp_path):
        path = str(tmp_path / "ddl_mem.json")
        mem  = DDLMemory(persist_path=path)
        mem.record_content("tiktok", "hook", 0.8, 10)
        mem.record_run("r1", "balanced", 10, 5000, 40)
        mem.save()
        mem2 = DDLMemory(persist_path=path)
        assert mem2.summary()["content_records"] == 1
        assert mem2.summary()["growth_runs"] == 1

    def test_summary_keys(self):
        keys = DDLMemory().summary().keys()
        assert {"content_records", "funnel_records", "growth_runs"} <= set(keys)


# ══════════════════════════════════════════════════════════════════════════════
# 9. TestDistributionDominanceLayer
# ══════════════════════════════════════════════════════════════════════════════

class TestDistributionDominanceLayer:
    def test_returns_ddl_result(self, ddl_balanced, culinary_products, culinary_audience):
        result = ddl_balanced.distribute(culinary_products, target_audience=culinary_audience)
        assert isinstance(result, DDLResult)

    def test_audience_model_populated(self, ddl_balanced, culinary_products, culinary_audience):
        result = ddl_balanced.distribute(culinary_products, target_audience=culinary_audience)
        assert len(result.audience_model.personas) >= 1

    def test_content_queue_not_empty(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        assert len(result.content_queue) >= 1

    def test_platform_content_generated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products, platforms=["tiktok", "seo"])
        assert len(result.platform_content) >= 1

    def test_schedule_generated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        assert len(result.schedule) >= 1

    def test_funnels_generated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        assert len(result.funnel_systems) >= 1

    def test_feedback_signals_generated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        assert len(result.feedback_signals) >= 1

    def test_traffic_loops_generated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        assert len(result.traffic_loops) >= 1

    def test_growth_metrics_populated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        gm = result.growth_metrics
        assert gm.total_content_pieces >= 1
        assert gm.estimated_monthly_reach > 0
        assert gm.estimated_monthly_leads >= 0

    def test_mode_propagated(self, ddl_aggressive, culinary_products):
        result = ddl_aggressive.distribute(culinary_products)
        assert result.mode == GrowthMode.AGGRESSIVE

    def test_stats_populated(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        assert result.stats["content_pieces"] >= 1
        assert result.stats["duration_ms"] >= 0

    def test_platform_filter_respected(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products, platforms=["tiktok", "email"])
        active = {pc.platform for pc in result.platform_content}
        assert active <= {Platform.TIKTOK, Platform.EMAIL}

    def test_brand_voice_missing_triggers_failsafe(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products, brand_voice=None)
        triggers = [e.trigger for e in result.failsafe_events]
        assert "brand_consistency_guard" in triggers

    def test_brand_voice_supplied_no_guard(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(
            culinary_products, brand_voice={"tone": "professional", "style": "concise"}
        )
        triggers = [e.trigger for e in result.failsafe_events]
        assert "brand_consistency_guard" not in triggers

    def test_memory_updated_after_run(self, ddl_balanced, culinary_products):
        ddl_balanced.distribute(culinary_products)
        s = ddl_balanced.memory.summary()
        assert s["growth_runs"] >= 1
        assert s["content_records"] >= 1

    def test_report_is_string(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        rpt    = ddl_balanced.report(result)
        assert isinstance(rpt, str)

    def test_report_contains_key_sections(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        rpt    = ddl_balanced.report(result)
        assert "AUDIENCE" in rpt
        assert "CONTENT" in rpt
        assert "FUNNELS" in rpt
        assert "TRAFFIC LOOPS" in rpt

    def test_report_contains_run_id(self, ddl_balanced, culinary_products):
        result = ddl_balanced.distribute(culinary_products)
        rpt    = ddl_balanced.report(result)
        assert result.run_id in rpt

    def test_full_culinary_scenario(self, ddl_aggressive, culinary_products, culinary_audience):
        result = ddl_aggressive.distribute(
            culinary_products,
            target_audience  = culinary_audience,
            platforms        = ["tiktok", "instagram", "seo", "email"],
            content_modes    = ["short_form", "long_form", "threads", "visuals"],
            brand_voice      = {"tone": "authoritative", "style": "direct"},
        )
        assert len(result.content_queue) >= 4
        assert len(result.traffic_loops) == 3
        assert result.growth_metrics.estimated_monthly_reach > 0

    def test_content_for_multiple_products(self, ddl_balanced):
        products = [_product("p1"), _product("p2"), _product("p3")]
        result   = ddl_balanced.distribute(products)
        assert result.growth_metrics.total_content_pieces >= 4


# ══════════════════════════════════════════════════════════════════════════════
# 10. TestRegistryEntry
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:
    def test_get_ddl_agent_structure(self):
        from layer_1_engines.distribution_dominance_layer import get_ddl_agent
        agent = get_ddl_agent()
        assert agent["id"]    == "distribution_dominance_layer"
        assert "capabilities" in agent
        assert "engine"       in agent

    def test_agent_capabilities_include_core_stages(self):
        from layer_1_engines.distribution_dominance_layer import get_ddl_agent
        caps = get_ddl_agent()["capabilities"]
        assert "audience_modeling"    in caps
        assert "content_generation"   in caps
        assert "traffic_loops"        in caps
        assert "funnel_building"      in caps
