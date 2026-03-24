"""
Classical Composition Theory Knowledge Base
Contains Schoenberg's compositional principles and algorithms
"""

class ClassicalCompositionKnowledgeBase:
    """Knowledge base for classical composition techniques"""
    
    def __init__(self):
        self.knowledge = {
            "phrase_structure": {
                "description": "Phrase construction and motif development",
                "features": [
                    "Motif transformation",
                    "Sentence structure (2+2+4)",
                    "Period structure (antecedent-consequent)",
                    "Asymmetrical phrases",
                    "Phrase groups",
                    "Repetition and variation",
                    "Sequence techniques",
                    "Fragmentation"
                ],
                "code": """
// Classical Phrase Construction
class PhraseConstruction
{
public:
    struct Motif
    {
        std::vector<int> pitches;     // MIDI note numbers
        std::vector<float> durations; // In beats
        std::vector<float> accents;   // 0.0 to 1.0
    };
    
    class MotifTransformer
    {
    public:
        // Six basic transformations
        
        Motif transpose(const Motif& motif, int semitones)
        {
            Motif result = motif;
            for (auto& pitch : result.pitches)
                pitch += semitones;
            return result;
        }
        
        Motif invert(const Motif& motif, int axis)
        {
            // Pitch inversion around axis note
            Motif result = motif;
            for (auto& pitch : result.pitches)
                pitch = 2 * axis - pitch;
            return result;
        }
        
        Motif retrograde(const Motif& motif)
        {
            // Reverse order
            Motif result = motif;
            std::reverse(result.pitches.begin(), result.pitches.end());
            std::reverse(result.durations.begin(), result.durations.end());
            return result;
        }
        
        Motif augment(const Motif& motif, float factor)
        {
            // Lengthen durations
            Motif result = motif;
            for (auto& duration : result.durations)
                duration *= factor;
            return result;
        }
        
        Motif diminish(const Motif& motif, float factor)
        {
            // Shorten durations
            Motif result = motif;
            for (auto& duration : result.durations)
                duration /= factor;
            return result;
        }
        
        Motif fragment(const Motif& motif, int startNote, int length)
        {
            // Extract portion of motif
            Motif result;
            for (int i = startNote; i < startNote + length && i < motif.pitches.size(); ++i)
            {
                result.pitches.push_back(motif.pitches[i]);
                result.durations.push_back(motif.durations[i]);
                result.accents.push_back(motif.accents[i]);
            }
            return result;
        }
    };
    
    class SentenceStructure
    {
    public:
        // 8-measure sentence: Presentation (2+2) + Continuation (4)
        
        struct Phrase
        {
            std::vector<Motif> motifs;
            int lengthInBars;
            std::string section;  // "presentation", "continuation", "cadence"
        };
        
        std::vector<Phrase> generateSentence(const Motif& basicMotif)
        {
            std::vector<Phrase> sentence;
            MotifTransformer transformer;
            
            // Presentation (2+2): Statement + Repetition
            Phrase presentation;
            presentation.section = "presentation";
            presentation.lengthInBars = 4;
            presentation.motifs.push_back(basicMotif);  // Bars 1-2
            
            // Repeat with variation (transpose up 2nd or down 3rd)
            Motif repeated = transformer.transpose(basicMotif, 2);
            presentation.motifs.push_back(repeated);     // Bars 3-4
            
            sentence.push_back(presentation);
            
            // Continuation (4): Development through fragmentation
            Phrase continuation;
            continuation.section = "continuation";
            continuation.lengthInBars = 4;
            
            // Fragment motif and sequence
            Motif fragment1 = transformer.fragment(basicMotif, 0, 2);
            Motif fragment2 = transformer.transpose(fragment1, 2);
            Motif fragment3 = transformer.transpose(fragment1, 4);
            
            continuation.motifs.push_back(fragment1);
            continuation.motifs.push_back(fragment2);
            continuation.motifs.push_back(fragment3);
            
            sentence.push_back(continuation);
            
            return sentence;
        }
    };
    
    class PeriodStructure
    {
    public:
        // Two 4-bar phrases: Antecedent (weak cadence) + Consequent (strong cadence)
        
        struct Period
        {
            Phrase antecedent;   // Ends on HC or IAC
            Phrase consequent;   // Ends on PAC
            bool parallel;       // Similar melodic beginnings
        };
        
        Period generatePeriod(const Motif& theme, bool parallelType)
        {
            Period period;
            period.parallel = parallelType;
            
            MotifTransformer transformer;
            
            // Antecedent: 4 bars ending on half cadence
            period.antecedent.lengthInBars = 4;
            period.antecedent.section = "antecedent";
            period.antecedent.motifs.push_back(theme);
            
            // Consequent: Similar start, different ending
            period.consequent.lengthInBars = 4;
            period.consequent.section = "consequent";
            
            if (parallelType)
            {
                // Parallel: same melodic start
                period.consequent.motifs.push_back(theme);
            }
            else
            {
                // Contrasting: different melodic material
                Motif contrast = transformer.invert(theme, 60);  // Invert around C4
                period.consequent.motifs.push_back(contrast);
            }
            
            return period;
        }
    };
};
"""
            },
            
            "melodic_generation": {
                "description": "Melodic construction with classical interval rules",
                "features": [
                    "Interval selection rules",
                    "Contour shaping",
                    "Apex placement",
                    "Leap resolution",
                    "Step preference",
                    "Range management",
                    "Rhythmic patterns",
                    "Anacrusis usage"
                ],
                "code": """
// Classical Melodic Generation
class MelodicGenerator
{
public:
    class IntervalRules
    {
    public:
        // Schoenberg's interval guidelines
        
        bool isValidInterval(int interval, int prevInterval)
        {
            int absInterval = std::abs(interval);
            
            // Prefer steps (2 semitones) over leaps
            // Ratio: 2:1 steps to leaps
            
            // Avoid augmented intervals
            if (absInterval == 6 || absInterval == 9)  // Aug 4th, Aug 5th
                return false;
            
            // After large leap, change direction
            if (std::abs(prevInterval) > 5)  // Larger than P4
            {
                // Next interval should be opposite direction
                if ((prevInterval > 0 && interval > 0) || 
                    (prevInterval < 0 && interval < 0))
                    return false;
            }
            
            return true;
        }
        
        int resolveLeap(int leap)
        {
            // After leap, move by step in opposite direction
            if (leap > 0)
                return -2;  // Step down
            else
                return 2;   // Step up
        }
    };
    
    class ContourShaper
    {
    public:
        enum ContourType
        {
            Arch,        // Rise to apex, descend
            Wave,        // Alternating peaks/valleys
            Ascending,   // Generally rising
            Descending,  // Generally falling
            Terraced     // Stepwise plateaus
        };
        
        std::vector<int> generateContour(ContourType type, int length,
                                        int startPitch, int range)
        {
            std::vector<int> contour;
            
            switch (type)
            {
                case Arch:
                {
                    // Apex at 2/3 point
                    int apexPosition = (length * 2) / 3;
                    
                    for (int i = 0; i < length; ++i)
                    {
                        float progress = static_cast<float>(i) / length;
                        float arch = std::sin(progress * juce::MathConstants<float>::pi);
                        
                        int pitch = startPitch + static_cast<int>(arch * range);
                        contour.push_back(pitch);
                    }
                    break;
                }
                
                case Wave:
                {
                    // Multiple peaks
                    for (int i = 0; i < length; ++i)
                    {
                        float progress = static_cast<float>(i) / length;
                        float wave = std::sin(progress * juce::MathConstants<float>::pi * 3.0f);
                        
                        int pitch = startPitch + static_cast<int>(wave * (range * 0.5f));
                        contour.push_back(pitch);
                    }
                    break;
                }
                
                case Ascending:
                {
                    for (int i = 0; i < length; ++i)
                    {
                        float progress = static_cast<float>(i) / (length - 1);
                        int pitch = startPitch + static_cast<int>(progress * range);
                        contour.push_back(pitch);
                    }
                    break;
                }
                
                case Descending:
                {
                    for (int i = 0; i < length; ++i)
                    {
                        float progress = static_cast<float>(i) / (length - 1);
                        int pitch = (startPitch + range) - static_cast<int>(progress * range);
                        contour.push_back(pitch);
                    }
                    break;
                }
                
                case Terraced:
                {
                    // Stepwise motion with plateaus
                    int currentPitch = startPitch;
                    int stepsPerTerrace = length / 4;
                    
                    for (int i = 0; i < length; ++i)
                    {
                        contour.push_back(currentPitch);
                        
                        if (i % stepsPerTerrace == 0)
                            currentPitch += 2;  // Step up
                    }
                    break;
                }
            }
            
            return contour;
        }
    };
    
    class RhythmicPatterns
    {
    public:
        // Classical rhythmic devices
        
        std::vector<float> createAnacrusis(int numPickupNotes)
        {
            // Pickup notes before downbeat
            std::vector<float> pattern;
            
            for (int i = 0; i < numPickupNotes; ++i)
                pattern.push_back(0.5f);  // 8th notes
            
            return pattern;
        }
        
        std::vector<float> createLongShortPattern()
        {
            // Classic iambic: short-long
            return {0.5f, 1.0f, 0.5f, 1.0f};
        }
        
        std::vector<float> createSyncopation()
        {
            // Accent on weak beats
            return {0.75f, 0.25f, 0.5f, 1.0f};
        }
    };
};
"""
            },
            
            "harmonic_progression": {
                "description": "Functional harmony and voice leading",
                "features": [
                    "Functional progression (T-S-D)",
                    "Five cadence types",
                    "Root motion rules",
                    "Harmonic rhythm",
                    "Chord inversions",
                    "Modulation planning",
                    "Secondary dominants",
                    "Deceptive resolution"
                ],
                "code": """
// Functional Harmony Engine
class HarmonyEngine
{
public:
    enum Function
    {
        Tonic,
        Subdominant,
        Dominant
    };
    
    enum CadenceType
    {
        PAC,  // Perfect Authentic (strongest)
        IAC,  // Imperfect Authentic
        HC,   // Half Cadence
        DC,   // Deceptive Cadence
        PC    // Plagal Cadence
    };
    
    class ProgressionGenerator
    {
    public:
        // Roman numeral degrees (0=I, 1=ii, etc.)
        
        std::vector<int> generateProgression(int numChords, CadenceType cadence)
        {
            std::vector<int> progression;
            
            // Start with tonic
            progression.push_back(0);  // I
            
            // Build progression using strong root motions
            for (int i = 1; i < numChords - 2; ++i)
            {
                int lastChord = progression.back();
                
                // Prefer descending 5th (strongest motion)
                int nextChord = (lastChord + 3) % 7;  // Down a 5th = up a 4th
                
                // Subdominant preparation before dominant
                if (i == numChords - 3)
                    nextChord = 3;  // IV or 1 for ii
                
                progression.push_back(nextChord);
            }
            
            // Add cadence
            auto cadenceChords = getCadence(cadence);
            progression.insert(progression.end(), 
                             cadenceChords.begin(), cadenceChords.end());
            
            return progression;
        }
        
    private:
        std::vector<int> getCadence(CadenceType type)
        {
            switch (type)
            {
                case PAC:
                    return {4, 0};  // V-I (both root position)
                
                case IAC:
                    return {4, 0};  // V-I (with inversion)
                
                case HC:
                    return {0, 4};  // I-V (ends on dominant)
                
                case DC:
                    return {4, 5};  // V-vi (deceptive)
                
                case PC:
                    return {3, 0};  // IV-I (plagal)
            }
            
            return {4, 0};  // Default PAC
        }
    };
    
    class HarmonicRhythm
    {
    public:
        // Timing of chord changes
        
        std::vector<float> generateRhythm(int numChords, int numBars)
        {
            std::vector<float> changePoints;
            float barsPerChord = static_cast<float>(numBars) / numChords;
            
            for (int i = 0; i < numChords; ++i)
            {
                float position = i * barsPerChord;
                
                // Align changes with strong beats
                position = std::round(position * 4.0f) / 4.0f;  // Quantize to beats
                
                changePoints.push_back(position);
            }
            
            // Slow down at cadence (last 2 chords)
            if (changePoints.size() >= 2)
            {
                float cadenceStart = numBars - 2.0f;
                changePoints[changePoints.size() - 2] = cadenceStart;
                changePoints[changePoints.size() - 1] = cadenceStart + 1.0f;
            }
            
            return changePoints;
        }
    };
};
"""
            },
            
            "voice_leading": {
                "description": "Four-part voice leading rules and validation",
                "features": [
                    "Parallel motion detection",
                    "Common tone retention",
                    "Contrary motion",
                    "Voice range limits",
                    "Tendency tone resolution",
                    "Doubling rules",
                    "Spacing guidelines",
                    "Voice crossing avoidance"
                ],
                "code": """
// Voice Leading Validator
class VoiceLeading
{
public:
    struct Voice
    {
        int pitch;        // MIDI note number
        std::string name; // "soprano", "alto", "tenor", "bass"
    };
    
    struct Chord
    {
        Voice soprano;
        Voice alto;
        Voice tenor;
        Voice bass;
    };
    
    class VoiceLeadingValidator
    {
    public:
        // Check all voice leading rules
        
        bool validateTransition(const Chord& from, const Chord& to,
                               std::vector<std::string>& errors)
        {
            bool isValid = true;
            
            // Check parallel fifths/octaves
            if (hasParallelFifths(from, to))
            {
                errors.push_back("Parallel fifths detected");
                isValid = false;
            }
            
            if (hasParallelOctaves(from, to))
            {
                errors.push_back("Parallel octaves detected");
                isValid = false;
            }
            
            // Check voice ranges
            if (!checkRanges(to))
            {
                errors.push_back("Voice out of range");
                isValid = false;
            }
            
            // Check for voice crossing
            if (hasVoiceCrossing(to))
            {
                errors.push_back("Voice crossing detected");
                isValid = false;
            }
            
            // Check tendency tone resolution
            if (!checkTendencyTones(from, to))
            {
                errors.push_back("Unresolved tendency tone");
                isValid = false;
            }
            
            return isValid;
        }
        
    private:
        bool hasParallelFifths(const Chord& from, const Chord& to)
        {
            // Check all voice pairs
            return checkParallelInterval(from.soprano.pitch, from.alto.pitch,
                                        to.soprano.pitch, to.alto.pitch, 7) ||
                   checkParallelInterval(from.alto.pitch, from.tenor.pitch,
                                        to.alto.pitch, to.tenor.pitch, 7) ||
                   checkParallelInterval(from.tenor.pitch, from.bass.pitch,
                                        to.tenor.pitch, to.bass.pitch, 7);
        }
        
        bool hasParallelOctaves(const Chord& from, const Chord& to)
        {
            return checkParallelInterval(from.soprano.pitch, from.alto.pitch,
                                        to.soprano.pitch, to.alto.pitch, 12) ||
                   checkParallelInterval(from.alto.pitch, from.tenor.pitch,
                                        to.alto.pitch, to.tenor.pitch, 12) ||
                   checkParallelInterval(from.tenor.pitch, from.bass.pitch,
                                        to.tenor.pitch, to.bass.pitch, 12);
        }
        
        bool checkParallelInterval(int from1, int from2, int to1, int to2, 
                                  int interval)
        {
            int fromInterval = std::abs(from1 - from2) % 12;
            int toInterval = std::abs(to1 - to2) % 12;
            
            // Same interval in both chords, and motion in same direction
            if (fromInterval == interval && toInterval == interval)
            {
                int motion1 = to1 - from1;
                int motion2 = to2 - from2;
                
                if ((motion1 > 0 && motion2 > 0) || (motion1 < 0 && motion2 < 0))
                    return true;  // Parallel motion detected
            }
            
            return false;
        }
        
        bool checkRanges(const Chord& chord)
        {
            // Standard SATB ranges
            return (chord.soprano.pitch >= 60 && chord.soprano.pitch <= 81) &&  // C4-A5
                   (chord.alto.pitch >= 55 && chord.alto.pitch <= 76) &&       // G3-E5
                   (chord.tenor.pitch >= 48 && chord.tenor.pitch <= 69) &&     // C3-A4
                   (chord.bass.pitch >= 40 && chord.bass.pitch <= 64);         // E2-E4
        }
        
        bool hasVoiceCrossing(const Chord& chord)
        {
            return (chord.alto.pitch > chord.soprano.pitch) ||
                   (chord.tenor.pitch > chord.alto.pitch) ||
                   (chord.bass.pitch > chord.tenor.pitch);
        }
        
        bool checkTendencyTones(const Chord& from, const Chord& to)
        {
            // Leading tone (7) should resolve to tonic (0)
            // Check all voices
            
            for (const auto& fromVoice : {from.soprano, from.alto, from.tenor, from.bass})
            {
                int degreeFrom = fromVoice.pitch % 12;
                
                // If leading tone (11 in C major = B)
                if (degreeFrom == 11)
                {
                    // Find corresponding voice in 'to' chord
                    // Should move to 0 (tonic)
                    // Simplified check: any voice should resolve
                    bool resolved = false;
                    for (const auto& toVoice : {to.soprano, to.alto, to.tenor, to.bass})
                    {
                        if (toVoice.pitch % 12 == 0)
                            resolved = true;
                    }
                    
                    if (!resolved)
                        return false;
                }
            }
            
            return true;
        }
    };
    
    class Voicer
    {
    public:
        // Generate four-part voicing from chord
        
        Chord voiceChord(const std::vector<int>& chordTones, int bassNote)
        {
            Chord voicing;
            
            // Bass: given
            voicing.bass.pitch = bassNote;
            voicing.bass.name = "bass";
            
            // Tenor: 3rd or 5th
            voicing.tenor.pitch = bassNote + 7;  // P5 above bass
            voicing.tenor.name = "tenor";
            
            // Alto: complete triad
            voicing.alto.pitch = bassNote + 12;  // Octave above bass
            voicing.alto.name = "alto";
            
            // Soprano: melody note (highest)
            voicing.soprano.pitch = bassNote + 19;  // 7th above bass
            voicing.soprano.name = "soprano";
            
            return voicing;
        }
    };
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
