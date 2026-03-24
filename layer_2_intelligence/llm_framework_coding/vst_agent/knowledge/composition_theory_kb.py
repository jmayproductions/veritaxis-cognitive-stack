"""Composition Theory Knowledge Base.

Comprehensive music theory for composition:
- Harmony theory (chords, progressions, voice leading)
- Melody theory (scales, intervals, motifs)
- Rhythm theory (time signatures, groove, patterns)

Production-ready music theory for JUCE VST development.
"""

from typing import Dict, List, Optional

# Harmony Theory
HARMONY_THEORY = {
    "chord_construction": {
        "description": "Chord types and construction",
        "types": ["Major", "Minor", "Diminished", "Augmented", "7ths", "Extensions"],
        "theory": """
Chord Construction:
- Triads: Root + 3rd + 5th
  * Major: R + M3 (4 semitones) + P5 (7 semitones)
  * Minor: R + m3 (3 semitones) + P5 (7 semitones)
  * Diminished: R + m3 + d5 (6 semitones)
  * Augmented: R + M3 + A5 (8 semitones)

- Seventh Chords: Add 7th above root
  * Major 7: Major triad + M7 (11 semitones)
  * Dominant 7: Major triad + m7 (10 semitones)
  * Minor 7: Minor triad + m7
  * Half-diminished: Diminished triad + m7

- Extensions: 9ths, 11ths, 13ths
  * Add9: Add major 2nd (9th)
  * Add11: Add perfect 4th (11th)
  * Add13: Add major 6th (13th)
""",
        "code": """
class ChordGenerator
{
public:
    enum ChordQuality
    {
        Major, Minor, Diminished, Augmented,
        Major7, Dominant7, Minor7, HalfDiminished7,
        Sus2, Sus4
    };
    
    std::vector<int> generateChord(int rootNote, ChordQuality quality)
    {
        std::vector<int> chord;
        chord.push_back(rootNote);  // Root
        
        switch (quality)
        {
            case Major:
                chord.push_back(rootNote + 4);   // Major 3rd
                chord.push_back(rootNote + 7);   // Perfect 5th
                break;
            
            case Minor:
                chord.push_back(rootNote + 3);   // Minor 3rd
                chord.push_back(rootNote + 7);   // Perfect 5th
                break;
            
            case Diminished:
                chord.push_back(rootNote + 3);   // Minor 3rd
                chord.push_back(rootNote + 6);   // Diminished 5th
                break;
            
            case Augmented:
                chord.push_back(rootNote + 4);   // Major 3rd
                chord.push_back(rootNote + 8);   // Augmented 5th
                break;
            
            case Major7:
                chord.push_back(rootNote + 4);   // Major 3rd
                chord.push_back(rootNote + 7);   // Perfect 5th
                chord.push_back(rootNote + 11);  // Major 7th
                break;
            
            case Dominant7:
                chord.push_back(rootNote + 4);   // Major 3rd
                chord.push_back(rootNote + 7);   // Perfect 5th
                chord.push_back(rootNote + 10);  // Minor 7th
                break;
            
            case Minor7:
                chord.push_back(rootNote + 3);   // Minor 3rd
                chord.push_back(rootNote + 7);   // Perfect 5th
                chord.push_back(rootNote + 10);  // Minor 7th
                break;
            
            case HalfDiminished7:
                chord.push_back(rootNote + 3);   // Minor 3rd
                chord.push_back(rootNote + 6);   // Diminished 5th
                chord.push_back(rootNote + 10);  // Minor 7th
                break;
            
            case Sus2:
                chord.push_back(rootNote + 2);   // Major 2nd
                chord.push_back(rootNote + 7);   // Perfect 5th
                break;
            
            case Sus4:
                chord.push_back(rootNote + 5);   // Perfect 4th
                chord.push_back(rootNote + 7);   // Perfect 5th
                break;
        }
        
        return chord;
    }
    
    std::vector<std::vector<int>> generateProgression(
        int rootNote, 
        const std::vector<int>& scaleDegrees,
        const std::vector<ChordQuality>& qualities)
    {
        std::vector<std::vector<int>> progression;
        std::vector<int> majorScale = {0, 2, 4, 5, 7, 9, 11};
        
        for (size_t i = 0; i < scaleDegrees.size(); ++i)
        {
            int degree = scaleDegrees[i] - 1;
            int chordRoot = rootNote + majorScale[degree % 7] + 12 * (degree / 7);
            progression.push_back(generateChord(chordRoot, qualities[i]));
        }
        
        return progression;
    }
};
"""
    },
    
    "progressions": {
        "description": "Common chord progressions",
        "examples": {
            "Pop": ["I-V-vi-IV", "I-IV-V", "vi-IV-I-V"],
            "Jazz": ["ii-V-I", "I-vi-ii-V", "iii-vi-ii-V-I"],
            "EDM": ["i-VI-III-VII", "i-v-VI-III"]
        }
    }
}

# Melody Theory
MELODY_THEORY = {
    "scales": {
        "description": "Scale systems and modes",
        "types": ["Major", "Minor", "Pentatonic", "Blues", "Modes", "Exotic"],
        "code": """
class ScaleGenerator
{
public:
    enum ScaleType
    {
        Major, NaturalMinor, HarmonicMinor, MelodicMinor,
        MajorPentatonic, MinorPentatonic,
        Blues,
        Dorian, Phrygian, Lydian, Mixolydian, Aeolian, Locrian,
        WholeTone, Chromatic
    };
    
    std::vector<int> generateScale(int rootNote, ScaleType type, int octaves = 1)
    {
        std::vector<int> intervals;
        
        switch (type)
        {
            case Major:
                intervals = {0, 2, 4, 5, 7, 9, 11};
                break;
            
            case NaturalMinor:
                intervals = {0, 2, 3, 5, 7, 8, 10};
                break;
            
            case HarmonicMinor:
                intervals = {0, 2, 3, 5, 7, 8, 11};
                break;
            
            case MelodicMinor:
                intervals = {0, 2, 3, 5, 7, 9, 11};
                break;
            
            case MajorPentatonic:
                intervals = {0, 2, 4, 7, 9};
                break;
            
            case MinorPentatonic:
                intervals = {0, 3, 5, 7, 10};
                break;
            
            case Blues:
                intervals = {0, 3, 5, 6, 7, 10};
                break;
            
            case Dorian:
                intervals = {0, 2, 3, 5, 7, 9, 10};
                break;
            
            case Phrygian:
                intervals = {0, 1, 3, 5, 7, 8, 10};
                break;
            
            case Lydian:
                intervals = {0, 2, 4, 6, 7, 9, 11};
                break;
            
            case Mixolydian:
                intervals = {0, 2, 4, 5, 7, 9, 10};
                break;
            
            case WholeTone:
                intervals = {0, 2, 4, 6, 8, 10};
                break;
            
            case Chromatic:
                intervals = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11};
                break;
        }
        
        std::vector<int> scale;
        for (int oct = 0; oct < octaves; ++oct)
        {
            for (int interval : intervals)
                scale.push_back(rootNote + interval + oct * 12);
        }
        
        scale.push_back(rootNote + octaves * 12);  // Add octave
        
        return scale;
    }
    
    int snapToScale(int midiNote, const std::vector<int>& scale)
    {
        int minDist = 127;
        int closestNote = midiNote;
        
        for (int scaleNote : scale)
        {
            int dist = std::abs(midiNote - scaleNote);
            if (dist < minDist)
            {
                minDist = dist;
                closestNote = scaleNote;
            }
        }
        
        return closestNote;
    }
};
"""
    },
    
    "melodic_development": {
        "description": "Techniques for developing melodies",
        "techniques": ["Sequence", "Inversion", "Retrograde", "Augmentation", "Diminution"],
        "code": """
class MelodicTools
{
public:
    enum ContourType
    {
        Ascending, Descending, Arch, Valley, Static
    };
    
    std::vector<int> generateRandomMelody(
        const std::vector<int>& scale,
        int numNotes,
        float stepwiseProb = 0.7f)
    {
        std::vector<int> melody;
        juce::Random random;
        
        int currentIndex = random.nextInt(static_cast<int>(scale.size()));
        melody.push_back(scale[currentIndex]);
        
        for (int i = 1; i < numNotes; ++i)
        {
            if (random.nextFloat() < stepwiseProb)
            {
                // Stepwise motion (±1 scale degree)
                int step = random.nextBool() ? 1 : -1;
                currentIndex = juce::jlimit(0, static_cast<int>(scale.size()) - 1, 
                                           currentIndex + step);
            }
            else
            {
                // Leap (±3-5 scale degrees)
                int leap = random.nextInt(juce::Range<int>(3, 6)) * 
                          (random.nextBool() ? 1 : -1);
                currentIndex = juce::jlimit(0, static_cast<int>(scale.size()) - 1,
                                           currentIndex + leap);
            }
            
            melody.push_back(scale[currentIndex]);
        }
        
        return melody;
    }
    
    std::vector<int> generateFromContour(
        const std::vector<int>& scale,
        ContourType contour,
        int numNotes)
    {
        std::vector<int> melody;
        int scaleSize = static_cast<int>(scale.size());
        
        for (int i = 0; i < numNotes; ++i)
        {
            float t = static_cast<float>(i) / (numNotes - 1);
            int index = 0;
            
            switch (contour)
            {
                case Ascending:
                    index = static_cast<int>(t * (scaleSize - 1));
                    break;
                
                case Descending:
                    index = static_cast<int>((1.0f - t) * (scaleSize - 1));
                    break;
                
                case Arch:
                    index = static_cast<int>(std::sin(t * juce::MathConstants<float>::pi) * 
                                            (scaleSize - 1));
                    break;
                
                case Valley:
                    index = static_cast<int>((1.0f - std::sin(t * juce::MathConstants<float>::pi)) * 
                                            (scaleSize - 1));
                    break;
                
                case Static:
                    index = scaleSize / 2;
                    break;
            }
            
            melody.push_back(scale[juce::jlimit(0, scaleSize - 1, index)]);
        }
        
        return melody;
    }
};
"""
    }
}

# Rhythm Theory
RHYTHM_THEORY = {
    "time_signatures": {
        "description": "Common time signatures and their characteristics",
        "signatures": {
            "4/4": "Common time - 4 beats per bar",
            "3/4": "Waltz time - 3 beats per bar",
            "6/8": "Compound duple - 2 beats (divided into 3)",
            "5/4": "Quintuple - 5 beats per bar",
            "7/8": "Irregular - 7 eighth notes per bar"
        }
    },
    
    "rhythm_patterns": {
        "description": "Rhythm generation and manipulation",
        "code": """
class RhythmGenerator
{
public:
    struct RhythmNote
    {
        int midiNote;
        float startTime;      // In beats
        float duration;       // In beats
        float velocity;
    };
    
    enum GrooveType
    {
        Straight, Swing, Shuffle, 
        HipHop, Trap, EDM, Rock
    };
    
    std::vector<RhythmNote> generateRhythmPattern(
        int numBeats,
        float density = 0.5f,  // 0-1, notes per beat
        int midiNote = 60)
    {
        std::vector<RhythmNote> pattern;
        juce::Random random;
        
        float subdivision = 0.25f;  // 16th notes
        int numSubdivisions = static_cast<int>(numBeats / subdivision);
        
        for (int i = 0; i < numSubdivisions; ++i)
        {
            if (random.nextFloat() < density)
            {
                RhythmNote note;
                note.midiNote = midiNote;
                note.startTime = i * subdivision;
                note.duration = subdivision;
                note.velocity = 0.6f + random.nextFloat() * 0.4f;
                
                pattern.push_back(note);
            }
        }
        
        return pattern;
    }
    
    std::vector<RhythmNote> generateDrumPattern(GrooveType groove, int numBars = 1)
    {
        std::vector<RhythmNote> pattern;
        int kick = 36, snare = 38, hihat = 42;
        
        switch (groove)
        {
            case Rock:
                // Four on the floor kick
                for (int bar = 0; bar < numBars; ++bar)
                {
                    for (int beat = 0; beat < 4; ++beat)
                    {
                        pattern.push_back({kick, bar * 4.0f + beat, 0.25f, 0.9f});
                        
                        if (beat % 2 == 1)
                            pattern.push_back({snare, bar * 4.0f + beat, 0.25f, 0.85f});
                        
                        // 8th note hi-hats
                        pattern.push_back({hihat, bar * 4.0f + beat, 0.125f, 0.6f});
                        pattern.push_back({hihat, bar * 4.0f + beat + 0.5f, 0.125f, 0.5f});
                    }
                }
                break;
            
            case EDM:
                // Four on the floor with offbeat hi-hats
                for (int bar = 0; bar < numBars; ++bar)
                {
                    for (int beat = 0; beat < 4; ++beat)
                    {
                        pattern.push_back({kick, bar * 4.0f + beat, 0.25f, 1.0f});
                        
                        if (beat % 2 == 1)
                            pattern.push_back({snare, bar * 4.0f + beat, 0.25f, 0.9f});
                        
                        // 16th note hi-hats
                        for (int sixteenth = 0; sixteenth < 4; ++sixteenth)
                        {
                            float time = bar * 4.0f + beat + sixteenth * 0.25f;
                            float vel = (sixteenth == 0) ? 0.7f : 0.5f;
                            pattern.push_back({hihat, time, 0.125f, vel});
                        }
                    }
                }
                break;
            
            case HipHop:
                // Boom-bap pattern
                for (int bar = 0; bar < numBars; ++bar)
                {
                    pattern.push_back({kick, bar * 4.0f + 0.0f, 0.25f, 0.95f});
                    pattern.push_back({snare, bar * 4.0f + 1.0f, 0.25f, 0.9f});
                    pattern.push_back({kick, bar * 4.0f + 2.5f, 0.125f, 0.7f});
                    pattern.push_back({snare, bar * 4.0f + 3.0f, 0.25f, 0.9f});
                    
                    // Shuffled hi-hats
                    for (int eighth = 0; eighth < 8; ++eighth)
                    {
                        float time = bar * 4.0f + eighth * 0.5f;
                        pattern.push_back({hihat, time, 0.125f, 0.6f});
                    }
                }
                break;
            
            case Trap:
                // Trap pattern with fast hi-hats
                for (int bar = 0; bar < numBars; ++bar)
                {
                    pattern.push_back({kick, bar * 4.0f + 0.0f, 0.25f, 1.0f});
                    pattern.push_back({kick, bar * 4.0f + 1.5f, 0.125f, 0.7f});
                    pattern.push_back({snare, bar * 4.0f + 2.0f, 0.25f, 0.9f});
                    
                    // 32nd note hi-hat rolls
                    for (int thirtysecond = 0; thirtysecond < 32; ++thirtysecond)
                    {
                        float time = bar * 4.0f + thirtysecond * 0.125f;
                        float vel = 0.4f + (thirtysecond % 4 == 0 ? 0.3f : 0.0f);
                        pattern.push_back({hihat, time, 0.0625f, vel});
                    }
                }
                break;
        }
        
        return pattern;
    }
    
    void applySwing(std::vector<RhythmNote>& pattern, float swingAmount = 0.66f)
    {
        // Swing delays every other subdivision
        for (auto& note : pattern)
        {
            float beat = note.startTime;
            float subdivision = beat - std::floor(beat);
            
            // If on an off-beat 8th note
            if (std::abs(subdivision - 0.5f) < 0.01f)
            {
                float swingDelay = (swingAmount - 0.5f) * 0.5f;
                note.startTime += swingDelay;
            }
        }
    }
    
    void quantize(std::vector<RhythmNote>& pattern, float gridSize = 0.25f, 
                  float strength = 1.0f)
    {
        for (auto& note : pattern)
        {
            float quantized = std::round(note.startTime / gridSize) * gridSize;
            note.startTime = note.startTime + (quantized - note.startTime) * strength;
        }
    }
    
    void humanize(std::vector<RhythmNote>& pattern, float timingVar = 0.02f,
                  float velocityVar = 0.1f)
    {
        juce::Random random;
        
        for (auto& note : pattern)
        {
            note.startTime += (random.nextFloat() * 2.0f - 1.0f) * timingVar;
            note.velocity = juce::jlimit(0.0f, 1.0f,
                note.velocity + (random.nextFloat() * 2.0f - 1.0f) * velocityVar);
        }
    }
    
    // Euclidean rhythm (Bjorklund algorithm)
    std::vector<bool> generateEuclideanRhythm(int steps, int pulses)
    {
        std::vector<bool> pattern(steps, false);
        
        if (pulses >= steps)
        {
            std::fill(pattern.begin(), pattern.end(), true);
            return pattern;
        }
        
        int bucket = 0;
        for (int i = 0; i < steps; ++i)
        {
            bucket += pulses;
            if (bucket >= steps)
            {
                bucket -= steps;
                pattern[i] = true;
            }
        }
        
        return pattern;
    }
};
"""
    }
}


class CompositionTheoryKnowledgeBase:
    """Knowledge base for music composition theory."""
    
    def __init__(self):
        self.harmony = HARMONY_THEORY
        self.melody = MELODY_THEORY
        self.rhythm = RHYTHM_THEORY
    
    def get_chord_construction(self) -> Optional[Dict]:
        """Get chord construction theory and code."""
        return self.harmony.get("chord_construction")
    
    def get_progressions(self) -> Optional[Dict]:
        """Get common chord progressions."""
        return self.harmony.get("progressions")
    
    def get_scales(self) -> Optional[Dict]:
        """Get scale systems and generation code."""
        return self.melody.get("scales")
    
    def get_melodic_development(self) -> Optional[Dict]:
        """Get melodic development techniques."""
        return self.melody.get("melodic_development")
    
    def get_time_signatures(self) -> Optional[Dict]:
        """Get time signature information."""
        return self.rhythm.get("time_signatures")
    
    def get_rhythm_patterns(self) -> Optional[Dict]:
        """Get rhythm generation code."""
        return self.rhythm.get("rhythm_patterns")
    
    def list_chord_types(self) -> List[str]:
        """List available chord types."""
        return ["Major", "Minor", "Diminished", "Augmented", 
                "Major7", "Dominant7", "Minor7", "Sus2", "Sus4"]
    
    def list_scale_types(self) -> List[str]:
        """List available scale types."""
        return ["Major", "Natural Minor", "Harmonic Minor", "Melodic Minor",
                "Pentatonic", "Blues", "Modes", "Whole Tone"]
    
    def list_groove_types(self) -> List[str]:
        """List available groove patterns."""
        return ["Straight", "Swing", "Rock", "EDM", "Hip-Hop", "Trap"]


__all__ = [
    'HARMONY_THEORY',
    'MELODY_THEORY',
    'RHYTHM_THEORY',
    'CompositionTheoryKnowledgeBase'
]
