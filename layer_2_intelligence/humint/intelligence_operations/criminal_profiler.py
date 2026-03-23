"""
Criminal Profiler - Behavioral Pattern Analysis
================================================

Criminal behavioral profiling for threat actor analysis.
Analyzes modus operandi, criminal signatures, victimology, and case linkage.

Applications:
- Threat actor profiling (cybercriminals, APT groups)
- Criminal pattern analysis
- Serial crime linkage
- Behavioral signature detection
- Attack campaign attribution
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional, Set
from enum import Enum
import statistics


class CriminalType(Enum):
    """Criminal classification"""
    ORGANIZED = "organized"
    DISORGANIZED = "disorganized"
    MIXED = "mixed"
    POWER_CONTROL = "power_control"
    HEDONISTIC = "hedonistic"
    MISSION_ORIENTED = "mission_oriented"
    VISIONARY = "visionary"
    COMFORT = "comfort"  # Material gain
    SEXUAL_PREDATOR = "sexual_predator"  # Sexual offender
    SADISTIC = "sadistic"  # Sadistic offender


class SexualOffenderType(Enum):
    """Sexual offender subtypes"""
    CHILD_MOLESTER_PREFERENTIAL = "child_molester_preferential"  # Pedophile
    CHILD_MOLESTER_SITUATIONAL = "child_molester_situational"  # Opportunistic
    RAPIST_POWER_ASSERTIVE = "rapist_power_assertive"  # Domination
    RAPIST_POWER_REASSURANCE = "rapist_power_reassurance"  # Inadequacy compensation
    RAPIST_ANGER_RETALIATION = "rapist_anger_retaliation"  # Revenge driven
    RAPIST_ANGER_EXCITATION = "rapist_anger_excitation"  # Sadistic
    SERIAL_RAPIST = "serial_rapist"  # Multiple victims
    MIXED_OFFENDER = "mixed_offender"  # Multiple victim types
    OPPORTUNISTIC = "opportunistic"  # Crime of opportunity
    CONTACT_OFFENDER = "contact_offender"  # Physical contact
    NON_CONTACT_OFFENDER = "non_contact_offender"  # Voyeurism, exploitation


class GroomingBehavior(Enum):
    """Grooming and manipulation tactics"""
    TRUST_BUILDING = "trust_building"  # Building rapport
    DESENSITIZATION = "desensitization"  # Gradual boundary violation
    ISOLATION = "isolation"  # Separating from support
    GIFT_GIVING = "gift_giving"  # Material rewards
    SPECIAL_ATTENTION = "special_attention"  # Making victim feel special
    SECRECY_ENFORCEMENT = "secrecy_enforcement"  # Intimidation/threats
    NORMALIZATION = "normalization"  # Presenting abuse as normal
    ROLE_REVERSAL = "role_reversal"  # Making victim responsible


class MOCategory(Enum):
    """Modus Operandi categories"""
    APPROACH = "approach"  # How target is approached
    METHOD = "method"  # How crime is committed
    CONTROL = "control"  # How victim/target is controlled
    ESCAPE = "escape"  # How offender escapes
    DISPOSAL = "disposal"  # How evidence is handled
    TIMING = "timing"  # When crimes occur
    LOCATION = "location"  # Where crimes occur


class SignatureType(Enum):
    """Criminal signature types (psychological needs)"""
    RITUAL = "ritual"  # Ritualistic behavior
    TROPHY = "trophy"  # Taking souvenirs
    POSING = "posing"  # Arranging scene
    OVERKILL = "overkill"  # Excessive violence
    TAUNTING = "taunting"  # Taunting investigators
    STAGING = "staging"  # Staging crime scene
    SYMBOLIC = "symbolic"  # Symbolic acts


class VictimSelection(Enum):
    """Victim/target selection criteria"""
    OPPORTUNITY = "opportunity"  # Crime of opportunity
    SPECIFIC_TYPE = "specific_type"  # Specific victim type
    KNOWN_TARGET = "known_target"  # Known to offender
    SYMBOLIC = "symbolic"  # Symbolic significance
    ACCESSIBLE = "accessible"  # Easy access
    VULNERABLE = "vulnerable"  # Perceived vulnerability


class RiskLevel(Enum):
    """Risk assessment levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"


@dataclass
class ModusOperandi:
    """Modus Operandi - How crime is committed"""
    mo_id: str
    category: MOCategory
    description: str
    
    # Characteristics
    skill_level: str = "basic"  # basic, intermediate, advanced, expert
    planning_level: str = "low"  # low, moderate, high
    tools_used: List[str] = field(default_factory=list)
    timing_pattern: str = ""
    location_pattern: str = ""
    
    # Consistency
    frequency_count: int = 1
    consistency_score: float = 0.0  # 0-1, how consistent across crimes


@dataclass
class CriminalSignature:
    """Criminal Signature - Psychological need/calling card"""
    signature_id: str
    signature_type: SignatureType
    description: str
    
    # Pattern analysis
    psychological_need: str = ""  # What need it fulfills
    consistency: float = 1.0  # 0-1, how consistent
    uniqueness: float = 0.5  # 0-1, how unique to this offender
    
    # Occurrences
    case_ids: List[str] = field(default_factory=list)
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None


@dataclass
class Victim:
    """Victim/Target profile"""
    victim_id: str
    
    # Demographics
    age: Optional[int] = None
    gender: str = ""
    occupation: str = ""
    location: str = ""
    
    # Risk factors
    risk_level: RiskLevel = RiskLevel.LOW
    vulnerability_factors: List[str] = field(default_factory=list)
    
    # Selection
    selection_criteria: VictimSelection = VictimSelection.OPPORTUNITY
    relationship_to_offender: str = "stranger"
    
    # Sexual offense specific
    grooming_behaviors: List[GroomingBehavior] = field(default_factory=list)
    contact_type: str = ""  # physical, non-contact, online
    victim_type_preference: str = ""  # child, adult, elderly, etc.


@dataclass
class CrimeScene:
    """Crime scene analysis"""
    scene_id: str
    case_id: str
    location: str
    datetime_occurred: datetime
    
    # Scene characteristics
    scene_type: str = "indoor"  # indoor, outdoor, vehicle, virtual
    control_level: str = "low"  # low, moderate, high (offender control)
    organization_level: str = "disorganized"  # organized, disorganized, mixed
    
    # Physical evidence
    evidence_present: List[str] = field(default_factory=list)
    evidence_removed: List[str] = field(default_factory=list)
    staging_indicators: List[str] = field(default_factory=list)
    
    # Behavioral evidence
    violence_level: str = "low"  # low, moderate, high, extreme
    ritual_elements: List[str] = field(default_factory=list)
    message_left: bool = False
    trophies_taken: List[str] = field(default_factory=list)


@dataclass
class CriminalCase:
    """Individual criminal case"""
    case_id: str
    case_date: datetime
    
    # Case details
    crime_type: str
    location: str
    victim: Optional[Victim] = None
    crime_scene: Optional[CrimeScene] = None
    
    # MO and signature
    modus_operandi: List[ModusOperandi] = field(default_factory=list)
    signatures: List[CriminalSignature] = field(default_factory=list)
    
    # Status
    solved: bool = False
    offender_identified: str = ""


@dataclass
class CriminalProfile:
    """Complete criminal behavioral profile"""
    profile_id: str
    subject_name: str
    profile_date: datetime
    
    # Classification
    criminal_type: CriminalType = CriminalType.MIXED
    sophistication_level: str = "intermediate"  # basic, intermediate, advanced, expert
    
    # Behavioral patterns
    modus_operandi_patterns: List[ModusOperandi] = field(default_factory=list)
    signature_behaviors: List[CriminalSignature] = field(default_factory=list)
    
    # Victimology
    victim_profile: Dict[str, any] = field(default_factory=dict)
    selection_method: VictimSelection = VictimSelection.OPPORTUNITY
    
    # Sexual offense specific
    sexual_offender_type: Optional[SexualOffenderType] = None
    grooming_pattern: List[GroomingBehavior] = field(default_factory=list)
    fantasy_indicators: List[str] = field(default_factory=list)
    
    # Temporal patterns
    time_patterns: Dict[str, int] = field(default_factory=dict)  # day of week, time of day
    escalation_detected: bool = False
    cooling_off_period: Optional[int] = None  # days between crimes
    
    # Geographic patterns
    geographic_anchor: str = ""  # Home base or comfort zone
    geographic_pattern: str = "clustered"  # clustered, spread, commuter
    
    # Risk assessment
    violence_potential: float = 0.5  # 0-1
    reoffense_risk: float = 0.5  # 0-1
    dangerousness: RiskLevel = RiskLevel.MODERATE
    
    # Case linkage
    linked_cases: List[str] = field(default_factory=list)
    confidence_score: float = 0.5  # 0-1
    
    # Recommendations
    investigative_priorities: List[str] = field(default_factory=list)
    red_flags: List[str] = field(default_factory=list)
    profile_summary: str = ""


class CriminalProfiler:
    """
    Criminal Behavioral Profiler
    
    Analyzes criminal behavior patterns to create profiles and link cases.
    
    Applications:
    - Cyber threat actor profiling
    - APT group attribution
    - Criminal campaign analysis
    - Attack pattern recognition
    - Serial crime linkage
    """
    
    def __init__(self):
        self.cases: Dict[str, CriminalCase] = {}
        self.profiles: Dict[str, CriminalProfile] = {}
        self.mo_database: Dict[str, List[ModusOperandi]] = {}
        self.signature_database: Dict[str, List[CriminalSignature]] = {}
        self.profile_count = 0
    
    def add_case(self, case: CriminalCase) -> None:
        """Add case to database"""
        self.cases[case.case_id] = case
        
        # Index MO patterns
        for mo in case.modus_operandi:
            if mo.category.value not in self.mo_database:
                self.mo_database[mo.category.value] = []
            self.mo_database[mo.category.value].append(mo)
        
        # Index signatures
        for sig in case.signatures:
            if sig.signature_type.value not in self.signature_database:
                self.signature_database[sig.signature_type.value] = []
            self.signature_database[sig.signature_type.value].append(sig)
    
    def create_profile(
        self,
        subject_name: str,
        case_ids: List[str],
        profile_id: str = "profile_001"
    ) -> CriminalProfile:
        """
        Create criminal behavioral profile from cases.
        
        Args:
            subject_name: Name/identifier of subject
            case_ids: List of case IDs to analyze
            profile_id: Unique profile identifier
            
        Returns:
            CriminalProfile with behavioral analysis
        """
        self.profile_count += 1
        
        profile = CriminalProfile(
            profile_id=profile_id,
            subject_name=subject_name,
            profile_date=datetime.now()
        )
        
        # Get cases
        cases = [self.cases[cid] for cid in case_ids if cid in self.cases]
        if not cases:
            raise ValueError("No valid cases found")
        
        profile.linked_cases = case_ids
        
        # Analyze MO patterns
        self._analyze_modus_operandi(cases, profile)
        
        # Analyze signatures
        self._analyze_signatures(cases, profile)
        
        # Classify criminal type
        self._classify_criminal_type(cases, profile)
        
        # Analyze victimology
        self._analyze_victimology(cases, profile)
        
        # Assess sexual offender type
        self._assess_sexual_offender_type(profile, cases)
        
        # Temporal analysis
        self._analyze_temporal_patterns(cases, profile)
        
        # Risk assessment
        self._assess_risk(profile)
        
        # Generate recommendations
        self._generate_recommendations(profile)
        
        self.profiles[profile_id] = profile
        
        return profile
    
    def _analyze_modus_operandi(self, cases: List[CriminalCase], profile: CriminalProfile) -> None:
        """Analyze modus operandi patterns"""
        all_mos = []
        for case in cases:
            all_mos.extend(case.modus_operandi)
        
        if not all_mos:
            return
        
        # Group by category
        mo_by_category = {}
        for mo in all_mos:
            cat = mo.category.value
            if cat not in mo_by_category:
                mo_by_category[cat] = []
            mo_by_category[cat].append(mo)
        
        # Find consistent patterns
        for category, mos in mo_by_category.items():
            # Calculate consistency
            if len(mos) > 1:
                # Check tool consistency
                all_tools = set()
                for mo in mos:
                    all_tools.update(mo.tools_used)
                
                common_tools = set(mos[0].tools_used)
                for mo in mos[1:]:
                    common_tools &= set(mo.tools_used)
                
                consistency = len(common_tools) / len(all_tools) if all_tools else 0.5
            else:
                consistency = 1.0
            
            # Most common pattern
            representative_mo = mos[0]
            representative_mo.frequency_count = len(mos)
            representative_mo.consistency_score = consistency
            
            profile.modus_operandi_patterns.append(representative_mo)
        
        # Assess sophistication
        skill_levels = [mo.skill_level for mo in all_mos]
        if "expert" in skill_levels:
            profile.sophistication_level = "expert"
        elif "advanced" in skill_levels:
            profile.sophistication_level = "advanced"
        elif "intermediate" in skill_levels:
            profile.sophistication_level = "intermediate"
        else:
            profile.sophistication_level = "basic"
    
    def _analyze_signatures(self, cases: List[CriminalCase], profile: CriminalProfile) -> None:
        """Analyze criminal signatures"""
        all_signatures = []
        for case in cases:
            all_signatures.extend(case.signatures)
        
        if not all_signatures:
            return
        
        # Group by type
        sig_by_type = {}
        for sig in all_signatures:
            sig_type = sig.signature_type.value
            if sig_type not in sig_by_type:
                sig_by_type[sig_type] = []
            sig_by_type[sig_type].append(sig)
        
        # Consolidate signatures
        for sig_type, sigs in sig_by_type.items():
            representative_sig = sigs[0]
            representative_sig.case_ids = [s.signature_id for s in sigs]
            representative_sig.consistency = len(sigs) / len(cases)
            profile.signature_behaviors.append(representative_sig)
    
    def _classify_criminal_type(self, cases: List[CriminalCase], profile: CriminalProfile) -> None:
        """Classify criminal type"""
        if not cases:
            return
        
        organized_count = 0
        disorganized_count = 0
        
        for case in cases:
            if case.crime_scene:
                if case.crime_scene.organization_level == "organized":
                    organized_count += 1
                elif case.crime_scene.organization_level == "disorganized":
                    disorganized_count += 1
        
        total = organized_count + disorganized_count
        
        if total == 0:
            profile.criminal_type = CriminalType.MIXED
        elif organized_count / total > 0.7:
            profile.criminal_type = CriminalType.ORGANIZED
        elif disorganized_count / total > 0.7:
            profile.criminal_type = CriminalType.DISORGANIZED
        else:
            profile.criminal_type = CriminalType.MIXED
    
    def _analyze_victimology(self, cases: List[CriminalCase], profile: CriminalProfile) -> None:
        """Analyze victim patterns"""
        victims = [case.victim for case in cases if case.victim]
        
        if not victims:
            return
        
        # Age pattern
        ages = [v.age for v in victims if v.age is not None]
        if ages:
            profile.victim_profile["avg_age"] = statistics.mean(ages)
            profile.victim_profile["age_range"] = (min(ages), max(ages))
        
        # Gender pattern
        genders = [v.gender for v in victims if v.gender]
        if genders:
            gender_counts = {g: genders.count(g) for g in set(genders)}
            profile.victim_profile["gender_preference"] = max(gender_counts, key=gender_counts.get)
        
        # Risk level pattern
        risk_levels = [v.risk_level.value for v in victims]
        if risk_levels:
            high_risk = risk_levels.count("high") + risk_levels.count("extreme")
            profile.victim_profile["targets_high_risk"] = high_risk / len(risk_levels) > 0.5
        
        # Selection method
        selections = [v.selection_criteria for v in victims]
        if selections:
            most_common = max(set(selections), key=selections.count)
            profile.selection_method = most_common
    
    def _analyze_temporal_patterns(self, cases: List[CriminalCase], profile: CriminalProfile) -> None:
        """Analyze temporal patterns"""
        if len(cases) < 2:
            return
        
        # Sort by date
        sorted_cases = sorted(cases, key=lambda c: c.case_date)
        
        # Calculate time between crimes
        intervals = []
        for i in range(len(sorted_cases) - 1):
            delta = sorted_cases[i+1].case_date - sorted_cases[i].case_date
            intervals.append(delta.days)
        
        if intervals:
            profile.cooling_off_period = int(statistics.mean(intervals))
            
            # Check for escalation (decreasing intervals)
            if len(intervals) >= 3:
                first_half_avg = statistics.mean(intervals[:len(intervals)//2])
                second_half_avg = statistics.mean(intervals[len(intervals)//2:])
                
                if second_half_avg < first_half_avg * 0.7:  # 30% decrease
                    profile.escalation_detected = True
        
        # Day of week patterns
        days = [c.case_date.weekday() for c in cases]
        profile.time_patterns["most_common_day"] = max(set(days), key=days.count)
    
    def _assess_risk(self, profile: CriminalProfile) -> None:
        """Assess risk levels"""
        risk_score = 0.0
        
        # Sophistication
        if profile.sophistication_level == "expert":
            risk_score += 0.3
        elif profile.sophistication_level == "advanced":
            risk_score += 0.2
        
        # Organization
        if profile.criminal_type == CriminalType.ORGANIZED:
            risk_score += 0.2
        
        # Signatures indicating violence
        violence_sigs = [SignatureType.OVERKILL, SignatureType.RITUAL]
        for sig in profile.signature_behaviors:
            if sig.signature_type in violence_sigs:
                risk_score += 0.15
        
        # Escalation
        if profile.escalation_detected:
            risk_score += 0.25
        
        # Cooling off period (shorter = higher risk)
        if profile.cooling_off_period and profile.cooling_off_period < 30:
            risk_score += 0.1
        
        profile.violence_potential = min(1.0, risk_score)
        profile.reoffense_risk = min(1.0, risk_score + 0.2)  # Slightly higher
        
        # Classify dangerousness
        if profile.violence_potential >= 0.75:
            profile.dangerousness = RiskLevel.EXTREME
        elif profile.violence_potential >= 0.5:
            profile.dangerousness = RiskLevel.HIGH
        elif profile.violence_potential >= 0.25:
            profile.dangerousness = RiskLevel.MODERATE
        else:
            profile.dangerousness = RiskLevel.LOW
    
    def _assess_sexual_offender_type(self, profile: CriminalProfile, cases: List[CriminalCase]) -> None:
        """Classify sexual offender type based on behavioral patterns"""
        if not cases:
            return
        
        # Analyze victim patterns
        victims = [case.victim for case in cases if case.victim]
        if not victims:
            return
        
        victim_ages = [v.age for v in victims if v.age is not None]
        victim_genders = [v.gender for v in victims if v.gender]
        grooming_behaviors = []
        for v in victims:
            grooming_behaviors.extend(v.grooming_behaviors)
        
        contact_types = [v.contact_type for v in victims if v.contact_type]
        
        # Classification logic
        child_victims = sum(1 for age in victim_ages if age < 18)
        adult_victims = sum(1 for age in victim_ages if age >= 18)
        
        # Child molester classification
        if child_victims > 0 and adult_victims == 0:
            if grooming_behaviors and len(grooming_behaviors) >= 3:
                profile.sexual_offender_type = SexualOffenderType.CHILD_MOLESTER_PREFERENTIAL
                profile.fantasy_indicators.append("Preferential interest in children")
                profile.grooming_pattern = list(set(grooming_behaviors))
            else:
                profile.sexual_offender_type = SexualOffenderType.CHILD_MOLESTER_SITUATIONAL
                profile.fantasy_indicators.append("Opportunistic child offender")
        
        # Rapist classification
        elif adult_victims > 0:
            # Check for sadistic elements
            sadistic_indicators = 0
            for case in cases:
                if case.crime_scene:
                    if case.crime_scene.violence_level in ["high", "extreme"]:
                        sadistic_indicators += 1
                    if any("torture" in r.lower() for r in case.crime_scene.ritual_elements):
                        sadistic_indicators += 2
                
                # Check signatures
                for sig in case.signatures:
                    if sig.signature_type == SignatureType.OVERKILL:
                        sadistic_indicators += 1
                    if sig.signature_type == SignatureType.RITUAL:
                        sadistic_indicators += 1
            
            if sadistic_indicators >= 3:
                profile.sexual_offender_type = SexualOffenderType.RAPIST_ANGER_EXCITATION
                profile.fantasy_indicators.append("Sadistic sexual fantasy - arousal from victim suffering")
                profile.criminal_type = CriminalType.SADISTIC
            elif any("anger" in v.victim_type_preference.lower() for v in victims if v.victim_type_preference):
                profile.sexual_offender_type = SexualOffenderType.RAPIST_ANGER_RETALIATION
                profile.fantasy_indicators.append("Anger-driven sexual assault - revenge/retaliation motive")
            elif len(cases) > 2:
                profile.sexual_offender_type = SexualOffenderType.SERIAL_RAPIST
                profile.fantasy_indicators.append("Serial sexual assault pattern - compulsive behavior")
            else:
                # Default to power-assertive
                profile.sexual_offender_type = SexualOffenderType.RAPIST_POWER_ASSERTIVE
                profile.fantasy_indicators.append("Power/control sexual fantasy - domination motive")
        
        # Mixed offender
        elif child_victims > 0 and adult_victims > 0:
            profile.sexual_offender_type = SexualOffenderType.MIXED_OFFENDER
            profile.fantasy_indicators.append("Indiscriminate victim selection - multiple victim types")
        
        # Contact vs non-contact
        if "non-contact" in contact_types or "online" in contact_types:
            if "physical" not in contact_types:
                profile.sexual_offender_type = SexualOffenderType.NON_CONTACT_OFFENDER
                profile.fantasy_indicators.append("Non-contact offense pattern - voyeurism/exploitation")
            else:
                profile.fantasy_indicators.append("Mixed contact pattern - escalation risk")
        
        # Opportunistic
        if all(v.selection_criteria == VictimSelection.OPPORTUNITY for v in victims):
            profile.sexual_offender_type = SexualOffenderType.OPPORTUNISTIC
            profile.fantasy_indicators.append("Opportunistic offender - situational motivation")
        
        # Add sexual offense specific recommendations
        if profile.sexual_offender_type:
            if profile.sexual_offender_type in [
                SexualOffenderType.CHILD_MOLESTER_PREFERENTIAL,
                SexualOffenderType.CHILD_MOLESTER_SITUATIONAL
            ]:
                profile.investigative_priorities.append(
                    "Check for access to children - employment, volunteer work, family connections"
                )
                profile.investigative_priorities.append(
                    "Review online activity - child exploitation material, grooming activity"
                )
            
            if profile.sexual_offender_type == SexualOffenderType.RAPIST_ANGER_EXCITATION:
                profile.red_flags.append(
                    "🚨 SADISTIC OFFENDER - Extreme danger, likely to escalate"
                )
                profile.investigative_priorities.append(
                    "Extreme violence potential - prioritize identification and apprehension"
                )
            
            if len(cases) > 2 and profile.sexual_offender_type:
                profile.red_flags.append(
                    f"⚠️ SERIAL PATTERN - {len(cases)} linked cases, high reoffense risk"
                )
    
    def _generate_recommendations(self, profile: CriminalProfile) -> None:
        """Generate investigative recommendations"""
        # Investigative priorities
        if profile.criminal_type == CriminalType.ORGANIZED:
            profile.investigative_priorities.append(
                "Focus on meticulous crime scene analysis - offender is careful"
            )
            profile.investigative_priorities.append(
                "Check professional/employment records - likely employed"
            )
        
        if profile.sophistication_level in ["advanced", "expert"]:
            profile.investigative_priorities.append(
                "Technical expertise indicated - check specialized training/employment"
            )
        
        if profile.escalation_detected:
            profile.investigative_priorities.append(
                "🚨 ESCALATION DETECTED - Increasing frequency, expect continued activity"
            )
        
        # Red flags
        if profile.dangerousness in [RiskLevel.EXTREME, RiskLevel.HIGH]:
            profile.red_flags.append(
                f"🚨 {profile.dangerousness.value.upper()} DANGER - "
                f"Violence potential: {profile.violence_potential:.0%}"
            )
        
        if profile.signature_behaviors:
            profile.red_flags.append(
                f"⚠️ Signature behaviors detected ({len(profile.signature_behaviors)}) - "
                "psychological needs driving behavior"
            )
        
        # Confidence
        case_count = len(profile.linked_cases)
        profile.confidence_score = min(0.95, 0.4 + (case_count * 0.1))
        
        # Summary
        profile.profile_summary = (
            f"Criminal type: {profile.criminal_type.value}. "
            f"Sophistication: {profile.sophistication_level}. "
            f"Linked cases: {len(profile.linked_cases)}. "
            f"Dangerousness: {profile.dangerousness.value}. "
            f"Reoffense risk: {profile.reoffense_risk:.0%}. "
            f"Confidence: {profile.confidence_score:.0%}."
        )
    
    def link_cases(self, case_id_1: str, case_id_2: str) -> float:
        """
        Calculate linkage probability between two cases.
        
        Returns similarity score 0-1
        """
        if case_id_1 not in self.cases or case_id_2 not in self.cases:
            return 0.0
        
        case1 = self.cases[case_id_1]
        case2 = self.cases[case_id_2]
        
        similarity_score = 0.0
        comparisons = 0
        
        # Compare MO
        if case1.modus_operandi and case2.modus_operandi:
            mo_categories1 = set(mo.category for mo in case1.modus_operandi)
            mo_categories2 = set(mo.category for mo in case2.modus_operandi)
            mo_overlap = len(mo_categories1 & mo_categories2)
            mo_total = len(mo_categories1 | mo_categories2)
            if mo_total > 0:
                similarity_score += mo_overlap / mo_total
                comparisons += 1
        
        # Compare signatures (stronger indicator)
        if case1.signatures and case2.signatures:
            sig_types1 = set(sig.signature_type for sig in case1.signatures)
            sig_types2 = set(sig.signature_type for sig in case2.signatures)
            sig_overlap = len(sig_types1 & sig_types2)
            if sig_overlap > 0:
                similarity_score += 2.0  # Signatures are strong indicators
                comparisons += 1
        
        # Compare victims
        if case1.victim and case2.victim:
            victim_sim = 0.0
            victim_comps = 0
            
            if case1.victim.gender == case2.victim.gender:
                victim_sim += 1.0
                victim_comps += 1
            
            if case1.victim.selection_criteria == case2.victim.selection_criteria:
                victim_sim += 1.0
                victim_comps += 1
            
            if victim_comps > 0:
                similarity_score += victim_sim / victim_comps
                comparisons += 1
        
        return similarity_score / comparisons if comparisons > 0 else 0.0
    
    def get_statistics(self) -> Dict[str, any]:
        """Get profiler statistics"""
        return {
            "total_cases": len(self.cases),
            "profiles_created": self.profile_count,
            "mo_categories": len(self.mo_database),
            "signature_types": len(self.signature_database)
        }


# Test
if __name__ == "__main__":
    print("="*80)
    print("CRIMINAL PROFILER - Test Cases")
    print("="*80)
    
    profiler = CriminalProfiler()
    
    # Test Case 1: Organized cybercriminal
    case1 = CriminalCase(
        case_id="case_001",
        case_date=datetime(2025, 1, 15),
        crime_type="cyber_intrusion",
        location="corporate_network_A"
    )
    
    case1.modus_operandi = [
        ModusOperandi(
            mo_id="mo_001",
            category=MOCategory.APPROACH,
            description="Spear phishing with custom malware",
            skill_level="advanced",
            planning_level="high",
            tools_used=["custom_phishing_kit", "zero_day_exploit"]
        ),
        ModusOperandi(
            mo_id="mo_002",
            category=MOCategory.METHOD,
            description="Lateral movement via stolen credentials",
            skill_level="advanced",
            tools_used=["mimikatz", "custom_backdoor"]
        )
    ]
    
    case1.signatures = [
        CriminalSignature(
            signature_id="sig_001",
            signature_type=SignatureType.TAUNTING,
            description="Leaves message in root directory",
            psychological_need="Recognition and superiority",
            uniqueness=0.9
        )
    ]
    
    case1.victim = Victim(
        victim_id="victim_001",
        occupation="Fortune 500 company",
        risk_level=RiskLevel.HIGH,
        selection_criteria=VictimSelection.SPECIFIC_TYPE
    )
    
    case1.crime_scene = CrimeScene(
        scene_id="scene_001",
        case_id="case_001",
        location="virtual",
        datetime_occurred=datetime(2025, 1, 15),
        scene_type="virtual",
        control_level="high",
        organization_level="organized"
    )
    
    # Test Case 2: Same actor, 30 days later
    case2 = CriminalCase(
        case_id="case_002",
        case_date=datetime(2025, 2, 14),
        crime_type="cyber_intrusion",
        location="corporate_network_B"
    )
    
    case2.modus_operandi = [
        ModusOperandi(
            mo_id="mo_003",
            category=MOCategory.APPROACH,
            description="Spear phishing with custom malware",
            skill_level="advanced",
            planning_level="high",
            tools_used=["custom_phishing_kit", "zero_day_exploit"]
        )
    ]
    
    case2.signatures = [
        CriminalSignature(
            signature_id="sig_002",
            signature_type=SignatureType.TAUNTING,
            description="Leaves similar message in root directory",
            psychological_need="Recognition and superiority",
            uniqueness=0.9
        )
    ]
    
    case2.victim = Victim(
        victim_id="victim_002",
        occupation="Fortune 500 company",
        risk_level=RiskLevel.HIGH,
        selection_criteria=VictimSelection.SPECIFIC_TYPE
    )
    
    case2.crime_scene = CrimeScene(
        scene_id="scene_002",
        case_id="case_002",
        location="virtual",
        datetime_occurred=datetime(2025, 2, 14),
        scene_type="virtual",
        control_level="high",
        organization_level="organized"
    )
    
    # Add cases
    profiler.add_case(case1)
    profiler.add_case(case2)
    
    # Create profile
    print("\n" + "="*80)
    print("CRIMINAL PROFILE: Advanced Cyber Threat Actor")
    print("="*80)
    
    profile = profiler.create_profile(
        subject_name="APT-X (Unknown Actor)",
        case_ids=["case_001", "case_002"]
    )
    
    print(f"\nSubject: {profile.subject_name}")
    print(f"Profile Date: {profile.profile_date.strftime('%Y-%m-%d %H:%M')}")
    print(f"Confidence: {profile.confidence_score:.0%}")
    
    print(f"\n{'='*80}")
    print("CLASSIFICATION")
    print("="*80)
    print(f"Criminal Type: {profile.criminal_type.value.upper()}")
    print(f"Sophistication: {profile.sophistication_level.upper()}")
    print(f"Dangerousness: {profile.dangerousness.value.upper()}")
    
    print(f"\n{'='*80}")
    print("MODUS OPERANDI PATTERNS")
    print("="*80)
    for mo in profile.modus_operandi_patterns:
        print(f"\n{mo.category.value.upper()}:")
        print(f"  Description: {mo.description}")
        print(f"  Skill Level: {mo.skill_level}")
        print(f"  Planning: {mo.planning_level}")
        print(f"  Tools: {', '.join(mo.tools_used)}")
        print(f"  Frequency: {mo.frequency_count} cases")
        print(f"  Consistency: {mo.consistency_score:.0%}")
    
    print(f"\n{'='*80}")
    print("SIGNATURE BEHAVIORS")
    print("="*80)
    for sig in profile.signature_behaviors:
        print(f"\n{sig.signature_type.value.upper()}:")
        print(f"  Description: {sig.description}")
        print(f"  Psychological Need: {sig.psychological_need}")
        print(f"  Uniqueness: {sig.uniqueness:.0%}")
        print(f"  Consistency: {sig.consistency:.0%}")
    
    print(f"\n{'='*80}")
    print("VICTIMOLOGY")
    print("="*80)
    for key, value in profile.victim_profile.items():
        print(f"  {key.replace('_', ' ').title()}: {value}")
    print(f"  Selection Method: {profile.selection_method.value}")
    
    print(f"\n{'='*80}")
    print("TEMPORAL ANALYSIS")
    print("="*80)
    if profile.cooling_off_period:
        print(f"Cooling-off Period: {profile.cooling_off_period} days")
    if profile.escalation_detected:
        print("🚨 ESCALATION DETECTED")
    
    print(f"\n{'='*80}")
    print("RISK ASSESSMENT")
    print("="*80)
    print(f"Violence Potential: {profile.violence_potential:.0%}")
    print(f"Reoffense Risk: {profile.reoffense_risk:.0%}")
    print(f"Dangerousness Level: {profile.dangerousness.value.upper()}")
    
    print(f"\n{'='*80}")
    print("INVESTIGATIVE PRIORITIES")
    print("="*80)
    for priority in profile.investigative_priorities:
        print(f"  • {priority}")
    
    if profile.red_flags:
        print(f"\n{'='*80}")
        print("RED FLAGS")
        print("="*80)
        for flag in profile.red_flags:
            print(f"  {flag}")
    
    print(f"\n{'='*80}")
    print("CASE LINKAGE ANALYSIS")
    print("="*80)
    linkage_score = profiler.link_cases("case_001", "case_002")
    print(f"Case 001 ↔ Case 002 Similarity: {linkage_score:.0%}")
    if linkage_score > 0.7:
        print("✅ HIGH confidence same offender")
    elif linkage_score > 0.4:
        print("⚠️  MODERATE confidence same offender")
    else:
        print("❌ LOW confidence same offender")
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print("="*80)
    print(profile.profile_summary)
    
    # Statistics
    print("\n\n" + "="*80)
    print("PROFILER STATISTICS")
    print("="*80)
    
    stats = profiler.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Criminal Profiler: OPERATIONAL")
