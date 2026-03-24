"""
Theme Development Module
Implements Schoenberg's principles for thematic construction and variation
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Motif:
    """Represents a musical motif"""
    notes: List[str]  # e.g., ['C', 'D', 'E']
    rhythm: List[float]  # e.g., [0.25, 0.25, 0.5] for quarter, quarter, half
    dynamics: Optional[str] = 'mf'
    
    def __repr__(self):
        return f"Motif(notes={self.notes}, rhythm={self.rhythm})"


class ThemeDeveloper:
    """
    Implements Schoenberg's theme development techniques
    Based on chapters I-XII of Fundamentals of Musical Composition
    """
    
    VARIATION_TYPES = [
        'rhythmic',
        'melodic',
        'harmonic',
        'intervallic',
        'transposition',
        'retrograde',
        'inversion'
    ]
    
    def __init__(self):
        self.original_motif = None
        self.variations = []
    
    def create_motif(self, notes: List[str], rhythm: List[float]) -> Motif:
        """Create a new musical motif"""
        if len(notes) != len(rhythm):
            raise ValueError("Notes and rhythm must have same length")
        return Motif(notes=notes, rhythm=rhythm)
    
    def apply_rhythmic_variation(self, motif: Motif) -> Motif:
        """
        Apply rhythmic variation while preserving melodic contour
        Schoenberg principle: rhythm can be varied independently
        """
        new_rhythm = []
        for r in motif.rhythm:
            # Example: halve or double rhythmic values
            import random
            factor = random.choice([0.5, 2.0])
            new_rhythm.append(r * factor)
        
        return Motif(
            notes=motif.notes.copy(),
            rhythm=new_rhythm,
            dynamics=motif.dynamics
        )
    
    def apply_melodic_variation(self, motif: Motif, interval_change: int = 1) -> Motif:
        """
        Apply melodic variation by changing intervals
        Schoenberg principle: intervallic relationships can be expanded/contracted
        """
        note_mapping = {
            'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11
        }
        reverse_mapping = {v: k for k, v in note_mapping.items()}
        
        new_notes = []
        for note in motif.notes:
            if note in note_mapping:
                midi_val = note_mapping[note]
                new_midi = (midi_val + interval_change) % 12
                new_note = reverse_mapping.get(new_midi, note)
                new_notes.append(new_note)
            else:
                new_notes.append(note)
        
        return Motif(
            notes=new_notes,
            rhythm=motif.rhythm.copy(),
            dynamics=motif.dynamics
        )
    
    def apply_transposition(self, motif: Motif, semitones: int) -> Motif:
        """
        Transpose the motif by a given number of semitones
        Schoenberg principle: transposition maintains structural relationships
        """
        # Simplified transposition (in practice, would need full chromatic mapping)
        note_mapping = {
            'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5,
            'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11
        }
        reverse_mapping = {v: k for k, v in note_mapping.items()}
        
        new_notes = []
        for note in motif.notes:
            if note in note_mapping:
                midi_val = note_mapping[note]
                new_midi = (midi_val + semitones) % 12
                new_note = reverse_mapping[new_midi]
                new_notes.append(new_note)
            else:
                new_notes.append(note)
        
        return Motif(
            notes=new_notes,
            rhythm=motif.rhythm.copy(),
            dynamics=motif.dynamics
        )
    
    def apply_retrograde(self, motif: Motif) -> Motif:
        """
        Reverse the motif (retrograde)
        Schoenberg principle: retrograde preserves material in reverse
        """
        return Motif(
            notes=motif.notes[::-1],
            rhythm=motif.rhythm[::-1],
            dynamics=motif.dynamics
        )
    
    def apply_inversion(self, motif: Motif) -> Motif:
        """
        Invert the melodic intervals
        Schoenberg principle: inversion maintains intervallic structure
        """
        if len(motif.notes) < 2:
            return motif
        
        note_mapping = {
            'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11
        }
        reverse_mapping = {v: k for k, v in note_mapping.items()}
        
        # Calculate intervals
        midi_notes = [note_mapping.get(n, 0) for n in motif.notes]
        intervals = [midi_notes[i+1] - midi_notes[i] for i in range(len(midi_notes)-1)]
        
        # Invert intervals
        inverted_intervals = [-i for i in intervals]
        
        # Reconstruct notes
        new_midi = [midi_notes[0]]
        for interval in inverted_intervals:
            new_midi.append(new_midi[-1] + interval)
        
        new_notes = [reverse_mapping.get(m % 12, 'C') for m in new_midi]
        
        return Motif(
            notes=new_notes,
            rhythm=motif.rhythm.copy(),
            dynamics=motif.dynamics
        )
    
    def develop_theme(self, motif: Motif, variations: List[str]) -> List[Motif]:
        """
        Develop a theme using specified variation techniques
        
        Args:
            motif: The original motif
            variations: List of variation types to apply
        
        Returns:
            List of varied motifs
        """
        self.original_motif = motif
        self.variations = [motif]  # Start with original
        
        for var_type in variations:
            if var_type == 'rhythmic':
                self.variations.append(self.apply_rhythmic_variation(motif))
            elif var_type == 'melodic':
                self.variations.append(self.apply_melodic_variation(motif))
            elif var_type == 'transposition':
                self.variations.append(self.apply_transposition(motif, 7))  # Perfect 5th
            elif var_type == 'retrograde':
                self.variations.append(self.apply_retrograde(motif))
            elif var_type == 'inversion':
                self.variations.append(self.apply_inversion(motif))
        
        return self.variations


# Public API
def develop_theme(notes: List[str], rhythm: List[float], 
                  variation_types: List[str]) -> List[Dict]:
    """
    Develop a musical theme using Schoenberg's principles
    
    Args:
        notes: List of note names (e.g., ['C', 'D', 'E'])
        rhythm: List of rhythmic values (e.g., [0.25, 0.25, 0.5])
        variation_types: Types of variations to apply
    
    Returns:
        List of varied motifs as dictionaries
    """
    developer = ThemeDeveloper()
    motif = developer.create_motif(notes, rhythm)
    variations = developer.develop_theme(motif, variation_types)
    
    return [
        {
            'notes': v.notes,
            'rhythm': v.rhythm,
            'dynamics': v.dynamics
        }
        for v in variations
    ]


def apply_variation(motif_dict: Dict, variation_type: str) -> Dict:
    """
    Apply a single variation to a motif
    
    Args:
        motif_dict: Dictionary with 'notes' and 'rhythm' keys
        variation_type: Type of variation to apply
    
    Returns:
        New motif dictionary
    """
    developer = ThemeDeveloper()
    motif = Motif(
        notes=motif_dict['notes'],
        rhythm=motif_dict['rhythm'],
        dynamics=motif_dict.get('dynamics', 'mf')
    )
    
    if variation_type == 'rhythmic':
        result = developer.apply_rhythmic_variation(motif)
    elif variation_type == 'melodic':
        result = developer.apply_melodic_variation(motif)
    elif variation_type == 'transposition':
        result = developer.apply_transposition(motif, 7)
    elif variation_type == 'retrograde':
        result = developer.apply_retrograde(motif)
    elif variation_type == 'inversion':
        result = developer.apply_inversion(motif)
    else:
        result = motif
    
    return {
        'notes': result.notes,
        'rhythm': result.rhythm,
        'dynamics': result.dynamics
    }
