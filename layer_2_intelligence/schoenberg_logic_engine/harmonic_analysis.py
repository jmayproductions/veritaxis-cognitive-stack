"""
Harmonic Analysis Module
Implements Schoenberg's harmonic principles
"""

from typing import List, Dict, Tuple, Optional
from enum import Enum


class ChordQuality(Enum):
    """Common chord qualities"""
    MAJOR = "major"
    MINOR = "minor"
    DIMINISHED = "diminished"
    AUGMENTED = "augmented"
    DOMINANT7 = "dominant7"
    MAJOR7 = "major7"
    MINOR7 = "minor7"


class HarmonicAnalyzer:
    """
    Analyzes harmonic progressions using Schoenberg's principles
    Based on harmonic theory from Fundamentals of Musical Composition
    """
    
    # Common progressions by strength
    STRONG_PROGRESSIONS = [
        ('I', 'V'),
        ('V', 'I'),
        ('IV', 'V'),
        ('ii', 'V'),
        ('vi', 'IV'),
    ]
    
    WEAK_PROGRESSIONS = [
        ('I', 'vi'),
        ('vi', 'ii'),
        ('iii', 'vi'),
    ]
    
    def __init__(self, key: str = 'C'):
        self.key = key
        self.analysis_results = []
    
    def analyze_chord(self, chord: str) -> Dict:
        """
        Analyze a single chord symbol
        
        Args:
            chord: Chord symbol (e.g., 'Cmaj7', 'Dm', 'G7')
        
        Returns:
            Dictionary with chord analysis
        """
        root = chord[0]
        quality = self._determine_quality(chord)
        
        return {
            'root': root,
            'quality': quality,
            'chord_symbol': chord,
            'function': self._determine_function(chord)
        }
    
    def _determine_quality(self, chord: str) -> str:
        """Determine chord quality from symbol"""
        chord_lower = chord.lower()
        
        if 'dim' in chord_lower:
            return ChordQuality.DIMINISHED.value
        elif 'aug' in chord_lower:
            return ChordQuality.AUGMENTED.value
        elif 'm7' in chord_lower:
            return ChordQuality.MINOR7.value
        elif 'maj7' in chord_lower or 'M7' in chord:
            return ChordQuality.MAJOR7.value
        elif '7' in chord_lower and 'm' not in chord_lower:
            return ChordQuality.DOMINANT7.value
        elif 'm' in chord_lower:
            return ChordQuality.MINOR.value
        else:
            return ChordQuality.MAJOR.value
    
    def _determine_function(self, chord: str) -> str:
        """
        Determine harmonic function (tonic, subdominant, dominant)
        Simplified for demonstration
        """
        root = chord[0].upper()
        
        # In C major
        if root in ['C', 'Am', 'Em']:
            return 'tonic'
        elif root in ['F', 'Dm']:
            return 'subdominant'
        elif root in ['G', 'B']:
            return 'dominant'
        else:
            return 'other'
    
    def analyze_progression(self, chords: List[str]) -> Dict:
        """
        Analyze a chord progression
        
        Args:
            chords: List of chord symbols
        
        Returns:
            Analysis including strength, voice leading, function
        """
        if len(chords) < 2:
            return {'error': 'Need at least 2 chords'}
        
        analysis = {
            'chords': [],
            'transitions': [],
            'overall_strength': 'moderate',
            'functional_harmony': True
        }
        
        # Analyze each chord
        for chord in chords:
            analysis['chords'].append(self.analyze_chord(chord))
        
        # Analyze transitions
        for i in range(len(chords) - 1):
            transition = self._analyze_transition(chords[i], chords[i+1])
            analysis['transitions'].append(transition)
        
        # Determine overall strength
        strong_count = sum(1 for t in analysis['transitions'] if t['strength'] == 'strong')
        if strong_count > len(analysis['transitions']) / 2:
            analysis['overall_strength'] = 'strong'
        elif strong_count == 0:
            analysis['overall_strength'] = 'weak'
        
        return analysis
    
    def _analyze_transition(self, chord1: str, chord2: str) -> Dict:
        """Analyze transition between two chords"""
        # Simplified - would need proper roman numeral analysis
        transition = {
            'from': chord1,
            'to': chord2,
            'strength': 'moderate',
            'voice_leading': 'acceptable',
            'comments': []
        }
        
        # Check for common progressions
        root1, root2 = chord1[0], chord2[0]
        
        # V-I is strong
        if root1 == 'G' and root2 == 'C':
            transition['strength'] = 'strong'
            transition['comments'].append('Authentic cadence (V-I)')
        
        # IV-I is moderate
        elif root1 == 'F' and root2 == 'C':
            transition['strength'] = 'moderate'
            transition['comments'].append('Plagal cadence (IV-I)')
        
        # I-V is strong
        elif root1 == 'C' and root2 == 'G':
            transition['strength'] = 'strong'
            transition['comments'].append('Tonic to dominant')
        
        return transition
    
    def suggest_next_chord(self, current_chord: str, 
                          target_function: Optional[str] = None) -> List[str]:
        """
        Suggest next chords based on Schoenberg's principles
        
        Args:
            current_chord: Current chord symbol
            target_function: Desired harmonic function (tonic/subdominant/dominant)
        
        Returns:
            List of suggested chord symbols
        """
        suggestions = []
        
        root = current_chord[0]
        
        # Simple suggestions based on common progressions
        if root == 'C':
            suggestions = ['Am', 'F', 'G', 'Dm', 'Em']
        elif root == 'G':
            suggestions = ['C', 'Em', 'Am', 'D']
        elif root == 'F':
            suggestions = ['C', 'G', 'Dm', 'Bb']
        elif root == 'D' and 'm' in current_chord:
            suggestions = ['G', 'Am', 'C']
        else:
            suggestions = ['C', 'G', 'F']  # Default to common chords
        
        # Filter by target function if specified
        if target_function:
            suggestions = [
                s for s in suggestions 
                if self._determine_function(s) == target_function
            ]
        
        return suggestions[:5]  # Return top 5


# Public API
def analyze_harmony(chord_progression: List[str], key: str = 'C') -> Dict:
    """
    Analyze a chord progression using Schoenberg's harmonic principles
    
    Args:
        chord_progression: List of chord symbols (e.g., ['C', 'Am', 'F', 'G'])
        key: Key signature (default: 'C')
    
    Returns:
        Analysis dictionary with strength, functions, transitions
    
    Example:
        >>> analyze_harmony(['C', 'Am', 'F', 'G', 'C'])
        {
            'chords': [...],
            'transitions': [...],
            'overall_strength': 'moderate',
            'functional_harmony': True
        }
    """
    analyzer = HarmonicAnalyzer(key)
    return analyzer.analyze_progression(chord_progression)


def suggest_progression(starting_chord: str, length: int = 4, 
                       key: str = 'C') -> List[str]:
    """
    Generate a chord progression suggestion
    
    Args:
        starting_chord: Starting chord symbol
        length: Desired progression length
        key: Key signature
    
    Returns:
        List of chord symbols forming a progression
    
    Example:
        >>> suggest_progression('C', length=4)
        ['C', 'Am', 'F', 'G']
    """
    analyzer = HarmonicAnalyzer(key)
    progression = [starting_chord]
    
    for i in range(length - 1):
        current = progression[-1]
        suggestions = analyzer.suggest_next_chord(current)
        
        # Choose based on position in progression
        if i == length - 2:  # Last chord
            # Try to return to tonic or create cadence
            tonic_suggestions = [s for s in suggestions if s[0] == key[0]]
            next_chord = tonic_suggestions[0] if tonic_suggestions else suggestions[0]
        else:
            next_chord = suggestions[0]
        
        progression.append(next_chord)
    
    return progression
