/*
  ==============================================================================
    SOUND DESIGN TECHNIQUES & SYNTHESIS RECIPES
    
    Complete guide to classic synth sounds, layering, effect chains, and
    step-by-step synthesis recipes for professional sound design.
    
    Sections:
    1. CLASSIC_SYNTH_SOUNDS - Bass, lead, pad, and key patches
    2. SOUND_LAYERING - Layer blending, frequency allocation, phase alignment
    3. EFFECT_CHAINS - Processing chains, parallel effects, insert/send routing
    4. SYNTHESIS_RECIPES - Step-by-step patch creation and modulation routing
    
    Based on: Berklee EDM curriculum, industry sound design practices
    Author: Professional Sound Design Framework
    License: Educational/Commercial
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include <array>
#include <vector>
#include <memory>
#include <cmath>

namespace SoundDesignTechniques {

//==============================================================================
// SECTION 1: CLASSIC_SYNTH_SOUNDS (~160 lines)
// Bass patches, lead patches, pad recipes, key patches
//==============================================================================

/**
    CLASSIC BASS SYNTH PATCHES
    Professional bass sound recipes with complete parameter settings
*/
struct ClassicBassPatches {
    
    // SUB BASS - Deep, clean foundation
    struct SubBassRecipe {
        // Oscillator: Pure sine wave at fundamental frequency
        struct Oscillator {
            static constexpr auto waveform = "Sine";
            static constexpr float level = 1.0f;
            static constexpr float octave = 0;      // Keep at root
            static constexpr float detune = 0.0f;
        };
        
        // Filter: Tight low-pass to remove any harmonics
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 120.0f;  // Hz
            static constexpr float resonance = 0.1f;
            static constexpr float envAmount = 0.0f; // No modulation
        };
        
        // Envelope: Short attack, sustained body
        struct Envelope {
            static constexpr float attack = 0.005f;  // 5ms
            static constexpr float decay = 0.1f;
            static constexpr float sustain = 1.0f;   // Full level
            static constexpr float release = 0.2f;
        };
        
        // Effects: None or subtle saturation
        static constexpr float saturation = 0.1f;
        static constexpr float compression = 0.0f;
        
        // Mixing: Mono, centered, -6dB headroom
        static constexpr float width = 0.0f;       // Mono
        static constexpr float level = 0.5f;       // -6dB
    };
    
    // REESE BASS - Rich, detuned, evolving bass
    struct ReeseBassRecipe {
        // Oscillators: Dual detuned saws
        struct Oscillator1 {
            static constexpr auto waveform = "Sawtooth";
            static constexpr float level = 0.5f;
            static constexpr float detune = -7.0f;  // cents
            static constexpr float phase = 0.0f;
        };
        struct Oscillator2 {
            static constexpr auto waveform = "Sawtooth";
            static constexpr float level = 0.5f;
            static constexpr float detune = +7.0f;  // cents
            static constexpr float phase = 0.0f;
        };
        
        // Filter: Resonant low-pass with slow modulation
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 800.0f;
            static constexpr float resonance = 0.5f;
            static constexpr float envAmount = 0.2f;
        };
        
        // Filter Envelope: Slow opening
        struct FilterEnv {
            static constexpr float attack = 0.5f;
            static constexpr float decay = 1.0f;
            static constexpr float sustain = 0.6f;
            static constexpr float release = 0.8f;
        };
        
        // Effects: Chorus for movement
        struct Chorus {
            static constexpr float rate = 0.3f;     // Hz
            static constexpr float depth = 0.4f;
            static constexpr float mix = 0.6f;
        };
    };
    
    // WOBBLE BASS - Rhythmic filter modulation
    struct WobbleBassRecipe {
        // Oscillator: Fat sawtooth or square
        struct Oscillator {
            static constexpr auto waveform = "Sawtooth";
            static constexpr float level = 1.0f;
            static constexpr int unisonVoices = 3;
            static constexpr float unisonDetune = 15.0f; // cents
        };
        
        // Filter: High resonance for emphasis
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float baseFreq = 300.0f;
            static constexpr float resonance = 0.8f;
            static constexpr float lfoAmount = 1.0f;  // Full modulation
        };
        
        // LFO: Tempo-synced wobble
        struct LFO {
            static constexpr auto waveform = "Triangle";
            static constexpr auto syncRate = "1/4";    // Quarter note
            static constexpr float depth = 1.0f;
            static constexpr auto destination = "FilterCutoff";
            static constexpr float minFreq = 100.0f;
            static constexpr float maxFreq = 2000.0f;
        };
        
        // Distortion: Add grit
        static constexpr float distortion = 0.3f;
    };
    
    // FM BASS - Aggressive, harmonically rich
    struct FMBassRecipe {
        // Carrier oscillator
        struct Carrier {
            static constexpr auto waveform = "Sine";
            static constexpr float level = 1.0f;
        };
        
        // Modulator oscillator
        struct Modulator {
            static constexpr auto waveform = "Sine";
            static constexpr float ratio = 2.0f;      // 2:1 FM ratio
            static constexpr float depth = 3.0f;      // Modulation index
        };
        
        // FM Envelope: Control brightness over time
        struct FMEnvelope {
            static constexpr float attack = 0.01f;
            static constexpr float decay = 0.3f;
            static constexpr float sustain = 0.4f;
            static constexpr float release = 0.2f;
        };
        
        // Post-processing filter
        struct Filter {
            static constexpr auto type = "LowPass12dB";
            static constexpr float cutoff = 5000.0f;
            static constexpr float resonance = 0.3f;
        };
    };
};

/**
    CLASSIC LEAD SYNTH PATCHES
    Cutting, expressive lead sounds for melodies
*/
struct ClassicLeadPatches {
    
    // SUPERSAW LEAD - Massive, wide, trance-style
    struct SupersawLeadRecipe {
        // Oscillators: 7-9 detuned saws
        struct Oscillators {
            static constexpr int voiceCount = 9;
            static constexpr auto waveform = "Sawtooth";
            static constexpr float detuneSpread = 12.0f; // cents
            static constexpr float stereoSpread = 0.8f;
        };
        
        // Filter: Resonant sweep for expression
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 8000.0f;
            static constexpr float resonance = 0.3f;
            static constexpr float envAmount = 3000.0f; // Hz modulation
        };
        
        // Filter Envelope: Fast attack, slow decay
        struct FilterEnv {
            static constexpr float attack = 0.01f;
            static constexpr float decay = 0.5f;
            static constexpr float sustain = 0.6f;
            static constexpr float release = 0.3f;
        };
        
        // Unison/Chorus: Extra width
        struct Chorus {
            static constexpr float rate = 0.5f;
            static constexpr float depth = 0.3f;
            static constexpr float mix = 0.4f;
        };
    };
    
    // PLUCK LEAD - Percussive, bright
    struct PluckLeadRecipe {
        // Oscillator: Saw or triangle
        struct Oscillator {
            static constexpr auto waveform = "Sawtooth";
            static constexpr float level = 1.0f;
        };
        
        // Filter: High resonance for pluck character
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 5000.0f;
            static constexpr float resonance = 2.0f;
            static constexpr float envAmount = 8000.0f;
        };
        
        // Envelope: Very fast decay
        struct Envelope {
            static constexpr float attack = 0.001f;
            static constexpr float decay = 0.05f;
            static constexpr float sustain = 0.0f;
            static constexpr float release = 0.1f;
        };
        
        // Filter Envelope: Snap brightness
        struct FilterEnv {
            static constexpr float attack = 0.001f;
            static constexpr float decay = 0.2f;
            static constexpr float sustain = 0.3f;
            static constexpr float release = 0.1f;
        };
    };
    
    // SQUARE LEAD - Classic analog mono lead
    struct SquareLeadRecipe {
        // Oscillators: Two squares, slight detune
        struct Oscillator1 {
            static constexpr auto waveform = "Square";
            static constexpr float pulseWidth = 0.5f;
            static constexpr float detune = -3.0f;
        };
        struct Oscillator2 {
            static constexpr auto waveform = "Square";
            static constexpr float pulseWidth = 0.5f;
            static constexpr float detune = +3.0f;
        };
        
        // Filter: Resonant with envelope
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 2000.0f;
            static constexpr float resonance = 0.7f;
            static constexpr float envAmount = 4000.0f;
        };
        
        // Portamento: Glide between notes
        static constexpr float portamentoTime = 0.05f;
        
        // LFO vibrato
        struct Vibrato {
            static constexpr float rate = 5.0f;      // Hz
            static constexpr float depth = 0.05f;    // Semitones
            static constexpr float delay = 0.3f;     // Seconds before vibrato starts
        };
    };
};

/**
    CLASSIC PAD SYNTH PATCHES
    Lush, atmospheric textures
*/
struct ClassicPadPatches {
    
    // AMBIENT PAD - Evolving, spacious
    struct AmbientPadRecipe {
        // Oscillators: Multiple detuned layers
        struct Oscillators {
            static constexpr int voiceCount = 12;
            static constexpr auto waveform = "Triangle";
            static constexpr float detuneSpread = 0.02f; // Very subtle
            static constexpr float stereoSpread = 1.0f;
        };
        
        // Filter: Warm, not too bright
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 3000.0f;
            static constexpr float resonance = 0.3f;
        };
        
        // Envelope: Very slow attack/release
        struct Envelope {
            static constexpr float attack = 2.0f;
            static constexpr float decay = 1.0f;
            static constexpr float sustain = 0.9f;
            static constexpr float release = 4.0f;
        };
        
        // LFO: Slow amplitude modulation
        struct LFO {
            static constexpr float rate = 0.1f;      // Hz
            static constexpr float depth = 0.3f;
            static constexpr auto destination = "Amplitude";
        };
        
        // Effects chain
        struct Effects {
            static constexpr float chorusAmount = 0.4f;
            static constexpr float reverbAmount = 0.5f;
            static constexpr float reverbSize = 0.8f;
        };
    };
    
    // STRING PAD - Ensemble strings
    struct StringPadRecipe {
        // Oscillators: Saw + Pulse blend
        struct OscillatorMix {
            static constexpr float sawAmount = 0.7f;
            static constexpr float pulseAmount = 0.3f;
            static constexpr int voiceCount = 8;
            static constexpr float detune = 0.004f;
        };
        
        // Filter: String character
        struct Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 2500.0f;
            static constexpr float resonance = 0.6f;
        };
        
        // Envelope: String swell
        struct Envelope {
            static constexpr float attack = 0.8f;
            static constexpr float decay = 0.5f;
            static constexpr float sustain = 0.85f;
            static constexpr float release = 1.5f;
        };
        
        // Vibrato: Subtle string vibrato
        struct Vibrato {
            static constexpr float rate = 5.5f;
            static constexpr float depth = 0.02f;    // Cents
        };
        
        // Chorus: Essential for ensemble
        struct Chorus {
            static constexpr float rate = 0.5f;
            static constexpr float depth = 0.3f;
            static constexpr float mix = 0.7f;       // Heavy chorus
        };
    };
};

//==============================================================================
// SECTION 2: SOUND_LAYERING (~160 lines)
// Layer blending, frequency allocation, phase alignment, velocity layers
//==============================================================================

/**
    LAYER BLENDING SYSTEM
    Techniques for combining multiple sounds into cohesive layers
*/
class LayerBlendingSystem {
public:
    LayerBlendingSystem() = default;
    
    /**
        Frequency-based layer allocation
        Ensures each layer occupies complementary frequency ranges
    */
    struct FrequencyAllocation {
        // Layer 1: Sub/Low (20-250 Hz)
        struct SubLayer {
            static constexpr float hpfFreq = 20.0f;
            static constexpr float lpfFreq = 250.0f;
            static constexpr float level = 1.0f;
            static constexpr float stereoWidth = 0.0f; // Mono
            
            // Recommended sounds: Sub bass, kick low end
            static constexpr auto suitableSounds[] = {"SubBass", "KickLow", "BassFundamental"};
        };
        
        // Layer 2: Low-Mid (250-800 Hz)
        struct LowMidLayer {
            static constexpr float hpfFreq = 250.0f;
            static constexpr float lpfFreq = 800.0f;
            static constexpr float level = 0.8f;
            static constexpr float stereoWidth = 0.3f; // Narrow stereo
            
            // Recommended sounds: Bass body, low synth
            static constexpr auto suitableSounds[] = {"BassBody", "LowSynth", "WarmPad"};
        };
        
        // Layer 3: Mid (800-3000 Hz)
        struct MidLayer {
            static constexpr float hpfFreq = 800.0f;
            static constexpr float lpfFreq = 3000.0f;
            static constexpr float level = 0.7f;
            static constexpr float stereoWidth = 0.6f; // Medium stereo
            
            // Recommended sounds: Body, presence
            static constexpr auto suitableSounds[] = {"SynthBody", "Leads", "PluckMid"};
        };
        
        // Layer 4: High (3000-8000 Hz)
        struct HighLayer {
            static constexpr float hpfFreq = 3000.0f;
            static constexpr float lpfFreq = 8000.0f;
            static constexpr float level = 0.6f;
            static constexpr float stereoWidth = 0.8f; // Wide stereo
            
            // Recommended sounds: Brightness, attack
            static constexpr auto suitableSounds[] = {"BrightLead", "HighSynth", "Sparkle"};
        };
        
        // Layer 5: Air (8000-20000 Hz)
        struct AirLayer {
            static constexpr float hpfFreq = 8000.0f;
            static constexpr float lpfFreq = 20000.0f;
            static constexpr float level = 0.4f;
            static constexpr float stereoWidth = 1.0f; // Full stereo
            
            // Recommended sounds: Shimmer, air, breath
            static constexpr auto suitableSounds[] = {"Shimmer", "WhiteNoise", "AirSynth"};
        };
    };
    
    /**
        Phase Alignment Techniques
        Ensure layers combine constructively, not destructively
    */
    class PhaseAlignment {
    public:
        // Time-align layers by detecting transients
        static float detectTransientOffset(const juce::AudioBuffer<float>& buffer) {
            float threshold = 0.1f;
            int numSamples = buffer.getNumSamples();
            
            for (int i = 0; i < numSamples; ++i) {
                float sample = std::abs(buffer.getSample(0, i));
                if (sample > threshold) {
                    return static_cast<float>(i);
                }
            }
            return 0.0f;
        }
        
        // Align multiple layers to first transient
        static void alignLayers(std::vector<juce::AudioBuffer<float>*>& layers) {
            if (layers.empty()) return;
            
            // Find earliest transient
            float earliestTransient = detectTransientOffset(*layers[0]);
            for (auto* layer : layers) {
                float offset = detectTransientOffset(*layer);
                earliestTransient = juce::jmin(earliestTransient, offset);
            }
            
            // Shift all layers to align
            for (auto* layer : layers) {
                float offset = detectTransientOffset(*layer);
                int shiftSamples = static_cast<int>(offset - earliestTransient);
                
                if (shiftSamples > 0) {
                    // Shift buffer by moving samples
                    for (int ch = 0; ch < layer->getNumChannels(); ++ch) {
                        auto* data = layer->getWritePointer(ch);
                        std::rotate(data, data + shiftSamples, 
                                  data + layer->getNumSamples());
                    }
                }
            }
        }
        
        // Check phase correlation between layers
        static float calculatePhaseCorrelation(const juce::AudioBuffer<float>& layer1,
                                               const juce::AudioBuffer<float>& layer2) {
            int numSamples = juce::jmin(layer1.getNumSamples(), layer2.getNumSamples());
            float correlation = 0.0f;
            
            for (int i = 0; i < numSamples; ++i) {
                float s1 = layer1.getSample(0, i);
                float s2 = layer2.getSample(0, i);
                correlation += s1 * s2;
            }
            
            return correlation / numSamples;
            // Result: +1 = in phase, 0 = uncorrelated, -1 = out of phase
        }
        
        // Invert phase if layers are cancelling
        static void correctPhaseIssues(juce::AudioBuffer<float>& layer1,
                                       juce::AudioBuffer<float>& layer2) {
            float correlation = calculatePhaseCorrelation(layer1, layer2);
            
            // If heavily out of phase, invert layer2
            if (correlation < -0.5f) {
                layer2.applyGain(-1.0f);
            }
        }
    };
    
    /**
        Velocity Layer Crossfading
        Smooth transitions between velocity zones
    */
    class VelocityLayerSystem {
    public:
        struct VelocityZone {
            int velocityMin{0};
            int velocityMax{127};
            int crossfadeWidth{8};  // Velocity units for crossfade
            float gainAtMin{0.0f};
            float gainAtMax{1.0f};
            juce::AudioBuffer<float> sampleData;
        };
        
        // Calculate gain for velocity with crossfading
        static float calculateVelocityGain(int velocity, const VelocityZone& zone) {
            // Lower crossfade region
            if (velocity < zone.velocityMin + zone.crossfadeWidth) {
                float fade = static_cast<float>(velocity - zone.velocityMin) / 
                           zone.crossfadeWidth;
                return juce::jlimit(0.0f, 1.0f, fade) * zone.gainAtMin;
            }
            // Upper crossfade region
            else if (velocity > zone.velocityMax - zone.crossfadeWidth) {
                float fade = static_cast<float>(zone.velocityMax - velocity) / 
                           zone.crossfadeWidth;
                return juce::jlimit(0.0f, 1.0f, fade) * zone.gainAtMax;
            }
            // Middle (full gain)
            else {
                return 1.0f;
            }
        }
        
        // Mix multiple velocity layers for given velocity
        static void mixVelocityLayers(juce::AudioBuffer<float>& output,
                                      const std::vector<VelocityZone>& zones,
                                      int velocity) {
            output.clear();
            
            for (const auto& zone : zones) {
                if (velocity >= zone.velocityMin && velocity <= zone.velocityMax) {
                    float gain = calculateVelocityGain(velocity, zone);
                    
                    // Add zone to output with appropriate gain
                    for (int ch = 0; ch < output.getNumChannels(); ++ch) {
                        output.addFrom(ch, 0, zone.sampleData, 
                                     juce::jmin(ch, zone.sampleData.getNumChannels() - 1), 
                                     0, output.getNumSamples(), gain);
                    }
                }
            }
        }
    };
    
    /**
        Round-Robin System
        Alternate between samples to avoid machine-gun effect
    */
    class RoundRobinSystem {
    public:
        struct RoundRobinGroup {
            std::vector<juce::AudioBuffer<float>> samples;
            int currentIndex{0};
            bool randomize{false};
            juce::Random random;
        };
        
        // Get next sample in round-robin sequence
        static const juce::AudioBuffer<float>& getNextSample(RoundRobinGroup& group) {
            if (group.samples.empty()) {
                static juce::AudioBuffer<float> empty;
                return empty;
            }
            
            if (group.randomize) {
                // Random selection
                int index = group.random.nextInt(static_cast<int>(group.samples.size()));
                return group.samples[index];
            } else {
                // Sequential round-robin
                int index = group.currentIndex;
                group.currentIndex = (group.currentIndex + 1) % group.samples.size();
                return group.samples[index];
            }
        }
    };
    
    /**
        Stereo Width Control
        Manage stereo image per layer
    */
    static void setStereoWidth(juce::AudioBuffer<float>& buffer, float width) {
        // width: 0.0 = mono, 1.0 = full stereo, >1.0 = enhanced stereo
        if (buffer.getNumChannels() < 2) return;
        
        width = juce::jlimit(0.0f, 2.0f, width);
        
        for (int i = 0; i < buffer.getNumSamples(); ++i) {
            float left = buffer.getSample(0, i);
            float right = buffer.getSample(1, i);
            
            float mid = (left + right) * 0.5f;
            float side = (left - right) * 0.5f;
            
            // Adjust side signal by width
            side *= width;
            
            buffer.setSample(0, i, mid + side);
            buffer.setSample(1, i, mid - side);
        }
    }
};

//==============================================================================
// SECTION 3: EFFECT_CHAINS (~165 lines)
// Processing chains, parallel chains, insert effects, send effects
//==============================================================================

/**
    STANDARD PROCESSING CHAINS
    Industry-standard signal flow for various sources
*/
class StandardProcessingChains {
public:
    
    /**
        Vocal Processing Chain
        HPF → Gate → De-esser → EQ → Compressor → Saturation → Reverb
    */
    class VocalChain {
    public:
        struct ChainSettings {
            // 1. High-Pass Filter (remove rumble)
            struct HPF {
                static constexpr float frequency = 80.0f;
                static constexpr float slope = 12.0f;  // dB/octave
            };
            
            // 2. Noise Gate (remove background noise)
            struct Gate {
                static constexpr float threshold = -45.0f;  // dB
                static constexpr float ratio = 10.0f;
                static constexpr float attack = 1.0f;       // ms
                static constexpr float release = 150.0f;    // ms
                static constexpr float hold = 20.0f;        // ms
            };
            
            // 3. De-esser (tame harsh sibilance)
            struct DeEsser {
                static constexpr float frequency = 6000.0f;
                static constexpr float threshold = -20.0f;
                static constexpr float ratio = 4.0f;
                static constexpr float attack = 1.0f;
                static constexpr float release = 50.0f;
            };
            
            // 4. EQ (tonal shaping)
            struct EQ {
                // Cut mud
                static constexpr float band1Freq = 300.0f;
                static constexpr float band1Gain = -2.0f;
                static constexpr float band1Q = 1.0f;
                
                // Add presence
                static constexpr float band2Freq = 3000.0f;
                static constexpr float band2Gain = 3.0f;
                static constexpr float band2Q = 1.5f;
                
                // Add air
                static constexpr float band3Freq = 10000.0f;
                static constexpr float band3Gain = 2.0f;
                static constexpr float band3Q = 0.7f;
            };
            
            // 5. Compressor (control dynamics)
            struct Compressor {
                static constexpr float threshold = -18.0f;
                static constexpr float ratio = 4.0f;
                static constexpr float attack = 10.0f;      // ms
                static constexpr float release = 100.0f;    // ms
                static constexpr float knee = 3.0f;         // dB
                static constexpr float makeupGain = 6.0f;   // dB
            };
            
            // 6. Saturation (analog warmth)
            struct Saturation {
                static constexpr float drive = 2.0f;        // dB
                static constexpr auto type = "Tape";
                static constexpr float mix = 30.0f;         // %
            };
            
            // 7. Send Effects (Reverb/Delay)
            struct SendFX {
                static constexpr float reverbSend = 0.3f;   // 30%
                static constexpr float delaySend = 0.15f;   // 15%
            };
        };
    };
    
    /**
        Drum Processing Chain
        Gate → Transient Shaper → EQ → Parallel Compression
    */
    class DrumChain {
    public:
        struct ChainSettings {
            // 1. Gate (tight, removes bleed)
            struct Gate {
                static constexpr float threshold = -35.0f;
                static constexpr float ratio = 100.0f;      // Hard gate
                static constexpr float attack = 0.5f;
                static constexpr float hold = 20.0f;
                static constexpr float release = 80.0f;
            };
            
            // 2. Transient Shaper (punch control)
            struct TransientShaper {
                static constexpr float attackBoost = 6.0f;  // dB
                static constexpr float sustainReduce = -3.0f; // dB
            };
            
            // 3. EQ (tone shaping)
            struct EQ {
                static constexpr float subBoost = 2.0f;     // 60Hz
                static constexpr float midCut = -3.0f;      // 400Hz
                static constexpr float highBoost = 2.0f;    // 8kHz
            };
            
            // 4. Parallel Compression (glue)
            struct ParallelComp {
                static constexpr float threshold = -20.0f;
                static constexpr float ratio = 8.0f;
                static constexpr float attack = 3.0f;
                static constexpr float release = 50.0f;
                static constexpr float parallelMix = 40.0f; // %
            };
        };
    };
    
    /**
        Bass Processing Chain
        HPF → Saturation → EQ → Multiband Compression
    */
    class BassChain {
    public:
        struct ChainSettings {
            // 1. HPF (remove sub-rumble)
            struct HPF {
                static constexpr float frequency = 30.0f;
                static constexpr float slope = 24.0f;
            };
            
            // 2. Saturation (add harmonics)
            struct Saturation {
                static constexpr float drive = 4.0f;
                static constexpr auto type = "Tube";
                static constexpr float mix = 40.0f;
            };
            
            // 3. EQ (enhance fundamentals and attack)
            struct EQ {
                static constexpr float subBoost = 2.0f;     // 80Hz
                static constexpr float attackBoost = 3.0f;  // 2kHz
            };
            
            // 4. Multiband Compression
            struct MultibandComp {
                // Low band (20-250Hz)
                static constexpr float lowThreshold = -15.0f;
                static constexpr float lowRatio = 4.0f;
                
                // Mid band (250-2kHz)
                static constexpr float midThreshold = -12.0f;
                static constexpr float midRatio = 3.0f;
                
                // High band (2kHz+)
                static constexpr float highThreshold = -10.0f;
                static constexpr float highRatio = 2.0f;
            };
        };
    };
    
    /**
        Synth Processing Chain
        HPF → EQ → Stereo Width → Compression → Effects
    */
    class SynthChain {
    public:
        struct ChainSettings {
            // 1. HPF (clean low end)
            struct HPF {
                static constexpr float frequency = 100.0f;
                static constexpr float slope = 12.0f;
            };
            
            // 2. EQ (carve space)
            struct EQ {
                static constexpr float cutMud = -2.0f;      // 300Hz
                static constexpr float boostPresence = 2.0f; // 5kHz
            };
            
            // 3. Stereo Width
            static constexpr float stereoWidth = 0.8f;
            
            // 4. Compression (glue)
            struct Compressor {
                static constexpr float threshold = -12.0f;
                static constexpr float ratio = 3.0f;
                static constexpr float attack = 15.0f;
                static constexpr float release = 80.0f;
            };
            
            // 5. Effects
            struct Effects {
                static constexpr float chorusAmount = 0.3f;
                static constexpr float reverbSend = 0.2f;
            };
        };
    };
};

/**
    PARALLEL PROCESSING TECHNIQUES
    Blend dry and processed signals for enhanced control
*/
class ParallelProcessing {
public:
    
    /**
        Parallel Compression (New York Compression)
        Blend heavily compressed signal with dry for punch + dynamics
    */
    struct ParallelCompression {
        // Dry signal: 100% (unchanged)
        static constexpr float dryLevel = 1.0f;
        
        // Wet signal: Heavy compression
        struct WetCompressor {
            static constexpr float threshold = -30.0f;  // Low threshold
            static constexpr float ratio = 10.0f;       // Heavy ratio
            static constexpr float attack = 1.0f;       // Fast attack
            static constexpr float release = 100.0f;    // Medium release
            static constexpr float makeupGain = 20.0f;  // Heavy makeup
        };
        
        // Mix: 30-50% wet typically
        static constexpr float wetLevel = 0.4f;
        
        // Use cases: Drums, bass, vocals, mix bus
    };
    
    /**
        Parallel Saturation
        Add harmonics without losing clean dynamics
    */
    struct ParallelSaturation {
        static constexpr float dryLevel = 1.0f;
        
        struct WetSaturation {
            static constexpr float drive = 12.0f;       // Heavy drive
            static constexpr auto type = "Tape";
            static constexpr float lowPassFilter = 8000.0f; // Tame harshness
        };
        
        static constexpr float wetLevel = 0.3f;
    };
    
    /**
        Parallel Reverb (Standard Approach)
        Keep dry signal clear while adding space
    */
    struct ParallelReverb {
        static constexpr float dryLevel = 1.0f;
        
        struct WetReverb {
            static constexpr float roomSize = 0.7f;
            static constexpr float damping = 0.6f;
            static constexpr float preDelay = 30.0f;    // ms
            static constexpr float decayTime = 2.5f;    // seconds
        };
        
        static constexpr float wetLevel = 0.3f;
    };
};

/**
    INSERT vs SEND EFFECTS ROUTING
    When to use each approach
*/
struct EffectRoutingStrategies {
    
    // INSERT EFFECTS (serial processing, dedicated to channel)
    struct InsertEffects {
        // Use for: EQ, compression, saturation, gates, de-essers
        // Characteristics:
        // - 100% wet (replaces original signal)
        // - Unique to each channel
        // - Affects only that track
        
        static constexpr auto suitableEffects[] = {
            "Equalizer",
            "Compressor",
            "Gate",
            "Saturation",
            "DeEsser",
            "TransientShaper",
            "Limiter"
        };
    };
    
    // SEND EFFECTS (parallel processing, shared across channels)
    struct SendEffects {
        // Use for: Reverb, delay, chorus, modulation
        // Characteristics:
        // - Blended with dry signal
        // - Shared by multiple tracks
        // - More CPU efficient
        
        static constexpr auto suitableEffects[] = {
            "Reverb",
            "Delay",
            "Chorus",
            "Flanger",
            "Phaser",
            "LongEcho"
        };
        
        // Typical send levels
        static constexpr float vocalReverbSend = 0.30f;
        static constexpr float drumReverbSend = 0.15f;
        static constexpr float synthReverbSend = 0.25f;
        static constexpr float delaySend = 0.20f;
    };
};

//==============================================================================
// SECTION 4: SYNTHESIS_RECIPES (~165 lines)
// Step-by-step patch creation, modulation routing, filter sweeps
//==============================================================================

/**
    STEP-BY-STEP SYNTHESIS RECIPES
    Complete patch creation workflows
*/
class SynthesisRecipes {
public:
    
    /**
        RECIPE 1: Aggressive Dubstep Wobble Bass
        Step-by-step instructions for classic wobble
    */
    struct WobbleBassRecipe {
        // Step 1: Oscillator Setup
        static constexpr auto step1_description = 
            "Initialize two sawtooth oscillators, tune second oscillator +7 semitones";
        struct Step1_Oscillators {
            struct Osc1 {
                static constexpr auto waveform = "Sawtooth";
                static constexpr float level = 0.5f;
                static constexpr float tune = 0.0f;
            };
            struct Osc2 {
                static constexpr auto waveform = "Sawtooth";
                static constexpr float level = 0.5f;
                static constexpr float tune = 7.0f;     // +7 semitones
            };
        };
        
        // Step 2: Add Unison/Detuning
        static constexpr auto step2_description =
            "Add 3-voice unison per oscillator, detune by 15 cents";
        struct Step2_Unison {
            static constexpr int voicesPerOsc = 3;
            static constexpr float detuneAmount = 15.0f; // cents
            static constexpr float stereoSpread = 0.6f;
        };
        
        // Step 3: Setup Resonant Filter
        static constexpr auto step3_description =
            "Add 24dB low-pass filter, cutoff 300Hz, resonance 0.8";
        struct Step3_Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 300.0f;
            static constexpr float resonance = 0.8f;     // High resonance
        };
        
        // Step 4: LFO Modulation
        static constexpr auto step4_description =
            "Create tempo-synced triangle LFO at 1/4 note, route to filter cutoff";
        struct Step4_LFO {
            static constexpr auto waveform = "Triangle";
            static constexpr auto rate = "1/4";          // Quarter note
            static constexpr float depth = 1.0f;
            static constexpr auto destination = "FilterCutoff";
            static constexpr float modulationRange = 2000.0f; // Hz range
        };
        
        // Step 5: Add Distortion
        static constexpr auto step5_description =
            "Apply waveshaping distortion, drive 30%, mix 60%";
        struct Step5_Distortion {
            static constexpr auto type = "Waveshaper";
            static constexpr float drive = 30.0f;        // %
            static constexpr float mix = 60.0f;          // %
        };
        
        // Step 6: Post-Processing
        static constexpr auto step6_description =
            "Add sub oscillator (-1 octave), slight reverb, sidechain compression";
        struct Step6_Post {
            static constexpr float subOscLevel = 0.3f;
            static constexpr int subOscOctave = -1;
            static constexpr float reverbAmount = 0.1f;
            static constexpr bool sidechainEnabled = true;
        };
    };
    
    /**
        RECIPE 2: Lush Supersaw Trance Lead
        Build massive lead sound from scratch
    */
    struct SupersawLeadRecipe {
        // Step 1: Core Oscillator Stack
        static constexpr auto step1_description =
            "Create 7 sawtooth oscillators with progressive detuning";
        struct Step1_OscillatorStack {
            static constexpr int oscillatorCount = 7;
            static constexpr auto waveform = "Sawtooth";
            
            // Detune values for each oscillator (cents)
            static constexpr float detuneValues[] = {
                0.0f,    // Center
                -3.0f, +3.0f,
                -7.0f, +7.0f,
                -12.0f, +12.0f
            };
            
            // Stereo positions for each oscillator
            static constexpr float stereoPositions[] = {
                0.0f,    // Center
                -0.3f, +0.3f,
                -0.6f, +0.6f,
                -0.9f, +0.9f
            };
        };
        
        // Step 2: Filter Setup
        static constexpr auto step2_description =
            "Add resonant low-pass, cutoff 8kHz, Q 0.3";
        struct Step2_Filter {
            static constexpr auto type = "LowPass24dB";
            static constexpr float cutoff = 8000.0f;
            static constexpr float resonance = 0.3f;
        };
        
        // Step 3: Filter Envelope
        static constexpr auto step3_description =
            "Route envelope to filter cutoff with 3kHz depth";
        struct Step3_FilterEnvelope {
            static constexpr float attack = 0.01f;
            static constexpr float decay = 0.5f;
            static constexpr float sustain = 0.6f;
            static constexpr float release = 0.3f;
            static constexpr float envelopeDepth = 3000.0f; // Hz
        };
        
        // Step 4: Amp Envelope
        static constexpr auto step4_description =
            "Set medium attack for pad-like character";
        struct Step4_AmpEnvelope {
            static constexpr float attack = 0.05f;
            static constexpr float decay = 0.3f;
            static constexpr float sustain = 0.9f;
            static constexpr float release = 0.5f;
        };
        
        // Step 5: Add Movement
        static constexpr auto step5_description =
            "Add chorus for width, rate 0.5Hz, depth 30%";
        struct Step5_Chorus {
            static constexpr float rate = 0.5f;
            static constexpr float depth = 0.3f;
            static constexpr float mix = 0.4f;
        };
        
        // Step 6: Polish
        static constexpr auto step6_description =
            "HPF at 100Hz, gentle compression, plate reverb";
        struct Step6_Polish {
            static constexpr float hpfFrequency = 100.0f;
            static constexpr float compressionRatio = 2.0f;
            static constexpr float reverbSend = 0.25f;
        };
    };
    
    /**
        RECIPE 3: Evolving Ambient Pad
        Create atmospheric, moving texture
    */
    struct AmbientPadRecipe {
        // Step 1: Multi-Oscillator Setup
        static constexpr auto step1_description =
            "12 triangle/sine oscillators with random detuning";
        struct Step1_Oscillators {
            static constexpr int oscillatorCount = 12;
            static constexpr auto waveform = "Triangle";
            static constexpr float detuneRange = 0.03f;  // Very subtle
            static constexpr bool randomizePhases = true;
        };
        
        // Step 2: Slow Envelope
        static constexpr auto step2_description =
            "Very slow attack (2s) and release (4s)";
        struct Step2_Envelope {
            static constexpr float attack = 2.0f;
            static constexpr float decay = 1.0f;
            static constexpr float sustain = 0.9f;
            static constexpr float release = 4.0f;
        };
        
        // Step 3: Multiple LFOs
        static constexpr auto step3_description =
            "Add 3 LFOs with different rates for movement";
        struct Step3_LFOs {
            // LFO 1: Amplitude modulation
            struct LFO1 {
                static constexpr float rate = 0.1f;      // Hz
                static constexpr auto destination = "Amplitude";
                static constexpr float depth = 0.2f;
            };
            
            // LFO 2: Filter modulation
            struct LFO2 {
                static constexpr float rate = 0.07f;
                static constexpr auto destination = "FilterCutoff";
                static constexpr float depth = 0.3f;
            };
            
            // LFO 3: Pan modulation
            struct LFO3 {
                static constexpr float rate = 0.13f;
                static constexpr auto destination = "Pan";
                static constexpr float depth = 0.4f;
            };
        };
        
        // Step 4: Filter Chain
        static constexpr auto step4_description =
            "HPF 150Hz + LPF 3kHz for warm character";
        struct Step4_Filters {
            static constexpr float hpfFreq = 150.0f;
            static constexpr float lpfFreq = 3000.0f;
            static constexpr float lpfResonance = 0.3f;
        };
        
        // Step 5: Effects Chain
        static constexpr auto step5_description =
            "Heavy chorus, large reverb, subtle delay";
        struct Step5_Effects {
            static constexpr float chorusMix = 0.5f;
            static constexpr float reverbMix = 0.6f;
            static constexpr float reverbSize = 0.9f;
            static constexpr float delayMix = 0.15f;
            static constexpr float delayTime = 0.375f;   // Dotted 8th
        };
    };
    
    /**
        MODULATION ROUTING GUIDE
        Common modulation destinations and techniques
    */
    struct ModulationRouting {
        // LFO → Filter Cutoff (movement, wobble)
        struct LFOToFilter {
            static constexpr auto description = "Classic filter sweep for movement";
            static constexpr float depthRange[] = {0.1f, 1.0f};
            static constexpr float rateRange[] = {0.1f, 8.0f}; // Hz
        };
        
        // Envelope → Filter Cutoff (dynamic brightness)
        struct EnvToFilter {
            static constexpr auto description = "Make sound respond to velocity";
            static constexpr float depthRange[] = {-5000.0f, 10000.0f}; // Hz
        };
        
        // Velocity → Amp Envelope (expressive dynamics)
        struct VelocityToAmp {
            static constexpr auto description = "Softer notes = quieter sound";
            static constexpr float depthRange[] = {0.0f, 1.0f};
        };
        
        // Mod Wheel → Vibrato Depth (expressive pitch modulation)
        struct ModWheelToVibrato {
            static constexpr auto description = "Control vibrato amount in real-time";
            static constexpr float vibratoRate = 5.0f;   // Hz
            static constexpr float maxDepth = 0.5f;      // Semitones
        };
        
        // Aftertouch → Filter + Amplitude (expression)
        struct AftertouchRouting {
            static constexpr auto description = "Press harder for brighter, louder sound";
            static constexpr float filterAmount = 2000.0f; // Hz
            static constexpr float ampAmount = 0.3f;       // Additional gain
        };
    };
};

} // namespace SoundDesignTechniques
