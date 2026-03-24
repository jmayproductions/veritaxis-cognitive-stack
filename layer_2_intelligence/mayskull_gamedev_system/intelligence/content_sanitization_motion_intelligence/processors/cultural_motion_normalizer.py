"""
Cultural Motion Normalizer Processor
Module #156

Normalizes and preserves cultural dance dialect authenticity while ensuring ToS compliance.
"""

from typing import List, Dict, Optional
from schemas import (
    CulturalContext, MotionPhrase, BodyRegion, MotionIntensity
)


class CulturalMotionNormalizer:
    """
    Processor for normalizing cultural dance movements while preserving authenticity.
    
    Handles:
    - Regional dance dialect recognition
    - Cultural context preservation
    - Authentic movement translation
    - ToS-compliant cultural descriptors
    """
    
    def __init__(self):
        self.name = "CulturalMotionNormalizer"
        
        # Cultural dance contexts database
        self.cultural_contexts = {
            "reggaeton": CulturalContext(
                region="Caribbean/Latin America",
                dance_style="reggaeton",
                characteristic_movements=[
                    "pelvic circles", "hip drops", "torso waves",
                    "perreo motion", "daggering stance"
                ],
                cultural_modifiers=["sultry", "grounded", "syncopated", "fluid"],
                tos_safe_descriptors=[
                    "Caribbean-inspired rhythmic motion",
                    "Latin dance articulation",
                    "syncopated hip movement"
                ]
            ),
            "baile_funk": CulturalContext(
                region="Brazil",
                dance_style="baile funk",
                characteristic_movements=[
                    "low squatted hip rolls", "rapid gluteal toggles",
                    "quadradinho footwork", "bumbum motion"
                ],
                cultural_modifiers=["rapid", "low", "explosive", "rhythmic"],
                tos_safe_descriptors=[
                    "Brazilian funk choreography",
                    "low stance articulation",
                    "rapid rhythmic oscillation"
                ]
            ),
            "dancehall": CulturalContext(
                region="Jamaica",
                dance_style="dancehall",
                characteristic_movements=[
                    "circular pelvic rotations", "torso lean", "foot shuffles",
                    "winery", "bubble motion"
                ],
                cultural_modifiers=["fluid", "circular", "grounded", "controlled"],
                tos_safe_descriptors=[
                    "Jamaican dance flow",
                    "circular rhythmic motion",
                    "grounded island movement"
                ]
            ),
            "new_orleans_bounce": CulturalContext(
                region="New Orleans, USA",
                dance_style="bounce",
                characteristic_movements=[
                    "rapid pelvic tilts", "footwork sync", "vertical bouncing",
                    "shake motion", "bent-over stance"
                ],
                cultural_modifiers=["rapid", "vertical", "syncopated", "energetic"],
                tos_safe_descriptors=[
                    "New Orleans bounce rhythm",
                    "vertical articulation pattern",
                    "syncopated Southern movement"
                ]
            ),
            "atlanta_trap": CulturalContext(
                region="Atlanta, USA",
                dance_style="trap dance",
                characteristic_movements=[
                    "sharp hip snaps", "arm waves", "knee drops",
                    "dab motion", "milly rock"
                ],
                cultural_modifiers=["sharp", "angular", "rhythmic", "staccato"],
                tos_safe_descriptors=[
                    "Atlanta-style choreography",
                    "sharp angular motion",
                    "trap rhythm articulation"
                ]
            ),
            "afrobeats": CulturalContext(
                region="West Africa",
                dance_style="afrobeats",
                characteristic_movements=[
                    "shoulder shimmy", "hip sway", "leg lifts",
                    "zanku motion", "shaku shaku"
                ],
                cultural_modifiers=["fluid", "polyrhythmic", "celebratory", "grounded"],
                tos_safe_descriptors=[
                    "West African dance flow",
                    "Afrobeats choreography",
                    "polyrhythmic body movement"
                ]
            ),
            "dembow": CulturalContext(
                region="Dominican Republic",
                dance_style="dembow",
                characteristic_movements=[
                    "pelvic thrust", "hip circle", "shoulder roll",
                    "body wave", "footwork pattern"
                ],
                cultural_modifiers=["syncopated", "driving", "grounded", "rhythmic"],
                tos_safe_descriptors=[
                    "Dominican dance rhythm",
                    "dembow-style articulation",
                    "Caribbean choreographic flow"
                ]
            ),
            "amapiano": CulturalContext(
                region="South Africa",
                dance_style="amapiano",
                characteristic_movements=[
                    "footwork shuffle", "hip sway", "shoulder bounce",
                    "pouncing motion", "balcony walk"
                ],
                cultural_modifiers=["smooth", "jazzy", "flowing", "intricate"],
                tos_safe_descriptors=[
                    "South African dance groove",
                    "amapiano footwork pattern",
                    "jazzy house movement"
                ]
            )
        }
        
        # Cultural synonym mapping (explicit → cultural)
        self.cultural_synonyms = {
            "twerk": {
                "reggaeton": "perreo motion",
                "baile_funk": "bumbum oscillation",
                "dancehall": "bubble technique",
                "new_orleans_bounce": "bounce articulation"
            },
            "grind": {
                "reggaeton": "perreo flow",
                "baile_funk": "dança sensual",
                "dancehall": "winery motion"
            },
            "shake": {
                "afrobeats": "shaku shaku",
                "baile_funk": "tremidinha",
                "new_orleans_bounce": "bounce shake"
            }
        }
    
    def normalize_to_cultural_context(
        self,
        motion_phrase: MotionPhrase,
        cultural_style: str
    ) -> MotionPhrase:
        """
        Normalize motion phrase to cultural context.
        
        Args:
            motion_phrase: Original motion phrase
            cultural_style: Target cultural style
            
        Returns:
            Culturally-normalized MotionPhrase
        """
        if cultural_style not in self.cultural_contexts:
            return motion_phrase  # No normalization needed
        
        context = self.cultural_contexts[cultural_style]
        
        # Update cultural context
        motion_phrase.cultural_context = context
        
        # Add cultural modifiers to descriptors
        for descriptor in motion_phrase.descriptors:
            # Blend cultural modifiers with existing motion
            if context.cultural_modifiers:
                descriptor.motion_descriptor = (
                    f"{context.cultural_modifiers[0]} {descriptor.motion_descriptor}"
                )
        
        return motion_phrase
    
    def translate_to_cultural_synonym(
        self,
        generic_motion: str,
        cultural_style: str
    ) -> Optional[str]:
        """
        Translate generic motion term to cultural synonym.
        
        Args:
            generic_motion: Generic motion name (e.g., "twerk")
            cultural_style: Target cultural style
            
        Returns:
            Cultural synonym or None
        """
        motion_lower = generic_motion.lower()
        
        if motion_lower in self.cultural_synonyms:
            synonyms = self.cultural_synonyms[motion_lower]
            return synonyms.get(cultural_style)
        
        return None
    
    def get_cultural_context(self, style: str) -> Optional[CulturalContext]:
        """
        Retrieve cultural context for dance style.
        
        Args:
            style: Dance style name
            
        Returns:
            CulturalContext or None
        """
        return self.cultural_contexts.get(style.lower())
    
    def detect_cultural_style(self, motion_description: str) -> Optional[str]:
        """
        Auto-detect cultural style from motion description.
        
        Args:
            motion_description: Text description of motion
            
        Returns:
            Detected cultural style or None
        """
        description_lower = motion_description.lower()
        
        # Check for characteristic movements
        for style, context in self.cultural_contexts.items():
            for movement in context.characteristic_movements:
                if movement.lower() in description_lower:
                    return style
            
            # Check for cultural modifiers
            for modifier in context.cultural_modifiers:
                if modifier.lower() in description_lower:
                    return style
        
        return None
    
    def blend_cultural_styles(
        self,
        primary_style: str,
        secondary_style: str,
        blend_ratio: float = 0.5
    ) -> CulturalContext:
        """
        Create fusion of two cultural styles.
        
        Args:
            primary_style: Primary cultural style
            secondary_style: Secondary cultural style
            blend_ratio: Ratio of secondary style (0.0-1.0)
            
        Returns:
            Blended CulturalContext
        """
        primary_context = self.cultural_contexts.get(primary_style)
        secondary_context = self.cultural_contexts.get(secondary_style)
        
        if not primary_context or not secondary_context:
            return primary_context or secondary_context or list(self.cultural_contexts.values())[0]
        
        # Blend movements
        num_secondary = int(len(secondary_context.characteristic_movements) * blend_ratio)
        blended_movements = (
            primary_context.characteristic_movements +
            secondary_context.characteristic_movements[:num_secondary]
        )
        
        # Blend modifiers
        blended_modifiers = list(set(
            primary_context.cultural_modifiers +
            secondary_context.cultural_modifiers
        ))
        
        return CulturalContext(
            region=f"{primary_context.region} × {secondary_context.region}",
            dance_style=f"{primary_style}-{secondary_style} fusion",
            characteristic_movements=blended_movements,
            cultural_modifiers=blended_modifiers,
            tos_safe_descriptors=[
                f"Fusion of {primary_style} and {secondary_style}",
                "Cross-cultural choreography",
                "Blended regional movement"
            ]
        )
    
    def get_regional_recommendations(
        self,
        body_region: BodyRegion,
        cultural_style: str
    ) -> List[str]:
        """
        Get region-specific movement recommendations.
        
        Args:
            body_region: Target body region
            cultural_style: Cultural dance style
            
        Returns:
            List of recommended movements
        """
        context = self.cultural_contexts.get(cultural_style)
        if not context:
            return []
        
        # Filter characteristic movements by body region
        recommendations = []
        
        region_keywords = {
            BodyRegion.HIPS_PELVIS: ["hip", "pelvic", "pelvis", "gluteal"],
            BodyRegion.TORSO: ["torso", "chest", "shoulder"],
            BodyRegion.LEGS: ["leg", "foot", "footwork", "knee"],
            BodyRegion.ARMS: ["arm", "hand"],
            BodyRegion.FULL_BODY: ["full", "body", "wave"]
        }
        
        keywords = region_keywords.get(body_region, [])
        
        for movement in context.characteristic_movements:
            if any(keyword in movement.lower() for keyword in keywords):
                recommendations.append(movement)
        
        return recommendations if recommendations else context.characteristic_movements[:2]
    
    def list_all_styles(self) -> List[str]:
        """
        Get list of all supported cultural styles.
        
        Returns:
            List of style names
        """
        return list(self.cultural_contexts.keys())
