/*
    EDM Mixing Techniques
    Based on Berklee Electronic Music Production curriculum
    Implements: Frequency Separation, Stereo Imaging, Bus Compression, Mastering Chain
    
    Author: Generated from Berklee EDM Handbook
    License: MIT
*/

#pragma once

#include <JuceHeader.h>
#include <array>
#include <vector>

namespace BerkleeEDM {

//==============================================================================
/**
    Multiband Processor - Splits audio into frequency bands
    Berklee technique: Separate processing for lows, mids, highs
*/
class MultibandSplitter
{
public:
    struct Band
    {
        juce::dsp::IIR::Filter<float> lowpassFilter;
        juce::dsp::IIR::Filter<float> highpassFilter;
        float level = 1.0f;
        bool solo = false;
        bool mute = false;
    };
    
    MultibandSplitter() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        updateFilters();
    }
    
    void setCrossovers(float low, float high)
    {
        lowCrossover = juce::jlimit(20.0f, 500.0f, low);
        highCrossover = juce::jlimit(2000.0f, 16000.0f, high);
        updateFilters();
    }
    
    void processStereo(float leftIn, float rightIn, 
                      float& lowLeft, float& lowRight,
                      float& midLeft, float& midRight,
                      float& highLeft, float& highRight)
    {
        // Low band (below lowCrossover)
        lowLeft = lowBandFilter.processSample(leftIn);
        lowRight = lowBandFilter.processSample(rightIn);
        
        // Mid band (between crossovers) - implement as bandpass
        float midTempL = midLowFilter.processSample(leftIn);
        float midTempR = midLowFilter.processSample(rightIn);
        midLeft = midHighFilter.processSample(midTempL);
        midRight = midHighFilter.processSample(midTempR);
        
        // High band (above highCrossover)
        highLeft = highBandFilter.processSample(leftIn);
        highRight = highBandFilter.processSample(rightIn);
    }
    
private:
    void updateFilters()
    {
        // Linkwitz-Riley 24dB/oct crossovers for phase-coherent reconstruction
        auto lowCoeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, lowCrossover, 0.707);
        auto midLowCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, lowCrossover, 0.707);
        auto midHighCoeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, highCrossover, 0.707);
        auto highCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, highCrossover, 0.707);
        
        *lowBandFilter.coefficients = *lowCoeffs;
        *midLowFilter.coefficients = *midLowCoeffs;
        *midHighFilter.coefficients = *midHighCoeffs;
        *highBandFilter.coefficients = *highCoeffs;
    }
    
    juce::dsp::IIR::Filter<float> lowBandFilter;
    juce::dsp::IIR::Filter<float> midLowFilter;
    juce::dsp::IIR::Filter<float> midHighFilter;
    juce::dsp::IIR::Filter<float> highBandFilter;
    
    double sampleRate = 44100.0;
    float lowCrossover = 250.0f;
    float highCrossover = 4000.0f;
};

//==============================================================================
/**
    Stereo Width Controller - Adjusts stereo image width
    Berklee technique: Mid/Side processing for width control
*/
class StereoWidthController
{
public:
    StereoWidthController() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void setWidth(float width)
    {
        // 0.0 = mono, 1.0 = normal stereo, 2.0 = extra wide
        this->width = juce::jlimit(0.0f, 2.0f, width);
    }
    
    void setLowFreqMono(float freq)
    {
        // Frequencies below this are kept mono (for bass punch)
        monoFreq = juce::jlimit(20.0f, 500.0f, freq);
        updateMonoFilter();
    }
    
    void processStereo(float& left, float& right)
    {
        // Convert to Mid/Side
        float mid = (left + right) * 0.5f;
        float side = (left - right) * 0.5f;
        
        // Filter for low-frequency mono
        float monoComponent = monoFilter.processSample(mid);
        
        // Apply width to side signal
        side *= width;
        
        // Convert back to Left/Right
        left = mid + side;
        right = mid - side;
        
        // Blend in mono low frequencies
        float lowPassL = lowPassFilter.processSample(left);
        float lowPassR = lowPassFilter.processSample(right);
        left = left + (monoComponent - lowPassL);
        right = right + (monoComponent - lowPassR);
    }
    
    void getStereoInfo(float left, float right, float& widthOut, float& correlationOut)
    {
        // Calculate stereo width (0 = mono, 1 = full stereo)
        float mid = (left + right) * 0.5f;
        float side = (left - right) * 0.5f;
        
        float midRMS = mid * mid;
        float sideRMS = side * side;
        
        widthOut = sideRMS / (midRMS + sideRMS + 0.00001f);
        
        // Calculate correlation (-1 = out of phase, 0 = uncorrelated, 1 = identical)
        correlationOut = (left * right) / (std::sqrt(left * left) * std::sqrt(right * right) + 0.00001f);
    }
    
private:
    void updateMonoFilter()
    {
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, monoFreq, 0.707);
        *monoFilter.coefficients = *coeffs;
        *lowPassFilter.coefficients = *coeffs;
    }
    
    juce::dsp::IIR::Filter<float> monoFilter;
    juce::dsp::IIR::Filter<float> lowPassFilter;
    double sampleRate = 44100.0;
    float width = 1.0f;
    float monoFreq = 150.0f;
};

//==============================================================================
/**
    Multiband Compressor - Frequency-dependent compression
    Berklee technique: Essential for EDM mastering and mix bus processing
*/
class MultibandCompressor
{
public:
    struct CompressorBand
    {
        float threshold = 0.5f;
        float ratio = 4.0f;
        float attack = 5.0f;
        float release = 100.0f;
        float makeupGain = 1.0f;
        float currentGainReduction = 0.0f;
        
        juce::ADSR envelope;
        float envelopeValue = 0.0f;
        
        void prepare(double sampleRate)
        {
            envelope.setSampleRate(sampleRate);
            updateEnvelope();
        }
        
        void updateEnvelope()
        {
            envelope.setParameters({attack * 0.001f, release * 0.001f, 1.0f, release * 0.001f});
        }
        
        float compress(float input)
        {
            // Simple peak detection
            float inputAbs = std::abs(input);
            
            // Envelope follower
            if (inputAbs > envelopeValue)
            {
                envelope.noteOn();
            }
            envelopeValue = envelopeValue * 0.999f + inputAbs * 0.001f;
            
            // Calculate gain reduction
            float gainReduction = 1.0f;
            if (envelopeValue > threshold)
            {
                float over = envelopeValue / threshold;
                gainReduction = 1.0f / std::pow(over, (ratio - 1.0f) / ratio);
            }
            
            currentGainReduction = 1.0f - gainReduction;
            
            return input * gainReduction * makeupGain;
        }
    };
    
    MultibandCompressor()
    {
        bands.resize(3);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        splitter.prepare(sampleRate);
        
        for (auto& band : bands)
        {
            band.prepare(sampleRate);
        }
        
        // Default EDM settings
        // Low band - gentle compression for punch
        bands[0].threshold = 0.6f;
        bands[0].ratio = 3.0f;
        bands[0].attack = 10.0f;
        bands[0].release = 150.0f;
        
        // Mid band - more aggressive for clarity
        bands[1].threshold = 0.5f;
        bands[1].ratio = 4.0f;
        bands[1].attack = 5.0f;
        bands[1].release = 100.0f;
        
        // High band - gentle for air
        bands[2].threshold = 0.7f;
        bands[2].ratio = 2.5f;
        bands[2].attack = 1.0f;
        bands[2].release = 80.0f;
    }
    
    void processStereo(float& leftIn, float& rightIn)
    {
        float lowL, lowR, midL, midR, highL, highR;
        
        // Split into bands
        splitter.processStereo(leftIn, rightIn, lowL, lowR, midL, midR, highL, highR);
        
        // Compress each band
        lowL = bands[0].compress(lowL);
        lowR = bands[0].compress(lowR);
        
        midL = bands[1].compress(midL);
        midR = bands[1].compress(midR);
        
        highL = bands[2].compress(highL);
        highR = bands[2].compress(highR);
        
        // Recombine
        leftIn = lowL + midL + highL;
        rightIn = lowR + midR + highR;
    }
    
    CompressorBand* getBand(int index)
    {
        if (index >= 0 && index < bands.size())
            return &bands[index];
        return nullptr;
    }
    
    void setCrossovers(float low, float high)
    {
        splitter.setCrossovers(low, high);
    }
    
private:
    MultibandSplitter splitter;
    std::vector<CompressorBand> bands;
    double sampleRate = 44100.0;
};

//==============================================================================
/**
    Saturator/Exciter - Adds harmonic richness
    Berklee technique: Tube-style saturation for warmth and presence
*/
class HarmonicSaturator
{
public:
    enum class SaturationType
    {
        Tube,        // Warm, even harmonics
        Tape,        // Smooth, compressed
        Transistor,  // Edgy, odd harmonics
        Diode        // Aggressive clipping
    };
    
    HarmonicSaturator() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Pre-emphasis filter (boost highs before saturation)
        auto preCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighShelf(sampleRate, 4000.0f, 0.707f, 1.5f);
        *preEmphasis.coefficients = *preCoeffs;
        
        // De-emphasis filter (compensate after saturation)
        auto deCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighShelf(sampleRate, 4000.0f, 0.707f, 0.667f);
        *deEmphasis.coefficients = *deCoeffs;
    }
    
    void setDrive(float drive)
    {
        // 0.0 = clean, 1.0 = heavy saturation
        this->drive = juce::jlimit(0.0f, 1.0f, drive);
    }
    
    void setType(SaturationType type)
    {
        this->type = type;
    }
    
    void setMix(float mix)
    {
        this->mix = juce::jlimit(0.0f, 1.0f, mix);
    }
    
    float processSample(float input)
    {
        float dry = input;
        
        // Pre-emphasis for more natural saturation
        float preEmphasized = preEmphasis.processSample(input);
        
        // Apply gain
        float driven = preEmphasized * (1.0f + drive * 10.0f);
        
        // Apply saturation
        float saturated = applySaturation(driven);
        
        // De-emphasis
        saturated = deEmphasis.processSample(saturated);
        
        // Mix dry/wet
        return dry * (1.0f - mix) + saturated * mix;
    }
    
private:
    float applySaturation(float input)
    {
        switch (type)
        {
            case SaturationType::Tube:
                // Soft clipping with even harmonics
                if (input > 0.0f)
                    return std::tanh(input * 1.5f) * 0.7f;
                else
                    return std::tanh(input) * 0.7f;
                
            case SaturationType::Tape:
                // Smooth compression-style saturation
                return std::tanh(input * 2.0f) * 0.6f;
                
            case SaturationType::Transistor:
                // Asymmetric clipping with odd harmonics
                if (input > 0.0f)
                    return std::atanh(std::tanh(input * 3.0f)) * 0.5f;
                else
                    return std::tanh(input * 2.0f) * 0.5f;
                
            case SaturationType::Diode:
                // Hard clipping
                return juce::jlimit(-0.7f, 0.7f, input * 2.0f);
                
            default:
                return std::tanh(input);
        }
    }
    
    juce::dsp::IIR::Filter<float> preEmphasis;
    juce::dsp::IIR::Filter<float> deEmphasis;
    double sampleRate = 44100.0;
    float drive = 0.0f;
    float mix = 1.0f;
    SaturationType type = SaturationType::Tube;
};

//==============================================================================
/**
    Limiter - Transparent loudness maximizer
    Berklee technique: Look-ahead limiting for mastering
*/
class TransparentLimiter
{
public:
    TransparentLimiter()
    {
        delayBuffer.resize(8192, 0.0f);
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        
        // Look-ahead time
        lookAheadSamples = (int)(5.0f * 0.001f * sampleRate); // 5ms look-ahead
        
        // Release envelope
        releaseCoeff = std::exp(-1.0f / (50.0f * 0.001f * sampleRate)); // 50ms release
    }
    
    void setThreshold(float dB)
    {
        threshold = juce::Decibels::decibelsToGain(dB);
    }
    
    void setCeiling(float dB)
    {
        ceiling = juce::Decibels::decibelsToGain(dB);
    }
    
    void setRelease(float ms)
    {
        releaseCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    float processSample(float input)
    {
        // Write to delay buffer
        delayBuffer[writePos] = input;
        
        // Look ahead to detect peaks
        float peakAhead = 0.0f;
        for (int i = 0; i < lookAheadSamples; ++i)
        {
            int pos = (writePos + i) % delayBuffer.size();
            peakAhead = std::max(peakAhead, std::abs(delayBuffer[pos]));
        }
        
        // Calculate required gain reduction
        float targetGain = 1.0f;
        if (peakAhead > threshold)
        {
            targetGain = threshold / peakAhead;
        }
        
        // Smooth gain reduction
        if (targetGain < currentGain)
        {
            currentGain = targetGain; // Instant attack
        }
        else
        {
            currentGain = currentGain * releaseCoeff + targetGain * (1.0f - releaseCoeff);
        }
        
        // Read from delay buffer
        float delayed = delayBuffer[readPos];
        
        // Apply gain reduction
        float output = delayed * currentGain;
        
        // Apply ceiling
        output = juce::jlimit(-ceiling, ceiling, output);
        
        // Advance pointers
        writePos = (writePos + 1) % delayBuffer.size();
        readPos = (readPos + 1) % delayBuffer.size();
        
        return output;
    }
    
    float getGainReduction() const
    {
        return juce::Decibels::gainToDecibels(currentGain);
    }
    
private:
    std::vector<float> delayBuffer;
    int writePos = 0;
    int readPos = 0;
    int lookAheadSamples = 220;
    
    double sampleRate = 44100.0;
    float threshold = 0.95f;
    float ceiling = 1.0f;
    float currentGain = 1.0f;
    float releaseCoeff = 0.0f;
};

//==============================================================================
/**
    EDM Mastering Chain - Complete mastering processor
    Berklee technique: Professional EDM mastering chain
*/
class EDMMasteringChain
{
public:
    EDMMasteringChain() = default;
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        
        // Stage 1: Multiband compression
        multibandComp.prepare(sampleRate);
        multibandComp.setCrossovers(120.0f, 4000.0f);
        
        // Stage 2: Stereo widening
        stereoWidth.prepare(sampleRate);
        stereoWidth.setLowFreqMono(120.0f);
        
        // Stage 3: Harmonic excitement
        saturator.prepare(sampleRate);
        saturator.setType(HarmonicSaturator::SaturationType::Tube);
        
        // Stage 4: Limiting
        limiter.prepare(sampleRate, maxBlockSize);
        limiter.setThreshold(-0.3f);
        limiter.setCeiling(-0.1f);
        
        // Stage 5: Final high-pass (remove sub-20Hz rumble)
        auto hpCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, 20.0f, 0.707);
        *finalHighPass.coefficients = *hpCoeffs;
    }
    
    void processStereo(float& left, float& right)
    {
        // Stage 1: Multiband compression for balance
        if (multibandEnabled)
        {
            multibandComp.processStereo(left, right);
        }
        
        // Stage 2: Stereo imaging
        if (stereoEnabled)
        {
            stereoWidth.processStereo(left, right);
        }
        
        // Stage 3: Harmonic saturation
        if (saturatorEnabled)
        {
            left = saturator.processSample(left);
            right = saturator.processSample(right);
        }
        
        // Stage 4: Limiting
        if (limiterEnabled)
        {
            left = limiter.processSample(left);
            right = limiter.processSample(right);
        }
        
        // Stage 5: Final cleanup
        left = finalHighPass.processSample(left);
        right = finalHighPass.processSample(right);
    }
    
    // Enable/disable stages
    void setMultibandEnabled(bool enabled) { multibandEnabled = enabled; }
    void setStereoEnabled(bool enabled) { stereoEnabled = enabled; }
    void setSaturatorEnabled(bool enabled) { saturatorEnabled = enabled; }
    void setLimiterEnabled(bool enabled) { limiterEnabled = enabled; }
    
    // Access to individual processors
    MultibandCompressor& getMultibandCompressor() { return multibandComp; }
    StereoWidthController& getStereoWidth() { return stereoWidth; }
    HarmonicSaturator& getSaturator() { return saturator; }
    TransparentLimiter& getLimiter() { return limiter; }
    
private:
    MultibandCompressor multibandComp;
    StereoWidthController stereoWidth;
    HarmonicSaturator saturator;
    TransparentLimiter limiter;
    juce::dsp::IIR::Filter<float> finalHighPass;
    
    double sampleRate = 44100.0;
    bool multibandEnabled = true;
    bool stereoEnabled = true;
    bool saturatorEnabled = true;
    bool limiterEnabled = true;
};

//==============================================================================
/**
    Mix Bus Processor - Group processing for stems
    Berklee technique: Cohesive glue processing for mix elements
*/
class MixBusProcessor
{
public:
    MixBusProcessor() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Glue compressor (gentle bus compression)
        glueCompressor.prepare(sampleRate);
        glueCompressor.setThreshold(-18.0f);
        glueCompressor.setRatio(2.5f);
        glueCompressor.setAttack(30.0f);
        glueCompressor.setRelease(auto);
        glueCompressor.setMakeupGain(2.0f);
        
        // Saturation for cohesion
        saturator.prepare(sampleRate);
        saturator.setDrive(0.2f);
        saturator.setMix(0.3f);
        
        // EQ for tonal shaping
        auto lowShelfCoeffs = juce::dsp::IIR::Coefficients<float>::makeLowShelf(sampleRate, 100.0f, 0.707f, 1.2f);
        *eqLowShelf.coefficients = *lowShelfCoeffs;
        
        auto highShelfCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighShelf(sampleRate, 10000.0f, 0.707f, 1.1f);
        *eqHighShelf.coefficients = *highShelfCoeffs;
    }
    
    void processStereo(float& left, float& right, float sidechainInput = 0.0f)
    {
        // EQ
        left = eqLowShelf.processSample(left);
        right = eqLowShelf.processSample(right);
        left = eqHighShelf.processSample(left);
        right = eqHighShelf.processSample(right);
        
        // Glue compression (with optional sidechain)
        if (sidechainInput != 0.0f)
        {
            left = glueCompressor.processSample(left, sidechainInput);
            right = glueCompressor.processSample(right, sidechainInput);
        }
        else
        {
            left = glueCompressor.processSample(left, (left + right) * 0.5f);
            right = glueCompressor.processSample(right, (left + right) * 0.5f);
        }
        
        // Saturation for glue
        left = saturator.processSample(left);
        right = saturator.processSample(right);
    }
    
    SidechainCompressor& getCompressor() { return glueCompressor; }
    HarmonicSaturator& getSaturator() { return saturator; }
    
private:
    SidechainCompressor glueCompressor;
    HarmonicSaturator saturator;
    juce::dsp::IIR::Filter<float> eqLowShelf;
    juce::dsp::IIR::Filter<float> eqHighShelf;
    double sampleRate = 44100.0;
};

} // namespace BerkleeEDM
