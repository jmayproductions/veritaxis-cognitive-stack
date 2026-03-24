"""
Motif Composition Engine Agent

Zigzags, radial bursts, motion lines, geometric patterns
"""

from typing import List, Dict
import random
from ..schemas import MotifConfiguration, MotifType, EmotionalTone, DropSeries


class MotifCompositionEngine:
    """AI Agent for design motif composition"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
    
    def create_geometric_motifs(
        self,
        count: int = 3,
        color_palette: List[str] = None
    ) -> List[MotifConfiguration]:
        """Create geometric motifs (zigzags, chevrons, lightning)"""
        motifs = []
        geometric_types = [MotifType.GEOMETRIC, MotifType.MOTION_LINES]
        
        colors = color_palette or ["#FF00FF", "#00FFFF", "#FFFF00"]
        
        for i in range(count):
            motifs.append(MotifConfiguration(
                motif_type=random.choice(geometric_types),
                placement_x=random.uniform(0.2, 0.8),
                placement_y=random.uniform(0.2, 0.8),
                scale=random.uniform(0.8, 1.5),
                rotation=random.uniform(-30, 30),
                opacity=random.uniform(0.6, 0.9),
                color=random.choice(colors)
            ))
        
        return motifs
    
    def create_organic_motifs(
        self,
        count: int = 2,
        color_palette: List[str] = None
    ) -> List[MotifConfiguration]:
        """Create organic motifs (paint splatters, ink drips, bursts)"""
        motifs = []
        organic_types = [MotifType.ORGANIC, MotifType.RADIAL_BURST]
        
        colors = color_palette or ["#FFD700", "#800080", "#FF0000"]
        
        for i in range(count):
            motifs.append(MotifConfiguration(
                motif_type=random.choice(organic_types),
                placement_x=random.uniform(0.3, 0.7),
                placement_y=random.uniform(0.3, 0.7),
                scale=random.uniform(1.0, 2.0),
                rotation=random.uniform(0, 360),
                opacity=random.uniform(0.5, 0.8),
                color=random.choice(colors)
            ))
        
        return motifs
    
    def create_motion_enhanced_motifs(
        self,
        emotional_tone: EmotionalTone,
        color_palette: List[str] = None
    ) -> List[MotifConfiguration]:
        """Create motion-enhancing motifs based on emotion"""
        motifs = []
        colors = color_palette or ["#FF1493", "#00FFFF"]
        
        if emotional_tone in [EmotionalTone.INTENSITY, EmotionalTone.POWER]:
            # High-energy motion lines
            for i in range(4):
                motifs.append(MotifConfiguration(
                    motif_type=MotifType.MOTION_LINES,
                    placement_x=0.5 + (i * 0.1),
                    placement_y=0.4 + (i * 0.1),
                    scale=1.2,
                    rotation=45.0 + (i * 15),
                    opacity=0.7,
                    color=random.choice(colors)
                ))
        elif emotional_tone == EmotionalTone.TRIUMPH:
            # Radial burst from center
            motifs.append(MotifConfiguration(
                motif_type=MotifType.RADIAL_BURST,
                placement_x=0.5,
                placement_y=0.5,
                scale=2.5,
                rotation=0.0,
                opacity=0.4,
                color="#FFD700"
            ))
        
        return motifs
    
    def adjust_motif_density(
        self,
        motifs: List[MotifConfiguration],
        max_coverage: float = 0.7
    ) -> List[MotifConfiguration]:
        """Reduce motif density if too crowded"""
        if len(motifs) > 5:
            # Keep most prominent motifs
            motifs.sort(key=lambda m: m.scale * m.opacity, reverse=True)
            return motifs[:5]
        return motifs
    
    def create_motifs_for_drop(
        self,
        drop_series: DropSeries,
        color_palette: List[str] = None
    ) -> List[MotifConfiguration]:
        """Create motifs optimized for drop series"""
        if drop_series == DropSeries.STREET_REMIX:
            return self.create_geometric_motifs(count=3, color_palette=color_palette)
        elif drop_series == DropSeries.LEGENDS_SERIES:
            return self.create_organic_motifs(count=2, color_palette=color_palette)
        else:
            # Mix both
            geometric = self.create_geometric_motifs(count=2, color_palette=color_palette)
            organic = self.create_organic_motifs(count=1, color_palette=color_palette)
            return geometric + organic
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query motif design knowledge"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="motifs")
        return []
