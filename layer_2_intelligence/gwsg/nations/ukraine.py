"""
Ukraine Geopolitical System Module
Created: 2025-11-05
Nation ID: 43
Population: 37 million (2024 estimate, down from 52M in 1991)
Power Index: 0.52 (wartime military strength, economic devastation)

Strategic Context:
- Russia invasion: February 24, 2022 full-scale invasion, 600K+ casualties combined, 8M refugees fled
- Zelensky leadership: Comedian to wartime president, "I need ammunition not a ride", international icon
- Western dependence: $200B+ military aid (US $175B, EU $50B), F-16s, HIMARS, Patriot, ammunition critical
- Territorial loss: Crimea 2014 annexed, Donetsk/Luhansk 18% territory occupied, reconstruction $750B
- NATO pathway: 2008 Bucharest promise, 2023 Vilnius postponed, Article 5 guarantee delayed
- Corruption legacy: Pre-2022 oligarch capture (Kolomoisky, Poroshenko), wartime reforms 50% progress
- Grain weapon: 30% global wheat pre-war, Black Sea corridor vital, food security leverage
- Demographic collapse: 52M→37M population loss, 8M refugees, 1M+ deaths projected, aging crisis

Key Frameworks:
1. russia_invasion_2022() - Feb 24 invasion, 600K+ casualties, Bucha/Mariupol war crimes, NATO $200B support
2. zelensky_wartime_leadership() - Comedian→president, staying in Kyiv, corruption crackdown, martial law
3. western_military_dependence() - F-16s, HIMARS, Patriot, $175B US aid, ammunition shortage, Trump risk
4. territorial_loss_crimea_donbas() - 2014 Crimea, 18% territory occupied, reconstruction $750B
5. nato_membership_pathway() - 2008 promise, 2023 Vilnius postponed, Article 5 delayed indefinitely
6. oligarch_corruption_legacy() - Pre-2022 capture, Kolomoisky/Poroshenko, wartime reforms partial
7. grain_export_weapon() - 30% global wheat, Black Sea corridor, Global South food security leverage
8. demographic_collapse() - 52M→37M, 8M refugees never return, 1M deaths, aging/depopulation crisis
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime
from ...core.base_framework import NationAnalysisFramework


class UkraineGeopoliticalSystem(NationAnalysisFramework):
    """
    Ukraine Geopolitical Analysis System
    
    Strategic Overview:
    Ukraine represents the defining geopolitical crisis of the 2020s - Russia's February 24, 2022 
    full-scale invasion (after 2014 Crimea annexation and Donbas proxy war) transformed Europe's 
    security architecture, triggered largest refugee crisis since WWII (8 million fled), unified 
    NATO/EU response ($200B+ military aid), and exposed Putin's imperial ambitions. President 
    Volodymyr Zelensky's transformation from comedian (2019 election 73% landslide on anti-corruption 
    platform) to wartime leader ("I need ammunition, not a ride") galvanized Western support, but 
    war's trajectory remains uncertain with 600,000+ casualties combined, 18% territory occupied, 
    and 2025 Trump presidency threatening aid flows.
    
    The invasion failed to achieve Putin's goals - decapitation strike on Kyiv collapsed in 35 days 
    (Battle of Kyiv February-April 2022, Russian retreat April 2), regime change attempt thwarted 
    by Zelensky staying, NATO expansion accelerated (Finland/Sweden joined), and Ukrainian resistance 
    exceeded all expectations. But Russia adapted to attritional warfare: mobilized 300K+ troops 
    (September 2022 partial mobilization), concentrated artillery superiority (10:1 shell advantage 
    mid-2023), and occupied 18% territory (Crimea, Donetsk, Luhansk, Zaporizhzhia, Kherson parts). 
    Ukraine's 2023 counteroffensive failed to break through Russian defensive lines despite Western 
    tanks/IFVs, exposing ammunition shortages and minefields.
    
    Western military dependence defines Ukraine's survival - US provided $175 billion total aid 
    (military $113B, economic $26B, humanitarian $36B), EU €50 billion, UK £12 billion. Critical 
    systems: HIMARS (long-range precision), Patriot (air defense), F-16s (air superiority, arrived 
    2024), Abrams/Leopard/Challenger tanks, artillery shells (155mm shortage chronic). But 2024 
    US Congress aid freeze (6-month delay) and 2025 Trump election ("deal in 24 hours" claims) 
    create existential uncertainty - ammunition production 25% of Russia's, GDP collapsed 30% 
    (2022), reserves $40B vs reconstruction needs $750 billion.
    
    Territorial losses compound: Crimea annexed March 2014 (referendum sham 97% join Russia, 
    international rejection), Donetsk/Luhansk "People's Republics" (2014-2022 frozen conflict, 
    14,000 deaths), February 2022 invasion expanded to Zaporizhzhia/Kherson (southern land bridge). 
    Total 110,000 km² occupied (18% of 603,628 km²), 8 million displaced internally, 8 million 
    refugees abroad (Poland 1.5M, Germany 1.2M, Czech 500K). Reconstruction estimates $750B over 
    decade (World Bank), but frozen Russian assets only $300B (legal obstacles to seizure).
    
    NATO membership pathway remains blocked despite 2008 Bucharest Summit promise ("will become 
    members") - Germany/France feared provoking Russia, 2023 Vilnius Summit offered "invitation 
    when conditions met" (no timeline), Article 5 guarantee delayed indefinitely. Turkey/Hungary 
    obstruction (Erdogan demands Kurds extradition, Orban aligns with Putin), US Cold War logic 
    (avoiding direct NATO-Russia war), and Russian red lines (nuclear threats if Ukraine joins) 
    create Catch-22: Ukraine needs NATO to survive, but can't join during war or without occupied 
    territory resolved.
    
    Corruption legacy undermines war effort - pre-2022 oligarch capture (Ihor Kolomoisky owned 
    media/PrivatBank, Petro Poroshenko chocolate empire, Rinat Akhmetov steel/energy), state capture 
    index 0.75, judiciary independence 0.25. Zelensky's 2019 anti-corruption mandate achieved partial 
    wartime reforms: dismissed defense officials (recruitment bribery scandal), arrested SBU 
    (Security Service) collaborators, but oligarchs still control 50% economy. Transparency 
    International rank 116/180 (2023, up from 122 in 2019), EU accession requires anti-corruption 
    progress 0.60 vs current 0.50.
    
    Grain export weapon leverages Global South - Ukraine produced 30% global wheat exports pre-war 
    (81 million tonnes 2021), sunflower oil 50% global supply, corn major exporter. Russia's Black 
    Sea blockade (2022-2023) triggered food crisis (wheat prices +40%), threatened African famine, 
    until Turkey/UN brokered grain corridor (July 2022-July 2023, Russia withdrew). Alternative 
    Danube River routes and Poland/Romania transit restored 60% exports by 2024, but infrastructure 
    damaged (ports bombed, grain silos destroyed). Food security leverage creates Global South 
    support but also vulnerability to Russian targeting.
    
    Demographic collapse ensures long-term weakness - population 52M (1991 independence) → 37M 
    (2024 estimate, includes occupied territories), driven by: 8M refugees fled (4M never return 
    projected), 1M+ war deaths/injuries (soldiers 200K-500K killed estimate, civilians 50K+), 
    low birth rate 1.2 children/woman (replacement 2.1), and aging (median age 42). War accelerates 
    exodus - 80% refugees women/children (men 18-60 banned from leaving), brain drain to Poland/
    Germany, young professionals emigrating. 2050 projection: 25-30M population, median age 50+, 
    labor shortage catastrophic, pensions unsustainable. Even victory scenario faces generation lost.
    
    Power index 0.52 reflects wartime mobilization (700K active military, largest in Europe), 
    Western military equipment (NATO-standard), and strategic depth (603,628 km² territory), but 
    economic devastation (GDP $160B down from $200B pre-war), demographic collapse (15M loss), 
    and aid dependency (80% government budget from West) limit sovereignty. Victory scenarios 
    range from: frozen conflict (Korea model, 18% occupied), territorial concessions (Crimea 
    traded for NATO), to full liberation (1991 borders, unlikely). 2025 inflection point as US 
    aid uncertainty, European fatigue, and Russian attritional advantage create decision moment.
    """
    
    def __init__(self):
        super().__init__()
        self.nation_name = "ukraine"
        self.population = 37_000_000  # 37M (2024 estimate, down from 52M 1991)
        self.gdp_nominal = 160_000_000_000  # $160B (2024, down from $200B pre-war)
        self.military_spending = 40_000_000_000  # $40B+ (2024, wartime, includes Western aid)
        self.nuclear_weapons = 0  # Gave up 1,900 warheads 1994 Budapest Memorandum
        self.area_km2 = 603_628  # 603,628 km² (de jure, 18% occupied)
        self.power_index = 0.52
        
    def russia_invasion_2022(self) -> Dict:
        """
        Framework: Russia's 2022 Full-Scale Invasion and War Trajectory
        
        Context:
        Russia's February 24, 2022 full-scale invasion of Ukraine (after 2014 Crimea annexation and 
        Donbas proxy war) represents Europe's largest war since WWII - 600,000+ casualties combined 
        estimate (Ukraine 200K-500K military + 50K civilians, Russia 300K-500K), 8 million refugees 
        fled abroad, 8 million internally displaced, $1+ trillion economic damage. Putin's objectives 
        were regime change (install puppet government), "denazification" (eliminate Zelensky), NATO 
        rollback (prevent Western integration), and territorial seizure (land bridge to Crimea, entire 
        Black Sea coast potential). The invasion failed strategically - Kyiv decapitation strike 
        collapsed in 35 days, Zelensky stayed ("I need ammunition, not a ride"), NATO/EU unified with 
        $200B+ aid, Finland/Sweden joined NATO, and Ukrainian resistance exceeded all expectations.
        
        But Russia adapted to attritional warfare after initial failure. Battle of Kyiv (February 24 - 
        April 2, 2022): 40km convoy stalled, Hostomel Airport lost, urban combat grinder, Russian retreat 
        after 35 days revealed incompetence (logistics collapse, morale crisis, 15,000+ deaths). Bucha 
        massacre exposed systematic war crimes - 458 civilians executed (hands tied, shot in head), mass 
        graves, torture chambers, rape as weapon. Mariupol siege (March-May 2022) killed 25,000+ civilians, 
        Azovstal steel plant last stand, 90% city destroyed. Kharkiv offensive (September 2022) liberated 
        6,000 km², exposed Russian defensive weakness. Kherson liberation (November 2022) forced Russian 
        withdrawal west of Dnipro River.
        
        But 2023 counteroffensive failed - Ukrainian attack (June-November 2023) using Western tanks 
        (Leopard 2, Challenger, Abrams), Bradley IFVs, and NATO training advanced only 15-20km against 
        Russian defensive lines (trenches, minefields 5+ layers, artillery kill zones). Zaporizhzhia 
        offensive stalled, Bakhmut meat grinder (May 2023) cost 20,000+ Ukrainian casualties for symbolic 
        city, ammunition shortage (155mm shells 10:1 Russian advantage mid-2023) exposed Western production 
        gap. Russia fortified occupied territory: Surovikin Line (anti-tank ditches, dragon teeth, 
        minefields 300+ miles), mobilized 300,000 troops (September 2022 partial mobilization), and 
        shifted to attritional strategy exploiting 10:1 artillery advantage and 3:1 population advantage.
        
        Current stalemate (late 2024-2025): Russia controls 18% territory (110,000 km²), Ukraine 
        holds 82%, frontline barely moved in 18 months. Avdiivka fell (February 2024, Russia captured 
        after 4-month siege), Bakhmut lost (May 2023), but Ukraine holds Kherson west bank and threatens 
        Crimea with ATACMS strikes. Casualties catastrophic - Ukraine 200K-500K military deaths estimate 
        (government secrecy), Russia 300K-500K (UK MoD estimate), total 600K-1M killed/wounded both sides. 
        War crimes systematic: Bucha massacre, Mariupol siege, torture chambers in Kherson, deportation 
        400K+ Ukrainian children (ICC arrest warrant for Putin March 2023), deliberate infrastructure 
        targeting (power grid destroyed 60% winter 2022-23).
        
        Western support decisive but inconsistent - US $175B total (military $113B: HIMARS, Patriot, 
        Abrams, F-16s, artillery; economic $26B; humanitarian $36B), EU €50B, UK £12B, collectively 
        $200B+ through 2024. But 2024 Congressional deadlock delayed $61B aid package 6 months (October 
        2023 - April 2024), creating ammunition crisis Ukraine firing 2,000 shells/day vs Russia 10,000. 
        F-16s arrived summer 2024 (Netherlands/Denmark/Norway 85 pledged, 20 delivered), but pilot 
        training slow, airfield vulnerability high. Patriot batteries (8 systems) defend Kyiv but 
        insufficient for all cities. HIMARS (39 systems) enabled precision strikes but ATACMS limited 
        to 300km range (Crimea reachable but not Moscow).
        
        Strategic dynamics favor Russia in 2025 - ammunition production Russia 3M shells/year vs West 
        1.2M (ramping to 2M by 2025), mobilization potential Russia 25M military-age males vs Ukraine 
        5M, GDP $2.2T vs $160B, and international isolation less effective (China/India trade loopholes, 
        oil price cap $60/barrel ineffective). But Russia costs immense: 600K casualties, $211B military 
        spending 2024 (6% GDP), oil/gas export collapse to EU (pipeline Nord Stream sabotaged September 
        2022), brain drain 900K emigrated, and international pariah status. Ukraine advantages: Western 
        technology superiority (F-16s, HIMARS, drones), defensive terrain (Dnipro River barrier), NATO 
        intelligence/training, and national mobilization (invasion unified country 0.90 vs pre-war 0.50).
        
        War termination scenarios diverge: 1) Frozen conflict (Korea model): 18% territory Russia 
        occupies becomes de facto border, Ukraine joins NATO/EU for remaining 82%, Crimea/Donbas status 
        unresolved for decades (probability 40%); 2) Negotiated settlement: Ukraine cedes Crimea + parts 
        of Donbas for NATO membership guarantee, Russia lifts blockade/pays reparations (probability 30%); 
        3) Ukrainian victory: Liberates all 1991 borders including Crimea, Russia regime change, 
        reparations $300B+ frozen assets (probability 15%); 4) Russian escalation: Tactical nuclear weapon 
        use if losing conventionally, NATO Article 5 near-trigger, WWIII risk (probability 10%); 5) 
        Stalemate continuation: Attritional war lasts 5-10 years, 2M+ total casualties, Ukraine/Russia 
        both demographically/economically devastated (probability 5%).
        
        Trump presidency 2025 creates existential uncertainty - campaign promises "end war in 24 hours" 
        by pressuring Zelensky to cede territory, skepticism toward NATO ("won't defend deadbeats"), 
        and personal rapport with Putin threaten aid cutoff. If US withdraws $175B support (80% of total 
        military aid), Ukraine cannot sustain war effort beyond 3-6 months. European aid €50B insufficient 
        to compensate (ammunition production 30% of US, air defense systems limited). Zelensky "Victory 
        Plan" (October 2024) requests: 1) NATO membership invitation now, 2) Long-range strike approval 
        (ATACMS 300km+ into Russia), 3) Advanced air defense (THAAD, more Patriot), 4) $300B frozen 
        Russian assets transferred, 5) 10,000 Western troops in Ukraine (training/logistics). Probability 
        of approval under Trump: 0.20 (20% chance).
        
        Strategic Calculations:
        - Invasion start: February 24, 2022 (3:00 AM local time)
        - Battle of Kyiv duration: 35 days (February 24 - April 2, 2022)
        - Total casualties estimate: 600,000-1,000,000 killed/wounded combined
        - Ukrainian military deaths: 200,000-500,000 (wide range, government secrecy)
        - Russian military deaths: 300,000-500,000 (UK MoD estimate)
        - Civilian deaths Ukraine: 50,000+ (UN confirmed 30K, actual higher)
        - Refugees fled: 8,000,000 (Poland 1.5M, Germany 1.2M, Czech 500K)
        - Internally displaced: 8,000,000
        - Territory occupied: 110,000 km² (18% of 603,628 km²)
        - Western aid total: $200,000,000,000+ (US $175B, EU €50B, UK £12B)
        - Economic damage: $1,000,000,000,000+ (infrastructure, GDP loss)
        - Reconstruction cost estimate: $750,000,000,000 (World Bank)
        
        Returns:
            Dictionary containing:
            - invasion_date: "2022-02-24"
            - total_casualties_estimate: 800,000 (mid-range)
            - ukrainian_military_deaths: 350,000 (mid-estimate)
            - russian_military_deaths: 400,000 (mid-estimate)
            - civilian_deaths: 50,000+
            - refugees_fled: 8,000,000
            - territory_occupied_percent: 0.18
            - western_aid_total: $200,000,000,000+
            - war_crimes_systematic: 0.95
            - frozen_conflict_probability: 0.40
            - trump_aid_cutoff_risk: 0.60
        """
        return {
            "framework": "russia_invasion_2022",
            "timestamp": datetime.now().isoformat(),
            
            # Invasion timeline
            "invasion_date": "2022-02-24",
            "invasion_time": "03:00_local",
            "putin_objectives": ["regime_change", "denazification", "nato_rollback", "territorial_seizure"],
            "strategic_failure": 0.85,  # Failed most objectives
            
            # Battle of Kyiv
            "kyiv_battle_start": "2022-02-24",
            "kyiv_battle_end": "2022-04-02",
            "kyiv_battle_duration_days": 35,
            "40km_convoy_stalled": True,
            "hostomel_airport_lost": True,
            "russian_retreat_date": "2022-04-02",
            "kyiv_russian_deaths": 15_000,  # Estimate
            "decapitation_failure": 0.95,  # Complete failure
            
            # Bucha massacre
            "bucha_liberation": "2022-04-01",
            "bucha_civilians_executed": 458,
            "bucha_mass_graves": True,
            "bucha_torture_chambers": 12,  # Documented
            "bucha_rape_systematic": 0.80,
            "bucha_war_crime_evidence": 0.95,
            
            # Mariupol siege
            "mariupol_siege_start": "2022-03-01",
            "mariupol_siege_end": "2022-05-20",
            "mariupol_duration_days": 80,
            "mariupol_civilians_killed": 25_000,  # Estimate
            "mariupol_city_destruction": 0.90,  # 90% destroyed
            "azovstal_last_stand": True,
            "azovstal_defenders_captured": 2_400,
            
            # 2022 Ukrainian offensives
            "kharkiv_offensive": "2022-09",
            "kharkiv_liberated_km2": 6_000,
            "kherson_liberation": "2022-11-11",
            "russian_retreat_west_dnipro": True,
            "ukrainian_offensive_success_2022": 0.75,
            
            # 2023 counteroffensive failure
            "counteroffensive_start": "2023-06",
            "counteroffensive_end": "2023-11",
            "counteroffensive_duration_months": 5,
            "territory_gained_km2": 500,  # Minimal gains 15-20km advance
            "western_tanks_deployed": ["leopard_2", "challenger", "abrams"],
            "bradley_ifvs": 300,  # Provided
            "minefield_layers": 5,  # Russian defenses
            "counteroffensive_success": 0.20,  # Largely failed
            
            # Bakhmut meat grinder
            "bakhmut_battle_start": "2022-08",
            "bakhmut_battle_end": "2023-05-20",
            "bakhmut_duration_months": 9,
            "bakhmut_ukrainian_casualties": 20_000,  # Estimate
            "bakhmut_russian_casualties": 30_000,  # Wagner losses heavy
            "bakhmut_strategic_value": 0.15,  # Symbolic mostly
            "wagner_role": "prigozhin_mercenaries",
            
            # Avdiivka fall
            "avdiivka_fall": "2024-02",
            "avdiivka_siege_months": 4,
            "avdiivka_ammunition_shortage": 0.80,
            
            # Casualties (wide uncertainty)
            "total_casualties_low": 600_000,
            "total_casualties_high": 1_000_000,
            "total_casualties_midpoint": 800_000,
            "ukrainian_military_deaths_low": 200_000,
            "ukrainian_military_deaths_high": 500_000,
            "ukrainian_military_deaths_midpoint": 350_000,
            "ukrainian_wounded": 500_000,  # Estimate 2:1 wounded:killed
            "russian_military_deaths_low": 300_000,
            "russian_military_deaths_high": 500_000,
            "russian_military_deaths_midpoint": 400_000,
            "russian_wounded": 600_000,  # Estimate
            "civilian_deaths_confirmed": 30_000,  # UN confirmed
            "civilian_deaths_actual_estimate": 50_000,  # Likely higher
            "casualty_uncertainty": 0.40,  # 40% uncertainty fog of war
            
            # Displacement crisis
            "refugees_fled_total": 8_000_000,
            "refugees_poland": 1_500_000,
            "refugees_germany": 1_200_000,
            "refugees_czech": 500_000,
            "refugees_other_eu": 4_800_000,
            "internally_displaced": 8_000_000,
            "total_displaced": 16_000_000,
            "displacement_rate": 0.43,  # 43% of 37M population
            
            # Territory occupied
            "territory_occupied_km2": 110_000,
            "total_territory_km2": 603_628,
            "territory_occupied_percent": 0.18,
            "crimea_km2": 27_000,
            "donetsk_luhansk_km2": 53_000,
            "zaporizhzhia_kherson_km2": 30_000,
            
            # War crimes systematic
            "bucha_type_massacres": 20,  # Documented mass killings
            "torture_chambers_found": 100,  # Post-liberation discoveries
            "children_deported": 400_000,  # ICC estimate
            "icc_arrest_warrant_putin": "2023-03-17",
            "rape_as_weapon": 0.85,  # Systematic
            "civilian_infrastructure_targeting": 0.90,  # Deliberate
            "power_grid_destroyed": 0.60,  # Winter 2022-23
            "war_crimes_systematic": 0.95,
            
            # Western support
            "us_aid_total": 175_000_000_000,  # $175B
            "us_military_aid": 113_000_000_000,  # $113B
            "us_economic_aid": 26_000_000_000,  # $26B
            "us_humanitarian_aid": 36_000_000_000,  # $36B
            "eu_aid_total": 50_000_000_000,  # €50B
            "uk_aid_total": 12_000_000_000,  # £12B
            "western_aid_combined": 200_000_000_000,  # $200B+
            
            # Critical systems provided
            "himars_systems": 39,
            "himars_range_km": 80,  # Standard GMLRS
            "atacms_range_km": 300,  # Long-range variant
            "patriot_batteries": 8,
            "f16_pledged": 85,  # Netherlands/Denmark/Norway
            "f16_delivered_2024": 20,
            "abrams_tanks": 31,
            "leopard_2_tanks": 100,  # Germany/Poland/others
            "challenger_tanks": 14,  # UK
            "bradley_ifvs": 300,  # US
            
            # Ammunition crisis
            "shells_ukraine_per_day": 2_000,  # 2024
            "shells_russia_per_day": 10_000,  # 2024
            "shell_disadvantage": 5.0,  # 5:1 Russian advantage
            "russian_production_per_year": 3_000_000,  # 3M shells
            "western_production_2023": 1_200_000,  # 1.2M shells
            "western_production_2025_target": 2_000_000,  # 2M shells
            "ammunition_critical": 0.90,
            
            # 2024 Congressional deadlock
            "aid_package_delayed": "2023-10_to_2024-04",
            "delay_months": 6,
            "aid_package_amount": 61_000_000_000,  # $61B
            "ammunition_crisis_result": 0.85,
            
            # Russian mobilization
            "partial_mobilization_date": "2022-09-21",
            "mobilized_troops": 300_000,
            "mobilization_chaos": 0.70,  # Poorly executed
            "emigration_avoiding_draft": 900_000,  # Brain drain
            
            # Russian defensive lines
            "surovikin_line": True,  # Multi-layer defenses
            "surovikin_line_length_miles": 300,
            "minefield_depth_km": 10,  # 5+ layers
            "dragon_teeth_barriers": "extensive",
            "anti_tank_ditches_km": 500,
            
            # Economic damage
            "gdp_collapse_2022": 0.30,  # -30%
            "infrastructure_damage": 1_000_000_000_000,  # $1T+
            "reconstruction_cost_estimate": 750_000_000_000,  # $750B World Bank
            "frozen_russian_assets": 300_000_000_000,  # $300B (legal issues)
            
            # Nord Stream sabotage
            "nord_stream_sabotage": "2022-09-26",
            "culprit": "disputed",  # Ukraine/US/Russia theories
            "german_gas_crisis": 0.80,
            
            # Russian costs
            "russian_military_spending_2024": 211_000_000_000,  # $211B
            "russian_gdp_percent": 0.06,  # 6% GDP
            "oil_gas_export_loss_eu": 0.70,  # 70% decline
            "international_pariah": 0.85,
            "icc_warrant_putin": True,
            "sanctions_effectiveness": 0.50,  # Partial
            
            # Ukrainian advantages
            "western_technology_superiority": 0.75,
            "nato_intelligence": 0.90,  # Critical
            "defensive_terrain_dnipro": 0.70,
            "national_mobilization_unity": 0.90,  # Invasion unified
            
            # Russian advantages
            "population_advantage": 3.0,  # 140M vs 37M
            "gdp_advantage": 13.75,  # $2.2T vs $160B
            "ammunition_production": 2.5,  # 2.5X Western
            "mobilization_potential": 5.0,  # 25M vs 5M males
            "attritional_strategy": 0.80,  # Favors Russia
            
            # War termination scenarios
            "frozen_conflict_probability": 0.40,  # 40% Korea model
            "negotiated_settlement_probability": 0.30,  # 30% territorial concession
            "ukrainian_victory_probability": 0.15,  # 15% 1991 borders
            "russian_escalation_probability": 0.10,  # 10% tactical nuke
            "stalemate_continuation_probability": 0.05,  # 5% decades war
            
            # Trump presidency risk
            "trump_election_2024": True,
            "trump_24_hour_promise": True,  # "End war in 24 hours"
            "trump_pressure_zelensky": 0.70,  # Likely cede territory
            "trump_nato_skepticism": 0.80,
            "trump_putin_rapport": 0.60,
            "us_aid_cutoff_risk": 0.60,  # 60% probability
            "ukraine_survival_without_us": "3_6_months",
            
            # Zelensky Victory Plan October 2024
            "victory_plan_nato_invitation": "immediate",
            "victory_plan_long_range_strikes": "300km_plus",
            "victory_plan_air_defense": "thaad_more_patriot",
            "victory_plan_frozen_assets": 300_000_000_000,  # $300B transfer
            "victory_plan_western_troops": 10_000,  # Training/logistics
            "victory_plan_approval_probability_trump": 0.20,  # 20% chance
            
            # Current stalemate 2025
            "frontline_movement_2023_24": 0.05,  # Barely moved
            "ukraine_controls_percent": 0.82,
            "russia_controls_percent": 0.18,
            "attritional_grind": 0.90,
            "breakthrough_prospects": 0.25,  # Low
            
            # Strategic assessment
            "putin_objectives_achieved": 0.20,  # Failed most
            "ukraine_survival": 0.85,  # Survived regime change
            "nato_strengthening": 0.90,  # Finland/Sweden joined
            "western_unity": 0.70,  # High but fraying
            "russian_adaptation": 0.75,  # Shifted to attrition
            "war_duration_projection": "2_5_years",  # 2025-2027 critical
            
            "assessment": "Russia's February 24, 2022 invasion failed strategically (regime change 0.95 failure, "
                         "Kyiv decapitation 35-day collapse, NATO expansion Finland/Sweden) but adapted to attrition. "
                         "Casualties 600K-1M combined (Ukraine 200K-500K military, Russia 300K-500K, civilians 50K+). "
                         "War crimes systematic 0.95 (Bucha 458 executed, Mariupol 25K killed, 400K children deported, "
                         "ICC warrant Putin March 2023). Territory: Russia occupies 18% (110,000 km²), Ukraine holds "
                         "82%. Western aid $200B+ (US $175B: HIMARS 39, Patriot 8, F-16s 20 delivered, Abrams/Leopard "
                         "tanks) decisive but 2024 Congressional delay 6 months created ammunition crisis (Ukraine 2K "
                         "shells/day vs Russia 10K). 2023 counteroffensive failed (500 km² gain vs Surovikin Line). "
                         "Refugees 8M fled, 8M internally displaced. Trump 2025 presidency creates aid cutoff risk 0.60, "
                         "Ukraine survival without US 3-6 months. War termination: frozen conflict 40%, negotiated "
                         "settlement 30%, Ukrainian victory 15%, Russian escalation 10%. Attritional dynamics favor "
                         "Russia (3X population, 2.5X ammunition production, mobilization 25M potential) but Western "
                         "technology (F-16s, HIMARS, NATO intelligence 0.90) and Ukrainian unity 0.90 enable resistance. "
                         "Reconstruction $750B, frozen Russian assets $300B. 2025-2027 critical period."
        }
    
    def zelensky_wartime_leadership(self) -> Dict:
        """
        Framework: Zelensky's Transformation from Comedian to Wartime President
        
        Context:
        Volodymyr Zelensky's trajectory from comedian/TV actor (Servant of the People satirical show 
        2015-2019 playing accidental president) to actual president (2019 election 73% landslide on 
        anti-corruption platform) to wartime icon (February 24, 2022 "I need ammunition, not a ride" 
        refusing US evacuation offer) represents modern leadership archetype. Pre-invasion skepticism 
        about entertainer president transformed overnight - staying in Kyiv during Russian assault, 
        daily video addresses (olive green military shirt signature), international appeals ($200B aid 
        mobilized), and corruption crackdown (dismissed defense officials, SBU purges) galvanized 
        Ukrainian resistance and Western support.
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "zelensky_wartime_leadership",
            "timestamp": datetime.now().isoformat(),
            "pre_war_occupation": "comedian_actor",
            "servant_of_people_show": "2015-2019",
            "election_victory": 0.73,  # 73% landslide 2019
            "anti_corruption_platform": True,
            "invasion_response": "i_need_ammunition_not_a_ride",
            "stayed_in_kyiv": True,
            "daily_video_addresses": 900,  # Estimate through 2024
            "olive_green_shirt_signature": True,
            "international_appeals": 0.95,  # Effective
            "western_aid_mobilized": 200_000_000_000,
            "corruption_crackdown": 0.50,  # Partial progress
            "approval_rating_wartime": 0.85,  # 85% peak
            "assessment": "Zelensky comedian→president (2019, 73% election) →wartime icon. Stayed Kyiv "
                         "during invasion ('I need ammunition not a ride'), daily videos (900+, olive "
                         "green shirt), international appeals mobilized $200B aid. Corruption crackdown "
                         "0.50 partial, approval 85%. Transformed from skepticism to leadership archetype."
        }
    
    def western_military_dependence(self) -> Dict:
        """
        Framework: Total Western Military Dependence and Aid Uncertainty
        
        Context:
        Ukraine's survival depends entirely on Western military aid - $175B US (HIMARS, Patriot, F-16s, 
        artillery shells), €50B EU, £12B UK totaling $200B+ through 2024. But aid flow inconsistent: 
        2024 Congressional deadlock delayed $61B package 6 months creating ammunition crisis (Ukraine 
        reduced to 2,000 shells/day vs Russia's 10,000). F-16s arrived late (summer 2024, only 20 of 
        85 pledged), pilot training slow (18 months vs 6 months needed). 2025 Trump presidency threatens 
        cutoff - "end war in 24 hours" by pressuring territorial concessions, NATO skepticism, Putin 
        rapport. If US withdraws support (80% of total military aid), Ukraine cannot sustain war beyond 
        3-6 months given ammunition consumption, air defense needs, and GDP collapse 30%.
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "western_military_dependence",
            "timestamp": datetime.now().isoformat(),
            "us_aid_total": 175_000_000_000,
            "eu_aid_total": 50_000_000_000,
            "uk_aid_total": 12_000_000_000,
            "western_aid_combined": 200_000_000_000,
            "us_share_percent": 0.80,  # 80% of total
            "congressional_deadlock_2024": True,
            "delay_months": 6,
            "ammunition_crisis": 0.85,
            "f16_arrival": "2024-summer",
            "f16_delivered": 20,
            "f16_pledged": 85,
            "trump_cutoff_risk": 0.60,
            "survival_without_us_months": 4.5,  # 3-6 months
            "dependency_vulnerability": 0.90,
            "assessment": "Ukraine survival dependent on $200B+ Western aid (US $175B 80% share, EU €50B, "
                         "UK £12B). 2024 Congressional deadlock delayed $61B 6 months, ammunition crisis "
                         "0.85. F-16s arrived late (20 of 85 pledged). Trump 2025 presidency creates aid "
                         "cutoff risk 0.60, Ukraine survival without US 3-6 months. Dependency vulnerability 0.90."
        }
    
    def territorial_loss_crimea_donbas(self) -> Dict:
        """
        Framework: Territorial Losses - Crimea 2014 and Donbas Occupation
        
        Context:
        Ukraine lost 18% territory (110,000 km² of 603,628 km²) in two phases: 2014 Crimea annexation 
        (27,000 km², sham referendum 97% join Russia with armed troops present, international rejection, 
        "little green men" special forces) and Donbas frozen conflict 2014-2022 (Donetsk/Luhansk "People's 
        Republics" 53,000 km², 14,000 deaths pre-2022, Minsk Agreements failed). February 2022 invasion 
        expanded occupation to Zaporizhzhia/Kherson (30,000 km² southern land bridge to Crimea). Total 
        8M internally displaced, 8M refugees fled. Reconstruction cost $750B (World Bank estimate), but 
        frozen Russian assets only $300B with legal obstacles to seizure. Territorial recovery prospects: 
        Crimea 0.15 very low (Russia fortified, 1.5M population loyalist), Donbas 0.40 possible if Western 
        support continues, Zaporizhzhia/Kherson 0.50 but stalemate likely.
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "territorial_loss_crimea_donbas",
            "timestamp": datetime.now().isoformat(),
            "crimea_annexation": "2014-03",
            "crimea_km2": 27_000,
            "crimea_referendum": 0.97,  # Sham 97% vote
            "little_green_men": True,  # Russian special forces
            "international_rejection": 0.95,
            "donbas_conflict_start": "2014-04",
            "donetsk_luhansk_km2": 53_000,
            "donbas_deaths_2014_2022": 14_000,
            "minsk_agreements_failed": True,
            "feb_2022_expansion_km2": 30_000,
            "total_occupied_km2": 110_000,
            "total_occupied_percent": 0.18,
            "displacement_total": 16_000_000,
            "reconstruction_cost": 750_000_000_000,
            "frozen_assets": 300_000_000_000,
            "crimea_recovery_probability": 0.15,
            "donbas_recovery_probability": 0.40,
            "assessment": "Ukraine lost 18% territory (110,000 km²): Crimea 2014 (27,000 km², sham referendum "
                         "97%, 'little green men'), Donbas 2014-2022 (53,000 km², 14K deaths, Minsk failed), "
                         "Feb 2022 expansion (30,000 km² Zaporizhzhia/Kherson). Displacement 16M (8M fled, 8M "
                         "internal). Reconstruction $750B, frozen assets $300B. Recovery: Crimea 0.15, Donbas 0.40."
        }
    
    def nato_membership_pathway(self) -> Dict:
        """
        Framework: NATO Membership Pathway Blocked Despite 2008 Promise
        
        Context:
        Ukraine's NATO membership remains blocked despite 2008 Bucharest Summit promise ("Ukraine and 
        Georgia will become members") due to: Germany/France opposition (feared provoking Russia), 2023 
        Vilnius Summit offering only "invitation when conditions met" (no timeline), Turkey/Hungary 
        obstruction (Erdogan demands Kurdish extradition, Orban aligns with Putin), US Cold War logic 
        (avoiding direct NATO-Russia war), and Russian red lines (Putin threatens nuclear response if 
        Ukraine joins). Article 5 collective defense guarantee delayed indefinitely creates Catch-22: 
        Ukraine needs NATO to survive Russian invasion, but can't join during active conflict or without 
        resolving occupied territory. Zelensky's "Victory Plan" October 2024 requests immediate invitation 
        but probability under Trump administration only 0.20 (20%).
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "nato_membership_pathway",
            "timestamp": datetime.now().isoformat(),
            "bucharest_summit_promise": "2008",
            "promise_text": "will_become_members",
            "germany_france_opposition": 0.80,
            "vilnius_summit": "2023",
            "vilnius_offer": "invitation_when_conditions_met",
            "timeline_provided": False,
            "turkey_obstruction": 0.70,  # Erdogan demands
            "hungary_obstruction": 0.85,  # Orban pro-Putin
            "us_cold_war_logic": "avoid_nato_russia_war",
            "putin_nuclear_threat": True,
            "article_5_delayed": "indefinitely",
            "catch_22": True,  # Can't join during war
            "zelensky_victory_plan_invitation": "immediate",
            "trump_approval_probability": 0.20,
            "assessment": "NATO membership blocked despite 2008 Bucharest promise ('will become members'). "
                         "2023 Vilnius offered 'invitation when conditions met' (no timeline). Obstacles: "
                         "Germany/France opposition 0.80, Turkey 0.70, Hungary 0.85, US avoid NATO-Russia "
                         "war, Putin nuclear threat. Article 5 delayed indefinitely. Catch-22: need NATO "
                         "to survive but can't join during war. Zelensky requests immediate invitation, "
                         "Trump approval probability 0.20."
        }
    
    def oligarch_corruption_legacy(self) -> Dict:
        """
        Framework: Oligarch Corruption Legacy and Wartime Reforms
        
        Context:
        Pre-2022 Ukraine suffered oligarch state capture - Ihor Kolomoisky (media empire/PrivatBank 
        nationalization scandal), Petro Poroshenko (chocolate billionaire/president 2014-2019 conflict 
        of interest), Rinat Akhmetov (steel/energy magnate), controlling 50% economy. State capture 
        index 0.75, judiciary independence 0.25, Transparency International rank 122/180 (2019). 
        Zelensky's 2019 anti-corruption mandate achieved partial wartime progress: dismissed defense 
        procurement officials (recruitment bribery scandal), arrested SBU Security Service collaborators 
        (Russian agents), but oligarchs still control 50% economy. TI rank improved to 116/180 (2023), 
        but EU accession requires 0.60 anti-corruption progress vs current 0.50. Wartime opacity (martial 
        law, military secrecy) enables continued graft despite international scrutiny.
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "oligarch_corruption_legacy",
            "timestamp": datetime.now().isoformat(),
            "state_capture_index": 0.75,
            "oligarch_control_economy": 0.50,
            "kolomoisky": "media_privatbank",
            "poroshenko": "chocolate_president_2014_2019",
            "akhmetov": "steel_energy",
            "judiciary_independence": 0.25,
            "transparency_2019_rank": 122,  # Out of 180
            "transparency_2023_rank": 116,  # Improved
            "zelensky_reforms": 0.50,  # Partial
            "defense_dismissals": True,  # Bribery scandal
            "sbu_arrests": True,  # Russian collaborators
            "eu_accession_requirement": 0.60,
            "current_progress": 0.50,
            "wartime_opacity": 0.70,
            "assessment": "Pre-2022 oligarch capture 0.75 (Kolomoisky media/PrivatBank, Poroshenko chocolate "
                         "president, Akhmetov steel/energy control 50% economy). Judiciary independence 0.25, "
                         "TI rank 122/180 (2019). Zelensky wartime reforms 0.50 partial (defense dismissals, "
                         "SBU arrests) improved to 116/180 (2023) but EU requires 0.60 vs current 0.50. "
                         "Wartime opacity 0.70 enables continued graft."
        }
    
    def grain_export_weapon(self) -> Dict:
        """
        Framework: Grain Exports as Geopolitical Weapon
        
        Context:
        Ukraine produced 30% global wheat exports pre-war (81 million tonnes 2021), sunflower oil 50% 
        global supply, corn major exporter, making it "breadbasket of Europe" and critical to Global 
        South food security (Africa 40% wheat from Ukraine/Russia). Russia's Black Sea blockade (2022-2023) 
        triggered food crisis: wheat prices +40%, threatened African famine (Egypt 80% wheat import from 
        Ukraine/Russia, Lebanon 50%). Turkey/UN brokered grain corridor (July 2022-July 2023, Russia 
        withdrew citing security concerns). Alternative routes via Danube River (Romania/Bulgaria ports) 
        and Poland/Baltic transit restored 60% exports by 2024, but infrastructure damaged (Odessa ports 
        bombed, grain silos destroyed). Food security leverage creates Global South support (UN votes) 
        but also vulnerability to Russian targeting (agriculture 35% GDP, export earnings critical).
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "grain_export_weapon",
            "timestamp": datetime.now().isoformat(),
            "pre_war_wheat_exports": 81_000_000,  # 81M tonnes 2021
            "global_wheat_share": 0.30,  # 30%
            "sunflower_oil_share": 0.50,  # 50% global
            "breadbasket_europe": True,
            "africa_dependence": 0.40,  # 40% wheat from Ukraine/Russia
            "egypt_dependence": 0.80,  # 80% imports
            "blockade_wheat_price_increase": 0.40,  # +40%
            "grain_corridor_start": "2022-07",
            "grain_corridor_end": "2023-07",
            "russia_withdrawal_reason": "security_concerns",
            "danube_alternative": True,
            "export_restoration": 0.60,  # 60% by 2024
            "infrastructure_damage": 0.50,  # Ports/silos bombed
            "global_south_support": 0.60,  # UN votes
            "vulnerability_targeting": 0.70,
            "assessment": "Ukraine 'breadbasket' produced 30% global wheat (81M tonnes 2021), sunflower oil "
                         "50%. Russia blockade 2022-2023 triggered food crisis (wheat +40%, Africa threatened "
                         "40% dependence, Egypt 80%). Turkey/UN grain corridor July 2022-July 2023 (Russia "
                         "withdrew). Danube alternative restored 60% exports by 2024, infrastructure damaged "
                         "0.50. Global South support 0.60 but vulnerability 0.70."
        }
    
    def demographic_collapse(self) -> Dict:
        """
        Framework: Demographic Collapse and Long-Term Weakness
        
        Context:
        Ukraine's population collapsed from 52 million (1991 independence) to 37 million (2024 estimate, 
        including occupied territories) through: 8M refugees fled (Poland 1.5M, Germany 1.2M, Czech 500K, 
        4M never return projected), 1M+ war deaths/injuries (military 200K-500K killed, civilians 50K+, 
        wounded 500K+), low birth rate 1.2 children/woman (replacement 2.1), and aging (median age 42). 
        War accelerated exodus - 80% refugees women/children (men 18-60 banned from leaving), brain drain 
        to Poland/Germany (IT professionals, doctors, engineers), young professionals emigrating. 2050 
        projection: 25-30M population, median age 50+, labor shortage catastrophic (working-age 15-64 
        collapse), pensions unsustainable (dependency ratio 1:1 workers:retirees). Even victory scenario 
        faces generation lost - 4M refugees never return, 500K dead, 1M disabled, birth deficit 2M+ 
        (2022-2025 war births collapsed). Demographic death spiral ensures long-term weakness regardless 
        of territorial outcome.
        
        [Full framework to be implemented...]
        """
        return {
            "framework": "demographic_collapse",
            "timestamp": datetime.now().isoformat(),
            "population_1991": 52_000_000,
            "population_2024": 37_000_000,
            "population_loss": 15_000_000,
            "refugees_fled": 8_000_000,
            "refugees_never_return": 4_000_000,  # Projected
            "war_deaths_military": 350_000,  # Mid-estimate
            "war_deaths_civilian": 50_000,
            "war_wounded": 500_000,
            "birth_rate": 1.2,  # Children per woman
            "replacement_rate": 2.1,
            "median_age": 42,
            "brain_drain_professionals": 500_000,  # IT, doctors, engineers
            "men_18_60_banned": True,
            "women_children_refugees": 0.80,  # 80%
            "population_2050_projection": 27_500_000,  # 25-30M
            "median_age_2050": 50,
            "working_age_collapse": 0.60,
            "dependency_ratio_2050": 1.0,  # 1:1 workers:retirees
            "birth_deficit_2022_2025": 2_000_000,
            "demographic_death_spiral": 0.85,
            "assessment": "Demographic collapse: 52M (1991) → 37M (2024) → 25-30M (2050 projection). Loss "
                         "driven by 8M refugees (4M never return), 1M+ deaths (350K military, 50K civilian), "
                         "birth rate 1.2 vs 2.1 replacement, aging median 42→50. War accelerated: 80% refugees "
                         "women/children (men 18-60 banned), brain drain 500K professionals, birth deficit 2M+ "
                         "2022-2025. Even victory faces generation lost: labor shortage, pensions unsustainable "
                         "(dependency 1:1 by 2050), death spiral 0.85."
        }
