"""ESLINS data loader — 6 elite signal events."""
from .models import (
    ESLINSRegistry, EliteSignalRecord, LSSRecord, ECSRecord, PNIRecord,
    SignalCategory,
)


def _seed_davos_ai(r: ESLINSRegistry):
    ev = EliteSignalRecord(
        event_id="davos_ai_consensus_2023",
        name="Davos AI Governance Consensus 2023",
        category=SignalCategory.TECH,
        year=2023,
        description="WEF-coordinated elite consensus on AI regulation pre-dating public debate",
        source_type="think_tank",
    )
    # LSS: credibility=72, volume=75, timing=70 → 72.33 HIGH
    lss = LSSRecord(credibility=72.0, volume=75.0, timing_advantage=70.0)
    # ECS: signatory=85, breadth=88, backing=82 → 85.0 CRITICAL
    ecs = ECSRecord(signatory_influence=85.0, consensus_breadth=88.0, institutional_backing=82.0)
    # PNI: lead=78, speed=80, lag=75 → 77.67 CRITICAL
    pni = PNIRecord(narrative_lead_time=78.0, adoption_speed=80.0, public_lag=75.0)
    r.add(ev, lss, ecs, pni)


def _seed_fed_rate(r: ESLINSRegistry):
    ev = EliteSignalRecord(
        event_id="fed_rate_insider_signal",
        name="Federal Reserve Rate Signal Leak 2022",
        category=SignalCategory.FINANCIAL,
        year=2022,
        description="Pre-announcement signals of Fed rate hike cycle visible in elite financial networks",
        source_type="financial_institution",
    )
    # LSS: credibility=82, volume=85, timing=80 → 82.33 CRITICAL
    lss = LSSRecord(credibility=82.0, volume=85.0, timing_advantage=80.0)
    # ECS: signatory=65, breadth=68, backing=62 → 65.0 HIGH
    ecs = ECSRecord(signatory_influence=65.0, consensus_breadth=68.0, institutional_backing=62.0)
    # PNI: lead=70, speed=72, lag=68 → 70.0 HIGH
    pni = PNIRecord(narrative_lead_time=70.0, adoption_speed=72.0, public_lag=68.0)
    r.add(ev, lss, ecs, pni)


def _seed_ukraine_nato(r: ESLINSRegistry):
    ev = EliteSignalRecord(
        event_id="ukraine_nato_private_briefings",
        name="Ukraine-NATO Private Briefings Pre-Invasion",
        category=SignalCategory.GEOPOLITICAL,
        year=2022,
        description="Private intelligence briefings to elite actors predating public Ukraine invasion coverage",
        source_type="government_briefing",
    )
    # LSS: credibility=78, volume=80, timing=75 → 77.67 CRITICAL
    lss = LSSRecord(credibility=78.0, volume=80.0, timing_advantage=75.0)
    # ECS: signatory=72, breadth=75, backing=70 → 72.33 HIGH
    ecs = ECSRecord(signatory_influence=72.0, consensus_breadth=75.0, institutional_backing=70.0)
    # PNI: lead=45, speed=48, lag=42 → 45.0 MODERATE
    pni = PNIRecord(narrative_lead_time=45.0, adoption_speed=48.0, public_lag=42.0)
    r.add(ev, lss, ecs, pni)


def _seed_antitrust(r: ESLINSRegistry):
    ev = EliteSignalRecord(
        event_id="big_tech_antitrust_lobbying",
        name="Big Tech Antitrust Lobbying Signal 2021",
        category=SignalCategory.POLICY,
        year=2021,
        description="Coordinated lobbying narratives seeded in elite policy circles before congressional debate",
        source_type="lobbying_firm",
    )
    # LSS: credibility=55, volume=58, timing=52 → 55.0 HIGH
    lss = LSSRecord(credibility=55.0, volume=58.0, timing_advantage=52.0)
    # ECS: signatory=48, breadth=52, backing=45 → 48.33 MODERATE
    ecs = ECSRecord(signatory_influence=48.0, consensus_breadth=52.0, institutional_backing=45.0)
    # PNI: lead=38, speed=40, lag=35 → 37.67 MODERATE
    pni = PNIRecord(narrative_lead_time=38.0, adoption_speed=40.0, public_lag=35.0)
    r.add(ev, lss, ecs, pni)


def _seed_cbdc(r: ESLINSRegistry):
    ev = EliteSignalRecord(
        event_id="cbdc_elite_consensus",
        name="CBDC Elite Consensus Signal 2022",
        category=SignalCategory.FINANCIAL,
        year=2022,
        description="Central bank digital currency consensus coordinated through BIS and elite financial circles",
        source_type="central_bank_network",
    )
    # LSS: credibility=68, volume=70, timing=65 → 67.67 HIGH
    lss = LSSRecord(credibility=68.0, volume=70.0, timing_advantage=65.0)
    # ECS: signatory=78, breadth=82, backing=80 → 80.0 CRITICAL
    ecs = ECSRecord(signatory_influence=78.0, consensus_breadth=82.0, institutional_backing=80.0)
    # PNI: lead=55, speed=58, lag=52 → 55.0 HIGH
    pni = PNIRecord(narrative_lead_time=55.0, adoption_speed=58.0, public_lag=52.0)
    r.add(ev, lss, ecs, pni)


def _seed_event_201(r: ESLINSRegistry):
    ev = EliteSignalRecord(
        event_id="event_201_pandemic_signal",
        name="Event 201 Pandemic Simulation Signal 2019",
        category=SignalCategory.HEALTH,
        year=2019,
        description="Elite simulation event signalling pandemic response narratives 3 months before COVID emergence",
        source_type="wef_jhu_simulation",
    )
    # LSS: credibility=88, volume=90, timing=85 → 87.67 CRITICAL
    lss = LSSRecord(credibility=88.0, volume=90.0, timing_advantage=85.0)
    # ECS: signatory=82, breadth=85, backing=80 → 82.33 CRITICAL
    ecs = ECSRecord(signatory_influence=82.0, consensus_breadth=85.0, institutional_backing=80.0)
    # PNI: lead=85, speed=88, lag=82 → 85.0 CRITICAL
    pni = PNIRecord(narrative_lead_time=85.0, adoption_speed=88.0, public_lag=82.0)
    r.add(ev, lss, ecs, pni)


def populate_eslins_registry(r: ESLINSRegistry) -> ESLINSRegistry:
    _seed_davos_ai(r)
    _seed_fed_rate(r)
    _seed_ukraine_nato(r)
    _seed_antitrust(r)
    _seed_cbdc(r)
    _seed_event_201(r)
    return r
