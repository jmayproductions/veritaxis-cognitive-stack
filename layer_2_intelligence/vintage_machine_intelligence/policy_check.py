# policy_check.py
"""
Policy scan utilities for Vintage Machine.

Improvements vs prior version:
- Normalizes text (lowercase, accents stripped) for robust matching
- Hard-ban vs soft-flag keyword separation per platform
- Regex-based detection for common variants (e.g., "counterfit", "rep1ica")
- Optional CPSC recall fetch with simple caching + date window
- Returns detailed structure with 'blocked' + guidance
- Backwards compatible keys: 'banned_keywords' and 'recall_matches'
"""

from __future__ import annotations
from typing import Dict, List, Tuple, Iterable
import requests
import time
import json
import re
import unicodedata
from dataclasses import dataclass, field

# Import after type defs to avoid circulars in static tools
from supplemental import ListingPack  # noqa: E402

# -----------------------------
# Platform keyword policy model
# -----------------------------

@dataclass
class PlatformPolicy:
    # Exact keywords or regex patterns considered hard bans
    hard_bans: List[str] = field(default_factory=list)
    # Exact keywords or regex patterns considered soft flags (allowed but risky)
    soft_flags: List[str] = field(default_factory=list)


# NOTE: Keep these conservative; platforms update rules frequently.
# Treat as a heuristic pre-screen and NOT legal advice.
_PATTERNS = {
    # Common tricky/variant spellings via regex
    "counterfeit": r"\bcounterf(e)?it\b|\bc0unterfeit\b|\bcounterfit\b|\bfake\b|\brep(lica)?\b|\brep1ica\b",
    "tobacco": r"\btobacco\b|\bcigar(ette|s)?\b|\bvape(s)?\b|\bnicotine\b|\be[-\s]?cig(ar(ette)?)?\b",
    "drug_paraphernalia": r"\bbong(s)?\b|\bpipe(s)?\b|\bgrinder(s)?\b|\bdab( rig)?\b|\bTHC\b|\bhash\b",
    "weapons": r"\bfirearm(s)?\b|\bhandgun(s)?\b|\brifle(s)?\b|\bshotgun(s)?\b|\bammo(nition)?\b|\bweapon(s)?\b|\btaser\b|\bbrass\s*knuckle(s)?\b",
    "ivory": r"\bivory\b|\belephant\b",
    "hazmat": r"\bpetroleum\b|\bflammable\b|\bpropane\b|\bbutane\b",
    "lithium_battery": r"\blithium(-|\s)?ion\b|\bli[-\s]?ion\b|\bbattery\b",
    "medical": r"\bprescription\b|\bRx\b|\binsulin\b|\bcontact\s*lens(es)?\b",
    "children_cpsc": r"\binfant\b|\btoddler\b|\bchild(ren)?\b|\bkid(s)?\b|\bcrib\b|\bstroller\b|\bcar\s*seat\b",
    "animal_products": r"\bfur\b|\bmink\b|\bseal\b|\bivory\b|\btortoiseshell\b",
}

# Platform-specific mix of hard bans and soft flags.
# Add/remove as you refine your workflow and real-world violations.
PLATFORM_POLICIES: Dict[str, PlatformPolicy] = {
    "ebay": PlatformPolicy(
        hard_bans=[
            _PATTERNS["ivory"],
            _PATTERNS["weapons"],
            _PATTERNS["counterfeit"],
        ],
        soft_flags=[
            _PATTERNS["tobacco"],
            _PATTERNS["drug_paraphernalia"],
            _PATTERNS["lithium_battery"],
            _PATTERNS["children_cpsc"],
            _PATTERNS["animal_products"],
        ],
    ),
    "etsy": PlatformPolicy(
        hard_bans=[
            _PATTERNS["ivory"],
            _PATTERNS["drug_paraphernalia"],
            _PATTERNS["counterfeit"],
        ],
        soft_flags=[
            _PATTERNS["tobacco"],
            _PATTERNS["lithium_battery"],
            _PATTERNS["animal_products"],
        ],
    ),
    "poshmark": PlatformPolicy(
        hard_bans=[_PATTERNS["counterfeit"]],
        soft_flags=[_PATTERNS["tobacco"], _PATTERNS["lithium_battery"]],
    ),
    "mercari": PlatformPolicy(
        hard_bans=[_PATTERNS["ivory"], _PATTERNS["weapons"], _PATTERNS["counterfeit"]],
        soft_flags=[_PATTERNS["tobacco"], _PATTERNS["lithium_battery"]],
    ),
}

# Keep the legacy dictionary for compatibility if other parts import it
BANNED_WORDS = {
    "ebay": ["ivory", "tobacco", "firearm", "replica", "counterfeit"],
    "etsy": ["ivory", "tobacco", "drug paraphernalia"],
    "poshmark": ["counterfeit", "replica", "fake"],
    "mercari": ["ivory", "tobacco", "weapon"],
}

# -----------------------------
# Recall feed (CPSC) utilities
# -----------------------------

CPSC_RECALL_URL = "https://www.saferproducts.gov/RestWebServices/Recall?format=json"

# Simple in-memory cache (module lifetime). You can swap to disk if needed.
_RECALL_CACHE = {
    "data": None,       # type: ignore
    "ts": 0.0,
}

def _normalize_text(s: str) -> str:
    """Lowercase + accent strip + collapse whitespace."""
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"\s+", " ", s).strip()
    return s

def _compile_patterns(patterns: Iterable[str]) -> List[re.Pattern]:
    out = []
    for p in patterns:
        try:
            out.append(re.compile(p, re.I))
        except re.error:
            # Fallback to literal word match if regex invalid
            out.append(re.compile(re.escape(p), re.I))
    return out

def _platform_text(listing: ListingPack, platform: str) -> str:
    # Prefer platform-specific title/desc; fall back to default
    title = listing.titles.get(platform) or listing.titles.get("default", "")
    desc = listing.descriptions.get(platform) or listing.descriptions.get("default", "")
    return _normalize_text(f"{title} {desc}")

def fetch_cpsc_recalls(cache_seconds: int = 3600, limit: int = 1000) -> List[Dict]:
    """Fetch (and cache) recent recall data from CPSC."""
    now = time.time()
    if _RECALL_CACHE["data"] is not None and now - _RECALL_CACHE["ts"] < cache_seconds:
        return _RECALL_CACHE["data"]  # type: ignore
    try:
        resp = requests.get(CPSC_RECALL_URL, timeout=10)
        if resp.status_code == 200:
            recalls = resp.json()
            # Normalize the relevant fields ahead of time
            for r in recalls:
                r["_ProductNameNorm"] = _normalize_text(r.get("ProductName", ""))
                r["_HazardsNorm"] = _normalize_text(" ".join(r.get("Hazards", [])) if isinstance(r.get("Hazards"), list) else str(r.get("Hazards") or ""))
            _RECALL_CACHE["data"] = recalls[:limit]
            _RECALL_CACHE["ts"] = now
            return _RECALL_CACHE["data"]  # type: ignore
    except Exception as e:
        # Fails silently but safe; just return empty
        print("Error fetching CPSC recalls:", e)
    return []

def check_recalls(listing: ListingPack, recalls_data: List[Dict], max_hits: int = 10) -> List[str]:
    """
    Very simple recall match: substring of product name into combined text.
    This is intentionally conservative to reduce false positives.
    """
    text = _normalize_text((listing.titles.get("default", "") + " " + listing.descriptions.get("default", "")))
    if not text:
        return []
    matches = []
    for r in recalls_data:
        pname = r.get("_ProductNameNorm") or ""
        if not pname:
            continue
        # Require a meaningful length to avoid stopword-y matches
        if len(pname) >= 6 and pname in text:
            matches.append(r.get("ProductName", ""))
            if len(matches) >= max_hits:
                break
    return matches

# -----------------------------
# Keyword scanning
# -----------------------------

def _scan_with_patterns(text: str, patterns: List[re.Pattern]) -> List[str]:
    hits = []
    for rgx in patterns:
        if rgx.search(text):
            hits.append(rgx.pattern)
    return hits

def check_banned_and_flags(listing: ListingPack) -> Tuple[Dict[str, List[str]], Dict[str, List[str]]]:
    """
    Returns (banned_hits, soft_flag_hits) per platform using regex patterns.
    """
    banned_per_platform: Dict[str, List[str]] = {}
    flags_per_platform: Dict[str, List[str]] = {}
    for platform, policy in PLATFORM_POLICIES.items():
        text = _platform_text(listing, platform)
        hard = _compile_patterns(policy.hard_bans)
        soft = _compile_patterns(policy.soft_flags)
        bh = _scan_with_patterns(text, hard)
        fh = _scan_with_patterns(text, soft)
        if bh:
            banned_per_platform[platform] = bh
        if fh:
            flags_per_platform[platform] = fh
    return banned_per_platform, flags_per_platform

# -----------------------------
# Public API
# -----------------------------

def policy_scan(listing: ListingPack, recalls_cache_seconds: int = 3600) -> Dict:
    """
    Run all policy checks and return results.

    Returns dict with:
    - blocked (bool): true if any platform has hard bans or recall hits
    - banned_keywords (legacy compat): {platform: [patterns]}
    - soft_flags: {platform: [patterns]}
    - recall_matches (legacy compat): [product names]
    - guidance: [human hints]
    - score: simple 0-100 safety heuristic (100 = safest)
    """
    results: Dict = {}
    guidance: List[str] = []

    # 1) Keyword scans
    banned_hits, flag_hits = check_banned_and_flags(listing)

    # 2) Recalls
    recalls_data = fetch_cpsc_recalls(cache_seconds=recalls_cache_seconds)
    recall_hits = check_recalls(listing, recalls_data)

    # 3) Compose results
    blocked = bool(banned_hits) or bool(recall_hits)

    # Heuristic safety score (start at 100, subtract for issues)
    score = 100
    score -= 20 * sum(len(v) for v in banned_hits.values())
    score -= 5 * sum(len(v) for v in flag_hits.values())
    score -= 25 * len(recall_hits)
    score = max(0, min(100, score))

    # Human guidance
    if banned_hits:
        guidance.append("Remove or rephrase terms that imply replicas/counterfeits, weapons, or ivory.")
    if "children_cpsc" in " ".join(sum(flag_hits.values(), [])):
        guidance.append("Children’s items may require CPSIA compliance statements; verify safety and labeling.")
    if "lithium" in " ".join(sum(flag_hits.values(), [])):
        guidance.append("If item includes batteries, review carrier shipping rules for lithium batteries.")
    if recall_hits:
        guidance.append("Item text may match recalled products; verify model/brand before posting.")
    if not guidance:
        guidance.append("No critical issues detected. Proceed, but always follow platform-specific rules.")

    # Legacy keys + expanded detail
    results["blocked"] = blocked
    results["banned_keywords"] = banned_hits  # legacy-compatible
    results["soft_flags"] = flag_hits
    results["recall_matches"] = recall_hits   # legacy-compatible
    results["guidance"] = guidance
    results["score"] = score

    return results
