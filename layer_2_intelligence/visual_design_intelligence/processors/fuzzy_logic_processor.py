"""
Fuzzy Logic Processor for Visual Design Intelligence

Handles ±10-20% adjustments for saturation, placement, motif angles, etc.
"""

from typing import Dict, Any, Tuple, Optional
import random
from ..schemas import FuzzyLogicAdjustment, MaterialType, EmotionalTone


class FuzzyLogicProcessor:
    """Process fuzzy logic adjustments for design parameters"""
    
    def __init__(self):
        self.adjustment_history = []
    
    def adjust_saturation(
        self,
        base_saturation: float,
        material: MaterialType,
        emotional_tone: EmotionalTone,
        adjustment_range: float = 20.0
    ) -> FuzzyLogicAdjustment:
        """
        Adjust color saturation based on material and emotion
        
        Args:
            base_saturation: Base saturation value (0-100)
            material: Material type (cotton reduces, polyblend increases)
            emotional_tone: Emotional context (intensity increases, nostalgia reduces)
            adjustment_range: Max adjustment percentage (+/-)
        """
        adjustment = 0.0
        reasons = []
        
        # Material-based adjustment
        if material == MaterialType.COTTON:
            adjustment -= adjustment_range * 0.5  # -10% for cotton
            reasons.append("cotton absorbs ink (reduce saturation)")
        elif material == MaterialType.POLYBLEND:
            adjustment += adjustment_range * 0.5  # +10% for polyblend
            reasons.append("polyblend holds vibrant colors (increase saturation)")
        
        # Emotion-based adjustment
        if emotional_tone == EmotionalTone.INTENSITY:
            adjustment += adjustment_range * 0.3  # +6% for intensity
            reasons.append("intensity emotion (boost saturation)")
        elif emotional_tone == EmotionalTone.NOSTALGIA:
            adjustment -= adjustment_range * 0.3  # -6% for nostalgia
            reasons.append("nostalgia emotion (soften saturation)")
        
        # Add slight randomness for organic feel
        fuzz = random.uniform(-adjustment_range * 0.1, adjustment_range * 0.1)
        adjustment += fuzz
        
        final_saturation = max(0, min(100, base_saturation + adjustment))
        
        return FuzzyLogicAdjustment(
            parameter="saturation",
            base_value=base_saturation,
            adjustment_range=(-adjustment_range, adjustment_range),
            final_value=final_saturation,
            reason="; ".join(reasons)
        )
    
    def adjust_placement(
        self,
        base_x: float,
        base_y: float,
        shirt_size: Optional[str] = None,
        adjustment_range: float = 0.1
    ) -> Tuple[FuzzyLogicAdjustment, FuzzyLogicAdjustment]:
        """
        Adjust element placement by ±10% based on context
        
        Args:
            base_x: Base X position (0-1 normalized)
            base_y: Base Y position (0-1 normalized)
            shirt_size: Shirt size (S/M/L/XL) for scaling
            adjustment_range: Max adjustment (0.1 = ±10%)
        """
        reasons = []
        x_adjust = 0.0
        y_adjust = 0.0
        
        if shirt_size:
            # Larger shirts need more centered placement
            size_factors = {"S": 0.05, "M": 0.0, "L": -0.03, "XL": -0.05}
            x_adjust = size_factors.get(shirt_size, 0.0)
            reasons.append(f"size {shirt_size} adjustment")
        
        # Organic randomness
        x_fuzz = random.uniform(-adjustment_range, adjustment_range)
        y_fuzz = random.uniform(-adjustment_range, adjustment_range)
        
        x_adjust += x_fuzz
        y_adjust += y_fuzz
        
        final_x = max(0.0, min(1.0, base_x + x_adjust))
        final_y = max(0.0, min(1.0, base_y + y_adjust))
        
        x_adjustment = FuzzyLogicAdjustment(
            parameter="placement_x",
            base_value=base_x,
            adjustment_range=(-adjustment_range, adjustment_range),
            final_value=final_x,
            reason="organic placement variation" + (f"; {reasons[0]}" if reasons else "")
        )
        
        y_adjustment = FuzzyLogicAdjustment(
            parameter="placement_y",
            base_value=base_y,
            adjustment_range=(-adjustment_range, adjustment_range),
            final_value=final_y,
            reason="organic placement variation" + (f"; {reasons[0]}" if reasons else "")
        )
        
        return x_adjustment, y_adjustment
    
    def adjust_motif_angle(
        self,
        base_angle: float,
        adjustment_range: float = 20.0
    ) -> FuzzyLogicAdjustment:
        """
        Randomize motif angle by ±20° for 1990s asymmetry
        
        Args:
            base_angle: Base rotation angle in degrees
            adjustment_range: Max adjustment in degrees
        """
        fuzz = random.uniform(-adjustment_range, adjustment_range)
        final_angle = (base_angle + fuzz) % 360
        
        return FuzzyLogicAdjustment(
            parameter="motif_rotation",
            base_value=base_angle,
            adjustment_range=(-adjustment_range, adjustment_range),
            final_value=final_angle,
            reason="1990s asymmetric design aesthetic"
        )
    
    def adjust_texture_opacity(
        self,
        base_opacity: float,
        emotional_tone: EmotionalTone,
        coverage_density: float = 0.5,
        adjustment_range: float = 0.2
    ) -> FuzzyLogicAdjustment:
        """
        Adjust texture opacity (10-30%) based on emotional tone
        
        Args:
            base_opacity: Base opacity (0-1)
            emotional_tone: Emotional context
            coverage_density: How much of canvas is covered (0-1)
            adjustment_range: Max adjustment
        """
        adjustment = 0.0
        reasons = []
        
        # Emotion-based
        if emotional_tone == EmotionalTone.INTENSITY:
            adjustment += adjustment_range * 0.5  # More visible for intensity
            reasons.append("intensity emotion (increase texture)")
        elif emotional_tone == EmotionalTone.NOSTALGIA:
            adjustment -= adjustment_range * 0.5  # Subtle for nostalgia
            reasons.append("nostalgia emotion (subtle texture)")
        
        # Coverage-based (reduce if too crowded)
        if coverage_density > 0.7:
            adjustment -= adjustment_range * 0.3
            reasons.append("high coverage (reduce texture)")
        
        final_opacity = max(0.1, min(0.3, base_opacity + adjustment))
        
        return FuzzyLogicAdjustment(
            parameter="texture_opacity",
            base_value=base_opacity,
            adjustment_range=(-adjustment_range, adjustment_range),
            final_value=final_opacity,
            reason="; ".join(reasons)
        )
    
    def adjust_color_density(
        self,
        base_color_count: int,
        material: MaterialType,
        max_allowed: int = 32
    ) -> FuzzyLogicAdjustment:
        """
        Adjust color count based on material constraints
        
        Args:
            base_color_count: Desired color count
            material: Material type (cotton max 6, polyblend max 8)
            max_allowed: Absolute maximum
        """
        material_limits = {
            MaterialType.COTTON: 6,
            MaterialType.POLYBLEND: 8,
            MaterialType.SYNTHETIC: 10
        }
        
        material_max = material_limits.get(material, 8)
        final_count = min(base_color_count, material_max, max_allowed)
        
        return FuzzyLogicAdjustment(
            parameter="color_count",
            base_value=float(base_color_count),
            adjustment_range=(4.0, float(max_allowed)),
            final_value=float(final_count),
            reason=f"{material.value} material constraint (max {material_max})"
        )
    
    def adjust_typography_scale(
        self,
        base_size: int,
        canvas_coverage: float,
        adjustment_range: float = 0.25
    ) -> FuzzyLogicAdjustment:
        """
        Adjust typography size (10-25% of canvas) based on design density
        
        Args:
            base_size: Base font size in points
            canvas_coverage: How much canvas is filled (0-1)
            adjustment_range: Max adjustment factor
        """
        adjustment = 0.0
        reasons = []
        
        # Reduce size if canvas is crowded
        if canvas_coverage > 0.7:
            adjustment -= adjustment_range * 0.8
            reasons.append("high canvas coverage (reduce text)")
        elif canvas_coverage < 0.3:
            adjustment += adjustment_range * 0.5
            reasons.append("low canvas coverage (increase text prominence)")
        
        final_size = int(base_size * (1 + adjustment))
        final_size = max(12, min(120, final_size))  # Reasonable bounds
        
        return FuzzyLogicAdjustment(
            parameter="typography_size",
            base_value=float(base_size),
            adjustment_range=(-adjustment_range, adjustment_range),
            final_value=float(final_size),
            reason="; ".join(reasons) if reasons else "optimal text scale"
        )
    
    def get_adjustment_history(self) -> list:
        """Return all adjustments made"""
        return self.adjustment_history
    
    def reset_history(self):
        """Clear adjustment history"""
        self.adjustment_history = []
