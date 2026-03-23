"""
Rhythmic Intensity Mapper Processor
Module #156

Maps BPM (beats per minute) to motion intensity levels and tempo-aligned descriptions.
"""

from typing import List, Dict, Tuple
from schemas import (
    MotionIntensity, RhythmicMapping, MotionPhrase, BodyRegion
)


class RhythmicIntensityMapper:
    """
    Processor for mapping musical tempo (BPM) to motion intensity levels.
    
    Handles:
    - BPM → intensity classification
    - Tempo-aligned descriptors
    - Movement phrasing recommendations
    - Energy level mapping
    """
    
    def __init__(self):
        self.name = "RhythmicIntensityMapper"
        
        # BPM ranges to intensity mapping
        self.bpm_ranges = {
            MotionIntensity.SLOW: (60, 80),
            MotionIntensity.MODERATE: (80, 100),
            MotionIntensity.ENERGETIC: (100, 120),
            MotionIntensity.RAPID: (120, 140),
            MotionIntensity.EXTREME: (140, 200)
        }
        
        # Tempo descriptors for each intensity
        self.tempo_descriptors = {
            MotionIntensity.SLOW: [
                "languid", "deliberate", "sustained", "controlled",
                "measured", "fluid", "graceful"
            ],
            MotionIntensity.MODERATE: [
                "smooth", "rhythmic", "steady", "flowing",
                "continuous", "natural", "balanced"
            ],
            MotionIntensity.ENERGETIC: [
                "dynamic", "lively", "spirited", "animated",
                "vigorous", "active", "pulsing"
            ],
            MotionIntensity.RAPID: [
                "vigorous", "intense", "driving", "powerful",
                "forceful", "aggressive", "commanding"
            ],
            MotionIntensity.EXTREME: [
                "explosive", "frenetic", "relentless", "unbridled",
                "frenzied", "fierce", "electrifying"
            ]
        }
        
        # Body region specific movements per intensity
        self.intensity_movements = {
            BodyRegion.HIPS_PELVIS: {
                MotionIntensity.SLOW: ["circular rotation", "figure-8 motion", "wave articulation"],
                MotionIntensity.MODERATE: ["rhythmic sway", "hip drops", "pelvic tilts"],
                MotionIntensity.ENERGETIC: ["hip rolls", "lateral shifts", "pelvic circles"],
                MotionIntensity.RAPID: ["rapid oscillation", "sharp articulation", "staccato pops"],
                MotionIntensity.EXTREME: ["explosive snaps", "rapid-fire pulses", "high-speed rotation"]
            },
            BodyRegion.TORSO: {
                MotionIntensity.SLOW: ["fluid wave", "gradual lean", "slow rotation"],
                MotionIntensity.MODERATE: ["torso roll", "chest pop", "shoulder shimmy"],
                MotionIntensity.ENERGETIC: ["body wave", "rapid isolation", "chest bounce"],
                MotionIntensity.RAPID: ["staccato pops", "fast rolls", "sharp contractions"],
                MotionIntensity.EXTREME: ["explosive chest hits", "rapid vibration", "frenzied shaking"]
            },
            BodyRegion.ARMS: {
                MotionIntensity.SLOW: ["graceful extension", "flowing gesture", "controlled sweep"],
                MotionIntensity.MODERATE: ["rhythmic wave", "arm roll", "circular motion"],
                MotionIntensity.ENERGETIC: ["sharp angles", "dynamic swings", "rapid extensions"],
                MotionIntensity.RAPID: ["staccato hits", "fast pumps", "aggressive gestures"],
                MotionIntensity.EXTREME: ["explosive throws", "rapid-fire punches", "frenzied flailing"]
            },
            BodyRegion.LEGS: {
                MotionIntensity.SLOW: ["controlled step", "weight shift", "slow squat"],
                MotionIntensity.MODERATE: ["footwork pattern", "knee bounce", "step-touch"],
                MotionIntensity.ENERGETIC: ["dynamic kicks", "rapid steps", "jumping motion"],
                MotionIntensity.RAPID: ["fast footwork", "high knees", "rapid kicks"],
                MotionIntensity.EXTREME: ["explosive jumps", "frenzied stomping", "rapid splits"]
            },
            BodyRegion.FULL_BODY: {
                MotionIntensity.SLOW: ["full body wave", "slow descent", "controlled flow"],
                MotionIntensity.MODERATE: ["rhythmic sway", "body roll", "steady groove"],
                MotionIntensity.ENERGETIC: ["dynamic sequence", "full body pop", "energetic choreography"],
                MotionIntensity.RAPID: ["rapid full-body articulation", "fast combinations", "intense sequence"],
                MotionIntensity.EXTREME: ["explosive choreography", "frenzied full-body", "relentless motion"]
            }
        }
        
        # Musical genre typical BPM ranges
        self.genre_bpm = {
            "reggaeton": (90, 100),
            "hip_hop": (85, 95),
            "trap": (135, 145),
            "baile_funk": (128, 140),
            "dancehall": (90, 110),
            "afrobeats": (100, 128),
            "dembow": (95, 105),
            "drill": (60, 80),
            "bounce": (95, 105)
        }
    
    def map_bpm_to_intensity(self, bpm: int) -> MotionIntensity:
        """
        Map BPM to motion intensity level.
        
        Args:
            bpm: Beats per minute
            
        Returns:
            MotionIntensity enum
        """
        for intensity, (min_bpm, max_bpm) in self.bpm_ranges.items():
            if min_bpm <= bpm < max_bpm:
                return intensity
        
        # Edge cases
        if bpm < 60:
            return MotionIntensity.SLOW
        else:
            return MotionIntensity.EXTREME
    
    def create_rhythmic_mapping(
        self,
        bpm: int,
        body_region: BodyRegion = BodyRegion.FULL_BODY
    ) -> RhythmicMapping:
        """
        Create complete rhythmic mapping for BPM and body region.
        
        Args:
            bpm: Beats per minute
            body_region: Target body region
            
        Returns:
            RhythmicMapping with recommendations
        """
        intensity = self.map_bpm_to_intensity(bpm)
        
        # Get tempo descriptors
        descriptors = self.tempo_descriptors[intensity]
        
        # Get recommended movements
        movements = self.intensity_movements.get(body_region, {}).get(
            intensity,
            ["rhythmic motion"]
        )
        
        return RhythmicMapping(
            bpm=bpm,
            intensity=intensity,
            recommended_movements=movements,
            tempo_descriptors=descriptors
        )
    
    def sync_motion_to_tempo(
        self,
        motion_phrase: MotionPhrase,
        target_bpm: int
    ) -> MotionPhrase:
        """
        Synchronize motion phrase to target tempo.
        
        Args:
            motion_phrase: Original motion phrase
            target_bpm: Target BPM
            
        Returns:
            Tempo-aligned MotionPhrase
        """
        target_intensity = self.map_bpm_to_intensity(target_bpm)
        
        # Update intensity
        motion_phrase.bpm_range = (target_bpm - 5, target_bpm + 5)
        motion_phrase.tempo_aligned = True
        
        # Adjust descriptors based on intensity
        for descriptor in motion_phrase.descriptors:
            descriptor.intensity = target_intensity
        
        return motion_phrase
    
    def suggest_bpm_for_genre(self, genre: str) -> Tuple[int, int]:
        """
        Suggest BPM range for musical genre.
        
        Args:
            genre: Musical genre name
            
        Returns:
            Tuple of (min_bpm, max_bpm)
        """
        genre_lower = genre.lower().replace(" ", "_")
        return self.genre_bpm.get(genre_lower, (100, 120))  # Default mid-range
    
    def batch_map_intensities(self, bpm_list: List[int]) -> Dict[int, MotionIntensity]:
        """
        Batch map multiple BPMs to intensities.
        
        Args:
            bpm_list: List of BPM values
            
        Returns:
            Dict mapping BPM to MotionIntensity
        """
        return {bpm: self.map_bpm_to_intensity(bpm) for bpm in bpm_list}
    
    def get_intensity_range(self, intensity: MotionIntensity) -> Tuple[int, int]:
        """
        Get BPM range for intensity level.
        
        Args:
            intensity: Motion intensity
            
        Returns:
            Tuple of (min_bpm, max_bpm)
        """
        return self.bpm_ranges[intensity]
    
    def interpolate_intensity(
        self,
        start_bpm: int,
        end_bpm: int,
        steps: int = 4
    ) -> List[Tuple[int, MotionIntensity]]:
        """
        Create gradual intensity progression between two BPMs.
        
        Args:
            start_bpm: Starting BPM
            end_bpm: Ending BPM
            steps: Number of interpolation steps
            
        Returns:
            List of (bpm, intensity) tuples
        """
        progression = []
        bpm_step = (end_bpm - start_bpm) / steps
        
        for i in range(steps + 1):
            current_bpm = int(start_bpm + (i * bpm_step))
            intensity = self.map_bpm_to_intensity(current_bpm)
            progression.append((current_bpm, intensity))
        
        return progression
