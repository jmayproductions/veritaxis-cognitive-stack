"""CIBFS data loader — 7 cognitive subjects, 6 algorithm scores each.

Pre-computed scores (components averaged, rounded to 2dp):
  tribal_identity   CPS=82.5  DEEP    IAS=88.75 TOTAL  EAI=79.2  HIGH    BRLS=85.0  CLOSED  CDR=92.33 TOTAL BIS=78.75 STRONG
  fear_based_voter  CPS=75.0  STRONG  IAS=65.0  HIGH   EAI=87.8  EXTREME BRLS=72.5  STRONG  CDR=75.0  HIGH  BIS=68.75 MODERATE  
  authority_trust   CPS=68.75 MODERATE IAS=58.75 MODERATE EAI=45.6 MODERATE BRLS=67.5 MODERATE CDR=85.0 TOTAL BIS=72.5  MODERATE
  rebellion_youth   CPS=72.5  MODERATE IAS=35.0  MODERATE EAI=82.4 EXTREME BRLS=55.0 MODERATE CDR=42.33 MODERATE BIS=65.0 MODERATE
  narrative_immersion CPS=90.0 DEEP   IAS=78.75 STRONG  EAI=72.8  MODERATE BRLS=88.75 CLOSED CDR=87.67 TOTAL BIS=85.0  BEHAVIORAL
  hope_mobilization CPS=58.75 MODERATE IAS=72.5  MODERATE EAI=68.4 MODERATE BRLS=62.5 MODERATE CDR=55.0 MODERATE BIS=75.0 MODERATE
  outrage_cycle     CPS=77.5  STRONG  IAS=45.0  MODERATE EAI=91.6 EXTREME  BRLS=75.0 STRONG   CDR=68.33 MODERATE BIS=82.5 STRONG
"""
from .models import (
    CIBFSRegistry, SubjectRecord, CPSRecord, IASRecord, EAIRecord,
    BRLSRecord, CDRRecord, BISRecord, CognitionType,
)


def _seed_tribal_identity(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="tribal_identity",
        name="Tribal Identity Lock",
        cognition_type=CognitionType.TRIBAL,
        archetype="tribal_lock",
        description="Strong in-group loyalty with complete identity alignment and closed-loop reinforcement",
    )
    cps  = CPSRecord(exposure_frequency=85.0, emotional_intensity=82.0, identity_alignment=88.0, repetition=75.0)
    ias  = IASRecord(political_identity=92.0, cultural_identity=88.0, economic_identity=85.0, moral_identity=90.0)
    eai  = EAIRecord(fear=65.0, anger=72.0, hope=85.0, outrage=68.0, tribal_belonging=106.0)  # 79.2
    brls = BRLSRecord(algorithmic_exposure=88.0, social_validation=85.0, echo_chamber_density=82.0, repetition=85.0)
    cdr  = CDRRecord(identity_strength=95.0, emotional_commitment=92.0, community_reinforcement=90.0)
    bis  = BISRecord(belief_strength=82.0, social_reinforcement=78.0, call_to_action=75.0, real_world_impact=80.0)
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def _seed_fear_based_voter(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="fear_based_voter",
        name="Fear-Based Voter",
        cognition_type=CognitionType.FEAR_BASED,
        archetype="fear_activation",
        description="High emotional activation through fear and threat perception with strong reinforcement loops",
    )
    cps  = CPSRecord(exposure_frequency=78.0, emotional_intensity=85.0, identity_alignment=68.0, repetition=69.0)  # 75.0
    ias  = IASRecord(political_identity=72.0, cultural_identity=65.0, economic_identity=58.0, moral_identity=65.0)
    eai  = EAIRecord(fear=95.0, anger=88.0, hope=42.0, outrage=92.0, tribal_belonging=122.0)  # 87.8
    brls = BRLSRecord(algorithmic_exposure=75.0, social_validation=72.0, echo_chamber_density=68.0, repetition=75.0)
    cdr  = CDRRecord(identity_strength=78.0, emotional_commitment=75.0, community_reinforcement=72.0)  # 75.0
    bis  = BISRecord(belief_strength=72.0, social_reinforcement=68.0, call_to_action=65.0, real_world_impact=70.0)
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def _seed_authority_trust(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="authority_trust",
        name="Authority Trust Model",
        cognition_type=CognitionType.AUTHORITY,
        archetype="authority_deference",
        description="Strong deference to perceived authority with moderate emotional activation",
    )
    cps  = CPSRecord(exposure_frequency=65.0, emotional_intensity=58.0, identity_alignment=75.0, repetition=77.0)
    ias  = IASRecord(political_identity=62.0, cultural_identity=58.0, economic_identity=55.0, moral_identity=60.0)
    eai  = EAIRecord(fear=52.0, anger=38.0, hope=55.0, outrage=35.0, tribal_belonging=48.0)  # 45.6
    brls = BRLSRecord(algorithmic_exposure=68.0, social_validation=65.0, echo_chamber_density=62.0, repetition=75.0)
    cdr  = CDRRecord(identity_strength=88.0, emotional_commitment=85.0, community_reinforcement=82.0)  # 85.0
    bis  = BISRecord(belief_strength=75.0, social_reinforcement=72.0, call_to_action=68.0, real_world_impact=75.0)
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def _seed_rebellion_youth(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="rebellion_youth",
        name="Rebellion Youth",
        cognition_type=CognitionType.REBELLION,
        archetype="anti_authority",
        description="Anti-establishment mindset with high emotional activation but moderate identity formation",
    )
    cps  = CPSRecord(exposure_frequency=72.0, emotional_intensity=78.0, identity_alignment=65.0, repetition=75.0)
    ias  = IASRecord(political_identity=42.0, cultural_identity=35.0, economic_identity=28.0, moral_identity=35.0)  # 35.0
    eai  = EAIRecord(fear=68.0, anger=98.0, hope=85.0, outrage=105.0, tribal_belonging=56.0)  # 82.4
    brls = BRLSRecord(algorithmic_exposure=58.0, social_validation=52.0, echo_chamber_density=48.0, repetition=62.0)
    cdr  = CDRRecord(identity_strength=45.0, emotional_commitment=42.0, community_reinforcement=40.0)  # 42.33
    bis  = BISRecord(belief_strength=68.0, social_reinforcement=62.0, call_to_action=75.0, real_world_impact=55.0)
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def _seed_narrative_immersion(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="narrative_immersion",
        name="Narrative Immersion Loop",
        cognition_type=CognitionType.IMMERSION,
        archetype="story_absorption",
        description="Deep absorption in narrative frameworks with total cognitive penetration",
    )
    cps  = CPSRecord(exposure_frequency=95.0, emotional_intensity=88.0, identity_alignment=92.0, repetition=85.0)  # 90.0
    ias  = IASRecord(political_identity=82.0, cultural_identity=78.0, economic_identity=75.0, moral_identity=80.0)
    eai  = EAIRecord(fear=58.0, anger=65.0, hope=88.0, outrage=72.0, tribal_belonging=81.0)  # 72.8
    brls = BRLSRecord(algorithmic_exposure=92.0, social_validation=88.0, echo_chamber_density=85.0, repetition=90.0)
    cdr  = CDRRecord(identity_strength=90.0, emotional_commitment=88.0, community_reinforcement=85.0)  # 87.67
    bis  = BISRecord(belief_strength=88.0, social_reinforcement=85.0, call_to_action=82.0, real_world_impact=85.0)
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def _seed_hope_mobilization(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="hope_mobilization",
        name="Hope Mobilization",
        cognition_type=CognitionType.MOBILIZATION,
        archetype="positive_activation",
        description="Moderate penetration through hope and positive mobilization rather than fear",
    )
    cps  = CPSRecord(exposure_frequency=55.0, emotional_intensity=68.0, identity_alignment=52.0, repetition=60.0)
    ias  = IASRecord(political_identity=75.0, cultural_identity=72.0, economic_identity=68.0, moral_identity=75.0)
    eai  = EAIRecord(fear=28.0, anger=35.0, hope=95.0, outrage=42.0, tribal_belonging=142.0)  # 68.4
    brls = BRLSRecord(algorithmic_exposure=65.0, social_validation=62.0, echo_chamber_density=58.0, repetition=65.0)
    cdr  = CDRRecord(identity_strength=58.0, emotional_commitment=55.0, community_reinforcement=52.0)  # 55.0
    bis  = BISRecord(belief_strength=78.0, social_reinforcement=72.0, call_to_action=82.0, real_world_impact=68.0)  # 75.0
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def _seed_outrage_cycle(r: CIBFSRegistry):
    subj = SubjectRecord(
        subject_id="outrage_cycle",
        name="Outrage Cycle",
        cognition_type=CognitionType.OUTRAGE,
        archetype="anger_algorithm",
        description="Caught in perpetual outrage cycle with extreme emotional activation",
    )
    cps  = CPSRecord(exposure_frequency=82.0, emotional_intensity=75.0, identity_alignment=72.0, repetition=81.0)
    ias  = IASRecord(political_identity=48.0, cultural_identity=45.0, economic_identity=42.0, moral_identity=45.0)  # 45.0
    eai  = EAIRecord(fear=78.0, anger=112.0, hope=65.0, outrage=138.0, tribal_belonging=65.0)  # 91.6
    brls = BRLSRecord(algorithmic_exposure=78.0, social_validation=75.0, echo_chamber_density=72.0, repetition=75.0)  # 75.0
    cdr  = CDRRecord(identity_strength=72.0, emotional_commitment=68.0, community_reinforcement=65.0)  # 68.33
    bis  = BISRecord(belief_strength=85.0, social_reinforcement=82.0, call_to_action=88.0, real_world_impact=75.0)
    r.add(subj, cps, ias, eai, brls, cdr, bis)


def populate_cibfs_registry(r: CIBFSRegistry) -> CIBFSRegistry:
    _seed_tribal_identity(r)
    _seed_fear_based_voter(r)
    _seed_authority_trust(r)
    _seed_rebellion_youth(r)
    _seed_narrative_immersion(r)
    _seed_hope_mobilization(r)
    _seed_outrage_cycle(r)
    return r