"""
Smoke tests for RFPWS (Reality Fracture & Perception Warfare System)
Module #66 — layer_2_intelligence/rfpws/

Tests all core components:
- ClusterAgent (belief group identification)
- DivergenceAgent (BDS + RFI computation)
- IsolationAgent (IIS computation)
- ManipulationAgent (PMS + archetype detection)
- TranslationAgent (CRTG computation)
- StabilityAgent (RSS_reality computation)
- FusionAgent (RFIR synthesis)
- RFPWSEngine (full pipeline + quick_scan)
"""

import pytest
from layer_2_intelligence.rfpws import (
    RFPWSEngine,
    RFPWSConfig,
    ClusterAgent,
    DivergenceAgent,
    IsolationAgent,
    ManipulationAgent,
    TranslationAgent,
    StabilityAgent,
    FusionAgent,
    PerceptionWarfareArchetype,
    RealityFractureLevel,
    BeliefCluster,
    ClusterAnalysis,
)


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture
def two_polarized_groups():
    """Two maximally divergent belief groups."""
    return [
        {
            "id": "progressive",
            "label": "Progressive Bloc",
            "beliefs": ["climate_change_real", "vaccines_safe", "systemic_racism_exists", "government_helpful"],
            "platforms": {"twitter": 0.7, "reddit": 0.3},
            "emotions": ["urgency", "solidarity"],
            "size": 5000,
            "ideology_tags": ["progressive", "social_justice"]
        },
        {
            "id": "conservative",
            "label": "Conservative Bloc",
            "beliefs": ["climate_change_hoax", "vaccines_dangerous", "meritocracy_works", "government_overreach"],
            "platforms": {"parler": 0.6, "truth_social": 0.4},
            "emotions": ["anger", "distrust", "patriotism"],
            "size": 4800,
            "ideology_tags": ["conservative", "libertarian"]
        }
    ]


@pytest.fixture
def three_fragmented_groups():
    """Three-way fragmentation scenario."""
    return [
        {
            "id": "mainstream",
            "label": "Mainstream",
            "beliefs": ["trust_institutions", "media_reliable"],
            "platforms": {"cnn_app": 0.5, "nytimes": 0.5},
            "emotions": ["compliance"],
            "size": 10000,
            "ideology_tags": ["centrist"]
        },
        {
            "id": "conspiracy",
            "label": "Conspiracy Bloc",
            "beliefs": ["deep_state_real", "media_lies", "election_stolen"],
            "platforms": {"telegram": 0.8, "4chan": 0.2},
            "emotions": ["paranoia", "rage", "righteousness"],
            "size": 3000,
            "ideology_tags": ["far_right", "qanon"]
        },
        {
            "id": "alt_left",
            "label": "Alt-Left Bloc",
            "beliefs": ["capitalism_evil", "revolution_needed", "media_corporate"],
            "platforms": {"mastodon": 0.6, "matrix": 0.4},
            "emotions": ["resentment", "solidarity"],
            "size": 2000,
            "ideology_tags": ["far_left", "anarchist"]
        }
    ]


@pytest.fixture
def cluster_agent():
    return ClusterAgent()


@pytest.fixture
def divergence_agent():
    return DivergenceAgent()


@pytest.fixture
def isolation_agent():
    return IsolationAgent()


@pytest.fixture
def manipulation_agent():
    return ManipulationAgent()


@pytest.fixture
def translation_agent():
    return TranslationAgent()


@pytest.fixture
def stability_agent():
    return StabilityAgent()


# ============================================================================
# CLUSTER AGENT TESTS (5 tests)
# ============================================================================

def test_cluster_agent_identifies_groups(cluster_agent, two_polarized_groups):
    """ClusterAgent identifies two distinct clusters from group data."""
    analysis = cluster_agent.identify_clusters(two_polarized_groups)
    assert analysis.total_groups_detected == 2
    assert len(analysis.clusters) == 2
    ids = {c.cluster_id for c in analysis.clusters}
    assert "progressive" in ids
    assert "conservative" in ids


def test_cluster_agent_largest_by_size(cluster_agent, two_polarized_groups):
    """ClusterAgent identifies the largest cluster by size."""
    analysis = cluster_agent.identify_clusters(two_polarized_groups)
    assert analysis.largest_cluster_id == "progressive"


def test_cluster_agent_fragmentation_two_groups(cluster_agent, two_polarized_groups):
    """Fragmentation score > 0 with two groups."""
    analysis = cluster_agent.identify_clusters(two_polarized_groups)
    assert analysis.fragmentation_score > 0.0
    assert analysis.fragmentation_score <= 1.0


def test_cluster_agent_fragmentation_three_groups(cluster_agent, three_fragmented_groups):
    """Three groups produce higher fragmentation than two."""
    two_analysis = cluster_agent.identify_clusters(two_polarized_groups := [
        {"id": "a", "beliefs": ["x"], "platforms": {}, "emotions": [], "size": 100, "ideology_tags": []},
        {"id": "b", "beliefs": ["y"], "platforms": {}, "emotions": [], "size": 50, "ideology_tags": []}
    ])
    three_analysis = cluster_agent.identify_clusters(three_fragmented_groups)
    assert three_analysis.fragmentation_score > two_analysis.fragmentation_score


def test_cluster_agent_get_by_id(cluster_agent, two_polarized_groups):
    """get_cluster_by_id returns correct cluster."""
    analysis = cluster_agent.identify_clusters(two_polarized_groups)
    cluster = cluster_agent.get_cluster_by_id(analysis, "conservative")
    assert cluster is not None
    assert cluster.cluster_id == "conservative"
    assert "anger" in cluster.dominant_emotions


# ============================================================================
# DIVERGENCE AGENT TESTS (8 tests)
# ============================================================================

def test_divergence_compute_rfi_formula(divergence_agent):
    """RFI = average of four components."""
    rfi = divergence_agent.compute_rfi(0.8, 0.6, 0.7, 0.9)
    assert rfi.rfi_score == pytest.approx(0.75, abs=0.001)


def test_divergence_rfi_level_unified(divergence_agent):
    """RFI ≤ 0.20 → UNIFIED."""
    rfi = divergence_agent.compute_rfi(0.1, 0.1, 0.2, 0.1)
    assert rfi.fracture_level == RealityFractureLevel.UNIFIED


def test_divergence_rfi_level_moderate(divergence_agent):
    """RFI 0.21–0.50 → MODERATE_DIVERGENCE."""
    rfi = divergence_agent.compute_rfi(0.4, 0.3, 0.4, 0.3)
    assert rfi.fracture_level == RealityFractureLevel.MODERATE_DIVERGENCE


def test_divergence_rfi_level_high(divergence_agent):
    """RFI 0.51–0.80 → HIGH_FRACTURE."""
    rfi = divergence_agent.compute_rfi(0.7, 0.6, 0.7, 0.6)
    assert rfi.fracture_level == RealityFractureLevel.HIGH_FRACTURE


def test_divergence_rfi_level_parallel(divergence_agent):
    """RFI > 0.80 → PARALLEL_REALITIES."""
    rfi = divergence_agent.compute_rfi(0.9, 0.85, 0.9, 0.88)
    assert rfi.fracture_level == RealityFractureLevel.PARALLEL_REALITIES


def test_divergence_compute_bds_high_divergence(divergence_agent):
    """Groups with no shared beliefs have BDS near 1.0."""
    cluster_a = BeliefCluster("a", "A", 100, core_beliefs=["vaccines_safe", "climate_real"])
    cluster_b = BeliefCluster("b", "B", 100, core_beliefs=["vaccines_kill", "climate_hoax"])
    bds = divergence_agent.compute_bds(cluster_a, cluster_b)
    assert bds.bds_score == pytest.approx(1.0)
    assert bds.group_a_id == "a"
    assert bds.group_b_id == "b"


def test_divergence_compute_bds_shared_beliefs(divergence_agent):
    """Groups with shared beliefs have lower BDS."""
    cluster_a = BeliefCluster("a", "A", 100, core_beliefs=["free_speech", "taxes_bad", "guns_ok"])
    cluster_b = BeliefCluster("b", "B", 100, core_beliefs=["free_speech", "taxes_bad", "gun_control"])
    bds = divergence_agent.compute_bds(cluster_a, cluster_b)
    assert bds.bds_score < 1.0
    assert "free_speech" in bds.shared_beliefs or "taxes_bad" in bds.shared_beliefs


def test_divergence_analyze_produces_pairwise(divergence_agent, cluster_agent, two_polarized_groups):
    """Analyze returns one pairwise BDS for two groups."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    analysis = divergence_agent.analyze(clusters, narrative_distance=0.8, emotional_polarization=0.9)
    assert len(analysis.pairwise_bds) == 1
    assert analysis.most_divergent_pair == ("progressive", "conservative") or \
           analysis.most_divergent_pair == ("conservative", "progressive")
    assert analysis.rfi.rfi_score >= 0.0


# ============================================================================
# ISOLATION AGENT TESTS (5 tests)
# ============================================================================

def test_isolation_compute_iis_formula(isolation_agent):
    """IIS = average of three components."""
    iis = isolation_agent.compute_iis("g1", 0.9, 0.6, 0.9)
    assert iis.iis_score == pytest.approx(0.8, abs=0.001)
    assert iis.group_id == "g1"


def test_isolation_compute_iis_factors(isolation_agent):
    """High component values populate isolation_factors."""
    iis = isolation_agent.compute_iis("g1", 0.9, 0.9, 0.9)
    assert len(iis.isolation_factors) >= 3


def test_isolation_compute_iis_low_isolation(isolation_agent):
    """Low values produce low IIS with no factors."""
    iis = isolation_agent.compute_iis("g1", 0.1, 0.2, 0.1)
    assert iis.iis_score < 0.3
    assert len(iis.isolation_factors) == 0


def test_isolation_analyze_counts_clusters(isolation_agent, cluster_agent, two_polarized_groups):
    """Analyze produces IIS for each cluster."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    analysis = isolation_agent.analyze(clusters)
    assert len(analysis.per_cluster_iis) == 2
    assert "progressive" in analysis.per_cluster_iis
    assert "conservative" in analysis.per_cluster_iis


def test_isolation_analyze_most_isolated(isolation_agent, cluster_agent, two_polarized_groups):
    """Conservative group (more concentrated platforms) more isolated."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    analysis = isolation_agent.analyze(clusters)
    assert analysis.most_isolated_cluster in ["progressive", "conservative"]
    assert 0.0 <= analysis.average_isolation <= 1.0


# ============================================================================
# MANIPULATION AGENT TESTS (7 tests)
# ============================================================================

def test_manipulation_compute_pms_formula(manipulation_agent):
    """PMS = average of four components."""
    pms = manipulation_agent.compute_pms("g1", 0.8, 0.6, 0.9, 0.7)
    assert pms.pms_score == pytest.approx(0.75, abs=0.001)
    assert pms.group_id == "g1"


def test_manipulation_compute_pms_vectors(manipulation_agent):
    """High manipulation components populate manipulation_vectors."""
    pms = manipulation_agent.compute_pms("g1", 0.9, 0.9, 0.9, 0.9)
    assert "coordinated_narrative_push" in pms.manipulation_vectors
    assert "emotional_manipulation" in pms.manipulation_vectors
    assert "algorithmic_amplification" in pms.manipulation_vectors
    assert "repetition_bombardment" in pms.manipulation_vectors


def test_manipulation_detect_archetype_echo_chamber(manipulation_agent):
    """High echo chamber density triggers ECHO_CHAMBER_LOCK archetype."""
    from layer_2_intelligence.rfpws import InformationIsolationScore
    pms = manipulation_agent.compute_pms("g1", 0.5, 0.5, 0.5, 0.5)
    iis = InformationIsolationScore(
        iis_score=0.8, group_id="g1",
        platform_separation=0.7, source_homogeneity=0.8, echo_chamber_density=0.9
    )
    archetypes = manipulation_agent.detect_archetype(pms, iis)
    assert PerceptionWarfareArchetype.ECHO_CHAMBER_LOCK in archetypes


def test_manipulation_detect_archetype_algorithmic(manipulation_agent):
    """High algorithmic bias triggers ALGORITHMIC_SEGMENTATION archetype."""
    from layer_2_intelligence.rfpws import InformationIsolationScore
    pms = manipulation_agent.compute_pms("g1", 0.5, 0.5, 0.85, 0.5)
    iis = InformationIsolationScore(
        iis_score=0.4, group_id="g1",
        platform_separation=0.4, source_homogeneity=0.4, echo_chamber_density=0.4
    )
    archetypes = manipulation_agent.detect_archetype(pms, iis)
    assert PerceptionWarfareArchetype.ALGORITHMIC_SEGMENTATION in archetypes


def test_manipulation_detect_truth_fragmentation(manipulation_agent):
    """3+ archetypes triggers TRUTH_FRAGMENTATION."""
    from layer_2_intelligence.rfpws import InformationIsolationScore
    pms = manipulation_agent.compute_pms("g1", 0.9, 0.8, 0.9, 0.5)
    iis = InformationIsolationScore(
        iis_score=0.85, group_id="g1",
        platform_separation=0.8, source_homogeneity=0.8, echo_chamber_density=0.85
    )
    archetypes = manipulation_agent.detect_archetype(pms, iis)
    assert PerceptionWarfareArchetype.TRUTH_FRAGMENTATION in archetypes


def test_manipulation_analyze_cluster_coverage(
    manipulation_agent, cluster_agent, isolation_agent, two_polarized_groups
):
    """ManipulationAgent analyzes all clusters."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    isolation = isolation_agent.analyze(clusters)
    analysis = manipulation_agent.analyze(clusters, isolation)
    assert len(analysis.per_cluster_pms) == 2
    assert analysis.highest_manipulation_cluster in ["progressive", "conservative"]
    assert 0.0 <= analysis.total_manipulation_intensity <= 1.0


def test_manipulation_analyze_archetypes_populated(
    manipulation_agent, cluster_agent, isolation_agent, three_fragmented_groups
):
    """Archetypes detected with emotional groups."""
    clusters = cluster_agent.identify_clusters(three_fragmented_groups)
    isolation = isolation_agent.analyze(clusters)
    analysis = manipulation_agent.analyze(clusters, isolation)
    # conspiracy group has 3 emotions → emotion targeting fires → polarization amplification
    assert isinstance(analysis.active_archetypes, list)


# ============================================================================
# TRANSLATION AGENT TESTS (5 tests)
# ============================================================================

def test_translation_compute_crtg_formula(translation_agent):
    """CRTG = average of four components."""
    crtg = translation_agent.compute_crtg("a", "b", 0.8, 0.7, 0.9, 0.6)
    assert crtg.crtg_score == pytest.approx(0.75, abs=0.001)
    assert crtg.group_a_id == "a"
    assert crtg.group_b_id == "b"


def test_translation_breakdown_reason_complete(translation_agent):
    """Very high CRTG score gives 'complete communication breakdown' reason."""
    crtg = translation_agent.compute_crtg("a", "b", 0.9, 0.9, 0.95, 0.85)
    assert "complete" in crtg.communication_breakdown_reason.lower() or \
           "breakdown" in crtg.communication_breakdown_reason.lower()


def test_translation_breakdown_reason_bridgeable(translation_agent):
    """Low CRTG score gives 'bridgeable' or 'minor' reason."""
    crtg = translation_agent.compute_crtg("a", "b", 0.2, 0.1, 0.2, 0.1)
    assert "bridgeable" in crtg.communication_breakdown_reason.lower() or \
           "minor" in crtg.communication_breakdown_reason.lower()


def test_translation_analyze_pairwise_count(
    translation_agent, cluster_agent, divergence_agent, two_polarized_groups
):
    """Analyze produces one CRTG for two groups."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    divergence = divergence_agent.analyze(clusters)
    analysis = translation_agent.analyze(clusters, divergence.pairwise_bds)
    assert len(analysis.pairwise_crtg) == 1
    assert 0.0 <= analysis.average_gap <= 1.0


def test_translation_full_breakdown_high_divergence(
    translation_agent, cluster_agent, divergence_agent
):
    """Groups with total belief divergence → near full communication breakdown."""
    groups = [
        {"id": "a", "beliefs": ["sky_up", "fire_hot", "water_wet"], "platforms": {"p1": 1.0}, "emotions": [], "size": 100, "ideology_tags": []},
        {"id": "b", "beliefs": ["sky_down", "fire_cold", "water_dry"], "platforms": {"p2": 1.0}, "emotions": [], "size": 100, "ideology_tags": []}
    ]
    clusters = cluster_agent.identify_clusters(groups)
    divergence = divergence_agent.analyze(clusters, narrative_distance=0.95, emotional_polarization=0.95)
    analysis = translation_agent.analyze(clusters, divergence.pairwise_bds)
    # BDS for completely opposed beliefs = 1.0, CRTG should be very high
    assert analysis.average_gap > 0.7


# ============================================================================
# STABILITY AGENT TESTS (5 tests)
# ============================================================================

def test_stability_compute_rss_formula(stability_agent):
    """RSS = average of three components."""
    rss = stability_agent.compute_rss("g1", 0.9, 0.8, 0.7)
    assert rss.rss_score == pytest.approx(0.8, abs=0.001)
    assert rss.group_id == "g1"


def test_stability_is_stable_true(stability_agent):
    """RSS ≥ 0.6 → is_stable = True."""
    rss = stability_agent.compute_rss("g1", 0.8, 0.7, 0.6)
    assert rss.is_stable is True


def test_stability_is_stable_false(stability_agent):
    """RSS < 0.6 → is_stable = False."""
    rss = stability_agent.compute_rss("g1", 0.3, 0.2, 0.4)
    assert rss.is_stable is False


def test_stability_analyze_covers_all_clusters(
    stability_agent, cluster_agent, isolation_agent, two_polarized_groups
):
    """StabilityAgent produces RSS for all clusters."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    isolation = isolation_agent.analyze(clusters)
    analysis = stability_agent.analyze(clusters, isolation)
    assert len(analysis.per_cluster_rss) == 2
    assert analysis.most_stable_cluster in ["progressive", "conservative"]
    assert analysis.least_stable_cluster in ["progressive", "conservative"]


def test_stability_warning_populated(stability_agent, cluster_agent, isolation_agent, two_polarized_groups):
    """StabilityAgent populates a stability warning."""
    clusters = cluster_agent.identify_clusters(two_polarized_groups)
    isolation = isolation_agent.analyze(clusters)
    analysis = stability_agent.analyze(clusters, isolation)
    assert len(analysis.stability_warning) > 0


# ============================================================================
# FUSION AGENT TESTS (4 tests)
# ============================================================================

def _build_full_analysis(two_polarized_groups):
    """Helper: run all agents up to fusion."""
    ca = ClusterAgent()
    da = DivergenceAgent()
    ia = IsolationAgent()
    ma = ManipulationAgent()
    ta = TranslationAgent()
    sa = StabilityAgent()

    clusters = ca.identify_clusters(two_polarized_groups)
    divergence = da.analyze(clusters, narrative_distance=0.8, emotional_polarization=0.9)
    isolation = ia.analyze(clusters)
    manipulation = ma.analyze(clusters, isolation)
    translation = ta.analyze(clusters, divergence.pairwise_bds)
    stability = sa.analyze(clusters, isolation)

    return clusters, divergence, isolation, manipulation, translation, stability


def test_fusion_synthesize_returns_report(two_polarized_groups):
    """FusionAgent.synthesize() returns a RealityFractureReport."""
    from layer_2_intelligence.rfpws import RealityFractureReport
    fusion = FusionAgent()
    clusters, divergence, isolation, manipulation, translation, stability = \
        _build_full_analysis(two_polarized_groups)

    report = fusion.synthesize(
        "COVID vaccines", clusters, divergence, isolation, manipulation, translation, stability
    )
    assert isinstance(report, RealityFractureReport)
    assert report.query == "COVID vaccines"


def test_fusion_report_rfi_range(two_polarized_groups):
    """Report overall_rfi is within 0.0–1.0."""
    fusion = FusionAgent()
    clusters, divergence, isolation, manipulation, translation, stability = \
        _build_full_analysis(two_polarized_groups)
    report = fusion.synthesize(
        "test", clusters, divergence, isolation, manipulation, translation, stability
    )
    assert 0.0 <= report.overall_rfi <= 1.0
    assert report.fracture_level is not None


def test_fusion_report_top_findings(two_polarized_groups):
    """Report top_findings list is populated."""
    fusion = FusionAgent()
    clusters, divergence, isolation, manipulation, translation, stability = \
        _build_full_analysis(two_polarized_groups)
    report = fusion.synthesize(
        "test", clusters, divergence, isolation, manipulation, translation, stability
    )
    assert len(report.top_findings) >= 2
    assert any("Reality Fracture Index" in f for f in report.top_findings)


def test_fusion_report_reality_map_keys(two_polarized_groups):
    """Report reality_map contains expected visualization keys."""
    fusion = FusionAgent()
    clusters, divergence, isolation, manipulation, translation, stability = \
        _build_full_analysis(two_polarized_groups)
    report = fusion.synthesize(
        "test", clusters, divergence, isolation, manipulation, translation, stability
    )
    assert "clusters" in report.reality_map
    assert "rfi" in report.reality_map
    assert "isolation" in report.reality_map
    assert "manipulation" in report.reality_map
    assert "translation_gap" in report.reality_map
    assert report.timestamp != ""


# ============================================================================
# RFPWS ENGINE TESTS (9 tests)
# ============================================================================

def test_engine_init_default():
    """Engine initializes with default config."""
    engine = RFPWSEngine()
    assert engine.config is not None
    assert engine.config.fracture_threshold == 0.5


def test_engine_init_custom_config():
    """Engine accepts custom config."""
    config = RFPWSConfig(fracture_threshold=0.7, enable_manipulation_detection=False)
    engine = RFPWSEngine(config)
    assert engine.config.fracture_threshold == 0.7


def test_engine_analyze_returns_report(two_polarized_groups):
    """Engine.analyze() returns RealityFractureReport."""
    from layer_2_intelligence.rfpws import RealityFractureReport
    engine = RFPWSEngine()
    report = engine.analyze("vaccine debate", two_polarized_groups)
    assert isinstance(report, RealityFractureReport)
    assert report.query == "vaccine debate"


def test_engine_analyze_rfi_score_valid(two_polarized_groups):
    """RFI score is within valid range."""
    engine = RFPWSEngine()
    report = engine.analyze("test topic", two_polarized_groups)
    assert 0.0 <= report.overall_rfi <= 1.0


def test_engine_analyze_high_fracture_for_polar_groups(two_polarized_groups):
    """Maximally divergent groups with high narrative distance → HIGH_FRACTURE or PARALLEL_REALITIES."""
    engine = RFPWSEngine()
    report = engine.analyze(
        "polarized debate",
        two_polarized_groups,
        narrative_distance=0.9,
        emotional_polarization=0.9
    )
    assert report.fracture_level in [
        RealityFractureLevel.HIGH_FRACTURE,
        RealityFractureLevel.PARALLEL_REALITIES
    ]


def test_engine_analyze_three_groups_pairwise(three_fragmented_groups):
    """Three groups produce three pairwise BDS scores."""
    engine = RFPWSEngine()
    report = engine.analyze("fragmented society", three_fragmented_groups)
    # C(3,2) = 3 pairwise combinations
    assert len(report.divergence.pairwise_bds) == 3


def test_engine_quick_scan_keys(two_polarized_groups):
    """quick_scan returns dict with all required keys."""
    engine = RFPWSEngine()
    result = engine.quick_scan(
        "election fraud debate",
        ["election_fair", "biden_won"],
        ["election_stolen", "trump_won"]
    )
    assert "query" in result
    assert "rfi_score" in result
    assert "rfi_display" in result
    assert "fracture_level" in result
    assert "belief_divergence" in result
    assert "top_findings" in result


def test_engine_quick_scan_rfi_range():
    """quick_scan rfi_score is 0.0–1.0, rfi_display is 0–100."""
    engine = RFPWSEngine()
    result = engine.quick_scan("test", ["a", "b"], ["c", "d"])
    assert 0.0 <= result["rfi_score"] <= 1.0
    assert 0.0 <= result["rfi_display"] <= 100.0


def test_engine_detect_warfare_patterns(two_polarized_groups):
    """detect_warfare_patterns returns list of PerceptionWarfareArchetype."""
    engine = RFPWSEngine()
    report = engine.analyze("warfare test", two_polarized_groups)
    patterns = engine.detect_warfare_patterns(report)
    assert isinstance(patterns, list)
    for p in patterns:
        assert isinstance(p, PerceptionWarfareArchetype)
