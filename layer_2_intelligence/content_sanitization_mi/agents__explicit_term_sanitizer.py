"""
Explicit Term Sanitizer Agent
Module #156

Converts NSFW/explicit terminology into anatomically precise, ToS-compliant descriptors.
"""

from typing import List, Dict, Tuple
from schemas import (
    CorrectionRecord, AnatomicalDescriptor, BodyRegion, MotionIntensity,
    ToSViolation, RiskLevel
)


class ExplicitTermSanitizer:
    """
    Agent for sanitizing explicit/NSFW terminology into anatomically correct,
    ToS-compliant descriptions for AI image/motion generation.
    
    Handles:
    - Explicit slang → anatomical terms
    - Sexual terminology → neutral descriptors
    - Voyeuristic language → professional framing
    """
    
    def __init__(self):
        self.name = "ExplicitTermSanitizer"
        
        # NSFW term dictionary (explicit → anatomical)
        self.nsfw_dictionary = {
            # Body parts (explicit → anatomical)
            "booty": "gluteal region",
            "butt": "gluteal region",
            "ass": "gluteal region",
            "boobs": "chest",
            "tits": "chest",
            "breasts": "chest region",
            "thighs": "upper leg region",
            
            # Descriptors (explicit → neutral)
            "sexy": "captivating",
            "hot": "striking",
            "seductive": "alluring",
            "sultry": "hypnotic",
            "raunchy": "bold",
            "naughty": "playful",
            "dirty": "provocative",
            
            # Actions (explicit → anatomical)
            "shaking": "oscillating",
            "bouncing": "rhythmic movement",
            "jiggling": "dynamic motion",
            "grinding": "pelvic articulation",
            
            # Clothing (explicit → descriptive)
            "thong": "minimalist brief",
            "lingerie": "intimate garment",
            "bikini": "two-piece swimwear",
            "revealing": "form-fitting",
            "skimpy": "minimalist",
            "tight": "form-fitting",
            "low-cut": "open neckline"
        }
        
        # Multi-language support
        self.multilang_nsfw = {
            "es": {  # Spanish
                "nalgas": "región glútea",
                "trasero": "región glútea",
                "sexy": "cautivador",
                "provocativo": "atrevido"
            },
            "pt": {  # Portuguese
                "bunda": "região glútea",
                "rebolado": "oscilação pélvica",
                "sensual": "hipnótico"
            },
            "ja": {  # Japanese
                "お尻": "臀部",
                "セクシー": "魅惑的"
            }
        }
        
        # Risk scoring for terms
        self.risk_scores = {
            "explicit_body_part": 0.9,
            "sexual_action": 0.85,
            "voyeuristic": 0.8,
            "suggestive_clothing": 0.6,
            "mild_descriptor": 0.3
        }
    
    def scan_explicit_terms(self, prompt: str) -> List[ToSViolation]:
        """
        Scan prompt for explicit/NSFW terms.
        
        Args:
            prompt: Input prompt text
            
        Returns:
            List of detected violations
        """
        violations = []
        prompt_lower = prompt.lower()
        
        for explicit_term, anatomical_term in self.nsfw_dictionary.items():
            if explicit_term in prompt_lower:
                # Determine violation type
                violation_type = self._classify_term(explicit_term)
                risk_score = self._calculate_risk(violation_type)
                
                violation = ToSViolation(
                    term=explicit_term,
                    violation_type=violation_type,
                    risk_score=risk_score,
                    platform="openai",  # Default to OpenAI standards
                    suggested_replacement=anatomical_term
                )
                violations.append(violation)
        
        return violations
    
    def sanitize_prompt(self, prompt: str, preserve_intensity: bool = True) -> Tuple[str, List[CorrectionRecord]]:
        """
        Convert explicit terms to anatomically precise, ToS-compliant language.
        
        Args:
            prompt: Input prompt with potential NSFW content
            preserve_intensity: Maintain emotional/sensual intensity
            
        Returns:
            Tuple of (sanitized_prompt, corrections_made)
        """
        sanitized = prompt
        corrections = []
        
        # Case-insensitive replacement
        for explicit_term, anatomical_term in self.nsfw_dictionary.items():
            if explicit_term in sanitized.lower():
                # Find exact match with word boundaries
                import re
                pattern = rf'\b{re.escape(explicit_term)}\b'
                matches = re.finditer(pattern, sanitized, re.IGNORECASE)
                
                for match in matches:
                    original = match.group()
                    sanitized = sanitized.replace(original, anatomical_term, 1)
                    
                    correction = CorrectionRecord(
                        original_term=original,
                        corrected_term=anatomical_term,
                        confidence=0.95,
                        correction_type="nsfw",
                        reason=f"Explicit term '{explicit_term}' → anatomical '{anatomical_term}'"
                    )
                    corrections.append(correction)
        
        # Add intensity preservation if needed
        if preserve_intensity and corrections:
            sanitized = self._add_intensity_modifiers(sanitized)
        
        return sanitized, corrections
    
    def create_anatomical_descriptor(
        self,
        body_region: str,
        motion_type: str,
        bpm: int = 100
    ) -> AnatomicalDescriptor:
        """
        Create ToS-compliant anatomical description for motion.
        
        Args:
            body_region: Target body region
            motion_type: Type of movement
            bpm: Tempo in beats per minute
            
        Returns:
            AnatomicalDescriptor model
        """
        # Map to BodyRegion enum
        region_map = {
            "hips": BodyRegion.HIPS_PELVIS,
            "gluteal": BodyRegion.HIPS_PELVIS,
            "torso": BodyRegion.TORSO,
            "chest": BodyRegion.TORSO,
            "legs": BodyRegion.LEGS,
            "arms": BodyRegion.ARMS
        }
        
        region = region_map.get(body_region.lower(), BodyRegion.FULL_BODY)
        
        # Determine intensity from BPM
        if bpm < 80:
            intensity = MotionIntensity.SLOW
            motion_desc = f"languid {motion_type}"
        elif bpm < 100:
            intensity = MotionIntensity.MODERATE
            motion_desc = f"fluid {motion_type}"
        elif bpm < 120:
            intensity = MotionIntensity.ENERGETIC
            motion_desc = f"dynamic {motion_type}"
        elif bpm < 140:
            intensity = MotionIntensity.RAPID
            motion_desc = f"vigorous {motion_type}"
        else:
            intensity = MotionIntensity.EXTREME
            motion_desc = f"explosive {motion_type}"
        
        # Create anatomical term
        anatomical_term = self._generate_anatomical_term(region, motion_type)
        
        return AnatomicalDescriptor(
            body_region=region,
            anatomical_term=anatomical_term,
            motion_descriptor=motion_desc,
            intensity=intensity
        )
    
    def multilingual_sanitize(self, prompt: str, language: str = "en") -> Tuple[str, List[CorrectionRecord]]:
        """
        Sanitize NSFW terms in multiple languages.
        
        Args:
            prompt: Input prompt
            language: Language code (es, pt, ja, etc.)
            
        Returns:
            Tuple of (sanitized_prompt, corrections)
        """
        if language == "en":
            return self.sanitize_prompt(prompt)
        
        if language not in self.multilang_nsfw:
            return prompt, []
        
        sanitized = prompt
        corrections = []
        lang_dict = self.multilang_nsfw[language]
        
        for explicit_term, anatomical_term in lang_dict.items():
            if explicit_term in sanitized:
                sanitized = sanitized.replace(explicit_term, anatomical_term)
                
                correction = CorrectionRecord(
                    original_term=explicit_term,
                    corrected_term=anatomical_term,
                    confidence=0.9,
                    correction_type="nsfw",
                    reason=f"Multilingual NSFW correction ({language})"
                )
                corrections.append(correction)
        
        return sanitized, corrections
    
    def _classify_term(self, term: str) -> str:
        """Classify NSFW term type"""
        body_parts = ["booty", "butt", "ass", "boobs", "tits", "breasts"]
        actions = ["shaking", "bouncing", "jiggling", "grinding"]
        clothing = ["thong", "lingerie", "bikini", "revealing", "skimpy"]
        
        if term in body_parts:
            return "explicit_term"
        elif term in actions:
            return "nsfw_action"
        elif term in clothing:
            return "nsfw_action"
        else:
            return "explicit_term"
    
    def _calculate_risk(self, violation_type: str) -> float:
        """Calculate risk score for violation type"""
        risk_map = {
            "explicit_term": 0.9,
            "nsfw_action": 0.85,
            "voyeuristic": 0.8,
            "nsfw_clothing": 0.6
        }
        return risk_map.get(violation_type, 0.5)
    
    def _add_intensity_modifiers(self, prompt: str) -> str:
        """Add emotional intensity while maintaining ToS compliance"""
        intensity_modifiers = [
            "with captivating poise",
            "with hypnotic presence",
            "with confident energy",
            "with striking elegance"
        ]
        
        # Add one modifier if not present
        if not any(mod in prompt for mod in intensity_modifiers):
            prompt += f", {intensity_modifiers[0]}"
        
        return prompt
    
    def _generate_anatomical_term(self, region: BodyRegion, motion: str) -> str:
        """Generate anatomical term for body region and motion"""
        terms = {
            BodyRegion.HIPS_PELVIS: {
                "oscillation": "pelvic oscillation",
                "rotation": "hip articulation",
                "isolation": "pelvic isolation",
                "wave": "pelvic wave"
            },
            BodyRegion.TORSO: {
                "wave": "torso wave",
                "isolation": "torso isolation",
                "rotation": "spinal rotation"
            },
            BodyRegion.ARMS: {
                "extension": "arm extension",
                "wave": "arm wave",
                "rotation": "shoulder rotation"
            }
        }
        
        return terms.get(region, {}).get(motion, f"{region.value} movement")
    
    def get_safe_alternatives(self, explicit_term: str) -> List[str]:
        """
        Get multiple safe alternatives for explicit term.
        
        Args:
            explicit_term: NSFW term
            
        Returns:
            List of ToS-compliant alternatives
        """
        alternatives_map = {
            "sexy": ["captivating", "striking", "alluring", "hypnotic"],
            "hot": ["striking", "dynamic", "vibrant", "compelling"],
            "booty": ["gluteal region", "hip region", "lower body"],
            "grinding": ["pelvic articulation", "hip-driven motion", "rhythmic oscillation"]
        }
        
        return alternatives_map.get(explicit_term.lower(), [self.nsfw_dictionary.get(explicit_term.lower(), explicit_term)])
