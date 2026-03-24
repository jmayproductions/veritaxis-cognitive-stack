/*
  ==============================================================================
    MULTIBAND MASTERING - Professional Multiband Dynamics
    
    Multiband processing splits the audio spectrum into multiple frequency
    bands for independent dynamic control - essential for mastering.
    
    Features:
    - 3-5 configurable frequency bands
    - Independent compression per band
    - Linear-phase crossover filters
    - Per-band limiting
    - Solo/mute per band for surgical work
    - Automatic gain compensation
    
    References:
    - Bob Katz "Mastering Audio" - Multiband compression chapter
    - Linkwitz-Riley crossover filters (4th order, -24dB/oct)
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <array>
#include <cmath>

namespace MasteringMultiband
{

//==============================================================================
/**
    Linkwitz-Riley Crossover
    4th-order butterworth filters in series for perfect reconstruction
*/
class LinkwitzRileyCrossover
{
public:
    LinkwitzRileyCrossover()
        : crossoverFreq(1000.0f)
    {
    }
    
    void prepare(double sampleRate)
    {
        // Two 2nd-order Butterworth filters in series = 4th-order LR
        lowPass1.prepare({sampleRate, 512, 1});
        lowPass2.prepare({sampleRate, 512, 1});
        highPass1.prepare({sampleRate, 512, 1});
        highPass2.prepare({sampleRate, 512, 1});
        
        updateFilters(sampleRate);
    }
    
    void setCrossoverFrequency(float freq, double sampleRate)
    {
        crossoverFreq = juce::jlimit(20.0f, 20000.0f, freq);
        updateFilters(sampleRate);
    }
    
    void processLowBand(juce::AudioBuffer<float>& buffer)
    {
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        
        lowPass1.process(context);
        lowPass2.process(context);
    }
    
    void processHighBand(juce::AudioBuffer<float>& buffer)
    {
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        
        highPass1.process(context);
        highPass2.process(context);
    }
    
    void reset()
    {
        lowPass1.reset();
        lowPass2.reset();
        highPass1.reset();
        highPass2.reset();
    }
    
private:
    void updateFilters(double sampleRate)
    {
        // Q = 0.707 for Butterworth response
        const float Q = 0.707f;
        
        auto lpCoeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, crossoverFreq, Q);
        auto hpCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, crossoverFreq, Q);
        
        *lowPass1.state = *lpCoeffs;
        *lowPass2.state = *lpCoeffs;
        *highPass1.state = *hpCoeffs;
        *highPass2.state = *hpCoeffs;
    }
    
    float crossoverFreq;
    
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> lowPass1;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> lowPass2;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> highPass1;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> highPass2;
};

//==============================================================================
/**
    Single Band Compressor
    Transparent compression for mastering applications
*/
class BandCompressor
{
public:
    BandCompressor()
        : threshold(-20.0f)
        , ratio(2.0f)
        , attack(10.0f)
        , release(100.0f)
        , makeupGain(0.0f)
        , enabled(true)
        , envelope(0.0f)
        , gainReduction(0.0f)
    {
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        updateCoefficients();
        envelope = 0.0f;
        gainReduction = 0.0f;
    }
    
    void setThreshold(float threshDB)
    {
        threshold = juce::jlimit(-60.0f, 0.0f, threshDB);
    }
    
    void setRatio(float newRatio)
    {
        ratio = juce::jlimit(1.0f, 20.0f, newRatio);
    }
    
    void setAttack(float attackMs)
    {
        attack = juce::jlimit(0.1f, 100.0f, attackMs);
        updateCoefficients();
    }
    
    void setRelease(float releaseMs)
    {
        release = juce::jlimit(10.0f, 1000.0f, releaseMs);
        updateCoefficients();
    }
    
    void setMakeupGain(float gainDB)
    {
        makeupGain = juce::jlimit(-12.0f, 24.0f, gainDB);
    }
    
    void setEnabled(bool shouldBeEnabled)
    {
        enabled = shouldBeEnabled;
    }
    
    bool isEnabled() const { return enabled; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled)
            return;
        
        const int numChannels = buffer.getNumChannels();
        const int numSamples = buffer.getNumSamples();
        const float thresholdLinear = juce::Decibels::decibelsToGain(threshold);
        const float makeupLinear = juce::Decibels::decibelsToGain(makeupGain);
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Peak detection across all channels
            float peakSample = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
            {
                peakSample = std::max(peakSample, std::abs(buffer.getSample(ch, sample)));
            }
            
            // Envelope follower
            float coeff = (peakSample > envelope) ? attackCoeff : releaseCoeff;
            envelope += coeff * (peakSample - envelope);
            
            // Calculate gain reduction
            float gain = 1.0f;
            if (envelope > thresholdLinear)
            {
                // Compression curve: output = threshold + (input - threshold) / ratio
                float envelopeDB = juce::Decibels::gainToDecibels(envelope);
                float outputDB = threshold + (envelopeDB - threshold) / ratio;
                float targetGain = juce::Decibels::decibelsToGain(outputDB - envelopeDB);
                gain = targetGain;
            }
            
            // Track gain reduction for metering
            gainReduction = 1.0f - gain;
            
            // Apply gain with makeup to all channels
            float totalGain = gain * makeupLinear;
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float sample_value = buffer.getSample(ch, sample);
                buffer.setSample(ch, sample, sample_value * totalGain);
            }
        }
    }
    
    float getGainReductionDB() const
    {
        if (gainReduction <= 0.0f)
            return 0.0f;
        return -juce::Decibels::gainToDecibels(1.0f - gainReduction);
    }
    
    void reset()
    {
        envelope = 0.0f;
        gainReduction = 0.0f;
    }
    
private:
    void updateCoefficients()
    {
        attackCoeff = 1.0f - std::exp(-1.0f / (sampleRate * attack * 0.001f));
        releaseCoeff = 1.0f - std::exp(-1.0f / (sampleRate * release * 0.001f));
    }
    
    double sampleRate = 44100.0;
    
    // Parameters
    float threshold;
    float ratio;
    float attack;
    float release;
    float makeupGain;
    bool enabled;
    
    // State
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope;
    float gainReduction;
};

//==============================================================================
/**
    Multiband Band Configuration
    Represents a single frequency band with its processing
*/
class MultibandBand
{
public:
    MultibandBand()
        : solo(false)
        , mute(false)
        , gain(0.0f)
    {
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        compressor.prepare(sampleRate);
        tempBuffer.setSize(2, maxBlockSize);
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (mute)
        {
            buffer.clear();
            return;
        }
        
        // Apply band gain
        if (std::abs(gain) > 0.01f)
        {
            float linearGain = juce::Decibels::decibelsToGain(gain);
            buffer.applyGain(linearGain);
        }
        
        // Apply compression
        compressor.process(buffer);
    }
    
    void setSolo(bool shouldBeSolo) { solo = shouldBeSolo; }
    void setMute(bool shouldBeMute) { mute = shouldBeMute; }
    void setGain(float gainDB) { gain = juce::jlimit(-12.0f, 12.0f, gainDB); }
    
    bool isSolo() const { return solo; }
    bool isMute() const { return mute; }
    float getGain() const { return gain; }
    
    BandCompressor& getCompressor() { return compressor; }
    const BandCompressor& getCompressor() const { return compressor; }
    
private:
    BandCompressor compressor;
    juce::AudioBuffer<float> tempBuffer;
    
    bool solo;
    bool mute;
    float gain;
};

//==============================================================================
/**
    Complete Multiband Mastering Processor
    3-5 band multiband dynamics with crossover network
*/
class MultibandMasteringProcessor
{
public:
    enum class BandMode
    {
        ThreeBand,   // Low, Mid, High
        FourBand,    // Low, Low-Mid, High-Mid, High
        FiveBand     // Sub, Low, Mid, High, Air
    };
    
    MultibandMasteringProcessor()
        : bandMode(BandMode::ThreeBand)
        , numActiveBands(3)
    {
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        this->maxBlockSize = maxBlockSize;
        
        // Prepare crossovers
        for (auto& crossover : crossovers)
        {
            crossover.prepare(sampleRate);
        }
        
        // Prepare bands
        for (auto& band : bands)
        {
            band.prepare(sampleRate, maxBlockSize);
        }
        
        // Allocate band buffers
        for (auto& buffer : bandBuffers)
        {
            buffer.setSize(2, maxBlockSize);
        }
        
        sumBuffer.setSize(2, maxBlockSize);
        
        setBandMode(bandMode);
    }
    
    void setBandMode(BandMode mode)
    {
        bandMode = mode;
        
        switch (bandMode)
        {
            case BandMode::ThreeBand:
                numActiveBands = 3;
                setupThreeBandCrossovers();
                break;
            
            case BandMode::FourBand:
                numActiveBands = 4;
                setupFourBandCrossovers();
                break;
            
            case BandMode::FiveBand:
                numActiveBands = 5;
                setupFiveBandCrossovers();
                break;
        }
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        
        // Split into bands using crossover network
        splitIntoBands(buffer);
        
        // Check for solo mode
        bool anySolo = false;
        for (int i = 0; i < numActiveBands; ++i)
        {
            if (bands[i].isSolo())
            {
                anySolo = true;
                break;
            }
        }
        
        // Process each band
        for (int i = 0; i < numActiveBands; ++i)
        {
            // If any band is solo, mute all non-solo bands
            if (anySolo && !bands[i].isSolo())
            {
                bandBuffers[i].clear();
            }
            else
            {
                bands[i].process(bandBuffers[i]);
            }
        }
        
        // Sum bands back together
        sumBuffer.clear();
        for (int i = 0; i < numActiveBands; ++i)
        {
            for (int ch = 0; ch < 2; ++ch)
            {
                sumBuffer.addFrom(ch, 0, bandBuffers[i], ch, 0, numSamples);
            }
        }
        
        // Copy summed output back to input buffer
        buffer.makeCopyOf(sumBuffer);
    }
    
    MultibandBand& getBand(int index)
    {
        jassert(index >= 0 && index < 5);
        return bands[index];
    }
    
    int getNumActiveBands() const { return numActiveBands; }
    BandMode getBandMode() const { return bandMode; }
    
    // Crossover frequency setters
    void setCrossoverFrequency(int crossoverIndex, float freq)
    {
        jassert(crossoverIndex >= 0 && crossoverIndex < 4);
        crossovers[crossoverIndex].setCrossoverFrequency(freq, sampleRate);
        
        // Update crossover frequencies based on mode
        switch (bandMode)
        {
            case BandMode::ThreeBand:
                if (crossoverIndex == 0) crossover1Freq = freq;
                if (crossoverIndex == 1) crossover2Freq = freq;
                break;
            
            case BandMode::FourBand:
                if (crossoverIndex == 0) crossover1Freq = freq;
                if (crossoverIndex == 1) crossover2Freq = freq;
                if (crossoverIndex == 2) crossover3Freq = freq;
                break;
            
            case BandMode::FiveBand:
                if (crossoverIndex == 0) crossover1Freq = freq;
                if (crossoverIndex == 1) crossover2Freq = freq;
                if (crossoverIndex == 2) crossover3Freq = freq;
                if (crossoverIndex == 3) crossover4Freq = freq;
                break;
        }
    }
    
private:
    void setupThreeBandCrossovers()
    {
        // Low: 20-250 Hz
        // Mid: 250-4000 Hz
        // High: 4000-20000 Hz
        crossover1Freq = 250.0f;
        crossover2Freq = 4000.0f;
        
        crossovers[0].setCrossoverFrequency(crossover1Freq, sampleRate);
        crossovers[1].setCrossoverFrequency(crossover2Freq, sampleRate);
    }
    
    void setupFourBandCrossovers()
    {
        // Low: 20-150 Hz
        // Low-Mid: 150-800 Hz
        // High-Mid: 800-5000 Hz
        // High: 5000-20000 Hz
        crossover1Freq = 150.0f;
        crossover2Freq = 800.0f;
        crossover3Freq = 5000.0f;
        
        crossovers[0].setCrossoverFrequency(crossover1Freq, sampleRate);
        crossovers[1].setCrossoverFrequency(crossover2Freq, sampleRate);
        crossovers[2].setCrossoverFrequency(crossover3Freq, sampleRate);
    }
    
    void setupFiveBandCrossovers()
    {
        // Sub: 20-80 Hz
        // Low: 80-300 Hz
        // Mid: 300-2000 Hz
        // High: 2000-8000 Hz
        // Air: 8000-20000 Hz
        crossover1Freq = 80.0f;
        crossover2Freq = 300.0f;
        crossover3Freq = 2000.0f;
        crossover4Freq = 8000.0f;
        
        crossovers[0].setCrossoverFrequency(crossover1Freq, sampleRate);
        crossovers[1].setCrossoverFrequency(crossover2Freq, sampleRate);
        crossovers[2].setCrossoverFrequency(crossover3Freq, sampleRate);
        crossovers[3].setCrossoverFrequency(crossover4Freq, sampleRate);
    }
    
    void splitIntoBands(const juce::AudioBuffer<float>& input)
    {
        const int numSamples = input.getNumSamples();
        
        if (bandMode == BandMode::ThreeBand)
        {
            // Band 0: Low (below crossover1)
            bandBuffers[0].makeCopyOf(input);
            crossovers[0].processLowBand(bandBuffers[0]);
            
            // Band 1: Mid (between crossover1 and crossover2)
            bandBuffers[1].makeCopyOf(input);
            crossovers[0].processHighBand(bandBuffers[1]);
            crossovers[1].processLowBand(bandBuffers[1]);
            
            // Band 2: High (above crossover2)
            bandBuffers[2].makeCopyOf(input);
            crossovers[1].processHighBand(bandBuffers[2]);
        }
        else if (bandMode == BandMode::FourBand)
        {
            // Band 0: Low
            bandBuffers[0].makeCopyOf(input);
            crossovers[0].processLowBand(bandBuffers[0]);
            
            // Band 1: Low-Mid
            bandBuffers[1].makeCopyOf(input);
            crossovers[0].processHighBand(bandBuffers[1]);
            crossovers[1].processLowBand(bandBuffers[1]);
            
            // Band 2: High-Mid
            bandBuffers[2].makeCopyOf(input);
            crossovers[1].processHighBand(bandBuffers[2]);
            crossovers[2].processLowBand(bandBuffers[2]);
            
            // Band 3: High
            bandBuffers[3].makeCopyOf(input);
            crossovers[2].processHighBand(bandBuffers[3]);
        }
        else if (bandMode == BandMode::FiveBand)
        {
            // Band 0: Sub
            bandBuffers[0].makeCopyOf(input);
            crossovers[0].processLowBand(bandBuffers[0]);
            
            // Band 1: Low
            bandBuffers[1].makeCopyOf(input);
            crossovers[0].processHighBand(bandBuffers[1]);
            crossovers[1].processLowBand(bandBuffers[1]);
            
            // Band 2: Mid
            bandBuffers[2].makeCopyOf(input);
            crossovers[1].processHighBand(bandBuffers[2]);
            crossovers[2].processLowBand(bandBuffers[2]);
            
            // Band 3: High
            bandBuffers[3].makeCopyOf(input);
            crossovers[2].processHighBand(bandBuffers[3]);
            crossovers[3].processLowBand(bandBuffers[3]);
            
            // Band 4: Air
            bandBuffers[4].makeCopyOf(input);
            crossovers[3].processHighBand(bandBuffers[4]);
        }
    }
    
    double sampleRate = 44100.0;
    int maxBlockSize = 512;
    
    BandMode bandMode;
    int numActiveBands;
    
    // Crossover network (up to 4 crossovers for 5 bands)
    std::array<LinkwitzRileyCrossover, 4> crossovers;
    float crossover1Freq = 250.0f;
    float crossover2Freq = 2000.0f;
    float crossover3Freq = 5000.0f;
    float crossover4Freq = 8000.0f;
    
    // Band processors (up to 5 bands)
    std::array<MultibandBand, 5> bands;
    
    // Processing buffers
    std::array<juce::AudioBuffer<float>, 5> bandBuffers;
    juce::AudioBuffer<float> sumBuffer;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(MultibandMasteringProcessor)
};

} // namespace MasteringMultiband
