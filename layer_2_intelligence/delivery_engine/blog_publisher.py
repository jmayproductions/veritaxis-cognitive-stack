"""
Blog Publisher
==============

Publishes Markdown blog posts via two backends:

  1. Ghost API    — posts to a Ghost CMS instance (Admin API JWT auth)
  2. Markdown     — writes .md files to a local output directory for static
                    site generators (Hugo, Jekyll, Obsidian Publish, etc.)

Required env vars (Ghost):
  GHOST_API_URL          e.g. https://blog.veritaxis.com
  GHOST_ADMIN_API_KEY    hex string (Staff > API Keys in Ghost Admin)

Optional env vars (Markdown):
  BLOG_OUTPUT_DIR        default: "output/blog"

Usage (sync, safe in run_in_executor):
    pub = BlogPublisher()
    result = pub.publish(title="...", markdown_body="...", tags=["disinformation"])
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger("veritaxis.delivery.blog")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

GHOST_API_URL: str = os.getenv("GHOST_API_URL", "").rstrip("/")
GHOST_ADMIN_API_KEY: str = os.getenv("GHOST_ADMIN_API_KEY", "")
BLOG_OUTPUT_DIR: str = os.getenv("BLOG_OUTPUT_DIR", "output/blog")

# Ghost Admin API version we target
_GHOST_API_VERSION = "v5.0"

try:
    import httpx as _httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    logger.warning("[BlogPublisher] httpx not installed — Ghost publishing disabled")

try:
    import jwt as _jwt  # PyJWT
    JWT_AVAILABLE = True
except ImportError:
    JWT_AVAILABLE = False
    logger.warning("[BlogPublisher] PyJWT not installed — Ghost JWT auth disabled")

GHOST_AVAILABLE = bool(
    GHOST_API_URL and GHOST_ADMIN_API_KEY and HTTPX_AVAILABLE and JWT_AVAILABLE
)
if GHOST_AVAILABLE:
    logger.info("[BlogPublisher] Ghost backend ready at %s", GHOST_API_URL)
else:
    logger.info("[BlogPublisher] Ghost backend unavailable — using Markdown file output")


# ---------------------------------------------------------------------------
# Result type
# ---------------------------------------------------------------------------


@dataclass
class BlogPublishResult:
    success: bool
    backend: str           # "ghost" | "markdown"
    post_url: Optional[str] = None
    file_path: Optional[str] = None
    post_id: Optional[str] = None
    error: Optional[str] = None
    dry_run: bool = False


# ---------------------------------------------------------------------------
# Ghost JWT helper
# ---------------------------------------------------------------------------


def _ghost_jwt_token(admin_api_key: str) -> str:
    """
    Generate a short-lived JWT for the Ghost Admin API.
    Key format:  <id>:<hex_secret>
    """
    try:
        key_id, secret_hex = admin_api_key.split(":", 1)
    except ValueError as exc:
        raise ValueError(
            "GHOST_ADMIN_API_KEY must be in the format <id>:<hex_secret>"
        ) from exc

    secret_bytes = bytes.fromhex(secret_hex)
    now = int(time.time())
    payload = {
        "iat": now,
        "exp": now + 300,    # 5-minute lifetime
        "aud": f"/{_GHOST_API_VERSION}/admin/",
    }
    token = _jwt.encode(payload, secret_bytes, algorithm="HS256", headers={"kid": key_id})
    # PyJWT >= 2.x returns str; < 2.x returns bytes
    return token if isinstance(token, str) else token.decode()


# ---------------------------------------------------------------------------
# Slug helper
# ---------------------------------------------------------------------------


def _slugify(title: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", title.lower())
    slug = re.sub(r"[\s_-]+", "-", slug).strip("-")
    return slug[:80] or "untitled"


# ---------------------------------------------------------------------------
# Publisher
# ---------------------------------------------------------------------------


class BlogPublisher:
    """
    Publishes blog posts to Ghost CMS or writes Markdown files locally.

    Ghost is tried first; falls back to Markdown file output automatically.
    dry_run=True skips all I/O and just logs.
    """

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self._output_dir = Path(BLOG_OUTPUT_DIR)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def publish(
        self,
        title: str,
        markdown_body: str,
        tags: Optional[List[str]] = None,
        status: str = "draft",    # "draft" | "published"
        source_url: Optional[str] = None,
    ) -> BlogPublishResult:
        """
        Publish a blog post.

        Args:
            title:         Post title.
            markdown_body: Full Markdown content.
            tags:          List of tag strings.
            status:        "draft" (default) or "published".
            source_url:    Optional URL appended as a source citation at the end.

        Returns:
            BlogPublishResult
        """
        if source_url:
            markdown_body = (
                markdown_body.rstrip()
                + f"\n\n---\n\n_Source: [{source_url}]({source_url})_\n"
            )

        if self.dry_run:
            logger.info("[BlogPublisher][DRY-RUN] would publish: %s", title)
            return BlogPublishResult(
                success=True, backend="dry_run", dry_run=True
            )

        if GHOST_AVAILABLE:
            result = self._post_to_ghost(title, markdown_body, tags or [], status)
            if result.success:
                return result
            logger.warning(
                "[BlogPublisher] Ghost publish failed (%s) — falling back to Markdown", result.error
            )

        return self._write_markdown_file(title, markdown_body, tags or [], status, source_url)

    # ------------------------------------------------------------------
    # Ghost backend
    # ------------------------------------------------------------------

    def _post_to_ghost(
        self,
        title: str,
        markdown_body: str,
        tags: List[str],
        status: str,
    ) -> BlogPublishResult:
        try:
            token = _ghost_jwt_token(GHOST_ADMIN_API_KEY)
            headers = {
                "Authorization": f"Ghost {token}",
                "Content-Type": "application/json",
            }
            payload = {
                "posts": [
                    {
                        "title": title,
                        "mobiledoc": _md_to_mobiledoc(markdown_body),
                        "status": status,
                        "tags": [{"name": t} for t in tags],
                    }
                ]
            }
            url = f"{GHOST_API_URL}/ghost/api/{_GHOST_API_VERSION}/admin/posts/"

            with _httpx.Client(timeout=30) as client:
                resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()

            post = data["posts"][0]
            post_url = post.get("url") or f"{GHOST_API_URL}/p/{post.get('uuid', '')}"
            logger.info("[BlogPublisher] Ghost post created: %s", post_url)
            return BlogPublishResult(
                success=True,
                backend="ghost",
                post_url=post_url,
                post_id=post.get("id"),
            )

        except Exception as exc:
            return BlogPublishResult(success=False, backend="ghost", error=str(exc))

    # ------------------------------------------------------------------
    # Markdown file backend
    # ------------------------------------------------------------------

    def _write_markdown_file(
        self,
        title: str,
        markdown_body: str,
        tags: List[str],
        status: str,
        source_url: Optional[str],
    ) -> BlogPublishResult:
        try:
            self._output_dir.mkdir(parents=True, exist_ok=True)
            slug = _slugify(title)
            date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            filename = f"{date_str}-{slug}.md"
            filepath = self._output_dir / filename

            # YAML front-matter + body
            tag_list = ", ".join(f'"{t}"' for t in tags)
            front_matter = (
                f"---\n"
                f"title: \"{title.replace(chr(34), chr(39))}\"\n"
                f"date: {datetime.now(timezone.utc).isoformat()}\n"
                f"tags: [{tag_list}]\n"
                f"status: {status}\n"
                f"source: \"{source_url or ''}\"\n"
                f"generated_by: veritaxis\n"
                f"---\n\n"
            )

            filepath.write_text(front_matter + markdown_body, encoding="utf-8")
            logger.info("[BlogPublisher] Markdown file written: %s", filepath)
            return BlogPublishResult(
                success=True,
                backend="markdown",
                file_path=str(filepath),
            )

        except Exception as exc:
            logger.error("[BlogPublisher] Markdown write failed: %s", exc)
            return BlogPublishResult(success=False, backend="markdown", error=str(exc))


# ---------------------------------------------------------------------------
# Ghost Mobiledoc helper
# ---------------------------------------------------------------------------

def _md_to_mobiledoc(markdown: str) -> str:
    """
    Wrap Markdown text in the Ghost mobiledoc markdown card format (JSON string).
    Ghost will render the Markdown on the frontend.
    """
    mobiledoc = {
        "version": "0.3.1",
        "atoms": [],
        "cards": [["markdown", {"markdown": markdown}]],
        "markups": [],
        "sections": [[10, 0]],
    }
    return json.dumps(mobiledoc)
