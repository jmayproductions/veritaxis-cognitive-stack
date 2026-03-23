"""
Singapore Geopolitical Analysis Module

Strategic Context:
Singapore represents history's most successful authoritarian development model—Lee Kuan Yew's 
People's Action Party (PAP) governed 1959-present (65+ years single-party dominance) transforming 
malarial swamp with zero natural resources into $400 billion GDP per capita $72,000 financial hub, 
yet restricting freedoms (press censorship, political dissent crushed, caning/death penalty harsh 
laws) while delivering prosperity justifying "Asian values" critique of Western liberal democracy. 
Expelled from Malaysian Federation 1965, Lee's "benevolent authoritarianism" prioritized economic 
growth, meritocracy, ethnic harmony (Chinese 74%, Malay 14%, Indian 9%), anti-corruption fanaticism, 
and technocratic governance creating anomaly—city-state punching above weight as US-China balancer, 
Malacca Strait chokepoint controller (40% global trade), and globalization winner.

Lee Kuan Yew (1923-2015) founded PAP 1954, became Prime Minister 1959 (stayed until 1990, then 
Senior Minister/Minister Mentor until 2011), molded Singapore through force of will—banned chewing 
gum, mandated bilingualism (English + mother tongue), public housing 80% population (HDB flats 
ethnic integration quota), Central Provident Fund forced savings 20% income, meritocracy scholarships, 
death penalty drug trafficking (400+ executed since 1991), Internal Security Act detention without 
trial crushing opposition (Chia Thye Poh imprisoned 32 years, Francis Seow exiled). Critics call 
"soft authoritarianism"—elections held but gerrymandering/libel lawsuits/media control ensure PAP 
wins 80%+ parliament since 1968, opposition parties bankrupted by defamation suits, founding fathers 
Lim Chin Siong/Tan Liang Hong destroyed, democratic facade masking one-party state.

Economic miracle built on geographic advantage—Malacca Strait chokepoint (1/3 global shipping, 
70,000+ vessels annually, oil tankers Middle East to China/Japan, container hub 37M TEUs 2023 
world's second busiest), free trade port since Stamford Raffles 1819, petrochemical refining 
(Jurong Island 3rd largest export refining center), finance hub (UHNW wealth management, private 
banking $4 trillion AUM rivaling Switzerland), semiconductors (GlobalFoundries fab), pharmaceuticals 
(Tuas Biomedical Park), aviation (Changi Airport consistently #1 globally, Singapore Airlines premium 
brand), no capital gains tax/low corporate tax attracting MNCs (Google/Facebook/Dyson regional HQs). 
Zero corruption (Transparency International #5 globally)—CPIB (Corrupt Practices Investigation Bureau) 
independent, ministers paid $2M+ salaries ("prevent corruption"), civil service meritocracy, but 
nepotism accusations (Lee Hsien Loong PM 2004-2024, son of LKY, wife Ho Ching ran Temasek sovereign 
fund $400B, brother Lee Hsien Yang exiled after inheritance dispute).

US-China balancing act: Strategic imperative—74% ethnic Chinese population but majority not PRC-aligned, 
hosts US Navy logistics (Changi Naval Base P-8 Poseidon patrols, destroyer visits, not formal base but 
access critical), US-Singapore Free Trade Agreement 2004, FPDA (Five Power Defence Arrangements) with 
UK/Australia/New Zealand/Malaysia 1971, military trains in US/Taiwan/Australia. Simultaneously cultivates 
China—ASEAN-China FTA, Belt and Road Initiative participant, Suzhou Industrial Park joint venture, Lee 
Hsien Loong 70+ visits China, but tensions over South China Sea (Singapore hosts arbitration case venue, 
PRC froze relations 2016, military vehicles seized Hong Kong 2016). Hedging strategy: Avoid choosing sides, 
maintain economic ties both (China largest trade partner $160B, US critical security), oppose Cold War 2.0 
bifurcation, profit from connectivity, Lawrence Wong (PM May 2024-present) continues balancing.

Vulnerabilities: Water dependence Malaysia (1961 treaty expires 2061, Singapore desalination/NEWater 
reduces reliance but 40% still imported, leverage weapon), food insecurity (90% imported, 30 by 30 
initiative to produce 30% locally by 2030), aging population (19% over 65, fertility 1.0 below replacement, 
foreign workers 40% workforce but social tensions), inequality rising (Gini 0.45 despite prosperity, 
wealth gap visible HDB vs private condos), climate vulnerability (low-lying island, sea level rise 
existential, Tuas mega-port $21B climate adaptation), ethnic tensions simmering (Malay marginalization, 
citizenship restrictions Indian/Chinese divide), succession uncertainty (Lawrence Wong untested, PAP 
4G leadership weak, opposition Workers' Party won 10 seats 2020 best result since 1965).

Geopolitical leverage: Small size (728 km², 6M population) belies influence—ASEAN chair 2018/2024, 
Trump-Kim summit 2018 venue, US-China dialogues hosted, Shangri-La Dialogue annual defense forum, 
"honest broker" reputation, English-speaking Chinese-majority bridge between West and Asia, air 
connectivity (Changi hub 100+ airlines), rule of law (British common law legacy, intellectual property 
protection attracts innovation), sovereign wealth funds Temasek ($400B) and GIC ($700B) global investors. 
Yet critics blast hypocrisy—preaches multipolarity while depending US security, jails activists (Amos Yee 
fled to US, migrant worker exploitation Bangladeshi/Indian construction laborers), LGBT rights lagging 
(Section 377A repealed 2022 but marriage equality banned), press freedom #129 of 180 (Reporters Without 
Borders), Orwellian surveillance state (cameras everywhere, social credit-style monitoring).

Key Frameworks:
1. lee_kuan_yew_legacy - PAP 65-year rule, benevolent authoritarianism, meritocracy, ethnic harmony
2. economic_miracle_zero_resources - Geographic chokepoint, free trade, finance hub, zero corruption
3. us_china_balancing_act - Strategic hedging, 74% Chinese but US-aligned, avoid Cold War bifurcation
4. malacca_strait_chokepoint - 1/3 global shipping, 70K vessels, oil tankers, container hub
5. soft_authoritarianism_model - Elections facade, opposition crushed, PAP gerrymandering, media control
6. ethnic_harmony_policy - Chinese 74%, Malay 14%, Indian 9%, HDB quota integration, simmering tensions
7. water_food_vulnerabilities - Malaysia water dependence, 90% food imports, climate sea rise
8. succession_leadership_transition - Lee Hsien Loong to Lawrence Wong, PAP 4G weakness, opposition rise

Module: 132 | Nation: 55 | Region: Southeast Asia | Risk Level: LOW-MODERATE
"""

from typing import Dict, Any, List
from datetime import datetime


class SingaporeGeopoliticalSystem:
    """
    Singapore geopolitical analysis system.
    
    Covers Lee Kuan Yew authoritarian legacy, economic miracle despite zero natural resources,
    US-China strategic balancing, Malacca Strait chokepoint control, soft authoritarianism
    governance model, ethnic harmony policy, water/food vulnerabilities, and succession dynamics.
    """
    
    def __init__(self):
        """Initialize Singapore geopolitical analysis system."""
        self.nation_name = "Singapore"
        self.official_name = "Republic of Singapore"
        self.population = 6_014_723  # 2024 estimate
        self.gdp_nominal_usd = 400_000_000_000  # $400 billion (2023)
        self.gdp_per_capita_usd = 72_000  # Among world's highest
        self.military_spending_usd = 13_400_000_000  # $13.4 billion (high for size)
        self.power_index = 0.6571  # Global Firepower 2024
        self.area_km2 = 728  # Tiny city-state
        
        # Lee Kuan Yew legacy
        self.pap_founded = 1954
        self.pap_rule_years = 65  # 1959-present
        self.lee_kuan_yew_pm_years = "1959-1990"
        self.lee_kuan_yew_death = 2015
        self.lee_hsien_loong_pm_years = "2004-2024"
        self.lawrence_wong_pm_start = "2024-05"
        
        # Ethnic composition
        self.chinese_pct = 74
        self.malay_pct = 14
        self.indian_pct = 9
        self.other_pct = 3
        
        # Economic indicators
        self.port_rank_global = 2  # Container traffic
        self.port_teu_2023 = 37_000_000  # Twenty-foot equivalent units
        self.malacca_strait_global_trade_pct = 40
        self.vessels_annual = 70_000
        self.corruption_rank = 5  # Transparency International (very low corruption)
        self.changi_airport_ranking = 1  # Consistently #1 globally
        
        # Sovereign wealth
        self.temasek_aum_usd = 400_000_000_000  # $400 billion
        self.gic_aum_usd = 700_000_000_000  # $700 billion (estimated)
        
        # Vulnerabilities
        self.water_imported_pct = 40  # From Malaysia
        self.water_treaty_expires = 2061
        self.food_imported_pct = 90
        self.foreign_workers_pct = 40
        self.population_over_65_pct = 19
        self.fertility_rate = 1.0  # Below replacement
        self.gini_coefficient = 0.45  # Rising inequality
        
        # Governance
        self.press_freedom_rank = 129  # Out of 180, poor
        self.death_penalty_executions_since_1991 = 400
        self.pap_parliament_seats_pct = 80  # Typical
        
        # Geopolitical
        self.expelled_malaysia = 1965
        self.us_fta = 2004
        self.fpda_member = True  # Five Power Defence Arrangements
        self.china_trade_annual_usd = 160_000_000_000  # $160 billion
        
    def lee_kuan_yew_legacy(self) -> Dict[str, Any]:
        """
        COMPREHENSIVE FRAMEWORK: Lee Kuan Yew authoritarian governance legacy analysis.
        
        Traces Lee Kuan Yew's (1923-2015) People's Action Party (PAP) 65+ year single-party
        dominance transforming expelled city-state into First World, "benevolent authoritarianism"
        restricting freedoms (press censorship, political dissent crushed, Internal Security Act
        detention without trial) while delivering prosperity, meritocracy ideology, ethnic harmony
        policy managing Chinese-Malay-Indian tensions, anti-corruption fanaticism, caning/death
        penalty harsh laws, nepotism accusations Lee family dynasty, and succession leadership
        transitions Lee Hsien Loong (2004-2024) to Lawrence Wong (2024-present).
        
        Critical dynamics:
        - Founding circumstances: Singapore expelled from Malaysian Federation September 9, 1965
          after 2 years (merger 1963, race riots 1964, ideological clash Lee vs Tunku Abdul Rahman),
          Lee Kuan Yew cried on TV "moment of anguish," tiny island (728 km², 2M population 1965)
          zero natural resources, surrounded by hostile neighbors (Malaysia, Indonesia Confrontation),
          survival imperative forced pragmatic authoritarianism, "no time for liberal experiments"
        - PAP dominance: Founded 1954 by English-educated leftists (Lee, Goh Keng Swee, S. Rajaratnam),
          won 1959 elections (43 of 51 seats), Lee became PM age 35, purged communist wing (Operation
          Coldstore 1963 arrested 100+ leftists including Lim Chin Siong), split with Barisan Sosialis
          1961, monopolized power 65+ years (1959-present), elections held every 5 years but PAP wins
          80%+ parliament through gerrymandering (GRC system bundles opposition strongholds with PAP
          areas), libel lawsuits bankrupt opponents (J.B. Jeyaretnam bankrupted 1997, Chee Soon Juan
          bankrupted multiple times), media control (SPH state-linked, Straits Times government mouthpiece)
        - Benevolent authoritarianism: Lee's philosophy—economic development requires order/stability,
          individual rights subordinate to collective prosperity, "Asian values" prioritize community
          over individualism (critique of Western liberalism), paternalistic state knows best, results-
          oriented governance ("doesn't matter if cat black/white, as long as catches mice" Deng quote
          applied), tolerate restriction of freedoms in exchange for rising living standards, GDP per
          capita $500 (1965) → $72,000 (2024) validates model to supporters
        - Meritocracy ideology: Academic excellence pathway to success, PSLE (Primary School Leaving
          Exam) age 12 determines tracking, scholarships to top students (PSC President's Scholarship,
          SAF military scholarships bond holders to government service), civil service recruitment from
          elite (Raffles Institution, Hwa Chong, National Junior College), ministers paid $2M+ salaries
          ("attract talent, prevent corruption"), but critics note meritocracy myth—elite self-reproduce
          (children of professionals dominate top schools, tuition arms race, socioeconomic mobility
          declining), nepotism accusations Lee family (LKY → son Lee Hsien Loong PM, wife Ho Ching ran
          Temasek $400B sovereign fund, brother Lee Hsien Yang exiled after 38 Oxley Road inheritance
          dispute alleging abuse of power)
        - Ethnic harmony policy: Colonial legacy race riots 1950s-1960s (Maria Hertogh 1950, 1964 riots
          23 deaths), Lee prioritized Chinese-Malay-Indian coexistence, HDB public housing (80% population)
          ethnic quota system (limits Chinese concentration, forces integration), Speak Mandarin Campaign
          (1979-present unified Chinese dialects Hokkien/Teochew/Cantonese), bilingual education (English +
          mother tongue Mandarin/Malay/Tamil), national service integration (2 years conscription), Racial
          Harmony Day celebrations, Presidential Council for Minority Rights, Reserved Presidency (Malay
          Halimah Yacob 2017-2023, Indian Tharman Shanmugaratnam 2023-present rotating), but Malay
          community marginalization persists (income gaps, underrepresented leadership, citizenship
          restrictions, PAP Malay MPs criticized as tokens)
        - Anti-corruption fanaticism: CPIB (Corrupt Practices Investigation Bureau) established 1952,
          independent agency reports to PM, investigates ministers (Wee Toon Boon 1975, Teh Cheang Wan
          suicide 1986, several traffic police scandals), zero tolerance culture, civil service meritocracy/
          transparency, ministers paid world's highest salaries ($2M+ "prevent temptation"), death penalty
          for corruption proposed (never implemented), result: Transparency International #5 globally 2024,
          contrast with regional kleptocracies (Indonesia Suharto, Malaysia 1MDB, Philippines Marcos),
          but nepotism accusations hypocritical (Lee family dynasty, Temasek/GIC sovereign funds run by
          PM relatives, crony capitalism PAP-linked GLCs dominate economy)
        - Harsh laws enforcement: Caning corporal punishment (vandalism Michael Fay 1994 US controversy,
          sexual crimes, immigration violations), death penalty mandatory drug trafficking (400+ executed
          since 1991, including foreigners Australians Van Nguyen 2005/Andrew Chan 2015, Malaysians,
          recent Singapore PR Nagaenthran K. Dharmalingam 2022 despite mental disability), littering fines
          $300, chewing gum banned 1992 (partially lifted 2004 therapeutic gum), jaywalking fines, smoking
          restricted, film censorship (political content banned, LGBT themes restricted until recently),
          critics call "nanny state"/"fine city" (fines for everything), defenders cite safety (homicide
          rate 0.16 per 100K, world's lowest, women walk alone midnight safely)
        - Internal Security Act: Colonial-era law allows detention without trial up to 2 years renewable
          indefinitely, used against communists 1960s (Operation Spectrum 1987 arrested 22 "Marxist
          conspirators" including Vincent Cheng, Teo Soh Lung), Chia Thye Poh detained 32 years (1966-1998,
          longest political prisoner), terrorism suspects detained post-9/11 (Jemaah Islamiyah members),
          government justifies security threat, critics call political repression tool, opposition leaders
          harassed (Francis Seow exiled 1988, Tan Wah Piow fled 1976, Amos Yee jailed 2016 then fled US
          claiming asylum)
        
        Strategic implications:
        - Succession transitions: LKY groomed Goh Chok Tong (PM 1990-2004 "transitional" figure, consensus-
          builder), then son Lee Hsien Loong (PM 2004-2024, 20 years cemented Lee dynasty), nepotism
          accusations despite competence (Cambridge economics, Harvard MPA, SAF Brigadier-General), Lawrence
          Wong (PM May 2024-present) first non-Lee since 1990, represents PAP "4G" (fourth generation)
          leadership, untested crisis management, lacks LKY/LHL charisma, faces rising opposition (Workers'
          Party won 10 seats 2020, Sengkang GRC shock upset, Pritam Singh Leader of Opposition), PAP support
          declining (61% popular vote 2020 vs 70%+ historically), succession uncertainty if 4G leaders weak
        - Model exportability: Authoritarian development "Singapore model" studied by China (Deng Xiaoping
          visit 1978, Suzhou Industrial Park 1994 joint venture, anti-corruption CCDI inspired by CPIB),
          UAE/Qatar/Rwanda attempt replication, but unique conditions difficult replicate—tiny size enables
          centralized control, geographic chokepoint generates wealth, multiethnic but majority Chinese,
          external threats (Malaysia, Indonesia) justify strongman, English-educated elite, British legal
          legacy, Cold War US support, Lee's personal genius. Large diverse nations (Indonesia, Philippines)
          cannot copy
        - Democratic backsliding: Opposition rising but PAP adapts—gerrymandering refined (GRC system expanded),
          POFMA (Protection from Online Falsehoods and Manipulation Act 2019) censors "fake news" (government
          determines truth, opposition statements corrected), foreign interference laws (FICA 2021) label
          critics foreign agents, ISA threat discourages dissent, but educated youth demand accountability
          (2020 election youth swing to opposition), middle class confident enough challenge PAP, internet
          harder control than 1960s media monopoly, generational change as LKY-era deference fades
        
        Future trajectory: PAP dominance likely continues medium-term but cracks emerging—4G leaders
        lack founder charisma, opposition Workers' Party professionalized, inequality resentment rising,
        foreign worker tensions, climate vulnerability, US-China bifurcation forces hard choices. Lawrence
        Wong untested, 38 Oxley Road Lee family feud damaged PAP mystique, meritocracy myth eroding.
        
        Wildcard scenarios:
        - PAP loses majority 2025-2030 election, coalition government required (probability 0.15)
        - Economic crisis (financial hub collapse, sanctions), PAP legitimacy shattered (probability 0.10)
        - Lee family corruption scandal exposed (Temasek/GIC conflicts), dynasty collapses (probability 0.08)
        - Workers' Party wins plurality, Pritam Singh becomes PM (probability 0.05)
        - US-China conflict forces Singapore choose sides, neutrality impossible (probability 0.30)
        
        Returns:
            Dict containing LKY 1959-2015 legacy, PAP 65-year dominance, benevolent authoritarianism,
            meritocracy ideology, ethnic harmony policy, anti-corruption, harsh laws, ISA detention,
            nepotism accusations, succession transitions, and democratic backsliding assessment.
        """
        return {
            "framework": "lee_kuan_yew_legacy",
            "timestamp": datetime.now().isoformat(),
            
            # Founding circumstances
            "expelled_malaysia_date": "1965-09-09",
            "merger_period": "1963-1965",
            "race_riots_1964_deaths": 23,
            "lee_cried_tv_moment_of_anguish": True,
            "area_km2": 728,
            "population_1965": 2_000_000,
            "zero_natural_resources": True,
            "hostile_neighbors": ["Malaysia", "Indonesia"],
            "indonesia_confrontation": True,
            "survival_imperative": True,
            "no_time_liberal_experiments": True,
            
            # PAP dominance
            "pap_founded": 1954,
            "founders": ["Lee Kuan Yew", "Goh Keng Swee", "S. Rajaratnam"],
            "1959_election_seats": "43 of 51",
            "lee_pm_age": 35,
            "operation_coldstore_1963_arrests": 100,
            "communists_purged": ["Lim Chin Siong"],
            "barisan_sosialis_split": 1961,
            "pap_rule_years": 65,
            "elections_every_5_years": True,
            "pap_parliament_typical_pct": 80,
            "gerrymandering_grc_system": True,
            "libel_lawsuits_bankrupt_opponents": True,
            "bankrupted_opposition": ["J.B. Jeyaretnam 1997", "Chee Soon Juan"],
            "media_control_sph_state_linked": True,
            "straits_times_government_mouthpiece": True,
            
            # Benevolent authoritarianism
            "philosophy": "Economic development requires order/stability",
            "individual_rights_subordinate_collective": True,
            "asian_values_vs_western_liberalism": True,
            "paternalistic_state_knows_best": True,
            "results_oriented_governance": True,
            "deng_cat_quote": "Doesn't matter if cat black/white, as long as catches mice",
            "tolerate_restrictions_for_prosperity": True,
            "gdp_per_capita_1965_usd": 500,
            "gdp_per_capita_2024_usd": 72000,
            "144x_growth_validates_model_supporters": True,
            
            # Meritocracy ideology
            "psle_age_12_tracking": True,
            "scholarships": ["PSC President's Scholarship", "SAF military scholarships"],
            "elite_schools": ["Raffles Institution", "Hwa Chong", "National Junior College"],
            "minister_salaries_usd": 2_000_000,
            "attract_talent_prevent_corruption_rationale": True,
            "meritocracy_myth_critics": True,
            "elite_self_reproduce": True,
            "tuition_arms_race": True,
            "socioeconomic_mobility_declining": True,
            "nepotism_lee_family": True,
            "lky_son_lee_hsien_loong_pm": True,
            "ho_ching_wife_ran_temasek": True,
            "temasek_aum_usd": 400_000_000_000,
            "lee_hsien_yang_brother_exiled": True,
            "38_oxley_road_inheritance_dispute": True,
            "abuse_of_power_alleged": True,
            
            # Ethnic harmony policy
            "1950_maria_hertogh_riots": True,
            "1964_riots_deaths": 23,
            "hdb_public_housing_pct": 80,
            "hdb_ethnic_quota_system": True,
            "limits_chinese_concentration_forces_integration": True,
            "speak_mandarin_campaign": 1979,
            "unified_dialects": ["Hokkien", "Teochew", "Cantonese"],
            "bilingual_education": True,
            "languages": ["English", "Mandarin", "Malay", "Tamil"],
            "national_service_conscription_years": 2,
            "racial_harmony_day": True,
            "presidential_council_minority_rights": True,
            "reserved_presidency": True,
            "halimah_yacob_malay_2017_2023": True,
            "tharman_shanmugaratnam_indian_2023_present": True,
            "malay_marginalization_persists": True,
            "income_gaps_malay_community": True,
            "underrepresented_leadership": True,
            "citizenship_restrictions": True,
            "pap_malay_mps_tokens_criticized": True,
            
            # Anti-corruption fanaticism
            "cpib_established": 1952,
            "independent_agency_reports_pm": True,
            "investigated_ministers": ["Wee Toon Boon 1975", "Teh Cheang Wan suicide 1986"],
            "traffic_police_scandals": True,
            "zero_tolerance_culture": True,
            "minister_salaries_prevent_temptation": True,
            "death_penalty_corruption_proposed": True,
            "transparency_international_rank": 5,
            "regional_kleptocracies_contrast": ["Indonesia Suharto", "Malaysia 1MDB", "Philippines Marcos"],
            "nepotism_accusations_hypocrisy": True,
            "lee_family_dynasty": True,
            "temasek_gic_relatives": True,
            "crony_capitalism_pap_glcs": True,
            
            # Harsh laws
            "caning_corporal_punishment": True,
            "michael_fay_1994_vandalism": True,
            "death_penalty_mandatory_drugs": True,
            "executions_since_1991": 400,
            "foreigners_executed": ["Van Nguyen 2005", "Andrew Chan 2015", "Nagaenthran 2022"],
            "nagaenthran_mental_disability_controversy": True,
            "littering_fine_usd": 300,
            "chewing_gum_banned_1992": True,
            "therapeutic_gum_lifted_2004": True,
            "jaywalking_fines": True,
            "smoking_restricted": True,
            "film_censorship": True,
            "political_content_banned": True,
            "lgbt_themes_restricted": True,
            "nanny_state_fine_city": True,
            "homicide_rate_per_100k": 0.16,
            "worlds_lowest_homicide": True,
            "women_walk_midnight_safely": True,
            
            # Internal Security Act
            "isa_detention_without_trial": True,
            "renewable_indefinitely": True,
            "operation_spectrum_1987": True,
            "marxist_conspirators_arrested": 22,
            "vincent_cheng_teo_soh_lung": True,
            "chia_thye_poh_detained_years": 32,
            "1966_1998_longest_political_prisoner": True,
            "jemaah_islamiyah_terrorism_suspects": True,
            "government_justifies_security": True,
            "critics_political_repression": True,
            "opposition_harassed": ["Francis Seow exiled 1988", "Tan Wah Piow fled 1976", "Amos Yee 2016"],
            "amos_yee_us_asylum": True,
            
            # Succession transitions
            "goh_chok_tong_pm": "1990-2004",
            "goh_transitional_consensus_builder": True,
            "lee_hsien_loong_pm": "2004-2024",
            "lhl_20_years_lee_dynasty": True,
            "lhl_cambridge_economics": True,
            "lhl_harvard_mpa": True,
            "lhl_saf_brigadier_general": True,
            "lawrence_wong_pm_start": "2024-05",
            "wong_first_non_lee_since_1990": True,
            "pap_4g_leadership": True,
            "wong_untested_crisis": True,
            "lacks_lky_lhl_charisma": True,
            "workers_party_seats_2020": 10,
            "sengkang_grc_shock_upset": True,
            "pritam_singh_leader_opposition": True,
            "pap_support_declining": True,
            "2020_popular_vote_pct": 61,
            "historical_vote_pct": 70,
            "succession_uncertainty_4g_weak": True,
            
            # Model exportability
            "singapore_model_studied": True,
            "deng_xiaoping_visit": 1978,
            "suzhou_industrial_park": 1994,
            "china_ccdi_inspired_cpib": True,
            "uae_qatar_rwanda_attempt": True,
            "unique_conditions_difficult_replicate": True,
            "tiny_size_centralized_control": True,
            "geographic_chokepoint_wealth": True,
            "multiethnic_majority_chinese": True,
            "external_threats_justify_strongman": True,
            "english_educated_elite": True,
            "british_legal_legacy": True,
            "cold_war_us_support": True,
            "lee_personal_genius": True,
            "large_nations_cannot_copy": ["Indonesia", "Philippines"],
            
            # Democratic backsliding
            "opposition_rising_pap_adapts": True,
            "gerrymandering_refined_grc_expanded": True,
            "pofma_2019_fake_news_censorship": True,
            "government_determines_truth": True,
            "opposition_statements_corrected": True,
            "fica_2021_foreign_interference": True,
            "critics_labeled_foreign_agents": True,
            "isa_threat_discourages_dissent": True,
            "educated_youth_demand_accountability": True,
            "2020_youth_swing_opposition": True,
            "middle_class_confident_challenge": True,
            "internet_harder_control": True,
            "generational_change_deference_fades": True,
            
            # Wildcard probabilities
            "pap_loses_majority_coalition_probability": 0.15,
            "economic_crisis_legitimacy_shattered_probability": 0.10,
            "lee_family_corruption_scandal_probability": 0.08,
            "workers_party_pritam_singh_pm_probability": 0.05,
            "us_china_conflict_forces_choice_probability": 0.30,
            
            "assessment": (
                "Lee Kuan Yew's (1923-2015) authoritarian legacy transformed Singapore from expelled "
                "city-state (Sept 9 1965 'moment of anguish,' 728 km², zero resources, hostile Malaysia/"
                "Indonesia) into $400B GDP $72K per capita First World via People's Action Party (PAP) "
                "65-year single-party dominance (1959-present). 'Benevolent authoritarianism' philosophy: "
                "economic development requires order/stability, individual rights subordinate collective "
                "prosperity, 'Asian values' vs Western liberalism, results-oriented (144x GDP growth 1965-"
                "2024 validates model). PAP monopoly: Founded 1954 (LKY, Goh, Rajaratnam), won 1959 (43 of "
                "51 seats), purged communists (Operation Coldstore 1963 arrested 100+ including Lim Chin "
                "Siong), gerrymandering GRC system bundles opposition, libel lawsuits bankrupt opponents "
                "(Jeyaretnam 1997, Chee Soon Juan), media control (SPH state-linked, Straits Times "
                "government mouthpiece), elections held but PAP wins 80%+ parliament. Meritocracy ideology: "
                "PSLE age 12 tracking, scholarships bond elite to government, ministers paid $2M+ salaries "
                "'prevent corruption,' but critics note elite self-reproduce, socioeconomic mobility declining, "
                "nepotism accusations Lee family dynasty (LKY→son Lee Hsien Loong PM 2004-2024, wife Ho Ching "
                "ran Temasek $400B, brother Lee Hsien Yang exiled 38 Oxley Road inheritance dispute). Ethnic "
                "harmony: 1964 riots 23 deaths traumatized, HDB public housing (80% population) ethnic quota "
                "forces integration, bilingual education, national service 2 years, Reserved Presidency "
                "(Malay Halimah 2017-2023, Indian Tharman 2023-present), but Malay marginalization persists. "
                "Anti-corruption: CPIB independent investigated ministers (Wee 1975, Teh suicide 1986), "
                "Transparency #5 globally, contrast regional kleptocracies (Suharto, 1MDB), yet Lee family "
                "crony capitalism hypocrisy (Temasek/GIC relatives). Harsh laws: Caning (Michael Fay 1994), "
                "death penalty drugs (400+ executed since 1991, foreigners Van Nguyen/Andrew Chan/Nagaenthran "
                "mental disability controversy), chewing gum banned 1992, homicide 0.16 per 100K world's "
                "lowest, 'nanny state' criticized but defenders cite safety. Internal Security Act: Detention "
                "without trial (Chia Thye Poh 32 years 1966-1998 longest political prisoner, Operation "
                "Spectrum 1987 'Marxist conspirators' 22 arrested, Amos Yee fled US asylum 2016), government "
                "justifies security, critics call repression. Succession: Goh Chok Tong 1990-2004 transitional, "
                "Lee Hsien Loong 2004-2024 cemented dynasty (Cambridge/Harvard, SAF Brigadier), Lawrence Wong "
                "May 2024-present first non-Lee since 1990, PAP 4G leadership untested, faces rising opposition "
                "(Workers' Party 10 seats 2020, Sengkang shock, Pritam Singh Leader Opposition), PAP support "
                "declining (61% 2020 vs 70%+ historical). Model exportability: China studied (Deng 1978, Suzhou "
                "1994, CCDI inspired CPIB), UAE/Qatar/Rwanda attempt, but unique conditions (tiny size, chokepoint "
                "wealth, external threats, English elite, LKY genius) difficult replicate. Democratic backsliding: "
                "POFMA 2019 'fake news' censorship, FICA 2021 foreign agents, gerrymandering refined, but educated "
                "youth demand accountability, internet harder control, generational deference fades. Future: PAP "
                "dominance continues medium-term but cracks emerging (4G leaders lack charisma, inequality "
                "resentment, US-China forces choice 0.30 probability). Wildcard: PAP loses majority 0.15, economic "
                "crisis 0.10, Lee corruption scandal 0.08, Workers' Party PM 0.05. Authoritarian development "
                "triumph but sustainability uncertain as founding mystique fades."
            )
        }
    
    def economic_miracle_zero_resources(self) -> Dict[str, Any]:
        """
        Economic miracle despite zero natural resources analysis.
        
        Stub framework covering geographic Malacca Strait chokepoint advantage, free
        trade port, petrochemical refining, finance hub $4T AUM, semiconductors,
        Changi Airport #1, zero corruption Transparency #5.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "economic_miracle_zero_resources",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Economic miracle zero resources analysis placeholder."
        }
    
    def us_china_balancing_act(self) -> Dict[str, Any]:
        """
        US-China strategic balancing and hedging analysis.
        
        Stub framework covering 74% Chinese but US-aligned security, Changi Naval
        Base P-8 Poseidon, US FTA 2004, vs China largest trade $160B, Belt and Road,
        South China Sea tensions, Lawrence Wong continues balancing.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "us_china_balancing_act",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: US-China balancing act analysis placeholder."
        }
    
    def malacca_strait_chokepoint(self) -> Dict[str, Any]:
        """
        Malacca Strait chokepoint control and port dominance analysis.
        
        Stub framework covering 1/3 global shipping (40% global trade), 70K vessels
        annually, oil tankers Middle East to China/Japan, container hub 37M TEUs 2023
        world's 2nd busiest, strategic leverage.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "malacca_strait_chokepoint",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Malacca Strait chokepoint analysis placeholder."
        }
    
    def soft_authoritarianism_model(self) -> Dict[str, Any]:
        """
        Soft authoritarianism governance model analysis.
        
        Stub framework covering elections facade, opposition crushed via libel/
        gerrymandering, POFMA censorship, FICA foreign agents, press freedom #129,
        democratic backsliding vs prosperity trade-off.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "soft_authoritarianism_model",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Soft authoritarianism model analysis placeholder."
        }
    
    def ethnic_harmony_policy(self) -> Dict[str, Any]:
        """
        Ethnic harmony policy and Chinese-Malay-Indian dynamics analysis.
        
        Stub framework covering HDB quota integration, bilingual education, national
        service, Reserved Presidency rotating, but Malay marginalization income gaps,
        citizenship restrictions, simmering tensions.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "ethnic_harmony_policy",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Ethnic harmony policy analysis placeholder."
        }
    
    def water_food_vulnerabilities(self) -> Dict[str, Any]:
        """
        Water/food vulnerabilities and Malaysia dependence analysis.
        
        Stub framework covering 1961 water treaty expires 2061, 40% imported Malaysia
        leverage weapon, desalination/NEWater reduces reliance, 90% food imports,
        30 by 30 initiative, climate sea rise low-lying existential.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "water_food_vulnerabilities",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Water/food vulnerabilities analysis placeholder."
        }
    
    def succession_leadership_transition(self) -> Dict[str, Any]:
        """
        Succession leadership transitions and PAP 4G dynamics analysis.
        
        Stub framework covering Lee Kuan Yew to Goh Chok Tong to Lee Hsien Loong
        to Lawrence Wong, nepotism accusations, 4G weakness untested, Workers'
        Party opposition rise, 2020 election 61% vs 70%+ historical.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "succession_leadership_transition",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Succession leadership transition analysis placeholder."
        }
    
    def get_all_frameworks(self) -> List[str]:
        """
        Get list of all available analysis frameworks.
        
        Returns:
            List of framework method names.
        """
        return [
            "lee_kuan_yew_legacy",
            "economic_miracle_zero_resources",
            "us_china_balancing_act",
            "malacca_strait_chokepoint",
            "soft_authoritarianism_model",
            "ethnic_harmony_policy",
            "water_food_vulnerabilities",
            "succession_leadership_transition"
        ]
    
    def get_framework_analysis(self, framework_name: str) -> Dict[str, Any]:
        """
        Get analysis from specific framework.
        
        Args:
            framework_name: Name of framework to execute
            
        Returns:
            Framework analysis results dictionary
            
        Raises:
            ValueError: If framework_name not recognized
        """
        frameworks = {
            "lee_kuan_yew_legacy": self.lee_kuan_yew_legacy,
            "economic_miracle_zero_resources": self.economic_miracle_zero_resources,
            "us_china_balancing_act": self.us_china_balancing_act,
            "malacca_strait_chokepoint": self.malacca_strait_chokepoint,
            "soft_authoritarianism_model": self.soft_authoritarianism_model,
            "ethnic_harmony_policy": self.ethnic_harmony_policy,
            "water_food_vulnerabilities": self.water_food_vulnerabilities,
            "succession_leadership_transition": self.succession_leadership_transition
        }
        
        if framework_name not in frameworks:
            raise ValueError(f"Framework '{framework_name}' not found")
        
        return frameworks[framework_name]()
