"""
Style Confidence Scorer Agent

Fuzzy logic evaluation with 0.91-0.98 confidence thresholds
"""

from typing import List, Dict
from ..schemas import (
    StyleConfidenceScore, StyleRule, VisualDesignOutput,
    GameCoverStyle, GameArtStyle
)


class StyleConfidenceScorer:
    """AI Agent for evaluating design style confidence"""
    
    def __init__(self, knowledge_base=None):
        self.knowledge_base = knowledge_base
    
    def score_design(self, design: VisualDesignOutput) -> StyleConfidenceScore:
        """Calculate overall style confidence for design"""
        rule_scores = []
        weak_areas = []
        recommendations = []
        
        # Base confidence from design
        base_confidence = design.style_confidence
        
        # Evaluate color palette adherence
        color_score = self._evaluate_color_palette(design)
        rule_scores.append({"color_palette": color_score})
        if color_score < 0.85:
            weak_areas.append("Color palette coherence")
            recommendations.append("Consider reducing color count or increasing contrast")
        
        # Evaluate typography consistency
        typo_score = self._evaluate_typography(design)
        rule_scores.append({"typography": typo_score})
        if typo_score < 0.85:
            weak_areas.append("Typography styling")
            recommendations.append("Ensure typography matches era aesthetic")
        
        # Evaluate motif placement
        motif_score = self._evaluate_motifs(design)
        rule_scores.append({"motif_composition": motif_score})
        if motif_score < 0.85:
            weak_areas.append("Motif composition")
            recommendations.append("Adjust motif density or placement for better balance")
        
        # Evaluate texture application
        texture_score = self._evaluate_textures(design)
        rule_scores.append({"texture_treatment": texture_score})
        if texture_score < 0.85:
            weak_areas.append("Texture treatment")
            recommendations.append("Fine-tune texture opacity for era authenticity")
        
        # Evaluate material constraints
        material_score = 1.0 if design.validation.material_constraints_met else 0.7
        rule_scores.append({"material_constraints": material_score})
        if material_score < 0.85:
            weak_areas.append("Material constraints")
            recommendations.append("Address material constraint violations")
        
        # Calculate overall confidence
        avg_score = sum(s[list(s.keys())[0]] for s in rule_scores) / len(rule_scores)
        overall_confidence = (base_confidence + avg_score) / 2
        
        return StyleConfidenceScore(
            style_name=f"{design.design_type}_{design.metadata.get('era', '1990s')}",
            overall_confidence=overall_confidence,
            rule_scores=rule_scores,
            weak_areas=weak_areas,
            recommendations=recommendations
        )
    
    def score_game_art_style(
        self,
        design: VisualDesignOutput,
        style_schema: GameCoverStyle
    ) -> StyleConfidenceScore:
        """Score game art against style schema rules"""
        rule_scores = []
        weak_areas = []
        recommendations = []
        
        for rule in style_schema.rules:
            # Score based on confidence threshold and design adherence
            score = self._evaluate_style_rule(design, rule)
            rule_scores.append({rule.rule_id: score})
            
            if score < rule.confidence_threshold:
                weak_areas.append(f"{rule.logic_type}: {rule.description}")
                recommendations.append(f"Improve {rule.logic_type} to meet {rule.confidence_threshold:.2f} threshold")
        
        # Overall confidence
        if rule_scores:
            overall_confidence = sum(s[list(s.keys())[0]] for s in rule_scores) / len(rule_scores)
        else:
            overall_confidence = design.style_confidence
        
        return StyleConfidenceScore(
            style_name=style_schema.style_name.value,
            overall_confidence=overall_confidence,
            rule_scores=rule_scores,
            weak_areas=weak_areas,
            recommendations=recommendations
        )
    
    def _evaluate_color_palette(self, design: VisualDesignOutput) -> float:
        """Evaluate color palette quality (0-1)"""
        score = 0.9
        
        # Check color count
        total_colors = len(design.color_palette.primary_colors) + len(design.color_palette.accent_colors)
        if total_colors < 4:
            score -= 0.1
        elif total_colors > design.color_palette.max_colors:
            score -= 0.15
        
        # Check contrast
        if design.color_palette.contrast_ratio < 0.7:
            score -= 0.2
        elif design.color_palette.contrast_ratio < 0.8:
            score -= 0.1
        
        return max(0.5, score)
    
    def _evaluate_typography(self, design: VisualDesignOutput) -> float:
        """Evaluate typography consistency (0-1)"""
        if not design.typography:
            return 0.7
        
        score = 0.92
        
        # Check if typography matches design type
        for typo in design.typography:
            if typo.size_range[0] < 12:
                score -= 0.05  # Too small
            if typo.outline_width > 5.0:
                score -= 0.03  # Too heavy
        
        return max(0.7, score)
    
    def _evaluate_motifs(self, design: VisualDesignOutput) -> float:
        """Evaluate motif composition (0-1)"""
        score = 0.88
        
        # Check motif count
        if len(design.motifs) < 1:
            score -= 0.15
        elif len(design.motifs) > 5:
            score -= 0.1  # Too crowded
        
        # Check opacity balance
        avg_opacity = sum(m.opacity for m in design.motifs) / len(design.motifs) if design.motifs else 0
        if avg_opacity > 0.9:
            score -= 0.05  # Too opaque, may overpower design
        
        return max(0.6, score)
    
    def _evaluate_textures(self, design: VisualDesignOutput) -> float:
        """Evaluate texture treatment (0-1)"""
        if not design.textures:
            return 0.85  # No textures is okay
        
        score = 0.90
        
        # Check texture opacity
        for texture in design.textures:
            if texture.opacity > 0.5:
                score -= 0.05  # Too heavy
            elif texture.opacity < 0.05:
                score -= 0.03  # Too subtle
        
        return max(0.7, score)
    
    def _evaluate_style_rule(self, design: VisualDesignOutput, rule: StyleRule) -> float:
        """Evaluate specific style rule adherence (0-1)"""
        # Simplified evaluation - in real implementation would check rule parameters
        base_score = rule.confidence_threshold
        
        # Adjust based on design characteristics
        if rule.logic_type == "palette-constraint":
            total_colors = len(design.color_palette.primary_colors) + len(design.color_palette.accent_colors)
            color_limit = rule.parameters.get("max_colors", 32)
            if total_colors <= color_limit:
                return base_score
            else:
                return base_score - 0.1
        
        elif rule.logic_type == "rendering-style":
            return base_score  # Would check actual rendering
        
        elif rule.logic_type == "typographic-emphasis":
            if design.typography:
                return base_score
            else:
                return base_score - 0.15
        
        return base_score - 0.05  # Default slight penalty
    
    def compare_designs(
        self,
        design1: VisualDesignOutput,
        design2: VisualDesignOutput
    ) -> Dict[str, any]:
        """Compare confidence scores between two designs"""
        score1 = self.score_design(design1)
        score2 = self.score_design(design2)
        
        return {
            "design1_confidence": score1.overall_confidence,
            "design2_confidence": score2.overall_confidence,
            "better_design": "design1" if score1.overall_confidence > score2.overall_confidence else "design2",
            "confidence_difference": abs(score1.overall_confidence - score2.overall_confidence),
            "design1_weak_areas": score1.weak_areas,
            "design2_weak_areas": score2.weak_areas
        }
    
    def query_knowledge_base(self, query: str, top_k: int = 3) -> List[Dict]:
        """Query style scoring knowledge"""
        if self.knowledge_base:
            return self.knowledge_base.search(query, top_k=top_k, domain="style_rules")
        return []
