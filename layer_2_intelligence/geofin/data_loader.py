"""
GEOFIN Data Loader — Historical data for GEOFIN-001 through GEOFIN-007.

Populates the GEOFINRegistry with:
- GEOFIN-001: Chartered Corporations (EIC, VOC)
- GEOFIN-002: Indian Deindustrialization
- GEOFIN-003: Opium Wars / Chinese Subjugation
- GEOFIN-004: Imperial Finance Playbook instances
- GEOFIN-005: Modern Financial Imperialism (IMF, World Bank)
- GEOFIN-006: Narrative Frames & Historical Obfuscation
- GEOFIN-007: India vs China Outcome Divergence
"""
from __future__ import annotations

from .models import (
    GEOFINRegistry, ImperialEntity, TargetNation, ExtractionEvent,
    PlaybookInstance, NarrativeFrame, OutcomeDivergence,
    ExtractionScore, DependencyScore, CapitalFlowEdge,
    ImperialEra, ExtractionMechanismType, NationRole,
    PlaybookStage, NarrativeFrameType, ExtractionSeverity,
)


def populate_geofin_registry(verbose: bool = True) -> GEOFINRegistry:
    """Master loader. Returns a fully-populated GEOFINRegistry."""
    registry = GEOFINRegistry()

    if verbose:
        print("🏴 Loading GEOFIN-001: Chartered Corporations as Proto-Transnational Capital...")
    _load_chartered_corporations(registry)

    if verbose:
        print("🇮🇳 Loading GEOFIN-002: Economic Deindustrialization of India...")
    _load_india_deindustrialization(registry)

    if verbose:
        print("🇨🇳 Loading GEOFIN-003: Opium Wars & Financial Subjugation of China...")
    _load_china_opium_wars(registry)

    if verbose:
        print("📋 Loading GEOFIN-004: Imperial Finance Playbook instances...")
    _load_playbook_instances(registry)

    if verbose:
        print("🏦 Loading GEOFIN-005: Modern Financial Imperialism...")
    _load_modern_financial_imperialism(registry)

    if verbose:
        print("📰 Loading GEOFIN-006: Narrative Frames & Historical Obfuscation...")
    _load_narrative_frames(registry)

    if verbose:
        print("⚖️  Loading GEOFIN-007: India vs China Outcome Divergence...")
    _load_outcome_divergence(registry)

    if verbose:
        print("💸 Loading capital flow edges...")
    _load_capital_flows(registry)

    if verbose:
        print("📊 Loading pre-computed extraction & dependency scores...")
    _load_scores(registry)

    if verbose:
        s = registry.summary()
        print(f"\n✅ GEOFIN Registry loaded:")
        for k, v in s.items():
            print(f"   {k.replace('_', ' ').title():25s}: {v}")

    return registry


# ── GEOFIN-001: Chartered Corporations ────────────────────────────────────────

def _load_chartered_corporations(r: GEOFINRegistry) -> None:
    entities = [
        ImperialEntity(
            entity_id="british_eic",
            name="British East India Company",
            entity_type="chartered_corporation",
            era=ImperialEra.CHARTERED_CORPORATIONS,
            role=NationRole.EXTRACTING_POWER,
            active_period=(1600, 1874),
            mechanisms_used=[
                ExtractionMechanismType.STATE_MONOPOLY,
                ExtractionMechanismType.PRIVATE_MILITARY,
                ExtractionMechanismType.TRADE_COERCION,
                ExtractionMechanismType.TARIFF_MANIPULATION,
                ExtractionMechanismType.COMMODITY_EXTRACTION,
            ],
            target_regions=["india", "southeast_asia", "china"],
            peak_control_pct=25.0,
            state_backing=True,
            description=(
                "World's first multinational corporation with state-backed monopoly rights. "
                "Governed populations, minted currency, raised armies. "
                "Peak revenue exceeded the British government's at certain points. "
                "Operated for 274 years — longer than the Roman Empire's late period."
            ),
            confidence=0.95,
        ),
        ImperialEntity(
            entity_id="dutch_voc",
            name="Dutch East India Company (VOC)",
            entity_type="chartered_corporation",
            era=ImperialEra.CHARTERED_CORPORATIONS,
            role=NationRole.EXTRACTING_POWER,
            active_period=(1602, 1799),
            mechanisms_used=[
                ExtractionMechanismType.STATE_MONOPOLY,
                ExtractionMechanismType.PRIVATE_MILITARY,
                ExtractionMechanismType.TRADE_COERCION,
                ExtractionMechanismType.COMMODITY_EXTRACTION,
            ],
            target_regions=["indonesia", "south_africa", "india", "japan"],
            peak_control_pct=20.0,
            state_backing=True,
            description=(
                "First publicly traded company with divisional shares. "
                "Operated as a sovereign entity across the Indian Ocean. "
                "Issued its own currency; had its own judicial system. "
                "At peak (1637), market cap equal to ~$7.8T in 2021 USD."
            ),
            confidence=0.95,
        ),
        ImperialEntity(
            entity_id="british_crown",
            name="British Crown & Parliament",
            entity_type="state",
            era=ImperialEra.CHARTERED_CORPORATIONS,
            role=NationRole.EXTRACTING_POWER,
            active_period=(1600, 1947),
            mechanisms_used=[
                ExtractionMechanismType.STATE_MONOPOLY,
                ExtractionMechanismType.TARIFF_MANIPULATION,
                ExtractionMechanismType.GUNBOAT_DIPLOMACY,
                ExtractionMechanismType.UNEQUAL_TREATY,
                ExtractionMechanismType.NARRATIVE_CONTROL,
            ],
            target_regions=["india", "china", "africa", "americas", "australia"],
            peak_control_pct=24.0,
            state_backing=True,
            description=(
                "Ultimate sovereign authority backing corporate and financial imperialism. "
                "Transitioned from indirect (EIC) to direct Crown Rule 1858. "
                "Used Royal Navy to enforce trade agreements globally. "
                "At peak controlled 24% of world's land area."
            ),
            confidence=0.98,
        ),
        ImperialEntity(
            entity_id="european_merchant_banks",
            name="European Merchant Banking Networks",
            entity_type="banking_network",
            era=ImperialEra.CHARTERED_CORPORATIONS,
            role=NationRole.EXTRACTING_POWER,
            active_period=(1600, 1900),
            mechanisms_used=[
                ExtractionMechanismType.DEBT_STRUCTURING,
                ExtractionMechanismType.TRADE_COERCION,
                ExtractionMechanismType.COMMODITY_EXTRACTION,
            ],
            target_regions=["india", "china", "africa", "americas"],
            peak_control_pct=15.0,
            state_backing=True,
            description=(
                "Networks of merchant banks (Baring Brothers, Rothschilds) financed colonial "
                "expeditions, purchased colonial commodities, and structured war debts. "
                "Provided capital lubricating the entire imperial machine."
            ),
            confidence=0.88,
        ),
    ]
    for ent in entities:
        r.imperial_entities[ent.entity_id] = ent


# ── GEOFIN-002: India Deindustrialization ─────────────────────────────────────

def _load_india_deindustrialization(r: GEOFINRegistry) -> None:
    india = TargetNation(
        nation_id="india",
        name="India (Mughal / British Raj)",
        role=NationRole.EXTRACTION_TARGET,
        subjugation_period=(1757, 1947),
        gdp_share_before=23.0,
        gdp_share_after=4.0,
        primary_extractors=["british_eic", "british_crown"],
        mechanisms_experienced=[
            ExtractionMechanismType.DEINDUSTRIALIZATION,
            ExtractionMechanismType.TARIFF_MANIPULATION,
            ExtractionMechanismType.COMMODITY_EXTRACTION,
            ExtractionMechanismType.TRADE_COERCION,
            ExtractionMechanismType.NARRATIVE_CONTROL,
        ],
        industries_destroyed=["textiles", "steel", "shipbuilding", "handicrafts"],
        silver_lost_tonnes=0.0,
        debt_imposed_usd_m=350.0,  # Railway debt alone ~£350M by 1900
        description=(
            "India held ~23% of global GDP in 1700, comparable to all of Europe combined. "
            "Under 190 years of British extraction this fell to ~4% by 1900. "
            "Utsa Patnaik (2018) estimates net transfer of $45 trillion (2018 USD). "
            "Textile industry deliberately destroyed: Lancashire tariffs 0%, Indian cloth "
            "tariffs 70-80% in early 19th century. Transformed from world's leading "
            "manufacturer to raw material supplier for British industry."
        ),
        confidence=0.90,
    )
    r.target_nations["india"] = india

    events = [
        ExtractionEvent(
            event_id="india_plassey_1757",
            title="Battle of Plassey — EIC seizes Bengal",
            era=ImperialEra.CHARTERED_CORPORATIONS,
            perpetrator_id="british_eic",
            target_id="india",
            mechanism=ExtractionMechanismType.PRIVATE_MILITARY,
            period=(1757, 1757),
            gdp_impact_pct=-2.0,
            description=(
                "EIC defeats Siraj ud-Daulah; gains diwani (tax collection rights) for Bengal. "
                "Extraction from Bengal alone estimated at £1B+ (modern equivalent) 1757–1857. "
                "Marks the start of systematic state-level extraction rather than trade margins."
            ),
            confidence=0.95,
        ),
        ExtractionEvent(
            event_id="india_tariff_1813",
            title="Charter Act 1813 — Forced Trade Liberalization",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_crown",
            target_id="india",
            mechanism=ExtractionMechanismType.TARIFF_MANIPULATION,
            period=(1813, 1860),
            gdp_impact_pct=-8.0,
            description=(
                "Indian textiles face 70-80% import tariffs in Britain while British cloth "
                "enters India at 0-2%. Deliberately kills Indian textile industry. "
                "India transforms from world's largest textile exporter to importer. "
                "Mill towns of Lancashire thrived while Dhaka muslin weavers starved."
            ),
            confidence=0.95,
        ),
        ExtractionEvent(
            event_id="india_railroad_debt",
            title="Railway Construction as Debt Mechanism (1850–1947)",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_crown",
            target_id="india",
            mechanism=ExtractionMechanismType.DEBT_STRUCTURING,
            period=(1850, 1947),
            gdp_impact_pct=-3.0,
            description=(
                "Britain builds Indian railroads using Indian tax revenue but guarantees "
                "5% returns to British investors from Indian revenues. Infrastructure that "
                "served imperial extraction (moving cotton, troops) was debt-financed by India. "
                "Total railroad debt: ~£350M by 1900."
            ),
            confidence=0.90,
        ),
        ExtractionEvent(
            event_id="india_opium_bengal",
            title="Bengal Opium Production for China Trade",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_eic",
            target_id="india",
            mechanism=ExtractionMechanismType.COMMODITY_EXTRACTION,
            period=(1773, 1858),
            gdp_impact_pct=-1.5,
            description=(
                "EIC forces Bengali farmers to grow opium for export to China. "
                "Disrupts food production, contributing to Bengal famines. "
                "Revenue from opium trade funded EIC military operations and tea "
                "purchases from China — a three-cornered extraction system."
            ),
            confidence=0.92,
        ),
    ]
    for ev in events:
        r.extraction_events[ev.event_id] = ev


# ── GEOFIN-003: China / Opium Wars ────────────────────────────────────────────

def _load_china_opium_wars(r: GEOFINRegistry) -> None:
    china = TargetNation(
        nation_id="china_qing",
        name="Qing Dynasty China",
        role=NationRole.SEMI_COLONIAL,
        subjugation_period=(1842, 1949),
        gdp_share_before=33.0,    # Maddison data: China ~33% of world GDP in 1820
        gdp_share_after=5.0,
        primary_extractors=["british_crown", "british_eic"],
        mechanisms_experienced=[
            ExtractionMechanismType.OPIUM_TRADE,
            ExtractionMechanismType.GUNBOAT_DIPLOMACY,
            ExtractionMechanismType.UNEQUAL_TREATY,
            ExtractionMechanismType.FORCED_PORT_OPENING,
            ExtractionMechanismType.SILVER_EXTRACTION,
        ],
        industries_destroyed=["domestic_trade_networks", "customs_sovereignty"],
        silver_lost_tonnes=500.0,
        debt_imposed_usd_m=450.0,
        description=(
            "China was the world's largest economy (~33% global GDP, 1820, Maddison data). "
            "Britain reversed its trade deficit with China by flooding with opium, then used "
            "military force to legalize the trade. Series of unequal treaties (1842-1901) "
            "opened 90+ ports to foreign control, granted extraterritoriality, fixed tariffs "
            "at 5% (surrendering fiscal sovereignty), and extracted war indemnities crushing "
            "the state budget. Known in China as the 'Century of Humiliation' — ended 1949."
        ),
        confidence=0.92,
    )
    r.target_nations["china_qing"] = china

    events = [
        ExtractionEvent(
            event_id="china_opium_trade_1800",
            title="Systematic Opium Flooding (1800–1839)",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_eic",
            target_id="china_qing",
            mechanism=ExtractionMechanismType.OPIUM_TRADE,
            period=(1800, 1839),
            gdp_impact_pct=-5.0,
            description=(
                "EIC grows opium in Bengal, smuggles into China to reverse silver outflow. "
                "Imports rise from 4,000 chests (1800) to 40,000 chests (1838). "
                "Chinese silver reserve crisis: 100M+ taels drain out 1820-1840. "
                "Commissioner Lin Zexu destroys 1,400 tonnes of opium — triggers war."
            ),
            confidence=0.95,
        ),
        ExtractionEvent(
            event_id="first_opium_war_1842",
            title="First Opium War & Treaty of Nanking (1839–1842)",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_crown",
            target_id="china_qing",
            mechanism=ExtractionMechanismType.GUNBOAT_DIPLOMACY,
            period=(1839, 1842),
            gdp_impact_pct=-3.0,
            description=(
                "Royal Navy defeats Qing forces. Treaty of Nanking: Hong Kong ceded, "
                "5 treaty ports opened, $21M indemnity, tariffs fixed at 5% "
                "(China surrenders fiscal sovereignty). Extraterritoriality granted to "
                "British citizens — placed above Chinese law in Chinese territory."
            ),
            confidence=0.97,
        ),
        ExtractionEvent(
            event_id="second_opium_war_1860",
            title="Second Opium War & Convention of Peking (1856–1860)",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_crown",
            target_id="china_qing",
            mechanism=ExtractionMechanismType.UNEQUAL_TREATY,
            period=(1856, 1860),
            gdp_impact_pct=-4.0,
            description=(
                "Britain + France forces. Summer Palace burned. Further 11 ports opened. "
                "Opium trade legalized. Kowloon Peninsula ceded to Britain. "
                "$8M indemnity to Britain, $2M to France. "
                "Opens interior to foreign missionaries — cultural penetration alongside economic."
            ),
            confidence=0.97,
        ),
        ExtractionEvent(
            event_id="boxer_indemnity_1901",
            title="Boxer Protocol War Indemnity (1901–1939)",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            perpetrator_id="british_crown",
            target_id="china_qing",
            mechanism=ExtractionMechanismType.DEBT_STRUCTURING,
            period=(1901, 1939),
            gdp_impact_pct=-6.0,
            description=(
                "8-nation forces impose 450M tael silver indemnity — 39-year repayment "
                "with 4% interest. Total ~$1B (1900 USD). China's customs revenues "
                "and salt revenues mortgaged to pay foreign creditors. "
                "State revenues effectively captured by foreign financial control."
            ),
            confidence=0.95,
        ),
    ]
    for ev in events:
        r.extraction_events[ev.event_id] = ev


# ── GEOFIN-004: Imperial Finance Playbook ─────────────────────────────────────

def _load_playbook_instances(r: GEOFINRegistry) -> None:
    instances = [
        PlaybookInstance(
            instance_id="playbook_india",
            perpetrator_id="british_eic",
            target_id="india",
            era=ImperialEra.CHARTERED_CORPORATIONS,
            stages_observed=[
                PlaybookStage.TRADE_ENTRY,
                PlaybookStage.IMBALANCE_CREATION,
                PlaybookStage.DEBT_LEVERAGE,
                PlaybookStage.MILITARY_ENFORCEMENT,
                PlaybookStage.TREATY_IMPOSITION,
                PlaybookStage.RESOURCE_EXTRACTION,
                PlaybookStage.MARKET_CAPTURE,
            ],
            completion_pct=100.0,
            modern_analog="IMF structural adjustment programs in Global South",
            description=(
                "India: textbook 7-stage playbook. "
                "Trade entry (EIC 1608), imbalance (textile tariffs), debt (railroad loans), "
                "military (Plassey 1757), treaty (Charter Acts), extraction (cotton/opium/indigo), "
                "market capture (captive export market for British goods)."
            ),
        ),
        PlaybookInstance(
            instance_id="playbook_china",
            perpetrator_id="british_crown",
            target_id="china_qing",
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            stages_observed=[
                PlaybookStage.TRADE_ENTRY,
                PlaybookStage.IMBALANCE_CREATION,
                PlaybookStage.MILITARY_ENFORCEMENT,
                PlaybookStage.TREATY_IMPOSITION,
                PlaybookStage.RESOURCE_EXTRACTION,
                PlaybookStage.MARKET_CAPTURE,
            ],
            completion_pct=85.7,
            modern_analog="Dollar diplomacy in Latin America; WTO accession conditions",
            description=(
                "China: 6/7 stages. Trade entry (Canton system), imbalance (opium), "
                "military (gunboats 1840/1856), treaty (Nanking/Peking), "
                "extraction (silver/ports), market capture (tariff-fixed 5%). "
                "Missing: systematic debt leverage — China resisted colonial loans longer."
            ),
        ),
        PlaybookInstance(
            instance_id="playbook_latin_america_imf",
            perpetrator_id="imf",
            target_id="latin_america_region",
            era=ImperialEra.NEOLIBERAL_ORDER,
            stages_observed=[
                PlaybookStage.TRADE_ENTRY,
                PlaybookStage.DEBT_LEVERAGE,
                PlaybookStage.TREATY_IMPOSITION,
                PlaybookStage.RESOURCE_EXTRACTION,
                PlaybookStage.MARKET_CAPTURE,
            ],
            completion_pct=71.4,
            modern_analog="Self — this IS the modern version of the playbook",
            description=(
                "IMF structural adjustment (1980s-2000s): trade liberalization (entry), "
                "debt (Brady bonds, IMF loans), conditionality (treaty-equivalent policies), "
                "privatization of state resources (extraction analog), forcing open markets "
                "(market capture). Physical military replaced by financial instruments."
            ),
        ),
    ]
    for pi in instances:
        r.playbook_instances[pi.instance_id] = pi

    # Add IMF as entity
    r.imperial_entities["imf"] = ImperialEntity(
        entity_id="imf",
        name="International Monetary Fund",
        entity_type="supranational_institution",
        era=ImperialEra.BRETTON_WOODS,
        role=NationRole.EXTRACTING_POWER,
        active_period=(1945, 9999),
        mechanisms_used=[
            ExtractionMechanismType.DEBT_STRUCTURING,
            ExtractionMechanismType.STRUCTURAL_ADJUSTMENT,
            ExtractionMechanismType.CURRENCY_CONTROL,
            ExtractionMechanismType.DEVELOPMENT_LOAN,
        ],
        target_regions=["africa", "latin_america", "south_asia", "eastern_europe"],
        peak_control_pct=0.0,
        state_backing=True,
        description=(
            "Post-WWII multilateral institution replacing direct colonial control with "
            "financial governance. Structural Adjustment Programs (SAPs) required "
            "privatization, deregulation, and trade liberalization as loan conditions — "
            "often producing the same deindustrialization outcomes as colonial tariff policies."
        ),
        confidence=0.90,
    )


# ── GEOFIN-005: Modern Financial Imperialism ──────────────────────────────────

def _load_modern_financial_imperialism(r: GEOFINRegistry) -> None:
    entities = [
        ImperialEntity(
            entity_id="world_bank",
            name="World Bank Group",
            entity_type="supranational_institution",
            era=ImperialEra.BRETTON_WOODS,
            role=NationRole.EXTRACTING_POWER,
            active_period=(1944, 9999),
            mechanisms_used=[
                ExtractionMechanismType.DEVELOPMENT_LOAN,
                ExtractionMechanismType.STRUCTURAL_ADJUSTMENT,
                ExtractionMechanismType.NARRATIVE_CONTROL,
            ],
            target_regions=["africa", "latin_america", "south_asia", "southeast_asia"],
            peak_control_pct=0.0,
            state_backing=True,
            description=(
                "Development lending arm with US veto power (16.5% voting share). "
                "Washington Consensus policies tied to loans: privatize, liberalize, deregulate. "
                "Critics including Stiglitz (World Bank chief economist 1997-2000) documented "
                "how conditions often increased debt and reduced growth in recipients."
            ),
            confidence=0.92,
        ),
        ImperialEntity(
            entity_id="federal_reserve_global",
            name="Federal Reserve & Dollar System",
            entity_type="central_bank_network",
            era=ImperialEra.BRETTON_WOODS,
            role=NationRole.EXTRACTING_POWER,
            active_period=(1944, 9999),
            mechanisms_used=[
                ExtractionMechanismType.CURRENCY_CONTROL,
                ExtractionMechanismType.DEBT_STRUCTURING,
            ],
            target_regions=["global"],
            peak_control_pct=0.0,
            state_backing=True,
            description=(
                "Post-Bretton Woods USD as world reserve currency creates 'exorbitant privilege' "
                "(de Gaulle). Nations must hold USD reserves, buy US debt, absorb Fed rate decisions. "
                "Petrodollar system (1974) forces oil purchases in USD. "
                "Fed rate hikes export financial crises to developing world (Volcker 1980s)."
            ),
            confidence=0.88,
        ),
    ]
    for ent in entities:
        r.imperial_entities[ent.entity_id] = ent

    events = [
        ExtractionEvent(
            event_id="latin_america_debt_1982",
            title="Latin American Debt Crisis + SAP Conditions (1982–1995)",
            era=ImperialEra.NEOLIBERAL_ORDER,
            perpetrator_id="imf",
            target_id="latin_america_region",
            mechanism=ExtractionMechanismType.STRUCTURAL_ADJUSTMENT,
            period=(1982, 1995),
            gdp_impact_pct=-15.0,
            description=(
                "Mexico defaults 1982; IMF bailout conditions: austerity, privatization, "
                "deregulation. 'Lost Decade' — Latin American GDP contracts across the region. "
                "Capital account liberalization in Chile and Argentina creates financial instability. "
                "Pattern mirrors colonial market capture without explicit military presence."
            ),
            confidence=0.88,
        ),
        ExtractionEvent(
            event_id="asian_financial_crisis_1997",
            title="Asian Financial Crisis + IMF Conditions (1997–1999)",
            era=ImperialEra.NEOLIBERAL_ORDER,
            perpetrator_id="imf",
            target_id="asian_emerging_markets",
            mechanism=ExtractionMechanismType.STRUCTURAL_ADJUSTMENT,
            period=(1997, 1999),
            gdp_impact_pct=-10.0,
            description=(
                "IMF conditions (capital account liberalization, high interest rates) "
                "deepened the 1997 crisis. Thailand -10%, Indonesia -13% GDP. "
                "Crisis drove Asian nations to accumulate USD reserves as self-insurance — "
                "effectively purchasing US debt as protection against future IMF conditionality. "
                "Drove birth of Chiang Mai Initiative (Asian self-help reserve pool)."
            ),
            confidence=0.85,
        ),
    ]
    for ev in events:
        r.extraction_events[ev.event_id] = ev


# ── GEOFIN-006: Narrative Frames ──────────────────────────────────────────────

def _load_narrative_frames(r: GEOFINRegistry) -> None:
    frames = [
        NarrativeFrame(
            frame_id="frame_civilizing_mission",
            event_id="india_tariff_1813",
            frame_type=NarrativeFrameType.CIVILIZING_MISSION,
            dominant_terms=["modernization", "development", "rule of law", "education", "railways"],
            suppressed_terms=["extraction", "deindustrialization", "famine", "forced labor", "looting"],
            era_of_framing=ImperialEra.INDUSTRIAL_COLONIALISM,
            academic_sources=["J.S. Mill", "Macaulay's Minute on Indian Education (1835)"],
            bias_score=85.0,
            description=(
                "British colonialism reframed as 'civilizing mission' — railways, English "
                "education, and legal systems presented as gifts rather than instruments "
                "of control and extraction. Macaulay's 1835 Minute explicitly aimed to create "
                "'a class of persons Indian in blood and colour, but English in taste' — "
                "cultural capture as complement to economic extraction."
            ),
        ),
        NarrativeFrame(
            frame_id="frame_free_trade_opium",
            event_id="first_opium_war_1842",
            frame_type=NarrativeFrameType.FREE_TRADE,
            dominant_terms=["free trade", "open markets", "commercial rights", "treaty rights"],
            suppressed_terms=["forced addiction", "silver drain", "drug trafficking", "coercion"],
            era_of_framing=ImperialEra.INDUSTRIAL_COLONIALISM,
            media_outlets=["The Times of London", "The Economist (founded 1843)"],
            academic_sources=["Parliamentary debates on Chinese trade rights"],
            bias_score=90.0,
            description=(
                "The Opium Wars were framed in British press as defense of free trade rights — "
                "China's attempt to ban opium imports portrayed as protectionism. "
                "The Economist (est. 1843) championed free trade as universal good, "
                "while the actual trade in question was state-backed drug trafficking."
            ),
        ),
        NarrativeFrame(
            frame_id="frame_development_imf",
            event_id="latin_america_debt_1982",
            frame_type=NarrativeFrameType.DEVELOPMENT,
            dominant_terms=["development", "fiscal responsibility", "structural reform", "efficiency"],
            suppressed_terms=["austerity harm", "deindustrialization", "debt trap", "conditionality"],
            era_of_framing=ImperialEra.NEOLIBERAL_ORDER,
            media_outlets=["Financial Times", "Wall Street Journal", "The Economist"],
            academic_sources=["Washington Consensus (Williamson 1990)", "IMF Article IV reports"],
            bias_score=70.0,
            description=(
                "IMF structural adjustment framed as helping nations achieve 'fiscal discipline' "
                "and 'economic modernization.' Critics including Joseph Stiglitz "
                "documented how conditions caused 'iatrogenic' harm — cure worsened disease. "
                "Terminology shift: 'structural adjustment' → 'poverty reduction strategy papers' "
                "(2000) — rebranding without substantive policy change."
            ),
        ),
        NarrativeFrame(
            frame_id="frame_security_asian_crisis",
            event_id="asian_financial_crisis_1997",
            frame_type=NarrativeFrameType.SECURITY,
            dominant_terms=["financial stability", "systemic risk", "global governance", "contagion"],
            suppressed_terms=["capital liberalization harm", "hot money", "speculative attack"],
            era_of_framing=ImperialEra.NEOLIBERAL_ORDER,
            media_outlets=["Bloomberg", "Reuters", "Financial Times"],
            bias_score=60.0,
            description=(
                "Asian crisis framed as result of Asian government failures ('crony capitalism') "
                "rather than structural vulnerability created by capital account liberalization "
                "pushed by US Treasury and IMF. "
                "Paul Krugman and Jeffrey Sachs contemporaneously criticized IMF prescriptions "
                "but mainstream coverage focused on 'Asian governance failures.'"
            ),
        ),
    ]
    for frame in frames:
        r.narrative_frames[frame.frame_id] = frame


# ── GEOFIN-007: India vs China Outcome Divergence ────────────────────────────

def _load_outcome_divergence(r: GEOFINRegistry) -> None:
    r.outcome_divergences["india_china_divergence"] = OutcomeDivergence(
        comparison_id="india_china_divergence",
        nation_a_id="india",
        nation_b_id="china_qing",
        colonial_duration_a=190,    # 1757–1947
        colonial_duration_b=107,    # 1842–1949 (semi-colonial)
        response_model_a="integrated_liberalization",
        response_model_b="state_controlled_capitalism",
        current_gdp_rank_a=5,
        current_gdp_rank_b=2,
        key_differentiator=(
            "China retained centralized state authority and explicitly studied Western "
            "financial systems to replicate their strengths while insulating domestic markets. "
            "India's post-colonial integration into global financial architecture via IMF "
            "and World Bank maintained partial financial dependency. "
            "China's 1978 reform model: export-led growth with capital controls, "
            "NOT Washington Consensus liberalization."
        ),
        description=(
            "Both nations experienced severe Western financial pressure in 19th-20th C. "
            "India: 190 years full colonial rule, deep institutional dependence, "
            "slow recovery (~5% global GDP 2024 vs ~23% in 1700). "
            "China: 107 years semi-colonial with maintained sovereignty kernels, "
            "revolutionary state rebuild (1949), controlled modernization (1978), "
            "~18% global GDP 2024 approaching pre-colonial levels. "
            "Key: China rebuilt state capacity first; India adopted liberal model "
            "maintaining structural connections to former extractors."
        ),
    )


# ── Capital Flow Edges ─────────────────────────────────────────────────────────

def _load_capital_flows(r: GEOFINRegistry) -> None:
    flows = [
        CapitalFlowEdge(
            source_id="india",
            target_id="british_crown",
            flow_type="extraction",
            magnitude_usd_b=45_000.0,   # Patnaik estimate: $45T in 2018 USD over 190 years
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            description="Net resource/revenue transfer India→Britain 1757–1947 (Patnaik 2018).",
        ),
        CapitalFlowEdge(
            source_id="china_qing",
            target_id="british_crown",
            flow_type="extraction",
            magnitude_usd_b=450.0,
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            description="War indemnities + trade surplus reversal via opium 1842–1901.",
        ),
        CapitalFlowEdge(
            source_id="british_crown",
            target_id="india",
            flow_type="debt",
            magnitude_usd_b=2_000.0,
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            description="Railway and public works 'loans' — repaid by India, guaranteed to British investors.",
        ),
        CapitalFlowEdge(
            source_id="imf",
            target_id="latin_america_region",
            flow_type="loan_conditional",
            magnitude_usd_b=250.0,
            era=ImperialEra.NEOLIBERAL_ORDER,
            description="SAP-conditional loans 1982–2000. Conditions triggered austerity cycles.",
        ),
        CapitalFlowEdge(
            source_id="federal_reserve_global",
            target_id="global_south",
            flow_type="monetary_policy_impact",
            magnitude_usd_b=500.0,
            era=ImperialEra.NEOLIBERAL_ORDER,
            description=(
                "Volcker Shock (Fed rate hikes 1980s) raised developing-world debt servicing costs, "
                "triggering mass sovereign defaults from Mexico to Nigeria."
            ),
        ),
        CapitalFlowEdge(
            source_id="british_eic",
            target_id="china_qing",
            flow_type="extraction",
            magnitude_usd_b=80.0,
            era=ImperialEra.INDUSTRIAL_COLONIALISM,
            description="Silver extraction via opium trade imbalance 1800–1842.",
        ),
    ]
    r.capital_flows.extend(flows)


# ── Pre-computed Scores ────────────────────────────────────────────────────────

def _load_scores(r: GEOFINRegistry) -> None:
    # Historical Extraction Index (HEI)
    # HEI = (gdp_loss * 0.4) + (duration_norm * 0.3) + (mechanism_score * 0.3)
    r.extraction_scores["india"] = ExtractionScore(
        nation_id="india",
        gdp_loss_component=95.0,    # 23% → 4% (82.6% relative loss → mapped 95)
        duration_component=95.0,    # 190 years (190/200 = 95%)
        mechanism_component=80.0,   # 5 mechanisms (5 × 16 = 80)
        raw_hei=round(95 * 0.4 + 95 * 0.3 + 80 * 0.3, 2),  # 91.5
        severity=ExtractionSeverity.CRITICAL,
        notes="Utsa Patnaik $45T transfer estimate; 82% GDP-share reduction over 190 years.",
    )

    r.extraction_scores["china_qing"] = ExtractionScore(
        nation_id="china_qing",
        gdp_loss_component=85.0,    # 33% → 5% (85% relative loss)
        duration_component=53.5,    # 107 years (107/200 = 53.5%)
        mechanism_component=80.0,   # 5 mechanisms
        raw_hei=round(85 * 0.4 + 53.5 * 0.3 + 80 * 0.3, 2),  # 74.05
        severity=ExtractionSeverity.HIGH,
        notes="Semi-colonial status preserved some sovereignty kernels; shorter duration.",
    )

    # Dependency Ratio Score (modern 2024)
    # DRS = (debt_to_gdp * 0.4) + (trade_concentration * 0.3) + (foreign_ownership * 0.3)
    r.dependency_scores["india"] = DependencyScore(
        nation_id="india",
        debt_to_gdp_score=40.0,           # India ~83% debt/GDP; moderate external component
        trade_concentration_score=35.0,   # Diversified trade partners
        foreign_ownership_score=45.0,     # Significant FDI in financial/tech sector
        raw_drs=round(40 * 0.4 + 35 * 0.3 + 45 * 0.3, 2),  # 39.5
        primary_creditors=["world_bank", "asian_development_bank", "japan"],
        notes="Modern India moderately integrated; not critically dependent.",
    )

    r.dependency_scores["china_qing"] = DependencyScore(
        nation_id="china_qing",
        debt_to_gdp_score=15.0,           # China's foreign debt is very low; mostly domestic
        trade_concentration_score=30.0,   # US-dependent in tech exports
        foreign_ownership_score=10.0,     # Heavy capital controls on inflows
        raw_drs=round(15 * 0.4 + 30 * 0.3 + 10 * 0.3, 2),  # 18.0
        primary_creditors=["internal_bond_holders"],
        notes="China deliberately minimized foreign financial dependency post-1949.",
    )
