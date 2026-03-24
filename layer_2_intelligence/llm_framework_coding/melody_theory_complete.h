/*
  ==============================================================================
    MELODY_THEORY_COMPLETE.h
    
    Educational Knowledge Base: Melody Theory Fundamentals
    with Practical VST C++ Implementation Classes
    
    CONTENTS:
    1. Interval Theory & Melodic Motion
    2. Scale Theory & Modal Systems
    3. Melodic Development & Motifs
    4. ScaleGenerator Helper Class
    5. MelodicTools for Algorithmic Composition
    
    License: MIT - Educational Resource
  ==============================================================================
*/

#pragma once
#include <vector>
#include <string>
#include <map>
#include <cmath>
#include <random>
#include <algorithm>

/*
  ==============================================================================
    SECTION 1: INTERVAL THEORY
  ==============================================================================
  
  MELODIC INTERVALS (distance between consecutive notes):
  
  Interval Name      Semitones   Quality
  ─────────────────────────────────────
  Unison             0           Perfect
  Minor 2nd          1           Minor (half step)
  Major 2nd          2           Major (whole step)
  Minor 3rd          3           Minor
  Major 3rd          4           Major
  Perfect 4th        5           Perfect
  Tritone            6           Augmented 4th / Diminished 5th
  Perfect 5th        7           Perfect
  Minor 6th          8           Minor
  Major 6th          9           Major
  Minor 7th          10          Minor
  Major 7th          11          Major
  Octave             12          Perfect
  
  INTERVAL CHARACTERISTICS:
  
  Consonant Intervals (stable, pleasant):
  - Perfect: Unison, 4th, 5th, Octave
  - Imperfect: Major/Minor 3rds and 6ths
  
  Dissonant Intervals (tension, needs resolution):
  - Minor 2nd, Major 7th (very dissonant)
  - Tritone (maximum tension)
  - Major 2nd, Minor 7th (mild dissonance)
  
  MELODIC MOTION TYPES:
  
  1. Stepwise (Conjunct):
     - Movement by 2nd (1-2 semitones)
     - Smooth, singable, common
     
  2. Skip (Disjunct):
     - Movement by 3rd (3-4 semitones)
     - Still relatively smooth
     
  3. Leap:
     - Movement by 4th or larger (5+ semitones)
     - Creates drama, less common
     - Should often be followed by stepwise motion in opposite direction
*/

namespace MelodyTheory {

enum class IntervalQuality {
    Perfect,
    Major,
    Minor,
    Augmented,
    Diminished
};

struct Interval {
    int semitones;
    IntervalQuality quality;
    std::string name;
    bool isConsonant;
    
    static Interval MinorSecond()  { return {1, IntervalQuality::Minor, "m2", false}; }
    static Interval MajorSecond()  { return {2, IntervalQuality::Major, "M2", false}; }
    static Interval MinorThird()   { return {3, IntervalQuality::Minor, "m3", true}; }
    static Interval MajorThird()   { return {4, IntervalQuality::Major, "M3", true}; }
    static Interval Perfect4th()   { return {5, IntervalQuality::Perfect, "P4", true}; }
    static Interval Tritone()      { return {6, IntervalQuality::Augmented, "TT", false}; }
    static Interval Perfect5th()   { return {7, IntervalQuality::Perfect, "P5", true}; }
    static Interval MinorSixth()   { return {8, IntervalQuality::Minor, "m6", true}; }
    static Interval MajorSixth()   { return {9, IntervalQuality::Major, "M6", true}; }
    static Interval MinorSeventh() { return {10, IntervalQuality::Minor, "m7", false}; }
    static Interval MajorSeventh() { return {11, IntervalQuality::Major, "M7", false}; }
    static Interval Octave()       { return {12, IntervalQuality::Perfect, "P8", true}; }
};

/*
  ==============================================================================
    SECTION 2: SCALE THEORY & MODAL SYSTEMS
  ==============================================================================
  
  MAJOR SCALE (Ionian Mode):
  Pattern: W-W-H-W-W-W-H (W=whole step, H=half step)
  C Major: C-D-E-F-G-A-B-C
  Intervals: 0-2-4-5-7-9-11-12
  Character: Bright, happy, stable
  
  NATURAL MINOR SCALE (Aeolian Mode):
  Pattern: W-H-W-W-H-W-W
  A Minor: A-B-C-D-E-F-G-A
  Intervals: 0-2-3-5-7-8-10-12
  Character: Dark, sad, melancholic
  
  HARMONIC MINOR:
  Pattern: W-H-W-W-H-W+H-H
  A Harm Minor: A-B-C-D-E-F-G#-A
  Intervals: 0-2-3-5-7-8-11-12
  Character: Exotic, Middle Eastern, dramatic
  Uses: Classical, metal, neoclassical
  
  MELODIC MINOR:
  Ascending: W-H-W-W-W-W-H (like major but b3)
  Descending: Same as natural minor
  Intervals: 0-2-3-5-7-9-11-12 (ascending)
  Character: Smooth, jazzy
  
  THE SEVEN MODES (from Major scale):
  
  Mode          Pattern       Character              Common Use
  ────────────────────────────────────────────────────────────────
  Ionian        W-W-H-W-W-W-H  Happy, bright         Pop, classical
  Dorian        W-H-W-W-W-H-W  Minor but brighter    Jazz, funk
  Phrygian      H-W-W-W-H-W-W  Spanish, dark         Flamenco, metal
  Lydian        W-W-W-H-W-W-H  Dreamy, floating      Film scores, jazz
  Mixolydian    W-W-H-W-W-H-W  Bluesy, rock          Rock, blues, folk
  Aeolian       W-H-W-W-H-W-W  Sad, natural minor    Rock, pop
  Locrian       H-W-W-H-W-W-W  Unstable, diminished  Rarely used
  
  PENTATONIC SCALES:
  
  Major Pentatonic: 1-2-3-5-6 (remove 4th and 7th from major)
  C Major Pent: C-D-E-G-A
  Intervals: 0-2-4-7-9
  Uses: Rock, country, pop melodies
  
  Minor Pentatonic: 1-b3-4-5-b7
  A Minor Pent: A-C-D-E-G
  Intervals: 0-3-5-7-10
  Uses: Blues, rock solos, extremely common
  
  BLUES SCALE:
  Minor Pentatonic + b5 (blue note)
  Pattern: 1-b3-4-b5-5-b7
  Intervals: 0-3-5-6-7-10
  Character: Bluesy, soulful, expressive
  
  CHROMATIC SCALE:
  All 12 semitones: 0-1-2-3-4-5-6-7-8-9-10-11-12
  Uses: Jazz, atonality, connecting notes
  
  WHOLE TONE SCALE:
  All whole steps: 0-2-4-6-8-10
  Character: Dreamy, impressionistic, floating
  Uses: Debussy, film scores, transitions
*/

enum class ScaleType {
    Major,
    NaturalMinor,
    HarmonicMinor,
    MelodicMinor,
    Dorian,
    Phrygian,
    Lydian,
    Mixolydian,
    Locrian,
    MajorPentatonic,
    MinorPentatonic,
    Blues,
    WholeTone,
    Chromatic
};

/*
  ==============================================================================
    SECTION 3: MELODIC DEVELOPMENT TECHNIQUES
  ==============================================================================
  
  MOTIF: A short musical idea (2-5 notes) that can be developed
  
  DEVELOPMENT TECHNIQUES:
  
  1. REPETITION:
     - Exact repeat of motif
     - Creates familiarity and structure
     
  2. SEQUENCE:
     - Repeat motif at different pitch level
     - Ascending or descending
     - Example: "Do-Re-Mi" then "Re-Mi-Fa" then "Mi-Fa-Sol"
     
  3. TRANSPOSITION:
     - Move motif to different key
     - Maintains interval relationships
     
  4. INVERSION:
     - Flip intervals upside down
     - If motif goes up M3, inversion goes down M3
     
  5. RETROGRADE:
     - Play motif backwards
     - Less common in pop, more in classical
     
  6. AUGMENTATION:
     - Lengthen note durations (2x, 3x, etc.)
     
  7. DIMINUTION:
     - Shorten note durations
     
  8. FRAGMENTATION:
     - Use only part of motif
     
  9. EXTENSION:
     - Add notes to end of motif
     
  CONTOUR SHAPES:
  
  Arch:      ___/\___    Rise and fall (common)
  Inverted:  ___\/___    Fall and rise
  Ascending: ___/        Builds energy
  Descending: \___       Releases energy
  Terraced:  _|‾|_       Stepwise with plateaus
  
  MELODIC PRINCIPLES:
  
  1. Balance stepwise motion with leaps
  2. After large leap, move by step in opposite direction
  3. Approach climax (highest note) gradually
  4. Use scale tones for stability, chromatic notes for color
  5. End phrases on stable notes (1, 3, 5 of chord)
  6. Create question-answer (antecedent-consequent) phrases
*/

struct Motif {
    std::vector<int> notes;        // MIDI note numbers
    std::vector<float> durations;  // Note lengths in beats
    std::string name;
    
    // Apply development techniques
    Motif transpose(int semitones) const {
        Motif result = *this;
        for (int& note : result.notes) {
            note += semitones;
        }
        return result;
    }
    
    Motif invert() const {
        Motif result = *this;
        if (notes.empty()) return result;
        
        int pivot = notes[0];
        for (size_t i = 1; i < result.notes.size(); ++i) {
            int interval = notes[i] - pivot;
            result.notes[i] = pivot - interval;
        }
        return result;
    }
    
    Motif retrograde() const {
        Motif result = *this;
        std::reverse(result.notes.begin(), result.notes.end());
        std::reverse(result.durations.begin(), result.durations.end());
        return result;
    }
    
    Motif augment(float factor = 2.0f) const {
        Motif result = *this;
        for (float& dur : result.durations) {
            dur *= factor;
        }
        return result;
    }
};

/*
  ==============================================================================
    SECTION 4: SCALE GENERATOR CLASS
  ==============================================================================
*/

class ScaleGenerator {
public:
    ScaleGenerator() : root(60) {}  // Middle C
    
    // Generate scale as MIDI notes
    std::vector<int> generateScale(int rootNote, ScaleType type, int octaves = 1) {
        std::vector<int> intervals = getScaleIntervals(type);
        std::vector<int> scale;
        
        for (int octave = 0; octave < octaves; ++octave) {
            for (int interval : intervals) {
                scale.push_back(rootNote + interval + (octave * 12));
            }
        }
        
        // Add final octave root
        scale.push_back(rootNote + (octaves * 12));
        
        return scale;
    }
    
    // Get all modes of a scale
    std::vector<std::vector<int>> generateAllModes(int rootNote) {
        std::vector<std::vector<int>> modes;
        
        modes.push_back(generateScale(rootNote, ScaleType::Major));
        modes.push_back(generateScale(rootNote, ScaleType::Dorian));
        modes.push_back(generateScale(rootNote, ScaleType::Phrygian));
        modes.push_back(generateScale(rootNote, ScaleType::Lydian));
        modes.push_back(generateScale(rootNote, ScaleType::Mixolydian));
        modes.push_back(generateScale(rootNote, ScaleType::NaturalMinor));
        modes.push_back(generateScale(rootNote, ScaleType::Locrian));
        
        return modes;
    }
    
    // Check if note is in scale
    bool isNoteInScale(int note, const std::vector<int>& scale) {
        int pitchClass = note % 12;
        for (int scaleNote : scale) {
            if (scaleNote % 12 == pitchClass) return true;
        }
        return false;
    }
    
    // Find closest scale note
    int snapToScale(int note, const std::vector<int>& scale) {
        int closest = scale[0];
        int minDistance = std::abs(note - closest);
        
        for (int scaleNote : scale) {
            int distance = std::abs(note - scaleNote);
            if (distance < minDistance) {
                minDistance = distance;
                closest = scaleNote;
            }
        }
        
        return closest;
    }
    
    // Get scale degree of note
    int getScaleDegree(int note, const std::vector<int>& scale) {
        int pitchClass = note % 12;
        
        for (size_t i = 0; i < scale.size(); ++i) {
            if (scale[i] % 12 == pitchClass) {
                return static_cast<int>(i) + 1;  // 1-based degree
            }
        }
        
        return -1;  // Not in scale
    }

private:
    int root;
    
    std::vector<int> getScaleIntervals(ScaleType type) {
        switch (type) {
            case ScaleType::Major:
                return {0, 2, 4, 5, 7, 9, 11};
            case ScaleType::NaturalMinor:
                return {0, 2, 3, 5, 7, 8, 10};
            case ScaleType::HarmonicMinor:
                return {0, 2, 3, 5, 7, 8, 11};
            case ScaleType::MelodicMinor:
                return {0, 2, 3, 5, 7, 9, 11};
            case ScaleType::Dorian:
                return {0, 2, 3, 5, 7, 9, 10};
            case ScaleType::Phrygian:
                return {0, 1, 3, 5, 7, 8, 10};
            case ScaleType::Lydian:
                return {0, 2, 4, 6, 7, 9, 11};
            case ScaleType::Mixolydian:
                return {0, 2, 4, 5, 7, 9, 10};
            case ScaleType::Locrian:
                return {0, 1, 3, 5, 6, 8, 10};
            case ScaleType::MajorPentatonic:
                return {0, 2, 4, 7, 9};
            case ScaleType::MinorPentatonic:
                return {0, 3, 5, 7, 10};
            case ScaleType::Blues:
                return {0, 3, 5, 6, 7, 10};
            case ScaleType::WholeTone:
                return {0, 2, 4, 6, 8, 10};
            case ScaleType::Chromatic:
                return {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11};
            default:
                return {0, 2, 4, 5, 7, 9, 11};
        }
    }
};

/*
  ==============================================================================
    SECTION 5: MELODIC TOOLS FOR ALGORITHMIC COMPOSITION
  ==============================================================================
*/

class MelodicTools {
public:
    MelodicTools() : generator(std::random_device{}()), 
                     distribution(0.0, 1.0) {}
    
    // Generate random melody in scale
    std::vector<int> generateRandomMelody(
        const std::vector<int>& scale,
        int numNotes,
        int minNote,
        int maxNote,
        float stepwiseWeight = 0.7f  // Probability of stepwise motion
    ) {
        std::vector<int> melody;
        
        // Start with a note in range
        std::uniform_int_distribution<> startDist(
            findScaleNoteIndex(scale, minNote),
            findScaleNoteIndex(scale, maxNote)
        );
        int currentIndex = startDist(generator);
        melody.push_back(scale[currentIndex]);
        
        for (int i = 1; i < numNotes; ++i) {
            float random = distribution(generator);
            
            if (random < stepwiseWeight) {
                // Stepwise motion
                int direction = (distribution(generator) < 0.5) ? -1 : 1;
                int newIndex = currentIndex + direction;
                newIndex = std::clamp(newIndex, 0, static_cast<int>(scale.size()) - 1);
                currentIndex = newIndex;
            } else {
                // Leap
                int maxLeap = 7;  // up to perfect 5th
                int leap = std::uniform_int_distribution<>(-maxLeap, maxLeap)(generator);
                int newIndex = currentIndex + leap;
                newIndex = std::clamp(newIndex, 0, static_cast<int>(scale.size()) - 1);
                currentIndex = newIndex;
            }
            
            melody.push_back(scale[currentIndex]);
        }
        
        return melody;
    }
    
    // Generate melody from contour shape
    std::vector<int> generateFromContour(
        const std::vector<int>& scale,
        const std::vector<int>& contour  // -1=down, 0=same, 1=up
    ) {
        std::vector<int> melody;
        
        int middleIndex = scale.size() / 2;
        int currentIndex = middleIndex;
        melody.push_back(scale[currentIndex]);
        
        for (int direction : contour) {
            if (direction == 1) {
                currentIndex = std::min(currentIndex + 1, 
                                      static_cast<int>(scale.size()) - 1);
            } else if (direction == -1) {
                currentIndex = std::max(currentIndex - 1, 0);
            }
            
            melody.push_back(scale[currentIndex]);
        }
        
        return melody;
    }
    
    // Harmonize melody (add harmony notes)
    std::vector<std::vector<int>> harmonizeMelody(
        const std::vector<int>& melody,
        const std::vector<int>& scale,
        int harmonicInterval = 4  // thirds by default
    ) {
        std::vector<std::vector<int>> harmonized;
        
        for (int note : melody) {
            std::vector<int> chord;
            chord.push_back(note);
            
            // Find scale degree
            int degree = -1;
            for (size_t i = 0; i < scale.size(); ++i) {
                if (scale[i] % 12 == note % 12) {
                    degree = static_cast<int>(i);
                    break;
                }
            }
            
            if (degree >= 0) {
                // Add harmony note
                int harmonyDegree = (degree + harmonicInterval - 1) % scale.size();
                int harmonyNote = scale[harmonyDegree];
                
                // Adjust octave to be above melody note
                while (harmonyNote < note) harmonyNote += 12;
                
                chord.push_back(harmonyNote);
            }
            
            harmonized.push_back(chord);
        }
        
        return harmonized;
    }
    
    // Calculate melodic contour complexity
    float calculateContourComplexity(const std::vector<int>& melody) {
        if (melody.size() < 2) return 0.0f;
        
        int directionChanges = 0;
        for (size_t i = 2; i < melody.size(); ++i) {
            int interval1 = melody[i-1] - melody[i-2];
            int interval2 = melody[i] - melody[i-1];
            
            if ((interval1 > 0 && interval2 < 0) || 
                (interval1 < 0 && interval2 > 0)) {
                directionChanges++;
            }
        }
        
        return static_cast<float>(directionChanges) / (melody.size() - 2);
    }

private:
    std::mt19937 generator;
    std::uniform_real_distribution<> distribution;
    
    int findScaleNoteIndex(const std::vector<int>& scale, int targetNote) {
        for (size_t i = 0; i < scale.size(); ++i) {
            if (scale[i] >= targetNote) return static_cast<int>(i);
        }
        return scale.size() - 1;
    }
};

} // namespace MelodyTheory
