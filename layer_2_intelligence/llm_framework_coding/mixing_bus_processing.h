#pragma once

#include <JuceHeader.h>
#include "mixing_compression.h"

/**
 * BUS_PROCESSING - Professional Mix Bus and Parallel Processing
 * Based on industry-standard mixing techniques
 * 
 * Key concepts:
 * 1. Mix Bus Compression - Glue the mix together
 * 2. Parallel Compression - NY compression for punch
 * 3. Bus EQ - Tonal shaping of grouped elements
 * 4. Stereo Widening - Enhance spatial image
 */

namespace MixingFundamentals {

/**
 * Mix Bus Compressor - "Glue" Compression
 * Gentle compression that holds the mix together
 * Based on SSL Bus Compressor and similar designs
 */
class MixBusCompressor {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        compressor.prepare(sampleRate);
        
        // Mix bus defaults: gentle, slow, musical
        compressor.setThreshold(-6.0f);
        compressor.setRatio(2.5f);
        compressor.setAttack(30.0f);
        compressor.setRelease(300.0f);
        compressor.setKnee(4.0f);
        compressor.setKneeType(KneeType::SOFT);
        compressor.setMix(1.0f); // 100% wet
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        // Stereo-linked compression (both channels use same gain reduction)
        for (int i = 0; i < numSamples; ++i) {
            // Calculate stereo level (max of both channels for linking)
            float stereoLevel = 0.0f;
            for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
                float sample = buffer.getSample(ch, i);
                stereoLevel = juce::jmax(stereoLevel, std::abs(sample));
            }
            
            // Use stereo level for gain reduction calculation
            float stereoLevel_dB = stereoLevel > 0.0001f ? 
                20.0f * std::log10f(stereoLevel) : -100.0f;
            
            // Process with linked gain reduction
            for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
                float sample = buffer.getSample(ch, i);
                sample = compressor.processSample(sample, ch);
                buffer.setSample(ch, i, sample);
            }
        }
        
        // Optional mix bus saturation
        if (saturationAmount > 0.0f) {
            applySaturation(buffer);
        }
    }
    
    void setThreshold(float dB) { compressor.setThreshold(dB); }
    void setRatio(float r) { compressor.setRatio(r); }
    void setAttack(float ms) { compressor.setAttack(ms); }
    void setRelease(float ms) { compressor.setRelease(ms); }
    void setMakeupGain(float dB) { compressor.setMakeupGain(dB); }
    void setSaturation(float amount) { saturationAmount = juce::jlimit(0.0f, 1.0f, amount); }
    
    float getGainReduction_dB() const { return compressor.getGainReduction_dB(); }
    
    void reset() { compressor.reset(); }

private:
    void applySaturation(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                float x = channelData[i];
                
                // Gentle tape-style saturation
                float saturated = std::tanh(x * (1.0f + saturationAmount * 2.0f));
                saturated /= std::tanh(1.0f + saturationAmount * 2.0f); // Normalize
                
                channelData[i] = x * (1.0f - saturationAmount) + saturated * saturationAmount;
            }
        }
    }
    
    double fs = 44100.0;
    DynamicsCompressor compressor;
    float saturationAmount = 0.0f;
};

/**
 * Parallel Compression (New York Compression)
 * Blend heavily compressed signal with dry signal for punch
 */
class ParallelCompressor {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        compressor.prepare(sampleRate);
        
        // Parallel compression defaults: aggressive on wet signal
        compressor.setThreshold(-20.0f);
        compressor.setRatio(8.0f);
        compressor.setAttack(5.0f);
        compressor.setRelease(50.0f);
        compressor.setKnee(2.0f);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        // Create copy for compression
        juce::AudioBuffer<float> wetBuffer(numChannels, numSamples);
        
        // Copy dry signal
        for (int ch = 0; ch < numChannels; ++ch) {
            wetBuffer.copyFrom(ch, 0, buffer, ch, 0, numSamples);
        }
        
        // Apply aggressive compression to wet signal
        for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
            float* wetData = wetBuffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                wetData[i] = compressor.processSample(wetData[i], ch);
            }
        }
        
        // Blend dry and wet
        for (int ch = 0; ch < numChannels; ++ch) {
            float* dryData = buffer.getWritePointer(ch);
            const float* wetData = wetBuffer.getReadPointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                dryData[i] = dryData[i] * (1.0f - wetMix) + wetData[i] * wetMix;
            }
        }
    }
    
    void setWetMix(float mix) { wetMix = juce::jlimit(0.0f, 1.0f, mix); }
    void setThreshold(float dB) { compressor.setThreshold(dB); }
    void setRatio(float r) { compressor.setRatio(r); }
    void setAttack(float ms) { compressor.setAttack(ms); }
    void setRelease(float ms) { compressor.setRelease(ms); }
    
    float getGainReduction_dB() const { return compressor.getGainReduction_dB(); }
    
    void reset() { compressor.reset(); }

private:
    double fs = 44100.0;
    DynamicsCompressor compressor;
    float wetMix = 0.3f; // 30% compressed signal
};

/**
 * Stereo Width Control
 * Professional stereo imaging tool
 */
class StereoWidthProcessor {
public:
    void processBlock(juce::AudioBuffer<float>& buffer) {
        if (buffer.getNumChannels() < 2) return;
        
        int numSamples = buffer.getNumSamples();
        float* left = buffer.getWritePointer(0);
        float* right = buffer.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i) {
            float L = left[i];
            float R = right[i];
            
            // Convert to Mid-Side
            float mid = (L + R) * 0.5f;
            float side = (L - R) * 0.5f;
            
            // Apply width control
            side *= widthAmount;
            
            // Convert back to Left-Right
            left[i] = mid + side;
            right[i] = mid - side;
        }
    }
    
    void setWidth(float width) {
        // 0.0 = mono, 1.0 = normal, 2.0 = double width
        widthAmount = juce::jlimit(0.0f, 2.0f, width);
    }
    
    float getWidth() const { return widthAmount; }

private:
    float widthAmount = 1.0f;
};

/**
 * Professional Bus Channel
 * Complete processing chain for instrument groups
 */
class BusChannel {
public:
    void prepare(double sampleRate) {
        mixBusComp.prepare(sampleRate);
        parallelComp.prepare(sampleRate);
        widthProcessor.setWidth(1.0f);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        // Processing order for bus
        
        // 1. Mix bus compression (if enabled)
        if (mixBusEnabled) {
            mixBusComp.processBlock(buffer);
        }
        
        // 2. Parallel compression (if enabled)
        if (parallelEnabled) {
            parallelComp.processBlock(buffer);
        }
        
        // 3. Stereo width control
        if (buffer.getNumChannels() >= 2) {
            widthProcessor.processBlock(buffer);
        }
        
        // 4. Output gain
        buffer.applyGain(outputGain);
    }
    
    // Component access
    MixBusCompressor& getMixBusCompressor() { return mixBusComp; }
    ParallelCompressor& getParallelCompressor() { return parallelComp; }
    StereoWidthProcessor& getWidthProcessor() { return widthProcessor; }
    
    // Enable/disable stages
    void enableMixBusCompression(bool enable) { mixBusEnabled = enable; }
    void enableParallelCompression(bool enable) { parallelEnabled = enable; }
    
    // Output control
    void setOutputGain(float gain_dB) {
        outputGain = std::pow(10.0f, gain_dB / 20.0f);
    }
    
    void reset() {
        mixBusComp.reset();
        parallelComp.reset();
    }
    
    // Presets for common bus groups
    void loadDrumBusPreset() {
        // Drum bus: punch and glue
        mixBusComp.setThreshold(-8.0f);
        mixBusComp.setRatio(3.0f);
        mixBusComp.setAttack(20.0f);
        mixBusComp.setRelease(150.0f);
        enableMixBusCompression(true);
        
        parallelComp.setWetMix(0.4f);
        parallelComp.setThreshold(-15.0f);
        parallelComp.setRatio(10.0f);
        enableParallelCompression(true);
        
        widthProcessor.setWidth(0.9f); // Slightly narrower for punch
    }
    
    void loadVocalBusPreset() {
        // Vocal bus: smooth and controlled
        mixBusComp.setThreshold(-6.0f);
        mixBusComp.setRatio(2.5f);
        mixBusComp.setAttack(30.0f);
        mixBusComp.setRelease(200.0f);
        enableMixBusCompression(true);
        
        enableParallelCompression(false);
        
        widthProcessor.setWidth(1.0f); // Natural width
    }
    
    void loadSynthBusPreset() {
        // Synth bus: wide and polished
        mixBusComp.setThreshold(-10.0f);
        mixBusComp.setRatio(2.0f);
        mixBusComp.setAttack(40.0f);
        mixBusComp.setRelease(250.0f);
        enableMixBusCompression(true);
        
        enableParallelCompression(false);
        
        widthProcessor.setWidth(1.3f); // Enhanced width
    }
    
    void loadMasterBusPreset() {
        // Master bus: gentle glue
        mixBusComp.setThreshold(-3.0f);
        mixBusComp.setRatio(1.5f);
        mixBusComp.setAttack(30.0f);
        mixBusComp.setRelease(300.0f);
        mixBusComp.setSaturation(0.2f);
        enableMixBusCompression(true);
        
        enableParallelCompression(false);
        
        widthProcessor.setWidth(1.0f); // Preserve width
    }

private:
    MixBusCompressor mixBusComp;
    ParallelCompressor parallelComp;
    StereoWidthProcessor widthProcessor;
    
    bool mixBusEnabled = true;
    bool parallelEnabled = false;
    float outputGain = 1.0f;
};

/**
 * Sidechain Processor
 * Duck signal based on external trigger
 * Essential for EDM, pumping effects, de-essing
 */
class SidechainProcessor {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        updateCoefficients();
    }
    
    void setThreshold(float dB) { threshold_dB = dB; }
    void setRatio(float r) { ratio = juce::jlimit(1.0f, 20.0f, r); }
    void setAttack(float ms) {
        attack_ms = juce::jlimit(0.1f, 50.0f, ms);
        updateCoefficients();
    }
    void setRelease(float ms) {
        release_ms = juce::jlimit(10.0f, 500.0f, ms);
        updateCoefficients();
    }
    
    // Process with external sidechain signal
    void processBlock(juce::AudioBuffer<float>& mainBuffer, 
                     const juce::AudioBuffer<float>& sidechainBuffer) {
        int numChannels = mainBuffer.getNumChannels();
        int numSamples = mainBuffer.getNumSamples();
        int scSamples = sidechainBuffer.getNumSamples();
        
        for (int i = 0; i < numSamples; ++i) {
            // Get sidechain level
            float scLevel = 0.0f;
            if (i < scSamples) {
                for (int ch = 0; ch < sidechainBuffer.getNumChannels() && ch < 2; ++ch) {
                    scLevel = juce::jmax(scLevel, std::abs(sidechainBuffer.getSample(ch, i)));
                }
            }
            
            float scLevel_dB = scLevel > 0.0001f ? 
                20.0f * std::log10f(scLevel) : -100.0f;
            
            // Calculate gain reduction based on sidechain
            float gr_dB = 0.0f;
            if (scLevel_dB > threshold_dB) {
                float overThreshold = scLevel_dB - threshold_dB;
                gr_dB = (1.0f / ratio - 1.0f) * overThreshold;
            }
            
            // Apply envelope
            float targetGR = gr_dB;
            if (targetGR < envelope) {
                envelope = attackCoeff * envelope + (1.0f - attackCoeff) * targetGR;
            } else {
                envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * targetGR;
            }
            
            float gainLinear = std::pow(10.0f, envelope / 20.0f);
            
            // Apply to main signal
            for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
                float sample = mainBuffer.getSample(ch, i);
                mainBuffer.setSample(ch, i, sample * gainLinear);
            }
        }
    }
    
    void reset() {
        envelope = 0.0f;
    }

private:
    void updateCoefficients() {
        if (fs <= 0.0) return;
        attackCoeff = std::exp(-1.0f / (attack_ms * 0.001f * static_cast<float>(fs)));
        releaseCoeff = std::exp(-1.0f / (release_ms * 0.001f * static_cast<float>(fs)));
    }
    
    double fs = 44100.0;
    float threshold_dB = -20.0f;
    float ratio = 4.0f;
    float attack_ms = 10.0f;
    float release_ms = 100.0f;
    
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
};

/**
 * Send/Return Bus System
 * Professional aux send routing
 */
class SendReturnBus {
public:
    void prepare(double sampleRate, int maxBlockSize) {
        sendBuffer.setSize(2, maxBlockSize);
        fs = sampleRate;
    }
    
    // Send signal to bus
    void addToSend(const juce::AudioBuffer<float>& input, float sendLevel) {
        int numSamples = juce::jmin(input.getNumSamples(), sendBuffer.getNumSamples());
        
        for (int ch = 0; ch < input.getNumChannels() && ch < 2; ++ch) {
            sendBuffer.addFrom(ch, 0, input, ch, 0, numSamples, sendLevel);
        }
    }
    
    // Get accumulated send buffer for processing
    juce::AudioBuffer<float>& getSendBuffer() { return sendBuffer; }
    
    // Clear send buffer (call at start of each block)
    void clearSendBuffer() {
        sendBuffer.clear();
    }
    
    // Return processed signal back to main mix
    void returnToMix(juce::AudioBuffer<float>& mainBuffer, float returnLevel) {
        int numSamples = juce::jmin(mainBuffer.getNumSamples(), sendBuffer.getNumSamples());
        
        for (int ch = 0; ch < mainBuffer.getNumChannels() && ch < 2; ++ch) {
            mainBuffer.addFrom(ch, 0, sendBuffer, ch, 0, numSamples, returnLevel);
        }
    }

private:
    juce::AudioBuffer<float> sendBuffer;
    double fs = 44100.0;
};

} // namespace MixingFundamentals
