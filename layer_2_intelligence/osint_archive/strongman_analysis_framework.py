"""
Strongman Analysis Framework

Based on "The Age of the Strongman: How the Cult of the Leader Threatens Democracy Around the World"
This module provides comprehensive analysis of authoritarian consolidation patterns,
institutional capture techniques, and democratic backsliding indicators.

Core Analysis Areas:
- Strongman personality cult development and maintenance
- Institutional capture and democratic norm erosion
- Propaganda and narrative control techniques
- Opposition suppression and civil society targeting
- International strongman network coordination
- Democratic resistance and countermeasure identification

Author: Veritaxis Logic Framework  
Version: 1.0 - Strongman Integration
Domain: Authoritarian Analysis / Democratic Defense
WARNING: For educational, simulation, and counter-intelligence training only.
"""

import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import random


class StrongmanType(Enum):
    """Classification of strongman leadership styles"""
    POPULIST_NATIONALIST = "populist_nationalist"          # Trump, Modi, Bolsonaro
    TECHNOCRATIC_AUTHORITARIAN = "technocratic_authoritarian"  # Xi Jinping, Singapore model
    KLEPTOCRATIC_STRONGMAN = "kleptocratic_strongman"      # Putin, African strongmen
    THEOCRATIC_STRONGMAN = "theocratic_strongman"          # Erdogan, Iran model
    MILITARY_STRONGMAN = "military_strongman"              # Egypt's Sisi, Myanmar
    HYBRID_STRONGMAN = "hybrid_strongman"                  # Mixed characteristics


class ConsolidationPhase(Enum):
    """Phases of strongman consolidation"""
    EMERGENCE = "emergence"                    # Initial rise to power
    INSTITUTION_CAPTURE = "institution_capture"  # Courts, military, media capture
    NORM_EROSION = "norm_erosion"             # Democratic norms breakdown
    OPPOSITION_SUPPRESSION = "opposition_suppression"  # Civil society targeting
    CONSOLIDATION = "consolidation"            # Full authoritarian control
    MAINTENANCE = "maintenance"                # Regime maintenance phase


class InstitutionType(Enum):
    """Types of institutions targeted for capture"""
    JUDICIARY = "judiciary"
    MILITARY = "military"
    INTELLIGENCE_SERVICES = "intelligence_services"
    MEDIA = "media"
    ELECTION_ADMINISTRATION = "election_administration"
    CIVIL_SERVICE = "civil_service"
    CENTRAL_BANK = "central_bank"
    REGULATORY_AGENCIES = "regulatory_agencies"
    EDUCATION_SYSTEM = "education_system"
    CIVIL_SOCIETY = "civil_society"


class PropagandaTechnique(Enum):
    """Strongman propaganda and narrative techniques"""
    CULT_OF_PERSONALITY = "cult_of_personality"
    ENEMY_IDENTIFICATION = "enemy_identification"
    VICTIMIZATION_NARRATIVE = "victimization_narrative"
    NATIONALIST_MYTHOLOGY = "nationalist_mythology"
    MEDIA_MANIPULATION = "media_manipulation"
    DIGITAL_DISINFORMATION = "digital_disinformation"
    HISTORICAL_REVISIONISM = "historical_revisionism"
    SCAPEGOATING = "scapegoating"


class ResistanceType(Enum):
    """Types of resistance to strongman rule"""
    INSTITUTIONAL_RESISTANCE = "institutional_resistance"
    CIVIL_SOCIETY_RESISTANCE = "civil_society_resistance"
    MEDIA_RESISTANCE = "media_resistance"
    ELECTORAL_RESISTANCE = "electoral_resistance"
    INTERNATIONAL_PRESSURE = "international_pressure"
    ECONOMIC_RESISTANCE = "economic_resistance"
    CULTURAL_RESISTANCE = "cultural_resistance"


@dataclass
class StrongmanProfile:
    """Comprehensive strongman leader profile"""
    leader_id: str
    name: str
    country: str
    strongman_type: StrongmanType
    consolidation_phase: ConsolidationPhase
    
    # Power metrics
    institutional_control_score: float = 0.0  # 0.0-1.0
    popular_support_level: float = 0.0        # 0.0-1.0
    opposition_suppression_level: float = 0.0 # 0.0-1.0
    international_legitimacy: float = 0.0     # 0.0-1.0
    
    # Personality cult metrics
    cult_development_score: float = 0.0       # 0.0-1.0
    propaganda_effectiveness: float = 0.0     # 0.0-1.0
    charisma_index: float = 0.0               # 0.0-1.0
    
    # Timeline and context
    rise_to_power_date: datetime = field(default_factory=datetime.now)
    consolidation_timeline: List[Dict[str, Any]] = field(default_factory=list)
    
    # Captured institutions
    captured_institutions: List[InstitutionType] = field(default_factory=list)
    institution_capture_methods: Dict[str, List[str]] = field(default_factory=dict)
    
    # Propaganda and narrative control
    propaganda_techniques: List[PropagandaTechnique] = field(default_factory=list)
    narrative_control_methods: List[str] = field(default_factory=list)
    
    # Opposition and resistance
    suppressed_opposition: List[str] = field(default_factory=list)
    resistance_movements: List[ResistanceType] = field(default_factory=list)
    
    # International relations
    strongman_allies: List[str] = field(default_factory=list)
    international_sanctions: List[str] = field(default_factory=list)


@dataclass
class InstitutionalCaptureAnalysis:
    """Analysis of institutional capture by strongman"""
    analysis_id: str
    strongman_id: str
    institution: InstitutionType
    capture_status: str  # "attempted", "partial", "complete"
    
    # Capture timeline
    capture_start_date: datetime
    capture_completion_date: Optional[datetime] = None
    capture_duration_days: int = 0
    
    # Methods and techniques
    capture_methods: List[str] = field(default_factory=list)
    key_appointments: List[Dict[str, str]] = field(default_factory=list)
    legal_changes: List[str] = field(default_factory=list)
    
    # Resistance and opposition
    resistance_encountered: List[str] = field(default_factory=list)
    resistance_effectiveness: float = 0.0  # 0.0-1.0
    
    # Impact assessment
    institutional_degradation_score: float = 0.0  # 0.0-1.0
    democratic_impact: float = 0.0                 # 0.0-1.0 (negative impact)
    public_trust_impact: float = 0.0              # 0.0-1.0 (negative impact)


@dataclass
class DemocraticBackslidingIndicators:
    """Indicators of democratic backsliding under strongman rule"""
    country: str
    assessment_date: datetime
    strongman_id: str
    
    # Electoral indicators
    election_integrity_score: float = 1.0        # 1.0 = perfect, 0.0 = completely compromised
    media_freedom_score: float = 1.0             # 1.0 = free, 0.0 = state controlled
    civil_liberties_score: float = 1.0           # 1.0 = protected, 0.0 = suppressed
    
    # Institutional indicators
    judicial_independence_score: float = 1.0     # 1.0 = independent, 0.0 = captured
    legislative_effectiveness_score: float = 1.0 # 1.0 = effective, 0.0 = rubber stamp
    civil_service_independence: float = 1.0      # 1.0 = professional, 0.0 = politicized
    
    # Social indicators
    civil_society_space: float = 1.0             # 1.0 = open, 0.0 = closed
    protest_rights: float = 1.0                  # 1.0 = protected, 0.0 = banned
    academic_freedom: float = 1.0                # 1.0 = free, 0.0 = controlled
    
    # Overall assessment
    democratic_health_score: float = 1.0         # Composite score
    backsliding_velocity: float = 0.0            # Rate of democratic decline
    
    # Specific concerns
    early_warning_indicators: List[str] = field(default_factory=list)
    critical_vulnerabilities: List[str] = field(default_factory=list)


@dataclass
class StrongmanNetworkAnalysis:
    """Analysis of international strongman networks and coordination"""
    network_id: str
    analysis_date: datetime
    
    # Network members
    strongman_members: List[str] = field(default_factory=list)
    coordination_mechanisms: List[str] = field(default_factory=list)
    
    # Cooperation areas
    propaganda_coordination: List[str] = field(default_factory=list)
    economic_cooperation: List[str] = field(default_factory=list)
    security_cooperation: List[str] = field(default_factory=list)
    
    # Network strength
    coordination_effectiveness: float = 0.0      # 0.0-1.0
    mutual_support_level: float = 0.0           # 0.0-1.0
    
    # Threats to democracy
    democratic_threat_level: float = 0.0         # 0.0-1.0
    international_norm_erosion: float = 0.0     # 0.0-1.0


class StrongmanAnalysisSystem:
    """
    Comprehensive strongman analysis system for detecting, analyzing,
    and countering authoritarian consolidation patterns
    """
    
    def __init__(self):
        self.strongman_profiles: Dict[str, StrongmanProfile] = {}
        self.capture_analyses: Dict[str, InstitutionalCaptureAnalysis] = {}
        self.backsliding_assessments: Dict[str, DemocraticBackslidingIndicators] = {}
        self.network_analyses: Dict[str, StrongmanNetworkAnalysis] = {}
        
        # Initialize with known strongman patterns
        self._initialize_strongman_database()
        self._initialize_capture_patterns()
        self._initialize_resistance_strategies()
    
    def _initialize_strongman_database(self):
        """Initialize database with known strongman patterns"""
        
        # Vladimir Putin - Kleptocratic Strongman Model
        putin_profile = StrongmanProfile(
            leader_id="PUTIN_RU",
            name="Vladimir Putin",
            country="Russia",
            strongman_type=StrongmanType.KLEPTOCRATIC_STRONGMAN,
            consolidation_phase=ConsolidationPhase.MAINTENANCE,
            institutional_control_score=0.95,
            popular_support_level=0.70,
            opposition_suppression_level=0.90,
            international_legitimacy=0.20,
            cult_development_score=0.85,
            propaganda_effectiveness=0.90,
            charisma_index=0.75,
            captured_institutions=[
                InstitutionType.JUDICIARY,
                InstitutionType.MEDIA,
                InstitutionType.INTELLIGENCE_SERVICES,
                InstitutionType.ELECTION_ADMINISTRATION,
                InstitutionType.CIVIL_SERVICE
            ],
            propaganda_techniques=[
                PropagandaTechnique.CULT_OF_PERSONALITY,
                PropagandaTechnique.ENEMY_IDENTIFICATION,
                PropagandaTechnique.NATIONALIST_MYTHOLOGY,
                PropagandaTechnique.HISTORICAL_REVISIONISM
            ],
            narrative_control_methods=[
                "state_media_monopolization",
                "independent_media_suppression",
                "digital_disinformation_campaigns",
                "historical_narrative_control"
            ],
            suppressed_opposition=[
                "Alexei Navalny movement",
                "Independent media organizations",
                "Civil society NGOs",
                "Opposition political parties"
            ],
            strongman_allies=["Xi Jinping", "Alexander Lukashenko", "Bashar al-Assad"]
        )
        
        # Xi Jinping - Technocratic Authoritarian Model
        xi_profile = StrongmanProfile(
            leader_id="XI_CN",
            name="Xi Jinping",
            country="China",
            strongman_type=StrongmanType.TECHNOCRATIC_AUTHORITARIAN,
            consolidation_phase=ConsolidationPhase.CONSOLIDATION,
            institutional_control_score=0.98,
            popular_support_level=0.80,
            opposition_suppression_level=0.95,
            international_legitimacy=0.60,
            cult_development_score=0.90,
            propaganda_effectiveness=0.95,
            charisma_index=0.70,
            captured_institutions=[
                InstitutionType.JUDICIARY,
                InstitutionType.MILITARY,
                InstitutionType.MEDIA,
                InstitutionType.EDUCATION_SYSTEM,
                InstitutionType.CIVIL_SOCIETY
            ],
            propaganda_techniques=[
                PropagandaTechnique.CULT_OF_PERSONALITY,
                PropagandaTechnique.NATIONALIST_MYTHOLOGY,
                PropagandaTechnique.DIGITAL_DISINFORMATION,
                PropagandaTechnique.HISTORICAL_REVISIONISM
            ],
            narrative_control_methods=[
                "great_firewall_information_control",
                "social_credit_behavior_modification",
                "re_education_narrative_programming",
                "xi_jinping_thought_indoctrination"
            ],
            suppressed_opposition=[
                "Hong Kong democracy movement",
                "Uyghur cultural resistance",
                "Tibetan independence movement",
                "Chinese human rights lawyers"
            ],
            strongman_allies=["Vladimir Putin", "Recep Erdogan", "Narendra Modi"]
        )
        
        # Donald Trump - Populist Nationalist Model
        trump_profile = StrongmanProfile(
            leader_id="TRUMP_US",
            name="Donald Trump",
            country="United States",
            strongman_type=StrongmanType.POPULIST_NATIONALIST,
            consolidation_phase=ConsolidationPhase.INSTITUTION_CAPTURE,
            institutional_control_score=0.40,
            popular_support_level=0.45,
            opposition_suppression_level=0.30,
            international_legitimacy=0.30,
            cult_development_score=0.80,
            propaganda_effectiveness=0.75,
            charisma_index=0.85,
            captured_institutions=[
                InstitutionType.JUDICIARY,  # Supreme Court appointments
                InstitutionType.REGULATORY_AGENCIES  # Partial capture
            ],
            propaganda_techniques=[
                PropagandaTechnique.CULT_OF_PERSONALITY,
                PropagandaTechnique.ENEMY_IDENTIFICATION,
                PropagandaTechnique.VICTIMIZATION_NARRATIVE,
                PropagandaTechnique.MEDIA_MANIPULATION
            ],
            narrative_control_methods=[
                "social_media_direct_communication",
                "fake_news_delegitimization",
                "rally_based_cult_reinforcement",
                "conspiracy_theory_amplification"
            ],
            suppressed_opposition=[
                "Mainstream media credibility",
                "Electoral process legitimacy",
                "Intelligence community credibility",
                "January 6th prosecutions"
            ],
            resistance_movements=[
                ResistanceType.INSTITUTIONAL_RESISTANCE,
                ResistanceType.MEDIA_RESISTANCE,
                ResistanceType.CIVIL_SOCIETY_RESISTANCE,
                ResistanceType.ELECTORAL_RESISTANCE
            ]
        )
        
        # Recep Erdogan - Theocratic Strongman Model
        erdogan_profile = StrongmanProfile(
            leader_id="ERDOGAN_TR",
            name="Recep Tayyip Erdogan",
            country="Turkey",
            strongman_type=StrongmanType.THEOCRATIC_STRONGMAN,
            consolidation_phase=ConsolidationPhase.CONSOLIDATION,
            institutional_control_score=0.85,
            popular_support_level=0.55,
            opposition_suppression_level=0.80,
            international_legitimacy=0.40,
            cult_development_score=0.75,
            propaganda_effectiveness=0.80,
            charisma_index=0.80,
            captured_institutions=[
                InstitutionType.JUDICIARY,
                InstitutionType.MILITARY,
                InstitutionType.MEDIA,
                InstitutionType.EDUCATION_SYSTEM
            ],
            propaganda_techniques=[
                PropagandaTechnique.CULT_OF_PERSONALITY,
                PropagandaTechnique.NATIONALIST_MYTHOLOGY,
                PropagandaTechnique.ENEMY_IDENTIFICATION,
                PropagandaTechnique.VICTIMIZATION_NARRATIVE
            ],
            narrative_control_methods=[
                "islamic_nationalism_fusion",
                "ottoman_empire_nostalgia",
                "western_conspiracy_narratives",
                "media_ownership_concentration"
            ],
            suppressed_opposition=[
                "Kurdish political movement",
                "Secular opposition parties",
                "Independent journalists",
                "Gulen movement"
            ]
        )
        
        # Store profiles
        strongmen = [putin_profile, xi_profile, trump_profile, erdogan_profile]
        for strongman in strongmen:
            self.strongman_profiles[strongman.leader_id] = strongman
    
    def _initialize_capture_patterns(self):
        """Initialize institutional capture pattern database"""
        
        # Putin's Judicial Capture Pattern
        judicial_capture = InstitutionalCaptureAnalysis(
            analysis_id="CAPTURE_PUTIN_JUDICIARY",
            strongman_id="PUTIN_RU",
            institution=InstitutionType.JUDICIARY,
            capture_status="complete",
            capture_start_date=datetime(2000, 1, 1),
            capture_completion_date=datetime(2012, 1, 1),
            capture_duration_days=4383,
            capture_methods=[
                "strategic_judge_appointments",
                "court_system_reorganization",
                "judicial_budget_control",
                "prosecutorial_coordination",
                "selective_prosecution_pressure"
            ],
            key_appointments=[
                {"position": "Constitutional Court Chief", "appointee": "Valery Zorkin"},
                {"position": "Supreme Court Chief", "appointee": "Vyacheslav Lebedev"},
                {"position": "Prosecutor General", "appointee": "Yury Chaika"}
            ],
            legal_changes=[
                "Court system centralization",
                "Judicial appointment process changes",
                "Anti-extremism law expansion",
                "Foreign agent law implementation"
            ],
            resistance_encountered=[
                "Initial judicial independence defenders",
                "Human rights organizations",
                "Opposition political parties"
            ],
            resistance_effectiveness=0.1,
            institutional_degradation_score=0.95,
            democratic_impact=0.90,
            public_trust_impact=0.85
        )
        
        self.capture_analyses["CAPTURE_PUTIN_JUDICIARY"] = judicial_capture
    
    def _initialize_resistance_strategies(self):
        """Initialize democratic resistance strategy database"""
        self.resistance_strategies = {
            "institutional_resistance": [
                "Judicial independence protection",
                "Legislative oversight maintenance", 
                "Bureaucratic resistance",
                "Constitutional defense mechanisms"
            ],
            "civil_society_resistance": [
                "NGO coordination networks",
                "Grassroots organizing",
                "Professional associations",
                "Religious organization resistance"
            ],
            "media_resistance": [
                "Independent journalism protection",
                "Alternative media platforms",
                "Fact-checking initiatives",
                "International media partnerships"
            ],
            "electoral_resistance": [
                "Opposition coalition building",
                "Election monitoring",
                "Voter education campaigns",
                "Electoral integrity protection"
            ],
            "international_pressure": [
                "Sanctions coordination",
                "Diplomatic isolation",
                "International court proceedings",
                "Democracy support programs"
            ]
        }
    
    def analyze_strongman_emergence(self, 
                                  leader_name: str,
                                  country: str,
                                  initial_indicators: List[str]) -> Dict[str, Any]:
        """
        Analyze potential strongman emergence based on early indicators
        """
        
        analysis_id = f"EMERGENCE_{country}_{datetime.now().strftime('%Y%m%d')}"
        
        # Calculate emergence probability based on indicators
        indicator_weights = {
            "populist_rhetoric_increase": 0.15,
            "media_criticism_escalation": 0.20,
            "institutional_norm_violations": 0.25,
            "opposition_delegitimization": 0.20,
            "conspiracy_theory_promotion": 0.10,
            "cult_of_personality_development": 0.10
        }
        
        emergence_probability = 0.0
        for indicator in initial_indicators:
            if indicator in indicator_weights:
                emergence_probability += indicator_weights[indicator]
        
        # Determine strongman type based on indicators
        type_indicators = {
            StrongmanType.POPULIST_NATIONALIST: ["populist_rhetoric", "nationalist_appeals", "anti_elite_messaging"],
            StrongmanType.TECHNOCRATIC_AUTHORITARIAN: ["efficiency_claims", "anti_corruption_campaigns", "technocratic_appointments"],
            StrongmanType.KLEPTOCRATIC_STRONGMAN: ["oligarch_connections", "wealth_accumulation", "corruption_tolerance"],
            StrongmanType.THEOCRATIC_STRONGMAN: ["religious_appeals", "traditional_values", "moral_authority_claims"],
            StrongmanType.MILITARY_STRONGMAN: ["military_background", "security_emphasis", "law_and_order_focus"]
        }
        
        predicted_type = StrongmanType.HYBRID_STRONGMAN
        max_matches = 0
        
        for strongman_type, type_indicators_list in type_indicators.items():
            matches = len([ind for ind in initial_indicators if any(ti in ind for ti in type_indicators_list)])
            if matches > max_matches:
                max_matches = matches
                predicted_type = strongman_type
        
        # Generate early warning assessment
        early_warnings = []
        if emergence_probability > 0.6:
            early_warnings.extend([
                "High probability strongman emergence detected",
                "Immediate democratic safeguard activation recommended",
                "Enhanced opposition coordination required"
            ])
        elif emergence_probability > 0.4:
            early_warnings.extend([
                "Moderate strongman emergence risk",
                "Increased monitoring and prevention measures recommended",
                "Civil society mobilization advised"
            ])
        
        # Risk assessment
        risk_level = "HIGH" if emergence_probability > 0.6 else "MODERATE" if emergence_probability > 0.3 else "LOW"
        
        return {
            "analysis_id": analysis_id,
            "leader_name": leader_name,
            "country": country,
            "emergence_probability": emergence_probability,
            "predicted_strongman_type": predicted_type.value,
            "risk_level": risk_level,
            "early_warning_indicators": initial_indicators,
            "early_warnings": early_warnings,
            "recommended_countermeasures": self._generate_emergence_countermeasures(emergence_probability, predicted_type),
            "monitoring_priorities": self._generate_monitoring_priorities(predicted_type),
            "analysis_timestamp": datetime.now().isoformat()
        }
    
    def assess_institutional_capture_risk(self, 
                                        strongman_id: str,
                                        institution: InstitutionType,
                                        current_indicators: List[str]) -> Dict[str, Any]:
        """
        Assess risk of institutional capture by strongman
        """
        
        if strongman_id not in self.strongman_profiles:
            raise ValueError(f"Strongman {strongman_id} not found in profiles")
        
        strongman = self.strongman_profiles[strongman_id]
        
        # Institution-specific vulnerability factors
        vulnerability_factors = {
            InstitutionType.JUDICIARY: [
                "judicial_appointment_control",
                "court_budget_manipulation",
                "prosecutorial_pressure",
                "legal_system_reorganization"
            ],
            InstitutionType.MEDIA: [
                "media_ownership_concentration",
                "advertising_revenue_control",
                "licensing_pressure",
                "journalist_intimidation"
            ],
            InstitutionType.MILITARY: [
                "officer_loyalty_cultivation",
                "military_budget_increases",
                "nationalist_military_rhetoric",
                "civilian_oversight_erosion"
            ],
            InstitutionType.ELECTION_ADMINISTRATION: [
                "election_official_appointments",
                "voting_procedure_changes",
                "voter_registration_manipulation",
                "election_monitoring_restrictions"
            ]
        }
        
        # Calculate capture risk
        relevant_factors = vulnerability_factors.get(institution, [])
        capture_indicators = [ind for ind in current_indicators if any(factor in ind for factor in relevant_factors)]
        
        capture_risk = len(capture_indicators) / max(len(relevant_factors), 1)
        capture_risk = min(1.0, capture_risk + strongman.institutional_control_score * 0.3)
        
        # Determine capture phase
        if capture_risk > 0.8:
            capture_phase = "imminent_capture"
        elif capture_risk > 0.6:
            capture_phase = "active_capture_attempt"
        elif capture_risk > 0.4:
            capture_phase = "capture_preparation"
        elif capture_risk > 0.2:
            capture_phase = "early_indicators"
        else:
            capture_phase = "minimal_risk"
        
        # Generate resistance recommendations
        resistance_strategies = self._generate_capture_resistance_strategies(institution, capture_phase)
        
        return {
            "strongman_id": strongman_id,
            "institution": institution.value,
            "capture_risk_score": capture_risk,
            "capture_phase": capture_phase,
            "capture_indicators": capture_indicators,
            "vulnerability_factors": relevant_factors,
            "resistance_strategies": resistance_strategies,
            "urgency_level": "CRITICAL" if capture_risk > 0.7 else "HIGH" if capture_risk > 0.5 else "MODERATE",
            "assessment_timestamp": datetime.now().isoformat()
        }
    
    def evaluate_democratic_backsliding(self, 
                                      country: str,
                                      strongman_id: str,
                                      current_metrics: Dict[str, float]) -> DemocraticBackslidingIndicators:
        """
        Evaluate current state of democratic backsliding
        """
        
        # Extract metrics with defaults
        election_integrity = current_metrics.get("election_integrity_score", 1.0)
        media_freedom = current_metrics.get("media_freedom_score", 1.0)
        civil_liberties = current_metrics.get("civil_liberties_score", 1.0)
        judicial_independence = current_metrics.get("judicial_independence_score", 1.0)
        legislative_effectiveness = current_metrics.get("legislative_effectiveness_score", 1.0)
        civil_service_independence = current_metrics.get("civil_service_independence", 1.0)
        civil_society_space = current_metrics.get("civil_society_space", 1.0)
        protest_rights = current_metrics.get("protest_rights", 1.0)
        academic_freedom = current_metrics.get("academic_freedom", 1.0)
        
        # Calculate composite democratic health score
        scores = [
            election_integrity, media_freedom, civil_liberties,
            judicial_independence, legislative_effectiveness, civil_service_independence,
            civil_society_space, protest_rights, academic_freedom
        ]
        democratic_health = sum(scores) / len(scores)
        
        # Calculate backsliding velocity (would need historical data in practice)
        backsliding_velocity = max(0.0, 1.0 - democratic_health) * 0.5  # Simplified calculation
        
        # Generate early warning indicators
        early_warnings = []
        if election_integrity < 0.7:
            early_warnings.append("Electoral integrity severely compromised")
        if media_freedom < 0.5:
            early_warnings.append("Media freedom critically restricted")
        if civil_society_space < 0.6:
            early_warnings.append("Civil society space under severe pressure")
        if judicial_independence < 0.4:
            early_warnings.append("Judicial independence largely eliminated")
        
        # Identify critical vulnerabilities
        vulnerabilities = []
        if democratic_health < 0.5:
            vulnerabilities.extend([
                "Democratic institutions critically weakened",
                "Authoritarian consolidation advanced",
                "Opposition space severely restricted"
            ])
        elif democratic_health < 0.7:
            vulnerabilities.extend([
                "Democratic norms under significant pressure",
                "Institutional capture proceeding",
                "Civil society facing restrictions"
            ])
        
        backsliding_indicators = DemocraticBackslidingIndicators(
            country=country,
            assessment_date=datetime.now(),
            strongman_id=strongman_id,
            election_integrity_score=election_integrity,
            media_freedom_score=media_freedom,
            civil_liberties_score=civil_liberties,
            judicial_independence_score=judicial_independence,
            legislative_effectiveness_score=legislative_effectiveness,
            civil_service_independence=civil_service_independence,
            civil_society_space=civil_society_space,
            protest_rights=protest_rights,
            academic_freedom=academic_freedom,
            democratic_health_score=democratic_health,
            backsliding_velocity=backsliding_velocity,
            early_warning_indicators=early_warnings,
            critical_vulnerabilities=vulnerabilities
        )
        
        # Store assessment
        assessment_key = f"{country}_{strongman_id}_{datetime.now().strftime('%Y%m%d')}"
        self.backsliding_assessments[assessment_key] = backsliding_indicators
        
        return backsliding_indicators
    
    def analyze_strongman_network_coordination(self, 
                                             strongman_ids: List[str],
                                             coordination_evidence: List[str]) -> StrongmanNetworkAnalysis:
        """
        Analyze coordination and mutual support among strongman leaders
        """
        
        network_id = f"NETWORK_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Analyze coordination mechanisms
        coordination_types = {
            "propaganda_coordination": ["shared_narratives", "synchronized_messaging", "mutual_defense"],
            "economic_cooperation": ["trade_agreements", "energy_deals", "sanctions_evasion"],
            "security_cooperation": ["intelligence_sharing", "military_exercises", "opposition_targeting"]
        }
        
        detected_coordination = {coord_type: [] for coord_type in coordination_types.keys()}
        
        for evidence in coordination_evidence:
            for coord_type, indicators in coordination_types.items():
                if any(indicator in evidence.lower() for indicator in indicators):
                    detected_coordination[coord_type].append(evidence)
        
        # Calculate coordination effectiveness
        total_evidence = len(coordination_evidence)
        coordination_effectiveness = min(1.0, total_evidence / 10.0)  # Normalized to evidence volume
        
        # Assess mutual support level
        mutual_support_indicators = [
            "diplomatic_defense", "sanctions_evasion_support", "opposition_suppression_coordination",
            "international_forum_coordination", "military_cooperation"
        ]
        
        support_evidence = [ev for ev in coordination_evidence 
                          if any(indicator in ev.lower() for indicator in mutual_support_indicators)]
        mutual_support_level = min(1.0, len(support_evidence) / 5.0)
        
        # Assess democratic threat level
        network_size_factor = len(strongman_ids) / 10.0  # Normalized network size
        coordination_factor = coordination_effectiveness
        support_factor = mutual_support_level
        
        democratic_threat = min(1.0, (network_size_factor + coordination_factor + support_factor) / 3.0)
        
        # Calculate international norm erosion
        norm_erosion_evidence = [
            "international_law_violations", "democratic_norm_undermining", "authoritarian_legitimization",
            "election_interference", "sovereignty_violations"
        ]
        
        erosion_evidence = [ev for ev in coordination_evidence 
                          if any(indicator in ev.lower() for indicator in norm_erosion_evidence)]
        international_norm_erosion = min(1.0, len(erosion_evidence) / 3.0)
        
        network_analysis = StrongmanNetworkAnalysis(
            network_id=network_id,
            analysis_date=datetime.now(),
            strongman_members=strongman_ids,
            coordination_mechanisms=coordination_evidence,
            propaganda_coordination=detected_coordination["propaganda_coordination"],
            economic_cooperation=detected_coordination["economic_cooperation"],
            security_cooperation=detected_coordination["security_cooperation"],
            coordination_effectiveness=coordination_effectiveness,
            mutual_support_level=mutual_support_level,
            democratic_threat_level=democratic_threat,
            international_norm_erosion=international_norm_erosion
        )
        
        self.network_analyses[network_id] = network_analysis
        return network_analysis
    
    def generate_strongman_threat_assessment(self, 
                                           strongman_id: str,
                                           assessment_scope: str = "comprehensive") -> Dict[str, Any]:
        """
        Generate comprehensive threat assessment for strongman leader
        """
        
        if strongman_id not in self.strongman_profiles:
            raise ValueError(f"Strongman {strongman_id} not found")
        
        strongman = self.strongman_profiles[strongman_id]
        
        # Overall threat level calculation
        threat_factors = [
            strongman.institutional_control_score,
            strongman.opposition_suppression_level,
            strongman.cult_development_score,
            strongman.propaganda_effectiveness,
            1.0 - strongman.international_legitimacy  # Low legitimacy = high threat
        ]
        
        overall_threat_level = sum(threat_factors) / len(threat_factors)
        
        # Categorize threat level
        if overall_threat_level > 0.8:
            threat_category = "CRITICAL"
        elif overall_threat_level > 0.6:
            threat_category = "HIGH"
        elif overall_threat_level > 0.4:
            threat_category = "MODERATE"
        else:
            threat_category = "LOW"
        
        # Identify primary threats
        primary_threats = []
        if strongman.institutional_control_score > 0.7:
            primary_threats.append("Institutional capture and democratic erosion")
        if strongman.opposition_suppression_level > 0.7:
            primary_threats.append("Opposition suppression and civil society targeting")
        if strongman.cult_development_score > 0.7:
            primary_threats.append("Personality cult and authoritarian legitimacy")
        if strongman.propaganda_effectiveness > 0.7:
            primary_threats.append("Information warfare and narrative control")
        
        # Generate countermeasure recommendations
        countermeasures = self._generate_comprehensive_countermeasures(strongman)
        
        # Assess regional/international impact
        international_impact = self._assess_international_impact(strongman)
        
        return {
            "strongman_id": strongman_id,
            "strongman_name": strongman.name,
            "country": strongman.country,
            "strongman_type": strongman.strongman_type.value,
            "consolidation_phase": strongman.consolidation_phase.value,
            "overall_threat_level": overall_threat_level,
            "threat_category": threat_category,
            "primary_threats": primary_threats,
            "institutional_control": {
                "score": strongman.institutional_control_score,
                "captured_institutions": [inst.value for inst in strongman.captured_institutions],
                "capture_methods": strongman.institution_capture_methods
            },
            "propaganda_analysis": {
                "effectiveness": strongman.propaganda_effectiveness,
                "techniques": [tech.value for tech in strongman.propaganda_techniques],
                "narrative_methods": strongman.narrative_control_methods
            },
            "opposition_suppression": {
                "level": strongman.opposition_suppression_level,
                "suppressed_groups": strongman.suppressed_opposition,
                "resistance_movements": [res.value for res in strongman.resistance_movements]
            },
            "international_dimension": international_impact,
            "countermeasure_recommendations": countermeasures,
            "monitoring_priorities": self._generate_monitoring_priorities(strongman.strongman_type),
            "assessment_timestamp": datetime.now().isoformat()
        }
    
    # Helper methods
    def _generate_emergence_countermeasures(self, probability: float, strongman_type: StrongmanType) -> List[str]:
        """Generate countermeasures for emerging strongman"""
        countermeasures = []
        
        if probability > 0.6:
            countermeasures.extend([
                "Immediate democratic safeguard activation",
                "Opposition coalition building",
                "International democracy support engagement",
                "Media independence protection measures"
            ])
        
        # Type-specific countermeasures
        if strongman_type == StrongmanType.POPULIST_NATIONALIST:
            countermeasures.extend([
                "Counter-populist messaging strategies",
                "Economic inequality addressing",
                "Fact-checking and media literacy programs"
            ])
        elif strongman_type == StrongmanType.TECHNOCRATIC_AUTHORITARIAN:
            countermeasures.extend([
                "Democratic accountability mechanisms",
                "Transparency and oversight strengthening",
                "Civil society space protection"
            ])
        
        return countermeasures
    
    def _generate_monitoring_priorities(self, strongman_type: StrongmanType) -> List[str]:
        """Generate monitoring priorities based on strongman type"""
        base_priorities = [
            "Institutional capture attempts",
            "Opposition suppression activities",
            "Media freedom restrictions",
            "Electoral manipulation"
        ]
        
        type_specific = {
            StrongmanType.POPULIST_NATIONALIST: [
                "Populist rhetoric escalation",
                "Nationalist narrative promotion",
                "Anti-elite messaging intensification"
            ],
            StrongmanType.TECHNOCRATIC_AUTHORITARIAN: [
                "Technocratic legitimacy claims",
                "Efficiency vs democracy trade-offs",
                "Surveillance state expansion"
            ],
            StrongmanType.KLEPTOCRATIC_STRONGMAN: [
                "Corruption network expansion",
                "Wealth concentration patterns",
                "Oligarch coordination"
            ],
            StrongmanType.THEOCRATIC_STRONGMAN: [
                "Religious authority claims",
                "Traditional values manipulation",
                "Secular opposition targeting"
            ]
        }
        
        return base_priorities + type_specific.get(strongman_type, [])
    
    def _generate_capture_resistance_strategies(self, institution: InstitutionType, phase: str) -> List[str]:
        """Generate institution-specific resistance strategies"""
        base_strategies = self.resistance_strategies.get("institutional_resistance", [])
        
        institution_specific = {
            InstitutionType.JUDICIARY: [
                "Judicial independence advocacy",
                "Legal profession mobilization",
                "Constitutional law enforcement",
                "International court engagement"
            ],
            InstitutionType.MEDIA: [
                "Independent journalism support",
                "Alternative platform development",
                "Press freedom advocacy",
                "International media partnerships"
            ],
            InstitutionType.MILITARY: [
                "Professional military norms reinforcement",
                "Civilian oversight maintenance",
                "International military cooperation",
                "Veterans organization engagement"
            ]
        }
        
        return base_strategies + institution_specific.get(institution, [])
    
    def _generate_comprehensive_countermeasures(self, strongman: StrongmanProfile) -> Dict[str, List[str]]:
        """Generate comprehensive countermeasures for strongman threat"""
        return {
            "immediate_actions": [
                "Democratic institution protection",
                "Opposition coordination support",
                "Independent media protection",
                "Civil society mobilization"
            ],
            "medium_term_strategies": [
                "Constitutional reform if needed",
                "Electoral system strengthening",
                "Judicial independence restoration",
                "Anti-corruption measures"
            ],
            "long_term_approaches": [
                "Democratic culture strengthening",
                "Civic education enhancement", 
                "Economic inequality reduction",
                "International democracy cooperation"
            ],
            "international_measures": [
                "Targeted sanctions",
                "Diplomatic isolation",
                "Democracy support programs",
                "International monitoring"
            ]
        }
    
    def _assess_international_impact(self, strongman: StrongmanProfile) -> Dict[str, Any]:
        """Assess international impact of strongman"""
        return {
            "regional_influence": strongman.institutional_control_score * 0.8,
            "democratic_contagion_risk": strongman.propaganda_effectiveness * 0.7,
            "international_alliance_impact": len(strongman.strongman_allies) * 0.1,
            "sanctions_resilience": strongman.international_legitimacy,
            "spillover_threats": [
                "Democratic norm erosion in region",
                "Authoritarian alliance strengthening",
                "Opposition movement targeting",
                "Information warfare export"
            ]
        }


if __name__ == "__main__":
    # Demonstration of strongman analysis system
    strongman_system = StrongmanAnalysisSystem()
    
    print("=" * 80)
    print("STRONGMAN ANALYSIS SYSTEM DEMONSTRATION")
    print("=" * 80)
    
    # Example 1: Analyze potential strongman emergence
    print("\n1. STRONGMAN EMERGENCE ANALYSIS")
    print("-" * 80)
    
    emergence_indicators = [
        "populist_rhetoric_increase",
        "media_criticism_escalation", 
        "institutional_norm_violations",
        "opposition_delegitimization",
        "conspiracy_theory_promotion"
    ]
    
    emergence_analysis = strongman_system.analyze_strongman_emergence(
        "Fictional Leader",
        "Example Country",
        emergence_indicators
    )
    
    print(f"Emergence Probability: {emergence_analysis['emergence_probability']:.2f}")
    print(f"Predicted Type: {emergence_analysis['predicted_strongman_type']}")
    print(f"Risk Level: {emergence_analysis['risk_level']}")
    print(f"Early Warnings: {', '.join(emergence_analysis['early_warnings'][:2])}")
    
    # Example 2: Institutional capture risk assessment
    print("\n2. INSTITUTIONAL CAPTURE RISK ASSESSMENT")
    print("-" * 80)
    
    capture_indicators = [
        "judicial_appointment_control",
        "court_budget_manipulation",
        "prosecutorial_pressure"
    ]
    
    capture_risk = strongman_system.assess_institutional_capture_risk(
        "PUTIN_RU",
        InstitutionType.JUDICIARY,
        capture_indicators
    )
    
    print(f"Institution: {capture_risk['institution']}")
    print(f"Capture Risk Score: {capture_risk['capture_risk_score']:.2f}")
    print(f"Capture Phase: {capture_risk['capture_phase']}")
    print(f"Urgency Level: {capture_risk['urgency_level']}")
    
    # Example 3: Democratic backsliding evaluation
    print("\n3. DEMOCRATIC BACKSLIDING EVALUATION")
    print("-" * 80)
    
    democratic_metrics = {
        "election_integrity_score": 0.4,
        "media_freedom_score": 0.3,
        "civil_liberties_score": 0.5,
        "judicial_independence_score": 0.2,
        "civil_society_space": 0.3
    }
    
    backsliding = strongman_system.evaluate_democratic_backsliding(
        "Russia",
        "PUTIN_RU",
        democratic_metrics
    )
    
    print(f"Democratic Health Score: {backsliding.democratic_health_score:.2f}")
    print(f"Backsliding Velocity: {backsliding.backsliding_velocity:.2f}")
    print(f"Critical Vulnerabilities: {len(backsliding.critical_vulnerabilities)}")
    print(f"Early Warnings: {len(backsliding.early_warning_indicators)}")
    
    # Example 4: Strongman network analysis
    print("\n4. STRONGMAN NETWORK COORDINATION ANALYSIS")
    print("-" * 80)
    
    network_evidence = [
        "shared_narratives about Western threats",
        "coordinated_sanctions_evasion_mechanisms",
        "intelligence_sharing_agreements",
        "synchronized_messaging_on_sovereignty",
        "mutual_diplomatic_defense"
    ]
    
    network_analysis = strongman_system.analyze_strongman_network_coordination(
        ["PUTIN_RU", "XI_CN", "ERDOGAN_TR"],
        network_evidence
    )
    
    print(f"Network Members: {len(network_analysis.strongman_members)}")
    print(f"Coordination Effectiveness: {network_analysis.coordination_effectiveness:.2f}")
    print(f"Democratic Threat Level: {network_analysis.democratic_threat_level:.2f}")
    print(f"International Norm Erosion: {network_analysis.international_norm_erosion:.2f}")
    
    # Example 5: Comprehensive threat assessment
    print("\n5. COMPREHENSIVE STRONGMAN THREAT ASSESSMENT")
    print("-" * 80)
    
    threat_assessment = strongman_system.generate_strongman_threat_assessment("PUTIN_RU")
    
    print(f"Strongman: {threat_assessment['strongman_name']}")
    print(f"Threat Category: {threat_assessment['threat_category']}")
    print(f"Overall Threat Level: {threat_assessment['overall_threat_level']:.2f}")
    print(f"Primary Threats: {len(threat_assessment['primary_threats'])}")
    print(f"Captured Institutions: {len(threat_assessment['institutional_control']['captured_institutions'])}")
    print(f"Countermeasure Categories: {len(threat_assessment['countermeasure_recommendations'])}")
    
    print("\n" + "=" * 80)
    print("STRONGMAN ANALYSIS SYSTEM READY FOR INTEGRATION")
    print("=" * 80)