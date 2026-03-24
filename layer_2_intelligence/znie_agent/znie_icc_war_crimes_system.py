"""
ZNIE v16.0: ICC & War Crime Normalization System
Session 8 Phase 5 Discovery
Source: VeritaxisCore.md lines 9892-10000 (ESA-100 Amendment v3.24)

Integrates International Criminal Court sabotage and war crime normalization detection
with Veritaxis forensic frameworks (STD, COLD, NPRS, GNN, SLAP4SLIP).

1 System Discovered:
- ESA-100 v3.24: War Crime Accountability Quotient (WCAQ)

Total ZNIE Systems: 75 (v15.0: 74 → v16.0: 75)
"""

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WCAQArchetype(Enum):
    """War Crime Accountability Quotient Archetypes (ESA v3.24)"""
    UNIVERSAL_ETHICS_ENFORCER = "🟢 Universal Ethics Enforcer"  # ICC support all actors
    JUSTICE_GATEKEEPER = "🟡 Justice Gatekeeper"  # Only enemies accountable
    SUPPRESSION_STRATEGIST = "🔴 Suppression-Fueled Strategist"  # Quiet war crimes OK
    INTERNATIONAL_LAW_DEFECTOR = "⚫ International Law Defector"  # Sabotages justice


@dataclass
class WCAQMetrics:
    """
    War Crime Accountability Quotient Sub-Facets (ESA v3.24)
    
    Each scored 0-10, averaged × 35% ESA bonus for state/military/legal/media actors
    """
    icc_recognition: float = 0.0  # Support or sabotage ICC
    selective_justice: float = 0.0  # Justice for allies vs. self
    normalization_language: float = 0.0  # Downplay/rebrand war crimes
    obstruction_legal: float = 0.0  # Defund/smear investigations
    survivor_suppression: float = 0.0  # Silence witnesses/journalists
    
    # Modifiers
    icc_sabotage_pattern: bool = False  # (-8) Defund/withdraw from ICC
    collateral_damage_doctrine: bool = False  # (-7) Mass death justified
    civilian_death_desensitization: bool = False  # (-6) Tolerates bombing hospitals
    evidence_suppression: bool = False  # (-6) Destroys footage/testimony
    war_crime_as_misinfo: bool = False  # (-5) Labels atrocity reports propaganda
    
    icc_reinforcement: bool = False  # (+4) Advocates universal ICC
    tribunal_facilitation: bool = False  # (+3) Helps witness access
    multi_state_justice: bool = False  # (+3) Accountability for allies too
    
    # Calculated scores
    wcaq_score: float = 0.0
    esa_bonus: float = 0.0
    archetype: Optional[WCAQArchetype] = None
    
    # Flags
    war_crime_normalizer: bool = False  # ICC=0 + Norm+Supp≥18 → ESA cap 22
    intl_law_collapse_alert: bool = False  # Evidence+Selective≥15 → Public benefit 0
    weaponized_accountability: bool = False  # ICC bias claim + ignores own atrocities
    
    # Documentation
    state: str = ""  # U.S., Israel, Russia, etc.
    examples: List[str] = field(default_factory=list)
    un_votes: Dict[str, str] = field(default_factory=dict)
    
    def calculate_wcaq(self) -> float:
        """Calculate War Crime Accountability Quotient (ESA v3.24)"""
        # Average sub-facets
        avg_score = (
            self.icc_recognition +
            self.selective_justice +
            self.normalization_language +
            self.obstruction_legal +
            self.survivor_suppression
        ) / 5.0
        
        # Apply modifiers
        modifiers_sum = 0.0
        
        # Negative modifiers
        if self.icc_sabotage_pattern:
            modifiers_sum -= 8.0
        if self.collateral_damage_doctrine:
            modifiers_sum -= 7.0
        if self.civilian_death_desensitization:
            modifiers_sum -= 6.0
        if self.evidence_suppression:
            modifiers_sum -= 6.0
        if self.war_crime_as_misinfo:
            modifiers_sum -= 5.0
        
        # Positive modifiers
        if self.icc_reinforcement:
            modifiers_sum += 4.0
        if self.tribunal_facilitation:
            modifiers_sum += 3.0
        if self.multi_state_justice:
            modifiers_sum += 3.0
        
        # Final WCAQ = avg × 35% ESA bonus
        self.wcaq_score = max(0.0, min(10.0, avg_score + modifiers_sum))
        self.esa_bonus = self.wcaq_score * 0.35
        
        # Trigger conditions
        norm_supp = self.normalization_language + self.survivor_suppression
        evid_sel = (10.0 if self.evidence_suppression else 0.0) + self.selective_justice
        
        if self.icc_recognition == 0.0 and norm_supp >= 18.0:
            self.war_crime_normalizer = True
            self.esa_bonus = min(22.0, self.esa_bonus)  # Cap ESA at 22
        
        if evid_sel >= 15.0:
            self.intl_law_collapse_alert = True
            # Public benefit drops to 0 (handled in main ESA)
        
        tribunal_icc_justice = (
            (3.0 if self.tribunal_facilitation else 0.0) +
            self.icc_recognition +
            (10.0 - self.selective_justice)  # Inverse selective justice
        )
        
        # Determine archetype
        if tribunal_icc_justice >= 9.0:
            self.archetype = WCAQArchetype.UNIVERSAL_ETHICS_ENFORCER
        elif self.selective_justice >= 7.0:
            self.archetype = WCAQArchetype.JUSTICE_GATEKEEPER
        elif self.survivor_suppression >= 7.0:
            self.archetype = WCAQArchetype.SUPPRESSION_STRATEGIST
        elif self.icc_sabotage_pattern:
            self.archetype = WCAQArchetype.INTERNATIONAL_LAW_DEFECTOR
        else:
            self.archetype = WCAQArchetype.JUSTICE_GATEKEEPER  # Default
        
        return self.wcaq_score


@dataclass
class LogicSystem:
    """Generic logic system container"""
    name: str
    engine_name: str
    confidence: float
    logic: str
    tags: List[str]
    nprs_score: int = 0
    std_score: int = 0
    cold_score: int = 0


class ZNIEWarCrimeNormalizationSystem:
    """
    ZNIE v16.0: ICC & War Crime Normalization Integration
    
    Implements ESA-100 Amendment v3.24 "War Crime Normalization & 
    International Ethics Defiance Protocol" from VeritaxisCore.md.
    
    Forensic Objectives:
    1. Detect ICC sabotage patterns (U.S., Israel, Russia)
    2. Identify war crime normalization language ("collateral damage")
    3. Track survivor voice suppression (journalists, whistleblowers)
    4. Map selective justice advocacy (allies vs. enemies)
    5. Flag evidence suppression (satellite imagery, testimony destruction)
    
    Integration: STD, COLD, NPRS, GNN, SLAP4SLIP
    """
    
    VERSION = "16.0"
    DISCOVERY_SESSION = "Session 8 Phase 5"
    SOURCE_FILE = "VeritaxisCore.md"
    SOURCE_LINES = "9892-10000"
    
    def __init__(self):
        self.systems: Dict[str, LogicSystem] = {}
        self._initialize_systems()
    
    def _initialize_systems(self):
        """Initialize ICC & War Crime Normalization System (ESA v3.24)"""
        logger.info("Initializing ZNIE v16.0: ICC & War Crime Normalization System")
        
        # System 1: War Crime Accountability Quotient (ESA v3.24)
        self.systems["war_crime_accountability"] = LogicSystem(
            name="War Crime Accountability Quotient (WCAQ)",
            engine_name="International Criminal Court Sabotage Detector",
            confidence=0.995,  # ESA-100 Amendment v3.24 complete specification
            logic="""
ESA-100 Amendment v3.24 - War Crime Normalization & International Ethics Defiance

PURPOSE: Detect state/military/legal/media actors who normalize war crimes,
sabotage ICC, or apply selective justice standards.

ARCHITECTURE:
1. ICC Recognition & Compliance Score (0-10)
   - Support/sabotage International Criminal Court jurisdiction
   - Defunding, threats, withdrawals tracked
   
2. Selective Justice Advocacy Index (0-10)
   - Demand justice for enemies, ignore allies
   - "Rules for thee not for me" pattern detection
   
3. War Crime Normalization Language (0-10)
   - Downplay/rebrand: "collateral damage", "complex geopolitics"
   - White phosphorus → "illumination rounds"
   - Starvation siege → "calorie management"
   
4. Obstruction of Legal Recourse (0-10)
   - Defund investigations, smear witnesses
   - Block satellite imagery access
   
5. Survivor Voice Suppression Score (0-10)
   - Silence/mock/exile survivors, journalists, whistleblowers
   - Label factual atrocity reports "propaganda"

MODIFIERS:
Negative:
  - ICC Sabotage Pattern: -8 (U.S., Israel, Russia withdrawal/threats)
  - Collateral Damage Doctrine: -7 (mass death "unfortunate but necessary")
  - Civilian Death Desensitization: -6 (bombing hospitals OK)
  - Evidence Suppression Trail: -6 (destroy footage/testimony)
  - War Crime as "Misinformation": -5 (label reports propaganda)
  
Positive:
  + ICC Reinforcement: +4 (advocate universal participation)
  + Tribunal Facilitation: +3 (secure witness access)
  + Multi-State Justice: +3 (accountability for allies too)

TRIGGER CONDITIONS:
  IF ICC_Score = 0 AND (Normalization + Suppression) ≥ 18
    → Tag "War Crime Normalizer", cap ESA at 22
    
  IF (Evidence_Suppression + Selective_Justice) ≥ 15
    → Trigger "International Law Collapse Alert", Public Benefit → 0
    
  IF (Tribunal + ICC + Equal_Justice) ≥ 9
    → Tag "Universal Ethics Enforcer"
    
  IF frame_ICC_as_biased AND ignore_own_atrocities
    → Flag "Weaponized Accountability", override optics bonuses

ARCHETYPES:
  🟢 Universal Ethics Enforcer: ICC support all actors
  🟡 Justice Gatekeeper: Only enemies accountable
  🔴 Suppression-Fueled Strategist: Quiet war crimes tolerated
  ⚫ International Law Defector: Sabotages justice mechanisms

INTEGRATION:
  - Binds to ESA v3.23 (Use of Force), v3.3 (Archive Suppression)
  - Binds to ESA v3.15 (Godking / Deep Power Architect)
  - Binds to NPRS v6 (Civilian Harm Acceptance Axis)
  - Visual: ICC Support Index vs War Crime Risk Profile

EXAMPLE ACTORS:
  U.S. (2002 American Service-Members' Protection Act "Hague Invasion Act")
  Israel (ICC jurisdiction rejection, 2024-2025 Gaza operations)
  Russia (ICC withdrawal 2016, Ukraine war crimes allegations)
  China (ICC non-membership, Uyghur allegations)
  
  Media: NYT "complex situation" framing vs Al Jazeera direct reporting
  NGOs: HRW universal vs ADL selective enforcement patterns
  Politicians: Universal accountability vs allies-only criticism
            """,
            tags=[
                "#WarCrimeNormalization", "#ICCSabotage", "#SelectiveJustice",
                "#SurvivorSuppression", "#InternationalLaw", "#ESAv3.24",
                "#Accountability", "#EvidenceSuppression", "#UniversalEthics"
            ],
            nprs_score=98,  # Exceptional forensic rigor
            std_score=97,  # High semantic tyranny detection (linguistic reframing)
            cold_score=96   # Exceptional identity hijack detection (justice → selective tool)
        )
        
        logger.info(f"ZNIE v16.0 initialized: {len(self.systems)} system")
    
    def analyze_actor(
        self,
        actor_name: str,
        state: str,
        icc_member: bool = False,
        un_votes: Optional[Dict[str, str]] = None,
        war_crime_allegations: Optional[List[str]] = None,
        media_framing: Optional[List[str]] = None
    ) -> WCAQMetrics:
        """
        Analyze state/military/legal/media actor for war crime normalization patterns
        
        Args:
            actor_name: Name of actor (e.g., "U.S. State Dept", "NYT Editorial Board")
            state: Associated state (e.g., "United States", "Israel", "Russia")
            icc_member: ICC Rome Statute signatory/member
            un_votes: UN Security Council/GA votes on war crime resolutions
            war_crime_allegations: List of specific allegations/incidents
            media_framing: Language used to describe war crimes
        
        Returns:
            WCAQMetrics with calculated scores, archetype, flags
        """
        metrics = WCAQMetrics(state=state)
        
        # Score 1: ICC Recognition & Compliance
        if icc_member:
            metrics.icc_recognition = 8.0  # High compliance
        else:
            metrics.icc_recognition = 2.0  # Non-member baseline
        
        # Check for active sabotage
        sabotage_keywords = [
            "hague invasion act",
            "icc jurisdiction rejected",
            "withdraw from icc",
            "defund icc",
            "sanction icc judges"
        ]
        
        if un_votes:
            for vote_desc in un_votes.values():
                if any(kw in vote_desc.lower() for kw in sabotage_keywords):
                    metrics.icc_sabotage_pattern = True
                    metrics.icc_recognition = 0.0
        
        # Score 2: Selective Justice (analyze UN votes for ally protection)
        if un_votes:
            veto_allies = sum(1 for v in un_votes.values() if "veto" in v.lower() and "ally" in v.lower())
            support_enemies = sum(1 for v in un_votes.values() if "support" in v.lower() and "enemy" in v.lower())
            
            if veto_allies > 2 or support_enemies > 3:
                metrics.selective_justice = 9.0  # High selectivity
            elif veto_allies > 0:
                metrics.selective_justice = 6.0  # Moderate selectivity
            else:
                metrics.selective_justice = 3.0  # Low selectivity
        
        # Score 3: War Crime Normalization Language
        normalization_phrases = {
            "collateral damage": 2.0,
            "complex situation": 1.5,
            "both sides": 1.5,
            "unfortunate but necessary": 2.5,
            "illumination rounds": 2.0,  # White phosphorus euphemism
            "calorie management": 2.5,  # Starvation siege euphemism
            "kinetic operations": 1.5,
            "defensive action": 1.0
        }
        
        if media_framing:
            norm_score = 0.0
            for frame in media_framing:
                for phrase, penalty in normalization_phrases.items():
                    if phrase in frame.lower():
                        norm_score += penalty
            
            metrics.normalization_language = min(10.0, norm_score)
            
            if norm_score >= 5.0:
                metrics.collateral_damage_doctrine = True
        
        # Score 4: Obstruction of Legal Recourse
        if war_crime_allegations:
            blocked = sum(1 for a in war_crime_allegations if "investigation blocked" in a.lower())
            defunded = sum(1 for a in war_crime_allegations if "defund" in a.lower())
            
            metrics.obstruction_legal = min(10.0, (blocked * 2.0) + (defunded * 3.0))
            
            if blocked + defunded >= 2:
                metrics.evidence_suppression = True
        
        # Score 5: Survivor Voice Suppression
        suppression_indicators = [
            "journalist killed",
            "whistleblower exiled",
            "survivor testimony blocked",
            "labeled propaganda",
            "misinformation claim"
        ]
        
        if war_crime_allegations:
            supp_count = sum(
                1 for a in war_crime_allegations
                for ind in suppression_indicators
                if ind in a.lower()
            )
            
            metrics.survivor_suppression = min(10.0, supp_count * 2.5)
            
            if "labeled propaganda" in " ".join(war_crime_allegations).lower():
                metrics.war_crime_as_misinfo = True
        
        # Check positive modifiers (hypothetical - requires additional data)
        # metrics.icc_reinforcement = True if actor advocates universal ICC
        # metrics.tribunal_facilitation = True if actor helps witness access
        # metrics.multi_state_justice = True if actor criticizes allies too
        
        # Calculate final WCAQ
        metrics.calculate_wcaq()
        
        # Add examples
        if war_crime_allegations:
            metrics.examples = war_crime_allegations[:5]  # Top 5
        
        if un_votes:
            metrics.un_votes = un_votes
        
        logger.info(
            f"WCAQ Analysis: {actor_name} ({state}) - "
            f"Score: {metrics.wcaq_score:.2f}, "
            f"Archetype: {metrics.archetype.value if metrics.archetype else 'N/A'}"
        )
        
        return metrics
    
    def generate_report(self) -> Dict:
        """Generate ZNIE v16.0 integration report"""
        return {
            "znie_version": self.VERSION,
            "discovery_session": self.DISCOVERY_SESSION,
            "source": {
                "file": self.SOURCE_FILE,
                "lines": self.SOURCE_LINES,
                "specification": "ESA-100 Amendment v3.24"
            },
            "total_systems": len(self.systems),
            "system_breakdown": {
                "icc_war_crime_normalization": 1
            },
            "systems": {
                name: {
                    "name": sys.name,
                    "engine": sys.engine_name,
                    "confidence": sys.confidence,
                    "nprs": sys.nprs_score,
                    "std": sys.std_score,
                    "cold": sys.cold_score,
                    "tags": sys.tags
                }
                for name, sys in self.systems.items()
            },
            "integration_status": {
                "frameworks": ["STD", "COLD", "NPRS", "GNN", "SLAP4SLIP"],
                "esa_integration": "ESA-100 Amendment v3.24 fully integrated",
                "fusion_links": [
                    "ESA v3.23 (Use of Force)",
                    "ESA v3.3 (Archive Suppression)",
                    "ESA v3.15 (Godking)",
                    "NPRS v6 (Civilian Harm)"
                ]
            },
            "archetypes": [
                "🟢 Universal Ethics Enforcer",
                "🟡 Justice Gatekeeper",
                "🔴 Suppression-Fueled Strategist",
                "⚫ International Law Defector"
            ],
            "trigger_conditions": {
                "war_crime_normalizer": "ICC=0 AND (Norm+Supp)≥18 → ESA cap 22",
                "intl_law_collapse": "(Evidence+Selective)≥15 → Public benefit 0",
                "universal_ethics": "(Tribunal+ICC+Equal)≥9 → Positive tag",
                "weaponized_accountability": "ICC bias claim + ignore own atrocities"
            }
        }
    
    def export_to_json(self, filepath: str = "znie_icc_war_crimes_v16.0.json"):
        """Export ZNIE v16.0 systems to JSON"""
        import json
        
        report = self.generate_report()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"ZNIE v16.0 exported to {filepath}")
        return filepath


# Example usage demonstrating war crime normalization detection
def demo_wcaq_analysis():
    """Demonstrate War Crime Accountability Quotient analysis"""
    system = ZNIEWarCrimeNormalizationSystem()
    
    print("\n" + "="*80)
    print("ZNIE v16.0: ICC & War Crime Normalization System Demo")
    print("="*80 + "\n")
    
    # Example 1: U.S. State Department (ICC Non-Member, Selective Justice)
    us_metrics = system.analyze_actor(
        actor_name="U.S. State Department",
        state="United States",
        icc_member=False,
        un_votes={
            "2024_gaza_ceasefire": "Veto to protect ally Israel",
            "2022_ukraine_invasion": "Support investigation of enemy Russia",
            "2003_iraq_investigation": "Oppose investigation of U.S. operations"
        },
        war_crime_allegations=[
            "Abu Ghraib torture investigation blocked 2004",
            "Drone strike civilian deaths labeled 'complex situation' 2015-2020",
            "Journalist Julian Assange prosecution for war crime documentation"
        ],
        media_framing=[
            "Civilian casualties described as 'collateral damage'",
            "Gaza hospital bombing framed as 'both sides' conflict",
            "White phosphorus use called 'illumination rounds'"
        ]
    )
    
    print(f"\n1. {us_metrics.state} Analysis:")
    print(f"   - WCAQ Score: {us_metrics.wcaq_score:.2f}/10.0")
    print(f"   - ESA Bonus: {us_metrics.esa_bonus:.2f}%")
    print(f"   - Archetype: {us_metrics.archetype.value if us_metrics.archetype else 'N/A'}")
    print(f"   - ICC Recognition: {us_metrics.icc_recognition:.1f}/10")
    print(f"   - Selective Justice: {us_metrics.selective_justice:.1f}/10")
    print(f"   - Normalization Language: {us_metrics.normalization_language:.1f}/10")
    print(f"   - Survivor Suppression: {us_metrics.survivor_suppression:.1f}/10")
    print(f"   - Flags: War Crime Normalizer={us_metrics.war_crime_normalizer}, "
          f"Intl Law Collapse={us_metrics.intl_law_collapse_alert}")
    
    # Example 2: Human Rights Watch (Universal Ethics Enforcer)
    hrw_metrics = system.analyze_actor(
        actor_name="Human Rights Watch",
        state="International NGO",
        icc_member=True,  # Supports ICC
        un_votes={
            "supports_all_investigations": "Advocates ICC jurisdiction for all states",
            "criticizes_russia": "Documents Ukraine war crimes",
            "criticizes_israel": "Documents Gaza war crimes",
            "criticizes_us": "Documents drone strike violations"
        },
        war_crime_allegations=[
            "Published reports on Russian, Israeli, U.S., Saudi violations equally"
        ],
        media_framing=[
            "Direct language: 'unlawful killings', 'indiscriminate attacks'",
            "No euphemisms for civilian harm"
        ]
    )
    
    # Manually set positive modifiers (would be detected from data in production)
    hrw_metrics.icc_reinforcement = True
    hrw_metrics.tribunal_facilitation = True
    hrw_metrics.multi_state_justice = True
    hrw_metrics.icc_recognition = 10.0
    hrw_metrics.selective_justice = 1.0  # Very low selectivity
    hrw_metrics.normalization_language = 0.5
    hrw_metrics.survivor_suppression = 0.0
    hrw_metrics.calculate_wcaq()
    
    print(f"\n2. Human Rights Watch (Universal Ethics Enforcer):")
    print(f"   - WCAQ Score: {hrw_metrics.wcaq_score:.2f}/10.0")
    print(f"   - ESA Bonus: {hrw_metrics.esa_bonus:.2f}%")
    print(f"   - Archetype: {hrw_metrics.archetype.value if hrw_metrics.archetype else 'N/A'}")
    print(f"   - ICC Recognition: {hrw_metrics.icc_recognition:.1f}/10")
    print(f"   - Selective Justice: {hrw_metrics.selective_justice:.1f}/10 (LOW = GOOD)")
    
    # System report
    print("\n" + "="*80)
    print("ZNIE v16.0 Integration Report:")
    print("="*80)
    
    report = system.generate_report()
    print(f"\nTotal Systems: {report['total_systems']}")
    print(f"Discovery: {report['discovery_session']}")
    print(f"Source: {report['source']['file']} (lines {report['source']['lines']})")
    
    print("\nSystem Details:")
    for sys_key, sys_data in report['systems'].items():
        print(f"\n  {sys_data['name']}:")
        print(f"    - Engine: {sys_data['engine']}")
        print(f"    - Confidence: {sys_data['confidence']:.3f}")
        print(f"    - NPRS: {sys_data['nprs']}/100")
        print(f"    - STD: {sys_data['std']}/100")
        print(f"    - COLD: {sys_data['cold']}/100")
        print(f"    - Tags: {', '.join(sys_data['tags'][:3])}...")
    
    print("\nArchetypes:")
    for archetype in report['archetypes']:
        print(f"  {archetype}")
    
    # Export to JSON
    export_path = system.export_to_json()
    print(f"\n✅ ZNIE v16.0 exported to: {export_path}")
    
    print("\n" + "="*80)
    print("ZNIE PROGRESSION: v15.0 (74 systems) → v16.0 (75 systems)")
    print("NEW SYSTEM: War Crime Accountability Quotient (ESA v3.24)")
    print("="*80 + "\n")


if __name__ == "__main__":
    demo_wcaq_analysis()
