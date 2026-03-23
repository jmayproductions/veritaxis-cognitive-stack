"""
Funding Analysis
================

Tracks funding transparency of media sources.
Integrates the media_ownership SQLite DB when available, with a
hardcoded fallback of 9 known profiles.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger("veritaxis.credibility.funding")


class FundingTransparency(Enum):
    TRANSPARENT = "transparent"          # 1.0 — public funding disclosures
    PARTIALLY_TRANSPARENT = "partial"    # 0.6
    OPAQUE = "opaque"                    # 0.2
    STATE_FUNDED = "state_funded"        # 0.1
    UNKNOWN = "unknown"                  # 0.3


_TRANSPARENCY_SCORES: Dict[FundingTransparency, float] = {
    FundingTransparency.TRANSPARENT: 1.0,
    FundingTransparency.PARTIALLY_TRANSPARENT: 0.6,
    FundingTransparency.OPAQUE: 0.2,
    FundingTransparency.STATE_FUNDED: 0.1,
    FundingTransparency.UNKNOWN: 0.3,
}

# Map DB transparency string → enum
_STR_TO_ENUM: Dict[str, FundingTransparency] = {
    "transparent": FundingTransparency.TRANSPARENT,
    "partial": FundingTransparency.PARTIALLY_TRANSPARENT,
    "opaque": FundingTransparency.OPAQUE,
    "state_funded": FundingTransparency.STATE_FUNDED,
    "unknown": FundingTransparency.UNKNOWN,
}


@dataclass
class FundingProfile:
    """Funding transparency profile for a source."""
    source_name: str
    transparency: FundingTransparency
    known_funders: List[str] = field(default_factory=list)
    state_affiliated: bool = False
    notes: str = ""
    score: float = 0.3
    # Extended fields from media_ownership DB (None if only hardcoded)
    parent_company: Optional[str] = None
    owner: Optional[str] = None
    funding_type: Optional[str] = None
    country: Optional[str] = None
    mbfc_bias: Optional[str] = None
    mbfc_factual: Optional[str] = None
    ad_fontes_reliability: Optional[float] = None
    ad_fontes_bias: Optional[float] = None


# Pre-loaded known profiles (fallback when DB unavailable)
_KNOWN_PROFILES: Dict[str, FundingProfile] = {
    "RT": FundingProfile("RT", FundingTransparency.STATE_FUNDED, ["Russian government"], True, "State-funded Russian media", 0.1),
    "BBC": FundingProfile("BBC", FundingTransparency.TRANSPARENT, ["UK licence fee"], False, "Publicly funded UK broadcaster", 0.9),
    "CNN": FundingProfile("CNN", FundingTransparency.PARTIALLY_TRANSPARENT, ["Warner Bros. Discovery"], False, "", 0.6),
    "Al Jazeera": FundingProfile("Al Jazeera", FundingTransparency.STATE_FUNDED, ["Qatar government"], True, "State-funded Qatari network", 0.15),
    "TASS": FundingProfile("TASS", FundingTransparency.STATE_FUNDED, ["Russian government"], True, "Russian state news agency", 0.1),
    "Xinhua": FundingProfile("Xinhua", FundingTransparency.STATE_FUNDED, ["PRC government"], True, "Chinese state news agency", 0.1),
    "Global Times": FundingProfile("Global Times", FundingTransparency.STATE_FUNDED, ["PRC government"], True, "Chinese state tabloid", 0.1),
    "Reuters": FundingProfile("Reuters", FundingTransparency.TRANSPARENT, ["Thomson Reuters"], False, "", 0.9),
    "AP": FundingProfile("AP", FundingTransparency.TRANSPARENT, ["Non-profit cooperative"], False, "", 0.9),
}

# Graceful import of DB backend
try:
    import backend.storage.media_ownership_db as _ownership_db
    _OWNERSHIP_DB_AVAILABLE = True
except Exception:
    _OWNERSHIP_DB_AVAILABLE = False
    logger.info("[FundingAnalysis] media_ownership DB not available — using hardcoded profiles only")


def _db_row_to_profile(row: Dict[str, Any]) -> FundingProfile:
    """Convert a media_ownership DB row dict into a FundingProfile."""
    transparency_str = row.get("transparency", "unknown")
    transparency = _STR_TO_ENUM.get(transparency_str, FundingTransparency.UNKNOWN)
    score = _TRANSPARENCY_SCORES.get(transparency, 0.3)
    funders = row.get("known_funders", [])
    if isinstance(funders, str):
        import json
        try:
            funders = json.loads(funders)
        except (json.JSONDecodeError, TypeError):
            funders = []
    return FundingProfile(
        source_name=row.get("display_name") or row.get("source_name", ""),
        transparency=transparency,
        known_funders=funders if isinstance(funders, list) else [],
        state_affiliated=bool(row.get("state_affiliated")),
        notes=row.get("notes", ""),
        score=score,
        parent_company=row.get("parent_company"),
        owner=row.get("owner"),
        funding_type=row.get("funding_type"),
        country=row.get("country"),
        mbfc_bias=row.get("mbfc_bias"),
        mbfc_factual=row.get("mbfc_factual"),
        ad_fontes_reliability=row.get("ad_fontes_reliability"),
        ad_fontes_bias=row.get("ad_fontes_bias"),
    )


class FundingAnalysis:
    """
    Provides funding transparency scores for sources.
    Queries the media_ownership SQLite DB when available,
    with a hardcoded fallback for the 9 canonical sources.
    """

    def __init__(self):
        self._profiles: Dict[str, FundingProfile] = dict(_KNOWN_PROFILES)
        self._db_available = _OWNERSHIP_DB_AVAILABLE
        if self._db_available:
            db_count = _ownership_db.count()
            logger.info("[FundingAnalysis] media_ownership DB has %d sources", db_count)
        logger.info(
            "FundingAnalysis loaded (%d hardcoded profiles, DB=%s)",
            len(self._profiles), self._db_available,
        )

    def _lookup_db(self, source_name: str) -> Optional[FundingProfile]:
        """Try the DB first (case-insensitive, canonical key)."""
        if not self._db_available:
            return None
        row = _ownership_db.get_source(source_name)
        if row:
            return _db_row_to_profile(row)
        return None

    def get_score(self, source_name: str) -> float:
        # Check DB first
        db_profile = self._lookup_db(source_name)
        if db_profile:
            return db_profile.score
        # Then hardcoded
        profile = self._profiles.get(source_name)
        if profile:
            return profile.score
        return _TRANSPARENCY_SCORES[FundingTransparency.UNKNOWN]

    def get_profile(self, source_name: str) -> Optional[FundingProfile]:
        db_profile = self._lookup_db(source_name)
        if db_profile:
            return db_profile
        return self._profiles.get(source_name)

    def set_profile(self, profile: FundingProfile) -> None:
        profile.score = _TRANSPARENCY_SCORES.get(profile.transparency, 0.3)
        self._profiles[profile.source_name] = profile
        # Also persist to DB if available
        if self._db_available:
            _ownership_db.upsert_source({
                "source_name": profile.source_name,
                "display_name": profile.source_name,
                "parent_company": profile.parent_company,
                "owner": profile.owner,
                "funding_type": profile.funding_type or profile.transparency.value,
                "country": profile.country,
                "state_affiliated": profile.state_affiliated,
                "mbfc_bias": profile.mbfc_bias,
                "mbfc_factual": profile.mbfc_factual,
                "ad_fontes_reliability": profile.ad_fontes_reliability,
                "ad_fontes_bias": profile.ad_fontes_bias,
                "transparency": profile.transparency.value,
                "known_funders": profile.known_funders,
                "notes": profile.notes,
            })

    def get_all_profiles(self) -> List[FundingProfile]:
        """Return all known profiles — DB sources merged with hardcoded."""
        seen = set()
        result = []
        # DB first (more comprehensive)
        if self._db_available:
            for row in _ownership_db.search_sources(limit=5000):
                p = _db_row_to_profile(row)
                result.append(p)
                seen.add(p.source_name)
        # Then hardcoded (fill gaps)
        for name, p in self._profiles.items():
            if name not in seen:
                result.append(p)
        return result

    def is_state_affiliated(self, source_name: str) -> bool:
        db_profile = self._lookup_db(source_name)
        if db_profile:
            return db_profile.state_affiliated
        p = self._profiles.get(source_name)
        return p.state_affiliated if p else False
