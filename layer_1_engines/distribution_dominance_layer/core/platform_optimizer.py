"""
Platform Optimizer — Stage 3.

Adapts content to each platform's native format, voice, and algorithm requirements.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..models import ContentPiece, GrowthMode, Platform, PlatformContent


_PLATFORM_STRATEGY: Dict[Platform, str] = {
    Platform.TIKTOK:    "Fast hook, visual punch, trending audio, < 60s",
    Platform.INSTAGRAM: "High-quality visual, carousel storytelling, hashtag amplification",
    Platform.YOUTUBE:   "SEO-optimised title, long-form value, strong thumbnail CTA",
    Platform.TWITTER:   "Thread logic, controversial opener, engagement bait at end",
    Platform.SEO:       "Keyword-targeted, authoritative long-form, internal linking",
    Platform.EMAIL:     "Personalised subject, value-first body, single clear CTA",
}

_POSTING_CADENCE: Dict[GrowthMode, Dict[Platform, str]] = {
    GrowthMode.AGGRESSIVE: {
        Platform.TIKTOK:    "3x/day",
        Platform.INSTAGRAM: "2x/day",
        Platform.YOUTUBE:   "3x/week",
        Platform.TWITTER:   "5x/day",
        Platform.SEO:       "5x/week",
        Platform.EMAIL:     "3x/week",
    },
    GrowthMode.BALANCED: {
        Platform.TIKTOK:    "1x/day",
        Platform.INSTAGRAM: "1x/day",
        Platform.YOUTUBE:   "2x/week",
        Platform.TWITTER:   "3x/day",
        Platform.SEO:       "3x/week",
        Platform.EMAIL:     "2x/week",
    },
    GrowthMode.PRECISION: {
        Platform.TIKTOK:    "3x/week",
        Platform.INSTAGRAM: "3x/week",
        Platform.YOUTUBE:   "1x/week",
        Platform.TWITTER:   "1x/day",
        Platform.SEO:       "2x/week",
        Platform.EMAIL:     "1x/week",
    },
}

_PLATFORM_PREFIX: Dict[Platform, str] = {
    Platform.TIKTOK:    "[POV: {role}]\n[HOOK - 3s] {hook}\n\n",
    Platform.INSTAGRAM: "📸 {hook}\n\n",
    Platform.YOUTUBE:   "TITLE: How {role}s Fix {domain} Problems Fast\n\n[INTRO - 30s] {hook}\n\n",
    Platform.TWITTER:   "1/ {hook}\n\n",
    Platform.SEO:       "# {domain} Guide: {hook}\n\n**TL;DR:** {hook}\n\n",
    Platform.EMAIL:     "Subject: {hook}\n\nHi {role},\n\n",
}

_PLATFORM_SUFFIX: Dict[Platform, str] = {
    Platform.TIKTOK:    "\n\n#fyp #{domain} #{role}",
    Platform.INSTAGRAM: "\n\n#productivity #{domain}growth #entrepreneur",
    Platform.YOUTUBE:   "\n\n[SUBSCRIBE for weekly {domain} breakdowns]",
    Platform.TWITTER:   "\n\n12/ Follow for more {domain} playbooks.",
    Platform.SEO:       "\n\n## Next Steps\nReady to fix {pain}? [Try the tool free →]",
    Platform.EMAIL:     "\n\nTalk soon,\nThe {domain} Team\n\nP.S. {cta}",
}


class PlatformOptimizer:
    """Adapt content pieces to each target platform."""

    def optimize(
        self,
        content_queue: List[ContentPiece],
        platforms: List[Platform],
        mode: GrowthMode,
        context: Dict[str, Any],
    ) -> List[PlatformContent]:
        cadence_map  = _POSTING_CADENCE.get(mode, _POSTING_CADENCE[GrowthMode.BALANCED])
        domain       = context.get("domain", "general")
        by_platform: Dict[Platform, List[ContentPiece]] = {p: [] for p in platforms}

        for piece in content_queue:
            target = piece.platform if piece.platform in platforms else platforms[0]
            adapted = self._adapt(piece, target, domain)
            by_platform[target].append(adapted)

        results: List[PlatformContent] = []
        for platform in platforms:
            pieces = by_platform[platform]
            if not pieces:
                continue

            # Burnout guard: cap pieces per platform for precision mode
            if mode == GrowthMode.PRECISION and len(pieces) > 4:
                pieces = pieces[:4]

            results.append(PlatformContent(
                platform        = platform,
                content         = pieces,
                strategy        = _PLATFORM_STRATEGY.get(platform, "Publish consistently"),
                posting_cadence = cadence_map.get(platform, "1x/day"),
            ))

        return results

    # ── private ────────────────────────────────────────────────────────────────

    def _adapt(
        self,
        piece: ContentPiece,
        platform: Platform,
        domain: str,
    ) -> ContentPiece:
        ctx = {
            "hook":   piece.hook[:80],
            "domain": domain,
            "role":   piece.metadata.get("role", "professional"),
            "pain":   "inefficiency",
            "cta":    piece.cta,
        }

        prefix = _PLATFORM_PREFIX.get(platform, "")
        suffix = _PLATFORM_SUFFIX.get(platform, "")
        try:
            prefix = prefix.format(**ctx)
            suffix = suffix.format(**ctx)
        except KeyError:
            pass

        adapted_body = f"{prefix}{piece.body}{suffix}"

        from dataclasses import replace
        return ContentPiece(
            content_id      = piece.content_id,
            content_type    = piece.content_type,
            format          = piece.format,
            platform        = platform,
            hook            = piece.hook,
            body            = adapted_body,
            cta             = piece.cta,
            persona_id      = piece.persona_id,
            estimated_reach = piece.estimated_reach,
            metadata        = {**piece.metadata, "platform_adapted": True},
        )
