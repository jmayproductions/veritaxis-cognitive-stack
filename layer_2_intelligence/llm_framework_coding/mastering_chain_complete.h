/*
  ==============================================================================
    MASTERING CHAIN - Complete Professional Mastering Processor
    
    Combines all mastering components into a single, production-ready chain:
    1. Input Metering (K-System + LUFS)
    2. Linear Phase EQ
    3. Mid/Side Processing
    4. Multiband Dynamics
    5. Stereo Enhancement
    6. Mastering Compressor
    7. True Peak Limiter
    8. Dithering
    9. Output Metering
    
    Signal Flow:
    Input → K-Meter/LUFS → EQ → M/S → Multiband → Comp → Limiter → Dither → Output
    
    References:
    - Bob Katz "Mastering Audio" - Complete mastering workflow
    - ITU-R BS.1770-4, EBU R128 compliance
    - Professional mastering standards
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include "mastering_k_system_metering.h"
#include "mastering_lufs_metering.h"
#include "mastering_linear_phase_eq.h"
#include "mastering_mid_side_processing.h"
#include "mastering_multiband_dynamics.h"
#include "mastering_true_peak_limiting.h"
#include "mastering_dithering.h"

namespace MasteringChain
{

//==============================================================================
/**
    Mastering Compressor
    Gentle, transparent compression for glue and dynamic control
*/
class MasteringCompressor
{
public:
    MasteringCompressor()
        : threshold(-10.0f)
        , ratio(1.5f)
        , attack(30.0f)
        , release(200.0f)
        , kneeWidth(3.0f)
        , makeupGain(0.0f)
        , enabled(false)
        , envelope(0.0f)
    {
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        updateCoefficients();
        envelope = 0.0f;
    }
    
    void setThreshold(float threshDB) { threshold = juce::jlimit(-60.0f, 0.0f, threshDB); }
    void setRatio(float newRatio) { ratio = juce::jlimit(1.0f, 10.0f, newRatio); }
    void setAttack(float attackMs) { attack = juce::jlimit(0.1f, 100.0f, attackMs); updateCoefficients(); }
    void setRelease(float releaseMs) { release = juce::jlimit(10.0f, 2000.0f, releaseMs); updateCoefficients(); }
    void setKneeWidth(float kneeDB) { kneeWidth = juce::jlimit(0.0f, 12.0f, kneeDB); }
    void setMakeupGain(float gainDB) { makeupGain = juce::jlimit(-12.0f, 24.0f, gainDB); }
    void setEnabled(bool shouldBeEnabled) { enabled = shouldBeEnabled; }
    
    bool isEnabled() const { return enabled; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled)
            return;
        
        const int numChannels = buffer.getNumChannels();
        const int numSamples = buffer.getNumSamples();
        const float makeupLinear = juce::Decibels::decibelsToGain(makeupGain);
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Peak detection
            float peakSample = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
                peakSample = std::max(peakSample, std::abs(buffer.getSample(ch, sample)));
            
            // Envelope follower
            float coeff = (peakSample > envelope) ? attackCoeff : releaseCoeff;
            envelope += coeff * (peakSample - envelope);
            
            // Soft-knee compression
            float gain = computeGain(envelope);
            
            // Apply gain to all channels
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float sample_value = buffer.getSample(ch, sample);
                buffer.setSample(ch, sample, sample_value * gain * makeupLinear);
            }
        }
    }
    
    void reset() { envelope = 0.0f; }
    
private:
    void updateCoefficients()
    {
        attackCoeff = 1.0f - std::exp(-1.0f / (sampleRate * attack * 0.001f));
        releaseCoeff = 1.0f - std::exp(-1.0f / (sampleRate * release * 0.001f));
    }
    
    float computeGain(float inputLevel)
    {
        if (inputLevel <= 0.0f)
            return 1.0f;
        
        float inputDB = juce::Decibels::gainToDecibels(inputLevel);
        float outputDB = inputDB;
        
        // Soft knee
        if (kneeWidth > 0.0f && inputDB > (threshold - kneeWidth / 2.0f) && inputDB < (threshold + kneeWidth / 2.0f))
        {
            // Within knee range - apply smooth transition
            float x = inputDB - threshold + kneeWidth / 2.0f;
            outputDB = inputDB + (1.0f / ratio - 1.0f) * (x * x) / (2.0f * kneeWidth);
        }
        else if (inputDB >= threshold + kneeWidth / 2.0f)
        {
            // Above knee - apply full compression
            outputDB = threshold + (inputDB - threshold) / ratio;
        }
        
        return juce::Decibels::decibelsToGain(outputDB - inputDB);
    }
    
    double sampleRate = 44100.0;
    float threshold, ratio, attack, release, kneeWidth, makeupGain;
    bool enabled;
    float attackCoeff = 0.0f, releaseCoeff = 0.0f;
    float envelope;
};

//==============================================================================
/**
    Complete Professional Mastering Chain
*/
class ProfessionalMasteringChain
{
public:
    ProfessionalMasteringChain()
        : prepared(false)
        , inputGain(0.0f)
        , outputGain(0.0f)
        , bypassAll(false)
    {
    }
    
    //==========================================================================
    void prepare(double sampleRate, int maxBlockSize, int numChannels)
    {
        this->sampleRate = sampleRate;
        this->maxBlockSize = maxBlockSize;
        this->numChannels = numChannels;
        
        // Prepare all processing modules
        inputKMeter.prepare(sampleRate, maxBlockSize);
        inputLUFSMeter.prepare(sampleRate, numChannels);
        
        linearPhaseEQ.prepare(sampleRate, maxBlockSize);
        msProcessor.prepare(sampleRate, maxBlockSize);
        multibandProcessor.prepare(sampleRate, maxBlockSize);
        masteringCompressor.prepare(sampleRate);
        truePeakLimiter.prepare(sampleRate, numChannels, maxBlockSize);
        
        ditheringProcessor.prepare(numChannels);
        ditheringProcessor.setTargetBitDepth(16);  // Default to 16-bit (CD quality)
        
        outputKMeter.prepare(sampleRate, maxBlockSize);
        outputLUFSMeter.prepare(sampleRate, numChannels);
        
        // Set default K-Scale
        setKScale(MasteringKSystem::KSystemScale::K14);
        
        prepared = true;
    }
    
    //==========================================================================
    void process(juce::AudioBuffer<float>& buffer)
    {
        jassert(prepared);
        
        if (bypassAll)
            return;
        
        const int numSamples = buffer.getNumSamples();
        
        // 1. Input Gain
        if (std::abs(inputGain) > 0.01f)
        {
            float inputLinear = juce::Decibels::decibelsToGain(inputGain);
            buffer.applyGain(inputLinear);
        }
        
        // 2. Input Metering
        inputKMeter.process(buffer);
        inputLUFSMeter.process(buffer);
        
        // 3. Linear Phase EQ
        linearPhaseEQ.process(buffer);
        
        // 4. Mid/Side Processing
        msProcessor.process(buffer);
        
        // 5. Multiband Dynamics
        multibandProcessor.process(buffer);
        
        // 6. Mastering Compressor (glue)
        masteringCompressor.process(buffer);
        
        // 7. True Peak Limiter
        truePeakLimiter.process(buffer);
        
        // 8. Output Gain
        if (std::abs(outputGain) > 0.01f)
        {
            float outputLinear = juce::Decibels::decibelsToGain(outputGain);
            buffer.applyGain(outputLinear);
        }
        
        // 9. Dithering (if enabled and reducing bit depth)
        ditheringProcessor.process(buffer);
        
        // 10. Output Metering
        outputKMeter.process(buffer);
        outputLUFSMeter.process(buffer);
    }
    
    //==========================================================================
    // Global Settings
    void setInputGain(float gainDB) { inputGain = juce::jlimit(-24.0f, 24.0f, gainDB); }
    void setOutputGain(float gainDB) { outputGain = juce::jlimit(-24.0f, 24.0f, gainDB); }
    void setBypassAll(bool shouldBypass) { bypassAll = shouldBypass; }
    void setKScale(MasteringKSystem::KSystemScale scale)
    {
        inputKMeter.setKScale(scale);
        outputKMeter.setKScale(scale);
    }
    
    //==========================================================================
    // Module Access
    MasteringLinearPhaseEQ::LinearPhaseMasteringEQ& getEQ() { return linearPhaseEQ; }
    MasteringMidSide::MSProcessor& getMSProcessor() { return msProcessor; }
    MasteringMultiband::MultibandMasteringProcessor& getMultibandProcessor() { return multibandProcessor; }
    MasteringCompressor& getCompressor() { return masteringCompressor; }
    MasteringLimiting::TruePeakLimiter& getLimiter() { return truePeakLimiter; }
    MasteringDithering::DitheringProcessor& getDithering() { return ditheringProcessor; }
    
    // Metering Access
    const MasteringKSystem::KSystemMeter& getInputKMeter() const { return inputKMeter; }
    const MasteringKSystem::KSystemMeter& getOutputKMeter() const { return outputKMeter; }
    const MasteringLUFS::LUFSMeter& getInputLUFSMeter() const { return inputLUFSMeter; }
    const MasteringLUFS::LUFSMeter& getOutputLUFSMeter() const { return outputLUFSMeter; }
    
    //==========================================================================
    // Preset Management
    struct MasteringPreset
    {
        juce::String name;
        juce::String description;
        
        // Global
        float inputGain = 0.0f;
        float outputGain = 0.0f;
        MasteringKSystem::KSystemScale kScale = MasteringKSystem::KSystemScale::K14;
        
        // EQ (simplified - 7 bands)
        struct EQBand {
            bool enabled = false;
            float frequency = 1000.0f;
            float gain = 0.0f;
            float q = 1.0f;
        };
        std::array<EQBand, 7> eqBands;
        
        // M/S
        float stereoWidth = 1.0f;
        
        // Compressor
        bool compEnabled = false;
        float compThreshold = -10.0f;
        float compRatio = 2.0f;
        float compAttack = 30.0f;
        float compRelease = 200.0f;
        
        // Limiter
        float limiterCeiling = -0.3f;
        float limiterRelease = 100.0f;
        
        // Dithering
        bool ditherEnabled = true;
        int ditherBitDepth = 16;
        MasteringDithering::DitheringProcessor::DitheringType ditherType = 
            MasteringDithering::DitheringProcessor::DitheringType::POW_R_2;
    };
    
    void loadPreset(const MasteringPreset& preset)
    {
        // Global
        setInputGain(preset.inputGain);
        setOutputGain(preset.outputGain);
        setKScale(preset.kScale);
        
        // EQ
        for (int i = 0; i < 7; ++i)
        {
            auto& band = linearPhaseEQ.getBand(i);
            band.setEnabled(preset.eqBands[i].enabled);
            band.setFrequency(preset.eqBands[i].frequency);
            band.setGain(preset.eqBands[i].gain);
            band.setQ(preset.eqBands[i].q);
        }
        
        // M/S
        msProcessor.getWidthControl().setWidth(preset.stereoWidth);
        
        // Compressor
        masteringCompressor.setEnabled(preset.compEnabled);
        masteringCompressor.setThreshold(preset.compThreshold);
        masteringCompressor.setRatio(preset.compRatio);
        masteringCompressor.setAttack(preset.compAttack);
        masteringCompressor.setRelease(preset.compRelease);
        
        // Limiter
        truePeakLimiter.setCeiling(preset.limiterCeiling);
        truePeakLimiter.setRelease(preset.limiterRelease);
        
        // Dithering
        ditheringProcessor.setEnabled(preset.ditherEnabled);
        ditheringProcessor.setTargetBitDepth(preset.ditherBitDepth);
        ditheringProcessor.setDitheringType(preset.ditherType);
    }
    
    //==========================================================================
    // Factory Presets
    static MasteringPreset createPreset_Neutral()
    {
        MasteringPreset preset;
        preset.name = "Neutral/Transparent";
        preset.description = "Minimal processing, maximum transparency";
        preset.compEnabled = false;
        preset.limiterCeiling = -0.3f;
        preset.stereoWidth = 1.0f;
        return preset;
    }
    
    static MasteringPreset createPreset_CDMaster()
    {
        MasteringPreset preset;
        preset.name = "CD Master (K-14)";
        preset.description = "Standard CD mastering with K-14 metering";
        preset.kScale = MasteringKSystem::KSystemScale::K14;
        preset.compEnabled = true;
        preset.compThreshold = -8.0f;
        preset.compRatio = 1.5f;
        preset.limiterCeiling = -0.3f;
        preset.ditherEnabled = true;
        preset.ditherBitDepth = 16;
        preset.ditherType = MasteringDithering::DitheringProcessor::DitheringType::POW_R_2;
        return preset;
    }
    
    static MasteringPreset createPreset_StreamingOptimized()
    {
        MasteringPreset preset;
        preset.name = "Streaming (-14 LUFS)";
        preset.description = "Optimized for Spotify/Apple Music";
        preset.kScale = MasteringKSystem::KSystemScale::K14;
        preset.compEnabled = true;
        preset.compThreshold = -10.0f;
        preset.compRatio = 2.0f;
        preset.limiterCeiling = -1.0f;  // Headroom for codec
        preset.ditherEnabled = false;  // Streaming uses lossy codecs
        return preset;
    }
    
    static MasteringPreset createPreset_Broadcast()
    {
        MasteringPreset preset;
        preset.name = "Broadcast (EBU R128)";
        preset.description = "-23 LUFS target for broadcast";
        preset.kScale = MasteringKSystem::KSystemScale::K20;
        preset.compEnabled = true;
        preset.compThreshold = -15.0f;
        preset.compRatio = 1.8f;
        preset.limiterCeiling = -1.0f;  // True peak limit per ITU-R BS.1770
        return preset;
    }
    
    static MasteringPreset createPreset_VinylPrep()
    {
        MasteringPreset preset;
        preset.name = "Vinyl Preparation";
        preset.description = "Pre-master for vinyl cutting";
        preset.kScale = MasteringKSystem::KSystemScale::K14;
        
        // High-pass to remove sub-bass
        preset.eqBands[0].enabled = true;
        preset.eqBands[0].frequency = 30.0f;
        preset.eqBands[0].gain = -3.0f;
        
        // Narrow stereo width in low end
        preset.stereoWidth = 0.8f;
        
        preset.compEnabled = true;
        preset.compThreshold = -12.0f;
        preset.limiterCeiling = -1.0f;
        return preset;
    }
    
    //==========================================================================
    int getTotalLatency() const
    {
        int latency = 0;
        latency += linearPhaseEQ.getTotalLatency();
        latency += truePeakLimiter.getLatency();
        return latency;
    }
    
    void reset()
    {
        inputKMeter.reset();
        outputKMeter.reset();
        inputLUFSMeter.reset();
        outputLUFSMeter.reset();
        masteringCompressor.reset();
        truePeakLimiter.reset();
        ditheringProcessor.reset();
    }
    
private:
    bool prepared;
    double sampleRate;
    int maxBlockSize;
    int numChannels;
    
    // Global controls
    float inputGain;
    float outputGain;
    bool bypassAll;
    
    // Processing modules (in order)
    MasteringKSystem::KSystemMeter inputKMeter;
    MasteringLUFS::LUFSMeter inputLUFSMeter;
    
    MasteringLinearPhaseEQ::LinearPhaseMasteringEQ linearPhaseEQ;
    MasteringMidSide::MSProcessor msProcessor;
    MasteringMultiband::MultibandMasteringProcessor multibandProcessor;
    MasteringCompressor masteringCompressor;
    MasteringLimiting::TruePeakLimiter truePeakLimiter;
    MasteringDithering::DitheringProcessor ditheringProcessor;
    
    MasteringKSystem::KSystemMeter outputKMeter;
    MasteringLUFS::LUFSMeter outputLUFSMeter;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(ProfessionalMasteringChain)
};

} // namespace MasteringChain
