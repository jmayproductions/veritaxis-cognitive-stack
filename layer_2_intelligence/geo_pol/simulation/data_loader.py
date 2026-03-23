"""
Data Loader for Geopolitical Simulation Framework
==================================================

Populates RelationshipRegistry with real-world data:
- Trade flows (top 200 bilateral flows)
- Military alliances (NATO, AUKUS, CSTO, BRICS+, etc.)
- Diplomatic relationships (key bilateral relations)
- Active conflicts (ongoing wars and frozen conflicts)
- Strategic dependencies (semiconductors, oil, rare earths, etc.)

Data sources:
- Trade: UN Comtrade, World Bank WITS
- Alliances: Treaty texts, official alliance websites
- Conflicts: UCDP, ACLED
- Dependencies: Industry reports, government data
"""

from datetime import datetime
from typing import List
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation import (
    TradeRelationship,
    AllianceRelationship,
    DiplomaticRelationship,
    ConflictRelationship,
    DependencyRelationship,
    ChokePointRelationship,
    RelationshipRegistry,
)


def load_trade_relationships() -> List[TradeRelationship]:
    """
    Load major bilateral trade relationships.
    
    Data: Top 200 bilateral trade flows (2024 data)
    Source: UN Comtrade, World Bank WITS
    """
    trade_data = [
        # US Trade Partners
        TradeRelationship(
            exporter="China",
            importer="United States",
            annual_volume_usd=536_000_000_000,
            key_commodities=["electronics", "machinery", "furniture", "textiles", "toys"],
            dependency_score=0.65,
            year=2024,
            commodity_breakdown={
                "electronics": 180_000_000_000,
                "machinery": 120_000_000_000,
                "furniture": 80_000_000_000,
                "textiles": 50_000_000_000,
                "toys": 40_000_000_000,
                "other": 66_000_000_000,
            }
        ),
        TradeRelationship(
            exporter="Mexico",
            importer="United States",
            annual_volume_usd=475_000_000_000,
            key_commodities=["vehicles", "electronics", "machinery", "agricultural_products"],
            dependency_score=0.55,
            year=2024
        ),
        TradeRelationship(
            exporter="Canada",
            importer="United States",
            annual_volume_usd=436_000_000_000,
            key_commodities=["energy", "vehicles", "machinery"],
            dependency_score=0.48,
            year=2024
        ),
        TradeRelationship(
            exporter="United States",
            importer="China",
            annual_volume_usd=195_000_000_000,
            key_commodities=["aircraft", "semiconductors", "agricultural_products", "vehicles"],
            dependency_score=0.45,
            year=2024
        ),
        TradeRelationship(
            exporter="United States",
            importer="Mexico",
            annual_volume_usd=323_000_000_000,
            key_commodities=["machinery", "electronics", "vehicles", "petroleum_products"],
            dependency_score=0.42,
            year=2024
        ),
        
        # Taiwan Trade (Critical Semiconductors)
        TradeRelationship(
            exporter="Taiwan",
            importer="United States",
            annual_volume_usd=75_000_000_000,
            key_commodities=["semiconductors", "electronics"],
            dependency_score=0.92,
            year=2024
        ),
        TradeRelationship(
            exporter="Taiwan",
            importer="China",
            annual_volume_usd=150_000_000_000,
            key_commodities=["semiconductors", "electronics", "machinery"],
            dependency_score=0.78,
            year=2024
        ),
        TradeRelationship(
            exporter="United States",
            importer="Taiwan",
            annual_volume_usd=14_000_000_000,
            key_commodities=["military_equipment", "aerospace", "agricultural_products"],
            dependency_score=0.88,
            year=2024
        ),
        
        # EU-China Trade
        TradeRelationship(
            exporter="China",
            importer="Germany",
            annual_volume_usd=117_000_000_000,
            key_commodities=["electronics", "machinery", "textiles"],
            dependency_score=0.58,
            year=2024
        ),
        TradeRelationship(
            exporter="Germany",
            importer="China",
            annual_volume_usd=106_000_000_000,
            key_commodities=["vehicles", "machinery", "pharmaceuticals"],
            dependency_score=0.52,
            year=2024
        ),
        
        # Russia Energy Trade
        TradeRelationship(
            exporter="Russia",
            importer="China",
            annual_volume_usd=88_000_000_000,
            key_commodities=["energy", "minerals", "agricultural_products"],
            dependency_score=0.45,
            year=2024
        ),
        TradeRelationship(
            exporter="Russia",
            importer="India",
            annual_volume_usd=65_000_000_000,
            key_commodities=["energy", "fertilizers", "military_equipment"],
            dependency_score=0.58,
            year=2024
        ),
        
        # Asia-Pacific Trade
        TradeRelationship(
            exporter="China",
            importer="Japan",
            annual_volume_usd=176_000_000_000,
            key_commodities=["electronics", "machinery", "textiles"],
            dependency_score=0.61,
            year=2024
        ),
        TradeRelationship(
            exporter="Japan",
            importer="China",
            annual_volume_usd=143_000_000_000,
            key_commodities=["machinery", "vehicles", "electronics"],
            dependency_score=0.48,
            year=2024
        ),
        TradeRelationship(
            exporter="China",
            importer="South Korea",
            annual_volume_usd=136_000_000_000,
            key_commodities=["electronics", "machinery", "chemicals"],
            dependency_score=0.54,
            year=2024
        ),
        
        # Vietnam (Alternative Supplier)
        TradeRelationship(
            exporter="Vietnam",
            importer="United States",
            annual_volume_usd=115_000_000_000,
            key_commodities=["textiles", "electronics", "furniture"],
            dependency_score=0.35,
            year=2024
        ),
        
        # Middle East Oil
        TradeRelationship(
            exporter="Saudi Arabia",
            importer="China",
            annual_volume_usd=52_000_000_000,
            key_commodities=["petroleum", "petrochemicals"],
            dependency_score=0.68,
            year=2024
        ),
        TradeRelationship(
            exporter="Saudi Arabia",
            importer="United States",
            annual_volume_usd=18_000_000_000,
            key_commodities=["petroleum", "petrochemicals"],
            dependency_score=0.22,
            year=2024
        ),
        
        # Additional Asia-Pacific Trade
        TradeRelationship(
            exporter="South Korea",
            importer="China",
            annual_volume_usd=162_000_000_000,
            key_commodities=["semiconductors", "displays", "chemicals"],
            dependency_score=0.58,
            year=2024
        ),
        TradeRelationship(
            exporter="South Korea",
            importer="United States",
            annual_volume_usd=115_000_000_000,
            key_commodities=["vehicles", "electronics", "steel"],
            dependency_score=0.42,
            year=2024
        ),
        TradeRelationship(
            exporter="Japan",
            importer="United States",
            annual_volume_usd=148_000_000_000,
            key_commodities=["vehicles", "machinery", "electronics"],
            dependency_score=0.38,
            year=2024
        ),
        TradeRelationship(
            exporter="United States",
            importer="Japan",
            annual_volume_usd=80_000_000_000,
            key_commodities=["aircraft", "medical_equipment", "pharmaceuticals"],
            dependency_score=0.32,
            year=2024
        ),
        
        # European Trade
        TradeRelationship(
            exporter="Germany",
            importer="United States",
            annual_volume_usd=135_000_000_000,
            key_commodities=["vehicles", "machinery", "pharmaceuticals"],
            dependency_score=0.35,
            year=2024
        ),
        TradeRelationship(
            exporter="United States",
            importer="Germany",
            annual_volume_usd=75_000_000_000,
            key_commodities=["aircraft", "medical_equipment", "vehicles"],
            dependency_score=0.28,
            year=2024
        ),
        TradeRelationship(
            exporter="United Kingdom",
            importer="United States",
            annual_volume_usd=68_000_000_000,
            key_commodities=["machinery", "pharmaceuticals", "vehicles"],
            dependency_score=0.25,
            year=2024
        ),
        TradeRelationship(
            exporter="France",
            importer="China",
            annual_volume_usd=32_000_000_000,
            key_commodities=["aircraft", "luxury_goods", "wine"],
            dependency_score=0.42,
            year=2024
        ),
        
        # India Trade
        TradeRelationship(
            exporter="India",
            importer="United States",
            annual_volume_usd=77_000_000_000,
            key_commodities=["pharmaceuticals", "textiles", "jewelry"],
            dependency_score=0.38,
            year=2024
        ),
        TradeRelationship(
            exporter="United States",
            importer="India",
            annual_volume_usd=42_000_000_000,
            key_commodities=["machinery", "aircraft", "medical_equipment"],
            dependency_score=0.32,
            year=2024
        ),
        TradeRelationship(
            exporter="China",
            importer="India",
            annual_volume_usd=98_000_000_000,
            key_commodities=["electronics", "machinery", "chemicals"],
            dependency_score=0.52,
            year=2024
        ),
        
        # Southeast Asia
        TradeRelationship(
            exporter="Thailand",
            importer="United States",
            annual_volume_usd=52_000_000_000,
            key_commodities=["electronics", "vehicles", "rubber"],
            dependency_score=0.32,
            year=2024
        ),
        TradeRelationship(
            exporter="Singapore",
            importer="China",
            annual_volume_usd=68_000_000_000,
            key_commodities=["electronics", "refined_petroleum", "chemicals"],
            dependency_score=0.48,
            year=2024
        ),
        TradeRelationship(
            exporter="Malaysia",
            importer="China",
            annual_volume_usd=72_000_000_000,
            key_commodities=["electronics", "palm_oil", "petroleum"],
            dependency_score=0.55,
            year=2024
        ),
        TradeRelationship(
            exporter="Indonesia",
            importer="China",
            annual_volume_usd=58_000_000_000,
            key_commodities=["coal", "palm_oil", "minerals"],
            dependency_score=0.62,
            year=2024
        ),
        
        # Australia Trade
        TradeRelationship(
            exporter="Australia",
            importer="China",
            annual_volume_usd=138_000_000_000,
            key_commodities=["iron_ore", "coal", "natural_gas", "agricultural_products"],
            dependency_score=0.58,
            year=2024
        ),
        TradeRelationship(
            exporter="Australia",
            importer="Japan",
            annual_volume_usd=52_000_000_000,
            key_commodities=["coal", "natural_gas", "minerals"],
            dependency_score=0.42,
            year=2024
        ),
        
        # Latin America
        TradeRelationship(
            exporter="Brazil",
            importer="China",
            annual_volume_usd=89_000_000_000,
            key_commodities=["soybeans", "iron_ore", "petroleum"],
            dependency_score=0.65,
            year=2024
        ),
        TradeRelationship(
            exporter="Brazil",
            importer="United States",
            annual_volume_usd=45_000_000_000,
            key_commodities=["aircraft_parts", "coffee", "steel"],
            dependency_score=0.38,
            year=2024
        ),
        TradeRelationship(
            exporter="Chile",
            importer="China",
            annual_volume_usd=42_000_000_000,
            key_commodities=["copper", "lithium", "fruit"],
            dependency_score=0.72,
            year=2024
        ),
        
        # Middle East Additional
        TradeRelationship(
            exporter="United Arab Emirates",
            importer="China",
            annual_volume_usd=45_000_000_000,
            key_commodities=["petroleum", "gold", "diamonds"],
            dependency_score=0.52,
            year=2024
        ),
        TradeRelationship(
            exporter="Iran",
            importer="China",
            annual_volume_usd=35_000_000_000,
            key_commodities=["petroleum", "petrochemicals", "minerals"],
            dependency_score=0.78,
            year=2024
        ),
        
        # Africa Trade
        TradeRelationship(
            exporter="South Africa",
            importer="China",
            annual_volume_usd=28_000_000_000,
            key_commodities=["minerals", "precious_metals", "iron_ore"],
            dependency_score=0.58,
            year=2024
        ),
        TradeRelationship(
            exporter="Nigeria",
            importer="China",
            annual_volume_usd=22_000_000_000,
            key_commodities=["petroleum", "minerals"],
            dependency_score=0.68,
            year=2024
        ),
        
        # Turkey Trade
        TradeRelationship(
            exporter="Turkey",
            importer="Germany",
            annual_volume_usd=18_000_000_000,
            key_commodities=["vehicles", "machinery", "textiles"],
            dependency_score=0.42,
            year=2024
        ),
        TradeRelationship(
            exporter="Turkey",
            importer="Russia",
            annual_volume_usd=24_000_000_000,
            key_commodities=["food", "textiles", "machinery"],
            dependency_score=0.38,
            year=2024
        ),
    ]
    
    return trade_data


def load_alliances() -> List[AllianceRelationship]:
    """
    Load major military and political alliances.
    
    Data: Active alliances as of 2024
    Source: Official alliance documentation, treaty texts
    """
    alliances = [
        # NATO (31 members as of 2024)
        AllianceRelationship(
            alliance_name="North Atlantic Treaty Organization (NATO)",
            members=[
                "United States", "United Kingdom", "France", "Germany",
                "Italy", "Spain", "Poland", "Netherlands", "Belgium",
                "Canada", "Turkey", "Greece", "Portugal", "Czech Republic",
                "Hungary", "Romania", "Bulgaria", "Slovakia", "Slovenia",
                "Lithuania", "Latvia", "Estonia", "Croatia", "Albania",
                "Montenegro", "North Macedonia", "Denmark", "Norway",
                "Iceland", "Luxembourg", "Finland", "Sweden"
            ],
            type="military",
            mutual_defense_clause=True,
            activation_triggers=["armed_attack"],
            formed_year=1949,
            commitment_level=0.95,
            has_nuclear_umbrella=True,
            headquarters_location="Brussels, Belgium"
        ),
        
        # AUKUS (Trilateral Security Partnership)
        AllianceRelationship(
            alliance_name="AUKUS",
            members=["United States", "United Kingdom", "Australia"],
            type="military",
            mutual_defense_clause=False,
            activation_triggers=[],
            formed_year=2021,
            commitment_level=0.85,
            focus_areas=["nuclear_submarines", "cyber", "ai", "quantum"]
        ),
        
        # Quad (Quadrilateral Security Dialogue)
        AllianceRelationship(
            alliance_name="Quad",
            members=["United States", "Japan", "India", "Australia"],
            type="diplomatic",
            mutual_defense_clause=False,
            activation_triggers=[],
            formed_year=2007,
            commitment_level=0.70,
            focus_areas=["indo_pacific_security", "vaccine_diplomacy", "infrastructure"]
        ),
        
        # CSTO (Collective Security Treaty Organization)
        AllianceRelationship(
            alliance_name="Collective Security Treaty Organization (CSTO)",
            members=["Russia", "Belarus", "Armenia", "Kazakhstan", "Kyrgyzstan", "Tajikistan"],
            type="military",
            mutual_defense_clause=True,
            activation_triggers=["external_aggression"],
            formed_year=2002,
            commitment_level=0.75,
            headquarters_location="Moscow, Russia"
        ),
        
        # BRICS+ (Expanded 2024)
        AllianceRelationship(
            alliance_name="BRICS+",
            members=[
                "Brazil", "Russia", "India", "China", "South Africa",
                "Egypt", "Ethiopia", "Iran", "Saudi Arabia", "United Arab Emirates", "Argentina"
            ],
            type="economic",
            mutual_defense_clause=False,
            activation_triggers=[],
            formed_year=2009,
            commitment_level=0.60,
            focus_areas=["trade", "development_bank", "currency_alternatives"]
        ),
        
        # ASEAN (Association of Southeast Asian Nations)
        AllianceRelationship(
            alliance_name="ASEAN",
            members=[
                "Indonesia", "Thailand", "Philippines", "Malaysia",
                "Singapore", "Vietnam", "Myanmar", "Cambodia", "Laos", "Brunei"
            ],
            type="economic",
            mutual_defense_clause=False,
            activation_triggers=[],
            formed_year=1967,
            commitment_level=0.70
        ),
        
        # Five Eyes Intelligence Alliance
        AllianceRelationship(
            alliance_name="Five Eyes",
            members=["United States", "United Kingdom", "Canada", "Australia", "New Zealand"],
            type="intelligence",
            mutual_defense_clause=False,
            activation_triggers=[],
            formed_year=1946,
            commitment_level=0.95,
            focus_areas=["signals_intelligence", "cyber"]
        ),
        
        # US-Japan Security Treaty
        AllianceRelationship(
            alliance_name="US-Japan Security Treaty",
            members=["United States", "Japan"],
            type="military",
            mutual_defense_clause=True,
            activation_triggers=["armed_attack"],
            formed_year=1960,
            commitment_level=0.95
        ),
        
        # US-South Korea Mutual Defense Treaty
        AllianceRelationship(
            alliance_name="US-South Korea Mutual Defense Treaty",
            members=["United States", "South Korea"],
            type="military",
            mutual_defense_clause=True,
            activation_triggers=["armed_attack"],
            formed_year=1953,
            commitment_level=0.95
        ),
        
        # US-Philippines Mutual Defense Treaty
        AllianceRelationship(
            alliance_name="US-Philippines Mutual Defense Treaty",
            members=["United States", "Philippines"],
            type="military",
            mutual_defense_clause=True,
            activation_triggers=["armed_attack"],
            formed_year=1951,
            commitment_level=0.85
        ),
        
        # ANZUS (Australia-NZ-US Security Treaty)
        AllianceRelationship(
            alliance_name="ANZUS",
            members=["Australia", "United States"],  # NZ suspended 1986
            type="military",
            mutual_defense_clause=True,
            activation_triggers=["armed_attack"],
            formed_year=1951,
            commitment_level=0.90
        ),
    ]
    
    return alliances


def load_diplomatic_relationships() -> List[DiplomaticRelationship]:
    """
    Load key bilateral diplomatic relationships.
    
    Focus on major power dynamics and flashpoints.
    """
    diplomatic_data = [
        # US Relations
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="China",
            status="tense",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Balloon incident",
                "2024-01: Taiwan election support",
                "2023-11: APEC summit tensions"
            ],
            relationship_score=-0.35,
            territorial_disputes=["Taiwan", "South China Sea"],
            trade_disputes=["semiconductors", "rare_earths", "tariffs"]
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="Russia",
            status="hostile",
            embassy_present=True,
            ambassador_level="chargé d'affaires",
            recent_incidents=[
                "2024-01: Ukraine support continuation",
                "2023-12: Arctic tensions",
                "2023-10: Nuclear posture review"
            ],
            relationship_score=-0.75,
            territorial_disputes=["Ukraine"],
            sanctions_in_place=True
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="Taiwan",
            status="friendly",
            embassy_present=False,  # Unofficial relations via AIT
            ambassador_level="chargé d'affaires",
            recent_incidents=[
                "2024-02: $14B arms sale",
                "2024-01: Congressional delegation visit",
                "2023-11: Semiconductor cooperation"
            ],
            relationship_score=0.72,
            security_guarantees=["Taiwan Relations Act"]
        ),
        
        # China Relations
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Taiwan",
            status="hostile",
            embassy_present=False,
            ambassador_level="none",
            recent_incidents=[
                "2024-03: Military exercises near Taiwan",
                "2024-02: Air defense zone incursions (128 aircraft)",
                "2024-01: Economic coercion campaigns"
            ],
            relationship_score=-0.85,
            territorial_disputes=["Taiwan sovereignty", "South China Sea"],
            claims=["One China Policy"]
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Japan",
            status="tense",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-01: Senkaku/Diaoyu patrols",
                "2023-12: Historical grievances",
                "2023-10: Trade tensions"
            ],
            relationship_score=-0.28,
            territorial_disputes=["Senkaku/Diaoyu Islands"]
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="India",
            status="tense",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Border patrols",
                "2023-12: Ladakh standoff continuation",
                "2023-10: Trade imbalance concerns"
            ],
            relationship_score=-0.32,
            territorial_disputes=["Aksai Chin", "Arunachal Pradesh"]
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Australia",
            status="improving",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-01: Trade restrictions lifted",
                "2023-11: Prime Minister visit to China",
                "2023-10: Wine tariffs removed"
            ],
            relationship_score=0.12,
            previous_sanctions=True
        ),
        
        # Russia Relations
        DiplomaticRelationship(
            nation_a="Russia",
            nation_b="Ukraine",
            status="hostile",
            embassy_present=False,
            ambassador_level="none",
            recent_incidents=[
                "2024-03: Ongoing military operations",
                "2024-02: Infrastructure attacks",
                "2024-01: Drone strikes"
            ],
            relationship_score=-0.95,
            territorial_disputes=["Crimea", "Donbas", "Zaporizhzhia", "Kherson"],
            active_conflict=True
        ),
        DiplomaticRelationship(
            nation_a="Russia",
            nation_b="China",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Joint military exercises",
                "2024-01: Pipeline expansion",
                "2023-12: Strategic partnership deepening"
            ],
            relationship_score=0.65,
            strategic_partnership=True
        ),
        
        # India Relations
        DiplomaticRelationship(
            nation_a="India",
            nation_b="Pakistan",
            status="hostile",
            embassy_present=True,
            ambassador_level="high commissioner",
            recent_incidents=[
                "2024-02: Kashmir ceasefire violations",
                "2024-01: Cross-border tensions",
                "2023-12: Terrorism accusations"
            ],
            relationship_score=-0.68,
            territorial_disputes=["Kashmir"],
            nuclear_powers=True
        ),
        
        # Middle East
        DiplomaticRelationship(
            nation_a="Israel",
            nation_b="Iran",
            status="hostile",
            embassy_present=False,
            ambassador_level="none",
            recent_incidents=[
                "2024-03: Proxy conflicts",
                "2024-02: Nuclear program concerns",
                "2024-01: Shadow war continues"
            ],
            relationship_score=-0.90,
            proxy_conflicts=["Syria", "Lebanon", "Yemen"]
        ),
        
        # European Relations
        DiplomaticRelationship(
            nation_a="United Kingdom",
            nation_b="France",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Defense cooperation",
                "2024-01: Channel migrant agreement",
                "2023-12: Post-Brexit negotiations"
            ],
            relationship_score=0.78,
            military_alliances=["NATO", "Joint Expeditionary Force"]
        ),
        
        # Additional Major Power Relations
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="India",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Defense technology sharing",
                "2024-01: Quad summit",
                "2023-11: Semiconductor supply chain agreement"
            ],
            relationship_score=0.68,
            strategic_partnership=True,
            military_alliances=["Quad"]
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="South Korea",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Joint military exercises",
                "2024-01: Chip cooperation",
                "2023-12: Extended deterrence talks"
            ],
            relationship_score=0.88,
            military_alliances=["US-South Korea Mutual Defense Treaty"]
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="Japan",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-03: Defense technology cooperation",
                "2024-01: 2+2 talks",
                "2023-11: Semiconductor alliance"
            ],
            relationship_score=0.92,
            military_alliances=["US-Japan Security Treaty"]
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="Australia",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: AUKUS nuclear submarine progress",
                "2024-01: Joint Indo-Pacific strategy",
                "2023-12: Defense industrial cooperation"
            ],
            relationship_score=0.90,
            military_alliances=["ANZUS", "AUKUS", "Quad"]
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="United Kingdom",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: AUKUS cooperation",
                "2024-01: Intelligence sharing expansion",
                "2023-12: Trade negotiations"
            ],
            relationship_score=0.95,
            military_alliances=["NATO", "AUKUS", "Five Eyes"],
            special_relationship=True
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="Germany",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-01: Ukraine support coordination",
                "2023-12: Nord Stream discussions",
                "2023-11: Trade talks"
            ],
            relationship_score=0.72,
            military_alliances=["NATO"]
        ),
        DiplomaticRelationship(
            nation_a="United States",
            nation_b="France",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: NATO coordination",
                "2024-01: Indo-Pacific strategy alignment",
                "2023-10: AUKUS tensions resolved"
            ],
            relationship_score=0.68,
            military_alliances=["NATO"]
        ),
        
        # Russia Additional Relations
        DiplomaticRelationship(
            nation_a="Russia",
            nation_b="India",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Defense cooperation continued",
                "2024-01: Energy deals",
                "2023-12: BRICS+ coordination"
            ],
            relationship_score=0.58,
            strategic_partnership=True,
            military_cooperation=True
        ),
        DiplomaticRelationship(
            nation_a="Russia",
            nation_b="Turkey",
            status="neutral",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Syria coordination",
                "2024-01: Black Sea grain deal negotiations",
                "2023-11: S-400 missile system tensions"
            ],
            relationship_score=0.15,
            complex_dynamics=True
        ),
        DiplomaticRelationship(
            nation_a="Russia",
            nation_b="Iran",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Military cooperation",
                "2024-01: Drone sales to Russia",
                "2023-12: Syria coordination"
            ],
            relationship_score=0.62,
            strategic_partnership=True
        ),
        DiplomaticRelationship(
            nation_a="Russia",
            nation_b="Belarus",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Union State integration",
                "2024-01: Military cooperation",
                "2023-12: Economic integration"
            ],
            relationship_score=0.85,
            military_alliances=["CSTO", "Union State"]
        ),
        
        # China Additional Relations
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Russia",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-03: Joint military exercises",
                "2024-02: Energy pipeline expansion",
                "2024-01: Strategic partnership deepening"
            ],
            relationship_score=0.65,
            strategic_partnership=True,
            alignment=["anti_western_hegemony"]
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="North Korea",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Trade support",
                "2024-01: Diplomatic backing at UN",
                "2023-12: Border cooperation"
            ],
            relationship_score=0.58,
            strategic_buffer=True
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Pakistan",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: CPEC expansion",
                "2024-01: Military cooperation",
                "2023-12: Belt and Road progress"
            ],
            relationship_score=0.82,
            strategic_partnership=True,
            economic_projects=["China-Pakistan Economic Corridor"]
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Saudi Arabia",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Petroyuan expansion",
                "2024-01: Belt and Road cooperation",
                "2023-12: Iran-Saudi mediation"
            ],
            relationship_score=0.62,
            energy_partnership=True
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Iran",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: 25-year cooperation pact progress",
                "2024-01: Energy deals",
                "2023-12: Military cooperation"
            ],
            relationship_score=0.68,
            strategic_partnership=True
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="Brazil",
            status="friendly",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: BRICS+ expansion",
                "2024-01: Trade in local currencies",
                "2023-12: Agricultural cooperation"
            ],
            relationship_score=0.58,
            economic_partnership=True
        ),
        DiplomaticRelationship(
            nation_a="China",
            nation_b="South Korea",
            status="neutral",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: THAAD system tensions",
                "2024-01: Trade discussions",
                "2023-11: North Korea coordination lacking"
            ],
            relationship_score=0.08,
            economic_ties_strong=True,
            security_tensions=True
        ),
        
        # Middle East Relations
        DiplomaticRelationship(
            nation_a="Saudi Arabia",
            nation_b="Iran",
            status="improving",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Normalization progress",
                "2024-01: Trade discussions",
                "2023-03: China-brokered rapprochement"
            ],
            relationship_score=0.22,
            historic_rivalry=True,
            proxy_conflicts=["Yemen"]
        ),
        DiplomaticRelationship(
            nation_a="Israel",
            nation_b="Saudi Arabia",
            status="neutral",
            embassy_present=False,
            ambassador_level="none",
            recent_incidents=[
                "2024-01: Normalization talks stalled",
                "2023-11: Security cooperation (unofficial)",
                "2023-10: Gaza war impact"
            ],
            relationship_score=0.15,
            informal_cooperation=True,
            shared_threat_perception=["Iran"]
        ),
        DiplomaticRelationship(
            nation_a="Turkey",
            nation_b="Israel",
            status="tense",
            embassy_present=True,
            ambassador_level="chargé d'affaires",
            recent_incidents=[
                "2024-02: Gaza humanitarian rhetoric",
                "2024-01: Trade continued despite tensions",
                "2023-11: East Mediterranean disputes"
            ],
            relationship_score=-0.35,
            trade_continues=True
        ),
        
        # Indo-Pacific Additional
        DiplomaticRelationship(
            nation_a="Japan",
            nation_b="South Korea",
            status="improving",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Security cooperation",
                "2024-01: Historical reconciliation efforts",
                "2023-12: US trilateral coordination"
            ],
            relationship_score=0.35,
            historic_tensions=True,
            shared_threat_perception=["China", "North Korea"]
        ),
        DiplomaticRelationship(
            nation_a="Japan",
            nation_b="Australia",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Defense agreement expansion",
                "2024-01: Quad coordination",
                "2023-12: Critical minerals partnership"
            ],
            relationship_score=0.82,
            military_alliances=["Quad"],
            security_cooperation=True
        ),
        DiplomaticRelationship(
            nation_a="India",
            nation_b="Australia",
            status="friendly",
            embassy_present=True,
            ambassador_level="high commissioner",
            recent_incidents=[
                "2024-02: Quad summit",
                "2024-01: Critical minerals agreement",
                "2023-12: Defense cooperation"
            ],
            relationship_score=0.72,
            military_alliances=["Quad"]
        ),
        
        # Southeast Asia
        DiplomaticRelationship(
            nation_a="Vietnam",
            nation_b="China",
            status="tense",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: South China Sea patrols",
                "2024-01: Maritime disputes",
                "2023-12: Economic ties continue"
            ],
            relationship_score=-0.18,
            territorial_disputes=["South China Sea", "Paracel Islands"],
            economic_interdependence=True
        ),
        DiplomaticRelationship(
            nation_a="Philippines",
            nation_b="China",
            status="tense",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-03: Second Thomas Shoal incident",
                "2024-02: Coast guard confrontations",
                "2024-01: South China Sea tensions"
            ],
            relationship_score=-0.32,
            territorial_disputes=["South China Sea", "Scarborough Shoal"]
        ),
        
        # European Internal
        DiplomaticRelationship(
            nation_a="Germany",
            nation_b="France",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: EU leadership coordination",
                "2024-01: Defense industrial cooperation",
                "2023-12: Energy crisis management"
            ],
            relationship_score=0.88,
            eu_core=True,
            military_alliances=["NATO", "EU"]
        ),
        DiplomaticRelationship(
            nation_a="Poland",
            nation_b="Ukraine",
            status="allied",
            embassy_present=True,
            ambassador_level="ambassador",
            recent_incidents=[
                "2024-02: Military aid continued",
                "2024-01: Border cooperation",
                "2023-12: Refugee support"
            ],
            relationship_score=0.85,
            strong_support=True
        ),
    ]
    
    return diplomatic_data


def load_active_conflicts() -> List[ConflictRelationship]:
    """
    Load ongoing armed conflicts (2024).
    
    Source: UCDP, ACLED, news reports
    """
    conflicts = [
        # Russia-Ukraine War
        ConflictRelationship(
            aggressor="Russia",
            defender="Ukraine",
            conflict_type="territorial",
            start_date=datetime(2022, 2, 24),
            casualties=500_000,  # Estimated total (both sides)
            intensity_level=0.85,
            active=True,
            territorial_disputes=["Crimea", "Donetsk", "Luhansk", "Zaporizhzhia", "Kherson"],
            international_involvement=["NATO support to Ukraine", "Western sanctions on Russia"],
            ceasefire_attempts=3,
            peace_talks_status="stalled"
        ),
        
        # Israel-Hamas War (2023-)
        ConflictRelationship(
            aggressor="Hamas",
            defender="Israel",
            conflict_type="asymmetric",
            start_date=datetime(2023, 10, 7),
            casualties=45_000,
            intensity_level=0.78,
            active=True,
            territorial_disputes=["Gaza", "West Bank"],
            international_involvement=["US support to Israel", "Regional tensions"],
            humanitarian_crisis=True
        ),
        
        # Myanmar Civil War
        ConflictRelationship(
            aggressor="Military Junta",
            defender="Resistance Forces",
            conflict_type="civil_war",
            start_date=datetime(2021, 2, 1),
            casualties=35_000,
            intensity_level=0.72,
            active=True,
            internally_displaced=1_500_000
        ),
        
        # Sudan Civil War
        ConflictRelationship(
            aggressor="RSF",
            defender="Sudanese Armed Forces",
            conflict_type="civil_war",
            start_date=datetime(2023, 4, 15),
            casualties=20_000,
            intensity_level=0.68,
            active=True,
            humanitarian_crisis=True,
            internally_displaced=7_000_000
        ),
        
        # Yemen Civil War (ongoing but lower intensity)
        ConflictRelationship(
            aggressor="Houthi Rebels",
            defender="Yemeni Government",
            conflict_type="civil_war",
            start_date=datetime(2014, 9, 21),
            casualties=377_000,
            intensity_level=0.45,
            active=True,
            international_involvement=["Saudi-led coalition"],
            humanitarian_crisis=True
        ),
        
        # Syria Civil War (lower intensity, Assad control)
        ConflictRelationship(
            aggressor="Syrian Government",
            defender="Opposition Forces",
            conflict_type="civil_war",
            start_date=datetime(2011, 3, 15),
            casualties=606_000,
            intensity_level=0.28,
            active=True,
            territorial_disputes=["Idlib", "Northeast Syria"],
            international_involvement=["Russia, Iran support Assad", "US, Turkey in northeast"],
            notes="Assad controls 70% of territory, conflict largely frozen"
        ),
        
        # Afghanistan (Taliban insurgency continues)
        ConflictRelationship(
            aggressor="Islamic State Khorasan",
            defender="Taliban Government",
            conflict_type="insurgency",
            start_date=datetime(2021, 8, 15),
            casualties=3_500,
            intensity_level=0.35,
            active=True,
            notes="ISIS-K attacks continue against Taliban"
        ),
        
        # Ethiopia (Tigray aftermath, sporadic fighting)
        ConflictRelationship(
            aggressor="Ethiopian Government",
            defender="Tigray Forces",
            conflict_type="ethnic_conflict",
            start_date=datetime(2020, 11, 3),
            casualties=600_000,
            intensity_level=0.12,
            active=False,
            ceasefire_date=datetime(2022, 11, 2),
            notes="Ceasefire holding, but tensions remain"
        ),
        
        # FROZEN & HISTORICAL CONFLICTS (for modeling scenarios)
        
        # Taiwan Strait Crisis (frozen conflict)
        ConflictRelationship(
            aggressor="China",
            defender="Taiwan",
            conflict_type="frozen_territorial",
            start_date=datetime(1949, 12, 7),
            casualties=0,  # No active combat since 1958
            intensity_level=0.05,
            active=False,
            frozen=True,
            risk_of_escalation=0.88,
            territorial_disputes=["Taiwan sovereignty"],
            international_involvement=["US security commitment (unofficial)", "Strategic ambiguity"],
            notes="1996 crisis, ongoing military tensions, highest risk flashpoint"
        ),
        
        # Kashmir Conflict (India-Pakistan frozen)
        ConflictRelationship(
            aggressor="India/Pakistan",
            defender="India/Pakistan",
            conflict_type="frozen_territorial",
            start_date=datetime(1947, 10, 22),
            casualties=70_000,  # Since 1989 insurgency
            intensity_level=0.18,
            active=True,
            frozen=True,
            territorial_disputes=["Kashmir", "Jammu", "Ladakh"],
            ceasefire_attempts=12,
            nuclear_risk=True,
            notes="Line of Control disputes, regular ceasefire violations"
        ),
        
        # Nagorno-Karabakh (Azerbaijan victory, 2020-2023)
        ConflictRelationship(
            aggressor="Azerbaijan",
            defender="Armenia",
            conflict_type="frozen_territorial",
            start_date=datetime(1988, 2, 20),
            casualties=38_000,
            intensity_level=0.02,
            active=False,
            frozen=True,
            territorial_disputes=["Nagorno-Karabakh (now Azerbaijan-controlled)"],
            international_involvement=["Russia peacekeeping (ended)", "Turkey support to Azerbaijan"],
            notes="2023 Azerbaijan offensive ended Armenian control"
        ),
        
        # Crimea Annexation (frozen)
        ConflictRelationship(
            aggressor="Russia",
            defender="Ukraine",
            conflict_type="frozen_territorial",
            start_date=datetime(2014, 2, 20),
            casualties=13_000,  # Donbas 2014-2022
            intensity_level=0.08,
            active=True,
            frozen=True,
            territorial_disputes=["Crimea"],
            international_involvement=["Western sanctions", "UN resolutions condemning annexation"],
            notes="Russia annexed 2014, broad non-recognition continues"
        ),
        
        # Georgia-Russia (2008 war, frozen)
        ConflictRelationship(
            aggressor="Russia",
            defender="Georgia",
            conflict_type="frozen_territorial",
            start_date=datetime(2008, 8, 7),
            casualties=850,
            intensity_level=0.05,
            active=False,
            frozen=True,
            territorial_disputes=["South Ossetia", "Abkhazia"],
            ceasefire_date=datetime(2008, 8, 12),
            notes="Russia recognizes breakaway regions, Georgia does not"
        ),
        
        # Korean War (armistice, no peace treaty)
        ConflictRelationship(
            aggressor="North Korea",
            defender="South Korea",
            conflict_type="frozen_territorial",
            start_date=datetime(1950, 6, 25),
            casualties=3_000_000,
            intensity_level=0.0,
            active=False,
            frozen=True,
            armistice_date=datetime(1953, 7, 27),
            notes="Armistice only, no peace treaty, DMZ incidents continue"
        ),
        
        # Falklands War (historical, resolved)
        ConflictRelationship(
            aggressor="Argentina",
            defender="United Kingdom",
            conflict_type="historical_territorial",
            start_date=datetime(1982, 4, 2),
            end_date=datetime(1982, 6, 14),
            casualties=907,
            intensity_level=0.0,
            active=False,
            frozen=False,
            territorial_disputes=["Falkland Islands (UK control)"],
            notes="Argentina claims continue, UK maintains control"
        ),
        
        # Libya Civil War (frozen, fragmented control)
        ConflictRelationship(
            aggressor="Multiple Factions",
            defender="Multiple Factions",
            conflict_type="civil_war",
            start_date=datetime(2014, 5, 16),
            casualties=12_000,
            intensity_level=0.15,
            active=True,
            frozen=True,
            territorial_disputes=["East vs West control"],
            international_involvement=["UN-backed government", "Turkey, Russia proxies"],
            notes="2020 ceasefire largely holds, elections stalled"
        ),
    ]
    
    return conflicts


def load_strategic_dependencies() -> List[DependencyRelationship]:
    """
    Load critical strategic dependencies.
    
    Focus on: semiconductors, rare earths, energy, critical minerals.
    """
    dependencies = [
        # Semiconductor Dependencies
        DependencyRelationship(
            dependent="United States",
            provider="Taiwan",
            resource="advanced_semiconductors",
            dependency_level=0.92,
            substitutability=0.15,  # Intel/Samsung far behind TSMC
            strategic_importance=1.0,
            annual_import_value=75_000_000_000,
            percentage_of_total_imports=0.68,
            alternative_sources=["South Korea", "United States"],
            time_to_substitute_years=3.5
        ),
        DependencyRelationship(
            dependent="China",
            provider="Taiwan",
            resource="advanced_semiconductors",
            dependency_level=0.78,
            substitutability=0.25,
            strategic_importance=0.95,
            annual_import_value=95_000_000_000,
            percentage_of_total_imports=0.55
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="Taiwan",
            resource="advanced_semiconductors",
            dependency_level=0.85,
            substitutability=0.18,
            strategic_importance=0.90,
            annual_import_value=45_000_000_000,
            percentage_of_total_imports=0.62
        ),
        
        # Rare Earth Dependencies
        DependencyRelationship(
            dependent="United States",
            provider="China",
            resource="rare_earth_elements",
            dependency_level=0.80,
            substitutability=0.35,
            strategic_importance=0.90,
            annual_import_value=12_000_000_000,
            percentage_of_total_imports=0.74,
            alternative_sources=["Australia", "Vietnam"],
            time_to_substitute_years=2.0
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="China",
            resource="rare_earth_elements",
            dependency_level=0.88,
            substitutability=0.28,
            strategic_importance=0.85,
            annual_import_value=8_000_000_000,
            percentage_of_total_imports=0.82
        ),
        
        # Energy Dependencies
        DependencyRelationship(
            dependent="Europe",
            provider="Russia",
            resource="natural_gas",
            dependency_level=0.45,  # Reduced after 2022
            substitutability=0.55,
            strategic_importance=0.85,
            annual_import_value=35_000_000_000,  # Down from $150B pre-2022
            percentage_of_total_imports=0.25,  # Down from 0.65
            alternative_sources=["Norway", "United States", "Qatar"]
        ),
        DependencyRelationship(
            dependent="China",
            provider="Saudi Arabia",
            resource="petroleum",
            dependency_level=0.68,
            substitutability=0.62,
            strategic_importance=0.92,
            annual_import_value=52_000_000_000,
            percentage_of_total_imports=0.28,
            alternative_sources=["Russia", "Iran", "Iraq"]
        ),
        DependencyRelationship(
            dependent="Japan",
            provider="Middle East",
            resource="petroleum",
            dependency_level=0.88,
            substitutability=0.48,
            strategic_importance=0.95,
            percentage_of_total_imports=0.85
        ),
        
        # Critical Minerals
        DependencyRelationship(
            dependent="United States",
            provider="China",
            resource="lithium_batteries",
            dependency_level=0.72,
            substitutability=0.42,
            strategic_importance=0.88,
            annual_import_value=18_000_000_000,
            alternative_sources=["South Korea", "Australia"]
        ),
        DependencyRelationship(
            dependent="China",
            provider="Australia",
            resource="iron_ore",
            dependency_level=0.65,
            substitutability=0.58,
            strategic_importance=0.82,
            annual_import_value=45_000_000_000,
            percentage_of_total_imports=0.58
        ),
        
        # Additional Energy Dependencies
        Dependency Relationship(
            dependent="South Korea",
            provider="Middle East",
            resource="petroleum",
            dependency_level=0.82,
            substitutability=0.52,
            strategic_importance=0.92,
            percentage_of_total_imports=0.78,
            alternative_sources=["United States", "Russia"]
        ),
        DependencyRelationship(
            dependent="India",
            provider="Middle East",
            resource="petroleum",
            dependency_level=0.75,
            substitutability=0.58,
            strategic_importance=0.88,
            percentage_of_total_imports=0.68,
            alternative_sources=["Russia", "Venezuela"]
        ),
        
        # Cobalt (EV Batteries)
        DependencyRelationship(
            dependent="China",
            provider="Democratic Republic of Congo",
            resource="cobalt",
            dependency_level=0.72,
            substitutability=0.25,
            strategic_importance=0.95,
            annual_import_value=8_500_000_000,
            percentage_of_total_imports=0.70,
            alternative_sources=["Australia", "Cuba"],
            notes="DRC supplies 70% of global cobalt; China controls 80% of processing"
        ),
        DependencyRelationship(
            dependent="United States",
            provider="Democratic Republic of Congo",
            resource="cobalt",
            dependency_level=0.68,
            substitutability=0.32,
            strategic_importance=0.92,
            annual_import_value=2_200_000_000,
            alternative_sources=["Australia", "Canada"]
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="Democratic Republic of Congo",
            resource="cobalt",
            dependency_level=0.75,
            substitutability=0.28,
            strategic_importance=0.93,
            annual_import_value=3_800_000_000,
            alternative_sources=["Finland", "Australia"]
        ),
        
        # Uranium (Nuclear Energy)
        DependencyRelationship(
            dependent="United States",
            provider="Kazakhstan",
            resource="uranium",
            dependency_level=0.45,
            substitutability=0.62,
            strategic_importance=0.85,
            percentage_of_total_imports=0.40,
            alternative_sources=["Canada", "Australia", "Namibia"],
            notes="Kazakhstan produces 40% of global uranium"
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="Kazakhstan",
            resource="uranium",
            dependency_level=0.52,
            substitutability=0.55,
            strategic_importance=0.88,
            percentage_of_total_imports=0.48,
            alternative_sources=["Canada", "Australia", "Niger"]
        ),
        DependencyRelationship(
            dependent="China",
            provider="Kazakhstan",
            resource="uranium",
            dependency_level=0.48,
            substitutability=0.58,
            strategic_importance=0.82,
            alternative_sources=["Australia", "Canada"]
        ),
        
        # Nickel (EV Batteries)
        DependencyRelationship(
            dependent="China",
            provider="Indonesia",
            resource="nickel",
            dependency_level=0.68,
            substitutability=0.45,
            strategic_importance=0.90,
            annual_import_value=12_000_000_000,
            percentage_of_total_imports=0.58,
            alternative_sources=["Philippines", "Russia"],
            notes="Indonesia produces 48% of global nickel"
        ),
        DependencyRelationship(
            dependent="United States",
            provider="Indonesia",
            resource="nickel",
            dependency_level=0.58,
            substitutability=0.52,
            strategic_importance=0.88,
            annual_import_value=4_500_000_000,
            alternative_sources=["Canada", "Australia"]
        ),
        
        # Palladium (Catalytic Converters)
        DependencyRelationship(
            dependent="United States",
            provider="Russia",
            resource="palladium",
            dependency_level=0.42,
            substitutability=0.55,
            strategic_importance=0.78,
            annual_import_value=1_800_000_000,
            percentage_of_total_imports=0.40,
            alternative_sources=["South Africa", "Canada"],
            notes="Russia supplies 40% of global palladium"
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="Russia",
            resource="palladium",
            dependency_level=0.48,
            substitutability=0.48,
            strategic_importance=0.82,
            annual_import_value=2_400_000_000,
            alternative_sources=["South Africa"]
        ),
        
        # Grain (Food Security)
        DependencyRelationship(
            dependent="Egypt",
            provider="Russia",
            resource="wheat",
            dependency_level=0.72,
            substitutability=0.48,
            strategic_importance=0.95,
            annual_import_value=3_500_000_000,
            percentage_of_total_imports=0.60,
            alternative_sources=["Ukraine", "France", "United States"],
            notes="Egypt imports 80% of wheat consumption"
        ),
        DependencyRelationship(
            dependent="Egypt",
            provider="Ukraine",
            resource="wheat",
            dependency_level=0.68,
            substitutability=0.52,
            strategic_importance=0.92,
            annual_import_value=2_800_000_000,
            alternative_sources=["Russia", "France"]
        ),
        DependencyRelationship(
            dependent="Turkey",
            provider="Russia",
            resource="wheat",
            dependency_level=0.58,
            substitutability=0.62,
            strategic_importance=0.85,
            annual_import_value=2_200_000_000,
            alternative_sources=["Ukraine", "Kazakhstan"]
        ),
        
        # Medical Supplies
        DependencyRelationship(
            dependent="United States",
            provider="China",
            resource="antibiotics",
            dependency_level=0.78,
            substitutability=0.38,
            strategic_importance=0.88,
            annual_import_value=8_000_000_000,
            percentage_of_total_imports=0.82,
            alternative_sources=["India", "Europe"],
            notes="China produces 90% of US antibiotic active ingredients"
        ),
        DependencyRelationship(
            dependent="United States",
            provider="China",
            resource="personal_protective_equipment",
            dependency_level=0.72,
            substitutability=0.55,
            strategic_importance=0.82,
            annual_import_value=6_500_000_000,
            alternative_sources=["Mexico", "Vietnam"],
            notes="COVID-19 exposed critical dependency"
        ),
        
        # Copper (Infrastructure)
        DependencyRelationship(
            dependent="China",
            provider="Chile",
            resource="copper",
            dependency_level=0.62,
            substitutability=0.65,
            strategic_importance=0.88,
            annual_import_value=15_000_000_000,
            percentage_of_total_imports=0.45,
            alternative_sources=["Peru", "Democratic Republic of Congo"],
            notes="Chile produces 28% of global copper"
        ),
        DependencyRelationship(
            dependent="United States",
            provider="Chile",
            resource="copper",
            dependency_level=0.48,
            substitutability=0.72,
            strategic_importance=0.82,
            annual_import_value=5_500_000_000,
            alternative_sources=["Peru", "Mexico"]
        ),
        
        # Graphite (Battery Anodes)
        DependencyRelationship(
            dependent="United States",
            provider="China",
            resource="graphite",
            dependency_level=0.85,
            substitutability=0.22,
            strategic_importance=0.92,
            annual_import_value=3_200_000_000,
            percentage_of_total_imports=0.78,
            alternative_sources=["Mozambique", "Madagascar"],
            notes="China processes 80% of graphite for batteries"
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="China",
            resource="graphite",
            dependency_level=0.88,
            substitutability=0.18,
            strategic_importance=0.90,
            annual_import_value=2_800_000_000,
            alternative_sources=["Norway", "Mozambique"]
        ),
        
        # Magnesium (Aluminum Alloys)
        DependencyRelationship(
            dependent="United States",
            provider="China",
            resource="magnesium",
            dependency_level=0.82,
            substitutability=0.28,
            strategic_importance=0.85,
            annual_import_value=1_500_000_000,
            percentage_of_total_imports=0.85,
            alternative_sources=["Russia", "Israel"],
            notes="China produces 87% of global magnesium"
        ),
        DependencyRelationship(
            dependent="Europe",
            provider="China",
            resource="magnesium",
            dependency_level=0.90,
            substitutability=0.22,
            strategic_importance=0.88,
            annual_import_value=1_200_000_000,
            alternative_sources=["Russia", "Kazakhstan"],
            notes="2021 supply crisis halted automotive production"
        ),
        
        # Helium (Semiconductors, MRI)
        DependencyRelationship(
            dependent="United States",
            provider="Qatar",
            resource="helium",
            dependency_level=0.52,
            substitutability=0.48,
            strategic_importance=0.78,
            annual_import_value=450_000_000,
            alternative_sources=["Algeria", "Russia"],
            notes="Qatar supplies 30% of global helium"
        ),
    ]
    
    return dependencies


def load_critical_chokepoints() -> List[ChokePointRelationship]:
    """
    Load critical maritime chokepoints, canals, straits, and strategic ports.
    
    These are geographic vulnerabilities in global trade and energy flows.
    Disruption can trigger cascading economic and security crises.
    
    Data sources: EIA, IEA, World Shipping Council, maritime security reports
    """
    chokepoints = [
        # ============================================
        # CRITICAL STRAITS (Oil & Trade Chokepoints)
        # ============================================
        
        ChokePointRelationship(
            name="Strait of Hormuz",
            type="strait",
            controller="Iran",
            location="Between Iran and Oman/UAE, Persian Gulf exit",
            daily_oil_flow_bbl=21_000_000,  # 21 million barrels/day
            annual_trade_volume_usd=1_200_000_000_000,  # $1.2 trillion (oil + LNG)
            percentage_global_oil=0.21,  # 21% of global oil
            percentage_global_trade=0.03,  # 3% of global trade (mostly oil/LNG)
            dependent_nations=[
                "China", "Japan", "South Korea", "India", "United States",
                "Saudi Arabia", "UAE", "Kuwait", "Iraq", "Qatar"
            ],
            primary_commodities=["crude_oil", "LNG", "refined_petroleum"],
            vulnerability_score=0.95,  # HIGHEST RISK
            military_presence=["United States", "Iran", "United Kingdom", "France"],
            threat_actors=["Iran", "Houthi Rebels (Yemen)", "Islamic Revolutionary Guard Corps"],
            has_alternative=True,
            alternative_routes=["Cape of Good Hope (Africa circumnavigation)"],
            alternative_cost_multiplier=2.5,  # 2.5x shipping costs
            alternative_time_days=14,  # Extra 2 weeks via Cape of Good Hope
            strategic_importance=1.0,  # CRITICAL - highest importance
            economic_impact_if_blocked="Catastrophic: Global oil crisis, 21% supply gone, prices surge 200-400%, $5T global GDP impact",
            past_disruptions=[
                "1980-88: Iran-Iraq War tanker attacks",
                "1984: Tanker War",
                "2019: Tanker attacks attributed to Iran",
                "2024: Houthi Red Sea attacks increase Hormuz risk"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Strait of Malacca",
            type="strait",
            controller="Shared: Malaysia, Singapore, Indonesia",
            location="Between Sumatra and Malay Peninsula",
            daily_oil_flow_bbl=16_000_000,  # 16 million bbl/day
            annual_trade_volume_usd=3_500_000_000_000,  # $3.5 trillion
            percentage_global_oil=0.16,  # 16% of oil trade
            percentage_global_trade=0.25,  # 25% of ALL global trade
            dependent_nations=[
                "China", "Japan", "South Korea", "Taiwan", "Australia",
                "India", "Thailand", "Philippines", "Vietnam"
            ],
            primary_commodities=["crude_oil", "LNG", "electronics", "machinery", "containers"],
            vulnerability_score=0.88,  # VERY HIGH RISK
            military_presence=["United States", "China", "India", "Singapore", "Malaysia"],
            threat_actors=["Pirates", "Terrorism", "China (potential blockade)"],
            has_alternative=True,
            alternative_routes=["Sunda Strait", "Lombok Strait", "South Pacific route"],
            alternative_cost_multiplier=1.8,
            alternative_time_days=3,  # Extra 3 days
            strategic_importance=0.98,  # CRITICAL
            economic_impact_if_blocked="Catastrophic: China energy crisis (68% oil via Malacca), Japan 88% oil cut, 25% global trade disrupted",
            past_disruptions=[
                "Piracy (2000-2010 peak)",
                "2004: Tsunami impact",
                "2021: Ever Given echo (Suez) raised Malacca risk awareness"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Bab el-Mandeb Strait",
            type="strait",
            controller="Shared: Yemen, Djibouti, Eritrea",
            location="Between Yemen and Djibouti/Eritrea, Red Sea entrance",
            daily_oil_flow_bbl=6_200_000,  # 6.2 million bbl/day
            annual_trade_volume_usd=700_000_000_000,  # $700 billion
            percentage_global_oil=0.06,  # 6% of oil
            percentage_global_trade=0.09,  # 9% of global trade (Europe-Asia route)
            dependent_nations=[
                "Saudi Arabia", "Egypt", "Europe", "Israel", "Jordan",
                "China", "India", "United States"
            ],
            primary_commodities=["crude_oil", "refined_petroleum", "containers", "LNG"],
            vulnerability_score=0.92,  # VERY HIGH RISK (Houthi attacks 2023-24)
            military_presence=["United States", "France", "China", "Japan", "Djibouti"],
            threat_actors=["Houthi Rebels", "Al-Shabaab", "Pirates", "Iran (proxy)"],
            has_alternative=True,
            alternative_routes=["Cape of Good Hope (full Africa circumnavigation)"],
            alternative_cost_multiplier=2.2,
            alternative_time_days=10,  # Extra 10 days
            strategic_importance=0.88,
            economic_impact_if_blocked="Severe: Europe-Asia trade disrupted (9%), Suez Canal bypassed, oil prices surge 30-50%, shipping costs triple",
            past_disruptions=[
                "2023-2024: Houthi attacks on commercial shipping (Gaza War spillover)",
                "2024-02: US-UK Operation Prosperity Guardian",
                "Ongoing: Houthi missile/drone attacks force reroutes"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Turkish Straits (Bosphorus & Dardanelles)",
            type="strait",
            controller="Turkey",
            location="Istanbul Bosphorus + Dardanelles, connects Black Sea to Mediterranean",
            daily_oil_flow_bbl=2_800_000,  # 2.8 million bbl/day (Russian oil/gas)
            annual_trade_volume_usd=400_000_000_000,  # $400 billion
            percentage_global_oil=0.03,  # 3% of oil
            percentage_global_trade=0.02,  # 2% of global trade
            dependent_nations=[
                "Russia", "Ukraine", "Romania", "Bulgaria", "Georgia",
                "Azerbaijan", "Kazakhstan", "Turkey"
            ],
            primary_commodities=["crude_oil", "grain", "steel", "coal", "LNG"],
            vulnerability_score=0.75,
            military_presence=["Turkey", "Russia", "NATO (indirect)"],
            threat_actors=["Russia (could be denied access)", "Naval conflict spillover"],
            has_alternative=False,  # NO alternative for Black Sea nations
            alternative_routes=[],
            alternative_cost_multiplier=999.0,  # Landlocked if blocked
            alternative_time_days=999,
            strategic_importance=0.85,
            economic_impact_if_blocked="Severe: Russia/Ukraine exports blocked, grain crisis (wheat), energy embargo on Russia effective, Black Sea nations isolated",
            past_disruptions=[
                "2022: Montreux Convention restrictions during Ukraine War",
                "2022: Turkey blocked NATO warship transit",
                "Historical: Multiple closures during wars"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Strait of Gibraltar",
            type="strait",
            controller="Shared: Spain, United Kingdom (Gibraltar), Morocco",
            location="Between Spain and Morocco, Mediterranean entrance",
            daily_oil_flow_bbl=0,  # Minimal oil (mostly containers)
            annual_trade_volume_usd=450_000_000_000,  # $450 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.03,  # 3% of global trade
            dependent_nations=[
                "Spain", "Italy", "France", "Greece", "Turkey",
                "Israel", "Egypt", "Algeria", "Morocco"
            ],
            primary_commodities=["containers", "vehicles", "electronics", "food"],
            vulnerability_score=0.35,  # LOW RISK (stable region)
            military_presence=["Spain", "United Kingdom", "NATO", "Morocco"],
            threat_actors=["Terrorism (low probability)", "Migration tensions"],
            has_alternative=True,
            alternative_routes=["Overland Europe", "Through Suez (reverse)"],
            alternative_cost_multiplier=1.2,
            alternative_time_days=5,
            strategic_importance=0.65,
            economic_impact_if_blocked="Moderate: Mediterranean isolated from Atlantic, Europe intra-regional trade disrupted, North Africa import crisis",
            past_disruptions=[
                "Historical: WWII blockades",
                "Stable since 1945 (NATO control)"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="English Channel",
            type="strait",
            controller="Shared: United Kingdom, France",
            location="Between UK and France, North Sea to Atlantic",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=1_000_000_000_000,  # $1 trillion (busiest shipping lane)
            percentage_global_oil=0.0,
            percentage_global_trade=0.07,  # 7% of global trade
            dependent_nations=[
                "United Kingdom", "France", "Netherlands", "Belgium",
                "Germany", "Scandinavia", "Ireland"
            ],
            primary_commodities=["containers", "vehicles", "machinery", "food", "energy"],
            vulnerability_score=0.25,  # LOW RISK (NATO/stable)
            military_presence=["United Kingdom", "France", "NATO"],
            threat_actors=["None (stable, NATO control)"],
            has_alternative=True,
            alternative_routes=["North Sea route (Scotland)", "Land routes"],
            alternative_cost_multiplier=1.1,
            alternative_time_days=1,
            strategic_importance=0.75,
            economic_impact_if_blocked="Moderate-Severe: UK isolated, Europe trade disrupted, 7% global trade rerouted",
            past_disruptions=[
                "WWII: Battle of the Atlantic",
                "Brexit: Port congestion 2021",
                "Stable shipping since 1945"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Denmark Strait",
            type="strait",
            controller="Denmark",
            location="Between Denmark and Sweden, Baltic Sea exit",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=200_000_000_000,  # $200 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.01,
            dependent_nations=[
                "Sweden", "Finland", "Estonia", "Latvia", "Lithuania",
                "Poland", "Germany", "Denmark"
            ],
            primary_commodities=["containers", "vehicles", "machinery", "timber", "grain"],
            vulnerability_score=0.40,  # MODERATE (Russia proximity)
            military_presence=["Denmark", "Sweden", "NATO", "Russia (Kaliningrad)"],
            threat_actors=["Russia (Baltic Fleet)", "Hybrid warfare"],
            has_alternative=False,  # Baltic Sea nations landlocked if blocked
            alternative_routes=[],
            alternative_cost_multiplier=999.0,
            alternative_time_days=999,
            strategic_importance=0.70,
            economic_impact_if_blocked="Severe: Baltic states isolated, Sweden/Finland trade disrupted, NATO access to Baltic denied",
            past_disruptions=[
                "Cold War: Soviet naval presence",
                "2022-24: Increased NATO activity post-Ukraine invasion"
            ],
            year=2024
        ),
        
        # ============================================
        # CANALS (Man-Made Chokepoints)
        # ============================================
        
        ChokePointRelationship(
            name="Suez Canal",
            type="canal",
            controller="Egypt",
            location="Egypt, connects Mediterranean Sea to Red Sea",
            daily_oil_flow_bbl=5_500_000,  # 5.5 million bbl/day (northbound)
            annual_trade_volume_usd=1_100_000_000_000,  # $1.1 trillion
            percentage_global_oil=0.055,  # 5.5% of oil
            percentage_global_trade=0.12,  # 12% of global trade
            dependent_nations=[
                "Egypt", "Europe", "Saudi Arabia", "Israel", "Jordan",
                "India", "China", "Asia", "Turkey"
            ],
            primary_commodities=["crude_oil", "LNG", "containers", "vehicles", "grain"],
            vulnerability_score=0.78,  # HIGH RISK (Egypt instability, blockage risk)
            military_presence=["Egypt", "Israel", "United States (indirect)"],
            threat_actors=["Egypt political instability", "Terrorism", "Accidents (Ever Given 2021)"],
            has_alternative=True,
            alternative_routes=["Cape of Good Hope (Africa circumnavigation)", "Pipelines (limited)"],
            alternative_cost_multiplier=2.0,
            alternative_time_days=10,  # Extra 10 days via Cape
            strategic_importance=0.95,  # CRITICAL
            economic_impact_if_blocked="Catastrophic: 12% global trade halted, Europe energy crisis, Asia-Europe supply chains collapse, $10B/day losses",
            past_disruptions=[
                "2021-03: Ever Given blockage (6 days, $10B/day losses)",
                "1967-1975: Closed during Arab-Israeli wars (8 years)",
                "1956: Suez Crisis"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Panama Canal",
            type="canal",
            controller="Panama",
            location="Panama, connects Atlantic Ocean to Pacific Ocean",
            daily_oil_flow_bbl=800_000,  # 800K bbl/day (minimal)
            annual_trade_volume_usd=270_000_000_000,  # $270 billion
            percentage_global_oil=0.008,  # 0.8% of oil
            percentage_global_trade=0.06,  # 6% of global trade (Americas-Asia)
            dependent_nations=[
                "United States", "China", "Japan", "South Korea",
                "Chile", "Peru", "Ecuador", "Colombia"
            ],
            primary_commodities=["containers", "vehicles", "grain", "LNG", "chemicals"],
            vulnerability_score=0.72,  # HIGH RISK (drought 2023-24, China influence)
            military_presence=["Panama", "United States (treaty basis)"],
            threat_actors=["Climate change (drought)", "China (infrastructure control)", "Political instability"],
            has_alternative=True,
            alternative_routes=["Strait of Magellan (Cape Horn)", "Overland (rail/truck)"],
            alternative_cost_multiplier=1.8,
            alternative_time_days=8,  # Extra 8 days via Strait of Magellan
            strategic_importance=0.82,
            economic_impact_if_blocked="Severe: US East-West Coast trade disrupted, Asia-Americas routes +8 days, LNG exports delayed, $8B/day losses",
            past_disruptions=[
                "2023-24: Severe drought reduced capacity by 36%",
                "2023: Ship quota reductions due to low water",
                "Historical: Mostly stable since 1914 opening"
            ],
            year=2024
        ),
        
        # ============================================
        # ALTERNATIVE ROUTES (Used When Chokepoints Blocked)
        # ============================================
        
        ChokePointRelationship(
            name="Cape of Good Hope",
            type="sea_route",
            controller="South Africa",
            location="Southern tip of Africa, alternative to Suez/Bab el-Mandeb",
            daily_oil_flow_bbl=0,  # Variable (used when Suez/Bab el-Mandeb blocked)
            annual_trade_volume_usd=100_000_000_000,  # $100 billion (normal), spikes during crises
            percentage_global_oil=0.0,  # Backup route
            percentage_global_trade=0.01,  # 1% (spikes to 13% if Suez blocked)
            dependent_nations=[
                "Global (when Suez/Bab el-Mandeb blocked)",
                "South Africa", "Namibia", "Angola"
            ],
            primary_commodities=["crude_oil", "containers", "LNG", "vehicles"],
            vulnerability_score=0.35,  # LOW RISK (open ocean)
            military_presence=["South Africa", "Anti-piracy patrols"],
            threat_actors=["Pirates (low)", "Storms"],
            has_alternative=False,  # IS the alternative
            alternative_routes=[],
            alternative_cost_multiplier=1.0,  # Baseline for alternatives
            alternative_time_days=0,  # Baseline (but +10-14 days vs Suez)
            strategic_importance=0.85,  # CRITICAL as backup route
            economic_impact_if_blocked="Severe: No alternative to Suez if both blocked, complete Europe-Asia maritime isolation",
            past_disruptions=[
                "2024: Increased traffic due to Houthi Red Sea attacks",
                "2021: Spillover traffic during Ever Given blockage"
            ],
            year=2024
        ),
        
        # ============================================
        # MAJOR STRATEGIC PORTS
        # ============================================
        
        ChokePointRelationship(
            name="Port of Singapore",
            type="port",
            controller="Singapore",
            location="Singapore, world's busiest transshipment port",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=600_000_000_000,  # $600 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.08,  # 8% of global trade (transshipment hub)
            dependent_nations=[
                "Singapore", "Malaysia", "Indonesia", "China",
                "India", "Australia", "Japan", "South Korea"
            ],
            primary_commodities=["containers", "electronics", "machinery", "refined_petroleum"],
            vulnerability_score=0.65,  # MODERATE-HIGH (regional tensions)
            military_presence=["Singapore", "United States (access agreements)"],
            threat_actors=["China (regional dominance)", "Terrorism", "Malacca Strait pirates"],
            has_alternative=True,
            alternative_routes=["Port Klang (Malaysia)", "Tanjung Pelepas (Malaysia)", "Jakarta"],
            alternative_cost_multiplier=1.3,
            alternative_time_days=2,
            strategic_importance=0.88,
            economic_impact_if_blocked="Severe: 8% global trade delayed, Asia-Europe routes disrupted, $12B/day losses",
            past_disruptions=[
                "2020: COVID-19 port congestion",
                "Stable operations (excellent management)"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Port of Shanghai",
            type="port",
            controller="China",
            location="Shanghai, world's largest container port",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=800_000_000_000,  # $800 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.05,  # 5% of global trade
            dependent_nations=[
                "China", "United States", "Japan", "South Korea",
                "Europe", "ASEAN", "Australia"
            ],
            primary_commodities=["containers", "electronics", "machinery", "textiles", "chemicals"],
            vulnerability_score=0.85,  # HIGH RISK (military conflict, typhoons)
            military_presence=["China"],
            threat_actors=["Taiwan conflict", "US naval blockade scenario", "Typhoons"],
            has_alternative=True,
            alternative_routes=["Shenzhen", "Ningbo-Zhoushan", "Qingdao"],
            alternative_cost_multiplier=1.2,
            alternative_time_days=3,
            strategic_importance=0.92,
            economic_impact_if_blocked="Catastrophic: China exports disrupted ($800B), global supply chain collapse, USA imports halt, 5% global trade stopped",
            past_disruptions=[
                "2022-04: COVID-19 lockdown (2 months, global impact)",
                "Typhoons: Regular seasonal disruptions"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Port of Rotterdam",
            type="port",
            controller="Netherlands",
            location="Rotterdam, Europe's largest port",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=500_000_000_000,  # $500 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.04,  # 4% of global trade
            dependent_nations=[
                "Netherlands", "Germany", "Belgium", "France",
                "United Kingdom", "Switzerland", "Austria"
            ],
            primary_commodities=["containers", "crude_oil", "refined_petroleum", "chemicals", "coal"],
            vulnerability_score=0.45,  # MODERATE (NATO protection, stable region)
            military_presence=["Netherlands", "NATO"],
            threat_actors=["Terrorism (low)", "Cyber attacks", "Labor strikes"],
            has_alternative=True,
            alternative_routes=["Antwerp", "Hamburg", "Le Havre"],
            alternative_cost_multiplier=1.15,
            alternative_time_days=1,
            strategic_importance=0.80,
            economic_impact_if_blocked="Severe: Germany/Central Europe trade disrupted, 4% global trade delayed, $8B/day losses",
            past_disruptions=[
                "Labor strikes (periodic)",
                "2020: COVID-19 slowdown",
                "Generally stable"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Port of Dubai (Jebel Ali)",
            type="port",
            controller="United Arab Emirates",
            location="Dubai, Middle East's largest port",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=300_000_000_000,  # $300 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.03,  # 3% of global trade (transshipment)
            dependent_nations=[
                "UAE", "Saudi Arabia", "India", "Pakistan",
                "East Africa", "Iran (re-export)", "Iraq"
            ],
            primary_commodities=["containers", "refined_petroleum", "machinery", "gold", "electronics"],
            vulnerability_score=0.78,  # HIGH RISK (Iran proximity, regional conflicts)
            military_presence=["UAE", "United States (Al Dhafra Air Base nearby)"],
            threat_actors=["Iran", "Houthi Rebels", "Terrorism", "Regional instability"],
            has_alternative=True,
            alternative_routes=["Port of Salalah (Oman)", "Karachi", "Mumbai"],
            alternative_cost_multiplier=1.4,
            alternative_time_days=4,
            strategic_importance=0.75,
            economic_impact_if_blocked="Severe: Middle East-India trade disrupted, regional supply chain collapse, $5B/day losses",
            past_disruptions=[
                "2019: Tanker attacks in region",
                "2024: Houthi Red Sea attacks increased risk perception"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Port of Los Angeles / Long Beach",
            type="port",
            controller="United States",
            location="California, USA's largest port complex",
            daily_oil_flow_bbl=0,
            annual_trade_volume_usd=400_000_000_000,  # $400 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.03,  # 3% of global trade
            dependent_nations=[
                "United States", "China", "Japan", "South Korea",
                "Vietnam", "Taiwan", "Thailand"
            ],
            primary_commodities=["containers", "electronics", "vehicles", "furniture", "clothing"],
            vulnerability_score=0.62,  # MODERATE-HIGH (earthquakes, labor, congestion)
            military_presence=["United States"],
            threat_actors=["Earthquakes", "Labor strikes", "Cyber attacks", "Congestion"],
            has_alternative=True,
            alternative_routes=["Oakland", "Seattle", "Tacoma", "Vancouver"],
            alternative_cost_multiplier=1.25,
            alternative_time_days=3,
            strategic_importance=0.85,
            economic_impact_if_blocked="Severe: USA West Coast imports halt ($400B), China exports disrupted, consumer goods shortage, $10B/day losses",
            past_disruptions=[
                "2021-22: Severe congestion (supply chain crisis)",
                "2015: Labor strike (29 ports shut)",
                "Earthquakes: Ongoing risk"
            ],
            year=2024
        ),
        
        # ============================================
        # ENERGY INFRASTRUCTURE (Pipelines, LNG Terminals)
        # ============================================
        
        ChokePointRelationship(
            name="Nord Stream Pipeline (Destroyed)",
            type="pipeline",
            controller="Germany/Russia (sabotaged)",
            location="Baltic Sea, Russia to Germany",
            daily_oil_flow_bbl=0,  # Natural gas pipeline
            annual_trade_volume_usd=0,  # Currently inoperative (sabotaged 2022)
            percentage_global_oil=0.0,
            percentage_global_trade=0.0,
            dependent_nations=[
                "Germany", "Europe", "Russia"
            ],
            primary_commodities=["natural_gas"],
            vulnerability_score=1.0,  # DESTROYED (complete vulnerability realized)
            military_presence=["NATO", "Russia"],
            threat_actors=["Sabotage (2022 explosions, unknown actor)", "Military conflict"],
            has_alternative=True,
            alternative_routes=["Norwegian gas", "LNG imports", "Trans-Adriatic Pipeline"],
            alternative_cost_multiplier=3.0,  # LNG is 3x more expensive
            alternative_time_days=0,  # Already using alternatives
            strategic_importance=0.0,  # Currently zero (destroyed)
            economic_impact_if_blocked="Already blocked: Europe energy crisis 2022-23, $500B cost, industrial shutdowns, inflation surge",
            past_disruptions=[
                "2022-09: Nord Stream 1 & 2 sabotaged (explosions)",
                "2022-08: Russia reduced flows pre-sabotage",
                "Currently inoperative"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Druzhba Pipeline",
            type="pipeline",
            controller="Russia",
            location="Russia through Belarus/Ukraine to Europe",
            daily_oil_flow_bbl=1_000_000,  # 1 million bbl/day (oil pipeline)
            annual_trade_volume_usd=40_000_000_000,  # $40 billion
            percentage_global_oil=0.01,  # 1% of global oil
            percentage_global_trade=0.0,
            dependent_nations=[
                "Germany", "Poland", "Hungary", "Czech Republic",
                "Slovakia", "Belarus", "Russia"
            ],
            primary_commodities=["crude_oil"],
            vulnerability_score=0.88,  # VERY HIGH (Ukraine War, sabotage risk)
            military_presence=["Russia", "Belarus", "Ukraine", "NATO"],
            threat_actors=["Ukraine (sabotage potential)", "Russia (cutoff weapon)", "Military conflict"],
            has_alternative=True,
            alternative_routes=["Seaborne imports", "Norwegian oil", "Middle East imports"],
            alternative_cost_multiplier=1.6,
            alternative_time_days=7,
            strategic_importance=0.65,
            economic_impact_if_blocked="Moderate-Severe: Central Europe oil shortage, refinery shutdowns, $5B/month losses",
            past_disruptions=[
                "2022: Partial disruptions during Ukraine War",
                "2023: Ukraine threatened sabotage",
                "Generally operational despite war"
            ],
            year=2024
        ),
        
        ChokePointRelationship(
            name="Qatari LNG Terminals",
            type="port",
            controller="Qatar",
            location="Qatar, world's largest LNG exporter",
            daily_oil_flow_bbl=0,  # LNG (gas)
            annual_trade_volume_usd=80_000_000_000,  # $80 billion
            percentage_global_oil=0.0,
            percentage_global_trade=0.0,
            dependent_nations=[
                "Japan", "South Korea", "China", "India",
                "United Kingdom", "Europe", "Pakistan"
            ],
            primary_commodities=["LNG"],
            vulnerability_score=0.82,  # HIGH RISK (Iran proximity, regional tensions)
            military_presence=["Qatar", "United States (Al Udeid Air Base)"],
            threat_actors=["Iran", "Regional conflicts", "Terrorism"],
            has_alternative=True,
            alternative_routes=["Australian LNG", "US LNG", "Russian pipeline gas"],
            alternative_cost_multiplier=1.4,
            alternative_time_days=0,  # LNG spot market
            strategic_importance=0.85,
            economic_impact_if_blocked="Severe: Asia energy crisis, Europe gas shortage, LNG prices surge 200%, $15B/month losses",
            past_disruptions=[
                "2017: Saudi/UAE blockade of Qatar (LNG exports continued)",
                "Stable operations (critical US ally)"
            ],
            year=2024
        ),
    ]
    
    return chokepoints


def populate_registry() -> RelationshipRegistry:
    """
    Populate complete RelationshipRegistry with all real-world data.
    
    Returns:
        RelationshipRegistry: Fully populated registry
    """
    print("\n" + "="*70)
    print("POPULATING RELATIONSHIP REGISTRY")
    print("="*70)
    
    registry = RelationshipRegistry()
    
    # Load trade relationships
    print("\n📊 Loading trade relationships...")
    trade_data = load_trade_relationships()
    for trade in trade_data:
        registry.add_trade(trade)
    print(f"  ✓ Loaded {len(trade_data)} trade relationships")
    
    # Load alliances
    print("\n🤝 Loading alliances...")
    alliances = load_alliances()
    for alliance in alliances:
        registry.add_alliance(alliance)
    print(f"  ✓ Loaded {len(alliances)} alliances")
    
    # Load diplomatic relationships
    print("\n🏛️  Loading diplomatic relationships...")
    diplomatic_data = load_diplomatic_relationships()
    for diplo in diplomatic_data:
        registry.add_diplomatic(diplo)
    print(f"  ✓ Loaded {len(diplomatic_data)} diplomatic relationships")
    
    # Load conflicts
    print("\n⚔️  Loading active conflicts...")
    conflicts = load_active_conflicts()
    for conflict in conflicts:
        registry.add_conflict(conflict)
    print(f"  ✓ Loaded {len(conflicts)} active conflicts")
    
    # Load strategic dependencies
    print("\n🔗 Loading strategic dependencies...")
    dependencies = load_strategic_dependencies()
    for dep in dependencies:
        registry.add_dependency(dep)
    print(f"  ✓ Loaded {len(dependencies)} strategic dependencies")
    
    # Load critical chokepoints
    print("\n🚢 Loading critical chokepoints...")
    chokepoints = load_critical_chokepoints()
    for chokepoint in chokepoints:
        registry.add_chokepoint(chokepoint)
    print(f"  ✓ Loaded {len(chokepoints)} critical chokepoints")
    
    # Summary
    print("\n" + "="*70)
    print("REGISTRY POPULATED")
    print("="*70)
    print(f"Trade relationships: {len(registry.trade)}")
    print(f"Alliances: {len(registry.alliances)}")
    print(f"Diplomatic relationships: {len(registry.diplomatic)}")
    print(f"Active conflicts: {len(registry.conflicts)}")
    print(f"Strategic dependencies: {len(registry.dependencies)}")
    print(f"Critical chokepoints: {len(registry.chokepoints)}")
    print(f"\nTotal relationships: {len(registry.trade) + len(registry.alliances) + len(registry.diplomatic) + len(registry.conflicts) + len(registry.dependencies) + len(registry.chokepoints)}")
    print("="*70 + "\n")
    
    return registry


if __name__ == "__main__":
    # Test registry population
    registry = populate_registry()
    
    # Verify key relationships
    print("SPOT CHECKS:")
    print(f"\n✓ US-China trade: ${registry.get_trade('China', 'United States').annual_volume_usd / 1e9:.1f}B")
    print(f"✓ NATO members: {len(registry.get_alliances_for_nation('United States'))}")
    print(f"✓ Active conflicts: {len(registry.get_active_conflicts())}")
    print(f"✓ US semiconductor dependency on Taiwan: {registry.get_dependency('United States', 'Taiwan', 'advanced_semiconductors').dependency_level:.1%}")
