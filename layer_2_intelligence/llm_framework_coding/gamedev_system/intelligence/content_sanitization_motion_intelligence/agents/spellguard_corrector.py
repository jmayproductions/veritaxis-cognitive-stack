"""
Spell Guard Corrector Agent
Module #156

General-purpose spell checking and grammar correction with visual vocabulary focus.
"""

from typing import List, Dict, Tuple, Optional
from schemas import (
    SpellCheckResult, CorrectionRecord, VisualVocabularyEntry
)
import re


class SpellGuardCorrector:
    """
    Agent for spell-checking and grammar correction with emphasis on
    visual/artistic terminology for AI image generation.
    
    Handles:
    - Visual vocabulary correction
    - Proper noun preservation
    - Phonetic similarity matching
    - Grammar normalization
    """
    
    def __init__(self):
        self.name = "SpellGuardCorrector"
        
        # Visual vocabulary dictionary
        self.visual_vocab = {
            # Styles
            "syberpunck": "cyberpunk",
            "cyberpunc": "cyberpunk",
            "steempunk": "steampunk",
            "hyperreal": "hyper-realistic",
            "fotorealistic": "photorealistic",
            "pixelart": "pixel art",
            
            # Objects
            "wizzard": "wizard",
            "dragun": "dragon",
            "katanna": "katana",
            "sworrd": "sword",
            "sowrd": "sword",
            "knightt": "knight",
            
            # Actions
            "flamming": "flaming",
            "glowin": "glowing",
            "shinning": "shining",
            
            # Artists/brands
            "ghiblie": "Studio Ghibli",
            "miyazaky": "Miyazaki",
            "pixarr": "Pixar",
            
            # Descriptors
            "beautful": "beautiful",
            "gorgeus": "gorgeous",
            "stuning": "stunning",
            "dramtic": "dramatic",
            "vibant": "vibrant"
        }
        
        # Proper nouns to preserve (case-sensitive)
        self.proper_nouns = {
            "Studio Ghibli", "Pixar", "Disney", "Miyazaki", "Banksy",
            "Beeple", "Greg Rutkowski", "Artgerm", "Sakimichan",
            "ArtStation", "DeviantArt", "Behance"
        }
        
        # Common grammar patterns
        self.grammar_patterns = {
            r'\s+': ' ',  # Multiple spaces → single space
            r',+': ',',   # Multiple commas → single comma
            r'\.+': '.',  # Multiple periods → single period
            r'\s,': ',',  # Space before comma → no space
            r',([^\s])': r', \1',  # Missing space after comma
        }
        
        # Phonetic similarity patterns (soundex-like)
        self.phonetic_map = {
            "ph": "f",
            "gh": "f",
            "ck": "k",
            "qu": "kw"
        }
    
    def check_spelling(
        self,
        prompt: str,
        preserve_proper_nouns: bool = True
    ) -> SpellCheckResult:
        """
        Perform spell checking on prompt.
        
        Args:
            prompt: Input prompt text
            preserve_proper_nouns: Preserve proper noun casing
            
        Returns:
            SpellCheckResult with corrections
        """
        corrected = prompt
        misspellings = []
        preserved_nouns = []
        
        # Step 1: Preserve proper nouns
        if preserve_proper_nouns:
            for noun in self.proper_nouns:
                if noun.lower() in corrected.lower():
                    # Replace with correct casing
                    pattern = re.compile(re.escape(noun), re.IGNORECASE)
                    corrected = pattern.sub(noun, corrected)
                    preserved_nouns.append(noun)
        
        # Step 2: Visual vocabulary corrections
        for misspelled, correct in self.visual_vocab.items():
            if misspelled in corrected.lower():
                pattern = rf'\b{re.escape(misspelled)}\b'
                matches = list(re.finditer(pattern, corrected, re.IGNORECASE))
                
                for match in matches:
                    original = match.group()
                    corrected = corrected.replace(original, correct, 1)
                    
                    correction = CorrectionRecord(
                        original_term=original,
                        corrected_term=correct,
                        confidence=0.95,
                        correction_type="spelling",
                        reason=f"Visual vocabulary correction"
                    )
                    misspellings.append(correction)
        
        # Step 3: Calculate overall confidence
        total_words = len(corrected.split())
        corrections_made = len(misspellings)
        confidence = 1.0 - (corrections_made / max(total_words, 1)) * 0.5
        confidence = max(0.5, min(1.0, confidence))
        
        return SpellCheckResult(
            original_text=prompt,
            corrected_text=corrected,
            misspellings=misspellings,
            proper_nouns_preserved=preserved_nouns,
            confidence=confidence
        )
    
    def normalize_grammar(self, text: str) -> Tuple[str, List[CorrectionRecord]]:
        """
        Normalize grammar patterns.
        
        Args:
            text: Input text
            
        Returns:
            Tuple of (normalized_text, corrections)
        """
        normalized = text
        corrections = []
        
        for pattern, replacement in self.grammar_patterns.items():
            matches = list(re.finditer(pattern, normalized))
            
            for match in matches:
                original = match.group()
                normalized = re.sub(pattern, replacement, normalized, count=1)
                
                if original != replacement:
                    correction = CorrectionRecord(
                        original_term=original,
                        corrected_term=replacement,
                        confidence=0.9,
                        correction_type="grammar",
                        reason="Grammar normalization"
                    )
                    corrections.append(correction)
        
        return normalized, corrections
    
    def fuzzy_match(self, word: str, threshold: int = 80) -> Optional[str]:
        """
        Find closest match in visual vocabulary using fuzzy matching.
        
        Args:
            word: Word to match
            threshold: Similarity threshold (0-100)
            
        Returns:
            Best match or None
        """
        try:
            from fuzzywuzzy import fuzz
        except ImportError:
            # Fallback to exact matching
            return self.visual_vocab.get(word.lower())
        
        best_match = None
        best_score = 0
        
        for vocab_word, correction in self.visual_vocab.items():
            score = fuzz.ratio(word.lower(), vocab_word)
            if score > best_score and score >= threshold:
                best_score = score
                best_match = correction
        
        return best_match
    
    def correct_with_context(
        self,
        prompt: str,
        context_type: Literal["visual_art", "dance", "infographic", "general"] = "general"
    ) -> SpellCheckResult:
        """
        Context-aware spell correction.
        
        Args:
            prompt: Input prompt
            context_type: Type of content for context-specific vocabulary
            
        Returns:
            SpellCheckResult with context-aware corrections
        """
        # Extend vocabulary based on context
        context_vocab = {}
        
        if context_type == "dance":
            context_vocab.update({
                "twerking": "rhythmic hip articulation",
                "griding": "pelvic motion",
                "dancin": "dancing"
            })
        elif context_type == "infographic":
            context_vocab.update({
                "barchart": "bar chart",
                "piechart": "pie chart",
                "revanue": "revenue"
            })
        elif context_type == "visual_art":
            context_vocab.update({
                "paiting": "painting",
                "sculture": "sculpture",
                "drawning": "drawing"
            })
        
        # Temporarily extend visual vocab
        original_vocab = self.visual_vocab.copy()
        self.visual_vocab.update(context_vocab)
        
        # Run spell check
        result = self.check_spelling(prompt)
        
        # Restore original vocab
        self.visual_vocab = original_vocab
        
        return result
    
    def batch_correct(self, prompts: List[str]) -> List[SpellCheckResult]:
        """
        Batch spell-check multiple prompts.
        
        Args:
            prompts: List of prompts to check
            
        Returns:
            List of SpellCheckResult objects
        """
        return [self.check_spelling(prompt) for prompt in prompts]
    
    def add_to_vocabulary(self, misspelled: str, correct: str):
        """
        Add new term to visual vocabulary.
        
        Args:
            misspelled: Common misspelling
            correct: Correct spelling
        """
        self.visual_vocab[misspelled.lower()] = correct
    
    def get_vocabulary_entry(self, term: str) -> Optional[VisualVocabularyEntry]:
        """
        Get detailed vocabulary entry for term.
        
        Args:
            term: Term to look up
            
        Returns:
            VisualVocabularyEntry or None
        """
        if term not in self.visual_vocab:
            return None
        
        correct_term = self.visual_vocab[term]
        
        # Find common misspellings
        misspellings = [k for k, v in self.visual_vocab.items() if v == correct_term]
        
        # Classify term
        if any(style in correct_term.lower() for style in ["punk", "realistic", "pixel"]):
            category = "style"
        elif any(obj in correct_term.lower() for obj in ["dragon", "sword", "wizard"]):
            category = "object"
        elif any(act in correct_term.lower() for act in ["flaming", "glowing"]):
            category = "action"
        else:
            category = "descriptor"
        
        return VisualVocabularyEntry(
            correct_term=correct_term,
            common_misspellings=misspellings,
            phonetic_variants=[],  # Would compute phonetic variants
            category=category,
            usage_frequency=1  # Would track actual usage
        )
