"""
Iraq Geopolitical Analysis Module

Strategic Context:
Iraq represents the catastrophic failure of Western regime change intervention, with the 2003 
US invasion—justified by fabricated WMD claims—unleashing sectarian civil war, ISIS occupation, 
and Iranian dominance that killed 600,000+ Iraqis and cost $3 trillion. Saddam Hussein's 
Baathist dictatorship (1979-2003) collapsed within weeks, but the Bush administration's 
"Mission Accomplished" delusion ignored warnings of insurgency, de-Baathification purged 
government institutions, and disbanding the 400,000-strong army created a pool of embittered 
Sunni fighters who formed Al-Qaeda in Iraq (AQI), which evolved into ISIS.

Sectarian civil war (2006-2008) killed 100,000+ as Sunni-Shia violence exploded, Baghdad 
ethnically cleansed into segregated enclaves, and US "surge" (2007-2008) temporarily suppressed 
violence but failed to resolve underlying tensions. ISIS exploited grievances, seized 40% of 
Iraq (2014-2017) including Mosul (second-largest city), declared caliphate, committed genocide 
against Yazidis (5,000+ killed, 7,000 enslaved), before US-backed Iraqi/Kurdish forces defeated 
them at immense cost—Mosul battle alone killed 40,000 civilians. Iran emerged as the true victor, 
with Popular Mobilization Forces (PMF) Shia militias (150,000 fighters) loyal to Tehran, not 
Baghdad, effectively controlling Iraq's security apparatus.

Post-2003 Iraqi democracy remains fragile facade—corruption endemic (179th of 180 Transparency 
International), electricity/water infrastructure collapsed despite oil wealth ($115 billion 
annual revenue), youth unemployment 36%, October 2019 protests (600+ killed) demanded services/
jobs, Iranian consulate torched by angry mobs. Muqtada al-Sadr's populist movement oscillates 
between reformist promises and armed militia threats, while pro-Iran parties maintain power 
through patronage networks. Kurdistan Regional Government (KRG) semi-autonomous enclave (5 million 
population) controls oil fields, Peshmerga forces defeated ISIS, but disputes with Baghdad over 
revenue sharing and borders persist.

Iran's influence permeates Iraq through Shia militias (PMF integrated into official forces), 
political parties (Fatah Alliance), religious networks (Najaf/Karbala pilgrimage cities), and 
economic ties ($12 billion trade annually). US maintains 2,500 troops ostensibly advising Iraqi 
forces, but increasingly targets Iranian proxy militias launching rockets at American bases—
January 2020 Soleimani assassination in Baghdad nearly sparked US-Iran war. Iraq caught between 
US-Iran rivalry, unable to assert sovereignty, perpetually unstable despite 20+ years post-Saddam.

Key Frameworks:
1. us_invasion_2003 - WMD lies, regime collapse, de-Baathification disaster, insurgency
2. sectarian_civil_war - Sunni-Shia violence, 100K deaths, ethnic cleansing, surge failure
3. isis_occupation - 40% territory seized, Mosul battle, Yazidi genocide, caliphate defeat
4. iranian_dominance - PMF militias, political control, Shia networks, proxy influence
5. fragile_democracy - Corruption, protests, Sadr populism, sectarian quotas
6. kurdish_autonomy - KRG semi-independence, Peshmerga, oil disputes, Baghdad tensions
7. infrastructure_collapse - Electricity failures, water crisis, oil wealth mismanagement
8. us_iran_rivalry_battlefield - American troops, Iranian militias, sovereignty erosion

Module: 128 | Nation: 51 | Region: Middle East | Risk Level: CRITICAL
"""

from typing import Dict, Any, List
from datetime import datetime


class IraqGeopoliticalSystem:
    """
    Iraq geopolitical analysis system.
    
    Covers 2003 US invasion and occupation, sectarian civil war dynamics, ISIS rise
    and defeat, Iranian dominance through militias, fragile democratic institutions,
    Kurdish autonomy struggles, infrastructure collapse, and US-Iran proxy battlefield.
    """
    
    def __init__(self):
        """Initialize Iraq geopolitical analysis system."""
        self.nation_name = "Iraq"
        self.official_name = "Republic of Iraq"
        self.population = 45_504_560  # 2024 estimate
        self.gdp_nominal_usd = 250_000_000_000  # $250 billion (2023)
        self.oil_revenue_usd = 115_000_000_000  # $115 billion annually
        self.military_spending_usd = 7_600_000_000  # $7.6 billion (2023)
        self.power_index = 0.8593  # Global Firepower 2024 (weakened by conflicts)
        self.area_km2 = 438_317
        
        # US invasion and occupation
        self.invasion_date = "2003-03-20"
        self.saddam_capture = "2003-12-13"
        self.total_us_deaths = 4500
        self.iraqi_deaths_total = 600_000  # Conservative estimate, some claim 1M+
        self.us_spending_total_usd = 3_000_000_000_000  # $3 trillion
        
        # Sectarian civil war
        self.civil_war_period = "2006-2008"
        self.civil_war_deaths = 100_000
        self.us_surge_troops = 30_000
        
        # ISIS occupation
        self.isis_peak_territory_pct = 40
        self.mosul_occupation = "2014-2017"
        self.mosul_battle_deaths = 40_000  # Civilians
        self.yazidi_genocide_deaths = 5000
        self.yazidi_enslaved = 7000
        
        # Iranian influence
        self.pmf_fighters = 150_000  # Popular Mobilization Forces
        self.iran_iraq_trade_usd = 12_000_000_000  # $12 billion annually
        
        # US presence
        self.us_troops_current = 2500
        self.soleimani_assassination = "2020-01-03"
        
        # Corruption and infrastructure
        self.corruption_rank = 179  # Out of 180, Transparency International
        self.youth_unemployment_pct = 36
        self.electricity_hours_daily = 12  # Average availability
        
        # Kurdistan
        self.krg_population = 5_000_000
        self.peshmerga_fighters = 200_000
        
    def us_invasion_2003(self) -> Dict[str, Any]:
        """
        COMPREHENSIVE FRAMEWORK: 2003 US invasion of Iraq and occupation disaster analysis.
        
        Traces Bush administration's fabricated WMD justifications, March 2003 invasion,
        rapid regime collapse, catastrophic de-Baathification and army disbanding errors,
        Sunni insurgency emergence, 600,000+ Iraqi deaths, 4,500 US deaths, $3 trillion
        cost, and ultimate failure to establish stable democracy despite 8-year occupation.
        
        Critical dynamics:
        - WMD fabrication: Bush/Cheney/Rumsfeld claimed Saddam Hussein possessed weapons of
          mass destruction (nuclear/chemical/biological), presented "evidence" at UN (Colin
          Powell's Feb 2003 speech with vials, satellite photos), alleged Al-Qaeda links
          (false), "mushroom cloud" fearmongering, post-invasion found ZERO WMDs—entire
          justification exposed as lies/cherry-picked intelligence
        - Invasion March 20 2003: "Shock and Awe" bombing campaign, 150,000 US troops plus
          45,000 UK coalition, rapid advance to Baghdad within 3 weeks, Saddam's army
          collapsed (many deserted), April 9 Saddam statue toppled iconic image, May 1
          Bush "Mission Accomplished" banner on aircraft carrier (premature victory claim)
        - Saddam capture: December 13 2003 found hiding in "spider hole" near Tikrit,
          tried by Iraqi court, executed December 30 2006 by hanging, but insurgency
          intensified after his removal rather than subsiding
        - De-Baathification disaster: Paul Bremer's Coalition Provisional Authority (CPA)
          Order No. 1 (May 2003) banned Baath Party members from government/military,
          purged 85,000 officials/teachers/doctors, dismantled institutional knowledge,
          created unemployed educated Sunni elite with grievances fueling insurgency
        - Army disbanding: CPA Order No. 2 (May 2003) dissolved 400,000-strong Iraqi military,
          400,000 armed men unemployed/humiliated, many joined insurgency with weapons/training,
          created AQI (Al-Qaeda in Iraq) led by Zarqawi, evolved into ISIS
        - Sunni insurgency: Disenfranchised Sunnis (20% population, ruled under Saddam) lost
          power to Shia majority (60%), armed resistance emerged targeting US forces/Shia
          civilians, IEDs (improvised explosive devices) killed thousands, suicide bombings,
          Fallujah battles (2004) destroyed city
        - Abu Ghraib scandal: April 2004 photos revealed US soldiers torturing Iraqi prisoners,
          electric shocks, sexual humiliation, dog attacks, destroyed American credibility,
          fueled jihadist recruitment globally
        - Death toll: 600,000+ Iraqis killed (2003-2011), some estimates 1 million+, 4,500
          US troops dead, 32,000 wounded, hundreds of thousands PTSD, coalition casualties
        - US spending: $3 trillion total cost (direct military, veterans care, interest on
          borrowed money), Linda Bilmes/Joseph Stiglitz "Three Trillion Dollar War" study
        - Occupation failures: Electricity never restored to pre-war levels, water treatment
          collapsed, unemployment soared, sectarian ministries captured by parties distributing
          patronage, corruption endemic from start
        
        Strategic implications:
        - Worst US foreign policy disaster: Iraq invasion ranks with Vietnam as catastrophic
          mistake, based on lies, destabilized entire region, empowered Iran (Saddam was
          Iran's main counterbalance), created ISIS, killed hundreds of thousands
        - Neoconservative ideology failure: Bush doctrine of "spreading democracy through
          regime change" utterly discredited, Iraq proved complex societies cannot be
          transformed through military occupation, cultural/sectarian realities ignored
        - Iran's strategic victory: Removing Saddam eliminated Tehran's regional rival,
          installed Shia-dominated government allied with Iran, opened "Shia crescent"
          from Iran→Iraq→Syria→Lebanon, Iran won without firing a shot
        - ISIS genesis: Disbanding Iraqi army and de-Baathification created conditions for
          AQI→ISIS evolution, 2011 US withdrawal created security vacuum ISIS exploited
        - American credibility shattered: WMD lies destroyed US trustworthiness, Abu Ghraib
          torture scandal, civilian casualties, indefinite Guantanamo detentions
        - Regional destabilization cascade: Iraq chaos fueled Syrian civil war spillover,
          ISIS caliphate, refugee crisis, sectarian conflicts across Middle East
        
        Future trajectory: Iraq remains fragile state 20+ years post-invasion—corruption
        endemic (179th of 180 transparency rank), infrastructure collapsed, sectarian
        tensions persist, Iranian influence dominant, US-Iran proxy battlefield. No
        accountability for invasion architects (Bush/Cheney/Rumsfeld), lessons unlearned.
        
        Wildcard scenarios:
        - US-Iran direct war triggered by militia attacks on American bases (probability 0.30)
        - Iraq splits into Sunni/Shia/Kurdish states as central government collapses (0.25)
        - Massive anti-Iran uprising succeeds in expelling militias (probability 0.15)
        - ISIS 2.0 resurgence exploits grievances, recaptures territory (probability 0.35)
        - Saudi-Iran détente reduces proxy conflicts in Iraq (probability 0.20)
        
        Returns:
            Dict containing invasion timeline, WMD fabrication details, de-Baathification
            disaster, army disbanding consequences, death tolls, $3 trillion cost, Abu
            Ghraib scandal, and long-term destabilization impacts.
        """
        return {
            "framework": "us_invasion_2003",
            "timestamp": datetime.now().isoformat(),
            
            # WMD fabrication
            "wmd_claims": ["nuclear", "chemical", "biological"],
            "colin_powell_un_speech": "2003-02",
            "powell_evidence": ["vials", "satellite_photos", "aluminum_tubes"],
            "al_qaeda_links_claimed": True,
            "al_qaeda_links_actual": False,
            "mushroom_cloud_fearmongering": True,
            "wmds_found_post_invasion": 0,
            "justification_exposed_as_lies": True,
            
            # Invasion execution
            "invasion_date": "2003-03-20",
            "shock_and_awe_campaign": True,
            "us_troops": 150000,
            "uk_coalition_troops": 45000,
            "baghdad_reached_weeks": 3,
            "saddam_statue_toppled": "2003-04-09",
            "mission_accomplished_banner": "2003-05-01",
            "bush_premature_victory": True,
            
            # Saddam Hussein
            "saddam_capture_date": "2003-12-13",
            "capture_location": "spider_hole_tikrit",
            "iraqi_court_trial": True,
            "execution_date": "2006-12-30",
            "execution_method": "hanging",
            "insurgency_intensified_after_removal": True,
            
            # De-Baathification disaster
            "cpa_order_1_date": "2003-05",
            "paul_bremer_administrator": True,
            "baath_party_members_banned": True,
            "officials_purged": 85000,
            "institutional_knowledge_lost": True,
            "unemployed_educated_sunnis": "massive",
            "grievances_fueled_insurgency": True,
            
            # Army disbanding
            "cpa_order_2_date": "2003-05",
            "iraqi_army_dissolved": True,
            "soldiers_disbanded": 400000,
            "armed_men_unemployed_humiliated": True,
            "joined_insurgency_with_weapons_training": True,
            "created_aqi_zarqawi": True,
            "aqi_evolved_into_isis": True,
            
            # Sunni insurgency
            "sunni_population_pct": 20,
            "shia_population_pct": 60,
            "sunni_power_lost": True,
            "armed_resistance_emerged": True,
            "ieds_killed_thousands": True,
            "suicide_bombings_systematic": True,
            "fallujah_battles_2004": "city_destroyed",
            
            # Abu Ghraib scandal
            "abu_ghraib_photos_released": "2004-04",
            "torture_methods": ["electric_shocks", "sexual_humiliation", "dog_attacks"],
            "us_credibility_destroyed": True,
            "jihadist_recruitment_fueled": True,
            
            # Death toll
            "iraqi_deaths_total": 600000,
            "iraqi_deaths_range": "600K-1M+",
            "us_troops_dead": 4500,
            "us_troops_wounded": 32000,
            "ptsd_cases": "hundreds_of_thousands",
            "coalition_casualties": "thousands",
            
            # Financial cost
            "us_spending_total_usd": 3_000_000_000_000,
            "includes": ["direct_military", "veterans_care", "interest_on_debt"],
            "bilmes_stiglitz_study": "Three_Trillion_Dollar_War",
            
            # Occupation failures
            "electricity_restored": False,
            "water_treatment_collapsed": True,
            "unemployment_soared": True,
            "sectarian_ministries_captured": True,
            "patronage_distribution_system": True,
            "corruption_endemic_from_start": True,
            
            # Strategic assessment
            "worst_us_foreign_policy_disaster": True,
            "vietnam_level_catastrophe": True,
            "based_on_lies": True,
            "destabilized_entire_region": True,
            "empowered_iran": True,
            "created_isis": True,
            
            # Neoconservative failure
            "bush_doctrine_discredited": True,
            "regime_change_democracy_failed": True,
            "cultural_sectarian_realities_ignored": True,
            
            # Iran's victory
            "saddam_regional_rival_eliminated": True,
            "shia_government_installed": True,
            "shia_crescent_opened": True,
            "iran_won_without_firing_shot": True,
            
            # ISIS genesis
            "army_disbanding_created_conditions": True,
            "2011_us_withdrawal_security_vacuum": True,
            "isis_exploited_vacuum": True,
            
            # American credibility
            "wmd_lies_destroyed_trust": True,
            "abu_ghraib_torture_scandal": True,
            "civilian_casualties_massive": True,
            "guantanamo_indefinite_detention": True,
            
            # Regional cascade
            "syrian_civil_war_spillover": True,
            "isis_caliphate_expansion": True,
            "refugee_crisis_millions": True,
            "sectarian_conflicts_middle_east": True,
            
            # Accountability
            "bush_cheney_rumsfeld_accountability": "none",
            "war_crimes_prosecutions": 0,
            "lessons_learned": "minimal",
            
            # Current status 2024
            "years_post_invasion": 21,
            "fragile_state": True,
            "corruption_rank": 179,  # Out of 180
            "infrastructure_collapsed": True,
            "sectarian_tensions_persist": True,
            "iranian_influence_dominant": True,
            "us_iran_proxy_battlefield": True,
            
            # Wildcard probabilities
            "us_iran_direct_war_probability": 0.30,
            "iraq_splits_three_states_probability": 0.25,
            "anti_iran_uprising_success_probability": 0.15,
            "isis_2_resurgence_probability": 0.35,
            "saudi_iran_detente_reduces_conflict_probability": 0.20,
            
            "assessment": (
                "The 2003 US invasion of Iraq ranks as worst American foreign policy disaster "
                "of 21st century, based entirely on fabricated WMD claims. Bush/Cheney/Rumsfeld "
                "presented 'evidence' at UN (Powell's vials/satellite photos Feb 2003), alleged "
                "Al-Qaeda links (false), fearmongered mushroom clouds—post-invasion found ZERO "
                "WMDs, entire justification exposed as lies. March 20 2003 'Shock and Awe' invasion "
                "with 150K US troops reached Baghdad in 3 weeks, Saddam statue toppled April 9, "
                "Bush 'Mission Accomplished' May 1 (premature). Saddam captured Dec 13 2003, "
                "executed Dec 30 2006, but insurgency intensified. Catastrophic errors: Paul Bremer's "
                "de-Baathification (Order 1, May 2003) purged 85K officials destroying institutions, "
                "army disbanding (Order 2) left 400K armed men unemployed/humiliated who joined "
                "insurgency with weapons/training—created AQI (Zarqawi) evolving into ISIS. Sunni "
                "insurgency (20% population lost power to Shia 60%) used IEDs, suicide bombs, "
                "Fallujah battles destroyed city 2004. Abu Ghraib scandal (April 2004 photos) "
                "revealed US torture—electric shocks, sexual humiliation, dog attacks—shattered "
                "credibility, fueled jihadist recruitment globally. Death toll: 600K+ Iraqis "
                "(some claim 1M+), 4,500 US troops, 32K wounded, hundreds of thousands PTSD. "
                "Cost: $3 trillion (military, veterans, debt interest). Occupation failures: "
                "electricity never restored, water collapsed, unemployment soared, sectarian "
                "ministries captured patronage, corruption endemic (179th of 180 transparency "
                "2024). Strategic disaster: Neoconservative 'regime change democracy' utterly "
                "discredited, destabilized entire region, empowered Iran (Saddam was main "
                "counterbalance eliminated, Shia government installed, Shia crescent Tehran→"
                "Iraq→Syria→Lebanon opened), created ISIS from disbanded army, sparked Syrian "
                "civil war spillover, refugee crisis. Zero accountability for architects. "
                "Iraq remains fragile 21 years later—Iranian militias dominant, US-Iran proxy "
                "battlefield, infrastructure collapsed, sectarian tensions, ISIS resurgence risk "
                "(0.35 probability). Worst US disaster since Vietnam, based on lies."
            )
        }
    
    def sectarian_civil_war(self) -> Dict[str, Any]:
        """
        Sectarian civil war (2006-2008) and ethnic cleansing analysis.
        
        Stub framework covering Sunni-Shia violence explosion, 100,000 deaths, Baghdad
        ethnic cleansing into segregated enclaves, 2007-2008 surge temporary suppression,
        and failure to resolve underlying tensions.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "sectarian_civil_war",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Sectarian civil war dynamics analysis placeholder."
        }
    
    def isis_occupation(self) -> Dict[str, Any]:
        """
        ISIS occupation (2014-2017) and caliphate defeat analysis.
        
        Stub framework covering 40% Iraq seized, Mosul battle 40K civilian deaths,
        Yazidi genocide 5K killed/7K enslaved, US-Iraqi coalition defeat at immense cost.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "isis_occupation",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: ISIS occupation and defeat analysis placeholder."
        }
    
    def iranian_dominance(self) -> Dict[str, Any]:
        """
        Iranian influence and PMF militia control analysis.
        
        Stub framework covering 150K PMF fighters loyal to Tehran, political parties
        (Fatah Alliance), $12B trade annually, Shia networks, and Baghdad sovereignty erosion.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "iranian_dominance",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Iranian dominance through militias analysis placeholder."
        }
    
    def fragile_democracy(self) -> Dict[str, Any]:
        """
        Fragile democratic institutions and corruption analysis.
        
        Stub framework covering sectarian quota system, Sadr populism, October 2019
        protests (600 killed), corruption rank 179/180, and patronage networks.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "fragile_democracy",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Fragile democracy and corruption analysis placeholder."
        }
    
    def kurdish_autonomy(self) -> Dict[str, Any]:
        """
        Kurdistan Regional Government semi-autonomy analysis.
        
        Stub framework covering KRG 5M population, Peshmerga 200K fighters, oil field
        control, Baghdad revenue disputes, and independence referendum tensions.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "kurdish_autonomy",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Kurdish KRG autonomy analysis placeholder."
        }
    
    def infrastructure_collapse(self) -> Dict[str, Any]:
        """
        Infrastructure collapse despite oil wealth analysis.
        
        Stub framework covering electricity 12 hours/day, water treatment failures,
        $115B annual oil revenue, youth unemployment 36%, and service protests.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "infrastructure_collapse",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Infrastructure collapse mismanagement analysis placeholder."
        }
    
    def us_iran_rivalry_battlefield(self) -> Dict[str, Any]:
        """
        US-Iran rivalry proxy battlefield dynamics analysis.
        
        Stub framework covering 2,500 US troops, Soleimani assassination Jan 2020,
        militia rocket attacks on bases, and Iraqi sovereignty erosion.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "us_iran_rivalry_battlefield",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: US-Iran proxy battlefield analysis placeholder."
        }
    
    def get_all_frameworks(self) -> List[str]:
        """
        Get list of all available analysis frameworks.
        
        Returns:
            List of framework method names.
        """
        return [
            "us_invasion_2003",
            "sectarian_civil_war",
            "isis_occupation",
            "iranian_dominance",
            "fragile_democracy",
            "kurdish_autonomy",
            "infrastructure_collapse",
            "us_iran_rivalry_battlefield"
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
            "us_invasion_2003": self.us_invasion_2003,
            "sectarian_civil_war": self.sectarian_civil_war,
            "isis_occupation": self.isis_occupation,
            "iranian_dominance": self.iranian_dominance,
            "fragile_democracy": self.fragile_democracy,
            "kurdish_autonomy": self.kurdish_autonomy,
            "infrastructure_collapse": self.infrastructure_collapse,
            "us_iran_rivalry_battlefield": self.us_iran_rivalry_battlefield
        }
        
        if framework_name not in frameworks:
            raise ValueError(f"Framework '{framework_name}' not found")
        
        return frameworks[framework_name]()
