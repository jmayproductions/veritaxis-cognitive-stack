#pragma once

#include <JuceHeader.h>
#include <cmath>

/**
 * COMPRESSION_TYPES - Professional Dynamics Processing
 * Based on "Mixing Secrets" and industry-standard compression techniques
 * 
 * Compressor types with authentic character:
 * 1. VCA - Fast, transparent, surgical (SSL, API style)
 * 2. FET - Aggressive, colored, fast attack (1176 style)
 * 3. OPTICAL - Smooth, musical, slow response (LA-2A style)
 * 4. TUBE/VARI-MU - Warm, gentle, program-dependent (Fairchild style)
 */

namespace MixingFundamentals {

enum class CompressorType {
    VCA,        // Voltage Controlled Amplifier - transparent, fast
    FET,        // Field Effect Transistor - aggressive, colored
    OPTICAL,    // Optical/Opto - smooth, slow, musical
    TUBE,       // Tube/Vari-Mu - warm, gentle compression
};

enum class KneeType {
    HARD,       // Immediate ratio application
    SOFT,       // Gradual ratio transition (more musical)
};

/**
 * Base Compressor with industry-standard envelope detection
 */
class DynamicsCompressor {
public:
    DynamicsCompressor() = default;
    
    void prepare(double sampleRate) {
        fs = sampleRate;
        updateTimingCoefficients();
        reset();
    }
    
    // Core compressor parameters
    void setThreshold(float dB) { threshold_dB = dB; }
    void setRatio(float r) { ratio = juce::jlimit(1.0f, 20.0f, r); }
    void setAttack(float ms) { 
        attack_ms = juce::jlimit(0.1f, 100.0f, ms);
        updateTimingCoefficients();
    }
    void setRelease(float ms) { 
        release_ms = juce::jlimit(10.0f, 1000.0f, ms);
        updateTimingCoefficients();
    }
    void setKnee(float dB) { knee_dB = juce::jlimit(0.0f, 12.0f, dB); }
    void setMakeupGain(float dB) { makeupGain_dB = dB; }
    void setKneeType(KneeType type) { kneeType = type; }
    void setMix(float m) { mix = juce::jlimit(0.0f, 1.0f, m); } // For parallel compression
    
    // Get current gain reduction for metering
    float getGainReduction_dB() const { return currentGR_dB; }
    
    float processSample(float input, int channel = 0) {
        // Convert to dB
        float inputLevel = std::abs(input);
        float inputLevel_dB = inputLevel > 0.0001f ? 
            20.0f * std::log10f(inputLevel) : -100.0f;
        
        // Calculate gain reduction
        float gr_dB = calculateGainReduction(inputLevel_dB);
        
        // Apply envelope follower (attack/release)
        float targetGR = gr_dB;
        if (targetGR < envelope[channel]) {
            // Attack phase (gain reduction increasing)
            envelope[channel] = attackCoeff * envelope[channel] + 
                               (1.0f - attackCoeff) * targetGR;
        } else {
            // Release phase (gain reduction decreasing)
            envelope[channel] = releaseCoeff * envelope[channel] + 
                               (1.0f - releaseCoeff) * targetGR;
        }
        
        currentGR_dB = envelope[channel];
        
        // Convert back to linear gain
        float gainLinear = std::pow(10.0f, envelope[channel] / 20.0f);
        
        // Apply makeup gain
        float makeupLinear = std::pow(10.0f, makeupGain_dB / 20.0f);
        
        // Process with wet/dry mix
        float compressed = input * gainLinear * makeupLinear;
        float output = input * (1.0f - mix) + compressed * mix;
        
        return output;
    }
    
    void reset() {
        envelope[0] = envelope[1] = 0.0f;
        currentGR_dB = 0.0f;
    }

protected:
    float calculateGainReduction(float inputLevel_dB) {
        float overThreshold = inputLevel_dB - threshold_dB;
        
        if (overThreshold <= -knee_dB / 2.0f) {
            // Below threshold
            return 0.0f;
        }
        else if (overThreshold > -knee_dB / 2.0f && overThreshold < knee_dB / 2.0f) {
            // In knee region (soft knee)
            if (kneeType == KneeType::SOFT) {
                float x = overThreshold + knee_dB / 2.0f;
                float gr = (1.0f / ratio - 1.0f) * (x * x) / (2.0f * knee_dB);
                return gr;
            } else {
                // Hard knee
                return (1.0f / ratio - 1.0f) * overThreshold;
            }
        }
        else {
            // Above threshold + knee
            return (1.0f / ratio - 1.0f) * overThreshold;
        }
    }
    
    void updateTimingCoefficients() {
        if (fs <= 0.0) return;
        
        // Time constant to coefficient conversion
        attackCoeff = std::exp(-1.0f / (attack_ms * 0.001f * static_cast<float>(fs)));
        releaseCoeff = std::exp(-1.0f / (release_ms * 0.001f * static_cast<float>(fs)));
    }
    
    double fs = 44100.0;
    float threshold_dB = -20.0f;
    float ratio = 4.0f;
    float attack_ms = 10.0f;
    float release_ms = 100.0f;
    float knee_dB = 3.0f;
    float makeupGain_dB = 0.0f;
    float mix = 1.0f; // 100% wet by default
    KneeType kneeType = KneeType::SOFT;
    
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope[2] = {0.0f, 0.0f};
    float currentGR_dB = 0.0f;
};

/**
 * VCA Compressor - SSL/API Style
 * Characteristics: Fast, transparent, surgical control
 * Best for: Drums, vocals, precise dynamics control
 */
class VCACompressor : public DynamicsCompressor {
public:
    VCACompressor() {
        // VCA defaults: fast and transparent
        setAttack(3.0f);      // Very fast attack
        setRelease(50.0f);    // Moderate release
        setKnee(2.0f);        // Slightly soft knee
        setKneeType(KneeType::SOFT);
    }
    
    float processSample(float input, int channel = 0) override {
        // VCA has very clean, linear behavior
        return DynamicsCompressor::processSample(input, channel);
    }
};

/**
 * FET Compressor - 1176 Style
 * Characteristics: Aggressive, colored, very fast, ratio-dependent distortion
 * Best for: Aggressive vocals, bass, drums, adding character
 */
class FETCompressor : public DynamicsCompressor {
public:
    FETCompressor() {
        // FET defaults: ultra-fast, aggressive
        setAttack(0.3f);      // Ultra-fast attack (50 microseconds emulation)
        setRelease(60.0f);    // Fast release
        setKnee(0.5f);        // Hard knee
        setKneeType(KneeType::HARD);
    }
    
    float processSample(float input, int channel = 0) override {
        // FET adds harmonic coloration and slight saturation
        float compressed = DynamicsCompressor::processSample(input, channel);
        
        // Add subtle FET-style harmonic distortion
        float distorted = applySaturation(compressed, 0.15f);
        
        return distorted;
    }

private:
    float applySaturation(float x, float amount) {
        // Soft clipping saturation (FET character)
        float threshold = 1.0f - amount;
        if (std::abs(x) < threshold) {
            return x;
        } else {
            float sign = (x > 0.0f) ? 1.0f : -1.0f;
            return sign * (threshold + (1.0f - threshold) * 
                   std::tanh((std::abs(x) - threshold) / (1.0f - threshold)));
        }
    }
};

/**
 * Optical Compressor - LA-2A Style
 * Characteristics: Smooth, slow, program-dependent, musical
 * Best for: Vocals, bass, mix bus, anything needing gentle control
 */
class OpticalCompressor : public DynamicsCompressor {
public:
    OpticalCompressor() {
        // Optical defaults: slow, smooth, musical
        setAttack(10.0f);     // Slow attack (opto element lag)
        setRelease(60.0f);    // Program-dependent release
        setKnee(6.0f);        // Very soft knee
        setKneeType(KneeType::SOFT);
    }
    
    float processSample(float input, int channel = 0) override {
        // Optical compressors have program-dependent release
        // The release gets faster with more compression
        float currentGR = std::abs(envelope[channel]);
        
        // Adaptive release (gets faster with more GR)
        float adaptiveRelease = release_ms * (1.0f - currentGR / 40.0f); // Scale factor
        adaptiveRelease = juce::jlimit(20.0f, release_ms, adaptiveRelease);
        
        // Temporarily adjust release
        float originalRelease = release_ms;
        setRelease(adaptiveRelease);
        
        float compressed = DynamicsCompressor::processSample(input, channel);
        
        // Restore original release
        setRelease(originalRelease);
        
        // Add gentle even-harmonic distortion (tube-like)
        float enhanced = compressed + 0.02f * compressed * compressed;
        
        return enhanced;
    }
};

/**
 * Tube/Vari-Mu Compressor - Fairchild Style
 * Characteristics: Warm, gentle, slow, program-dependent, glue
 * Best for: Mix bus, stereo sources, mastering, adding warmth
 */
class TubeCompressor : public DynamicsCompressor {
public:
    TubeCompressor() {
        // Tube defaults: very slow, gentle, musical
        setAttack(20.0f);     // Very slow attack
        setRelease(300.0f);   // Very slow release
        setKnee(8.0f);        // Very soft knee
        setKneeType(KneeType::SOFT);
        setRatio(2.0f);       // Gentle ratio
    }
    
    float processSample(float input, int channel = 0) override {
        // Tube compression is very gentle and program-dependent
        float compressed = DynamicsCompressor::processSample(input, channel);
        
        // Add rich harmonic content (tube saturation)
        float saturated = applyTubeSaturation(compressed);
        
        return saturated;
    }

private:
    float applyTubeSaturation(float x) {
        // Warm tube-style saturation with even harmonics
        float y = x;
        
        // Add 2nd harmonic (warmth)
        y += 0.03f * x * x;
        
        // Add 3rd harmonic (richness)
        y += 0.01f * x * x * x;
        
        // Soft clipping
        y = std::tanh(y * 0.8f) / 0.8f;
        
        return y * 0.9f; // Compensate for level increase
    }
};

/**
 * Professional multi-band compressor
 * Split signal into frequency bands and compress independently
 */
class MultibandCompressor {
public:
    static constexpr int NUM_BANDS = 4;
    
    void prepare(double sampleRate) {
        fs = sampleRate;
        
        // Initialize compressors
        for (auto& comp : compressors) {
            comp.prepare(sampleRate);
        }
        
        // Configure crossover frequencies
        updateCrossoverFilters();
    }
    
    void setCrossoverFrequencies(float low, float mid, float high) {
        crossover_low = low;
        crossover_mid = mid;
        crossover_high = high;
        updateCrossoverFilters();
    }
    
    void setBandCompressor(int band, CompressorType type) {
        if (band < 0 || band >= NUM_BANDS) return;
        
        switch (type) {
            case CompressorType::VCA:
                compressors[band] = VCACompressor();
                break;
            case CompressorType::FET:
                compressors[band] = FETCompressor();
                break;
            case CompressorType::OPTICAL:
                compressors[band] = OpticalCompressor();
                break;
            case CompressorType::TUBE:
                compressors[band] = TubeCompressor();
                break;
        }
        compressors[band].prepare(fs);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        // Process each channel
        for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                float input = channelData[i];
                
                // Split into bands (simplified - use proper linkwitz-riley in production)
                std::array<float, NUM_BANDS> bands = splitIntoBands(input, ch);
                
                // Compress each band
                float output = 0.0f;
                for (int band = 0; band < NUM_BANDS; ++band) {
                    output += compressors[band].processSample(bands[band], ch);
                }
                
                channelData[i] = output;
            }
        }
    }
    
    void reset() {
        for (auto& comp : compressors) {
            comp.reset();
        }
    }

private:
    std::array<float, NUM_BANDS> splitIntoBands(float input, int channel) {
        // Simplified band splitting (use Linkwitz-Riley filters in production)
        std::array<float, NUM_BANDS> bands;
        
        // Band 0: Low (< crossover_low)
        bands[0] = lowpassFilter(input, crossover_low, channel, 0);
        
        // Band 1: Low-mid (crossover_low to crossover_mid)
        float lowMidLow = highpassFilter(input, crossover_low, channel, 1);
        bands[1] = lowpassFilter(lowMidLow, crossover_mid, channel, 2);
        
        // Band 2: High-mid (crossover_mid to crossover_high)
        float highMidLow = highpassFilter(input, crossover_mid, channel, 3);
        bands[2] = lowpassFilter(highMidLow, crossover_high, channel, 4);
        
        // Band 3: High (> crossover_high)
        bands[3] = highpassFilter(input, crossover_high, channel, 5);
        
        return bands;
    }
    
    float lowpassFilter(float input, float freq, int channel, int filterIndex) {
        // Simple one-pole lowpass (use better filters in production)
        float alpha = 1.0f - std::exp(-2.0f * juce::MathConstants<float>::pi * freq / static_cast<float>(fs));
        filterStates[channel][filterIndex] += alpha * (input - filterStates[channel][filterIndex]);
        return filterStates[channel][filterIndex];
    }
    
    float highpassFilter(float input, float freq, int channel, int filterIndex) {
        float lowpass = lowpassFilter(input, freq, channel, filterIndex);
        return input - lowpass;
    }
    
    void updateCrossoverFilters() {
        // Reset filter states when crossovers change
        for (int ch = 0; ch < 2; ++ch) {
            for (int i = 0; i < 6; ++i) {
                filterStates[ch][i] = 0.0f;
            }
        }
    }
    
    double fs = 44100.0;
    float crossover_low = 200.0f;
    float crossover_mid = 2000.0f;
    float crossover_high = 8000.0f;
    
    std::array<DynamicsCompressor, NUM_BANDS> compressors;
    float filterStates[2][6] = {{0}};
};

/**
 * Attack/Release curve presets based on source material
 */
namespace CompressionPresets {
    struct TimingPreset {
        float attack_ms;
        float release_ms;
        float ratio;
        float threshold_dB;
        CompressorType type;
    };
    
    // Vocal compression (gentle control)
    static const TimingPreset VOCAL_GENTLE = {
        10.0f, 100.0f, 3.0f, -18.0f, CompressorType::OPTICAL
    };
    
    // Vocal compression (aggressive)
    static const TimingPreset VOCAL_AGGRESSIVE = {
        3.0f, 50.0f, 6.0f, -15.0f, CompressorType::FET
    };
    
    // Drum bus (punch and glue)
    static const TimingPreset DRUM_BUS = {
        30.0f, 200.0f, 4.0f, -10.0f, CompressorType::VCA
    };
    
    // Snare (attack enhancement)
    static const TimingPreset SNARE_ATTACK = {
        0.5f, 40.0f, 5.0f, -12.0f, CompressorType::FET
    };
    
    // Bass (consistent level)
    static const TimingPreset BASS_CONTROL = {
        15.0f, 80.0f, 4.0f, -15.0f, CompressorType::OPTICAL
    };
    
    // Mix bus (glue)
    static const TimingPreset MIX_BUS_GLUE = {
        30.0f, 300.0f, 2.0f, -3.0f, CompressorType::TUBE
    };
}

} // namespace MixingFundamentals
