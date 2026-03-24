# trends.py
from __future__ import annotations
import os
import re
import time
import math
import json
import logging
from typing import List, Dict, Optional, Tuple
import requests
from bs4 import BeautifulSoup

# Optional Google Trends (pytrends)
try:
    from pytrends.request import TrendReq
except Exception:
    TrendReq = None  # We'll fail-soft if missing

# ---------------------------
# Config & helpers
# ---------------------------
DEFAULT_TIMEOUT = 12
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "VintageMachine/0.2 (+https://example.com) requests",
    "Accept": "application/json, text/html;q=0.9,*/*;q=0.8",
})

LOG = logging.getLogger("trends")
LOG.setLevel(logging.INFO)

def _safe_get(url: str, **kwargs) -> Optional[requests.Response]:
    try:
        resp = SESSION.get(url, timeout=kwargs.pop("timeout", DEFAULT_TIMEOUT), **kwargs)
        if resp.status_code == 200:
            return resp
        LOG.warning("Non-200 from %s: %s", url, resp.status_code)
    except Exception as e:
        LOG.debug("GET failed %s: %s", url, e)
    return None

def _safe_post(url: str, **kwargs) -> Optional[requests.Response]:
    try:
        resp = SESSION.post(url, timeout=kwargs.pop("timeout", DEFAULT_TIMEOUT), **kwargs)
        if resp.status_code in (200, 201):
            return resp
        LOG.warning("Non-200/201 from %s: %s", url, resp.status_code)
    except Exception as e:
        LOG.debug("POST failed %s: %s", url, e)
    return None

_WORD_RX = re.compile(r"[a-zA-Z0-9]+(?:'[a-z0-9]+)?")

def _tokenize(text: str) -> List[str]:
    return [m.group(0) for m in _WORD_RX.finditer(text or "")]

def _dedupe(seq: List[str]) -> List[str]:
    seen, out = set(), []
    for s in seq:
        s2 = s.strip()
        if s2 and s2.lower() not in seen:
            seen.add(s2.lower())
            out.append(s2)
    return out

def _normalize_case(terms: List[str]) -> List[str]:
    norm = []
    for t in terms:
        t = (t or "").strip()
        if not t:
            continue
        # Keep brand case if short; else title-case
        norm.append(t if len(t) <= 4 else t.title())
    return norm

def _score_merge(buckets: List[Tuple[List[str], float]], max_out: int = 25) -> List[str]:
    """
    Merge multiple ranked lists with weights.
    buckets: [(list_of_terms, weight), ...]
    """
    scores: Dict[str, float] = {}
    for terms, w in buckets:
        for rank, term in enumerate(terms):
            key = term.lower().strip()
            if not key:
                continue
            # Reciprocal rank scoring
            scores[key] = scores.get(key, 0.0) + w * (1.0 / (rank + 1.0))
    # Sort by score desc then alpha
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    out = [k for k, _ in ranked][:max_out]
    return _normalize_case(out)

# ---------------------------
# GOOGLE TRENDS
# ---------------------------
def get_google_trends(keywords: List[str], timeframe: str = "today 3-m") -> Dict[str, int]:
    """
    Fetch interest scores for keywords from Google Trends via pytrends.
    Returns {keyword: interest_score}, last available row.
    """
    if not keywords:
        return {}
    if TrendReq is None:
        LOG.info("pytrends not installed; skipping Google Trends")
        return {}
    try:
        pytrend = TrendReq()
        pytrend.build_payload(keywords, timeframe=timeframe)
        data = pytrend.interest_over_time()
        if data is None or data.empty:
            return {}
        latest = data.tail(1).to_dict(orient="records")[0]
        return {k: int(v) for k, v in latest.items() if not str(k).startswith("isPartial")}
    except Exception as e:
        LOG.debug("Google Trends error: %s", e)
        return {}

# ---------------------------
# ETSY TRENDING (scrape)
# ---------------------------
def get_etsy_trending(limit: int = 12) -> List[str]:
    """
    Scrape Etsy trending search terms.
    """
    url = "https://www.etsy.com/market/trending_now"
    resp = _safe_get(url)
    if not resp:
        return []
    try:
        soup = BeautifulSoup(resp.text, "html.parser")
        # Be flexible with selectors; Etsy changes often.
        terms = []
        for a in soup.find_all("a"):
            txt = (a.get_text() or "").strip()
            href = (a.get("href") or "")
            if not txt or len(txt) > 60:
                continue
            # filter obvious nav/junk
            if "/market/" in href or "/search?q=" in href or "trending" in txt.lower():
                # keep short-ish, no duplicates
                terms.append(txt)
        terms = _dedupe(terms)
        # light cleanup
        cleaned = []
        for t in terms:
            # remove emojis and odd punctuation
            t2 = re.sub(r"[^\w\s'&-]", "", t).strip()
            if 2 <= len(t2) <= 40:
                cleaned.append(t2)
        return cleaned[:limit]
    except Exception:
        return []

# ---------------------------
# PINTEREST (API-first)
# ---------------------------
# To enable, set:
#   PINTEREST_ACCESS_TOKEN="pina_xxx"
#   PINTEREST_TRENDS_URL="https://api.pinterest.com/v5/trends/keywords"   (or your org endpoint)
# Some accounts expose trends endpoints via the v5 API. Because access varies,
# we keep this configurable. Expected JSON shape should include a list of terms or
# objects with "term"/"keyword" fields.
PINTEREST_ACCESS_TOKEN = os.getenv("PINTEREST_ACCESS_TOKEN")
PINTEREST_TRENDS_URL = os.getenv("PINTEREST_TRENDS_URL")  # required for API usage
PINTEREST_COUNTRY = os.getenv("PINTEREST_COUNTRY", "US")
PINTEREST_LANGUAGE = os.getenv("PINTEREST_LANGUAGE", "en-US")

def get_pinterest_trends_api(limit: int = 20) -> List[str]:
    """
    Fetch Pinterest trend keywords using Pinterest v5 API (if configured).
    Returns a list of trend terms. If not configured, returns [].
    """
    if not (PINTEREST_ACCESS_TOKEN and PINTEREST_TRENDS_URL):
        # Not configured; fail-soft
        return []
    headers = {
        "Authorization": f"Bearer {PINTEREST_ACCESS_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    params = {
        "country": PINTEREST_COUNTRY,
        "language": PINTEREST_LANGUAGE,
        # Add any provider-specific params your endpoint expects (date_range, audience, etc.)
    }
    resp = _safe_get(PINTEREST_TRENDS_URL, headers=headers, params=params)
    if not resp:
        return []
    try:
        data = resp.json()
    except Exception:
        return []
    # Try to extract terms from a few common shapes
    out: List[str] = []
    if isinstance(data, dict):
        # Shape A: {"trends":[{"keyword":"X"}, {"keyword":"Y"}]}
        trends = data.get("trends") or data.get("data") or []
        for item in trends:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict):
                term = item.get("keyword") or item.get("term") or item.get("title")
                if term:
                    out.append(str(term))
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict):
                term = item.get("keyword") or item.get("term") or item.get("title")
                if term:
                    out.append(str(term))
    out = _dedupe(out)
    # Basic cleaning
    out = [re.sub(r"\s+", " ", t).strip() for t in out]
    out = [t for t in out if 2 <= len(t) <= 40]
    return out[:limit]

# ---------------------------
# REDDIT (signal boost)
# ---------------------------
def get_reddit_top_terms(subreddit: str = "vintage", t: str = "week", limit: int = 50) -> List[str]:
    """
    Grab top post titles from a subreddit (unauthenticated JSON endpoint) and
    extract candidate keywords. Fast & dirty signal for rising topics/brands.
    """
    url = f"https://www.reddit.com/r/{subreddit}/top.json?t={t}&limit={limit}"
    resp = _safe_get(url, headers={"User-Agent": "VintageMachine/0.2 (reddit-top)"} )
    if not resp:
        return []
    try:
        data = resp.json()
        titles = []
        for c in (data.get("data", {}).get("children", []) or []):
            title = (c.get("data", {}).get("title") or "").strip()
            if title:
                titles.append(title)
        # tokenize, filter short/stopwords-ish
        words = []
        for title in titles:
            words.extend(_tokenize(title))
        # Keep likely product-y tokens
        keep = []
        for w in words:
            w2 = w.strip("'").lower()
            if len(w2) < 3:
                continue
            if w2 in {"and","the","for","with","from","your","this","that","what","are","you","they","his","her","its","she","him","was","were","has","have","had","into","just","look","help"}:
                continue
            keep.append(w2)
        # crude ranking by frequency
        freq: Dict[str, int] = {}
        for w in keep:
            freq[w] = freq.get(w, 0) + 1
        ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
        terms = [k for k, _ in ranked]
        # Return as Title Case-ish for tags
        return _normalize_case(terms)[:limit]
    except Exception:
        return []

# ---------------------------
# AGGREGATOR
# ---------------------------
def boost_listing_with_trends(listing, trend_keywords: List[str], max_tags: int = 20):
    """
    Add trending keywords to listing titles/tags (in-place).
    """
    for platform, title in list(listing.titles.items()):
        for kw in trend_keywords:
            if kw.lower() not in title.lower() and len(title) + len(kw) + 1 <= 80:
                listing.titles[platform] = f"{title} {kw}"
                break
    # Expand tags (dedupe but preserve order)
    seen = set()
    merged = []
    for t in (listing.tags + trend_keywords):
        tl = t.lower()
        if tl and tl not in seen:
            seen.add(tl)
            merged.append(t)
    listing.tags = merged[:max_tags]
    return listing

def gather_trends(
    keywords: Optional[List[str]] = None,
    top_n: int = 20,
    google_timeframe: str = "today 3-m",
    etsy_limit: int = 12,
    pinterest_limit: int = 20,
    reddit_limit: int = 40,
    subreddit: str = "thriftstorehauls",
) -> Dict[str, List[str]]:
    """
    Collect trends from all providers. Returns:
      {
        "google": ["..."],
        "etsy": ["..."],
        "pinterest": ["..."],
        "reddit": ["..."],
        "blended": ["..."]  # weighted and deduped
      }
    """
    # GOOGLE
    g_scores = get_google_trends(keywords or [], timeframe=google_timeframe) if (keywords and len(keywords) > 0) else {}
    google_ranked = sorted(g_scores, key=g_scores.get, reverse=True) if g_scores else []

    # ETSY
    etsy_terms = get_etsy_trending(limit=etsy_limit)

    # PINTEREST (API if configured)
    pinterest_terms = get_pinterest_trends_api(limit=pinterest_limit)

    # REDDIT (weekly tops on a relevant community)
    reddit_terms = get_reddit_top_terms(subreddit=subreddit, t="week", limit=reddit_limit)

    # Blend (weight Google highest since it’s user-intent heavy)
    blended = _score_merge([
        (google_ranked, 1.8),
        (etsy_terms, 1.2),
        (pinterest_terms, 1.2),
        (reddit_terms, 0.9),
    ], max_out=top_n)

    return {
        "google": _normalize_case(google_ranked[:top_n]),
        "etsy": _normalize_case(etsy_terms[:top_n]),
        "pinterest": _normalize_case(pinterest_terms[:top_n]),
        "reddit": _normalize_case(reddit_terms[:top_n]),
        "blended": blended,
    }
