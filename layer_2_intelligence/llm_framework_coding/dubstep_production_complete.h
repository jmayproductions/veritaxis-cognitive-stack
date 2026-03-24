// dubstep_production_complete.h
// Comprehensive Dubstep Production Techniques
// Wobble bass, LFO modulation, half-time drums, buildup and drop structures

#pragma once
#include <vector>
#include <cmath>
#include <algorithm>

namespace DubstepProduction {

// ============================================================================
// WOBBLE BASS SYNTHESIS
// ============================================================================

class WobbleBass {
public:
    // LFO-modulated filter for classic wobble
    static float generateWobble(float phase, float lfoPhase, float lfoRate) {
        // Generate rich harmonics (sawtooth base)
        float saw = 0.0f;
        for (int h = 1; h <= 8; ++h) {
            saw += sinf(h * phase) / static_cast<float>(h);
        }
        saw *= 0.4f;
        
        // LFO for filter modulation (quarter note typical)
        float lfo = (sinf(lfoPhase * 2.0f * M_PI) + 1.0f) * 0.5f;
        
        // Waveshaping for aggressive sound
        float shaped = tanhf(saw * 3.0f);
        
        // Apply LFO to cutoff simulation (amplitude modulation)
        return shaped * (0.2f + lfo * 0.8f);
    }
    
    // Multi-pattern wobble types
    enum WobblePattern {
        QUARTER_NOTE,     // Standard 4/4 wobble
        TRIPLET,          // Triplet feel
        SYNCOPATED,       // Off-beat wobble
        GROWL,            // Fast modulation
        TRANSFORMER       // Talking bass effect
    };
    
    static float getLFORate(WobblePattern pattern, float bpm) {
        float beatDuration = 60.0f / bpm;
        switch (pattern) {
            case QUARTER_NOTE: return 1.0f / beatDuration;
            case TRIPLET: return 3.0f / beatDuration;
            case SYNCOPATED: return 0.5f / beatDuration;
            case GROWL: return 8.0f / beatDuration;
            case TRANSFORMER: return 16.0f / beatDuration;
        }
        return 1.0f / beatDuration;
    }
    
    // Formant-style modulation for talking bass
    struct FormantWobble {
        float freq1, freq2, freq3; // Formant frequencies
        float q1, q2, q3;          // Formant Q values
        
        static FormantWobble getVowel(char vowel) {
            switch (vowel) {
                case 'a': return {800.0f, 1150.0f, 2900.0f, 6.0f, 8.0f, 10.0f};
                case 'e': return {350.0f, 2000.0f, 2800.0f, 5.0f, 12.0f, 10.0f};
                case 'i': return {270.0f, 2140.0f, 2950.0f, 4.0f, 20.0f, 15.0f};
                case 'o': return {450.0f, 800.0f, 2830.0f, 6.0f, 8.0f, 10.0f};
                case 'u': return {325.0f, 700.0f, 2700.0f, 5.0f, 8.0f, 10.0f};
                default: return {500.0f, 1500.0f, 2500.0f, 5.0f, 10.0f, 10.0f};
            }
        }
    };
};

// ============================================================================
// LFO MODULATION SYSTEMS
// ============================================================================

class DubstepLFO {
public:
    // Complex LFO with multiple waveforms
    enum WaveShape {
        SINE,
        TRIANGLE,
        SQUARE,
        SAW_UP,
        SAW_DOWN,
        RANDOM
    };
    
    static float generate(float phase, WaveShape shape) {
        switch (shape) {
            case SINE:
                return (sinf(phase * 2.0f * M_PI) + 1.0f) * 0.5f;
            
            case TRIANGLE:
                return 1.0f - fabsf(fmodf(phase * 2.0f, 2.0f) - 1.0f);
            
            case SQUARE:
                return (fmodf(phase, 1.0f) < 0.5f) ? 1.0f : 0.0f;
            
            case SAW_UP:
                return fmodf(phase, 1.0f);
            
            case SAW_DOWN:
                return 1.0f - fmodf(phase, 1.0f);
            
            case RANDOM:
                return static_cast<float>(rand()) / RAND_MAX;
        }
        return 0.0f;
    }
    
    // Multi-stage envelope for wobble bass
    struct WobbleEnvelope {
        float attack = 0.01f;
        float decay = 0.1f;
        float sustain = 0.7f;
        float release = 0.3f;
        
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
                return sustain * (1.0f - t);
            }
        }
    };
};

// ============================================================================
// HALF-TIME DRUM PATTERNS
// ============================================================================

class HalfTimeDrums {
public:
    // Classic dubstep half-time pattern
    struct HalfTimePattern {
        static std::vector<int> getClassicPattern() {
            // 16 steps representing 2 bars (half-time feel)
            // 0=rest, 1=kick, 2=snare
            return {
                1, 0, 0, 0,  // Kick on 1
                0, 0, 0, 0,  // Rest
                2, 0, 0, 0,  // Snare on 3 (of half-time)
                0, 0, 0, 0   // Rest
            };
        }
        
        // Ghost notes for groove
        static std::vector<float> getGhostNotes() {
            return {
                0.0f, 0.2f, 0.0f, 0.15f,
                0.0f, 0.25f, 0.0f, 0.1f,
                0.0f, 0.15f, 0.0f, 0.2f,
                0.0f, 0.3f, 0.0f, 0.1f
            };
        }
    };
    
    // Layered snare technique
    struct LayeredSnare {
        float acousticSnare;
        float clap;
        float rimshot;
        float reverb;
        float delay;
        
        static LayeredSnare generate(float velocity) {
            LayeredSnare snare;
            snare.acousticSnare = velocity;
            snare.clap = velocity * 0.6f;
            snare.rimshot = velocity * 0.3f;
            snare.reverb = 0.4f; // Heavy reverb
            snare.delay = 0.2f;  // Short delay
            return snare;
        }
    };
    
    // Kick processing
    static float processKick(float sample, float subBoost = 1.5f) {
        // Heavy sub-bass emphasis
        float sub = sample * subBoost;
        // Soft clipping for punch
        return tanhf(sub * 1.5f);
    }
};

// ============================================================================
// BUILDUP TECHNIQUES
// ============================================================================

class DubstepBuildup {
public:
    // Riser/uplifter generator
    static float generateRiser(float progress, float startFreq = 100.0f, 
                              float endFreq = 8000.0f) {
        // Exponential frequency sweep
        float freq = startFreq * powf(endFreq / startFreq, progress);
        
        // White noise filtered
        float noise = (static_cast<float>(rand()) / RAND_MAX) * 2.0f - 1.0f;
        
        // Simple bandpass simulation
        float filtered = noise * (0.3f + progress * 0.7f);
        
        // Amplitude envelope
        float amplitude = powf(progress, 0.7f);
        
        return filtered * amplitude;
    }
    
    // Reverse crash/cymbal
    static std::vector<float> generateReverseCrash(int samples, float decay = 0.5f) {
        std::vector<float> crash(samples);
        for (int i = 0; i < samples; ++i) {
            float t = static_cast<float>(i) / samples;
            // Generate noise
            float noise = (static_cast<float>(rand()) / RAND_MAX) * 2.0f - 1.0f;
            // Reverse envelope (builds up)
            float envelope = powf(t, decay);
            crash[i] = noise * envelope;
        }
        return crash;
    }
    
    // Tension building techniques
    static float applyTension(float time, float buildDuration) {
        float progress = time / buildDuration;
        
        // High-pass filter sweep (removes lows)
        float hpfAmount = progress;
        
        // Volume automation
        float volume = 0.5f + progress * 0.5f;
        
        // Reverb increase
        float reverbAmount = 0.1f + progress * 0.4f;
        
        return volume * (1.0f + reverbAmount);
    }
};

// ============================================================================
// DROP STRUCTURES
// ============================================================================

class DubstepDrop {
public:
    // Impact on drop
    static float generateDropImpact(float time) {
        // Sub hit
        float subHit = sinf(2.0f * M_PI * 50.0f * time) * expf(-time * 10.0f);
        
        // Noise burst
        float noise = (static_cast<float>(rand()) / RAND_MAX - 0.5f) * expf(-time * 30.0f);
        
        // Reverb tail
        float reverb = expf(-time * 2.0f) * 0.3f;
        
        return subHit + noise + reverb;
    }
    
    // Drop arrangement structure
    struct DropSection {
        enum Type {
            INTRO_DROP,      // Initial impact
            MAIN_DROP,       // Full wobble bass
            MINI_DROP,       // Half intensity
            OUTRO_DROP       // Final section
        };
        
        Type type;
        int bars;
        float intensity;
        bool hasBreak;
    };
    
    static std::vector<DropSection> getClassicDropStructure() {
        return {
            {DropSection::INTRO_DROP, 4, 0.8f, false},
            {DropSection::MAIN_DROP, 8, 1.0f, false},
            {DropSection::MINI_DROP, 4, 0.6f, true},
            {DropSection::MAIN_DROP, 8, 1.0f, false}
        };
    }
    
    // Sidechain ducking for drop
    static float applySidechainDuck(float time, float attack = 0.01f, 
                                   float release = 0.2f) {
        if (time < attack) {
            return time / attack; // Duck down
        } else {
            float t = (time - attack) / release;
            return std::min(1.0f, t); // Return up
        }
    }
};

// ============================================================================
// RESAMPLING AND GLITCH EFFECTS
// ============================================================================

class DubstepGlitch {
public:
    // Bitcrusher for lo-fi effect
    static float bitcrush(float sample, float bits) {
        float levels = powf(2.0f, bits);
        return floorf(sample * levels) / levels;
    }
    
    // Sample rate reduction
    static std::vector<float> downsample(const std::vector<float>& input, int factor) {
        std::vector<float> output;
        for (size_t i = 0; i < input.size(); i += factor) {
            output.push_back(input[i]);
        }
        return output;
    }
    
    // Glitch stutter pattern
    static std::vector<float> applyGlitch(const std::vector<float>& input,
                                         float chopSize, float probability = 0.3f) {
        std::vector<float> output;
        int chopSamples = static_cast<int>(chopSize);
        
        for (size_t i = 0; i < input.size(); i += chopSamples) {
            bool glitch = (static_cast<float>(rand()) / RAND_MAX) < probability;
            
            if (glitch) {
                // Repeat the chop
                for (int r = 0; r < 2; ++r) {
                    for (int s = 0; s < chopSamples && (i + s) < input.size(); ++s) {
                        output.push_back(input[i + s]);
                    }
                }
            } else {
                // Normal playback
                for (int s = 0; s < chopSamples && (i + s) < input.size(); ++s) {
                    output.push_back(input[i + s]);
                }
            }
        }
        return output;
    }
};

} // namespace DubstepProduction
