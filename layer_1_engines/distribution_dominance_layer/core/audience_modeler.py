"""
Audience Modeler — Stage 1.

Builds audience personas, pain points, desires, and scroll-stopping hooks
from product definitions and target_audience context.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import AudienceModel, ContentHook, Persona, Platform


def _get(obj: Any, key: str, default: Any = "") -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


# ── domain-aware templates ─────────────────────────────────────────────────────

_DOMAIN_PAIN_POINTS: Dict[str, List[str]] = {
    "culinary":   ["losing money on food waste",   "inconsistent recipes",  "slow kitchen operations", "poor inventory management"],
    "saas":       ["manual repetitive tasks",       "scaling bottlenecks",   "high customer churn",     "slow onboarding"],
    "finance":    ["missed revenue opportunities",  "manual reporting",      "compliance risk",          "forecasting errors"],
    "marketing":  ["low conversion rates",          "content bottlenecks",   "poor attribution",         "rising ad costs"],
    "legal":      ["document review burden",        "compliance gaps",       "slow research",            "billing inefficiency"],
    "research":   ["slow data synthesis",           "information overload",  "poor source tracking",     "collaboration gaps"],
    "general":    ["manual repetitive work",        "slow growth",           "poor visibility",          "missed opportunities"],
}

_DOMAIN_DESIRES: Dict[str, List[str]] = {
    "culinary":   ["consistent 5-star results",    "automated inventory",   "scale without hiring",    "data-driven menus"],
    "saas":       ["10x faster workflows",         "zero churn",            "self-serve onboarding",   "predictable ARR"],
    "finance":    ["real-time visibility",         "automated compliance",  "accurate forecasts",      "revenue growth"],
    "marketing":  ["viral content at scale",       "high ROI campaigns",    "automated attribution",   "lower CAC"],
    "legal":      ["faster document review",       "full compliance",       "smart research",          "automated billing"],
    "research":   ["instant synthesis",            "clear attribution",     "seamless collaboration",  "deeper insights"],
    "general":    ["automated systems",            "predictable revenue",   "less manual work",        "scale easily"],
}

_PERSONA_ROLES: Dict[str, List[str]] = {
    "culinary":   ["Head Chef", "Restaurant Owner", "Food Business Founder"],
    "saas":       ["SaaS Founder", "Product Manager", "Growth Lead"],
    "finance":    ["CFO", "Finance Analyst", "Revenue Operations Lead"],
    "marketing":  ["CMO", "Content Strategist", "Growth Marketer"],
    "legal":      ["General Counsel", "Legal Ops Manager", "Associate Attorney"],
    "research":   ["Research Lead", "Data Scientist", "Knowledge Manager"],
    "general":    ["Business Owner", "Operator", "Team Lead"],
}

_HOOK_TEMPLATES = [
    ("{role}s: are you still doing {pain} manually?",                   "question"),
    ("Most {role}s lose revenue because of {pain}. Here is the fix.",   "statement"),
    ("80% of {role}s fail at {pain} — this is why.",                    "statistic"),
    ("{pain} is the #1 silent killer for {role}s. Thread.",             "controversy"),
    ("We turned {pain} into an automated system. Here is how.",         "statement"),
    ("The {domain} industry does not want you to know this about {pain}.", "controversy"),
    ("What if you could eliminate {pain} in under 30 minutes?",         "question"),
    ("Here is the {domain} framework that fixed {pain} for 500+ teams.", "statistic"),
]

_PLATFORM_AFFINITIES: Dict[str, List[Platform]] = {
    "culinary":   [Platform.TIKTOK,   Platform.INSTAGRAM, Platform.YOUTUBE],
    "saas":       [Platform.TWITTER,  Platform.SEO,       Platform.EMAIL],
    "finance":    [Platform.TWITTER,  Platform.SEO,       Platform.EMAIL],
    "marketing":  [Platform.TWITTER,  Platform.INSTAGRAM, Platform.TIKTOK],
    "legal":      [Platform.SEO,      Platform.EMAIL,     Platform.TWITTER],
    "research":   [Platform.SEO,      Platform.TWITTER,   Platform.EMAIL],
    "general":    [Platform.TIKTOK,   Platform.SEO,       Platform.EMAIL],
}


class AudienceModeler:
    """Build an audience model from product list and context."""

    def model(
        self,
        products: List[Any],
        target_audience: Dict[str, Any],
        context: Dict[str, Any],
    ) -> AudienceModel:
        domain = context.get("domain", target_audience.get("niche", "general"))
        domain_key = self._match_domain(domain)

        pain_points = list(_DOMAIN_PAIN_POINTS.get(domain_key, _DOMAIN_PAIN_POINTS["general"]))
        desires     = list(_DOMAIN_DESIRES.get(domain_key, _DOMAIN_DESIRES["general"]))
        roles       = _PERSONA_ROLES.get(domain_key, _PERSONA_ROLES["general"])
        platforms   = _PLATFORM_AFFINITIES.get(domain_key, _PLATFORM_AFFINITIES["general"])

        # Override with explicit target_audience fields
        pain_points = list(target_audience.get("pain_points", pain_points))
        desires     = list(target_audience.get("desires",     desires))

        personas = self._build_personas(roles, pain_points, desires, platforms)
        hooks    = self._build_hooks(personas, pain_points, domain)

        return AudienceModel(
            personas      = personas,
            pain_points   = pain_points[:6],
            desires       = desires[:6],
            content_hooks = hooks,
        )

    # ── private ────────────────────────────────────────────────────────────────

    def _match_domain(self, domain: str) -> str:
        domain_lower = domain.lower()
        for key in _DOMAIN_PAIN_POINTS:
            if key in domain_lower:
                return key
        return "general"

    def _build_personas(
        self,
        roles: List[str],
        pain_points: List[str],
        desires: List[str],
        platforms: List[Platform],
    ) -> List[Persona]:
        personas: List[Persona] = []
        for i, role in enumerate(roles[:3]):
            personas.append(Persona(
                persona_id  = str(uuid.uuid4())[:8],
                name        = f"The {role}",
                role        = role,
                pain_points = pain_points[: 3],
                desires     = desires[: 3],
                platforms   = platforms[:3],
                demographics = {"seniority": "mid-senior", "company_size": "SMB"},
            ))
        return personas

    def _build_hooks(
        self,
        personas: List[Persona],
        pain_points: List[str],
        domain: str,
    ) -> List[ContentHook]:
        hooks: List[ContentHook] = []
        for i, (template, hook_type) in enumerate(_HOOK_TEMPLATES):
            persona = personas[i % len(personas)]
            pain    = pain_points[i % len(pain_points)] if pain_points else "inefficiency"
            text    = template.format(
                role   = persona.role,
                pain   = pain,
                domain = domain,
            )
            hooks.append(ContentHook(
                hook_id        = str(uuid.uuid4())[:8],
                text           = text,
                hook_type      = hook_type,
                target_persona = persona.persona_id,
            ))
        return hooks
