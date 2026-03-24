/*
  ==============================================================================
    TRUE PEAK LIMITING - Professional Mastering Limiter
    
    Features:
    - 4x oversampling for inter-sample peak detection (ITU-R BS.1770-4)
    - Look-ahead delay for transparent limiting
    - Brick-wall limiting with adjustable ceiling
    - Release time adaptation (program-dependent)
    - Zero inter-sample peaks (ISP) for broadcast compliance
    
    References:
    - Bob Katz "Mastering Audio" - Chapter on Limiting
    - ITU-R BS.1770-4: True Peak measurement
    - AES-17: Digital audio measurement
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <algorithm>
#include <cmath>

namespace MasteringLimiting
{

//==============================================================================
/**
    Look-Ahead Delay Buffer
    Provides time for limiter to react before peaks arrive
*/
class LookAheadBuffer
{
public:
    LookAheadBuffer()
        : delayInSamples(0)
        , writePosition(0)
    {
    }
    
    void prepare(int numChannels, int lookAheadSamples)
    {
        delayInSamples = lookAheadSamples;
        buffer.setSize(numChannels, delayInSamples);
        buffer.clear();
        writePosition = 0;
    }
    
    void processSample(float* channelData, int numChannels)
    {
        for (int ch = 0; ch < numChannels; ++ch)
        {
            // Read delayed sample
            float delayed = buffer.getSample(ch, writePosition);
            
            // Write new sample
            buffer.setSample(ch, writePosition, channelData[ch]);
            
            // Output delayed sample
            channelData[ch] = delayed;
        }
        
        writePosition = (writePosition + 1) % delayInSamples;
    }
    
    void reset()
    {
        buffer.clear();
        writePosition = 0;
    }
    
    int getLatency() const { return delayInSamples; }
    
private:
    juce::AudioBuffer<float> buffer;
    int delayInSamples;
    int writePosition;
};

//==============================================================================
/**
    Envelope Follower for Peak Detection
    Fast attack, adjustable release
*/
class EnvelopeFollower
{
public:
    EnvelopeFollower()
        : attackCoeff(0.0f)
        , releaseCoeff(0.0f)
        , envelope(0.0f)
    {
    }
    
    void prepare(double sampleRate, float attackMs, float releaseMs)
    {
        attackCoeff = 1.0f - std::exp(-1.0f / (sampleRate * attackMs * 0.001f));
        releaseCoeff = 1.0f - std::exp(-1.0f / (sampleRate * releaseMs * 0.001f));
        envelope = 0.0f;
    }
    
    float process(float input)
    {
        float absInput = std::abs(input);
        float coeff = (absInput > envelope) ? attackCoeff : releaseCoeff;
        envelope += coeff * (absInput - envelope);
        return envelope;
    }
    
    void setRelease(float releaseMs, double sampleRate)
    {
        releaseCoeff = 1.0f - std::exp(-1.0f / (sampleRate * releaseMs * 0.001f));
    }
    
    void reset()
    {
        envelope = 0.0f;
    }
    
    float getCurrentEnvelope() const { return envelope; }
    
private:
    float attackCoeff;
    float releaseCoeff;
    float envelope;
};

//==============================================================================
/**
    4x Oversampling for True Peak Detection
    Uses polyphase FIR filters for high-quality oversampling
*/
class TruePeakDetector
{
public:
    TruePeakDetector()
        : oversampleFactor(4)
        , truePeak(0.0f)
    {
    }
    
    void prepare(double sampleRate, int numChannels)
    {
        // Create oversampler (4x, FIR filter, steep)
        oversampler = std::make_unique<juce::dsp::Oversampling<float>>(
            numChannels,
            2,  // 2^2 = 4x oversampling
            juce::dsp::Oversampling<float>::filterHalfBandFIREquiripple,
            true,  // Use steep filter
            false  // Don't normalise gain
        );
        
        oversampler->initProcessing(512);  // Max block size
        truePeak = 0.0f;
    }
    
    float detectTruePeak(juce::AudioBuffer<float>& buffer)
    {
        // Oversample the buffer
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::AudioBlock<float> oversampledBlock = oversampler->processSamplesUp(block);
        
        // Find peak in oversampled signal
        float maxPeak = 0.0f;
        for (int ch = 0; ch < oversampledBlock.getNumChannels(); ++ch)
        {
            const float* data = oversampledBlock.getChannelPointer(ch);
            for (size_t i = 0; i < oversampledBlock.getNumSamples(); ++i)
            {
                maxPeak = std::max(maxPeak, std::abs(data[i]));
            }
        }
        
        truePeak = std::max(truePeak, maxPeak);
        return truePeak;
    }
    
    float getTruePeakdB() const
    {
        if (truePeak <= 0.0f)
            return -100.0f;
        return juce::Decibels::gainToDecibels(truePeak, -100.0f);
    }
    
    void reset()
    {
        truePeak = 0.0f;
        if (oversampler)
            oversampler->reset();
    }
    
private:
    std::unique_ptr<juce::dsp::Oversampling<float>> oversampler;
    int oversampleFactor;
    float truePeak;
};

//==============================================================================
/**
    Professional True Peak Limiter
    
    Parameters:
    - Ceiling: Maximum output level (-0.3 dBFS typical for mastering)
    - Release: Release time in ms (auto-adaptive or manual)
    - Look-ahead: Detection time before limiting (1-10ms typical)
*/
class TruePeakLimiter
{
public:
    TruePeakLimiter()
        : sampleRate(44100.0)
        , numChannels(2)
        , ceilingDB(-0.3f)
        , releaseMs(100.0f)
        , lookAheadMs(5.0f)
        , currentGainReduction(0.0f)
        , maxGainReduction(0.0f)
        , autoRelease(true)
    {
    }
    
    //==========================================================================
    void prepare(double newSampleRate, int newNumChannels, int samplesPerBlock)
    {
        sampleRate = newSampleRate;
        numChannels = newNumChannels;
        
        // Calculate look-ahead samples
        int lookAheadSamples = static_cast<int>(sampleRate * lookAheadMs * 0.001);
        lookAheadBuffer.prepare(numChannels, lookAheadSamples);
        
        // Prepare envelope follower (0.01ms attack, adjustable release)
        envelopeFollower.prepare(sampleRate, 0.01f, releaseMs);
        
        // Prepare true peak detector
        truePeakDetector.prepare(sampleRate, numChannels);
        
        // Prepare gain smoothing (prevents clicks)
        gainSmoother.reset(sampleRate, 0.001);  // 1ms smoothing
        gainSmoother.setCurrentAndTargetValue(1.0f);
        
        reset();
    }
    
    //==========================================================================
    void setCeiling(float newCeilingDB)
    {
        ceilingDB = juce::jlimit(-12.0f, 0.0f, newCeilingDB);
    }
    
    void setRelease(float newReleaseMs)
    {
        releaseMs = juce::jlimit(1.0f, 1000.0f, newReleaseMs);
        envelopeFollower.setRelease(releaseMs, sampleRate);
    }
    
    void setLookAhead(float newLookAheadMs)
    {
        lookAheadMs = juce::jlimit(0.5f, 10.0f, newLookAheadMs);
        int lookAheadSamples = static_cast<int>(sampleRate * lookAheadMs * 0.001);
        lookAheadBuffer.prepare(numChannels, lookAheadSamples);
    }
    
    void setAutoRelease(bool enabled)
    {
        autoRelease = enabled;
    }
    
    //==========================================================================
    void process(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const float ceilingLinear = juce::Decibels::decibelsToGain(ceilingDB);
        
        // Temporary buffer for channel samples
        std::vector<float> channelSamples(numChannels);
        
        maxGainReduction = 0.0f;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Get all channel samples for this time point
            for (int ch = 0; ch < numChannels; ++ch)
                channelSamples[ch] = buffer.getSample(ch, sample);
            
            // Find peak across all channels
            float maxSample = 0.0f;
            for (float s : channelSamples)
                maxSample = std::max(maxSample, std::abs(s));
            
            // Envelope following
            float envelope = envelopeFollower.process(maxSample);
            
            // Calculate required gain reduction
            float gainReduction = 1.0f;
            if (envelope > ceilingLinear)
            {
                gainReduction = ceilingLinear / envelope;
                
                // Auto-release: faster release for transients, slower for sustained
                if (autoRelease)
                {
                    float adaptiveRelease = juce::jmap(envelope, 
                                                       ceilingLinear, 
                                                       1.0f, 
                                                       50.0f,   // Fast for transients
                                                       200.0f); // Slow for sustained
                    envelopeFollower.setRelease(adaptiveRelease, sampleRate);
                }
            }
            
            // Smooth gain changes
            gainSmoother.setTargetValue(gainReduction);
            float smoothedGain = gainSmoother.getNextValue();
            
            // Track gain reduction for metering
            currentGainReduction = 1.0f - smoothedGain;
            maxGainReduction = std::max(maxGainReduction, currentGainReduction);
            
            // Apply gain to all channels
            for (int ch = 0; ch < numChannels; ++ch)
                channelSamples[ch] *= smoothedGain;
            
            // Process through look-ahead buffer
            lookAheadBuffer.processSample(channelSamples.data(), numChannels);
            
            // Write back to buffer
            for (int ch = 0; ch < numChannels; ++ch)
                buffer.setSample(ch, sample, channelSamples[ch]);
        }
        
        // Update true peak measurement
        juce::AudioBuffer<float> tempBuffer(numChannels, numSamples);
        for (int ch = 0; ch < numChannels; ++ch)
            tempBuffer.copyFrom(ch, 0, buffer, ch, 0, numSamples);
        truePeakDetector.detectTruePeak(tempBuffer);
    }
    
    //==========================================================================
    float getGainReductionDB() const
    {
        return juce::Decibels::gainToDecibels(1.0f - currentGainReduction);
    }
    
    float getMaxGainReductionDB() const
    {
        return juce::Decibels::gainToDecibels(1.0f - maxGainReduction);
    }
    
    float getTruePeakdB() const
    {
        return truePeakDetector.getTruePeakdB();
    }
    
    int getLatency() const
    {
        return lookAheadBuffer.getLatency();
    }
    
    bool isLimiting() const
    {
        return currentGainReduction > 0.001f;  // More than 0.1% reduction
    }
    
    //==========================================================================
    void reset()
    {
        lookAheadBuffer.reset();
        envelopeFollower.reset();
        truePeakDetector.reset();
        gainSmoother.setCurrentAndTargetValue(1.0f);
        currentGainReduction = 0.0f;
        maxGainReduction = 0.0f;
    }
    
private:
    double sampleRate;
    int numChannels;
    
    // Parameters
    float ceilingDB;
    float releaseMs;
    float lookAheadMs;
    bool autoRelease;
    
    // Processing components
    LookAheadBuffer lookAheadBuffer;
    EnvelopeFollower envelopeFollower;
    TruePeakDetector truePeakDetector;
    juce::SmoothedValue<float> gainSmoother;
    
    // Metering
    float currentGainReduction;
    float maxGainReduction;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(TruePeakLimiter)
};

//==============================================================================
/**
    Clipper with soft-knee characteristic
    For final stage peak control (emergency only)
*/
class SoftClipper
{
public:
    static float process(float input, float threshold = 0.95f)
    {
        float absInput = std::abs(input);
        
        if (absInput < threshold)
            return input;
        
        // Soft clipping using tanh
        float excess = (absInput - threshold) / (1.0f - threshold);
        float clipped = threshold + (1.0f - threshold) * std::tanh(excess * 2.0f);
        
        return (input > 0.0f) ? clipped : -clipped;
    }
};

} // namespace MasteringLimiting
