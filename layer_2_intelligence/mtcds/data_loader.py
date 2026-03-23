"""MTCDS data loader — 7 media entities."""
from .models import (
    MTCDSRegistry, MediaEntityRecord, TSRecord, CDRecord, AMRRecord,
    MediaType,
)


def _seed_cnn(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="cnn",
        name="CNN",
        media_type=MediaType.BROADCAST,
        founded=1980,
        description="Major US cable news network with declining audience trust post-2020",
    )
    # TS: accuracy=52, reliability=48, independence=55 → 51.67 MODERATE_TRUST
    ts = TSRecord(perceived_accuracy=52.0, reliability=48.0, independence=55.0)
    # CD: magnitude=55, consistency=52, shift=58 → 55.0 SIGNIFICANT_DRIFT
    cd = CDRecord(drift_magnitude=55.0, direction_consistency=52.0, audience_perception_shift=58.0)
    # AMR: outflow=42, competitive=45, platform=40 → 42.33 MODERATE
    amr = AMRRecord(outflow_rate=42.0, competitive_gain=45.0, platform_shift=40.0)
    r.add(ent, ts, cd, amr)


def _seed_fox_news(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="fox_news",
        name="Fox News",
        media_type=MediaType.BROADCAST,
        founded=1996,
        description="Right-leaning US cable news network with partisan trust polarization",
    )
    # TS: accuracy=38, reliability=35, independence=42 → 38.33 LOW_TRUST
    ts = TSRecord(perceived_accuracy=38.0, reliability=35.0, independence=42.0)
    # CD: magnitude=65, consistency=68, shift=62 → 65.0 SIGNIFICANT_DRIFT
    cd = CDRecord(drift_magnitude=65.0, direction_consistency=68.0, audience_perception_shift=62.0)
    # AMR: outflow=38, competitive=40, platform=35 → 37.67 MODERATE
    amr = AMRRecord(outflow_rate=38.0, competitive_gain=40.0, platform_shift=35.0)
    r.add(ent, ts, cd, amr)


def _seed_bbc(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="bbc",
        name="BBC",
        media_type=MediaType.BROADCAST,
        founded=1927,
        description="British public broadcaster with high global credibility but growing UK trust drift",
    )
    # TS: accuracy=72, reliability=75, independence=70 → 72.33 MODERATE_TRUST
    ts = TSRecord(perceived_accuracy=72.0, reliability=75.0, independence=70.0)
    # CD: magnitude=28, consistency=25, shift=30 → 27.67 DRIFTING
    cd = CDRecord(drift_magnitude=28.0, direction_consistency=25.0, audience_perception_shift=30.0)
    # AMR: outflow=22, competitive=25, platform=20 → 22.33 LOW
    amr = AMRRecord(outflow_rate=22.0, competitive_gain=25.0, platform_shift=20.0)
    r.add(ent, ts, cd, amr)


def _seed_reuters(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="reuters",
        name="Reuters",
        media_type=MediaType.WIRE,
        founded=1851,
        description="Global wire service with highest institutional trust and minimal credibility drift",
    )
    # TS: accuracy=80, reliability=82, independence=78 → 80.0 HIGH_TRUST
    ts = TSRecord(perceived_accuracy=80.0, reliability=82.0, independence=78.0)
    # CD: magnitude=15, consistency=18, shift=12 → 15.0 STABLE
    cd = CDRecord(drift_magnitude=15.0, direction_consistency=18.0, audience_perception_shift=12.0)
    # AMR: outflow=15, competitive=18, platform=12 → 15.0 LOW
    amr = AMRRecord(outflow_rate=15.0, competitive_gain=18.0, platform_shift=12.0)
    r.add(ent, ts, cd, amr)


def _seed_substack(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="substack_independent",
        name="Substack Independent Media",
        media_type=MediaType.DIGITAL,
        founded=2017,
        description="Independent newsletter platform with growing trust among audiences fleeing legacy media",
    )
    # TS: accuracy=58, reliability=55, independence=52 → 55.0 MODERATE_TRUST
    ts = TSRecord(perceived_accuracy=58.0, reliability=55.0, independence=52.0)
    # CD: magnitude=20, consistency=22, shift=18 → 20.0 STABLE
    cd = CDRecord(drift_magnitude=20.0, direction_consistency=22.0, audience_perception_shift=18.0)
    # AMR: outflow=55, competitive=58, platform=52 → 55.0 HIGH
    amr = AMRRecord(outflow_rate=55.0, competitive_gain=58.0, platform_shift=52.0)
    r.add(ent, ts, cd, amr)


def _seed_twitter_x(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="twitter_x_platform",
        name="Twitter/X Platform",
        media_type=MediaType.SOCIAL,
        founded=2006,
        description="Social media platform undergoing rapid credibility collapse under new ownership",
    )
    # TS: accuracy=28, reliability=25, independence=32 → 28.33 LOW_TRUST
    ts = TSRecord(perceived_accuracy=28.0, reliability=25.0, independence=32.0)
    # CD: magnitude=78, consistency=80, shift=75 → 77.67 COLLAPSED
    cd = CDRecord(drift_magnitude=78.0, direction_consistency=80.0, audience_perception_shift=75.0)
    # AMR: outflow=72, competitive=75, platform=70 → 72.33 HIGH
    amr = AMRRecord(outflow_rate=72.0, competitive_gain=75.0, platform_shift=70.0)
    r.add(ent, ts, cd, amr)


def _seed_joe_rogan(r: MTCDSRegistry):
    ent = MediaEntityRecord(
        entity_id="joe_rogan_podcast",
        name="Joe Rogan Experience",
        media_type=MediaType.PODCAST,
        founded=2009,
        description="Dominant podcast platform with polarised trust and high audience migration from legacy media",
    )
    # TS: accuracy=58, reliability=55, independence=52 → 55.0 MODERATE_TRUST
    ts = TSRecord(perceived_accuracy=58.0, reliability=55.0, independence=52.0)
    # CD: magnitude=35, consistency=38, shift=32 → 35.0 DRIFTING
    cd = CDRecord(drift_magnitude=35.0, direction_consistency=38.0, audience_perception_shift=32.0)
    # AMR: outflow=82, competitive=85, platform=80 → 82.33 CRITICAL
    amr = AMRRecord(outflow_rate=82.0, competitive_gain=85.0, platform_shift=80.0)
    r.add(ent, ts, cd, amr)


def populate_mtcds_registry(r: MTCDSRegistry) -> MTCDSRegistry:
    _seed_cnn(r)
    _seed_fox_news(r)
    _seed_bbc(r)
    _seed_reuters(r)
    _seed_substack(r)
    _seed_twitter_x(r)
    _seed_joe_rogan(r)
    return r
