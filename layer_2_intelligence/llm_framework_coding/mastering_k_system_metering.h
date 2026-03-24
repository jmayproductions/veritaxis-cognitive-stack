/*
  ==============================================================================
    K-SYSTEM METERING - Bob Katz Standard Implementation
    
    Complete implementation of the K-System metering standard developed by
    Bob Katz for professional mastering. Includes K-12, K-14, and K-20 scales.
    
    References:
    - "Mastering Audio: The Art and the Science" - Bob Katz
    - K-System Standard: -20dBFS, -14dBFS, -12dBFS reference levels
    - Integration time: 300ms (VU-style ballistics)
    - Peak hold: 1.7 seconds minimum
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <atomic>
#include <cmath>

namespace MasteringKSystem
{

//==============================================================================
/**
    K-System Scale Types
    - K-20: Reference = -20dBFS RMS (Classical, Acoustic, Jazz)
    - K-14: Reference = -14dBFS RMS (Pop, Rock, R&B)
    - K-12: Reference = -12dBFS RMS (Broadcast, Loudness War era)
*/
enum class KSystemScale
{
    K20 = 20,  // -20dBFS = 0 VU, Headroom = 20dB
    K14 = 14,  // -14dBFS = 0 VU, Headroom = 14dB
    K12 = 12   // -12dBFS = 0 VU, Headroom = 12dB
};

//==============================================================================
/**
    VU-Style Ballistics for K-System Meters
    Rise time: ~300ms
    Fall time: ~300ms (same as rise for true VU behavior)
*/
class VUBallistics
{
public:
    VUBallistics() 
        : attackCoeff(0.0f)
        , releaseCoeff(0.0f)
        , currentLevel(0.0f)
    {
    }
    
    void prepare(double sampleRate)
    {
        // 300ms integration time (Bob Katz K-System standard)
        const float attackTimeMs = 300.0f;
        const float releaseTimeMs = 300.0f;
        
        // Calculate coefficients for exponential averaging
        attackCoeff = 1.0f - std::exp(-1.0f / (sampleRate * attackTimeMs * 0.001f));
        releaseCoeff = 1.0f - std::exp(-1.0f / (sampleRate * releaseTimeMs * 0.001f));
    }
    
    float process(float input)
    {
        float coeff = (input > currentLevel) ? attackCoeff : releaseCoeff;
        currentLevel += coeff * (input - currentLevel);
        return currentLevel;
    }
    
    void reset()
    {
        currentLevel = 0.0f;
    }
    
private:
    float attackCoeff;
    float releaseCoeff;
    float currentLevel;
};

//==============================================================================
/**
    Peak Hold for Meters
    Holds peak values for specified duration (1.7s minimum per Bob Katz)
*/
class PeakHold
{
public:
    PeakHold() 
        : holdTimeSeconds(1.7f)
        , peakValue(0.0f)
        , holdCounter(0)
        , holdTimeSamples(0)
    {
    }
    
    void prepare(double sampleRate, float holdTime = 1.7f)
    {
        holdTimeSeconds = holdTime;
        holdTimeSamples = static_cast<int>(sampleRate * holdTimeSeconds);
    }
    
    float process(float input)
    {
        if (input > peakValue)
        {
            peakValue = input;
            holdCounter = holdTimeSamples;
        }
        else if (holdCounter > 0)
        {
            --holdCounter;
        }
        else
        {
            // Gradual fall after hold time
            peakValue *= 0.9999f;  // Slow decay
        }
        
        return peakValue;
    }
    
    void reset()
    {
        peakValue = 0.0f;
        holdCounter = 0;
    }
    
private:
    float holdTimeSeconds;
    float peakValue;
    int holdCounter;
    int holdTimeSamples;
};

//==============================================================================
/**
    Complete K-System Meter Implementation
    Provides RMS metering with K-Scale calibration and peak metering
*/
class KSystemMeter
{
public:
    KSystemMeter()
        : kScale(KSystemScale::K14)
        , sampleRate(44100.0)
        , rmsWindowSize(0)
        , rmsBufferIndex(0)
        , truePeakLevel(0.0f)
        , rmsLevel(0.0f)
    {
    }
    
    ~KSystemMeter() = default;
    
    //==========================================================================
    void prepare(double newSampleRate, int samplesPerBlock)
    {
        sampleRate = newSampleRate;
        
        // RMS window: 300ms for K-System (Bob Katz standard)
        rmsWindowSize = static_cast<int>(sampleRate * 0.3);  // 300ms
        
        // Resize buffers
        rmsBuffer.resize(rmsWindowSize, 0.0f);
        rmsBufferIndex = 0;
        
        // Prepare ballistics
        vuBallistics.prepare(sampleRate);
        peakHold.prepare(sampleRate, 1.7f);  // 1.7s hold time
        
        reset();
    }
    
    //==========================================================================
    void setKScale(KSystemScale scale)
    {
        kScale = scale;
    }
    
    KSystemScale getKScale() const
    {
        return kScale;
    }
    
    //==========================================================================
    /**
        Process audio buffer and update meter readings
    */
    void process(const juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Calculate RMS across all channels
            float sumSquares = 0.0f;
            float maxAbsSample = 0.0f;
            
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float s = buffer.getSample(ch, sample);
                sumSquares += s * s;
                maxAbsSample = std::max(maxAbsSample, std::abs(s));
            }
            
            // RMS calculation with sliding window
            float meanSquare = sumSquares / numChannels;
            
            // Update RMS buffer
            rmsBuffer[rmsBufferIndex] = meanSquare;
            rmsBufferIndex = (rmsBufferIndex + 1) % rmsWindowSize;
            
            // Calculate RMS from buffer
            float rmsSum = 0.0f;
            for (float val : rmsBuffer)
                rmsSum += val;
            
            float rmsValue = std::sqrt(rmsSum / rmsWindowSize);
            
            // Apply VU ballistics
            rmsLevel = vuBallistics.process(rmsValue);
            
            // Peak metering
            truePeakLevel = peakHold.process(maxAbsSample);
        }
    }
    
    //==========================================================================
    /**
        Get RMS level in dBFS
    */
    float getRMSdB() const
    {
        if (rmsLevel <= 0.0f)
            return -100.0f;
        return juce::Decibels::gainToDecibels(rmsLevel, -100.0f);
    }
    
    /**
        Get RMS level calibrated to K-Scale (0 VU reference)
    */
    float getRMSKScaled() const
    {
        float dbFS = getRMSdB();
        float referenceLevel = -static_cast<float>(kScale);
        return dbFS - referenceLevel;  // 0 = nominal level
    }
    
    /**
        Get peak level in dBFS
    */
    float getPeakdB() const
    {
        if (truePeakLevel <= 0.0f)
            return -100.0f;
        return juce::Decibels::gainToDecibels(truePeakLevel, -100.0f);
    }
    
    /**
        Get headroom (difference between peak and nominal level)
    */
    float getHeadroom() const
    {
        float peakDB = getPeakdB();
        float nominalLevel = -static_cast<float>(kScale);
        return nominalLevel - peakDB;  // Positive = under nominal, Negative = over nominal
    }
    
    /**
        Check if signal is clipping (> -0.1dBFS)
    */
    bool isClipping() const
    {
        return getPeakdB() > -0.1f;
    }
    
    /**
        Check if signal is over nominal (0 VU in K-Scale)
    */
    bool isOverNominal() const
    {
        return getRMSKScaled() > 0.0f;
    }
    
    //==========================================================================
    void reset()
    {
        rmsLevel = 0.0f;
        truePeakLevel = 0.0f;
        std::fill(rmsBuffer.begin(), rmsBuffer.end(), 0.0f);
        rmsBufferIndex = 0;
        vuBallistics.reset();
        peakHold.reset();
    }
    
private:
    KSystemScale kScale;
    double sampleRate;
    
    // RMS metering
    std::vector<float> rmsBuffer;
    int rmsWindowSize;
    int rmsBufferIndex;
    
    // Ballistics
    VUBallistics vuBallistics;
    PeakHold peakHold;
    
    // Current levels
    std::atomic<float> truePeakLevel;
    std::atomic<float> rmsLevel;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(KSystemMeter)
};

//==============================================================================
/**
    Stereo K-System Meter with L/R and Mid/Side metering
*/
class StereoKSystemMeter
{
public:
    StereoKSystemMeter()
    {
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        leftMeter.prepare(sampleRate, samplesPerBlock);
        rightMeter.prepare(sampleRate, samplesPerBlock);
        midMeter.prepare(sampleRate, samplesPerBlock);
        sideMeter.prepare(sampleRate, samplesPerBlock);
    }
    
    void setKScale(KSystemScale scale)
    {
        leftMeter.setKScale(scale);
        rightMeter.setKScale(scale);
        midMeter.setKScale(scale);
        sideMeter.setKScale(scale);
    }
    
    void process(const juce::AudioBuffer<float>& buffer)
    {
        jassert(buffer.getNumChannels() >= 2);
        
        const int numSamples = buffer.getNumSamples();
        
        // Create separate buffers for L, R, M, S
        juce::AudioBuffer<float> leftBuffer(1, numSamples);
        juce::AudioBuffer<float> rightBuffer(1, numSamples);
        juce::AudioBuffer<float> midBuffer(1, numSamples);
        juce::AudioBuffer<float> sideBuffer(1, numSamples);
        
        const float* leftIn = buffer.getReadPointer(0);
        const float* rightIn = buffer.getReadPointer(1);
        
        float* leftOut = leftBuffer.getWritePointer(0);
        float* rightOut = rightBuffer.getWritePointer(0);
        float* midOut = midBuffer.getWritePointer(0);
        float* sideOut = sideBuffer.getWritePointer(0);
        
        for (int i = 0; i < numSamples; ++i)
        {
            leftOut[i] = leftIn[i];
            rightOut[i] = rightIn[i];
            
            // M/S encoding
            midOut[i] = (leftIn[i] + rightIn[i]) * 0.5f;      // Mid
            sideOut[i] = (leftIn[i] - rightIn[i]) * 0.5f;     // Side
        }
        
        // Process each meter
        leftMeter.process(leftBuffer);
        rightMeter.process(rightBuffer);
        midMeter.process(midBuffer);
        sideMeter.process(sideBuffer);
    }
    
    // Accessors
    const KSystemMeter& getLeftMeter() const { return leftMeter; }
    const KSystemMeter& getRightMeter() const { return rightMeter; }
    const KSystemMeter& getMidMeter() const { return midMeter; }
    const KSystemMeter& getSideMeter() const { return sideMeter; }
    
    void reset()
    {
        leftMeter.reset();
        rightMeter.reset();
        midMeter.reset();
        sideMeter.reset();
    }
    
private:
    KSystemMeter leftMeter;
    KSystemMeter rightMeter;
    KSystemMeter midMeter;
    KSystemMeter sideMeter;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(StereoKSystemMeter)
};

} // namespace MasteringKSystem
