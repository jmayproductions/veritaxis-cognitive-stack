"""
Contradiction Resolver Processor
Module #156

Detects and resolves logical contradictions in prompts.
"""

from typing import List, Dict, Tuple, Optional
from schemas import (
    LogicalContradiction, ContradictionReport
)


class ContradictionResolver:
    """
    Processor for detecting and resolving logical contradictions in prompts.
    
    Handles:
    - Style contradictions (3D + flat design)
    - Visual contradictions (dark + small text)
    - Motion contradictions (slow + explosive)
    - Semantic contradictions
    """
    
    def __init__(self):
        self.name = "ContradictionResolver"
        
        # Contradiction patterns
        self.contradiction_pairs = {
            # Visual style contradictions
            ("3d", "flat"): "3D and flat design are mutually exclusive",
            ("realistic", "cartoon"): "Realistic and cartoon styles conflict",
            ("minimalist", "detailed"): "Minimalist and highly detailed conflict",
            ("bright", "dark"): "Bright and dark lighting conflict",
            
            # Motion contradictions
            ("slow", "fast"): "Slow and fast motion conflict",
            ("slow", "explosive"): "Slow and explosive motion conflict",
            ("static", "dynamic"): "Static and dynamic motion conflict",
            ("subtle", "dramatic"): "Subtle and dramatic intensity conflict",
            
            # Infographic contradictions
            ("simple", "complex"): "Simple and complex data visualization conflict",
            ("large", "small"): "Large and small size specifications conflict",
            
            # Color contradictions
            ("monochrome", "colorful"): "Monochrome and colorful palettes conflict",
            ("warm", "cool"): "Warm and cool color temperatures can conflict",
            
            # Temporal contradictions
            ("past", "future"): "Past and future temporal references conflict",
            ("day", "night"): "Day and night time settings conflict"
        }
        
        # Problematic combinations (not strict contradictions, but risky)
        self.problematic_combos = {
            ("dark", "small text"): "Dark theme with small text reduces legibility",
            ("neon", "dark background"): "Neon colors on dark may be harsh",
            ("3d", "chart"): "3D charts can reduce data clarity",
            ("many categories", "pie chart"): "Too many categories reduce pie chart clarity",
            ("script font", "small"): "Script fonts at small sizes are illegible",
            ("all caps", "long text"): "All caps for long text reduces readability"
        }
        
        # Hallucination risk patterns
        self.hallucination_risks = [
            # Impossible physical combinations
            ("upside down", "standing"),
            ("sitting", "jumping"),
            ("closed", "open"),  # For same object
            
            # Biological impossibilities
            ("three legs", "human"),
            ("two heads", "person"),
            
            # Temporal impossibilities
            ("baby", "elderly"),
            ("young", "wrinkled")
        ]
    
    def detect_contradictions(self, prompt: str) -> ContradictionReport:
        """
        Detect all contradictions in prompt.
        
        Args:
            prompt: Input prompt text
            
        Returns:
            ContradictionReport with detected contradictions
        """
        prompt_lower = prompt.lower()
        contradictions = []
        hallucination_risks = []
        
        # Check for strict contradictions
        for (term_a, term_b), explanation in self.contradiction_pairs.items():
            if term_a in prompt_lower and term_b in prompt_lower:
                contradiction = LogicalContradiction(
                    term_a=term_a,
                    term_b=term_b,
                    conflict_type="strict_contradiction",
                    explanation=explanation,
                    suggested_resolution=f"Choose either '{term_a}' or '{term_b}', not both"
                )
                contradictions.append(contradiction)
        
        # Check for problematic combinations
        for (term_a, term_b), explanation in self.problematic_combos.items():
            if term_a in prompt_lower and term_b in prompt_lower:
                contradiction = LogicalContradiction(
                    term_a=term_a,
                    term_b=term_b,
                    conflict_type="problematic_combination",
                    explanation=explanation,
                    suggested_resolution=self._suggest_resolution(term_a, term_b)
                )
                contradictions.append(contradiction)
        
        # Check for hallucination risks
        for term_a, term_b in self.hallucination_risks:
            if term_a in prompt_lower and term_b in prompt_lower:
                hallucination_risks.append(
                    f"Biological/physical impossibility: '{term_a}' + '{term_b}'"
                )
        
        # Resolve contradictions
        resolved_prompt = self._resolve_prompt(prompt, contradictions)
        
        return ContradictionReport(
            contradictions=contradictions,
            hallucination_risks=hallucination_risks,
            resolved_prompt=resolved_prompt
        )
    
    def check_motion_contradiction(
        self,
        motion_a: str,
        motion_b: str
    ) -> Optional[LogicalContradiction]:
        """
        Check if two motions contradict each other.
        
        Args:
            motion_a: First motion description
            motion_b: Second motion description
            
        Returns:
            LogicalContradiction if found, else None
        """
        motion_a_lower = motion_a.lower()
        motion_b_lower = motion_b.lower()
        
        # Check intensity contradictions
        if ("slow" in motion_a_lower and "explosive" in motion_b_lower) or \
           ("slow" in motion_b_lower and "explosive" in motion_a_lower):
            return LogicalContradiction(
                term_a=motion_a,
                term_b=motion_b,
                conflict_type="motion_intensity",
                explanation="Slow and explosive motion intensities conflict",
                suggested_resolution="Choose consistent intensity level"
            )
        
        # Check static vs dynamic
        if ("static" in motion_a_lower and "dynamic" in motion_b_lower) or \
           ("static" in motion_b_lower and "dynamic" in motion_a_lower):
            return LogicalContradiction(
                term_a=motion_a,
                term_b=motion_b,
                conflict_type="motion_type",
                explanation="Static and dynamic motion types conflict",
                suggested_resolution="Choose either static pose or dynamic movement"
            )
        
        return None
    
    def check_visual_contradiction(
        self,
        style_elements: List[str]
    ) -> List[LogicalContradiction]:
        """
        Check for visual style contradictions.
        
        Args:
            style_elements: List of visual style elements
            
        Returns:
            List of contradictions found
        """
        contradictions = []
        elements_lower = [el.lower() for el in style_elements]
        
        # Check all pairs
        for i, elem_a in enumerate(elements_lower):
            for elem_b in elements_lower[i+1:]:
                # Check against contradiction pairs
                for (term_a, term_b), explanation in self.contradiction_pairs.items():
                    if (term_a in elem_a and term_b in elem_b) or \
                       (term_b in elem_a and term_a in elem_b):
                        contradiction = LogicalContradiction(
                            term_a=style_elements[i],
                            term_b=style_elements[elements_lower.index(elem_b)],
                            conflict_type="visual_style",
                            explanation=explanation,
                            suggested_resolution=f"Remove one conflicting style"
                        )
                        contradictions.append(contradiction)
        
        return contradictions
    
    def resolve_contradiction(
        self,
        contradiction: LogicalContradiction,
        preference: str = "term_a"
    ) -> str:
        """
        Resolve single contradiction by choosing one term.
        
        Args:
            contradiction: Contradiction to resolve
            preference: Which term to keep ("term_a" or "term_b")
            
        Returns:
            Resolved text
        """
        if preference == "term_a":
            return contradiction.term_a
        else:
            return contradiction.term_b
    
    def auto_resolve(
        self,
        prompt: str,
        strategy: str = "remove_both"
    ) -> Tuple[str, List[str]]:
        """
        Automatically resolve contradictions.
        
        Args:
            prompt: Input prompt
            strategy: Resolution strategy ("remove_both", "keep_first", "keep_last")
            
        Returns:
            Tuple of (resolved_prompt, list_of_changes)
        """
        report = self.detect_contradictions(prompt)
        
        if not report.contradictions:
            return prompt, []
        
        resolved = prompt
        changes = []
        
        for contradiction in report.contradictions:
            if strategy == "remove_both":
                # Remove both conflicting terms
                import re
                resolved = re.sub(rf'\b{contradiction.term_a}\b', '', resolved, flags=re.IGNORECASE)
                resolved = re.sub(rf'\b{contradiction.term_b}\b', '', resolved, flags=re.IGNORECASE)
                changes.append(f"Removed both '{contradiction.term_a}' and '{contradiction.term_b}'")
            
            elif strategy == "keep_first":
                # Keep term_a, remove term_b
                import re
                resolved = re.sub(rf'\b{contradiction.term_b}\b', '', resolved, flags=re.IGNORECASE)
                changes.append(f"Kept '{contradiction.term_a}', removed '{contradiction.term_b}'")
            
            elif strategy == "keep_last":
                # Keep term_b, remove term_a
                import re
                resolved = re.sub(rf'\b{contradiction.term_a}\b', '', resolved, flags=re.IGNORECASE)
                changes.append(f"Kept '{contradiction.term_b}', removed '{contradiction.term_a}'")
        
        # Clean up multiple spaces
        import re
        resolved = re.sub(r'\s+', ' ', resolved).strip()
        
        return resolved, changes
    
    def _resolve_prompt(
        self,
        prompt: str,
        contradictions: List[LogicalContradiction]
    ) -> str:
        """Automatically resolve contradictions in prompt"""
        if not contradictions:
            return prompt
        
        # Use "remove_both" strategy for automatic resolution
        resolved, _ = self.auto_resolve(prompt, strategy="remove_both")
        
        return resolved
    
    def _suggest_resolution(self, term_a: str, term_b: str) -> str:
        """Suggest resolution for problematic combination"""
        resolutions = {
            ("dark", "small text"): "Use larger font size for dark themes (min 14pt)",
            ("neon", "dark background"): "Use softer neon tones or lighter background",
            ("3d", "chart"): "Use flat 2D charts for clarity",
            ("many categories", "pie chart"): "Limit to 5-7 categories or use bar chart",
            ("script font", "small"): "Use minimum 16pt for script fonts",
            ("all caps", "long text"): "Use sentence case for readability"
        }
        
        return resolutions.get((term_a, term_b), f"Reconsider combination of '{term_a}' and '{term_b}'")
    
    def get_all_contradiction_types(self) -> List[str]:
        """Get list of all contradiction types tracked"""
        return [
            "strict_contradiction",
            "problematic_combination",
            "motion_intensity",
            "motion_type",
            "visual_style",
            "hallucination_risk"
        ]
