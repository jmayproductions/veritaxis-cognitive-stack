"""
Iran Simplified Geopolitical Analysis
====================================

Framework analyzing Iranian regional hegemony and nuclear threshold strategy:
- Nuclear Threshold Strategy (enrichment 60%, breakout <1 month)
- Shia Crescent Regional Hegemony (Axis of Resistance)
- Proxy Network Asymmetric Warfare (Hezbollah, Houthis, PMF, Hamas)
- Sanctions Resistance Economy (oil smuggling, cryptocurrency)
- Revolutionary Guard (IRGC) Military-Economic Power
- Axis of Resistance Alliance (Iran-Syria-Hezbollah-Hamas-Houthis)

Power Index: 0.68 (Regional power with nuclear threshold deterrence)
Strategic Classification: "Revolutionary Theocracy / Regional Hegemon / Nuclear Threshold State"

Population: 89M (2024)
GDP: $400B (official), $1.1T (PPP)
Defense Budget: $25B (6% GDP - high militarization)
Nuclear Warheads: 0 (but enrichment 60%, breakout <1 month)
Uranium Enrichment: 60% (90% weapons-grade threshold)
Centrifuges: 10,000+ advanced (IR-6 6x faster than IR-1)
Key Alliance: Axis of Resistance (Syria, Hezbollah, Hamas, Houthis, Iraqi PMF)
Revolutionary Ideology: Shia Islamic theocracy, anti-Western, export revolution
Current Leadership: Ayatollah Ali Khamenei (Supreme Leader since 1989), Masoud Pezeshkian (President 2024)

CRITICAL STRATEGIC DYNAMICS:
✅ Nuclear threshold (60% enrichment, <1 month breakout, Israel red line crossed)
✅ Regional hegemony (Shia crescent Iraq-Syria-Lebanon, Yemen Houthi control)
✅ Proxy warfare mastery (Hezbollah 150K rockets, Houthis Red Sea blockade, Iraqi PMF)
✅ Sanctions resistance (oil smuggling $50B, crypto circumvention, China lifeline)
✅ IRGC economic dominance (40% Iranian economy, military-business complex)
⚠️ Israeli assassination campaign (Soleimani 2020, nuclear scientists, Syria strikes)
⚠️ Economic crisis (inflation 40%, currency collapse, protests 2022)
⚠️ Succession crisis (Khamenei 85 years old, power transition looming)
"""

from typing import Dict, List, Any
from dataclasses import dataclass

@dataclass
class Iran:
    """Iran geopolitical analysis - nuclear threshold and regional hegemony."""
    
    # Core national metrics
    power_index: float = 0.68
    population_millions: float = 89
    gdp_billions: float = 400  # Official (PPP $1.1T)
    gdp_ppp_billions: float = 1100
    gdp_per_capita: int = 4500  # Official (PPP $12,400)
    defense_budget_billions: float = 25
    defense_gdp_percent: float = 6.0  # High militarization
    nuclear_warheads: int = 0
    uranium_enrichment_percent: float = 60  # 90% is weapons-grade
    centrifuges: int = 10000
    
    # Strategic classification
    strategic_classification: str = "Revolutionary Theocracy / Regional Hegemon / Nuclear Threshold State"
    regional_bloc: str = "Middle East"
    alliance_memberships: List[str] = None
    
    def __post_init__(self):
        if self.alliance_memberships is None:
            self.alliance_memberships = [
                "Axis of Resistance (Iran-Syria-Hezbollah-Hamas-Houthis-PMF)",
                "Shanghai Cooperation Organization (SCO observer, China-Russia axis)",
                "Non-Aligned Movement (founding member)",
                "OPEC (oil cartel, 4M bpd production capacity)",
                "Organization of Islamic Cooperation (OIC)"
            ]
    
    def nuclear_threshold_strategy(self) -> Dict[str, Any]:
        """
        Nuclear Threshold Deterrence Strategy
        
        Iran maintains nuclear threshold status (breakout <1 month) without
        crossing weapons red line, balancing deterrence against Israeli attack.
        
        JCPOA History:
        - 2015: Joint Comprehensive Plan of Action (JCPOA) limits enrichment 3.67%, 300kg stockpile
        - 2018: Trump withdraws, restores maximum pressure sanctions ($200B GDP impact)
        - 2019: Iran begins JCPOA violations (enrichment 4.5% → 20% → 60%)
        - 2020: Soleimani assassination (US drone strike, IRGC Quds Force commander killed)
        - 2021-2024: JCPOA revival negotiations fail (Biden unable to restore deal)
        
        Current Nuclear Status:
        - Uranium enrichment: 60% (90% is weapons-grade threshold)
        - Stockpile: 120kg+ 60% enriched (25kg needed for 1 bomb if enriched to 90%)
        - Centrifuges: 10,000+ advanced (IR-6 6x faster than IR-1)
        - Breakout time: <1 month to weapons-grade (down from 12 months under JCPOA)
        - Weaponization: Unknown (IAEA unable to verify past weaponization research)
        
        Israeli Red Lines:
        - 90% enrichment: Immediate military strike (weapons-grade uranium)
        - Weaponization detection: Air strikes on nuclear facilities
        - Fortification: Fordow facility 90m underground (difficult to destroy)
        - Natanz facility: Repeated sabotage (Stuxnet 2010, explosions 2020-2021)
        
        Strategic Calculus:
        - Deterrence: Nuclear threshold deters Israeli/US regime change attempts
        - Leverage: Negotiating position for sanctions relief (JCPOA revival)
        - Risk: Israeli preemptive strike if crosses 90% threshold
        - Regional balance: Counters Israeli nuclear monopoly (estimated 90 warheads)
        
        IAEA Inspections:
        - Monitoring: Cameras at Natanz/Fordow (some disabled 2022 in retaliation)
        - Cooperation: Minimal (Iran restricts inspector access, uranium particles unexplained)
        - Safeguards: Violated (undeclared sites, enrichment beyond JCPOA limits)
        
        Sabotage Campaign:
        - Stuxnet 2010: US-Israel cyber attack destroyed 1,000 centrifuges
        - Assassinations: 5+ nuclear scientists killed (Mohsen Fakhrizadeh 2020 AI gun)
        - Explosions: Natanz 2020/2021 (Iran accuses Mossad sabotage)
        - Cyber attacks: Ongoing disruption (Israel Unit 8200 operations)
        
        Future Scenarios:
        - 40% base case: Threshold maintenance (60% enrichment, <1 month breakout)
        - 25% worst case: Israeli strike (if crosses 90% or weaponization detected)
        - 20% best case: JCPOA revival (sanctions relief for enrichment rollback)
        - 15% catastrophic: Nuclear breakout (builds weapon, regional arms race)
        
        Returns:
            Nuclear threshold strategy analysis with breakout timeline
        """
        return {
            # Current nuclear status
            "enrichment_percent": 60,
            "weapons_grade_threshold": 90,
            "stockpile_60_enriched_kg": 120,
            "bomb_material_needed_kg": 25,  # If enriched to 90%
            "centrifuges": 10000,
            "centrifuge_type": "IR-6 (6x faster than IR-1)",
            "breakout_time_months": 0.8,  # <1 month to weapons-grade
            
            # JCPOA history
            "jcpoa_signed": 2015,
            "jcpoa_limits": "3.67% enrichment, 300kg stockpile",
            "trump_withdrawal": 2018,
            "jcpoa_violations_began": 2019,
            "enrichment_escalation": "3.67% (2015) → 4.5% (2019) → 20% (2020) → 60% (2021-present)",
            
            # Israeli red lines
            "israeli_strike_threshold": "90% enrichment or weaponization detection",
            "natanz_sabotage": "Stuxnet 2010, explosions 2020-2021",
            "fordow_depth_meters": 90,  # Underground, difficult to destroy
            "fakhrizadeh_assassination": 2020,  # AI gun, remote control
            
            # Strategic calculus
            "deterrence_value": 0.75,  # Nuclear threshold deters regime change
            "negotiating_leverage": 0.60,  # JCPOA revival bargaining chip
            "strike_risk": 0.55,  # Israeli preemptive attack probability
            "regional_balance": "Counters Israeli 90 warhead monopoly",
            
            # IAEA monitoring
            "iaea_cooperation": 0.30,  # Minimal (restricts access)
            "safeguards_violations": ["Undeclared sites", "Excessive enrichment", "Unexplained uranium"],
            "cameras_disabled": True,  # Some IAEA cameras removed 2022
            
            # Future scenarios
            "scenarios": {
                "threshold_maintenance": 0.40,
                "israeli_strike": 0.25,
                "jcpoa_revival": 0.20,
                "nuclear_breakout": 0.15
            },
            
            # Strategic assessment
            "nuclear_threshold_status": "Active (<1 month breakout, 60% enrichment)",
            "israel_red_line_crossed": "Approaching (60% vs 90% threshold)",
            "deterrence_effectiveness": 0.75,
            "proliferation_risk": 0.65  # High (regional arms race if Iran builds weapon)
        }
    
    def shia_crescent_regional_hegemony(self) -> Dict[str, Any]:
        """
        Shia Crescent Regional Hegemony
        
        Iranian sphere of influence across Iraq-Syria-Lebanon ("Shia crescent")
        challenging Saudi-led Sunni axis and Israeli security.
        
        Geographic Extent:
        - Iraq: Shia majority government, PMF militias (120K fighters Iran-backed)
        - Syria: Assad regime survival (Iran $50B+ investment, IRGC/Hezbollah ground forces)
        - Lebanon: Hezbollah political dominance (30% parliament, veto power)
        - Yemen: Houthi control (70% population, Sanaa capital, Red Sea blockade)
        - Gaza: Hamas support ($100M annually, rockets, tunnels)
        
        Iraqi PMF (Popular Mobilization Forces):
        - 120,000 fighters (officially Iraqi security forces, Iran-controlled)
        - Key groups: Kata'ib Hezbollah, Asa'ib Ahl al-Haq, Badr Organization
        - Attacks on US bases: 150+ since 2021 (rockets, drones)
        - Political influence: PMF bloc in parliament, veto over cabinet
        
        Syrian Presence:
        - IRGC forces: ~3,000 advisors, Quds Force operatives
        - Shia militias: 20,000+ (Afghan/Pakistani/Iraqi recruits)
        - Weapons transfers: Precision missiles to Hezbollah (Israeli strikes target)
        - Strategic depth: Land corridor Iraq-Syria-Lebanon (arms/fighters flow)
        
        Hezbollah Lebanon:
        - 150,000 rockets/missiles (10x 2006 war, precision-guided threat)
        - 20,000-30,000 fighters (combat-tested Syria veterans)
        - Political power: 30% parliament, veto coalition government
        - Iran funding: $700M annually (salaries, weapons, social services)
        
        Houthi Yemen:
        - Territory control: 70% population (Sanaa capital, northwest highlands)
        - Red Sea blockade: Anti-ship missiles, drones (threaten 12% global trade)
        - Saudi war failure: 8 years (2015-2023), $200B spent, no victory
        - Iran support: Missiles, drones, training (plausible deniability)
        
        Hamas Gaza:
        - Iran funding: $100M annually (reduced from $250M due to Syria neutrality)
        - Rocket arsenal: 10,000+ (supplied via tunnels, local production)
        - October 7 2023: 1,200 Israelis killed (Iran-backed but not directed)
        - Post-war: Iran rebuilds Hamas as Israel exhausts resources
        
        Strategic Benefits:
        - Deterrence: Multi-front threat to Israel (Hezbollah north, Hamas south, Syria missiles)
        - Depth: Land corridor Iraq-Syria-Lebanon (strategic depth vs airstrikes)
        - Asymmetric: Proxies provide plausible deniability, low-cost warfare
        - Sectarian: Shia identity mobilizes support vs Sunni Saudi axis
        
        Vulnerabilities:
        - Israeli strikes: Syria weapons convoys hit 100+ times (2017-2024)
        - Economic cost: $50B+ Syria investment drains Iranian economy
        - Sunni backlash: Saudi-led anti-Iran coalition (UAE, Egypt, Jordan)
        - US presence: Iraq bases, Syrian oil fields (limit Iranian freedom)
        
        Returns:
            Shia crescent hegemony analysis with proxy network strength
        """
        return {
            # Geographic extent
            "shia_crescent": ["Iraq", "Syria", "Lebanon", "Yemen (Houthis)", "Gaza (Hamas)"],
            "regional_influence_score": 0.72,
            
            # Iraqi PMF
            "iraq_pmf_fighters": 120000,
            "iraq_pmf_groups": ["Kata'ib Hezbollah", "Asa'ib Ahl al-Haq", "Badr Organization"],
            "iraq_us_base_attacks": 150,  # Since 2021
            "iraq_political_influence": 0.68,  # PMF bloc parliament veto
            
            # Syrian presence
            "syria_irgc_advisors": 3000,
            "syria_shia_militias": 20000,
            "syria_iran_investment_billions": 50,
            "syria_israeli_strikes": 100,  # 2017-2024 weapons convoy targets
            
            # Hezbollah Lebanon
            "hezbollah_rockets": 150000,
            "hezbollah_fighters": 25000,
            "hezbollah_parliament_percent": 30,
            "hezbollah_iran_funding_millions": 700,
            
            # Houthi Yemen
            "houthi_population_control_percent": 70,
            "houthi_red_sea_threat": "Anti-ship missiles, 12% global trade",
            "saudi_war_cost_billions": 200,
            "saudi_war_outcome": "Failure (8 years, no victory)",
            
            # Hamas Gaza
            "hamas_iran_funding_millions": 100,
            "hamas_rockets": 10000,
            "oct_7_deaths": 1200,
            "hamas_iran_direction": False,  # Funded but not October 7 directed
            
            # Strategic benefits
            "multi_front_deterrence": ["Hezbollah north", "Hamas south", "Syria missiles", "Houthi Red Sea"],
            "land_corridor": "Iraq-Syria-Lebanon (strategic depth)",
            "asymmetric_warfare_score": 0.85,  # Proxies = plausible deniability
            "sectarian_mobilization": 0.70,  # Shia identity vs Sunni axis
            
            # Vulnerabilities
            "israeli_interdiction_success": 0.60,  # Syria strikes degrade weapons flow
            "economic_drain": "$50B+ Syria investment unsustainable",
            "sunni_coalition": ["Saudi Arabia", "UAE", "Egypt", "Jordan"],
            "us_containment": "Iraq bases, Syria oil fields limit freedom",
            
            # Strategic assessment
            "hegemony_sustainability": 0.68,  # Moderate (costly but entrenched)
            "proxy_network_resilience": 0.80,  # High (distributed, redundant)
            "israeli_threat_level": 0.88  # Very high (multi-front encirclement)
        }
    
    def sanctions_resistance_economy(self) -> Dict[str, Any]:
        """
        Sanctions Resistance and Circumvention
        
        Iranian adaptation to "maximum pressure" sanctions through oil smuggling,
        cryptocurrency, barter trade, and Chinese economic lifeline.
        
        Sanctions Regime:
        - 2018: Trump withdraws from JCPOA, restores sanctions ($200B GDP impact)
        - Oil exports: 2.5M bpd (2017) → 200K bpd (2020) → 1.5M bpd (2024 circumvention)
        - Banking: SWIFT cutoff (2018, blocks international transactions)
        - Secondary sanctions: Companies trading with Iran face US penalties
        
        Oil Smuggling Network:
        - $50B annually (1.5M bpd via China/Syria/Venezuela)
        - Ship-to-ship transfers (AIS transponders off, GPS spoofing)
        - Front companies: Malaysian/Chinese shell entities
        - Discounts: 20-30% below market price (buyers profit from sanctions risk)
        
        Cryptocurrency Adoption:
        - Bitcoin mining: 4.5% global hashrate (cheap electricity, sanctions circumvention)
        - Cross-border payments: Crypto bypasses SWIFT ban
        - CBDC plans: Digital rial pilot (2023, reduce dollar dependency)
        - Crypto regulations: Legal framework (2020, government mining licenses)
        
        Chinese Economic Lifeline:
        - Trade: $30B annually (40% of Iranian trade, underreported)
        - Oil imports: 90% Iranian oil exports to China (1.2M bpd)
        - Investment: BRI infrastructure ($400B 25-year deal 2021)
        - Barter trade: Oil for manufactured goods (bypasses dollar sanctions)
        
        Barter Trade:
        - Russia: Oil for wheat/machinery (sanctions workaround both nations)
        - Turkey: Gold-for-gas scheme ($13B 2012-2013, exposed)
        - Syria: Oil for reconstruction materials
        - Venezuela: Technology for oil (PDVSA cooperation)
        
        Economic Impact:
        - GDP contraction: -6% (2018-2020), recovering +4% (2021-2024)
        - Inflation: 40% annually (currency collapse, import costs)
        - Unemployment: 11% official (real ~25%, youth crisis)
        - Currency: Rial depreciation 80% (2017-2024, dollar shortage)
        - Poverty: 30% population below poverty line
        
        Protests and Instability:
        - 2019: Fuel price protests (1,500 killed by IRGC crackdown)
        - 2022: Mahsa Amini protests (400 killed, women's rights movement)
        - Economic grievances: Corruption, inflation, unemployment drive unrest
        - IRGC repression: Internet shutdowns, live ammunition, mass arrests
        
        Sanctions Effectiveness:
        - Oil revenue: Reduced 80% but not eliminated (China loophole)
        - Regime change: Failed (sanctions don't topple government)
        - Nuclear program: Accelerated (Iran walks back JCPOA compliance)
        - Proxy warfare: Unaffected (cheap asymmetric warfare sustainable)
        - Humanitarian impact: Medicine/food exempt but banking blocks access
        
        Returns:
            Sanctions resistance analysis with circumvention methods
        """
        return {
            # Sanctions regime
            "sanctions_start": 2018,
            "maximum_pressure_gdp_impact_billions": 200,
            "oil_exports_2017_bpd_millions": 2.5,
            "oil_exports_2020_bpd_thousands": 200,  # Peak pressure
            "oil_exports_2024_bpd_millions": 1.5,  # Circumvention recovery
            "swift_cutoff_year": 2018,
            
            # Oil smuggling
            "smuggling_revenue_billions": 50,
            "smuggling_methods": ["Ship-to-ship transfers", "AIS off", "GPS spoofing", "Front companies"],
            "smuggling_discount_percent": 25,  # Below market price
            "primary_buyer": "China (90% of exports)",
            
            # Cryptocurrency
            "bitcoin_hashrate_percent": 4.5,  # Global share
            "crypto_use_case": "Sanctions circumvention, cross-border payments",
            "cbdc_pilot": 2023,  # Digital rial
            "crypto_legal_framework": 2020,
            
            # Chinese lifeline
            "china_trade_billions": 30,
            "china_trade_percent": 40,  # Of total Iranian trade
            "china_oil_imports_bpd_millions": 1.2,
            "china_bri_deal_billions": 400,  # 25-year agreement 2021
            "barter_trade": "Oil for manufactured goods (bypasses dollar)",
            
            # Economic impact
            "gdp_contraction_2018_2020_percent": -6,
            "gdp_recovery_2021_2024_percent": 4,
            "inflation_percent": 40,
            "unemployment_official_percent": 11,
            "unemployment_real_percent": 25,
            "rial_depreciation_percent": 80,  # 2017-2024
            "poverty_percent": 30,
            
            # Protests
            "fuel_protests_2019_deaths": 1500,
            "mahsa_amini_protests_2022_deaths": 400,
            "protest_drivers": ["Inflation", "Unemployment", "Corruption", "Repression"],
            "irgc_crackdown": ["Internet shutdown", "Live ammunition", "Mass arrests"],
            
            # Sanctions effectiveness
            "oil_revenue_reduction_percent": 80,
            "regime_change_success": False,
            "nuclear_program_effect": "Accelerated (JCPOA violations)",
            "proxy_warfare_impact": "Minimal (cheap asymmetric warfare)",
            "humanitarian_cost": "High (banking blocks medicine/food access)",
            
            # Strategic assessment
            "sanctions_circumvention_score": 0.68,  # Moderate success
            "economic_resilience": 0.55,  # Low (GDP decline, inflation, protests)
            "china_dependency": 0.75,  # High (lifeline critical)
            "regime_stability_threat": 0.60  # Protests significant but IRGC controls
        }
    
    def axis_of_resistance_alliance(self) -> Dict[str, Any]:
        """
        Axis of Resistance Alliance
        
        Iran-led anti-Western/anti-Israeli alliance network spanning
        state and non-state actors across Middle East.
        
        Core Members:
        - Iran: Leadership, funding, weapons, training
        - Syria: Assad regime (Iran saved from collapse 2015)
        - Hezbollah: Lebanon political/military (30% parliament, 150K rockets)
        - Hamas: Gaza resistance (Iran funding $100M, October 7 attack)
        - Houthis: Yemen control (70% population, Red Sea blockade)
        - Iraqi PMF: Militias (120K fighters, attacks on US bases)
        
        Ideology:
        - Anti-imperialism (resist US/Western domination)
        - Anti-Zionism (destroy Israeli state)
        - Resistance identity (asymmetric warfare against stronger powers)
        - Shia solidarity (sectarian component but not exclusive - Hamas Sunni)
        
        Strategic Coordination:
        - Unified front: Multi-front threat to Israel (Hezbollah north, Hamas south, Syria east)
        - Arms flow: Iran → Iraq → Syria → Lebanon/Hezbollah
        - Training: IRGC Quds Force trains proxies (Hezbollah combat veterans)
        - Messaging: Shared propaganda, coordinated statements
        
        Versus Abraham Accords:
        - UAE-Israel normalization (2020, economic ties, intelligence cooperation)
        - Bahrain-Israel normalization (2020, security partnership)
        - Morocco-Israel normalization (2020, Western Sahara recognition)
        - Saudi-Israel normalization talks (paused October 7, 2023)
        - Axis response: October 7 attack derails Saudi normalization
        
        Post-October 7 Dynamics:
        - Multi-front activation: Hezbollah fires 8,000+ rockets (Oct 2023-Nov 2024)
        - Houthi Red Sea: Anti-ship missiles (12% global trade threatened)
        - Iraqi PMF: 150+ attacks on US bases (2023-2024)
        - Syria strikes: Israel hits 100+ Iranian targets
        - Regional war risk: Israel-Hezbollah escalation (70% probability 2024-2025)
        
        Iranian Restraint:
        - Direct involvement: Avoided (proxy warfare preferred)
        - Nuclear facilities: Vulnerable to Israeli strike (Natanz/Fordow)
        - Economic fragility: Cannot afford full war (sanctions, protests)
        - April 2024 retaliation: 300+ drones/missiles vs Israel (mostly intercepted)
        
        Strengths:
        - Geographic span: Iraq-Syria-Lebanon-Yemen-Gaza encirclement
        - Asymmetric advantage: Proxies = plausible deniability, low cost
        - Ideological appeal: Resistance narrative resonates regionally
        - Combat experience: Hezbollah/PMF Syria veterans battle-hardened
        
        Weaknesses:
        - Israeli airpower: Strikes degrade capabilities (Syria weapons convoys)
        - Sunni opposition: Saudi/UAE/Egypt counter-alliance
        - Economic drain: $50B+ Syria, $700M Hezbollah unsustainable
        - Coordination limits: Proxies pursue local agendas (Hamas October 7)
        
        Returns:
            Axis of Resistance alliance analysis with coordination metrics
        """
        return {
            # Core members
            "members": {
                "Iran": "Leadership, funding, weapons, IRGC",
                "Syria": "Assad regime (Iran saved 2015)",
                "Hezbollah": "Lebanon 30% parliament, 150K rockets",
                "Hamas": "Gaza resistance ($100M Iran funding)",
                "Houthis": "Yemen 70% population, Red Sea blockade",
                "Iraqi PMF": "120K fighters, US base attacks"
            },
            
            # Ideology
            "core_ideology": ["Anti-imperialism", "Anti-Zionism", "Resistance", "Shia solidarity"],
            "sectarian_component": "Mixed (Shia majority but Hamas Sunni)",
            
            # Strategic coordination
            "multi_front_threat": ["Hezbollah north", "Hamas south", "Syria east", "Houthi Red Sea", "Iraq PMF"],
            "arms_flow": "Iran → Iraq → Syria → Lebanon/Hezbollah",
            "training_hub": "IRGC Quds Force (combat veterans Syria)",
            "coordination_score": 0.72,  # Moderate (shared goals, local autonomy)
            
            # Versus Abraham Accords
            "abraham_accords": ["UAE-Israel 2020", "Bahrain-Israel 2020", "Morocco-Israel 2020"],
            "saudi_normalization": "Talks paused (October 7 2023 derailment)",
            "axis_response": "October 7 attack prevents Saudi-Israel peace",
            
            # Post-October 7 multi-front
            "hezbollah_rockets_oct2023_nov2024": 8000,
            "houthi_red_sea_threat": "12% global trade",
            "iraqi_pmf_attacks_2023_2024": 150,
            "syria_israeli_strikes": 100,
            "regional_war_probability": 0.70,  # 2024-2025
            
            # Iranian restraint
            "direct_involvement": "Avoided (proxy warfare preferred)",
            "nuclear_vulnerability": "Israeli strike risk (Natanz/Fordow)",
            "april_2024_retaliation": "300+ drones/missiles (mostly intercepted)",
            "restraint_score": 0.65,  # Moderate (proxies fight, Iran avoids direct war)
            
            # Strengths
            "geographic_span": "Iraq-Syria-Lebanon-Yemen-Gaza (Israel encirclement)",
            "asymmetric_advantage": 0.85,  # Proxies = deniability + low cost
            "ideological_appeal": 0.68,  # Resistance narrative resonates
            "combat_experience": "High (Hezbollah/PMF Syria veterans)",
            
            # Weaknesses
            "israeli_interdiction": 0.60,  # Airstrikes degrade Syria convoys
            "sunni_opposition": ["Saudi Arabia", "UAE", "Egypt", "Jordan"],
            "economic_drain": "$50B+ Syria, $700M Hezbollah unsustainable",
            "proxy_autonomy": "Hamas October 7 local decision (not Iran-directed)",
            
            # Strategic assessment
            "alliance_cohesion": 0.72,  # Moderate (shared goals, coordination limits)
            "israel_threat_amplification": 0.88,  # High (multi-front encirclement)
            "sustainability": 0.60  # Moderate (economic costs, Israeli strikes)
        }
    
    def get_strategic_summary(self) -> Dict[str, Any]:
        """
        Comprehensive Iran strategic assessment.
        
        Returns:
            Strategic summary with power projection, vulnerabilities, and outlook
        """
        nuclear = self.nuclear_threshold_strategy()
        shia_crescent = self.shia_crescent_regional_hegemony()
        sanctions = self.sanctions_resistance_economy()
        axis = self.axis_of_resistance_alliance()
        
        return {
            "nation": "Iran",
            "power_index": self.power_index,
            "classification": self.strategic_classification,
            "population_millions": self.population_millions,
            "gdp_billions": self.gdp_billions,
            "gdp_ppp_billions": self.gdp_ppp_billions,
            "defense_budget_billions": self.defense_budget_billions,
            "nuclear_warheads": self.nuclear_warheads,
            "uranium_enrichment_percent": self.uranium_enrichment_percent,
            
            # Core strengths
            "strengths": [
                f"Nuclear threshold ({nuclear['enrichment_percent']}% enrichment, <1 month breakout)",
                f"Regional hegemony ({shia_crescent['regional_influence_score']} Shia crescent Iraq-Syria-Lebanon)",
                f"Proxy warfare mastery (Hezbollah {shia_crescent['hezbollah_rockets']:,} rockets, Houthi Red Sea blockade)",
                f"Sanctions circumvention ({sanctions['smuggling_revenue_billions']}B oil smuggling, China lifeline)",
                f"Axis of Resistance ({axis['coordination_score']} coordination, multi-front Israel threat)",
                f"IRGC military-economic power (40% economy, asymmetric warfare expertise)"
            ],
            
            # Critical vulnerabilities
            "vulnerabilities": [
                f"Israeli assassination campaign (Soleimani 2020, nuclear scientists, {shia_crescent['syria_israeli_strikes']} Syria strikes)",
                f"Economic crisis ({sanctions['inflation_percent']}% inflation, {sanctions['poverty_percent']}% poverty, protests 2019/2022)",
                f"Succession crisis (Khamenei 85 years old, power transition looming)",
                f"Nuclear strike risk ({nuclear['strike_risk']} Israeli preemptive attack probability)",
                f"Sanctions drain ({sanctions['oil_revenue_reduction_percent']}% oil revenue reduction, {sanctions['rial_depreciation_percent']}% currency collapse)",
                f"Sunni opposition ({len(shia_crescent['sunni_coalition'])} nation Saudi-led coalition)"
            ],
            
            # Strategic outlook
            "outlook": {
                "nuclear_path": nuclear['scenarios'],
                "regional_hegemony": f"{shia_crescent['hegemony_sustainability']} sustainability",
                "sanctions_resistance": f"{sanctions['sanctions_circumvention_score']} circumvention success",
                "axis_cohesion": f"{axis['alliance_cohesion']} Axis of Resistance coordination",
                "israel_war_risk": f"{axis['regional_war_probability']} probability 2024-2025"
            },
            
            # Scenario assessment
            "most_likely_future": f"Nuclear threshold maintenance ({nuclear['scenarios']['threshold_maintenance']*100}%), regional proxy warfare continuation, economic struggle under sanctions",
            "greatest_risk": f"Israeli strike ({nuclear['scenarios']['israeli_strike']*100}%) if crosses 90% enrichment threshold or weaponization detected",
            "greatest_opportunity": "JCPOA revival for sanctions relief, but low probability given domestic US politics and Israeli opposition"
        }


def main():
    """Execute Iran comprehensive analysis."""
    iran = Iran()
    
    print("=" * 80)
    print("IRAN GEOPOLITICAL ANALYSIS")
    print("Nuclear Threshold State / Regional Hegemon / Axis of Resistance Leader")
    print("=" * 80)
    print()
    
    # Nuclear threshold
    print("☢️ NUCLEAR THRESHOLD STRATEGY")
    print("-" * 80)
    nuclear = iran.nuclear_threshold_strategy()
    print(f"Enrichment: {nuclear['enrichment_percent']}% (90% is weapons-grade)")
    print(f"Stockpile: {nuclear['stockpile_60_enriched_kg']}kg 60% enriched")
    print(f"Breakout Time: {nuclear['breakout_time_months']} months to weapons-grade")
    print(f"Centrifuges: {nuclear['centrifuges']:,} ({nuclear['centrifuge_type']})")
    print(f"Israeli Strike Risk: {nuclear['strike_risk']}")
    print(f"Deterrence Effectiveness: {nuclear['deterrence_effectiveness']}")
    print()
    
    # Strategic summary
    print("📊 STRATEGIC SUMMARY")
    print("-" * 80)
    summary = iran.get_strategic_summary()
    print(f"Power Index: {summary['power_index']}")
    print(f"Classification: {summary['classification']}")
    print(f"Population: {summary['population_millions']}M")
    print(f"GDP: ${summary['gdp_billions']}B (PPP ${summary['gdp_ppp_billions']}B)")
    print(f"Defense: ${summary['defense_budget_billions']}B ({iran.defense_gdp_percent}% GDP)")
    print(f"Nuclear: {summary['uranium_enrichment_percent']}% enrichment (<1 month breakout)")
    print()
    print("Core Strengths:")
    for strength in summary['strengths'][:3]:
        print(f"  ✅ {strength}")
    print()
    print("Critical Vulnerabilities:")
    for vuln in summary['vulnerabilities'][:3]:
        print(f"  ⚠️ {vuln}")
    print()
    print(f"Most Likely Future: {summary['most_likely_future']}")
    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
