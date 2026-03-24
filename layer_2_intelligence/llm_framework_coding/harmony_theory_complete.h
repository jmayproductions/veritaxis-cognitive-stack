/*
  ==============================================================================
    HARMONY_THEORY_COMPLETE.h
    
    Educational Knowledge Base: Music Harmony Theory Fundamentals
    with Practical VST C++ Implementation Classes
    
    CONTENTS:
    1. Chord Theory & Construction
    2. Chord Progressions & Functional Harmony
    3. Voice Leading & Counterpoint
    4. ChordGenerator Helper Class
    5. Harmonic Analysis Tools
    
    License: MIT - Educational Resource
  ==============================================================================
*/

#pragma once
#include <vector>
#include <string>
#include <map>
#include <cmath>
#include <algorithm>

/*
  ==============================================================================
    SECTION 1: CHORD THEORY FUNDAMENTALS
  ==============================================================================
  
  CHORD TYPES AND INTERVALS:
  
  Major Triad:       Root + M3 (4 semitones) + P5 (7 semitones)
  Minor Triad:       Root + m3 (3 semitones) + P5 (7 semitones)
  Diminished:        Root + m3 + dim5 (6 semitones)
  Augmented:         Root + M3 + Aug5 (8 semitones)
  
  Seventh Chords:
  - Major 7th:       Major triad + Major 7 (11 semitones)
  - Minor 7th:       Minor triad + Minor 7 (10 semitones)
  - Dominant 7th:    Major triad + Minor 7 (10 semitones)
  - Half-Diminished: Diminished triad + Minor 7 (10 semitones)
  - Diminished 7th:  Diminished triad + Diminished 7 (9 semitones)
  
  Extended Chords:
  - 9th chords: Add 9th (14 semitones from root, or 2 semitones + octave)
  - 11th chords: Add 11th (17 semitones, or 5 semitones + octave)
  - 13th chords: Add 13th (21 semitones, or 9 semitones + octave)
  
  Suspended Chords:
  - sus2: Root + M2 + P5 (replaces 3rd with 2nd)
  - sus4: Root + P4 + P5 (replaces 3rd with 4th)
  
  Chord Inversions:
  - Root position: Root in bass
  - 1st inversion: 3rd in bass
  - 2nd inversion: 5th in bass
  - 3rd inversion (7th chords): 7th in bass
*/

namespace HarmonyTheory {

enum class ChordQuality {
    Major,
    Minor,
    Diminished,
    Augmented,
    Dominant7,
    Major7,
    Minor7,
    HalfDiminished7,
    Diminished7,
    Sus2,
    Sus4,
    Major9,
    Minor9,
    Dominant9,
    Major11,
    Dominant13
};

enum class ChordInversion {
    Root,
    First,
    Second,
    Third
};

/*
  ==============================================================================
    SECTION 2: CHORD PROGRESSIONS & FUNCTIONAL HARMONY
  ==============================================================================
  
  ROMAN NUMERAL ANALYSIS (Major Key):
  I    - Tonic (stable, home)
  ii   - Supertonic (pre-dominant)
  iii  - Mediant (tonic substitute)
  IV   - Subdominant (pre-dominant)
  V    - Dominant (tension, wants to resolve to I)
  vi   - Submediant (tonic substitute)
  vii° - Leading tone diminished (dominant function)
  
  COMMON PROGRESSIONS:
  
  Pop/Rock:
  - I-V-vi-IV (C-G-Am-F) - "Axis of Awesome" progression
  - I-vi-IV-V (C-Am-F-G) - 50s progression
  - I-IV-V (C-F-G) - Classic rock
  - vi-IV-I-V (Am-F-C-G) - Sensitive progression
  
  Jazz:
  - ii-V-I (Dm7-G7-Cmaj7) - Most common jazz cadence
  - I-vi-ii-V (Cmaj7-Am7-Dm7-G7) - "Rhythm changes"
  - iii-vi-ii-V-I (Em7-Am7-Dm7-G7-Cmaj7)
  
  EDM/House:
  - i-VII-VI-VII (Am-G-F-G) - Minor progression
  - i-VI-III-VII (Am-F-C-G) - Natural minor
  - i-iv-VII-VI (Am-Dm-G-F)
  
  FUNCTIONAL HARMONY RULES:
  - Tonic (I, vi, iii) → feels stable
  - Subdominant (IV, ii) → moves away from tonic
  - Dominant (V, vii°) → creates tension, pulls to tonic
  - Strongest resolution: V → I or V7 → I
*/

struct ChordProgression {
    std::string name;
    std::vector<int> degrees;  // Roman numeral as scale degrees (1-based)
    std::vector<ChordQuality> qualities;
    std::string genre;
    
    // Common progressions
    static ChordProgression PopAxisProgression() {
        return {"I-V-vi-IV", {1, 5, 6, 4}, 
                {ChordQuality::Major, ChordQuality::Major, 
                 ChordQuality::Minor, ChordQuality::Major}, "Pop"};
    }
    
    static ChordProgression JazzTwoFiveOne() {
        return {"ii-V-I", {2, 5, 1},
                {ChordQuality::Minor7, ChordQuality::Dominant7, 
                 ChordQuality::Major7}, "Jazz"};
    }
    
    static ChordProgression EDMMinorProgression() {
        return {"i-VI-III-VII", {1, 6, 3, 7},
                {ChordQuality::Minor, ChordQuality::Major,
                 ChordQuality::Major, ChordQuality::Major}, "EDM"};
    }
};

/*
  ==============================================================================
    SECTION 3: VOICE LEADING PRINCIPLES
  ==============================================================================
  
  VOICE LEADING RULES (Classical 4-part harmony):
  
  1. COMMON TONE CONNECTION:
     - Keep notes that are common between chords in the same voice
     - Example: C major (C-E-G) → A minor (A-C-E) - keep C and E
  
  2. SMOOTH VOICE MOTION:
     - Prefer stepwise motion (whole or half steps)
     - Avoid large leaps when possible
     - Largest leaps should be in bass voice
  
  3. CONTRARY MOTION:
     - When one voice ascends, another descends
     - Creates independence between voices
  
  4. AVOID PARALLEL FIFTHS/OCTAVES:
     - Don't move two voices in parallel perfect 5ths or octaves
     - Exception: parallel 3rds and 6ths are fine
  
  5. VOICE RANGES:
     - Soprano: C4-G5
     - Alto: G3-C5
     - Tenor: C3-G4
     - Bass: E2-C4
  
  6. DOUBLING RULES:
     - In major triads: prefer to double root or 5th
     - In minor triads: prefer to double root
     - Avoid doubling leading tone
     - In diminished chords: double 3rd
*/

struct VoiceLeadingRules {
    int maxVoiceLeap = 5;  // semitones
    bool allowParallelFifths = false;
    bool allowParallelOctaves = false;
    bool preferCommonTones = true;
    bool preferContraryMotion = true;
};

/*
  ==============================================================================
    SECTION 4: CHORD GENERATOR CLASS
  ==============================================================================
*/

class ChordGenerator {
public:
    ChordGenerator() : rootNote(60) {}  // Middle C
    
    // Generate MIDI notes for chord
    std::vector<int> generateChord(int root, ChordQuality quality, 
                                   ChordInversion inversion = ChordInversion::Root) {
        std::vector<int> intervals = getIntervalsForQuality(quality);
        std::vector<int> notes;
        
        // Build chord from intervals
        for (int interval : intervals) {
            notes.push_back(root + interval);
        }
        
        // Apply inversion
        notes = applyInversion(notes, inversion);
        
        return notes;
    }
    
    // Generate chord progression in MIDI notes
    std::vector<std::vector<int>> generateProgression(
        int keyRoot, 
        const std::vector<int>& scaleDegrees,
        const std::vector<ChordQuality>& qualities,
        bool isMajorKey = true) {
        
        std::vector<std::vector<int>> progression;
        std::vector<int> scale = generateScale(keyRoot, isMajorKey);
        
        for (size_t i = 0; i < scaleDegrees.size(); ++i) {
            int degree = scaleDegrees[i];
            int chordRoot = scale[degree - 1];  // Convert 1-based to 0-based
            
            std::vector<int> chord = generateChord(chordRoot, qualities[i]);
            progression.push_back(chord);
        }
        
        return progression;
    }
    
    // Voice leading optimizer
    std::vector<int> optimizeVoiceLeading(
        const std::vector<int>& currentChord,
        const std::vector<int>& nextChord,
        const VoiceLeadingRules& rules) {
        
        std::vector<int> optimized = nextChord;
        
        // Find common tones
        if (rules.preferCommonTones) {
            for (size_t i = 0; i < currentChord.size(); ++i) {
                int currentNote = currentChord[i] % 12;
                for (size_t j = 0; j < optimized.size(); ++j) {
                    if (optimized[j] % 12 == currentNote) {
                        // Keep common tone in same octave if possible
                        optimized[j] = findClosestOctave(optimized[j], currentChord[i]);
                    }
                }
            }
        }
        
        // Minimize voice motion
        for (size_t i = 0; i < optimized.size() && i < currentChord.size(); ++i) {
            optimized[i] = findSmallestInterval(optimized[i], currentChord[i], rules.maxVoiceLeap);
        }
        
        return optimized;
    }
    
    // Analyze chord from MIDI notes
    std::string analyzeChord(const std::vector<int>& notes) {
        if (notes.empty()) return "Empty";
        
        // Normalize to pitch classes (0-11)
        std::vector<int> pitchClasses;
        for (int note : notes) {
            int pc = note % 12;
            if (std::find(pitchClasses.begin(), pitchClasses.end(), pc) == pitchClasses.end()) {
                pitchClasses.push_back(pc);
            }
        }
        
        std::sort(pitchClasses.begin(), pitchClasses.end());
        
        // Find root and intervals
        int root = pitchClasses[0];
        std::vector<int> intervals;
        for (size_t i = 1; i < pitchClasses.size(); ++i) {
            intervals.push_back((pitchClasses[i] - root + 12) % 12);
        }
        
        // Match to chord quality
        ChordQuality quality = matchChordQuality(intervals);
        
        return noteNumberToName(root) + " " + chordQualityToString(quality);
    }

private:
    int rootNote;
    
    std::vector<int> getIntervalsForQuality(ChordQuality quality) {
        switch (quality) {
            case ChordQuality::Major:           return {0, 4, 7};
            case ChordQuality::Minor:           return {0, 3, 7};
            case ChordQuality::Diminished:      return {0, 3, 6};
            case ChordQuality::Augmented:       return {0, 4, 8};
            case ChordQuality::Dominant7:       return {0, 4, 7, 10};
            case ChordQuality::Major7:          return {0, 4, 7, 11};
            case ChordQuality::Minor7:          return {0, 3, 7, 10};
            case ChordQuality::HalfDiminished7: return {0, 3, 6, 10};
            case ChordQuality::Diminished7:     return {0, 3, 6, 9};
            case ChordQuality::Sus2:            return {0, 2, 7};
            case ChordQuality::Sus4:            return {0, 5, 7};
            case ChordQuality::Major9:          return {0, 4, 7, 11, 14};
            case ChordQuality::Minor9:          return {0, 3, 7, 10, 14};
            case ChordQuality::Dominant9:       return {0, 4, 7, 10, 14};
            case ChordQuality::Major11:         return {0, 4, 7, 11, 14, 17};
            case ChordQuality::Dominant13:      return {0, 4, 7, 10, 14, 21};
            default:                            return {0, 4, 7};
        }
    }
    
    std::vector<int> applyInversion(std::vector<int> notes, ChordInversion inversion) {
        int inversionCount = static_cast<int>(inversion);
        
        for (int i = 0; i < inversionCount; ++i) {
            if (!notes.empty()) {
                notes[0] += 12;  // Move bass note up one octave
                std::rotate(notes.begin(), notes.begin() + 1, notes.end());
            }
        }
        
        return notes;
    }
    
    std::vector<int> generateScale(int root, bool isMajor) {
        // Major scale intervals: W-W-H-W-W-W-H
        // Minor scale intervals: W-H-W-W-H-W-W
        std::vector<int> intervals = isMajor ? 
            std::vector<int>{0, 2, 4, 5, 7, 9, 11} :  // Major
            std::vector<int>{0, 2, 3, 5, 7, 8, 10};   // Natural minor
        
        std::vector<int> scale;
        for (int interval : intervals) {
            scale.push_back(root + interval);
        }
        
        return scale;
    }
    
    int findClosestOctave(int noteToAdjust, int targetNote) {
        int pitchClass = noteToAdjust % 12;
        int targetOctave = targetNote / 12;
        
        // Try three octaves
        int candidate1 = targetOctave * 12 + pitchClass;
        int candidate2 = (targetOctave - 1) * 12 + pitchClass;
        int candidate3 = (targetOctave + 1) * 12 + pitchClass;
        
        // Return closest
        int dist1 = std::abs(candidate1 - targetNote);
        int dist2 = std::abs(candidate2 - targetNote);
        int dist3 = std::abs(candidate3 - targetNote);
        
        if (dist1 <= dist2 && dist1 <= dist3) return candidate1;
        if (dist2 <= dist3) return candidate2;
        return candidate3;
    }
    
    int findSmallestInterval(int note, int currentNote, int maxLeap) {
        int interval = std::abs(note - currentNote);
        
        if (interval <= maxLeap) return note;
        
        // Try octave adjustments
        if (note > currentNote) {
            return note - 12;
        } else {
            return note + 12;
        }
    }
    
    ChordQuality matchChordQuality(const std::vector<int>& intervals) {
        // Simple matching - can be expanded
        if (intervals.size() == 2) {
            if (intervals[0] == 4 && intervals[1] == 7) return ChordQuality::Major;
            if (intervals[0] == 3 && intervals[1] == 7) return ChordQuality::Minor;
            if (intervals[0] == 3 && intervals[1] == 6) return ChordQuality::Diminished;
        }
        
        if (intervals.size() == 3) {
            if (intervals[0] == 4 && intervals[1] == 7 && intervals[2] == 11) 
                return ChordQuality::Major7;
            if (intervals[0] == 4 && intervals[1] == 7 && intervals[2] == 10)
                return ChordQuality::Dominant7;
        }
        
        return ChordQuality::Major;
    }
    
    std::string noteNumberToName(int noteNumber) {
        const char* noteNames[] = {"C", "C#", "D", "D#", "E", "F", 
                                   "F#", "G", "G#", "A", "A#", "B"};
        return noteNames[noteNumber % 12];
    }
    
    std::string chordQualityToString(ChordQuality quality) {
        switch (quality) {
            case ChordQuality::Major: return "Major";
            case ChordQuality::Minor: return "Minor";
            case ChordQuality::Dominant7: return "Dominant 7";
            case ChordQuality::Major7: return "Major 7";
            default: return "Unknown";
        }
    }
};

} // namespace HarmonyTheory
