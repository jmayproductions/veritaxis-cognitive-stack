/*
    EDM Sidechain & Ducking System
    Based on Berklee Electronic Music Production curriculum
    Implements: Sidechain Compression, Volume Ducking, Envelope Following, Pump Effect
    
    Author: Generated from Berklee EDM Handbook
    License: MIT
*/

#pragma once

#include <JuceHeader.h>
#include <vector>

namespace BerkleeEDM {

//==============================================================================
/**
    Envelope Follower - Extracts amplitude envelope from audio signal
    Used for sidechain detection and dynamic processing
*/
class EnvelopeFollower
{
public:
    EnvelopeFollower() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        updateCoefficients();
    }
    
    void setAttackTime(float ms)
    {
        attackTime = juce::jlimit(0.1f, 100.0f, ms);
        updateCoefficients();
    }
    
    void setReleaseTime(float ms)
    {
        releaseTime = juce::jlimit(10.0f, 1000.0f, ms);
        updateCoefficients();
    }
    
    float processSample(float input)
    {
        // Rectify input
        float inputAbs = std::abs(input);
        
        // Attack/Release envelope following
        if (inputAbs > envelope)
        {
            // Attack
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * inputAbs;
        }
        else
        {
            // Release
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * inputAbs;
        }
        
        return envelope;
    }
    
    void reset()
    {
        envelope = 0.0f;
    }
    
    float getCurrentEnvelope() const
    {
        return envelope;
    }
    
private:
    void updateCoefficients()
    {
        // Calculate coefficients from time constants
        attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
    }
    
    double sampleRate = 44100.0;
    float attackTime = 1.0f;    // ms
    float releaseTime = 100.0f; // ms
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
};

//==============================================================================
/**
    Sidechain Compressor - Classic EDM pumping compression
    Berklee technique: Compress audio based on external sidechain input (typically kick)
*/
class SidechainCompressor
{
public:
    SidechainCompressor() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        envelopeFollower.prepare(sampleRate);
        envelopeFollower.setAttackTime(1.0f);
        envelopeFollower.setReleaseTime(100.0f);
    }
    
    void setThreshold(float dB)
    {
        threshold = juce::Decibels::decibelsToGain(dB);
    }
    
    void setRatio(float ratio)
    {
        this->ratio = juce::jlimit(1.0f, 20.0f, ratio);
    }
    
    void setAttack(float ms)
    {
        envelopeFollower.setAttackTime(ms);
    }
    
    void setRelease(float ms)
    {
        envelopeFollower.setReleaseTime(ms);
    }
    
    void setKnee(float dB)
    {
        kneeWidth = juce::jlimit(0.0f, 12.0f, dB);
    }
    
    void setMakeupGain(float dB)
    {
        makeupGain = juce::Decibels::decibelsToGain(dB);
    }
    
    void setMix(float mix)
    {
        this->mix = juce::jlimit(0.0f, 1.0f, mix);
    }
    
    float processSample(float input, float sidechainInput)
    {
        // Get envelope from sidechain signal
        float envelope = envelopeFollower.processSample(sidechainInput);
        
        // Convert to dB
        float envelopeDB = juce::Decibels::gainToDecibels(envelope + 0.00001f);
        float thresholdDB = juce::Decibels::gainToDecibels(threshold);
        
        // Calculate gain reduction
        float gainReductionDB = 0.0f;
        
        if (envelopeDB > thresholdDB)
        {
            // Check if we're in the knee range
            float overThresholdDB = envelopeDB - thresholdDB;
            
            if (kneeWidth > 0.0f && overThresholdDB < kneeWidth)
            {
                // Soft knee
                float kneeRatio = overThresholdDB / kneeWidth;
                gainReductionDB = kneeRatio * kneeRatio * overThresholdDB * (1.0f - 1.0f / ratio);
            }
            else
            {
                // Above knee
                gainReductionDB = overThresholdDB * (1.0f - 1.0f / ratio);
            }
        }
        
        // Convert back to linear gain
        float gainReduction = juce::Decibels::decibelsToGain(-gainReductionDB);
        
        // Apply compression
        float compressed = input * gainReduction * makeupGain;
        
        // Mix dry/wet
        float output = input * (1.0f - mix) + compressed * mix;
        
        // Store for metering
        currentGainReduction = gainReductionDB;
        
        return output;
    }
    
    float getGainReduction() const
    {
        return currentGainReduction;
    }
    
private:
    EnvelopeFollower envelopeFollower;
    double sampleRate = 44100.0;
    float threshold = 0.5f;
    float ratio = 4.0f;
    float kneeWidth = 6.0f;
    float makeupGain = 1.0f;
    float mix = 1.0f;
    float currentGainReduction = 0.0f;
};

//==============================================================================
/**
    Volume Ducker - Simpler ducking effect using shaped envelope
    Berklee technique: Creates classic EDM "pump" without compression artifacts
*/
class VolumeDucker
{
public:
    enum class EnvelopeShape
    {
        Exponential,  // Natural decay
        Linear,       // Even decay
        Logarithmic,  // Slow start, fast end
        SCurve        // Smooth in/out
    };
    
    VolumeDucker() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void setDuckAmount(float amount)
    {
        // How much to reduce volume (0.0 = no duck, 1.0 = full duck)
        duckAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setAttackTime(float ms)
    {
        attackTime = juce::jlimit(0.1f, 100.0f, ms);
        attackSamples = (int)(ms * 0.001f * sampleRate);
    }
    
    void setReleaseTime(float ms)
    {
        releaseTime = juce::jlimit(10.0f, 1000.0f, ms);
        releaseSamples = (int)(ms * 0.001f * sampleRate);
    }
    
    void setEnvelopeShape(EnvelopeShape shape)
    {
        envelopeShape = shape;
    }
    
    void setHoldTime(float ms)
    {
        holdTime = juce::jlimit(0.0f, 500.0f, ms);
        holdSamples = (int)(ms * 0.001f * sampleRate);
    }
    
    void trigger()
    {
        state = State::Attack;
        sampleCounter = 0;
    }
    
    float processSample(float input)
    {
        float gainMultiplier = 1.0f;
        
        switch (state)
        {
            case State::Idle:
                gainMultiplier = 1.0f;
                break;
                
            case State::Attack:
            {
                float progress = (float)sampleCounter / (float)attackSamples;
                gainMultiplier = 1.0f - (duckAmount * calculateEnvelope(progress));
                
                sampleCounter++;
                if (sampleCounter >= attackSamples)
                {
                    state = State::Hold;
                    sampleCounter = 0;
                }
                break;
            }
                
            case State::Hold:
            {
                gainMultiplier = 1.0f - duckAmount;
                
                sampleCounter++;
                if (sampleCounter >= holdSamples)
                {
                    state = State::Release;
                    sampleCounter = 0;
                }
                break;
            }
                
            case State::Release:
            {
                float progress = (float)sampleCounter / (float)releaseSamples;
                gainMultiplier = 1.0f - (duckAmount * (1.0f - calculateEnvelope(progress)));
                
                sampleCounter++;
                if (sampleCounter >= releaseSamples)
                {
                    state = State::Idle;
                    sampleCounter = 0;
                }
                break;
            }
        }
        
        currentGain = gainMultiplier;
        return input * gainMultiplier;
    }
    
    float getCurrentGain() const
    {
        return currentGain;
    }
    
    bool isActive() const
    {
        return state != State::Idle;
    }
    
private:
    enum class State
    {
        Idle,
        Attack,
        Hold,
        Release
    };
    
    float calculateEnvelope(float progress)
    {
        // progress is 0.0 to 1.0
        switch (envelopeShape)
        {
            case EnvelopeShape::Exponential:
                return 1.0f - std::exp(-5.0f * progress);
                
            case EnvelopeShape::Linear:
                return progress;
                
            case EnvelopeShape::Logarithmic:
                return std::log(1.0f + progress * 9.0f) / std::log(10.0f);
                
            case EnvelopeShape::SCurve:
                // Smoothstep function
                return progress * progress * (3.0f - 2.0f * progress);
                
            default:
                return progress;
        }
    }
    
    double sampleRate = 44100.0;
    float duckAmount = 0.7f;
    float attackTime = 5.0f;
    float releaseTime = 200.0f;
    float holdTime = 10.0f;
    int attackSamples = 220;
    int releaseSamples = 8820;
    int holdSamples = 441;
    int sampleCounter = 0;
    EnvelopeShape envelopeShape = EnvelopeShape::Exponential;
    State state = State::Idle;
    float currentGain = 1.0f;
};

//==============================================================================
/**
    Rhythmic Ducker - Syncs ducking to tempo/beat grid
    Berklee technique: Creates rhythmic pumping effect locked to DAW tempo
*/
class RhythmicDucker
{
public:
    enum class DuckPattern
    {
        OnBeat,       // Duck on every beat
        OnKick,       // Duck on kick pattern (1, 5, 9, 13 in 16-step)
        Offbeat,      // Duck on offbeat
        EighthNotes,  // Duck on 8th notes
        Triplets      // Duck on triplet feel
    };
    
    RhythmicDucker() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        ducker.prepare(sampleRate);
    }
    
    void setTempo(float bpm)
    {
        this->bpm = bpm;
        updateTiming();
    }
    
    void setDuckPattern(DuckPattern pattern)
    {
        this->pattern = pattern;
    }
    
    void setDuckAmount(float amount)
    {
        ducker.setDuckAmount(amount);
    }
    
    void setAttackTime(float ms)
    {
        ducker.setAttackTime(ms);
    }
    
    void setReleaseTime(float ms)
    {
        ducker.setReleaseTime(ms);
    }
    
    void setHoldTime(float ms)
    {
        ducker.setHoldTime(ms);
    }
    
    void setEnvelopeShape(VolumeDucker::EnvelopeShape shape)
    {
        ducker.setEnvelopeShape(shape);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, double ppqPosition, double ppqLoopStart, double ppqLoopEnd)
    {
        int numSamples = buffer.getNumSamples();
        int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Calculate current position
            double currentPPQ = ppqPosition + (sample / sampleRate) * (bpm / 60.0);
            
            // Check if we need to trigger duck
            if (shouldTriggerAtPosition(currentPPQ))
            {
                ducker.trigger();
            }
            
            // Process each channel
            for (int channel = 0; channel < numChannels; ++channel)
            {
                float* channelData = buffer.getWritePointer(channel);
                channelData[sample] = ducker.processSample(channelData[sample]);
            }
        }
    }
    
    float processSample(float input, double ppqPosition)
    {
        // Check for trigger
        if (shouldTriggerAtPosition(ppqPosition))
        {
            ducker.trigger();
        }
        
        return ducker.processSample(input);
    }
    
private:
    bool shouldTriggerAtPosition(double ppq)
    {
        // Quantize to prevent multiple triggers
        int quantizedPPQ = (int)(ppq * 16.0); // 16th note resolution
        
        if (quantizedPPQ == lastQuantizedPPQ)
            return false;
        
        lastQuantizedPPQ = quantizedPPQ;
        
        // Check pattern
        int sixteenthNote = quantizedPPQ % 16;
        
        switch (pattern)
        {
            case DuckPattern::OnBeat:
                // Every quarter note
                return (sixteenthNote % 4) == 0;
                
            case DuckPattern::OnKick:
                // Typical 4-on-floor kick pattern
                return (sixteenthNote == 0 || sixteenthNote == 4 || 
                        sixteenthNote == 8 || sixteenthNote == 12);
                
            case DuckPattern::Offbeat:
                // On the "ands" (offbeat)
                return (sixteenthNote % 4) == 2;
                
            case DuckPattern::EighthNotes:
                // Every 8th note
                return (sixteenthNote % 2) == 0;
                
            case DuckPattern::Triplets:
                // Triplet feel (approximate with 16ths)
                return (sixteenthNote % 3) == 0;
                
            default:
                return false;
        }
    }
    
    void updateTiming()
    {
        // Calculate timing values based on tempo
        float beatLengthSeconds = 60.0f / bpm;
        beatLengthSamples = (int)(beatLengthSeconds * sampleRate);
    }
    
    VolumeDucker ducker;
    double sampleRate = 44100.0;
    float bpm = 128.0f;
    int beatLengthSamples = 0;
    int lastQuantizedPPQ = -1;
    DuckPattern pattern = DuckPattern::OnKick;
};

//==============================================================================
/**
    Pump Effect - Creates the classic EDM "pumping" effect
    Berklee technique: Combines ducking with filter modulation for movement
*/
class PumpEffect
{
public:
    PumpEffect() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        volumeDucker.prepare(sampleRate);
        
        // Low-pass filter for pump effect
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(8000.0f);
        lowpass.setResonance(0.7f);
    }
    
    void setIntensity(float intensity)
    {
        // 0.0 = subtle, 1.0 = extreme
        this->intensity = juce::jlimit(0.0f, 1.0f, intensity);
        volumeDucker.setDuckAmount(0.3f + intensity * 0.6f);
    }
    
    void setPumpRate(float hz)
    {
        pumpRate = juce::jlimit(0.5f, 10.0f, hz);
        float periodMs = (1000.0f / hz) * 0.5f;
        volumeDucker.setReleaseTime(periodMs);
    }
    
    void setFilterModulation(float amount)
    {
        filterModAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setAttackCurve(float curve)
    {
        // Adjusts the shape of the pump
        attackCurve = juce::jlimit(0.0f, 1.0f, curve);
        
        if (curve < 0.33f)
            volumeDucker.setEnvelopeShape(VolumeDucker::EnvelopeShape::Exponential);
        else if (curve < 0.66f)
            volumeDucker.setEnvelopeShape(VolumeDucker::EnvelopeShape::Linear);
        else
            volumeDucker.setEnvelopeShape(VolumeDucker::EnvelopeShape::SCurve);
    }
    
    void trigger()
    {
        volumeDucker.trigger();
    }
    
    float processSample(float input)
    {
        // Get current ducker gain for filter modulation
        float duckerGain = volumeDucker.getCurrentGain();
        
        // Modulate filter cutoff with ducker envelope
        float filterMod = duckerGain * filterModAmount;
        float modulatedCutoff = 1000.0f + (filterMod * 10000.0f);
        lowpass.setCutoffFrequency(juce::jlimit(500.0f, 20000.0f, modulatedCutoff));
        
        // Apply volume ducking
        float output = volumeDucker.processSample(input);
        
        // Apply filter modulation if enabled
        if (filterModAmount > 0.01f)
        {
            output = lowpass.processSample(0, output);
        }
        
        return output;
    }
    
    bool isActive() const
    {
        return volumeDucker.isActive();
    }
    
private:
    VolumeDucker volumeDucker;
    juce::dsp::StateVariableTPTFilter<float> lowpass;
    
    double sampleRate = 44100.0;
    float intensity = 0.5f;
    float pumpRate = 2.0f;
    float filterModAmount = 0.3f;
    float attackCurve = 0.5f;
};

//==============================================================================
/**
    Sidechain Manager - Complete sidechain system for EDM production
    Manages multiple sidechain targets with different processors
*/
class SidechainManager
{
public:
    struct SidechainTarget
    {
        std::string name;
        SidechainCompressor compressor;
        VolumeDucker ducker;
        bool useCompressor = true; // true = compressor, false = ducker
        bool enabled = true;
    };
    
    SidechainManager() = default;
    
    void prepare(double sampleRate, int maxChannels)
    {
        this->sampleRate = sampleRate;
        this->maxChannels = maxChannels;
        
        // Prepare all existing targets
        for (auto& target : targets)
        {
            target.compressor.prepare(sampleRate);
            target.ducker.prepare(sampleRate);
        }
    }
    
    int addTarget(const std::string& name, bool useCompressor = true)
    {
        SidechainTarget target;
        target.name = name;
        target.useCompressor = useCompressor;
        target.compressor.prepare(sampleRate);
        target.ducker.prepare(sampleRate);
        
        targets.push_back(target);
        return (int)targets.size() - 1;
    }
    
    void processSample(int targetIndex, float& sample, float sidechainInput)
    {
        if (targetIndex < 0 || targetIndex >= targets.size())
            return;
        
        auto& target = targets[targetIndex];
        if (!target.enabled)
            return;
        
        if (target.useCompressor)
        {
            sample = target.compressor.processSample(sample, sidechainInput);
        }
        else
        {
            sample = target.ducker.processSample(sample);
        }
    }
    
    void triggerDucker(int targetIndex)
    {
        if (targetIndex >= 0 && targetIndex < targets.size())
        {
            targets[targetIndex].ducker.trigger();
        }
    }
    
    SidechainTarget* getTarget(int index)
    {
        if (index >= 0 && index < targets.size())
            return &targets[index];
        return nullptr;
    }
    
    int getNumTargets() const
    {
        return (int)targets.size();
    }
    
private:
    std::vector<SidechainTarget> targets;
    double sampleRate = 44100.0;
    int maxChannels = 2;
};

} // namespace BerkleeEDM
