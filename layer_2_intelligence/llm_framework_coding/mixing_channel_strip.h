#pragma once

#include <JuceHeader.h>
#include "mixing_eq_strategies.h"
#include "mixing_compression.h"

/**
 * CHANNEL_STRIP - Complete Channel Processing Chain
 * Professional signal flow based on industry-standard mixing consoles
 * 
 * Signal Flow (order matters for optimal results):
 * INPUT → HPF → GATE → EQ → COMPRESSOR → OUTPUT
 * 
 * Based on SSL, Neve, API channel strip topology
 */

namespace MixingFundamentals {

/**
 * Noise Gate - Remove low-level noise and bleed
 * Essential for drums, live recordings, noisy sources
 */
class NoiseGate {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        updateCoefficients();
    }
    
    void setThreshold(float dB) { 
        threshold_dB = dB;
    }
    
    void setRatio(float r) { 
        // Expander ratio: values > 1.0 expand, infinity = hard gate
        ratio = juce::jlimit(1.0f, 100.0f, r);
    }
    
    void setAttack(float ms) {
        attack_ms = juce::jlimit(0.1f, 50.0f, ms);
        updateCoefficients();
    }
    
    void setRelease(float ms) {
        release_ms = juce::jlimit(10.0f, 1000.0f, ms);
        updateCoefficients();
    }
    
    void setRange(float dB) {
        // Maximum attenuation when gate is closed
        range_dB = juce::jlimit(-60.0f, 0.0f, dB);
    }
    
    void setHoldTime(float ms) {
        hold_ms = juce::jlimit(0.0f, 500.0f, ms);
        holdSamples = static_cast<int>(hold_ms * 0.001f * fs);
    }
    
    float processSample(float input, int channel = 0) {
        // Level detection
        float inputLevel = std::abs(input);
        float inputLevel_dB = inputLevel > 0.0001f ? 
            20.0f * std::log10f(inputLevel) : -100.0f;
        
        // Gate state machine
        float targetGain = 1.0f;
        
        if (inputLevel_dB > threshold_dB) {
            // Above threshold - gate open
            targetGain = 1.0f;
            holdCounter[channel] = holdSamples; // Reset hold counter
            gateState[channel] = GateState::OPEN;
        }
        else {
            // Below threshold
            if (holdCounter[channel] > 0) {
                // In hold period - keep gate open
                targetGain = 1.0f;
                holdCounter[channel]--;
                gateState[channel] = GateState::HOLD;
            }
            else {
                // Gate closed - apply expansion/attenuation
                float belowThreshold = inputLevel_dB - threshold_dB;
                float expansion = belowThreshold * (ratio - 1.0f) / ratio;
                targetGain = std::pow(10.0f, expansion / 20.0f);
                
                // Limit to range
                float rangeGain = std::pow(10.0f, range_dB / 20.0f);
                targetGain = juce::jmax(targetGain, rangeGain);
                
                gateState[channel] = GateState::CLOSED;
            }
        }
        
        // Smooth gain changes with attack/release
        if (targetGain > currentGain[channel]) {
            // Attack (gate opening)
            currentGain[channel] = attackCoeff * currentGain[channel] + 
                                  (1.0f - attackCoeff) * targetGain;
        }
        else {
            // Release (gate closing)
            currentGain[channel] = releaseCoeff * currentGain[channel] + 
                                  (1.0f - releaseCoeff) * targetGain;
        }
        
        return input * currentGain[channel];
    }
    
    void reset() {
        for (int i = 0; i < 2; ++i) {
            currentGain[i] = 1.0f;
            holdCounter[i] = 0;
            gateState[i] = GateState::OPEN;
        }
    }
    
    // For metering/visualization
    enum class GateState { OPEN, HOLD, CLOSED };
    GateState getState(int channel = 0) const { return gateState[channel]; }

private:
    void updateCoefficients() {
        if (fs <= 0.0) return;
        attackCoeff = std::exp(-1.0f / (attack_ms * 0.001f * static_cast<float>(fs)));
        releaseCoeff = std::exp(-1.0f / (release_ms * 0.001f * static_cast<float>(fs)));
    }
    
    double fs = 44100.0;
    float threshold_dB = -40.0f;
    float ratio = 10.0f; // Strong expansion
    float attack_ms = 1.0f;
    float release_ms = 100.0f;
    float range_dB = -60.0f;
    float hold_ms = 10.0f;
    
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float currentGain[2] = {1.0f, 1.0f};
    int holdCounter[2] = {0, 0};
    int holdSamples = 0;
    GateState gateState[2] = {GateState::OPEN, GateState::OPEN};
};

/**
 * Complete Professional Channel Strip
 * Combines all processing in optimal order
 */
class ChannelStrip {
public:
    ChannelStrip() = default;
    
    void prepare(double sampleRate, int numChannels) {
        // Initialize all processors
        highPassFilter.prepare(sampleRate);
        gate.prepare(sampleRate);
        eq.prepare(sampleRate, numChannels);
        compressor.prepare(sampleRate);
        
        // Set default HPF frequency (remove rumble)
        highPassFilter.setParameters(80.0f, 0.0f, 0.707f, FilterType::HIGH_PASS);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        // Process signal chain for each channel
        for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                float sample = channelData[i];
                
                // 1. High-pass filter (remove rumble)
                if (hpfEnabled) {
                    sample = highPassFilter.processSample(sample);
                }
                
                // 2. Noise gate (remove bleed/noise)
                if (gateEnabled) {
                    sample = gate.processSample(sample, ch);
                }
                
                // Store for EQ processing
                channelData[i] = sample;
            }
        }
        
        // 3. EQ (tonal shaping) - process entire buffer
        if (eqEnabled) {
            eq.processBlock(buffer);
        }
        
        // 4. Compressor (dynamics control)
        if (compressorEnabled) {
            for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
                float* channelData = buffer.getWritePointer(ch);
                
                for (int i = 0; i < numSamples; ++i) {
                    channelData[i] = compressor.processSample(channelData[i], ch);
                }
            }
        }
        
        // 5. Output trim
        buffer.applyGain(outputTrim_dB);
    }
    
    // Component access
    ProfessionalEQ& getEQ() { return eq; }
    DynamicsCompressor& getCompressor() { return compressor; }
    NoiseGate& getGate() { return gate; }
    
    // HPF control
    void setHighPassFrequency(float freq) {
        highPassFilter.setParameters(freq, 0.0f, 0.707f, FilterType::HIGH_PASS);
    }
    
    // Enable/disable processing stages
    void enableHPF(bool enable) { hpfEnabled = enable; }
    void enableGate(bool enable) { gateEnabled = enable; }
    void enableEQ(bool enable) { eqEnabled = enable; }
    void enableCompressor(bool enable) { compressorEnabled = enable; }
    
    // Output control
    void setOutputTrim(float dB) { 
        outputTrim_dB = std::pow(10.0f, dB / 20.0f);
    }
    
    void reset() {
        highPassFilter.reset();
        gate.reset();
        eq.reset();
        compressor.reset();
    }
    
    // Quick presets for common sources
    void loadVocalPreset() {
        // Vocal-optimized channel strip
        setHighPassFrequency(80.0f);
        enableHPF(true);
        
        gate.setThreshold(-45.0f);
        gate.setRelease(150.0f);
        enableGate(true);
        
        eq.presetMixingFrequencies();
        eq.setBand(2, 300.0f, -2.0f, QValues::CORRECTIVE, FilterType::BELL, true); // Reduce mud
        eq.setBand(4, 3000.0f, 3.0f, QValues::MUSICAL_NARROW, FilterType::BELL, true); // Presence
        enableEQ(true);
        
        compressor.setThreshold(-18.0f);
        compressor.setRatio(4.0f);
        compressor.setAttack(10.0f);
        compressor.setRelease(100.0f);
        enableCompressor(true);
    }
    
    void loadDrumPreset() {
        // Drum-optimized channel strip
        setHighPassFrequency(40.0f);
        enableHPF(true);
        
        gate.setThreshold(-35.0f);
        gate.setAttack(0.5f);
        gate.setRelease(80.0f);
        gate.setHoldTime(20.0f);
        enableGate(true);
        
        eq.presetMixingFrequencies();
        enableEQ(true);
        
        compressor.setThreshold(-12.0f);
        compressor.setRatio(5.0f);
        compressor.setAttack(3.0f);
        compressor.setRelease(50.0f);
        enableCompressor(true);
    }
    
    void loadBassPreset() {
        // Bass-optimized channel strip
        setHighPassFrequency(30.0f);
        enableHPF(true);
        
        enableGate(false); // Usually not needed for bass
        
        eq.presetMixingFrequencies();
        eq.setBand(1, 80.0f, 2.0f, QValues::MUSICAL_BROAD, FilterType::BELL, true); // Sub power
        eq.setBand(3, 2000.0f, 2.0f, QValues::MUSICAL_NARROW, FilterType::BELL, true); // Attack
        enableEQ(true);
        
        compressor.setThreshold(-15.0f);
        compressor.setRatio(4.0f);
        compressor.setAttack(15.0f);
        compressor.setRelease(80.0f);
        enableCompressor(true);
    }

private:
    ParametricEQBand highPassFilter;
    NoiseGate gate;
    ProfessionalEQ eq;
    DynamicsCompressor compressor;
    
    bool hpfEnabled = true;
    bool gateEnabled = false;
    bool eqEnabled = true;
    bool compressorEnabled = true;
    
    float outputTrim_dB = 1.0f; // Linear gain
};

/**
 * Stereo Channel Strip with Mid-Side Processing
 * Advanced stereo control for professional mixing
 */
class StereoChannelStrip {
public:
    enum class ProcessingMode {
        STEREO,     // Process L/R independently
        MID_SIDE,   // Process Mid/Side independently
        LINKED,     // Link L/R processing
    };
    
    void prepare(double sampleRate) {
        leftStrip.prepare(sampleRate, 1);
        rightStrip.prepare(sampleRate, 1);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        if (buffer.getNumChannels() < 2) return;
        
        if (mode == ProcessingMode::MID_SIDE) {
            // Convert to Mid-Side
            encodeMidSide(buffer);
            
            // Process mid and side separately
            juce::AudioBuffer<float> midBuffer(1, buffer.getNumSamples());
            juce::AudioBuffer<float> sideBuffer(1, buffer.getNumSamples());
            
            midBuffer.copyFrom(0, 0, buffer, 0, 0, buffer.getNumSamples());
            sideBuffer.copyFrom(0, 0, buffer, 1, 0, buffer.getNumSamples());
            
            leftStrip.processBlock(midBuffer);  // Process mid
            rightStrip.processBlock(sideBuffer); // Process side
            
            buffer.copyFrom(0, 0, midBuffer, 0, 0, buffer.getNumSamples());
            buffer.copyFrom(1, 0, sideBuffer, 0, 0, buffer.getNumSamples());
            
            // Convert back to L/R
            decodeMidSide(buffer);
        }
        else {
            // Stereo or Linked mode
            juce::AudioBuffer<float> leftBuffer(1, buffer.getNumSamples());
            juce::AudioBuffer<float> rightBuffer(1, buffer.getNumSamples());
            
            leftBuffer.copyFrom(0, 0, buffer, 0, 0, buffer.getNumSamples());
            rightBuffer.copyFrom(0, 0, buffer, 1, 0, buffer.getNumSamples());
            
            leftStrip.processBlock(leftBuffer);
            rightStrip.processBlock(rightBuffer);
            
            buffer.copyFrom(0, 0, leftBuffer, 0, 0, buffer.getNumSamples());
            buffer.copyFrom(1, 0, rightBuffer, 0, 0, buffer.getNumSamples());
        }
    }
    
    void setMode(ProcessingMode m) { mode = m; }
    
    ChannelStrip& getLeftStrip() { return leftStrip; }
    ChannelStrip& getRightStrip() { return rightStrip; }
    ChannelStrip& getMidStrip() { return leftStrip; }  // In M-S mode
    ChannelStrip& getSideStrip() { return rightStrip; } // In M-S mode

private:
    void encodeMidSide(juce::AudioBuffer<float>& buffer) {
        int numSamples = buffer.getNumSamples();
        float* left = buffer.getWritePointer(0);
        float* right = buffer.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i) {
            float L = left[i];
            float R = right[i];
            
            left[i] = (L + R) * 0.5f;  // Mid
            right[i] = (L - R) * 0.5f; // Side
        }
    }
    
    void decodeMidSide(juce::AudioBuffer<float>& buffer) {
        int numSamples = buffer.getNumSamples();
        float* mid = buffer.getWritePointer(0);
        float* side = buffer.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i) {
            float M = mid[i];
            float S = side[i];
            
            mid[i] = M + S;  // Left
            side[i] = M - S; // Right
        }
    }
    
    ChannelStrip leftStrip;
    ChannelStrip rightStrip;
    ProcessingMode mode = ProcessingMode::STEREO;
};

/**
 * Channel strip presets for various instruments
 */
namespace ChannelStripPresets {
    
    struct StripSettings {
        float hpf_freq;
        bool gate_enabled;
        float gate_threshold;
        bool eq_enabled;
        bool comp_enabled;
        float comp_threshold;
        float comp_ratio;
        float comp_attack;
        float comp_release;
    };
    
    // Kick drum
    static const StripSettings KICK_DRUM = {
        30.0f,    // HPF
        true,     // Gate enabled
        -30.0f,   // Gate threshold
        true,     // EQ enabled
        true,     // Comp enabled
        -10.0f,   // Comp threshold
        6.0f,     // Comp ratio
        2.0f,     // Comp attack
        50.0f     // Comp release
    };
    
    // Snare drum
    static const StripSettings SNARE_DRUM = {
        100.0f,   // HPF (remove low end)
        true,     // Gate enabled
        -35.0f,   // Gate threshold
        true,     // EQ enabled
        true,     // Comp enabled
        -12.0f,   // Comp threshold
        5.0f,     // Comp ratio
        1.0f,     // Comp attack (fast)
        60.0f     // Comp release
    };
    
    // Acoustic guitar
    static const StripSettings ACOUSTIC_GUITAR = {
        80.0f,    // HPF
        false,    // Gate disabled
        -50.0f,   // Gate threshold
        true,     // EQ enabled
        true,     // Comp enabled
        -15.0f,   // Comp threshold
        3.0f,     // Comp ratio
        15.0f,    // Comp attack
        120.0f    // Comp release
    };
    
    // Electric guitar
    static const StripSettings ELECTRIC_GUITAR = {
        100.0f,   // HPF
        true,     // Gate enabled
        -40.0f,   // Gate threshold
        true,     // EQ enabled
        true,     // Comp enabled
        -12.0f,   // Comp threshold
        4.0f,     // Comp ratio
        10.0f,    // Comp attack
        80.0f     // Comp release
    };
}

} // namespace MixingFundamentals
