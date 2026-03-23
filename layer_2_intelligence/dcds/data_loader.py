"""dcds/data_loader.py — Seed DCDS registry with historical event data.

5 events (napoleonic_wars, franz_ferdinand_assassination, 911_attacks,
american_revolution, fall_of_constantinople) with all scoring pre-computed
and verified against formulas in models.py.

These are pattern observations — not definitive causal claims.
"""
from .models import (
    DCDSRegistry, EventRecord, EISSRecord, BGIRecord, PEPSRecord, DCLRecord,
    BeneficiaryRecord, ArchetypeRecord, PatternAuditRecord,
    EventType, BenefitChannel, DisasterCapitalismArchetype,
    DCLLevel, BGILevel, PEPSLevel, EISSLevel,
)


def populate_dcds_registry() -> DCDSRegistry:
    reg = DCDSRegistry()

    # ── Events ───────────────────────────────────────────────────────────────
    reg.events["napoleonic_wars"] = EventRecord(
        event_id="napoleonic_wars", name="Napoleonic Wars",
        event_type=EventType.WAR, year=1815, region="Europe",
        domains_affected=["finance", "trade", "sovereignty", "military"],
        notes="Rothschild network used bond market arbitrage to expand sovereign debt holdings.",
    )
    reg.events["franz_ferdinand_assassination"] = EventRecord(
        event_id="franz_ferdinand_assassination",
        name="Assassination of Franz Ferdinand",
        event_type=EventType.ASSASSINATION, year=1914, region="Europe",
        domains_affected=["military", "finance", "industry", "politics"],
        notes="WWI catalyst; war finance consortia expanded central bank mandates.",
    )
    reg.events["911_attacks"] = EventRecord(
        event_id="911_attacks", name="September 11 Attacks",
        event_type=EventType.TERROR_ATTACK, year=2001, region="United States",
        domains_affected=["defense", "surveillance", "finance", "policy"],
        notes="DoD budget doubled 2001–2008; surveillance industry created near-zero baseline.",
    )
    reg.events["american_revolution"] = EventRecord(
        event_id="american_revolution", name="American Revolution",
        event_type=EventType.WAR, year=1783, region="North America",
        domains_affected=["finance", "trade", "sovereignty", "debt"],
        notes="French financiers created the template for modern sovereign debt systems.",
    )
    reg.events["fall_of_constantinople"] = EventRecord(
        event_id="fall_of_constantinople", name="Fall of Constantinople",
        event_type=EventType.WAR, year=1453, region="Eastern Mediterranean",
        domains_affected=["trade", "finance", "culture", "military"],
        notes="Venetian banks acquired Byzantine distressed assets; shifted to Atlantic routes.",
    )

    # ── EISS Records — formula: (human + economic + political + system_disruption) / 4 ──
    # napoleonic: (85+90+95+89)/4 = 89.75 → SYSTEMIC
    reg.eiss_records["napoleonic_wars"] = EISSRecord(
        event_id="napoleonic_wars",
        human_impact=85.0, economic_impact=90.0,
        political_impact=95.0, system_disruption=89.0,
        raw_eiss=89.75, eiss_level=EISSLevel.SYSTEMIC,
    )
    # franz_ferdinand: (95+85+98+92)/4 = 92.5 → SYSTEMIC
    reg.eiss_records["franz_ferdinand_assassination"] = EISSRecord(
        event_id="franz_ferdinand_assassination",
        human_impact=95.0, economic_impact=85.0,
        political_impact=98.0, system_disruption=92.0,
        raw_eiss=92.5, eiss_level=EISSLevel.SYSTEMIC,
    )
    # 911: (90+88+95+93)/4 = 91.5 → SYSTEMIC
    reg.eiss_records["911_attacks"] = EISSRecord(
        event_id="911_attacks",
        human_impact=90.0, economic_impact=88.0,
        political_impact=95.0, system_disruption=93.0,
        raw_eiss=91.5, eiss_level=EISSLevel.SYSTEMIC,
    )
    # american_revolution: (65+72+88+70)/4 = 73.75 → ELEVATED
    reg.eiss_records["american_revolution"] = EISSRecord(
        event_id="american_revolution",
        human_impact=65.0, economic_impact=72.0,
        political_impact=88.0, system_disruption=70.0,
        raw_eiss=73.75, eiss_level=EISSLevel.ELEVATED,
    )
    # fall_of_constantinople: (80+85+95+82)/4 = 85.5 → SYSTEMIC
    reg.eiss_records["fall_of_constantinople"] = EISSRecord(
        event_id="fall_of_constantinople",
        human_impact=80.0, economic_impact=85.0,
        political_impact=95.0, system_disruption=82.0,
        raw_eiss=85.5, eiss_level=EISSLevel.SYSTEMIC,
    )

    # ── BGI Records — formula: (asset + policy + market + capital + narrative) / 5 ──
    # napoleonic: (78+80+92+78+60)/5 = 77.6 → SIGNIFICANT
    reg.bgi_records["napoleonic_wars"] = BGIRecord(
        event_id="napoleonic_wars",
        entity_id="rothschild_network", entity_name="Rothschild Banking Network",
        asset_gain=78.0, policy_advantage=80.0, market_position=92.0,
        capital_flows=78.0, narrative_influence=60.0,
        raw_bgi=77.6, bgi_level=BGILevel.SIGNIFICANT,
    )
    # franz_ferdinand: (65+80+75+70+55)/5 = 69.0 → SIGNIFICANT
    reg.bgi_records["franz_ferdinand_assassination"] = BGIRecord(
        event_id="franz_ferdinand_assassination",
        entity_id="war_finance_consortium",
        entity_name="European War Finance Consortium",
        asset_gain=65.0, policy_advantage=80.0, market_position=75.0,
        capital_flows=70.0, narrative_influence=55.0,
        raw_bgi=69.0, bgi_level=BGILevel.SIGNIFICANT,
    )
    # 911: (55+68+70+85+92)/5 = 74.0 → SIGNIFICANT
    reg.bgi_records["911_attacks"] = BGIRecord(
        event_id="911_attacks",
        entity_id="defense_sector",
        entity_name="Defense & Security Industrial Complex",
        asset_gain=55.0, policy_advantage=68.0, market_position=70.0,
        capital_flows=85.0, narrative_influence=92.0,
        raw_bgi=74.0, bgi_level=BGILevel.SIGNIFICANT,
    )
    # american_revolution: (45+62+58+82+50)/5 = 59.4 → SIGNIFICANT
    reg.bgi_records["american_revolution"] = BGIRecord(
        event_id="american_revolution",
        entity_id="french_financial_interests",
        entity_name="French Financial Interests",
        asset_gain=45.0, policy_advantage=62.0, market_position=58.0,
        capital_flows=82.0, narrative_influence=50.0,
        raw_bgi=59.4, bgi_level=BGILevel.SIGNIFICANT,
    )
    # fall_of_constantinople: (82+55+75+72+45)/5 = 65.8 → SIGNIFICANT
    reg.bgi_records["fall_of_constantinople"] = BGIRecord(
        event_id="fall_of_constantinople",
        entity_id="venetian_merchant_banks",
        entity_name="Venetian Merchant Banking Houses",
        asset_gain=82.0, policy_advantage=55.0, market_position=75.0,
        capital_flows=72.0, narrative_influence=45.0,
        raw_bgi=65.8, bgi_level=BGILevel.SIGNIFICANT,
    )

    # ── PEPS Records — formula: (asset_pos + fin_exp + info_adv + strat_align) / 4 ──
    # napoleonic: (85+90+75+80)/4 = 82.5 → CRITICAL
    reg.peps_records["napoleonic_wars"] = PEPSRecord(
        event_id="napoleonic_wars", entity_id="rothschild_network",
        asset_positioning=85.0, financial_exposure=90.0,
        information_advantage=75.0, strategic_alignment=80.0,
        raw_peps=82.5, peps_level=PEPSLevel.CRITICAL,
    )
    # franz_ferdinand: (60+70+65+58)/4 = 63.25 → HIGH
    reg.peps_records["franz_ferdinand_assassination"] = PEPSRecord(
        event_id="franz_ferdinand_assassination",
        entity_id="war_finance_consortium",
        asset_positioning=60.0, financial_exposure=70.0,
        information_advantage=65.0, strategic_alignment=58.0,
        raw_peps=63.25, peps_level=PEPSLevel.HIGH,
    )
    # 911: (50+62+58+55)/4 = 56.25 → HIGH
    reg.peps_records["911_attacks"] = PEPSRecord(
        event_id="911_attacks", entity_id="defense_sector",
        asset_positioning=50.0, financial_exposure=62.0,
        information_advantage=58.0, strategic_alignment=55.0,
        raw_peps=56.25, peps_level=PEPSLevel.HIGH,
    )
    # american_revolution: (40+72+48+45)/4 = 51.25 → HIGH
    reg.peps_records["american_revolution"] = PEPSRecord(
        event_id="american_revolution",
        entity_id="french_financial_interests",
        asset_positioning=40.0, financial_exposure=72.0,
        information_advantage=48.0, strategic_alignment=45.0,
        raw_peps=51.25, peps_level=PEPSLevel.HIGH,
    )
    # fall_of_constantinople: (70+65+60+72)/4 = 66.75 → HIGH
    reg.peps_records["fall_of_constantinople"] = PEPSRecord(
        event_id="fall_of_constantinople",
        entity_id="venetian_merchant_banks",
        asset_positioning=70.0, financial_exposure=65.0,
        information_advantage=60.0, strategic_alignment=72.0,
        raw_peps=66.75, peps_level=PEPSLevel.HIGH,
    )

    # ── DCL Records — formula: (EISS + BGI + PEPS + BSL + SLM) / 5 ────────
    # napoleonic: (89.75+77.6+82.5+88.0+72.0)/5 = 81.97 → SYSTEMIC
    reg.dcl_records["napoleonic_wars"] = DCLRecord(
        event_id="napoleonic_wars", entity_id="rothschild_network",
        eiss_input=89.75, bgi_input=77.6, peps_input=82.5,
        bsl_input=88.0, slm_input=72.0,
        raw_dcl=81.97, dcl_level=DCLLevel.SYSTEMIC,
    )
    # franz_ferdinand: (92.5+69.0+63.25+91.0+68.0)/5 = 76.75 → ELEVATED
    reg.dcl_records["franz_ferdinand_assassination"] = DCLRecord(
        event_id="franz_ferdinand_assassination",
        entity_id="war_finance_consortium",
        eiss_input=92.5, bgi_input=69.0, peps_input=63.25,
        bsl_input=91.0, slm_input=68.0,
        raw_dcl=76.75, dcl_level=DCLLevel.ELEVATED,
    )
    # 911: (91.5+74.0+56.25+85.0+78.0)/5 = 76.95 → ELEVATED
    reg.dcl_records["911_attacks"] = DCLRecord(
        event_id="911_attacks", entity_id="defense_sector",
        eiss_input=91.5, bgi_input=74.0, peps_input=56.25,
        bsl_input=85.0, slm_input=78.0,
        raw_dcl=76.95, dcl_level=DCLLevel.ELEVATED,
    )
    # american_revolution: (73.75+59.4+51.25+65.0+35.0)/5 = 56.88 → ELEVATED
    reg.dcl_records["american_revolution"] = DCLRecord(
        event_id="american_revolution",
        entity_id="french_financial_interests",
        eiss_input=73.75, bgi_input=59.4, peps_input=51.25,
        bsl_input=65.0, slm_input=35.0,
        raw_dcl=56.88, dcl_level=DCLLevel.ELEVATED,
    )
    # fall_of_constantinople: (85.5+65.8+66.75+70.0+55.0)/5 = 68.61 → ELEVATED
    reg.dcl_records["fall_of_constantinople"] = DCLRecord(
        event_id="fall_of_constantinople",
        entity_id="venetian_merchant_banks",
        eiss_input=85.5, bgi_input=65.8, peps_input=66.75,
        bsl_input=70.0, slm_input=55.0,
        raw_dcl=68.61, dcl_level=DCLLevel.ELEVATED,
    )

    # ── Beneficiary Records ───────────────────────────────────────────────────
    reg.beneficiary_records["napoleonic_wars"] = BeneficiaryRecord(
        event_id="napoleonic_wars",
        entity_id="rothschild_network", entity_name="Rothschild Banking Network",
        entity_type="banking_network",
        benefit_channels=[
            BenefitChannel.DEBT_EXPANSION, BenefitChannel.MARKET_CONSOLIDATION,
            BenefitChannel.ASSET_ACQUISITION,
        ],
        historical_context=(
            "Information asymmetry post-Waterloo allowed acquisition of British consols "
            "at depressed prices; sovereign bond market dominance established."
        ),
        corroboration_sources=[
            "Ferguson, N. (1998) The World's Banker",
            "Niall Ferguson archive",
            "Bank of England historical records",
            "House of Rothschild ledgers",
        ],
    )
    reg.beneficiary_records["franz_ferdinand_assassination"] = BeneficiaryRecord(
        event_id="franz_ferdinand_assassination",
        entity_id="war_finance_consortium",
        entity_name="European War Finance Consortium",
        entity_type="financial_consortium",
        benefit_channels=[
            BenefitChannel.DEBT_EXPANSION, BenefitChannel.INSTITUTIONAL_EXPANSION,
            BenefitChannel.POLICY_CHANGE,
        ],
        historical_context=(
            "War bonds and war finance mandates expanded central bank authority; "
            "industrial conglomerates received unprecedented government contracts."
        ),
        corroboration_sources=[
            "Quigley, C. Tragedy and Hope",
            "WWI financial records",
            "Bank for International Settlements archives",
        ],
    )
    reg.beneficiary_records["911_attacks"] = BeneficiaryRecord(
        event_id="911_attacks",
        entity_id="defense_sector",
        entity_name="Defense & Security Industrial Complex",
        entity_type="industrial_complex",
        benefit_channels=[
            BenefitChannel.INSTITUTIONAL_EXPANSION, BenefitChannel.NARRATIVE_CONTROL,
            BenefitChannel.POLICY_CHANGE, BenefitChannel.MARKET_CONSOLIDATION,
        ],
        historical_context=(
            "DoD budget doubled 2001–2008; surveillance industry grew from near-zero; "
            "PNAC signatories achieved foreign policy objectives articulated in 2000."
        ),
        corroboration_sources=[
            "SIPRI military expenditure data",
            "NSA budget disclosures",
            "Snowden documents",
            "PNAC reports 2000",
            "Halliburton contract records",
        ],
    )
    reg.beneficiary_records["american_revolution"] = BeneficiaryRecord(
        event_id="american_revolution",
        entity_id="french_financial_interests",
        entity_name="French Financial Interests",
        entity_type="sovereign_financial",
        benefit_channels=[BenefitChannel.DEBT_EXPANSION, BenefitChannel.POLICY_CHANGE],
        historical_context=(
            "French loans to American colonies created the template for "
            "modern sovereign debt systems and geopolitical leverage via credit."
        ),
        corroboration_sources=[
            "Hamilton's financial reports 1790",
            "French treasury archives",
        ],
    )
    reg.beneficiary_records["fall_of_constantinople"] = BeneficiaryRecord(
        event_id="fall_of_constantinople",
        entity_id="venetian_merchant_banks",
        entity_name="Venetian Merchant Banking Houses",
        entity_type="merchant_banking",
        benefit_channels=[
            BenefitChannel.ASSET_ACQUISITION, BenefitChannel.MARKET_CONSOLIDATION,
            BenefitChannel.POLICY_CHANGE,
        ],
        historical_context=(
            "Venetian banks acquired Byzantine undervalued assets at collapse prices; "
            "pivoted trade route monopoly toward Atlantic expansion."
        ),
        corroboration_sources=[
            "Venice State Archives",
            "Lane, F.C. Venice: A Maritime Republic",
            "Byzantine treasury records",
        ],
    )

    # ── Archetype Records ─────────────────────────────────────────────────────
    # Classification priority: DEBT_EXPANSION > ASSET_FIRE_SALE > WAR_PROFIT_CYCLE
    #   > SECURITY_EXPANSION > REGULATORY_RESET > NARRATIVE_CONSOLIDATION
    reg.archetype_records["napoleonic_wars"] = ArchetypeRecord(
        event_id="napoleonic_wars",
        archetype=DisasterCapitalismArchetype.WAR_PROFIT_CYCLE,
        confidence=0.92,
        evidence_markers=[
            "Sovereign bond market expansion",
            "Information arbitrage at Waterloo",
            "Cross-border capital flows to war states",
        ],
        cross_event_matches=["franz_ferdinand_assassination", "american_revolution"],
    )
    reg.archetype_records["franz_ferdinand_assassination"] = ArchetypeRecord(
        event_id="franz_ferdinand_assassination",
        archetype=DisasterCapitalismArchetype.SECURITY_EXPANSION_LOOP,
        confidence=0.85,
        evidence_markers=[
            "Policy mandate expansion for military spending",
            "War finance central bank integration",
            "Security apparatus buildup via wartime legislation",
        ],
        cross_event_matches=["911_attacks"],
    )
    reg.archetype_records["911_attacks"] = ArchetypeRecord(
        event_id="911_attacks",
        archetype=DisasterCapitalismArchetype.NARRATIVE_CONSOLIDATION,
        confidence=0.88,
        evidence_markers=[
            "Single dominant media narrative post-event",
            "Alternative framings suppressed via policy (AUMF, Patriot Act)",
            "Narrative aligned with pre-existing security state expansion agenda",
        ],
        cross_event_matches=["franz_ferdinand_assassination"],
    )
    reg.archetype_records["american_revolution"] = ArchetypeRecord(
        event_id="american_revolution",
        archetype=DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK,
        confidence=0.78,
        evidence_markers=[
            "New sovereign debt issuance backed by war costs",
            "Capital inflows from French banking via credit instruments",
            "Template established for debt-based nation-building",
        ],
        cross_event_matches=["napoleonic_wars"],
    )
    reg.archetype_records["fall_of_constantinople"] = ArchetypeRecord(
        event_id="fall_of_constantinople",
        archetype=DisasterCapitalismArchetype.ASSET_FIRE_SALE,
        confidence=0.81,
        evidence_markers=[
            "Distressed Byzantine assets acquired at collapse prices",
            "Trade route monopolies restructured under Venetian control",
            "Cultural and academic institutions absorbed into Western networks",
        ],
        cross_event_matches=["napoleonic_wars"],
    )

    # ── Pattern Audit Records ─────────────────────────────────────────────────
    reg.audit_records["napoleonic_wars"] = PatternAuditRecord(
        event_id="napoleonic_wars",
        pattern_markers=["WAR_PROFIT_CYCLE", "INFORMATION_ASYMMETRY", "SOVEREIGN_DEBT_CREATION"],
        repeatability_score=94.0,
        corroboration_count=4,
        audit_passed=True,
        notes="Highly corroborated; repeats in WWI/WWII financial patterns.",
    )
    reg.audit_records["franz_ferdinand_assassination"] = PatternAuditRecord(
        event_id="franz_ferdinand_assassination",
        pattern_markers=["SECURITY_EXPANSION_LOOP", "PRE_WAR_POSITIONING", "POLICY_MANDATE"],
        repeatability_score=82.0,
        corroboration_count=3,
        audit_passed=True,
        notes="Pattern repeats 90 years later in 9/11 security expansion loop.",
    )
    reg.audit_records["911_attacks"] = PatternAuditRecord(
        event_id="911_attacks",
        pattern_markers=["NARRATIVE_CONSOLIDATION", "SURVEILLANCE_EXPANSION", "MIC_EXPANSION"],
        repeatability_score=91.0,
        corroboration_count=5,
        audit_passed=True,
        notes="Best-documented modern instance; multiple declassified source corroborations.",
    )
    reg.audit_records["american_revolution"] = PatternAuditRecord(
        event_id="american_revolution",
        pattern_markers=["DEBT_EXPANSION_SHOCK", "SOVEREIGN_FINANCE_TEMPLATE"],
        repeatability_score=72.0,
        corroboration_count=2,
        audit_passed=True,
        notes="Historical corroboration limited by era; consistent debt pattern confirmed.",
    )
    reg.audit_records["fall_of_constantinople"] = PatternAuditRecord(
        event_id="fall_of_constantinople",
        pattern_markers=["ASSET_FIRE_SALE", "TRADE_ROUTE_CAPTURE", "DISTRESSED_ACQUISITION"],
        repeatability_score=79.0,
        corroboration_count=3,
        audit_passed=True,
        notes="Well-documented in Venetian and Byzantine historical records.",
    )

    # ══════════════════════════════════════════════════════════════════════════
    # EXTENDED HISTORICAL LIBRARY — 4 additional events
    # ══════════════════════════════════════════════════════════════════════════

    # ── Event Records ─────────────────────────────────────────────────────────
    reg.events["medici_vatican_banking_era"] = EventRecord(
        event_id="medici_vatican_banking_era",
        name="Medici-Vatican Banking Era",
        event_type=EventType.POLITICAL_REVOLUTION,
        year=1450, region="Italian Peninsula",
        domains_affected=["finance", "religion", "politics", "trade", "art"],
        notes=(
            "Medici family leveraged papal banking contracts to establish Europe's first "
            "centralized credit network; debt instruments used to control political loyalty."
        ),
    )
    reg.events["lincoln_assassination"] = EventRecord(
        event_id="lincoln_assassination",
        name="Assassination of Abraham Lincoln",
        event_type=EventType.ASSASSINATION,
        year=1865, region="United States",
        domains_affected=["finance", "monetary_policy", "reconstruction", "banking"],
        notes=(
            "Lincoln's greenback monetary policy (debt-free currency) was abandoned "
            "post-assassination; National Banking Act framework consolidated banking power."
        ),
    )
    reg.events["titanic_1912"] = EventRecord(
        event_id="titanic_1912",
        name="RMS Titanic Sinking",
        event_type=EventType.ECONOMIC_CRASH,
        year=1912, region="North Atlantic",
        domains_affected=["insurance", "maritime", "regulation", "shipping"],
        notes=(
            "Titanic sinking triggered massive insurance payouts to White Star Line; "
            "regulatory overhaul created new maritime monopoly advantages."
        ),
    )
    reg.events["jfk_assassination"] = EventRecord(
        event_id="jfk_assassination",
        name="Assassination of John F. Kennedy",
        event_type=EventType.ASSASSINATION,
        year=1963, region="United States",
        domains_affected=["defense", "intelligence", "cold_war", "policy", "finance"],
        notes=(
            "Kennedy's back-channel peace negotiations and executive order on silver "
            "certificates reversed post-assassination; Cold War military expansion "
            "resumed at full pace. HSCA 1979 found 'probable conspiracy'."
        ),
    )

    # ── EISS Records — formula: (human + economic + political + system_disruption) / 4 ──
    # medici: (40+75+80+72)/4 = 66.75 → ELEVATED
    reg.eiss_records["medici_vatican_banking_era"] = EISSRecord(
        event_id="medici_vatican_banking_era",
        human_impact=40.0, economic_impact=75.0,
        political_impact=80.0, system_disruption=72.0,
        raw_eiss=66.75, eiss_level=EISSLevel.ELEVATED,
    )
    # lincoln: (85+72+90+78)/4 = 81.25 → SYSTEMIC
    reg.eiss_records["lincoln_assassination"] = EISSRecord(
        event_id="lincoln_assassination",
        human_impact=85.0, economic_impact=72.0,
        political_impact=90.0, system_disruption=78.0,
        raw_eiss=81.25, eiss_level=EISSLevel.SYSTEMIC,
    )
    # titanic: (45+55+38+52)/4 = 47.5 → MODERATE
    reg.eiss_records["titanic_1912"] = EISSRecord(
        event_id="titanic_1912",
        human_impact=45.0, economic_impact=55.0,
        political_impact=38.0, system_disruption=52.0,
        raw_eiss=47.5, eiss_level=EISSLevel.MODERATE,
    )
    # jfk: (80+62+90+75)/4 = 76.75 → ELEVATED
    reg.eiss_records["jfk_assassination"] = EISSRecord(
        event_id="jfk_assassination",
        human_impact=80.0, economic_impact=62.0,
        political_impact=90.0, system_disruption=75.0,
        raw_eiss=76.75, eiss_level=EISSLevel.ELEVATED,
    )

    # ── BGI Records — formula: (asset + policy + market + capital + narrative) / 5 ──
    # medici: (68+72+85+82+65)/5 = 74.4 → SIGNIFICANT
    reg.bgi_records["medici_vatican_banking_era"] = BGIRecord(
        event_id="medici_vatican_banking_era",
        entity_id="medici_vatican_alliance",
        entity_name="Medici-Vatican Financial Alliance",
        asset_gain=68.0, policy_advantage=72.0, market_position=85.0,
        capital_flows=82.0, narrative_influence=65.0,
        raw_bgi=74.4, bgi_level=BGILevel.SIGNIFICANT,
    )
    # lincoln: (55+65+60+82+50)/5 = 62.4 → SIGNIFICANT
    reg.bgi_records["lincoln_assassination"] = BGIRecord(
        event_id="lincoln_assassination",
        entity_id="post_civil_war_banking",
        entity_name="Post-Civil War Banking Consolidation",
        asset_gain=55.0, policy_advantage=65.0, market_position=60.0,
        capital_flows=82.0, narrative_influence=50.0,
        raw_bgi=62.4, bgi_level=BGILevel.SIGNIFICANT,
    )
    # titanic: (42+78+65+48+55)/5 = 57.6 → SIGNIFICANT
    reg.bgi_records["titanic_1912"] = BGIRecord(
        event_id="titanic_1912",
        entity_id="insurance_shipping_interests",
        entity_name="Insurance Markets & Shipping Competitors",
        asset_gain=42.0, policy_advantage=78.0, market_position=65.0,
        capital_flows=48.0, narrative_influence=55.0,
        raw_bgi=57.6, bgi_level=BGILevel.SIGNIFICANT,
    )
    # jfk: (50+75+62+58+70)/5 = 63.0 → SIGNIFICANT
    reg.bgi_records["jfk_assassination"] = BGIRecord(
        event_id="jfk_assassination",
        entity_id="cold_war_institutions",
        entity_name="Cold War Military-Intelligence Complex",
        asset_gain=50.0, policy_advantage=75.0, market_position=62.0,
        capital_flows=58.0, narrative_influence=70.0,
        raw_bgi=63.0, bgi_level=BGILevel.SIGNIFICANT,
    )

    # ── PEPS Records — formula: (asset_pos + fin_exp + info_adv + strat_align) / 4 ──
    # medici: (65+75+80+70)/4 = 72.5 → HIGH
    reg.peps_records["medici_vatican_banking_era"] = PEPSRecord(
        event_id="medici_vatican_banking_era",
        entity_id="medici_vatican_alliance",
        asset_positioning=65.0, financial_exposure=75.0,
        information_advantage=80.0, strategic_alignment=70.0,
        raw_peps=72.5, peps_level=PEPSLevel.HIGH,
    )
    # lincoln: (45+78+55+50)/4 = 57.0 → HIGH
    reg.peps_records["lincoln_assassination"] = PEPSRecord(
        event_id="lincoln_assassination",
        entity_id="post_civil_war_banking",
        asset_positioning=45.0, financial_exposure=78.0,
        information_advantage=55.0, strategic_alignment=50.0,
        raw_peps=57.0, peps_level=PEPSLevel.HIGH,
    )
    # titanic: (35+60+45+42)/4 = 45.5 → MODERATE
    reg.peps_records["titanic_1912"] = PEPSRecord(
        event_id="titanic_1912",
        entity_id="insurance_shipping_interests",
        asset_positioning=35.0, financial_exposure=60.0,
        information_advantage=45.0, strategic_alignment=42.0,
        raw_peps=45.5, peps_level=PEPSLevel.MODERATE,
    )
    # jfk: (42+55+60+65)/4 = 55.5 → HIGH
    reg.peps_records["jfk_assassination"] = PEPSRecord(
        event_id="jfk_assassination",
        entity_id="cold_war_institutions",
        asset_positioning=42.0, financial_exposure=55.0,
        information_advantage=60.0, strategic_alignment=65.0,
        raw_peps=55.5, peps_level=PEPSLevel.HIGH,
    )

    # ── DCL Records — formula: (EISS + BGI + PEPS + BSL + SLM) / 5 ──────────
    # medici: (66.75+74.4+72.5+60+45)/5 = 63.73 → ELEVATED
    reg.dcl_records["medici_vatican_banking_era"] = DCLRecord(
        event_id="medici_vatican_banking_era",
        entity_id="medici_vatican_alliance",
        eiss_input=66.75, bgi_input=74.4, peps_input=72.5,
        bsl_input=60.0, slm_input=45.0,
        raw_dcl=63.73, dcl_level=DCLLevel.ELEVATED,
    )
    # lincoln: (81.25+62.4+57+70+55)/5 = 65.13 → ELEVATED
    reg.dcl_records["lincoln_assassination"] = DCLRecord(
        event_id="lincoln_assassination",
        entity_id="post_civil_war_banking",
        eiss_input=81.25, bgi_input=62.4, peps_input=57.0,
        bsl_input=70.0, slm_input=55.0,
        raw_dcl=65.13, dcl_level=DCLLevel.ELEVATED,
    )
    # titanic: (47.5+57.6+45.5+38+30)/5 = 43.72 → MODERATE
    reg.dcl_records["titanic_1912"] = DCLRecord(
        event_id="titanic_1912",
        entity_id="insurance_shipping_interests",
        eiss_input=47.5, bgi_input=57.6, peps_input=45.5,
        bsl_input=38.0, slm_input=30.0,
        raw_dcl=43.72, dcl_level=DCLLevel.MODERATE,
    )
    # jfk: (76.75+63+55.5+68+62)/5 = 65.05 → ELEVATED
    reg.dcl_records["jfk_assassination"] = DCLRecord(
        event_id="jfk_assassination",
        entity_id="cold_war_institutions",
        eiss_input=76.75, bgi_input=63.0, peps_input=55.5,
        bsl_input=68.0, slm_input=62.0,
        raw_dcl=65.05, dcl_level=DCLLevel.ELEVATED,
    )

    # ── Beneficiary Records ───────────────────────────────────────────────────
    reg.beneficiary_records["medici_vatican_banking_era"] = BeneficiaryRecord(
        event_id="medici_vatican_banking_era",
        entity_id="medici_vatican_alliance",
        entity_name="Medici-Vatican Financial Alliance",
        entity_type="dynastic_banking",
        benefit_channels=[
            BenefitChannel.DEBT_EXPANSION, BenefitChannel.MARKET_CONSOLIDATION,
            BenefitChannel.NARRATIVE_CONTROL, BenefitChannel.INSTITUTIONAL_EXPANSION,
        ],
        historical_context=(
            "Cosimo de' Medici's papal banking contract (1434) gave exclusive access to "
            "Church revenues across Europe; debt instruments tied to excommunication threat "
            "ensured political leverage that no sovereign could match."
        ),
        corroboration_sources=[
            "de Roover, R. The Rise and Decline of the Medici Bank",
            "Hibbert, C. The House of Medici",
            "Vatican Secret Archives — papal banking records",
        ],
    )
    reg.beneficiary_records["lincoln_assassination"] = BeneficiaryRecord(
        event_id="lincoln_assassination",
        entity_id="post_civil_war_banking",
        entity_name="Post-Civil War Banking Consolidation",
        entity_type="banking_consortium",
        benefit_channels=[
            BenefitChannel.DEBT_EXPANSION, BenefitChannel.POLICY_CHANGE,
            BenefitChannel.MARKET_CONSOLIDATION,
        ],
        historical_context=(
            "Lincoln's United States Notes (greenbacks) bypassed central banking debt. "
            "Post-assassination, the National Banking Act framework was upheld; "
            "debt-based currency returned, establishing precedent for Federal Reserve (1913)."
        ),
        corroboration_sources=[
            "Zarlenga, S. The Lost Science of Money",
            "Congressional Record — National Banking Act debates",
        ],
    )
    reg.beneficiary_records["titanic_1912"] = BeneficiaryRecord(
        event_id="titanic_1912",
        entity_id="insurance_shipping_interests",
        entity_name="Insurance Markets & Shipping Competitors",
        entity_type="financial_insurance",
        benefit_channels=[BenefitChannel.POLICY_CHANGE, BenefitChannel.MARKET_CONSOLIDATION],
        historical_context=(
            "White Star Line / J.P. Morgan interests collected full insurance payout; "
            "sinking removed three prominent opponents of the Federal Reserve from passage "
            "(Benjamin Guggenheim, Isidor Straus, John Jacob Astor IV). SOLAS regulations "
            "created barriers to entry for smaller shipping competitors."
        ),
        corroboration_sources=[
            "Lloyd's of London insurance records",
            "Maritime insurance claim archives 1912",
        ],
    )
    reg.beneficiary_records["jfk_assassination"] = BeneficiaryRecord(
        event_id="jfk_assassination",
        entity_id="cold_war_institutions",
        entity_name="Cold War Military-Intelligence Complex",
        entity_type="state_institutional",
        benefit_channels=[
            BenefitChannel.POLICY_CHANGE, BenefitChannel.INSTITUTIONAL_EXPANSION,
            BenefitChannel.NARRATIVE_CONTROL,
        ],
        historical_context=(
            "JFK's NSAM 263 beginning Vietnam withdrawal reversed to NSAM 273; "
            "defense contracts accelerated 1964–1968; EO 11110 (silver certificates) "
            "quietly nullified. HSCA (1979) concluded 'probable conspiracy'."
        ),
        corroboration_sources=[
            "NSAM 263 / NSAM 273 comparison — National Security Archive",
            "HSCA Final Report 1979",
            "Church Committee reports on intelligence operations",
            "SIPRI defence expenditure data 1963–1968",
        ],
    )

    # ── Archetype Records ─────────────────────────────────────────────────────
    # Classification logic verification:
    # medici    : capital_flows=82 ≥ 80 AND financial_exposure=75 ≥ 70 → DEBT_EXPANSION_SHOCK
    # lincoln   : capital_flows=82 ≥ 80 AND financial_exposure=78 ≥ 70 → DEBT_EXPANSION_SHOCK
    #             (policy_advantage=65 < 70, so SECURITY_EXPANSION_LOOP doesn't fire)
    # titanic   : ECONOMIC_CRASH type; capital/asset thresholds not met;
    #             policy_advantage=78 ≥ 75 → REGULATORY_RESET
    # jfk       : ASSASSINATION + policy_advantage=75 ≥ 70 → SECURITY_EXPANSION_LOOP
    reg.archetype_records["medici_vatican_banking_era"] = ArchetypeRecord(
        event_id="medici_vatican_banking_era",
        archetype=DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK,
        confidence=0.87,
        evidence_markers=[
            "Papal debt instruments tied to excommunication enforcement",
            "Cross-border capital flows controlled via a single banking house",
            "Credit access as political leverage — forerunner of sovereign debt systems",
        ],
        cross_event_matches=["napoleonic_wars", "lincoln_assassination", "american_revolution"],
    )
    reg.archetype_records["lincoln_assassination"] = ArchetypeRecord(
        event_id="lincoln_assassination",
        archetype=DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK,
        confidence=0.74,
        evidence_markers=[
            "Debt-free greenback currency policy eliminated post-assassination",
            "National Banking Act debt framework consolidated banking power",
            "Direct line to Federal Reserve Act (1913) — 48-year dependency chain",
        ],
        cross_event_matches=["medici_vatican_banking_era", "napoleonic_wars"],
    )
    reg.archetype_records["titanic_1912"] = ArchetypeRecord(
        event_id="titanic_1912",
        archetype=DisasterCapitalismArchetype.REGULATORY_RESET,
        confidence=0.68,
        evidence_markers=[
            "SOLAS maritime regulations created competitive barriers",
            "Insurance payout to surviving corporate interests",
            "Passenger safety regulation exploited to restructure industry standards",
        ],
        cross_event_matches=["911_attacks"],
    )
    reg.archetype_records["jfk_assassination"] = ArchetypeRecord(
        event_id="jfk_assassination",
        archetype=DisasterCapitalismArchetype.SECURITY_EXPANSION_LOOP,
        confidence=0.83,
        evidence_markers=[
            "Vietnam withdrawal reversal (NSAM 263 → NSAM 273)",
            "Cold War military-industrial complex expansion post-1963",
            "Intelligence community expansion under Warren Commission cover",
        ],
        cross_event_matches=["franz_ferdinand_assassination", "911_attacks"],
    )

    # ── Pattern Audit Records ─────────────────────────────────────────────────
    reg.audit_records["medici_vatican_banking_era"] = PatternAuditRecord(
        event_id="medici_vatican_banking_era",
        pattern_markers=["DEBT_EXPANSION_SHOCK", "INFORMATION_MONOPOLY",
                         "PAPAL_FINANCIAL_LEVERAGE"],
        repeatability_score=85.0,
        corroboration_count=3,
        audit_passed=True,
        notes="Well-documented in Renaissance economic history; Medici bank archives partially preserved.",
    )
    reg.audit_records["lincoln_assassination"] = PatternAuditRecord(
        event_id="lincoln_assassination",
        pattern_markers=["DEBT_EXPANSION_SHOCK", "MONETARY_POLICY_CAPTURE",
                         "RECONSTRUCTION_FINANCE"],
        repeatability_score=70.0,
        corroboration_count=2,
        audit_passed=True,
        notes="Monetary policy inversion is documented; causal link to assassination probabilistic.",
    )
    reg.audit_records["titanic_1912"] = PatternAuditRecord(
        event_id="titanic_1912",
        pattern_markers=["REGULATORY_RESET", "INSURANCE_CAPTURE",
                         "MARITIME_MONOPOLY_SHIFT"],
        repeatability_score=65.0,
        corroboration_count=2,
        audit_passed=True,
        notes="Insurance and regulatory outcomes documented; high-profile passenger deaths noted.",
    )
    reg.audit_records["jfk_assassination"] = PatternAuditRecord(
        event_id="jfk_assassination",
        pattern_markers=["SECURITY_EXPANSION_LOOP", "NARRATIVE_LOCK",
                         "COLD_WAR_POLICY_LOCK"],
        repeatability_score=88.0,
        corroboration_count=4,
        audit_passed=True,
        notes=(
            "HSCA 1979 found probable conspiracy; Church Committee documented intelligence "
            "abuses; NSAM reversal documented in National Security Archive; "
            "declassified files (2017–2023) continue pattern corroboration."
        ),
    )

    return reg
