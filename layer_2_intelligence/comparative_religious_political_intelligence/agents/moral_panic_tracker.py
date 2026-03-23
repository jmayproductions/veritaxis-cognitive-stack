"""
Moral Panic Tracker

Maps moral panics, folk devil construction, and narrative escalation.
Based on analysis of Satanic Panic, Islamophobia, anti-polygamy persecution.
"""

from typing import List, Dict
from ..schemas import (
    MoralPanicCascade, MoralPanicTrigger, FolkDevilConstruction, NarrativeFrame
)


class MoralPanicTracker:
    """
    Tracks and analyzes moral panic phenomena and religious persecution narratives.
    
    Key functions:
    - Map panic escalation patterns
    - Identify folk devil construction
    - Trace media-policy feedback loops
    - Analyze narrative frames
    """
    
    def __init__(self):
        self.name = "MoralPanicTracker"
        
    def model_satanic_panic(self) -> MoralPanicCascade:
        """
        Model the Satanic Panic of 1980s-1990s.
        
        Returns:
            Complete moral panic cascade
        """
        trigger = MoralPanicTrigger(
            event_type="abuse_allegation",
            initial_claim="Child sexual abuse with supernatural/ritualistic elements",
            validation_actors=[
                "Therapists using recovered memory techniques",
                "Law enforcement (DA offices)",
                "Christian media",
                "Social workers"
            ],
            media_format=[
                "Daytime TV (Oprah, Geraldo)",
                "Pulp nonfiction (Michelle Remembers)",
                "News exposés",
                "Made-for-TV movies"
            ]
        )
        
        folk_devil = FolkDevilConstruction(
            target_group="Alleged Satanic cult members",
            racialization=False,
            sexual_suspicion=True,
            cultural_backwardness=False,
            rescue_narrative=True,
            policy_effects=[
                "Preschool licensing changes",
                "Mandatory reporting expansions",
                "SRA (Satanic Ritual Abuse) training for professionals",
                "Daycare regulation overhauls"
            ]
        )
        
        return MoralPanicCascade(
            panic_name="Satanic Panic",
            trigger=trigger,
            folk_devil=folk_devil,
            institutional_amplification=[
                "Court prosecutions (McMartin, Fells Acres)",
                "Law enforcement task forces",
                "Media saturation",
                "Expert testimony industry"
            ],
            social_spread=85.0,  # Widespread nationwide
            policy_shockwave=[
                "Preschool regulations",
                "Recovered memory techniques legitimized",
                "Ritual abuse protocols",
                "School safety reforms"
            ],
            collapse_timeline="1990s-2000s as cases overturned",
            structural_damage=[
                "Wrongful convictions (decades in prison)",
                "Destroyed families",
                "Daycare industry disruption",
                "Therapeutic malpractice precedents"
            ]
        )
    
    def model_islamophobia_narrative(self) -> NarrativeFrame:
        """
        Model Islamophobic captivity narrative pattern.
        
        Returns:
            Narrative frame analysis
        """
        return NarrativeFrame(
            frame_name="Islamophobic Captivity Narrative",
            pattern_steps=[
                "1. Entrapment: White woman enters relationship with Muslim man",
                "2. Captivity: Taken to Muslim-majority country, loses autonomy",
                "3. Sexual Threat: Coercion or abuse implied/shown",
                "4. Cultural Backwardness: Islamic society portrayed as cruel, primitive, anti-woman",
                "5. Rescue: Woman escapes with American/Christian allies",
                "6. Moral Moralization: Western values upheld as savior logic"
            ],
            canonical_text="Not Without My Daughter (Betty Mahmoody)",
            repetition_venues=[
                "Films",
                "Pulp memoirs",
                "Evangelical media",
                "TV movies"
            ],
            geopolitical_justification=True,
            gendered_racism=True
        )
    
    def model_anti_polygamy_enforcement(self) -> MoralPanicCascade:
        """
        Model anti-polygamy moral panic (FLDS focus).
        
        Returns:
            Moral panic cascade
        """
        trigger = MoralPanicTrigger(
            event_type="media_exposure",
            initial_claim="Polygamous communities abuse women and children",
            validation_actors=[
                "Law enforcement",
                "Anti-FLDS activists",
                "Mainstream media",
                "State child protective services"
            ],
            media_format=[
                "Documentary exposes",
                "News coverage of raids",
                "Escape memoirs",
                "Reality TV"
            ]
        )
        
        folk_devil = FolkDevilConstruction(
            target_group="FLDS and polygamist communities",
            racialization=True,  # Constructed as "other" to mainstream Mormon
            sexual_suspicion=True,  # Child brides, patriarchal control
            cultural_backwardness=True,  # Prairie dress, isolation
            rescue_narrative=True,  # "Save the women"
            policy_effects=[
                "YFZ Ranch raid (2008) - 400+ children removed",
                "Short Creek raids",
                "Housing discrimination",
                "Religious reclassification"
            ]
        )
        
        return MoralPanicCascade(
            panic_name="Anti-Polygamy Moral Panic",
            trigger=trigger,
            folk_devil=folk_devil,
            institutional_amplification=[
                "State raids on compounds",
                "Child custody removals",
                "Criminal prosecutions",
                "Media demonization"
            ],
            social_spread=70.0,
            policy_shockwave=[
                "Polygamy enforcement intensified",
                "Child removal policies",
                "FLDS asset seizures",
                "Religious freedom erosion"
            ],
            collapse_timeline="Ongoing - some moderation post-2008",
            structural_damage=[
                "Families separated",
                "Religious communities dispersed",
                "Loss of custody for hundreds",
                "Stigmatization and surveillance"
            ]
        )
    
    def analyze_folk_devil_racialization(self, target_group: str) -> Dict[str, any]:
        """
        Analyze how race intersects with religious scapegoating.
        
        Args:
            target_group: Targeted religious community
            
        Returns:
            Racialization analysis
        """
        patterns = {
            'default_innocence': 'White Christians assumed morally normative',
            'amplified_othering': f'{target_group} cast as exotic, dangerous',
            'sexual_suspicion': 'Racialized men framed as hypersexual or violent',
            'female_proxies': 'White women used as stakes or symbolic terrain',
            'systemic_output': 'Greater surveillance, harsher policing, dehumanization'
        }
        
        # Specific racialization patterns
        if "Muslim" in target_group or "Islam" in target_group:
            patterns['specific'] = {
                'gendered_narrative': 'Muslim men threaten white women',
                'policy_effects': ['Post-9/11 surveillance', 'Immigration bans', 'Drone strikes'],
                'cultural_coding': 'Backward, violent, oppressive'
            }
        elif "FLDS" in target_group or "polygam" in target_group.lower():
            patterns['specific'] = {
                'gendered_narrative': 'Child brides and patriarchal control',
                'policy_effects': ['Compound raids', 'Child removals', 'Asset seizures'],
                'cultural_coding': 'Isolated, cultish, un-American'
            }
        elif "Satanic" in target_group:
            patterns['specific'] = {
                'gendered_narrative': 'Children as ritual victims',
                'policy_effects': ['Daycare regulations', 'Mandatory reporting'],
                'cultural_coding': 'Evil, supernatural threat'
            }
        
        return patterns
    
    def trace_media_policy_cascade(self,
                                   media_trigger: str,
                                   emotional_saturation: float) -> Dict[str, List[str]]:
        """
        Trace media → policy feedback loop.
        
        Args:
            media_trigger: Initial media coverage
            emotional_saturation: Intensity of emotive content (0-100)
            
        Returns:
            Cascade analysis
        """
        cascade = {
            'media_phase': [],
            'emotional_amplification': [],
            'mass_uptake': [],
            'institutional_response': [],
            'policy_fossilization': []
        }
        
        # Media phase
        cascade['media_phase'] = [
            f"Trigger: {media_trigger}",
            "Sensational coverage",
            "Expert testimony solicited",
            "Survivor narratives featured"
        ]
        
        # Emotional amplification
        if emotional_saturation > 70:
            cascade['emotional_amplification'] = [
                "Graphic descriptions of abuse",
                "Child victim focus",
                "Moral outrage cultivation",
                "Fear and sympathy evoked"
            ]
        
        # Mass uptake
        if emotional_saturation > 60:
            cascade['mass_uptake'] = [
                "Viewers internalize threat",
                "Social contagion of panic",
                "Demand for action",
                "Community mobilization"
            ]
        
        # Institutional response
        cascade['institutional_response'] = [
            "Legislative hearings",
            "Law enforcement task forces",
            "School/church policy changes",
            "Investigative expansions"
        ]
        
        # Policy fossilization
        cascade['policy_fossilization'] = [
            "Regulations remain after panic subsides",
            "Institutional memory embedded",
            "Precedents set for future panics",
            "Difficult to reverse changes"
        ]
        
        return cascade
    
    def assess_complicity_narrative(self, 
                                   target_role: str) -> Dict[str, str]:
        """
        Analyze complicity narrative logic.
        
        Args:
            target_role: Who is framed as complicit (e.g., "FLDS women", "school officials")
            
        Returns:
            Complicity logic analysis
        """
        return {
            'moral_math': 'Silence = Endorsement',
            'target': target_role,
            'gendered_expectation': 'Women who remain coded as deluded, brainwashed, or traitorous' if 'women' in target_role.lower() else 'N/A',
            'spectator_blame': 'Non-intervening officials portrayed as aiding abuse',
            'purification_arc': 'Only through public rejection or legal action can individuals be "redeemed"',
            'function': 'Justifies aggressive intervention and vilification of complex communities'
        }
    
    def compare_panic_structures(self) -> Dict[str, Dict[str, any]]:
        """
        Compare structural similarities across different moral panics.
        
        Returns:
            Comparative panic analysis
        """
        return {
            'satanic_panic': {
                'folk_devil': 'Satanic cult members',
                'threatened_innocents': 'Children',
                'validation_mechanism': 'Recovered memory therapy',
                'policy_outcome': 'Daycare regulations',
                'racialization': 'Low',
                'duration': '1980s-1990s'
            },
            'islamophobia': {
                'folk_devil': 'Muslim men',
                'threatened_innocents': 'White women',
                'validation_mechanism': 'Geopolitical events (9/11, captivity memoirs)',
                'policy_outcome': 'Surveillance, immigration bans',
                'racialization': 'High',
                'duration': '2001-present'
            },
            'anti_polygamy': {
                'folk_devil': 'FLDS patriarchs',
                'threatened_innocents': 'Young women/"child brides"',
                'validation_mechanism': 'Escape narratives, media exposés',
                'policy_outcome': 'Compound raids, child removals',
                'racialization': 'Moderate',
                'duration': '1950s, 2000s surges'
            },
            'common_patterns': [
                'Sexual threat to women/children',
                'Rescue narrative logic',
                'Media-policy feedback loop',
                'Folk devil construction',
                'Institutional amplification',
                'Policy changes outlast panic',
                'Structural damage to communities'
            ]
        }
