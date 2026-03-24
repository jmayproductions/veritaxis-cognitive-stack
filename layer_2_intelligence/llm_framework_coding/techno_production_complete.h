// techno_production_complete.h
// Comprehensive Techno Production Techniques
// Rolling hi-hats, acid basslines, industrial sounds, minimal percussion

#pragma once
#include <vector>
#include <cmath>
#include <algorithm>

namespace TechnoProduction {

// ============================================================================
// ROLLING HI-HAT PATTERNS
// ============================================================================

class TechnoHiHats {
public:
    // Generate rolling 16th note hi-hat pattern
    static std::vector<float> generateRollingPattern(float bpm, int bars) {
        std::vector<float> pattern;
        float beatDuration = 60.0f / bpm;
        float sixteenthNote = beatDuration / 4.0f;
        
        for (int bar = 0; bar < bars; ++bar) {
            for (int beat = 0; beat < 16; ++beat) {
                pattern.push_back((bar * 16 + beat) * sixteenthNote);
            }
        }
        return pattern;
    }
    
    // Dynamic velocity pattern for rolling hats
    static std::vector<float> getAccentPattern() {
        // 16-step pattern with accents
        return {
            1.0f, 0.4f, 0.5f, 0.4f,  // Strong on 1
            0.6f, 0.4f, 0.5f, 0.4f,  // Medium on 5
            0.7f, 0.4f, 0.5f, 0.4f,  // Medium on 9
            0.6f, 0.4f, 0.5f, 0.4f   // Medium on 13
        };
    }
    
    // Open/closed hi-hat pattern
    static std::vector<bool> getOpenClosedPattern() {
        // True = open, False = closed
        return {
            false, false, false, false,
            false, false, true, false,   // Open on 7
            false, false, false, false,
            false, false, true, false    // Open on 15
        };
    }
    
    // Hi-hat synthesis (metallic noise)
    static float generateHiHat(float time, bool isOpen) {
        // Generate metallic noise using multiple sine waves
        float hat = 0.0f;
        for (int i = 1; i <= 6; ++i) {
            float freq = 5000.0f + i * 1000.0f;
            hat += sinf(2.0f * M_PI * freq * time) / static_cast<float>(i * i);
        }
        
        // Add noise component
        float noise = (static_cast<float>(rand()) / RAND_MAX) * 2.0f - 1.0f;
        hat = (hat * 0.3f + noise * 0.7f);
        
        // Envelope (longer for open hat)
        float decay = isOpen ? 0.15f : 0.05f;
        float envelope = expf(-time / decay);
        
        // High-pass filter simulation
        return hat * envelope * 0.8f;
    }
};

// ============================================================================
// ACID BASSLINES (TB-303 STYLE)
// ============================================================================

class AcidBassline {
public:
    // TB-303 style sawtooth oscillator
    static float generateAcidWave(float phase, float resonance = 0.8f) {
        // Sawtooth wave with multiple harmonics
        float saw = 0.0f;
        for (int h = 1; h <= 12; ++h) {
            saw += sinf(h * phase * 2.0f * M_PI) / static_cast<float>(h);
        }
        
        // Resonant filter simulation (simplified)
        float filtered = tanhf(saw * resonance * 2.0f);
        return filtered * 0.5f;
    }
    
    // Acid bassline pattern
    struct AcidPattern {
        std::vector<int> notes;      // MIDI note numbers
        std::vector<bool> accents;   // Accent flags
        std::vector<bool> slides;    // Slide/glide flags
        std::vector<float> cutoff;   // Filter cutoff per step
        
        static AcidPattern getClassicPattern() {
            AcidPattern pattern;
            pattern.notes = {36, 36, 43, 36, 48, 36, 41, 36}; // C C G C C+12 C F C
            pattern.accents = {true, false, true, false, true, false, false, false};
            pattern.slides = {false, false, true, false, true, false, false, false};
            pattern.cutoff = {0.4f, 0.3f, 0.7f, 0.3f, 0.8f, 0.3f, 0.5f, 0.3f};
            return pattern;
        }
    };
    
    // Envelope with fast attack and variable decay
    struct AcidEnvelope {
        float attack = 0.001f;
        float decay = 0.2f;
        float accent = 1.0f;  // 1.0 for accent, 0.5 for normal
        
        float process(float time) {
            if (time < attack) {
                return (time / attack) * accent;
            } else {
                float t = (time - attack) / decay;
                return accent * expf(-t * 5.0f);
            }
        }
    };
    
    // Slide/glide between notes
    static float applySlide(float currentNote, float targetNote, 
                           float slideTime, float deltaTime) {
        float slideSpeed = 1.0f / slideTime;
        return currentNote + (targetNote - currentNote) * slideSpeed * deltaTime;
    }
    
    // Filter cutoff modulation
    static float modulateFilter(float cutoff, float envelopeAmount, 
                               float time, float decay = 0.3f) {
        float envelope = expf(-time / decay);
        return cutoff + (envelopeAmount * envelope);
    }
};

// ============================================================================
// INDUSTRIAL SOUNDS AND TEXTURES
// ============================================================================

class IndustrialSounds {
public:
    // Metallic percussion synthesizer
    static float generateMetalHit(float time, float pitch = 1.0f) {
        // Multiple inharmonic frequencies
        float metal = 0.0f;
        float freqs[] = {200.0f, 347.0f, 523.0f, 789.0f, 1247.0f};
        
        for (int i = 0; i < 5; ++i) {
            metal += sinf(2.0f * M_PI * freqs[i] * pitch * time) / (i + 1);
        }
        
        // Harsh envelope
        float envelope = expf(-time * 15.0f);
        
        // Add noise
        float noise = (static_cast<float>(rand()) / RAND_MAX - 0.5f) * 0.3f;
        
        return (metal + noise) * envelope;
    }
    
    // Noise sweep (industrial riser)
    static float generateNoiseSweep(float time, float duration) {
        float progress = time / duration;
        
        // White noise
        float noise = (static_cast<float>(rand()) / RAND_MAX) * 2.0f - 1.0f;
        
        // Band-pass sweep
        float centerFreq = 200.0f + progress * 8000.0f;
        
        // Amplitude envelope
        float amplitude = powf(progress, 0.5f);
        
        return noise * amplitude;
    }
    
    // Distortion/bitcrushing
    static float applyDistortion(float sample, float amount = 2.0f) {
        return tanhf(sample * amount);
    }
    
    // Industrial drum layer
    struct IndustrialDrum {
        float acoustic;     // Acoustic drum layer
        float metallic;     // Metal hit layer
        float noise;        // Noise burst
        float distortion;   // Distortion amount
        
        static IndustrialDrum generate(float velocity) {
            IndustrialDrum drum;
            drum.acoustic = velocity * 0.6f;
            drum.metallic = velocity * 0.4f;
            drum.noise = velocity * 0.3f;
            drum.distortion = 0.7f;
            return drum;
        }
    };
};

// ============================================================================
// MINIMAL PERCUSSION PATTERNS
// ============================================================================

class MinimalPercussion {
public:
    // Sparse kick pattern (minimal techno)
    static std::vector<int> getMinimalKickPattern() {
        // 16 steps, 1 = kick
        return {
            1, 0, 0, 0,  // Kick on 1
            0, 0, 1, 0,  // Kick on 7
            0, 0, 0, 0,
            1, 0, 0, 0   // Kick on 13
        };
    }
    
    // Clap/rimshot pattern
    static std::vector<int> getClapPattern() {
        // 16 steps, 1 = clap
        return {
            0, 0, 0, 0,
            1, 0, 0, 0,  // Clap on 5
            0, 0, 0, 0,
            1, 0, 0, 0   // Clap on 13
        };
    }
    
    // Percussion loop with variations
    struct PercussionLoop {
        std::vector<int> kicks;
        std::vector<int> claps;
        std::vector<int> shakers;
        std::vector<int> rims;
        
        static PercussionLoop generateMinimal() {
            PercussionLoop loop;
            loop.kicks = {1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0};
            loop.claps = {0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0};
            loop.shakers = {0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1};
            loop.rims = {0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0};
            return loop;
        }
    };
    
    // Micro-timing for groove
    static float applyMicroTiming(float exactTime, int step) {
        // Add slight delays to certain steps
        float delay = 0.0f;
        if (step % 4 == 1) delay = 0.003f;  // Slightly late
        if (step % 4 == 3) delay = -0.002f; // Slightly early
        return exactTime + delay;
    }
};

// ============================================================================
// TECHNO KICK DRUM
// ============================================================================

class TechnoKick {
public:
    // Hard techno kick (909-style)
    static float generateHardKick(float time, float punch = 1.5f) {
        // Sub frequency with fast pitch envelope
        float pitchEnv = 1.0f + 6.0f * expf(-time * 60.0f);
        float subFreq = 55.0f * pitchEnv;
        float sub = sinf(2.0f * M_PI * subFreq * time);
        
        // Click/attack
        float click = expf(-time * 200.0f) * 0.8f;
        
        // Body
        float bodyFreq = 120.0f * (1.0f + expf(-time * 30.0f));
        float body = sinf(2.0f * M_PI * bodyFreq * time) * 0.3f;
        
        // Envelope
        float envelope = expf(-time * 2.5f);
        
        // Hard clipping for punch
        float output = (sub + body + click) * envelope * punch;
        return tanhf(output * 1.8f);
    }
    
    // Kick processing chain
    struct KickProcessing {
        float subBoost = 1.6f;
        float midCut = 0.6f;
        float highBoost = 1.2f;
        float compression = 0.9f;
        float saturation = 0.7f;
    };
};

// ============================================================================
// TECHNO ARRANGEMENT
// ============================================================================

class TechnoArrangement {
public:
    // Loop-based structure
    struct TechnoLoop {
        int bars;
        float intensity;
        std::vector<std::string> elements;
    };
    
    static std::vector<TechnoLoop> getMinimalStructure() {
        return {
            {16, 0.3f, {"kick", "hats"}},
            {16, 0.5f, {"kick", "hats", "bass"}},
            {16, 0.7f, {"kick", "hats", "bass", "perc"}},
            {16, 0.9f, {"kick", "hats", "bass", "perc", "lead"}},
            {8, 0.6f, {"kick", "bass"}},  // Breakdown
            {16, 1.0f, {"kick", "hats", "bass", "perc", "lead"}},
            {16, 0.4f, {"kick", "hats"}}  // Outro
        };
    }
    
    // Filter automation
    static float generateFilterModulation(float time, float period = 8.0f) {
        // Slow LFO for filter movement
        float lfo = (sinf(2.0f * M_PI * time / period) + 1.0f) * 0.5f;
        return 300.0f + lfo * 3000.0f; // 300Hz to 3300Hz
    }
    
    // Reverb send automation
    static float generateReverbAutomation(float progress) {
        // More reverb at breakdowns
        return 0.1f + progress * 0.3f;
    }
};

// ============================================================================
// DELAY AND ECHO EFFECTS
// ============================================================================

class TechnoDelay {
public:
    // Ping-pong delay
    struct PingPongDelay {
        float leftDelay = 0.375f;   // Dotted eighth
        float rightDelay = 0.25f;   // Eighth note
        float feedback = 0.5f;
        float wetMix = 0.3f;
        
        static std::vector<float> process(const std::vector<float>& input,
                                         const PingPongDelay& settings,
                                         int sampleRate) {
            std::vector<float> output = input;
            int leftSamples = static_cast<int>(settings.leftDelay * sampleRate);
            int rightSamples = static_cast<int>(settings.rightDelay * sampleRate);
            
            // Simplified ping-pong
            for (size_t i = leftSamples; i < input.size(); ++i) {
                output[i] += input[i - leftSamples] * settings.feedback * settings.wetMix;
            }
            return output;
        }
    };
    
    // Dub delay (long decay)
    static float generateDubDelay(float time, float delayTime = 0.5f,
                                 float feedback = 0.7f) {
        int delayCount = static_cast<int>(time / delayTime);
        float amplitude = powf(feedback, static_cast<float>(delayCount));
        return amplitude;
    }
};

// ============================================================================
// MODULATION AND MOVEMENT
// ============================================================================

class TechnoModulation {
public:
    // LFO for filter movement
    static float generateFilterLFO(float time, float rate = 0.25f) {
        return (sinf(2.0f * M_PI * rate * time) + 1.0f) * 0.5f;
    }
    
    // Amplitude modulation (tremolo)
    static float applyTremolo(float sample, float lfo, float depth = 0.3f) {
        return sample * (1.0f - depth + lfo * depth);
    }
    
    // Ring modulation (metallic sound)
    static float applyRingMod(float sample, float frequency, float time) {
        float carrier = sinf(2.0f * M_PI * frequency * time);
        return sample * carrier;
    }
    
    // Phaser effect
    static float applyPhaser(float sample, float lfo, float depth = 0.5f) {
        // Simplified all-pass filter modulation
        return sample * (1.0f + lfo * depth * 0.5f);
    }
};

} // namespace TechnoProduction
