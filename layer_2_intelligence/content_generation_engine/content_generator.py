"""
Content Generation Engine
=========================

Takes a GodTierOrchestrator analysis payload (dict) + a plain-text title and
generates publication-ready content:

  * Tweet threads     — 5-tweet investigative thread
  * Blog posts        — Substack-ready Markdown
  * Executive briefs  — 400-500 word board-room summary

LLM routing mirrors agent_planning_service.py:
  - LLM_PROVIDER env var: "openai" | "anthropic" | "local"
  - Falls back to structured template output when LLM is unavailable.

All LLM calls are synchronous (for run_in_executor compatibility).
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger("veritaxis.content_generator")

# ---------------------------------------------------------------------------
# LLM bootstrap  (mirrors agent_planning_service.py)
# ---------------------------------------------------------------------------

LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4")
LLM_AVAILABLE: bool = False

_anthropic_client: Optional[Any] = None

try:
    if LLM_PROVIDER == "openai" and OPENAI_API_KEY:
        import openai as _openai_mod  # noqa: F401
        _openai_mod.api_key = OPENAI_API_KEY
        LLM_AVAILABLE = True
        logger.info("[ContentGen] OpenAI provider ready (model=%s)", LLM_MODEL)
    elif LLM_PROVIDER == "anthropic" and ANTHROPIC_API_KEY:
        import anthropic as _anthropic_mod
        _anthropic_client = _anthropic_mod.Anthropic(api_key=ANTHROPIC_API_KEY)
        LLM_AVAILABLE = True
        logger.info("[ContentGen] Anthropic provider ready (model=%s)", LLM_MODEL)
    else:
        logger.warning(
            "[ContentGen] LLM provider '%s' not configured or API key missing — "
            "falling back to template output",
            LLM_PROVIDER,
        )
except ImportError as exc:
    logger.warning("[ContentGen] LLM client library unavailable: %s — using template fallback", exc)

# ---------------------------------------------------------------------------
# Prose styles (graceful import)
# ---------------------------------------------------------------------------

try:
    from backend.services.intelligence.prose_styles import get_system_prompt
except ImportError:
    def get_system_prompt(style: str) -> str:  # type: ignore[misc]
        return (
            "You are a forensic intelligence analyst and journalist. "
            "Be precise, evidence-based, and structured."
        )

# ---------------------------------------------------------------------------
# Low-level LLM call
# ---------------------------------------------------------------------------


def _call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 1500) -> Optional[str]:
    """
    Synchronous LLM gateway.  Returns None if LLM is unavailable or errors.
    Designed to be called inside run_in_executor() from async contexts.
    """
    if not LLM_AVAILABLE:
        return None

    try:
        if LLM_PROVIDER == "openai":
            import openai
            # Support both legacy (<1.0) and modern (>=1.0) openai SDK
            if hasattr(openai, "ChatCompletion"):
                resp = openai.ChatCompletion.create(
                    model=LLM_MODEL,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.7,
                )
                return resp.choices[0].message.content.strip()
            else:
                # openai >= 1.0 client-based API
                client = openai.OpenAI(api_key=OPENAI_API_KEY)
                resp = client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.7,
                )
                return resp.choices[0].message.content.strip()

        elif LLM_PROVIDER == "anthropic" and _anthropic_client is not None:
            msg = _anthropic_client.messages.create(
                model=LLM_MODEL,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return msg.content[0].text.strip()

    except Exception as exc:
        logger.error("[ContentGen] LLM call failed: %s", exc)

    return None


# ---------------------------------------------------------------------------
# Prompt builders
# ---------------------------------------------------------------------------


def _build_tweet_prompt(analysis: Dict[str, Any], title: str) -> str:
    agg = analysis.get("aggregate_assessment", {})
    fallax = analysis.get("fallaxcore", {})
    bias = analysis.get("biascheck", {})
    issues = agg.get("total_issues_found", 0)
    band = agg.get("integrity_band", "unknown")
    fallacies = ", ".join(fallax.get("fallacies_detected", [])[:3]) or "none detected"
    bias_score = bias.get("bias_score", "N/A")

    return (
        f"Article/Content Title: {title}\n\n"
        f"Integrity Band: {band}  |  Issues Found: {issues}\n"
        f"Top Fallacies: {fallacies}\n"
        f"Bias Score: {bias_score}\n\n"
        "Generate a 5-tweet investigative thread summarising this forensic analysis.\n"
        "Format: number each tweet 1/5 through 5/5, one per line.\n"
        "Each tweet must be under 280 characters.\n"
        "Add relevant hashtags (#MediaLiteracy #Disinformation etc.) only on the final tweet.\n"
        "Base ALL findings strictly on the data above — never invent facts or quotes."
    )


def _build_blog_prompt(analysis: Dict[str, Any], title: str) -> str:
    agg = analysis.get("aggregate_assessment", {})
    fallax = analysis.get("fallaxcore", {})
    bias = analysis.get("biascheck", {})
    culturaxis = analysis.get("culturaxis", {})

    payload_snippet = json.dumps(
        {
            "aggregate_assessment": agg,
            "fallaxcore": fallax,
            "biascheck": bias,
            "culturaxis": culturaxis,
        },
        indent=2,
        default=str,
    )

    return (
        f"Article/Content Title: {title}\n\n"
        f"ANALYSIS PAYLOAD:\n{payload_snippet}\n\n"
        "Write a Substack-ready forensic analysis blog post in Markdown.\n"
        "Required structure (use ## headings):\n"
        "  ## TL;DR\n"
        "  ## What Was Claimed\n"
        "  ## What the Analysis Found\n"
        "  ## Fallacy Breakdown\n"
        "  ## Bias & Framing Assessment\n"
        "  ## Verdict\n\n"
        "Do not fabricate information. Base everything strictly on the provided analysis data.\n"
        "Aim for 600-900 words total."
    )


def _build_brief_prompt(analysis: Dict[str, Any], title: str) -> str:
    agg = analysis.get("aggregate_assessment", {})

    return (
        f"Article/Content Title: {title}\n\n"
        f"AGGREGATE ASSESSMENT:\n{json.dumps(agg, indent=2, default=str)}\n\n"
        "Write a 400-500 word executive intelligence brief in Markdown.\n"
        "Required structure:\n"
        "  **Situation** — what the content is and where it appeared\n"
        "  **Key Findings** — top 3 integrity issues\n"
        "  **Risk Assessment** — integrity band + escalation risk\n"
        "  **Recommended Actions** — 2-3 concrete next steps\n\n"
        "Tone: concise, direct, board-room ready. No jargon. Factual only."
    )


# ---------------------------------------------------------------------------
# Content Generator
# ---------------------------------------------------------------------------


class ContentGenerator:
    """
    LLM-powered output layer for Veritaxis analysis results.

    All methods are synchronous and safe to call inside run_in_executor().
    Each falls back to structured template output when LLM is unavailable.
    """

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate_tweet_thread(self, analysis: Dict[str, Any], title: str) -> List[str]:
        """
        Generate a 5-tweet investigative thread.
        Returns a list of tweet strings (numbered 1/5 … 5/5).
        """
        system = (
            "You are a forensic intelligence analyst and veteran investigative journalist.\n"
            "You publish evidence-based Twitter threads. Never speculate beyond the data."
        )
        raw = _call_llm(system, _build_tweet_prompt(analysis, title), max_tokens=600)
        if not raw:
            return self._fallback_tweet_thread(analysis, title)

        tweets = [
            line.strip()
            for line in raw.splitlines()
            if line.strip() and (line.strip()[0].isdigit() or line.strip().startswith("🧵"))
        ]
        return tweets if len(tweets) >= 3 else self._fallback_tweet_thread(analysis, title)

    def generate_blog_post(self, analysis: Dict[str, Any], title: str) -> str:
        """
        Generate a Substack-ready Markdown blog post (~600-900 words).
        """
        system = get_system_prompt("journalist")
        raw = _call_llm(system, _build_blog_prompt(analysis, title), max_tokens=2000)
        return raw if raw else self._fallback_blog(analysis, title)

    def generate_executive_brief(self, analysis: Dict[str, Any], title: str) -> str:
        """
        Generate a 400-500 word executive intelligence brief in Markdown.
        """
        system = get_system_prompt("executive")
        raw = _call_llm(system, _build_brief_prompt(analysis, title), max_tokens=900)
        return raw if raw else self._fallback_brief(analysis, title)

    # ------------------------------------------------------------------
    # Template fallbacks (no LLM required)
    # ------------------------------------------------------------------

    def _fallback_tweet_thread(self, analysis: Dict[str, Any], title: str) -> List[str]:
        agg = analysis.get("aggregate_assessment", {})
        band = agg.get("integrity_band", "unknown")
        issues = agg.get("total_issues_found", 0)
        fallacies = ", ".join(
            analysis.get("fallaxcore", {}).get("fallacies_detected", ["none"])[:3]
        )
        bias_score = analysis.get("biascheck", {}).get("bias_score", "N/A")
        escalation = "YES" if agg.get("escalation_risk") else "NO"

        return [
            f"1/5 VERITAXIS ANALYSIS: \"{title[:80]}\" — Integrity Band: {band.upper()}",
            f"2/5 {issues} integrity issue(s) flagged across the content.",
            f"3/5 Top fallacies detected: {fallacies}",
            f"4/5 Bias score: {bias_score}  |  Escalation risk: {escalation}",
            "5/5 Full forensic breakdown available via Veritaxis. "
            "#MediaLiteracy #Disinformation #FactCheck",
        ]

    def _fallback_blog(self, analysis: Dict[str, Any], title: str) -> str:
        agg = analysis.get("aggregate_assessment", {})
        band = agg.get("integrity_band", "unknown")
        issues = agg.get("total_issues_found", 0)
        confidence = agg.get("confidence", 0.0)

        fallax_section = ""
        detected = analysis.get("fallaxcore", {}).get("fallacies_detected", [])
        if detected:
            fallax_section = "\n".join(f"- {f}" for f in detected)
        else:
            fallax_section = "- No major fallacies detected"

        return (
            f"# Forensic Analysis: {title}\n\n"
            f"## TL;DR\n"
            f"Integrity Band: **{band}**  |  Issues Found: **{issues}**  "
            f"|  Confidence: **{confidence:.0%}**\n\n"
            f"## What the Analysis Found\n"
            f"The Veritaxis pipeline flagged **{issues}** integrity issue(s) "
            f"in this content with a **{band}** integrity band.\n\n"
            f"## Fallacy Breakdown\n{fallax_section}\n\n"
            f"## Bias & Framing Assessment\n"
            f"Bias Score: {analysis.get('biascheck', {}).get('bias_score', 'N/A')}\n\n"
            f"## Verdict\n"
            f"Integrity band **{band}** with {confidence:.0%} confidence.\n\n"
            f"---\n"
            f"_Generated by Veritaxis forensic analysis pipeline. "
            f"LLM content generation was unavailable; this report uses raw analysis data._\n"
        )

    def _fallback_brief(self, analysis: Dict[str, Any], title: str) -> str:
        agg = analysis.get("aggregate_assessment", {})
        band = agg.get("integrity_band", "unknown")
        issues = agg.get("total_issues_found", 0)
        confidence = agg.get("confidence", 0.0)
        escalation = agg.get("escalation_risk", False)

        return (
            f"**EXECUTIVE INTELLIGENCE BRIEF**\n\n"
            f"**Subject:** {title}\n\n"
            f"**Situation**  \n"
            f"Forensic analysis completed on the above content by the Veritaxis pipeline.\n\n"
            f"**Key Findings**  \n"
            f"- Integrity Band: **{band}**\n"
            f"- Total Issues: **{issues}**\n"
            f"- Confidence: **{confidence:.0%}**\n\n"
            f"**Risk Assessment**  \n"
            f"Escalation Risk: **{'HIGH' if escalation else 'LOW'}**  \n"
            f"Band classification: **{band}**\n\n"
            f"**Recommended Actions**  \n"
            f"1. Review full analysis payload for detailed findings.\n"
            f"2. Escalate to senior analyst if integrity band is High or Critical.\n"
            f"3. Cross-reference against existing case files.\n\n"
            f"---\n"
            f"_LLM generation unavailable — this brief uses raw analysis data._\n"
        )
