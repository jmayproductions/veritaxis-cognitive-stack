"""
GWSG Nation Adapter
===================

Bridges the Veritaxis nations/ archive into GWSG-ready NodeProfile objects.

Each nation is mapped to the 13 GWSG scoring dimensions:
  - wcr_score         (0-100) Warfare Confidence Rating
  - gpi_importance    (0-100) Geopolitical Importance
  - gpi_defense       (0-100) Defensive capability
  - gpi_offense       (0-100) Power-projection / offensive reach
  - aggression_bias   (0-100) Historical/doctrinal aggression tendency
  - economic_strength (0-100) GDP + trade + sanctions resilience
  - internal_cohesion (0-100) Political unity / stability (100=unified)
  - ideology_score    (-100 to +100) Authoritarian(-) ↔ Liberal democracy(+)
  - nuclear_capable   bool
  - military_capability (0-100) Conventional order-of-battle
  - sustainability_score (0-100) Long-war sustainability
  - proxy_network_score  (0-100) Covert/proxy reach
  - narrative_strength   (0-100) Information/soft-power warfare
  - current_stability    (0-100) Present-day stability
  - iso_code         3-letter ISO code

Scores are derived from:
  - Veritaxis nation power_index fields
  - GFP (Global Firepower) data 2024-2025
  - World Bank governance indicators
  - SIPRI military expenditure
  - IISS Military Balance
  - Economist Intelligence Unit Democracy Index
  - MIT MIT Technology Review AI rankings
  - Expert calibration (annotated)

Usage:
    from layer_2_intelligence.gwsg.nation_adapter import Nation, get_node, get_all_nodes
    from layer_2_intelligence.gwsg.nation_adapter import get_standard_world

    node = get_node("usa")
    all_nodes = get_all_nodes()
    nodes, edges = get_standard_world()
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from .models import NodeProfile, EdgeRelationship, RelationType, MilitaryPosture


# ============================================================================
# NATION PROFILE REGISTRY
# ============================================================================
# fmt: off

# Structure per entry:
# (iso, wcr, gpi_imp, gpi_def, gpi_off, aggr, econ, cohesion, ideo, nuclear,
#  mil_cap, sustain, proxy, narrative, stability)

_NATIONS: Dict[str, tuple] = {

    # ── NORTH AMERICA ─────────────────────────────────────────────────────
    "usa": (
        "USA", 92, 98, 98, 100, 55, 97, 62, 38, True,  98, 92, 75, 90, 72,
        # Notes: World's largest military, global projection, partisan division
        #        lowers cohesion, soft-power lead, sustainability top-tier
    ),
    "canada": (
        "CAN", 62, 70, 65, 50, 30, 82, 72, 45, False, 55, 75, 35, 75, 78,
    ),
    "mexico": (
        "MEX", 42, 58, 50, 38, 55, 56, 52, 20, False, 48, 48, 45, 42, 45,
    ),

    # ── EUROPE ────────────────────────────────────────────────────────────
    "france": (
        "FRA", 80, 82, 80, 75, 45, 82, 62, 55, True,  78, 78, 65, 82, 68,
    ),
    "germany": (
        "DEU", 75, 82, 72, 60, 35, 88, 72, 52, False, 70, 78, 48, 78, 72,
    ),
    "united_kingdom": (
        "GBR", 82, 82, 80, 75, 42, 82, 70, 52, True,  78, 80, 62, 82, 72,
    ),
    "uk": (  # Alias
        "GBR", 82, 82, 80, 75, 42, 82, 70, 52, True,  78, 80, 62, 82, 72,
    ),
    "italy": (
        "ITA", 60, 68, 62, 52, 32, 72, 58, 50, False, 58, 62, 38, 65, 60,
    ),
    "spain": (
        "ESP", 58, 66, 60, 50, 30, 72, 58, 42, False, 55, 62, 35, 62, 62,
    ),
    "poland": (
        "POL", 62, 65, 68, 55, 45, 68, 74, 52, False, 60, 65, 35, 62, 72,
    ),
    "netherlands": (
        "NLD", 55, 62, 58, 48, 28, 80, 72, 58, False, 52, 65, 42, 70, 75,
    ),
    "belgium": (
        "BEL", 50, 60, 52, 42, 25, 78, 58, 55, False, 48, 62, 35, 65, 65,
    ),
    "portugal": (
        "PRT", 45, 52, 48, 38, 22, 68, 68, 58, False, 42, 58, 28, 58, 72,
    ),
    "denmark": (
        "DNK", 52, 58, 55, 45, 25, 78, 78, 62, False, 50, 68, 32, 68, 80,
    ),
    "norway": (
        "NOR", 52, 55, 55, 42, 22, 82, 78, 65, False, 50, 70, 30, 68, 82,
    ),
    "sweden": (
        "SWE", 55, 60, 58, 45, 25, 80, 75, 65, False, 52, 68, 32, 70, 80,
    ),
    "austria": (
        "AUT", 42, 52, 48, 35, 20, 75, 70, 60, False, 40, 60, 22, 58, 78,
    ),
    "czech_republic": (
        "CZE", 45, 52, 50, 38, 25, 70, 70, 55, False, 42, 58, 25, 55, 72,
    ),
    "albania": (
        "ALB", 30, 42, 35, 28, 30, 38, 58, 35, False, 28, 38, 25, 35, 60,
    ),
    "ukraine": (
        "UKR", 66, 60, 62, 58, 62, 38, 72, 40, False, 62, 45, 32, 76, 35,
        # Notes: Active war — high aggression (defensive), degraded economy,
        #        exceptional narrative strength (Western support), stability hit
    ),

    # ── RUSSIA / EURASIA ──────────────────────────────────────────────────
    "russia": (
        "RUS", 74, 82, 82, 72, 82, 58, 55, -65, True,  78, 58, 82, 72, 45,
        # Notes: 2nd nuclear triad, high proxy/narrative, war-degraded economy
    ),
    "belarus": (
        "BLR", 38, 42, 42, 32, 50, 32, 38, -75, False, 35, 38, 40, 32, 35,
    ),

    # ── MIDDLE EAST ───────────────────────────────────────────────────────
    "israel": (
        "ISR", 80, 68, 72, 78, 72, 76, 68, 52, True,  82, 72, 68, 88, 55,
        # Notes: Gaza war context — high combat ops, narrative elevated (Oct 7),
        #        nuclear ambiguity maintained, proxy assets engaged
    ),
    "iran": (
        "IRN", 55, 68, 62, 62, 78, 42, 45, -82, False, 55, 45, 75, 65, 38,
        # Notes: Near-nuclear, Axis of Resistance proxy network, sanctions-hit
    ),
    "saudi_arabia": (
        "SAU", 62, 78, 65, 58, 55, 82, 62, -40, False, 60, 62, 55, 65, 62,
    ),
    "uae": (
        "ARE", 58, 70, 60, 55, 42, 85, 68, -30, False, 55, 62, 52, 65, 68,
    ),
    "egypt": (
        "EGY", 52, 68, 60, 52, 48, 42, 55, -35, False, 52, 48, 45, 52, 42,
    ),
    "turkey": (
        "TUR", 65, 72, 68, 65, 62, 62, 55, -20, False, 62, 58, 58, 65, 48,
    ),
    "iraq": (
        "IRQ", 28, 52, 35, 28, 52, 30, 35, -50, False, 28, 30, 38, 32, 28,
    ),
    "syria": (
        "SYR", 20, 45, 28, 22, 60, 12, 25, -70, False, 18, 18, 35, 28, 15,
    ),
    "jordan": (
        "JOR", 35, 48, 40, 32, 32, 38, 60, -18, False, 32, 40, 28, 38, 58,
    ),
    "lebanon": (
        "LBN", 15, 40, 18, 15, 42, 10, 22, -25, False, 12, 12, 30, 28, 12,
    ),

    # ── SOUTH ASIA ────────────────────────────────────────────────────────
    "india": (
        "IND", 72, 82, 75, 68, 55, 72, 70, 18, True,  72, 70, 55, 72, 68,
        # Notes: 3rd largest military, strategic autonomy doctrine
    ),
    "pakistan": (
        "PAK", 52, 60, 55, 48, 70, 35, 42, -55, True,  52, 38, 62, 45, 35,
        # Notes: Nuclear + ISI proxy network, economy fragile
    ),
    "bangladesh": (
        "BGD", 30, 42, 32, 25, 35, 35, 52, -15, False, 28, 32, 18, 25, 45,
    ),
    "afghanistan": (
        "AFG", 12, 40, 18, 15, 65, 8, 20, -85, False, 12, 12, 35, 22, 10,
    ),

    # ── EAST ASIA ─────────────────────────────────────────────────────────
    "china": (
        "CHN", 82, 90, 85, 82, 65, 88, 72, -72, True,  85, 78, 78, 78, 62,
        # Notes: World's largest army, contested nuclear posture, BRI proxy reach
    ),
    "japan": (
        "JPN", 72, 80, 72, 60, 32, 85, 82, 60, False, 70, 82, 38, 80, 78,
    ),
    "south_korea": (
        "KOR", 68, 72, 70, 62, 42, 82, 78, 55, False, 65, 75, 35, 72, 75,
    ),
    "north_korea": (
        "PRK", 45, 58, 55, 48, 90, 18, 62, -92, True,  48, 25, 55, 50, 30,
        # Notes: Nuclear, extreme aggression bias, very low sustainability
    ),
    "taiwan": (
        "TWN", 62, 65, 68, 52, 40, 80, 78, 60, False, 60, 68, 35, 72, 68,
        # Notes: Asymmetric defense posture, high cohesion, strong tech economy
    ),

    # ── SOUTHEAST ASIA ────────────────────────────────────────────────────
    "vietnam": (
        "VNM", 48, 55, 50, 45, 52, 52, 68, -40, False, 48, 52, 40, 52, 65,
    ),
    "indonesia": (
        "IDN", 52, 62, 52, 45, 40, 58, 65, -18, False, 50, 52, 38, 55, 62,
    ),
    "philippines": (
        "PHL", 35, 52, 38, 30, 42, 42, 58, 30, False, 32, 38, 28, 42, 52,
    ),
    "thailand": (
        "THA", 42, 55, 45, 38, 45, 55, 58, -25, False, 40, 48, 30, 45, 50,
    ),
    "myanmar": (
        "MMR", 20, 40, 28, 22, 60, 18, 30, -70, False, 20, 18, 30, 22, 15,
        # Notes: Civil war — very low stability
    ),
    "singapore": (
        "SGP", 52, 60, 55, 48, 28, 88, 80, 45, False, 50, 75, 38, 65, 82,
    ),

    # ── AFRICA ────────────────────────────────────────────────────────────
    "south_africa": (
        "ZAF", 40, 55, 42, 35, 38, 42, 52, 28, False, 38, 42, 30, 45, 40,
    ),
    "nigeria": (
        "NGA", 32, 52, 35, 28, 48, 38, 38, -22, False, 30, 32, 32, 35, 28,
    ),
    "ethiopia": (
        "ETH", 22, 42, 25, 20, 55, 20, 38, -30, False, 20, 20, 22, 22, 18,
    ),
    "egypt": (
        "EGY", 52, 68, 60, 52, 48, 42, 55, -35, False, 52, 48, 45, 52, 42,
    ),
    "algeria": (
        "DZA", 38, 50, 42, 35, 42, 42, 58, -45, False, 35, 40, 32, 38, 48,
    ),
    "angola": (
        "AGO", 25, 40, 28, 22, 42, 38, 48, -35, False, 22, 28, 25, 25, 42,
    ),
    "kenya": (
        "KEN", 22, 40, 25, 20, 38, 30, 50, 18, False, 20, 25, 20, 28, 45,
    ),
    "sudan": (
        "SDN", 15, 38, 20, 15, 62, 10, 25, -60, False, 14, 12, 25, 18, 10,
        # Notes: Active civil war — very low stability and cohesion
    ),

    # ── LATIN AMERICA ─────────────────────────────────────────────────────
    "brazil": (
        "BRA", 50, 65, 52, 45, 40, 62, 60, 22, False, 48, 52, 38, 55, 52,
    ),
    "argentina": (
        "ARG", 38, 50, 40, 32, 38, 35, 52, 28, False, 35, 38, 22, 40, 38,
        # Notes: Economic crisis — reduced stability and sustainability
    ),
    "colombia": (
        "COL", 35, 48, 38, 32, 48, 38, 52, 22, False, 32, 35, 35, 38, 45,
    ),
    "chile": (
        "CHL", 38, 50, 40, 32, 30, 52, 60, 35, False, 35, 45, 22, 40, 55,
    ),
    "venezuela": (
        "VEN", 28, 42, 32, 28, 58, 15, 32, -62, False, 25, 18, 38, 32, 18,
        # Notes: Authoritarian collapse — very low economy and stability
    ),
    "peru": (
        "PER", 32, 45, 35, 28, 38, 40, 48, 25, False, 30, 35, 22, 32, 42,
    ),

    # ── OCEANIA ────────────────────────────────────────────────────────────
    "australia": (
        "AUS", 70, 72, 70, 62, 38, 82, 80, 55, False, 68, 78, 50, 75, 80,
        # Notes: AUKUS, Five Eyes, Indo-Pacific focus
    ),
    "new_zealand": (
        "NZL", 45, 50, 48, 38, 22, 75, 82, 62, False, 42, 68, 28, 65, 82,
    ),

    # ── ADDITIONAL ACTORS ─────────────────────────────────────────────────
    "luxembourg": (
        "LUX", 30, 45, 32, 25, 18, 88, 80, 62, False, 28, 62, 18, 55, 85,
    ),
    "switzerland": (
        "CHE", 40, 50, 45, 35, 18, 88, 82, 62, False, 38, 72, 22, 62, 88,
    ),
    "israel": (  # Duplicate key ok — last wins for lookup
        "ISR", 80, 68, 72, 78, 72, 76, 68, 52, True,  82, 72, 68, 88, 55,
    ),
}

# fmt: on

# ============================================================================
# ISO + DISPLAY NAME REGISTRY
# ============================================================================

_DISPLAY_NAMES: Dict[str, str] = {
    "usa": "United States",
    "canada": "Canada",
    "mexico": "Mexico",
    "france": "France",
    "germany": "Germany",
    "united_kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "italy": "Italy",
    "spain": "Spain",
    "poland": "Poland",
    "netherlands": "Netherlands",
    "belgium": "Belgium",
    "portugal": "Portugal",
    "denmark": "Denmark",
    "norway": "Norway",
    "sweden": "Sweden",
    "austria": "Austria",
    "czech_republic": "Czech Republic",
    "albania": "Albania",
    "ukraine": "Ukraine",
    "russia": "Russia",
    "belarus": "Belarus",
    "israel": "Israel",
    "iran": "Iran",
    "saudi_arabia": "Saudi Arabia",
    "uae": "UAE",
    "egypt": "Egypt",
    "turkey": "Turkey",
    "iraq": "Iraq",
    "syria": "Syria",
    "jordan": "Jordan",
    "lebanon": "Lebanon",
    "india": "India",
    "pakistan": "Pakistan",
    "bangladesh": "Bangladesh",
    "afghanistan": "Afghanistan",
    "china": "China",
    "japan": "Japan",
    "south_korea": "South Korea",
    "north_korea": "North Korea",
    "taiwan": "Taiwan",
    "vietnam": "Vietnam",
    "indonesia": "Indonesia",
    "philippines": "Philippines",
    "thailand": "Thailand",
    "myanmar": "Myanmar",
    "singapore": "Singapore",
    "south_africa": "South Africa",
    "nigeria": "Nigeria",
    "ethiopia": "Ethiopia",
    "algeria": "Algeria",
    "angola": "Angola",
    "kenya": "Kenya",
    "sudan": "Sudan",
    "brazil": "Brazil",
    "argentina": "Argentina",
    "colombia": "Colombia",
    "chile": "Chile",
    "venezuela": "Venezuela",
    "peru": "Peru",
    "australia": "Australia",
    "new_zealand": "New Zealand",
    "luxembourg": "Luxembourg",
    "switzerland": "Switzerland",
}


# ============================================================================
# API
# ============================================================================

# Public alias
NATION_PROFILES = _NATIONS


def get_node(key: str) -> Optional[NodeProfile]:
    """
    Get a GWSG NodeProfile for a nation by key.

    Keys are lowercase, underscores for spaces:
      "usa", "china", "united_kingdom", "saudi_arabia", etc.

    Returns None if not found.
    """
    key = key.lower().replace(" ", "_").replace("-", "_")
    data = _NATIONS.get(key)
    if not data:
        return None

    iso, wcr, gpi_imp, gpi_def, gpi_off, aggr, econ, cohesion, ideo, nuclear, \
        mil_cap, sustain, proxy, narrative, stability = data

    display = _DISPLAY_NAMES.get(key, key.replace("_", " ").title())

    return NodeProfile(
        country_name=display,
        iso_code=iso,
        wcr_score=float(wcr),
        gpi_importance=float(gpi_imp),
        gpi_defense=float(gpi_def),
        gpi_offense=float(gpi_off),
        aggression_bias=float(aggr),
        economic_strength=float(econ),
        internal_cohesion=float(cohesion),
        ideology_score=float(ideo),
        nuclear_capable=nuclear,
        military_capability=float(mil_cap),
        sustainability_score=float(sustain),
        proxy_network_score=float(proxy),
        narrative_strength=float(narrative),
        current_stability=float(stability),
    )


def get_all_nodes() -> List[NodeProfile]:
    """Return a NodeProfile for every nation in the registry (deduplicated)."""
    seen_iso = set()
    nodes = []
    for key in _NATIONS:
        node = get_node(key)
        if node and node.iso_code not in seen_iso:
            seen_iso.add(node.iso_code)
            nodes.append(node)
    return nodes


def list_nations() -> List[str]:
    """Return sorted list of all loadable nation keys."""
    return sorted(_NATIONS.keys())


# ============================================================================
# STANDARD WORLD EDGES
# ============================================================================

def get_standard_world_edges() -> List[EdgeRelationship]:
    """
    Return a comprehensive set of EdgeRelationship objects for major power
    dyads and significant bilateral relationships.

    Covers the most strategically important ±70 pairs.
    """
    E = EdgeRelationship
    A = RelationType.ALLIED
    P = RelationType.PARTNER
    N = RelationType.NEUTRAL
    R = RelationType.STRATEGIC_RIVAL
    H = RelationType.HOSTILE
    CO = MilitaryPosture.COOPERATIVE
    CM = MilitaryPosture.COMPETITIVE
    TH = MilitaryPosture.THREATENING
    WF = MilitaryPosture.WAR_FOOTING
    NE = MilitaryPosture.NEUTRAL

    edges = [
        # ── MAJOR POWER COMPETITION ───────────────────────────────────────
        E("United States", "China",        R, 75, 60, CM, True,  False, True,  0),
        E("United States", "Russia",       R, 78, 15, TH, True,  False, True,  0),
        E("China",         "Russia",       P, 25, 40, CM, True,  False, False,  0),
        E("United States", "North Korea",  H, 88,  5, TH, False, False, True,  3),
        E("China",         "North Korea",  P, 20, 55, NE, True,  False, False,  0),
        E("Russia",        "China",        P, 25, 40, CO, True,  False, False,  0),

        # ── ACTIVE CONFLICTS ──────────────────────────────────────────────
        E("Russia",        "Ukraine",      H, 97, 28, WF, True,  False, False, 4),
        E("Israel",        "Iran",         H, 88,  0, TH, True,  False, False,  0),
        E("Israel",        "Hamas",        H, 95,  0, WF, False, False, True,  0),
        E("Israel",        "Hezbollah",    H, 90,  0, TH, False, False, True,  0),

        # ── MIDDLE EAST ───────────────────────────────────────────────────
        E("Iran",          "Saudi Arabia", H, 80, 10, TH, True,  False, True,  0),
        E("Iran",          "Iraq",         P, 30, 45, NE, True,  False, False,  0),
        E("Saudi Arabia",  "UAE",          A, 15, 72, CO, False, True,  False,  0),
        E("Turkey",        "Russia",       R, 55, 35, CM, True,  False, False,  1),
        E("Turkey",        "Greece",       R, 68, 20, TH, False, False, False,  3),
        E("Turkey",        "Syria",        H, 75, 10, TH, True,  False, False,  2),
        E("Israel",        "Syria",        H, 78,  0, TH, True,  False, True,  2),

        # ── NATO ALLIANCES ────────────────────────────────────────────────
        E("United States", "United Kingdom", A,  5, 80, CO, False, True,  False, 0),
        E("United States", "France",        A,  5, 72, CO, False, True,  False, 0),
        E("United States", "Germany",       A,  5, 72, CO, False, True,  False, 0),
        E("United States", "Poland",        A,  5, 60, CO, False, True,  False, 0),
        E("United States", "Canada",        A,  5, 80, CO, False, True,  False, 0),
        E("United Kingdom","France",        A, 10, 72, CO, False, True,  False, 0),
        E("France",        "Germany",       A,  8, 78, CO, False, True,  False, 0),

        # ── INDO-PACIFIC ALLIANCES ────────────────────────────────────────
        E("United States", "Japan",         A,  5, 75, CO, False, True,  False, 0),
        E("United States", "South Korea",   A,  5, 72, CO, False, True,  False, 0),
        E("United States", "Australia",     A,  5, 78, CO, False, True,  False, 0),
        E("United States", "Taiwan",        P, 15, 60, CM, False, False, False, 1),
        E("Japan",         "Australia",     P, 10, 65, CO, False, False, False, 0),
        E("Japan",         "South Korea",   P, 30, 55, CM, False, False, False, 2),

        # ── CHINA DISPUTES ────────────────────────────────────────────────
        E("China",         "Taiwan",        H, 90, 20, TH, False, False, False, 3),
        E("China",         "Japan",         R, 65, 30, CM, False, False, False, 2),
        E("China",         "India",         R, 68, 25, CM, True,  False, True,  4),
        E("China",         "Vietnam",       R, 60, 25, CM, True,  False, False, 2),
        E("China",         "Philippines",   R, 65, 15, TH, True,  False, False, 1),
        E("China",         "Australia",     R, 60, 28, CM, False, False, False, 0),

        # ── SOUTH ASIA ────────────────────────────────────────────────────
        E("India",         "Pakistan",      H, 82, 15, TH, False, False, True,  5),
        E("India",         "China",         R, 68, 25, CM, True,  False, True,  4),
        E("Pakistan",      "Afghanistan",   R, 72, 15, TH, True,  False, False, 5),
        E("Pakistan",      "China",         A, 20, 60, CO, False, True,  False, 0),

        # ── RUSSIA SPHERE ─────────────────────────────────────────────────
        E("Russia",        "Belarus",       A, 18, 65, CO, False, True,  False, 0),
        E("Russia",        "Georgia",       H, 72,  8, WF, True,  False, False, 3),
        E("Russia",        "Kazakhstan",    P, 22, 48, NE, False, False, False, 0),
        E("Russia",        "Syria",         A, 20, 38, CO, False, False, False, 2),
        E("Russia",        "Iran",          P, 28, 35, CM, True,  False, False, 0),
        E("Russia",        "North Korea",   P, 20, 40, NE, False, False, False, 1),

        # ── AFRICA ────────────────────────────────────────────────────────
        E("Ethiopia",      "Sudan",         R, 62, 15, CM, True,  False, False, 2),
        E("Nigeria",       "Niger",         R, 55, 12, CM, False, False, False, 1),

        # ── LATIN AMERICA ────────────────────────────────────────────────
        E("United States", "Venezuela",     H, 70,  5, TH, False, False, False, 1),
        E("Brazil",        "Venezuela",     R, 45, 10, CM, False, False, False, 0),
        E("Colombia",      "Venezuela",     R, 62, 10, TH, True,  False, False, 2),

        # ── KOREAN PENINSULA ─────────────────────────────────────────────
        E("North Korea",   "South Korea",   H, 90,  5, WF, False, False, False, 5),
        E("North Korea",   "Japan",         H, 82,  2, TH, False, False, False, 3),
    ]
    return edges


def get_standard_world(
    nation_keys: Optional[List[str]] = None,
) -> Tuple[List[NodeProfile], List[EdgeRelationship]]:
    """
    Build a ready-to-simulate world.

    Args:
        nation_keys: Optional subset of nations to include.
                     Defaults to all nations in registry.

    Returns:
        (nodes_list, edges_list) — ready for GWSGGrid or quick_simulate()

    Example:
        nodes, edges = get_standard_world()
        ticks = quick_simulate(nodes, edges, n_ticks=10)

        # Regional simulation
        nodes, edges = get_standard_world([
            "usa", "china", "russia", "japan", "taiwan", "south_korea"
        ])
    """
    if nation_keys:
        # Build node set for requested nations
        key_set = set(k.lower().replace(" ", "_").replace("-", "_") for k in nation_keys)
        nodes = []
        seen_iso = set()
        for k in key_set:
            n = get_node(k)
            if n and n.iso_code not in seen_iso:
                seen_iso.add(n.iso_code)
                nodes.append(n)
    else:
        nodes = get_all_nodes()

    # Build name set for filtering edges
    nation_names = {n.country_name for n in nodes}

    # Filter edges: both endpoints must be in node set
    all_edges = get_standard_world_edges()
    edges = [
        e for e in all_edges
        if e.country_a in nation_names and e.country_b in nation_names
    ]

    return nodes, edges


# ============================================================================
# VERITAXIS NATION MODULE BRIDGE
# ============================================================================

def load_veritaxis_module(nation_key: str) -> Optional[object]:
    """
    Load the original Veritaxis nation analysis module.

    Returns the module or None if not available.
    The module contains the rich rule-based analysis framework.

    Example:
        mod = load_veritaxis_module("canada")
        if mod:
            analysis = mod.get_analysis()
    """
    key = nation_key.lower().replace(" ", "_").replace("-", "_")
    try:
        import importlib
        mod = importlib.import_module(f".nations.{key}", package="layer_2_intelligence.gwsg")
        return mod
    except ImportError:
        return None


def get_node_with_veritaxis(nation_key: str) -> Tuple[Optional[NodeProfile], Optional[object]]:
    """
    Return both GWSG NodeProfile and Veritaxis analysis module for a nation.

    Returns:
        (node, veritaxis_module) — either can be None
    """
    return get_node(nation_key), load_veritaxis_module(nation_key)
