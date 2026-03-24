// house_production_complete.h
// Comprehensive House Music Production Techniques
// Four-on-floor kicks, sidechain pumping, classic house chords, groove patterns

#pragma once
#include <vector>
#include <cmath>
#include <algorithm>

namespace HouseProduction {

// ============================================================================
// FOUR-ON-THE-FLOOR KICK PATTERNS
// ============================================================================

class FourOnFloorKick {
public:
    // Classic house kick drum
    static float generateHouseKick(float time, float decay = 0.4f) {
        // Sub frequency with pitch envelope
        float pitchEnv = 1.0f + 4.0f * expf(-time * 50.0f);
        float subFreq = 50.0f * pitchEnv;
        float sub = sinf(2.0f * M_PI * subFreq * time);
        
        // Mid punch frequency
        float midFreq = 150.0f * (1.0f + 2.0f * expf(-time * 40.0f));
        float mid = sinf(2.0f * M_PI * midFreq * time) * 0.4f;
        
        // Click/attack transient
        float click = expf(-time * 150.0f) * 0.6f;
        
        // Overall envelope
        float envelope = expf(-time / decay);
        
        // Soft compression/saturation
        float output = (sub + mid + click) * envelope;
        return tanhf(output * 1.2f);
    }
    
    // Four-on-floor pattern (kick on every beat)
    static std::vector<float> getFourOnFloorPattern(float bpm, int bars) {
        std::vector<float> pattern;
        float beatDuration = 60.0f / bpm;
        
        for (int bar = 0; bar < bars; ++bar) {
            for (int beat = 0; beat < 4; ++beat) {
                pattern.push_back((bar * 4 + beat) * beatDuration);
            }
        }
        return pattern;
    }
    
    // Kick processing (EQ and compression)
    struct KickProcessing {
        float subBoost = 1.4f;       // Sub frequency boost
        float midCut = 0.7f;         // Mid frequency cut (200-500Hz)
        float highBoost = 1.1f;      // High-end click
        float compression = 0.8f;    // Compression amount
        
        static float process(float sample, const KickProcessing& settings) {
            // Simulate EQ (simplified)
            float processed = sample * settings.subBoost;
            // Soft clipping for compression
            processed = tanhf(processed * (1.0f + settings.compression));
            return processed;
        }
    };
};

// ============================================================================
// SIDECHAIN COMPRESSION (PUMPING EFFECT)
// ============================================================================

class SidechainPumping {
public:
    // Generate sidechain envelope from kick trigger
    static float generateSidechainEnvelope(float time, float attack = 0.001f,
                                          float release = 0.15f, float depth = 0.7f) {
        if (time < attack) {
            // Quick duck down
            float t = time / attack;
            return 1.0f - (depth * t);
        } else {
            // Gradual return
            float t = (time - attack) / release;
            t = std::min(t, 1.0f);
            return 1.0f - depth + (depth * t);
        }
    }
    
    // Apply sidechain to signal
    static float applySidechain(float input, float sidechainGain) {
        return input * sidechainGain;
    }
    
    // Sidechain settings for different elements
    struct SidechainSettings {
        float attack;
        float release;
        float depth;
        
        static SidechainSettings forBass() {
            return {0.001f, 0.2f, 0.8f}; // Heavy ducking
        }
        
        static SidechainSettings forPads() {
            return {0.005f, 0.25f, 0.6f}; // Medium ducking
        }
        
        static SidechainSettings forChords() {
            return {0.001f, 0.15f, 0.5f}; // Light ducking
        }
    };
};

// ============================================================================
// CLASSIC HOUSE CHORD PROGRESSIONS
// ============================================================================

class HouseChords {
public:
    // Classic house chord voicings (7th and 9th chords)
    struct ChordVoicing {
        std::vector<int> notes; // MIDI note numbers
        std::string name;
    };
    
    // Common house chord progressions
    static std::vector<ChordVoicing> getMinorHouseProgression() {
        // Am7 - Dm7 - G7 - Cmaj7
        return {
            {{57, 60, 64, 67}, "Am7"},    // A C E G
            {{62, 65, 69, 72}, "Dm7"},    // D F A C
            {{55, 59, 62, 65}, "G7"},     // G B D F
            {{60, 64, 67, 71}, "Cmaj7"}   // C E G B
        };
    }
    
    static std::vector<ChordVoicing> getSoulfulProgression() {
        // Dm9 - G9 - Cmaj9 - Am9
        return {
            {{62, 65, 69, 72, 76}, "Dm9"},    // D F A C E
            {{55, 59, 62, 65, 69}, "G9"},     // G B D F A
            {{60, 64, 67, 71, 74}, "Cmaj9"},  // C E G B D
            {{57, 60, 64, 67, 71}, "Am9"}     // A C E G B
        };
    }
    
    // Stab pattern (short chord hits)
    static std::vector<float> generateStabPattern(float bpm, int bars) {
        std::vector<float> pattern;
        float beatDuration = 60.0f / bpm;
        float sixteenthNote = beatDuration / 4.0f;
        
        for (int bar = 0; bar < bars; ++bar) {
            float barStart = bar * beatDuration * 4.0f;
            // Offbeat stabs (classic house)
            pattern.push_back(barStart + sixteenthNote * 2);   // Just after beat 1
            pattern.push_back(barStart + sixteenthNote * 6);   // Just after beat 2
            pattern.push_back(barStart + sixteenthNote * 10);  // Just after beat 3
            pattern.push_back(barStart + sixteenthNote * 14);  // Just after beat 4
        }
        return pattern;
    }
    
    // Piano/Rhodes sound characteristics
    struct HousePianoTone {
        float brightness = 0.7f;
        float tremolo = 0.2f;
        float chorus = 0.3f;
        float reverb = 0.4f;
    };
};

// ============================================================================
// GROOVE AND SWING PATTERNS
// ============================================================================

class HouseGroove {
public:
    // Apply swing to timing
    static float applySwing(float straightTime, float swingAmount = 0.5f) {
        // Delay every other note slightly
        float position = fmodf(straightTime, 0.5f);
        bool isOffbeat = (static_cast<int>(straightTime / 0.25f) % 2) == 1;
        
        if (isOffbeat) {
            return straightTime + (swingAmount * 0.1f);
        }
        return straightTime;
    }
    
    // Shuffle hi-hat pattern
    static std::vector<float> generateShuffleHats(float bpm, int bars) {
        std::vector<float> pattern;
        float beatDuration = 60.0f / bpm;
        float swingBase = beatDuration / 4.0f;
        
        for (int bar = 0; bar < bars; ++bar) {
            for (int beat = 0; beat < 4; ++beat) {
                float beatStart = (bar * 4 + beat) * beatDuration;
                // Shuffle timing (long-short pattern)
                pattern.push_back(beatStart);
                pattern.push_back(beatStart + swingBase * 1.5f); // Delayed second hit
            }
        }
        return pattern;
    }
    
    // Velocity humanization
    static std::vector<float> humanizeVelocity(int numHits, float variation = 0.15f) {
        std::vector<float> velocities;
        for (int i = 0; i < numHits; ++i) {
            float random = (static_cast<float>(rand()) / RAND_MAX - 0.5f) * 2.0f;
            float velocity = 0.75f + (random * variation);
            velocity = std::max(0.5f, std::min(1.0f, velocity));
            velocities.push_back(velocity);
        }
        return velocities;
    }
    
    // Timing humanization (micro-timing)
    static float humanizeTiming(float exactTime, float variation = 0.005f) {
        float random = (static_cast<float>(rand()) / RAND_MAX - 0.5f) * 2.0f;
        return exactTime + (random * variation);
    }
};

// ============================================================================
// BASSLINE PATTERNS
// ============================================================================

class HouseBassline {
public:
    // Classic house bassline (root-fifth patterns)
    static std::vector<int> getRootFifthPattern() {
        // MIDI notes: root note followed by fifth
        return {
            36, 43, 36, 43,  // C - G - C - G
            36, 43, 36, 48   // C - G - C - C(high)
        };
    }
    
    // Funky bassline with passing notes
    static std::vector<int> getFunkyPattern() {
        return {
            36, 38, 39, 41,  // C - D - Eb - F
            43, 41, 39, 36   // G - F - Eb - C
        };
    }
    
    // Bass envelope (plucky house bass)
    struct BassEnvelope {
        float attack = 0.005f;
        float decay = 0.15f;
        float sustain = 0.4f;
        float release = 0.1f;
        
        float process(float time, float noteLength) {
            if (time < attack) {
                return time / attack;
            } else if (time < attack + decay) {
                float t = (time - attack) / decay;
                return 1.0f - (1.0f - sustain) * t;
            } else if (time < noteLength) {
                return sustain;
            } else {
                float t = (time - noteLength) / release;
                return sustain * (1.0f - std::min(t, 1.0f));
            }
        }
    };
    
    // Sub bass layer
    static float generateSubBass(float frequency, float phase) {
        // Pure sine wave for sub
        return sinf(2.0f * M_PI * frequency * phase) * 0.8f;
    }
};

// ============================================================================
// VOCAL SAMPLES AND HOOKS
// ============================================================================

class HouseVocals {
public:
    // Vocal chop pattern
    static std::vector<float> generateVocalChopPattern(float barDuration) {
        std::vector<float> pattern;
        float sixteenthNote = barDuration / 16.0f;
        
        // Rhythmic vocal chops
        for (int i : {0, 4, 8, 10, 12, 14}) {
            pattern.push_back(i * sixteenthNote);
        }
        return pattern;
    }
    
    // Vocal delay throw (classic house technique)
    struct VocalDelay {
        float delayTime = 0.375f;  // Dotted eighth note
        float feedback = 0.4f;
        float wetMix = 0.5f;
        
        static float applyDelay(float input, float time, const VocalDelay& settings) {
            // Simplified delay
            float delayed = input * settings.feedback;
            return input + (delayed * settings.wetMix);
        }
    };
    
    // Reverb settings for house vocals
    struct VocalReverb {
        float roomSize = 0.6f;
        float damping = 0.5f;
        float wetMix = 0.3f;
        float predelay = 0.02f;
    };
};

// ============================================================================
// ARRANGEMENT STRUCTURE
// ============================================================================

class HouseArrangement {
public:
    enum Section {
        INTRO,
        BUILDUP,
        DROP,
        BREAKDOWN,
        BUILD_2,
        DROP_2,
        OUTRO
    };
    
    struct ArrangementSection {
        Section type;
        int startBar;
        int duration;
        float energy;
        bool hasVocals;
    };
    
    // Classic house arrangement
    static std::vector<ArrangementSection> getClassicStructure() {
        return {
            {INTRO, 0, 16, 0.4f, false},       // Intro: 16 bars
            {BUILDUP, 16, 16, 0.7f, true},     // Build with vocals
            {DROP, 32, 32, 1.0f, true},        // Main drop
            {BREAKDOWN, 64, 16, 0.5f, true},   // Breakdown
            {BUILD_2, 80, 8, 0.8f, true},      // Short build
            {DROP_2, 88, 32, 1.0f, true},      // Second drop
            {OUTRO, 120, 16, 0.3f, false}      // Outro
        };
    }
    
    // Filter sweep automation
    static float generateFilterSweep(float progress, float startFreq = 200.0f,
                                    float endFreq = 8000.0f) {
        return startFreq * powf(endFreq / startFreq, progress);
    }
};

} // namespace HouseProduction
