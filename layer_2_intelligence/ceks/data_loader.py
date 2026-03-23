"""
CEKS Data Loader — pre-computed canonical dataset.
Covers: CEKS-001 entities, CEKS-002 CEI scores, CEKS-003 control assessments,
        CEKS-004 DRS scores, CEKS-005 lifecycle states, CEKS-006 narrative frames,
        capital flows, and modern use-case nodes (CEKS-010).
"""
from __future__ import annotations

from .models import (
    CEKSRegistry, Empire, Colony, ExtractionEvent, ControlAssessment,
    LifecycleState, NarrativeFrame, CapitalFlowEdge, CEIScore, DRSScore,
    ColonialEra, ControlType, ExtractionMechanism, LifecycleStage,
    NarrativeFrameType, ExtractionSeverity,
)


def populate_ceks_registry(verbose: bool = True) -> CEKSRegistry:
    r = CEKSRegistry()
    _load_empires(r)
    _load_colonies(r)
    _load_extraction_events(r)
    _load_control_assessments(r)
    _load_lifecycle_states(r)
    _load_narrative_frames(r)
    _load_capital_flows(r)
    _load_scores(r)
    if verbose:
        s = r.summary()
        print(f"[CEKS] Registry loaded: {s['empires']} empires, "
              f"{s['colonies']} colonies, {s['events']} events, "
              f"{s['capital_flows']} capital flows.")
    return r


# ── Empires (CEKS-001) ───────────────────────────────────────────────────────

def _load_empires(r: CEKSRegistry) -> None:
    empires = [
        Empire("british_empire",   "British Empire",   ColonialEra.INDUSTRIAL_COLONIALISM, "United Kingdom", 24.5),
        Empire("spanish_empire",   "Spanish Empire",   ColonialEra.MERCANTILE_EXPANSION,   "Spain",          17.0),
        Empire("dutch_empire",     "Dutch Empire",     ColonialEra.MERCANTILE_EXPANSION,   "Netherlands",    10.0),
        Empire("french_empire",    "French Empire",    ColonialEra.HIGH_IMPERIALISM,        "France",         11.0),
        Empire("portuguese_empire","Portuguese Empire",ColonialEra.AGE_OF_EXPLORATION,      "Portugal",        6.0),
        Empire("imf_world_bank",   "IMF/World Bank",   ColonialEra.NEO_COLONIAL,            "USA-led",         0.0,
               "Bretton Woods institutions as modern financial enforcement mechanism"),
        Empire("us_hegemony",      "US Global Hegemony",ColonialEra.CONTEMPORARY,           "United States",   0.0,
               "Dollar system, military bases, and multilateral institutional control"),
    ]
    for e in empires:
        r.empires[e.entity_id] = e


# ── Colonies (CEKS-001) ──────────────────────────────────────────────────────

def _load_colonies(r: CEKSRegistry) -> None:
    colonies = [
        Colony("india",        "British India",         ["british_empire"],  1757, 1947,
               ["cotton", "opium", "textiles", "spices"], 23.0, 4.0),
        Colony("nigeria",      "Colonial Nigeria",       ["british_empire"],  1900, 1960,
               ["palm oil", "groundnuts", "tin", "oil"],  4.0,  2.5),
        Colony("congo",        "Belgian Congo",          ["belgian_empire"],  1885, 1960,
               ["rubber", "ivory", "copper", "cobalt"],   2.0,  0.8),
        Colony("indonesia",    "Dutch East Indies",       ["dutch_empire"],   1600, 1945,
               ["spices", "rubber", "oil", "coffee"],      3.5,  2.2),
        Colony("latin_america","Spanish Latin America",   ["spanish_empire"], 1500, 1825,
               ["silver", "gold", "sugar", "cocoa"],      5.0,  1.5),
        Colony("vietnam",      "French Indochina",        ["french_empire"],  1858, 1954,
               ["rice", "rubber", "coal"],                 1.5,  1.2),
        Colony("ghana",        "Gold Coast (Ghana)",      ["british_empire"], 1874, 1957,
               ["gold", "cocoa", "timber"],                1.0,  0.8),
        Colony("iraq",         "British Mandate Iraq",    ["british_empire"], 1920, 1932,
               ["oil"],                                    0.5,  1.2,
               "Oil-driven mandate; arbitrary borders created by SykesPicot"),
    ]
    for c in colonies:
        r.colonies[c.entity_id] = c


# ── Extraction Events (CEKS-002) ─────────────────────────────────────────────

def _load_extraction_events(r: CEKSRegistry) -> None:
    events = [
        # India
        ExtractionEvent("plassey_1757", "india", "british_empire", 1757,
                        ColonialEra.MERCANTILE_EXPANSION, ExtractionMechanism.RESOURCE_PLUNDER,
                        4_800.0, 12.0,
                        "Battle of Plassey — EIC control begins; Bengal treasury looted."),
        ExtractionEvent("cotton_suppression_1813", "india", "british_empire", 1813,
                        ColonialEra.INDUSTRIAL_COLONIALISM, ExtractionMechanism.INDUSTRY_SUPPRESSION,
                        90_000.0, 35.0,
                        "Tariff Act crushes Indian textile exports; British cloth floods market."),
        ExtractionEvent("indigo_revolt_1840", "india", "british_empire", 1840,
                        ColonialEra.INDUSTRIAL_COLONIALISM, ExtractionMechanism.FORCED_LABOR,
                        500.0, 5.0,
                        "Forced indigo cultivation under ryot system."),
        ExtractionEvent("railroad_debt_india", "india", "british_empire", 1854,
                        ColonialEra.INDUSTRIAL_COLONIALISM, ExtractionMechanism.DEBT_IMPOSITION,
                        6_000.0, 8.0,
                        "Railways built to extract raw materials; debt guaranteed by Indian taxpayers."),
        ExtractionEvent("india_total_transfer", "india", "british_empire", 1900,
                        ColonialEra.HIGH_IMPERIALISM, ExtractionMechanism.RESOURCE_PLUNDER,
                        45_000_000.0, 95.0,
                        "Utsa Patnaik estimate: ~$45 trillion total extraction 1765–1938."),
        # Nigeria
        ExtractionEvent("niger_delta_monopoly", "nigeria", "british_empire", 1886,
                        ColonialEra.HIGH_IMPERIALISM, ExtractionMechanism.TRADE_MONOPOLY,
                        3_200.0, 40.0,
                        "Royal Niger Company chartered monopoly suppresses local trade."),
        ExtractionEvent("oil_concessions_nigeria", "nigeria", "us_hegemony", 1956,
                        ColonialEra.NEO_COLONIAL, ExtractionMechanism.RESOURCE_PLUNDER,
                        80_000.0, 60.0,
                        "Shell/BP oil concessions extract wealth; delta communities excluded."),
        # Congo
        ExtractionEvent("leopold_rubber_terror", "congo", "belgian_empire", 1890,
                        ColonialEra.HIGH_IMPERIALISM, ExtractionMechanism.FORCED_LABOR,
                        5_000.0, 85.0,
                        "Leopold II rubber quotas enforced by amputation; ~10M deaths."),
        ExtractionEvent("cobalt_extraction_drc", "congo", "us_hegemony", 2000,
                        ColonialEra.CONTEMPORARY, ExtractionMechanism.RESOURCE_PLUNDER,
                        120_000.0, 55.0,
                        "DRC cobalt for EV batteries extracted under neo-colonial supply chains."),
        # Latin America
        ExtractionEvent("potosi_silver_1545", "latin_america", "spanish_empire", 1545,
                        ColonialEra.MERCANTILE_EXPANSION, ExtractionMechanism.FORCED_LABOR,
                        800_000.0, 70.0,
                        "Potosi silver mines; mita forced labor system; ~8M deaths estimated."),
        ExtractionEvent("latin_america_debt_1982", "latin_america", "imf_world_bank", 1982,
                        ColonialEra.NEO_COLONIAL, ExtractionMechanism.DEBT_IMPOSITION,
                        400_000.0, 30.0,
                        "Latin American debt crisis; IMF structural adjustment strips sovereignty."),
        # Indonesia
        ExtractionEvent("cultuurstelsel_1830", "indonesia", "dutch_empire", 1830,
                        ColonialEra.INDUSTRIAL_COLONIALISM, ExtractionMechanism.FORCED_LABOR,
                        2_500.0, 45.0,
                        "Cultivation system: forced crop quotas on 20% of land."),
        # Iraq
        ExtractionEvent("iraq_oil_mandate_1920", "iraq", "british_empire", 1920,
                        ColonialEra.HIGH_IMPERIALISM, ExtractionMechanism.RESOURCE_PLUNDER,
                        15_000.0, 50.0,
                        "British mandate secures Iraq Petroleum Company control."),
    ]
    for e in events:
        r.extraction_events[e.event_id] = e


# ── Control Assessments (CEKS-003) ───────────────────────────────────────────

def _load_control_assessments(r: CEKSRegistry) -> None:
    assessments = [
        ControlAssessment("ctrl_india_1857", "india", "british_empire", 1857,
                          ControlType.DIRECT_RULE, ControlType.CORPORATE_RULE,
                          85.0, 70.0, 5.0, "Crown rule after 1857 uprising."),
        ControlAssessment("ctrl_nigeria_1900", "nigeria", "british_empire", 1900,
                          ControlType.PROXY_GOVERNANCE, ControlType.CORPORATE_RULE,
                          60.0, 65.0, 20.0, "Indirect rule through local chiefs."),
        ControlAssessment("ctrl_congo_1895", "congo", "belgian_empire", 1895,
                          ControlType.CORPORATE_RULE, ControlType.DIRECT_RULE,
                          90.0, 80.0, 2.0, "Leopold personal state."),
        ControlAssessment("ctrl_latin_1800", "latin_america", "spanish_empire", 1800,
                          ControlType.DIRECT_RULE, ControlType.NARRATIVE_CONTROL,
                          75.0, 85.0, 10.0, "Viceroyalty governance."),
        ControlAssessment("ctrl_nigeria_modern", "nigeria", "us_hegemony", 2010,
                          ControlType.FINANCIAL_CONTROL, ControlType.PROXY_GOVERNANCE,
                          20.0, 75.0, 35.0, "IMF conditions + oil-dollar dependency."),
        ControlAssessment("ctrl_latam_modern", "latin_america", "imf_world_bank", 2000,
                          ControlType.FINANCIAL_CONTROL, ControlType.NARRATIVE_CONTROL,
                          10.0, 80.0, 40.0, "Debt-conditioned policy autonomy elimination."),
    ]
    for a in assessments:
        r.control_assessments[a.assessment_id] = a


# ── Lifecycle States (CEKS-005) ───────────────────────────────────────────────

def _load_lifecycle_states(r: CEKSRegistry) -> None:
    states = [
        LifecycleState(
            "lc_india", "india", "british_empire",
            LifecycleStage.NARRATIVE_JUSTIFICATION,
            [(LifecycleStage.EXPLORATION, 1600), (LifecycleStage.TRADE_ENTRY, 1612),
             (LifecycleStage.ECONOMIC_FOOTHOLD, 1700), (LifecycleStage.POLITICAL_INFLUENCE, 1740),
             (LifecycleStage.MILITARY_ENFORCEMENT, 1757), (LifecycleStage.FULL_EXTRACTION, 1800),
             (LifecycleStage.INSTITUTIONALIZATION, 1858), (LifecycleStage.NARRATIVE_JUSTIFICATION, 1880)],
            100.0, False,
        ),
        LifecycleState(
            "lc_nigeria", "nigeria", "british_empire",
            LifecycleStage.INSTITUTIONALIZATION,
            [(LifecycleStage.TRADE_ENTRY, 1550), (LifecycleStage.ECONOMIC_FOOTHOLD, 1700),
             (LifecycleStage.POLITICAL_INFLUENCE, 1850), (LifecycleStage.MILITARY_ENFORCEMENT, 1886),
             (LifecycleStage.FULL_EXTRACTION, 1900), (LifecycleStage.INSTITUTIONALIZATION, 1914)],
            87.5, True,
        ),
        LifecycleState(
            "lc_congo", "congo", "belgian_empire",
            LifecycleStage.FULL_EXTRACTION,
            [(LifecycleStage.TRADE_ENTRY, 1870), (LifecycleStage.MILITARY_ENFORCEMENT, 1885),
             (LifecycleStage.FULL_EXTRACTION, 1890)],
            75.0, True,
        ),
        LifecycleState(
            "lc_latin_america", "latin_america", "spanish_empire",
            LifecycleStage.NARRATIVE_JUSTIFICATION,
            [(LifecycleStage.EXPLORATION, 1492), (LifecycleStage.TRADE_ENTRY, 1500),
             (LifecycleStage.ECONOMIC_FOOTHOLD, 1520), (LifecycleStage.MILITARY_ENFORCEMENT, 1530),
             (LifecycleStage.FULL_EXTRACTION, 1550), (LifecycleStage.INSTITUTIONALIZATION, 1600),
             (LifecycleStage.NARRATIVE_JUSTIFICATION, 1700)],
            100.0, True,
        ),
    ]
    for s in states:
        r.lifecycle_states[s.lifecycle_id] = s


# ── Narrative Frames (CEKS-006) ───────────────────────────────────────────────

def _load_narrative_frames(r: CEKSRegistry) -> None:
    frames = [
        NarrativeFrame(
            "frame_civilizing", NarrativeFrameType.CIVILIZING_MISSION,
            ["plassey_1757", "cotton_suppression_1813"],
            88.0, ["civilization", "progress", "education", "enlightenment"],
            ["extraction", "slavery", "famine", "deindustrialization"],
            "Colonial education and Christian mission used to justify territorial control.",
        ),
        NarrativeFrame(
            "frame_free_trade", NarrativeFrameType.FREE_TRADE,
            ["cotton_suppression_1813", "niger_delta_monopoly"],
            85.0, ["free market", "open competition", "trade liberalization"],
            ["monopoly", "coercion", "tariff manipulation"],
            "Free trade rhetoric masked state-backed monopoly extraction.",
        ),
        NarrativeFrame(
            "frame_development", NarrativeFrameType.DEVELOPMENT_AID,
            ["latin_america_debt_1982", "oil_concessions_nigeria"],
            75.0, ["development", "growth", "investment", "aid"],
            ["debt trap", "conditionality", "sovereignty loss"],
            "IMF structural adjustment packaged as economic development.",
        ),
        NarrativeFrame(
            "frame_security", NarrativeFrameType.SECURITY_DOCTRINE,
            ["iraq_oil_mandate_1920", "cobalt_extraction_drc"],
            65.0, ["security", "stability", "counter-terrorism", "peacekeeping"],
            ["resource capture", "regime change", "proxy war"],
            "Security framing used to justify military presence over resource zones.",
        ),
    ]
    for f in frames:
        r.narrative_frames[f.frame_id] = f


# ── Capital Flows ─────────────────────────────────────────────────────────────

def _load_capital_flows(r: CEKSRegistry) -> None:
    flows = [
        CapitalFlowEdge("india", "british_empire", "extraction",      45_000_000.0,
                        ColonialEra.INDUSTRIAL_COLONIALISM, 1900,
                        "Patnaik $45T estimate 1765–1938"),
        CapitalFlowEdge("latin_america", "spanish_empire", "extraction", 6_000_000.0,
                        ColonialEra.MERCANTILE_EXPANSION, 1700,
                        "Silver + gold extraction over 300 years"),
        CapitalFlowEdge("congo", "belgian_empire", "extraction",       5_000.0,
                        ColonialEra.HIGH_IMPERIALISM, 1900,
                        "Rubber and ivory during Leopold regime"),
        CapitalFlowEdge("nigeria", "british_empire", "extraction",     8_000.0,
                        ColonialEra.HIGH_IMPERIALISM, 1920,
                        "Palm oil, groundnuts, tin under Royal Niger Company"),
        CapitalFlowEdge("nigeria", "us_hegemony", "extraction",        280_000.0,
                        ColonialEra.NEO_COLONIAL, 2000,
                        "Oil revenues; majority captured by foreign oil majors"),
        CapitalFlowEdge("latin_america", "imf_world_bank", "debt_repayment", 600_000.0,
                        ColonialEra.NEO_COLONIAL, 1990,
                        "Debt service + SAP capital outflows 1980s–2000s"),
        CapitalFlowEdge("congo", "us_hegemony", "extraction",          320_000.0,
                        ColonialEra.CONTEMPORARY, 2010,
                        "Coltan/cobalt supply chain value captured by tech multinationals"),
        CapitalFlowEdge("imf_world_bank", "latin_america", "loan_conditional", 350_000.0,
                        ColonialEra.NEO_COLONIAL, 1985,
                        "SAP loans with privatization + austerity conditions"),
    ]
    r.capital_flows.extend(flows)


# ── Pre-Computed Scores (CEKS-002 / CEKS-004) ────────────────────────────────

def _load_scores(r: CEKSRegistry) -> None:
    # CEI scores
    cei_data = [
        # (colony_id, resource, labor, trade, industry, wealth, era)
        ("india",        90.0, 75.0, 88.0, 95.0, 95.0, ColonialEra.INDUSTRIAL_COLONIALISM),
        ("nigeria",      70.0, 65.0, 72.0, 60.0, 75.0, ColonialEra.HIGH_IMPERIALISM),
        ("congo",        85.0, 98.0, 70.0, 80.0, 82.0, ColonialEra.HIGH_IMPERIALISM),
        ("latin_america",80.0, 90.0, 76.0, 65.0, 78.0, ColonialEra.MERCANTILE_EXPANSION),
        ("indonesia",    65.0, 70.0, 60.0, 55.0, 62.0, ColonialEra.INDUSTRIAL_COLONIALISM),
        ("ghana",        55.0, 50.0, 58.0, 50.0, 54.0, ColonialEra.HIGH_IMPERIALISM),
    ]
    for col_id, res, lab, trade, ind, wth, era in cei_data:
        raw = (res + lab + trade + ind + wth) / 5.0
        if raw >= 81:
            sev = ExtractionSeverity.SEVERE
        elif raw >= 51:
            sev = ExtractionSeverity.HIGH
        elif raw >= 21:
            sev = ExtractionSeverity.MODERATE
        else:
            sev = ExtractionSeverity.MINIMAL
        r.cei_scores[col_id] = CEIScore(
            colony_id=col_id, resource_extraction=res, labor_exploitation=lab,
            trade_imbalance=trade, industry_suppression=ind, wealth_transfer=wth,
            raw_cei=raw, severity=sev, era=era,
        )

    # DRS scores (modern)
    drs_data = [
        # (colony_id, foreign_debt, import_dep, currency_ctrl, foreign_own)
        ("nigeria",      70.0, 55.0, 60.0, 75.0),
        ("congo",        80.0, 65.0, 70.0, 85.0),
        ("latin_america",55.0, 45.0, 40.0, 60.0),
        ("india",        35.0, 30.0, 20.0, 40.0,),
        ("indonesia",    45.0, 40.0, 35.0, 55.0),
        ("ghana",        60.0, 50.0, 55.0, 65.0),
    ]
    for row in drs_data:
        col_id, fd, imp, cur, fo = row[0], row[1], row[2], row[3], row[4]
        raw = (fd + imp + cur + fo) / 4.0
        r.drs_scores[col_id] = DRSScore(
            colony_id=col_id, foreign_debt_score=fd, import_dependency_score=imp,
            currency_control_score=cur, foreign_ownership_score=fo, raw_drs=raw,
        )
