"""
Module 146: Political Influence & Communications Control Domains (R70-R84)
==========================================================================

Source: "The Chinese Information War" - Election Interference and Information Control

POLITICAL INFLUENCE DOMAIN (R70-R74)
------------------------------------
Detection of state-sponsored political manipulation including:
- Election manipulation (DNC/DCCC attacks documented)
- Political donation networks (EB-5 visa program, Wang Wenliang case)
- Media narrative control and propaganda
- Think tank influence operations
- Academic cooptation (Confucius Institutes)

Key Research Findings:
- DNC attacks: "Disrupt U.S. election and discredit electoral system"
- "Russians do not stop when election is over... prevent winner from governing"
- Chinese EB-5 program: 9,128 of 10,000 visa applicants were Chinese
- "Wang Wenliang gave money to Governor McAuliffe, $2M to Clinton Foundation"
- Estonia President: "Influencing election outcome is warfare"

COMMUNICATIONS CONTROL DOMAIN (R80-R84)
---------------------------------------
Detection of information warfare through communications control:
- Censorship timing and preemptive suppression
- Media consolidation and state control
- Platform control (social media, messaging)
- Content suppression and algorithmic manipulation  
- Alternative narrative denial

Key Research Findings:
- Golden Shield Project: "Monitor every citizen of China"
- "Twitter, YouTube, Facebook, Huffington Post are off limits"
- Central Propaganda Department: "No reports allowed for any media outlets"
- "Control behavior of individuals" through Internet control
- "They deceive their own people"

Detection Rules: R70-R84
------------------------
R70: Election Manipulation - Voter data, campaign targeting, hack-and-leak
R71: Political Donations - Influence through contributions, EB-5 program
R72: Media Narrative - Propaganda, censorship coordination
R73: Think Tank Influence - Policy shaping through research
R74: Academic Cooptation - University partnerships, talent recruitment

R80: Censorship Timing - Preemptive information suppression
R81: Media Consolidation - State control of outlets
R82: Platform Control - Social media, messaging apps
R83: Content Suppression - Algorithmic narrative shaping
R84: Narrative Denial - Competing viewpoints eliminated

Political Influence Score (PIS): 0-100
Communications Control Score (CCS): 0-100
"""

from typing import Dict, List, Optional, Set
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


# ============================================================================
# POLITICAL INFLUENCE DOMAIN (R70-R74)
# ============================================================================

class ElectionTarget(Enum):
    """Election targeting types."""
    CANDIDATE_CAMPAIGN = "candidate_campaign"
    POLITICAL_PARTY = "political_party"  # DNC, DCCC
    VOTER_DATABASE = "voter_database"
    ELECTION_INFRASTRUCTURE = "election_infrastructure"
    POLITICAL_DONORS = "political_donors"


@dataclass
class ElectionManipulation:
    """Election manipulation indicators."""
    target: ElectionTarget
    country: str
    election_date: datetime
    
    # Attack vectors
    cyber_intrusion: bool  # DNC/DCCC pattern
    data_exfiltration: bool
    hack_and_leak: bool  # Wikileaks publication
    
    # Timing (research: "Russians don't stop when election is over")
    pre_election_activity: bool
    post_election_activity: bool
    ongoing_undermining: bool
    
    # Impact
    voter_data_compromised: int  # Number of voters
    donor_lists_stolen: bool
    internal_communications_released: bool
    

@dataclass
class PoliticalDonation:
    """Political donation network indicators."""
    donor_name: str
    recipient: str
    amount: float  # USD
    donation_date: datetime
    
    # Research: EB-5 visa program, Wang Wenliang case
    foreign_national_connection: bool
    visa_program_abuse: bool  # EB-5 pattern
    front_company_funding: bool
    
    # State linkage
    government_official_donor: bool  # People's Congress member
    state_business_connection: float  # 0-1
    

# Simplified analyzers for R70-R74
class PoliticalInfluenceAnalyzer:
    """
    Analyzes political influence operations (R70-R74).
    
    Research foundations:
    - DNC/DCCC attacks (R70)
    - EB-5 visa program abuse (R71)
    - Media/think tank/academic influence (R72-R74)
    """
    
    def calculate_political_influence_score(
        self,
        elections: List[ElectionManipulation],
        donations: List[PoliticalDonation],
        media_influence_count: int = 0,
        think_tank_count: int = 0,
        academic_count: int = 0
    ) -> Dict:
        """Calculate Political Influence Score (PIS) from R70-R74."""
        
        # R70: Election manipulation
        r70_score = 0.0
        if elections:
            hack_and_leak = sum(1 for e in elections if e.hack_and_leak)
            ongoing = sum(1 for e in elections if e.ongoing_undermining)
            r70_score = min(20.0, hack_and_leak * 5.0 + ongoing * 3.0)
        
        # R71: Political donations
        r71_score = 0.0
        if donations:
            visa_abuse = sum(1 for d in donations if d.visa_program_abuse)
            foreign_nationals = sum(1 for d in donations if d.foreign_national_connection)
            r71_score = min(20.0, visa_abuse * 4.0 + foreign_nationals * 2.0)
        
        # R72-R74: Media/Think Tank/Academic (simplified scoring)
        r72_score = min(20.0, media_influence_count * 2.0)
        r73_score = min(20.0, think_tank_count * 3.0)
        r74_score = min(20.0, academic_count * 2.5)
        
        # PIS = weighted average of R70-R74
        pis = (0.30 * r70_score +  # Election manipulation weighted highest
               0.25 * r71_score +
               0.20 * r72_score +
               0.15 * r73_score +
               0.10 * r74_score)
        
        return {
            "pis": round(pis, 2),
            "component_scores": {
                "R70_election_manipulation": round(r70_score, 2),
                "R71_political_donations": round(r71_score, 2),
                "R72_media_narrative": round(r72_score, 2),
                "R73_think_tank": round(r73_score, 2),
                "R74_academic": round(r74_score, 2)
            },
            "interpretation": self._interpret_pis(pis),
            "timestamp": datetime.now().isoformat()
        }
    
    def _interpret_pis(self, pis: float) -> Dict:
        """Interpret PIS score."""
        if pis < 20:
            level, desc = "LOW", "Normal political engagement"
        elif pis < 40:
            level, desc = "MODERATE", "Some influence operations detected"
        elif pis < 60:
            level, desc = "SUBSTANTIAL", "Active political influence campaign"
        elif pis < 80:
            level, desc = "HIGH", "Systematic political manipulation"
        else:
            level, desc = "CRITICAL", "State-directed political warfare"
        
        return {"level": level, "description": desc}


# ============================================================================
# COMMUNICATIONS CONTROL DOMAIN (R80-R84)
# ============================================================================

class CensorshipType(Enum):
    """Types of censorship."""
    PREEMPTIVE = "preemptive_suppression"
    REACTIVE = "reactive_removal"
    ALGORITHMIC = "algorithmic_suppression"
    PLATFORM_BAN = "platform_ban"


@dataclass
class CensorshipEvent:
    """Censorship event indicators."""
    event_type: CensorshipType
    platform: str  # Twitter, Facebook, YouTube, etc.
    content_category: str
    timestamp: datetime
    
    # Research: "Central Propaganda Department: no reports allowed"
    state_directive: bool
    coordinated_removal: bool  # Multiple platforms simultaneously
    
    # Timing (research: preemptive suppression)
    preemptive: bool  # Before information becomes public
    event_correlation: Optional[str]  # Political event it relates to
    

@dataclass
class MediaControl:
    """Media consolidation indicators."""
    media_outlet: str
    country: str
    
    # Control mechanisms
    state_ownership: float  # 0-1
    editorial_control: bool
    propaganda_directive: bool  # Research: Central Propaganda Department
    
    # Research: "Twitter, YouTube, Facebook, Huffington Post off limits"
    foreign_platform_blocked: bool
    domestic_alternative_mandated: bool
    

@dataclass
class PlatformControl:
    """Platform control indicators."""
    platform_name: str
    platform_type: str  # social_media, messaging, search_engine
    
    # Control methods (research: Golden Shield, Baidu visit)
    content_filtering: bool
    user_monitoring: bool
    data_access_requirement: bool
    
    # Research: "Control behavior of individuals"
    behavior_modification: bool
    alternative_narrative_suppression: bool
    

class CommunicationsControlAnalyzer:
    """
    Analyzes communications control operations (R80-R84).
    
    Research foundations:
    - Golden Shield Project
    - Central Propaganda Department directives
    - Platform blocking (Twitter, YouTube, Facebook)
    - "Control behavior of individuals"
    """
    
    def calculate_communications_control_score(
        self,
        censorship_events: List[CensorshipEvent],
        media_control: List[MediaControl],
        platform_control: List[PlatformControl]
    ) -> Dict:
        """Calculate Communications Control Score (CCS) from R80-R84."""
        
        # R80: Censorship timing
        r80_score = 0.0
        if censorship_events:
            preemptive = sum(1 for c in censorship_events if c.preemptive)
            coordinated = sum(1 for c in censorship_events if c.coordinated_removal)
            r80_score = min(20.0, preemptive * 4.0 + coordinated * 3.0)
        
        # R81: Media consolidation
        r81_score = 0.0
        if media_control:
            state_controlled = sum(1 for m in media_control if m.state_ownership >= 0.5)
            propaganda = sum(1 for m in media_control if m.propaganda_directive)
            r81_score = min(20.0, state_controlled * 3.0 + propaganda * 2.0)
        
        # R82: Platform control
        r82_score = 0.0
        if platform_control:
            monitored = sum(1 for p in platform_control if p.user_monitoring)
            filtered = sum(1 for p in platform_control if p.content_filtering)
            r82_score = min(20.0, monitored * 4.0 + filtered * 2.0)
        
        # R83: Content suppression (algorithmic)
        r83_score = 0.0
        algorithmic = [c for c in censorship_events if c.event_type == CensorshipType.ALGORITHMIC]
        if algorithmic:
            r83_score = min(20.0, len(algorithmic) * 3.0)
        
        # R84: Narrative denial (alternative viewpoints eliminated)
        r84_score = 0.0
        if platform_control:
            suppression = sum(1 for p in platform_control if p.alternative_narrative_suppression)
            r84_score = min(20.0, suppression * 4.0)
        
        # CCS = weighted average of R80-R84
        ccs = (0.25 * r80_score +
               0.25 * r81_score +
               0.20 * r82_score +
               0.15 * r83_score +
               0.15 * r84_score)
        
        return {
            "ccs": round(ccs, 2),
            "component_scores": {
                "R80_censorship_timing": round(r80_score, 2),
                "R81_media_consolidation": round(r81_score, 2),
                "R82_platform_control": round(r82_score, 2),
                "R83_content_suppression": round(r83_score, 2),
                "R84_narrative_denial": round(r84_score, 2)
            },
            "interpretation": self._interpret_ccs(ccs),
            "timestamp": datetime.now().isoformat()
        }
    
    def _interpret_ccs(self, ccs: float) -> Dict:
        """Interpret CCS score."""
        if ccs < 20:
            level, desc = "LOW", "Open information environment"
        elif ccs < 40:
            level, desc = "MODERATE", "Some content moderation"
        elif ccs < 60:
            level, desc = "SUBSTANTIAL", "Significant censorship regime"
        elif ccs < 80:
            level, desc = "HIGH", "Systematic information control"
        else:
            level, desc = "CRITICAL", "Totalitarian communications control"
        
        return {"level": level, "description": desc}


# ============================================================================
# UNIFIED INFORMATION WARFARE ANALYZER
# ============================================================================

class InformationWarfareAnalyzer:
    """
    Master analyzer integrating all 5 domains of Module 146.
    
    Combines:
    - Cyber Attribution (R60-R64) - CACS
    - Economic Coercion (R65-R69) - ECSS
    - Political Influence (R70-R74) - PIS
    - Proxy Networks (R75-R79) - PNSS
    - Communications Control (R80-R84) - CCS
    
    Produces: Information Warfare Threat Score (IWTS) 0-100
    """
    
    def __init__(self):
        self.political_analyzer = PoliticalInfluenceAnalyzer()
        self.comms_analyzer = CommunicationsControlAnalyzer()
    
    def calculate_iwts(
        self,
        cacs: float,  # From cyber_attribution module
        ecss: float,  # From economic_coercion module
        pis_data: Dict,  # Political influence inputs
        pnss: float,  # From proxy_networks module
        ccs_data: Dict  # Communications control inputs
    ) -> Dict:
        """
        Calculate unified Information Warfare Threat Score.
        
        Args:
            cacs: Cyber Attribution Confidence Score (0-100)
            ecss: Economic Coercion Severity Score (0-100)
            pis_data: Political influence data for calculation
            pnss: Proxy Network Suspicion Score (0-100)
            ccs_data: Communications control data for calculation
        
        Returns:
            Complete IWTS assessment across all 5 domains
        """
        # Calculate remaining scores
        pis_result = self.political_analyzer.calculate_political_influence_score(**pis_data)
        ccs_result = self.comms_analyzer.calculate_communications_control_score(**ccs_data)
        
        pis = pis_result["pis"]
        ccs = ccs_result["ccs"]
        
        # IWTS = weighted average of all 5 domain scores
        # Weights reflect strategic importance from research
        iwts = (0.25 * cacs +   # Cyber attribution (APT operations)
                0.20 * ecss +    # Economic warfare
                0.20 * pis +     # Political influence (election interference)
                0.20 * pnss +    # Proxy networks (front companies)
                0.15 * ccs)      # Communications control
        
        return {
            "iwts": round(iwts, 2),
            "domain_scores": {
                "cyber_attribution_cacs": cacs,
                "economic_coercion_ecss": ecss,
                "political_influence_pis": pis,
                "proxy_networks_pnss": pnss,
                "communications_control_ccs": ccs
            },
            "detailed_results": {
                "political_influence": pis_result,
                "communications_control": ccs_result
            },
            "interpretation": self._interpret_iwts(iwts),
            "strategic_assessment": self._generate_strategic_assessment(
                cacs, ecss, pis, pnss, ccs
            ),
            "attribution": self._determine_likely_actor(cacs, ecss, pis, pnss, ccs),
            "timestamp": datetime.now().isoformat()
        }
    
    def _interpret_iwts(self, iwts: float) -> Dict:
        """Interpret overall Information Warfare Threat Score."""
        if iwts < 20:
            level = "LOW"
            description = "Minimal information warfare activity"
            recommendation = "Standard monitoring"
        elif iwts < 40:
            level = "MODERATE"
            description = "Some information warfare indicators"
            recommendation = "Enhanced awareness; track patterns"
        elif iwts < 60:
            level = "SUBSTANTIAL"
            description = "Active information warfare campaign"
            recommendation = "Defensive measures; coordinate response across domains"
        elif iwts < 80:
            level = "HIGH"
            description = "Systematic information warfare operation"
            recommendation = "Comprehensive countermeasures; multi-domain defense; coalition building"
        else:
            level = "CRITICAL"
            description = "State-directed information warfare"
            recommendation = "Maximum defensive posture; whole-of-government response; international coordination"
        
        return {
            "level": level,
            "description": description,
            "recommendation": recommendation,
            "range": f"{int(iwts//20)*20}-{int(iwts//20)*20+20} ({level})"
        }
    
    def _generate_strategic_assessment(
        self,
        cacs: float,
        ecss: float,
        pis: float,
        pnss: float,
        ccs: float
    ) -> str:
        """Generate strategic assessment narrative."""
        
        # Identify dominant domains
        scores = {
            "Cyber": cacs,
            "Economic": ecss,
            "Political": pis,
            "Proxy Networks": pnss,
            "Communications": ccs
        }
        sorted_domains = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        assessment = "Strategic Assessment:\n\n"
        assessment += f"Primary Vector: {sorted_domains[0][0]} (Score: {sorted_domains[0][1]})\n"
        assessment += f"Secondary Vector: {sorted_domains[1][0]} (Score: {sorted_domains[1][1]})\n\n"
        
        # Research-based patterns
        if cacs >= 60 and pis >= 60:
            assessment += "Pattern: APT operations coordinated with election interference (DNC/DCCC pattern)\n"
        
        if ecss >= 60 and pnss >= 60:
            assessment += "Pattern: Economic warfare through front companies and forced transfers\n"
        
        if pis >= 60 and ccs >= 60:
            assessment += "Pattern: Political manipulation + narrative control (authoritarian playbook)\n"
        
        if all(s >= 50 for s in scores.values()):
            assessment += "\nWARNING: Multi-domain information warfare campaign detected\n"
            assessment += "Research finding: 'First Principle of War is never to be at war with anyone'\n"
        
        return assessment
    
    def _determine_likely_actor(
        self,
        cacs: float,
        ecss: float,
        pis: float,
        pnss: float,
        ccs: float
    ) -> Dict:
        """Determine likely state actor based on domain patterns."""
        
        # Pattern matching from research
        china_indicators = 0
        russia_indicators = 0
        
        # China patterns (from research)
        if ecss >= 60:  # Economic warfare primary
            china_indicators += 2
        if pnss >= 60:  # Front companies
            china_indicators += 2
        if ccs >= 60:  # Communications control (Golden Shield)
            china_indicators += 1
        
        # Russia patterns (from research)
        if pis >= 60:  # Election interference primary
            russia_indicators += 2
        if cacs >= 60 and pis >= 60:  # APT + election (DNC pattern)
            russia_indicators += 2
        
        if china_indicators > russia_indicators:
            likely_actor = "CHINA"
            confidence = "HIGH" if china_indicators >= 4 else "MODERATE"
            rationale = "Economic warfare + front companies + comms control pattern"
        elif russia_indicators > china_indicators:
            likely_actor = "RUSSIA"
            confidence = "HIGH" if russia_indicators >= 4 else "MODERATE"
            rationale = "Election interference + APT operations (DNC/DCCC pattern)"
        else:
            likely_actor = "MULTIPLE_ACTORS"
            confidence = "MODERATE"
            rationale = "Patterns consistent with multiple state actors"
        
        return {
            "likely_actor": likely_actor,
            "confidence": confidence,
            "rationale": rationale,
            "china_indicators": china_indicators,
            "russia_indicators": russia_indicators
        }


# Export all classes
__all__ = [
    # Political Influence
    "ElectionTarget",
    "ElectionManipulation",
    "PoliticalDonation",
    "PoliticalInfluenceAnalyzer",
    
    # Communications Control
    "CensorshipType",
    "CensorshipEvent",
    "MediaControl",
    "PlatformControl",
    "CommunicationsControlAnalyzer",
    
    # Unified Analyzer
    "InformationWarfareAnalyzer"
]
