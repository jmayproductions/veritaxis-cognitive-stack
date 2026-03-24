"""
Music Theory and Composition Knowledge Base
Contains fundamental music theory principles and composition techniques
"""

class MusicTheoryCompositionKnowledgeBase:
    """Knowledge base for music theory, harmony, and composition"""
    
    def __init__(self):
        self.knowledge = {
            "scale_theory": {
                "description": "Scale construction and analysis",
                "features": [
                    "Major and minor scale generation",
                    "Modal scales (Dorian, Phrygian, Lydian, etc.)",
                    "Chromatic scale",
                    "Pentatonic and blues scales",
                    "Whole tone and diminished scales",
                    "Scale degree analysis",
                    "Interval calculation",
                    "Enharmonic equivalents"
                ],
                "code": """
// Scale Generator and Analyzer
class ScaleGenerator
{
public:
    enum ScaleType
    {
        Major,
        NaturalMinor,
        HarmonicMinor,
        MelodicMinor,
        Dorian,
        Phrygian,
        Lydian,
        Mixolydian,
        Aeolian,
        Locrian,
        Chromatic,
        MajorPentatonic,
        MinorPentatonic,
        Blues,
        WholeTone,
        Diminished
    };
    
    std::vector<int> generateScale(int rootNote, ScaleType type)
    {
        // Generate scale intervals from root note
        // Returns MIDI note numbers
        
        std::vector<int> intervals = getScaleIntervals(type);
        std::vector<int> scale;
        
        for (int interval : intervals)
        {
            scale.push_back(rootNote + interval);
        }
        
        return scale;
    }
    
    std::vector<int> getScaleIntervals(ScaleType type)
    {
        // Return semitone intervals for each scale type
        
        switch (type)
        {
            case Major:
                // W-W-H-W-W-W-H (Whole-Whole-Half pattern)
                return {0, 2, 4, 5, 7, 9, 11, 12};
            
            case NaturalMinor:
                // W-H-W-W-H-W-W
                return {0, 2, 3, 5, 7, 8, 10, 12};
            
            case HarmonicMinor:
                // W-H-W-W-H-W+H-H (raised 7th)
                return {0, 2, 3, 5, 7, 8, 11, 12};
            
            case MelodicMinor:
                // Ascending: W-H-W-W-W-W-H (raised 6th and 7th)
                return {0, 2, 3, 5, 7, 9, 11, 12};
            
            case Dorian:
                // Mode II of major scale
                return {0, 2, 3, 5, 7, 9, 10, 12};
            
            case Phrygian:
                // Mode III of major scale
                return {0, 1, 3, 5, 7, 8, 10, 12};
            
            case Lydian:
                // Mode IV of major scale (raised 4th)
                return {0, 2, 4, 6, 7, 9, 11, 12};
            
            case Mixolydian:
                // Mode V of major scale (lowered 7th)
                return {0, 2, 4, 5, 7, 9, 10, 12};
            
            case Locrian:
                // Mode VII of major scale (diminished)
                return {0, 1, 3, 5, 6, 8, 10, 12};
            
            case MajorPentatonic:
                // 5-note scale (omit 4th and 7th)
                return {0, 2, 4, 7, 9, 12};
            
            case MinorPentatonic:
                // 5-note scale
                return {0, 3, 5, 7, 10, 12};
            
            case Blues:
                // Minor pentatonic + blue note (b5)
                return {0, 3, 5, 6, 7, 10, 12};
            
            case WholeTone:
                // All whole steps (6 notes per octave)
                return {0, 2, 4, 6, 8, 10, 12};
            
            case Diminished:
                // Alternating whole-half steps (8 notes)
                return {0, 2, 3, 5, 6, 8, 9, 11, 12};
            
            case Chromatic:
                // All 12 semitones
                return {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12};
            
            default:
                return {0, 2, 4, 5, 7, 9, 11, 12}; // Default to major
        }
    }
    
    int getScaleDegree(int note, const std::vector<int>& scale)
    {
        // Find which scale degree a note is (1-7)
        // Returns 0 if note is not in scale
        
        int normalizedNote = note % 12;
        
        for (size_t i = 0; i < scale.size(); ++i)
        {
            if (scale[i] % 12 == normalizedNote)
            {
                return static_cast<int>(i) + 1; // 1-indexed
            }
        }
        
        return 0; // Not in scale
    }
    
    bool isInScale(int note, const std::vector<int>& scale)
    {
        int normalizedNote = note % 12;
        
        for (int scaleNote : scale)
        {
            if (scaleNote % 12 == normalizedNote)
            {
                return true;
            }
        }
        
        return false;
    }
    
    int quantizeToScale(int note, const std::vector<int>& scale)
    {
        // Snap a note to the nearest note in the scale
        
        if (isInScale(note, scale))
        {
            return note; // Already in scale
        }
        
        // Find nearest scale note
        int minDistance = 12;
        int closestNote = note;
        
        for (int scaleNote : scale)
        {
            // Check all octaves
            for (int octave = -2; octave <= 2; ++octave)
            {
                int testNote = scaleNote + (octave * 12);
                int distance = std::abs(testNote - note);
                
                if (distance < minDistance)
                {
                    minDistance = distance;
                    closestNote = testNote;
                }
            }
        }
        
        return closestNote;
    }
};
"""
            },
            
            "chord_theory": {
                "description": "Chord construction and voicing",
                "features": [
                    "Triad construction (major, minor, diminished, augmented)",
                    "Seventh chords (maj7, min7, dom7, dim7, half-dim)",
                    "Extended chords (9th, 11th, 13th)",
                    "Chord inversions",
                    "Voice leading",
                    "Chord progressions",
                    "Functional harmony analysis",
                    "Chord-scale relationships"
                ],
                "code": """
// Chord Builder and Analyzer
class ChordBuilder
{
public:
    enum ChordType
    {
        Major,              // 1-3-5
        Minor,              // 1-b3-5
        Diminished,         // 1-b3-b5
        Augmented,          // 1-3-#5
        Sus2,               // 1-2-5
        Sus4,               // 1-4-5
        Major7,             // 1-3-5-7
        Minor7,             // 1-b3-5-b7
        Dominant7,          // 1-3-5-b7
        MinorMajor7,        // 1-b3-5-7
        Diminished7,        // 1-b3-b5-bb7
        HalfDiminished7,    // 1-b3-b5-b7
        Augmented7,         // 1-3-#5-b7
        Major9,             // 1-3-5-7-9
        Minor9,             // 1-b3-5-b7-9
        Dominant9,          // 1-3-5-b7-9
        Major11,            // 1-3-5-7-9-11
        Dominant13          // 1-3-5-b7-9-11-13
    };
    
    std::vector<int> buildChord(int rootNote, ChordType type)
    {
        std::vector<int> intervals = getChordIntervals(type);
        std::vector<int> chord;
        
        for (int interval : intervals)
        {
            chord.push_back(rootNote + interval);
        }
        
        return chord;
    }
    
    std::vector<int> getChordIntervals(ChordType type)
    {
        // Return semitone intervals for chord tones
        
        switch (type)
        {
            case Major:
                return {0, 4, 7}; // Root, major 3rd, perfect 5th
            
            case Minor:
                return {0, 3, 7}; // Root, minor 3rd, perfect 5th
            
            case Diminished:
                return {0, 3, 6}; // Root, minor 3rd, diminished 5th
            
            case Augmented:
                return {0, 4, 8}; // Root, major 3rd, augmented 5th
            
            case Sus2:
                return {0, 2, 7}; // Root, major 2nd, perfect 5th
            
            case Sus4:
                return {0, 5, 7}; // Root, perfect 4th, perfect 5th
            
            case Major7:
                return {0, 4, 7, 11}; // Major triad + major 7th
            
            case Minor7:
                return {0, 3, 7, 10}; // Minor triad + minor 7th
            
            case Dominant7:
                return {0, 4, 7, 10}; // Major triad + minor 7th
            
            case MinorMajor7:
                return {0, 3, 7, 11}; // Minor triad + major 7th
            
            case Diminished7:
                return {0, 3, 6, 9}; // Diminished triad + diminished 7th
            
            case HalfDiminished7:
                return {0, 3, 6, 10}; // Diminished triad + minor 7th
            
            case Augmented7:
                return {0, 4, 8, 10}; // Augmented triad + minor 7th
            
            case Major9:
                return {0, 4, 7, 11, 14}; // Major7 + major 9th
            
            case Minor9:
                return {0, 3, 7, 10, 14}; // Minor7 + major 9th
            
            case Dominant9:
                return {0, 4, 7, 10, 14}; // Dom7 + major 9th
            
            case Major11:
                return {0, 4, 7, 11, 14, 17}; // Major9 + perfect 11th
            
            case Dominant13:
                return {0, 4, 7, 10, 14, 21}; // Dom9 + major 13th (often omit 11)
            
            default:
                return {0, 4, 7}; // Default to major triad
        }
    }
    
    std::vector<int> invertChord(const std::vector<int>& chord, int inversion)
    {
        // Create chord inversions
        // inversion 0 = root position
        // inversion 1 = first inversion (3rd in bass)
        // inversion 2 = second inversion (5th in bass)
        
        std::vector<int> inverted = chord;
        
        for (int i = 0; i < inversion; ++i)
        {
            // Move lowest note up an octave
            if (!inverted.empty())
            {
                int lowest = inverted[0];
                inverted.erase(inverted.begin());
                inverted.push_back(lowest + 12);
            }
        }
        
        return inverted;
    }
    
    std::vector<int> voiceChord(const std::vector<int>& chord, int octaveRange = 2)
    {
        // Spread chord tones across octaves for better voicing
        std::vector<int> voiced;
        
        int octaveOffset = 0;
        for (size_t i = 0; i < chord.size(); ++i)
        {
            // Spread voicing to avoid mud
            if (i > 0 && (chord[i] - voiced.back()) > 7)
            {
                octaveOffset += 12;
            }
            
            voiced.push_back(chord[i] + octaveOffset);
        }
        
        return voiced;
    }
    
    ChordType analyzeChord(const std::vector<int>& notes)
    {
        // Analyze a set of notes and determine chord type
        
        if (notes.size() < 2)
            return Major; // Not enough notes
        
        // Normalize to root position
        std::vector<int> normalized;
        int root = notes[0];
        
        for (int note : notes)
        {
            normalized.push_back((note - root) % 12);
        }
        
        std::sort(normalized.begin(), normalized.end());
        
        // Compare against known chord patterns
        if (normalized == std::vector<int>{0, 4, 7})
            return Major;
        else if (normalized == std::vector<int>{0, 3, 7})
            return Minor;
        else if (normalized == std::vector<int>{0, 3, 6})
            return Diminished;
        else if (normalized == std::vector<int>{0, 4, 8})
            return Augmented;
        else if (normalized == std::vector<int>{0, 4, 7, 10})
            return Dominant7;
        else if (normalized == std::vector<int>{0, 4, 7, 11})
            return Major7;
        else if (normalized == std::vector<int>{0, 3, 7, 10})
            return Minor7;
        
        return Major; // Default
    }
};
"""
            },
            
            "harmonic_progression": {
                "description": "Chord progression generation and analysis",
                "features": [
                    "Common progressions (I-IV-V, ii-V-I, etc.)",
                    "Circle of fifths navigation",
                    "Diatonic chord functions",
                    "Secondary dominants",
                    "Modal interchange",
                    "Cadence types",
                    "Harmonic rhythm",
                    "Reharmonization techniques"
                ],
                "code": """
// Harmonic Progression Generator
class ProgressionGenerator
{
public:
    enum Function
    {
        Tonic,          // I, vi (stable, home)
        Subdominant,    // IV, ii (away from home)
        Dominant,       // V, vii° (tension, leading to tonic)
        Predominant     // IV, ii (prepares dominant)
    };
    
    struct ChordProgression
    {
        std::vector<int> chordRoots;      // Root notes
        std::vector<ChordBuilder::ChordType> chordTypes;
        std::vector<Function> functions;
    };
    
    ChordProgression generateProgression(int key, const std::string& pattern)
    {
        // Generate chord progression from Roman numeral pattern
        // Example: "I-IV-V-I" or "ii-V-I" or "I-vi-IV-V"
        
        ChordProgression progression;
        
        // Parse pattern and build chords
        std::vector<std::string> numerals = parsePattern(pattern);
        
        for (const auto& numeral : numerals)
        {
            int degree = romanToScale(numeral);
            bool isMinor = std::islower(numeral[0]);
            
            int root = key + getDiatonicInterval(degree);
            ChordBuilder::ChordType type = isMinor ? 
                ChordBuilder::Minor : ChordBuilder::Major;
            
            progression.chordRoots.push_back(root);
            progression.chordTypes.push_back(type);
            progression.functions.push_back(analyzeFunction(degree));
        }
        
        return progression;
    }
    
    int getDiatonicInterval(int degree)
    {
        // Get interval from tonic for each scale degree
        std::array<int, 8> intervals = {0, 0, 2, 4, 5, 7, 9, 11};
        return intervals[degree];
    }
    
    Function analyzeFunction(int degree)
    {
        // Determine harmonic function of scale degree
        switch (degree)
        {
            case 1: // I
            case 6: // vi
                return Tonic;
            
            case 2: // ii
            case 4: // IV
                return Subdominant;
            
            case 5: // V
            case 7: // vii°
                return Dominant;
            
            default:
                return Tonic;
        }
    }
    
    ChordProgression commonProgression(int key, const std::string& name)
    {
        // Return common chord progressions
        
        if (name == "12-bar-blues")
        {
            // I-I-I-I-IV-IV-I-I-V-IV-I-V
            return generateProgression(key, "I-I-I-I-IV-IV-I-I-V-IV-I-V");
        }
        else if (name == "pop")
        {
            // I-V-vi-IV (very common in pop music)
            return generateProgression(key, "I-V-vi-IV");
        }
        else if (name == "jazz-turnaround")
        {
            // I-vi-ii-V
            return generateProgression(key, "I-vi-ii-V");
        }
        else if (name == "jazz-251")
        {
            // ii-V-I (fundamental jazz progression)
            return generateProgression(key, "ii-V-I");
        }
        else if (name == "andalusian")
        {
            // i-VII-VI-V (Phrygian progression)
            return generateProgression(key, "i-VII-VI-V");
        }
        else if (name == "royal-road")
        {
            // IVΔ7-V7-iii7-vi (Japanese pop)
            return generateProgression(key, "IV-V-iii-vi");
        }
        
        // Default: I-IV-V-I
        return generateProgression(key, "I-IV-V-I");
    }
    
    int getSecondaryDominant(int targetDegree, int key)
    {
        // Secondary dominant: V7 of target degree
        // Example: V/V (dominant of the dominant)
        
        int targetRoot = key + getDiatonicInterval(targetDegree);
        int dominantRoot = targetRoot + 7; // Perfect 5th above target
        
        return dominantRoot;
    }
    
    void applyModalInterchange(ChordProgression& progression, int chordIndex)
    {
        // Borrow chords from parallel minor/major
        // Example: bVI in major (borrowed from minor)
        
        if (chordIndex >= 0 && chordIndex < static_cast<int>(progression.chordTypes.size()))
        {
            // Convert major chord to borrowed minor chord
            if (progression.chordTypes[chordIndex] == ChordBuilder::Major)
            {
                progression.chordTypes[chordIndex] = ChordBuilder::Minor;
            }
        }
    }
    
private:
    std::vector<std::string> parsePattern(const std::string& pattern)
    {
        // Parse "I-IV-V-I" into vector of numerals
        std::vector<std::string> result;
        std::string current;
        
        for (char c : pattern)
        {
            if (c == '-')
            {
                if (!current.empty())
                {
                    result.push_back(current);
                    current.clear();
                }
            }
            else
            {
                current += c;
            }
        }
        
        if (!current.empty())
        {
            result.push_back(current);
        }
        
        return result;
    }
    
    int romanToScale(const std::string& numeral)
    {
        // Convert Roman numeral to scale degree (1-7)
        char first = std::toupper(numeral[0]);
        
        switch (first)
        {
            case 'I': return (numeral.length() == 3 && numeral[1] == 'I') ? 3 : 1;
            case 'V': return (numeral.length() == 3 && numeral[1] == 'I') ? 7 : 5;
            case 'I': return 1;
            case 'V': return 5;
            default: return 1;
        }
    }
};
"""
            },
            
            "melody_generation": {
                "description": "Melodic phrase construction and development",
                "features": [
                    "Motif development",
                    "Sequence and transposition",
                    "Melodic contour analysis",
                    "Step vs leap motion",
                    "Tension and resolution",
                    "Phrase structure (antecedent/consequent)",
                    "Melodic rhythm patterns",
                    "Call and response"
                ],
                "code": """
// Melody Generator and Analyzer
class MelodyGenerator
{
public:
    enum MotionType
    {
        Step,        // Move by scale step (1-2 semitones)
        Leap,        // Jump by interval > 2 semitones
        Repeat       // Same note
    };
    
    struct MelodicPhrase
    {
        std::vector<int> notes;           // MIDI note numbers
        std::vector<float> durations;     // Note durations in beats
        std::vector<float> velocities;    // Note velocities
        int phraseLength;                 // Total length in beats
    };
    
    MelodicPhrase generatePhrase(const std::vector<int>& scale, int length = 8)
    {
        MelodicPhrase phrase;
        phrase.phraseLength = length;
        
        // Start on tonic
        int currentNote = scale[0] + 60; // Middle C octave
        
        for (int i = 0; i < length; ++i)
        {
            // Choose next note based on melodic contour
            MotionType motion = chooseMotion(i, length);
            currentNote = generateNextNote(currentNote, scale, motion);
            
            phrase.notes.push_back(currentNote);
            phrase.durations.push_back(1.0f); // Quarter notes
            phrase.velocities.push_back(0.7f + (rand() % 30) / 100.0f);
        }
        
        // End on tonic for resolution
        phrase.notes.back() = scale[0] + 60;
        
        return phrase;
    }
    
    MotionType chooseMotion(int position, int length)
    {
        // Create contour: arc shape (rise then fall)
        float progress = static_cast<float>(position) / length;
        
        if (progress < 0.5f)
        {
            // First half: generally rising
            return (rand() % 100 < 60) ? Step : Leap;
        }
        else
        {
            // Second half: generally falling
            return (rand() % 100 < 70) ? Step : Leap;
        }
    }
    
    int generateNextNote(int currentNote, const std::vector<int>& scale, MotionType motion)
    {
        int direction = (rand() % 2 == 0) ? 1 : -1; // Up or down
        
        switch (motion)
        {
            case Step:
            {
                // Move to adjacent scale note
                int currentIndex = findScaleIndex(currentNote, scale);
                int nextIndex = currentIndex + direction;
                nextIndex = juce::jlimit(0, static_cast<int>(scale.size()) - 1, nextIndex);
                return scale[nextIndex] + (currentNote / 12) * 12;
            }
            
            case Leap:
            {
                // Jump 3-5 scale degrees
                int interval = 3 + (rand() % 3); // 3, 4, or 5 scale degrees
                int currentIndex = findScaleIndex(currentNote, scale);
                int nextIndex = currentIndex + (direction * interval);
                nextIndex = juce::jlimit(0, static_cast<int>(scale.size()) - 1, nextIndex);
                return scale[nextIndex] + (currentNote / 12) * 12;
            }
            
            case Repeat:
            default:
                return currentNote;
        }
    }
    
    int findScaleIndex(int note, const std::vector<int>& scale)
    {
        int normalized = note % 12;
        
        for (size_t i = 0; i < scale.size(); ++i)
        {
            if (scale[i] % 12 == normalized)
            {
                return static_cast<int>(i);
            }
        }
        
        return 0;
    }
    
    MelodicPhrase developMotif(const MelodicPhrase& motif, const std::string& technique)
    {
        // Develop a melodic motif using various techniques
        MelodicPhrase developed = motif;
        
        if (technique == "transpose")
        {
            // Transpose up or down
            int transposition = (rand() % 7) - 3; // -3 to +3 semitones
            for (int& note : developed.notes)
            {
                note += transposition;
            }
        }
        else if (technique == "invert")
        {
            // Mirror around starting note
            int pivot = motif.notes[0];
            for (int& note : developed.notes)
            {
                int interval = note - pivot;
                note = pivot - interval;
            }
        }
        else if (technique == "retrograde")
        {
            // Play backwards
            std::reverse(developed.notes.begin(), developed.notes.end());
        }
        else if (technique == "augment")
        {
            // Lengthen note durations
            for (float& duration : developed.durations)
            {
                duration *= 2.0f;
            }
        }
        else if (technique == "diminish")
        {
            // Shorten note durations
            for (float& duration : developed.durations)
            {
                duration *= 0.5f;
            }
        }
        
        return developed;
    }
    
    float analyzeContour(const MelodicPhrase& phrase)
    {
        // Analyze overall melodic direction
        // Returns: positive = rising, negative = falling, 0 = static
        
        if (phrase.notes.empty())
            return 0.0f;
        
        int start = phrase.notes.front();
        int end = phrase.notes.back();
        
        return static_cast<float>(end - start);
    }
};
"""
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
