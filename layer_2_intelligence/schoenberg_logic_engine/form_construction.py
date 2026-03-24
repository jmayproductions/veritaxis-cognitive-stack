"""
Form Construction Module
Implements Schoenberg's principles for musical form construction
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum


class FormType(Enum):
    """Musical form types covered by Schoenberg"""
    BINARY = "binary"  # AB
    TERNARY = "ternary"  # ABA
    RONDO = "rondo"  # ABACA
    SONATA = "sonata"  # Exposition-Development-Recapitulation
    MINUET = "minuet"  # Ternary with trio
    SCHERZO = "scherzo"  # Fast ternary
    THEME_VARIATIONS = "theme_and_variations"


@dataclass
class Section:
    """Represents a section of a musical form"""
    label: str  # 'A', 'B', 'C', etc.
    measures: int
    key: str
    thematic_material: str
    character: str  # 'exposition', 'development', 'recapitulation', 'contrast', etc.
    
    def __repr__(self):
        return f"Section({self.label}, {self.measures}m, {self.key})"


class FormConstructor:
    """
    Constructs musical forms using Schoenberg's principles
    Based on Parts II and III of Fundamentals of Musical Composition
    """
    
    # Proportional guidelines from Schoenberg
    BINARY_PROPORTIONS = {'A': 0.5, 'B': 0.5}
    TERNARY_PROPORTIONS = {'A': 0.33, 'B': 0.34, 'A2': 0.33}
    RONDO_PROPORTIONS = {'A': 0.25, 'B': 0.20, 'A2': 0.15, 'C': 0.20, 'A3': 0.20}
    
    def __init__(self, total_measures: int = 64):
        self.total_measures = total_measures
        self.sections = []
    
    def construct_binary_form(self, key: str = 'C') -> List[Section]:
        """
        Construct a binary (AB) form
        Schoenberg principle: Two contrasting sections, often with related material
        """
        a_measures = int(self.total_measures * self.BINARY_PROPORTIONS['A'])
        b_measures = self.total_measures - a_measures
        
        sections = [
            Section(
                label='A',
                measures=a_measures,
                key=key,
                thematic_material='primary_theme',
                character='exposition'
            ),
            Section(
                label='B',
                measures=b_measures,
                key=self._get_related_key(key),
                thematic_material='contrasting_theme',
                character='contrast'
            )
        ]
        
        self.sections = sections
        return sections
    
    def construct_ternary_form(self, key: str = 'C') -> List[Section]:
        """
        Construct a ternary (ABA) form
        Schoenberg principle: Statement-Departure-Return
        Most important small form in music
        """
        a_measures = int(self.total_measures * self.TERNARY_PROPORTIONS['A'])
        b_measures = int(self.total_measures * self.TERNARY_PROPORTIONS['B'])
        a2_measures = self.total_measures - a_measures - b_measures
        
        sections = [
            Section(
                label='A',
                measures=a_measures,
                key=key,
                thematic_material='primary_theme',
                character='exposition'
            ),
            Section(
                label='B',
                measures=b_measures,
                key=self._get_contrasting_key(key),
                thematic_material='contrasting_theme',
                character='contrast'
            ),
            Section(
                label='A',
                measures=a2_measures,
                key=key,
                thematic_material='primary_theme',
                character='recapitulation'
            )
        ]
        
        self.sections = sections
        return sections
    
    def construct_rondo_form(self, key: str = 'C') -> List[Section]:
        """
        Construct a rondo (ABACA or ABACABA) form
        Schoenberg principle: Recurring refrain with contrasting episodes
        """
        proportions = self.RONDO_PROPORTIONS
        
        sections = [
            Section(
                label='A',
                measures=int(self.total_measures * proportions['A']),
                key=key,
                thematic_material='refrain',
                character='refrain'
            ),
            Section(
                label='B',
                measures=int(self.total_measures * proportions['B']),
                key=self._get_related_key(key),
                thematic_material='episode_1',
                character='episode'
            ),
            Section(
                label='A',
                measures=int(self.total_measures * proportions['A2']),
                key=key,
                thematic_material='refrain',
                character='refrain'
            ),
            Section(
                label='C',
                measures=int(self.total_measures * proportions['C']),
                key=self._get_contrasting_key(key),
                thematic_material='episode_2',
                character='episode'
            ),
            Section(
                label='A',
                measures=int(self.total_measures * proportions['A3']),
                key=key,
                thematic_material='refrain',
                character='refrain'
            )
        ]
        
        # Adjust last section to fill total measures
        total_so_far = sum(s.measures for s in sections)
        sections[-1].measures += (self.total_measures - total_so_far)
        
        self.sections = sections
        return sections
    
    def construct_sonata_form(self, key: str = 'C') -> List[Section]:
        """
        Construct a sonata-allegro form
        Schoenberg principle: Exposition-Development-Recapitulation
        The most important large form
        """
        # Typical proportions: Exposition 30%, Development 35%, Recapitulation 35%
        exp_measures = int(self.total_measures * 0.30)
        dev_measures = int(self.total_measures * 0.35)
        recap_measures = self.total_measures - exp_measures - dev_measures
        
        sections = [
            Section(
                label='Exposition-P',
                measures=int(exp_measures * 0.4),
                key=key,
                thematic_material='primary_theme',
                character='exposition'
            ),
            Section(
                label='Exposition-S',
                measures=int(exp_measures * 0.6),
                key=self._get_dominant_key(key),
                thematic_material='secondary_theme',
                character='exposition'
            ),
            Section(
                label='Development',
                measures=dev_measures,
                key='modulating',
                thematic_material='development',
                character='development'
            ),
            Section(
                label='Recapitulation-P',
                measures=int(recap_measures * 0.4),
                key=key,
                thematic_material='primary_theme',
                character='recapitulation'
            ),
            Section(
                label='Recapitulation-S',
                measures=int(recap_measures * 0.6),
                key=key,  # Both themes in tonic
                thematic_material='secondary_theme',
                character='recapitulation'
            )
        ]
        
        self.sections = sections
        return sections
    
    def _get_related_key(self, key: str) -> str:
        """Get a related key (e.g., relative minor or subdominant)"""
        # Simplified - in practice would need full key relationships
        if key == 'C':
            return 'Am'  # Relative minor
        elif key == 'G':
            return 'Em'
        elif key == 'F':
            return 'Dm'
        else:
            return key
    
    def _get_contrasting_key(self, key: str) -> str:
        """Get a contrasting key (typically subdominant or mediant)"""
        if key == 'C':
            return 'F'  # Subdominant
        elif key == 'G':
            return 'C'
        elif key == 'F':
            return 'Bb'
        else:
            return key
    
    def _get_dominant_key(self, key: str) -> str:
        """Get the dominant key"""
        if key == 'C':
            return 'G'
        elif key == 'G':
            return 'D'
        elif key == 'F':
            return 'C'
        elif key == 'D':
            return 'A'
        else:
            return key
    
    def validate_form(self, sections: List[Section]) -> Dict:
        """
        Validate a form against Schoenberg's principles
        
        Returns:
            Dictionary with validation results and suggestions
        """
        validation = {
            'valid': True,
            'warnings': [],
            'suggestions': []
        }
        
        # Check for proper length distribution
        total = sum(s.measures for s in sections)
        if total != self.total_measures:
            validation['warnings'].append(
                f'Total measures ({total}) does not match expected ({self.total_measures})'
            )
        
        # Check for proper key relationships
        tonic_key = sections[0].key if sections else 'C'
        if sections and sections[-1].key != tonic_key:
            validation['suggestions'].append(
                'Consider ending in the tonic key for stronger closure'
            )
        
        # Check for balance
        if sections:
            longest = max(s.measures for s in sections)
            shortest = min(s.measures for s in sections)
            if longest > shortest * 3:
                validation['warnings'].append(
                    'Sections are imbalanced (longest > 3x shortest)'
                )
        
        return validation


# Public API
def construct_form(form_type: str, total_measures: int = 64, 
                  key: str = 'C') -> List[Dict]:
    """
    Construct a musical form using Schoenberg's principles
    
    Args:
        form_type: Type of form ('binary', 'ternary', 'rondo', 'sonata')
        total_measures: Total length in measures
        key: Starting key
    
    Returns:
        List of section dictionaries
    
    Example:
        >>> construct_form('ternary', total_measures=48, key='C')
        [
            {'label': 'A', 'measures': 16, 'key': 'C', ...},
            {'label': 'B', 'measures': 16, 'key': 'Am', ...},
            {'label': 'A', 'measures': 16, 'key': 'C', ...}
        ]
    """
    constructor = FormConstructor(total_measures)
    
    form_type_lower = form_type.lower()
    
    if form_type_lower == 'binary':
        sections = constructor.construct_binary_form(key)
    elif form_type_lower == 'ternary':
        sections = constructor.construct_ternary_form(key)
    elif form_type_lower == 'rondo':
        sections = constructor.construct_rondo_form(key)
    elif form_type_lower == 'sonata':
        sections = constructor.construct_sonata_form(key)
    else:
        # Default to ternary
        sections = constructor.construct_ternary_form(key)
    
    return [
        {
            'label': s.label,
            'measures': s.measures,
            'key': s.key,
            'thematic_material': s.thematic_material,
            'character': s.character
        }
        for s in sections
    ]


def validate_structure(sections: List[Dict], total_measures: int = 64) -> Dict:
    """
    Validate a musical structure against Schoenberg's principles
    
    Args:
        sections: List of section dictionaries
        total_measures: Expected total length
    
    Returns:
        Validation results with warnings and suggestions
    """
    constructor = FormConstructor(total_measures)
    
    # Convert dicts to Section objects
    section_objects = [
        Section(
            label=s.get('label', 'X'),
            measures=s.get('measures', 0),
            key=s.get('key', 'C'),
            thematic_material=s.get('thematic_material', 'unknown'),
            character=s.get('character', 'unknown')
        )
        for s in sections
    ]
    
    return constructor.validate_form(section_objects)
