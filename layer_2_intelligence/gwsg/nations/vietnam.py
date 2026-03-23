"""
Vietnam Comprehensive Geopolitical Analysis System
===================================================

Complete multi-domain analysis framework for Vietnam covering:
- China rivalry and dependency paradox (trade partner + existential threat)
- South China Sea territorial disputes (Paracel/Spratly Islands, 90% EEZ claim)
- US rapprochement and strategic partnership evolution
- Communist market economy model (doi moi reforms since 1986)
- Vietnam War legacy and national resilience narrative
- ASEAN manufacturing hub (Samsung, Apple, Nike supply chains)
- Mekong Delta agriculture and climate vulnerability
- Overseas Vietnamese diaspora and remittances ($19B)

Based on extensive research and strategic analysis of Vietnam as ASEAN's
rising manufacturing powerhouse navigating China-US great power competition.

Key Strategic Dimensions:
- Population: 100M (#15 globally), median age 32, 70% urban by 2050
- Economy: $430B GDP, 6-7% growth, $4,300 per capita, manufacturing 25% GDP
- Trade: China 30% imports but US 30% exports (paradox navigation)
- Security: South China Sea 90% EEZ claim, Paracel/Spratly disputes, naval modernization
- Geopolitics: ASEAN member, US strategic partner (not ally), Quad Plus observer
- Manufacturing: Samsung 50% of exports, Apple/Nike/Intel relocation from China
- Climate: Mekong Delta sea level rise threatens 20M, rice production at risk
- Diaspora: 5M Vietnamese overseas, $19B remittances (4.4% GDP)

Framework: Veritaxis Nations Module
Version: 1.0.0
Status: Production Ready
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class VietnameseNarratives(Enum):
    """Core Vietnamese narrative frameworks."""
    THOUSAND_YEAR_CHINESE_RESISTANCE = "thousand_year_chinese_resistance"
    VIETNAM_WAR_VICTORY = "vietnam_war_victory"
    NATIONAL_INDEPENDENCE = "national_independence"
    DOI_MOI_MODERNIZATION = "doi_moi_modernization"
    ASEAN_INTEGRATION = "asean_integration"
    MANUFACTURING_POWERHOUSE = "manufacturing_powerhouse"
    SOUTH_CHINA_SEA_SOVEREIGNTY = "south_china_sea_sovereignty"
    NON_ALIGNMENT_TRADITION = "non_alignment_tradition"


class VietnameseStrategy(Enum):
    """Vietnamese strategic approaches."""
    HEDGING_STRATEGY = "hedging_strategy"
    CHINA_CONTAINMENT = "china_containment"
    US_ENGAGEMENT = "us_engagement"
    ASEAN_CENTRALITY = "asean_centrality"
    MANUFACTURING_DIVERSIFICATION = "manufacturing_diversification"
    MARITIME_ASSERTION = "maritime_assertion"
    ECONOMIC_REFORM = "economic_reform"
    DIASPORA_LEVERAGE = "diaspora_leverage"


@dataclass
class VietnameseStrategicEnvironment:
    """Vietnamese strategic environment assessment."""
    
    # Demographics and Society
    population: int = 100_000_000  # ~100M (#15 globally)
    population_growth_rate: float = 0.009  # 0.9% annual (slowing)
    median_age: float = 32.0  # Aging rapidly (was 20 in 2000)
    urbanization_rate: float = 0.38  # 38% urban (70% by 2050 projected)
    literacy_rate: float = 0.95  # 95% literacy
    life_expectancy: float = 75.0  # 75 years
    
    # Economy
    gdp_usd: int = 430_000_000_000  # $430B GDP
    gdp_per_capita: int = 4300  # $4,300 per capita
    gdp_growth_rate: float = 0.065  # 6.5% average (pre-COVID 7%)
    manufacturing_gdp_percentage: float = 0.25  # 25% of GDP
    agriculture_gdp_percentage: float = 0.12  # 12% of GDP (declining)
    services_gdp_percentage: float = 0.42  # 42% of GDP
    fdi_annual_usd: int = 20_000_000_000  # $20B annual FDI
    
    # Trade Relations
    trade_volume_usd: int = 700_000_000_000  # $700B total trade
    china_import_percentage: float = 0.30  # 30% imports from China
    china_export_percentage: float = 0.16  # 16% exports to China
    us_export_percentage: float = 0.30  # 30% exports to US (largest market)
    eu_export_percentage: float = 0.15  # 15% exports to EU
    trade_surplus_usd: int = 20_000_000_000  # $20B trade surplus
    
    # Manufacturing
    samsung_export_percentage: float = 0.50  # 50% of exports (phones, electronics)
    electronics_export_percentage: float = 0.40  # 40% of exports
    textiles_export_percentage: float = 0.15  # 15% of exports
    foreign_manufacturing_percentage: float = 0.70  # 70% of manufacturing FDI-driven
    china_plus_one_beneficiary: bool = True
    
    # South China Sea Disputes
    eez_claim_percentage: float = 0.90  # Claims 90% of South China Sea EEZ
    paracel_islands_status: str = "china_occupied_since_1974"
    spratly_islands_occupied: int = 48  # 48 features occupied by Vietnam
    coast_guard_vessels: int = 60  # ~60 coast guard vessels
    naval_modernization_budget_usd: int = 6_000_000_000  # $6B annually
    china_fishing_incidents_annual: int = 300  # 300+ incidents/year
    
    # US Relations
    us_strategic_partnership_year: int = 2013
    us_comprehensive_partnership_year: int = 2023  # Upgraded 2023
    us_arms_sales_lifted: int = 2016  # Lethal arms embargo lifted
    us_port_visits_annual: int = 5  # 5+ US Navy port visits/year
    us_trade_usd: int = 140_000_000_000  # $140B bilateral trade
    tpp_member: bool = False  # Was member before US withdrawal
    ipef_member: bool = True  # Indo-Pacific Economic Framework
    
    # China Relations
    china_trade_usd: int = 170_000_000_000  # $170B bilateral trade
    china_fdi_usd: int = 3_000_000_000  # $3B annual FDI
    china_border_disputes: bool = True  # 1979 war legacy, border incidents
    china_mekong_dams: int = 11  # 11 Chinese dams upstream Mekong
    vietnam_war_china_support: bool = True  # Historical ally turned rival
    
    # Military
    defense_budget_usd: int = 7_800_000_000  # $7.8B (2.3% GDP)
    active_military: int = 482_000  # 482K active troops
    reserves: int = 5_000_000  # 5M reserves
    kilo_submarines: int = 6  # 6 Russian Kilo-class submarines
    su30_fighters: int = 36  # 36 Su-30 fighters
    s300_air_defense: bool = True
    
    # Climate Vulnerability
    mekong_delta_population: int = 20_000_000  # 20M in Mekong Delta
    sea_level_rise_risk: float = 0.85  # 85% of delta at risk by 2100
    rice_production_million_tons: float = 43.0  # 43M tons rice/year
    rice_export_global_ranking: int = 3  # 3rd largest rice exporter
    climate_vulnerability_index: float = 0.80  # Out of 1.0 (very high)
    
    # Diaspora
    overseas_vietnamese: int = 5_000_000  # 5M Vietnamese diaspora
    remittances_usd: int = 19_000_000_000  # $19B remittances (4.4% GDP)
    us_vietnamese_population: int = 2_200_000  # 2.2M in US
    
    # Political System
    communist_party_rule: bool = True
    doi_moi_reform_year: int = 1986  # Economic liberalization
    politburo_members: int = 18
    corruption_perception_index: int = 41  # Out of 100 (moderate corruption)
    press_freedom_index: int = 174  # Out of 180 (very low)
    
    # Strategic Calculations
    china_rivalry_intensity: float = 0.85  # Very high (South China Sea, history)
    china_dependency_risk: float = 0.70  # High trade dependency creates vulnerability
    us_strategic_value: float = 0.75  # High value to US as China balancer
    hedging_strategy_effectiveness: float = 0.72  # Effective navigation of great powers
    manufacturing_competitiveness: float = 0.78  # Strong China alternative
    south_china_sea_resolve: float = 0.88  # Very high resolve (national survival)
    asean_influence: float = 0.65  # Significant ASEAN player
    climate_vulnerability: float = 0.80  # Very high (Mekong Delta existential)


def china_rivalry_dependency_paradox() -> Dict[str, Any]:
    """
    Analyze Vietnam's China paradox: largest trade partner ($170B) but existential
    security threat (South China Sea, 1000-year history, 1979 war).
    
    Key dynamics:
    - Trade dependency: 30% imports from China, 16% exports, $170B total
    - Security threat: South China Sea disputes, 1979 border war, fishing incidents 300+/year
    - Historical animosity: 1000 years Chinese occupation, Vietnam War Chinese support then rivalry
    - Economic integration: China FDI $3B, supply chain linkages, Mekong dams upstream
    - Hedging strategy: US strategic partner but cannot fully decouple from China
    - Manufacturing competition: China+1 beneficiary (Samsung, Apple) but input dependency
    - Border disputes: 1979 war legacy, occasional incidents, unresolved maritime boundaries
    - Asymmetric power: China 14x GDP, military superiority, but Vietnam won 1979 war
    
    Strategic implications:
    - Cannot afford full confrontation: Trade collapse would devastate economy
    - Cannot appease: South China Sea territorial integrity non-negotiable
    - Hedging imperative: US partnership balances but doesn't replace China trade
    - Supply chain vulnerability: 30% import dependency creates leverage points
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "bilateral_trade_usd": env.china_trade_usd,
        "import_dependency": env.china_import_percentage,
        "export_percentage": env.china_export_percentage,
        "china_fdi_usd": env.china_fdi_usd,
        "trade_imbalance": "vietnam_deficit_30b",
        "border_war_year": 1979,
        "fishing_incidents_annual": env.china_fishing_incidents_annual,
        "mekong_dams_upstream": env.china_mekong_dams,
        "gdp_asymmetry": 14.0,  # China 14x larger
        "military_asymmetry": 3.5,  # China 3.5x military spending
        "historical_occupation_years": 1000,
        "vietnam_war_support_then_war": True,
        "rivalry_intensity": env.china_rivalry_intensity,
        "dependency_risk": env.china_dependency_risk,
        "hedging_effectiveness": env.hedging_strategy_effectiveness,
        "strategic_assessment": "Existential paradox: China is largest trade partner ($170B, 30% imports) yet primary security threat (South China Sea disputes, 1979 war, 1000-year occupation history), 300+ fishing incidents annually, 11 Mekong dams upstream create water leverage, GDP asymmetry 14x and military 3.5x favor China but Vietnam won 1979 war, hedging strategy balances US partnership (trade/security) with China economic integration, cannot decouple (supply chain dependency) nor appease (territorial integrity non-negotiable), manufacturing competition as China+1 beneficiary (Samsung 50% exports) but input dependency 30% creates vulnerability, asymmetric resolve (Vietnam national survival vs China peripheral interest) enables resistance despite power imbalance"
    }


def south_china_sea_disputes() -> Dict[str, Any]:
    """
    Analyze Vietnam's South China Sea claims: 90% EEZ claim, Paracel Islands lost 1974,
    48 Spratly features occupied, China nine-dash line rejection, naval modernization.
    
    Key dynamics:
    - EEZ claim: 90% of South China Sea (rejected by China, Philippines, Malaysia)
    - Paracel Islands: China occupied 1974, Vietnam claims sovereignty, military clashes
    - Spratly Islands: 48 features occupied by Vietnam (vs China 7, Philippines 9)
    - Nine-dash line: Rejects China's claim as illegal under UNCLOS (2016 tribunal)
    - Oil/gas: $2.5T resources estimated, China blocks Vietnamese drilling
    - Fishing: 300+ incidents/year with Chinese coast guard, militia harassment
    - Naval modernization: 6 Kilo submarines, 36 Su-30 fighters, coast guard 60 vessels
    - International law: 2016 UNCLOS tribunal victory (China rejects), US freedom of navigation
    
    Strategic implications:
    - National survival issue: Oil/gas resources, fishing grounds, maritime sovereignty
    - Military asymmetry: Cannot defeat China but can impose costs (A2/AD)
    - International support: US, Japan, India FON operations, ASEAN solidarity limited
    - Escalation risk: Each incident risks military confrontation with China
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "eez_claim_percentage": env.eez_claim_percentage,
        "paracel_islands_status": env.paracel_islands_status,
        "paracel_battle_year": 1974,
        "paracel_casualties_vietnam": 74,
        "spratly_features_occupied": env.spratly_islands_occupied,
        "china_spratly_occupied": 7,
        "philippines_spratly_occupied": 9,
        "oil_gas_resources_estimated_usd": 2_500_000_000_000,
        "fishing_incidents_annual": env.china_fishing_incidents_annual,
        "chinese_drilling_blocks": 3,
        "vietnam_drilling_blocks_blocked": 5,
        "kilo_submarines": env.kilo_submarines,
        "su30_fighters": env.su30_fighters,
        "coast_guard_vessels": env.coast_guard_vessels,
        "unclos_tribunal_year": 2016,
        "tribunal_ruling": "china_claims_invalid",
        "us_fon_operations_annual": 7,
        "resolve_level": env.south_china_sea_resolve,
        "strategic_assessment": "Existential maritime sovereignty: 90% South China Sea EEZ claim (overlaps China nine-dash line), Paracel Islands occupied by China since 1974 battle (74 Vietnamese killed), 48 Spratly features occupied by Vietnam (vs China 7, Philippines 9), $2.5T oil/gas resources blocked by Chinese drilling, 300+ fishing incidents annually with coast guard/militia harassment, naval modernization 6 Kilo submarines/36 Su-30 fighters/60 coast guard vessels cannot defeat China but impose A2/AD costs, 2016 UNCLOS tribunal invalidated China claims (Beijing rejects), US/Japan/India FON operations support but no defense commitment, ASEAN solidarity limited by Cambodia/Laos China alignment, national survival issue (resources, fishing, sovereignty) generates 0.88 resolve despite military asymmetry, escalation risk each incident"
    }


def us_rapprochement() -> Dict[str, Any]:
    """
    Analyze US-Vietnam strategic partnership: 2013 strategic partnership, 2023 comprehensive
    partnership upgrade, 2016 arms embargo lift, $140B trade, security cooperation.
    
    Key dynamics:
    - Partnership evolution: 1995 normalization → 2013 strategic → 2023 comprehensive
    - Arms sales: 2016 lethal weapons embargo lifted, US becoming major supplier
    - Trade: $140B bilateral (US largest export market 30%), trade surplus $100B
    - Security cooperation: 5+ US Navy port visits/year, joint exercises, maritime security
    - Vietnam War legacy: 58K US dead, 3M Vietnamese dead, normalization remarkable
    - China factor: US values Vietnam as South China Sea balancer, Quad Plus observer
    - Limits: Not a treaty ally, no US bases, hedging strategy prevents full alignment
    - Technology: US tech investment (Intel, Microsoft), chip manufacturing potential
    
    Strategic implications:
    - Shared China threat: Primary driver of rapprochement, balancing vs containment
    - Economic leverage: US trade surplus gives Vietnam stake in partnership
    - Hedging constraints: Cannot provoke China with formal US alliance
    - Vietnam War reconciliation: Mutual interest overcomes historical trauma
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "normalization_year": 1995,
        "strategic_partnership_year": env.us_strategic_partnership_year,
        "comprehensive_partnership_year": env.us_comprehensive_partnership_year,
        "arms_embargo_lifted": env.us_arms_sales_lifted,
        "bilateral_trade_usd": env.us_trade_usd,
        "trade_surplus_vietnam_usd": 100_000_000_000,
        "us_navy_port_visits": env.us_port_visits_annual,
        "us_export_market_percentage": env.us_export_percentage,
        "vietnam_war_us_deaths": 58_000,
        "vietnam_war_vietnamese_deaths": 3_000_000,
        "quad_plus_observer": True,
        "ipef_member": env.ipef_member,
        "us_fdi_usd": 2_500_000_000,
        "intel_investment_usd": 1_500_000_000,
        "us_bases": 0,  # No US military bases
        "treaty_ally": False,
        "strategic_value": env.us_strategic_value,
        "strategic_assessment": "Remarkable rapprochement: 1995 normalization (22 years post-war, 58K US/3M Vietnamese dead) → 2013 strategic partnership → 2023 comprehensive partnership upgrade, 2016 lethal arms embargo lifted (US major supplier), $140B bilateral trade ($100B Vietnamese surplus, US largest export market 30%), 5+ US Navy port visits/year and joint exercises, Quad Plus observer status, IPEF member, shared China threat primary driver (South China Sea balancing), Vietnam War legacy transcended by mutual strategic interest, limits on alignment (not treaty ally, no US bases, hedging strategy prevents full commitment), US values Vietnam as critical China balancer (asymmetric resolve, ASEAN leader, manufacturing alternative), Intel $1.5B investment signals tech cooperation, partnership deepening constrained by Chinese proximity and economic dependence"
    }


def communist_market_economy() -> Dict[str, Any]:
    """
    Analyze Vietnam's doi moi reforms: 1986 economic liberalization, communist political
    monopoly maintained, 6.5% growth, FDI $20B, manufacturing 25% GDP, China model.
    
    Key dynamics:
    - Doi moi (renovation): 1986 shift from central planning to market economy
    - Political system: Communist Party monopoly unchanged, Politburo 18 members
    - Economic growth: 6.5% average (7% pre-COVID), $430B GDP from $6B (1986)
    - FDI success: $20B annual FDI, 70% of manufacturing FDI-driven
    - SOE reform: State-owned enterprises still 30% GDP, gradual privatization
    - Corruption: CPI 41/100 (moderate), patronage networks, SOE inefficiency
    - Press freedom: 174/180 ranking (very low), internet censorship, dissent suppressed
    - China model: Emulates Chinese economic reform without political liberalization
    
    Strategic implications:
    - Legitimacy from growth: Communist Party maintains power via economic performance
    - FDI dependency: Manufacturing growth relies on foreign investment (Samsung 50% exports)
    - SOE drag: State sector inefficiency limits productivity, corruption endemic
    - Political stability: One-party rule prevents democratic instability, suppresses dissent
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "doi_moi_year": env.doi_moi_reform_year,
        "gdp_1986_usd": 6_000_000_000,
        "gdp_2024_usd": env.gdp_usd,
        "gdp_growth_rate": env.gdp_growth_rate,
        "gdp_per_capita_1986": 100,
        "gdp_per_capita_2024": env.gdp_per_capita,
        "fdi_annual_usd": env.fdi_annual_usd,
        "fdi_manufacturing_percentage": env.foreign_manufacturing_percentage,
        "soe_gdp_percentage": 0.30,
        "privatization_pace": "gradual",
        "corruption_perception_index": env.corruption_perception_index,
        "press_freedom_index": env.press_freedom_index,
        "politburo_members": env.politburo_members,
        "communist_party_monopoly": env.communist_party_rule,
        "china_model_emulation": True,
        "strategic_assessment": "Successful doi moi transformation: 1986 shift from central planning to market economy grew GDP from $6B to $430B (70x), per capita $100 to $4,300 (43x), 6.5% average growth maintains Communist Party legitimacy via economic performance, $20B annual FDI (70% of manufacturing) drives Samsung 50% exports success, emulates China model (economic reform without political liberalization), Politburo 18 members maintain one-party monopoly, SOEs still 30% GDP create inefficiency/corruption (CPI 41/100), press freedom 174/180 (internet censorship, dissent suppression), political stability from authoritarian control prevents democratic instability but limits accountability, FDI dependency makes manufacturing vulnerable to investor sentiment, gradual SOE privatization balances reform with party control, growth legitimacy model requires sustained 6%+ to prevent unrest"
    }


def vietnam_war_legacy() -> Dict[str, Any]:
    """
    Analyze Vietnam War legacy: 3M Vietnamese dead, 58K Americans, national pride narrative,
    US normalization, unexploded ordnance, Agent Orange, reconciliation success.
    
    Key dynamics:
    - Death toll: 3M Vietnamese (North + South), 58K Americans, 1M+ missing
    - National narrative: Resistance victory over superpower, Communist Party legitimacy
    - US normalization: 1995 (20 years post-war), remarkable reconciliation
    - Unexploded ordnance: 800K tons still buried, 40K deaths since war ended
    - Agent Orange: 4M exposed, 3M suffer health effects, generational damage
    - Economic cost: Decades of isolation, development delayed, $168B estimated
    - Memory politics: Communist Party controls narrative, South Vietnam erased
    - Reconciliation: Mutual strategic interest (China threat) enables partnership
    
    Strategic implications:
    - National pride foundation: War victory narrative sustains Communist legitimacy
    - US partnership possible: China threat overcomes historical animosity
    - Ongoing costs: UXO removal $1B needed, Agent Orange compensation disputes
    - Generational shift: Young Vietnamese (60% born post-war) pragmatic not bitter
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "war_end_year": 1975,
        "vietnamese_deaths": 3_000_000,
        "us_deaths": 58_000,
        "missing_in_action": 1_000_000,
        "unexploded_ordnance_tons": 800_000,
        "uxo_deaths_post_war": 40_000,
        "agent_orange_exposed": 4_000_000,
        "agent_orange_health_effects": 3_000_000,
        "economic_cost_estimated_usd": 168_000_000_000,
        "normalization_year": 1995,
        "years_to_normalization": 20,
        "communist_party_legitimacy": "war_victory_narrative",
        "south_vietnam_narrative": "erased",
        "young_generation_percentage": 0.60,
        "uxo_removal_needed_usd": 1_000_000_000,
        "agent_orange_compensation": "disputed",
        "strategic_assessment": "War legacy paradox: 3M Vietnamese dead (North + South), 58K Americans, 1M+ missing, but 1995 normalization (20 years post-war) enables 2023 comprehensive partnership, Communist Party derives legitimacy from 'resistance victory over superpower' narrative (South Vietnam history erased), ongoing costs 800K tons unexploded ordnance (40K post-war deaths, $1B removal needed), Agent Orange 4M exposed/3M health effects (compensation disputes), $168B estimated economic cost from isolation/delayed development, reconciliation success driven by mutual China threat overcomes historical animosity, generational shift (60% born post-war) enables pragmatic not bitter US relations, war memory controlled by party but does not prevent strategic partnership, national pride narrative sustains Communist rule but compatible with US engagement"
    }


def manufacturing_hub() -> Dict[str, Any]:
    """
    Analyze Vietnam's manufacturing rise: Samsung 50% exports, Apple/Nike/Intel relocation,
    China+1 beneficiary, $20B FDI, 25% GDP, labor cost advantage, supply chain integration.
    
    Key dynamics:
    - Samsung dominance: 50% of Vietnam's exports ($65B phones, electronics)
    - Apple shift: iPhone 15 production, diversification from China
    - Textiles/footwear: Nike, Adidas major producers (15% of exports)
    - Electronics: 40% of exports, Intel chips, Microsoft Xbox
    - China+1 strategy: Beneficiary of supply chain diversification (trade war, COVID)
    - FDI: $20B annual, 70% of manufacturing FDI-driven
    - Labor costs: $300/month (vs China $1,000, lower than Thailand $400)
    - Competitiveness: 95% literacy, young workforce, infrastructure improving
    - Limits: Supply chain still tied to China (30% imports), skilled labor shortage
    
    Strategic implications:
    - Economic growth driver: Manufacturing 25% GDP, 6.5% growth depends on FDI
    - China dependency: Components/inputs 30% from China, cannot fully decouple
    - US-China hedge: Exports to US 30%, imports from China 30%, balances both
    - Vulnerability: FDI withdrawal risk if costs rise or geopolitics deteriorate
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "samsung_export_percentage": env.samsung_export_percentage,
        "samsung_exports_usd": 65_000_000_000,
        "electronics_export_percentage": env.electronics_export_percentage,
        "textiles_export_percentage": env.textiles_export_percentage,
        "manufacturing_gdp_percentage": env.manufacturing_gdp_percentage,
        "fdi_annual_usd": env.fdi_annual_usd,
        "fdi_manufacturing_percentage": env.foreign_manufacturing_percentage,
        "labor_cost_monthly_usd": 300,
        "china_labor_cost_monthly_usd": 1000,
        "thailand_labor_cost_monthly_usd": 400,
        "literacy_rate": env.literacy_rate,
        "workforce_age_median": env.median_age,
        "apple_iphone_production": True,
        "nike_adidas_production": True,
        "intel_chip_production": True,
        "microsoft_xbox_production": True,
        "china_plus_one": env.china_plus_one_beneficiary,
        "china_input_dependency": env.china_import_percentage,
        "competitiveness_index": env.manufacturing_competitiveness,
        "strategic_assessment": "Manufacturing powerhouse emergence: Samsung 50% of exports ($65B phones/electronics), Apple iPhone 15 production shift from China, Nike/Adidas textiles 15% exports, electronics 40% total exports (Intel chips, Microsoft Xbox), China+1 strategy beneficiary (trade war, COVID supply chain diversification), $20B annual FDI (70% of manufacturing), labor cost advantage $300/month (vs China $1,000, Thailand $400), 95% literacy and median age 32 enable competitiveness, manufacturing 25% GDP drives 6.5% growth, BUT supply chain China dependency 30% imports (components/inputs) limits decoupling, FDI withdrawal risk if costs rise (aging workforce, wage pressure) or geopolitics deteriorate (US-China tensions), skilled labor shortage constrains upgrading, infrastructure gap vs China/Thailand, hedging success exports 30% US/16% China balances great powers, manufacturing competitiveness 0.78 sustains growth but not yet China replacement"
    }


def mekong_delta_agriculture() -> Dict[str, Any]:
    """
    Analyze Mekong Delta: 20M population, 50% rice production, 3rd largest rice exporter,
    sea level rise threatens 85%, Chinese dams upstream, climate existential threat.
    
    Key dynamics:
    - Population: 20M in Mekong Delta (20% of Vietnam)
    - Rice production: 43M tons annually, 50% of Vietnam's total, 3rd largest exporter
    - Sea level rise: 85% of delta at risk by 2100, salinity intrusion accelerating
    - Chinese dams: 11 dams upstream Mekong reduce flow 50%, sediment blocked
    - Flooding: Seasonal floods essential for agriculture, dam control threatens
    - Climate vulnerability: Delta elevation <2 meters, 1 meter rise floods 40%
    - Economic value: 30% of agricultural GDP, 90% of rice exports
    - Adaptation: Dykes, freshwater reservoirs, crop diversification ($5B needed)
    
    Strategic implications:
    - Existential climate threat: Delta inundation threatens 20M, rice production collapse
    - Chinese leverage: Upstream dams control water flow, geopolitical weapon
    - Food security: Rice exports critical income, domestic food security at risk
    - Migration pressure: 20M climate refugees potential by 2100
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "mekong_delta_population": env.mekong_delta_population,
        "vietnam_population_percentage": 0.20,
        "rice_production_million_tons": env.rice_production_million_tons,
        "vietnam_rice_percentage": 0.50,
        "rice_export_global_ranking": env.rice_export_global_ranking,
        "rice_export_revenue_usd": 3_000_000_000,
        "sea_level_rise_risk_percentage": env.sea_level_rise_risk,
        "delta_elevation_meters": 2.0,
        "one_meter_rise_flooded_percentage": 0.40,
        "chinese_dams_upstream": env.china_mekong_dams,
        "mekong_flow_reduction_percentage": 0.50,
        "sediment_blocked_percentage": 0.90,
        "agricultural_gdp_percentage": 0.30,
        "rice_export_percentage": 0.90,
        "adaptation_investment_needed_usd": 5_000_000_000,
        "climate_refugees_potential": 20_000_000,
        "climate_vulnerability": env.climate_vulnerability,
        "strategic_assessment": "Existential climate crisis: Mekong Delta 20M population (20% Vietnam), 43M tons rice annually (50% of production, 3rd largest exporter globally, $3B revenue), 85% at risk from sea level rise by 2100 (delta elevation <2m, 1m rise floods 40%), Chinese 11 dams upstream reduce Mekong flow 50%/block 90% sediment (geopolitical leverage, ecological disaster), salinity intrusion accelerating destroys rice paddies, seasonal floods essential for agriculture threatened by dam control, 30% agricultural GDP and 90% rice exports at risk, 20M climate refugees potential by 2100 migration pressure, adaptation needs $5B (dykes, freshwater reservoirs, crop diversification), climate vulnerability 0.80 (very high), food security and economic survival depend on delta resilience, Chinese water leverage adds geopolitical dimension to climate threat"
    }


def overseas_remittances_diaspora() -> Dict[str, Any]:
    """
    Analyze Vietnamese diaspora: 5M overseas (2.2M US), $19B remittances (4.4% GDP),
    political influence, brain drain vs brain circulation, soft power.
    
    Key dynamics:
    - Diaspora size: 5M Vietnamese overseas (5% of population)
    - US community: 2.2M in US (largest outside Vietnam), political influence
    - Remittances: $19B annually (4.4% GDP), exceeds FDI, critical income source
    - Refugee legacy: 1975-1995 boat people, anti-Communist diaspora politics
    - Brain circulation: Return migration, startup founders, tech talent
    - Political influence: US-Vietnam diaspora lobbies for partnership
    - Investment: Viet Kieu (overseas Vietnamese) FDI $2B annually
    - Soft power: Vietnamese cuisine, culture global presence
    
    Strategic implications:
    - Economic lifeline: $19B remittances stabilize balance of payments, support families
    - US political leverage: 2.2M Vietnamese Americans lobby for Vietnam partnership
    - Brain drain risk: Talented youth emigrate (40K study abroad annually)
    - Reconciliation tool: Diaspora engagement despite anti-Communist politics
    """
    env = VietnameseStrategicEnvironment()
    
    return {
        "overseas_vietnamese": env.overseas_vietnamese,
        "population_percentage": 0.05,
        "us_vietnamese_population": env.us_vietnamese_population,
        "remittances_usd": env.remittances_usd,
        "remittances_gdp_percentage": 0.044,
        "remittances_vs_fdi": "exceeds_fdi",
        "refugee_period": "1975-1995",
        "boat_people_total": 800_000,
        "viet_kieu_fdi_usd": 2_000_000_000,
        "students_abroad_annual": 40_000,
        "return_migration_annual": 5_000,
        "startup_founders_diaspora": "significant",
        "us_political_influence": "high",
        "anti_communist_diaspora": True,
        "strategic_assessment": "Diaspora strategic asset: 5M overseas Vietnamese (5% population, 2.2M in US), $19B remittances (4.4% GDP, exceeds FDI) stabilize balance of payments and support families, 1975-1995 boat people (800K refugees) created anti-Communist diaspora but pragmatic engagement prevails, US Vietnamese community political influence lobbies for Vietnam partnership (comprehensive partnership 2023 partly diaspora-driven), Viet Kieu FDI $2B annually, brain circulation (40K study abroad, 5K return) brings startup talent and tech expertise, brain drain risk as talented youth emigrate, soft power Vietnamese cuisine/culture global presence, diaspora reconciliation tool despite anti-Communist politics (economic ties transcend ideology), remittances 4.4% GDP critical economic lifeline, US political leverage from 2.2M voting bloc supports strategic partnership"
    }


class VietnamGeopoliticalSystem:
    """
    Vietnam geopolitical analysis system integrating all strategic dimensions.
    
    Core analytical frameworks:
    1. China Rivalry-Dependency Paradox - Largest trade partner yet existential security threat
    2. South China Sea Disputes - 90% EEZ claim, Paracel/Spratly, naval modernization
    3. US Rapprochement - Strategic partnership evolution, arms sales, $140B trade
    4. Communist Market Economy - Doi moi reforms, 6.5% growth, FDI $20B, one-party rule
    5. Vietnam War Legacy - 3M dead, national pride, reconciliation success
    6. Manufacturing Hub - Samsung 50% exports, China+1 beneficiary, $20B FDI
    7. Mekong Delta Agriculture - 20M at risk from climate/Chinese dams, rice exporter
    8. Overseas Diaspora - 5M Vietnamese, $19B remittances, US political influence
    
    Integration model: ASEAN manufacturing powerhouse navigating China-US great power
    competition via hedging strategy, leveraging asymmetric resolve in South China Sea,
    doi moi economic success sustains Communist Party legitimacy, climate vulnerability
    and diaspora remittances shape strategic options.
    """
    
    def __init__(self):
        """Initialize Vietnam geopolitical system."""
        self.env = VietnameseStrategicEnvironment()
        self.narratives = VietnameseNarratives
        self.strategies = VietnameseStrategy
        
    def comprehensive_analysis(self) -> Dict[str, Any]:
        """
        Generate comprehensive Vietnam geopolitical analysis.
        
        Returns:
            Complete strategic assessment across all dimensions
        """
        return {
            "nation": "vietnam",
            "summary": "ASEAN Manufacturing Powerhouse Navigating Great Power Competition",
            "power_index": 0.52,  # Significant regional player, limited global reach
            "strategic_environment": {
                "china_paradox": china_rivalry_dependency_paradox(),
                "south_china_sea": south_china_sea_disputes(),
                "us_partnership": us_rapprochement(),
                "economic_model": communist_market_economy(),
                "war_legacy": vietnam_war_legacy(),
                "manufacturing": manufacturing_hub(),
                "mekong_delta": mekong_delta_agriculture(),
                "diaspora": overseas_remittances_diaspora()
            },
            "strategic_assessment": {
                "strengths": [
                    "Manufacturing competitiveness (Samsung 50% exports, China+1 beneficiary)",
                    "US strategic partnership ($140B trade, arms sales, comprehensive partnership 2023)",
                    "South China Sea resolve (0.88, national survival issue)",
                    "Doi moi economic success (6.5% growth, $20B FDI annually)",
                    "Diaspora remittances ($19B, 4.4% GDP, US political influence)",
                    "ASEAN integration (centrality strategy, regional influence 0.65)",
                    "Vietnam War victory narrative (Communist Party legitimacy)",
                    "Naval modernization (6 Kilo subs, 36 Su-30s, coast guard 60 vessels)"
                ],
                "vulnerabilities": [
                    "China trade dependency (30% imports, $170B total, supply chain linkages)",
                    "Mekong Delta climate crisis (20M at risk, 85% threatened by 2100)",
                    "Chinese upstream dams (11 dams reduce flow 50%, geopolitical leverage)",
                    "Military asymmetry vs China (14x GDP, 3.5x defense spending)",
                    "FDI dependency (70% manufacturing foreign-owned, Samsung 50% exports)",
                    "Corruption (CPI 41/100, SOEs 30% GDP, press freedom 174/180)",
                    "Aging workforce (median age 32, was 20 in 2000)",
                    "South China Sea Paracel Islands lost 1974, China occupies"
                ],
                "opportunities": [
                    "China+1 supply chain shift (Apple, Intel, Nike relocation)",
                    "US Indo-Pacific strategy (Quad Plus observer, IPEF member, security partner)",
                    "ASEAN centrality (manufacturing hub, Vietnam War reconciliation model)",
                    "Diaspora engagement (Viet Kieu FDI $2B, brain circulation)",
                    "Naval modernization (A2/AD capability, cost imposition on China)",
                    "Green energy transition (solar, wind, climate adaptation $5B)",
                    "Tech manufacturing (Intel chips, semiconductor potential)"
                ],
                "threats": [
                    "South China Sea military confrontation (300+ incidents annually, escalation risk)",
                    "Mekong Delta inundation (20M climate refugees, rice collapse)",
                    "Chinese economic coercion (trade war 2.0, Mekong dam leverage)",
                    "US-China decoupling (forced choice, hedging strategy collapse)",
                    "Rising labor costs (wage pressure, FDI relocation to Bangladesh)",
                    "Communist Party legitimacy crisis (if growth <5%, corruption backlash)",
                    "Taiwan crisis spillover (South China Sea blockade, US-China war)"
                ]
            },
            "key_relationships": {
                "china": {
                    "status": "rivalry_dependency_paradox",
                    "trade_usd": 170_000_000_000,
                    "rivalry_intensity": 0.85,
                    "dependency_risk": 0.70,
                    "assessment": "Existential paradox: Largest trade partner ($170B, 30% imports) yet primary security threat (South China Sea disputes, 1979 war, 1000-year history), cannot decouple nor appease, hedging imperative"
                },
                "united_states": {
                    "status": "comprehensive_strategic_partner",
                    "trade_usd": 140_000_000_000,
                    "strategic_value": 0.75,
                    "assessment": "Remarkable rapprochement: 1995 normalization → 2023 comprehensive partnership, $140B trade ($100B Vietnamese surplus), arms sales, 5+ Navy visits/year, shared China threat driver, not treaty ally but critical balancer"
                },
                "asean": {
                    "status": "central_member",
                    "influence": 0.65,
                    "assessment": "Centrality strategy: Manufacturing hub, ASEAN chair rotations, South China Sea solidarity (limited by Cambodia/Laos China alignment), regional integration priority"
                },
                "russia": {
                    "status": "arms_supplier",
                    "assessment": "Historical ally: 6 Kilo submarines, 36 Su-30 fighters, S-300 air defense from Russia, but diversifying to US/Israel/India to reduce dependency"
                }
            },
            "future_scenarios": {
                "optimistic": "Manufacturing ascent: China+1 beneficiary doubles FDI to $40B, Samsung/Apple expansion, US comprehensive partnership deepens (Quad member, defense treaty), South China Sea UNCLOS enforcement (international pressure on China), Mekong Delta adaptation $5B investment succeeds, 7% growth sustained, regional manufacturing hub status solidified",
                "pessimistic": "South China Sea war: Paracel/Spratly military confrontation escalates, Chinese blockade, US does not intervene (not treaty ally), Mekong Delta inundation accelerates (20M refugees), Chinese dam leverage cuts water flow, FDI withdrawal to Bangladesh/India, Communist Party legitimacy crisis if growth <5%, forced China alignment",
                "most_likely": "Hedging continuation: Manufacturing growth 6% (slowing from 7%), China trade dependency persists (cannot decouple 30% imports), US partnership deepens but no treaty alliance, South China Sea incidents managed (300+/year but no war), Mekong Delta crisis gradual (adaptation insufficient), diaspora remittances stable $19B, regional power with limited global reach, navigates great power competition via asymmetric resolve and ASEAN centrality"
            }
        }


def get_vietnam_analysis() -> Dict[str, Any]:
    """
    Main entry point for Vietnam geopolitical analysis.
    
    Returns:
        Complete strategic assessment of Vietnam as ASEAN manufacturing
        powerhouse navigating China-US great power competition.
    """
    system = VietnamGeopoliticalSystem()
    return system.comprehensive_analysis()


if __name__ == "__main__":
    """Test Vietnam analysis system."""
    import json
    
    print("=" * 80)
    print("VIETNAM GEOPOLITICAL ANALYSIS SYSTEM")
    print("ASEAN Manufacturing Powerhouse Navigating Great Power Competition")
    print("=" * 80)
    
    analysis = get_vietnam_analysis()
    
    print(f"\nNation: {analysis['nation'].upper()}")
    print(f"Power Index: {analysis['power_index']}")
    print(f"\nSummary: {analysis['summary']}")
    
    print("\n" + "=" * 80)
    print("STRATEGIC DIMENSIONS")
    print("=" * 80)
    
    for dimension, data in analysis['strategic_environment'].items():
        print(f"\n{dimension.upper().replace('_', ' ')}:")
        if 'strategic_assessment' in data:
            print(f"  {data['strategic_assessment'][:200]}...")
    
    print("\n" + "=" * 80)
    print("KEY RELATIONSHIPS")
    print("=" * 80)
    
    for country, relationship in analysis['key_relationships'].items():
        print(f"\n{country.upper()}: {relationship['status']}")
        print(f"  {relationship['assessment'][:150]}...")
    
    print("\n" + "=" * 80)
    print("Full analysis available via get_vietnam_analysis()")
    print("=" * 80)
