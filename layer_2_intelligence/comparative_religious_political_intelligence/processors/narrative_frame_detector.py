"""
Narrative Frame Detector

Identifies recurring propaganda patterns and folk devil construction.
"""

from typing import List, Dict, Any


class NarrativeFrameDetector:
    """
    Detects narrative frames in moral panic and persecution discourse.
    
    Key patterns:
    - Captivity narratives
    - Rescue logic
    - Folk devil racialization
    - Sexual threat framing
    """
    
    def __init__(self):
        self.name = "NarrativeFrameDetector"
        self.known_frames = self._initialize_frames()
        
    def _initialize_frames(self) -> Dict[str, List[str]]:
        """Initialize known narrative frame patterns"""
        return {
            'islamophobic_captivity': [
                'Entrapment',
                'Captivity',
                'Sexual threat',
                'Cultural backwardness',
                'Rescue',
                'Moral moralization'
            ],
            'satanic_ritual_abuse': [
                'Child victim',
                'Supernatural elements',
                'Recovered memory',
                'Institutional validation',
                'Media amplification',
                'Policy response'
            ],
            'anti_polygamy_rescue': [
                'Child bride imagery',
                'Patriarchal control',
                'Isolated community',
                'Escape narrative',
                'State intervention',
                'Religious reclassification'
            ],
            'evangelical_pulp': [
                'Threat coding (Other as exotic/dangerous)',
                'Witness heroism (protagonist purity)',
                'Escape narrative',
                'Return to safety',
                'Ideological validation'
            ]
        }
    
    def detect_frame(self, narrative_elements: List[str]) -> Dict[str, Any]:
        """
        Detect which narrative frame matches input elements.
        
        Args:
            narrative_elements: List of narrative components present
            
        Returns:
            Frame detection analysis
        """
        matches = {}
        
        for frame_name, frame_pattern in self.known_frames.items():
            match_count = sum(1 for elem in narrative_elements if any(pattern.lower() in elem.lower() for pattern in frame_pattern))
            match_percentage = (match_count / len(frame_pattern)) * 100
            
            if match_percentage > 40:  # Threshold for detection
                matches[frame_name] = {
                    'match_percentage': match_percentage,
                    'matched_elements': [e for e in narrative_elements if any(p.lower() in e.lower() for p in frame_pattern)],
                    'missing_elements': [p for p in frame_pattern if not any(p.lower() in e.lower() for e in narrative_elements)]
                }
        
        # Determine primary frame
        if matches:
            primary_frame = max(matches.items(), key=lambda x: x[1]['match_percentage'])
            return {
                'primary_frame': primary_frame[0],
                'confidence': primary_frame[1]['match_percentage'],
                'all_matches': matches,
                'interpretation': self._interpret_frame(primary_frame[0])
            }
        else:
            return {
                'primary_frame': 'Unknown/Novel',
                'confidence': 0.0,
                'all_matches': {},
                'interpretation': 'No known frame detected - may be new pattern'
            }
    
    def _interpret_frame(self, frame_name: str) -> str:
        """Interpret detected frame's function"""
        interpretations = {
            'islamophobic_captivity': 'Racializes Islam; uses gendered violence to justify geopolitical antagonism',
            'satanic_ritual_abuse': 'Creates supernatural folk devil to explain child abuse; drives institutional panic',
            'anti_polygamy_rescue': 'Constructs polygamy as inherently abusive; justifies state intervention',
            'evangelical_pulp': 'Frames religious Others as threats; validates missionary triumphalism'
        }
        return interpretations.get(frame_name, 'Unknown function')
    
    def analyze_folk_devil_construction(self,
                                       target_group: str,
                                       racialization: bool,
                                       sexual_suspicion: bool,
                                       cultural_backwardness: bool) -> Dict[str, Any]:
        """
        Analyze folk devil construction pattern.
        
        Args:
            target_group: Scapegoated community
            racialization: Race-coded threat
            sexual_suspicion: Hypersexual/violent framing
            cultural_backwardness: Primitive/backwards coding
            
        Returns:
            Folk devil analysis
        """
        threat_multiplier = 1.0
        
        if racialization:
            threat_multiplier *= 1.5
        if sexual_suspicion:
            threat_multiplier *= 1.4
        if cultural_backwardness:
            threat_multiplier *= 1.3
        
        # Threat score
        base_threat = 50.0
        threat_score = min(base_threat * threat_multiplier, 100.0)
        
        # Predict policy response
        if threat_score > 80:
            policy_response = "Extreme - raids, removals, criminalization"
        elif threat_score > 60:
            policy_response = "High - surveillance, prosecution, stigmatization"
        elif threat_score > 40:
            policy_response = "Moderate - regulatory oversight"
        else:
            policy_response = "Low - minimal intervention"
        
        return {
            'target_group': target_group,
            'racialization': racialization,
            'sexual_suspicion': sexual_suspicion,
            'cultural_backwardness': cultural_backwardness,
            'threat_score': threat_score,
            'predicted_policy_response': policy_response,
            'folk_devil_characteristics': self._folk_devil_traits(threat_score)
        }
    
    def _folk_devil_traits(self, threat_score: float) -> List[str]:
        """Typical folk devil characteristics"""
        traits = []
        
        if threat_score > 60:
            traits.extend([
                'Portrayed as existential threat',
                'Dehumanized in media',
                'Assumed guilty by association'
            ])
        if threat_score > 70:
            traits.extend([
                'Children positioned as victims',
                'Rescue narratives proliferate',
                'Legal exceptions justified'
            ])
        if threat_score > 80:
            traits.extend([
                'Total moral panic',
                'Institutional amplification',
                'Long-term structural damage'
            ])
        
        return traits
    
    def detect_rescue_narrative_logic(self,
                                     threatened_innocents: str,
                                     rescuer_identity: str,
                                     threat_source: str) -> Dict[str, Any]:
        """
        Detect rescue narrative structure.
        
        Args:
            threatened_innocents: Who needs rescuing (e.g., "white women", "children")
            rescuer_identity: Who performs rescue (e.g., "American/Christian allies", "state")
            threat_source: Source of danger (e.g., "Muslim men", "cult leaders")
            
        Returns:
            Rescue narrative analysis
        """
        # Gendered dynamics
        if "women" in threatened_innocents.lower():
            gender_dynamic = "Gendered - women as symbolic territory"
        elif "children" in threatened_innocents.lower():
            gender_dynamic = "Protective - children as pure victims"
        else:
            gender_dynamic = "Non-gendered"
        
        # Power dynamic
        if "state" in rescuer_identity.lower():
            power_dynamic = "State paternalism"
        elif "christian" in rescuer_identity.lower() or "american" in rescuer_identity.lower():
            power_dynamic = "Cultural supremacy"
        else:
            power_dynamic = "Unclear"
        
        return {
            'threatened_innocents': threatened_innocents,
            'rescuer_identity': rescuer_identity,
            'threat_source': threat_source,
            'gender_dynamic': gender_dynamic,
            'power_dynamic': power_dynamic,
            'function': self._rescue_narrative_function(gender_dynamic, power_dynamic),
            'policy_implications': self._rescue_policy_implications(power_dynamic)
        }
    
    def _rescue_narrative_function(self, gender: str, power: str) -> str:
        """Function of rescue narrative"""
        if "Gendered" in gender and "Cultural supremacy" in power:
            return "Justifies cultural/racial hierarchy through protection of 'our women'"
        elif "Protective" in gender and "State paternalism" in power:
            return "Legitimizes state intervention through child protection"
        else:
            return "Generic protection narrative"
    
    def _rescue_policy_implications(self, power: str) -> List[str]:
        """Policy implications of rescue narrative"""
        if "State paternalism" in power:
            return [
                "Expanded state surveillance",
                "Child removal policies",
                "Community disruption justified"
            ]
        elif "Cultural supremacy" in power:
            return [
                "Immigration restrictions",
                "Religious discrimination",
                "Geopolitical intervention"
            ]
        else:
            return ["General protective policies"]
    
    def map_complicity_logic(self,
                            target_role: str,
                            moral_math: str = "Silence = Endorsement") -> Dict[str, Any]:
        """
        Map complicity narrative logic.
        
        Args:
            target_role: Who is framed as complicit
            moral_math: Logical formula of complicity
            
        Returns:
            Complicity logic analysis
        """
        # Gendered expectations
        if "women" in target_role.lower():
            gendered = "Women who remain coded as deluded/brainwashed/traitorous"
        else:
            gendered = "N/A"
        
        return {
            'target_role': target_role,
            'moral_math': moral_math,
            'gendered_expectation': gendered,
            'purification_arc': 'Only through public rejection or legal action can individuals be "redeemed"',
            'function': 'Justifies aggressive intervention and vilification of complex communities',
            'erasures': [
                'Agency of participants',
                'Complexity of motivations',
                'Structural constraints',
                'Cultural context'
            ]
        }
    
    def analyze_media_policy_feedback(self,
                                     media_trigger: str,
                                     institutional_actors: List[str],
                                     policy_outcomes: List[str]) -> Dict[str, Any]:
        """
        Analyze media → institutional → policy cascade.
        
        Args:
            media_trigger: Initial media coverage
            institutional_actors: Institutions that amplify (courts, police, etc.)
            policy_outcomes: Resulting policy changes
            
        Returns:
            Feedback loop analysis
        """
        cascade_strength = len(institutional_actors) * 20 + len(policy_outcomes) * 15
        
        if cascade_strength > 100:
            assessment = "Strong cascade - media drove institutional and policy change"
        elif cascade_strength > 60:
            assessment = "Moderate cascade - some institutional amplification"
        else:
            assessment = "Weak cascade - limited institutional uptake"
        
        return {
            'media_trigger': media_trigger,
            'institutional_amplification': institutional_actors,
            'policy_outcomes': policy_outcomes,
            'cascade_strength': min(cascade_strength, 100),
            'assessment': assessment,
            'fossilization_risk': self._assess_fossilization(len(policy_outcomes))
        }
    
    def _assess_fossilization(self, policy_count: int) -> str:
        """Assess risk of policy fossilization"""
        if policy_count >= 3:
            return "High - multiple policies likely to persist after panic subsides"
        elif policy_count >= 2:
            return "Moderate - some policies may remain"
        else:
            return "Low - minimal long-term policy impact"
    
    def detect_racialization_overlay(self,
                                    default_innocence: str,
                                    amplified_other: str,
                                    sexual_framing: str) -> Dict[str, Any]:
        """
        Detect racialization patterns in religious scapegoating.
        
        Args:
            default_innocence: Assumed normative group (e.g., "White Christians")
            amplified_other: Racialized/exoticized group
            sexual_framing: Gendered/sexual threat narrative
            
        Returns:
            Racialization analysis
        """
        return {
            'default_innocence': default_innocence,
            'amplified_othering': amplified_other,
            'sexual_suspicion': sexual_framing,
            'female_proxies': 'White women used as stakes or symbolic terrain',
            'systemic_output': 'Greater surveillance, harsher policing, dehumanization in law',
            'historical_parallels': self._racialization_parallels(amplified_other)
        }
    
    def _racialization_parallels(self, target: str) -> List[str]:
        """Historical parallels for racialization"""
        if "Muslim" in target or "Islam" in target:
            return [
                "Post-9/11 surveillance state",
                "War on Terror discourse",
                "Immigration ban rhetoric"
            ]
        elif "FLDS" in target or "polygam" in target.lower():
            return [
                "Anti-Mormon campaigns (19th century)",
                "Compound raid logic",
                "Religious exoticism"
            ]
        elif "Satanic" in target:
            return [
                "Witch trial logic",
                "Supernatural scapegoating",
                "Mass hysteria patterns"
            ]
        else:
            return ["General religious persecution patterns"]
