"""IOCSS data loader — 6 information environments."""
from .models import (
    IOCSSRegistry, InfoEnvironmentRecord, IDRecord, CLRecord, SNRRecord,
    InfoContextType,
)


def _seed_covid_peak(r: IOCSSRegistry):
    env = InfoEnvironmentRecord(
        env_id="covid_peak_2020",
        name="COVID-19 Peak Information Environment 2020",
        context_type=InfoContextType.HEALTH_CRISIS,
        peak_year=2020,
        description="Maximum information saturation during COVID-19 peak with extreme noise and contradictions",
    )
    # ID: volume=85, diversity=88, frequency=82 → 85.0 CRITICAL
    id_r = IDRecord(volume_score=85.0, source_diversity=88.0, update_frequency=82.0)
    # CL: complexity=82, contradiction=85, demand=80 → 82.33 OVERWHELMING
    cl = CLRecord(complexity=82.0, contradiction_level=85.0, processing_demand=80.0)
    # SNR: meaningful=22, accuracy=20, clarity=25 → 22.33 LOW
    snr = SNRRecord(meaningful_content_pct=22.0, accuracy_rate=20.0, signal_clarity=25.0)
    r.add(env, id_r, cl, snr)


def _seed_ukraine_cycle(r: IOCSSRegistry):
    env = InfoEnvironmentRecord(
        env_id="ukraine_2022_cycle",
        name="Ukraine War Information Cycle 2022",
        context_type=InfoContextType.CONFLICT,
        peak_year=2022,
        description="High-density war coverage cycle with propaganda embedding and partial signal retention",
    )
    # ID: volume=78, diversity=80, frequency=75 → 77.67 CRITICAL
    id_r = IDRecord(volume_score=78.0, source_diversity=80.0, update_frequency=75.0)
    # CL: complexity=72, contradiction=75, demand=70 → 72.33 HIGH (boundary ≤75)
    cl = CLRecord(complexity=72.0, contradiction_level=75.0, processing_demand=70.0)
    # SNR: meaningful=35, accuracy=38, clarity=32 → 35.0 MODERATE
    snr = SNRRecord(meaningful_content_pct=35.0, accuracy_rate=38.0, signal_clarity=32.0)
    r.add(env, id_r, cl, snr)


def _seed_election_2024(r: IOCSSRegistry):
    env = InfoEnvironmentRecord(
        env_id="election_2024_cycle",
        name="US Election 2024 Information Cycle",
        context_type=InfoContextType.ELECTORAL,
        peak_year=2024,
        description="Dense electoral information environment with high contradictions and low signal quality",
    )
    # ID: volume=72, diversity=75, frequency=70 → 72.33 HIGH
    id_r = IDRecord(volume_score=72.0, source_diversity=75.0, update_frequency=70.0)
    # CL: complexity=65, contradiction=68, demand=62 → 65.0 HIGH
    cl = CLRecord(complexity=65.0, contradiction_level=68.0, processing_demand=62.0)
    # SNR: meaningful=25, accuracy=22, clarity=28 → 25.0 LOW (boundary ≤25)
    snr = SNRRecord(meaningful_content_pct=25.0, accuracy_rate=22.0, signal_clarity=28.0)
    r.add(env, id_r, cl, snr)


def _seed_ai_hype(r: IOCSSRegistry):
    env = InfoEnvironmentRecord(
        env_id="ai_hype_2023",
        name="AI Hype Cycle 2023",
        context_type=InfoContextType.TECH_HYPE,
        peak_year=2023,
        description="Accelerating AI discourse with moderate signal retention amid hype saturation",
    )
    # ID: volume=65, diversity=68, frequency=62 → 65.0 HIGH
    id_r = IDRecord(volume_score=65.0, source_diversity=68.0, update_frequency=62.0)
    # CL: complexity=55, contradiction=58, demand=52 → 55.0 HIGH
    cl = CLRecord(complexity=55.0, contradiction_level=58.0, processing_demand=52.0)
    # SNR: meaningful=42, accuracy=45, clarity=40 → 42.33 MODERATE
    snr = SNRRecord(meaningful_content_pct=42.0, accuracy_rate=45.0, signal_clarity=40.0)
    r.add(env, id_r, cl, snr)


def _seed_financial_crisis(r: IOCSSRegistry):
    env = InfoEnvironmentRecord(
        env_id="financial_crisis_2022",
        name="Financial Crisis Information Cycle 2022",
        context_type=InfoContextType.FINANCIAL,
        peak_year=2022,
        description="Structured financial crisis coverage with higher signal quality than social-media-driven events",
    )
    # ID: volume=55, diversity=58, frequency=52 → 55.0 HIGH
    id_r = IDRecord(volume_score=55.0, source_diversity=58.0, update_frequency=52.0)
    # CL: complexity=45, contradiction=48, demand=42 → 45.0 MODERATE
    cl = CLRecord(complexity=45.0, contradiction_level=48.0, processing_demand=42.0)
    # SNR: meaningful=58, accuracy=55, clarity=62 → 58.33 HIGH
    snr = SNRRecord(meaningful_content_pct=58.0, accuracy_rate=55.0, signal_clarity=62.0)
    r.add(env, id_r, cl, snr)


def _seed_outrage_loop(r: IOCSSRegistry):
    env = InfoEnvironmentRecord(
        env_id="social_media_outrage_loop",
        name="Social Media Outrage Loop",
        context_type=InfoContextType.SOCIAL_MEDIA,
        peak_year=2023,
        description="Perpetual outrage cycle with maximum information density and near-zero signal quality",
    )
    # ID: volume=88, diversity=90, frequency=85 → 87.67 CRITICAL
    id_r = IDRecord(volume_score=88.0, source_diversity=90.0, update_frequency=85.0)
    # CL: complexity=78, contradiction=80, demand=75 → 77.67 OVERWHELMING
    cl = CLRecord(complexity=78.0, contradiction_level=80.0, processing_demand=75.0)
    # SNR: meaningful=12, accuracy=10, clarity=15 → 12.33 LOW
    snr = SNRRecord(meaningful_content_pct=12.0, accuracy_rate=10.0, signal_clarity=15.0)
    r.add(env, id_r, cl, snr)


def populate_iocss_registry(r: IOCSSRegistry) -> IOCSSRegistry:
    _seed_covid_peak(r)
    _seed_ukraine_cycle(r)
    _seed_election_2024(r)
    _seed_ai_hype(r)
    _seed_financial_crisis(r)
    _seed_outrage_loop(r)
    return r
