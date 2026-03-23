"""AAPBS — Data Loader."""
from __future__ import annotations
from .models import AAPBSRegistry, PlatformRecord, ABSRecord, RDIRecord, PDSRecord, PlatformType


def populate_aapbs_registry(r: AAPBSRegistry) -> None:
    _seed_platforms(r); _seed_abs(r); _seed_rdi(r); _seed_pds(r)


def _seed_platforms(r: AAPBSRegistry) -> None:
    for p in [
        PlatformRecord("twitter_x",   "Twitter / X",   PlatformType.SOCIAL_MEDIA, "Microblogging + news distribution platform.",    500),
        PlatformRecord("youtube",     "YouTube",        PlatformType.VIDEO,        "Video hosting with recommendation algorithm.",    2500),
        PlatformRecord("facebook",    "Facebook",       PlatformType.SOCIAL_MEDIA, "Largest social network with feed algorithm.",     2900),
        PlatformRecord("tiktok",      "TikTok",         PlatformType.VIDEO,        "Short-form video with opaque recommendation AI.", 1500),
        PlatformRecord("instagram",   "Instagram",      PlatformType.SOCIAL_MEDIA, "Visual platform with explore/algorithm feed.",    2000),
        PlatformRecord("reddit",      "Reddit",         PlatformType.FORUM,        "Community-driven voting with some algo features.", 800),
        PlatformRecord("google_news", "Google News",    PlatformType.NEWS_AGG,     "AI-curated news aggregation from publishers.",    800),
    ]:
        r.platforms[p.platform_id] = p


def _seed_abs(r: AAPBSRegistry) -> None:
    for rec in [
        ABSRecord("twitter_x",   72, 78, 68),
        ABSRecord("youtube",     65, 70, 72),
        ABSRecord("facebook",    80, 85, 82),
        ABSRecord("tiktok",      88, 90, 85),
        ABSRecord("instagram",   62, 68, 65),
        ABSRecord("reddit",      40, 35, 42),
        ABSRecord("google_news", 55, 60, 58),
    ]:
        rec.derive(); r.abs_records[rec.platform_id] = rec


def _seed_rdi(r: AAPBSRegistry) -> None:
    for rec in [
        RDIRecord("twitter_x",   62, 70, 75),
        RDIRecord("youtube",     70, 78, 65),
        RDIRecord("facebook",    72, 80, 78),
        RDIRecord("tiktok",      85, 88, 82),
        RDIRecord("instagram",   55, 60, 58),
        RDIRecord("reddit",      38, 42, 35),
        RDIRecord("google_news", 65, 68, 62),
    ]:
        rec.derive(); r.rdi_records[rec.platform_id] = rec


def _seed_pds(r: AAPBSRegistry) -> None:
    for rec in [
        PDSRecord("twitter_x",   80, 85, 78),
        PDSRecord("youtube",     88, 90, 92),
        PDSRecord("facebook",    85, 88, 80),
        PDSRecord("tiktok",      75, 78, 70),
        PDSRecord("instagram",   70, 72, 68),
        PDSRecord("reddit",      45, 40, 38),
        PDSRecord("google_news", 55, 60, 50),
    ]:
        rec.derive(); r.pds_records[rec.platform_id] = rec
