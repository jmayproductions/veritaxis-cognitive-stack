"""
Retro Apparel Designer Agent

Generates 1990s athlete merchandise with neon/jewel/muted colorways
Implements Magic Johnson T-Shirt Co. creative generation logic
"""

from typing import List, Dict, Optional
import random
from ..schemas import (
    ApparelDesignRequest, VisualDesignOutput, ColorPalette, 
    TypographyConfig, MotifConfiguration, TextureTreatment,
    ColorwayCategory, MaterialType, DropSeries, EmotionalTone,
    MotifType, TextureType, TypographyStyle, OutputFormat,
    FuzzyLogicAdjustment, ConditionalRuleExecution
)
from ..processors import (
    FuzzyLogicProcessor, ConditionalRuleEngine,
    CulturalCallbackLibrary, MaterialConstraintValidator
)


class RetroApparelDesigner:
    """AI Agent for 1990s apparel/merchandise design generation"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
        self.fuzzy_logic = FuzzyLogicProcessor()
        self.rule_engine = ConditionalRuleEngine()
        self.callback_library = CulturalCallbackLibrary()
        self.validator = MaterialConstraintValidator()
        
        # 1990s colorway definitions
        self.colorways = self._initialize_colorways()
    
    def _initialize_colorways(self) -> Dict[ColorwayCategory, Dict]:
        """Initialize 1990s color palettes with hex codes"""
        return {
            ColorwayCategory.NEON_BRIGHTS: {
                "primary": ["#FF00FF", "#00FFFF", "#FF1493", "#32CD32", "#FFFF00"],
                "accent": ["#FF6B35", "#00FF00", "#FF00AA"],
                "weighting": 0.5
            },
            ColorwayCategory.METALLIC_JEWEL: {
                "primary": ["#FFD700", "#800080", "#008B8B", "#0000FF", "#FF0000"],
                "accent": ["#C0C0C0", "#CD7F32", "#4169E1"],
                "weighting": 0.3
            },
            ColorwayCategory.MUTED_RETRO: {
                "primary": ["#4682B4", "#D8A7B1", "#DAA520", "#6B8E23", "#F5F5DC"],
                "accent": ["#8B7355", "#BC8F8F", "#A9A9A9"],
                "weighting": 0.2
            }
        }
    
    def generate_design(self, request: ApparelDesignRequest) -> VisualDesignOutput:
        """
        Generate complete 1990s apparel design from request
        
        Process:
        1. Determine colorway based on drop series
        2. Apply conditional rules for texture, motifs, typography
        3. Use fuzzy logic for adjustments
        4. Integrate cultural callbacks
        5. Validate against material constraints
        """
        design_id = f"apparel_{request.athlete_name}_{request.drop_series.value}_{random.randint(1000, 9999)}"
        
        # Step 1: Determine colorway
        colorway_rule = self.rule_engine.evaluate_colorway_rule(
            request.drop_series,
            request.colorway_preference
        )
        colorway = self._select_colorway(request, colorway_rule)
        
        # Step 2: Apply fuzzy logic adjustments
        saturation_adj = self.fuzzy_logic.adjust_saturation(
            base_saturation=75.0,
            material=request.material_type,
            emotional_tone=request.emotional_tone
        )
        colorway.saturation_adjustment = saturation_adj.final_value - 75.0
        
        # Step 3: Generate typography
        typography_rule = self.rule_engine.evaluate_typography_rule(
            request.drop_series,
            request.cultural_callbacks[0] if request.cultural_callbacks else None
        )
        typography = self._create_typography(request, typography_rule)
        
        # Step 4: Generate motifs
        motif_rule = self.rule_engine.evaluate_motif_rule(
            request.drop_series,
            request.emotional_tone
        )
        motifs = self._create_motifs(request, motif_rule)
        
        # Step 5: Apply textures
        texture_rule = self.rule_engine.evaluate_texture_rule(
            request.drop_series,
            request.emotional_tone
        )
        textures = self._create_textures(request, texture_rule)
        
        # Step 6: Material constraints
        material_rule = self.rule_engine.evaluate_material_constraint_rule(
            request.material_type,
            len(colorway.primary_colors) + len(colorway.accent_colors)
        )
        material_constraints = self.validator.create_material_constraints(request.material_type)
        
        # Step 7: Validate design
        validation = self.validator.validate_design(
            colorway,
            request.material_type,
            motifs,
            request.output_formats[0].value
        )
        
        # Step 8: Collect all adjustments and rules
        fuzzy_adjustments = [saturation_adj]
        conditional_rules = [
            colorway_rule,
            typography_rule,
            motif_rule,
            texture_rule,
            material_rule
        ]
        
        # Step 9: Generate output file paths
        output_files = self._generate_output_paths(design_id, request.output_formats)
        
        return VisualDesignOutput(
            design_id=design_id,
            design_type="apparel",
            color_palette=colorway,
            typography=typography,
            motifs=motifs,
            textures=textures,
            material_constraints=material_constraints,
            fuzzy_adjustments=fuzzy_adjustments,
            conditional_rules=conditional_rules,
            validation=validation,
            output_files=output_files,
            style_confidence=0.92,
            metadata={
                "athlete": request.athlete_name,
                "drop_series": request.drop_series.value,
                "emotional_tone": request.emotional_tone.value,
                "cultural_callbacks": request.cultural_callbacks,
                "era": "1990s"
            }
        )
    
    def _select_colorway(
        self,
        request: ApparelDesignRequest,
        colorway_rule: ConditionalRuleExecution
    ) -> ColorPalette:
        """Select and create color palette based on conditional rules"""
        if request.colorway_preference:
            category = request.colorway_preference
        elif request.drop_series == DropSeries.STREET_REMIX:
            category = ColorwayCategory.NEON_BRIGHTS
        elif request.drop_series == DropSeries.LEGENDS_SERIES:
            category = ColorwayCategory.METALLIC_JEWEL
        else:
            category = ColorwayCategory.NEON_BRIGHTS
        
        colorway_data = self.colorways[category]
        
        # Limit colors based on material
        color_adj = self.fuzzy_logic.adjust_color_density(
            base_color_count=len(colorway_data["primary"]),
            material=request.material_type
        )
        
        max_colors = int(color_adj.final_value)
        selected_primary = colorway_data["primary"][:max_colors]
        selected_accent = colorway_data["accent"][:max(2, max_colors - 3)]
        
        return ColorPalette(
            primary_colors=selected_primary,
            accent_colors=selected_accent,
            category=category,
            max_colors=max_colors,
            saturation_adjustment=0.0,  # Will be adjusted by fuzzy logic
            contrast_ratio=0.85
        )
    
    def _create_typography(
        self,
        request: ApparelDesignRequest,
        typography_rule: ConditionalRuleExecution
    ) -> List[TypographyConfig]:
        """Generate typography configurations"""
        typography_list = []
        
        # Primary text: Athlete name or number
        if request.cultural_callbacks and "Space Jam" in request.cultural_callbacks:
            style = TypographyStyle.BOLD_SANS
            font = "Eurostile Extended"
            effects = {"chrome_effect": True}
        elif request.drop_series == DropSeries.LEGENDS_SERIES:
            style = TypographyStyle.BOLD_SANS
            font = "Impact"
            effects = {"drop_shadow": {"offset": 5, "blur": 2}}
        else:
            style = TypographyStyle.GRAFFITI_SCRIPT
            font = "Throwup Graffiti"
            effects = {"drop_shadow": {"offset": 5, "blur": 3}}
        
        # Scale adjustment
        scale_adj = self.fuzzy_logic.adjust_typography_scale(
            base_size=72,
            canvas_coverage=0.5
        )
        
        typography_list.append(TypographyConfig(
            style=style,
            font_name=font,
            size_range=(int(scale_adj.final_value * 0.8), int(scale_adj.final_value * 1.2)),
            drop_shadow=effects.get("drop_shadow"),
            chrome_effect=effects.get("chrome_effect", False),
            outline_width=3.0 if style == TypographyStyle.GRAFFITI_SCRIPT else 2.0,
            rotation_angle=random.uniform(-5, 5)
        ))
        
        return typography_list
    
    def _create_motifs(
        self,
        request: ApparelDesignRequest,
        motif_rule: ConditionalRuleExecution
    ) -> List[MotifConfiguration]:
        """Generate design motifs (zigzags, bursts, etc.)"""
        motifs = []
        
        # Determine motif types based on drop series
        if request.drop_series == DropSeries.STREET_REMIX:
            motif_types = [MotifType.GEOMETRIC, MotifType.MOTION_LINES]
        else:
            motif_types = [MotifType.ORGANIC, MotifType.RADIAL_BURST]
        
        for i, motif_type in enumerate(motif_types[:3]):  # Max 3 motifs
            # Fuzzy placement
            base_x = 0.3 + (i * 0.2)
            base_y = 0.4 + (i * 0.15)
            x_adj, y_adj = self.fuzzy_logic.adjust_placement(base_x, base_y)
            
            # Fuzzy rotation
            angle_adj = self.fuzzy_logic.adjust_motif_angle(0.0)
            
            # Select color from palette
            colorway = self.colorways[request.colorway_preference or ColorwayCategory.NEON_BRIGHTS]
            color = random.choice(colorway["primary"])
            
            motifs.append(MotifConfiguration(
                motif_type=motif_type,
                placement_x=x_adj.final_value,
                placement_y=y_adj.final_value,
                scale=random.uniform(0.8, 1.5),
                rotation=angle_adj.final_value,
                opacity=random.uniform(0.7, 1.0),
                color=color
            ))
        
        return motifs
    
    def _create_textures(
        self,
        request: ApparelDesignRequest,
        texture_rule: ConditionalRuleExecution
    ) -> List[TextureTreatment]:
        """Generate vintage texture treatments"""
        textures = []
        
        # Determine texture types based on drop series
        if request.drop_series == DropSeries.LEGENDS_SERIES:
            texture_types = [TextureType.HALFTONE, TextureType.CRACKED_INK]
        else:
            texture_types = [TextureType.VHS_GLITCH, TextureType.CHROME_EFFECT]
        
        for texture_type in texture_types[:2]:  # Max 2 textures
            opacity_adj = self.fuzzy_logic.adjust_texture_opacity(
                base_opacity=0.2,
                emotional_tone=request.emotional_tone
            )
            
            textures.append(TextureTreatment(
                texture_type=texture_type,
                opacity=opacity_adj.final_value,
                blend_mode="multiply" if "halftone" in texture_type.value else "overlay",
                coverage=random.uniform(0.3, 0.6),
                tint_color=None
            ))
        
        return textures
    
    def _generate_output_paths(
        self,
        design_id: str,
        formats: List[OutputFormat]
    ) -> Dict[OutputFormat, str]:
        """Generate output file paths for requested formats"""
        output_paths = {}
        
        for fmt in formats:
            if fmt == OutputFormat.CMYK_PRINT:
                output_paths[fmt] = f"output/{design_id}_print_cmyk_300dpi.pdf"
            elif fmt == OutputFormat.RGB_PREVIEW:
                output_paths[fmt] = f"output/{design_id}_preview_rgb_72dpi.jpg"
            elif fmt == OutputFormat.AR_FILTER:
                output_paths[fmt] = f"output/{design_id}_ar_filter.png"
            elif fmt == OutputFormat.NFT_METADATA:
                output_paths[fmt] = f"output/{design_id}_nft_metadata.json"
            elif fmt == OutputFormat.SVG_VECTOR:
                output_paths[fmt] = f"output/{design_id}_vector.svg"
        
        return output_paths
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query apparel design knowledge base"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="apparel")
        return []
