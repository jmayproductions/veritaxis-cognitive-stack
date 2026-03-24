"""
Infographic Optimizer Agent
Module #156

Optimizes infographic prompts for data visualization clarity and legibility.
"""

from typing import List, Dict, Optional, Tuple
from schemas import (
    ChartSpecification, ChartType, InfographicElement, DataVisualizationPrompt,
    CorrectionRecord
)


class InfographicOptimizer:
    """
    Agent for optimizing infographic and data visualization prompts.
    
    Handles:
    - Chart type normalization
    - Data label clarification
    - Visual hierarchy optimization
    - Legibility scoring
    """
    
    def __init__(self):
        self.name = "InfographicOptimizer"
        
        # Chart type corrections
        self.chart_corrections = {
            "barchart": "bar_chart",
            "bar graph": "bar_chart",
            "piechart": "pie_chart",
            "circle chart": "pie_chart",
            "linegraph": "line_chart",
            "line graph": "line_chart",
            "scatterplot": "scatter_plot",
            "scatter graph": "scatter_plot",
            "heatmap": "heatmap",
            "heat map": "heatmap",
            "funnel": "funnel_chart",
            "tree map": "treemap"
        }
        
        # Data terminology corrections
        self.data_terms = {
            "revanue": "revenue",
            "proffit": "profit",
            "statstics": "statistics",
            "percentge": "percentage",
            "categorie": "category",
            "lable": "label",
            "axix": "axis",
            "legand": "legend"
        }
        
        # Visual hierarchy priorities
        self.hierarchy_order = [
            "title",
            "subtitle",
            "chart_body",
            "data_labels",
            "axis_labels",
            "legend",
            "footnote"
        ]
        
        # Legibility recommendations
        self.legibility_rules = {
            "min_font_size": 12,
            "max_data_categories": 10,
            "contrast_ratio": 4.5,  # WCAG AA standard
            "recommended_colors": ["high_contrast", "colorblind_safe"]
        }
    
    def optimize_infographic_prompt(
        self,
        prompt: str
    ) -> Tuple[str, List[CorrectionRecord], float]:
        """
        Optimize infographic prompt for clarity and legibility.
        
        Args:
            prompt: Raw infographic prompt
            
        Returns:
            Tuple of (optimized_prompt, corrections, legibility_score)
        """
        optimized = prompt
        corrections = []
        
        # Step 1: Normalize chart types
        for incorrect, correct in self.chart_corrections.items():
            if incorrect in optimized.lower():
                optimized = optimized.replace(incorrect, correct.replace("_", " "))
                
                correction = CorrectionRecord(
                    original_term=incorrect,
                    corrected_term=correct.replace("_", " "),
                    confidence=0.98,
                    correction_type="spelling",
                    reason=f"Chart type normalization: {incorrect} → {correct}"
                )
                corrections.append(correction)
        
        # Step 2: Fix data terminology
        for incorrect, correct in self.data_terms.items():
            if incorrect in optimized.lower():
                import re
                pattern = rf'\b{re.escape(incorrect)}\b'
                optimized = re.sub(pattern, correct, optimized, flags=re.IGNORECASE)
                
                correction = CorrectionRecord(
                    original_term=incorrect,
                    corrected_term=correct,
                    confidence=0.95,
                    correction_type="spelling",
                    reason=f"Data term correction: {incorrect} → {correct}"
                )
                corrections.append(correction)
        
        # Step 3: Add missing elements
        if "title" not in optimized.lower():
            optimized += ", with clear title"
            corrections.append(CorrectionRecord(
                original_term="(missing)",
                corrected_term="with clear title",
                confidence=0.8,
                correction_type="grammar",
                reason="Added missing title specification"
            ))
        
        if "legend" not in optimized.lower() and any(chart in optimized.lower() for chart in ["pie", "line", "bar"]):
            optimized += " and legend"
            corrections.append(CorrectionRecord(
                original_term="(missing)",
                corrected_term="and legend",
                confidence=0.8,
                correction_type="grammar",
                reason="Added missing legend specification"
            ))
        
        # Step 4: Calculate legibility score
        legibility_score = self._calculate_legibility_score(optimized)
        
        return optimized, corrections, legibility_score
    
    def create_chart_spec(
        self,
        chart_type: str,
        data_labels: List[str],
        title: str
    ) -> ChartSpecification:
        """
        Create standardized chart specification.
        
        Args:
            chart_type: Type of chart
            data_labels: Data category labels
            title: Chart title
            
        Returns:
            ChartSpecification model
        """
        # Normalize chart type
        normalized_type = self.chart_corrections.get(chart_type.lower(), chart_type.lower())
        chart_enum = ChartType(normalized_type)
        
        # Determine if legend is needed
        legend_required = len(data_labels) > 1
        
        # Determine scale type
        scale_type = "linear"  # Default
        if chart_enum in [ChartType.BAR_CHART, ChartType.PIE_CHART]:
            scale_type = "categorical"
        
        # Build visual hierarchy
        hierarchy = self.hierarchy_order.copy()
        
        return ChartSpecification(
            chart_type=chart_enum,
            data_labels=data_labels,
            title=title,
            legend_required=legend_required,
            scale_type=scale_type,
            visual_hierarchy=hierarchy
        )
    
    def build_infographic_prompt(
        self,
        chart_spec: ChartSpecification,
        style: str = "modern",
        color_scheme: str = "professional"
    ) -> DataVisualizationPrompt:
        """
        Build complete infographic prompt from specification.
        
        Args:
            chart_spec: Chart specification
            style: Visual style
            color_scheme: Color scheme
            
        Returns:
            Complete DataVisualizationPrompt
        """
        # Build elements list
        elements = [
            InfographicElement(
                element_type="text",
                content=chart_spec.title,
                position="top",
                style="bold heading"
            ),
            InfographicElement(
                element_type="chart",
                content=f"{chart_spec.chart_type.value.replace('_', ' ')} with data: {', '.join(chart_spec.data_labels)}",
                position="middle",
                style=f"{style} {chart_spec.chart_type.value}"
            )
        ]
        
        if chart_spec.legend_required:
            elements.append(InfographicElement(
                element_type="text",
                content="Legend showing all data categories",
                position="right",
                style="small text"
            ))
        
        # Set typography
        typography = f"clear sans-serif font, minimum {self.legibility_rules['min_font_size']}pt"
        
        # Set background
        background = "clean white" if "light" in color_scheme else "dark gray"
        
        # Calculate legibility
        legibility_score = 0.85  # Base score, would be more sophisticated in production
        
        return DataVisualizationPrompt(
            chart_spec=chart_spec,
            elements=elements,
            color_scheme=color_scheme,
            typography=typography,
            background=background,
            legibility_score=legibility_score
        )
    
    def detect_contradictions(self, prompt: str) -> List[str]:
        """
        Detect contradictions in infographic prompt.
        
        Args:
            prompt: Infographic prompt
            
        Returns:
            List of detected contradictions
        """
        contradictions = []
        prompt_lower = prompt.lower()
        
        # 3D vs flat design
        if "3d" in prompt_lower and "flat" in prompt_lower:
            contradictions.append("3D and flat design conflict - suggest 2D for flat design")
        
        # Dark theme with small text
        if "dark" in prompt_lower and ("small" in prompt_lower or "tiny" in prompt_lower):
            contradictions.append("Dark theme with small text risks poor legibility")
        
        # Too many categories
        if "chart" in prompt_lower:
            # Count comma-separated items (rough heuristic)
            comma_count = prompt.count(",")
            if comma_count > self.legibility_rules['max_data_categories']:
                contradictions.append(f"Too many data categories ({comma_count}) - recommend simplifying or using heatmap")
        
        return contradictions
    
    def _calculate_legibility_score(self, prompt: str) -> float:
        """
        Calculate legibility score for infographic prompt.
        
        Args:
            prompt: Infographic prompt
            
        Returns:
            Legibility score (0.0-1.0)
        """
        score = 1.0
        prompt_lower = prompt.lower()
        
        # Penalties
        if "small" in prompt_lower or "tiny" in prompt_lower:
            score -= 0.2
        
        if "dark" in prompt_lower and "neon" in prompt_lower:
            score -= 0.15  # Low contrast risk
        
        if "3d" in prompt_lower:
            score -= 0.1  # 3D can reduce legibility
        
        # Bonuses
        if "clear" in prompt_lower or "legible" in prompt_lower:
            score += 0.1
        
        if "high contrast" in prompt_lower:
            score += 0.15
        
        if "legend" in prompt_lower:
            score += 0.05
        
        return max(0.0, min(1.0, score))
    
    def suggest_color_palette(self, chart_type: ChartType, data_count: int) -> List[str]:
        """
        Suggest colorblind-safe palette for chart.
        
        Args:
            chart_type: Type of chart
            data_count: Number of data categories
            
        Returns:
            List of color suggestions
        """
        # Colorblind-safe palettes
        palettes = {
            "small": ["#0173B2", "#DE8F05", "#029E73"],  # 3 colors
            "medium": ["#0173B2", "#DE8F05", "#029E73", "#CC78BC", "#CA9161"],  # 5 colors
            "large": ["#0173B2", "#DE8F05", "#029E73", "#CC78BC", "#CA9161", "#ECE133", "#56B4E9", "#F0E442"]  # 8 colors
        }
        
        if data_count <= 3:
            return palettes["small"]
        elif data_count <= 5:
            return palettes["medium"]
        else:
            return palettes["large"]
