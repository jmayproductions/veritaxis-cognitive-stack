"""
Sweden Geopolitical Analysis Module

Strategic Context:
Sweden's March 7, 2024 NATO accession represents one of the most dramatic geopolitical pivots 
of the 21st century, ending 210 years of military non-alignment (since 1814) and fundamentally 
reshaping European security. Russia's February 2022 Ukraine invasion shattered Swedish confidence 
in neutrality-as-security, with 80%+ public support for NATO membership within weeks of the war 
starting. The 19-month ratification saga (May 2022 application to March 2024 accession) exposed 
Turkey's Erdogan using veto leverage to extract concessions on Kurdish issues and F-16 sales, 
while Hungary's Orban delayed for domestic political theater until February 2024.

Joining NATO alongside Finland (April 2023) transformed the Baltic Sea into a "NATO lake"—
Russia's St. Petersburg and Kaliningrad now surrounded, strategic depth eliminated. Sweden's 
Gotland Island (300km from St. Petersburg, commanding Baltic approaches) became NATO's eastern 
outpost, with permanent garrison restored after decades unmanned. Sweden brings formidable 
capabilities: Gripen fighters, submarine fleet (world-class diesel-electric A26 Blekinge class), 
advanced air defense, and total defense doctrine mobilizing society for war. Defense spending 
jumped from 1.2% GDP (2020) to 2.1% (2024) with trajectory to 2.5%, reversing post-Cold War 
military hollowing.

Historically, Swedish neutrality survived WWI, WWII (allowing Nazi troop transit controversially), 
and Cold War through armed neutrality—credible defense posture deterred Soviet invasion. But 
21st century Russian aggression (Georgia 2008, Crimea 2014, Ukraine 2022) convinced Stockholm 
that non-alignment was obsolete illusion. Russian submarines violated Swedish waters (2014 Mysingen 
incident), cyberattacks targeted infrastructure, and Putin's nuclear threats during NATO application 
exposed vulnerability. Neutrality transformed from security guarantee to dangerous isolation.

Economically advanced welfare state (10.5 million population, $625 billion GDP, 5th highest GDP 
per capita globally), Sweden's defense industrial base punches above weight—Saab (Gripen fighters, 
GlobalEye AEW), Bofors artillery, Kockums submarines. Integration with NATO unlocks interoperability, 
joint exercises (Aurora series, Baltic Operations), and Article 5 collective defense umbrella. 
However, challenges emerge: Russian hybrid threats escalate (sabotage, disinformation), Stockholm 
balances deterrence with avoiding direct provocation, and domestic debate continues over nuclear 
weapons hosting (currently prohibited by policy).

Nordic security cooperation deepens—Sweden, Finland, Norway, Denmark, Iceland coordinate defense 
despite Finland/Sweden NATO, others long-standing members. Arctic dimension gains salience as 
climate change opens northern routes, Russia militarizes (Northern Fleet, hypersonic missiles 
Murmansk), and strategic competition intensifies. Sweden's NATO membership cements Western 
integration after flirtation with EU defense autonomy, but costs include Russian enmity, elevated 
threat posture, and end of neutrality's diplomatic flexibility.

Key Frameworks:
1. nato_accession_2024 - 210-year neutrality end, Turkey/Hungary delays, Baltic transformation
2. russian_threat_pivot - Ukraine war catalyst, submarine violations, hybrid warfare
3. neutral_to_aligned_transformation - Historical neutrality, WWII controversies, Cold War balancing
4. defense_modernization - 2.5% GDP target, Gripen/submarines, total defense doctrine
5. baltic_sea_nato_lake - Gotland garrison, St. Petersburg proximity, Russian encirclement
6. nordic_cooperation - Sweden/Finland/Norway/Denmark/Iceland coordination, Arctic dimension
7. defense_industrial_base - Saab, Bofors, Kockums, export prowess, NATO integration
8. hybrid_threat_response - Sabotage, cyberattacks, disinformation, societal resilience

Module: 127 | Nation: 50 | Region: Europe | Risk Level: MODERATE
"""

from typing import Dict, Any, List
from datetime import datetime


class SwedenGeopoliticalSystem:
    """
    Sweden geopolitical analysis system.
    
    Covers NATO accession 2024 ending 210-year neutrality, Russian threat transformation,
    neutral to aligned pivot, defense spending surge, Baltic Sea strategic shift, Nordic
    cooperation, defense industry capabilities, and hybrid threat resilience.
    """
    
    def __init__(self):
        """Initialize Sweden geopolitical analysis system."""
        self.nation_name = "Sweden"
        self.official_name = "Kingdom of Sweden"
        self.population = 10_551_707  # 2024 estimate
        self.gdp_nominal_usd = 625_000_000_000  # $625 billion (2023)
        self.gdp_per_capita_usd = 59_324  # 5th highest globally
        self.military_spending_usd = 13_000_000_000  # $13 billion (2024, 2.1% GDP)
        self.power_index = 0.3347  # Global Firepower 2024 (24th of 145)
        self.area_km2 = 450_295
        
        # NATO accession
        self.neutrality_duration_years = 210  # 1814-2024
        self.nato_application_date = "2022-05-18"
        self.nato_accession_date = "2024-03-07"
        self.ratification_duration_months = 22  # May 2022 - March 2024
        self.public_support_nato_pct = 80  # Post-Ukraine invasion
        
        # Defense spending transformation
        self.defense_spending_2020_gdp_pct = 1.2
        self.defense_spending_2024_gdp_pct = 2.1
        self.defense_spending_target_gdp_pct = 2.5
        
        # Russian threat incidents
        self.submarine_violations = True  # 2014 Mysingen incident
        self.cyberattack_incidents = "multiple"
        
        # Strategic geography
        self.gotland_st_petersburg_km = 300  # Strategic island proximity
        self.baltic_sea_nato_pct = 95  # Surrounded by NATO members
        
        # Defense capabilities
        self.gripen_fighters = 100  # JAS 39 Gripen fleet
        self.submarine_fleet = 5  # A26 Blekinge class + older
        
        # Nordic cooperation
        self.nordic_council_member = True
        self.finland_nato_accession = "2023-04-04"
        
    def nato_accession_2024(self) -> Dict[str, Any]:
        """
        COMPREHENSIVE FRAMEWORK: Sweden's NATO accession 2024 ending 210-year neutrality.
        
        Traces Sweden's dramatic pivot from military non-alignment (1814-2024) to NATO
        membership, examining Russia's Ukraine invasion as catalyst, 22-month ratification
        saga with Turkey/Hungary obstruction, public opinion transformation (80% support),
        Baltic Sea strategic shift to "NATO lake," Gotland Island garrison, and end of
        neutrality's diplomatic flexibility.
        
        Critical dynamics:
        - Neutrality legacy: 1814 end of Napoleonic Wars, Sweden adopts military non-alignment
          after territorial losses (Finland to Russia 1809), survived WWI/WWII/Cold War through
          armed neutrality doctrine—credible defense deters invasion without alliances
        - Cold War balancing: Sweden maintained formidable military (400,000 conscripts mobilizable),
          advanced defense industry (Saab fighters, submarines), while trading with both blocs,
          hosting neither NATO nor Warsaw Pact bases, diplomatic bridge role
        - Post-Cold War hollowing: 1990s "peace dividend" slashed defense spending 1.2% GDP,
          conscription suspended 2010-2017, bases closed, readiness degraded, assumed benign
          security environment after Soviet collapse
        - Russia threat emergence: 2008 Georgia invasion raised alarms, 2014 Crimea annexation
          shocked Nordics, 2014 Mysingen submarine hunt (suspected Russian intrusion Swedish waters)
          exposed vulnerability, 2022 Ukraine full-scale invasion shattered neutrality illusion
        - Ukraine war catalyst: Feb 24 2022 Russian invasion triggered existential debate, public
          opinion flipped overnight (30% pre-war → 80% post-war NATO support), government reversed
          century-long policy within weeks, May 18 2022 simultaneous application with Finland
        - Application rationale: Neutrality no longer credible deterrent against revisionist Russia,
          Putin's nuclear threats, hybrid warfare (cyberattacks, disinformation, sabotage), Sweden
          vulnerable alone, NATO Article 5 collective defense essential
        - Turkey obstruction: Erdogan exploited unanimous ratification veto to extract concessions—
          demanded Sweden extradite Kurdish activists (viewed as PKK terrorists by Turkey), lift
          arms embargo after 2019 Syria invasion, support F-16 purchase from US, 13-month delay
        - Hungary theater: Orban delayed ratification for domestic political leverage, criticized
          Swedish liberal democracy, demanded apologies for rule-of-law criticism, finally approved
          Feb 26 2024 after Turkey relented, pure political theater
        - Accession March 7 2024: Sweden's NATO flag raised at Brussels HQ, 32nd member, completed
          Nordic integration (Iceland/Norway/Denmark founding members 1949, Finland Apr 2023),
          210-year neutrality formally ends
        - Baltic transformation: Baltic Sea becomes "NATO lake"—Sweden/Finland accession surrounds
          Russian St. Petersburg (300km from Gotland) and Kaliningrad exclave, NATO controls all
          coasts except Russia/small Baltic states already members, strategic depth eliminated
        - Gotland garrison: Strategic island (300km from St. Petersburg, commanding Baltic approaches)
          permanently garrisoned after decades unmanned, reinforced with air defense, anti-ship missiles,
          NATO's eastern outpost monitoring Russian Baltic Fleet
        - Defense integration: Gripen fighters interoperable with NATO F-16/F-35, submarines exercise
          with allies, joint air policing, Baltic Operations (BALTOPS) exercises, Host Nation Support
          agreements allow NATO reinforcements pre-positioned
        - Nuclear weapons debate: Sweden policy prohibits nuclear hosting, but debate emerges whether
          Article 5 requires accepting US nuclear deployments in crisis, so far maintaining ban
        
        Strategic implications:
        - Russian encirclement: Putin's invasion backfired spectacularly—intended to prevent NATO
          expansion, instead drove Sweden/Finland (1,300km border with Russia) into alliance,
          St. Petersburg now NATO-surrounded, strategic nightmare for Moscow
        - Deterrence credibility: NATO membership ends strategic ambiguity, Article 5 nuclear umbrella
          deters Russian aggression, but Sweden becomes target in NATO-Russia conflict, no longer
          neutral refuge
        - Diplomatic flexibility lost: Neutrality allowed Sweden to mediate conflicts (Dag Hammarskjöld
          UN tradition), maintain relations with all sides, now firmly Western-aligned, bridges burned
        - Defense spending surge: NATO 2% GDP minimum (Sweden reached 2.1% 2024, targeting 2.5%)
          reverses decades of cuts, military expansion underway, conscription reintroduced 2017
        - Economic integration: Defense industrial cooperation unlocked (Gripen exports to NATO,
          joint procurement), interoperability standards, technology sharing
        
        Future trajectory: Sweden's NATO membership irreversible barring catastrophic alliance
        collapse—public support remains high (75%+ 2024), Russia threat persistent, defense
        modernization accelerating. Challenges: Russian hybrid retaliation (sabotage pipelines/cables,
        cyberattacks critical infrastructure), balancing deterrence without provocation, integrating
        conscript force with NATO professional armies. Nuclear weapons debate will intensify if
        European security deteriorates further.
        
        Wildcard scenarios:
        - Russia sabotages Nord Stream-style Swedish energy infrastructure (probability 0.35)
        - Sweden accepts US nuclear weapons deployment after major crisis (probability 0.25)
        - Russia invades Gotland in limited war testing NATO Article 5 (probability 0.05)
        - Sweden provides Gripen fighters to Ukraine, direct Russia confrontation (probability 0.20)
        - Arctic tensions escalate, Sweden-Russia incidents in northern regions (probability 0.30)
        
        Returns:
            Dict containing NATO accession timeline, neutrality end, Turkey/Hungary obstruction,
            Baltic Sea transformation, Gotland strategic value, defense integration, nuclear
            debate, and Russian threat response.
        """
        return {
            "framework": "nato_accession_2024",
            "timestamp": datetime.now().isoformat(),
            
            # Neutrality legacy
            "neutrality_start": "1814",
            "neutrality_duration_years": 210,
            "neutrality_doctrine": "armed_neutrality_credible_defense",
            "survived_conflicts": ["WWI", "WWII", "Cold_War"],
            
            # Cold War posture
            "cold_war_conscripts_mobilizable": 400000,
            "cold_war_defense_robust": True,
            "diplomatic_bridge_role": True,
            "no_bases_nato_warsaw_pact": True,
            
            # Post-Cold War decline
            "1990s_peace_dividend": True,
            "defense_spending_2020_gdp_pct": 1.2,
            "conscription_suspended": "2010-2017",
            "bases_closed": True,
            "readiness_degraded": True,
            
            # Russian threat emergence
            "georgia_2008_alarm": True,
            "crimea_2014_shock": True,
            "mysingen_submarine_2014": True,
            "submarine_hunt_swedish_waters": True,
            "cyberattacks_infrastructure": True,
            
            # Ukraine war catalyst
            "ukraine_invasion_date": "2022-02-24",
            "public_opinion_flip": {"pre_war_pct": 30, "post_war_pct": 80},
            "government_reversal_speed": "weeks",
            "nato_application_date": "2022-05-18",
            "simultaneous_with_finland": True,
            
            # Application rationale
            "neutrality_credibility": "shattered",
            "putin_nuclear_threats": True,
            "hybrid_warfare_vulnerability": True,
            "article_5_essential": True,
            
            # Turkey obstruction
            "erdogan_veto_leverage": True,
            "turkish_demands": ["extradite_kurds", "lift_arms_embargo", "f16_support"],
            "pkk_terrorist_claims": True,
            "turkey_delay_months": 13,
            
            # Hungary theater
            "orban_delay": True,
            "orban_rationale": "domestic_political_leverage",
            "rule_of_law_criticism": True,
            "hungary_approval": "2024-02-26",
            
            # Accession completion
            "nato_accession_date": "2024-03-07",
            "nato_member_number": 32,
            "nato_flag_raised_brussels": True,
            "ratification_duration_months": 22,
            
            # Nordic integration
            "iceland_norway_denmark_founding_1949": True,
            "finland_accession": "2023-04-04",
            "nordic_nato_complete": True,
            
            # Baltic Sea transformation
            "baltic_nato_lake": True,
            "nato_control_all_coasts_except_russia": True,
            "st_petersburg_surrounded": True,
            "st_petersburg_distance_km": 300,  # from Gotland
            "kaliningrad_encircled": True,
            "russian_strategic_depth_eliminated": True,
            
            # Gotland strategic value
            "gotland_garrison_restored": True,
            "gotland_decades_unmanned": True,
            "air_defense_deployed": True,
            "anti_ship_missiles": True,
            "nato_eastern_outpost": True,
            "russian_baltic_fleet_monitoring": True,
            
            # Defense integration
            "gripen_interoperable": True,
            "submarine_exercises_allies": True,
            "joint_air_policing": True,
            "baltops_exercises": True,
            "host_nation_support_agreements": True,
            "nato_reinforcements_prepositioned": True,
            
            # Nuclear weapons debate
            "nuclear_hosting_policy": "prohibited",
            "article_5_nuclear_umbrella": True,
            "debate_us_deployments_crisis": True,
            "current_ban_maintained": True,
            
            # Defense spending surge
            "nato_2pct_gdp_minimum": True,
            "sweden_2024_defense_gdp_pct": 2.1,
            "target_gdp_pct": 2.5,
            "decades_cuts_reversed": True,
            "conscription_reintroduced": "2017",
            
            # Strategic implications
            "russian_encirclement_putin_backfire": True,
            "finland_1300km_border_russia": True,
            "deterrence_credibility_enhanced": True,
            "diplomatic_flexibility_lost": True,
            "neutral_refuge_status_ended": True,
            "firmly_western_aligned": True,
            
            # Public support
            "public_support_2024_pct": 75,
            "irreversible_membership": True,
            
            # Challenges
            "russian_hybrid_retaliation_risk": True,
            "balancing_deterrence_provocation": True,
            "conscript_nato_integration": True,
            
            # Wildcard probabilities
            "russia_infrastructure_sabotage_probability": 0.35,
            "us_nuclear_deployment_acceptance_probability": 0.25,
            "russia_gotland_invasion_test_probability": 0.05,
            "gripen_ukraine_transfer_probability": 0.20,
            "arctic_tensions_escalation_probability": 0.30,
            
            "assessment": (
                "Sweden's March 7, 2024 NATO accession ended 210 years of military non-alignment "
                "(1814-2024), representing one of 21st century's most dramatic geopolitical pivots. "
                "Russia's Feb 24 2022 Ukraine invasion shattered Swedish neutrality confidence—public "
                "opinion flipped overnight (30% → 80% NATO support), government reversed policy within "
                "weeks, May 18 2022 simultaneous application with Finland. Neutrality legacy survived "
                "WWI/WWII/Cold War through armed neutrality (400K conscripts mobilizable, advanced "
                "defense industry), but post-Cold War 'peace dividend' degraded readiness (1.2% GDP, "
                "conscription suspended 2010-2017). Russian threat emergence—Georgia 2008, Crimea 2014, "
                "2014 Mysingen submarine hunt in Swedish waters, hybrid warfare (cyberattacks, sabotage), "
                "Putin nuclear threats—convinced Stockholm neutrality was obsolete illusion. 22-month "
                "ratification saga exposed Turkey's Erdogan veto leverage (extradite Kurds, F-16 support, "
                "13-month delay) and Hungary's Orban political theater (approved Feb 26 2024). Baltic Sea "
                "transformed into 'NATO lake'—Sweden/Finland accession surrounds Russian St. Petersburg "
                "(300km from Gotland Island) and Kaliningrad exclave, NATO controls all coasts except "
                "Russia, strategic depth eliminated. Gotland garrison restored after decades unmanned, "
                "NATO's eastern outpost with air defense/anti-ship missiles monitoring Baltic Fleet. "
                "Defense integration: Gripen fighters interoperable, submarine exercises, BALTOPS, Host "
                "Nation Support prepositioned reinforcements. Nuclear weapons debate: Sweden prohibits "
                "hosting but Article 5 umbrella covers, crisis deployment question unresolved. Defense "
                "spending surged 1.2% → 2.1% GDP (targeting 2.5%), conscription reintroduced 2017, decades "
                "of cuts reversed. Strategic implications: Putin's invasion backfired spectacularly—intended "
                "prevent NATO expansion, drove Sweden/Finland (1,300km Russia border) into alliance, "
                "encirclement nightmare. Deterrence enhanced but diplomatic flexibility lost—no longer "
                "neutral mediator (Hammarskjöld UN tradition), firmly Western-aligned. Public support "
                "remains high (75% 2024), membership irreversible barring alliance collapse. Challenges: "
                "Russian hybrid retaliation (infrastructure sabotage 0.35 probability), balancing deterrence "
                "without provocation, integrating conscripts with NATO professionals. Wildcard scenarios: "
                "Russia Gotland invasion testing Article 5 (0.05), Gripen transfer to Ukraine (0.20), US "
                "nuclear deployment acceptance (0.25), Arctic escalation (0.30). Sweden's NATO membership "
                "cements Nordic integration, transforms Baltic security, and marks definitive end to "
                "Scandinavian neutrality as viable 21st century strategy."
            )
        }
    
    def russian_threat_pivot(self) -> Dict[str, Any]:
        """
        Russian threat perception transformation and Ukraine war catalyst analysis.
        
        Stub framework covering 2014 submarine violations, cyberattacks, Ukraine invasion
        shock, Putin nuclear threats, and hybrid warfare vulnerability recognition.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "russian_threat_pivot",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Russian threat transformation analysis placeholder."
        }
    
    def neutral_to_aligned_transformation(self) -> Dict[str, Any]:
        """
        Historical neutrality evolution from WWI/WWII to Cold War to NATO analysis.
        
        Stub framework covering 1814 origins, WWII Nazi troop transit controversies,
        Cold War armed neutrality success, and 21st century obsolescence recognition.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "neutral_to_aligned_transformation",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Neutral to aligned transformation analysis placeholder."
        }
    
    def defense_modernization(self) -> Dict[str, Any]:
        """
        Defense spending surge and total defense doctrine revival analysis.
        
        Stub framework covering 1.2% → 2.5% GDP trajectory, conscription reintroduction,
        Gripen fighters, submarine fleet, and societal mobilization for war.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "defense_modernization",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Defense modernization and spending surge analysis placeholder."
        }
    
    def baltic_sea_nato_lake(self) -> Dict[str, Any]:
        """
        Baltic Sea strategic transformation to NATO-dominated zone analysis.
        
        Stub framework covering Gotland Island garrison, St. Petersburg proximity,
        Kaliningrad encirclement, Russian Baltic Fleet containment, and sea control.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "baltic_sea_nato_lake",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Baltic Sea NATO lake transformation analysis placeholder."
        }
    
    def nordic_cooperation(self) -> Dict[str, Any]:
        """
        Nordic defense cooperation and Arctic dimension analysis.
        
        Stub framework covering Sweden/Finland/Norway/Denmark/Iceland coordination,
        despite varying NATO status, Arctic climate change competition, and Russian
        Northern Fleet threat.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "nordic_cooperation",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Nordic defense cooperation analysis placeholder."
        }
    
    def defense_industrial_base(self) -> Dict[str, Any]:
        """
        Swedish defense industry capabilities and NATO integration analysis.
        
        Stub framework covering Saab (Gripen fighters, GlobalEye AEW), Bofors artillery,
        Kockums submarines, export prowess, and alliance technology sharing.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "defense_industrial_base",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Defense industrial base capabilities analysis placeholder."
        }
    
    def hybrid_threat_response(self) -> Dict[str, Any]:
        """
        Hybrid warfare threat response and societal resilience analysis.
        
        Stub framework covering sabotage risks, cyberattacks on critical infrastructure,
        disinformation campaigns, and Swedish total defense societal mobilization.
        
        Returns:
            Dict with framework identifier and timestamp.
        """
        return {
            "framework": "hybrid_threat_response",
            "timestamp": datetime.now().isoformat(),
            "assessment": "Stub: Hybrid threat response and resilience analysis placeholder."
        }
    
    def get_all_frameworks(self) -> List[str]:
        """
        Get list of all available analysis frameworks.
        
        Returns:
            List of framework method names.
        """
        return [
            "nato_accession_2024",
            "russian_threat_pivot",
            "neutral_to_aligned_transformation",
            "defense_modernization",
            "baltic_sea_nato_lake",
            "nordic_cooperation",
            "defense_industrial_base",
            "hybrid_threat_response"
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
            "nato_accession_2024": self.nato_accession_2024,
            "russian_threat_pivot": self.russian_threat_pivot,
            "neutral_to_aligned_transformation": self.neutral_to_aligned_transformation,
            "defense_modernization": self.defense_modernization,
            "baltic_sea_nato_lake": self.baltic_sea_nato_lake,
            "nordic_cooperation": self.nordic_cooperation,
            "defense_industrial_base": self.defense_industrial_base,
            "hybrid_threat_response": self.hybrid_threat_response
        }
        
        if framework_name not in frameworks:
            raise ValueError(f"Framework '{framework_name}' not found")
        
        return frameworks[framework_name]()
