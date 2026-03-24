"""
Motion Translator Agent
Module #156

Translates explicit dance moves into ToS-compliant choreographic descriptions.
"""

from typing import List, Dict, Tuple
from schemas import (
    MotionPhrase, AnatomicalDescriptor, BodyRegion, MotionIntensity,
    CorrectionRecord, ChoreographicSequence
)


class MotionTranslator:
    """
    Agent for translating explicit dance/motion terminology into
    ToS-compliant, anatomically precise choreographic descriptions.
    
    Handles:
    - Explicit moves (twerk, grind) → anatomical motion phrases
    - BPM-synced tempo alignment
    - Cultural dance dialect preservation
    """
    
    def __init__(self):
        self.name = "MotionTranslator"
        
        # Explicit motion dictionary
        self.motion_dictionary = {
            # Hip-centric moves
            "twerk": "rapid hip articulation with gluteal emphasis",
            "twerking": "rhythmic pelvic oscillations",
            "grind": "sustained pelvic articulation",
            "grinding": "circular pelvic motion",
            "wine": "circular hip rotation",
            "wining": "fluid pelvic circles",
            "booty shake": "dynamic gluteal oscillation",
            "booty pop": "isolated gluteal contraction",
            
            # Torso moves
            "body roll": "sequential torso wave",
            "chest pop": "isolated thoracic extension",
            "belly roll": "abdominal wave motion",
            
            # Full body
            "drop it low": "deep squat with hip articulation",
            "bounce": "vertical oscillation with knee flexion",
            "shake": "rapid oscillatory motion"
        }
        
        # BPM to intensity mapping
        self.bpm_intensity = {
            (60, 80): (MotionIntensity.SLOW, "slow", "languid"),
            (80, 100): (MotionIntensity.MODERATE, "moderate", "fluid"),
            (100, 120): (MotionIntensity.ENERGETIC, "energetic", "dynamic"),
            (120, 140): (MotionIntensity.RAPID, "rapid", "vigorous"),
            (140, 200): (MotionIntensity.EXTREME, "extreme", "explosive")
        }
        
        # Cultural dance dialects
        self.cultural_styles = {
            "reggaeton": {
                "characteristic_moves": ["pelvic circles", "hip drops", "torso waves"],
                "modifiers": ["sultry", "grounded", "syncopated"]
            },
            "baile_funk": {
                "characteristic_moves": ["low squatted hip rolls", "rapid gluteal toggles"],
                "modifiers": ["rapid", "low", "explosive"]
            },
            "dancehall": {
                "characteristic_moves": ["circular pelvic rotations", "torso lean", "foot shuffles"],
                "modifiers": ["fluid", "circular", "grounded"]
            },
            "new_orleans_bounce": {
                "characteristic_moves": ["rapid pelvic tilts", "footwork sync", "vertical bouncing"],
                "modifiers": ["rapid", "vertical", "syncopated"]
            },
            "atlanta_trap": {
                "characteristic_moves": ["sharp hip snaps", "arm waves", "knee drops"],
                "modifiers": ["sharp", "angular", "rhythmic"]
            }
        }
    
    def translate_motion(
        self,
        explicit_move: str,
        bpm: int = 100,
        cultural_style: Optional[str] = None
    ) -> MotionPhrase:
        """
        Translate explicit dance move to ToS-compliant description.
        
        Args:
            explicit_move: Explicit dance terminology
            bpm: Tempo in beats per minute
            cultural_style: Regional dance style (optional)
            
        Returns:
            MotionPhrase with anatomical descriptors
        """
        # Get base translation
        base_translation = self.motion_dictionary.get(
            explicit_move.lower(),
            f"rhythmic {explicit_move} motion"
        )
        
        # Determine intensity from BPM
        intensity, intensity_name, intensity_modifier = self._get_intensity_from_bpm(bpm)
        
        # Apply intensity modifier
        motion_description = f"{intensity_modifier} {base_translation}"
        
        # Add cultural context if provided
        if cultural_style and cultural_style in self.cultural_styles:
            style_data = self.cultural_styles[cultural_style]
            cultural_modifier = style_data["modifiers"][0]
            motion_description = f"{cultural_modifier} {motion_description}"
        
        # Determine body regions involved
        body_regions = self._identify_body_regions(explicit_move)
        
        # Create anatomical descriptors
        descriptors = []
        for region in body_regions:
            descriptor = AnatomicalDescriptor(
                body_region=region,
                anatomical_term=self._get_anatomical_term(region, explicit_move),
                motion_descriptor=motion_description,
                intensity=intensity
            )
            descriptors.append(descriptor)
        
        # Calculate BPM range
        bpm_range = self._get_bpm_range(bpm)
        
        return MotionPhrase(
            motion_name=base_translation,
            body_regions=body_regions,
            descriptors=descriptors,
            bpm_range=bpm_range,
            tempo_aligned=True,
            cultural_context=cultural_style
        )
    
    def create_choreographic_sequence(
        self,
        moves: List[str],
        bpm: int,
        duration_seconds: float,
        emotional_overlay: Optional[str] = None
    ) -> ChoreographicSequence:
        """
        Create frame-by-frame choreographic sequence.
        
        Args:
            moves: List of dance moves
            bpm: Tempo
            duration_seconds: Total duration
            emotional_overlay: Emotional state (optional)
            
        Returns:
            ChoreographicSequence with frame descriptions
        """
        # Calculate frames (assuming 30 fps)
        fps = 30
        total_frames = int(duration_seconds * fps)
        frames_per_move = total_frames // len(moves) if moves else total_frames
        
        frames = {}
        current_frame = 0
        
        for move in moves:
            # Translate move
            motion_phrase = self.translate_motion(move, bpm)
            
            # Distribute across frames
            for i in range(frames_per_move):
                frame_num = current_frame + i
                
                # Add progression within move
                progress = i / frames_per_move
                if progress < 0.3:
                    phase = "initiation"
                elif progress < 0.7:
                    phase = "peak"
                else:
                    phase = "transition"
                
                frames[f"frame_{frame_num}"] = f"{phase}: {motion_phrase.motion_name}"
            
            current_frame += frames_per_move
        
        return ChoreographicSequence(
            sequence_name=f"{len(moves)}-move sequence",
            total_frames=total_frames,
            frames=frames,
            bpm=bpm,
            duration_seconds=duration_seconds,
            emotional_overlay=emotional_overlay
        )
    
    def sync_to_tempo(self, motion: str, bpm: int) -> str:
        """
        Sync motion description to musical tempo.
        
        Args:
            motion: Motion description
            bpm: Tempo in BPM
            
        Returns:
            Tempo-aligned motion description
        """
        intensity, intensity_name, modifier = self._get_intensity_from_bpm(bpm)
        
        # Add BPM-specific phrasing
        tempo_phrases = {
            MotionIntensity.SLOW: "with deliberate control",
            MotionIntensity.MODERATE: "with fluid continuity",
            MotionIntensity.ENERGETIC: "with dynamic energy",
            MotionIntensity.RAPID: "with sharp precision",
            MotionIntensity.EXTREME: "with explosive power"
        }
        
        tempo_phrase = tempo_phrases.get(intensity, "")
        
        return f"{motion} at {bpm} BPM {tempo_phrase}".strip()
    
    def add_cultural_dialect(self, motion: str, region: str) -> str:
        """
        Add regional dance dialect characteristics.
        
        Args:
            motion: Base motion description
            region: Dance region/style
            
        Returns:
            Culturally contextualized motion
        """
        if region not in self.cultural_styles:
            return motion
        
        style = self.cultural_styles[region]
        modifier = style["modifiers"][0]
        
        return f"{region.replace('_', ' ').title()}-inspired {modifier} {motion}"
    
    def _get_intensity_from_bpm(self, bpm: int) -> Tuple[MotionIntensity, str, str]:
        """Get intensity level from BPM"""
        for (min_bpm, max_bpm), (intensity, name, modifier) in self.bpm_intensity.items():
            if min_bpm <= bpm < max_bpm:
                return intensity, name, modifier
        
        # Default to moderate
        return MotionIntensity.MODERATE, "moderate", "fluid"
    
    def _identify_body_regions(self, move: str) -> List[BodyRegion]:
        """Identify body regions involved in move"""
        move_lower = move.lower()
        
        regions = []
        
        # Hip-centric moves
        if any(term in move_lower for term in ["twerk", "grind", "wine", "hip", "booty"]):
            regions.append(BodyRegion.HIPS_PELVIS)
        
        # Torso moves
        if any(term in move_lower for term in ["body roll", "chest", "torso", "belly"]):
            regions.append(BodyRegion.TORSO)
        
        # Arm moves
        if any(term in move_lower for term in ["arm", "hand", "wave"]):
            regions.append(BodyRegion.ARMS)
        
        # Leg moves
        if any(term in move_lower for term in ["leg", "knee", "squat", "drop"]):
            regions.append(BodyRegion.LEGS)
        
        # Default to full body if nothing specific
        if not regions:
            regions.append(BodyRegion.FULL_BODY)
        
        return regions
    
    def _get_anatomical_term(self, region: BodyRegion, move: str) -> str:
        """Get anatomical term for region and move"""
        anatomical_map = {
            BodyRegion.HIPS_PELVIS: "pelvic articulation",
            BodyRegion.TORSO: "thoracic extension",
            BodyRegion.ARMS: "upper extremity movement",
            BodyRegion.LEGS: "lower extremity flexion",
            BodyRegion.FULL_BODY: "coordinated full-body movement"
        }
        
        return anatomical_map.get(region, "body movement")
    
    def _get_bpm_range(self, bpm: int) -> Tuple[int, int]:
        """Get BPM range for given tempo"""
        # Round to nearest 10 and create ±10 range
        rounded = (bpm // 10) * 10
        return (rounded - 10, rounded + 10)
    
    def batch_translate(self, moves: List[str], bpm: int = 100) -> List[MotionPhrase]:
        """
        Translate multiple moves in batch.
        
        Args:
            moves: List of explicit moves
            bpm: Tempo for all moves
            
        Returns:
            List of MotionPhrase objects
        """
        return [self.translate_motion(move, bpm) for move in moves]
