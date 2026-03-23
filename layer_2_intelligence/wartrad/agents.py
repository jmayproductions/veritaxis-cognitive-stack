"""
WARTRAD-X v1.0 — Specialist Agent Swarm
=========================================

5-agent swarm for warfare profile generation:
1. HistoryAgent — Extract wars, invasions, and generational trauma
2. CultureAgent — Analyze religion, philosophy, and cultural operating system
3. GeoAgent — Calculate terrain, strategic geography, and GPI scores
4. DoctrineAgent — Identify military traditions and tactical preferences
5. SynthesisAgent — Aggregate all components into complete WARTRAD-X profile

Each agent specializes in one dimension of warfare profiling.
Orchestrator coordinates analysis and handles dependencies.
"""

from typing import Dict, List, Optional
from datetime import datetime

from .models import (
    WARTRADProfile, IdentityLayer, GenerationalTrauma, WarfareDoctrine,
    PsychologicalProfile, GeographicPowerIndex, StrategicPressurePoints,
    AllianceMatrix, WarOutlook
)
from .engine import WARTRADEngine


# ============================================================================
# AGENT 1: HISTORY AGENT
# ============================================================================

class HistoryAgent:
    """
    Extract historical trauma and warfare patterns.
    
    Analyzes:
    - Major wars and casualties
    - Invasions and occupations
    - Independence struggles
    - Generational trauma intensity
    """
    
    def __init__(self, engine: WARTRADEngine):
        self.engine = engine
    
    def analyze_trauma(self, country_name: str) -> GenerationalTrauma:
        """
        Extract generational trauma from historical data.
        
        Args:
            country_name: Nation to analyze
        
        Returns:
            GenerationalTrauma object with intensity scores
        """
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return GenerationalTrauma()
        
        country_data = self.engine.unps_data[country_key]
        historical_data = country_data.get("history", {})
        
        return self.engine.calculate_trauma_intensity(historical_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate trauma analysis report."""
        trauma = self.analyze_trauma(country_name)
        
        report = f"HISTORY AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"TRAUMA INTENSITY: {trauma.trauma_intensity_score:.1f}/100\n"
        report += f"PRIMARY TRAUMA TYPE: {trauma.primary_trauma_type.value if trauma.primary_trauma_type else 'N/A'}\n\n"
        
        report += "FOUNDATIONAL TRAUMA (Pre-1900):\n"
        report += "-" * 60 + "\n"
        for event in sorted(trauma.foundational_trauma, key=lambda e: -e.intensity)[:5]:
            report += f"  {event.year}: {event.name}\n"
            report += f"    Type: {event.trauma_type.value}\n"
            report += f"    Intensity: {event.intensity:.1f}/100\n"
            report += f"    Mythologized: {'YES' if event.still_mythologized else 'NO'}\n\n"
        
        report += "MODERN TRAUMA (1900+):\n"
        report += "-" * 60 + "\n"
        for event in sorted(trauma.modern_trauma, key=lambda e: -e.intensity)[:5]:
            report += f"  {event.year}: {event.name}\n"
            report += f"    Type: {event.trauma_type.value}\n"
            report += f"    Intensity: {event.intensity:.1f}/100\n"
            report += f"    Mythologized: {'YES' if event.still_mythologized else 'NO'}\n\n"
        
        report += f"MYTHOLOGIZED NARRATIVES ({len(trauma.mythologized_narratives)}):\n"
        report += "-" * 60 + "\n"
        for narrative in trauma.mythologized_narratives[:3]:
            report += f"  - {narrative}\n"
        
        return report


# ============================================================================
# AGENT 2: CULTURE AGENT
# ============================================================================

class CultureAgent:
    """
    Analyze cultural identity and operating system.
    
    Analyzes:
    - Civilizational roots
    - Religious/philosophical foundations
    - Cultural axes (individualist/collectivist, etc)
    - Founding narratives
    """
    
    def __init__(self, engine: WARTRADEngine):
        self.engine = engine
    
    def analyze_identity(self, country_name: str) -> IdentityLayer:
        """
        Extract cultural identity layer.
        
        Args:
            country_name: Nation to analyze
        
        Returns:
            IdentityLayer object
        """
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return IdentityLayer(civilizational_root=None)
        
        country_data = self.engine.unps_data[country_key]
        return self.engine._build_identity_layer(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate cultural identity report."""
        identity = self.analyze_identity(country_name)
        
        report = f"CULTURE AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"CIVILIZATIONAL ROOT: {identity.civilizational_root.value.upper()}\n"
        report += f"DOMINANT RELIGION: {identity.dominant_religion.value if identity.dominant_religion else 'N/A'}\n\n"
        
        if identity.secondary_religions:
            report += "SECONDARY RELIGIONS:\n"
            for rel in identity.secondary_religions:
                report += f"  - {rel.value}\n"
            report += "\n"
        
        report += "CULTURAL OPERATING SYSTEM:\n"
        report += "-" * 60 + "\n"
        for axis in identity.cultural_axes:
            report += f"  - {axis.value.upper()}\n"
        report += "\n"
        
        if identity.empire_lineages:
            report += "EMPIRE LINEAGES:\n"
            for empire in identity.empire_lineages:
                report += f"  - {empire.value}\n"
            report += "\n"
        
        if identity.founding_narrative:
            report += "FOUNDING NARRATIVE:\n"
            report += "-" * 60 + "\n"
            report += f"{identity.founding_narrative}\n\n"
        
        report += "CULTURAL PROFILE:\n"
        report += "-" * 60 + "\n"
        report += f"  Individualist: {'YES' if identity.is_individualist() else 'NO'}\n"
        report += f"  Expansionist: {'YES' if identity.is_expansionist() else 'NO'}\n"
        report += f"  Centralized: {'YES' if identity.is_centralized() else 'NO'}\n"
        
        return report


# ============================================================================
# AGENT 3: GEO AGENT
# ============================================================================

class GeoAgent:
    """
    Analyze strategic geography and power projection.
    
    Analyzes:
    - Geographic importance (trade routes, resources)
    - Defensive strength (terrain, barriers)
    - Offensive projection (sea lanes, reach)
    - Strategic vulnerabilities
    """
    
    def __init__(self, engine: WARTRADEngine):
        self.engine = engine
    
    def analyze_geography(self, country_name: str) -> GeographicPowerIndex:
        """
        Calculate Geographic Power Index.
        
        Args:
            country_name: Nation to analyze
        
        Returns:
            GeographicPowerIndex object
        """
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return GeographicPowerIndex()
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_gpi(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate geographic power analysis report."""
        gpi = self.analyze_geography(country_name)
        
        report = f"GEO AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += "GEOGRAPHIC POWER INDEX (GPI)\n"
        report += "-" * 60 + "\n"
        report += f"  Composite Score: {gpi.composite_power_score():.1f}/100\n"
        report += f"  Importance Score: {gpi.importance_score:.1f}/100\n"
        report += f"  Defensive Strength: {gpi.defensive_strength:.1f}/100\n"
        report += f"  Offensive Projection: {gpi.offensive_projection:.1f}/100\n\n"
        
        report += "TERRAIN PROFILE:\n"
        report += "-" * 60 + "\n"
        for terrain in gpi.terrain_types:
            report += f"  - {terrain.value}\n"
        report += "\n"
        
        if gpi.choke_points_controlled:
            report += f"CHOKE POINTS CONTROLLED ({len(gpi.choke_points_controlled)}):\n"
            report += "-" * 60 + "\n"
            for choke in gpi.choke_points_controlled[:5]:
                report += f"  - {choke}\n"
            report += "\n"
        
        report += "STRATEGIC ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        report += f"  Resource Access: {gpi.resource_access_score:.1f}/100\n"
        report += f"  Border Vulnerability: {gpi.border_vulnerability_score:.1f}/100\n"
        report += f"  Territory Depth: {gpi.depth_of_territory:.1f}/100\n\n"
        
        report += "GEOGRAPHIC CAPABILITIES:\n"
        report += "-" * 60 + "\n"
        report += f"  Fortress Nation: {'YES' if gpi.is_fortress_nation() else 'NO'}\n"
        report += f"  Regional Hegemon Capable: {'YES' if gpi.is_regional_hegemon_capable() else 'NO'}\n"
        
        return report


# ============================================================================
# AGENT 4: DOCTRINE AGENT
# ============================================================================

class DoctrineAgent:
    """
    Analyze military doctrine and tactical preferences.
    
    Analyzes:
    - Historical warfare styles
    - Modern military doctrines
    - Tactical biases (aggressive/defensive)
    - Technology reliance
    - Casualty tolerance
    """
    
    def __init__(self, engine: WARTRADEngine):
        self.engine = engine
    
    def analyze_doctrine(self, country_name: str) -> WarfareDoctrine:
        """
        Extract military doctrine profile.
        
        Args:
            country_name: Nation to analyze
        
        Returns:
            WarfareDoctrine object
        """
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return WarfareDoctrine()
        
        country_data = self.engine.unps_data[country_key]
        return self.engine._build_doctrine(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate military doctrine report."""
        doctrine = self.analyze_doctrine(country_name)
        
        report = f"DOCTRINE AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += "HISTORICAL WARFARE STYLES:\n"
        report += "-" * 60 + "\n"
        for style in doctrine.historical_styles:
            report += f"  - {style.value}\n"
        if not doctrine.historical_styles:
            report += "  (No data)\n"
        report += "\n"
        
        report += "MODERN MILITARY DOCTRINES:\n"
        report += "-" * 60 + "\n"
        for modern in doctrine.modern_doctrines:
            report += f"  - {modern.value}\n"
        if not doctrine.modern_doctrines:
            report += "  (No data)\n"
        report += "\n"
        
        report += "TACTICAL PROFILE:\n"
        report += "-" * 60 + "\n"
        report += f"  Tactical Bias: {doctrine.tactical_bias.value if doctrine.tactical_bias else 'N/A'}\n"
        report += f"  Casualty Tolerance: {doctrine.casualty_tolerance:.1f}/100\n"
        report += f"  Technology Reliance: {doctrine.technology_reliance:.1f}/100\n"
        report += f"  Speed vs Endurance: {doctrine.speed_vs_endurance:.1f}/100 (0=speed, 100=endurance)\n\n"
        
        report += "DOCTRINE CHARACTERISTICS:\n"
        report += "-" * 60 + "\n"
        report += f"  Favors Asymmetric Warfare: {'YES' if doctrine.favors_asymmetric() else 'NO'}\n"
        report += f"  Nuclear Capability: {'YES' if doctrine.has_nuclear_capability() else 'NO'}\n"
        
        return report


# ============================================================================
# AGENT 5: SYNTHESIS AGENT
# ============================================================================

class SynthesisAgent:
    """
    Synthesize complete WARTRAD-X profile from all components.
    
    Aggregates:
    - Identity (from CultureAgent)
    - Trauma (from HistoryAgent)
    - Doctrine (from DoctrineAgent)
    - Geography (from GeoAgent)
    - Psychology (calculated)
    - Pressure points (calculated)
    - Alliances (from TPINS)
    - War outlook (composite scoring)
    """
    
    def __init__(self, engine: WARTRADEngine):
        self.engine = engine
    
    def synthesize_profile(self, country_name: str) -> Optional[WARTRADProfile]:
        """
        Generate complete WARTRAD-X profile.
        
        Args:
            country_name: Nation to analyze
        
        Returns:
            Complete WARTRADProfile
        """
        return self.engine.generate_profile(country_name)
    
    def generate_executive_summary(self, profile: WARTRADProfile) -> str:
        """
        Generate executive summary of complete profile.
        
        Args:
            profile: WARTRADProfile object
        
        Returns:
            Formatted executive summary
        """
        report = "WARTRAD-X EXECUTIVE SUMMARY\n"
        report += "=" * 60 + "\n\n"
        
        report += f"NATION: {profile.country_name} ({profile.iso_code})\n"
        report += f"PROFILE VERSION: {profile.profile_version}\n"
        report += f"GENERATED: {profile.generated_at.strftime('%Y-%m-%d %H:%M')}\n"
        report += f"CONFIDENCE: {profile.confidence_score:.1f}%\n\n"
        
        # One-line summary
        report += "PROFILE SUMMARY:\n"
        report += "-" * 60 + "\n"
        report += profile.summary() + "\n\n"
        
        # Identity
        report += "1. IDENTITY LAYER\n"
        report += "-" * 60 + "\n"
        report += f"  Civilization: {profile.identity.civilizational_root.value}\n"
        report += f"  Religion: {profile.identity.dominant_religion.value if profile.identity.dominant_religion else 'N/A'}\n"
        report += f"  Cultural OS: {', '.join([c.value for c in profile.identity.cultural_axes[:3]])}\n\n"
        
        # Trauma
        report += "2. GENERATIONAL TRAUMA\n"
        report += "-" * 60 + "\n"
        report += f"  Intensity: {profile.trauma.trauma_intensity_score:.1f}/100\n"
        report += f"  Primary Type: {profile.trauma.primary_trauma_type.value if profile.trauma.primary_trauma_type else 'N/A'}\n"
        report += f"  Foundational Events: {len(profile.trauma.foundational_trauma)}\n"
        report += f"  Modern Events: {len(profile.trauma.modern_trauma)}\n\n"
        
        # Doctrine
        report += "3. WARFARE DOCTRINE\n"
        report += "-" * 60 + "\n"
        report += f"  Historical: {', '.join([h.value for h in profile.doctrine.historical_styles[:2]]) if profile.doctrine.historical_styles else 'N/A'}\n"
        report += f"  Modern: {', '.join([m.value for m in profile.doctrine.modern_doctrines[:2]]) if profile.doctrine.modern_doctrines else 'N/A'}\n"
        report += f"  Tactical Bias: {profile.doctrine.tactical_bias.value if profile.doctrine.tactical_bias else 'N/A'}\n"
        report += f"  Nuclear: {'YES' if profile.doctrine.has_nuclear_capability() else 'NO'}\n\n"
        
        # Psychology
        report += "4. PSYCHOLOGICAL PROFILE\n"
        report += "-" * 60 + "\n"
        report += f"  Risk Tolerance: {profile.psychology.risk_tolerance:.1f}/100\n"
        report += f"  Time Horizon: {profile.psychology.time_horizon:.1f}/100 (0=short-term, 100=generational)\n"
        report += f"  Escalation Willingness: {profile.psychology.escalation_willingness:.1f}/100\n"
        report += f"  Narrative Control: {profile.psychology.narrative_control_importance:.1f}/100\n\n"
        
        # GPI
        report += "5. GEOGRAPHIC POWER INDEX (GPI)\n"
        report += "-" * 60 + "\n"
        report += f"  Composite: {profile.geography.composite_power_score():.1f}/100\n"
        report += f"  Importance: {profile.geography.importance_score:.1f}/100\n"
        report += f"  Defense: {profile.geography.defensive_strength:.1f}/100\n"
        report += f"  Offense: {profile.geography.offensive_projection:.1f}/100\n"
        report += f"  Fortress Nation: {'YES' if profile.geography.is_fortress_nation() else 'NO'}\n\n"
        
        # Pressure points
        report += "6. STRATEGIC PRESSURE POINTS\n"
        report += "-" * 60 + "\n"
        report += f"  Vulnerability Score: {profile.pressure_points.overall_vulnerability_score():.1f}/100\n"
        report += f"  Total Pressure Points: {len(profile.pressure_points.pressure_points)}\n"
        top_3 = sorted(profile.pressure_points.pressure_points, key=lambda p: -p.severity)[:3]
        if top_3:
            report += "  Top 3 Vulnerabilities:\n"
            for p in top_3:
                report += f"    - {p.name} ({p.category}): {p.severity:.1f}/100\n"
        report += "\n"
        
        # Alliances
        report += "7. ALLIANCE + ENEMY MATRIX\n"
        report += "-" * 60 + "\n"
        report += f"  Core Allies: {len(profile.alliances.core_allies)} ({', '.join(profile.alliances.core_allies[:3])}...)\n" if profile.alliances.core_allies else "  Core Allies: 0\n"
        report += f"  Historical Enemies: {len(profile.alliances.historical_enemies)} ({', '.join(profile.alliances.historical_enemies[:3])}...)\n" if profile.alliances.historical_enemies else "  Historical Enemies: 0\n"
        report += f"  Alliance Reliability: {profile.alliances.alliance_reliability_score:.1f}/100\n"
        report += f"  Isolated: {'YES' if profile.alliances.is_isolated() else 'NO'}\n\n"
        
        # War outlook
        report += "8. MODERN WAR OUTLOOK SCORECARD\n"
        report += "-" * 60 + "\n"
        report += f"  War Likelihood: {profile.war_outlook.war_likelihood_index:.1f}/100\n"
        report += f"  Escalation Probability: {profile.war_outlook.escalation_probability:.1f}/100\n"
        report += f"  Defensive Resilience: {profile.war_outlook.defensive_resilience:.1f}/100\n"
        report += f"  Expansion Potential: {profile.war_outlook.expansion_potential:.1f}/100\n"
        report += f"  Nuclear Threshold: {profile.war_outlook.nuclear_threshold:.1f}/100 (higher=faster)\n"
        report += f"  THREAT LEVEL: {profile.war_outlook.overall_threat_level()}\n"
        
        return report


# ============================================================================
# ORCHESTRATOR
# ============================================================================

class WARTRADOrchestrator:
    """
    Orchestrate 5-agent swarm for complete warfare profiling.
    
    Agent sequence:
    1. Load data (SCIPS, UNPS, TPINS)
    2. Parallel agent execution:
       - HistoryAgent → Trauma
       - CultureAgent → Identity
       - GeoAgent → GPI
       - DoctrineAgent → Warfare styles
    3. SynthesisAgent → Complete profile
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        """Initialize orchestrator with shared engine."""
        from pathlib import Path
        self.engine = WARTRADEngine(Path(data_dir) if data_dir else None)
        
        # Initialize agents
        self.history_agent = HistoryAgent(self.engine)
        self.culture_agent = CultureAgent(self.engine)
        self.geo_agent = GeoAgent(self.engine)
        self.doctrine_agent = DoctrineAgent(self.engine)
        self.synthesis_agent = SynthesisAgent(self.engine)
    
    def run_full_analysis(self, country_name: str) -> WARTRADProfile:
        """
        Run complete WARTRAD-X analysis.
        
        Args:
            country_name: Nation to profile
        
        Returns:
            Complete WARTRADProfile
        """
        # Load data
        self.engine.load_unps_data()
        self.engine.load_scips_data()
        self.engine.load_tpins_data()
        
        # Generate profile (synthesis agent coordinates)
        profile = self.synthesis_agent.synthesize_profile(country_name)
        
        return profile
    
    def generate_all_reports(self, country_name: str) -> Dict[str, str]:
        """
        Generate reports from all agents.
        
        Args:
            country_name: Nation to analyze
        
        Returns:
            Dict with keys: history, culture, geo, doctrine, synthesis
        """
        profile = self.run_full_analysis(country_name)
        
        if not profile:
            return {}
        
        return {
            "history": self.history_agent.generate_report(country_name),
            "culture": self.culture_agent.generate_report(country_name),
            "geo": self.geo_agent.generate_report(country_name),
            "doctrine": self.doctrine_agent.generate_report(country_name),
            "synthesis": self.synthesis_agent.generate_executive_summary(profile)
        }
