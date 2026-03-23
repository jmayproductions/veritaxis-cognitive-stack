"""
False Flag Shooting Investigation System

Based on "Practical Aspects of Firearms, Ballistics, and Forensic Techniques" (401 pages)
Forensic wound ballistics and evidence analysis for detecting staged/fabricated shooting scenarios

Core forensic indicators:
1. Suicide vs. Homicide wound patterns (80 suicide mentions, 35 homicide)
2. Contact wound classification (hard contact, loose contact, near contact, distant)
3. Range determination from powder tattooing and soot deposition
4. Entrance/exit wound analysis (trajectory reconstruction)
5. Gunshot residue distribution patterns
6. Wound morphology inconsistencies (abrasion rings, bullet paths)

INTELLIGENCE APPLICATIONS:
- Detect staged suicides (execution masked as self-inflicted)
- Identify fabricated self-defense claims (range contradicts narrative)
- Reconstruct actual shooter position vs. official story
- Assess conspiracy theories about mass shootings (ballistic evidence consistency)
- Profile cover-up operations (evidence tampering indicators)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime


class WoundType(Enum):
    """Categories of gunshot wounds"""
    ENTRANCE = "entrance"
    EXIT = "exit"
    GRAZE = "graze"
    PERFORATING = "perforating"  # Both entrance and exit
    PENETRATING = "penetrating"  # Entrance only, bullet lodged
    TANGENTIAL = "tangential"  # Glancing blow


class ContactType(Enum):
    """Contact distance classifications (critical for suicide vs. homicide)"""
    HARD_CONTACT = "hard_contact"  # Muzzle pressed tight against skin
    LOOSE_CONTACT = "loose_contact"  # Light contact, gas escapes
    NEAR_CONTACT = "near_contact"  # Within inches, soot visible
    INTERMEDIATE_RANGE = "intermediate_range"  # Powder tattooing present (6-36 inches)
    DISTANT = "distant"  # No powder or soot (>3 feet typically)


class WeaponType(Enum):
    """Firearm classifications affecting wound characteristics"""
    HANDGUN_SMALL_CALIBER = "handgun_small_caliber"  # .22, .25, .32
    HANDGUN_MEDIUM_CALIBER = "handgun_medium_caliber"  # 9mm, .38, .357
    HANDGUN_LARGE_CALIBER = "handgun_large_caliber"  # .44, .45
    RIFLE_CENTERFIRE = "rifle_centerfire"  # .223, .308, 7.62mm
    RIFLE_RIMFIRE = "rifle_rimfire"  # .22 LR
    SHOTGUN = "shotgun"
    UNKNOWN = "unknown"


class SuicideIndicator(Enum):
    """Patterns typical of genuine suicide"""
    CONTACT_WOUND_HEAD = "contact_wound_head"  # Temple, mouth, under chin
    CONTACT_WOUND_CHEST = "contact_wound_chest"  # Left chest (right-handed)
    GSR_ON_FIRING_HAND = "gsr_on_firing_hand"  # Gunshot residue present
    WEAPON_IN_HAND_OR_NEARBY = "weapon_in_hand_or_nearby"
    SUICIDE_NOTE = "suicide_note"
    ACCESSIBLE_TRIGGER = "accessible_trigger"  # Physically possible to reach
    TYPICAL_LOCATION = "typical_location"  # Temple, mouth, chest
    NO_DEFENSIVE_WOUNDS = "no_defensive_wounds"


class HomicideIndicator(Enum):
    """Patterns suggesting homicide (potentially staged as suicide)"""
    DISTANT_WOUND = "distant_wound"  # No contact/powder, impossible for self-infliction
    ATYPICAL_LOCATION = "atypical_location"  # Back of head, multiple wounds
    DEFENSIVE_WOUNDS = "defensive_wounds"  # Hands, arms
    NO_GSR_ON_HANDS = "no_gsr_on_hands"  # Should be present in suicide
    WEAPON_POSITION_INCONSISTENT = "weapon_position_inconsistent"  # Too far, wrong angle
    MULTIPLE_SHOTS = "multiple_shots"  # Rare in suicide (except .22)
    INACCESSIBLE_TRIGGER = "inaccessible_trigger"  # Physically impossible
    SIGNS_OF_STRUGGLE = "signs_of_struggle"  # Displaced furniture, injuries


class EvidenceInconsistency(Enum):
    """Types of contradictions indicating staging/false flag"""
    RANGE_NARRATIVE_MISMATCH = "range_narrative_mismatch"  # Powder pattern contradicts claimed distance
    TRAJECTORY_IMPOSSIBLE = "trajectory_impossible"  # Bullet path physically impossible for scenario
    GSR_DISTRIBUTION_WRONG = "gsr_distribution_wrong"  # Residue pattern doesn't match story
    WOUND_COUNT_INCONSISTENT = "wound_count_inconsistent"  # More/fewer wounds than bullets fired
    WEAPON_CALIBER_MISMATCH = "weapon_caliber_mismatch"  # Wound doesn't match weapon
    ENTRANCE_EXIT_REVERSAL = "entrance_exit_reversal"  # Entrance claimed as exit
    CONTACT_TYPE_CONTRADICTS = "contact_type_contradicts"  # Contact wound claimed as distant
    TIMING_IMPOSSIBLE = "timing_impossible"  # Multiple wounds too rapid for scenario


class StagingIndicator(Enum):
    """Evidence of deliberate scene manipulation"""
    WEAPON_WIPED_CLEAN = "weapon_wiped_clean"  # Prints removed, suspicious
    BODY_REPOSITIONED = "body_repositioned"  # Blood pooling contradicts position
    BULLET_TRAJECTORY_ALTERED = "bullet_trajectory_altered"  # Walls/objects moved
    GSR_PLANTED = "gsr_planted"  # Unnatural distribution
    CLEANUP_ATTEMPTED = "cleanup_attempted"  # Blood wiped, casings moved
    WITNESS_NARRATIVES_COORDINATED = "witness_narratives_coordinated"  # Too consistent
    EVIDENCE_MISSING = "evidence_missing"  # Bullets, casings disappeared
    TIMELINE_MANIPULATED = "timeline_manipulated"  # Delayed reporting


@dataclass
class WoundProfile:
    """Detailed wound characteristics for analysis"""
    wound_type: WoundType
    location: str  # "left temple", "chest center", "back of head"
    contact_type: ContactType
    abrasion_ring_present: bool  # Entrance wounds have abrasion rings
    abrasion_ring_diameter_mm: Optional[float] = None
    soot_deposition: bool = False  # Present in contact/near-contact
    powder_tattooing: bool = False  # Present in intermediate range
    stellate_laceration: bool = False  # Star-shaped tear (contact to bone)
    muzzle_imprint: bool = False  # Barrel end impression (hard contact)
    wound_diameter_mm: Optional[float] = None
    bullet_path_description: str = ""
    
    def assess_contact_consistency(self) -> Dict:
        """Check if wound features match claimed contact type"""
        inconsistencies = []
        
        # Hard contact should have specific features
        if self.contact_type == ContactType.HARD_CONTACT:
            if not self.soot_deposition:
                inconsistencies.append("Hard contact should have soot driven into wound")
            if self.powder_tattooing:
                inconsistencies.append("Hard contact shouldn't have external powder tattooing")
        
        # Distant should have none of these
        if self.contact_type == ContactType.DISTANT:
            if self.soot_deposition or self.powder_tattooing:
                inconsistencies.append("Distant wound shouldn't have soot or powder")
            if self.muzzle_imprint:
                inconsistencies.append("Distant wound cannot have muzzle imprint")
        
        # Intermediate range should have powder, no soot
        if self.contact_type == ContactType.INTERMEDIATE_RANGE:
            if not self.powder_tattooing:
                inconsistencies.append("Intermediate range should show powder tattooing")
            if self.muzzle_imprint:
                inconsistencies.append("Intermediate range cannot have muzzle imprint")
        
        return {
            "consistent": len(inconsistencies) == 0,
            "inconsistencies": inconsistencies,
            "contact_type_claimed": self.contact_type.value,
            "features_present": {
                "soot": self.soot_deposition,
                "powder": self.powder_tattooing,
                "muzzle_imprint": self.muzzle_imprint,
                "stellate_tear": self.stellate_laceration
            }
        }


@dataclass
class GunshotResidueProfile:
    """GSR distribution pattern (critical for suicide vs. homicide)"""
    gsr_on_firing_hand: bool
    gsr_on_non_firing_hand: bool
    gsr_distribution: str  # "dorsal surface", "palm", "between fingers"
    gsr_density: float  # 0-1 scale (high density = close range firing)
    iron_staining_present: bool = False  # Revolver suicides show iron staining
    gsr_on_clothing: bool = False
    gsr_pattern_description: str = ""
    
    def assess_suicide_consistency(self, claimed_firing_hand: str) -> Dict:
        """Check if GSR matches suicide scenario"""
        issues = []
        
        # Suicide should have GSR on firing hand
        if not self.gsr_on_firing_hand:
            issues.append("No GSR on claimed firing hand (expected in suicide)")
        
        # High density expected for contact suicide
        if self.gsr_density < 0.3:
            issues.append("Low GSR density inconsistent with contact suicide")
        
        # Iron staining common in revolver suicides
        if "revolver" in self.gsr_pattern_description.lower() and not self.iron_staining_present:
            issues.append("Revolver suicide should show iron staining on hand")
        
        return {
            "consistent_with_suicide": len(issues) == 0,
            "issues": issues,
            "gsr_density": self.gsr_density,
            "firing_hand_gsr": self.gsr_on_firing_hand
        }


@dataclass
class ShootingScenario:
    """Claimed narrative of shooting event"""
    scenario_type: str  # "suicide", "self_defense", "accidental", "homicide"
    claimed_shooter: str
    claimed_victim: str
    claimed_weapon: WeaponType
    claimed_range: str  # "contact", "6 feet", "across room"
    claimed_shot_count: int
    claimed_sequence: str  # Description of events
    witness_accounts: List[str] = field(default_factory=list)
    official_narrative: str = ""


@dataclass
class BallisticEvidence:
    """Physical evidence from scene and autopsy"""
    wounds: List[WoundProfile]
    gsr_profile: Optional[GunshotResidueProfile]
    weapon_recovered: bool
    weapon_type_actual: WeaponType
    bullet_caliber: str  # ".38 Special", "9mm", etc.
    cartridge_cases_found: int
    bullets_recovered: int
    bullet_trajectories: List[str]  # Reconstructed paths
    autopsy_findings: str = ""
    scene_description: str = ""


@dataclass
class FalseFlagAssessment:
    """Comprehensive analysis of potential staging/fabrication"""
    scenario_claimed: ShootingScenario
    evidence_actual: BallisticEvidence
    inconsistencies_detected: List[EvidenceInconsistency]
    staging_indicators: List[StagingIndicator]
    suicide_probability: float  # 0-1
    homicide_probability: float  # 0-1
    staging_probability: float  # 0-1
    critical_contradictions: List[str]
    supporting_evidence: List[str]
    alternative_scenario: str = ""
    confidence_level: str = ""


class ShootingInvestigationSystem:
    """
    Main system for analyzing shooting incidents for false flag/staging indicators
    
    Based on forensic ballistics principles:
    - Contact wound patterns (hard, loose, near, intermediate, distant)
    - Entrance/exit wound morphology
    - Gunshot residue distribution
    - Range determination from powder tattooing
    - Trajectory reconstruction
    - Suicide vs. homicide indicators
    """
    
    def __init__(self):
        self.case_database: List[FalseFlagAssessment] = []
        self._load_forensic_patterns()
    
    def _load_forensic_patterns(self):
        """Load known forensic patterns for comparison"""
        
        # Typical suicide wound patterns
        self.suicide_patterns = {
            "temple_contact": {
                "location": "temple (right or left)",
                "contact_type": ContactType.HARD_CONTACT,
                "features": ["soot_in_wound", "muzzle_imprint", "stellate_tear_if_bone"],
                "gsr": "high_density_firing_hand",
                "common_calibers": [".38", ".357", "9mm", ".45"]
            },
            "mouth_contact": {
                "location": "oral cavity",
                "contact_type": ContactType.HARD_CONTACT,
                "features": ["soot_in_mouth", "palate_damage", "back_skull_exit"],
                "gsr": "moderate_hands_face",
                "common_calibers": [".38", ".357", ".44", "shotgun"]
            },
            "under_chin_contact": {
                "location": "submental (under chin)",
                "contact_type": ContactType.HARD_CONTACT,
                "features": ["upward_trajectory", "brain_penetration"],
                "gsr": "high_density_hand_neck",
                "common_calibers": [".38", "9mm", ".45"]
            },
            "chest_contact": {
                "location": "left chest (right-handed)",
                "contact_type": ContactType.HARD_CONTACT,
                "features": ["heart_target", "soot_on_clothing_skin"],
                "gsr": "high_density_firing_hand",
                "common_calibers": [".38", "9mm", ".22"]
            }
        }
        
        # Homicide staging red flags
        self.staging_red_flags = {
            "back_of_head": "Suicide to back of head extremely rare (physically difficult)",
            "distant_temple": "Temple wound without contact features suggests homicide staged as suicide",
            "no_gsr_suicide": "Claimed suicide without GSR on hands is highly suspicious",
            "multiple_head_wounds": "Multiple head wounds rare in suicide (incapacitation after first)",
            "defensive_wounds_suicide": "Defensive wounds contradict suicide narrative",
            "weapon_too_far": "Weapon >3 feet from body inconsistent with suicide",
            "wrong_hand_dominance": "Right-handed person with left-hand suicide uncommon"
        }
    
    def analyze_wound_pattern(self, wound: WoundProfile, scenario: ShootingScenario) -> Dict:
        """
        Analyze single wound for consistency with claimed scenario
        
        Key forensic principles:
        - Entrance wounds have abrasion rings (exit wounds don't)
        - Contact wounds show soot/muzzle imprint (distant don't)
        - Powder tattooing only at intermediate range (6-36 inches)
        - Stellate tears occur when contact wound over bone
        """
        analysis = {
            "wound_location": wound.location,
            "contact_assessment": wound.assess_contact_consistency(),
            "scenario_match": True,
            "red_flags": [],
            "forensic_notes": []
        }
        
        # Check if wound location typical for claimed scenario
        if scenario.scenario_type == "suicide":
            typical_locations = ["temple", "mouth", "under chin", "chest", "head"]
            if not any(loc in wound.location.lower() for loc in typical_locations):
                analysis["red_flags"].append(f"Atypical suicide location: {wound.location}")
                analysis["scenario_match"] = False
            
            # Suicide should be contact or near-contact
            if wound.contact_type in [ContactType.INTERMEDIATE_RANGE, ContactType.DISTANT]:
                analysis["red_flags"].append(f"Suicide claimed but wound is {wound.contact_type.value} (should be contact)")
                analysis["scenario_match"] = False
            
            # Back of head extremely rare for suicide
            if "back" in wound.location.lower() and "head" in wound.location.lower():
                analysis["red_flags"].append("CRITICAL: Back of head wound, suicide physically very difficult")
                analysis["scenario_match"] = False
        
        elif scenario.scenario_type == "self_defense":
            # Self-defense typically distant or intermediate
            if wound.contact_type == ContactType.HARD_CONTACT:
                analysis["red_flags"].append("Hard contact wound inconsistent with self-defense claim")
                analysis["scenario_match"] = False
            
            # Check claimed range matches wound features
            claimed_range_lower = scenario.claimed_range.lower()
            if "close" in claimed_range_lower or "contact" in claimed_range_lower:
                if wound.contact_type == ContactType.DISTANT:
                    analysis["red_flags"].append(f"Claimed close range but wound shows distant ({wound.contact_type.value})")
                    analysis["scenario_match"] = False
        
        # Entrance wound should have abrasion ring
        if wound.wound_type == WoundType.ENTRANCE and not wound.abrasion_ring_present:
            analysis["forensic_notes"].append("WARNING: Entrance wound without abrasion ring (unusual)")
        
        # Exit wound should NOT have abrasion ring
        if wound.wound_type == WoundType.EXIT and wound.abrasion_ring_present:
            analysis["red_flags"].append("CRITICAL: Exit wound with abrasion ring (impossible - may be entrance mislabeled)")
            analysis["scenario_match"] = False
        
        return analysis
    
    def assess_gsr_pattern(self, gsr: GunshotResidueProfile, scenario: ShootingScenario) -> Dict:
        """
        Analyze GSR distribution for consistency with scenario
        
        Forensic principle: Suicide = high GSR on firing hand
        Homicide staged as suicide = often no GSR or wrong distribution
        """
        assessment = {
            "gsr_present": gsr.gsr_on_firing_hand or gsr.gsr_on_non_firing_hand,
            "pattern_consistent": True,
            "issues": []
        }
        
        if scenario.scenario_type == "suicide":
            suicide_check = gsr.assess_suicide_consistency("right")  # Assume right-handed default
            assessment["pattern_consistent"] = suicide_check["consistent_with_suicide"]
            assessment["issues"].extend(suicide_check["issues"])
            
            # Additional checks
            if not gsr.gsr_on_firing_hand:
                assessment["issues"].append("CRITICAL: No GSR on firing hand in claimed suicide (major red flag)")
            
            if gsr.gsr_density < 0.5 and scenario.claimed_range == "contact":
                assessment["issues"].append("Low GSR density for contact suicide (suspicious)")
        
        elif scenario.scenario_type == "homicide":
            # Victim shouldn't have significant GSR (unless they also fired)
            if gsr.gsr_on_firing_hand and gsr.gsr_density > 0.6:
                assessment["issues"].append("High GSR on victim's hand (may have fired weapon)")
        
        return assessment
    
    def reconstruct_trajectory(self, wounds: List[WoundProfile], scene: str) -> Dict:
        """
        Reconstruct bullet trajectory and assess physical possibility
        
        Forensic principle: Bullet path must be physically consistent with claimed shooter position
        """
        reconstruction = {
            "trajectories": [],
            "physically_possible": True,
            "inconsistencies": []
        }
        
        for wound in wounds:
            trajectory = {
                "wound_location": wound.location,
                "bullet_path": wound.bullet_path_description,
                "entrance_type": wound.wound_type.value
            }
            
            # Check for impossible trajectories
            if wound.wound_type == WoundType.ENTRANCE:
                # Upward trajectory to head from suicide should be under chin or mouth
                if "upward" in wound.bullet_path_description.lower():
                    if wound.location.lower() not in ["under chin", "submental", "mouth", "oral"]:
                        reconstruction["inconsistencies"].append(
                            f"Upward trajectory to {wound.location} inconsistent with suicide (should be under chin/mouth)"
                        )
                        reconstruction["physically_possible"] = False
                
                # Downward trajectory to head in suicide very rare
                if "downward" in wound.bullet_path_description.lower() and "head" in wound.location.lower():
                    reconstruction["inconsistencies"].append(
                        "Downward trajectory to head suggests shooter above victim (not suicide)"
                    )
                    reconstruction["physically_possible"] = False
            
            reconstruction["trajectories"].append(trajectory)
        
        return reconstruction
    
    def detect_staging_indicators(self, 
                                  scenario: ShootingScenario,
                                  evidence: BallisticEvidence,
                                  scene_notes: str) -> List[StagingIndicator]:
        """
        Identify evidence of deliberate scene manipulation
        
        Common staging patterns:
        - Weapon wiped clean (prints removed)
        - Body repositioned (blood pooling wrong)
        - GSR planted on wrong hand
        - Evidence missing/removed
        """
        indicators = []
        scene_lower = scene_notes.lower()
        
        # Weapon handling
        if "no fingerprints" in scene_lower or "wiped" in scene_lower:
            indicators.append(StagingIndicator.WEAPON_WIPED_CLEAN)
        
        # Body position
        if "repositioned" in scene_lower or "moved" in scene_lower:
            indicators.append(StagingIndicator.BODY_REPOSITIONED)
        
        # Bullet/casing count mismatch
        if evidence.cartridge_cases_found != scenario.claimed_shot_count:
            if evidence.cartridge_cases_found < scenario.claimed_shot_count:
                indicators.append(StagingIndicator.EVIDENCE_MISSING)
        
        # Cleanup attempts
        if "cleaned" in scene_lower or "washed" in scene_lower:
            indicators.append(StagingIndicator.CLEANUP_ATTEMPTED)
        
        # Witness coordination (too similar stories)
        if len(scenario.witness_accounts) > 1:
            # Check if all witness accounts are suspiciously identical
            if len(set(scenario.witness_accounts)) == 1 and len(scenario.witness_accounts) > 2:
                indicators.append(StagingIndicator.WITNESS_NARRATIVES_COORDINATED)
        
        return indicators
    
    def calculate_suicide_probability(self,
                                     wounds: List[WoundProfile],
                                     gsr: Optional[GunshotResidueProfile],
                                     scenario: ShootingScenario,
                                     scene_notes: str = "") -> float:
        """
        Calculate probability that death was genuine suicide (vs. staged homicide)
        
        Scoring factors:
        - Contact wound to typical location: +0.30
        - GSR on firing hand: +0.25
        - Single wound: +0.15
        - Weapon in/near hand: +0.15
        - No defensive wounds: +0.10
        - Suicide note: +0.05
        """
        probability = 0.0
        
        # Check wound characteristics
        for wound in wounds:
            # Typical suicide location with contact wound
            typical_locs = ["temple", "mouth", "under chin", "chest center"]
            if any(loc in wound.location.lower() for loc in typical_locs):
                if wound.contact_type in [ContactType.HARD_CONTACT, ContactType.LOOSE_CONTACT]:
                    probability += 0.30
                    break  # Only count once
        
        # GSR on firing hand
        if gsr and gsr.gsr_on_firing_hand:
            probability += 0.25
            if gsr.gsr_density > 0.6:
                probability += 0.05  # Bonus for high density
        
        # Single wound (multiple head wounds rare in suicide)
        if len(wounds) == 1:
            probability += 0.15
        elif len(wounds) > 1:
            # Multiple wounds to non-head locations possible (practice shots, hesitation)
            if not any("head" in w.location.lower() for w in wounds):
                probability += 0.05
        
        # Check for suicide indicators in scene notes
        scene_lower = scene_notes.lower()
        if "weapon near hand" in scene_lower or "weapon in hand" in scene_lower:
            probability += 0.15
        
        if "no defensive wounds" in scene_lower:
            probability += 0.10
        
        if "suicide note" in scene_lower:
            probability += 0.05
        
        # Penalties for homicide indicators
        for wound in wounds:
            if "back" in wound.location.lower() and "head" in wound.location.lower():
                probability -= 0.40  # Major penalty for back of head
            
            if wound.contact_type == ContactType.DISTANT:
                probability -= 0.20  # Distant wound in "suicide" suspicious
        
        if gsr and not gsr.gsr_on_firing_hand:
            probability -= 0.30  # No GSR major red flag
        
        return max(0.0, min(1.0, probability))
    
    def calculate_staging_probability(self,
                                     staging_indicators: List[StagingIndicator],
                                     inconsistencies: List[EvidenceInconsistency]) -> float:
        """
        Calculate probability that scene was deliberately staged/manipulated
        
        High staging probability = false flag likely
        """
        probability = 0.0
        
        # Each staging indicator adds weight
        staging_weights = {
            StagingIndicator.WEAPON_WIPED_CLEAN: 0.15,
            StagingIndicator.BODY_REPOSITIONED: 0.20,
            StagingIndicator.GSR_PLANTED: 0.25,
            StagingIndicator.CLEANUP_ATTEMPTED: 0.15,
            StagingIndicator.EVIDENCE_MISSING: 0.20,
            StagingIndicator.WITNESS_NARRATIVES_COORDINATED: 0.10,
            StagingIndicator.TIMELINE_MANIPULATED: 0.15
        }
        
        for indicator in staging_indicators:
            probability += staging_weights.get(indicator, 0.10)
        
        # Each evidence inconsistency adds weight
        inconsistency_weights = {
            EvidenceInconsistency.TRAJECTORY_IMPOSSIBLE: 0.30,
            EvidenceInconsistency.RANGE_NARRATIVE_MISMATCH: 0.20,
            EvidenceInconsistency.GSR_DISTRIBUTION_WRONG: 0.25,
            EvidenceInconsistency.CONTACT_TYPE_CONTRADICTS: 0.20,
            EvidenceInconsistency.ENTRANCE_EXIT_REVERSAL: 0.25
        }
        
        for inconsistency in inconsistencies:
            probability += inconsistency_weights.get(inconsistency, 0.10)
        
        return min(1.0, probability)
    
    def investigate_shooting(self,
                            scenario: ShootingScenario,
                            evidence: BallisticEvidence,
                            scene_notes: str = "") -> FalseFlagAssessment:
        """
        Comprehensive false flag investigation of shooting incident
        
        Returns full assessment with probabilities and contradictions
        """
        # Analyze each wound
        wound_analyses = [self.analyze_wound_pattern(w, scenario) for w in evidence.wounds]
        
        # Check GSR consistency
        gsr_assessment = None
        if evidence.gsr_profile:
            gsr_assessment = self.assess_gsr_pattern(evidence.gsr_profile, scenario)
        
        # Reconstruct trajectories
        trajectory_reconstruction = self.reconstruct_trajectory(evidence.wounds, scene_notes)
        
        # Detect staging
        staging_indicators = self.detect_staging_indicators(scenario, evidence, scene_notes)
        
        # Collect inconsistencies
        inconsistencies = []
        critical_contradictions = []
        supporting_evidence = []
        
        # Wound pattern inconsistencies
        for wound_analysis in wound_analyses:
            if not wound_analysis["scenario_match"]:
                for flag in wound_analysis["red_flags"]:
                    if "CRITICAL" in flag:
                        critical_contradictions.append(flag)
                        inconsistencies.append(EvidenceInconsistency.TRAJECTORY_IMPOSSIBLE)
                    elif "contact" in flag.lower() and "inconsistent" in flag.lower():
                        inconsistencies.append(EvidenceInconsistency.CONTACT_TYPE_CONTRADICTS)
                    elif "range" in flag.lower():
                        inconsistencies.append(EvidenceInconsistency.RANGE_NARRATIVE_MISMATCH)
        
        # GSR inconsistencies
        if gsr_assessment and not gsr_assessment["pattern_consistent"]:
            inconsistencies.append(EvidenceInconsistency.GSR_DISTRIBUTION_WRONG)
            for issue in gsr_assessment["issues"]:
                if "CRITICAL" in issue:
                    critical_contradictions.append(issue)
        
        # Trajectory inconsistencies
        if not trajectory_reconstruction["physically_possible"]:
            inconsistencies.append(EvidenceInconsistency.TRAJECTORY_IMPOSSIBLE)
            critical_contradictions.extend(trajectory_reconstruction["inconsistencies"])
        
        # Weapon/caliber check
        if evidence.weapon_type_actual != scenario.claimed_weapon:
            inconsistencies.append(EvidenceInconsistency.WEAPON_CALIBER_MISMATCH)
            critical_contradictions.append(
                f"Weapon mismatch: claimed {scenario.claimed_weapon.value}, actual {evidence.weapon_type_actual.value}"
            )
        
        # Calculate probabilities
        suicide_prob = self.calculate_suicide_probability(evidence.wounds, evidence.gsr_profile, scenario, scene_notes)
        staging_prob = self.calculate_staging_probability(staging_indicators, inconsistencies)
        homicide_prob = 1.0 - suicide_prob if scenario.scenario_type == "suicide" else 0.5
        
        # Generate alternative scenario if high staging probability
        alternative = ""
        if staging_prob > 0.6:
            if scenario.scenario_type == "suicide":
                alternative = f"HOMICIDE staged as suicide. Evidence suggests execution-style killing masked as self-inflicted wound. Staging probability: {staging_prob:.0%}"
            elif scenario.scenario_type == "self_defense":
                alternative = f"UNJUSTIFIED HOMICIDE staged as self-defense. Evidence contradicts claimed defensive scenario. Staging probability: {staging_prob:.0%}"
        
        # Confidence level
        if len(critical_contradictions) >= 3:
            confidence = "VERY HIGH"
        elif len(critical_contradictions) >= 2:
            confidence = "HIGH"
        elif len(critical_contradictions) >= 1 or staging_prob > 0.5:
            confidence = "MODERATE"
        else:
            confidence = "LOW"
        
        # Supporting evidence for official narrative
        if suicide_prob > 0.7 and staging_prob < 0.3:
            supporting_evidence.append("Wound pattern consistent with suicide")
        if gsr_assessment and gsr_assessment["pattern_consistent"]:
            supporting_evidence.append("GSR pattern supports claimed scenario")
        if trajectory_reconstruction["physically_possible"]:
            supporting_evidence.append("Bullet trajectories physically plausible")
        
        assessment = FalseFlagAssessment(
            scenario_claimed=scenario,
            evidence_actual=evidence,
            inconsistencies_detected=list(set(inconsistencies)),
            staging_indicators=staging_indicators,
            suicide_probability=suicide_prob,
            homicide_probability=homicide_prob,
            staging_probability=staging_prob,
            critical_contradictions=critical_contradictions,
            supporting_evidence=supporting_evidence,
            alternative_scenario=alternative,
            confidence_level=confidence
        )
        
        self.case_database.append(assessment)
        return assessment
    
    def quick_assessment(self, case_description: str) -> Dict:
        """Quick red flag detection for field investigators"""
        desc_lower = case_description.lower()
        
        red_flags = []
        green_flags = []
        
        # Suicide red flags
        if "suicide" in desc_lower:
            if "back of head" in desc_lower:
                red_flags.append("CRITICAL: Back of head wound in suicide (extremely rare)")
            if "no gsr" in desc_lower or "no gunshot residue" in desc_lower:
                red_flags.append("CRITICAL: No GSR on hands in suicide (major staging indicator)")
            if "distant" in desc_lower or "several feet" in desc_lower:
                red_flags.append("WARNING: Distant wound in suicide (should be contact)")
            if "multiple head" in desc_lower or "two shots to head" in desc_lower:
                red_flags.append("WARNING: Multiple head wounds rare in suicide")
            
            # Suicide supporting evidence
            if "contact wound" in desc_lower:
                green_flags.append("Contact wound supports suicide")
            if "temple" in desc_lower or "mouth" in desc_lower:
                green_flags.append("Typical suicide location")
            if "gsr on hand" in desc_lower:
                green_flags.append("GSR on hand supports suicide")
        
        # Self-defense red flags
        if "self defense" in desc_lower or "self-defense" in desc_lower:
            if "contact" in desc_lower and "wound" in desc_lower:
                red_flags.append("WARNING: Contact wound contradicts self-defense claim")
            if "back" in desc_lower and ("wound" in desc_lower or "shot" in desc_lower):
                red_flags.append("CRITICAL: Wound to back contradicts self-defense")
            if "multiple shots" in desc_lower:
                red_flags.append("WARNING: Excessive shots may contradict defensive force")
        
        # Staging indicators
        if "wiped" in desc_lower or "cleaned" in desc_lower:
            red_flags.append("STAGING: Evidence of cleanup/wiping")
        if "repositioned" in desc_lower or "moved body" in desc_lower:
            red_flags.append("STAGING: Body repositioned")
        
        staging_risk = "HIGH" if len(red_flags) >= 3 else "MODERATE" if len(red_flags) >= 1 else "LOW"
        
        return {
            "case_description": case_description[:200],
            "red_flags_detected": red_flags,
            "supporting_evidence": green_flags,
            "red_flag_count": len(red_flags),
            "staging_risk": staging_risk,
            "recommendation": "FULL FORENSIC INVESTIGATION REQUIRED" if staging_risk == "HIGH" 
                            else "Additional scrutiny warranted" if staging_risk == "MODERATE"
                            else "Preliminary findings consistent with narrative"
        }


# Example usage for false flag investigations
if __name__ == "__main__":
    system = ShootingInvestigationSystem()
    
    print("=" * 80)
    print("FALSE FLAG SHOOTING INVESTIGATION SYSTEM")
    print("Forensic Ballistics Analysis for Detecting Staged Scenarios")
    print("=" * 80)
    
    # Test case 1: Suspected staged suicide (execution masked as self-inflicted)
    print("\n" + "=" * 80)
    print("TEST CASE 1: Suspected Staged Suicide")
    print("Scenario: Whistleblower found dead, ruled suicide")
    print("=" * 80)
    
    # Create scenario
    scenario1 = ShootingScenario(
        scenario_type="suicide",
        claimed_shooter="victim (self-inflicted)",
        claimed_victim="John Doe (whistleblower)",
        claimed_weapon=WeaponType.HANDGUN_MEDIUM_CALIBER,
        claimed_range="contact",
        claimed_shot_count=1,
        claimed_sequence="Victim shot himself in head with own handgun",
        official_narrative="Ruled suicide by medical examiner"
    )
    
    # Create suspicious evidence
    wound1 = WoundProfile(
        wound_type=WoundType.ENTRANCE,
        location="back of head (occipital region)",  # RED FLAG: Impossible for suicide
        contact_type=ContactType.NEAR_CONTACT,  # Not hard contact claimed
        abrasion_ring_present=True,
        soot_deposition=True,
        powder_tattooing=False,
        stellate_laceration=False,
        muzzle_imprint=False,
        bullet_path_description="Forward and slightly downward trajectory"
    )
    
    gsr1 = GunshotResidueProfile(
        gsr_on_firing_hand=False,  # RED FLAG: No GSR on hands
        gsr_on_non_firing_hand=False,
        gsr_distribution="none detected",
        gsr_density=0.0,  # RED FLAG: No GSR
        gsr_pattern_description="No residue found on either hand"
    )
    
    evidence1 = BallisticEvidence(
        wounds=[wound1],
        gsr_profile=gsr1,
        weapon_recovered=True,
        weapon_type_actual=WeaponType.HANDGUN_MEDIUM_CALIBER,
        bullet_caliber=".38 Special",
        cartridge_cases_found=1,
        bullets_recovered=1,
        bullet_trajectories=["Forward trajectory from back of head"],
        scene_description="Weapon found 2 feet from body, no fingerprints on weapon (wiped clean)"
    )
    
    assessment1 = system.investigate_shooting(scenario1, evidence1, evidence1.scene_description)
    
    print(f"\nOFFICIAL NARRATIVE: {scenario1.official_narrative}")
    print(f"\nFORENSIC ANALYSIS:")
    print(f"  Suicide Probability: {assessment1.suicide_probability:.0%}")
    print(f"  Homicide Probability: {assessment1.homicide_probability:.0%}")
    print(f"  Staging Probability: {assessment1.staging_probability:.0%}")
    print(f"  Confidence Level: {assessment1.confidence_level}")
    print(f"\nCRITICAL CONTRADICTIONS ({len(assessment1.critical_contradictions)}):")
    for contradiction in assessment1.critical_contradictions:
        print(f"  - {contradiction}")
    print(f"\nINCONSISTENCIES DETECTED ({len(assessment1.inconsistencies_detected)}):")
    for inconsistency in assessment1.inconsistencies_detected:
        print(f"  - {inconsistency.value}")
    print(f"\nSTAGING INDICATORS ({len(assessment1.staging_indicators)}):")
    for indicator in assessment1.staging_indicators:
        print(f"  - {indicator.value}")
    print(f"\nALTERNATIVE SCENARIO:")
    print(f"  {assessment1.alternative_scenario}")
    
    # Test case 2: Legitimate suicide (for comparison)
    print("\n" + "=" * 80)
    print("TEST CASE 2: Legitimate Suicide (Baseline Comparison)")
    print("Scenario: Depressed individual, suicide note found")
    print("=" * 80)
    
    scenario2 = ShootingScenario(
        scenario_type="suicide",
        claimed_shooter="victim (self-inflicted)",
        claimed_victim="Jane Smith",
        claimed_weapon=WeaponType.HANDGUN_MEDIUM_CALIBER,
        claimed_range="contact",
        claimed_shot_count=1,
        claimed_sequence="Victim shot herself in right temple",
        official_narrative="Suicide, depression documented"
    )
    
    wound2 = WoundProfile(
        wound_type=WoundType.ENTRANCE,
        location="right temple",  # Typical suicide location
        contact_type=ContactType.HARD_CONTACT,
        abrasion_ring_present=True,
        soot_deposition=True,
        powder_tattooing=False,
        stellate_laceration=True,  # Contact to bone
        muzzle_imprint=True,
        bullet_path_description="Left to right trajectory through brain"
    )
    
    gsr2 = GunshotResidueProfile(
        gsr_on_firing_hand=True,  # Consistent with suicide
        gsr_on_non_firing_hand=False,
        gsr_distribution="dorsal surface right hand, high concentration",
        gsr_density=0.85,
        iron_staining_present=True,
        gsr_pattern_description="Heavy residue on firing hand, iron staining present"
    )
    
    evidence2 = BallisticEvidence(
        wounds=[wound2],
        gsr_profile=gsr2,
        weapon_recovered=True,
        weapon_type_actual=WeaponType.HANDGUN_MEDIUM_CALIBER,
        bullet_caliber="9mm",
        cartridge_cases_found=1,
        bullets_recovered=1,
        bullet_trajectories=["Left to right through brain"],
        scene_description="Weapon in right hand, suicide note on table, no defensive wounds"
    )
    
    assessment2 = system.investigate_shooting(scenario2, evidence2, evidence2.scene_description)
    
    print(f"\nOFFICIAL NARRATIVE: {scenario2.official_narrative}")
    print(f"\nFORENSIC ANALYSIS:")
    print(f"  Suicide Probability: {assessment2.suicide_probability:.0%}")
    print(f"  Homicide Probability: {assessment2.homicide_probability:.0%}")
    print(f"  Staging Probability: {assessment2.staging_probability:.0%}")
    print(f"  Confidence Level: {assessment2.confidence_level}")
    print(f"\nCRITICAL CONTRADICTIONS: {len(assessment2.critical_contradictions)}")
    for contradiction in assessment2.critical_contradictions:
        print(f"  - {contradiction}")
    print(f"\nSUPPORTING EVIDENCE ({len(assessment2.supporting_evidence)}):")
    for evidence in assessment2.supporting_evidence:
        print(f"  - {evidence}")
    if assessment2.alternative_scenario:
        print(f"\nALTERNATIVE SCENARIO:")
        print(f"  {assessment2.alternative_scenario}")
    else:
        print(f"\nALTERNATIVE SCENARIO: None - evidence consistent with suicide")
    
    # Test case 3: Quick assessment
    print("\n" + "=" * 80)
    print("TEST CASE 3: Quick Field Assessment")
    print("=" * 80)
    
    case_desc = """
    Police officer involved shooting ruled self-defense. Officer claims suspect 
    charged at him with knife from 10 feet away. Single gunshot wound to suspect's back,
    contact wound with muzzle imprint. No knife found at scene initially, later 
    discovered 15 feet from body. Officer's statement identical to partner's statement
    word-for-word.
    """
    
    quick = system.quick_assessment(case_desc)
    
    print(f"\nCASE: {quick['case_description']}...")
    print(f"\nRED FLAGS DETECTED ({quick['red_flag_count']}):")
    for flag in quick['red_flags_detected']:
        print(f"  - {flag}")
    print(f"\nSTAGING RISK: {quick['staging_risk']}")
    print(f"RECOMMENDATION: {quick['recommendation']}")
    
    print("\n" + "=" * 80)
    print("All tests completed - System operational for false flag detection")
    print("=" * 80)
