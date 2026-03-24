"""
Material Constraint Validator for Visual Design Intelligence

Validates designs against material-specific constraints (print-ready checks)
"""

from typing import List, Tuple
from ..schemas import (
    MaterialConstraints, MaterialType, DesignValidation,
    ColorPalette, MotifConfiguration, TypographyConfig
)


class MaterialConstraintValidator:
    """Validate designs against material and print constraints"""
    
    def __init__(self):
        self.material_specs = self._initialize_material_specs()
    
    def _initialize_material_specs(self) -> dict:
        """Material-specific printing specifications"""
        return {
            MaterialType.COTTON: {
                "max_colors": 6,
                "min_detail_mm": 2.0,
                "ink_absorption": 1.3,  # Cotton absorbs more ink
                "saturation_factor": 0.8,  # Softer colors
                "bleed_prevention": True,
                "recommended_dpi": 300,
                "color_separation": True
            },
            MaterialType.POLYBLEND: {
                "max_colors": 8,
                "min_detail_mm": 1.0,
                "ink_absorption": 0.8,  # Less absorption
                "saturation_factor": 1.2,  # Vibrant colors
                "bleed_prevention": True,
                "recommended_dpi": 300,
                "color_separation": True
            },
            MaterialType.SYNTHETIC: {
                "max_colors": 10,
                "min_detail_mm": 0.5,
                "ink_absorption": 0.6,  # Minimal absorption
                "saturation_factor": 1.5,  # Maximum vibrancy
                "bleed_prevention": False,
                "recommended_dpi": 600,
                "color_separation": False
            }
        }
    
    def validate_color_count(
        self,
        palette: ColorPalette,
        material: MaterialType
    ) -> Tuple[bool, List[str]]:
        """Validate color count against material limits"""
        issues = []
        specs = self.material_specs[material]
        max_allowed = specs["max_colors"]
        
        total_colors = len(palette.primary_colors) + len(palette.accent_colors)
        
        if total_colors > max_allowed:
            issues.append(
                f"Color count ({total_colors}) exceeds {material.value} maximum ({max_allowed}). "
                f"Reduce by {total_colors - max_allowed} colors."
            )
            return False, issues
        
        if total_colors < 4:
            issues.append(
                f"Color count ({total_colors}) below recommended minimum (4). "
                "Design may appear too simple."
            )
        
        return total_colors <= max_allowed, issues
    
    def validate_detail_size(
        self,
        motifs: List[MotifConfiguration],
        material: MaterialType,
        canvas_size_mm: Tuple[float, float] = (500, 700)  # Typical T-shirt print area
    ) -> Tuple[bool, List[str]]:
        """Validate motif detail sizes against material constraints"""
        issues = []
        warnings = []
        specs = self.material_specs[material]
        min_detail = specs["min_detail_mm"]
        
        for i, motif in enumerate(motifs):
            # Estimate motif size in mm
            estimated_width = canvas_size_mm[0] * motif.scale
            estimated_height = canvas_size_mm[1] * motif.scale
            
            min_dimension = min(estimated_width, estimated_height)
            
            if min_dimension < min_detail:
                issues.append(
                    f"Motif {i+1} ({motif.motif_type.value}) size ({min_dimension:.1f}mm) "
                    f"below {material.value} minimum ({min_detail}mm). "
                    f"Increase scale to at least {motif.scale * (min_detail / min_dimension):.2f}"
                )
            elif min_dimension < min_detail * 1.5:
                warnings.append(
                    f"Motif {i+1} ({motif.motif_type.value}) size ({min_dimension:.1f}mm) "
                    f"is close to minimum. Consider increasing scale for better print quality."
                )
        
        return len(issues) == 0, issues + warnings
    
    def validate_contrast_ratio(
        self,
        palette: ColorPalette,
        min_ratio: float = 0.8
    ) -> Tuple[bool, List[str]]:
        """Validate color contrast for legibility"""
        issues = []
        
        if palette.contrast_ratio < min_ratio:
            issues.append(
                f"Contrast ratio ({palette.contrast_ratio:.2f}) below minimum ({min_ratio}). "
                "Increase contrast between foreground and background elements."
            )
            return False, issues
        
        return True, []
    
    def validate_saturation(
        self,
        palette: ColorPalette,
        material: MaterialType
    ) -> Tuple[bool, List[str]]:
        """Validate saturation adjustment for material"""
        issues = []
        warnings = []
        specs = self.material_specs[material]
        expected_factor = specs["saturation_factor"]
        
        # Check if saturation is appropriate for material
        if material == MaterialType.COTTON and palette.saturation_adjustment > 10:
            warnings.append(
                f"High saturation (+{palette.saturation_adjustment}%) may not render well on cotton. "
                "Cotton absorbs ink, resulting in softer colors. Consider reducing saturation."
            )
        elif material == MaterialType.POLYBLEND and palette.saturation_adjustment < -10:
            warnings.append(
                f"Low saturation ({palette.saturation_adjustment}%) underutilizes polyblend vibrancy. "
                "Polyblend can hold bright colors well. Consider increasing saturation."
            )
        
        return True, warnings
    
    def validate_resolution(
        self,
        output_format: str,
        material: MaterialType
    ) -> Tuple[bool, List[str]]:
        """Validate output resolution for material"""
        issues = []
        specs = self.material_specs[material]
        required_dpi = specs["recommended_dpi"]
        
        if "cmyk" in output_format.lower() or "print" in output_format.lower():
            if "300dpi" not in output_format and required_dpi == 300:
                issues.append(
                    f"Print output for {material.value} requires {required_dpi} DPI. "
                    f"Ensure CMYK export is at minimum 300 DPI."
                )
        
        return len(issues) == 0, issues
    
    def validate_bleed_prevention(
        self,
        material: MaterialType,
        color_count: int
    ) -> Tuple[bool, List[str]]:
        """Validate bleed prevention for high color count designs"""
        warnings = []
        specs = self.material_specs[material]
        
        if specs["bleed_prevention"] and color_count > 6:
            warnings.append(
                f"{material.value} with {color_count} colors requires careful color separation "
                "to prevent ink bleeding. Ensure adequate spacing between color areas."
            )
        
        return True, warnings
    
    def create_material_constraints(
        self,
        material: MaterialType
    ) -> MaterialConstraints:
        """Create MaterialConstraints object from material specs"""
        specs = self.material_specs[material]
        
        return MaterialConstraints(
            material_type=material,
            max_colors=specs["max_colors"],
            min_detail_size_mm=specs["min_detail_mm"],
            ink_absorption_factor=specs["ink_absorption"],
            saturation_multiplier=specs["saturation_factor"],
            bleed_prevention=specs["bleed_prevention"]
        )
    
    def validate_design(
        self,
        palette: ColorPalette,
        material: MaterialType,
        motifs: List[MotifConfiguration],
        output_format: str
    ) -> DesignValidation:
        """
        Comprehensive design validation
        Returns DesignValidation with all checks
        """
        all_issues = []
        all_warnings = []
        
        # Color count validation
        color_valid, color_issues = self.validate_color_count(palette, material)
        all_issues.extend([i for i in color_issues if "exceeds" in i])
        all_warnings.extend([i for i in color_issues if "exceeds" not in i])
        
        # Detail size validation
        detail_valid, detail_issues = self.validate_detail_size(motifs, material)
        all_issues.extend([i for i in detail_issues if "below" in i and "close to" not in i])
        all_warnings.extend([i for i in detail_issues if "close to" in i])
        
        # Contrast validation
        contrast_valid, contrast_issues = self.validate_contrast_ratio(palette)
        all_issues.extend(contrast_issues)
        
        # Saturation validation
        sat_valid, sat_issues = self.validate_saturation(palette, material)
        all_warnings.extend(sat_issues)
        
        # Resolution validation
        res_valid, res_issues = self.validate_resolution(output_format, material)
        all_issues.extend(res_issues)
        
        # Bleed prevention
        bleed_valid, bleed_issues = self.validate_bleed_prevention(material, len(palette.primary_colors) + len(palette.accent_colors))
        all_warnings.extend(bleed_issues)
        
        return DesignValidation(
            material_constraints_met=color_valid and detail_valid,
            color_count_valid=color_valid,
            contrast_ratio_acceptable=contrast_valid,
            resolution_sufficient=res_valid,
            issues=all_issues,
            warnings=all_warnings
        )
