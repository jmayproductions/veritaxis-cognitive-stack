"""
Conditional Rule Engine for Visual Design Intelligence

Processes IF/THEN/ELSE logic for material, drop series, contexts, etc.
"""

from typing import Dict, Any, List, Optional
from ..schemas import (
    ConditionalRuleExecution, MaterialType, DropSeries, 
    EmotionalTone, ColorwayCategory, GameArtStyle
)


class ConditionalRuleEngine:
    """Execute conditional design rules based on context"""
    
    def __init__(self):
        self.execution_log = []
    
    def evaluate_colorway_rule(
        self,
        drop_series: DropSeries,
        default_category: Optional[ColorwayCategory] = None
    ) -> ConditionalRuleExecution:
        """
        IF drop = Street Remix Pack, THEN prioritize neon/primary brights (70%)
        ELSE IF drop = Legends Series, THEN prioritize metallic/jewel tones (50%)
        """
        condition = f"drop_series == {drop_series.value}"
        
        if drop_series == DropSeries.STREET_REMIX:
            action = "Apply neon_brights colorway (70% probability)"
            selected_category = ColorwayCategory.NEON_BRIGHTS
            evaluated = True
        elif drop_series == DropSeries.LEGENDS_SERIES:
            action = "Apply metallic_jewel colorway (50% probability)"
            selected_category = ColorwayCategory.METALLIC_JEWEL
            evaluated = True
        elif drop_series == DropSeries.SPACE_JAM_TRIBUTE:
            action = "Apply neon_brights for Space Jam theme"
            selected_category = ColorwayCategory.NEON_BRIGHTS
            evaluated = True
        elif drop_series == DropSeries.DREAM_TEAM_92:
            action = "Apply metallic_jewel for Olympic Dream Team"
            selected_category = ColorwayCategory.METALLIC_JEWEL
            evaluated = True
        else:
            action = f"Fallback to default colorway: {default_category}"
            selected_category = default_category or ColorwayCategory.NEON_BRIGHTS
            evaluated = False
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=not evaluated
        )
        
        self.execution_log.append(execution)
        return execution
    
    def evaluate_texture_rule(
        self,
        drop_series: DropSeries,
        emotional_tone: EmotionalTone
    ) -> ConditionalRuleExecution:
        """
        IF drop = Legends Series, THEN use analog textures (60% halftone, 30% cracked ink)
        ELSE IF drop = Street Remix, THEN use digital textures (50% VHS, 30% pixelated)
        """
        condition = f"drop_series == {drop_series.value}, emotional_tone == {emotional_tone.value}"
        
        if drop_series == DropSeries.LEGENDS_SERIES or emotional_tone == EmotionalTone.NOSTALGIA:
            action = "Apply analog textures: halftone_dots (60%), cracked_ink (30%), photocopy_noise (10%)"
            texture_types = ["halftone_dots", "cracked_ink", "photocopy_noise"]
            evaluated = True
        elif drop_series == DropSeries.STREET_REMIX or emotional_tone == EmotionalTone.INTENSITY:
            action = "Apply digital textures: vhs_glitch (50%), pixelated_noise (30%), chrome_effect (20%)"
            texture_types = ["vhs_glitch", "pixelated_noise", "chrome_effect"]
            evaluated = True
        else:
            action = "Fallback: mixed analog/digital textures"
            texture_types = ["halftone_dots", "vhs_glitch"]
            evaluated = False
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=not evaluated
        )
        
        self.execution_log.append(execution)
        return execution
    
    def evaluate_motif_rule(
        self,
        drop_series: DropSeries,
        emotional_tone: EmotionalTone
    ) -> ConditionalRuleExecution:
        """
        IF drop = Street Remix, THEN prioritize geometric motifs (zigzags, 60%)
        ELSE IF drop = Legends Series, THEN prioritize organic motifs (ink drips, 50%)
        """
        condition = f"drop_series == {drop_series.value}"
        
        if drop_series == DropSeries.STREET_REMIX:
            action = "Geometric motifs: zigzags (60%), chevrons (20%), lightning_bolts (20%)"
            motif_weights = {"geometric": 0.6, "organic": 0.4}
            evaluated = True
        elif drop_series == DropSeries.LEGENDS_SERIES:
            action = "Organic motifs: ink_drips (50%), paint_splatters (30%), radial_bursts (20%)"
            motif_weights = {"organic": 0.5, "geometric": 0.5}
            evaluated = True
        else:
            action = "Fallback: balanced geometric and organic mix"
            motif_weights = {"geometric": 0.5, "organic": 0.5}
            evaluated = False
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=not evaluated
        )
        
        self.execution_log.append(execution)
        return execution
    
    def evaluate_typography_rule(
        self,
        drop_series: DropSeries,
        cultural_callback: Optional[str] = None
    ) -> ConditionalRuleExecution:
        """
        IF context = Space Jam, THEN apply pixelated gradient effect
        ELSE IF context = Dream Team, THEN add metallic gold outline
        """
        condition = f"cultural_callback == {cultural_callback}"
        
        if cultural_callback == "Space Jam":
            action = "Apply pixelated gradient effect, use Eurostile font, neon colors"
            typography_effects = ["pixelated_gradient", "neon_glow"]
            evaluated = True
        elif cultural_callback == "Dream Team":
            action = "Add metallic gold outline, use Impact font, patriotic colors"
            typography_effects = ["metallic_outline", "gold_chrome"]
            evaluated = True
        elif cultural_callback == "Showtime Lakers":
            action = "Use graffiti script, purple/gold palette, Hollywood theme"
            typography_effects = ["graffiti_style", "drop_shadow"]
            evaluated = True
        else:
            action = f"Fallback: bold sans-serif with drop shadow for {drop_series.value}"
            typography_effects = ["drop_shadow"]
            evaluated = False
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=not evaluated
        )
        
        self.execution_log.append(execution)
        return execution
    
    def evaluate_material_constraint_rule(
        self,
        material: MaterialType,
        base_color_count: int
    ) -> ConditionalRuleExecution:
        """
        IF material = cotton, THEN max 6 colors, reduce saturation
        ELSE IF material = polyblend, THEN max 8 colors, increase vibrancy
        """
        condition = f"material_type == {material.value}"
        
        if material == MaterialType.COTTON:
            action = "Cotton constraints: max 6 colors, muted/jewel tones, min 2mm details"
            max_colors = 6
            saturation_factor = 0.8
            evaluated = True
        elif material == MaterialType.POLYBLEND:
            action = "Polyblend constraints: max 8 colors, neon/metallic tones, min 1mm details"
            max_colors = 8
            saturation_factor = 1.2
            evaluated = True
        else:
            action = "Synthetic constraints: max 10 colors, vibrant tones, min 1mm details"
            max_colors = 10
            saturation_factor = 1.0
            evaluated = True
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=False
        )
        
        self.execution_log.append(execution)
        return execution
    
    def evaluate_game_art_style_rule(
        self,
        art_style: GameArtStyle,
        character_type: str
    ) -> ConditionalRuleExecution:
        """
        IF style = Evangelion, THEN apply mecha emphasis with angular armor
        ELSE IF style = Boris Vallejo, THEN heroic muscular pose with mythical elements
        """
        condition = f"art_style == {art_style.value}, character_type == {character_type}"
        
        if art_style == GameArtStyle.EVANGELION_MECHA:
            action = "Apply mecha design: angular armor (45°), glowing eyes, 16-32 colors, flat shading"
            style_rules = ["mecha-emphasis", "angular-armor", "glowing-highlights"]
            evaluated = True
        elif art_style == GameArtStyle.BORIS_VALLEJO:
            action = "Apply fantasy art: heroic pose, mythical elements, rich gradients, dramatic lighting"
            style_rules = ["heroic-composition", "mythical-integration", "palette-richness"]
            evaluated = True
        elif art_style == GameArtStyle.COCONUTS_STYLE:
            action = "Apply cartoon style: pose exaggeration (20-30%), bold colors, minimal anti-aliasing"
            style_rules = ["pose-exaggeration", "cartoon-stylization", "palette-constraint"]
            evaluated = True
        elif art_style == GameArtStyle.SUPER_FAMICOM:
            action = "Apply 16-bit aesthetic: flat shading, 1px outlines, 16-32 colors, 4:3 ratio"
            style_rules = ["rendering-style", "composition-grid", "palette-constraint"]
            evaluated = True
        else:
            action = "Fallback: generic retro game style with bold outlines"
            style_rules = ["generic-retro"]
            evaluated = False
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=not evaluated
        )
        
        self.execution_log.append(execution)
        return execution
    
    def evaluate_emotion_visual_rule(
        self,
        emotional_tone: EmotionalTone
    ) -> ConditionalRuleExecution:
        """
        IF emotion = power, THEN large-scale imagery, chrome effects, metallic tones
        ELSE IF emotion = nostalgia, THEN muted colors, vintage textures, soft edges
        """
        condition = f"emotional_tone == {emotional_tone.value}"
        
        emotion_mappings = {
            EmotionalTone.POWER: {
                "action": "Power visual: large-scale athlete, bold zigzags, chrome effects, metallic/jewel tones",
                "evaluated": True
            },
            EmotionalTone.NOSTALGIA: {
                "action": "Nostalgia visual: muted retro colors, halftone textures, soft edges, vintage typography",
                "evaluated": True
            },
            EmotionalTone.INTENSITY: {
                "action": "Intensity visual: neon brights, VHS glitches, motion lines, high saturation",
                "evaluated": True
            },
            EmotionalTone.PLAYFULNESS: {
                "action": "Playful visual: mixed bright colors, cartoon stylization, geometric patterns",
                "evaluated": True
            },
            EmotionalTone.TRIUMPH: {
                "action": "Triumph visual: heroic pose, gold accents, radial bursts, dramatic lighting",
                "evaluated": True
            }
        }
        
        mapping = emotion_mappings.get(emotional_tone)
        if mapping:
            action = mapping["action"]
            evaluated = mapping["evaluated"]
        else:
            action = "Fallback: neutral balanced aesthetic"
            evaluated = False
        
        execution = ConditionalRuleExecution(
            condition=condition,
            evaluated=evaluated,
            action_taken=action,
            fallback_triggered=not evaluated
        )
        
        self.execution_log.append(execution)
        return execution
    
    def get_execution_log(self) -> List[ConditionalRuleExecution]:
        """Return all conditional rule executions"""
        return self.execution_log
    
    def reset_log(self):
        """Clear execution log"""
        self.execution_log = []
