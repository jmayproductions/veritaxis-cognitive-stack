/*
  ==============================================================================
    RHYTHM_THEORY_COMPLETE.h
    
    Educational Knowledge Base: Rhythm Theory Fundamentals
    with Practical VST C++ Implementation Classes
    
    CONTENTS:
    1. Time Signatures & Meter
    2. Note Durations & Rhythmic Values
    3. Groove Patterns & Syncopation
    4. RhythmGenerator Helper Class
    5. Quantization & Humanization Tools
    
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
    SECTION 1: TIME SIGNATURES & METER
  ==============================================================================
  
  TIME SIGNATURE: Indicates how many beats per measure and which note value gets the beat
  Format: Numerator / Denominator
  
  Common Time Signatures:
  
  4/4 (Common Time):
  - 4 beats per bar, quarter note gets beat
  - Most common in pop, rock, EDM
  - Strong beats on 1 and 3, weak on 2 and 4
  - Counted: "1 2 3 4"
  
  3/4 (Waltz Time):
  - 3 beats per bar, quarter note gets beat
  - Strong beat on 1, weak on 2 and 3
  - Common in classical waltzes, ballads
  - Counted: "1 2 3"
  
  6/8 (Compound Duple):
  - 6 eighth notes per bar, but feels like 2 beats
  - Two groups of three eighth notes
  - Common in ballads, R&B, traditional music
  - Counted: "1-2-3 4-5-6" or "1-la-li 2-la-li"
  - Strong beats on 1 and 4
  
  5/4 (Quintuple):
  - 5 beats per bar (unusual)
  - Can feel like 3+2 or 2+3
  - Used in progressive rock, jazz
  - Example: "Take Five" by Dave Brubeck
  
  7/8 or 7/4 (Septuple):
  - 7 beats per bar
  - Often grouped 2+2+3 or 3+2+2
  - Common in Balkan music, progressive metal
  
  METER TYPES:
  
  Simple Meter:
  - Beat divides into 2 equal parts
  - Examples: 2/4, 3/4, 4/4
  - Subdivision: eighth notes (2 per beat)
  
  Compound Meter:
  - Beat divides into 3 equal parts
  - Examples: 6/8, 9/8, 12/8
  - Subdivision: triplets
  
  Duple Meter: 2 beats per measure (2/4, 2/2, 6/8)
  Triple Meter: 3 beats per measure (3/4, 3/8, 9/8)
  Quadruple Meter: 4 beats per measure (4/4, 4/8, 12/8)
*/

namespace RhythmTheory {

struct TimeSignature {
    int numerator;    // Beats per bar
    int denominator;  // Note value that gets the beat
    
    static TimeSignature CommonTime()    { return {4, 4}; }
    static TimeSignature CutTime()       { return {2, 2}; }
    static TimeSignature WaltzTime()     { return {3, 4}; }
    static TimeSignature SixEight()      { return {6, 8}; }
    static TimeSignature FiveFour()      { return {5, 4}; }
    static TimeSignature SevenEight()    { return {7, 8}; }
    static TimeSignature TwelveEight()   { return {12, 8}; }
    
    float getBeatsPerBar() const {
        if (denominator == 8 && numerator >= 6) {
            // Compound meter - count dotted quarter notes
            return numerator / 3.0f;
        }
        return static_cast<float>(numerator);
    }
    
    float getBeatDuration() const {
        // Returns duration in quarter notes
        return 4.0f / denominator;
    }
    
    bool isCompound() const {
        return denominator == 8 && numerator >= 6;
    }
};

/*
  ==============================================================================
    SECTION 2: NOTE DURATIONS & RHYTHMIC VALUES
  ==============================================================================
  
  STANDARD NOTE DURATIONS (in 4/4 time):
  
  Note Name         Duration        Beats        Ticks (960 ppqn)
  ────────────────────────────────────────────────────────────────
  Whole Note        1 bar           4            3840
  Half Note         1/2 bar         2            1920
  Quarter Note      1 beat          1            960
  Eighth Note       1/2 beat        0.5          480
  Sixteenth Note    1/4 beat        0.25         240
  Thirty-Second     1/8 beat        0.125        120
  
  DOTTED NOTES:
  Dot adds 50% to the duration
  
  Dotted Half:      3 beats (2 + 1)
  Dotted Quarter:   1.5 beats (1 + 0.5)
  Dotted Eighth:    0.75 beats (0.5 + 0.25)
  
  TUPLETS:
  
  Triplet:          3 notes in space of 2
  - Quarter note triplet = 3 notes in 2 beats
  - Eighth note triplet = 3 notes in 1 beat
  - Each note is 2/3 of normal duration
  
  Quintuplet:       5 notes in space of 4
  Septuplet:        7 notes in space of 4
  
  PPQN (Pulses Per Quarter Note):
  - MIDI standard timing resolution
  - Common values: 96, 192, 480, 960
  - Higher = more precise timing
  - 960 PPQN is CD-quality timing
*/

enum class NoteDuration {
    Whole,
    Half,
    Quarter,
    Eighth,
    Sixteenth,
    ThirtySecond,
    DottedHalf,
    DottedQuarter,
    DottedEighth,
    DottedSixteenth,
    TripletQuarter,
    TripletEighth,
    TripletSixteenth
};

struct RhythmicValue {
    float beats;        // Duration in quarter note beats
    int ticksPPQN960;   // Duration in MIDI ticks at 960 PPQN
    
    static RhythmicValue Whole()           { return {4.0f, 3840}; }
    static RhythmicValue Half()            { return {2.0f, 1920}; }
    static RhythmicValue Quarter()         { return {1.0f, 960}; }
    static RhythmicValue Eighth()          { return {0.5f, 480}; }
    static RhythmicValue Sixteenth()       { return {0.25f, 240}; }
    static RhythmicValue ThirtySecond()    { return {0.125f, 120}; }
    static RhythmicValue DottedHalf()      { return {3.0f, 2880}; }
    static RhythmicValue DottedQuarter()   { return {1.5f, 1440}; }
    static RhythmicValue DottedEighth()    { return {0.75f, 720}; }
    static RhythmicValue TripletQuarter()  { return {0.667f, 640}; }
    static RhythmicValue TripletEighth()   { return {0.333f, 320}; }
};

/*
  ==============================================================================
    SECTION 3: GROOVE PATTERNS & SYNCOPATION
  ==============================================================================
  
  SYNCOPATION: Emphasis on weak beats or off-beats
  - Creates rhythmic interest and forward momentum
  - Essential in funk, jazz, Latin, EDM
  
  Types of Syncopation:
  1. Off-beat accents (hits on "and" of beats)
  2. Anticipated beats (note before strong beat)
  3. Tied notes across bar lines
  
  COMMON GROOVE PATTERNS:
  
  BASIC DRUM PATTERNS (4/4):
  
  1. Rock Beat:
     Kick:  X---X---X---X---  (on 1 and 3)
     Snare: ----X-------X---  (on 2 and 4)
     HiHat: X-X-X-X-X-X-X-X-  (eighth notes)
  
  2. Disco/Four-on-Floor:
     Kick:  X---X---X---X---  (every quarter note)
     Snare: ----X-------X---  (on 2 and 4)
     HiHat: --X---X---X---X-  (off-beats)
  
  3. Hip-Hop:
     Kick:  X-------X-X-----  (syncopated)
     Snare: ----X-------X---  (backbeat)
     HiHat: X-X-X-X-X-X-X-X-  (steady)
  
  4. Trap:
     Kick:  X-------X-X-----  (808-style)
     Snare: --------X-------  (sparse)
     HiHat: X-X-X-X-X-X-X-X-  (rapid, 1/32 triplets)
  
  5. Breakbeat (Amen Break style):
     Kick:  X-------X-----X-
     Snare: ----X-------X---
     HiHat: X-X-X-X-X-X-X-X-
  
  BASS PATTERNS:
  
  1. On-Beat (Disco):
     Pattern: X---X---X---X---
     Notes:   1---2---3---4---
  
  2. Syncopated (Funk):
     Pattern: X-X---X-X-----X-
     Notes:   1-&---3-&-----4&
  
  3. Walking Bass (Jazz):
     Pattern: X-X-X-X-X-X-X-X-
     Notes:   Quarter notes connecting chord tones
  
  SWING & SHUFFLE:
  
  Straight Feel:
  Eighth notes evenly divided: ♪♪ = 50/50
  
  Swing Feel:
  Eighth notes uneven: ♪♪ = 67/33 (like triplets)
  First note longer, second shorter
  Common in jazz, blues
  
  Shuffle:
  Similar to swing but more pronounced
  Used in blues, boogie-woogie
  
  SWING RATIO:
  0%    = Straight (1:1)
  50%   = Moderate swing (2:1)
  67%   = Full swing (triplet feel)
  75%   = Hard swing (3:1)
*/

struct GroovePattern {
    std::string name;
    std::vector<float> kickTiming;    // Beat positions
    std::vector<float> snareTiming;   // Beat positions
    std::vector<float> hihatTiming;   // Beat positions
    std::string genre;
    
    static GroovePattern BasicRock() {
        return {
            "Basic Rock",
            {0.0f, 2.0f},           // Kick on 1 and 3
            {1.0f, 3.0f},           // Snare on 2 and 4
            {0.0f, 0.5f, 1.0f, 1.5f, 2.0f, 2.5f, 3.0f, 3.5f},  // Eighth notes
            "Rock"
        };
    }
    
    static GroovePattern FourOnFloor() {
        return {
            "Four-on-Floor",
            {0.0f, 1.0f, 2.0f, 3.0f},  // Every beat
            {1.0f, 3.0f},               // Backbeat
            {0.5f, 1.5f, 2.5f, 3.5f},  // Off-beats
            "EDM/Disco"
        };
    }
    
    static GroovePattern HipHop() {
        return {
            "Hip-Hop",
            {0.0f, 2.0f, 2.5f},    // Syncopated kick
            {1.0f, 3.0f},          // Backbeat
            {0.0f, 0.5f, 1.0f, 1.5f, 2.0f, 2.5f, 3.0f, 3.5f},
            "Hip-Hop"
        };
    }
};

/*
  ==============================================================================
    SECTION 4: RHYTHM GENERATOR CLASS
  ==============================================================================
*/

class RhythmGenerator {
public:
    RhythmGenerator(int bpm = 120, int ppqn = 960) 
        : tempo(bpm), 
          pulsesPerQuarter(ppqn),
          generator(std::random_device{}()),
          distribution(0.0, 1.0) {}
    
    // Generate rhythm pattern with specified note density
    std::vector<float> generateRhythmPattern(
        int numBeats,
        float density = 0.5f,      // 0.0 = sparse, 1.0 = every subdivision
        float subdivisionLevel = 4  // 4 = sixteenth notes
    ) {
        std::vector<float> pattern;
        float subdivision = 1.0f / subdivisionLevel;
        
        for (float beat = 0; beat < numBeats; beat += subdivision) {
            if (distribution(generator) < density) {
                pattern.push_back(beat);
            }
        }
        
        // Ensure first beat is always present
        if (pattern.empty() || pattern[0] != 0.0f) {
            pattern.insert(pattern.begin(), 0.0f);
        }
        
        return pattern;
    }
    
    // Generate syncopated pattern
    std::vector<float> generateSyncopatedPattern(int numBeats) {
        std::vector<float> pattern;
        
        // Start with basic grid
        float subdivision = 0.25f;  // Sixteenth notes
        
        for (float beat = 0; beat < numBeats; beat += subdivision) {
            bool isStrongBeat = (static_cast<int>(beat * 4) % 4 == 0);
            bool isWeakBeat = (static_cast<int>(beat * 4) % 4 == 2);
            bool isOffBeat = (static_cast<int>(beat * 4) % 2 == 1);
            
            // Syncopation: emphasize off-beats, skip some strong beats
            if (isOffBeat && distribution(generator) < 0.7f) {
                pattern.push_back(beat);
            } else if (isWeakBeat && distribution(generator) < 0.4f) {
                pattern.push_back(beat);
            } else if (isStrongBeat && distribution(generator) < 0.3f) {
                pattern.push_back(beat);
            }
        }
        
        return pattern;
    }
    
    // Generate groove pattern (kick, snare, hihat)
    struct DrumPattern {
        std::vector<float> kick;
        std::vector<float> snare;
        std::vector<float> hihat;
    };
    
    DrumPattern generateDrumPattern(const std::string& style = "rock") {
        if (style == "rock") {
            return {
                {0.0f, 2.0f},                                           // Kick
                {1.0f, 3.0f},                                           // Snare
                {0.0f, 0.5f, 1.0f, 1.5f, 2.0f, 2.5f, 3.0f, 3.5f}      // HiHat
            };
        } else if (style == "edm") {
            return {
                {0.0f, 1.0f, 2.0f, 3.0f},                             // Four-on-floor
                {1.0f, 3.0f},                                          // Backbeat
                {0.5f, 1.5f, 2.5f, 3.5f}                              // Off-beat hats
            };
        } else if (style == "hiphop") {
            return {
                {0.0f, 2.0f, 2.5f},                                   // Syncopated kick
                {1.0f, 3.0f},                                          // Backbeat
                {0.0f, 0.5f, 1.0f, 1.5f, 2.0f, 2.5f, 3.0f, 3.5f}     // Steady hats
            };
        } else if (style == "trap") {
            DrumPattern trap;
            trap.kick = {0.0f, 2.0f, 2.5f, 3.75f};
            trap.snare = {1.0f, 3.0f};
            
            // Rapid hi-hats (32nd notes)
            for (float beat = 0; beat < 4.0f; beat += 0.125f) {
                trap.hihat.push_back(beat);
            }
            
            return trap;
        }
        
        // Default to rock
        return generateDrumPattern("rock");
    }
    
    // Convert beats to MIDI ticks
    int beatsToTicks(float beats) const {
        return static_cast<int>(beats * pulsesPerQuarter);
    }
    
    // Convert MIDI ticks to beats
    float ticksToBeats(int ticks) const {
        return static_cast<float>(ticks) / pulsesPerQuarter;
    }
    
    // Calculate note duration in milliseconds
    float beatsToDuration(float beats) const {
        float beatsPerSecond = tempo / 60.0f;
        return (beats / beatsPerSecond) * 1000.0f;  // milliseconds
    }
    
    // Apply swing to straight timing
    std::vector<float> applySwing(
        const std::vector<float>& straightTiming,
        float swingAmount = 0.67f  // 0.5 = straight, 0.67 = triplet swing
    ) {
        std::vector<float> swung;
        
        for (float beat : straightTiming) {
            float wholeBeat = std::floor(beat);
            float fraction = beat - wholeBeat;
            
            // Apply swing to off-beats (0.5 position)
            if (std::abs(fraction - 0.5f) < 0.01f) {
                float swungFraction = swingAmount;
                swung.push_back(wholeBeat + swungFraction);
            } else {
                swung.push_back(beat);
            }
        }
        
        return swung;
    }
    
    // Quantize timing to grid
    std::vector<float> quantize(
        const std::vector<float>& timing,
        float gridSize = 0.25f,  // 0.25 = sixteenth note grid
        float strength = 1.0f    // 0.0 = no quantize, 1.0 = full quantize
    ) {
        std::vector<float> quantized;
        
        for (float time : timing) {
            float nearestGrid = std::round(time / gridSize) * gridSize;
            float quantizedTime = time + (nearestGrid - time) * strength;
            quantized.push_back(quantizedTime);
        }
        
        return quantized;
    }
    
    // Humanize timing (add random variation)
    std::vector<float> humanize(
        const std::vector<float>& timing,
        float amount = 0.05f  // Max variation in beats (0.05 = 1/20 of a beat)
    ) {
        std::vector<float> humanized;
        std::uniform_real_distribution<> humanizeDist(-amount, amount);
        
        for (float time : timing) {
            float variation = humanizeDist(generator);
            humanized.push_back(std::max(0.0f, time + variation));
        }
        
        return humanized;
    }
    
    // Generate euclidean rhythm
    std::vector<float> generateEuclideanRhythm(
        int pulses,      // Number of hits
        int steps,       // Total number of steps
        int rotation = 0 // Rotate pattern
    ) {
        // Bjorklund's algorithm for euclidean rhythms
        std::vector<std::vector<int>> pattern;
        
        for (int i = 0; i < steps; ++i) {
            pattern.push_back(i < pulses ? std::vector<int>{1} : std::vector<int>{0});
        }
        
        int divisor = steps - pulses;
        
        while (divisor > 1) {
            int quotient = pulses / divisor;
            int remainder = pulses % divisor;
            
            for (int i = 0; i < divisor; ++i) {
                for (int j = 0; j < quotient; ++j) {
                    pattern[i].insert(pattern[i].end(), 
                                    pattern[pulses + i].begin(), 
                                    pattern[pulses + i].end());
                }
            }
            
            pulses = divisor;
            divisor = remainder;
        }
        
        // Flatten pattern
        std::vector<int> flat;
        for (const auto& group : pattern) {
            flat.insert(flat.end(), group.begin(), group.end());
        }
        
        // Apply rotation
        std::rotate(flat.begin(), flat.begin() + rotation, flat.end());
        
        // Convert to beat positions
        std::vector<float> rhythm;
        float beatStep = 4.0f / steps;  // Assuming 4 beats
        
        for (size_t i = 0; i < flat.size(); ++i) {
            if (flat[i] == 1) {
                rhythm.push_back(i * beatStep);
            }
        }
        
        return rhythm;
    }
    
    void setTempo(int bpm) { tempo = bpm; }
    int getTempo() const { return tempo; }
    int getPPQN() const { return pulsesPerQuarter; }

private:
    int tempo;
    int pulsesPerQuarter;
    std::mt19937 generator;
    std::uniform_real_distribution<> distribution;
};

/*
  ==============================================================================
    SECTION 5: RHYTHM ANALYSIS TOOLS
  ==============================================================================
*/

class RhythmAnalyzer {
public:
    // Calculate rhythmic density
    static float calculateDensity(const std::vector<float>& pattern, float totalBeats) {
        return static_cast<float>(pattern.size()) / totalBeats;
    }
    
    // Detect syncopation level
    static float calculateSyncopation(const std::vector<float>& pattern) {
        int syncopatedNotes = 0;
        
        for (float beat : pattern) {
            float fraction = beat - std::floor(beat);
            
            // Check if it's an off-beat (not on strong beats)
            bool isOffBeat = (std::abs(fraction - 0.5f) < 0.01f) ||
                           (std::abs(fraction - 0.25f) < 0.01f) ||
                           (std::abs(fraction - 0.75f) < 0.01f);
            
            if (isOffBeat) {
                syncopatedNotes++;
            }
        }
        
        return static_cast<float>(syncopatedNotes) / pattern.size();
    }
    
    // Detect if pattern has swing
    static bool detectSwing(const std::vector<float>& pattern, float& swingAmount) {
        std::vector<float> offBeatPositions;
        
        for (float beat : pattern) {
            float wholeBeat = std::floor(beat);
            float fraction = beat - wholeBeat;
            
            if (fraction > 0.4f && fraction < 0.8f) {
                offBeatPositions.push_back(fraction);
            }
        }
        
        if (offBeatPositions.size() < 2) return false;
        
        // Calculate average off-beat position
        float avgPosition = 0.0f;
        for (float pos : offBeatPositions) {
            avgPosition += pos;
        }
        avgPosition /= offBeatPositions.size();
        
        swingAmount = avgPosition;
        
        // If average is significantly different from 0.5, it's swung
        return std::abs(avgPosition - 0.5f) > 0.05f;
    }
};

} // namespace RhythmTheory
