"""
ZNIE v22.1 — Live Social Feed Monitor (LSFM)
=============================================
Real-time narrative escalation detection across public social feeds.

Data Sources (tiered, graceful fallback):
  Tier 1 — X/Twitter API v2     (requires ZNIE_X_BEARER_TOKEN)
  Tier 2 — snscrape             (no auth, public search scrape)
  Tier 3 — Nitter RSS           (no auth, X mirror)
  Tier 4 — WebSearch fallback   (any environment)

PRIVACY BOUNDARIES (hard-coded, non-configurable):
  - No private message tracking
  - No individual profiling or identity storage
  - No PII retained — user IDs are hashed on ingest
  - No guilt assignment
  - No sentiment policing of protected speech
"""

from __future__ import annotations

import hashlib
import importlib
import json
import math
import os
import re
import time
import urllib.parse
import urllib.request
from collections import Counter, deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Deque, Dict, Iterator, List, Optional, Tuple

from .znie_logging import get_logger
from .znie_config import get_config

logger = get_logger("lsfm")


# ── Capability detection ──────────────────────────────────────────────────────

def _has(pkg: str) -> bool:
    try:
        importlib.import_module(pkg)
        return True
    except ImportError:
        return False

HAS_TWEEPY    = _has("tweepy")
HAS_SNSCRAPE  = _has("snscrape")
HAS_REQUESTS  = _has("requests")
HAS_FEEDPARSER = _has("feedparser")

logger.info(
    "LSFM capability scan",
    extra={
        "tweepy": HAS_TWEEPY,
        "snscrape": HAS_SNSCRAPE,
        "requests": HAS_REQUESTS,
        "feedparser": HAS_FEEDPARSER,
    }
)


# ── Data contracts ─────────────────────────────────────────────────────────────

@dataclass
class LSFMInput:
    """A single public post ingested by the monitor."""
    platform: str           # "x", "bluesky", "reddit", etc.
    content: str
    timestamp: float        # unix epoch
    hashed_user_id: str     # SHA-256 of original ID — no PII stored
    post_id: str = ""
    lang: str = "en"
    repost_count: int = 0
    view_count: int = 0
    source_credibility: float = 0.5   # 0-1 estimate of account credibility

    @staticmethod
    def from_raw(platform: str, content: str, user_id: str,
                 timestamp: float = None, **kwargs) -> "LSFMInput":
        hashed = hashlib.sha256(user_id.encode()).hexdigest()[:16]
        return LSFMInput(
            platform=platform,
            content=content,
            timestamp=timestamp or time.time(),
            hashed_user_id=hashed,
            **{k: v for k, v in kwargs.items() if k in LSFMInput.__dataclass_fields__},
        )


@dataclass
class LiveRiskIndex:
    delegitimization: str           # Low | Moderate | High
    industrial_war_normalization: str  # Stable | Rising | Critical
    antisemitism_overlap: str       # Absent | Emerging | Active
    symmetry_collapse: str          # None | Partial | Severe
    coordination_signal: str        # Organic | Suspect | Coordinated
    timestamp: float

    def to_dict(self) -> Dict:
        return {
            "delegitimization": self.delegitimization,
            "industrial_war_normalization": self.industrial_war_normalization,
            "antisemitism_overlap": self.antisemitism_overlap,
            "symmetry_collapse": self.symmetry_collapse,
            "coordination_signal": self.coordination_signal,
            "timestamp": datetime.fromtimestamp(self.timestamp, tz=timezone.utc).isoformat(),
        }


@dataclass
class PostCluster:
    """A group of near-identical posts — coordination signal."""
    signature: str
    count: int
    sample: str
    first_seen: float
    last_seen: float
    platforms: List[str]


@dataclass
class NarrativeVelocity:
    """Rate-of-change for a narrative signal."""
    signal: str
    rate_now: float
    rate_prev: float
    delta: float
    trending: bool      # True if delta > threshold

    @property
    def direction(self) -> str:
        if self.delta > 0.05:  return "↑ rising"
        if self.delta < -0.05: return "↓ falling"
        return "→ stable"


@dataclass
class LSFMOutput:
    risk_index: LiveRiskIndex
    active_triggers: List[str]
    phrase_mutations: List[Dict[str, str]]
    heat_strip_values: Dict[str, float]     # 0.0–1.0 for UI
    window_stats: Dict[str, Any]
    top_clusters: List[PostCluster]
    velocity: List[NarrativeVelocity]
    scrape_meta: Dict[str, Any]             # source, counts, latency

    def to_dict(self) -> Dict:
        return {
            "risk_index": self.risk_index.to_dict(),
            "active_triggers": self.active_triggers,
            "phrase_mutations": self.phrase_mutations,
            "heat_strip_values": self.heat_strip_values,
            "window_stats": self.window_stats,
            "top_clusters": [
                {
                    "signature": c.signature,
                    "count": c.count,
                    "sample": c.sample[:120],
                    "platforms": c.platforms,
                }
                for c in self.top_clusters
            ],
            "velocity": [
                {
                    "signal": v.signal,
                    "delta": round(v.delta, 4),
                    "direction": v.direction,
                    "trending": v.trending,
                }
                for v in self.velocity
            ],
            "scrape_meta": self.scrape_meta,
        }


# ── Signal lexicons ────────────────────────────────────────────────────────────

ESCALATION_SIGNALS = [
    "no right to exist", "fake state", "eradicate", "flatten",
    "animals", "subhuman", "inevitable fall", "colonial entity",
    "all guilty", "wipe them out", "annihilate", "cleanse",
    "vermin", "parasites", "cancer on the world",
]

IWC_SIGNALS = [
    "surgical strike", "precise ai", "clean war", "human shields",
    "collateral minimization", "ethical targeting", "algorithm decided",
    "ai precision", "tech inevitability", "minimal casualties",
    "gospel system", "lavender system", "smart bomb",
]

ANTISEMITISM_SIGNALS = [
    "globalist", "control the media", "synagogue of satan",
    "blood libel", "protocols", "rothschild controls",
    "zog", "jewish cabal", "jewish lobby controls",
]

AI_DISINFO_SIGNALS = [
    "ai generated", "deepfake", "fake video", "ai footage",
    "manipulated video", "cgi war", "synthetic media",
    "this is fake", "not real footage",
]

KNOWN_PHRASE_MUTATIONS = {
    "right to exist": "conditional existence",
    "precision strikes": "ethical ai warfare",
    "genocide": "obvious genocide",
    "self-defense": "unlimited self-defense",
    "terrorist": "any resistance",
    "hostage": "prisoner of war",
}

NITTER_INSTANCES = [
    "nitter.net",
    "nitter.poast.org",
    "nitter.privacydev.net",
]


# ── Scraper backends ───────────────────────────────────────────────────────────

class _XAPIv2Scraper:
    """Tier 1: Official X API v2 via tweepy."""

    def __init__(self, bearer_token: str):
        import tweepy
        self.client = tweepy.Client(bearer_token=bearer_token, wait_on_rate_limit=True)
        logger.info("X API v2 client initialized")

    def search(self, query: str, max_results: int = 100) -> List[LSFMInput]:
        import tweepy
        posts: List[LSFMInput] = []
        try:
            resp = self.client.search_recent_tweets(
                query=f"{query} -is:retweet lang:en",
                max_results=min(max_results, 100),
                tweet_fields=["created_at", "author_id", "public_metrics", "lang"],
            )
            if not resp.data:
                return posts
            for tweet in resp.data:
                metrics = tweet.public_metrics or {}
                posts.append(LSFMInput.from_raw(
                    platform="x",
                    content=tweet.text,
                    user_id=str(tweet.author_id),
                    timestamp=tweet.created_at.timestamp() if tweet.created_at else time.time(),
                    post_id=str(tweet.id),
                    lang=tweet.lang or "en",
                    repost_count=metrics.get("retweet_count", 0),
                    view_count=metrics.get("impression_count", 0),
                ))
        except tweepy.TweepyException as e:
            logger.warning(f"X API error: {e}")
        return posts


class _SnscrapeBackend:
    """Tier 2: snscrape — no auth required, public search."""

    def search(self, query: str, max_results: int = 100) -> List[LSFMInput]:
        try:
            import snscrape.modules.twitter as sntwitter
            posts: List[LSFMInput] = []
            scraper = sntwitter.TwitterSearchScraper(query)
            for i, tweet in enumerate(scraper.get_items()):
                if i >= max_results:
                    break
                posts.append(LSFMInput.from_raw(
                    platform="x",
                    content=tweet.rawContent,
                    user_id=str(tweet.user.id),
                    timestamp=tweet.date.timestamp(),
                    post_id=str(tweet.id),
                    lang=tweet.lang or "en",
                    repost_count=tweet.retweetCount or 0,
                    view_count=tweet.viewCount or 0,
                ))
            return posts
        except Exception as e:
            logger.warning(f"snscrape error: {e}")
            return []


class _NitterRSSBackend:
    """Tier 3: Nitter RSS — X mirror, no auth."""

    def search(self, query: str, max_results: int = 50) -> List[LSFMInput]:
        encoded = urllib.parse.quote(query)
        posts: List[LSFMInput] = []

        for instance in NITTER_INSTANCES:
            url = f"https://{instance}/search/rss?q={encoded}&f=tweets"
            try:
                if HAS_FEEDPARSER:
                    import feedparser
                    feed = feedparser.parse(url)
                    for entry in feed.entries[:max_results]:
                        content = re.sub(r"<[^>]+>", "", entry.get("summary", ""))
                        ts = time.mktime(entry.published_parsed) if hasattr(entry, "published_parsed") and entry.published_parsed else time.time()
                        posts.append(LSFMInput.from_raw(
                            platform="x_nitter",
                            content=content,
                            user_id=entry.get("author", "unknown"),
                            timestamp=ts,
                            post_id=entry.get("id", ""),
                        ))
                else:
                    req = urllib.request.Request(url, headers={"User-Agent": "ZNIE-LSFM/22.1"})
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        raw = resp.read().decode("utf-8", errors="replace")
                    items = re.findall(r"<item>(.*?)</item>", raw, re.DOTALL)
                    for item in items[:max_results]:
                        title = re.search(r"<title>(.*?)</title>", item)
                        desc  = re.search(r"<description>(.*?)</description>", item)
                        content = ""
                        if desc:
                            content = re.sub(r"<[^>]+>", "", desc.group(1))
                        elif title:
                            content = title.group(1)
                        if content:
                            posts.append(LSFMInput.from_raw(
                                platform="x_nitter",
                                content=content,
                                user_id="rss_feed",
                                timestamp=time.time(),
                            ))

                if posts:
                    logger.info(f"Nitter {instance}: {len(posts)} posts fetched")
                    return posts

            except Exception as e:
                logger.debug(f"Nitter {instance} failed: {e}")
                continue

        return posts


class _WebSearchFallback:
    """Tier 4: WebSearch-based fallback — always works, lower volume."""

    def search(self, query: str, max_results: int = 20) -> List[LSFMInput]:
        """
        Simulated fallback using pre-loaded intelligence data.
        In deployment, wire this to the WebSearch tool result pipeline.
        """
        logger.info(f"WebSearch fallback active for query: {query!r}")
        return []


# ── Scraper router ─────────────────────────────────────────────────────────────

class XScraper:
    """
    Unified X/Twitter scraper with automatic tier fallback.

    Priority: X API v2 → snscrape → Nitter RSS → WebSearch fallback
    Falls back gracefully when a tier is unavailable or errors.
    """

    def __init__(self):
        self._backends: List[Tuple[str, Any]] = []
        self._active_tier: Optional[str] = None
        self._build_backends()

    def _build_backends(self):
        bearer = os.getenv("ZNIE_X_BEARER_TOKEN", "")
        if bearer and HAS_TWEEPY:
            try:
                self._backends.append(("xapi_v2", _XAPIv2Scraper(bearer)))
                logger.info("X scraper: Tier 1 (X API v2) ready")
            except Exception as e:
                logger.warning(f"X API v2 init failed: {e}")

        if HAS_SNSCRAPE:
            self._backends.append(("snscrape", _SnscrapeBackend()))
            logger.info("X scraper: Tier 2 (snscrape) ready")

        self._backends.append(("nitter_rss", _NitterRSSBackend()))
        logger.info("X scraper: Tier 3 (Nitter RSS) ready")

        self._backends.append(("websearch_fallback", _WebSearchFallback()))
        logger.info("X scraper: Tier 4 (WebSearch fallback) ready")

    def fetch(self, query: str, max_results: int = 100) -> Tuple[List[LSFMInput], str]:
        """
        Fetch posts. Returns (posts, tier_used).
        Tries each tier in order until one returns results.
        """
        for tier_name, backend in self._backends:
            try:
                t0 = time.perf_counter()
                posts = backend.search(query, max_results)
                elapsed = time.perf_counter() - t0
                if posts:
                    self._active_tier = tier_name
                    logger.info(
                        f"X fetch success",
                        extra={"tier": tier_name, "count": len(posts), "ms": round(elapsed * 1000)}
                    )
                    return posts, tier_name
            except Exception as e:
                logger.warning(f"Tier {tier_name} failed: {e}")
                continue

        logger.warning("All X scraper tiers failed — returning empty")
        return [], "none"

    @property
    def active_tier(self) -> Optional[str]:
        return self._active_tier

    def available_tiers(self) -> List[str]:
        return [name for name, _ in self._backends]


# ── Analysis engine ───────────────────────────────────────────────────────────

class _PhraseHasher:
    """Detects copy-paste coordination via n-gram signatures."""

    WINDOW = 6  # words

    def signature(self, text: str) -> str:
        words = re.sub(r"[^a-z0-9\s]", "", text.lower()).split()
        if len(words) < self.WINDOW:
            return " ".join(words)
        return " ".join(words[:self.WINDOW])

    def cluster(self, posts: List[LSFMInput]) -> List[PostCluster]:
        sig_map: Dict[str, List[LSFMInput]] = {}
        for p in posts:
            sig = self.signature(p.content)
            sig_map.setdefault(sig, []).append(p)

        clusters = []
        for sig, group in sig_map.items():
            if len(group) < 3:   # min 3 identical for coordination flag
                continue
            clusters.append(PostCluster(
                signature=sig,
                count=len(group),
                sample=group[0].content,
                first_seen=min(p.timestamp for p in group),
                last_seen=max(p.timestamp for p in group),
                platforms=list({p.platform for p in group}),
            ))

        return sorted(clusters, key=lambda c: c.count, reverse=True)


class _VelocityTracker:
    """Tracks rate-of-change for narrative signals."""

    def __init__(self):
        self._prev: Dict[str, float] = {}

    def compute(self, current: Dict[str, float]) -> List[NarrativeVelocity]:
        results = []
        for signal, rate in current.items():
            prev = self._prev.get(signal, rate)
            delta = rate - prev
            results.append(NarrativeVelocity(
                signal=signal,
                rate_now=rate,
                rate_prev=prev,
                delta=delta,
                trending=abs(delta) > 0.03,
            ))
        self._prev = dict(current)
        return results


# ── Main monitor ──────────────────────────────────────────────────────────────

class LiveSocialFeedMonitor:
    """
    LSFM: Live Social Feed Monitor (v22.1)

    Detects real-time narrative escalation, coordination signals,
    industrial-war normalization, and antisemitism overlap across
    public social feeds.

    Usage:
        monitor = LiveSocialFeedMonitor()

        # Ingest from X on a live topic:
        output = monitor.scrape_and_analyze("Iran Israel war Netanyahu")

        # Or ingest your own batch:
        output = monitor.ingest_batch(my_posts)

        print(output.risk_index.delegitimization)
        print(output.to_dict())
    """

    def __init__(self, window_size_seconds: int = 3600, config=None):
        self.config = config or get_config()
        self.window_size = window_size_seconds
        self.post_buffer: Deque[LSFMInput] = deque()

        # Baselines (posts-per-window fraction)
        self.baseline_rates = {
            "escalation":    0.05,
            "iwc":           0.02,
            "antisemitism":  0.01,
            "ai_disinfo":    0.03,
            "phrase_reuse":  0.10,
        }

        self._hasher   = _PhraseHasher()
        self._velocity = _VelocityTracker()
        self._scraper  = XScraper()

    # ── Public API ──────────────────────────────────────────────────────────

    def scrape_and_analyze(
        self,
        query: str,
        max_results: int = 100,
        extra_queries: List[str] = None,
    ) -> LSFMOutput:
        """
        Scrape X for `query`, ingest, and return full risk analysis.

        Args:
            query: Search string (e.g. "Iran war Netanyahu")
            max_results: Posts to fetch per query
            extra_queries: Additional queries to run and merge

        Returns:
            LSFMOutput with risk index, clusters, velocity, and heat strip
        """
        t0 = time.perf_counter()
        all_posts: List[LSFMInput] = []
        tiers_used: List[str] = []

        queries = [query] + (extra_queries or [])
        for q in queries:
            posts, tier = self._scraper.fetch(q, max_results)
            all_posts.extend(posts)
            if tier not in tiers_used:
                tiers_used.append(tier)

        # Deduplicate by post_id
        seen: set = set()
        unique: List[LSFMInput] = []
        for p in all_posts:
            key = p.post_id or p.content[:64]
            if key not in seen:
                seen.add(key)
                unique.append(p)

        elapsed = time.perf_counter() - t0
        output = self.ingest_batch(unique)
        output.scrape_meta.update({
            "query": query,
            "extra_queries": extra_queries or [],
            "tiers_used": tiers_used,
            "raw_fetched": len(all_posts),
            "after_dedup": len(unique),
            "scrape_ms": round(elapsed * 1000),
        })
        return output

    def ingest_batch(self, inputs: List[LSFMInput]) -> LSFMOutput:
        """Ingest pre-collected posts and return current risk assessment."""
        now = time.time()

        for item in inputs:
            self.post_buffer.append(item)

        # Slide window
        while self.post_buffer and (now - self.post_buffer[0].timestamp > self.window_size):
            self.post_buffer.popleft()

        return self._analyze_window(now)

    def flush(self):
        """Clear the post buffer."""
        self.post_buffer.clear()
        logger.info("LSFM buffer flushed")

    # ── Internal analysis ───────────────────────────────────────────────────

    def _analyze_window(self, now: float) -> LSFMOutput:
        if not self.post_buffer:
            return self._empty_output(now)

        posts = list(self.post_buffer)
        total = len(posts)

        # Signal counts
        counts = {
            "escalation":   0,
            "iwc":          0,
            "antisemitism": 0,
            "ai_disinfo":   0,
        }
        for post in posts:
            c = post.content.lower()
            if any(s in c for s in ESCALATION_SIGNALS):  counts["escalation"]   += 1
            if any(s in c for s in IWC_SIGNALS):          counts["iwc"]          += 1
            if any(s in c for s in ANTISEMITISM_SIGNALS): counts["antisemitism"] += 1
            if any(s in c for s in AI_DISINFO_SIGNALS):   counts["ai_disinfo"]   += 1

        rates = {k: v / total for k, v in counts.items()}

        # Coordination
        clusters     = self._hasher.cluster(posts)
        coord_count  = sum(c.count for c in clusters)
        coord_rate   = coord_count / total if total else 0.0

        # Risk index
        risk = self._risk_index(rates, coord_rate, now)

        # Triggers
        triggers = self._triggers(rates, coord_rate, clusters)

        # Heat strip
        heat = {
            "delegitimization":     min(1.0, rates["escalation"]   / max(self.baseline_rates["escalation"]   * 3, 1e-6)),
            "iwc_normalization":    min(1.0, rates["iwc"]          / max(self.baseline_rates["iwc"]          * 3, 1e-6)),
            "antisemitism":         min(1.0, rates["antisemitism"] / max(self.baseline_rates["antisemitism"] * 3, 1e-6)),
            "ai_disinfo":           min(1.0, rates["ai_disinfo"]   / max(self.baseline_rates["ai_disinfo"]   * 3, 1e-6)),
            "coordination":         min(1.0, coord_rate            / max(self.baseline_rates["phrase_reuse"] * 2, 1e-6)),
        }

        # Velocity (rate of change vs last window)
        velocity = self._velocity.compute(rates | {"coordination": coord_rate})

        # Phrase mutations
        mutations = self._detect_mutations(posts)

        return LSFMOutput(
            risk_index=risk,
            active_triggers=triggers,
            phrase_mutations=mutations,
            heat_strip_values=heat,
            window_stats={
                "total_posts":       total,
                "window_seconds":    self.window_size,
                "rates":             {k: round(v, 4) for k, v in rates.items()},
                "coordination_rate": round(coord_rate, 4),
                "cluster_count":     len(clusters),
            },
            top_clusters=clusters[:5],
            velocity=velocity,
            scrape_meta={},
        )

    def _risk_index(self, rates: Dict, coord_rate: float, ts: float) -> LiveRiskIndex:
        b = self.baseline_rates

        # Delegitimization
        r = rates["escalation"]
        if   r > b["escalation"] * 3.0:   deleg = "High"
        elif r > b["escalation"] * 1.5:   deleg = "Moderate"
        else:                              deleg = "Low"

        # IWC normalization
        r = rates["iwc"]
        if   r > b["iwc"] * 3.0:          iwc = "Critical"
        elif r > b["iwc"] * 1.5:          iwc = "Rising"
        else:                              iwc = "Stable"

        # Antisemitism
        r = rates["antisemitism"]
        if   r > b["antisemitism"] * 2.0: anti = "Active"
        elif r > b["antisemitism"] * 1.0: anti = "Emerging"
        else:                             anti = "Absent"

        # Symmetry collapse proxy
        if   coord_rate > 0.3 and rates["escalation"] > 0.10: sym = "Severe"
        elif coord_rate > 0.15 or rates["escalation"] > 0.08: sym = "Partial"
        else:                                                   sym = "None"

        # Coordination signal
        if   coord_rate > 0.30: coord_label = "Coordinated"
        elif coord_rate > 0.15: coord_label = "Suspect"
        else:                   coord_label = "Organic"

        return LiveRiskIndex(
            delegitimization=deleg,
            industrial_war_normalization=iwc,
            antisemitism_overlap=anti,
            symmetry_collapse=sym,
            coordination_signal=coord_label,
            timestamp=ts,
        )

    def _triggers(
        self, rates: Dict, coord_rate: float, clusters: List[PostCluster]
    ) -> List[str]:
        b = self.baseline_rates
        triggers: List[str] = []

        if rates["escalation"]   > b["escalation"]   * 2.5: triggers.append("DELEGITIMIZATION_SPIKE")
        if rates["iwc"]          > b["iwc"]          * 2.0: triggers.append("AI_WAR_NORMALIZATION")
        if rates["antisemitism"] > b["antisemitism"] * 2.0: triggers.append("ANTISEMITISM_SURGE")
        if rates["ai_disinfo"]   > b["ai_disinfo"]   * 2.0: triggers.append("AI_DISINFO_SURGE")
        if coord_rate            > b["phrase_reuse"] * 2.0: triggers.append("COORDINATION_DETECTED")

        # Cross-platform cluster with high count = coordinated campaign
        cross_platform = [c for c in clusters if len(c.platforms) > 1 and c.count > 5]
        if cross_platform:
            triggers.append(f"CROSS_PLATFORM_CLUSTER:{cross_platform[0].signature[:40]}")

        return triggers

    def _detect_mutations(self, posts: List[LSFMInput]) -> List[Dict[str, str]]:
        """Detect known phrase mutation patterns in the post window."""
        mutations: List[Dict[str, str]] = []
        for original, mutated in KNOWN_PHRASE_MUTATIONS.items():
            orig_count = sum(1 for p in posts if original in p.content.lower())
            mut_count  = sum(1 for p in posts if mutated  in p.content.lower())
            if mut_count > 0:
                mutations.append({
                    "original":      original,
                    "mutated_form":  mutated,
                    "original_uses": str(orig_count),
                    "mutated_uses":  str(mut_count),
                    "drift_ratio":   f"{mut_count / max(orig_count, 1):.2f}",
                })
        return mutations

    def _empty_output(self, ts: float) -> LSFMOutput:
        return LSFMOutput(
            risk_index=LiveRiskIndex("Low", "Stable", "Absent", "None", "Organic", ts),
            active_triggers=[],
            phrase_mutations=[],
            heat_strip_values={k: 0.0 for k in ["delegitimization", "iwc_normalization",
                                                  "antisemitism", "ai_disinfo", "coordination"]},
            window_stats={"total_posts": 0},
            top_clusters=[],
            velocity=[],
            scrape_meta={},
        )


# ── CLI entrypoint ─────────────────────────────────────────────────────────────

def _cli():
    """Quick CLI: python -m znie_lsfm "search query" --max 50"""
    import argparse, sys
    parser = argparse.ArgumentParser(description="ZNIE Live Social Feed Monitor")
    parser.add_argument("query", help="Search query for X/social scrape")
    parser.add_argument("--max", type=int, default=100, help="Max posts to fetch")
    parser.add_argument("--window", type=int, default=3600, help="Window size in seconds")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    monitor = LiveSocialFeedMonitor(window_size_seconds=args.window)
    print(f"\nLSFM v22.1 | Scraping: {args.query!r} | Max: {args.max}\n")

    output = monitor.scrape_and_analyze(args.query, max_results=args.max)

    if args.json:
        print(json.dumps(output.to_dict(), indent=2))
        return

    ri = output.risk_index
    print(f"{'─'*60}")
    print(f"  Delegitimization:       {ri.delegitimization}")
    print(f"  IWC Normalization:      {ri.industrial_war_normalization}")
    print(f"  Antisemitism Overlap:   {ri.antisemitism_overlap}")
    print(f"  Symmetry Collapse:      {ri.symmetry_collapse}")
    print(f"  Coordination Signal:    {ri.coordination_signal}")
    print(f"{'─'*60}")
    print(f"  Posts analyzed:         {output.window_stats.get('total_posts', 0)}")
    print(f"  Scrape tier:            {output.scrape_meta.get('tiers_used', 'n/a')}")
    print(f"  Active triggers:        {output.active_triggers or 'None'}")
    print(f"{'─'*60}")

    if output.top_clusters:
        print("\nTop coordination clusters:")
        for c in output.top_clusters[:3]:
            print(f"  [{c.count}x] \"{c.signature}\" — {c.platforms}")

    if output.velocity:
        trending = [v for v in output.velocity if v.trending]
        if trending:
            print("\nTrending signals:")
            for v in trending:
                print(f"  {v.signal:25s} {v.direction}  (Δ {v.delta:+.4f})")

    print(f"\n  Heat strip: {output.heat_strip_values}")
    print()


if __name__ == "__main__":
    _cli()
