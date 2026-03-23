"""
smoke_csiads.py — CSIADS module smoke tests (stack position 25).

Pre-computed values (locked at design time):
  covid_vaccine_youtube:     AS=2.5    TPS=49.5    BCDS=83.25  TCS=0.10
  ukraine_war_reddit:        AS=52.5   TPS=67.0    BCDS=22.0   TCS=30.0
  climate_skeptic_x:         AS=25.833 TPS=47.75   BCDS=57.0   TCS=18.2
  election_fraud_facebook:   AS=0.0    TPS=82.5    BCDS=77.75  TCS=0.0
  economic_collapse_news:    AS=36.667 TPS=16.5    BCDS=13.25  TCS=61.2
  5g_conspiracy_forums:      AS=21.667 TPS=39.25   BCDS=42.0   TCS=11.0
  celebrity_scandal_youtube: AS=0.0    TPS=74.5    BCDS=73.25  TCS=0.0
  ai_regulation_reddit:      AS=53.333 TPS=21.25   BCDS=17.0   TCS=72.0

  system_as_avg   = 24.0625
  system_tps_avg  ≈ 49.781
  system_bcds_avg ≈ 48.188
  system_tcs_avg  = 24.0625
"""
import pytest

from layer_2_intelligence.csiads import CSIADSSystem
from layer_2_intelligence.csiads.data_loader import build_registry
from layer_2_intelligence.csiads.models import (
    ASLevel, BCDSLevel, CommentArchetype,
    CSIADSRegistry, HypothesisRecord, Platform,
    TCSLevel, TPSLevel,
    _as_level, _bcds_level, _tcs_level, _tps_level,
)
from layer_2_intelligence.csiads.scoring_engine import CSIADSEngine


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def reg() -> CSIADSRegistry:
    return build_registry()


@pytest.fixture(scope="module")
def engine(reg: CSIADSRegistry) -> CSIADSEngine:
    return CSIADSEngine(reg)


@pytest.fixture(scope="module")
def system() -> CSIADSSystem:
    return CSIADSSystem().load()


# ═════════════════════════════════════════════════════════════════════════════
# 1. IMPORT / LOAD
# ═════════════════════════════════════════════════════════════════════════════

def test_import_csiads_system():
    from layer_2_intelligence.csiads import CSIADSSystem  # noqa: F401

def test_import_models():
    from layer_2_intelligence.csiads.models import ASLevel, TCSLevel  # noqa: F401

def test_import_data_loader():
    from layer_2_intelligence.csiads.data_loader import build_registry  # noqa: F401

def test_import_scoring_engine():
    from layer_2_intelligence.csiads.scoring_engine import CSIADSEngine  # noqa: F401

def test_import_agents():
    from layer_2_intelligence.csiads.agents import HypothesisAgent, IngestAgent  # noqa: F401

def test_registry_has_8_ecosystems(reg):
    assert len(reg) == 8

def test_system_loads(system):
    assert system is not None


# ═════════════════════════════════════════════════════════════════════════════
# 2. ASLevel BOUNDARY TESTS (spec-defined: 0-20/21-50/51-80/81-100)
# ═════════════════════════════════════════════════════════════════════════════

def test_as_0():    assert _as_level(0)   == ASLevel.BOT_FAKE
def test_as_20():   assert _as_level(20)  == ASLevel.BOT_FAKE
def test_as_21():   assert _as_level(21)  == ASLevel.SUSPICIOUS
def test_as_50():   assert _as_level(50)  == ASLevel.SUSPICIOUS
def test_as_51():   assert _as_level(51)  == ASLevel.LIKELY_REAL
def test_as_80():   assert _as_level(80)  == ASLevel.LIKELY_REAL
def test_as_81():   assert _as_level(81)  == ASLevel.AUTHENTIC
def test_as_100():  assert _as_level(100) == ASLevel.AUTHENTIC


# ═════════════════════════════════════════════════════════════════════════════
# 3. TPSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_tps_0():    assert _tps_level(0)   == TPSLevel.MINIMAL
def test_tps_25():   assert _tps_level(25)  == TPSLevel.MINIMAL
def test_tps_26():   assert _tps_level(26)  == TPSLevel.LOW
def test_tps_50():   assert _tps_level(50)  == TPSLevel.LOW
def test_tps_51():   assert _tps_level(51)  == TPSLevel.MODERATE
def test_tps_74():   assert _tps_level(74)  == TPSLevel.MODERATE
def test_tps_75():   assert _tps_level(75)  == TPSLevel.HIGH
def test_tps_89():   assert _tps_level(89)  == TPSLevel.HIGH
def test_tps_90():   assert _tps_level(90)  == TPSLevel.EXTREME_TROLL
def test_tps_100():  assert _tps_level(100) == TPSLevel.EXTREME_TROLL


# ═════════════════════════════════════════════════════════════════════════════
# 4. BCDSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_bcds_0():    assert _bcds_level(0)   == BCDSLevel.ORGANIC
def test_bcds_25():   assert _bcds_level(25)  == BCDSLevel.ORGANIC
def test_bcds_26():   assert _bcds_level(26)  == BCDSLevel.LOW_COORDINATION
def test_bcds_50():   assert _bcds_level(50)  == BCDSLevel.LOW_COORDINATION
def test_bcds_51():   assert _bcds_level(51)  == BCDSLevel.MODERATE_COORDINATION
def test_bcds_74():   assert _bcds_level(74)  == BCDSLevel.MODERATE_COORDINATION
def test_bcds_75():   assert _bcds_level(75)  == BCDSLevel.HIGH_COORDINATION
def test_bcds_89():   assert _bcds_level(89)  == BCDSLevel.HIGH_COORDINATION
def test_bcds_90():   assert _bcds_level(90)  == BCDSLevel.CONFIRMED_BOT
def test_bcds_100():  assert _bcds_level(100) == BCDSLevel.CONFIRMED_BOT


# ═════════════════════════════════════════════════════════════════════════════
# 5. TCSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_tcs_0():    assert _tcs_level(0)   == TCSLevel.DISPERSED
def test_tcs_25():   assert _tcs_level(25)  == TCSLevel.DISPERSED
def test_tcs_26():   assert _tcs_level(26)  == TCSLevel.WEAK_CONVERGENCE
def test_tcs_50():   assert _tcs_level(50)  == TCSLevel.WEAK_CONVERGENCE
def test_tcs_51():   assert _tcs_level(51)  == TCSLevel.MODERATE_CONVERGENCE
def test_tcs_74():   assert _tcs_level(74)  == TCSLevel.MODERATE_CONVERGENCE
def test_tcs_75():   assert _tcs_level(75)  == TCSLevel.STRONG_CONVERGENCE
def test_tcs_89():   assert _tcs_level(89)  == TCSLevel.STRONG_CONVERGENCE
def test_tcs_90():   assert _tcs_level(90)  == TCSLevel.DOMINANT_NARRATIVE
def test_tcs_100():  assert _tcs_level(100) == TCSLevel.DOMINANT_NARRATIVE


# ═════════════════════════════════════════════════════════════════════════════
# 6. AS SCORES — per ecosystem
# ═════════════════════════════════════════════════════════════════════════════

def test_as_covid(reg):
    r = reg.as_records["covid_vaccine_youtube"]
    assert r.as_score == pytest.approx(2.5)
    assert r.as_level == ASLevel.BOT_FAKE

def test_as_ukraine(reg):
    r = reg.as_records["ukraine_war_reddit"]
    assert r.as_score == pytest.approx(52.5)
    assert r.as_level == ASLevel.LIKELY_REAL

def test_as_climate(reg):
    r = reg.as_records["climate_skeptic_x"]
    assert r.as_score == pytest.approx(155/6, abs=0.01)
    assert r.as_level == ASLevel.SUSPICIOUS

def test_as_election(reg):
    r = reg.as_records["election_fraud_facebook"]
    assert r.as_score == pytest.approx(0.0)
    assert r.as_level == ASLevel.BOT_FAKE

def test_as_economic(reg):
    r = reg.as_records["economic_collapse_news"]
    assert r.as_score == pytest.approx(220/6, abs=0.01)
    assert r.as_level == ASLevel.SUSPICIOUS

def test_as_5g(reg):
    r = reg.as_records["5g_conspiracy_forums"]
    assert r.as_score == pytest.approx(130/6, abs=0.01)
    assert r.as_level == ASLevel.SUSPICIOUS

def test_as_celebrity(reg):
    r = reg.as_records["celebrity_scandal_youtube"]
    assert r.as_score == pytest.approx(0.0)
    assert r.as_level == ASLevel.BOT_FAKE

def test_as_ai_regulation(reg):
    r = reg.as_records["ai_regulation_reddit"]
    assert r.as_score == pytest.approx(320/6, abs=0.01)
    assert r.as_level == ASLevel.LIKELY_REAL


# ═════════════════════════════════════════════════════════════════════════════
# 7. TPS SCORES — per ecosystem
# ═════════════════════════════════════════════════════════════════════════════

def test_tps_covid(reg):
    r = reg.tps_records["covid_vaccine_youtube"]
    assert r.tps == pytest.approx(49.5)
    assert r.tps_level == TPSLevel.LOW

def test_tps_ukraine(reg):
    r = reg.tps_records["ukraine_war_reddit"]
    assert r.tps == pytest.approx(67.0)
    assert r.tps_level == TPSLevel.MODERATE

def test_tps_election(reg):
    r = reg.tps_records["election_fraud_facebook"]
    assert r.tps == pytest.approx(82.5)
    assert r.tps_level == TPSLevel.HIGH

def test_tps_economic(reg):
    r = reg.tps_records["economic_collapse_news"]
    assert r.tps == pytest.approx(16.5)
    assert r.tps_level == TPSLevel.MINIMAL

def test_tps_celebrity(reg):
    r = reg.tps_records["celebrity_scandal_youtube"]
    assert r.tps == pytest.approx(74.5)
    assert r.tps_level == TPSLevel.HIGH   # 74.5 > 74 → HIGH

def test_tps_ai_regulation(reg):
    r = reg.tps_records["ai_regulation_reddit"]
    assert r.tps == pytest.approx(21.25)
    assert r.tps_level == TPSLevel.MINIMAL


# ═════════════════════════════════════════════════════════════════════════════
# 8. BCDS SCORES — per ecosystem
# ═════════════════════════════════════════════════════════════════════════════

def test_bcds_covid(reg):
    r = reg.bcds_records["covid_vaccine_youtube"]
    assert r.bcds == pytest.approx(83.25)
    assert r.bcds_level == BCDSLevel.HIGH_COORDINATION

def test_bcds_ukraine(reg):
    r = reg.bcds_records["ukraine_war_reddit"]
    assert r.bcds == pytest.approx(22.0)
    assert r.bcds_level == BCDSLevel.ORGANIC

def test_bcds_climate(reg):
    r = reg.bcds_records["climate_skeptic_x"]
    assert r.bcds == pytest.approx(57.0)
    assert r.bcds_level == BCDSLevel.MODERATE_COORDINATION

def test_bcds_election(reg):
    r = reg.bcds_records["election_fraud_facebook"]
    assert r.bcds == pytest.approx(77.75)
    assert r.bcds_level == BCDSLevel.HIGH_COORDINATION

def test_bcds_economic(reg):
    r = reg.bcds_records["economic_collapse_news"]
    assert r.bcds == pytest.approx(13.25)
    assert r.bcds_level == BCDSLevel.ORGANIC

def test_bcds_celebrity(reg):
    r = reg.bcds_records["celebrity_scandal_youtube"]
    assert r.bcds == pytest.approx(73.25)
    assert r.bcds_level == BCDSLevel.MODERATE_COORDINATION

def test_bcds_ai_regulation(reg):
    r = reg.bcds_records["ai_regulation_reddit"]
    assert r.bcds == pytest.approx(17.0)
    assert r.bcds_level == BCDSLevel.ORGANIC


# ═════════════════════════════════════════════════════════════════════════════
# 9. TCS SCORES — per ecosystem
# ═════════════════════════════════════════════════════════════════════════════

def test_tcs_covid(reg):
    r = reg.tcs_records["covid_vaccine_youtube"]
    assert r.tcs == pytest.approx(0.1)
    assert r.tcs_level == TCSLevel.DISPERSED

def test_tcs_ukraine(reg):
    r = reg.tcs_records["ukraine_war_reddit"]
    assert r.tcs == pytest.approx(30.0)
    assert r.tcs_level == TCSLevel.WEAK_CONVERGENCE

def test_tcs_climate(reg):
    r = reg.tcs_records["climate_skeptic_x"]
    assert r.tcs == pytest.approx(18.2)
    assert r.tcs_level == TCSLevel.DISPERSED

def test_tcs_election(reg):
    r = reg.tcs_records["election_fraud_facebook"]
    assert r.tcs == pytest.approx(0.0)
    assert r.tcs_level == TCSLevel.DISPERSED

def test_tcs_economic(reg):
    r = reg.tcs_records["economic_collapse_news"]
    assert r.tcs == pytest.approx(61.2)
    assert r.tcs_level == TCSLevel.MODERATE_CONVERGENCE

def test_tcs_celebrity(reg):
    r = reg.tcs_records["celebrity_scandal_youtube"]
    assert r.tcs == pytest.approx(0.0)
    assert r.tcs_level == TCSLevel.DISPERSED

def test_tcs_ai_regulation(reg):
    r = reg.tcs_records["ai_regulation_reddit"]
    assert r.tcs == pytest.approx(72.0)
    assert r.tcs_level == TCSLevel.MODERATE_CONVERGENCE


# ═════════════════════════════════════════════════════════════════════════════
# 10. RANKINGS
# ═════════════════════════════════════════════════════════════════════════════

def test_rank_by_as_top(engine):
    ranked = engine.rank_by_as()
    assert ranked[0] == "ai_regulation_reddit"    # 53.33
    assert ranked[1] == "ukraine_war_reddit"       # 52.5

def test_rank_by_as_bottom(engine):
    ranked = engine.rank_by_as()
    # covid=2.5, election=0.0, celebrity=0.0 at bottom
    bottom = set(ranked[-3:])
    assert "covid_vaccine_youtube" in bottom
    assert "election_fraud_facebook" in bottom
    assert "celebrity_scandal_youtube" in bottom

def test_rank_by_tps_top(engine):
    ranked = engine.rank_by_tps()
    assert ranked[0] == "election_fraud_facebook"   # 82.5
    assert ranked[1] == "celebrity_scandal_youtube" # 74.5

def test_rank_by_tps_bottom(engine):
    ranked = engine.rank_by_tps()
    assert ranked[-1] == "economic_collapse_news"   # 16.5

def test_rank_by_bcds_top(engine):
    ranked = engine.rank_by_bcds()
    assert ranked[0] == "covid_vaccine_youtube"     # 83.25
    assert ranked[1] == "election_fraud_facebook"   # 77.75

def test_rank_by_bcds_bottom(engine):
    ranked = engine.rank_by_bcds()
    assert ranked[-1] == "economic_collapse_news"   # 13.25

def test_rank_by_tcs_top(engine):
    ranked = engine.rank_by_tcs()
    assert ranked[0] == "ai_regulation_reddit"      # 72.0
    assert ranked[1] == "economic_collapse_news"    # 61.2

def test_rank_by_tcs_third(engine):
    ranked = engine.rank_by_tcs()
    assert ranked[2] == "ukraine_war_reddit"         # 30.0


# ═════════════════════════════════════════════════════════════════════════════
# 11. FILTERS
# ═════════════════════════════════════════════════════════════════════════════

def test_high_authenticity_count(engine):
    ops = engine.high_authenticity_ecosystems()
    assert len(ops) == 2   # ukraine(52.5), ai_regulation(53.33)

def test_high_authenticity_members(engine):
    ops = set(engine.high_authenticity_ecosystems())
    assert "ukraine_war_reddit" in ops
    assert "ai_regulation_reddit" in ops

def test_bot_dominated_count(engine):
    ops = engine.bot_dominated_ecosystems()
    assert len(ops) == 3   # covid(2.5), election(0.0), celebrity(0.0)

def test_bot_dominated_members(engine):
    ops = set(engine.bot_dominated_ecosystems())
    assert "covid_vaccine_youtube" in ops
    assert "election_fraud_facebook" in ops
    assert "celebrity_scandal_youtube" in ops

def test_confirmed_authentic_empty(engine):
    # max achievable AS with /6 formula ≈ 66.67; AUTHENTIC needs > 80
    ops = engine.confirmed_authentic_ecosystems()
    assert len(ops) == 0

def test_high_troll_count(engine):
    ops = engine.high_troll_ecosystems()
    assert len(ops) == 2   # election(82.5 HIGH), celebrity(74.5 HIGH)

def test_high_troll_members(engine):
    ops = set(engine.high_troll_ecosystems())
    assert "election_fraud_facebook" in ops
    assert "celebrity_scandal_youtube" in ops

def test_bot_coordinated_count(engine):
    ops = engine.bot_coordinated_ecosystems()
    assert len(ops) == 2   # covid(83.25), election(77.75)

def test_bot_coordinated_members(engine):
    ops = set(engine.bot_coordinated_ecosystems())
    assert "covid_vaccine_youtube" in ops
    assert "election_fraud_facebook" in ops

def test_convergent_ecosystems(engine):
    ops = set(engine.convergent_ecosystems())
    assert ops == {"economic_collapse_news", "ai_regulation_reddit"}

def test_by_archetype_organic_consensus(engine):
    ops = set(engine.by_archetype(CommentArchetype.ORGANIC_CONSENSUS))
    assert ops == {"economic_collapse_news", "ai_regulation_reddit"}

def test_by_archetype_bot_amplification(engine):
    ops = engine.by_archetype(CommentArchetype.BOT_AMPLIFICATION)
    assert ops == ["covid_vaccine_youtube"]

def test_by_archetype_troll_flooding(engine):
    ops = set(engine.by_archetype(CommentArchetype.TROLL_FLOODING))
    assert ops == {"election_fraud_facebook", "celebrity_scandal_youtube"}

def test_by_archetype_narrative_seeding(engine):
    ops = engine.by_archetype(CommentArchetype.NARRATIVE_SEEDING)
    assert ops == ["climate_skeptic_x"]

def test_by_archetype_suppressed(engine):
    ops = engine.by_archetype(CommentArchetype.SUPPRESSED_DISCUSSION)
    assert ops == ["5g_conspiracy_forums"]

def test_by_platform_youtube(engine):
    ops = set(engine.by_platform(Platform.YOUTUBE))
    assert ops == {"covid_vaccine_youtube", "celebrity_scandal_youtube"}

def test_by_platform_reddit(engine):
    ops = set(engine.by_platform(Platform.REDDIT))
    assert ops == {"ukraine_war_reddit", "ai_regulation_reddit"}

def test_by_platform_facebook(engine):
    ops = engine.by_platform(Platform.FACEBOOK)
    assert ops == ["election_fraud_facebook"]


# ═════════════════════════════════════════════════════════════════════════════
# 12. VALIDATE_ALL — level distributions
# ═════════════════════════════════════════════════════════════════════════════

def test_validate_as_dist(engine):
    dist = engine.validate_all()["as"]
    assert dist["bot_fake"]    == 3  # covid, election, celebrity
    assert dist["suspicious"]  == 3  # climate, economic, 5g
    assert dist["likely_real"] == 2  # ukraine, ai_regulation
    assert dist["authentic"]   == 0

def test_validate_tps_dist(engine):
    dist = engine.validate_all()["tps"]
    assert dist["minimal"]      == 2  # economic, ai_regulation
    assert dist["low"]          == 3  # covid, climate, 5g
    assert dist["moderate"]     == 1  # ukraine
    assert dist["high"]         == 2  # election, celebrity (74.5>74→HIGH)
    assert dist["extreme_troll"] == 0

def test_validate_bcds_dist(engine):
    dist = engine.validate_all()["bcds"]
    assert dist["organic"]               == 3  # ukraine, economic, ai_regulation
    assert dist["low_coordination"]      == 1  # 5g
    assert dist["moderate_coordination"] == 2  # climate, celebrity
    assert dist["high_coordination"]     == 2  # covid, election
    assert dist["confirmed_bot"]         == 0

def test_validate_tcs_dist(engine):
    dist = engine.validate_all()["tcs"]
    assert dist["dispersed"]            == 5  # covid, climate, election, 5g, celebrity
    assert dist["weak_convergence"]     == 1  # ukraine
    assert dist["moderate_convergence"] == 2  # economic, ai_regulation
    assert dist["strong_convergence"]   == 0
    assert dist["dominant_narrative"]   == 0


# ═════════════════════════════════════════════════════════════════════════════
# 13. REPORT
# ═════════════════════════════════════════════════════════════════════════════

def test_report_keys(engine):
    r = engine.generate_csiads_report()
    for key in ("total_ecosystems", "system_as_avg", "system_tps_avg",
                "system_bcds_avg", "system_tcs_avg", "most_authentic",
                "most_bot_dominated", "highest_troll", "convergent_ecosystems",
                "validation"):
        assert key in r

def test_report_total(engine):
    assert engine.generate_csiads_report()["total_ecosystems"] == 8

def test_report_system_as_avg(engine):
    assert engine.generate_csiads_report()["system_as_avg"] == pytest.approx(24.0625, abs=0.01)

def test_report_system_tps_avg(engine):
    assert engine.generate_csiads_report()["system_tps_avg"] == pytest.approx(49.781, abs=0.01)

def test_report_top_authentic(engine):
    r = engine.generate_csiads_report()
    assert r["most_authentic"][0] == "ai_regulation_reddit"

def test_report_top_bot(engine):
    r = engine.generate_csiads_report()
    assert r["most_bot_dominated"][0] == "covid_vaccine_youtube"


# ═════════════════════════════════════════════════════════════════════════════
# 14. VERITAXIS ENTRY
# ═════════════════════════════════════════════════════════════════════════════

def test_veritaxis_module(engine):
    assert engine.veritaxis_entry()["module"] == "CSIADS"

def test_veritaxis_stack_position(engine):
    assert engine.veritaxis_entry()["stack_position"] == 25

def test_veritaxis_final_output(engine):
    assert engine.veritaxis_entry()["final_output"] == "Crowd Intelligence Report (CIR)"

def test_veritaxis_algorithms(engine):
    algos = set(engine.veritaxis_entry()["algorithms"])
    assert algos == {"AS", "TPS", "BCDS", "CSV", "TCS", "CHG"}

def test_veritaxis_agents(engine):
    assert engine.veritaxis_entry()["agents"] == 7


# ═════════════════════════════════════════════════════════════════════════════
# 15. FACADE — CSIADSSystem
# ═════════════════════════════════════════════════════════════════════════════

def test_facade_report_is_dict(system):
    assert isinstance(system.report(), dict)

def test_facade_system_as_avg(system):
    assert system.system_as_avg() == pytest.approx(24.0625, abs=0.01)

def test_facade_veritaxis(system):
    v = system.veritaxis_entry()
    assert v["stack_position"] == 25
    assert v["final_output"] == "Crowd Intelligence Report (CIR)"

def test_facade_agents_keys(system):
    assert set(system.agents().keys()) == {
        "ingest", "authenticity", "troll", "bot",
        "sentiment", "theme", "hypothesis",
    }

def test_facade_by_platform_news(system):
    ops = system.by_platform(Platform.NEWS_SITE)
    assert ops == ["economic_collapse_news"]

def test_facade_by_archetype_polarized(system):
    ops = system.by_archetype(CommentArchetype.POLARIZED_DEBATE)
    assert ops == ["ukraine_war_reddit"]

def test_facade_run_agents_keys(system):
    results = system.run_agents()
    assert set(results.keys()) == {
        "ingest", "authenticity", "troll", "bot",
        "sentiment", "theme", "hypothesis",
    }

def test_facade_not_loaded_raises():
    s = CSIADSSystem()
    with pytest.raises(RuntimeError):
        s.report()


# ═════════════════════════════════════════════════════════════════════════════
# 16. AGENTS — individual runs
# ═════════════════════════════════════════════════════════════════════════════

def test_ingest_agent(system):
    r = system.agents()["ingest"].run()
    assert r["total_ecosystems"] == 8
    assert r["total_comments"] > 1_000_000

def test_authenticity_agent_top(system):
    r = system.agents()["authenticity"].run()
    assert r["ranked_by_as"][0] == "ai_regulation_reddit"
    assert len(r["authentic_ecosystems"]) == 2
    assert len(r["bot_fake_ecosystems"]) == 3

def test_troll_agent_top(system):
    r = system.agents()["troll"].run()
    assert r["ranked_by_tps"][0] == "election_fraud_facebook"
    assert len(r["high_troll_ecosystems"]) == 2

def test_bot_agent_top(system):
    r = system.agents()["bot"].run()
    assert r["ranked_by_bcds"][0] == "covid_vaccine_youtube"
    assert len(r["high_coord_ecosystems"]) == 2
    assert len(r["confirmed_bot"]) == 0

def test_sentiment_agent(system):
    r = system.agents()["sentiment"].run()
    assert len(r["avg_vector"]) == 4
    assert r["most_positive"] == "ai_regulation_reddit"

def test_theme_agent(system):
    r = system.agents()["theme"].run()
    assert r["ranked_by_tcs"][0] == "ai_regulation_reddit"
    assert set(r["convergent_ecosystems"]) == {"economic_collapse_news", "ai_regulation_reddit"}

def test_hypothesis_agent_count(system):
    r = system.agents()["hypothesis"].run()
    # Only ecosystems with AS > 50: ukraine(52.5) + ai_regulation(53.33) = 2
    assert r["hypothesis_count"] == 2

def test_hypothesis_agent_not_validated(system):
    r = system.agents()["hypothesis"].run()
    for h in r["hypotheses"]:
        assert h["is_validated"] is False

def test_hypothesis_agent_top_source(system):
    r = system.agents()["hypothesis"].run()
    # Sorted by support_score desc: ai_regulation TCS=72 > ukraine TCS=30
    assert r["hypotheses"][0]["source_eco_id"] == "ai_regulation_reddit"


# ═════════════════════════════════════════════════════════════════════════════
# 17. HypothesisRecord — direct construction
# ═════════════════════════════════════════════════════════════════════════════

def test_hypothesis_record_not_validated():
    h = HypothesisRecord(
        source_eco_id="test_eco",
        hypothesis="Test hypothesis",
        support_score=75.0,
        confidence=0.8,
    )
    assert h.is_validated is False

def test_hypothesis_record_confidence_range():
    h = HypothesisRecord("x", "y", 50.0, 0.5)
    assert 0.0 <= h.confidence <= 1.0

def test_hypothesis_record_defaults():
    h = HypothesisRecord("x", "y", 60.0, 0.6)
    assert h.evidence_links == []
    assert h.is_validated is False


# ═════════════════════════════════════════════════════════════════════════════
# 18. CSVRecord — vector property
# ═════════════════════════════════════════════════════════════════════════════

def test_csv_vector_length(reg):
    r = reg.csv_records["ai_regulation_reddit"]
    assert len(r.vector) == 4

def test_csv_vector_values(reg):
    r = reg.csv_records["ai_regulation_reddit"]
    assert r.vector == pytest.approx([60.0, 55.0, 50.0, 60.0])

def test_csv_election_low_trust(reg):
    r = reg.csv_records["election_fraud_facebook"]
    assert r.trust_distrust == pytest.approx(10.0)
