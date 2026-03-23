"""pcpps/data_loader.py — Pre-seeds PCPPSRegistry with 9 historical pre-event scenarios.

9 observation windows: pre_napoleonic_wars, pre_911_attacks, pre_franz_ferdinand_assassination,
pre_american_revolution, pre_fall_of_constantinople, pre_medici_vatican_banking_era,
pre_lincoln_assassination, pre_titanic_1912, pre_jfk_assassination

All scores pre-computed. Engine re-derives from components for validation.
"""
from __future__ import annotations

from .models import (
    PCPPSRegistry,
    PreEventRecord,
    PESSRecord, PESSLevel,
    SCIRecord, SCILevel,
    PPDSRecord, PPDSLevel,
    EPFRecord, EPFLevel,
    BFIRecord, BFILevel,
    SSIRecord, SSILevel,
    SignalType,
)


def populate_pcpps_registry(registry: PCPPSRegistry) -> None:
    """Seed all 7 tables with 9 pre-event scenarios."""
    _seed_events(registry)
    _seed_pess(registry)
    _seed_sci(registry)
    _seed_ppds(registry)
    _seed_epf(registry)
    _seed_bfi(registry)
    _seed_ssi(registry)


# ── Events ────────────────────────────────────────────────────────────────────

def _seed_events(r: PCPPSRegistry) -> None:
    rows = [
        PreEventRecord(
            event_id="pre_napoleonic_wars",
            name="Pre-Napoleonic Wars Signal Window",
            source_event_id="napoleonic_wars",
            observation_start_year=1800,
            observation_end_year=1815,
            region="Western Europe",
            dominant_signal_types=[
                SignalType.UNUSUAL_CAPITAL_MOVEMENTS,
                SignalType.MILITARY_STRATEGIC_MOVEMENT,
            ],
            predicted_entity="rothschild_network",
            notes="Unprecedented Rothschild capital velocity preceding Waterloo bond play.",
        ),
        PreEventRecord(
            event_id="pre_911_attacks",
            name="Pre-9/11 Signal Window",
            source_event_id="911_attacks",
            observation_start_year=1998,
            observation_end_year=2001,
            region="USA / Middle East",
            dominant_signal_types=[
                SignalType.NARRATIVE_SEEDING,
                SignalType.UNUSUAL_CAPITAL_MOVEMENTS,
            ],
            predicted_entity="defense_intelligence_sector",
            notes="Coordinated narrative pre-seeding; unusual put-option volume on airline stocks.",
        ),
        PreEventRecord(
            event_id="pre_franz_ferdinand_assassination",
            name="Pre-Franz Ferdinand Signal Window",
            source_event_id="franz_ferdinand_assassination",
            observation_start_year=1910,
            observation_end_year=1914,
            region="Central/Eastern Europe",
            dominant_signal_types=[
                SignalType.MILITARY_STRATEGIC_MOVEMENT,
                SignalType.POLICY_SHIFTS,
            ],
            predicted_entity="arms_munitions_consortia",
            notes="Massive military buildup across Austro-Hungarian, German, and Russian ententes.",
        ),
        PreEventRecord(
            event_id="pre_american_revolution",
            name="Pre-American Revolution Signal Window",
            source_event_id="american_revolution",
            observation_start_year=1770,
            observation_end_year=1783,
            region="North America / Atlantic",
            dominant_signal_types=[
                SignalType.NARRATIVE_SEEDING,
                SignalType.REGULATORY_CHANGES,
            ],
            predicted_entity="franco_american_creditors",
            notes="Pamphlet campaign, colonial courts, tax policy—classic POLICY_PREPARATION_PHASE.",
        ),
        PreEventRecord(
            event_id="pre_fall_of_constantinople",
            name="Pre-Fall of Constantinople Signal Window",
            source_event_id="fall_of_constantinople",
            observation_start_year=1440,
            observation_end_year=1453,
            region="Eastern Mediterranean",
            dominant_signal_types=[
                SignalType.MILITARY_STRATEGIC_MOVEMENT,
                SignalType.UNUSUAL_CAPITAL_MOVEMENTS,
            ],
            predicted_entity="venetian_genoese_merchants",
            notes="Ottoman military escalation; Venetian/Genoese trade-route repositioning.",
        ),
        PreEventRecord(
            event_id="pre_medici_vatican_banking_era",
            name="Pre-Medici Vatican Banking Signal Window",
            source_event_id="medici_vatican_banking_era",
            observation_start_year=1430,
            observation_end_year=1450,
            region="Italian Peninsula",
            dominant_signal_types=[
                SignalType.UNUSUAL_CAPITAL_MOVEMENTS,
                SignalType.POLICY_SHIFTS,
            ],
            predicted_entity="medici_papal_network",
            notes="Systematic letter-of-credit expansion and papal account consolidation.",
        ),
        PreEventRecord(
            event_id="pre_lincoln_assassination",
            name="Pre-Lincoln Assassination Signal Window",
            source_event_id="lincoln_assassination",
            observation_start_year=1861,
            observation_end_year=1865,
            region="USA",
            dominant_signal_types=[
                SignalType.POLICY_SHIFTS,
                SignalType.MILITARY_STRATEGIC_MOVEMENT,
            ],
            predicted_entity="national_banking_interests",
            notes="National Banking Act passage; wartime bond issuance preceding political violence.",
        ),
        PreEventRecord(
            event_id="pre_titanic_1912",
            name="Pre-Titanic Divergence Signal Window",
            source_event_id="titanic_1912",
            observation_start_year=1905,
            observation_end_year=1912,
            region="North Atlantic / Britain",
            dominant_signal_types=[
                SignalType.SUPPLY_CHAIN_DISRUPTIONS,
            ],
            predicted_entity="lloyds_insurance_syndicate",
            notes="Low convergence, moderate insurance repositioning—MARKET_SIGNAL_DIVERGENCE baseline.",
        ),
        PreEventRecord(
            event_id="pre_jfk_assassination",
            name="Pre-JFK Assassination Signal Window",
            source_event_id="jfk_assassination",
            observation_start_year=1960,
            observation_end_year=1963,
            region="USA",
            dominant_signal_types=[
                SignalType.POLICY_SHIFTS,
                SignalType.MILITARY_STRATEGIC_MOVEMENT,
            ],
            predicted_entity="national_security_agencies",
            notes="NSC repositioning, Cuba/Vietnam policy divergence, Cold War narrative escalation.",
        ),
    ]
    for row in rows:
        r.events[row.event_id] = row


# ── PESS — Pre-Event Signal Score ─────────────────────────────────────────────
# Formula: (policy_shifts + unusual_capital + narrative_seeding +
#            supply_chain + military_movement + regulatory_changes) / 6

def _seed_pess(r: PCPPSRegistry) -> None:
    rows = [
        # (80+85+72+65+90+70)/6 = 462/6 = 77.0 → STRONG
        PESSRecord("pre_napoleonic_wars",
                   policy_shifts=80, unusual_capital_movements=85, narrative_seeding=72,
                   supply_chain_disruptions=65, military_movement=90, regulatory_changes=70,
                   raw_pess=77.0, pess_level=PESSLevel.STRONG),
        # (75+82+80+45+70+60)/6 = 412/6 = 68.67 → STRONG
        PESSRecord("pre_911_attacks",
                   policy_shifts=75, unusual_capital_movements=82, narrative_seeding=80,
                   supply_chain_disruptions=45, military_movement=70, regulatory_changes=60,
                   raw_pess=68.67, pess_level=PESSLevel.STRONG),
        # (82+78+75+60+92+65)/6 = 452/6 = 75.33 → STRONG
        PESSRecord("pre_franz_ferdinand_assassination",
                   policy_shifts=82, unusual_capital_movements=78, narrative_seeding=75,
                   supply_chain_disruptions=60, military_movement=92, regulatory_changes=65,
                   raw_pess=75.33, pess_level=PESSLevel.STRONG),
        # (78+72+82+70+75+88)/6 = 465/6 = 77.5 → STRONG
        PESSRecord("pre_american_revolution",
                   policy_shifts=78, unusual_capital_movements=72, narrative_seeding=82,
                   supply_chain_disruptions=70, military_movement=75, regulatory_changes=88,
                   raw_pess=77.5, pess_level=PESSLevel.STRONG),
        # (68+82+65+75+88+58)/6 = 436/6 = 72.67 → STRONG
        PESSRecord("pre_fall_of_constantinople",
                   policy_shifts=68, unusual_capital_movements=82, narrative_seeding=65,
                   supply_chain_disruptions=75, military_movement=88, regulatory_changes=58,
                   raw_pess=72.67, pess_level=PESSLevel.STRONG),
        # (65+85+60+55+45+70)/6 = 380/6 = 63.33 → STRONG
        PESSRecord("pre_medici_vatican_banking_era",
                   policy_shifts=65, unusual_capital_movements=85, narrative_seeding=60,
                   supply_chain_disruptions=55, military_movement=45, regulatory_changes=70,
                   raw_pess=63.33, pess_level=PESSLevel.STRONG),
        # (82+78+72+68+82+80)/6 = 462/6 = 77.0 → STRONG
        PESSRecord("pre_lincoln_assassination",
                   policy_shifts=82, unusual_capital_movements=78, narrative_seeding=72,
                   supply_chain_disruptions=68, military_movement=82, regulatory_changes=80,
                   raw_pess=77.0, pess_level=PESSLevel.STRONG),
        # (55+50+45+65+35+60)/6 = 310/6 = 51.67 → STRONG
        PESSRecord("pre_titanic_1912",
                   policy_shifts=55, unusual_capital_movements=50, narrative_seeding=45,
                   supply_chain_disruptions=65, military_movement=35, regulatory_changes=60,
                   raw_pess=51.67, pess_level=PESSLevel.STRONG),
        # (82+72+78+55+80+72)/6 = 439/6 = 73.17 → STRONG
        PESSRecord("pre_jfk_assassination",
                   policy_shifts=82, unusual_capital_movements=72, narrative_seeding=78,
                   supply_chain_disruptions=55, military_movement=80, regulatory_changes=72,
                   raw_pess=73.17, pess_level=PESSLevel.STRONG),
    ]
    for row in rows:
        r.pess_records[row.event_id] = row


# ── SCI — Signal Convergence Index ───────────────────────────────────────────
# Formula: (policy_signals + financial_signals + narrative_signals + strategic_signals) / 4

def _seed_sci(r: PCPPSRegistry) -> None:
    rows = [
        # (78+88+72+90)/4 = 328/4 = 82.0 → PRE_EVENT_ALIGNMENT
        SCIRecord("pre_napoleonic_wars",
                  policy_signals=78, financial_signals=88, narrative_signals=72, strategic_signals=90,
                  raw_sci=82.0, sci_level=SCILevel.PRE_EVENT_ALIGNMENT),
        # (78+80+82+78)/4 = 318/4 = 79.5 → STRONG_CONVERGENCE
        SCIRecord("pre_911_attacks",
                  policy_signals=78, financial_signals=80, narrative_signals=82, strategic_signals=78,
                  raw_sci=79.5, sci_level=SCILevel.STRONG_CONVERGENCE),
        # (80+75+72+92)/4 = 319/4 = 79.75 → STRONG_CONVERGENCE
        SCIRecord("pre_franz_ferdinand_assassination",
                  policy_signals=80, financial_signals=75, narrative_signals=72, strategic_signals=92,
                  raw_sci=79.75, sci_level=SCILevel.STRONG_CONVERGENCE),
        # (80+72+85+75)/4 = 312/4 = 78.0 → STRONG_CONVERGENCE
        SCIRecord("pre_american_revolution",
                  policy_signals=80, financial_signals=72, narrative_signals=85, strategic_signals=75,
                  raw_sci=78.0, sci_level=SCILevel.STRONG_CONVERGENCE),
        # (65+82+62+88)/4 = 297/4 = 74.25 → STRONG_CONVERGENCE
        SCIRecord("pre_fall_of_constantinople",
                  policy_signals=65, financial_signals=82, narrative_signals=62, strategic_signals=88,
                  raw_sci=74.25, sci_level=SCILevel.STRONG_CONVERGENCE),
        # (68+85+62+55)/4 = 270/4 = 67.5 → STRONG_CONVERGENCE
        SCIRecord("pre_medici_vatican_banking_era",
                  policy_signals=68, financial_signals=85, narrative_signals=62, strategic_signals=55,
                  raw_sci=67.5, sci_level=SCILevel.STRONG_CONVERGENCE),
        # (82+78+72+82)/4 = 314/4 = 78.5 → STRONG_CONVERGENCE
        SCIRecord("pre_lincoln_assassination",
                  policy_signals=82, financial_signals=78, narrative_signals=72, strategic_signals=82,
                  raw_sci=78.5, sci_level=SCILevel.STRONG_CONVERGENCE),
        # (52+58+45+40)/4 = 195/4 = 48.75 → WEAK_CONVERGENCE
        SCIRecord("pre_titanic_1912",
                  policy_signals=52, financial_signals=58, narrative_signals=45, strategic_signals=40,
                  raw_sci=48.75, sci_level=SCILevel.WEAK_CONVERGENCE),
        # (82+72+80+82)/4 = 316/4 = 79.0 → STRONG_CONVERGENCE
        SCIRecord("pre_jfk_assassination",
                  policy_signals=82, financial_signals=72, narrative_signals=80, strategic_signals=82,
                  raw_sci=79.0, sci_level=SCILevel.STRONG_CONVERGENCE),
    ]
    for row in rows:
        r.sci_records[row.event_id] = row


# ── PPDS — Pre-Positioning Detection Score ────────────────────────────────────
# Formula: (unusual_trades + capital_reallocation + strategic_announcements + network_movements) / 4

def _seed_ppds(r: PCPPSRegistry) -> None:
    rows = [
        # (85+82+70+75)/4 = 312/4 = 78.0 → HIGH
        PPDSRecord("pre_napoleonic_wars",
                   unusual_trades=85, capital_reallocation=82,
                   strategic_announcements=70, network_movements=75,
                   raw_ppds=78.0, ppds_level=PPDSLevel.HIGH),
        # (80+78+75+72)/4 = 305/4 = 76.25 → HIGH
        PPDSRecord("pre_911_attacks",
                   unusual_trades=80, capital_reallocation=78,
                   strategic_announcements=75, network_movements=72,
                   raw_ppds=76.25, ppds_level=PPDSLevel.HIGH),
        # (72+75+80+78)/4 = 305/4 = 76.25 → HIGH
        PPDSRecord("pre_franz_ferdinand_assassination",
                   unusual_trades=72, capital_reallocation=75,
                   strategic_announcements=80, network_movements=78,
                   raw_ppds=76.25, ppds_level=PPDSLevel.HIGH),
        # (68+72+78+82)/4 = 300/4 = 75.0 → HIGH
        PPDSRecord("pre_american_revolution",
                   unusual_trades=68, capital_reallocation=72,
                   strategic_announcements=78, network_movements=82,
                   raw_ppds=75.0, ppds_level=PPDSLevel.HIGH),
        # (78+80+72+68)/4 = 298/4 = 74.5 → HIGH
        PPDSRecord("pre_fall_of_constantinople",
                   unusual_trades=78, capital_reallocation=80,
                   strategic_announcements=72, network_movements=68,
                   raw_ppds=74.5, ppds_level=PPDSLevel.HIGH),
        # (82+84+68+75)/4 = 309/4 = 77.25 → HIGH
        PPDSRecord("pre_medici_vatican_banking_era",
                   unusual_trades=82, capital_reallocation=84,
                   strategic_announcements=68, network_movements=75,
                   raw_ppds=77.25, ppds_level=PPDSLevel.HIGH),
        # (78+75+80+82)/4 = 315/4 = 78.75 → HIGH
        PPDSRecord("pre_lincoln_assassination",
                   unusual_trades=78, capital_reallocation=75,
                   strategic_announcements=80, network_movements=82,
                   raw_ppds=78.75, ppds_level=PPDSLevel.HIGH),
        # (50+52+58+45)/4 = 205/4 = 51.25 → HIGH
        PPDSRecord("pre_titanic_1912",
                   unusual_trades=50, capital_reallocation=52,
                   strategic_announcements=58, network_movements=45,
                   raw_ppds=51.25, ppds_level=PPDSLevel.HIGH),
        # (70+72+80+82)/4 = 304/4 = 76.0 → HIGH
        PPDSRecord("pre_jfk_assassination",
                   unusual_trades=70, capital_reallocation=72,
                   strategic_announcements=80, network_movements=82,
                   raw_ppds=76.0, ppds_level=PPDSLevel.HIGH),
    ]
    for row in rows:
        r.ppds_records[row.event_id] = row


# ── EPF — Event Probability Forecast ─────────────────────────────────────────
# Formula: (sci_input + ppds_input + early_narrative_shift + historical_pattern_match) / 4

def _seed_epf(r: PCPPSRegistry) -> None:
    rows = [
        # (82.0+78.0+70+88)/4 = 318/4 = 79.5 → ELEVATED
        EPFRecord("pre_napoleonic_wars",
                  sci_input=82.0, ppds_input=78.0, early_narrative_shift=70, historical_pattern_match=88,
                  raw_epf=79.5, epf_level=EPFLevel.ELEVATED),
        # (79.5+76.25+82+85)/4 = 322.75/4 = 80.69 → HIGH
        EPFRecord("pre_911_attacks",
                  sci_input=79.5, ppds_input=76.25, early_narrative_shift=82, historical_pattern_match=85,
                  raw_epf=80.69, epf_level=EPFLevel.HIGH),
        # (79.75+76.25+70+82)/4 = 308/4 = 77.0 → ELEVATED
        EPFRecord("pre_franz_ferdinand_assassination",
                  sci_input=79.75, ppds_input=76.25, early_narrative_shift=70, historical_pattern_match=82,
                  raw_epf=77.0, epf_level=EPFLevel.ELEVATED),
        # (78.0+75.0+82+78)/4 = 313/4 = 78.25 → ELEVATED
        EPFRecord("pre_american_revolution",
                  sci_input=78.0, ppds_input=75.0, early_narrative_shift=82, historical_pattern_match=78,
                  raw_epf=78.25, epf_level=EPFLevel.ELEVATED),
        # (74.25+74.5+62+80)/4 = 290.75/4 = 72.69 → ELEVATED
        EPFRecord("pre_fall_of_constantinople",
                  sci_input=74.25, ppds_input=74.5, early_narrative_shift=62, historical_pattern_match=80,
                  raw_epf=72.69, epf_level=EPFLevel.ELEVATED),
        # (67.5+77.25+60+72)/4 = 276.75/4 = 69.19 → ELEVATED
        EPFRecord("pre_medici_vatican_banking_era",
                  sci_input=67.5, ppds_input=77.25, early_narrative_shift=60, historical_pattern_match=72,
                  raw_epf=69.19, epf_level=EPFLevel.ELEVATED),
        # (78.5+78.75+72+78)/4 = 307.25/4 = 76.81 → ELEVATED
        EPFRecord("pre_lincoln_assassination",
                  sci_input=78.5, ppds_input=78.75, early_narrative_shift=72, historical_pattern_match=78,
                  raw_epf=76.81, epf_level=EPFLevel.ELEVATED),
        # (48.75+51.25+42+54)/4 = 196/4 = 49.0 → WATCH
        EPFRecord("pre_titanic_1912",
                  sci_input=48.75, ppds_input=51.25, early_narrative_shift=42, historical_pattern_match=54,
                  raw_epf=49.0, epf_level=EPFLevel.WATCH),
        # (79.0+76.0+82+80)/4 = 317/4 = 79.25 → ELEVATED
        EPFRecord("pre_jfk_assassination",
                  sci_input=79.0, ppds_input=76.0, early_narrative_shift=82, historical_pattern_match=80,
                  raw_epf=79.25, epf_level=EPFLevel.ELEVATED),
    ]
    for row in rows:
        r.epf_records[row.event_id] = row


# ── BFI — Beneficiary Forecast Index ─────────────────────────────────────────
# Formula: (ppds_input + historical_bgi + network_centrality + capital_exposure) / 4

def _seed_bfi(r: PCPPSRegistry) -> None:
    rows = [
        # (78.0+77.6+85+88)/4 = 328.6/4 = 82.15 → HIGH
        BFIRecord("pre_napoleonic_wars",
                  ppds_input=78.0, historical_bgi=77.6, network_centrality=85, capital_exposure=88,
                  raw_bfi=82.15, bfi_level=BFILevel.HIGH,
                  predicted_entity="rothschild_network"),
        # (76.25+74.0+82+80)/4 = 312.25/4 = 78.06 → ELEVATED
        BFIRecord("pre_911_attacks",
                  ppds_input=76.25, historical_bgi=74.0, network_centrality=82, capital_exposure=80,
                  raw_bfi=78.06, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="defense_intelligence_sector"),
        # (76.25+69.0+72+78)/4 = 295.25/4 = 73.81 → ELEVATED
        BFIRecord("pre_franz_ferdinand_assassination",
                  ppds_input=76.25, historical_bgi=69.0, network_centrality=72, capital_exposure=78,
                  raw_bfi=73.81, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="arms_munitions_consortia"),
        # (75.0+59.4+72+75)/4 = 281.4/4 = 70.35 → ELEVATED
        BFIRecord("pre_american_revolution",
                  ppds_input=75.0, historical_bgi=59.4, network_centrality=72, capital_exposure=75,
                  raw_bfi=70.35, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="franco_american_creditors"),
        # (74.5+65.8+78+82)/4 = 300.3/4 = 75.08 → ELEVATED
        BFIRecord("pre_fall_of_constantinople",
                  ppds_input=74.5, historical_bgi=65.8, network_centrality=78, capital_exposure=82,
                  raw_bfi=75.08, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="venetian_genoese_merchants"),
        # (77.25+74.4+70+80)/4 = 301.65/4 = 75.41 → ELEVATED
        BFIRecord("pre_medici_vatican_banking_era",
                  ppds_input=77.25, historical_bgi=74.4, network_centrality=70, capital_exposure=80,
                  raw_bfi=75.41, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="medici_papal_network"),
        # (78.75+62.4+75+80)/4 = 296.15/4 = 74.04 → ELEVATED
        BFIRecord("pre_lincoln_assassination",
                  ppds_input=78.75, historical_bgi=62.4, network_centrality=75, capital_exposure=80,
                  raw_bfi=74.04, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="national_banking_interests"),
        # (51.25+57.6+58+62)/4 = 228.85/4 = 57.21 → ELEVATED
        BFIRecord("pre_titanic_1912",
                  ppds_input=51.25, historical_bgi=57.6, network_centrality=58, capital_exposure=62,
                  raw_bfi=57.21, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="lloyds_insurance_syndicate"),
        # (76.0+63.0+72+75)/4 = 286/4 = 71.5 → ELEVATED
        BFIRecord("pre_jfk_assassination",
                  ppds_input=76.0, historical_bgi=63.0, network_centrality=72, capital_exposure=75,
                  raw_bfi=71.5, bfi_level=BFILevel.ELEVATED,
                  predicted_entity="national_security_agencies"),
    ]
    for row in rows:
        r.bfi_records[row.event_id] = row


# ── SSI — System Stress Index ─────────────────────────────────────────────────
# Formula: (economic_stress + political_tension + social_instability + resource_pressure) / 4

def _seed_ssi(r: PCPPSRegistry) -> None:
    rows = [
        # (75+88+72+82)/4 = 317/4 = 79.25 → ELEVATED
        SSIRecord("pre_napoleonic_wars",
                  economic_stress=75, political_tension=88, social_instability=72, resource_pressure=82,
                  raw_ssi=79.25, ssi_level=SSILevel.ELEVATED),
        # (70+80+65+72)/4 = 287/4 = 71.75 → ELEVATED
        SSIRecord("pre_911_attacks",
                  economic_stress=70, political_tension=80, social_instability=65, resource_pressure=72,
                  raw_ssi=71.75, ssi_level=SSILevel.ELEVATED),
        # (78+90+78+75)/4 = 321/4 = 80.25 → CRITICAL
        SSIRecord("pre_franz_ferdinand_assassination",
                  economic_stress=78, political_tension=90, social_instability=78, resource_pressure=75,
                  raw_ssi=80.25, ssi_level=SSILevel.CRITICAL),
        # (78+85+80+72)/4 = 315/4 = 78.75 → ELEVATED
        SSIRecord("pre_american_revolution",
                  economic_stress=78, political_tension=85, social_instability=80, resource_pressure=72,
                  raw_ssi=78.75, ssi_level=SSILevel.ELEVATED),
        # (80+78+70+72)/4 = 300/4 = 75.0 → ELEVATED
        SSIRecord("pre_fall_of_constantinople",
                  economic_stress=80, political_tension=78, social_instability=70, resource_pressure=72,
                  raw_ssi=75.0, ssi_level=SSILevel.ELEVATED),
        # (65+68+60+55)/4 = 248/4 = 62.0 → ELEVATED
        SSIRecord("pre_medici_vatican_banking_era",
                  economic_stress=65, political_tension=68, social_instability=60, resource_pressure=55,
                  raw_ssi=62.0, ssi_level=SSILevel.ELEVATED),
        # (78+88+82+72)/4 = 320/4 = 80.0 → ELEVATED (=80, ≤80 boundary)
        SSIRecord("pre_lincoln_assassination",
                  economic_stress=78, political_tension=88, social_instability=82, resource_pressure=72,
                  raw_ssi=80.0, ssi_level=SSILevel.ELEVATED),
        # (60+45+40+55)/4 = 200/4 = 50.0 → MODERATE (=50, ≤50 boundary)
        SSIRecord("pre_titanic_1912",
                  economic_stress=60, political_tension=45, social_instability=40, resource_pressure=55,
                  raw_ssi=50.0, ssi_level=SSILevel.MODERATE),
        # (72+88+75+68)/4 = 303/4 = 75.75 → ELEVATED
        SSIRecord("pre_jfk_assassination",
                  economic_stress=72, political_tension=88, social_instability=75, resource_pressure=68,
                  raw_ssi=75.75, ssi_level=SSILevel.ELEVATED),
    ]
    for row in rows:
        r.ssi_records[row.event_id] = row
