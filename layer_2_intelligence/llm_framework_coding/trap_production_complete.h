// trap_production_complete.h
// Comprehensive Trap Production Techniques
// Signature 808 bass patterns, hi-hat rolls, snare fills, and vocal chops

#pragma once
#include <vector>
#include <cmath>
#include <algorithm>

namespace TrapProduction {

// ============================================================================
// 808 BASS PATTERNS
// ============================================================================

class Trap808Bass {
public:
    // Classic 808 kick with pitch envelope
    static float generate808Kick(float phase, float time, float decay = 0.3f) {
        // Pitch envelope: starts high, drops quickly
        float pitchEnv = 1.0f + 8.0f * expf(-time * 40.0f);
        float freq = 55.0f * pitchEnv; // Start at ~440Hz, drop to 55Hz
        
        // Amplitude envelope
        float ampEnv = expf(-time / decay);
        
        // Sine wave with harmonics for punch
        float sine = sinf(2.0f * M_PI * freq * time);
        float harmonic = 0.3f * sinf(4.0f * M_PI * freq * time);
        
        // Add click for attack
        float click = expf(-time * 200.0f) * 0.5f;
        
        return (sine + harmonic + click) * ampEnv;
    }
    
    // Sliding 808 bass (glide between notes)
    static float generate808Slide(float& currentPitch, float targetPitch, 
                                  float slideTime, float deltaTime) {
        float glideSpeed = 1.0f / slideTime;
        currentPitch += (targetPitch - currentPitch) * glideSpeed * deltaTime;
        return currentPitch;
    }
    
    // 808 bass pattern generator
    struct Bass808Pattern {
        std::vector<float> notes = {
            36.0f, 36.0f, 41.0f, 36.0f, // Root, Root, Fifth, Root
            38.0f, 36.0f, 34.0f, 36.0f  // Up, Root, Down, Root
        };
        std::vector<float> velocities = {
            1.0f, 0.7f, 0.6f, 0.8f,
            0.7f, 0.9f, 0.5f, 0.8f
        };
        std::vector<bool> slides = {
            false, false, true, false,
            true, false, true, false
        };
    };
};

// ============================================================================
// HI-HAT ROLLS AND PATTERNS
// ============================================================================

class TrapHiHats {
public:
    // Generate trap hi-hat roll with acceleration
    static std::vector<float> generateHiHatRoll(float startInterval, 
                                                 float endInterval,
                                                 float duration,
                                                 float sampleRate) {
        std::vector<float> roll;
        float time = 0.0f;
        float currentInterval = startInterval;
        
        while (time < duration) {
            roll.push_back(time);
            // Exponential acceleration
            float progress = time / duration;
            currentInterval = startInterval + (endInterval - startInterval) * progress * progress;
            time += currentInterval;
        }
        return roll;
    }
    
    // Triplet hi-hat pattern (characteristic trap feel)
    struct TripletPattern {
        static std::vector<float> generate(float bpm, int bars) {
            float beatDuration = 60.0f / bpm;
            float tripletDuration = beatDuration / 3.0f;
            std::vector<float> pattern;
            
            for (int bar = 0; bar < bars; ++bar) {
                for (int beat = 0; beat < 4; ++beat) {
                    float beatStart = (bar * 4 + beat) * beatDuration;
                    // Triplet subdivision
                    pattern.push_back(beatStart);
                    pattern.push_back(beatStart + tripletDuration);
                    pattern.push_back(beatStart + tripletDuration * 2);
                }
            }
            return pattern;
        }
        
        // Velocity accents for groove
        static std::vector<float> generateVelocities(int numHits) {
            std::vector<float> velocities;
            for (int i = 0; i < numHits; ++i) {
                // Accent every 4th hit
                float vel = (i % 4 == 0) ? 1.0f : 0.5f;
                velocities.push_back(vel);
            }
            return velocities;
        }
    };
    
    // Open/closed hi-hat alternation
    static bool isOpenHat(int step, int pattern = 0b10101010) {
        return (pattern >> (step % 8)) & 1;
    }
};

// ============================================================================
// SNARE FILLS AND DRUM PATTERNS
// ============================================================================

class TrapDrums {
public:
    // Classic trap snare with layering
    struct TrapSnare {
        float snareBody;      // Main snare hit
        float clap;           // Layered clap
        float snap;           // High-frequency snap
        float reverb;         // Reverb amount
        
        static TrapSnare generate(float velocity) {
            TrapSnare snare;
            snare.snareBody = velocity;
            snare.clap = velocity * 0.7f;
            snare.snap = velocity * 0.4f;
            snare.reverb = 0.3f;
            return snare;
        }
    };
    
    // Trap drum pattern (classic)
    static std::vector<int> getClassicPattern() {
        // K = Kick, S = Snare, H = Hi-hat, - = Rest
        // Pattern over 16 steps (4 beats)
        return {
            1, 0, 0, 1, // K--K
            2, 0, 0, 0, // S---
            1, 0, 1, 0, // K-K-
            2, 0, 0, 0  // S---
        }; // 0=rest, 1=kick, 2=snare
    }
    
    // Snare fill generator (for transitions)
    static std::vector<float> generateSnareFill(float duration, 
                                                 float density = 0.5f) {
        std::vector<float> fill;
        float interval = (1.0f - density) * 0.125f; // Faster as density increases
        
        for (float t = 0; t < duration; t += interval) {
            fill.push_back(t);
            interval *= 0.9f; // Speed up over time
        }
        return fill;
    }
};

// ============================================================================
// VOCAL CHOPS AND MANIPULATION
// ============================================================================

class TrapVocalChops {
public:
    // Slice audio into chops
    struct VocalChop {
        float startTime;
        float duration;
        float pitch;        // Semitones
        float reverse;      // 0.0 = forward, 1.0 = reverse
        float stutter;      // Repeat count
    };
    
    // Generate chopped vocal pattern
    static std::vector<VocalChop> generateChopPattern(float barDuration) {
        std::vector<VocalChop> pattern;
        float eighthNote = barDuration / 8.0f;
        
        // Rhythmic chop pattern
        pattern.push_back({0.0f, eighthNote * 0.5f, 0.0f, 0.0f, 1.0f});
        pattern.push_back({eighthNote * 1.0f, eighthNote * 0.25f, 7.0f, 0.0f, 2.0f});
        pattern.push_back({eighthNote * 2.0f, eighthNote, 0.0f, 1.0f, 1.0f});
        pattern.push_back({eighthNote * 4.0f, eighthNote * 0.5f, -5.0f, 0.0f, 3.0f});
        pattern.push_back({eighthNote * 6.0f, eighthNote * 0.75f, 12.0f, 0.0f, 1.0f});
        
        return pattern;
    }
    
    // Pitch shift for vocal chops
    static float pitchShift(float sample, float semitones) {
        float ratio = powf(2.0f, semitones / 12.0f);
        return sample * ratio; // Simplified - use proper pitch shifting in real implementation
    }
    
    // Stutter effect
    static std::vector<float> applyStutter(const std::vector<float>& input,
                                          float chopSize, int repeats) {
        std::vector<float> output;
        int chopSamples = static_cast<int>(chopSize);
        
        for (size_t i = 0; i < input.size(); i += chopSamples) {
            for (int r = 0; r < repeats; ++r) {
                for (int s = 0; s < chopSamples && (i + s) < input.size(); ++s) {
                    output.push_back(input[i + s] * (1.0f - r * 0.1f)); // Fade repeats
                }
            }
        }
        return output;
    }
};

// ============================================================================
// TRAP ARRANGEMENT AND STRUCTURE
// ============================================================================

class TrapArrangement {
public:
    enum Section {
        INTRO,
        BUILDUP,
        DROP,
        BREAKDOWN,
        OUTRO
    };
    
    struct ArrangementSection {
        Section type;
        int startBar;
        int duration;
        float intensity;
    };
    
    // Classic trap arrangement
    static std::vector<ArrangementSection> getClassicStructure() {
        return {
            {INTRO, 0, 8, 0.3f},        // Intro: 8 bars, low intensity
            {BUILDUP, 8, 8, 0.7f},      // Buildup: 8 bars
            {DROP, 16, 16, 1.0f},       // Drop: 16 bars, full intensity
            {BREAKDOWN, 32, 8, 0.4f},   // Breakdown: 8 bars
            {DROP, 40, 16, 1.0f},       // Drop 2: 16 bars
            {OUTRO, 56, 8, 0.2f}        // Outro: 8 bars
        };
    }
    
    // Generate buildup tension
    static float generateBuildup(float progress, float intensity = 1.0f) {
        // Exponential rise
        float tension = powf(progress, 2.0f) * intensity;
        // Add noise sweep
        float noiseSweep = progress * 0.3f;
        return tension + noiseSweep;
    }
};

} // namespace TrapProduction
