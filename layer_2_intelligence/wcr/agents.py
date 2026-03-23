"""
WCR-100 v1.0 — Specialist Agent Swarm
======================================

7-agent swarm for warfare confidence rating:
1. NarrativeAgent — Analyze national myth, media control, victory framing
2. AllyAgent — Assess alliance strength, treaties, nuclear umbrella
3. ProxyAgent — Evaluate proxy networks, influence operations
4. ResourceAgent — Calculate resource independence and war economy
5. LogisticsAgent — Assess military supply chains and sustainment
6. EconomicAgent — Evaluate sanction resistance and currency power
7. GeoInsulationAgent — Analyze geographic protection and strategic depth

Plus:
- SynthesisAgent — Aggregate all components into final WCR rating
- WCROrchestrator — Coordinate swarm execution

Each agent specializes in one confidence dimension.
"""

from typing import Dict, Optional

from .models import WCRComponents, WCRModifiers, WCRRating
from .engine import WCREngine


# ============================================================================
# AGENT 1: NARRATIVE AGENT
# ============================================================================

class NarrativeAgent:
    """
    Analyze Narrative Invincibility (NI).
    
    Examines:
    - National myth of superiority
    - Media narrative control
    - Historical victory framing
    - Public morale resilience
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_narrative(self, country_name: str) -> float:
        """Calculate NI score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_narrative_invincibility(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate narrative analysis report."""
        ni_score = self.analyze_narrative(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"NARRATIVE AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"NARRATIVE INVINCIBILITY (NI): {ni_score:.1f}/100\n\n"
        
        # Tier classification
        if ni_score >= 85:
            tier = "UNTOUCHABLE BELIEF SYSTEM"
        elif ni_score >= 60:
            tier = "STRONG NATIONAL MYTH"
        elif ni_score >= 30:
            tier = "CAUTIOUS CONFIDENCE"
        else:
            tier = "FRACTURED IDENTITY"
        
        report += f"Classification: {tier}\n\n"
        
        # Breakdown
        report += "NARRATIVE BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        founding = country_data.get("founding_narrative", "N/A")
        report += f"  Founding Narrative: {founding[:80]}...\n"
        
        victories = country_data.get("major_victories", [])
        report += f"  Major Victories: {len(victories)}\n"
        
        mythologized = country_data.get("mythologized_narratives", [])
        report += f"  Mythologized Events: {len(mythologized)}\n"
        
        media_freedom = country_data.get("media_freedom_score", 50.0)
        report += f"  Media Control: {100 - media_freedom:.1f}/100\n"
        
        unity = country_data.get("national_unity", 50.0)
        report += f"  National Unity: {unity:.1f}/100\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if ni_score > 80:
            report += "  Nation exhibits strong belief in invincibility. Narrative deeply\n"
            report += "  embedded in national psyche. High confidence in victory.\n"
        elif ni_score > 50:
            report += "  Moderate national myth strength. Some confidence but not\n"
            report += "  absolute certainty. Vulnerable to narrative disruption.\n"
        else:
            report += "  Weak or fractured national narrative. Low confidence in\n"
            report += "  victory. Morale vulnerable under pressure.\n"
        
        return report


# ============================================================================
# AGENT 2: ALLY AGENT
# ============================================================================

class AllyAgent:
    """
    Analyze Ally Shield (AS).
    
    Examines:
    - Formal military alliances
    - Defense treaties
    - Nuclear umbrella access
    - Alliance reliability
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_allies(self, country_name: str) -> float:
        """Calculate AS score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_ally_shield(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate alliance analysis report."""
        as_score = self.analyze_allies(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"ALLY AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"ALLY SHIELD (AS): {as_score:.1f}/100\n\n"
        
        # Tier classification
        if as_score >= 80:
            tier = "STRONG DEFENSE BLOC"
        elif as_score >= 50:
            tier = "LOOSE ALLIANCES"
        else:
            tier = "ISOLATED"
        
        report += f"Classification: {tier}\n\n"
        
        # Breakdown
        report += "ALLIANCE BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        alliances = country_data.get("alliances", [])
        report += f"  Formal Alliances: {', '.join(alliances) if alliances else 'None'}\n"
        
        treaties = country_data.get("defense_treaties", [])
        report += f"  Defense Treaties: {len(treaties)}\n"
        
        nuclear_umbrella = country_data.get("nuclear_umbrella", False)
        report += f"  Nuclear Umbrella: {'YES' if nuclear_umbrella else 'NO'}\n"
        
        core_allies = country_data.get("core_allies", [])
        report += f"  Core Allies: {len(core_allies)}\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if as_score > 80:
            report += "  Strong alliance protection. Multiple allies will intervene.\n"
            report += "  High confidence in external support during conflict.\n"
        elif as_score > 50:
            report += "  Moderate alliances. Some support likely but not guaranteed.\n"
            report += "  Partial confidence in ally intervention.\n"
        else:
            report += "  Weak or no alliances. Must fight alone. Low confidence\n"
            report += "  in external support. Isolation is critical vulnerability.\n"
        
        return report


# ============================================================================
# AGENT 3: PROXY AGENT
# ============================================================================

class ProxyAgent:
    """
    Analyze Proxy Network (PR).
    
    Examines:
    - Militia groups controlled
    - Foreign influence operations
    - Intelligence reach
    - Destabilization capability
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_proxies(self, country_name: str) -> float:
        """Calculate PR score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_proxy_network(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate proxy network analysis report."""
        pr_score = self.analyze_proxies(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"PROXY AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"PROXY NETWORK (PR): {pr_score:.1f}/100\n\n"
        
        # Tier classification
        if pr_score >= 80:
            tier = "GLOBAL PROXY CAPABILITY"
        elif pr_score >= 50:
            tier = "REGIONAL PROXIES"
        else:
            tier = "NO PROXY NETWORK"
        
        report += f"Classification: {tier}\n\n"
        
        # Breakdown
        report += "PROXY BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        proxies = country_data.get("proxy_groups", [])
        report += f"  Militia Groups: {len(proxies)}\n"
        if proxies:
            report += f"    Examples: {', '.join(proxies[:3])}\n"
        
        influence_ops = country_data.get("foreign_influence_operations", 0)
        report += f"  Influence Operations: {influence_ops}\n"
        
        intel_budget = country_data.get("intelligence_budget_billions", 0.0)
        report += f"  Intelligence Budget: ${intel_budget:.1f}B\n"
        
        cyber = country_data.get("cyber_warfare_capability", 0.0)
        report += f"  Cyber Capability: {cyber:.1f}/100\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if pr_score > 70:
            report += "  Extensive proxy network. Can fight without direct involvement.\n"
            report += "  High deniability and strategic flexibility.\n"
        elif pr_score > 40:
            report += "  Moderate proxy capabilities. Some indirect influence.\n"
            report += "  Limited ability to fight through proxies.\n"
        else:
            report += "  Minimal or no proxy network. Must commit directly.\n"
            report += "  No strategic depth through proxies.\n"
        
        return report


# ============================================================================
# AGENT 4: RESOURCE AGENT
# ============================================================================

class ResourceAgent:
    """
    Analyze Resource Control (RC).
    
    Examines:
    - Energy independence
    - Food security
    - Rare materials access
    - War economy sustainment
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_resources(self, country_name: str) -> float:
        """Calculate RC score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_resource_control(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate resource control analysis report."""
        rc_score = self.analyze_resources(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"RESOURCE AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"RESOURCE CONTROL (RC): {rc_score:.1f}/100\n\n"
        
        # Tier
        if rc_score >= 80:
            tier = "SELF-SUSTAINING WAR ECONOMY"
        elif rc_score >= 50:
            tier = "PARTIAL INDEPENDENCE"
        else:
            tier = "FULLY DEPENDENT"
        
        report += f"Classification: {tier}\n\n"
        
        # Breakdown
        report += "RESOURCE BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        oil = country_data.get("oil_production_barrels_day", 0)
        report += f"  Oil Production: {oil:,} barrels/day\n"
        
        food_self = country_data.get("food_self_sufficiency", 50.0)
        report += f"  Food Self-Sufficiency: {food_self:.1f}%\n"
        
        resources = country_data.get("strategic_resources", [])
        report += f"  Strategic Resources: {len(resources)}\n"
        if resources:
            report += f"    Examples: {', '.join(resources[:5])}\n"
        
        industrial = country_data.get("industrial_capacity_score", 50.0)
        report += f"  Industrial Capacity: {industrial:.1f}/100\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if rc_score > 75:
            report += "  Can sustain long war without external resources.\n"
            report += "  High confidence in material endurance.\n"
        elif rc_score > 45:
            report += "  Moderate resource access. Some dependencies.\n"
            report += "  Can fight short conflicts, struggle in prolonged war.\n"
        else:
            report += "  Critical resource dependencies. Cannot sustain war.\n"
            report += "  Vulnerable to blockades and sanctions.\n"
        
        return report


# ============================================================================
# AGENT 5: LOGISTICS AGENT
# ============================================================================

class LogisticsAgent:
    """
    Analyze Military Logistics (ML).
    
    Examines:
    - Supply chain efficiency
    - Deployment speed
    - Maintenance capability
    - Technology integration
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_logistics(self, country_name: str) -> float:
        """Calculate ML score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_military_logistics(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate logistics analysis report."""
        ml_score = self.analyze_logistics(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"LOGISTICS AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"MILITARY LOGISTICS (ML): {ml_score:.1f}/100\n\n"
        
        # Breakdown
        report += "LOGISTICS BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        infrastructure = country_data.get("infrastructure_quality", 50.0)
        report += f"  Infrastructure Quality: {infrastructure:.1f}/100\n"
        
        bases = country_data.get("military_bases_abroad", 0)
        report += f"  Military Bases Abroad: {bases}\n"
        
        defense_budget = country_data.get("defense_budget_billions", 0.0)
        report += f"  Defense Budget: ${defense_budget:.1f}B\n"
        
        tech = country_data.get("military_tech_level", 50.0)
        report += f"  Tech Level: {tech:.1f}/100\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if ml_score > 80:
            report += "  World-class logistics. Can deploy and sustain anywhere.\n"
            report += "  Reality matches narrative confidence.\n"
        elif ml_score > 50:
            report += "  Adequate logistics for regional operations.\n"
            report += "  Limited global reach.\n"
        else:
            report += "  CRITICAL: Poor logistics. Cannot sustain operations.\n"
            report += "  If narrative > logistics, apply overconfidence penalty.\n"
        
        return report


# ============================================================================
# AGENT 6: ECONOMIC AGENT
# ============================================================================

class EconomicAgent:
    """
    Analyze Economic Insulation (EI).
    
    Examines:
    - Sanction resistance
    - Currency dominance
    - Trade network redundancy
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_economy(self, country_name: str) -> float:
        """Calculate EI score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_economic_insulation(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate economic insulation analysis report."""
        ei_score = self.analyze_economy(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"ECONOMIC AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"ECONOMIC INSULATION (EI): {ei_score:.1f}/100\n\n"
        
        # Breakdown
        report += "ECONOMIC BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        sanction_res = country_data.get("sanction_resilience", 50.0)
        report += f"  Sanction Resistance: {sanction_res:.1f}/100\n"
        
        reserve_curr = country_data.get("reserve_currency", False)
        report += f"  Reserve Currency: {'YES' if reserve_curr else 'NO'}\n"
        
        gdp = country_data.get("gdp_billions_usd", 0.0)
        report += f"  GDP: ${gdp:.1f}B\n"
        
        trade_partners = country_data.get("trade_partners", [])
        report += f"  Trade Partners: {len(trade_partners)}\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if ei_score > 80:
            report += "  Economy can withstand heavy sanctions.\n"
            report += "  War costs manageable.\n"
        else:
            report += "  Vulnerable to economic pressure.\n"
            report += "  War costs may be prohibitive.\n"
        
        return report


# ============================================================================
# AGENT 7: GEO INSULATION AGENT
# ============================================================================

class GeoInsulationAgent:
    """
    Analyze Geographic Insulation (GI).
    
    Examines:
    - Natural protection
    - Distance from enemies
    - Border exposure
    - Strategic depth
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def analyze_geography(self, country_name: str) -> float:
        """Calculate GI score."""
        country_key = country_name.lower()
        
        if country_key not in self.engine.unps_data:
            return 0.0
        
        country_data = self.engine.unps_data[country_key]
        return self.engine.calculate_geographic_insulation(country_data)
    
    def generate_report(self, country_name: str) -> str:
        """Generate geographic insulation analysis report."""
        gi_score = self.analyze_geography(country_name)
        country_key = country_name.lower()
        country_data = self.engine.unps_data.get(country_key, {})
        
        report = f"GEO INSULATION AGENT ANALYSIS: {country_name}\n"
        report += "=" * 60 + "\n\n"
        
        report += f"GEOGRAPHIC INSULATION (GI): {gi_score:.1f}/100\n\n"
        
        # Breakdown
        report += "GEOGRAPHIC BREAKDOWN:\n"
        report += "-" * 60 + "\n"
        
        terrain = country_data.get("terrain_types", [])
        report += f"  Terrain: {', '.join(terrain[:3])}\n"
        
        hostile = country_data.get("hostile_borders", 0)
        total = len(country_data.get("borders", []))
        report += f"  Hostile Borders: {hostile}/{total}\n"
        
        land_area = country_data.get("land_area_km2", 0)
        report += f"  Land Area: {land_area:,} km²\n\n"
        
        # Assessment
        report += "ASSESSMENT:\n"
        report += "-" * 60 + "\n"
        if gi_score > 80:
            report += "  Strong natural defenses. Hard to invade.\n"
        else:
            report += "  Exposed. Vulnerable to invasion.\n"
        
        return report


# ============================================================================
# SYNTHESIS AGENT
# ============================================================================

class SynthesisAgent:
    """
    Synthesize complete WCR rating from all components.
    """
    
    def __init__(self, engine: WCREngine):
        self.engine = engine
    
    def synthesize_wcr(self, country_name: str) -> Optional[WCRRating]:
        """Generate complete WCR rating."""
        return self.engine.calculate_wcr(country_name)
    
    def generate_executive_summary(self, rating: WCRRating) -> str:
        """Generate WCR executive summary."""
        report = "WCR-100 EXECUTIVE SUMMARY\n"
        report += "=" * 60 + "\n\n"
        
        report += f"NATION: {rating.country_name} ({rating.iso_code})\n"
        report += f"WCR SCORE: {rating.adjusted_score:.1f}/100 (Raw: {rating.raw_score:.1f})\n"
        report += f"TIER: {rating.tier.value.upper()}\n"
        report += f"CONFIDENCE: {rating.confidence_level:.1f}%\n\n"
        
        # One-line summary
        report += rating.summary() + "\n\n"
        
        # Component breakdown
        report += "COMPONENT SCORES:\n"
        report += "-" * 60 + "\n"
        report += f"  NI (Narrative Invincibility):    {rating.components.ni:.1f}/100\n"
        report += f"  AS (Ally Shield):                {rating.components.as_score:.1f}/100\n"
        report += f"  PR (Proxy Network):              {rating.components.pr:.1f}/100\n"
        report += f"  RC (Resource Control):           {rating.components.rc:.1f}/100\n"
        report += f"  ML (Military Logistics):         {rating.components.ml:.1f}/100\n"
        report += f"  EI (Economic Insulation):        {rating.components.ei:.1f}/100\n"
        report += f"  GI (Geographic Insulation):      {rating.components.gi:.1f}/100\n\n"
        
        # Modifiers
        report += "FAILSAFE MODIFIERS:\n"
        report += "-" * 60 + "\n"
        if rating.modifiers.overconfidence_penalty > 0:
            report += f"  Overconfidence Penalty: -{rating.modifiers.overconfidence_penalty:.0f}\n"
            report += f"    Reason: {rating.modifiers.overconfidence_reason}\n"
        if rating.modifiers.isolation_penalty:
            report += f"  Isolation Penalty: WCR capped at 65\n"
            report += f"    Reason: {rating.modifiers.isolation_reason}\n"
        if rating.modifiers.multifront_risk_penalty > 0:
            report += f"  Multi-Front Risk: -{rating.modifiers.multifront_risk_penalty:.0f}\n"
            report += f"    Reason: {rating.modifiers.multifront_reason}\n"
        if rating.modifiers.total_penalty() == 0 and not rating.modifiers.isolation_penalty:
            report += "  No penalties applied.\n"
        report += "\n"
        
        # Interpretation
        report += "TACTICAL INTERPRETATION:\n"
        report += "-" * 60 + "\n"
        report += rating.get_interpretation() + "\n"
        
        return report


# ============================================================================
# ORCHESTRATOR
# ============================================================================

class WCROrchestrator:
    """
    Orchestrate 7-agent swarm for complete WCR analysis.
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        """Initialize orchestrator with shared engine."""
        from pathlib import Path
        self.engine = WCREngine(Path(data_dir) if data_dir else None)
        
        # Initialize all agents
        self.narrative_agent = NarrativeAgent(self.engine)
        self.ally_agent = AllyAgent(self.engine)
        self.proxy_agent = ProxyAgent(self.engine)
        self.resource_agent = ResourceAgent(self.engine)
        self.logistics_agent = LogisticsAgent(self.engine)
        self.economic_agent = EconomicAgent(self.engine)
        self.geo_agent = GeoInsulationAgent(self.engine)
        self.synthesis_agent = SynthesisAgent(self.engine)
    
    def run_full_analysis(self, country_name: str) -> WCRRating:
        """Run complete WCR analysis."""
        # Load data
        self.engine.load_unps_data()
        
        # Generate rating (synthesis agent coordinates)
        rating = self.synthesis_agent.synthesize_wcr(country_name)
        
        return rating
    
    def generate_all_reports(self, country_name: str) -> Dict[str, str]:
        """Generate reports from all agents."""
        rating = self.run_full_analysis(country_name)
        
        if not rating:
            return {}
        
        return {
            "narrative": self.narrative_agent.generate_report(country_name),
            "ally": self.ally_agent.generate_report(country_name),
            "proxy": self.proxy_agent.generate_report(country_name),
            "resource": self.resource_agent.generate_report(country_name),
            "logistics": self.logistics_agent.generate_report(country_name),
            "economic": self.economic_agent.generate_report(country_name),
            "geo_insulation": self.geo_agent.generate_report(country_name),
            "synthesis": self.synthesis_agent.generate_executive_summary(rating)
        }
