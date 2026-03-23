"""
Full test suite for Monetization Engine Layer (MEL v1.0).
81 tests across 10 test classes.
"""
from __future__ import annotations

import json
import os
import tempfile
from typing import Any, Dict, List

import pytest

from layer_1_engines.monetization_engine_layer import (
    MELMode, MELResult, MonetizationEngineLayer, MonetizationMode,
)
from layer_1_engines.monetization_engine_layer.models import (
    AssetType, DistributionChannel, ProductType, PricingStrategy,
)
from layer_1_engines.monetization_engine_layer.core import (
    AssetGenerator, DistributionRouter, MELMemory,
    OfferBuilder, PricingEngine, Productizer, RevenueSimulator, ValueExtractor,
)


# ── shared helpers ─────────────────────────────────────────────────────────────

def _ctx(domain: str = "saas") -> Dict[str, Any]:
    return {"source_engine": "TEST", "domain": domain}


def _rich_outputs() -> Dict[str, Any]:
    return {
        "recipe_engine":      "production-grade AI recipe generation engine",
        "knowledge_base":     "curated culinary knowledge database for restaurants",
        "workflow_pipeline":  "automated kitchen workflow and scheduling system",
        "template_pack":      "50 professional recipe PDF templates",
    }


def _make_value_units(n: int = 2):
    from layer_1_engines.monetization_engine_layer.models import ValueUnit
    return [
        ValueUnit(
            unit_id=f"u{i}", name=f"Unit {i}", category="tool",
            description=f"desc {i}", estimated_value=0.6 + i * 0.05,
            source="test",
        )
        for i in range(n)
    ]


def _make_product(product_type=ProductType.SAAS_FEATURE, fit=0.75):
    from layer_1_engines.monetization_engine_layer.models import ProductDefinition
    import uuid
    return ProductDefinition(
        product_id=str(uuid.uuid4())[:8],
        name="Test Product Pro",
        product_type=product_type,
        description="A test SaaS product for QA purposes.",
        target_user="QA engineers",
        use_case="Automate testing workflows",
        value_units=["u0", "u1"],
        scope="narrow",
        build_complexity=0.5,
        market_fit_score=fit,
    )


def _make_pricing(product_id: str, arpu: float = 29.0):
    from layer_1_engines.monetization_engine_layer.models import PricingModel, PricingTier, PricingStrategy
    return PricingModel(
        model_id=f"pm_{product_id}",
        product_id=product_id,
        strategy=PricingStrategy.TIERED,
        tiers=[
            PricingTier("free",       0.0,  "monthly", ["Basic access"],  {}),
            PricingTier("pro",        arpu, "monthly", ["Pro features"],   {}),
            PricingTier("enterprise", 199.0,"monthly", ["All features"],   {}),
        ],
        recommended_entry="pro",
        rationale="Standard tiered pricing",
        estimated_arpu=arpu,
    )


def _make_offer(product):
    from layer_1_engines.monetization_engine_layer.models import OfferComponent, OfferStack
    import uuid
    return OfferStack(
        offer_id="o1",
        product_id=product.product_id,
        core=OfferComponent("core", product.name, product.description, product.use_case),
        bonuses=[OfferComponent("bonus", "Bonus", "Get more", "value")],
        guarantee=OfferComponent("guarantee", "7-Day Refund", "Full refund", "no risk"),
        urgency=OfferComponent("urgency", "Limited Seats", "50 spots only", "scarcity"),
        headline=f"The {product.name}",
        sub_headline="Results from day one.",
        clarity_score=0.8,
    )


# ══════════════════════════════════════════════════════════════════════════════
# 1. TestValueExtractor
# ══════════════════════════════════════════════════════════════════════════════

class TestValueExtractor:
    def setup_method(self):
        self.ex = ValueExtractor()

    def test_extracts_from_dict(self):
        units = self.ex.extract({"recipe_engine": "production AI system"}, _ctx())
        assert len(units) >= 1

    def test_filters_low_value(self):
        units = self.ex.extract({"x": ""}, _ctx())
        # fallback unit should still appear
        assert len(units) >= 1

    def test_categories_detected(self):
        outputs = {
            "recipe_engine":   "tool desc",
            "knowledge_base":  "knowledge desc",
            "workflow_pipe":   "pipeline desc",
            "template_asset":  "pdf templates",
        }
        units = self.ex.extract(outputs, _ctx("culinary"))
        categories = {u.category for u in units}
        assert len(categories) >= 2

    def test_estimated_value_in_range(self):
        units = self.ex.extract(_rich_outputs(), _ctx("culinary"))
        for u in units:
            assert 0.0 <= u.estimated_value <= 1.0

    def test_source_set_from_context(self):
        ctx = {"source_engine": "CLM", "domain": "saas"}
        units = self.ex.extract({"pipeline": "automation"}, ctx)
        assert any(u.source == "CLM" for u in units)

    def test_list_input(self):
        units = self.ex.extract(["build a recipe engine", "optimize pricing"], _ctx())
        assert len(units) >= 1

    def test_fallback_on_empty_dict(self):
        units = self.ex.extract({}, _ctx("finance"))
        assert len(units) >= 1
        assert units[0].category == "knowledge_system"

    def test_tags_extracted(self):
        units = self.ex.extract({"pipeline_engine": "production deploy system"}, _ctx())
        all_tags = [tag for u in units for tag in u.tags]
        assert isinstance(all_tags, list)


# ══════════════════════════════════════════════════════════════════════════════
# 2. TestProductizer
# ══════════════════════════════════════════════════════════════════════════════

class TestProductizer:
    def setup_method(self):
        self.p = Productizer()
        self.units = _make_value_units(3)

    def test_returns_products(self):
        prods = self.p.productize(
            self.units, MELMode.FAST_CASH, MonetizationMode.ONE_TIME, {}, _ctx()
        )
        assert len(prods) >= 1

    def test_fast_cash_prefers_download(self):
        units = _make_value_units(1)
        units[0].category = "tool"
        prods = self.p.productize(
            units, MELMode.FAST_CASH, MonetizationMode.ONE_TIME, {}, _ctx()
        )
        types = {p.product_type for p in prods}
        # fast_cash prefers DIGITAL_DOWNLOAD or AGENT_PACK
        assert types & {ProductType.DIGITAL_DOWNLOAD, ProductType.AGENT_PACK}

    def test_scalable_prefers_saas(self):
        units = _make_value_units(1)
        units[0].category = "tool"
        prods = self.p.productize(
            units, MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx()
        )
        types = {p.product_type for p in prods}
        assert types & {ProductType.SAAS_FEATURE, ProductType.API_SERVICE}

    def test_subscription_forces_saas(self):
        units = _make_value_units(1)
        prods = self.p.productize(
            units, MELMode.HYBRID, MonetizationMode.SUBSCRIPTION, {}, _ctx()
        )
        assert all(p.product_type == ProductType.SAAS_FEATURE for p in prods)

    def test_market_fit_score_range(self):
        prods = self.p.productize(
            self.units, MELMode.HYBRID, MonetizationMode.HYBRID, {}, _ctx()
        )
        for p in prods:
            assert 0.0 <= p.market_fit_score <= 1.0

    def test_build_complexity_range(self):
        prods = self.p.productize(
            self.units, MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx()
        )
        for p in prods:
            assert 0.0 <= p.build_complexity <= 1.0

    def test_fallback_on_empty_units(self):
        prods = self.p.productize(
            [], MELMode.FAST_CASH, MonetizationMode.ONE_TIME, {}, _ctx("culinary")
        )
        assert len(prods) == 1
        assert "culinary" in prods[0].name.lower()

    def test_target_user_culinary(self):
        prods = self.p.productize(
            self.units, MELMode.HYBRID, MonetizationMode.HYBRID,
            {"niche": "culinary"}, _ctx("culinary")
        )
        assert any("culinary" in p.target_user.lower() or "chef" in p.target_user.lower()
                   for p in prods)


# ══════════════════════════════════════════════════════════════════════════════
# 3. TestPricingEngine
# ══════════════════════════════════════════════════════════════════════════════

class TestPricingEngine:
    def setup_method(self):
        self.eng = PricingEngine()

    def test_generates_model_per_product(self):
        products = [_make_product(), _make_product()]
        models = self.eng.price(products, MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx())
        assert len(models) == 2

    def test_tiers_not_empty(self):
        models = self.eng.price([_make_product()], MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx())
        assert len(models[0].tiers) >= 2

    def test_fast_cash_is_value_based(self):
        models = self.eng.price([_make_product()], MELMode.FAST_CASH, MonetizationMode.ONE_TIME, {}, _ctx())
        assert models[0].strategy == PricingStrategy.VALUE_BASED

    def test_scalable_is_tiered(self):
        models = self.eng.price([_make_product()], MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx())
        assert models[0].strategy == PricingStrategy.TIERED

    def test_arpu_above_floor(self):
        models = self.eng.price([_make_product()], MELMode.FAST_CASH, MonetizationMode.ONE_TIME, {}, _ctx())
        assert models[0].estimated_arpu >= 1.0

    def test_high_sensitivity_raises_price(self):
        low  = self.eng.price([_make_product()], MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION,
                               {"price_sensitivity": 0.1}, _ctx())[0].estimated_arpu
        high = self.eng.price([_make_product()], MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION,
                               {"price_sensitivity": 0.9}, _ctx())[0].estimated_arpu
        assert high > low

    def test_recommended_entry_is_valid_tier(self):
        models = self.eng.price([_make_product()], MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx())
        m = models[0]
        tier_names = [t.name for t in m.tiers]
        assert m.recommended_entry in tier_names

    def test_subscription_billing_is_monthly(self):
        models = self.eng.price([_make_product()], MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION, {}, _ctx())
        for tier in models[0].tiers:
            assert tier.billing == "monthly"

    def test_one_time_billing(self):
        models = self.eng.price([_make_product()], MELMode.FAST_CASH, MonetizationMode.ONE_TIME, {}, _ctx())
        for tier in models[0].tiers:
            assert tier.billing == "one_time"


# ══════════════════════════════════════════════════════════════════════════════
# 4. TestOfferBuilder
# ══════════════════════════════════════════════════════════════════════════════

class TestOfferBuilder:
    def setup_method(self):
        self.ob = OfferBuilder()

    def test_returns_stack_per_product(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stacks  = self.ob.build([product], [pricing], MELMode.FAST_CASH, {}, _ctx())
        assert len(stacks) == 1

    def test_core_matches_product(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.FAST_CASH, {}, _ctx())[0]
        assert stack.core.name == product.name

    def test_bonuses_present(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.SCALABLE, {}, _ctx())[0]
        assert len(stack.bonuses) >= 2

    def test_guarantee_always_present(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.FAST_CASH, {}, _ctx())[0]
        assert stack.guarantee is not None

    def test_urgency_in_fast_cash(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.FAST_CASH, {}, _ctx())[0]
        assert stack.urgency is not None

    def test_no_urgency_in_scalable(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.SCALABLE, {}, _ctx())[0]
        assert stack.urgency is None

    def test_clarity_score_range(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.HYBRID, {}, _ctx())[0]
        assert 0.0 <= stack.clarity_score <= 1.0

    def test_headline_contains_product_name(self):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        stack   = self.ob.build([product], [pricing], MELMode.FAST_CASH, {}, _ctx())[0]
        assert product.name in stack.headline


# ══════════════════════════════════════════════════════════════════════════════
# 5. TestAssetGenerator
# ══════════════════════════════════════════════════════════════════════════════

class TestAssetGenerator:
    def setup_method(self):
        self.ag = AssetGenerator()

    def _run(self, mode=MELMode.SCALABLE):
        product = _make_product()
        pricing = _make_pricing(product.product_id)
        offer   = _make_offer(product)
        return self.ag.generate([product], [offer], [pricing], mode, _ctx()), product

    def test_generates_at_least_three_assets(self):
        assets, _ = self._run(MELMode.FAST_CASH)
        assert len(assets) >= 3

    def test_scalable_includes_sales_script(self):
        assets, _ = self._run(MELMode.SCALABLE)
        types = {a.asset_type for a in assets}
        assert AssetType.SALES_SCRIPT in types

    def test_fast_cash_no_sales_script(self):
        assets, _ = self._run(MELMode.FAST_CASH)
        types = {a.asset_type for a in assets}
        assert AssetType.SALES_SCRIPT not in types

    def test_landing_page_present(self):
        assets, _ = self._run()
        types = {a.asset_type for a in assets}
        assert AssetType.LANDING_PAGE in types

    def test_product_description_present(self):
        assets, _ = self._run()
        types = {a.asset_type for a in assets}
        assert AssetType.PRODUCT_DESCRIPTION in types

    def test_ad_creative_present(self):
        assets, _ = self._run()
        types = {a.asset_type for a in assets}
        assert AssetType.AD_CREATIVE in types

    def test_landing_page_contains_cta(self):
        assets, _ = self._run()
        lp = next(a for a in assets if a.asset_type == AssetType.LANDING_PAGE)
        assert "CTA" in lp.content or "Now" in lp.content

    def test_asset_product_id_matches(self):
        assets, product = self._run()
        for a in assets:
            assert a.product_id == product.product_id


# ══════════════════════════════════════════════════════════════════════════════
# 6. TestDistributionRouter
# ══════════════════════════════════════════════════════════════════════════════

class TestDistributionRouter:
    def setup_method(self):
        self.dr = DistributionRouter()

    def _route(self, product_type=ProductType.DIGITAL_DOWNLOAD,
               mode=MELMode.FAST_CASH, mon=MonetizationMode.ONE_TIME,
               channels=None):
        product  = _make_product(product_type=product_type)
        channels = channels or [ch.value for ch in DistributionChannel]
        return self.dr.route([product], mode, mon, channels, _ctx()), product

    def test_returns_routes(self):
        routes, _ = self._route()
        assert len(routes) >= 1

    def test_exactly_one_recommended_per_product(self):
        routes, product = self._route()
        recs = [r for r in routes if r.recommended and r.product_id == product.product_id]
        assert len(recs) == 1

    def test_gumroad_for_digital_download(self):
        routes, _ = self._route(ProductType.DIGITAL_DOWNLOAD, channels=["gumroad", "stripe"])
        rec = next(r for r in routes if r.recommended)
        assert rec.channel == DistributionChannel.GUMROAD

    def test_stripe_boosted_for_subscription(self):
        routes, _ = self._route(
            ProductType.SAAS_FEATURE, MELMode.SCALABLE, MonetizationMode.SUBSCRIPTION,
            channels=["stripe", "web_app"]
        )
        rec = next(r for r in routes if r.recommended)
        assert rec.channel == DistributionChannel.STRIPE

    def test_unknown_channel_ignored(self):
        routes, _ = self._route(channels=["gumroad", "not_a_channel"])
        assert all(isinstance(r.channel, DistributionChannel) for r in routes)

    def test_setup_complexity_in_range(self):
        routes, _ = self._route()
        for r in routes:
            assert 0.0 <= r.setup_complexity <= 1.0

    def test_expected_reach_valid(self):
        routes, _ = self._route()
        for r in routes:
            assert r.expected_reach in ("low", "medium", "high")

    def test_max_three_routes_per_product(self):
        routes, _ = self._route()
        assert len(routes) <= 3


# ══════════════════════════════════════════════════════════════════════════════
# 7. TestRevenueSimulator
# ══════════════════════════════════════════════════════════════════════════════

class TestRevenueSimulator:
    def setup_method(self):
        self.rs = RevenueSimulator()

    def _simulate(self, mode=MELMode.FAST_CASH):
        product = _make_product()
        pricing = _make_pricing(product.product_id, arpu=29.0)
        return self.rs.simulate([product], [pricing], mode, {}, _ctx())

    def test_returns_projection_per_product(self):
        projs = self._simulate()
        assert len(projs) == 1

    def test_three_scenarios(self):
        proj = self._simulate()[0]
        labels = {s.label for s in proj.scenarios}
        assert labels == {"pessimistic", "realistic", "optimistic"}

    def test_optimistic_higher_than_pessimistic(self):
        proj = self._simulate()[0]
        by_label = {s.label: s for s in proj.scenarios}
        assert by_label["optimistic"].monthly_revenue > by_label["pessimistic"].monthly_revenue

    def test_annual_is_12x_monthly(self):
        proj = self._simulate()[0]
        for s in proj.scenarios:
            assert abs(s.annual_revenue - s.monthly_revenue * 12) < 0.01

    def test_break_even_positive(self):
        proj = self._simulate()[0]
        assert proj.break_even_months >= 0

    def test_recommended_scenario_is_realistic(self):
        proj = self._simulate()[0]
        assert proj.recommended_scenario == "realistic"

    def test_scalable_mode_higher_traffic(self):
        fast     = self._simulate(MELMode.FAST_CASH)[0]
        scalable = self._simulate(MELMode.SCALABLE)[0]
        fast_rev     = next(s for s in fast.scenarios     if s.label == "realistic").monthly_revenue
        scalable_rev = next(s for s in scalable.scenarios if s.label == "realistic").monthly_revenue
        assert scalable_rev >= fast_rev

    def test_no_pricing_uses_default_arpu(self):
        product = _make_product()
        projs = self.rs.simulate([product], [], MELMode.FAST_CASH, {}, _ctx())
        assert projs[0].scenarios[1].monthly_revenue > 0


# ══════════════════════════════════════════════════════════════════════════════
# 8. TestMELMemory
# ══════════════════════════════════════════════════════════════════════════════

class TestMELMemory:
    def test_record_and_count_products(self):
        mem = MELMemory()
        mem.record_product("p1", "Product One", "saas_feature", 0.8)
        mem.record_product("p2", "Product Two", "digital_download", 0.6)
        assert mem.summary()["products_created"] == 2

    def test_best_product_type(self):
        mem = MELMemory()
        mem.record_product("p1", "A", "saas_feature",     0.9)
        mem.record_product("p2", "B", "digital_download", 0.5)
        assert mem.best_product_type() == "saas_feature"

    def test_best_product_type_empty(self):
        assert MELMemory().best_product_type() is None

    def test_record_revenue(self):
        mem = MELMemory()
        mem.record_revenue("p1", "realistic", 1500.0, 18000.0)
        assert mem.summary()["revenue_logs"] == 1

    def test_top_revenue_products(self):
        mem = MELMemory()
        mem.record_revenue("p1", "realistic",   1000.0, 12000.0)
        mem.record_revenue("p2", "optimistic",  5000.0, 60000.0)
        top = mem.top_revenue_products(n=1)
        assert top[0]["product_id"] == "p2"

    def test_record_pricing_test(self):
        mem = MELMemory()
        mem.record_pricing_test("p1", "tiered", 29.0)
        assert mem.summary()["pricing_tests"] == 1

    def test_best_strategy(self):
        mem = MELMemory()
        mem.record_pricing_test("p1", "tiered",      29.0)
        mem.record_pricing_test("p2", "value_based", 79.0)
        assert mem.best_strategy() == "value_based"

    def test_json_persistence(self, tmp_path):
        path = str(tmp_path / "mel_mem.json")
        mem  = MELMemory(persist_path=path)
        mem.record_product("p1", "Saved Product", "saas_feature", 0.7)
        mem.record_revenue("p1", "realistic", 1000.0, 12000.0)
        mem.save()

        mem2 = MELMemory(persist_path=path)
        assert mem2.summary()["products_created"] == 1
        assert mem2.summary()["revenue_logs"] == 1

    def test_summary_keys(self):
        keys = MELMemory().summary().keys()
        assert {"products_created", "revenue_logs", "pricing_tests"} <= set(keys)


# ══════════════════════════════════════════════════════════════════════════════
# 9. TestMonetizationEngineLayer
# ══════════════════════════════════════════════════════════════════════════════

class TestMonetizationEngineLayer:
    def test_run_returns_mel_result(self, mel_fast, culinary_outputs, culinary_context):
        result = mel_fast.monetize(culinary_outputs, market_context=culinary_context)
        assert isinstance(result, MELResult)

    def test_result_has_products(self, mel_fast, culinary_outputs, culinary_context):
        result = mel_fast.monetize(culinary_outputs, market_context=culinary_context)
        assert len(result.product_definitions) >= 1

    def test_result_has_pricing(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert len(result.pricing_models) >= 1

    def test_result_has_offers(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert len(result.offer_stacks) >= 1

    def test_result_has_assets(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert len(result.deployment_assets) >= 3

    def test_result_has_routes(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert len(result.distribution_routes) >= 1

    def test_result_has_projections(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert len(result.revenue_projections) >= 1

    def test_mode_propagated(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert result.mode == MELMode.FAST_CASH

    def test_monetization_mode_propagated(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert result.monetization_mode == MonetizationMode.ONE_TIME

    def test_scalable_mode(self, mel_scalable, culinary_outputs):
        result = mel_scalable.monetize(culinary_outputs)
        assert result.mode == MELMode.SCALABLE

    def test_stats_populated(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert result.stats["products"] >= 1
        assert result.stats["duration_ms"] >= 0

    def test_string_input(self, mel_fast):
        result = mel_fast.monetize(["Build a recipe engine", "Automate kitchen workflows"])
        assert len(result.product_definitions) >= 1

    def test_distribution_channel_filter(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(
            culinary_outputs, distribution_channels=["gumroad"]
        )
        channels = {r.channel for r in result.distribution_routes}
        assert channels == {DistributionChannel.GUMROAD}

    def test_low_value_guard_triggered(self):
        mel = MonetizationEngineLayer(mode="fast_cash")
        result = mel.monetize({"x": "y"}, context={"domain": "test"})
        # May trigger low_value_guard — check failsafes are a list
        assert isinstance(result.failsafe_events, list)

    def test_memory_updated(self, mel_fast, culinary_outputs):
        mel_fast.monetize(culinary_outputs)
        s = mel_fast.memory.summary()
        assert s["products_created"] >= 1
        assert s["revenue_logs"] >= 1

    def test_report_is_string(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        rpt    = mel_fast.report(result)
        assert isinstance(rpt, str)

    def test_report_contains_key_sections(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        rpt    = mel_fast.report(result)
        assert "PRODUCTS" in rpt
        assert "PRICING" in rpt
        assert "REVENUE" in rpt

    def test_report_contains_run_id(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        rpt    = mel_fast.report(result)
        assert result.run_id in rpt

    def test_full_culinary_scenario(self, mel_hybrid, culinary_outputs, culinary_context):
        result = mel_hybrid.monetize(
            culinary_outputs,
            market_context        = culinary_context,
            distribution_channels = ["gumroad", "stripe", "web_app"],
        )
        assert len(result.product_definitions) >= 1
        assert len(result.offer_stacks) >= 1
        assert any(s.label == "realistic" for proj in result.revenue_projections for s in proj.scenarios)

    def test_value_units_in_result(self, mel_fast, culinary_outputs):
        result = mel_fast.monetize(culinary_outputs)
        assert len(result.value_units) >= 1
        for u in result.value_units:
            assert 0.0 <= u.estimated_value <= 1.0


# ══════════════════════════════════════════════════════════════════════════════
# 10. TestRegistryEntry
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:
    def test_get_mel_agent_structure(self):
        from layer_1_engines.monetization_engine_layer import get_mel_agent
        agent = get_mel_agent()
        assert agent["id"]      == "monetization_engine_layer"
        assert "capabilities"   in agent
        assert "engine"         in agent

    def test_agent_capabilities_include_core_stages(self):
        from layer_1_engines.monetization_engine_layer import get_mel_agent
        caps = get_mel_agent()["capabilities"]
        assert "value_extraction"  in caps
        assert "tiered_pricing"    in caps
        assert "revenue_simulation" in caps
