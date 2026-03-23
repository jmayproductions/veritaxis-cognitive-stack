"""
Models for Monetization Engine Layer (MEL v1.0).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class MonetizationMode(str, Enum):
    SUBSCRIPTION = "subscription"
    ONE_TIME     = "one_time"
    LICENSING    = "licensing"
    HYBRID       = "hybrid"


class MELMode(str, Enum):
    FAST_CASH = "fast_cash"
    SCALABLE  = "scalable"
    HYBRID    = "hybrid"


class ProductType(str, Enum):
    SAAS_FEATURE      = "saas_feature"
    DIGITAL_DOWNLOAD  = "digital_download"
    API_SERVICE       = "api_service"
    AGENT_PACK        = "agent_pack"
    CONSULTING_OFFER  = "consulting_offer"


class DistributionChannel(str, Enum):
    STRIPE       = "stripe"
    GUMROAD      = "gumroad"
    WEB_APP      = "web_app"
    SOCIAL_FUNNEL = "social_funnel"


class PricingStrategy(str, Enum):
    TIERED      = "tiered"
    USAGE_BASED = "usage_based"
    VALUE_BASED = "value_based"


class AssetType(str, Enum):
    LANDING_PAGE        = "landing_page"
    PRODUCT_DESCRIPTION = "product_description"
    AD_CREATIVE         = "ad_creative"
    SALES_SCRIPT        = "sales_script"
    PDF_DELIVERABLE     = "pdf_deliverable"


@dataclass
class ValueUnit:
    unit_id:         str
    name:            str
    category:        str          # tool | knowledge_system | workflow | asset
    description:     str
    estimated_value: float        # 0.0 – 1.0
    source:          str
    tags:            List[str]            = field(default_factory=list)
    metadata:        Dict[str, Any]       = field(default_factory=dict)


@dataclass
class ProductDefinition:
    product_id:       str
    name:             str
    product_type:     ProductType
    description:      str
    target_user:      str
    use_case:         str
    value_units:      List[str]           # unit_ids
    scope:            str                 # narrow | broad
    build_complexity: float               # 0.0 – 1.0
    market_fit_score: float               # 0.0 – 1.0
    metadata:         Dict[str, Any]      = field(default_factory=dict)


@dataclass
class PricingTier:
    name:     str
    price:    float
    billing:  str
    features: List[str]
    limits:   Dict[str, Any] = field(default_factory=dict)


@dataclass
class PricingModel:
    model_id:          str
    product_id:        str
    strategy:          PricingStrategy
    tiers:             List[PricingTier]
    recommended_entry: str
    rationale:         str
    estimated_arpu:    float


@dataclass
class OfferComponent:
    component_type: str   # core | bonus | guarantee | urgency
    name:           str
    description:    str
    value_add:      str


@dataclass
class OfferStack:
    offer_id:      str
    product_id:    str
    core:          OfferComponent
    bonuses:       List[OfferComponent]
    guarantee:     Optional[OfferComponent]
    urgency:       Optional[OfferComponent]
    headline:      str
    sub_headline:  str
    clarity_score: float


@dataclass
class DeploymentAsset:
    asset_id:   str
    asset_type: AssetType
    product_id: str
    content:    str
    metadata:   Dict[str, Any] = field(default_factory=dict)


@dataclass
class DistributionRoute:
    route_id:         str
    product_id:       str
    channel:          DistributionChannel
    rationale:        str
    setup_complexity: float
    expected_reach:   str     # low | medium | high
    recommended:      bool


@dataclass
class RevenueScenario:
    label:            str     # pessimistic | realistic | optimistic
    monthly_visitors: int
    conversion_rate:  float
    arpu:             float
    monthly_revenue:  float
    annual_revenue:   float


@dataclass
class RevenueProjection:
    projection_id:       str
    product_id:          str
    scenarios:           List[RevenueScenario]
    break_even_months:   float
    recommended_scenario: str


@dataclass
class FailSafeEvent:
    trigger:    str
    action:     str
    description: str
    product_id: str = ""


@dataclass
class MELResult:
    run_id:              str
    mode:                MELMode
    monetization_mode:   MonetizationMode
    value_units:         List[ValueUnit]
    product_definitions: List[ProductDefinition]
    pricing_models:      List[PricingModel]
    offer_stacks:        List[OfferStack]
    deployment_assets:   List[DeploymentAsset]
    distribution_routes: List[DistributionRoute]
    revenue_projections: List[RevenueProjection]
    failsafe_events:     List[FailSafeEvent]
    stats:               Dict[str, Any]
