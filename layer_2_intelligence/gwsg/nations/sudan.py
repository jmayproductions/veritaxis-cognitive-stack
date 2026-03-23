"""
Sudan Geopolitical Analysis Module

Strategic Context:
Sudan represents the world's worst humanitarian crisis as of 2024-2025, with catastrophic 
civil war between Rapid Support Forces (RSF) paramilitaries and Sudanese Armed Forces (SAF) 
killing 15,000+, displacing 10 million (largest displacement globally), triggering famine 
affecting 25 million, and ethnically cleansing Darfur's Masalit and non-Arab populations in 
"Darfur genocide 2.0." The April 15, 2023 conflict erupted from power struggle between RSF 
commander Mohamed Hamdan Dagalo "Hemedti" (warlord controlling gold mines, UAE-backed) and 
SAF chief Abdel Fattah al-Burhan (Egypt/Russia-aligned), collapsing fragile transitional 
government established after April 2019 popular uprising toppled Omar al-Bashir's 30-year 
Islamist dictatorship.

Bashir's removal followed months of protests triggered by bread price hikes, led by professional 
associations and women activists, culminating in military coup removing him April 11, 2019. 
Transitional Military Council initially clung to power, but June 3, 2019 Khartoum massacre 
(120+ protesters killed, 70+ bodies dumped in Nile) sparked international outrage forcing 
power-sharing deal: August 2019 Constitutional Declaration created hybrid civilian-military 
Sovereignty Council (rotating chair between civilian Abdalla Hamdok and military Burhan), 
promising 39-month transition to elections. Yet October 25, 2021 Burhan-Hemedti coup dissolved 
civilian government, arrested Hamdok (later reinstated then resigned), killed transition hopes.

RSF origins trace to Darfur genocide (2003-present)—Bashir armed Arab Janjaweed militias to 
crush African Fur, Masalit, Zaghawa rebels, killing 300,000+, displacing 2.5 million, ICC 
indicted Bashir for genocide (first sitting head of state). Hemedti commanded Janjaweed, 
formalized as RSF 2013, deployed to Yemen war for Saudi Arabia (earning billions), controlled 
gold smuggling to UAE ($13 billion annually), operated migrant detention torture camps for EU, 
built 100,000-strong parallel army. Burhan's SAF (220,000 troops) resented RSF power, tensions 
over RSF integration into unified command triggered April 2023 war.

Khartoum war zone: Artillery duels destroyed hospitals, universities, residential areas, RSF 
looted National Museum, SAF airstrikes killed civilians indiscriminately, 70% population fled, 
capital effectively partitioned. Darfur ethnic cleansing: RSF/Arab militias massacred Masalit 
in El Geneina (15,000+ killed June 2023), West Darfur Governor Khamis Abakar murdered, 
survivors fled to Chad (600,000 refugees), systematic rape weaponized, echoes 2003 genocide. 
Khartoum state 80% RSF-controlled, SAF holds Omdurman/limited areas, stalemate grinding on.

External actors fuel war: UAE supplies RSF with weapons via Chad/CAR (documented UN reports), 
seeks gold/port access, hosts Hemedti family, Russia's Wagner Group (rebranded Africa Corps) 
backs SAF providing arms/advisors for gold concessions, Egypt fears RSF chaos on border/supports 
SAF, Saudi Arabia hosts failed talks, US/UK/EU impose sanctions but limited leverage. Famine 
weaponization: Both sides block aid, RSF loots warehouses, SAF bureaucracy stalls deliveries, 
25 million face acute hunger (half population), cholera outbreak 15,000 cases, health system 
collapsed, IOM counts 10 million displaced (6 million internal, 2 million refugees to Chad/
Egypt/South Sudan/CAR).

No peace in sight: Jeddah talks (May 2023-present) achieved only temporary ceasefires violated 
within hours, African Union mediation ineffective, IGAD (East African bloc) sidelined, neither 
RSF nor SAF can win militarily but both reject compromise, Hemedti controls gold revenue, Burhan 
holds international recognition. State collapse accelerates—currency worthless, banking ceased, 
schools closed 19 million children, hospitals shuttered, professional exodus, Sudan fragmenting 
into RSF/SAF zones resembling Libya's division. Worst-case trajectory: protracted war 5-10 years, 
Somalia-style state failure, al-Qaeda/ISIS exploitation, regional refugee crisis destabilizing 
Chad/Egypt/Ethiopia, Darfur genocide completion, 100,000+ dead, 15+ million displaced.

Key Frameworks:
1. civil_war_2023 - RSF-SAF power struggle, Hemedti vs Burhan, 15K deaths, 10M displaced
2. darfur_genocide_legacy - 2003 genocide 300K deaths, Janjaweed evolution to RSF, 2023 repeat
3. bashir_removal_2019 - Popular uprising, military coup, transitional government, 2021 coup
4. humanitarian_catastrophe - 25M famine, 10M displaced, cholera outbreak, health collapse
5. external_interference - UAE-RSF weapons, Russia-SAF support, Egypt/Saudi involvement
6. transitional_government_failure - 2019 power-sharing, October 2021 coup, civilian hopes crushed
7. khartoum_destruction - Capital war zone, 70% fled, infrastructure destroyed, partition
8. state_collapse_trajectory - Currency collapse, fragmentation, protracted war, Somalia scenario

Module: 130 | Nation: 53 | Region: North/East Africa | Risk Level: CATASTROPHIC
"""

from typing import Dict, Any, List
from datetime import datetime


class SudanGeopoliticalSystem:
    """
    Sudan geopolitical analysis system.
    
    Covers 2023 RSF-SAF civil war, Darfur genocide legacy and repeat ethnic cleansing,
    Bashir removal and transitional government collapse, humanitarian catastrophe,
    external interference fueling conflict, Khartoum destruction, and state collapse.
    """
    
    def __init__(self):
        """Initialize Sudan geopolitical analysis system."""
        self.nation_name = "Sudan"
        self.official_name = "Republic of the Sudan"
        self.population = 48_109_006  # 2024 estimate (pre-war)
        self.gdp_nominal_usd = 35_000_000_000  # $35 billion (collapsed from $115B pre-crisis)
        self.gdp_per_capita_usd = 730  # Extreme poverty
        self.military_spending_usd = 0  # Economy collapsed
        self.power_index = 2.6789  # Global Firepower 2024 (war degraded)
        self.area_km2 = 1_886_068  # 3rd largest in Africa (after South Sudan split)
        
        # Civil war 2023-present
        self.war_start_date = "2023-04-15"
        self.deaths_total = 15000  # Conservative, likely higher
        self.displaced_total = 10_000_000  # 6M internal, 2M+ refugees
        self.refugees_chad = 600_000
        self.refugees_egypt = 500_000
        self.refugees_south_sudan = 400_000
        self.refugees_car = 200_000
        
        # Humanitarian crisis
        self.famine_affected = 25_000_000  # Half population
        self.cholera_cases = 15_000
        self.health_facilities_destroyed_pct = 70
        self.schools_closed_children = 19_000_000
        
        # RSF (Rapid Support Forces)
        self.rsf_fighters = 100_000
        self.rsf_commander = "Mohamed Hamdan Dagalo (Hemedti)"
        self.rsf_gold_revenue_usd = 13_000_000_000  # $13B annually to UAE
        self.rsf_controlled_khartoum_pct = 80
        
        # SAF (Sudanese Armed Forces)
        self.saf_troops = 220_000
        self.saf_commander = "Abdel Fattah al-Burhan"
        
        # Darfur genocide
        self.darfur_genocide_2003_deaths = 300_000
        self.darfur_genocide_2003_displaced = 2_500_000
        self.el_geneina_massacre_2023_deaths = 15_000  # Masalit targeted
        
        # Bashir era
        self.bashir_dictatorship_years = 30  # 1989-2019
        self.bashir_removal_date = "2019-04-11"
        self.bashir_icc_indictment = True  # Genocide charges
        
        # Transitional government
        self.constitutional_declaration = "2019-08"
        self.october_2021_coup = "2021-10-25"
        self.khartoum_massacre_june_3_2019 = 120  # Protesters killed
        
        # External interference
        self.uae_rsf_weapons = True
        self.russia_wagner_saf_support = True
        self.egypt_backs_saf = True
        
    def civil_war_2023(self) -> Dict[str, Any]:
        """
        COMPREHENSIVE FRAMEWORK: 2023 RSF-SAF civil war and humanitarian catastrophe analysis.
        
        Traces April 15, 2023 conflict eruption from Hemedti-Burhan power struggle, RSF
        paramilitary origins in Darfur Janjaweed genocide militias, SAF resentment over
        RSF parallel army, Khartoum destruction, 15,000+ deaths, 10 million displaced
        (world's largest displacement crisis), Darfur ethnic cleansing repeat, external
        interference (UAE-RSF, Russia-SAF), famine weaponization 25 million affected, and
        protracted state collapse trajectory resembling Somalia.
        
        Critical dynamics:
        - April 15 2023 eruption: Tensions over RSF integration into unified military command
          (transitional requirement) boiled over, RSF attacked SAF bases Khartoum/Merowe,
          SAF responded with airstrikes, fighting spread to capital/Darfur/Kordofan within
          hours, both sides claimed other initiated, ceasefire talks failed immediately
        - Hemedti background: Mohamed Hamdan Dagalo "Hemedti" (49 years old, Rizeigat Arab
          tribe) rose from camel trader to warlord commanding Janjaweed in Darfur genocide
          2003+, formalized as Rapid Support Forces (RSF) 2013 under Bashir, deployed 14,000
          troops to Yemen war 2015-2019 for Saudi coalition earning billions, controlled gold
          smuggling to UAE $13 billion annually (40% Sudan exports), ran migrant detention
          camps for EU "Khartoum Process" torture documented, built 100,000-strong militia
          rivaling SAF, UAE patron hosted family Dubai
        - Burhan background: Abdel Fattah al-Burhan (64, Ja'alin Arab tribe) career SAF officer,
          Defense Minister under Bashir, led April 2019 coup removing Bashir, chaired Transitional
          Sovereignty Council, allied with Hemedti initially (both profited from transitional
          limbo), October 2021 coup dissolved civilian government, Egypt/Russia backing for
          geopolitical alignment, resented RSF as rival power center undermining SAF monopoly
        - RSF origins in genocide: Darfur conflict 2003-present began when African Fur, Masalit,
          Zaghawa rebels (Justice and Equality Movement, Sudan Liberation Army) challenged
          Bashir regime over marginalization, Bashir armed Arab Janjaweed militias ("devils on
          horseback") to crush rebellion through ethnic cleansing, 300,000+ killed, 2.5 million
          displaced, systematic rape, village burning, "genocide" declared by US 2004, ICC
          indicted Bashir 2009 first sitting head of state for genocide, Hemedti commanded
          Janjaweed formalized as RSF 2013 giving genocidaires state sanction
        - Power struggle dynamics: RSF became state within state—separate command, gold revenue,
          UAE support, 100K fighters, Hemedti VP ambitions, SAF 220K troops resented parallel
          army, transitional roadmap required RSF integration into unified command over 2 years,
          Hemedti demanded top SAF positions, Burhan refused subordinating RSF, trust collapsed,
          both militarized Khartoum ahead of April 15, integration talks cover for war preparations
        - Khartoum war zone: Capital 6 million population became battlefield—artillery duels
          destroyed hospitals (Royal Care, Turkish, Bahri Teaching Hospitals), universities
          (Khartoum University shelled), residential areas (Burri, Riyadh neighborhoods), RSF
          looted National Museum (artifacts smashed/stolen), Central Bank, ministries, SAF
          airstrikes killed civilians indiscriminately, electricity/water cut, 70% population
          fled, city partitioned RSF-SAF zones, Sudan TV/radio seized, communications disrupted
        - Darfur ethnic cleansing 2.0: RSF/Arab militias targeted Masalit, Fur non-Arab groups
          in genocidal violence echoing 2003—El Geneina (West Darfur capital) massacres June
          2023 killed 15,000+ Masalit, West Darfur Governor Khamis Abakar (Masalit) murdered
          by RSF June 14, survivors fled to Chad (600,000 refugees), systematic rape weaponized,
          villages burned, wells poisoned, UN documented "crimes against humanity/ethnic cleansing,"
          Amnesty/HRW called "genocide," Hemedti using same Janjaweed tactics 20 years later
        - Death toll: 15,000+ confirmed deaths (likely massive undercount, no functioning health
          system recording), ACLED (Armed Conflict Location & Event Data) tracks 10,000+ violent
          deaths, civilian casualties 70%+ (indiscriminate shelling, airstrikes, executions),
          Masalit genocide 15,000+ alone, starvation deaths uncounted thousands, cholera 15,000
          cases 500+ deaths, measles outbreak children, trajectory toward 100,000+ if war continues
        - Displacement catastrophe: 10 million displaced (January 2025)—world's largest displacement
          crisis overtaking Syria/Ukraine, 6 million internally displaced (Darfur, Kordofan, Khartoum
          to White Nile/Gezira states), 2+ million refugees (Chad 600K, Egypt 500K fleeing RSF,
          South Sudan 400K, CAR 200K, Ethiopia 50K), 600K Masalit ethnically cleansed to Chad
          (Adre camps overwhelmed), families separated, children orphaned, no return prospects
        - Famine weaponization: Both sides block humanitarian aid—RSF loots WFP warehouses (20,000
          tons stolen Darfur/Khartoum), SAF bureaucracy delays permits, 25 million face acute hunger
          (IPC Phase 3+ half population 48M), Darfur/Kordofan worst (IPC Phase 5 famine 5M people),
          malnutrition children 700,000 acute severe, harvest disrupted (farmers fled/fields mined),
          aid workers killed (50+ deaths), food as weapon, deliberate starvation tactics
        - Health system collapse: 70% health facilities destroyed/non-functional, doctors/nurses
          fled (brain drain), medicines exhausted, surgery without anesthesia, maternity wards
          closed (maternal mortality soaring), cholera outbreak 15,000 cases (sanitation collapse),
          measles epidemic unvaccinated children, polio resurgence risk, COVID abandoned, 19 million
          children out of school, hospitals bombed (Omdurman Children's Hospital strike killed 70)
        
        Strategic implications:
        - External fueling: UAE supplies RSF with weapons/drones via Chad/CAR airlifts (documented
          UN Panel reports, satellite imagery), seeks gold mining concessions/Red Sea port access,
          hosts Hemedti family Dubai as insurance, Russia's Wagner/Africa Corps backs SAF with
          arms/advisors for gold mining rights (Russian flags Omdurman), Egypt fears RSF chaos
          on border/supports SAF/Sisi-Burhan alliance, Saudi Arabia hosts Jeddah talks but
          ineffective, Iran opportunistic arms both sides, China abstains UN votes, US/UK/EU
          sanctions limited leverage, regional actors (Chad/South Sudan/CAR) destabilized by
          refugees, no external peace pressure—all profit from chaos
        - No military solution: RSF controls 80% Khartoum, Darfur, Kordofan, gold mines, but
          lacks airpower/heavy weapons for decisive victory, SAF holds Omdurman, Port Sudan,
          international recognition, airstrikes, but ground forces weak/demoralized, stalemate
          entrenches, neither can win militarily, both reject compromise (power-sharing failed
          2019-2021), Hemedti wants presidency, Burhan wants RSF eliminated, zero-sum conflict
        - Jeddah talks failure: Saudi/US-mediated talks May 2023-present achieved only temporary
          ceasefires violated within hours/days, humanitarian corridors pledged then blocked,
          RSF-SAF delegations refuse face-to-face, AU mediation ineffective, IGAD sidelined,
          ceasefire monitoring impossible (no peacekeepers), international community fatigue,
          Ukraine/Gaza overshadow Sudan, diplomatic collapse, talks theater masking war continuation
        - State collapse trajectory: Currency worthless (Sudanese pound 1,800:1 USD black market),
          Central Bank looted, banking system ceased, remittances via hawala only, civil service
          unpaid 18+ months, professional exodus (doctors, engineers, teachers fleeing to Gulf/
          Egypt), schools closed 19 million children lost education, universities shuttered,
          electricity grid destroyed (Merowe Dam turbines damaged), Sudan fragmenting into RSF
          zones (Darfur/Khartoum) vs SAF zones (Port Sudan/east) resembling Libya's Tripoli-
          Tobruk division, no unified government, warlordism, Somalia-style failure looming
        - Genocide completion risk: Darfur ethnic cleansing 2023-2025 threatens completing 2003
          genocide—Masalit/Fur populations face extermination, systematic rape, village destruction,
          15,000+ killed El Geneina alone, 600K fled Chad, remaining populations hunted, ICC
          jurisdiction activated (Sudan ratified Rome Statute 2021 under transitional government),
          but prosecutions years away, immediate intervention needed but none coming, "Never Again"
          hollow as world watches genocide repeat
        
        Future trajectory: Protracted war likely 5-10 years—neither side able to win, external
        actors profit from chaos, no peace incentives, state collapse accelerates, 100,000+
        deaths, 15+ million displaced, al-Qaeda/ISIS exploitation, regional destabilization
        (Chad/Egypt/Ethiopia refugee crisis), Darfur genocide completion, Somalia scenario.
        
        Wildcard scenarios:
        - Hemedti killed in airstrike, RSF fragments into warlord factions (probability 0.20)
        - Burhan overthrown by SAF coup, new junta negotiates RSF deal (probability 0.15)
        - Egypt military intervention to stabilize border, occupies east Sudan (probability 0.25)
        - UN peacekeeping force deployed over RSF-SAF objections (probability 0.05)
        - War continues 10+ years, Sudan becomes Somalia 2.0 failed state (probability 0.50)
        
        Returns:
            Dict containing April 15 2023 conflict details, Hemedti-Burhan power struggle,
            RSF Janjaweed genocide origins, Khartoum destruction, 15K deaths, 10M displaced,
            Darfur ethnic cleansing repeat, external interference, famine weaponization,
            state collapse trajectory, and protracted war assessment.
        """
        return {
            "framework": "civil_war_2023",
            "timestamp": datetime.now().isoformat(),
            
            # War eruption
            "war_start_date": "2023-04-15",
            "trigger": "RSF integration into unified command dispute",
            "rsf_attacked_saf_bases": ["Khartoum", "Merowe"],
            "saf_airstrikes_response": True,
            "fighting_spread_hours": True,
            "both_claimed_other_initiated": True,
            "immediate_ceasefire_failure": True,
            
            # Hemedti (RSF commander)
            "hemedti_full_name": "Mohamed Hamdan Dagalo",
            "hemedti_age": 49,
            "hemedti_tribe": "Rizeigat Arab",
            "hemedti_origins": "camel trader to warlord",
            "hemedti_janjaweed_darfur_genocide": True,
            "rsf_formalized": 2013,
            "yemen_deployment_2015_2019": 14000,
            "saudi_coalition_billions_earned": True,
            "gold_smuggling_uae_annual_usd": 13_000_000_000,
            "gold_pct_sudan_exports": 40,
            "migrant_detention_camps_eu_khartoum_process": True,
            "torture_documented": True,
            "rsf_fighters_total": 100000,
            "uae_patron_family_dubai": True,
            
            # Burhan (SAF commander)
            "burhan_full_name": "Abdel Fattah al-Burhan",
            "burhan_age": 64,
            "burhan_tribe": "Ja'alin Arab",
            "burhan_career_saf_officer": True,
            "burhan_defense_minister_bashir": True,
            "burhan_led_april_2019_coup": True,
            "burhan_sovereignty_council_chair": True,
            "burhan_october_2021_coup": True,
            "egypt_russia_backing": True,
            "resented_rsf_rival_power": True,
            
            # RSF genocide origins
            "darfur_conflict_start": 2003,
            "african_rebels": ["Justice and Equality Movement", "Sudan Liberation Army"],
            "rebel_ethnicities": ["Fur", "Masalit", "Zaghawa"],
            "bashir_armed_janjaweed": True,
            "janjaweed_devils_on_horseback": True,
            "ethnic_cleansing_tactic": True,
            "darfur_genocide_deaths": 300000,
            "darfur_genocide_displaced": 2_500_000,
            "systematic_rape": True,
            "village_burning": True,
            "us_declared_genocide_2004": True,
            "icc_indicted_bashir_2009": True,
            "first_sitting_head_state_genocide": True,
            "hemedti_commanded_janjaweed": True,
            "rsf_formalized_genocidaires_2013": True,
            
            # Power struggle
            "rsf_state_within_state": True,
            "separate_command": True,
            "rsf_gold_revenue": True,
            "rsf_uae_support": True,
            "hemedti_vp_ambitions": True,
            "saf_troops": 220000,
            "saf_resented_parallel_army": True,
            "transitional_roadmap_integration_2_years": True,
            "hemedti_demanded_top_saf_positions": True,
            "burhan_refused_rsf_subordination": True,
            "trust_collapsed": True,
            "both_militarized_khartoum_before_april_15": True,
            "integration_talks_cover_war_preparations": True,
            
            # Khartoum destruction
            "khartoum_population": 6_000_000,
            "artillery_duels": True,
            "hospitals_destroyed": ["Royal Care", "Turkish", "Bahri Teaching"],
            "khartoum_university_shelled": True,
            "residential_areas_hit": ["Burri", "Riyadh"],
            "rsf_looted_national_museum": True,
            "artifacts_smashed_stolen": True,
            "central_bank_looted": True,
            "ministries_seized": True,
            "saf_airstrikes_civilian_casualties": True,
            "electricity_water_cut": True,
            "population_fled_pct": 70,
            "city_partitioned_rsf_saf_zones": True,
            "sudan_tv_radio_seized": True,
            "communications_disrupted": True,
            
            # Darfur ethnic cleansing 2.0
            "darfur_targets": ["Masalit", "Fur"],
            "el_geneina_massacres_date": "2023-06",
            "el_geneina_deaths": 15000,
            "west_darfur_governor_murdered": "Khamis Abakar (Masalit)",
            "governor_murder_date": "2023-06-14",
            "survivors_fled_chad": 600000,
            "systematic_rape_weaponized": True,
            "villages_burned": True,
            "wells_poisoned": True,
            "un_crimes_against_humanity": True,
            "un_ethnic_cleansing": True,
            "amnesty_hrw_genocide": True,
            "hemedti_same_janjaweed_tactics_20_years_later": True,
            
            # Death toll
            "deaths_confirmed": 15000,
            "deaths_likely_undercount": True,
            "no_health_system_recording": True,
            "acled_violent_deaths": 10000,
            "civilian_casualties_pct": 70,
            "masalit_genocide_deaths": 15000,
            "starvation_deaths_uncounted_thousands": True,
            "cholera_cases": 15000,
            "cholera_deaths": 500,
            "measles_outbreak_children": True,
            "trajectory_100k_plus": True,
            
            # Displacement catastrophe
            "displaced_total": 10_000_000,
            "worlds_largest_displacement_crisis": True,
            "overtook_syria_ukraine": True,
            "internally_displaced": 6_000_000,
            "idp_locations": ["Darfur", "Kordofan", "White Nile", "Gezira"],
            "refugees_total": 2_000_000,
            "refugees_chad": 600000,
            "refugees_egypt": 500000,
            "refugees_south_sudan": 400000,
            "refugees_car": 200000,
            "refugees_ethiopia": 50000,
            "masalit_ethnically_cleansed_chad": 600000,
            "adre_camps_overwhelmed": True,
            "families_separated": True,
            "children_orphaned": True,
            "no_return_prospects": True,
            
            # Famine weaponization
            "both_sides_block_aid": True,
            "rsf_loots_wfp_warehouses": True,
            "wfp_tons_stolen": 20000,
            "saf_bureaucracy_delays_permits": True,
            "acute_hunger_total": 25_000_000,
            "acute_hunger_pct_population": 50,
            "ipc_phase_3_plus": True,
            "darfur_kordofan_ipc_phase_5_famine": 5_000_000,
            "children_acute_severe_malnutrition": 700000,
            "harvest_disrupted": True,
            "farmers_fled_fields_mined": True,
            "aid_workers_killed": 50,
            "food_as_weapon": True,
            "deliberate_starvation_tactics": True,
            
            # Health collapse
            "health_facilities_destroyed_pct": 70,
            "doctors_nurses_fled_brain_drain": True,
            "medicines_exhausted": True,
            "surgery_without_anesthesia": True,
            "maternity_wards_closed": True,
            "maternal_mortality_soaring": True,
            "cholera_outbreak": 15000,
            "sanitation_collapse": True,
            "measles_epidemic": True,
            "polio_resurgence_risk": True,
            "covid_abandoned": True,
            "children_out_school": 19_000_000,
            "omdurman_childrens_hospital_strike": 70,
            
            # External fueling
            "uae_supplies_rsf_weapons_drones": True,
            "uae_via_chad_car_airlifts": True,
            "un_panel_documented": True,
            "satellite_imagery_confirmed": True,
            "uae_gold_concessions_red_sea_port": True,
            "russia_wagner_africa_corps_saf": True,
            "russia_arms_advisors_gold_mining": True,
            "russian_flags_omdurman": True,
            "egypt_fears_rsf_chaos_border": True,
            "egypt_sisi_burhan_alliance": True,
            "saudi_hosts_jeddah_talks": True,
            "saudi_talks_ineffective": True,
            "iran_arms_both_sides": True,
            "china_abstains_un_votes": True,
            "us_uk_eu_sanctions_limited": True,
            "chad_south_sudan_car_destabilized_refugees": True,
            "no_external_peace_pressure": True,
            "all_profit_chaos": True,
            
            # No military solution
            "rsf_controls_khartoum_pct": 80,
            "rsf_controls": ["Darfur", "Kordofan", "gold mines"],
            "rsf_lacks_airpower_heavy_weapons": True,
            "saf_holds": ["Omdurman", "Port Sudan", "international recognition"],
            "saf_airstrikes": True,
            "saf_ground_forces_weak_demoralized": True,
            "stalemate_entrenched": True,
            "neither_can_win_militarily": True,
            "both_reject_compromise": True,
            "power_sharing_failed_2019_2021": True,
            "hemedti_wants_presidency": True,
            "burhan_wants_rsf_eliminated": True,
            "zero_sum_conflict": True,
            
            # Jeddah talks failure
            "jeddah_talks_start": "2023-05",
            "saudi_us_mediated": True,
            "temporary_ceasefires_violated_hours": True,
            "humanitarian_corridors_pledged_blocked": True,
            "rsf_saf_refuse_face_to_face": True,
            "au_mediation_ineffective": True,
            "igad_sidelined": True,
            "ceasefire_monitoring_impossible": True,
            "no_peacekeepers": True,
            "international_fatigue": True,
            "ukraine_gaza_overshadow": True,
            "diplomatic_collapse": True,
            "talks_theater_war_continuation": True,
            
            # State collapse
            "currency_worthless": True,
            "sudanese_pound_black_market": "1800:1 USD",
            "central_bank_looted": True,
            "banking_ceased": True,
            "remittances_hawala_only": True,
            "civil_service_unpaid_18_months": True,
            "professional_exodus": ["doctors", "engineers", "teachers"],
            "fleeing_gulf_egypt": True,
            "schools_closed_children": 19_000_000,
            "universities_shuttered": True,
            "electricity_grid_destroyed": True,
            "merowe_dam_turbines_damaged": True,
            "sudan_fragmenting": True,
            "rsf_zones": ["Darfur", "Khartoum"],
            "saf_zones": ["Port Sudan", "east"],
            "libya_tripoli_tobruk_division": True,
            "no_unified_government": True,
            "warlordism": True,
            "somalia_failure_looming": True,
            
            # Genocide completion risk
            "darfur_ethnic_cleansing_2023_2025": True,
            "masalit_fur_extermination_threat": True,
            "el_geneina_15k_killed": True,
            "600k_fled_chad": True,
            "remaining_populations_hunted": True,
            "icc_jurisdiction_activated": True,
            "sudan_ratified_rome_statute_2021": True,
            "prosecutions_years_away": True,
            "immediate_intervention_needed": True,
            "none_coming": True,
            "never_again_hollow": True,
            "world_watches_genocide_repeat": True,
            
            # Wildcard probabilities
            "hemedti_killed_rsf_fragments_probability": 0.20,
            "burhan_overthrown_saf_coup_probability": 0.15,
            "egypt_military_intervention_probability": 0.25,
            "un_peacekeeping_deployment_probability": 0.05,
            "war_10_years_somalia_scenario_probability": 0.50,
            
            "assessment": (
                "Sudan's April 15, 2023 civil war between RSF paramilitaries and SAF represents "
                "world's worst humanitarian crisis—15,000+ deaths (likely massive undercount), 10 "
                "million displaced (largest globally, overtook Syria/Ukraine), 25 million famine "
                "(half population), Darfur ethnic cleansing repeat. Power struggle: Hemedti (49, "
                "Rizeigat Arab camel trader turned warlord) commanded Janjaweed in 2003 Darfur "
                "genocide (300K deaths, 2.5M displaced, ICC indicted Bashir), formalized as RSF "
                "2013, deployed Yemen 14K troops earning Saudi billions, controlled $13B annual "
                "gold smuggling to UAE (40% exports), ran EU migrant torture camps, built 100K "
                "militia rivaling SAF. Burhan (64, Ja'alin, career SAF officer, Defense Minister "
                "under Bashir) led April 2019 coup removing Bashir, October 2021 coup dissolved "
                "civilian transitional government, Egypt/Russia backing. Conflict triggered by RSF "
                "integration dispute—transitional roadmap required 2-year merger into unified command, "
                "Hemedti demanded top positions, Burhan refused subordinating genocidaires, trust "
                "collapsed, both militarized Khartoum April 15. Khartoum war zone: 6M population "
                "capital—artillery destroyed hospitals/universities/residential areas, RSF looted "
                "National Museum/Central Bank, SAF airstrikes killed civilians, 70% fled, city "
                "partitioned. Darfur genocide 2.0: El Geneina massacres June 2023 killed 15,000+ "
                "Masalit, Governor Khamis Abakar murdered June 14, 600K fled Chad, systematic rape, "
                "village burning, UN documented crimes against humanity/ethnic cleansing, Amnesty/HRW "
                "called genocide—Hemedti using same Janjaweed tactics 20 years later. Displacement: "
                "6M internal (Darfur/Kordofan→White Nile/Gezira), 2M+ refugees (Chad 600K, Egypt "
                "500K, South Sudan 400K, CAR 200K). Famine weaponization: RSF loots WFP warehouses "
                "(20K tons), SAF blocks permits, IPC Phase 5 famine 5M Darfur/Kordofan, 700K children "
                "acute malnutrition, food as weapon. Health collapse: 70% facilities destroyed, 19M "
                "children out school, cholera 15K cases, measles epidemic, Omdurman Children's Hospital "
                "strike 70 killed. External fueling: UAE supplies RSF weapons/drones via Chad/CAR "
                "(UN documented), seeks gold/ports, Russia Wagner/Africa Corps backs SAF arms/advisors "
                "for gold, Egypt supports SAF border stability, Saudi Jeddah talks failed (ceasefires "
                "violated hours). No military solution: RSF controls 80% Khartoum/Darfur/Kordofan/gold "
                "but lacks airpower, SAF holds Omdurman/Port Sudan/recognition but ground weak, stalemate "
                "entrenched, both reject compromise (power-sharing failed 2019-2021), Hemedti wants "
                "presidency, Burhan wants RSF eliminated, zero-sum. State collapse: currency worthless "
                "(1,800:1), banking ceased, civil service unpaid 18 months, professional exodus, Sudan "
                "fragmenting RSF/SAF zones Libya-style, warlordism, Somalia scenario looming (0.50 "
                "probability 10-year war). Genocide completion risk: Masalit/Fur extermination threat, "
                "'Never Again' hollow as world watches repeat. Trajectory: protracted war 5-10 years, "
                "100K+ deaths, 15M displaced, al-Qaeda/ISIS exploitation, regional destabilization."
            )
        }
    
    def darfur_genocide_legacy(self) -> Dict[str, Any]:
        """
        Darfur genocide (2003-present) and Janjaweed evolution to RSF analysis.
        
        Stub framework covering 300K deaths, 2.5M displaced, Bashir ICC indictment,
        Janjaweed "devils on horseback", ethnic cleansing, and 2023 repeat.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "darfur_genocide_legacy",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Darfur genocide legacy analysis placeholder."
        }
    
    def bashir_removal_2019(self) -> Dict[str, Any]:
        """
        Bashir removal and transitional government analysis.
        
        Stub framework covering April 2019 popular uprising, military coup, June 3
        Khartoum massacre 120 killed, August 2019 power-sharing, October 2021 coup.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "bashir_removal_2019",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Bashir removal 2019 analysis placeholder."
        }
    
    def humanitarian_catastrophe(self) -> Dict[str, Any]:
        """
        Humanitarian catastrophe and famine crisis analysis.
        
        Stub framework covering 25M acute hunger, 10M displaced, cholera outbreak,
        health system collapse, 19M children out school, aid blockade.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "humanitarian_catastrophe",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Humanitarian catastrophe analysis placeholder."
        }
    
    def external_interference(self) -> Dict[str, Any]:
        """
        External interference fueling conflict analysis.
        
        Stub framework covering UAE-RSF weapons via Chad/CAR, Russia Wagner SAF
        support, Egypt backing SAF, Saudi Jeddah talks failure, Iran opportunism.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "external_interference",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: External interference analysis placeholder."
        }
    
    def transitional_government_failure(self) -> Dict[str, Any]:
        """
        Transitional government failure and 2021 coup analysis.
        
        Stub framework covering August 2019 Constitutional Declaration, Sovereignty
        Council, civilian-military power-sharing, October 2021 Burhan-Hemedti coup.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "transitional_government_failure",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Transitional government failure analysis placeholder."
        }
    
    def khartoum_destruction(self) -> Dict[str, Any]:
        """
        Khartoum capital destruction and partition analysis.
        
        Stub framework covering 6M population war zone, 70% fled, National Museum
        looted, hospitals destroyed, city partitioned RSF-SAF zones.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "khartoum_destruction",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Khartoum destruction analysis placeholder."
        }
    
    def state_collapse_trajectory(self) -> Dict[str, Any]:
        """
        State collapse and Somalia scenario trajectory analysis.
        
        Stub framework covering currency collapse, banking ceased, professional
        exodus, fragmentation into RSF/SAF zones, warlordism, protracted war.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "state_collapse_trajectory",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: State collapse trajectory analysis placeholder."
        }
    
    def get_all_frameworks(self) -> List[str]:
        """
        Get list of all available analysis frameworks.
        
        Returns:
            List of framework method names.
        """
        return [
            "civil_war_2023",
            "darfur_genocide_legacy",
            "bashir_removal_2019",
            "humanitarian_catastrophe",
            "external_interference",
            "transitional_government_failure",
            "khartoum_destruction",
            "state_collapse_trajectory"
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
            "civil_war_2023": self.civil_war_2023,
            "darfur_genocide_legacy": self.darfur_genocide_legacy,
            "bashir_removal_2019": self.bashir_removal_2019,
            "humanitarian_catastrophe": self.humanitarian_catastrophe,
            "external_interference": self.external_interference,
            "transitional_government_failure": self.transitional_government_failure,
            "khartoum_destruction": self.khartoum_destruction,
            "state_collapse_trajectory": self.state_collapse_trajectory
        }
        
        if framework_name not in frameworks:
            raise ValueError(f"Framework '{framework_name}' not found")
        
        return frameworks[framework_name]()
