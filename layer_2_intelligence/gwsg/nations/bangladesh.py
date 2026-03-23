"""
Bangladesh Geopolitical System Module
Created: 2025-11-05
Nation ID: 40
Population: 173 million (#8 globally)
Power Index: 0.38 (constrained regional player)

Strategic Context:
- Garment manufacturing: 80% exports ($50B), 2nd globally after China
- Climate vulnerability: 20% territory at risk from sea level rise by 2050
- Rohingya crisis: 1M Myanmar refugees, Cox's Bazar camps
- Sheikh Hasina autocracy: 15-year rule (2009-2024), 2024 protests/resignation
- India water dependency: Ganges/Brahmaputra/Teesta upstream control
- China infrastructure: Padma Bridge $3.6B, Dhaka metro, Belt & Road
- Overseas remittances: $22B (6% GDP), 10M workers Gulf/Malaysia/Singapore
- Population density: 1,265 people/km², #8 globally in area size of Iowa

Key Frameworks:
1. garment_manufacturing_dominance() - 80% exports, 4M workers (mostly women), China alternative
2. climate_sea_level_vulnerability() - 20% territory at risk, 160M potential climate refugees, cyclones
3. rohingya_refugee_crisis() - 1M refugees, Cox's Bazar camps, international burden
4. sheikh_hasina_autocracy() - 15-year Awami League rule, 2024 protests/military coup
5. india_water_dependency() - Ganges Farakka Barrage dispute, Teesta deadlock, upstream control
6. china_infrastructure_debt() - Padma Bridge, Dhaka metro, port development, Belt & Road
7. overseas_remittances() - $22B from Gulf/Malaysia/Singapore, 6% GDP dependency
8. poverty_overpopulation() - 173M in Iowa-sized area, 1,265/km² density, 20% poverty rate
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime
from ...core.base_framework import NationAnalysisFramework


class BangladeshGeopoliticalSystem(NationAnalysisFramework):
    """
    Bangladesh Geopolitical Analysis System
    
    Strategic Overview:
    Bangladesh stands as the world's 8th most populous nation (173M) with extraordinary 
    population density (1,265/km²) in an area the size of Iowa. Since independence from 
    Pakistan (1971), Bangladesh has transformed from "basket case" famine state to garment 
    manufacturing powerhouse (#2 globally after China with $50B exports, 80% of total). 
    
    Sheikh Hasina's 15-year autocratic rule (2009-2024) ended in August 2024 protests and 
    military-backed transition, exposing authoritarian fragility despite economic growth 
    (6-7% annual). The Rohingya refugee crisis (1M Myanmar refugees) and climate vulnerability 
    (20% territory at risk from sea level rise by 2050) pose existential threats. India controls 
    upstream water flows (Ganges/Brahmaputra/Teesta), while China builds infrastructure (Padma 
    Bridge $3.6B) creating great power competition dynamics.
    
    Overseas remittances ($22B, 6% GDP) from 10M workers in Gulf/Malaysia/Singapore provide 
    economic lifeline alongside garments. Extreme overpopulation (1,265/km² density) and poverty 
    (20% below line, 40% vulnerable) create social pressure cooker. Power index 0.38 reflects 
    constraints of geography, climate, and dependency despite manufacturing success.
    """
    
    def __init__(self):
        super().__init__()
        self.nation_name = "bangladesh"
        self.population = 173_000_000  # 8th globally
        self.gdp_nominal = 460_000_000_000  # $460B
        self.military_spending = 4_600_000_000  # $4.6B (1% GDP)
        self.nuclear_weapons = 0
        self.area_km2 = 147_570  # Size of Iowa
        self.power_index = 0.38
        
    def garment_manufacturing_dominance(self) -> Dict:
        """
        Framework: Garment Manufacturing Dominance
        
        Context:
        Bangladesh has become the world's 2nd largest garment exporter after China ($50B annually, 
        80% of total exports), employing 4 million workers (mostly women, 80%). The sector emerged 
        from Multi-Fibre Arrangement quota system (1974-2005) and accelerated post-2013 Rana Plaza 
        collapse (1,134 deaths) which paradoxically improved safety standards and competitiveness.
        
        The "China+1" diversification strategy has positioned Bangladesh as primary alternative to 
        Chinese manufacturing for Western brands (H&M, Zara, Gap, Walmart). Labor costs remain 
        competitive ($113/month minimum wage vs China $400+), though 2023 protests demanded $208 
        (granted $113 compromise). European Union GSP (Generalized System of Preferences) duty-free 
        access is critical leverage - 60% exports to EU, withdrawal threat after 2024 protests.
        
        Rana Plaza legacy created Accord on Fire and Building Safety (2013-2023, 2000+ factories 
        inspected), improving working conditions but raising costs 15-20%. Bangladesh now competes 
        with Vietnam ($39B garments), Cambodia ($11B), Ethiopia (Chinese investment), creating race 
        to bottom pressure. Over-dependence on single sector (80% exports) creates extreme vulnerability 
        to demand shocks, trade policy changes, or automation threats.
        
        Strategic Calculations:
        - Export dominance: $50B garments (80% of $62B total exports), 2nd globally after China
        - Employment: 4M workers (mostly women 80%), 40% of industrial employment, 15% total workforce
        - Labor costs: $113/month minimum (vs China $400+, Vietnam $200, Cambodia $190)
        - EU market: 60% exports, GSP duty-free access critical (withdrawal threat = leverage)
        - China+1 beneficiary: Western diversification from China, but Vietnam competition $39B
        - Rana Plaza impact: 2013 collapse 1,134 deaths → Accord safety improvements (+15-20% costs)
        - Concentration risk: 80% export dependence on single sector, automation threat, demand volatility
        - Competitiveness erosion: Ethiopia Chinese investment, automation, wage pressure from protests
        
        Returns:
            Dictionary containing:
            - export_value: $50B annually (80% of total)
            - global_rank: 2nd after China
            - employment: 4M workers (80% women)
            - labor_cost_advantage: 0.72 (vs China)
            - eu_market_share: 60% of exports
            - concentration_vulnerability: 0.88 (single sector dependency)
            - competitiveness: 0.68 (eroding from wage/safety costs)
            - automation_threat: 0.65 (medium-term displacement risk)
        """
        return {
            "framework": "garment_manufacturing_dominance",
            "timestamp": datetime.now().isoformat(),
            
            # Export metrics
            "export_value_billions": 50.0,  # $50B annually
            "export_share_total": 0.80,  # 80% of $62B total exports
            "global_rank": 2,  # After China
            "primary_markets": ["EU", "USA", "Canada", "Japan"],
            "eu_market_share": 0.60,  # 60% exports to EU
            
            # Employment
            "employment_millions": 4.0,  # 4M workers
            "women_workers_share": 0.80,  # 80% female workforce
            "industrial_employment_share": 0.40,  # 40% of industrial jobs
            "total_workforce_share": 0.15,  # 15% of total workforce
            
            # Competitiveness
            "minimum_wage_monthly": 113,  # $113 (2023 compromise)
            "china_wage_monthly": 400,  # $400+ in China
            "vietnam_wage_monthly": 200,  # $200 Vietnam
            "labor_cost_advantage": 0.72,  # vs China (113/400)
            "productivity_gap": 0.65,  # Lower than Vietnam/China
            
            # Trade access
            "eu_gsp_status": "active",  # Duty-free access critical
            "gsp_withdrawal_threat": 0.55,  # Post-2024 protests labor rights pressure
            "us_market_share": 0.25,  # 25% exports to US
            "tariff_disadvantage_us": 0.15,  # 15% average US tariff (no GSP)
            
            # Historical context
            "rana_plaza_deaths": 1134,  # 2013 collapse
            "accord_inspections": 2000,  # Factories inspected 2013-2023
            "safety_cost_increase": 0.18,  # 15-20% cost increase from improvements
            "brand_pressure": 0.70,  # Western brands demand compliance
            
            # Competition
            "vietnam_garment_exports": 39.0,  # $39B Vietnam competition
            "cambodia_exports": 11.0,  # $11B Cambodia
            "ethiopia_chinese_investment": "growing",  # New competitor
            "china_plus_one_position": 0.75,  # Primary China alternative
            
            # Vulnerabilities
            "concentration_vulnerability": 0.88,  # 80% export dependence single sector
            "automation_threat": 0.65,  # Medium-term job displacement
            "demand_shock_exposure": 0.80,  # Western recession = collapse
            "wage_pressure": 0.70,  # 2023 protests, future demands
            "competitiveness_erosion": 0.68,  # Rising costs, productivity gap
            
            # Strategic position
            "sector_criticality": 0.95,  # Economy depends on garments
            "diversification_progress": 0.25,  # Limited beyond garments
            "upgrading_trajectory": 0.45,  # Slow move to higher value
            "sustainability_pressure": 0.60,  # Environmental standards rising
            
            "assessment": "Bangladesh garment dominance ($50B, 80% exports, 2nd globally) provides "
                         "economic foundation with 4M jobs (80% women) but creates extreme single-sector "
                         "vulnerability (0.88). China+1 positioning (0.75) drives growth but Vietnam ($39B) "
                         "and Ethiopia competition threaten. Rana Plaza legacy improved safety (+18% costs) "
                         "while labor costs rise ($113 minimum, protests demand more) eroding competitiveness "
                         "(0.68). EU GSP access critical (60% exports) with withdrawal threat (0.55) post-2024 "
                         "protests. Automation (0.65 threat) and demand shocks (0.80 exposure) risk economic "
                         "model. Diversification minimal (0.25), upgrading slow (0.45). Garment dependency "
                         "simultaneously strength and Achilles heel for 173M population."
        }
    
    def climate_sea_level_vulnerability(self) -> Dict:
        """
        Framework: Climate Sea Level Vulnerability
        
        Context:
        Bangladesh faces existential threat from climate change as world's most vulnerable large nation 
        to sea level rise. The Ganges-Brahmaputra-Meghna delta (world's largest, 230 rivers) sits mostly 
        <10m above sea level with 20% of territory (where 30M live) at risk from 1m rise by 2050. IPCC 
        projects 0.5-1m rise by 2050, 1-2m by 2100 could displace 20-40M creating world's largest climate 
        refugee crisis.
        
        Cyclones kill thousands despite improved early warning (Cyclone Nargis 2008 Myanmar 138K deaths 
        vs Sidr 2007 Bangladesh 3,500 shows preparedness gains). Annual flooding affects 20-30% of country, 
        displacing millions, destroying crops. Salinity intrusion from sea level rise is rendering coastal 
        farmland unusable - 1M hectares already affected, threatening rice production (160M depend on).
        
        The Sundarbans mangrove forest (world's largest, UNESCO site) provides natural protection but 
        faces erosion from sea level rise and upstream water flow reduction from Indian dams. Bangladesh 
        contributes 0.5% global emissions but suffers disproportionately - classic climate injustice. 
        Adaptation efforts (coastal embankments, cyclone shelters, floating gardens) cost $5-10B annually 
        but insufficient for projected impacts.
        
        Climate migration already underway - 2,000 daily move to Dhaka slums from coastal areas. International 
        climate finance promised $100B annually (Paris Agreement) but Bangladesh receives fraction. The 
        specter of 160M climate refugees has no global precedent or solution - neighboring India building 
        border walls, not shelters.
        
        Strategic Calculations:
        - Territory at risk: 20% (where 30M live) from 1m sea level rise by 2050
        - IPCC projections: 0.5-1m by 2050, 1-2m by 2100
        - Potential displacement: 20-40M by 2050 (world's largest climate refugee crisis)
        - Annual flooding: 20-30% of country affected, millions displaced
        - Cyclone threat: 10-15 per year, Sidr 2007 killed 3,500 (preparedness improving)
        - Salinity intrusion: 1M hectares farmland affected, rice production threatened
        - Sundarbans erosion: Mangrove protection degrading, UNESCO site at risk
        - Emissions responsibility: 0.5% global but extreme vulnerability (climate injustice)
        - Adaptation costs: $5-10B annually needed, insufficient for projected impacts
        - Climate migration: 2,000 daily to Dhaka, 400K annually
        
        Returns:
            Dictionary containing:
            - territory_at_risk: 20% from 1m rise
            - population_displaced_2050: 20-40M projection
            - annual_flood_affected: 25% country average
            - cyclone_deaths_trend: Declining (preparedness)
            - salinity_hectares: 1M affected
            - adaptation_funding_gap: 0.70 (needs vs available)
            - refugee_crisis_scale: 0.95 (unprecedented)
            - international_support: 0.30 (insufficient)
        """
        return {
            "framework": "climate_sea_level_vulnerability",
            "timestamp": datetime.now().isoformat(),
            
            # Sea level rise threat
            "territory_below_10m": 0.20,  # 20% of country
            "population_at_risk_millions": 30.0,  # 30M in vulnerable zones
            "ipcc_rise_2050_meters": 0.75,  # 0.5-1m range
            "ipcc_rise_2100_meters": 1.5,  # 1-2m range
            "displacement_projection_2050": 30_000_000,  # 20-40M range
            "displacement_projection_2100": 60_000_000,  # Potential 60M+
            
            # Flooding
            "annual_flood_area": 0.25,  # 20-30% country affected annually
            "monsoon_displacement_annual": 5_000_000,  # 5M displaced each monsoon
            "agricultural_loss_annual": 2_000_000_000,  # $2B crop damage
            "flood_preparedness": 0.65,  # Improving but insufficient
            
            # Cyclones
            "cyclones_per_year": 12,  # 10-15 annually
            "category_4_5_frequency": 2,  # Major cyclones per year
            "cyclone_sidr_2007_deaths": 3500,  # Down from historical 300K+ (1970 Bhola)
            "cyclone_preparedness": 0.75,  # Early warning systems effective
            "shelter_capacity_millions": 3.0,  # 3M capacity vs 30M at risk
            
            # Salinity intrusion
            "salinity_affected_hectares": 1_000_000,  # 1M hectares
            "coastal_farmland_lost": 0.15,  # 15% coastal agriculture unusable
            "rice_production_threat": 0.40,  # 40% of rice areas at risk
            "drinking_water_salinity": 0.30,  # 30% coastal wells compromised
            
            # Sundarbans mangrove
            "sundarbans_area_km2": 10_000,  # World's largest mangrove
            "unesco_status": True,
            "erosion_rate_annual": 0.02,  # 2% loss per year
            "storm_protection_value": 0.80,  # Reduces surge impact 80%
            "tiger_habitat_loss": 0.40,  # Bengal tigers threatened
            
            # Climate injustice
            "global_emissions_share": 0.005,  # 0.5% of global emissions
            "vulnerability_rank": 1,  # Most vulnerable large nation
            "per_capita_emissions_tons": 0.6,  # vs US 15, China 8
            "climate_injustice_ratio": 0.995,  # Suffers 99.5% more than causes
            
            # Adaptation efforts
            "coastal_embankments_km": 5000,  # 5,000 km built
            "embankment_effectiveness": 0.50,  # Many breached/outdated
            "cyclone_shelters": 4000,  # 4,000 shelters (insufficient)
            "floating_gardens": "expanding",  # Innovative adaptation
            "adaptation_budget_annual": 1_500_000_000,  # $1.5B actual
            "adaptation_need_annual": 7_000_000_000,  # $5-10B needed
            "funding_gap": 0.79,  # 79% gap
            
            # Climate migration
            "daily_climate_migrants": 2000,  # 2,000 daily to Dhaka
            "annual_climate_migration": 400_000,  # 400K annually
            "dhaka_slum_population": 5_000_000,  # 5M in slums (many climate refugees)
            "climate_migration_projection_2050": 20_000_000,  # 20M internal displacement
            
            # International response
            "paris_agreement_commitment": 100_000_000_000,  # $100B annually promised
            "bangladesh_received_annual": 500_000_000,  # $500M actual
            "green_climate_fund_share": 0.02,  # 2% of GCF despite extreme vulnerability
            "loss_damage_recognition": "insufficient",  # COP27 fund created but unfunded
            
            # Regional impact
            "india_border_wall": True,  # India building walls not shelters
            "myanmar_rohingya_precedent": 0.90,  # Neighbors reject refugees
            "regional_refugee_capacity": 0.10,  # Minimal willingness
            "global_precedent": "none",  # No plan for 160M climate refugees
            
            # Strategic vulnerabilities
            "existential_threat_level": 0.95,  # Climate change existential
            "adaptation_sufficiency": 0.30,  # Grossly insufficient
            "international_support": 0.25,  # Far below needs
            "refugee_crisis_scale": 0.95,  # Unprecedented potential
            "timeframe_urgency": 0.85,  # 2050 critical threshold
            
            "assessment": "Bangladesh faces existential climate threat as world's most vulnerable large "
                         "nation (rank 1, 0.5% emissions but extreme exposure). Sea level rise threatens "
                         "20% territory where 30M live - IPCC 0.5-1m by 2050 could displace 20-40M creating "
                         "unprecedented refugee crisis (0.95 scale). Annual flooding affects 25% country, "
                         "cyclones kill thousands despite preparedness (0.75, Sidr 2007 3,500 deaths down "
                         "from Bhola 1970 300K). Salinity intrusion ruined 1M hectares farmland, threatens "
                         "40% rice production. Sundarbans mangrove (world's largest) eroding 2% annually. "
                         "Climate migration 2,000 daily (400K annually) to Dhaka slums. Adaptation needs "
                         "$7B annually but receives $1.5B (79% gap, international support 0.25). India "
                         "building border walls not shelters - no global plan for potential 160M climate "
                         "refugees by 2100. Existential threat (0.95) with insufficient response (0.30)."
        }
    
    def rohingya_refugee_crisis(self) -> Dict:
        """
        Framework: Rohingya Refugee Crisis
        
        Context:
        Bangladesh hosts 1 million Rohingya refugees from Myanmar in Cox's Bazar camps (world's largest 
        refugee settlement), following Myanmar military clearance operations August 2017 (UN calls genocide). 
        The influx of 750K in weeks overwhelmed Bangladesh's capacity - camps designed for 250K now hold 
        1M in 13 sq km with density 40,000/km² (4X Manhattan). Pre-existing 200-500K Rohingya from earlier 
        waves (1978, 1991-92) were never integrated.
        
        Bangladesh refuses integration/citizenship (Rohingya are "Myanmar's problem"), keeping refugees 
        in camps with movement restrictions despite international criticism. The 2019 Bhashan Char island 
        relocation (20K moved to cyclone-prone island) faced condemnation as "forced displacement." 
        Repatriation attempts failed - Myanmar refuses, Rohingya refuse unsafe return without citizenship 
        guarantees (denied by Myanmar's 1982 law).
        
        International support declining - UNHCR/WFP funding cuts reduce rations, education, healthcare. 
        Bangladesh receives $1B annually in aid but claims $1.5B annual cost. Host community resentment 
        grows as Rohingya compete for jobs, resources in Cox's Bazar (one of Bangladesh's poorest regions). 
        Security concerns emerge - trafficking, radicalization risks in overcrowded camps, 2021 attempted 
        Rohingya insurgent recruitment.
        
        The crisis highlights Bangladesh's limited leverage - Myanmar ignores international pressure, 
        China/Russia block UN action, ASEAN ineffective. Bangladesh cannot force return, cannot integrate 
        (political suicide domestically), cannot afford indefinite hosting. Frozen crisis with no solution 
        in sight creates permanent humanitarian disaster.
        
        Strategic Calculations:
        - Refugee population: 1M (750K from 2017, 200-500K earlier waves)
        - Camp density: 40,000/km² in 13 sq km (4X Manhattan density)
        - Designed capacity: 250K (now holding 1M = 4X overcrowding)
        - Annual cost: $1.5B claimed vs $1B international funding (33% gap)
        - Repatriation attempts: All failed (Myanmar refuses, Rohingya refuse unsafe return)
        - Integration: Refused by Bangladesh (citizenship denied, movement restricted)
        - Bhashan Char: 20K relocated to cyclone-prone island (international condemnation)
        - Host community resentment: Rising (job competition, resource strain)
        - Security risks: Trafficking, radicalization, 2021 insurgent recruitment attempt
        - International leverage: Minimal (China/Russia block UN, ASEAN ineffective)
        
        Returns:
            Dictionary containing:
            - refugee_population: 1M total
            - camp_density: 40,000/km² (extreme)
            - funding_gap: 0.33 (needs vs support)
            - repatriation_prospects: 0.10 (effectively frozen)
            - integration_willingness: 0.05 (refused)
            - host_community_tension: 0.75 (rising)
            - international_leverage: 0.20 (minimal)
            - crisis_permanence: 0.85 (no solution visible)
        """
        return {
            "framework": "rohingya_refugee_crisis",
            "timestamp": datetime.now().isoformat(),
            
            # Refugee population
            "total_refugees": 1_000_000,  # 1M total
            "2017_influx": 750_000,  # 750K from Aug-Dec 2017
            "pre_existing_refugees": 300_000,  # 200-500K from 1978, 1991-92 waves
            "children_percentage": 0.55,  # 55% children
            "births_in_camps_annual": 40_000,  # 40K births per year in camps
            
            # Myanmar clearance operations
            "clearance_operation_date": "2017-08",
            "un_genocide_determination": True,  # UN Fact-Finding Mission 2018
            "villages_burned": 392,  # 392 Rohingya villages destroyed
            "deaths_estimated": 25_000,  # 10-25K killed (estimate)
            "rape_cases_documented": 18_000,  # Systematic sexual violence
            
            # Camp conditions
            "camp_location": "Cox's Bazar",
            "camp_area_km2": 13,  # 13 sq km
            "camp_density_per_km2": 40_000,  # 4X Manhattan (10K/km²)
            "designed_capacity": 250_000,  # Originally for 250K
            "overcrowding_ratio": 4.0,  # 4X capacity
            "shelter_quality": "temporary",  # Bamboo/tarpaulin after 7 years
            
            # Humanitarian conditions
            "clean_water_access": 0.60,  # 60% adequate access
            "sanitation_ratio": 20,  # 20 people per toilet (standard 20)
            "malnutrition_rate": 0.25,  # 25% children malnourished
            "education_access": 0.35,  # 35% children in education
            "healthcare_facilities": 120,  # 120 clinics for 1M
            
            # Funding
            "annual_cost_claimed": 1_500_000_000,  # $1.5B Bangladesh claims
            "international_funding_annual": 1_000_000_000,  # $1B from donors
            "funding_gap": 0.33,  # 33% shortfall
            "unhcr_budget_cuts_2023": 0.30,  # 30% cuts = ration reductions
            "wfp_ration_reduction": 0.25,  # 25% food ration cuts
            
            # Repatriation attempts
            "repatriation_attempts": 5,  # 5 attempts since 2018
            "refugees_returned": 0,  # Zero voluntary returns
            "myanmar_cooperation": 0.05,  # Myanmar refuses responsibility
            "rohingya_willingness": 0.10,  # Refuse without safety guarantees
            "citizenship_prospects": 0.02,  # Myanmar 1982 law denies
            "repatriation_realistic_timeline": "none",  # No viable timeline
            
            # Bangladesh policy
            "integration_policy": "refused",  # No integration/citizenship
            "movement_restrictions": True,  # Confined to camps
            "work_permits": False,  # No legal right to work
            "education_restrictions": True,  # Limited to primary, no certification
            "political_sensitivity": 0.90,  # Integration = political suicide
            
            # Bhashan Char island
            "bhashan_char_relocated": 20_000,  # 20K moved to island
            "island_cyclone_risk": 0.85,  # Highly vulnerable
            "voluntary_relocation": 0.30,  # Many pressured/coerced
            "international_condemnation": 0.80,  # Criticized as forced displacement
            "island_accessibility": 0.40,  # 2 hours boat from mainland
            
            # Host community impact
            "cox_bazar_population": 2_500_000,  # 2.5M local population
            "refugee_local_ratio": 0.40,  # 1M refugees vs 2.5M locals
            "poverty_rate_region": 0.35,  # Cox's Bazar one of poorest
            "job_competition": 0.75,  # Rohingya compete for informal work
            "resource_strain": 0.80,  # Water, firewood, land pressure
            "host_resentment": 0.75,  # Rising tensions
            "local_economic_impact": 0.50,  # Some benefits from aid economy
            
            # Security concerns
            "trafficking_incidents": "rising",  # Human trafficking networks
            "radicalization_risk": 0.55,  # Overcrowded camps breeding ground
            "insurgent_recruitment_2021": True,  # ARSA attempted recruitment
            "crime_rate_camps": 0.65,  # Murder, rape, robbery common
            "gang_control": 0.60,  # Criminal networks control camp areas
            
            # International dynamics
            "china_position": "block",  # Blocks UN Security Council action
            "russia_position": "block",  # Supports Myanmar
            "us_pressure_myanmar": 0.40,  # Sanctions ineffective
            "asean_effectiveness": 0.15,  # Myanmar ignores ASEAN consensus
            "icc_investigation": "ongoing",  # International Criminal Court case
            "icj_gambia_case": "ongoing",  # The Gambia vs Myanmar genocide case
            
            # Bangladesh leverage
            "leverage_over_myanmar": 0.10,  # Minimal
            "leverage_over_donors": 0.40,  # Can threaten refugee movements
            "unilateral_options": 0.15,  # Limited (cannot force return/integration)
            "international_sympathy": 0.60,  # Recognition of burden but insufficient support
            
            # Crisis permanence
            "solution_prospects": 0.10,  # Effectively frozen
            "crisis_duration_years": 7,  # Since 2017 (longer if count earlier waves)
            "permanent_settlement_trajectory": 0.85,  # Likely permanent
            "second_generation_issue": 0.70,  # Children born in camps (stateless)
            
            # Strategic burden
            "humanitarian_burden": 0.90,  # Extreme for Bangladesh capacity
            "political_burden": 0.85,  # Domestic resentment, international pressure
            "economic_burden": 0.75,  # $1.5B annual = 0.3% GDP
            "security_burden": 0.65,  # Trafficking, radicalization risks
            "leverage_gained": 0.25,  # Minimal international leverage despite burden
            
            "assessment": "Bangladesh hosts 1M Rohingya refugees (750K from 2017 Myanmar genocide, "
                         "300K earlier waves) in Cox's Bazar camps - world's largest refugee settlement "
                         "with extreme 40,000/km² density (4X Manhattan, 4X designed capacity). Annual "
                         "cost $1.5B vs $1B international funding (33% gap, declining). Repatriation "
                         "failed (0.10 prospects) - Myanmar refuses responsibility, Rohingya refuse "
                         "unsafe return without citizenship (denied by 1982 law). Bangladesh refuses "
                         "integration (0.05 willingness, political suicide) keeping refugees confined. "
                         "Bhashan Char island relocation (20K to cyclone-prone area) condemned. Host "
                         "community resentment rising (0.75) as Cox's Bazar poorest region faces job "
                         "competition. Security risks (0.65) from trafficking, radicalization, crime. "
                         "China/Russia block UN action, ASEAN ineffective (0.15), Bangladesh leverage "
                         "minimal (0.10). Crisis permanence 0.85 - no solution visible, second generation "
                         "stateless children. Humanitarian burden (0.90) creates permanent disaster."
        }
    
    def sheikh_hasina_autocracy(self) -> Dict:
        """
        Framework: Sheikh Hasina Autocracy and 2024 Transition
        
        Context:
        Sheikh Hasina dominated Bangladesh politics for 15 years (2009-2024) as world's longest-serving 
        female leader, transforming from democratic election victory to increasingly autocratic rule. 
        Daughter of independence leader Sheikh Mujibur Rahman (assassinated 1975), she leveraged Awami 
        League's liberation war legacy to consolidate power through suppression of opposition Bangladesh 
        Nationalist Party (BNP) and systematic erosion of democratic institutions.
        
        The 2014 and 2018 elections were widely considered fraudulent - BNP boycotted 2014 (153 of 300 
        seats uncontested), 2018 saw midnight ballot stuffing and 82% turnout impossibility. Opposition 
        leader Khaleda Zia (BNP, Hasina's archrival) imprisoned 2018-2020 on corruption charges (political 
        persecution). Enforced disappearances (600+ since 2009 by Rapid Action Battalion, RAB), extrajudicial 
        killings (2,000+ "crossfire" deaths), and press suppression (Digital Security Act 2018 jailed 
        journalists) characterized the regime.
        
        Economic growth (6-7% annual, garment exports doubling) provided legitimacy alongside infrastructure 
        mega-projects (Padma Bridge $3.6B, Dhaka Metro, Rooppur nuclear plant). India's strong backing 
        (Hasina suppressed Islamist militants, cooperated on northeastern insurgents) and China's infrastructure 
        investment created external support despite Western criticism. US visa restrictions 2023 and EU 
        pressure on labor rights ineffective deterrents.
        
        August 2024 student protests over government job quotas (30% for liberation war descendants) 
        spiraled into mass uprising after violent crackdown killed 300+. Military refused to fire on 
        protesters and orchestrated Hasina's resignation/flight to India (August 5), installing interim 
        government under Nobel laureate Muhammad Yunus. The rapid collapse exposed authoritarian fragility - 
        15 years of control evaporated in weeks when coercive apparatus cracked.
        
        Strategic Calculations:
        - Rule duration: 15 years (2009-2024), longest-serving female leader globally
        - Electoral fraud: 2014 uncontested 153 seats, 2018 midnight ballot stuffing
        - Opposition suppression: Khaleda Zia imprisoned, BNP systematically persecuted
        - Enforced disappearances: 600+ by RAB since 2009
        - Extrajudicial killings: 2,000+ "crossfire" deaths
        - Press suppression: Digital Security Act 2018, journalist arrests
        - Economic growth: 6-7% annual, garment exports doubled
        - India backing: 0.85 (strategic ally, suppressed militants, insurgents)
        - China investment: Padma Bridge $3.6B, infrastructure projects
        - 2024 protests: August student uprising, 300+ killed, military refused orders
        - Collapse: August 5 resignation/flight to India, Yunus interim government
        
        Returns:
            Dictionary containing:
            - rule_duration_years: 15 (2009-2024)
            - electoral_legitimacy: 0.25 (2014/2018 fraud)
            - repression_intensity: 0.85 (disappearances, killings)
            - economic_performance: 0.70 (growth provided legitimacy)
            - india_support: 0.85 (strategic backing)
            - international_pressure: 0.50 (ineffective)
            - collapse_rapidity: 0.95 (15 years to weeks)
            - authoritarian_fragility: 0.90 (coercion dependence)
        """
        return {
            "framework": "sheikh_hasina_autocracy",
            "timestamp": datetime.now().isoformat(),
            
            # Rule characteristics
            "tenure_start": "2009-01",
            "tenure_end": "2024-08-05",
            "rule_duration_years": 15.5,
            "global_rank_female_leader": 1,  # Longest-serving
            "previous_tenure": "1996-2001",  # First term
            "total_years_power": 20.5,  # Combined tenures
            
            # Family legacy
            "father": "Sheikh Mujibur Rahman",  # Independence leader
            "father_assassination": "1975-08-15",  # Killed with family
            "liberation_war_legitimacy": 0.80,  # Awami League liberation legacy
            "dynastic_politics": 0.85,  # AL vs BNP dynastic rivalry
            
            # Electoral manipulation
            "2009_election_legitimacy": 0.75,  # Relatively fair victory
            "2014_election_legitimacy": 0.20,  # BNP boycott, 153 uncontested
            "2014_uncontested_seats": 153,  # of 300 total
            "2018_election_legitimacy": 0.15,  # Midnight ballot stuffing
            "2018_reported_turnout": 0.82,  # 82% (impossibly high)
            "2018_al_seats": 288,  # of 300 (96%)
            "opposition_access": 0.25,  # BNP systematically blocked
            
            # Opposition suppression
            "khaleda_zia_imprisonment": "2018-2020",  # BNP leader jailed
            "khaleda_charges": "corruption",  # Political persecution
            "bnp_leaders_arrested": 500,  # Estimate since 2014
            "opposition_activists_killed": 150,  # Political violence
            "bnp_organizational_capacity": 0.30,  # Severely weakened
            
            # Repression apparatus
            "enforced_disappearances": 600,  # Since 2009 (Odhikar NGO count)
            "rapid_action_battalion_rab": True,  # Primary disappearance unit
            "us_rab_sanctions_2021": True,  # Human rights violations
            "crossfire_deaths": 2000,  # "Encounter killings"
            "torture_systematic": 0.80,  # Widespread in detention
            
            # Press suppression
            "digital_security_act": "2018",  # Draconian cyber law
            "journalists_arrested": 200,  # Under DSA since 2018
            "self_censorship": 0.85,  # Media fear
            "al_jazeera_banned": True,  # 2024 banned over coverage
            "press_freedom_rank": 163,  # of 180 (RSF 2024)
            
            # Judicial control
            "judicial_independence": 0.25,  # Courts controlled
            "chief_justice_control": 0.80,  # Aligned with government
            "fair_trial_access": 0.30,  # Opposition denied
            "rule_of_law_index": 0.40,  # Weak (WJP 2023)
            
            # Economic performance
            "gdp_growth_average": 0.065,  # 6.5% annual
            "garment_exports_growth": 2.0,  # Doubled under rule
            "poverty_reduction": 0.15,  # 15% reduction (40%→25%)
            "infrastructure_projects": ["Padma Bridge", "Dhaka Metro", "Rooppur Nuclear"],
            "economic_legitimacy": 0.70,  # Growth provided support
            
            # India relationship
            "india_backing_strength": 0.85,  # Strong strategic ally
            "islamist_suppression": 0.90,  # Crackdown on militants (India priority)
            "northeastern_insurgent_cooperation": 0.80,  # Denied haven to Indian rebels
            "transit_rights_india": True,  # Allowed Indian goods transit
            "water_disputes_managed": 0.50,  # India controls but avoided escalation
            "india_refuge_2024": True,  # Fled to India August 5
            
            # China relationship
            "china_investment_billions": 10.0,  # $10B+ infrastructure
            "padma_bridge_cost": 3.6,  # $3.6B (China withdrew, self-funded)
            "belt_road_participation": 0.70,  # Active participant
            "china_backing_strength": 0.65,  # Economic partner
            
            # International pressure
            "us_visa_restrictions_2023": True,  # Election-related sanctions
            "eu_gsp_threat": 0.55,  # Labor rights pressure
            "un_criticism": 0.60,  # Human rights concerns
            "western_leverage": 0.40,  # Limited (India/China counter)
            "sanctions_effectiveness": 0.25,  # Ineffective
            
            # 2024 protests
            "protest_trigger": "quota_reform",  # 30% government jobs for liberation descendants
            "protest_start": "2024-07",  # July 2024
            "student_leadership": True,  # University students led
            "deaths_estimate": 300,  # 300+ killed in crackdown
            "internet_shutdown": True,  # Nationwide blackout
            "curfew_imposed": True,  # Army deployed
            
            # Military role
            "military_loyalty_2024": 0.40,  # Refused to fire on protesters
            "chief_of_army_waker_uz_zaman": True,  # Facilitated transition
            "military_political_role": 0.75,  # Kingmaker
            "hasina_resignation_date": "2024-08-05",
            "flight_to_india": True,  # Helicopter to India
            
            # Interim government
            "interim_leader": "Muhammad Yunus",  # Nobel laureate
            "yunus_legitimacy": 0.75,  # Respected but untested
            "hasina_persecution_risk": 0.70,  # Arrested if returns
            "transition_timeline": "uncertain",  # Elections TBD
            "al_organizational_survival": 0.60,  # Party intact but leaderless
            
            # Authoritarian dynamics
            "coercion_dependence": 0.90,  # Rule based on repression
            "popular_legitimacy": 0.35,  # Economic gains vs repression
            "elite_cohesion": 0.50,  # Fractured when military defected
            "collapse_rapidity": 0.95,  # 15 years to weeks
            "authoritarian_fragility": 0.90,  # Exposed when coercion failed
            
            # Legacy assessment
            "economic_development": 0.70,  # Real gains (GDP, poverty, infrastructure)
            "democratic_erosion": 0.85,  # Severe institutional damage
            "human_rights_record": 0.15,  # Abysmal (disappearances, killings)
            "india_strategic_value": 0.85,  # Delivered for India
            "liberation_legacy_squandered": 0.80,  # Father's vision betrayed
            
            "assessment": "Sheikh Hasina's 15-year rule (2009-2024, longest female leader globally) "
                         "transformed from democratic victory to autocracy through electoral fraud (2014 "
                         "153 uncontested, 2018 ballot stuffing, legitimacy 0.20), opposition suppression "
                         "(Khaleda Zia imprisoned, 500 BNP arrests), and systematic repression (600 "
                         "disappearances, 2,000 crossfire deaths, RAB US-sanctioned 2021). Digital Security "
                         "Act 2018 silenced press (163/180 freedom rank). Economic growth (6.5% annual, "
                         "garment doubled, poverty 40%→25%) and infrastructure (Padma Bridge $3.6B, Metro) "
                         "provided legitimacy (0.70). India backing (0.85) for Islamist suppression and "
                         "China investment ($10B) countered Western pressure (0.40 leverage). August 2024 "
                         "student protests (quota reform) killed 300+ but military refused orders (0.40 "
                         "loyalty), forcing August 5 resignation/flight to India. Yunus interim government. "
                         "Collapse rapidity (0.95) exposed authoritarian fragility (0.90) - 15 years of "
                         "coercion-based rule (0.90 dependence) evaporated when apparatus cracked."
        }
    
    def india_water_dependency(self) -> Dict:
        """
        Framework: India Water Dependency
        
        Context:
        Bangladesh's geography creates extreme water dependency on India - 54 transboundary rivers 
        (Ganges, Brahmaputra, Teesta) flow from India/Himalayas with India controlling upstream flows. 
        The Ganges alone provides 35% of Bangladesh's freshwater, while the Brahmaputra carries 50% 
        of total river flows. India's Farakka Barrage (built 1975, 18km from Bangladesh border) diverts 
        Ganges water to flush silt from Kolkata port, reducing dry season flow to Bangladesh by 50-75%.
        
        The 1996 Ganges Water Treaty allocates flows based on availability but favors India (35,000 cubic 
        feet/second vs Bangladesh 34,500 during critical March-May). Bangladesh receives severely reduced 
        flows in dry season - Ganges flow at Hardinge Bridge drops to 10,000 cfs (vs natural 70,000 cfs), 
        causing irrigation failures, drinking water salinity, and fisheries collapse in southwest affecting 
        35M people.
        
        Teesta River dispute remains deadlocked despite 2011 near-agreement - West Bengal CM Mamata Banerjee 
        blocked treaty requiring 50% share to Bangladesh (India offered 37.5%). China's upstream dam building 
        on Brahmaputra (Tibet) compounds fears - potential flow reduction 15-30% though not yet realized. 
        Bangladesh has zero leverage - cannot retaliate militarily or economically, appeals to international 
        law (1997 UN Watercourses Convention) ineffective as India not signatory.
        
        Climate change intensifies crisis - monsoon floods overwhelm (too much water) while dry season 
        droughts worsen (too little). Arsenic contamination affects 40M from groundwater over-extraction 
        (response to surface water scarcity). The water dependency creates permanent vulnerability - 
        Bangladesh's survival literally flows through Indian hands without reciprocal leverage or legal 
        recourse.
        
        Strategic Calculations:
        - Transboundary rivers: 54 from India/Himalayas (Ganges, Brahmaputra, Teesta primary)
        - Ganges freshwater share: 35% of Bangladesh total
        - Brahmaputra flow share: 50% of total river flows
        - Farakka Barrage: 1975 built, reduces dry season flow 50-75%
        - 1996 Treaty allocation: India 35,000 cfs vs Bangladesh 34,500 (dry season)
        - Dry season reduction: Hardinge Bridge 70,000 cfs → 10,000 cfs actual
        - Southwest affected: 35M people (irrigation, drinking water, fisheries)
        - Teesta dispute: Deadlocked since 2011 (West Bengal blocks 50% share)
        - China Brahmaputra dams: Potential 15-30% flow reduction
        - Bangladesh leverage: 0.10 (no retaliation capacity)
        
        Returns:
            Dictionary containing:
            - transboundary_rivers: 54 total from India
            - ganges_dependency: 0.35 (35% freshwater)
            - farakka_flow_reduction: 0.65 (50-75% dry season)
            - treaty_fairness: 0.45 (favors India)
            - southwest_affected_millions: 35M
            - teesta_dispute_resolution: 0.10 (deadlocked)
            - china_brahmaputra_threat: 0.40 (potential future)
            - bangladesh_leverage: 0.10 (minimal)
        """
        return {
            "framework": "india_water_dependency",
            "timestamp": datetime.now().isoformat(),
            
            # River geography
            "transboundary_rivers": 54,  # From India/Himalayas
            "ganges_importance": 0.35,  # 35% Bangladesh freshwater
            "brahmaputra_importance": 0.50,  # 50% total river flows
            "meghna_importance": 0.15,  # 15% (joins Ganges-Brahmaputra)
            "india_upstream_control": 0.95,  # Near-total control
            
            # Farakka Barrage
            "farakka_built": 1975,
            "farakka_distance_km": 18,  # 18km from Bangladesh border
            "farakka_purpose": "flush Kolkata port silt",
            "dry_season_reduction": 0.65,  # 50-75% reduction
            "hardinge_bridge_natural_flow": 70_000,  # 70K cubic feet/second
            "hardinge_bridge_actual_flow": 10_000,  # 10K cfs (dry season)
            "flow_reduction_ratio": 0.86,  # 86% reduction worst case
            
            # 1996 Ganges Water Treaty
            "treaty_year": 1996,
            "treaty_duration": 30,  # 30 years (expires 2026)
            "india_allocation_cfs": 35_000,  # March-May critical period
            "bangladesh_allocation_cfs": 34_500,  # Slightly less
            "allocation_ratio": 0.50,  # Near-equal but India advantaged
            "treaty_fairness": 0.45,  # Favors India (upstream advantage)
            "implementation_compliance": 0.60,  # India sometimes exceeds allocation
            
            # Dry season impacts
            "dry_season_months": ["March", "April", "May"],
            "southwest_population_affected": 35_000_000,  # 35M people
            "irrigation_failure_area_hectares": 500_000,  # 500K hectares
            "drinking_water_salinity": 0.40,  # 40% wells saline
            "fisheries_collapse": 0.50,  # 50% catch decline
            "agricultural_loss_annual": 1_000_000_000,  # $1B
            
            # Teesta River dispute
            "teesta_importance": "critical",  # Northern Bangladesh lifeline
            "teesta_bangladesh_dependency": 0.90,  # 90% economy northern region
            "2011_near_agreement": True,  # PM Singh ready to sign
            "mamata_banerjee_block": True,  # West Bengal CM vetoed
            "bangladesh_demand_share": 0.50,  # 50-50 split
            "india_offer": 0.375,  # 37.5% to Bangladesh
            "west_bengal_water_stress": 0.75,  # Domestic political pressure
            "teesta_deadlock_duration": 13,  # Years since 2011
            "resolution_prospects": 0.10,  # Effectively frozen
            
            # Monsoon flooding
            "monsoon_flood_contribution": 0.70,  # 70% from Indian runoff
            "embankment_breaches_annual": 50,  # Overwhelmed by Indian flows
            "flood_damage_annual": 2_000_000_000,  # $2B average
            "too_much_too_little_paradox": True,  # Monsoon floods, dry season droughts
            
            # China Brahmaputra threat
            "china_dams_brahmaputra": 11,  # Upstream in Tibet
            "china_planned_mega_dam": True,  # Great Bend mega-project
            "potential_flow_reduction": 0.25,  # 15-30% estimate
            "china_data_sharing": False,  # Refuses flow/dam data
            "india_bangladesh_shared_concern": 0.80,  # Common China water threat
            "trilateral_cooperation": 0.15,  # Minimal China-India-Bangladesh talks
            
            # Arsenic contamination
            "arsenic_affected_millions": 40,  # 40M people
            "arsenic_source": "groundwater over-extraction",  # Response to surface scarcity
            "shallow_tubewell_contamination": 0.60,  # 60% contaminated
            "deep_tubewell_solution": "expensive",  # $500+ per well
            "health_crisis": 0.75,  # Cancer, skin lesions widespread
            
            # Climate change interaction
            "monsoon_intensification": 0.30,  # 30% heavier rainfall projected
            "dry_season_extended": 0.25,  # 25% longer droughts
            "glacier_melt_reduction_2100": 0.50,  # Himalayan glaciers 50% loss
            "peak_water_timing": "2050-2070",  # Then permanent decline
            "compound_vulnerability": 0.85,  # Climate multiplies water stress
            
            # Bangladesh leverage
            "military_leverage": 0.05,  # Cannot threaten India
            "economic_leverage": 0.10,  # Minimal trade leverage
            "international_law_leverage": 0.20,  # 1997 UN Convention (India not signatory)
            "diplomatic_leverage": 0.25,  # Appeals largely ineffective
            "total_leverage": 0.10,  # Effectively powerless
            
            # India domestic politics
            "west_bengal_coalition_importance": 0.80,  # Critical for BJP/Congress
            "mamata_veto_power": 0.85,  # Can block central agreements
            "indian_voter_priorities": 0.15,  # Bangladesh water not salient
            "federal_state_tension": 0.70,  # Center cannot override states
            
            # Strategic dependency
            "water_security_vulnerability": 0.90,  # Extreme dependency
            "upstream_downstream_asymmetry": 0.95,  # Total India advantage
            "treaty_effectiveness": 0.50,  # Partial relief only
            "long_term_outlook": 0.25,  # Worsening (climate, China dams)
            "existential_nature": 0.80,  # Survival depends on Indian cooperation
            
            "assessment": "Bangladesh extreme water dependency (0.90 vulnerability) on India's 54 "
                         "transboundary rivers with Ganges (35% freshwater) and Brahmaputra (50% flows) "
                         "critical. Farakka Barrage (1975, 18km from border) reduces dry season flow 65% "
                         "(70K cfs → 10K at Hardinge Bridge), devastating 35M in southwest - irrigation "
                         "failures, salinity, fisheries collapse. 1996 Treaty allocation (India 35K cfs, "
                         "Bangladesh 34.5K) favors India (0.45 fairness). Teesta dispute deadlocked 13 "
                         "years - West Bengal CM Mamata blocked 50% share (offered 37.5%), resolution "
                         "prospects 0.10. China's 11 Brahmaputra dams threaten 25% flow reduction (not "
                         "yet realized). Bangladesh leverage minimal (0.10) - no military/economic retaliation, "
                         "India not signatory to 1997 UN Watercourses Convention. Arsenic contamination "
                         "40M from groundwater over-extraction (response to surface scarcity). Climate "
                         "change intensifies paradox - monsoon floods (70% Indian runoff) vs dry season "
                         "droughts. Upstream-downstream asymmetry 0.95 total India advantage. Existential "
                         "nature 0.80 - Bangladesh survival flows through Indian hands without recourse."
        }
    
    def china_infrastructure_debt(self) -> Dict:
        """
        Framework: China Infrastructure Debt
        
        Context:
        China's infrastructure investment in Bangladesh ($10B+ pledged since 2010) represents Belt & 
        Road Initiative's South Asia footprint, financing mega-projects like Padma Bridge ($3.6B, 
        ultimately self-funded after World Bank withdrew), Dhaka Metro, Karnaphuli Tunnel, and port 
        development (Payra, Chittagong expansion). Unlike Pakistan ($60B CPEC) or Sri Lanka (Hambantota 
        port debt trap), Bangladesh has avoided extreme debt dependency through diversified funding and 
        project selectivity.
        
        Bangladesh total Chinese debt $4.5B (8% of $55B external debt) remains manageable compared to 
        Pakistan (30% external debt to China) or Sri Lanka (debt crisis). Interest rates 2-3% (vs Japan 
        0.5-1%, World Bank 1-2%) create higher cost but not crippling burden. The Padma Bridge saga 
        illustrates Bangladesh's navigation - World Bank withdrew 2012 over corruption allegations, 
        China offered financing, but Bangladesh chose self-funding to avoid dependency/conditionality.
        
        China's strategic interest moderate - Bangladesh not core BRI route (CPEC through Pakistan more 
        critical), no territorial disputes (unlike India border), limited naval ambitions (vs Hambantota 
        Sri Lanka). The relationship transactional rather than strategic - China seeks exports/contracts, 
        Bangladesh seeks infrastructure. India's veto power constrains China - any Chinese military 
        presence in Bangladesh triggers Indian intervention (2017 Myanmar port blocked by India).
        
        Rohingya crisis complicated China relationship - Beijing backs Myanmar (blocking UN action) despite 
        Bangladesh's humanitarian burden. The 2024 Hasina ouster may shift dynamics - interim government 
        less aligned with China than Hasina's Awami League. Overall, Bangladesh successfully balanced China 
        infrastructure benefits against debt trap risks through selective engagement, self-funding for critical 
        projects, and recognition of India's red lines on security issues.
        
        Strategic Calculations:
        - China investment pledged: $10B+ since 2010 (Belt & Road)
        - Major projects: Padma Bridge $3.6B (self-funded), Dhaka Metro $2.8B, Karnaphuli Tunnel $1B
        - Bangladesh debt to China: $4.5B (8% of $55B external debt)
        - Interest rates: 2-3% (vs Japan 0.5%, World Bank 1-2%)
        - Pakistan comparison: $60B CPEC, 30% external debt to China
        - Sri Lanka comparison: Hambantota debt trap, default 2022
        - Padma Bridge self-funding: Avoided dependency after World Bank/China withdrawn
        - India veto power: Blocks Chinese military presence
        - Rohingya complication: China backs Myanmar (blocks UN despite Bangladesh burden)
        - Debt sustainability: 0.70 (manageable unlike Pakistan/Sri Lanka)
        
        Returns:
            Dictionary containing:
            - china_investment_pledged: $10B+ since 2010
            - debt_to_china: $4.5B (8% external debt)
            - interest_rate: 2.5% average
            - debt_sustainability: 0.70 (manageable)
            - project_selectivity: 0.65 (avoided worst deals)
            - india_veto_power: 0.85 (constrains China)
            - strategic_importance_to_china: 0.50 (moderate)
            - debt_trap_risk: 0.35 (lower than Pakistan/Sri Lanka)
        """
        return {
            "framework": "china_infrastructure_debt",
            "timestamp": datetime.now().isoformat(),
            
            # Investment overview
            "china_pledged_since_2010": 10_000_000_000,  # $10B+
            "disbursed_estimate": 6_000_000_000,  # $6B actual (60% pledge-disbursement)
            "belt_road_importance": 0.50,  # Moderate (not core route like CPEC)
            "investment_start": 2010,  # Accelerated under Hasina
            
            # Major projects
            "padma_bridge_cost": 3_600_000_000,  # $3.6B (self-funded after China withdrew)
            "padma_bridge_status": "completed 2022",
            "padma_funding_source": "Bangladesh self-financed",  # Avoided dependency
            "dhaka_metro_cost": 2_800_000_000,  # $2.8B (Japan-China split)
            "karnaphuli_tunnel_cost": 1_000_000_000,  # $1B China-financed
            "payra_port_development": 500_000_000,  # $500M Chinese investment
            "chittagong_port_expansion": 400_000_000,  # $400M
            
            # Debt metrics
            "bangladesh_debt_to_china": 4_500_000_000,  # $4.5B
            "total_external_debt": 55_000_000_000,  # $55B
            "china_debt_share": 0.08,  # 8% of external debt
            "gdp_to_debt_ratio": 0.40,  # 40% total debt/GDP (sustainable)
            "china_interest_rate": 0.025,  # 2-3% average
            "japan_interest_rate": 0.007,  # 0.5-1% (better terms)
            "world_bank_interest_rate": 0.015,  # 1-2%
            "interest_cost_disadvantage": 0.02,  # 2% higher than concessional
            
            # Comparative context
            "pakistan_cpec_investment": 60_000_000_000,  # $60B CPEC
            "pakistan_china_debt_share": 0.30,  # 30% external debt
            "sri_lanka_hambantota": "debt trap",  # 99-year lease
            "sri_lanka_default_2022": True,
            "myanmar_kyaukpyu_port": 1_300_000_000,  # $1.3B (Bangladesh avoided similar)
            "bangladesh_relative_prudence": 0.70,  # More careful than neighbors
            
            # Project selectivity
            "deep_sea_port_refused": True,  # Rejected Sonadia deep-sea port (India pressure)
            "military_port_risk": "avoided",  # No Chinese naval presence
            "transparency_issues": 0.40,  # Some corruption allegations
            "feasibility_concerns": 0.35,  # Some projects questionable economics
            "debt_sustainability_analysis": 0.70,  # IMF/World Bank manageable rating
            
            # Padma Bridge saga
            "world_bank_withdrawal_2012": True,  # Corruption allegations
            "china_offer_2012": True,  # Stepped in after World Bank
            "bangladesh_self_funding_decision": True,  # Chose independence
            "padma_total_cost": 3_600_000_000,  # $3.6B from reserves
            "political_capital_gain": 0.80,  # Hasina pride project
            "economic_connectivity_value": 0.85,  # Connects southwest (21% GDP)
            
            # Strategic dynamics
            "china_strategic_interest": 0.50,  # Moderate (not Pakistan-level)
            "naval_ambitions": 0.30,  # Limited vs Hambantota
            "territorial_disputes": 0.0,  # None (unlike India border)
            "trade_balance": -8_000_000_000,  # $8B deficit (China exports)
            "bangladesh_exports_to_china": 1_000_000_000,  # $1B
            "china_exports_to_bangladesh": 9_000_000_000,  # $9B
            
            # India veto dynamics
            "india_security_veto": 0.85,  # Can block Chinese military
            "2017_myanmar_port_example": True,  # India blocked Bangladesh participation
            "sonadia_port_india_pressure": 0.90,  # Forced abandonment
            "defense_cooperation_limits": 0.80,  # Cannot buy Chinese weapons (India veto)
            "strategic_autonomy_constraints": 0.70,  # India circumscribes China options
            
            # Rohingya complication
            "china_backs_myanmar": True,  # UN Security Council block
            "china_myanmar_investment": 20_000_000_000,  # $20B Myanmar (Kyaukpyu, pipelines)
            "rohingya_un_veto": 5,  # China blocked 5 UN resolutions
            "bangladesh_frustration": 0.75,  # China prioritizes Myanmar
            "humanitarian_tension": 0.60,  # Complicates bilateral warmth
            
            # 2024 transition impact
            "hasina_china_alignment": 0.70,  # Awami League pro-China tilt
            "yunus_interim_alignment": 0.50,  # More balanced/Western-leaning
            "future_project_pipeline": "uncertain",  # Political transition may slow
            "bri_momentum": 0.55,  # Slowing globally and in Bangladesh
            
            # Economic impact
            "infrastructure_gap_closure": 0.40,  # Chinese projects fill 40% gap
            "construction_jobs": 50_000,  # Estimate Chinese project employment
            "technology_transfer": 0.35,  # Limited (Chinese contractors dominate)
            "local_content": 0.45,  # 45% materials/labor local
            "debt_service_burden": 0.25,  # Manageable 25% of $4.5B debt
            
            # Debt sustainability
            "debt_trap_risk": 0.35,  # Lower than Pakistan 0.75, Sri Lanka 0.90
            "diversified_creditors": True,  # Japan, ADB, World Bank, India also lend
            "self_funding_capability": 0.60,  # Padma Bridge precedent
            "imf_debt_sustainability": "manageable",  # 2023 assessment
            "long_term_risk": 0.45,  # Rising but not critical
            
            # Strategic assessment
            "transactional_relationship": 0.80,  # Not strategic like Pakistan
            "balancing_success": 0.70,  # Navigated China-India rivalry well
            "infrastructure_benefits": 0.65,  # Real gains from projects
            "dependency_avoided": 0.70,  # Selective engagement worked
            "future_trajectory": "cautious engagement",  # Likely continued pragmatism
            
            "assessment": "China infrastructure investment Bangladesh ($10B+ pledged, $6B disbursed) "
                         "provides Belt & Road footprint but Bangladesh avoided debt trap (0.35 risk) "
                         "unlike Pakistan ($60B CPEC, 30% external debt) or Sri Lanka (Hambantota default). "
                         "Bangladesh debt to China $4.5B (8% of $55B external debt) remains manageable (0.70 "
                         "sustainability) with 2-3% interest (vs Japan 0.5%). Major projects: Padma Bridge "
                         "$3.6B (self-funded after World Bank/China withdrew, avoided dependency), Dhaka "
                         "Metro $2.8B, Karnaphuli Tunnel $1B, ports $900M. Project selectivity (0.65) refused "
                         "Sonadia deep-sea port (India veto 0.85 on military presence). China strategic "
                         "interest moderate (0.50, not core BRI route), transactional relationship (0.80). "
                         "Rohingya complicates (China backs Myanmar, blocks UN). Hasina (0.70 China alignment) "
                         "ouster to Yunus (0.50 balanced) may slow projects. India veto power (0.85) constrains "
                         "defense/naval cooperation. Balancing success (0.70) - infrastructure benefits (0.65) "
                         "without Pakistan/Sri Lanka dependency. Debt trap avoided through diversified creditors, "
                         "self-funding capacity (Padma precedent), India red lines recognition."
        }
    
    def overseas_remittances(self) -> Dict:
        """
        Framework: Overseas Remittances
        
        Context:
        Bangladesh receives $22B annually in overseas remittances (6% of GDP, 2024) from 10 million 
        migrant workers primarily in Gulf states (Saudi Arabia 2.8M, UAE 1M, Kuwait 700K, Qatar 500K), 
        Malaysia (1M), and Singapore (200K). Remittances constitute Bangladesh's second-largest foreign 
        exchange source after garment exports ($50B), exceeding FDI ($3B) and foreign aid ($2B) combined.
        
        The labor export model emerged 1970s-80s as Gulf oil boom demanded workers - Bangladesh supplied 
        low-skilled construction, domestic service, and mid-skilled technical workers. Manpower export 
        agencies (often predatory) charge $3-5K recruitment fees (equivalent to 1-2 years wages), creating 
        debt bondage for migrants. An estimated 40% of migrants are undocumented/overstaying visas, vulnerable 
        to exploitation.
        
        Gulf states' kafala system (employer sponsorship) restricts worker mobility and enables abuse - 
        passport confiscation, wage theft, dangerous conditions common. Bangladesh has minimal leverage 
        to protect workers - 2015 Saudi beheadings of Bangladeshi workers for crimes sparked protests 
        but no policy changes. Women workers (500K+, mostly domestic workers) face particular vulnerability 
        to sexual abuse, confinement, non-payment.
        
        The COVID-19 pandemic exposed fragility - 400K workers returned 2020-21 as Gulf economies contracted, 
        remittances dropped 20% before recovering. Saudi Arabia's Vision 2030 nationalization push (Saudization) 
        threatens long-term prospects - preference for Saudi workers may reduce foreign labor demand 30-40% 
        by 2030. Climate vulnerability compounds - as Bangladesh faces sea level rise, remittance dependency 
        will intensify as domestic livelihoods disappear, but Gulf demand may decline.
        
        Remittances provide household consumption smoothing (60% spent on food, education, healthcare) but 
        limited productive investment (15% saved/invested). The dependency creates macroeconomic vulnerability - 
        20% drop in remittances would trigger balance of payments crisis. Bangladesh promotes labor export 
        as poverty solution but fails to address recruitment exploitation or build alternative livelihoods.
        
        Strategic Calculations:
        - Annual remittances: $22B (6% of GDP, 2024)
        - Migrant workers: 10M globally (8% of labor force)
        - Gulf concentration: 5M workers (Saudi 2.8M, UAE 1M, Kuwait 700K, Qatar 500K)
        - Malaysia: 1M workers
        - Recruitment fees: $3-5K (1-2 years wages, debt bondage)
        - Undocumented share: 40% (exploitation vulnerability)
        - Women workers: 500K+ (domestic service, abuse vulnerability)
        - COVID shock: 400K returned 2020-21, remittances -20%
        - Saudi Vision 2030: Potential 30-40% demand reduction
        - Consumption vs investment: 60% consumption, 15% savings
        
        Returns:
            Dictionary containing:
            - annual_remittances: $22B (6% GDP)
            - migrant_workers: 10M (8% labor force)
            - gulf_concentration: 0.50 (50% in Gulf)
            - recruitment_exploitation: 0.75 (predatory fees)
            - worker_protection: 0.25 (minimal leverage)
            - covid_vulnerability: 0.80 (400K returned, -20%)
            - saudization_threat: 0.65 (Vision 2030 risk)
            - productive_investment: 0.15 (mostly consumption)
        """
        return {
            "framework": "overseas_remittances",
            "timestamp": datetime.now().isoformat(),
            
            # Remittance scale
            "annual_remittances_2024": 22_000_000_000,  # $22B
            "gdp_share": 0.06,  # 6% of $460B GDP
            "foreign_exchange_rank": 2,  # After garment exports $50B
            "fdi_comparison": 3_000_000_000,  # $3B FDI (remittances 7X)
            "foreign_aid_comparison": 2_000_000_000,  # $2B aid (remittances 11X)
            "growth_rate_annual": 0.07,  # 7% growth 2015-2024
            
            # Migrant worker demographics
            "total_migrant_workers": 10_000_000,  # 10M globally
            "labor_force_share": 0.08,  # 8% of 65M labor force
            "male_workers": 9_500_000,  # 9.5M men
            "female_workers": 500_000,  # 500K women (underestimate, many undocumented)
            "skill_distribution_low": 0.70,  # 70% low-skilled (construction, domestic)
            "skill_distribution_mid": 0.25,  # 25% mid-skilled (technical, manufacturing)
            "skill_distribution_high": 0.05,  # 5% high-skilled (IT, professional)
            
            # Destination countries
            "saudi_arabia_workers": 2_800_000,  # 2.8M (largest)
            "uae_workers": 1_000_000,  # 1M
            "kuwait_workers": 700_000,  # 700K
            "qatar_workers": 500_000,  # 500K
            "oman_workers": 500_000,  # 500K
            "bahrain_workers": 100_000,  # 100K
            "gulf_total": 5_600_000,  # 5.6M in Gulf (56%)
            "malaysia_workers": 1_000_000,  # 1M
            "singapore_workers": 200_000,  # 200K
            "uk_workers": 500_000,  # 500K
            "us_workers": 200_000,  # 200K
            "gulf_concentration": 0.56,  # 56% in Gulf states
            
            # Recruitment exploitation
            "manpower_agencies": 1500,  # 1,500 licensed agencies
            "recruitment_fee_average": 4_000,  # $3-5K average
            "annual_wage_low_skilled": 2_400,  # $200/month ($2,400/year)
            "fee_to_wage_ratio": 1.7,  # 1.7 years wages
            "debt_bondage": 0.75,  # 75% borrow for fees
            "interest_rate_loans": 0.20,  # 20% informal loans
            "exploitation_severity": 0.75,  # Severe predatory system
            
            # Worker vulnerabilities
            "kafala_system_exposure": 0.56,  # 56% in Gulf kafala states
            "passport_confiscation": 0.60,  # 60% Gulf workers
            "wage_theft_prevalence": 0.40,  # 40% experience non-payment
            "dangerous_conditions": 0.50,  # 50% construction workers
            "undocumented_share": 0.40,  # 40% overstay/illegal
            "deportation_annual": 50_000,  # 50K deported per year
            
            # Women workers
            "women_domestic_workers": 400_000,  # 400K in Gulf domestic service
            "sexual_abuse_prevalence": 0.35,  # 35% report abuse
            "confinement_cases": 0.50,  # 50% confined to employer homes
            "non_payment_women": 0.45,  # 45% wage theft
            "rescue_cases_annual": 5_000,  # 5K embassy rescues per year
            "protection_effectiveness": 0.20,  # Minimal leverage
            
            # Bangladesh leverage
            "worker_protection": 0.25,  # Minimal ability to protect
            "embassy_resources": 0.30,  # Understaffed embassies
            "2015_saudi_beheadings": 8,  # Workers executed for crimes
            "bilateral_pressure_effectiveness": 0.20,  # Gulf states ignore
            "kafala_reform_advocacy": 0.25,  # Limited success
            
            # COVID-19 shock
            "2020_returnees": 400_000,  # 400K returned during pandemic
            "remittance_drop_2020": 0.20,  # -20% in 2020
            "recovery_timeline": "2021-2022",  # 2 years to recover
            "unemployment_shock": 0.15,  # 15% returnees unemployed
            "vulnerability_exposed": 0.80,  # Fragility demonstrated
            
            # Saudi Vision 2030 threat
            "saudization_target": 0.30,  # 30% job nationalization by 2030
            "foreign_worker_reduction_projection": 0.35,  # 35% fewer foreigners
            "bangladesh_impact": 1_000_000,  # 1M workers at risk
            "timeline": "2025-2030",  # Accelerating
            "alternative_destinations": 0.40,  # Limited (Malaysia also restricting)
            "long_term_threat": 0.65,  # Major challenge
            
            # Economic impact
            "household_dependency": 0.25,  # 25% households receive remittances
            "poverty_reduction": 0.15,  # 15% poverty reduction attributed
            "consumption_share": 0.60,  # 60% spent on food, education, healthcare
            "housing_investment": 0.20,  # 20% on housing
            "productive_investment": 0.15,  # Only 15% saved/invested
            "savings_rate_remittances": 0.10,  # 10% saved
            
            # Macroeconomic dependency
            "balance_of_payments_share": 0.15,  # 15% of BOP
            "trade_deficit_coverage": 0.35,  # Covers 35% of $62B trade deficit
            "reserve_contribution": 0.20,  # 20% of $32B reserves from remittances
            "20_percent_drop_impact": "BOP crisis",  # Critical vulnerability
            "dutch_disease_risk": 0.40,  # Appreciation pressure
            
            # Policy response
            "labor_export_promotion": 0.80,  # Government actively promotes
            "skill_training": 0.35,  # Limited pre-departure training
            "recruitment_regulation": 0.30,  # Weak enforcement
            "worker_welfare_fund": 100_000_000,  # $100M fund (inadequate)
            "alternative_livelihoods": 0.20,  # Minimal domestic job creation
            
            # Climate interaction
            "climate_migration_overlap": 0.60,  # 60% migrants from climate-vulnerable areas
            "future_pressure": 0.85,  # Climate will intensify labor export
            "vicious_cycle": True,  # Climate refugees → remittance dependency → vulnerability
            
            # Strategic assessment
            "economic_criticality": 0.85,  # Essential for BOP, poverty
            "exploitation_tolerance": 0.70,  # Accepts worker abuse for remittances
            "diversification_progress": 0.25,  # Minimal destination diversification
            "shock_resilience": 0.35,  # Vulnerable to Gulf/Malaysia shocks
            "sustainable_model": 0.30,  # Not sustainable long-term
            
            "assessment": "Bangladesh overseas remittances $22B annually (6% GDP, 2024) from 10M migrant "
                         "workers (8% labor force) constitute critical foreign exchange (rank 2 after garments "
                         "$50B, exceeds FDI+aid 5X). Gulf concentration 56% (Saudi 2.8M, UAE 1M, Kuwait 700K, "
                         "Qatar 500K) creates dependency on kafala system states. Recruitment exploitation "
                         "(0.75 severity) - agencies charge $3-5K fees (1.7 years wages), creating debt "
                         "bondage. 40% workers undocumented/vulnerable. Women (500K domestic workers) face "
                         "35% sexual abuse, 50% confinement. Bangladesh protection minimal (0.25) - 2015 Saudi "
                         "beheadings, Gulf ignores pressure. COVID exposed fragility - 400K returned, -20% "
                         "remittances 2020 (0.80 vulnerability). Saudi Vision 2030 threatens 35% reduction "
                         "(1M workers at risk, 0.65 long-term threat). Consumption dominates (60% spent on "
                         "food/education/healthcare) vs 15% productive investment. Macroeconomic criticality "
                         "(0.85) - 20% drop triggers BOP crisis. Climate-remittance vicious cycle (60% migrants "
                         "from vulnerable areas, sea level rise intensifies export). Unsustainable model (0.30) "
                         "- tolerates exploitation (0.70) for foreign exchange, minimal diversification."
        }
    
    def poverty_overpopulation(self) -> Dict:
        """
        Framework: Poverty and Overpopulation Dynamics
        
        Context:
        Bangladesh's 173 million people occupy 147,570 km² (size of Iowa/Bangladesh vs Iowa 3.2M people), 
        creating extraordinary population density 1,265 people/km² - 8th globally and highest for large 
        nation (excluding microstates). The demographic pressure stems from high fertility (4-5 children 
        per woman 1980s) that has declined to 2.0 (replacement level) but population momentum continues - 
        projected 192M by 2050.
        
        Poverty rate has declined dramatically from 40% (2000) to 20% (2024) through garment-driven growth 
        and remittances, but 35M remain below poverty line with additional 40M vulnerable (one shock away). 
        The social pressure cooker manifests in Dhaka megacity (22M, density 44,000/km² in slums) where 
        2,000 daily climate migrants compound existing overcrowding. Land scarcity acute - average farm 
        0.5 hectares fragmented across multiple plots, forcing rural-urban migration.
        
        Youth bulge complicates - median age 27, 30M youth (18-30) entering labor force 2020-2030 but 
        formal economy generates only 500K jobs annually (need 2M+). Underemployment 40%, informal sector 
        80% creates waste of human capital. Education improved (primary enrollment 98%, literacy 75%) but 
        quality poor - PISA-equivalent tests rank Bangladesh near bottom, limiting productivity gains.
        
        The demographic dividend window (2020-2040) requires 2M jobs annually to absorb youth, but garment 
        sector peaked at 4M jobs (limited expansion), agriculture declining (40% workforce produces 12% GDP), 
        services insufficient. Without job creation, frustration fuels protest (2024 student uprising), 
        radicalization risk (though limited Islamist militancy so far), and migration pressure (legal and 
        illegal).
        
        Strategic Calculations:
        - Population: 173M (#8 globally)
        - Area: 147,570 km² (Iowa-sized)
        - Density: 1,265/km² (#8 globally, #1 large nation)
        - Poverty rate: 20% (down from 40% in 2000)
        - Vulnerable population: 40M (one shock from poverty)
        - Dhaka population: 22M (density 44,000/km² slums)
        - Youth bulge: 30M entering labor force 2020-2030
        - Job creation gap: 2M needed annually vs 500K created
        - Underemployment: 40%
        - Informal sector: 80%
        
        Returns:
            Dictionary containing:
            - population: 173M (#8 globally)
            - density: 1,265/km² (#8 globally)
            - poverty_rate: 0.20 (20%, down from 40%)
            - vulnerable_population: 40M
            - dhaka_density: 44,000/km² slums
            - youth_unemployment: 0.15 (15% formal)
            - underemployment: 0.40 (40% total)
            - job_creation_gap: 0.75 (need 2M, create 500K)
            - demographic_dividend_utilization: 0.35 (squandering)
        """
        return {
            "framework": "poverty_overpopulation",
            "timestamp": datetime.now().isoformat(),
            
            # Population metrics
            "population_2024": 173_000_000,  # 173M
            "global_rank_population": 8,  # 8th globally
            "area_km2": 147_570,  # Size of Iowa
            "iowa_comparison_population": 3_200_000,  # Iowa 3.2M vs Bangladesh 173M
            "density_per_km2": 1265,  # 1,265 people/km²
            "density_global_rank": 8,  # Excluding microstates
            "density_large_nation_rank": 1,  # Highest for large nation
            
            # Demographic trajectory
            "fertility_rate_1980": 4.5,  # 4-5 children per woman
            "fertility_rate_2024": 2.0,  # Replacement level
            "population_momentum": True,  # Continues growing despite replacement fertility
            "projected_population_2050": 192_000_000,  # 192M
            "growth_rate_annual": 0.01,  # 1% (declining)
            "median_age": 27,  # Young population
            
            # Poverty dynamics
            "poverty_rate_2000": 0.40,  # 40%
            "poverty_rate_2024": 0.20,  # 20% (dramatic decline)
            "poverty_line_absolute": 2.15,  # $2.15/day (2024 international)
            "poor_population": 35_000_000,  # 35M below line
            "vulnerable_population": 40_000_000,  # 40M one shock away
            "extreme_poverty_rate": 0.05,  # 5% ($1.25/day)
            "poverty_reduction_drivers": ["garment exports", "remittances", "growth"],
            
            # Dhaka megacity
            "dhaka_population": 22_000_000,  # 22M
            "dhaka_slum_population": 5_000_000,  # 5M in slums
            "dhaka_slum_density": 44_000,  # 44K/km² in slums
            "dhaka_growth_rate": 0.035,  # 3.5% annually
            "climate_migrants_daily": 2000,  # 2K daily arrivals
            "dhaka_unplanned_area": 0.70,  # 70% unplanned/informal
            "infrastructure_strain": 0.85,  # Severe overcrowding
            
            # Land scarcity
            "agricultural_land_per_capita_hectares": 0.05,  # 0.05 ha/person
            "average_farm_size_hectares": 0.5,  # 0.5 ha (fragmented)
            "landless_rural_share": 0.35,  # 35% own no land
            "land_fragmentation": 0.80,  # Plots scattered/divided
            "rural_urban_migration_annual": 1_000_000,  # 1M annually
            
            # Youth bulge
            "youth_18_30_population": 30_000_000,  # 30M
            "youth_entering_labor_force_annual": 2_000_000,  # 2M per year 2020-2030
            "formal_jobs_created_annual": 500_000,  # 500K formal jobs
            "job_creation_gap": 1_500_000,  # 1.5M shortfall annually
            "youth_unemployment_formal": 0.15,  # 15% formal sector
            "youth_underemployment": 0.40,  # 40% total
            
            # Labor market
            "labor_force_total": 65_000_000,  # 65M
            "formal_sector": 0.20,  # 20% formal
            "informal_sector": 0.80,  # 80% informal
            "agriculture_employment": 0.40,  # 40% in agriculture
            "agriculture_gdp_contribution": 0.12,  # 12% GDP (low productivity)
            "manufacturing_employment": 0.15,  # 15% (garment 4M)
            "services_employment": 0.45,  # 45%
            "underemployment_total": 0.40,  # 40% working below capacity
            
            # Education
            "primary_enrollment_rate": 0.98,  # 98%
            "secondary_enrollment_rate": 0.70,  # 70%
            "tertiary_enrollment_rate": 0.20,  # 20%
            "literacy_rate": 0.75,  # 75%
            "education_quality": 0.35,  # Poor (PISA-equivalent bottom tier)
            "stem_graduates_annual": 100_000,  # 100K STEM graduates
            "skill_mismatch": 0.60,  # 60% graduates in wrong fields
            
            # Demographic dividend
            "dividend_window": "2020-2040",  # Working-age bulge
            "jobs_required_annually": 2_000_000,  # 2M needed
            "current_job_creation": 500_000,  # 500K created
            "dividend_utilization": 0.35,  # Squandering opportunity
            "productivity_growth": 0.03,  # 3% annual (insufficient)
            "human_capital_waste": 0.60,  # 60% underutilized
            
            # Economic sectors
            "garment_employment_peak": 4_000_000,  # 4M (limited expansion)
            "agriculture_declining": 0.02,  # -2% employment share annually
            "services_insufficient": 0.55,  # 55% can absorb but low quality
            "manufacturing_beyond_garment": 0.10,  # 10% of manufacturing
            "it_sector_employment": 200_000,  # 200K (growing but small)
            
            # Social pressure
            "2024_student_uprising": True,  # Frustration boiled over
            "youth_protest_leadership": 0.90,  # Youth-driven
            "inequality_gini": 0.32,  # 0.32 Gini (moderate but rising)
            "top_10_percent_wealth_share": 0.38,  # 38% to richest 10%
            "social_mobility": 0.40,  # Limited upward mobility
            
            # Radicalization risk
            "islamist_militancy": 0.25,  # Limited (2016 Holey Bakery attack)
            "youth_radicalization_risk": 0.35,  # Unemployment feeds extremism risk
            "rab_crackdown_effectiveness": 0.70,  # Suppressed but frustration remains
            "ideological_space": 0.30,  # Moderate Islamic majority, limited extremism
            
            # Migration pressure
            "legal_migration_annual": 700_000,  # 700K legal migrants
            "illegal_migration_estimate": 200_000,  # 200K illegal (India, Malaysia)
            "climate_migration_projection_2050": 20_000_000,  # 20M internal displacement
            "emigration_desire": 0.60,  # 60% youth want to leave
            
            # Healthcare
            "life_expectancy": 73,  # 73 years (improved)
            "infant_mortality": 25,  # 25 per 1000 (declining)
            "healthcare_access": 0.55,  # 55% adequate access
            "malnutrition_children": 0.30,  # 30% stunted
            "healthcare_infrastructure": 0.40,  # Overwhelmed
            
            # Housing
            "housing_deficit": 8_000_000,  # 8M unit shortage
            "slum_dwellers_total": 15_000_000,  # 15M in slums nationwide
            "adequate_housing": 0.45,  # 45% have adequate shelter
            "overcrowding": 0.65,  # 65% live in crowded conditions
            
            # Infrastructure
            "electricity_access": 0.97,  # 97% connected
            "clean_water_access": 0.65,  # 65% adequate
            "sanitation_access": 0.50,  # 50% adequate
            "transport_infrastructure": 0.35,  # Severely inadequate
            "internet_penetration": 0.45,  # 45%
            
            # Strategic vulnerabilities
            "overpopulation_stress": 0.90,  # Extreme density stress
            "poverty_vulnerability": 0.75,  # 40M vulnerable to shocks
            "youth_frustration": 0.70,  # Job gap creates discontent
            "demographic_dividend_failure": 0.65,  # Squandering opportunity
            "social_cohesion_strain": 0.60,  # Overcrowding/inequality stress
            
            "assessment": "Bangladesh 173M population (#8 globally) in Iowa-sized 147,570 km² creates "
                         "extreme density 1,265/km² (#1 large nation). Poverty declined dramatically (40% "
                         "2000 → 20% 2024) through garments/remittances but 35M remain poor, 40M vulnerable. "
                         "Dhaka megacity 22M with 44,000/km² slum density absorbs 2,000 daily climate migrants. "
                         "Youth bulge 30M entering labor force 2020-2030 but job creation gap 1.5M annually "
                         "(need 2M, create 500K), underemployment 40%, informal 80%. Demographic dividend "
                         "window (2020-2040) squandered (0.35 utilization) - garments peaked 4M jobs, "
                         "agriculture declining (40% workforce, 12% GDP), services insufficient. Education "
                         "improved (98% primary, 75% literacy) but quality poor (bottom tier), skill mismatch "
                         "60%. 2024 student uprising exposed youth frustration (0.70). Land scarcity (0.5 ha "
                         "farms, 35% landless) forces rural-urban migration 1M annually. Radicalization risk "
                         "limited (0.35) despite unemployment. Emigration desire 60% youth. Overpopulation "
                         "stress 0.90 - density creates permanent pressure on land, housing (8M deficit, 15M "
                         "slum dwellers), infrastructure (0.35 transport). Climate migration (20M projected "
                         "2050) will intensify. Demographic dividend failure (0.65) - wasting human capital "
                         "(0.60 underutilized) risks social instability without 2M jobs annually."
        }


# ============================================================================
# NATION ANALYSIS INTEGRATION
# ============================================================================

def get_bangladesh_system() -> BangladeshGeopoliticalSystem:
    """
    Factory function to create Bangladesh geopolitical system instance.
    
    Returns:
        Configured Bangladesh analysis system with all frameworks
    """
    return BangladeshGeopoliticalSystem()


def analyze_bangladesh_comprehensive() -> Dict:
    """
    Run comprehensive analysis across all Bangladesh frameworks.
    
    Returns:
        Dictionary containing all framework analyses with power assessment
    """
    system = get_bangladesh_system()
    
    return {
        "nation": "bangladesh",
        "population": 173_000_000,
        "power_index": 0.38,
        "timestamp": datetime.now().isoformat(),
        
        # Core frameworks
        "frameworks": {
            "garment_manufacturing": system.garment_manufacturing_dominance(),
            "climate_vulnerability": system.climate_sea_level_vulnerability(),
            "rohingya_crisis": system.rohingya_refugee_crisis(),
            "hasina_autocracy": system.sheikh_hasina_autocracy(),
            "india_water": system.india_water_dependency(),
            "china_infrastructure": system.china_infrastructure_debt(),
            "overseas_remittances": system.overseas_remittances(),
            "poverty_overpopulation": system.poverty_overpopulation()
        },
        
        # Strategic summary
        "summary": "Bangladesh (173M, #8 globally) navigates extreme constraints: density 1,265/km² "
                  "(#1 large nation), climate existential threat (20% territory at risk), water dependency "
                  "on India (0.90), garment export concentration (80%), remittance reliance ($22B, 6% GDP), "
                  "Rohingya burden (1M refugees), poverty (20%, 40M vulnerable), youth bulge (30M entering "
                  "labor force, 1.5M job gap). Sheikh Hasina's 15-year autocracy collapsed August 2024 exposing "
                  "fragility. Power index 0.38 reflects geography, climate, dependency despite manufacturing "
                  "success. Demographic dividend window (2020-2040) squandered without 2M jobs annually. "
                  "China infrastructure ($10B) balanced against India veto. Sea level rise threatens 30M by "
                  "2050 creating unprecedented refugee crisis with no global solution. Success in poverty "
                  "reduction (40%→20%) and garment exports ($50B) undermined by single-sector vulnerability "
                  "(0.88), climate catastrophe trajectory (0.95), and overpopulation stress (0.90)."
    }


# Module metadata
__version__ = "1.0.0"
__author__ = "Veritaxis Framework"
__date__ = "2025-11-05"
__nation__ = "Bangladesh"
__population__ = 173_000_000
__power_index__ = 0.38
