#pragma once

#include <JuceHeader.h>
#include <cmath>

/**
 * PHASE_TOOLS - Professional Phase Management
 * Based on industry-standard mixing and mastering techniques
 * 
 * Tools:
 * 1. Phase Rotation/Alignment - Fix phase relationships
 * 2. All-Pass Filters - Phase correction without magnitude change
 * 3. Polarity Inverter - Simple phase flip
 * 4. Linear Phase EQ - Frequency control without phase distortion
 */

namespace MixingFundamentals {

/**
 * Polarity Inverter
 * Simple 180° phase flip
 */
class PolarityInverter {
public:
    void processBlock(juce::AudioBuffer<float>& buffer, bool invert = true) {
        if (!invert) return;
        
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                channelData[i] = -channelData[i];
            }
        }
    }
    
    float processSample(float input, bool invert = true) {
        return invert ? -input : input;
    }
};

/**
 * All-Pass Filter
 * Changes phase without affecting magnitude
 * Used for phase alignment and correction
 */
class AllPassFilter {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        updateCoefficients();
    }
    
    void setFrequency(float freq) {
        frequency = juce::jlimit(20.0f, 20000.0f, freq);
        updateCoefficients();
    }
    
    float processSample(float input) {
        // All-pass filter (1st order)
        float output = -input + a * (input + z1);
        z1 = output;
        return output;
    }
    
    void reset() {
        z1 = 0.0f;
    }

private:
    void updateCoefficients() {
        if (fs <= 0.0) return;
        
        float omega = 2.0f * juce::MathConstants<float>::pi * frequency / static_cast<float>(fs);
        float tanHalfOmega = std::tan(omega / 2.0f);
        
        a = (tanHalfOmega - 1.0f) / (tanHalfOmega + 1.0f);
    }
    
    double fs = 44100.0;
    float frequency = 1000.0f;
    float a = 0.0f;
    float z1 = 0.0f;
};

/**
 * Phase Rotator
 * Smooth phase rotation across frequency spectrum
 * Uses cascade of all-pass filters (Hilbert transform approximation)
 */
class PhaseRotator {
public:
    static constexpr int NUM_STAGES = 6;
    
    PhaseRotator() {
        // Initialize all-pass stages at strategic frequencies
        allPassFilters.resize(NUM_STAGES);
    }
    
    void prepare(double sampleRate) {
        fs = sampleRate;
        
        for (auto& filter : allPassFilters) {
            filter.prepare(sampleRate);
        }
        
        // Set frequencies for Hilbert transform approximation
        updateStageFrequencies();
    }
    
    void setRotation(float degrees) {
        rotationDegrees = juce::jlimit(-180.0f, 180.0f, degrees);
        updateStageFrequencies();
    }
    
    float processSample(float input) {
        float output = input;
        
        // Process through cascade of all-pass filters
        for (auto& filter : allPassFilters) {
            output = filter.processSample(output);
        }
        
        // Blend with original based on rotation amount
        float blend = std::abs(rotationDegrees) / 180.0f;
        return input * (1.0f - blend) + output * blend;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                channelData[i] = processSample(channelData[i]);
            }
        }
    }
    
    void reset() {
        for (auto& filter : allPassFilters) {
            filter.reset();
        }
    }

private:
    void updateStageFrequencies() {
        // Set all-pass frequencies for smooth phase rotation
        // Based on Hilbert transform approximation
        const float baseFreqs[NUM_STAGES] = {
            100.0f, 300.0f, 900.0f, 2700.0f, 8100.0f, 16000.0f
        };
        
        for (int i = 0; i < NUM_STAGES; ++i) {
            allPassFilters[i].setFrequency(baseFreqs[i]);
        }
    }
    
    double fs = 44100.0;
    float rotationDegrees = 0.0f;
    std::vector<AllPassFilter> allPassFilters;
};

/**
 * Phase Alignment Tool
 * Align two signals in phase (useful for multi-mic recording)
 */
class PhaseAligner {
public:
    void prepare(double sampleRate, int maxDelayMs = 50) {
        fs = sampleRate;
        maxDelaySamples = static_cast<int>(maxDelayMs * 0.001 * fs);
        
        delayBuffer.resize(maxDelaySamples, 0.0f);
        delayIndex = 0;
    }
    
    void setDelay(float ms) {
        delaySamples = static_cast<int>(juce::jlimit(0.0f, 
            static_cast<float>(maxDelaySamples), ms * 0.001f * static_cast<float>(fs)));
    }
    
    float processSample(float input) {
        // Write input to circular buffer
        delayBuffer[delayIndex] = input;
        
        // Read delayed sample
        int readIndex = (delayIndex - delaySamples + maxDelaySamples) % maxDelaySamples;
        float output = delayBuffer[readIndex];
        
        // Advance write pointer
        delayIndex = (delayIndex + 1) % maxDelaySamples;
        
        return output;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels; ++ch) {
            float* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                channelData[i] = processSample(channelData[i]);
            }
        }
    }
    
    // Auto-align two buffers by finding peak correlation
    float findOptimalDelay(const juce::AudioBuffer<float>& reference,
                          const juce::AudioBuffer<float>& toAlign,
                          int channel = 0) {
        if (reference.getNumChannels() <= channel || 
            toAlign.getNumChannels() <= channel) {
            return 0.0f;
        }
        
        int numSamples = juce::jmin(reference.getNumSamples(), toAlign.getNumSamples());
        const float* refData = reference.getReadPointer(channel);
        const float* alignData = toAlign.getReadPointer(channel);
        
        float maxCorrelation = -1.0f;
        int bestDelay = 0;
        
        // Search for best correlation within delay range
        for (int delay = 0; delay < maxDelaySamples && delay < numSamples / 2; ++delay) {
            float correlation = 0.0f;
            
            for (int i = delay; i < numSamples; ++i) {
                correlation += refData[i] * alignData[i - delay];
            }
            
            if (correlation > maxCorrelation) {
                maxCorrelation = correlation;
                bestDelay = delay;
            }
        }
        
        return (bestDelay / static_cast<float>(fs)) * 1000.0f; // Return in ms
    }
    
    void reset() {
        std::fill(delayBuffer.begin(), delayBuffer.end(), 0.0f);
        delayIndex = 0;
    }

private:
    double fs = 44100.0;
    std::vector<float> delayBuffer;
    int delayIndex = 0;
    int delaySamples = 0;
    int maxDelaySamples = 0;
};

/**
 * Stereo Phase Control
 * Advanced stereo image manipulation
 */
class StereoPhaseControl {
public:
    void prepare(double sampleRate) {
        leftRotator.prepare(sampleRate);
        rightRotator.prepare(sampleRate);
        midRotator.prepare(sampleRate);
        sideRotator.prepare(sampleRate);
    }
    
    enum class Mode {
        LEFT_RIGHT,     // Rotate L and R independently
        MID_SIDE,       // Rotate Mid and Side independently
    };
    
    void setMode(Mode m) { mode = m; }
    
    void setLeftRotation(float degrees) { 
        leftRotation = degrees;
        leftRotator.setRotation(degrees);
    }
    
    void setRightRotation(float degrees) {
        rightRotation = degrees;
        rightRotator.setRotation(degrees);
    }
    
    void setMidRotation(float degrees) {
        midRotation = degrees;
        midRotator.setRotation(degrees);
    }
    
    void setSideRotation(float degrees) {
        sideRotation = degrees;
        sideRotator.setRotation(degrees);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        if (buffer.getNumChannels() < 2) return;
        
        int numSamples = buffer.getNumSamples();
        float* left = buffer.getWritePointer(0);
        float* right = buffer.getWritePointer(1);
        
        if (mode == Mode::MID_SIDE) {
            // Convert to Mid-Side
            for (int i = 0; i < numSamples; ++i) {
                float L = left[i];
                float R = right[i];
                
                float mid = (L + R) * 0.5f;
                float side = (L - R) * 0.5f;
                
                // Rotate mid and side
                mid = midRotator.processSample(mid);
                side = sideRotator.processSample(side);
                
                // Convert back to L/R
                left[i] = mid + side;
                right[i] = mid - side;
            }
        }
        else {
            // Left-Right mode
            for (int i = 0; i < numSamples; ++i) {
                left[i] = leftRotator.processSample(left[i]);
                right[i] = rightRotator.processSample(right[i]);
            }
        }
    }
    
    void reset() {
        leftRotator.reset();
        rightRotator.reset();
        midRotator.reset();
        sideRotator.reset();
    }

private:
    PhaseRotator leftRotator;
    PhaseRotator rightRotator;
    PhaseRotator midRotator;
    PhaseRotator sideRotator;
    
    Mode mode = Mode::LEFT_RIGHT;
    float leftRotation = 0.0f;
    float rightRotation = 0.0f;
    float midRotation = 0.0f;
    float sideRotation = 0.0f;
};

/**
 * Linear Phase Crossover
 * Split signal into bands without phase distortion
 * Uses FIR filters for linear phase response
 */
class LinearPhaseCrossover {
public:
    static constexpr int FIR_ORDER = 256;
    
    void prepare(double sampleRate) {
        fs = sampleRate;
        
        // Initialize FIR buffers
        lowpassBuffer.resize(FIR_ORDER, 0.0f);
        highpassBuffer.resize(FIR_ORDER, 0.0f);
        bufferIndex = 0;
        
        updateCoefficients();
    }
    
    void setCrossoverFrequency(float freq) {
        crossoverFreq = juce::jlimit(20.0f, 20000.0f, freq);
        updateCoefficients();
    }
    
    struct SplitOutput {
        float low;
        float high;
    };
    
    SplitOutput processSample(float input) {
        // Add input to circular buffer
        lowpassBuffer[bufferIndex] = input;
        highpassBuffer[bufferIndex] = input;
        
        // Convolve with FIR coefficients
        float lowOutput = 0.0f;
        float highOutput = 0.0f;
        
        for (int i = 0; i < FIR_ORDER; ++i) {
            int index = (bufferIndex - i + FIR_ORDER) % FIR_ORDER;
            lowOutput += lowpassBuffer[index] * lowpassCoeffs[i];
            highOutput += highpassBuffer[index] * highpassCoeffs[i];
        }
        
        bufferIndex = (bufferIndex + 1) % FIR_ORDER;
        
        return {lowOutput, highOutput};
    }
    
    void reset() {
        std::fill(lowpassBuffer.begin(), lowpassBuffer.end(), 0.0f);
        std::fill(highpassBuffer.begin(), highpassBuffer.end(), 0.0f);
        bufferIndex = 0;
    }

private:
    void updateCoefficients() {
        if (fs <= 0.0) return;
        
        float normalizedFreq = crossoverFreq / static_cast<float>(fs);
        
        // Design linear-phase FIR lowpass using windowed sinc
        for (int i = 0; i < FIR_ORDER; ++i) {
            int n = i - FIR_ORDER / 2;
            
            // Sinc function
            float sinc;
            if (n == 0) {
                sinc = 2.0f * normalizedFreq;
            } else {
                sinc = std::sin(2.0f * juce::MathConstants<float>::pi * normalizedFreq * n) / 
                      (juce::MathConstants<float>::pi * n);
            }
            
            // Hamming window
            float window = 0.54f - 0.46f * std::cos(2.0f * juce::MathConstants<float>::pi * 
                          i / (FIR_ORDER - 1));
            
            lowpassCoeffs[i] = sinc * window;
        }
        
        // Highpass = original - lowpass (complementary)
        for (int i = 0; i < FIR_ORDER; ++i) {
            highpassCoeffs[i] = (i == FIR_ORDER / 2 ? 1.0f : 0.0f) - lowpassCoeffs[i];
        }
    }
    
    double fs = 44100.0;
    float crossoverFreq = 1000.0f;
    
    std::vector<float> lowpassBuffer;
    std::vector<float> highpassBuffer;
    int bufferIndex = 0;
    
    float lowpassCoeffs[FIR_ORDER];
    float highpassCoeffs[FIR_ORDER];
};

/**
 * Phase Correction Utility
 * Analyze and fix common phase problems
 */
class PhaseCorrection {
public:
    void prepare(double sampleRate) {
        polarityInverter = PolarityInverter();
        phaseRotator.prepare(sampleRate);
        phaseAligner.prepare(sampleRate);
    }
    
    // Detect if two signals are out of phase
    static bool detectPhaseInversion(const juce::AudioBuffer<float>& buffer1,
                                    const juce::AudioBuffer<float>& buffer2,
                                    int channel = 0) {
        if (buffer1.getNumChannels() <= channel || 
            buffer2.getNumChannels() <= channel) {
            return false;
        }
        
        int numSamples = juce::jmin(buffer1.getNumSamples(), buffer2.getNumSamples());
        const float* data1 = buffer1.getReadPointer(channel);
        const float* data2 = buffer2.getReadPointer(channel);
        
        // Calculate correlation
        float correlation = 0.0f;
        float energy1 = 0.0f;
        float energy2 = 0.0f;
        
        for (int i = 0; i < numSamples; ++i) {
            correlation += data1[i] * data2[i];
            energy1 += data1[i] * data1[i];
            energy2 += data2[i] * data2[i];
        }
        
        float normCorrelation = correlation / std::sqrt(energy1 * energy2 + 0.0001f);
        
        // If correlation is strongly negative, signals are out of phase
        return normCorrelation < -0.7f;
    }
    
    // Fix phase inversion
    void correctPhaseInversion(juce::AudioBuffer<float>& buffer) {
        polarityInverter.processBlock(buffer, true);
    }
    
    // Get phase rotator for manual correction
    PhaseRotator& getPhaseRotator() { return phaseRotator; }
    PhaseAligner& getPhaseAligner() { return phaseAligner; }

private:
    PolarityInverter polarityInverter;
    PhaseRotator phaseRotator;
    PhaseAligner phaseAligner;
};

} // namespace MixingFundamentals
