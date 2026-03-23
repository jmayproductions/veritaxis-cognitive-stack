"""
Content Engine — Stage 2.

Generates content pieces at scale across all four content types:
  hook | educational | proof | offer
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Tuple

from ..models import (
    AudienceModel, ContentFormat, ContentPiece, ContentType, GrowthMode, Platform,
)


def _get(obj: Any, key: str, default: Any = "") -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


# Volume per mode (content pieces per product × per persona)
_VOLUME: Dict[GrowthMode, int] = {
    GrowthMode.AGGRESSIVE: 4,
    GrowthMode.BALANCED:   2,
    GrowthMode.PRECISION:  1,
}

# Default format per content type
_DEFAULT_FORMAT: Dict[ContentType, ContentFormat] = {
    ContentType.HOOK:        ContentFormat.SHORT_VIDEO_SCRIPT,
    ContentType.EDUCATIONAL: ContentFormat.BLOG_POST,
    ContentType.PROOF:       ContentFormat.CAROUSEL,
    ContentType.OFFER:       ContentFormat.TWEET_THREAD,
}

_CONTENT_MODE_FORMATS: Dict[str, ContentFormat] = {
    "short_form": ContentFormat.SHORT_VIDEO_SCRIPT,
    "long_form":  ContentFormat.BLOG_POST,
    "threads":    ContentFormat.TWEET_THREAD,
    "visuals":    ContentFormat.CAROUSEL,
}

_BODY_TEMPLATES: Dict[ContentType, str] = {
    ContentType.HOOK: (
        "[HOOK] {hook}\n\n"
        "Here is what most {role}s get wrong about {domain}:\n\n"
        "They try to solve {pain} manually.\n\n"
        "The fix? {product_name} handles it automatically.\n\n"
        "[REVEAL] {use_case}"
    ),
    ContentType.EDUCATIONAL: (
        "The {domain} problem nobody talks about:\n\n"
        "{pain}\n\n"
        "Here is a {n}-step framework to solve it:\n\n"
        "Step 1: Identify the root cause — usually {pain}\n"
        "Step 2: Automate the repetitive parts with {product_name}\n"
        "Step 3: Measure results and iterate weekly\n"
        "Step 4: Scale what works, cut what does not\n\n"
        "The result? {desire}"
    ),
    ContentType.PROOF: (
        "BEFORE: Struggling with {pain} every day.\n\n"
        "AFTER: {desire} — using {product_name}.\n\n"
        "The {role} who went from chaos to clarity.\n\n"
        "What changed: {use_case}.\n\n"
        "Time to results: under 30 days."
    ),
    ContentType.OFFER: (
        "Introducing {product_name}.\n\n"
        "Built for {target_user} who are tired of {pain}.\n\n"
        "What you get:\n"
        "✓ {use_case}\n"
        "✓ Automated from day one\n"
        "✓ No technical setup required\n\n"
        "The {role}s who use this stop losing revenue to {pain}.\n\n"
        "{cta}"
    ),
}

_CTA_BY_TYPE: Dict[ContentType, str] = {
    ContentType.HOOK:        "Follow for the full breakdown →",
    ContentType.EDUCATIONAL: "Save this post. You will need it. →",
    ContentType.PROOF:       "Link in bio — try it free today →",
    ContentType.OFFER:       "Get access now — link below →",
}

_REACH_BY_TYPE: Dict[ContentType, float] = {
    ContentType.HOOK:        0.8,
    ContentType.EDUCATIONAL: 0.6,
    ContentType.PROOF:       0.5,
    ContentType.OFFER:       0.4,
}


class ContentEngine:
    """Generate a full content queue from audience model and products."""

    def generate(
        self,
        audience: AudienceModel,
        products: List[Any],
        content_modes: List[str],
        platforms: List[Platform],
        mode: GrowthMode,
        context: Dict[str, Any],
    ) -> List[ContentPiece]:
        volume  = _VOLUME.get(mode, 2)
        formats = self._parse_formats(content_modes)
        domain  = context.get("domain", "general")
        pieces:  List[ContentPiece] = []

        for product in products:
            prod_name   = _get(product, "name", "Product")
            target_user = _get(product, "target_user", "professionals")
            use_case    = _get(product, "use_case",    "automate your workflow")

            for persona in audience.personas[:volume]:
                pain    = persona.pain_points[0] if persona.pain_points else "inefficiency"
                desire  = persona.desires[0]     if persona.desires     else "growth"
                hook_obj = next(
                    (h for h in audience.content_hooks if h.target_persona == persona.persona_id),
                    audience.content_hooks[0] if audience.content_hooks else None,
                )
                hook_text = hook_obj.text if hook_obj else f"Are you a {persona.role} struggling with {pain}?"

                for ctype in ContentType:
                    fmt      = formats.get(ctype, _DEFAULT_FORMAT[ctype])
                    platform = self._pick_platform(ctype, persona.platforms, platforms)
                    body     = self._render_body(ctype, {
                        "hook":         hook_text,
                        "role":         persona.role,
                        "domain":       domain,
                        "pain":         pain,
                        "desire":       desire,
                        "product_name": prod_name,
                        "target_user":  target_user,
                        "use_case":     use_case,
                        "n":            "4",
                        "cta":          _CTA_BY_TYPE[ctype],
                    })
                    pieces.append(ContentPiece(
                        content_id      = str(uuid.uuid4())[:8],
                        content_type    = ctype,
                        format          = fmt,
                        platform        = platform,
                        hook            = hook_text,
                        body            = body,
                        cta             = _CTA_BY_TYPE[ctype],
                        persona_id      = persona.persona_id,
                        estimated_reach = _REACH_BY_TYPE[ctype],
                        metadata        = {
                            "product_id": _get(product, "product_id", ""),
                            "domain":     domain,
                        },
                    ))

        return pieces

    # ── private ────────────────────────────────────────────────────────────────

    def _parse_formats(self, content_modes: List[str]) -> Dict[ContentType, ContentFormat]:
        mode_to_format = {
            "short_form": (ContentType.HOOK,        ContentFormat.SHORT_VIDEO_SCRIPT),
            "long_form":  (ContentType.EDUCATIONAL, ContentFormat.BLOG_POST),
            "threads":    (ContentType.OFFER,       ContentFormat.TWEET_THREAD),
            "visuals":    (ContentType.PROOF,       ContentFormat.CAROUSEL),
        }
        result = dict(_DEFAULT_FORMAT)   # start from defaults
        for mode_str in content_modes:
            if mode_str in mode_to_format:
                ctype, fmt = mode_to_format[mode_str]
                result[ctype] = fmt
        return result

    def _pick_platform(
        self,
        ctype: ContentType,
        persona_platforms: List[Platform],
        allowed: List[Platform],
    ) -> Platform:
        preferred = {
            ContentType.HOOK:        [Platform.TIKTOK,   Platform.INSTAGRAM],
            ContentType.EDUCATIONAL: [Platform.SEO,      Platform.YOUTUBE],
            ContentType.PROOF:       [Platform.INSTAGRAM, Platform.TWITTER],
            ContentType.OFFER:       [Platform.EMAIL,    Platform.TWITTER],
        }.get(ctype, [Platform.TWITTER])

        for p in preferred:
            if p in allowed and p in persona_platforms:
                return p
        for p in preferred:
            if p in allowed:
                return p
        return allowed[0] if allowed else Platform.TWITTER

    def _render_body(self, ctype: ContentType, ctx: Dict[str, str]) -> str:
        template = _BODY_TEMPLATES.get(ctype, "{hook}\n\n{use_case}")
        try:
            return template.format(**ctx)
        except KeyError:
            return template
