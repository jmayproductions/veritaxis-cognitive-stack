#pragma once

#include <JuceHeader.h>
#include <vector>
#include <cmath>

/**
 * EQ_STRATEGIES - Professional EQ Implementation
 * Based on "Mixing Secrets for the Small Studio" - Mike Senior
 * 
 * Three fundamental EQ approaches:
 * 1. SURGICAL EQ - Precise problem frequency removal
 * 2. MUSICAL EQ - Tonal shaping and enhancement
 * 3. CORRECTIVE EQ - Room mode and resonance control
 */

namespace MixingFundamentals {

// Critical frequency ranges for mixing (Senior, 2011)
enum class FrequencyRange {
    SUB_BASS,           // 20-60 Hz - Power, rumble
    BASS,               // 60-250 Hz - Warmth, body
    LOW_MIDS,           // 250-500 Hz - Mud zone, boxiness
    MIDS,               // 500-2000 Hz - Presence, body
    UPPER_MIDS,         // 2000-4000 Hz - Definition, clarity
    PRESENCE,           // 4000-6000 Hz - Intelligibility
    BRILLIANCE,         // 6000-20000 Hz - Air, sparkle
};

// EQ filter types with professional characteristics
enum class FilterType {
    BELL,               // Parametric bell for musical shaping
    NOTCH,              // Surgical notch for problem frequencies
    LOW_SHELF,          // Gentle low-end boost/cut
    HIGH_SHELF,         // Gentle high-end boost/cut
    HIGH_PASS,          // Rumble removal (18-24dB/oct)
    LOW_PASS,           // Harshness control
    BAND_PASS,          // Telephone/radio effects
};

// Professional Q values (bandwidth control)
struct QValues {
    static constexpr float SURGICAL = 10.0f;      // Narrow, precision cuts
    static constexpr float CORRECTIVE = 4.0f;     // Problem frequency removal
    static constexpr float MUSICAL_NARROW = 2.0f; // Focused tone shaping
    static constexpr float MUSICAL_BROAD = 0.7f;  // Gentle enhancement
    static constexpr float BROAD_SWEEP = 0.3f;    // Broad tonal changes
};

class ParametricEQBand {
public:
    ParametricEQBand() = default;
    
    void prepare(double sampleRate) {
        fs = sampleRate;
        updateCoefficients();
    }
    
    void setParameters(float freq, float gain_dB, float Q, FilterType type) {
        frequency = juce::jlimit(20.0f, 20000.0f, freq);
        gain = gain_dB;
        q = juce::jlimit(0.1f, 20.0f, Q);
        filterType = type;
        updateCoefficients();
    }
    
    float processSample(float input) {
        // Direct Form II Transposed implementation
        float output = b0 * input + z1;
        z1 = b1 * input - a1 * output + z2;
        z2 = b2 * input - a2 * output;
        return output;
    }
    
    void reset() {
        z1 = z2 = 0.0f;
    }

private:
    void updateCoefficients() {
        if (fs <= 0.0) return;
        
        float A = std::pow(10.0f, gain / 40.0f);
        float omega = 2.0f * juce::MathConstants<float>::pi * frequency / static_cast<float>(fs);
        float sn = std::sin(omega);
        float cs = std::cos(omega);
        float alpha = sn / (2.0f * q);
        
        switch (filterType) {
            case FilterType::BELL: {
                // Parametric peaking EQ (RBJ cookbook)
                b0 = 1.0f + alpha * A;
                b1 = -2.0f * cs;
                b2 = 1.0f - alpha * A;
                float a0 = 1.0f + alpha / A;
                a1 = -2.0f * cs;
                a2 = 1.0f - alpha / A;
                
                // Normalize
                b0 /= a0; b1 /= a0; b2 /= a0;
                a1 /= a0; a2 /= a0;
                break;
            }
            
            case FilterType::NOTCH: {
                // Deep notch filter for surgical cuts
                b0 = 1.0f;
                b1 = -2.0f * cs;
                b2 = 1.0f;
                float a0 = 1.0f + alpha;
                a1 = -2.0f * cs;
                a2 = 1.0f - alpha;
                
                b0 /= a0; b1 /= a0; b2 /= a0;
                a1 /= a0; a2 /= a0;
                break;
            }
            
            case FilterType::LOW_SHELF: {
                // Low shelf (RBJ cookbook)
                float S = 1.0f; // Shelf slope
                float beta = std::sqrt(A) / q;
                
                b0 = A * ((A + 1.0f) - (A - 1.0f) * cs + beta * sn);
                b1 = 2.0f * A * ((A - 1.0f) - (A + 1.0f) * cs);
                b2 = A * ((A + 1.0f) - (A - 1.0f) * cs - beta * sn);
                float a0 = (A + 1.0f) + (A - 1.0f) * cs + beta * sn;
                a1 = -2.0f * ((A - 1.0f) + (A + 1.0f) * cs);
                a2 = (A + 1.0f) + (A - 1.0f) * cs - beta * sn;
                
                b0 /= a0; b1 /= a0; b2 /= a0;
                a1 /= a0; a2 /= a0;
                break;
            }
            
            case FilterType::HIGH_SHELF: {
                // High shelf (RBJ cookbook)
                float beta = std::sqrt(A) / q;
                
                b0 = A * ((A + 1.0f) + (A - 1.0f) * cs + beta * sn);
                b1 = -2.0f * A * ((A - 1.0f) + (A + 1.0f) * cs);
                b2 = A * ((A + 1.0f) + (A - 1.0f) * cs - beta * sn);
                float a0 = (A + 1.0f) - (A - 1.0f) * cs + beta * sn;
                a1 = 2.0f * ((A - 1.0f) - (A + 1.0f) * cs);
                a2 = (A + 1.0f) - (A - 1.0f) * cs - beta * sn;
                
                b0 /= a0; b1 /= a0; b2 /= a0;
                a1 /= a0; a2 /= a0;
                break;
            }
            
            case FilterType::HIGH_PASS: {
                // 12dB/oct Butterworth HPF
                b0 = (1.0f + cs) / 2.0f;
                b1 = -(1.0f + cs);
                b2 = (1.0f + cs) / 2.0f;
                float a0 = 1.0f + alpha;
                a1 = -2.0f * cs;
                a2 = 1.0f - alpha;
                
                b0 /= a0; b1 /= a0; b2 /= a0;
                a1 /= a0; a2 /= a0;
                break;
            }
            
            case FilterType::LOW_PASS: {
                // 12dB/oct Butterworth LPF
                b0 = (1.0f - cs) / 2.0f;
                b1 = 1.0f - cs;
                b2 = (1.0f - cs) / 2.0f;
                float a0 = 1.0f + alpha;
                a1 = -2.0f * cs;
                a2 = 1.0f - alpha;
                
                b0 /= a0; b1 /= a0; b2 /= a0;
                a1 /= a0; a2 /= a0;
                break;
            }
        }
    }
    
    double fs = 44100.0;
    float frequency = 1000.0f;
    float gain = 0.0f;
    float q = 0.707f;
    FilterType filterType = FilterType::BELL;
    
    // Biquad coefficients
    float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
    float a1 = 0.0f, a2 = 0.0f;
    
    // State variables
    float z1 = 0.0f, z2 = 0.0f;
};

/**
 * Professional 8-band parametric equalizer
 * Industry-standard mixing tool with surgical precision
 */
class ProfessionalEQ {
public:
    static constexpr int NUM_BANDS = 8;
    
    ProfessionalEQ() {
        // Initialize with common mixing frequencies (Senior presets)
        presetMixingFrequencies();
    }
    
    void prepare(double sampleRate, int numChannels) {
        for (int ch = 0; ch < 2; ++ch) {
            for (auto& band : eqBands[ch]) {
                band.prepare(sampleRate);
            }
        }
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                float sample = channelData[i];
                
                // Process through all active bands
                for (int band = 0; band < NUM_BANDS; ++band) {
                    if (bandEnabled[band]) {
                        sample = eqBands[ch][band].processSample(sample);
                    }
                }
                
                channelData[i] = sample;
            }
        }
    }
    
    // Configure band with professional parameters
    void setBand(int bandIndex, float freq, float gain_dB, float Q, FilterType type, bool enabled = true) {
        if (bandIndex < 0 || bandIndex >= NUM_BANDS) return;
        
        for (int ch = 0; ch < 2; ++ch) {
            eqBands[ch][bandIndex].setParameters(freq, gain_dB, Q, type);
        }
        bandEnabled[bandIndex] = enabled;
    }
    
    // Preset configurations based on mixing fundamentals
    void presetMixingFrequencies() {
        // Band 0: Sub-bass control (rumble removal)
        setBand(0, 30.0f, 0.0f, 0.7f, FilterType::HIGH_PASS);
        
        // Band 1: Bass warmth (80-100 Hz sweet spot)
        setBand(1, 90.0f, 0.0f, QValues::MUSICAL_BROAD, FilterType::LOW_SHELF);
        
        // Band 2: Mud zone (200-400 Hz - common problem area)
        setBand(2, 300.0f, 0.0f, QValues::CORRECTIVE, FilterType::BELL);
        
        // Band 3: Low-mid presence (500-800 Hz)
        setBand(3, 650.0f, 0.0f, QValues::MUSICAL_NARROW, FilterType::BELL);
        
        // Band 4: Presence boost (1-2 kHz)
        setBand(4, 1500.0f, 0.0f, QValues::MUSICAL_NARROW, FilterType::BELL);
        
        // Band 5: Clarity/definition (3-4 kHz)
        setBand(5, 3500.0f, 0.0f, QValues::MUSICAL_NARROW, FilterType::BELL);
        
        // Band 6: Air/brilliance (8-12 kHz)
        setBand(6, 10000.0f, 0.0f, QValues::MUSICAL_BROAD, FilterType::HIGH_SHELF);
        
        // Band 7: Harshness control (de-esser range)
        setBand(7, 7000.0f, 0.0f, QValues::SURGICAL, FilterType::BELL);
    }
    
    // Surgical EQ preset - remove problem frequencies
    void applySurgicalCut(float frequency, float amount_dB = -6.0f) {
        // Find an available band or use the last band
        int targetBand = NUM_BANDS - 1;
        setBand(targetBand, frequency, amount_dB, QValues::SURGICAL, FilterType::NOTCH, true);
    }
    
    // Musical EQ preset - enhance tonal character
    void applyMusicalBoost(FrequencyRange range, float amount_dB = 3.0f) {
        float freq = 1000.0f;
        float Q = QValues::MUSICAL_BROAD;
        
        switch (range) {
            case FrequencyRange::SUB_BASS:    freq = 40.0f; break;
            case FrequencyRange::BASS:        freq = 100.0f; break;
            case FrequencyRange::LOW_MIDS:    freq = 350.0f; break;
            case FrequencyRange::MIDS:        freq = 1000.0f; break;
            case FrequencyRange::UPPER_MIDS:  freq = 3000.0f; break;
            case FrequencyRange::PRESENCE:    freq = 5000.0f; break;
            case FrequencyRange::BRILLIANCE:  freq = 10000.0f; break;
        }
        
        setBand(0, freq, amount_dB, Q, FilterType::BELL, true);
    }
    
    void reset() {
        for (int ch = 0; ch < 2; ++ch) {
            for (auto& band : eqBands[ch]) {
                band.reset();
            }
        }
    }

private:
    std::array<std::array<ParametricEQBand, NUM_BANDS>, 2> eqBands;
    bool bandEnabled[NUM_BANDS] = {true, true, true, true, true, true, true, true};
};

/**
 * Quick EQ presets for common mixing scenarios
 */
namespace EQPresets {
    struct PresetData {
        float frequency;
        float gain_dB;
        float Q;
        FilterType type;
        bool enabled;
    };
    
    // Vocal clarity and presence (Mike Senior recommendations)
    static const std::vector<PresetData> VOCAL_CLARITY = {
        {80.0f, 0.0f, 0.707f, FilterType::HIGH_PASS, true},      // Remove rumble
        {250.0f, -2.0f, QValues::CORRECTIVE, FilterType::BELL, true},  // Reduce muddiness
        {3000.0f, 3.0f, QValues::MUSICAL_NARROW, FilterType::BELL, true}, // Presence
        {10000.0f, 2.0f, QValues::MUSICAL_BROAD, FilterType::HIGH_SHELF, true}, // Air
    };
    
    // Bass guitar definition
    static const std::vector<PresetData> BASS_DEFINITION = {
        {40.0f, 0.0f, 0.707f, FilterType::HIGH_PASS, true},      // Sub control
        {80.0f, 2.0f, QValues::MUSICAL_BROAD, FilterType::BELL, true},  // Power
        {200.0f, -3.0f, QValues::CORRECTIVE, FilterType::BELL, true},   // Reduce boom
        {2000.0f, 2.0f, QValues::MUSICAL_NARROW, FilterType::BELL, true}, // Click/attack
    };
    
    // Kick drum punch
    static const std::vector<PresetData> KICK_PUNCH = {
        {30.0f, 0.0f, 0.707f, FilterType::HIGH_PASS, true},      // Remove subsonic
        {60.0f, 4.0f, QValues::MUSICAL_NARROW, FilterType::BELL, true},  // Sub thump
        {300.0f, -4.0f, QValues::CORRECTIVE, FilterType::BELL, true},    // Remove cardboard
        {4000.0f, 3.0f, QValues::MUSICAL_NARROW, FilterType::BELL, true}, // Beater click
    };
}

} // namespace MixingFundamentals
