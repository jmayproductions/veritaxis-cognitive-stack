"""
MSC Data Loader — seeds MSCRegistry with 7 canonical soft-colonial cases
covering all domain axes (MSC-002 through MSC-007).

Cases:
  SC-001 : IMF conditional lending — Global South sovereign debt
  SC-002 : US prison labor system — incarceration economics
  SC-003 : Major music label contracts — creative sector control
  SC-004 : YouTube/Spotify creator economy — platform dependency
  SC-005 : Nigeria oil financial dependency — debt + supply chain
  SC-006 : Garment supply chain — fast-fashion labor arbitrage
  SC-007 : Western media ownership concentration — narrative control
"""
from .models import (
    ControlAxis, DebtMechanism, LaborConstraintType, ContractMechanism,
    PlatformMechanism, SupplyChainMechanism, NarrativeMechanism,
    SCISSeverity, Sector,
    MSCEntity, DebtSystem, LaborSystem, ContractSystem, PlatformSystem,
    SupplyChainSystem, NarrativeSystem, SCISScore, MSCRegistry,
)


def _severity(scis: float) -> SCISSeverity:
    if scis <= 20:
        return SCISSeverity.LOW
    elif scis <= 50:
        return SCISSeverity.MODERATE
    elif scis <= 80:
        return SCISSeverity.HIGH
    return SCISSeverity.ENTRENCHED


def _scis(debt=0.0, labor=0.0, contract=0.0, platform=0.0,
          narrative=0.0, supply=0.0) -> float:
    return round((debt + labor + contract + platform + narrative + supply) / 6, 2)


def populate_msc_registry() -> MSCRegistry:
    reg = MSCRegistry()

    # ── Entities ─────────────────────────────────────────────────────────────

    reg.entities = {
        "imf": MSCEntity(
            "imf", "International Monetary Fund",
            Sector.FINANCE,
            [ControlAxis.ECONOMIC, ControlAxis.INSTITUTIONAL],
            region="global",
            notes="Primary vehicle for conditional sovereign lending",
        ),
        "global_south_debtors": MSCEntity(
            "global_south_debtors", "Global South Sovereign Debtors",
            Sector.FINANCE,
            [ControlAxis.ECONOMIC],
            region="global_south",
        ),
        "us_prison_system": MSCEntity(
            "us_prison_system", "US Carceral-Labor Complex",
            Sector.LABOR_MARKET,
            [ControlAxis.INSTITUTIONAL, ControlAxis.ECONOMIC],
            region="united_states",
        ),
        "major_music_labels": MSCEntity(
            "major_music_labels", "Big Three Music Labels (UMG/Sony/WMG)",
            Sector.CREATIVE,
            [ControlAxis.LEGAL, ControlAxis.ECONOMIC],
            region="global",
        ),
        "youtube_spotify": MSCEntity(
            "youtube_spotify", "YouTube / Spotify",
            Sector.TECHNOLOGY,
            [ControlAxis.TECHNOLOGICAL, ControlAxis.ECONOMIC],
            region="global",
        ),
        "nigeria_oil": MSCEntity(
            "nigeria_oil", "Nigeria Oil Economy",
            Sector.FINANCE,
            [ControlAxis.ECONOMIC, ControlAxis.INSTITUTIONAL],
            region="west_africa",
        ),
        "fast_fashion_buyers": MSCEntity(
            "fast_fashion_buyers", "Fast-Fashion Supply Chain Buyers",
            Sector.SUPPLY_CHAIN,
            [ControlAxis.ECONOMIC, ControlAxis.INSTITUTIONAL],
            region="global",
        ),
        "western_media_conglomerates": MSCEntity(
            "western_media_conglomerates", "Western Media Conglomerates",
            Sector.MEDIA,
            [ControlAxis.CULTURAL, ControlAxis.ECONOMIC],
            region="global",
        ),
    }

    # ── SC-001: IMF Conditional Lending ─────────────────────────────────────

    reg.debt_systems["imf_gs_lending"] = DebtSystem(
        system_id="imf_gs_lending",
        debtor_id="global_south_debtors",
        creditor_ids=["imf", "world_bank", "us_treasury"],
        mechanism=DebtMechanism.CONDITIONAL_LENDING,
        debt_service_ratio=32.0,       # avg % of export earnings to debt service
        refinance_frequency=2.4,       # rollovers per year
        conditionality_index=78.0,     # austerity / privatisation mandates
        total_debt_usd_b=3_900.0,     # ~$3.9T Global South external debt
        year=2023,
        notes="Structural adjustment conditions include privatisation, tariff reduction, "
              "wage caps. Constrains health/education spending.",
    )

    debt_scis = _scis(debt=75.0, labor=10.0, contract=0.0,
                      platform=0.0, narrative=55.0, supply=40.0)
    reg.scis_scores["sc_001_imf"] = SCISScore(
        subject_id="global_south_debtors",
        sector=Sector.FINANCE,
        debt_dependency=75.0,
        labor_constraint=10.0,
        contract_control=0.0,
        platform_dependency=0.0,
        narrative_alignment=55.0,
        supply_chain_pressure=40.0,
        raw_scis=debt_scis,
        severity=_severity(debt_scis),
        confidence=0.88,
        year=2023,
        notes="IMF SAP conditionality creates durable debt dependency cycles.",
    )

    # ── SC-002: US Prison Labor ──────────────────────────────────────────────

    reg.labor_systems["us_prison_labor"] = LaborSystem(
        system_id="us_prison_labor",
        jurisdiction="united_states",
        constraint_type=LaborConstraintType.PRISON_LABOR,
        incarceration_rate_per_100k=655.0,    # world's highest
        labor_participation_post_pct=27.0,    # % employed within 1yr of release
        wage_delta_pct=22.0,                  # wages ~22% below comparable free labor
        program_utilization_pct=65.0,         # share of incarcerated in work programs
        year=2023,
        notes="13th Amendment exception permits compelled prison labor. "
              "Disproportionately affects Black and Latino populations.",
    )

    labor_scis = _scis(debt=15.0, labor=82.0, contract=30.0,
                       platform=0.0, narrative=60.0, supply=25.0)
    reg.scis_scores["sc_002_prison_labor"] = SCISScore(
        subject_id="us_prison_system",
        sector=Sector.LABOR_MARKET,
        debt_dependency=15.0,
        labor_constraint=82.0,
        contract_control=30.0,
        platform_dependency=0.0,
        narrative_alignment=60.0,
        supply_chain_pressure=25.0,
        raw_scis=labor_scis,
        severity=_severity(labor_scis),
        confidence=0.91,
        year=2023,
        notes="13th Amendment loophole; recidivism pipeline sustains labor supply.",
    )

    # ── SC-003: Major Label Contracts ────────────────────────────────────────

    reg.contract_systems["major_label_contracts"] = ContractSystem(
        system_id="major_label_contracts",
        sector=Sector.CREATIVE,
        entity_id="major_music_labels",
        mechanism=ContractMechanism.RECOUPMENT_CLAUSE,
        artist_share_pct=12.0,          # net artist take after costs
        recoupment_multiple=3.2,        # advance covered ~3.2x before royalties flow
        rights_retention_pct=8.0,       # creator retains ~8% of master rights
        contract_duration_yr=7.0,       # average exclusive term
        notes="360 deals extend label participation into touring, merch, sync. "
              "Most artists never recoup under standard contract math.",
    )

    contract_scis = _scis(debt=20.0, labor=25.0, contract=84.0,
                          platform=55.0, narrative=40.0, supply=10.0)
    reg.scis_scores["sc_003_music_label"] = SCISScore(
        subject_id="major_music_labels",
        sector=Sector.CREATIVE,
        debt_dependency=20.0,
        labor_constraint=25.0,
        contract_control=84.0,
        platform_dependency=55.0,
        narrative_alignment=40.0,
        supply_chain_pressure=10.0,
        raw_scis=contract_scis,
        severity=_severity(contract_scis),
        confidence=0.85,
        year=2023,
        notes="Recoupment math structurally prevents most artists from profiting.",
    )

    # ── SC-004: Platform Creator Economy ─────────────────────────────────────

    reg.platform_systems["yt_spotify_creators"] = PlatformSystem(
        system_id="yt_spotify_creators",
        platform_id="youtube_spotify",
        mechanism=PlatformMechanism.ALGORITHMIC_DISTRIBUTION,
        platform_revenue_share=55.0,      # creator nets ~45% of ad/stream revenue
        reach_volatility=68.0,            # high algo-driven impression variance
        data_portability_score=18.0,      # very low portability (lock-in)
        concentration_index=82.0,         # YT/Spotify dominate discovery
        year=2023,
        notes="De-platforming risk; algorithm opacity; audience data inaccessible to creators.",
    )

    platform_scis = _scis(debt=5.0, labor=20.0, contract=55.0,
                          platform=78.0, narrative=35.0, supply=0.0)
    reg.scis_scores["sc_004_platform"] = SCISScore(
        subject_id="youtube_spotify",
        sector=Sector.TECHNOLOGY,
        debt_dependency=5.0,
        labor_constraint=20.0,
        contract_control=55.0,
        platform_dependency=78.0,
        narrative_alignment=35.0,
        supply_chain_pressure=0.0,
        raw_scis=platform_scis,
        severity=_severity(platform_scis),
        confidence=0.83,
        year=2023,
        notes="Algorithmic opacity and data lock-in create structural creator dependency.",
    )

    # ── SC-005: Nigeria Oil Financial Dependency ──────────────────────────────

    reg.debt_systems["nigeria_oil_debt"] = DebtSystem(
        system_id="nigeria_oil_debt",
        debtor_id="nigeria_oil",
        creditor_ids=["imf", "world_bank", "china_exim", "western_oil_cos"],
        mechanism=DebtMechanism.SOVEREIGN_DEBT,
        debt_service_ratio=96.0,           # debt service > revenue in some years
        refinance_frequency=1.8,
        conditionality_index=62.0,
        total_debt_usd_b=103.0,
        year=2023,
        notes="Nigeria spends >96 cents of every dollar of revenue on debt service "
              "while oil extraction profits flow to Western multinationals.",
    )

    nigeria_scis = _scis(debt=93.0, labor=40.0, contract=35.0,
                         platform=20.0, narrative=55.0, supply=70.0)
    reg.scis_scores["sc_005_nigeria"] = SCISScore(
        subject_id="nigeria_oil",
        sector=Sector.FINANCE,
        debt_dependency=93.0,
        labor_constraint=40.0,
        contract_control=35.0,
        platform_dependency=20.0,
        narrative_alignment=55.0,
        supply_chain_pressure=70.0,
        raw_scis=nigeria_scis,
        severity=_severity(nigeria_scis),
        confidence=0.87,
        year=2023,
        notes="Resource extraction colony pattern persists under financial architecture.",
    )

    # ── SC-006: Garment Supply Chain ─────────────────────────────────────────

    reg.supply_chains["garment_supply_chain"] = SupplyChainSystem(
        system_id="garment_supply_chain",
        buyer_id="fast_fashion_buyers",
        supplier_region="south_and_southeast_asia",
        mechanism=SupplyChainMechanism.PRICE_PRESSURE,
        supplier_margin_pct=3.2,          # extremely thin margins
        wage_index=28.0,                  # wages ~28% of living wage
        switching_cost_score=12.0,        # buyers can easily switch suppliers
        buyer_concentration=71.0,         # top 5 buyers control 71% of orders
        year=2023,
        notes="Bangladesh/Cambodia suppliers compete downward on price. "
              "Rana Plaza collapse exposed structural safety deficit.",
    )

    garment_scis = _scis(debt=30.0, labor=77.0, contract=40.0,
                         platform=10.0, narrative=30.0, supply=88.0)
    reg.scis_scores["sc_006_garment"] = SCISScore(
        subject_id="fast_fashion_buyers",
        sector=Sector.SUPPLY_CHAIN,
        debt_dependency=30.0,
        labor_constraint=77.0,
        contract_control=40.0,
        platform_dependency=10.0,
        narrative_alignment=30.0,
        supply_chain_pressure=88.0,
        raw_scis=garment_scis,
        severity=_severity(garment_scis),
        confidence=0.89,
        year=2023,
        notes="Buyer concentration enables race-to-bottom supplier wage suppression.",
    )

    # ── SC-007: Western Media Ownership ──────────────────────────────────────

    reg.narrative_systems["western_media_ownership"] = NarrativeSystem(
        system_id="western_media_ownership",
        entity_id="western_media_conglomerates",
        mechanism=NarrativeMechanism.OWNERSHIP_CONCENTRATION,
        ownership_concentration=88.0,      # HHI equivalent — extreme
        ad_dependency_pct=72.0,            # ad revenue share
        frame_alignment_score=74.0,        # ideological alignment with advertisers
        reach_usd_b=420.0,                 # combined annual revenue
        year=2023,
        notes="Six conglomerates control ~90% of US media. "
              "Ad dependence creates structural pressure for pro-market framing.",
    )

    narrative_scis = _scis(debt=10.0, labor=5.0, contract=30.0,
                           platform=50.0, narrative=85.0, supply=0.0)
    reg.scis_scores["sc_007_media"] = SCISScore(
        subject_id="western_media_conglomerates",
        sector=Sector.MEDIA,
        debt_dependency=10.0,
        labor_constraint=5.0,
        contract_control=30.0,
        platform_dependency=50.0,
        narrative_alignment=85.0,
        supply_chain_pressure=0.0,
        raw_scis=narrative_scis,
        severity=_severity(narrative_scis),
        confidence=0.84,
        year=2023,
        notes="Ownership concentration suppresses dissenting frames at scale.",
    )

    return reg
