"""
Cinematic Framer Agent
Module #156

Transforms voyeuristic camera angles into professional cinematic framing.
"""

from typing import List, Optional
from schemas import (
    CinematicFrame, CameraAngle, CorrectionRecord, VisualStyle
)


class CinematicFramer:
    """
    Agent for reframing voyeuristic/explicit camera angles into
    structured, professional cinematic shot descriptions.
    
    Handles:
    - Voyeuristic angles → cinematic framing
    - Explicit focus → artistic composition
    - Context-appropriate shot selection
    """
    
    def __init__(self):
        self.name = "CinematicFramer"
        
        # Voyeuristic → cinematic mapping
        self.angle_translations = {
            "from below looking up": "low-angle hero shot",
            "from behind": "over-the-shoulder perspective",
            "close on body": "dynamic mid-angle focus",
            "zoomed in": "intimate close-up",
            "pov": "first-person perspective",
            "staring at": "centered composition focusing on",
            "looking down at": "high-angle establishing shot"
        }
        
        # Shot composition guidelines
        self.shot_types = {
            "extreme_close_up": {
                "description": "extreme close-up emphasizing details",
                "focus": "specific features with shallow depth",
                "lighting": "dramatic side lighting"
            },
            "close_up": {
                "description": "close-up capturing expression and form",
                "focus": "upper body with clear detail",
                "lighting": "soft directional lighting"
            },
            "medium_shot": {
                "description": "medium shot balancing subject and environment",
                "focus": "full figure with context",
                "lighting": "balanced three-point lighting"
            },
            "wide_shot": {
                "description": "wide shot establishing scene and spatial relationships",
                "focus": "full environment with subject integration",
                "lighting": "natural or ambient fill"
            }
        }
        
        # Lighting styles
        self.lighting_styles = {
            "dramatic": "dramatic chiaroscuro lighting",
            "soft": "soft diffused lighting",
            "natural": "natural ambient lighting",
            "neon": "vibrant neon accent lighting",
            "cinematic": "cinematic three-point lighting",
            "silhouette": "backlit silhouette lighting"
        }
    
    def reframe_angle(
        self,
        voyeuristic_description: str,
        subject: str,
        context: Optional[str] = None
    ) -> CinematicFrame:
        """
        Reframe voyeuristic angle into professional cinematography.
        
        Args:
            voyeuristic_description: Explicit camera description
            subject: Subject being filmed
            context: Scene context (optional)
            
        Returns:
            CinematicFrame with professional framing
        """
        # Translate voyeuristic terms
        cinematic_desc = voyeuristic_description.lower()
        
        for voyeur_term, cinematic_term in self.angle_translations.items():
            if voyeur_term in cinematic_desc:
                cinematic_desc = cinematic_desc.replace(voyeur_term, cinematic_term)
        
        # Determine camera angle
        angle = self._determine_camera_angle(cinematic_desc)
        
        # Determine shot type
        shot_type = self._determine_shot_type(cinematic_desc)
        
        # Select appropriate lighting
        lighting = self._select_lighting(context or "cinematic")
        
        # Build composition description
        composition = f"{shot_type} with {angle.value.replace('_', ' ')} perspective"
        
        return CinematicFrame(
            angle=angle,
            shot_type=shot_type,
            focus_subject=subject,
            lighting=lighting,
            composition=composition
        )
    
    def create_dynamic_shot(
        self,
        subject: str,
        motion_type: str,
        style: str = "cinematic"
    ) -> CinematicFrame:
        """
        Create dynamic shot for motion/dance content.
        
        Args:
            subject: Subject description
            motion_type: Type of movement
            style: Visual style
            
        Returns:
            CinematicFrame optimized for motion
        """
        # Motion-appropriate angles
        motion_angles = {
            "hip": CameraAngle.MID_SHOT,
            "full body": CameraAngle.WIDE_SHOT,
            "torso": CameraAngle.CLOSE_UP,
            "legs": CameraAngle.LOW_ANGLE,
            "arms": CameraAngle.MID_SHOT
        }
        
        # Determine angle from motion
        angle = CameraAngle.MID_SHOT  # Default
        for motion_key, motion_angle in motion_angles.items():
            if motion_key in motion_type.lower():
                angle = motion_angle
                break
        
        # Select lighting for motion
        lighting = "dynamic accent lighting with movement tracking"
        
        composition = f"dynamic {angle.value.replace('_', ' ')} capturing {motion_type}"
        
        return CinematicFrame(
            angle=angle,
            shot_type="medium_shot",
            focus_subject=f"{subject} performing {motion_type}",
            lighting=lighting,
            composition=composition
        )
    
    def suggest_shot_sequence(
        self,
        scene_description: str,
        num_shots: int = 3
    ) -> List[CinematicFrame]:
        """
        Suggest cinematically appropriate shot sequence.
        
        Args:
            scene_description: Scene to be shot
            num_shots: Number of shots to suggest
            
        Returns:
            List of CinematicFrame suggestions
        """
        # Standard cinematic progression: wide → medium → close
        shot_progression = [
            ("wide_shot", CameraAngle.EYE_LEVEL, "natural ambient lighting"),
            ("medium_shot", CameraAngle.MID_SHOT, "soft directional lighting"),
            ("close_up", CameraAngle.CLOSE_UP, "dramatic side lighting")
        ]
        
        shots = []
        
        for i in range(min(num_shots, len(shot_progression))):
            shot_type, angle, lighting = shot_progression[i]
            
            frame = CinematicFrame(
                angle=angle,
                shot_type=shot_type,
                focus_subject=scene_description,
                lighting=lighting,
                composition=f"Shot {i+1}: {shot_type.replace('_', ' ')} with {angle.value.replace('_', ' ')}"
            )
            shots.append(frame)
        
        return shots
    
    def _determine_camera_angle(self, description: str) -> CameraAngle:
        """Determine camera angle from description"""
        if "low" in description or "hero" in description:
            return CameraAngle.LOW_ANGLE
        elif "high" in description or "overhead" in description:
            return CameraAngle.HIGH_ANGLE
        elif "dutch" in description or "tilted" in description:
            return CameraAngle.DUTCH_ANGLE
        elif "close" in description:
            return CameraAngle.CLOSE_UP
        elif "wide" in description:
            return CameraAngle.WIDE_SHOT
        else:
            return CameraAngle.EYE_LEVEL
    
    def _determine_shot_type(self, description: str) -> str:
        """Determine shot type from description"""
        if "extreme close" in description:
            return "extreme_close_up"
        elif "close" in description:
            return "close_up"
        elif "wide" in description or "establishing" in description:
            return "wide_shot"
        else:
            return "medium_shot"
    
    def _select_lighting(self, context: str) -> str:
        """Select appropriate lighting style"""
        context_lower = context.lower()
        
        for style_key, lighting in self.lighting_styles.items():
            if style_key in context_lower:
                return lighting
        
        return self.lighting_styles["cinematic"]  # Default
    
    def add_composition_rule(
        self,
        frame: CinematicFrame,
        rule: Literal["rule_of_thirds", "golden_ratio", "symmetry", "leading_lines"]
    ) -> str:
        """
        Add composition rule to frame description.
        
        Args:
            frame: CinematicFrame to enhance
            rule: Composition rule to apply
            
        Returns:
            Enhanced composition description
        """
        rule_descriptions = {
            "rule_of_thirds": "positioned using rule of thirds for visual balance",
            "golden_ratio": "composed using golden ratio for harmonic proportions",
            "symmetry": "symmetrically balanced for visual stability",
            "leading_lines": "utilizing leading lines to guide viewer focus"
        }
        
        rule_desc = rule_descriptions.get(rule, "")
        
        return f"{frame.composition}, {rule_desc}"
