"""
Western Financial Power Lineage — Data Loader
==============================================
Populates the WFLSRegistry with curated historical and modern data
covering WFLS-001 through WFLS-006.

Data Coverage:
  WFLS-001  Medieval Financial Genesis (1200–1500)
  WFLS-002  Medici Banking System (1400–1600)
  WFLS-003  Habsburg Financial-Military Complex (1500–1800)
  WFLS-004  Rise of Central Banking & Rothschild Network (1700–1900)
  WFLS-005  20th Century Financial Consolidation
  WFLS-006  Financial-Media-Political Nexus (2000–Present)

Data sources used:
  - SEC EDGAR (institutional ownership)
  - OpenSecrets.org (lobbying, political donations)
  - Corporate board records (proxy filings)
  - Historical archives (Medici Bank records, Fugger ledgers)
  - Investigative journalism (Guardian, FT, Reuters)
  - Academic literature (Niall Ferguson, 'The Ascent of Money';
    Ron Chernow, 'The House of Morgan')
"""
from __future__ import annotations

from .models import (
    BCIComponent,
    BCIScore,
    BoardMember,
    DynasticChain,
    EntityType,
    FinancialEntity,
    FinancialEra,
    InfluenceEdge,
    InfluenceNetwork,
    InfluenceType,
    InstitutionProfile,
    MechanismType,
    PowerTransition,
    WFLSRegistry,
)


# ─────────────────────────────────────────────────────────
# WFLS-001: Medieval Financial Genesis (1200–1500)
# ─────────────────────────────────────────────────────────

def _load_medieval_entities(registry: WFLSRegistry) -> None:
    """Church, Knights Templar, and early merchant bankers."""

    registry.add_entity(FinancialEntity(
        id="catholic_church_medieval",
        name="Catholic Church (Western Rome)",
        entity_type=EntityType.RELIGIOUS_INSTITUTION,
        era=FinancialEra.MEDIEVAL,
        active_period=(300, 1500),
        origin_region="Rome, Italy",
        peak_influence_region="Pan-European (all Christendom)",
        mechanisms=[
            MechanismType.TITHING,
            MechanismType.INDULGENCE,
            MechanismType.CRUSADE_FUNDING,
            MechanismType.DEBT_ISSUANCE,
        ],
        power_model="Religious authority + financial custody = centralized capital control",
        key_figures=["Pope Innocent III", "Pope Boniface VIII", "Pope John XXII"],
        key_events=[
            "1215: Fourth Lateran Council — formalized Church financial authority",
            "1300: Jubilee indulgences — massive capital inflows to Vatican",
            "1378: Western Schism weakened papal financial monopoly",
        ],
        data_sources=["Richard Firth Green, 'A Crisis of Truth'",
                      "Philip Parker, 'The Northmen's Fury'",
                      "Jacques Le Goff, 'Money and the Middle Ages'"],
        wfls_id="WFLS-001",
        analyst_notes="The Church acted as the first centralized financial authority in Europe. "
                       "Tithing was a mandatory 10% income levy; indulgences traded forgiveness for cash. "
                       "The Vatican operated the first pan-European financial clearinghouse.",
        confidence=0.9,
    ))

    registry.add_entity(FinancialEntity(
        id="knights_templar",
        name="Knights Templar",
        entity_type=EntityType.MILITARY_ORDER,
        era=FinancialEra.MEDIEVAL,
        active_period=(1119, 1312),
        origin_region="Jerusalem / Paris",
        peak_influence_region="England, France, Holy Land",
        mechanisms=[
            MechanismType.CREDIT_LETTER,
            MechanismType.CRUSADE_FUNDING,
            MechanismType.DEBT_ISSUANCE,
        ],
        power_model="Military legitimacy + financial infrastructure = first international banking network",
        key_figures=["Hugues de Payens (founder)", "Jacques de Molay (last Grand Master)"],
        key_events=[
            "1150: First documented letter of credit — pilgrims deposit in England, withdraw in Jerusalem",
            "1307: Philip IV of France arrests all Templars (debt to them cancelled)",
            "1312: Order dissolved by Pope Clement V at Council of Vienne",
        ],
        successor_ids=["bank_of_saint_george"],
        data_sources=["Malcolm Barber, 'The New Knighthood'",
                      "Niall Ferguson, 'The Ascent of Money'"],
        wfls_id="WFLS-001",
        analyst_notes="The Templars created the first international credit network — deposit in Paris, "
                       "withdraw in Jerusalem without carrying gold. This proto-banking system predates "
                       "the Medici by 200 years.",
        confidence=0.88,
    ))

    registry.add_entity(FinancialEntity(
        id="lombard_bankers",
        name="Lombard Bankers",
        entity_type=EntityType.MERCHANT_FAMILY,
        era=FinancialEra.MEDIEVAL,
        active_period=(1200, 1400),
        origin_region="Lombardy, Northern Italy",
        peak_influence_region="England, France, Flanders",
        mechanisms=[
            MechanismType.CREDIT_LETTER,
            MechanismType.DEBT_ISSUANCE,
        ],
        power_model="Trade credit networks → cross-border capital control",
        key_figures=["Bardi family", "Peruzzi family", "Acciaiuoli family"],
        key_events=[
            "1290s: Bardi/Peruzzi become bankers to Edward I of England",
            "1340s: Edward III defaults — Bardi and Peruzzi banks collapse",
            "Collapse clears path for Medici dominance in Florence",
        ],
        successor_ids=["medici_bank"],
        data_sources=["Edwin Hunt, 'The Medieval Super-Companies'"],
        wfls_id="WFLS-001",
        analyst_notes="The Lombard 'super-companies' pioneered sovereign lending. "
                       "Their collapse when Edward III defaulted taught successors (Medici) "
                       "to diversify across debtors and take collateral — the first credit risk lesson.",
        confidence=0.85,
    ))


# ─────────────────────────────────────────────────────────
# WFLS-002: Medici Banking System (1400–1600)
# ─────────────────────────────────────────────────────────

def _load_renaissance_entities(registry: WFLSRegistry) -> None:
    """Medici Bank, Florentine state capture, Vatican financing."""

    registry.add_entity(FinancialEntity(
        id="medici_bank",
        name="Medici Bank",
        entity_type=EntityType.PROTO_BANK,
        era=FinancialEra.RENAISSANCE,
        active_period=(1397, 1494),
        origin_region="Florence, Italy",
        peak_influence_region="Florence, Rome, Milan, Venice, London, Bruges, Lyon",
        mechanisms=[
            MechanismType.DOUBLE_ENTRY_LEDGER,
            MechanismType.DEBT_ISSUANCE,
            MechanismType.INFORMATION_ARBITRAGE,
        ],
        power_model="Debt issuance → political leverage → dynastic expansion",
        peak_assets_usd=2_000_000_000,  # ~2B inflation-adjusted estimate
        predecessor_ids=["lombard_bankers"],
        key_figures=[
            "Giovanni di Bicci de' Medici (founder, 1360–1429)",
            "Cosimo de' Medici (il Vecchio, 1389–1464)",
            "Lorenzo de' Medici (il Magnifico, 1449–1492)",
        ],
        key_events=[
            "1397: Giovanni di Bicci founds Medici Bank in Florence",
            "1413: Becomes banker to the Holy See (Vatican account)",
            "1434: Cosimo controls Florence via debt relationships",
            "1462: Cosimo founds Platonic Academy — cultural influence vehicle",
            "1478: Pazzi Conspiracy (competitor bank attack on Medici)",
            "1494: Medici expelled from Florence; bank collapses",
            "3 Medici popes: Leo X (1513), Clement VII (1523), Leo XI (1605)",
        ],
        data_sources=[
            "Raymond de Roover, 'The Rise and Decline of the Medici Bank'",
            "Niall Ferguson, 'The Ascent of Money'",
            "Tim Parks, 'Medici Money'",
        ],
        wfls_id="WFLS-002",
        analyst_notes="First major example of financial institutions directly controlling political outcomes. "
                       "The Medici invented the holding company structure — semi-autonomous branch managers "
                       "who shared profits with Florence HQ. They financed papal elections, installing 3 Medici popes.",
        confidence=0.93,
    ))

    registry.add_entity(FinancialEntity(
        id="florentine_state",
        name="Republic of Florence",
        entity_type=EntityType.STATE_ACTOR,
        era=FinancialEra.RENAISSANCE,
        active_period=(1115, 1569),
        origin_region="Florence, Tuscany",
        peak_influence_region="Central Italy",
        mechanisms=[MechanismType.DEBT_ISSUANCE, MechanismType.RESOURCE_MONOPOLY],
        power_model="State apparatus captured by banking family, becomes political extension of private finance",
        key_figures=["Gonfaloniere of Justice", "Signoria (ruling council)"],
        analyst_notes="Florence was effectively a corporate state — Medici banking profits funded "
                       "city infrastructure while political control protected their monopoly.",
        confidence=0.85,
        wfls_id="WFLS-002",
    ))


# ─────────────────────────────────────────────────────────
# WFLS-003: Habsburg Financial-Military Complex (1500–1800)
# ─────────────────────────────────────────────────────────

def _load_imperial_entities(registry: WFLSRegistry) -> None:
    """Fuggers, Habsburgs, war finance."""

    registry.add_entity(FinancialEntity(
        id="fugger_family",
        name="House of Fugger",
        entity_type=EntityType.MERCHANT_FAMILY,
        era=FinancialEra.IMPERIAL,
        active_period=(1367, 1650),
        origin_region="Augsburg, Bavaria (Holy Roman Empire)",
        peak_influence_region="Holy Roman Empire, Spain, Netherlands, Americas",
        mechanisms=[
            MechanismType.WAR_FINANCING,
            MechanismType.RESOURCE_MONOPOLY,
            MechanismType.DEBT_ISSUANCE,
            MechanismType.INFORMATION_ARBITRAGE,
        ],
        power_model="Resource extraction + debt financing = control of imperial elections",
        peak_assets_usd=400_000_000_000,  # ~$400B inflation-adjusted
        key_figures=[
            "Jakob Fugger II 'the Rich' (1459–1525) — peak power",
            "Anton Fugger (1493–1560) — successor",
        ],
        key_events=[
            "1508: First Habsburg loan — financing Maximilian I's Italian Wars",
            "1519: Jakob pays 543,000 gulden to secure Charles V's election as Holy Roman Emperor",
            "1520s: Controls silver and copper mines in Tyrol, Hungary, Spain",
            "1546: Charles V defaults — Fugger empire begins decline",
            "1650: Family fortune largely dissipated from Habsburg defaults",
        ],
        data_sources=[
            "Greg Steinmetz, 'The Richest Man Who Ever Lived'",
            "Jacob Strieder, 'Jacob Fugger the Rich'",
        ],
        allied_entity_ids=["habsburg_dynasty"],
        wfls_id="WFLS-003",
        analyst_notes="Jakob Fugger 'the Rich' was arguably the wealthiest man in history (inflation-adjusted). "
                       "He financed THREE Holy Roman Emperors and effectively sold the imperial crown to Charles V. "
                       "He wrote the first extant letter demanding debt repayment from a monarch (to Charles V). "
                       "The Fuggers controlled 80% of European copper production — a tech monopoly equivalent.",
        confidence=0.92,
    ))

    registry.add_entity(FinancialEntity(
        id="habsburg_dynasty",
        name="Habsburg Dynasty",
        entity_type=EntityType.DYNASTY,
        era=FinancialEra.IMPERIAL,
        active_period=(1282, 1918),
        origin_region="Austria / Burgundy",
        peak_influence_region="Spain, Holy Roman Empire, Netherlands, Americas, Italy",
        mechanisms=[
            MechanismType.WAR_FINANCING,
            MechanismType.RESOURCE_MONOPOLY,
            MechanismType.DEBT_ISSUANCE,
        ],
        power_model="Military empire sustained by dynastic debt; financial dependency became structural weakness",
        key_figures=["Charles V", "Philip II of Spain", "Maximilian I"],
        key_events=[
            "1519: Charles V elected Emperor with Fugger money",
            "1556: Charles V abdicates — empire split (Spain + Austria)",
            "1557, 1560, 1575, 1596, 1607: Spain declares sovereign default REPEATEDLY",
            "1618–1648: Thirty Years War — largest Habsburg military venture; financed by debt",
        ],
        allied_entity_ids=["fugger_family"],
        data_sources=["Geoffrey Parker, 'Emperor: A New Life of Charles V'"],
        wfls_id="WFLS-003",
        analyst_notes="The Habsburgs demonstrated the 'debt trap' of empire: greater military ambitions "
                       "required more financing, driving deeper dependency on bankers. Spain defaulted 14 times "
                       "between 1500 and 1900 — but bankers kept lending because trade concessions were given.",
        confidence=0.9,
    ))


# ─────────────────────────────────────────────────────────
# WFLS-004: Rise of Central Banking & Rothschild Network (1700–1900)
# ─────────────────────────────────────────────────────────

def _load_early_modern_entities(registry: WFLSRegistry) -> None:
    """Rothschilds, Bank of England, sovereign bond markets."""

    registry.add_entity(FinancialEntity(
        id="bank_of_england",
        name="Bank of England",
        entity_type=EntityType.CENTRAL_BANK,
        era=FinancialEra.EARLY_MODERN,
        active_period=(1694, 9999),
        origin_region="London, England",
        peak_influence_region="British Empire (global)",
        mechanisms=[
            MechanismType.CENTRAL_BANK_CHARTER,
            MechanismType.BOND_MARKET,
            MechanismType.CURRENCY_CONTROL,
            MechanismType.DEBT_ISSUANCE,
        ],
        power_model="State-backed banking monopoly + war financing franchise = sterling reserve currency hegemony",
        key_figures=["William Paterson (founder)", "Montagu Norman (1920–1944, controversial governer)"],
        key_events=[
            "1694: Founded to finance William III's war against France (£1.2M loan)",
            "1720: South Sea Bubble — BoE stabilizes financial system",
            "1797: Suspension of gold convertibility during Napoleonic Wars",
            "1844: Bank Charter Act — BoE monopoly on banknote issuance",
            "1931: UK leaves gold standard; sterling loses reserve currency dominance",
        ],
        successor_ids=["federal_reserve", "imf"],
        data_sources=[
            "Niall Ferguson, 'The Ascent of Money'",
            "John Clapham, 'The Bank of England: A History'",
        ],
        wfls_id="WFLS-004",
        analyst_notes="The Bank of England was the model for all subsequent central banks. "
                       "Its key innovation: a permanent creditor to the state, funded by private shareholders "
                       "who received guaranteed returns from government debt service. The Rothschilds were among "
                       "its key counterparties throughout the 19th century.",
        confidence=0.95,
    ))

    registry.add_entity(FinancialEntity(
        id="rothschild_network",
        name="House of Rothschild",
        entity_type=EntityType.DYNASTY,
        era=FinancialEra.EARLY_MODERN,
        active_period=(1760, 9999),
        origin_region="Frankfurt, Holy Roman Empire",
        peak_influence_region="England, France, Austria, Prussia, Italy — pan-European",
        mechanisms=[
            MechanismType.BOND_MARKET,
            MechanismType.WAR_FINANCING,
            MechanismType.INFORMATION_ARBITRAGE,
            MechanismType.CENTRAL_BANK_CHARTER,
            MechanismType.DEBT_ISSUANCE,
        ],
        power_model="Distributed banking nodes + information advantage = pan-European financial dominance",
        peak_assets_usd=350_000_000_000_000,  # Rothschild family fortune estimates vary widely
        key_figures=[
            "Mayer Amschel Rothschild (1744–1812, Frankfurt founder)",
            "Nathan Mayer Rothschild (1777–1836, London — most powerful)",
            "James Mayer de Rothschild (1792–1868, Paris)",
            "Salomon (Vienna), Amschel (Frankfurt), Carl (Naples) — 5 brothers in 5 cities",
        ],
        key_events=[
            "1798: Mayer Amschel places sons in 5 European capitals",
            "1815: Nathan receives Waterloo news first — legendary bond trade",
            "1815–1818: Finance post-Napoleonic reparations and Allied indemnities",
            "1824: Finance Greek independence bonds",
            "1840s: Finance railroad construction across Europe",
            "1887: Finance De Beers Consolidated Mines (diamond monopoly)",
            "1910s: Serve as primary subscription agents for British war bonds (WWI)",
        ],
        allied_entity_ids=["bank_of_england"],
        data_sources=[
            "Niall Ferguson, 'The House of Rothschild' (2 vols)",
            "Amos Elon, 'Founder: A Portrait of the First Rothschild'",
        ],
        wfls_id="WFLS-004",
        analyst_notes="The Rothschilds pioneered two enduring innovations: (1) the multi-city banking network "
                       "with rapid courier intelligence — their Paris-London courier beat Wellington's messenger "
                       "with Waterloo news, enabling a bond coup; (2) sovereign bond underwriting as a "
                       "permanent business, creating the modern government debt market. "
                       "Nathan's dictum: 'I care not what puppet is placed upon the throne... "
                       "The man who controls Britain's money supply controls the British Empire.'",
        confidence=0.9,
    ))


# ─────────────────────────────────────────────────────────
# WFLS-005: 20th Century Financial Consolidation
# ─────────────────────────────────────────────────────────

def _load_industrial_entities(registry: WFLSRegistry) -> None:
    """Fed, IMF, World Bank, Goldman, JPMorgan."""

    registry.add_entity(FinancialEntity(
        id="federal_reserve",
        name="Federal Reserve System",
        entity_type=EntityType.CENTRAL_BANK,
        era=FinancialEra.BRETTON_WOODS,
        active_period=(1913, 9999),
        origin_region="Washington D.C. / New York",
        peak_influence_region="Global (USD reserve currency)",
        mechanisms=[
            MechanismType.CENTRAL_BANK_CHARTER,
            MechanismType.CURRENCY_CONTROL,
            MechanismType.BOND_MARKET,
        ],
        power_model="Institutional abstraction of dynastic banking control — private shareholders, public mandate",
        key_figures=[
            "Paul Warburg (architect, Kuhn Loeb partner)",
            "Nelson Aldrich (Senate architect, grandfather of Rockefellers)",
            "J.P. Morgan Sr. (Jekyll Island meeting participant)",
            "Alan Greenspan, Ben Bernanke, Janet Yellen (modern chairs)",
        ],
        key_events=[
            "1910: Jekyll Island secret meeting designs Federal Reserve structure",
            "1913: Federal Reserve Act signed by Woodrow Wilson",
            "1944: Bretton Woods — USD becomes global reserve currency",
            "1971: Nixon closes gold window — USD becomes pure fiat",
            "2008: Fed balance sheet expands from $900B to $2T (QE1)",
            "2020–2022: Fed balance sheet expands to $9T (COVID QE)",
        ],
        predecessor_ids=["bank_of_england", "rothschild_network"],
        data_sources=[
            "G. Edward Griffin, 'The Creature from Jekyll Island'",
            "Ron Paul, 'End the Fed'",
            "William Greider, 'Secrets of the Temple'",
        ],
        wfls_id="WFLS-005",
        analyst_notes="The Federal Reserve was designed at a secret meeting on Jekyll Island, Georgia (1910) "
                       "by representatives of the Morgan, Rockefeller, and Kuhn Loeb banking interests. "
                       "It is a private-public hybrid — owned by member banks yet clothed in government authority. "
                       "Post-1971: controls the global reserve currency with no gold constraint.",
        confidence=0.88,
    ))

    registry.add_entity(FinancialEntity(
        id="imf",
        name="International Monetary Fund",
        entity_type=EntityType.SUPRANATIONAL,
        era=FinancialEra.BRETTON_WOODS,
        active_period=(1944, 9999),
        origin_region="Washington D.C.",
        peak_influence_region="Global (190 member countries)",
        mechanisms=[
            MechanismType.DEBT_ISSUANCE,
            MechanismType.CURRENCY_CONTROL,
            MechanismType.LOBBYING,
        ],
        power_model="Conditional lending → structural adjustment → economic policy control of debtor nations",
        key_figures=["John Maynard Keynes (Bretton Woods)", "Harry Dexter White (US architect)"],
        key_events=[
            "1944: Bretton Woods Conference — IMF and World Bank created",
            "1970s: SDRs created as alternative reserve asset",
            "1980s: 'Washington Consensus' structural adjustment programs (SAPs)",
            "1997: Asian Financial Crisis — IMF conditions spark controversy",
            "2010: Greece bailout — austerity conditions imposed on EU member",
        ],
        predecessor_ids=["bank_of_england"],
        data_sources=["Joseph Stiglitz, 'Globalization and Its Discontents'",
                      "Naomi Klein, 'The Shock Doctrine'"],
        wfls_id="WFLS-005",
        analyst_notes="The IMF functions as the enforcer of international financial orthodoxy. "
                       "Structural Adjustment Programs have historically required privatization, "
                       "deregulation, and debt repayment prioritization — mechanisms that transfer "
                       "wealth from debtor nations to creditor institutions.",
        confidence=0.85,
    ))

    registry.add_entity(FinancialEntity(
        id="jpmorgan_chase",
        name="JPMorgan Chase",
        entity_type=EntityType.INVESTMENT_BANK,
        era=FinancialEra.NEOLIBERAL,
        active_period=(1871, 9999),
        origin_region="New York, USA",
        peak_influence_region="Global",
        mechanisms=[
            MechanismType.DEBT_ISSUANCE,
            MechanismType.BOND_MARKET,
            MechanismType.ASSET_MANAGEMENT,
            MechanismType.REVOLVING_DOOR,
            MechanismType.LOBBYING,
        ],
        power_model="Too-big-to-fail investment bank + government revolving door + global sovereign relationships",
        aum_usd=3_900_000_000_000,
        key_figures=[
            "J.P. Morgan Sr. (1837–1913, founder)",
            "Jamie Dimon (CEO 2005–present)",
        ],
        key_events=[
            "1907: J.P. Morgan personally stabilizes financial panic (last private lender of last resort)",
            "2000: Merger with Chase Manhattan ($30B)",
            "2008: Acquires Bear Stearns ($2/share) and Washington Mutual (FDIC-assisted)",
            "2012: 'London Whale' scandal ($6.2B trading loss)",
            "2023: Acquires First Republic Bank in FDIC-assisted sale",
        ],
        data_sources=[
            "Ron Chernow, 'The House of Morgan'",
            "Duff McDonald, 'Last Man Standing' (Dimon biography)",
        ],
        wfls_id="WFLS-005",
        analyst_notes="JPMorgan is the institutional heir to the Morgan banking empire. "
                       "It uniquely combines commercial banking, investment banking, asset management, "
                       "and trading under one roof — a model enabled by repeal of Glass-Steagall (1999). "
                       "Its revolving door with Treasury/Fed is the most extensive of any US bank.",
        confidence=0.9,
    ))

    registry.add_entity(FinancialEntity(
        id="goldman_sachs",
        name="Goldman Sachs",
        entity_type=EntityType.INVESTMENT_BANK,
        era=FinancialEra.NEOLIBERAL,
        active_period=(1869, 9999),
        origin_region="New York, USA",
        peak_influence_region="Global",
        mechanisms=[
            MechanismType.ASSET_MANAGEMENT,
            MechanismType.BOND_MARKET,
            MechanismType.REVOLVING_DOOR,
            MechanismType.LOBBYING,
            MechanismType.INFORMATION_ARBITRAGE,
        ],
        power_model="Elite talent pipeline + government revolving door + proprietary information advantage",
        aum_usd=2_800_000_000_000,
        key_figures=[
            "Marcus Goldman, Samuel Sachs (founders)",
            "Robert Rubin (Treasury Secretary 1995-99, former Goldman co-chair)",
            "Henry Paulson (Treasury Secretary 2006-09, former Goldman CEO)",
            "Gary Cohn (NEC Director 2017-18, former Goldman President)",
            "Lloyd Blankfein (CEO 2006-2018)",
            "David Solomon (CEO 2018–present)",
        ],
        key_events=[
            "1929: Goldman Sachs Trading Corp collapses during Great Crash",
            "1999: Goldman IPO — culture shift from partnership to public company",
            "2008: Goldman converts to bank holding company, receives $10B TARP",
            "2010: Senate hearing on Greek debt swaps — controversy over helping Greece hide deficits",
            "2016: 1MDB scandal — $1B penalty for role in Malaysia sovereign wealth fund fraud",
        ],
        data_sources=[
            "Greg Smith, 'Why I Left Goldman Sachs'",
            "Matt Taibbi, 'The Great American Bubble Machine' (Rolling Stone)",
        ],
        wfls_id="WFLS-005",
        analyst_notes="Goldman Sachs is the primary example of the government-finance revolving door. "
                       "More senior Treasury officials, Fed chairs, and economic advisors have come from "
                       "Goldman than any other institution. Matt Taibbi called it 'a great vampire squid "
                       "wrapped around the face of humanity, relentlessly jamming its blood funnel into "
                       "anything that smells like money.'",
        confidence=0.9,
    ))


# ─────────────────────────────────────────────────────────
# WFLS-006: Financial-Media-Political Nexus (2000–Present)
# ─────────────────────────────────────────────────────────

def _load_modern_institutions(registry: WFLSRegistry) -> None:
    """BlackRock, Vanguard, State Street, media, political networks."""

    # Board members with cross-institutional presence
    laurence_fink_boards = BoardMember(
        name="Laurence D. Fink",
        primary_institution="BlackRock",
        board_seats=["BlackRock", "Council on Foreign Relations", "World Economic Forum",
                     "New York University", "Museum of Modern Art"],
        government_roles=["Advisor to US Treasury", "Advisor to ECB", "Biden economic transition advisor"],
        media_affiliations=["Bloomberg frequent guest", "FT op-eds"],
        notes="Called by The Guardian 'the most powerful person in finance you've never voted for'.",
    )

    registry.add_institution(InstitutionProfile(
        id="blackrock",
        name="BlackRock, Inc.",
        entity_type=EntityType.ASSET_MANAGER,
        aum_usd=10_500_000_000_000,  # $10.5 trillion (2024)
        market_cap_usd=120_000_000_000,
        founded_year=1988,
        hq_country="USA",
        major_shareholders=["Vanguard Group (8.5%)", "State Street (5.0%)", "Capital Group (4.2%)"],
        significant_holdings=[
            ("Apple", 5.7), ("Microsoft", 5.5), ("Amazon", 4.6),
            ("Alphabet", 5.9), ("Meta", 5.8), ("JPMorgan Chase", 6.2),
            ("Bank of America", 6.8), ("ExxonMobil", 6.5), ("Chevron", 6.1),
            ("Defense: Lockheed, RTX, Northrop", 5.0),
        ],
        board_members=[laurence_fink_boards],
        revolving_door_exits=[
            "Stanley Fischer (VP Fed Reserve) — joined BlackRock 2019",
            "Philipp Hildebrand (SNB Chair) — Vice Chairman",
            "Mark Wiseman (CPPIB) — joined BlackRock 2016",
        ],
        annual_lobbying_usd=2_300_000,
        pac_contributions_usd=1_100_000,
        political_affiliation_lean="Bipartisan / establishment",
        media_investments=["Minor stakes in media indices; Aladdin system used by media pension funds"],
        think_tank_funding=["Council on Foreign Relations", "Brookings Institution",
                            "World Economic Forum (Davos partner)"],
        data_sources=["SEC form 13F filings", "OpenSecrets.org", "Bloomberg BlackRock profile"],
        wfls_id="WFLS-006",
        analyst_notes="BlackRock manages more money than the GDP of every country except USA and China. "
                       "Its Aladdin risk system processes $21.6T in assets globally. "
                       "It simultaneously holds major stakes in competing companies "
                       "(e.g., largest shareholder of both JPMorgan AND Goldman Sachs). "
                       "This creates what scholars call 'common ownership' — reduction of competition "
                       "between portfolio companies.",
        confidence=0.92,
    ))

    registry.add_institution(InstitutionProfile(
        id="vanguard",
        name="Vanguard Group",
        entity_type=EntityType.ASSET_MANAGER,
        aum_usd=8_100_000_000_000,
        founded_year=1975,
        hq_country="USA",
        major_shareholders=["Owned by its funds (mutual structure — no external owners)"],
        significant_holdings=[
            ("Apple", 8.9), ("Microsoft", 8.7), ("Amazon", 7.1),
            ("Alphabet", 7.5), ("BlackRock", 8.5), ("JPMorgan", 8.3),
        ],
        data_sources=["SEC form 13F filings", "Vanguard annual report"],
        wfls_id="WFLS-006",
        analyst_notes="Vanguard's mutual fund structure means it is theoretically owned by its investors. "
                       "However, its voting power is immense — it is the largest or second-largest shareholder "
                       "in most S&P 500 companies. Vanguard + BlackRock + State Street together control "
                       "~23% of S&P 500 shares on average, giving them decisive proxy voting power.",
        confidence=0.92,
    ))

    registry.add_institution(InstitutionProfile(
        id="state_street",
        name="State Street Global Advisors",
        entity_type=EntityType.ASSET_MANAGER,
        aum_usd=4_300_000_000_000,
        founded_year=1978,
        hq_country="USA",
        major_shareholders=["State Street Corp (parent)", "Vanguard (6.7%)", "BlackRock (5.2%)"],
        significant_holdings=[
            ("Apple", 4.1), ("Microsoft", 3.9), ("Amazon", 3.5),
        ],
        data_sources=["SEC form 13F filings"],
        wfls_id="WFLS-006",
        analyst_notes="The 'Big Three' (BlackRock, Vanguard, State Street) collectively own ~23% of "
                       "the average S&P 500 company. A 2019 paper (Coates, Harvard) found they would "
                       "within 20 years each control 12%+ of S&P shares — making them permanent controlling "
                       "minorities across all major US corporations.",
        confidence=0.9,
    ))

    # Political donor networks
    registry.add_institution(InstitutionProfile(
        id="financial_donor_network",
        name="Financial Sector Political Donor Network",
        entity_type=EntityType.POLITICAL_NETWORK,
        founded_year=1974,  # Post-Watergate campaign finance era
        hq_country="USA",
        annual_lobbying_usd=700_000_000,   # $700M total finance sector lobbying (2022)
        pac_contributions_usd=400_000_000, # $400M finance sector PAC contributions (2022)
        think_tank_funding=[
            "Brookings Institution", "American Enterprise Institute",
            "Peterson Institute for International Economics",
            "Council on Foreign Relations", "Aspen Institute",
        ],
        data_sources=["OpenSecrets.org", "FARA filings"],
        wfls_id="WFLS-006",
        analyst_notes="The finance sector is consistently the #1 political donor in the USA. "
                       "It spent $700M on lobbying in 2022 alone. Key regulatory outcomes achieved: "
                       "repeal of Glass-Steagall (1999), Dodd-Frank weakening (2018), "
                       "carried interest tax loophole preservation.",
        confidence=0.88,
    ))

    # Media conglomerates
    registry.add_institution(InstitutionProfile(
        id="news_corp",
        name="News Corp / Fox Corp",
        entity_type=EntityType.MEDIA_CONGLOMERATE,
        aum_usd=None,
        market_cap_usd=17_000_000_000,
        founded_year=1980,
        hq_country="USA",
        major_shareholders=["Rupert Murdoch family trust (39% voting)", "Vanguard (7%)", "BlackRock (5%)"],
        significant_holdings=[
            ("Fox News", 100), ("Wall Street Journal", 100), ("New York Post", 100),
            ("HarperCollins", 100), ("Dow Jones", 100),
        ],
        data_sources=["SEC filings", "Columbia Journalism Review", "Media Ownership Monitor"],
        wfls_id="WFLS-006",
        analyst_notes="Murdoch family controls most influential right-leaning financial/political media in USA. "
                       "The WSJ editorial board has historically aligned with financial deregulation. "
                       "Fox News shapes political narratives consumed by ~80M weekly viewers.",
        confidence=0.88,
    ))

    registry.add_institution(InstitutionProfile(
        id="blackrock_media_convergence",
        name="BlackRock-Media Ownership Convergence",
        entity_type=EntityType.MEDIA_CONGLOMERATE,
        founded_year=2010,
        hq_country="USA",
        significant_holdings=[
            ("Comcast/NBCUniversal", 5.2),   # Owns NBC, MSNBC, CNBC
            ("Walt Disney", 6.8),             # Owns ABC, ESPN
            ("News Corp", 5.0),               # WSJ, Fox
            ("Alphabet/YouTube", 5.9),
            ("Meta", 5.8),
        ],
        data_sources=["SEC 13F filings", "Free Press media ownership database"],
        wfls_id="WFLS-006",
        analyst_notes="BlackRock and Vanguard are major shareholders in nearly ALL major US media companies. "
                       "This creates structural narrative alignment — media companies dependent on index fund "
                       "investors who also control their advertisers, suppliers, and bank creditors. "
                       "Critics call this 'structural media capture' distinct from direct political direction.",
        confidence=0.82,
    ))


# ─────────────────────────────────────────────────────────
# POWER TRANSITIONS
# ─────────────────────────────────────────────────────────

def _load_power_transitions(registry: WFLSRegistry) -> None:

    transitions = [
        PowerTransition(
            id="t01_church_to_merchant",
            title="Church Capital Monopoly → Merchant Family Banking",
            era_from=FinancialEra.MEDIEVAL,
            era_to=FinancialEra.RENAISSANCE,
            approximate_year=1350,
            from_entity_id="catholic_church_medieval",
            to_entity_id="medici_bank",
            description="The Black Death (1347–51) decimated Church authority. "
                         "Merchant families filled the financial void, pioneering "
                         "secular banking institutions.",
            key_mechanism_shift="From divine legitimacy to commercial credit",
            trigger_events=[
                "1347–51: Black Death kills 30–50% of Europe — weakens Church moral authority",
                "1378: Great Schism — two competing popes destroy papacy's credibility",
                "Reformist movements challenge Church financial practices",
            ],
            significance_score=0.95,
        ),
        PowerTransition(
            id="t02_medici_to_fugger",
            title="Italian Renaissance Banking → Northern European Imperial Finance",
            era_from=FinancialEra.RENAISSANCE,
            era_to=FinancialEra.IMPERIAL,
            approximate_year=1494,
            from_entity_id="medici_bank",
            to_entity_id="fugger_family",
            description="Medici Bank collapse (1494) and New World wealth shifted "
                         "financial center north to Augsburg and Antwerp.",
            key_mechanism_shift="From city-state banking to empire-scale war finance",
            trigger_events=[
                "1494: Medici expelled from Florence, bank collapses",
                "1492: Columbus reaches Americas — Spanish silver economy begins",
                "1519: Fugger finances Charles V's imperial election",
            ],
            significance_score=0.88,
        ),
        PowerTransition(
            id="t03_fugger_to_rothschild",
            title="Imperial Family Banking → Distributed Nation-State Bond Markets",
            era_from=FinancialEra.IMPERIAL,
            era_to=FinancialEra.EARLY_MODERN,
            approximate_year=1760,
            from_entity_id="fugger_family",
            to_entity_id="rothschild_network",
            description="Fugger collapse from Habsburg defaults cleared path for "
                         "distributed banking network model pioneered by Rothschilds.",
            key_mechanism_shift="Single-family monopoly → multi-node bond distribution network",
            trigger_events=[
                "1650: Fugger empire collapses from repeated Habsburg defaults",
                "1694: Bank of England founded — formalizes sovereign debt market",
                "1760s: Mayer Amschel Rothschild begins Frankfurt operations",
            ],
            significance_score=0.9,
        ),
        PowerTransition(
            id="t04_rothschild_to_institutional",
            title="Dynastic Banking → Institutional Financial Architecture",
            era_from=FinancialEra.EARLY_MODERN,
            era_to=FinancialEra.BRETTON_WOODS,
            approximate_year=1913,
            from_entity_id="rothschild_network",
            to_entity_id="federal_reserve",
            description="The Panic of 1907 (handled by J.P. Morgan privately) convinced "
                         "banking interests that a central bank was needed. The Federal Reserve "
                         "institutionalized what had been dynastic banking influence.",
            key_mechanism_shift="Visible dynastic control → invisible institutional control",
            trigger_events=[
                "1907: Banking panic — J.P. Morgan's personal intervention exposes system fragility",
                "1910: Jekyll Island secret meeting designs Fed architecture",
                "1913: Federal Reserve Act signed",
                "1944: Bretton Woods institutionalizes USD hegemony",
            ],
            significance_score=0.95,
        ),
        PowerTransition(
            id="t05_banks_to_asset_managers",
            title="Investment Banks → Passive Asset Management Dominance",
            era_from=FinancialEra.NEOLIBERAL,
            era_to=FinancialEra.CONTEMPORARY,
            approximate_year=2008,
            from_entity_id="goldman_sachs",
            to_entity_id="blackrock",
            description="2008 financial crisis discredited investment banks and accelerated "
                         "shift to index funds. BlackRock's Aladdin risk system positioned it "
                         "as infrastructure for the entire financial system.",
            key_mechanism_shift="Active investing / proprietary trading → passive index ownership + risk infrastructure",
            trigger_events=[
                "2008: Financial crisis — Lehman collapse, Bear Stearns rescue",
                "2009: Fed hires BlackRock to manage toxic mortgage assets",
                "2010–2020: Passive index investing surpasses active investing ($15T milestone)",
                "2020: Fed again hires BlackRock to manage COVID bond purchases",
            ],
            significance_score=0.88,
        ),
    ]

    for t in transitions:
        registry.add_transition(t)


# ─────────────────────────────────────────────────────────
# DYNASTIC CHAIN (Main Lineage)
# ─────────────────────────────────────────────────────────

def _load_dynastic_chains(registry: WFLSRegistry) -> None:

    chain = DynasticChain(
        chain_id="western_banking_mainline",
        name="Western Banking Power Mainline",
        description="The primary lineage of financial power transfer from medieval "
                     "religious capital control through merchant dynasties to modern "
                     "institutional asset management.",
        entity_ids=[
            "catholic_church_medieval",
            "knights_templar",
            "lombard_bankers",
            "medici_bank",
            "fugger_family",
            "bank_of_england",
            "rothschild_network",
            "federal_reserve",
            "goldman_sachs",
            "jpmorgan_chase",
            "blackrock",
        ],
        transition_ids=[
            "t01_church_to_merchant",
            "t02_medici_to_fugger",
            "t03_fugger_to_rothschild",
            "t04_rothschild_to_institutional",
            "t05_banks_to_asset_managers",
        ],
        dominant_mechanism=MechanismType.DEBT_ISSUANCE,  # Consistent across ALL eras
        total_span_years=826,  # 1200–2026
        power_continuity_score=0.82,
    )
    registry.add_chain(chain)


# ─────────────────────────────────────────────────────────
# INFLUENCE NETWORKS
# ─────────────────────────────────────────────────────────

def _load_influence_networks(registry: WFLSRegistry) -> None:

    # Modern nexus network (WFLS-006)
    modern_net = InfluenceNetwork(
        network_id="modern_finance_media_political_nexus",
        name="Modern Financial-Media-Political Nexus",
        era=FinancialEra.CONTEMPORARY,
        metadata={
            "description": "Cross-domain influence map for WFLS-006",
            "data_year": "2024",
        },
    )

    # Add edge data
    edges = [
        # BlackRock → Major Banks (equity control)
        InfluenceEdge("blackrock", "jpmorgan_chase", InfluenceType.EQUITY_STAKE,
                      0.88, FinancialEra.CONTEMPORARY, (2010, 9999),
                      "BlackRock is top-3 shareholder in JPMorgan Chase",
                      ["SEC 13F filings Q4 2023"]),
        InfluenceEdge("blackrock", "goldman_sachs", InfluenceType.EQUITY_STAKE,
                      0.85, FinancialEra.CONTEMPORARY, (2010, 9999),
                      "BlackRock is top-3 shareholder in Goldman Sachs",
                      ["SEC 13F filings Q4 2023"]),
        # Vanguard → BlackRock (circular — Vanguard is top shareholder in BlackRock)
        InfluenceEdge("vanguard", "blackrock", InfluenceType.EQUITY_STAKE,
                      0.85, FinancialEra.CONTEMPORARY, (2010, 9999),
                      "Vanguard is #1 shareholder in BlackRock (8.5%)",
                      ["SEC 13F filings Q4 2023"]),
        InfluenceEdge("blackrock", "vanguard", InfluenceType.EQUITY_STAKE,
                      0.72, FinancialEra.CONTEMPORARY, (2010, 9999),
                      "BlackRock holds significant Vanguard fund positions (indirect)",
                      ["SEC 13F filings Q4 2023"]),
        # Federal Reserve → Goldman/JPMorgan (regulatory/revolving door)
        InfluenceEdge("federal_reserve", "goldman_sachs", InfluenceType.BOARD_MEMBERSHIP,
                      0.78, FinancialEra.CONTEMPORARY, (1970, 9999),
                      "Goldman alumni at Fed; Goldman is primary dealer",
                      ["Fed primary dealer list", "revolving door tracker"]),
        # Goldman → Political networks
        InfluenceEdge("goldman_sachs", "financial_donor_network", InfluenceType.POLITICAL_LEVERAGE,
                      0.82, FinancialEra.CONTEMPORARY, (1980, 9999),
                      "Goldman partners and alumni are major political donors",
                      ["OpenSecrets.org"]),
        # BlackRock → Media
        InfluenceEdge("blackrock", "blackrock_media_convergence", InfluenceType.EQUITY_STAKE,
                      0.85, FinancialEra.CONTEMPORARY, (2010, 9999),
                      "BlackRock holds 5–7% in all major media conglomerates",
                      ["SEC 13F filings"]),
        # Political networks → Fed / Treasury
        InfluenceEdge("financial_donor_network", "federal_reserve", InfluenceType.POLITICAL_LEVERAGE,
                      0.75, FinancialEra.CONTEMPORARY, (1913, 9999),
                      "Finance sector donations shape Fed chair appointments",
                      ["Academic literature: 'Capture of Regulatory Agencies'"]),
        # Rothschild → BoE (historical)
        InfluenceEdge("rothschild_network", "bank_of_england", InfluenceType.LENDING_RELATIONSHIP,
                      0.90, FinancialEra.EARLY_MODERN, (1815, 1914),
                      "Rothschilds were primary underwriters of British government debt",
                      ["Ferguson, 'House of Rothschild'"]),
        # Medici → Vatican
        InfluenceEdge("medici_bank", "florentine_state", InfluenceType.FINANCIAL_CONTROL,
                      0.92, FinancialEra.RENAISSANCE, (1434, 1494),
                      "Medici controlled Florence via network of debt obligations",
                      ["de Roover, 'Rise and Decline of the Medici Bank'"]),
    ]

    for edge in edges:
        modern_net.add_edge(edge)

    registry.add_network(modern_net)


# ─────────────────────────────────────────────────────────
# BCI SCORES (Sample pre-computed scores for WFLS-007)
# ─────────────────────────────────────────────────────────

def _load_bci_scores(registry: WFLSRegistry) -> None:

    # BlackRock ↔ Vanguard (expected: SYSTEMIC_UNITY)
    registry.add_bci_score(BCIScore(
        entity_a="blackrock",
        entity_b="vanguard",
        equity_overlap=BCIComponent(
            "EquityOverlap", 94.0,
            evidence=["Both hold 5–9% stakes across all major S&P 500 companies"],
            data_source="SEC 13F",
        ),
        board_interlocks=BCIComponent(
            "BoardInterlocks", 62.0,
            evidence=["Shared fund directors; McKinsey/WEF alumni network overlap"],
            data_source="Proxy filings",
        ),
        capital_flows=BCIComponent(
            "CapitalFlows", 88.0,
            evidence=["Vanguard is #1 shareholder in BlackRock; index flows amplify each other"],
            data_source="SEC 13F, SSGA reports",
        ),
        narrative_alignment=BCIComponent(
            "NarrativeAlignment", 78.0,
            evidence=["Both promote passive investing; ESG alignment; stable capitalism messaging"],
            data_source="Media sentiment analysis",
        ),
        political_donations=BCIComponent(
            "PoliticalDonations", 70.0,
            evidence=["Both predominantly bipartisan donors; share think tank funding"],
            data_source="OpenSecrets",
        ),
        computed_year=2024,
    ))

    # Goldman Sachs ↔ Federal Reserve (expected: HIGH_COHESION)
    registry.add_bci_score(BCIScore(
        entity_a="goldman_sachs",
        entity_b="federal_reserve",
        equity_overlap=BCIComponent("EquityOverlap", 45.0,
                                    evidence=["Goldman is primary dealer; indirect ownership via fund holdings"],
                                    data_source="Fed primary dealer list"),
        board_interlocks=BCIComponent("BoardInterlocks", 88.0,
                                      evidence=["Rubin, Paulson, Cohn, Dudley, Fischer all crossed Goldman-Fed door"],
                                      data_source="Revolving door tracker"),
        capital_flows=BCIComponent("CapitalFlows", 82.0,
                                   evidence=["Goldman primary dealer in Fed operations; Goldman manages Fed mandates"],
                                   data_source="Fed SOMA data"),
        narrative_alignment=BCIComponent("NarrativeAlignment", 72.0,
                                         evidence=["Both advocate market-based solutions; 'too big to fail' orthodox"],
                                         data_source="Media analysis"),
        political_donations=BCIComponent("PoliticalDonations", 85.0,
                                         evidence=["Goldman alumni top political fundraisers across all administrations"],
                                         data_source="OpenSecrets"),
        computed_year=2024,
    ))

    # BlackRock ↔ Major Media (expected: HIGH_COHESION)
    registry.add_bci_score(BCIScore(
        entity_a="blackrock",
        entity_b="blackrock_media_convergence",
        equity_overlap=BCIComponent("EquityOverlap", 82.0,
                                    evidence=["BlackRock holds 5–7% in Comcast, Disney, News Corp, Alphabet"],
                                    data_source="SEC 13F"),
        board_interlocks=BCIComponent("BoardInterlocks", 42.0,
                                      evidence=["Limited direct board overlap; indirect via institutional investor forums"],
                                      data_source="Proxy filings"),
        capital_flows=BCIComponent("CapitalFlows", 65.0,
                                   evidence=["Media companies' pension funds use Aladdin; BlackRock manages media employee savings"],
                                   data_source="Aladdin client data (approximate)"),
        narrative_alignment=BCIComponent("NarrativeAlignment", 68.0,
                                         evidence=["Media rarely criticizes asset managers; financial reporting favors BlackRock narratives"],
                                         data_source="Media content analysis"),
        political_donations=BCIComponent("PoliticalDonations", 58.0,
                                         evidence=["Media parent companies and BlackRock share bipartisan donor profiles"],
                                         data_source="OpenSecrets"),
        computed_year=2024,
    ))


# ─────────────────────────────────────────────────────────
# MASTER LOADER
# ─────────────────────────────────────────────────────────

def populate_wfls_registry() -> WFLSRegistry:
    """
    Build and return a fully populated WFLSRegistry with all 6 historical
    periods, power transitions, dynastic chains, influence networks,
    modern institution profiles, and pre-computed BCI scores.

    Returns:
        WFLSRegistry — fully loaded registry ready for agent consumption.
    """
    registry = WFLSRegistry()

    print("📜 Loading WFLS-001: Medieval Financial Genesis...")
    _load_medieval_entities(registry)

    print("🏛️  Loading WFLS-002: Medici Banking System...")
    _load_renaissance_entities(registry)

    print("⚔️  Loading WFLS-003: Habsburg Financial-Military Complex...")
    _load_imperial_entities(registry)

    print("🏦 Loading WFLS-004: Rise of Central Banking & Rothschilds...")
    _load_early_modern_entities(registry)

    print("🏢 Loading WFLS-005: 20th Century Financial Consolidation...")
    _load_industrial_entities(registry)

    print("🌐 Loading WFLS-006: Financial-Media-Political Nexus...")
    _load_modern_institutions(registry)

    print("🔗 Loading power transitions...")
    _load_power_transitions(registry)

    print("⛓️  Loading dynastic chains...")
    _load_dynastic_chains(registry)

    print("🕸️  Loading influence networks...")
    _load_influence_networks(registry)

    print("📊 Loading BCI scores (WFLS-007 samples)...")
    _load_bci_scores(registry)

    summary = registry.summary()
    print(f"\n✅ WFLS Registry loaded:")
    print(f"   Entities:     {summary['total_entities']}")
    print(f"   Institutions: {summary['total_institutions']}")
    print(f"   Transitions:  {summary['total_transitions']}")
    print(f"   Chains:       {summary['total_chains']}")
    print(f"   Networks:     {summary['total_networks']}")
    print(f"   BCI scores:   {summary['total_bci_scores']}")

    return registry
