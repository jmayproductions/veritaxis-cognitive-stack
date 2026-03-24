"""
Game Cover Artist Agent

Creates retro game covers (Super Famicom, fantasy art styles)
Implements confidence-scored style schemas from STYLES1.md
"""

from typing import List, Dict, Optional
import random
from ..schemas import (
    GameCoverDesignRequest, VisualDesignOutput, ColorPalette,
    TypographyConfig, MotifConfiguration, TextureTreatment,
    StyleRule, GameCoverStyle, GameArtStyle, ColorwayCategory,
    OutputFormat, TypographyStyle, TextureType, MotifType,
    MaterialType, ConditionalRuleExecution
)
from ..processors import (
    ConditionalRuleEngine, MaterialConstraintValidator
)


class GameCoverArtistAgent:
    """AI Agent for retro game cover art generation"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
        self.rule_engine = ConditionalRuleEngine()
        self.validator = MaterialConstraintValidator()
        
        # Game art style definitions
        self.game_styles = self._initialize_game_styles()
    
    def _initialize_game_styles(self) -> Dict[GameArtStyle, GameCoverStyle]:
        """Initialize retro game art style schemas"""
        return {
            GameArtStyle.SUPER_FAMICOM: GameCoverStyle(
                style_name=GameArtStyle.SUPER_FAMICOM,
                rules=[
                    StyleRule(
                        rule_id="sf_101",
                        description="Apply flat shading with 1px black outlines, no anti-aliasing",
                        logic_type="rendering-style",
                        confidence_threshold=0.92,
                        parameters={"outline_width": 1, "shading": "flat", "anti_alias": False}
                    ),
                    StyleRule(
                        rule_id="sf_102",
                        description="Use 16-32 color palette with bold primaries and high contrast",
                        logic_type="palette-constraint",
                        confidence_threshold=0.96,
                        parameters={"min_colors": 16, "max_colors": 32, "contrast": "high"}
                    ),
                    StyleRule(
                        rule_id="sf_103",
                        description="4:3 aspect ratio with central character focus",
                        logic_type="composition-grid",
                        confidence_threshold=0.93,
                        parameters={"aspect_ratio": "4:3", "focal_point": "center"}
                    ),
                    StyleRule(
                        rule_id="sf_104",
                        description="Bold, angular typography with blocky letterforms",
                        logic_type="typographic-emphasis",
                        confidence_threshold=0.94,
                        parameters={"style": "bold_angular", "hand_drawn": True}
                    )
                ],
                color_limit=32,
                aspect_ratio="4:3",
                rendering_mode="flat_shading",
                fail_safes=[
                    "If color count exceeds 32, quantize to nearest palette",
                    "If typography blends in, add black outline",
                    "If composition feels flat, add subtle gradients within color limit"
                ]
            ),
            
            GameArtStyle.EVANGELION_MECHA: GameCoverStyle(
                style_name=GameArtStyle.EVANGELION_MECHA,
                rules=[
                    StyleRule(
                        rule_id="eva_201",
                        description="Emphasize angular mecha armor with 45° angles and glowing highlights",
                        logic_type="mecha-emphasis",
                        confidence_threshold=0.97,
                        parameters={"armor_angles": 45, "glow_eyes": True, "angular_plates": True}
                    ),
                    StyleRule(
                        rule_id="eva_202",
                        description="Dynamic character pose tilted 20-30° with intense expression",
                        logic_type="pose-exaggeration",
                        confidence_threshold=0.95,
                        parameters={"tilt_range": (20, 30), "expression": "intense"}
                    ),
                    StyleRule(
                        rule_id="eva_203",
                        description="Dark color blocks (red, black) with neon green accents",
                        logic_type="palette-constraint",
                        confidence_threshold=0.96,
                        parameters={"primaries": ["#FF0000", "#000000"], "accents": ["#00FF00"]}
                    ),
                    StyleRule(
                        rule_id="eva_204",
                        description="Radial light effects from central mecha",
                        logic_type="environmental-context",
                        confidence_threshold=0.95,
                        parameters={"lighting": "radial", "source": "center"}
                    )
                ],
                color_limit=24,
                aspect_ratio="4:3",
                rendering_mode="flat_shading",
                fail_safes=[
                    "If mecha lacks impact, increase armor detail or add glowing highlights",
                    "If pose feels static, adjust angles or add motion lines"
                ]
            ),
            
            GameArtStyle.BORIS_VALLEJO: GameCoverStyle(
                style_name=GameArtStyle.BORIS_VALLEJO,
                rules=[
                    StyleRule(
                        rule_id="bv_301",
                        description="Heroic muscular figure in triumphant pose over defeated foe",
                        logic_type="heroic-composition",
                        confidence_threshold=0.98,
                        parameters={"muscle_definition": "high", "pose": "triumphant"}
                    ),
                    StyleRule(
                        rule_id="bv_302",
                        description="Incorporate mythical elements (dragon wings, magical effects)",
                        logic_type="mythical-integration",
                        confidence_threshold=0.96,
                        parameters={"elements": ["dragon", "magic", "fantasy_creatures"]}
                    ),
                    StyleRule(
                        rule_id="bv_303",
                        description="Rich warm palette: golden tones, deep purples, fiery accents",
                        logic_type="palette-richness",
                        confidence_threshold=0.97,
                        parameters={"golden": "#FFD700", "purple": "#4B0082", "fire": "#FF4500"}
                    ),
                    StyleRule(
                        rule_id="bv_304",
                        description="Dramatic lighting with strong contrasts and central light source",
                        logic_type="lighting-dramatization",
                        confidence_threshold=0.95,
                        parameters={"contrast": "strong", "light_source": "central"}
                    ),
                    StyleRule(
                        rule_id="bv_305",
                        description="Smooth gradients and fine detail on armor/muscles",
                        logic_type="detail-precision",
                        confidence_threshold=0.93,
                        parameters={"gradients": "smooth", "detail_level": "high"}
                    )
                ],
                color_limit=256,  # Fantasy art can use more colors
                aspect_ratio="3:4",
                rendering_mode="smooth_gradient",
                fail_safes=[
                    "If pose lacks triumph, adjust figure stance or exaggerate muscles",
                    "If lighting is flat, reposition light source or deepen shadows"
                ]
            ),
            
            GameArtStyle.COCONUTS_STYLE: GameCoverStyle(
                style_name=GameArtStyle.COCONUTS_STYLE,
                rules=[
                    StyleRule(
                        rule_id="cc_101",
                        description="Exaggerate character pose: extend limbs 20-30%, tilt torso 15-30°",
                        logic_type="pose-exaggeration",
                        confidence_threshold=0.97,
                        parameters={"limb_extension": (0.2, 0.3), "torso_tilt": (15, 30)}
                    ),
                    StyleRule(
                        rule_id="cc_102",
                        description="Cartoon stylization with oversized features and expressions",
                        logic_type="cartoon-stylization",
                        confidence_threshold=0.91,
                        parameters={"feature_scale": 1.3, "expression": "exaggerated"}
                    ),
                    StyleRule(
                        rule_id="cc_103",
                        description="Destructible environment with explosive action",
                        logic_type="environmental-context",
                        confidence_threshold=0.95,
                        parameters={"destructible": True, "action_level": "high"}
                    ),
                    StyleRule(
                        rule_id="cc_104",
                        description="Bold primary colors with high saturation",
                        logic_type="palette-constraint",
                        confidence_threshold=0.96,
                        parameters={"colors": 16, "saturation": "high"}
                    )
                ],
                color_limit=16,
                aspect_ratio="4:3",
                rendering_mode="flat_shading",
                fail_safes=[
                    "If dynamism lacks, exaggerate angles further",
                    "If background feels flat, add more destruction elements"
                ]
            )
        }
    
    def generate_design(self, request: GameCoverDesignRequest) -> VisualDesignOutput:
        """
        Generate retro game cover art from request
        
        Process:
        1. Load style schema for requested art style
        2. Apply style rules with confidence thresholds
        3. Generate color palette based on style constraints
        4. Create typography matching era aesthetic
        5. Calculate overall style confidence
        """
        design_id = f"gamecover_{request.game_title.replace(' ', '_')}_{request.art_style.value}_{random.randint(1000, 9999)}"
        
        # Step 1: Get style schema
        style_schema = self.game_styles[request.art_style]
        
        # Step 2: Evaluate style-specific rules
        style_rule = self.rule_engine.evaluate_game_art_style_rule(
            request.art_style,
            request.character_pose
        )
        
        # Step 3: Generate color palette
        colorway = self._create_game_art_palette(request, style_schema)
        
        # Step 4: Generate typography
        typography = self._create_game_typography(request, style_schema)
        
        # Step 5: Generate motifs (character placement, effects)
        motifs = self._create_game_motifs(request, style_schema)
        
        # Step 6: Apply textures (if 16-bit style)
        textures = self._create_game_textures(request, style_schema)
        
        # Step 7: Material constraints (digital output)
        material_constraints = self.validator.create_material_constraints(MaterialType.SYNTHETIC)
        
        # Step 8: Validate design
        validation = self.validator.validate_design(
            colorway,
            MaterialType.SYNTHETIC,
            motifs,
            request.output_formats[0].value
        )
        
        # Step 9: Calculate style confidence
        style_confidence = self._calculate_style_confidence(style_schema)
        
        # Step 10: Generate output files
        output_files = self._generate_output_paths(design_id, request.output_formats)
        
        return VisualDesignOutput(
            design_id=design_id,
            design_type="game_cover",
            color_palette=colorway,
            typography=typography,
            motifs=motifs,
            textures=textures,
            material_constraints=material_constraints,
            fuzzy_adjustments=[],
            conditional_rules=[style_rule],
            validation=validation,
            output_files=output_files,
            style_confidence=style_confidence,
            metadata={
                "game_title": request.game_title,
                "art_style": request.art_style.value,
                "character_pose": request.character_pose,
                "style_rules_applied": [rule.rule_id for rule in style_schema.rules],
                "era": "1990s_retro_gaming"
            }
        )
    
    def _create_game_art_palette(
        self,
        request: GameCoverDesignRequest,
        style_schema: GameCoverStyle
    ) -> ColorPalette:
        """Create color palette based on game art style"""
        color_limit = style_schema.color_limit
        
        if request.art_style == GameArtStyle.SUPER_FAMICOM:
            category = ColorwayCategory.NEON_BRIGHTS
            primaries = ["#FF0000", "#0000FF", "#FFFF00", "#00FF00", "#FF00FF"]
            accents = ["#FFFFFF", "#000000", "#808080"]
        elif request.art_style == GameArtStyle.EVANGELION_MECHA:
            category = ColorwayCategory.METALLIC_JEWEL
            primaries = ["#FF0000", "#000000", "#00FF00", "#800080"]
            accents = ["#FFFFFF", "#C0C0C0"]
        elif request.art_style == GameArtStyle.BORIS_VALLEJO:
            category = ColorwayCategory.METALLIC_JEWEL
            primaries = ["#FFD700", "#4B0082", "#FF4500", "#8B4513"]
            accents = ["#CD7F32", "#4169E1", "#DC143C"]
        else:  # COCONUTS_STYLE
            category = ColorwayCategory.NEON_BRIGHTS
            primaries = ["#FF6B35", "#004E98", "#FFD700", "#00FF00"]
            accents = ["#FFFFFF", "#000000"]
        
        # Limit to style constraint
        primaries = primaries[:min(len(primaries), color_limit - 3)]
        accents = accents[:3]
        
        return ColorPalette(
            primary_colors=primaries,
            accent_colors=accents,
            category=category,
            max_colors=color_limit,
            saturation_adjustment=20.0 if "NEON" in category.value.upper() else 0.0,
            contrast_ratio=0.9
        )
    
    def _create_game_typography(
        self,
        request: GameCoverDesignRequest,
        style_schema: GameCoverStyle
    ) -> List[TypographyConfig]:
        """Generate game cover typography"""
        typography_list = []
        
        if request.art_style == GameArtStyle.SUPER_FAMICOM:
            style = TypographyStyle.ANGULAR_BLOCKY
            font = "Bold Angular Condensed"
        elif request.art_style == GameArtStyle.EVANGELION_MECHA:
            style = TypographyStyle.ANGULAR_BLOCKY
            font = "Futuristic Angular"
        elif request.art_style == GameArtStyle.BORIS_VALLEJO:
            style = TypographyStyle.CHROME_3D
            font = "Medieval Bold"
        else:
            style = TypographyStyle.BOLD_SANS
            font = "Bold Cartoon"
        
        typography_list.append(TypographyConfig(
            style=style,
            font_name=font,
            size_range=(48, 96),
            drop_shadow={"offset": 3, "blur": 1} if style != TypographyStyle.CHROME_3D else None,
            chrome_effect=style == TypographyStyle.CHROME_3D,
            outline_width=2.0,
            rotation_angle=0.0
        ))
        
        return typography_list
    
    def _create_game_motifs(
        self,
        request: GameCoverDesignRequest,
        style_schema: GameCoverStyle
    ) -> List[MotifConfiguration]:
        """Generate game-specific motifs"""
        motifs = []
        
        # Central character placement
        motifs.append(MotifConfiguration(
            motif_type=MotifType.RADIAL_BURST if request.art_style in [GameArtStyle.EVANGELION_MECHA, GameArtStyle.BORIS_VALLEJO] else MotifType.GEOMETRIC,
            placement_x=0.5,
            placement_y=0.5,
            scale=2.0,
            rotation=0.0,
            opacity=0.3,
            color="#FFD700"
        ))
        
        # Add motion lines for dynamic styles
        if request.art_style in [GameArtStyle.COCONUTS_STYLE, GameArtStyle.SUPER_FAMICOM]:
            motifs.append(MotifConfiguration(
                motif_type=MotifType.MOTION_LINES,
                placement_x=0.7,
                placement_y=0.4,
                scale=1.5,
                rotation=45.0,
                opacity=0.8,
                color="#FFFFFF"
            ))
        
        return motifs
    
    def _create_game_textures(
        self,
        request: GameCoverDesignRequest,
        style_schema: GameCoverStyle
    ) -> List[TextureTreatment]:
        """Generate game-specific textures"""
        textures = []
        
        # 16-bit styles get pixel-perfect textures
        if style_schema.rendering_mode == "flat_shading":
            textures.append(TextureTreatment(
                texture_type=TextureType.PHOTOCOPY_NOISE,
                opacity=0.1,
                blend_mode="overlay",
                coverage=1.0,
                tint_color=None
            ))
        
        return textures
    
    def _calculate_style_confidence(self, style_schema: GameCoverStyle) -> float:
        """Calculate overall style confidence from rules"""
        if not style_schema.rules:
            return 0.85
        
        total_confidence = sum(rule.confidence_threshold for rule in style_schema.rules)
        return total_confidence / len(style_schema.rules)
    
    def _generate_output_paths(
        self,
        design_id: str,
        formats: List[OutputFormat]
    ) -> Dict[OutputFormat, str]:
        """Generate output file paths"""
        output_paths = {}
        
        for fmt in formats:
            if fmt == OutputFormat.RGB_PREVIEW:
                output_paths[fmt] = f"output/{design_id}_cover_rgb_72dpi.jpg"
            elif fmt == OutputFormat.CMYK_PRINT:
                output_paths[fmt] = f"output/{design_id}_cover_cmyk_300dpi.pdf"
            elif fmt == OutputFormat.SVG_VECTOR:
                output_paths[fmt] = f"output/{design_id}_cover_vector.svg"
        
        return output_paths
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query game art style knowledge base"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="game_art")
        return []
