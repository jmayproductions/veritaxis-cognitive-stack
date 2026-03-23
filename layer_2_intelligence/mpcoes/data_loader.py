"""mpcoes/data_loader.py — Seed MPCOES registry with 9 historical power consolidation events.

Events mirror DCDS source events, tracking LONG-TERM power outcomes rather than
immediate beneficiaries. All scores are pattern observations, not causal claims.

Archetype classification (applied by ArchetypeEngine):
  FINANCIALIZATION_EXPANSION:  capital_concentration ≥ 80 AND network_expansion ≥ 80
  SECURITY_STATE_EXPANSION:    regulatory_shift ≥ 80 AND (opposition_suppression ≥ 70 OR policy_alignment ≥ 85)
  CORPORATE_CONSOLIDATION_WAVE: market_share_gain ≥ 75 AND capital_concentration ≥ 70 AND policy_alignment < 65
  REGULATORY_CAPTURE_LOOP:     regulatory_shift ≥ 60 AND policy_alignment ≥ 70
  NARRATIVE_NORMALIZATION:     default fallback

MPS formula: (PCI + ICS + NLIS + OWD_weighted) / 4
"""
from .models import (
    MPCOESRegistry,
    PowerEventRecord, PCIRecord, OWDRecord, ICSRecord,
    NLISRecord, MPSRecord, PowerShiftRecord,
    ShockStage, MetaPowerArchetype,
    OWDClassification, PCILevel, ICSLevel, NLISLevel, MPSLevel,
)


def populate_mpcoes_registry() -> MPCOESRegistry:
    reg = MPCOESRegistry()

    # ── Power Events ─────────────────────────────────────────────────────────
    # (source_event_id links back to DCDS registry)

    reg.events["napoleonic_wars"] = PowerEventRecord(
        event_id="napoleonic_wars",
        name="Napoleonic Wars — Rothschild Financial Hegemony",
        source_event_id="napoleonic_wars",
        year_of_shock=1815, year_of_analysis=1850,
        region="Europe",
        stage_reached=ShockStage.NORMALIZATION,
        domains_controlled=["sovereign_debt", "bond_markets", "central_banking", "trade_finance"],
        notes="Rothschild network leveraged war bond arbitrage into permanent European creditor status.",
    )
    reg.events["911_attacks"] = PowerEventRecord(
        event_id="911_attacks",
        name="September 11 — Security-Industrial Complex",
        source_event_id="911_attacks",
        year_of_shock=2001, year_of_analysis=2010,
        region="United States",
        stage_reached=ShockStage.INSTITUTIONALIZATION,
        domains_controlled=["defense_procurement", "surveillance", "intelligence", "foreign_policy"],
        notes="DoD budget doubled; DHS created; surveillance apparatus became permanent infrastructure.",
    )
    reg.events["franz_ferdinand_assassination"] = PowerEventRecord(
        event_id="franz_ferdinand_assassination",
        name="Franz Ferdinand — WW1 Arms & Finance Consolidation",
        source_event_id="franz_ferdinand_assassination",
        year_of_shock=1914, year_of_analysis=1925,
        region="Europe",
        stage_reached=ShockStage.INSTITUTIONALIZATION,
        domains_controlled=["arms_manufacturing", "war_finance", "central_banking"],
        notes="WW1 munitions consortia and war bond networks became permanent defence-finance nexus.",
    )
    reg.events["american_revolution"] = PowerEventRecord(
        event_id="american_revolution",
        name="American Revolution — Federal Banking Architecture",
        source_event_id="american_revolution",
        year_of_shock=1783, year_of_analysis=1800,
        region="North America",
        stage_reached=ShockStage.INSTITUTIONALIZATION,
        domains_controlled=["central_banking", "federal_debt", "customs_revenue", "monetary_policy"],
        notes="Hamilton's financial system locked European and domestic creditors into permanent federal debt structure.",
    )
    reg.events["fall_of_constantinople"] = PowerEventRecord(
        event_id="fall_of_constantinople",
        name="Fall of Constantinople — Venetian Trade Monopoly",
        source_event_id="fall_of_constantinople",
        year_of_shock=1453, year_of_analysis=1500,
        region="Eastern Mediterranean",
        stage_reached=ShockStage.NORMALIZATION,
        domains_controlled=["trade_routes", "luxury_goods", "maritime_insurance", "silver_markets"],
        notes="Genoese and Venetian banks absorbed Byzantine commercial networks; Atlantic pivot completed.",
    )
    reg.events["medici_vatican_banking_era"] = PowerEventRecord(
        event_id="medici_vatican_banking_era",
        name="Medici-Vatican Alliance — Papal Financial Infrastructure",
        source_event_id="medici_vatican_banking_era",
        year_of_shock=1450, year_of_analysis=1510,
        region="Italian Peninsula",
        stage_reached=ShockStage.NORMALIZATION,
        domains_controlled=["papal_finance", "letters_of_credit", "luxury_trade", "sovereign_debt"],
        notes="Medici created the template for European credit systems through Papal partnership.",
    )
    reg.events["lincoln_assassination"] = PowerEventRecord(
        event_id="lincoln_assassination",
        name="Lincoln Assassination — Banking Capture & Greenback Suppression",
        source_event_id="lincoln_assassination",
        year_of_shock=1865, year_of_analysis=1913,
        region="United States",
        stage_reached=ShockStage.NORMALIZATION,
        domains_controlled=["monetary_policy", "national_banking", "debt_financing", "federal_reserve"],
        notes="Greenback suppression enabled National Banking Act consolidation; Federal Reserve (1913) locked in.",
    )
    reg.events["titanic_1912"] = PowerEventRecord(
        event_id="titanic_1912",
        name="Titanic — Maritime Insurance & Regulatory Capture",
        source_event_id="titanic_1912",
        year_of_shock=1912, year_of_analysis=1915,
        region="North Atlantic",
        stage_reached=ShockStage.POLICY_REGULATORY_LOCK,
        domains_controlled=["maritime_insurance", "shipping_regulation"],
        notes="Lloyd's and cartel insurers captured safety regulation; competitors absorbed post-disaster.",
    )
    reg.events["jfk_assassination"] = PowerEventRecord(
        event_id="jfk_assassination",
        name="JFK Assassination — National Security State Expansion",
        source_event_id="jfk_assassination",
        year_of_shock=1963, year_of_analysis=1975,
        region="United States",
        stage_reached=ShockStage.NORMALIZATION,
        domains_controlled=["intelligence_agencies", "cold_war_policy", "narrative_control", "defence_budget"],
        notes="NSC and CIA expanded permanently; Cold War security doctrine institutionalized post-Dallas.",
    )

    # ── PCI Records — formula: (MSG + PC + CC + NE + ND) / 5 ────────────────
    # napoleonic: (92+88+90+92+75)/5 = 437/5 = 87.4 → DOMINANT
    reg.pci_records["napoleonic_wars"] = PCIRecord(
        event_id="napoleonic_wars",
        market_share_gain=92.0, policy_control=88.0, capital_concentration=90.0,
        network_expansion=92.0, narrative_dominance=75.0,
        raw_pci=87.4, pci_level=PCILevel.DOMINANT,
    )
    # 911: (75+88+70+85+90)/5 = 408/5 = 81.6 → DOMINANT
    reg.pci_records["911_attacks"] = PCIRecord(
        event_id="911_attacks",
        market_share_gain=75.0, policy_control=88.0, capital_concentration=70.0,
        network_expansion=85.0, narrative_dominance=90.0,
        raw_pci=81.6, pci_level=PCILevel.DOMINANT,
    )
    # franz_ferdinand: (65+62+65+70+55)/5 = 317/5 = 63.4 → HIGH
    reg.pci_records["franz_ferdinand_assassination"] = PCIRecord(
        event_id="franz_ferdinand_assassination",
        market_share_gain=65.0, policy_control=62.0, capital_concentration=65.0,
        network_expansion=70.0, narrative_dominance=55.0,
        raw_pci=63.4, pci_level=PCILevel.HIGH,
    )
    # american_revolution: (55+75+82+80+52)/5 = 344/5 = 68.8 → HIGH
    reg.pci_records["american_revolution"] = PCIRecord(
        event_id="american_revolution",
        market_share_gain=55.0, policy_control=75.0, capital_concentration=82.0,
        network_expansion=80.0, narrative_dominance=52.0,
        raw_pci=68.8, pci_level=PCILevel.HIGH,
    )
    # fall_of_constantinople: (80+55+78+72+48)/5 = 333/5 = 66.6 → HIGH
    reg.pci_records["fall_of_constantinople"] = PCIRecord(
        event_id="fall_of_constantinople",
        market_share_gain=80.0, policy_control=55.0, capital_concentration=78.0,
        network_expansion=72.0, narrative_dominance=48.0,
        raw_pci=66.6, pci_level=PCILevel.HIGH,
    )
    # medici: (72+70+82+80+65)/5 = 369/5 = 73.8 → HIGH
    reg.pci_records["medici_vatican_banking_era"] = PCIRecord(
        event_id="medici_vatican_banking_era",
        market_share_gain=72.0, policy_control=70.0, capital_concentration=82.0,
        network_expansion=80.0, narrative_dominance=65.0,
        raw_pci=73.8, pci_level=PCILevel.HIGH,
    )
    # lincoln: (70+78+65+65+55)/5 = 333/5 = 66.6 → HIGH
    reg.pci_records["lincoln_assassination"] = PCIRecord(
        event_id="lincoln_assassination",
        market_share_gain=70.0, policy_control=78.0, capital_concentration=65.0,
        network_expansion=65.0, narrative_dominance=55.0,
        raw_pci=66.6, pci_level=PCILevel.HIGH,
    )
    # titanic: (38+55+42+35+30)/5 = 200/5 = 40.0 → MODERATE
    reg.pci_records["titanic_1912"] = PCIRecord(
        event_id="titanic_1912",
        market_share_gain=38.0, policy_control=55.0, capital_concentration=42.0,
        network_expansion=35.0, narrative_dominance=30.0,
        raw_pci=40.0, pci_level=PCILevel.MODERATE,
    )
    # jfk: (65+80+58+72+78)/5 = 353/5 = 70.6 → HIGH
    reg.pci_records["jfk_assassination"] = PCIRecord(
        event_id="jfk_assassination",
        market_share_gain=65.0, policy_control=80.0, capital_concentration=58.0,
        network_expansion=72.0, narrative_dominance=78.0,
        raw_pci=70.6, pci_level=PCILevel.HIGH,
    )

    # ── OWD Records — opportunity window duration ────────────────────────────
    # OWD weight: FLASH=0.25 SHORT=0.50 MEDIUM=0.75 LONG=1.00
    # napoleonic: 4380 days (12 years) → LONG → weight=1.00 → score=85.0
    reg.owd_records["napoleonic_wars"] = OWDRecord(
        event_id="napoleonic_wars",
        owd_days=4380, owd_classification=OWDClassification.LONG,
        raw_owd_score=85.0, owd_weight=1.00, owd_weighted=85.0,
    )
    # 911: 730 days (2 years) → LONG → weight=1.00 → score=72.0
    reg.owd_records["911_attacks"] = OWDRecord(
        event_id="911_attacks",
        owd_days=730, owd_classification=OWDClassification.LONG,
        raw_owd_score=72.0, owd_weight=1.00, owd_weighted=72.0,
    )
    # franz_ferdinand: 1460 days (4 years) → LONG → weight=1.00 → score=75.0
    reg.owd_records["franz_ferdinand_assassination"] = OWDRecord(
        event_id="franz_ferdinand_assassination",
        owd_days=1460, owd_classification=OWDClassification.LONG,
        raw_owd_score=75.0, owd_weight=1.00, owd_weighted=75.0,
    )
    # american_revolution: 3650 days (10 years) → LONG → weight=1.00 → score=70.0
    reg.owd_records["american_revolution"] = OWDRecord(
        event_id="american_revolution",
        owd_days=3650, owd_classification=OWDClassification.LONG,
        raw_owd_score=70.0, owd_weight=1.00, owd_weighted=70.0,
    )
    # fall_of_constantinople: 10950 days (30 years) → LONG → weight=1.00 → score=80.0
    reg.owd_records["fall_of_constantinople"] = OWDRecord(
        event_id="fall_of_constantinople",
        owd_days=10950, owd_classification=OWDClassification.LONG,
        raw_owd_score=80.0, owd_weight=1.00, owd_weighted=80.0,
    )
    # medici: 18250 days (50 years) → LONG → weight=1.00 → score=82.0
    reg.owd_records["medici_vatican_banking_era"] = OWDRecord(
        event_id="medici_vatican_banking_era",
        owd_days=18250, owd_classification=OWDClassification.LONG,
        raw_owd_score=82.0, owd_weight=1.00, owd_weighted=82.0,
    )
    # lincoln: 17520 days (48 years to Federal Reserve) → LONG → weight=1.00 → score=80.0
    reg.owd_records["lincoln_assassination"] = OWDRecord(
        event_id="lincoln_assassination",
        owd_days=17520, owd_classification=OWDClassification.LONG,
        raw_owd_score=80.0, owd_weight=1.00, owd_weighted=80.0,
    )
    # titanic: 90 days (3 months) → SHORT → weight=0.50 → score=30.0
    reg.owd_records["titanic_1912"] = OWDRecord(
        event_id="titanic_1912",
        owd_days=90, owd_classification=OWDClassification.SHORT,
        raw_owd_score=60.0, owd_weight=0.50, owd_weighted=30.0,
    )
    # jfk: 3650 days (10 years) → LONG → weight=1.00 → score=75.0
    reg.owd_records["jfk_assassination"] = OWDRecord(
        event_id="jfk_assassination",
        owd_days=3650, owd_classification=OWDClassification.LONG,
        raw_owd_score=75.0, owd_weight=1.00, owd_weighted=75.0,
    )

    # ── ICS Records — formula: (RS + LC + FS + PA) / 4 ──────────────────────
    # napoleonic: (85+70+90+88)/4 = 333/4 = 83.25 → DOMINANT
    reg.ics_records["napoleonic_wars"] = ICSRecord(
        event_id="napoleonic_wars",
        regulatory_shift=85.0, leadership_change=70.0,
        funding_shift=90.0, policy_alignment=88.0,
        raw_ics=83.25, ics_level=ICSLevel.DOMINANT,
    )
    # 911: (90+75+85+92)/4 = 342/4 = 85.5 → DOMINANT
    reg.ics_records["911_attacks"] = ICSRecord(
        event_id="911_attacks",
        regulatory_shift=90.0, leadership_change=75.0,
        funding_shift=85.0, policy_alignment=92.0,
        raw_ics=85.5, ics_level=ICSLevel.DOMINANT,
    )
    # franz_ferdinand: (82+65+72+68)/4 = 287/4 = 71.75 → HIGH
    reg.ics_records["franz_ferdinand_assassination"] = ICSRecord(
        event_id="franz_ferdinand_assassination",
        regulatory_shift=82.0, leadership_change=65.0,
        funding_shift=72.0, policy_alignment=68.0,
        raw_ics=71.75, ics_level=ICSLevel.HIGH,
    )
    # american_revolution: (75+70+65+72)/4 = 282/4 = 70.5 → HIGH
    reg.ics_records["american_revolution"] = ICSRecord(
        event_id="american_revolution",
        regulatory_shift=75.0, leadership_change=70.0,
        funding_shift=65.0, policy_alignment=72.0,
        raw_ics=70.5, ics_level=ICSLevel.HIGH,
    )
    # fall_of_constantinople: (62+58+70+55)/4 = 245/4 = 61.25 → HIGH
    reg.ics_records["fall_of_constantinople"] = ICSRecord(
        event_id="fall_of_constantinople",
        regulatory_shift=62.0, leadership_change=58.0,
        funding_shift=70.0, policy_alignment=55.0,
        raw_ics=61.25, ics_level=ICSLevel.HIGH,
    )
    # medici: (78+72+85+75)/4 = 310/4 = 77.5 → HIGH
    reg.ics_records["medici_vatican_banking_era"] = ICSRecord(
        event_id="medici_vatican_banking_era",
        regulatory_shift=78.0, leadership_change=72.0,
        funding_shift=85.0, policy_alignment=75.0,
        raw_ics=77.5, ics_level=ICSLevel.HIGH,
    )
    # lincoln: (78+80+75+82)/4 = 315/4 = 78.75 → HIGH
    reg.ics_records["lincoln_assassination"] = ICSRecord(
        event_id="lincoln_assassination",
        regulatory_shift=78.0, leadership_change=80.0,
        funding_shift=75.0, policy_alignment=82.0,
        raw_ics=78.75, ics_level=ICSLevel.HIGH,
    )
    # titanic: (60+45+52+70)/4 = 227/4 = 56.75 → HIGH
    reg.ics_records["titanic_1912"] = ICSRecord(
        event_id="titanic_1912",
        regulatory_shift=60.0, leadership_change=45.0,
        funding_shift=52.0, policy_alignment=70.0,
        raw_ics=56.75, ics_level=ICSLevel.HIGH,
    )
    # jfk: (80+82+70+78)/4 = 310/4 = 77.5 → HIGH
    reg.ics_records["jfk_assassination"] = ICSRecord(
        event_id="jfk_assassination",
        regulatory_shift=80.0, leadership_change=82.0,
        funding_shift=70.0, policy_alignment=78.0,
        raw_ics=77.5, ics_level=ICSLevel.HIGH,
    )

    # ── NLIS Records — formula: (MR + PE + CA + OS) / 4 ─────────────────────
    # napoleonic: (70+85+80+75)/4 = 310/4 = 77.5 → ENTRENCHED
    reg.nlis_records["napoleonic_wars"] = NLISRecord(
        event_id="napoleonic_wars",
        media_repetition=70.0, policy_embedding=85.0,
        cultural_adoption=80.0, opposition_suppression=75.0,
        raw_nlis=77.5, nlis_level=NLISLevel.ENTRENCHED,
    )
    # 911: (95+88+82+78)/4 = 343/4 = 85.75 → PERMANENT
    reg.nlis_records["911_attacks"] = NLISRecord(
        event_id="911_attacks",
        media_repetition=95.0, policy_embedding=88.0,
        cultural_adoption=82.0, opposition_suppression=78.0,
        raw_nlis=85.75, nlis_level=NLISLevel.PERMANENT,
    )
    # franz_ferdinand: (65+70+60+72)/4 = 267/4 = 66.75 → ENTRENCHED
    reg.nlis_records["franz_ferdinand_assassination"] = NLISRecord(
        event_id="franz_ferdinand_assassination",
        media_repetition=65.0, policy_embedding=70.0,
        cultural_adoption=60.0, opposition_suppression=72.0,
        raw_nlis=66.75, nlis_level=NLISLevel.ENTRENCHED,
    )
    # american_revolution: (60+68+75+50)/4 = 253/4 = 63.25 → ENTRENCHED
    reg.nlis_records["american_revolution"] = NLISRecord(
        event_id="american_revolution",
        media_repetition=60.0, policy_embedding=68.0,
        cultural_adoption=75.0, opposition_suppression=50.0,
        raw_nlis=63.25, nlis_level=NLISLevel.ENTRENCHED,
    )
    # fall_of_constantinople: (45+52+65+60)/4 = 222/4 = 55.5 → ENTRENCHED
    reg.nlis_records["fall_of_constantinople"] = NLISRecord(
        event_id="fall_of_constantinople",
        media_repetition=45.0, policy_embedding=52.0,
        cultural_adoption=65.0, opposition_suppression=60.0,
        raw_nlis=55.5, nlis_level=NLISLevel.ENTRENCHED,
    )
    # medici: (55+72+70+65)/4 = 262/4 = 65.5 → ENTRENCHED
    reg.nlis_records["medici_vatican_banking_era"] = NLISRecord(
        event_id="medici_vatican_banking_era",
        media_repetition=55.0, policy_embedding=72.0,
        cultural_adoption=70.0, opposition_suppression=65.0,
        raw_nlis=65.5, nlis_level=NLISLevel.ENTRENCHED,
    )
    # lincoln: (50+75+68+62)/4 = 255/4 = 63.75 → ENTRENCHED
    reg.nlis_records["lincoln_assassination"] = NLISRecord(
        event_id="lincoln_assassination",
        media_repetition=50.0, policy_embedding=75.0,
        cultural_adoption=68.0, opposition_suppression=62.0,
        raw_nlis=63.75, nlis_level=NLISLevel.ENTRENCHED,
    )
    # titanic: (35+50+40+30)/4 = 155/4 = 38.75 → EMBEDDED
    reg.nlis_records["titanic_1912"] = NLISRecord(
        event_id="titanic_1912",
        media_repetition=35.0, policy_embedding=50.0,
        cultural_adoption=40.0, opposition_suppression=30.0,
        raw_nlis=38.75, nlis_level=NLISLevel.EMBEDDED,
    )
    # jfk: (85+78+72+80)/4 = 315/4 = 78.75 → ENTRENCHED
    reg.nlis_records["jfk_assassination"] = NLISRecord(
        event_id="jfk_assassination",
        media_repetition=85.0, policy_embedding=78.0,
        cultural_adoption=72.0, opposition_suppression=80.0,
        raw_nlis=78.75, nlis_level=NLISLevel.ENTRENCHED,
    )

    # ── MPS Records — formula: (PCI + ICS + NLIS + OWD_weighted) / 4 ────────
    # napoleonic: (87.4 + 83.25 + 77.5 + 85.0) / 4 = 333.15 / 4 = 83.29 → SYSTEMIC_TRANSFORM
    reg.mps_records["napoleonic_wars"] = MPSRecord(
        event_id="napoleonic_wars",
        pci_input=87.4, ics_input=83.25, nlis_input=77.5, owd_input=85.0,
        raw_mps=83.29, mps_level=MPSLevel.SYSTEMIC_TRANSFORM,
    )
    # 911: (81.6 + 85.5 + 85.75 + 72.0) / 4 = 324.85 / 4 = 81.21 → SYSTEMIC_TRANSFORM
    reg.mps_records["911_attacks"] = MPSRecord(
        event_id="911_attacks",
        pci_input=81.6, ics_input=85.5, nlis_input=85.75, owd_input=72.0,
        raw_mps=81.21, mps_level=MPSLevel.SYSTEMIC_TRANSFORM,
    )
    # franz_ferdinand: (63.4 + 71.75 + 66.75 + 75.0) / 4 = 276.9 / 4 = 69.23 → STRONG_CONSOLIDATION
    reg.mps_records["franz_ferdinand_assassination"] = MPSRecord(
        event_id="franz_ferdinand_assassination",
        pci_input=63.4, ics_input=71.75, nlis_input=66.75, owd_input=75.0,
        raw_mps=69.23, mps_level=MPSLevel.STRONG_CONSOLIDATION,
    )
    # american_revolution: (68.8 + 70.5 + 63.25 + 70.0) / 4 = 272.55 / 4 = 68.14 → STRONG_CONSOLIDATION
    reg.mps_records["american_revolution"] = MPSRecord(
        event_id="american_revolution",
        pci_input=68.8, ics_input=70.5, nlis_input=63.25, owd_input=70.0,
        raw_mps=68.14, mps_level=MPSLevel.STRONG_CONSOLIDATION,
    )
    # fall_of_constantinople: (66.6 + 61.25 + 55.5 + 80.0) / 4 = 263.35 / 4 = 65.84 → STRONG_CONSOLIDATION
    reg.mps_records["fall_of_constantinople"] = MPSRecord(
        event_id="fall_of_constantinople",
        pci_input=66.6, ics_input=61.25, nlis_input=55.5, owd_input=80.0,
        raw_mps=65.84, mps_level=MPSLevel.STRONG_CONSOLIDATION,
    )
    # medici: (73.8 + 77.5 + 65.5 + 82.0) / 4 = 298.8 / 4 = 74.7 → STRONG_CONSOLIDATION
    reg.mps_records["medici_vatican_banking_era"] = MPSRecord(
        event_id="medici_vatican_banking_era",
        pci_input=73.8, ics_input=77.5, nlis_input=65.5, owd_input=82.0,
        raw_mps=74.7, mps_level=MPSLevel.STRONG_CONSOLIDATION,
    )
    # lincoln: (66.6 + 78.75 + 63.75 + 80.0) / 4 = 289.1 / 4 = 72.28 → STRONG_CONSOLIDATION
    reg.mps_records["lincoln_assassination"] = MPSRecord(
        event_id="lincoln_assassination",
        pci_input=66.6, ics_input=78.75, nlis_input=63.75, owd_input=80.0,
        raw_mps=72.28, mps_level=MPSLevel.STRONG_CONSOLIDATION,
    )
    # titanic: (40.0 + 56.75 + 38.75 + 30.0) / 4 = 165.5 / 4 = 41.38 → MODERATE_SHIFT
    reg.mps_records["titanic_1912"] = MPSRecord(
        event_id="titanic_1912",
        pci_input=40.0, ics_input=56.75, nlis_input=38.75, owd_input=30.0,
        raw_mps=41.38, mps_level=MPSLevel.MODERATE_SHIFT,
    )
    # jfk: (70.6 + 77.5 + 78.75 + 75.0) / 4 = 301.85 / 4 = 75.46 → STRONG_CONSOLIDATION
    reg.mps_records["jfk_assassination"] = MPSRecord(
        event_id="jfk_assassination",
        pci_input=70.6, ics_input=77.5, nlis_input=78.75, owd_input=75.0,
        raw_mps=75.46, mps_level=MPSLevel.STRONG_CONSOLIDATION,
    )

    # ── Power Shift Records — long-term consolidated power entities ───────────
    reg.power_shift_records["napoleonic_wars"] = PowerShiftRecord(
        event_id="napoleonic_wars",
        entity_id="rothschild_network",
        entity_name="Rothschild Banking Network",
        archetype=MetaPowerArchetype.FINANCIALIZATION_EXPANSION,
        stage_reached=ShockStage.NORMALIZATION,
        year_of_analysis=1850,
        domains_controlled=["sovereign_debt", "bond_markets", "central_banking"],
        corroboration_sources=[
            "Niall Ferguson — The House of Rothschild (1998)",
            "George Robb — British Culture and the First World War",
            "Richard Roberts — Saving the City (2013)",
        ],
        consolidation_note="Rothschild leveraged Waterloo bond arbitrage into dominant creditor status for 5 European sovereign states.",
    )
    reg.power_shift_records["911_attacks"] = PowerShiftRecord(
        event_id="911_attacks",
        entity_id="security_industrial_complex",
        entity_name="US Security-Industrial Complex",
        archetype=MetaPowerArchetype.SECURITY_STATE_EXPANSION,
        stage_reached=ShockStage.INSTITUTIONALIZATION,
        year_of_analysis=2010,
        domains_controlled=["defense_procurement", "surveillance", "intelligence_contracting"],
        corroboration_sources=[
            "Eisenhower Library — Military-Industrial Complex speech context",
            "SIPRI Military Expenditure Database 2001–2010",
            "Church Committee successor reports (Senate Intelligence 2002)",
            "Tim Shorrock — Spies for Hire (2008)",
            "Dana Priest & William Arkin — Top Secret America (2010)",
        ],
        consolidation_note="DHS creation, PATRIOT Act, and DoD budget doubling created permanent $700B+ security apparatus.",
    )
    reg.power_shift_records["franz_ferdinand_assassination"] = PowerShiftRecord(
        event_id="franz_ferdinand_assassination",
        entity_id="arms_munitions_sector",
        entity_name="Arms & Munitions-Finance Nexus",
        archetype=MetaPowerArchetype.SECURITY_STATE_EXPANSION,
        stage_reached=ShockStage.INSTITUTIONALIZATION,
        year_of_analysis=1925,
        domains_controlled=["arms_manufacturing", "war_finance", "central_banking"],
        corroboration_sources=[
            "John Maynard Keynes — The Economic Consequences of the Peace (1919)",
            "Martin Gilbert — The First World War (1994)",
        ],
        consolidation_note="WW1 munitions consortia and war bond networks became permanent transatlantic defence-finance nexus.",
    )
    reg.power_shift_records["american_revolution"] = PowerShiftRecord(
        event_id="american_revolution",
        entity_id="us_federal_banking",
        entity_name="US Federal Banking Architecture",
        archetype=MetaPowerArchetype.FINANCIALIZATION_EXPANSION,
        stage_reached=ShockStage.INSTITUTIONALIZATION,
        year_of_analysis=1800,
        domains_controlled=["federal_debt", "central_banking", "customs_revenue"],
        corroboration_sources=[
            "Ron Chernow — Alexander Hamilton (2004)",
            "Murray Rothbard — A History of Money and Banking in the United States (2002)",
        ],
        consolidation_note="Hamilton's Funding Act (1790) and Bank of the United States locked European creditors into permanent US federal debt.",
    )
    reg.power_shift_records["fall_of_constantinople"] = PowerShiftRecord(
        event_id="fall_of_constantinople",
        entity_id="venetian_genoese_traders",
        entity_name="Venetian-Genoese Commercial Cartel",
        archetype=MetaPowerArchetype.CORPORATE_CONSOLIDATION_WAVE,
        stage_reached=ShockStage.NORMALIZATION,
        year_of_analysis=1500,
        domains_controlled=["trade_routes", "luxury_goods", "maritime_insurance"],
        corroboration_sources=[
            "Frederic Lane — Venice: A Maritime Republic (1973)",
            "Niall Ferguson — Civilization: The West and the Rest (2011)",
        ],
        consolidation_note="Byzantine collapse enabled Venetian absorption of Aegean trade networks and Atlantic pivot consolidation.",
    )
    reg.power_shift_records["medici_vatican_banking_era"] = PowerShiftRecord(
        event_id="medici_vatican_banking_era",
        entity_id="medici_papal_alliance",
        entity_name="Medici-Papal Financial Alliance",
        archetype=MetaPowerArchetype.FINANCIALIZATION_EXPANSION,
        stage_reached=ShockStage.NORMALIZATION,
        year_of_analysis=1510,
        domains_controlled=["papal_finance", "letters_of_credit", "luxury_trade"],
        corroboration_sources=[
            "Raymond de Roover — The Rise and Decline of the Medici Bank (1963)",
            "Christopher Hibbert — The Rise and Fall of the House of Medici (1974)",
            "Vatican Secret Archives — Apostolic Camera ledgers",
        ],
        consolidation_note="Medici created double-entry ledger infrastructure for Papal collections; template for modern correspondent banking.",
    )
    reg.power_shift_records["lincoln_assassination"] = PowerShiftRecord(
        event_id="lincoln_assassination",
        entity_id="national_banking_cartel",
        entity_name="National Banking Cartel & Federal Reserve Architects",
        archetype=MetaPowerArchetype.REGULATORY_CAPTURE_LOOP,
        stage_reached=ShockStage.NORMALIZATION,
        year_of_analysis=1913,
        domains_controlled=["monetary_policy", "national_banking", "federal_reserve"],
        corroboration_sources=[
            "G. Edward Griffin — The Creature from Jekyll Island (1994)",
            "Milton Friedman & Anna Schwartz — A Monetary History of the United States (1963)",
        ],
        consolidation_note="Greenback suppression via National Banking Acts (1863–64) enabled Federal Reserve creation (1913) as private cartel.",
    )
    reg.power_shift_records["titanic_1912"] = PowerShiftRecord(
        event_id="titanic_1912",
        entity_id="lloyds_maritime_insurance",
        entity_name="Lloyd's & Maritime Insurance Cartel",
        archetype=MetaPowerArchetype.REGULATORY_CAPTURE_LOOP,
        stage_reached=ShockStage.POLICY_REGULATORY_LOCK,
        year_of_analysis=1915,
        domains_controlled=["maritime_insurance", "shipping_regulation"],
        corroboration_sources=[
            "Daniel Allen Butler — Unsinkable: The Full Story of the RMS Titanic (1998)",
            "Charles Haas & John Eaton — Titanic: Triumph and Tragedy (1986)",
        ],
        consolidation_note="SOLAS regulations post-Titanic were shaped by cartel insurers; competitors absorbed into Lloyd's syndicates.",
    )
    reg.power_shift_records["jfk_assassination"] = PowerShiftRecord(
        event_id="jfk_assassination",
        entity_id="national_security_apparatus",
        entity_name="US National Security Apparatus",
        archetype=MetaPowerArchetype.SECURITY_STATE_EXPANSION,
        stage_reached=ShockStage.NORMALIZATION,
        year_of_analysis=1975,
        domains_controlled=["intelligence_agencies", "cold_war_policy", "narrative_control"],
        corroboration_sources=[
            "NSAM 273 Archive — Johnson National Security Action Memorandum",
            "HSCA Final Report (1979) — House Select Committee on Assassinations",
            "Church Committee Report (1975) — Senate Intelligence",
            "SIPRI — US Defence Expenditure 1963–1975",
        ],
        consolidation_note="NSC, CIA, and DoD expanded permanently post-Dallas; Cold War security doctrine normalized without legislative constraint.",
    )

    return reg
