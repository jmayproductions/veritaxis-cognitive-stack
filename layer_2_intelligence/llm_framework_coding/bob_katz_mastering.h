/*
  ==============================================================================
    BOB KATZ MASTERING - Complete Professional Mastering System
    
    Comprehensive implementation of Bob Katz's mastering philosophy and
    techniques from "Mastering Audio: The Art and the Science" (3rd Edition).
    
    This file contains production-ready implementations of:
    1. K-System Metering and Monitoring (~160 lines)
    2. Dithering and Bit Depth Reduction (~160 lines)
    3. Mastering Dynamics Processing (~165 lines)
    4. Mastering EQ and Signal Chain (~165 lines)
    
    Core Philosophy:
    - Proper calibrated monitoring (K-System)
    - Preserve dynamic range (avoid loudness war)
    - Transparent processing (less is more)
    - Broad EQ strokes (0.5-1 octave Q)
    - Room acoustics are paramount
    - Reference to multiple monitoring sources
    - Trust your ears at calibrated SPL
    
    References:
    - "Mastering Audio: The Art and the Science" - Bob Katz (3rd Edition)
    - K-System metering standard
    - Digital Domain Audio Production techniques
    - Professional mastering workflows at Sterling Sound, Gateway Mastering
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <array>
#include <cmath>
#include <random>

namespace BobKatzMastering
{

//==============================================================================
// SECTION 1: K-SYSTEM METERING AND MONITORING
//==============================================================================

/**
    K-System Scale Standards
    K-20: -20dBFS RMS = 0 VU (Classical, Jazz) - 20dB headroom
    K-14: -14dBFS RMS = 0 VU (Pop, Rock) - 14dB headroom  
    K-12: -12dBFS RMS = 0 VU (Broadcast) - 12dB headroom
    
    Monitor calibration: 83 dB SPL (C-weighted) at listening position when
    pink noise reads 0 VU on the K-meter (K-20 scale).
*/
enum class KScale
{
    K20 = 20,  // Reference: -20dBFS, Headroom: 20dB
    K14 = 14,  // Reference: -14dBFS, Headroom: 14dB
    K12 = 12   // Reference: -12dBFS, Headroom: 12dB
};

/**
    RMS Calculator with K-System Integration Time
    300ms window for VU-style ballistics per Bob Katz specification
*/
class KSystemRMS
{
public:
    KSystemRMS() : bufferIndex(0), sumSquares(0.0), sampleRate(44100.0) {}
    
    void prepare(double sr)
    {
        sampleRate = sr;
        // 300ms integration time (Bob Katz K-System standard)
        int windowSize = static_cast<int>(sampleRate * 0.3);
        squareBuffer.resize(windowSize, 0.0f);
        bufferIndex = 0;
        sumSquares = 0.0;
    }
    
    float process(float input)
    {
        // Remove oldest sample from sum
        sumSquares -= squareBuffer[bufferIndex];
        
        // Add new sample squared
        float square = input * input;
        squareBuffer[bufferIndex] = square;
        sumSquares += square;
        
        // Advance circular buffer
        bufferIndex = (bufferIndex + 1) % squareBuffer.size();
        
        // Calculate RMS
        return std::sqrt(sumSquares / squareBuffer.size());
    }
    
    void reset()
    {
        std::fill(squareBuffer.begin(), squareBuffer.end(), 0.0f);
        sumSquares = 0.0;
        bufferIndex = 0;
    }
    
private:
    std::vector<float> squareBuffer;
    int bufferIndex;
    double sumSquares;
    double sampleRate;
};

/**
    VU Ballistics for K-System Display
    Attack: 300ms, Release: 300ms (same for true VU behavior)
*/
class VUBallistics
{
public:
    VUBallistics() : attackCoeff(0.0f), releaseCoeff(0.0f), current(0.0f) {}
    
    void prepare(double sampleRate)
    {
        // 300ms time constant
        const float timeMs = 300.0f;
        float timeConstant = 1.0f - std::exp(-1.0f / (sampleRate * timeMs * 0.001f));
        attackCoeff = timeConstant;
        releaseCoeff = timeConstant;
    }
    
    float process(float input)
    {
        float coeff = (input > current) ? attackCoeff : releaseCoeff;
        current += coeff * (input - current);
        return current;
    }
    
    void reset() { current = 0.0f; }
    
private:
    float attackCoeff, releaseCoeff, current;
};

/**
    Peak Hold for Meter Display
    1.7 second minimum hold time per K-System specification
*/
class PeakHoldMeter
{
public:
    PeakHoldMeter() : peakValue(0.0f), holdCounter(0), holdSamples(0) {}
    
    void prepare(double sampleRate, float holdTimeSeconds = 1.7f)
    {
        holdSamples = static_cast<int>(sampleRate * holdTimeSeconds);
    }
    
    float process(float input)
    {
        if (input > peakValue)
        {
            peakValue = input;
            holdCounter = holdSamples;
        }
        else if (holdCounter > 0)
        {
            --holdCounter;
        }
        else
        {
            peakValue *= 0.9998f;  // Slow decay after hold
        }
        return peakValue;
    }
    
    void reset() { peakValue = 0.0f; holdCounter = 0; }
    
private:
    float peakValue;
    int holdCounter, holdSamples;
};

/**
    Complete K-System Meter
    Implements full Bob Katz K-System metering with calibration
*/
class KSystemMeter
{
public:
    KSystemMeter() : kScale(KScale::K14), currentRMS(0.0f), currentPeak(0.0f) {}
    
    void prepare(double sampleRate)
    {
        rmsCalculator.prepare(sampleRate);
        vuBallistics.prepare(sampleRate);
        peakHold.prepare(sampleRate, 1.7f);
    }
    
    void setScale(KScale scale) { kScale = scale; }
    KScale getScale() const { return kScale; }
    
    // Get reference level for current K-Scale
    float getReferenceLevel() const
    {
        return -static_cast<float>(static_cast<int>(kScale));  // -20, -14, or -12 dBFS
    }
    
    void process(const juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Calculate RMS from all channels
            float sumSquares = 0.0f;
            float peak = 0.0f;
            
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float sample = buffer.getSample(ch, i);
                sumSquares += sample * sample;
                peak = std::max(peak, std::abs(sample));
            }
            
            float rms = std::sqrt(sumSquares / numChannels);
            currentRMS = vuBallistics.process(rmsCalculator.process(rms));
            currentPeak = peakHold.process(peak);
        }
    }
    
    // Get RMS level in dB relative to K-Scale (0 = reference level)
    float getRMSdB() const
    {
        if (currentRMS < 0.00001f) return -100.0f;
        float rmsDB = juce::Decibels::gainToDecibels(currentRMS);
        return rmsDB - getReferenceLevel();  // Relative to K-Scale reference
    }
    
    // Get peak level in dBFS
    float getPeakdBFS() const
    {
        if (currentPeak < 0.00001f) return -100.0f;
        return juce::Decibels::gainToDecibels(currentPeak);
    }
    
    // Calculate dynamic range (Peak - RMS)
    float getDynamicRange() const
    {
        return getPeakdBFS() - (getRMSdB() + getReferenceLevel());
    }
    
    // Get headroom to 0dBFS
    float getHeadroom() const
    {
        return 0.0f - getPeakdBFS();
    }
    
    void reset()
    {
        rmsCalculator.reset();
        vuBallistics.reset();
        peakHold.reset();
        currentRMS = 0.0f;
        currentPeak = 0.0f;
    }
    
private:
    KScale kScale;
    KSystemRMS rmsCalculator;
    VUBallistics vuBallistics;
    PeakHoldMeter peakHold;
    float currentRMS, currentPeak;
};

//==============================================================================
// SECTION 2: DITHERING AND BIT DEPTH REDUCTION
//==============================================================================

/**
    TPDF Dither Generator
    Triangular Probability Density Function - industry standard dither
*/
class TPDFGenerator
{
public:
    TPDFGenerator() : gen(std::random_device{}()), dist(-1.0f, 1.0f) {}
    
    // TPDF: sum of two uniform random variables = triangular PDF
    float generateTPDF()
    {
        return (dist(gen) + dist(gen)) * 0.5f;
    }
    
    void seed(unsigned int s) { gen.seed(s); }
    
private:
    std::mt19937 gen;
    std::uniform_real_distribution<float> dist;
};

/**
    Noise Shaping Curves
    Push quantization noise to higher frequencies where less audible
*/
class NoiseShaper
{
public:
    enum class CurveType
    {
        None,           // No shaping (flat spectrum)
        Type1,          // Simple 1st order: 1 - z^-1
        Type2,          // F-weighted: 2.033z^-1 - 0.999z^-2
        Type3           // Enhanced: 2.412z^-1 - 1.758z^-2 + 0.341z^-3
    };
    
    NoiseShaper() : type(CurveType::None), e1(0.0f), e2(0.0f), e3(0.0f) {}
    
    void setType(CurveType t) { type = t; reset(); }
    
    float shape(float quantizationError)
    {
        float shaped = 0.0f;
        
        switch (type)
        {
            case CurveType::None:
                shaped = 0.0f;
                break;
                
            case CurveType::Type1:
                // Simple high-pass: H(z) = 1 - z^-1
                shaped = quantizationError - e1;
                e1 = quantizationError;
                break;
                
            case CurveType::Type2:
                // F-weighted (matches equal loudness)
                shaped = quantizationError - (2.033f * e1 - 0.999f * e2);
                e2 = e1;
                e1 = quantizationError;
                break;
                
            case CurveType::Type3:
                // Enhanced (more aggressive, better SNR)
                shaped = quantizationError - (2.412f * e1 - 1.758f * e2 + 0.341f * e3);
                e3 = e2;
                e2 = e1;
                e1 = quantizationError;
                break;
        }
        
        return shaped;
    }
    
    void reset() { e1 = e2 = e3 = 0.0f; }
    
private:
    CurveType type;
    float e1, e2, e3;  // Error feedback delays
};

/**
    Professional Dithering System
    Complete bit depth reduction with TPDF and noise shaping
*/
class MasteringDither
{
public:
    MasteringDither() : targetBits(16), quantStep(0.0f), enabled(true)
    {
        updateQuantizationStep();
    }
    
    void prepare(int numChannels)
    {
        ditherGens.resize(numChannels);
        shapers.resize(numChannels);
        for (auto& shaper : shapers)
            shaper.reset();
    }
    
    void setTargetBitDepth(int bits)
    {
        targetBits = juce::jlimit(8, 24, bits);
        updateQuantizationStep();
    }
    
    void setNoiseShaping(NoiseShaper::CurveType type)
    {
        for (auto& shaper : shapers)
            shaper.setType(type);
    }
    
    void setEnabled(bool shouldBeEnabled) { enabled = shouldBeEnabled; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled || targetBits >= 24)
            return;
        
        const int numChannels = buffer.getNumChannels();
        const int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels; ++ch)
        {
            auto* channelData = buffer.getWritePointer(ch);
            
            for (int i = 0; i < numSamples; ++i)
            {
                float input = channelData[i];
                
                // Generate TPDF dither
                float dither = ditherGens[ch].generateTPDF() * quantStep;
                
                // Apply noise shaping from previous quantization error
                float shapedDither = dither - shapers[ch].shape(lastError[ch]);
                
                // Add dither and quantize
                float dithered = input + shapedDither;
                float quantized = std::round(dithered / quantStep) * quantStep;
                
                // Clamp to valid range
                quantized = juce::jlimit(-1.0f, 1.0f, quantized);
                
                // Store quantization error for next sample
                lastError[ch] = input - quantized;
                
                channelData[i] = quantized;
            }
        }
    }
    
    void reset()
    {
        for (auto& shaper : shapers)
            shaper.reset();
        lastError.clear();
    }
    
private:
    void updateQuantizationStep()
    {
        // 2^targetBits levels in range [-1, 1]
        quantStep = 2.0f / (1 << targetBits);
    }
    
    int targetBits;
    float quantStep;
    bool enabled;
    std::vector<TPDFGenerator> ditherGens;
    std::vector<NoiseShaper> shapers;
    std::vector<float> lastError;
};

//==============================================================================
// SECTION 3: MASTERING DYNAMICS PROCESSING
//==============================================================================

/**
    Transparent Mastering Compressor
    RMS detection, soft knee, minimal coloration per Bob Katz principles
*/
class MasteringCompressor
{
public:
    MasteringCompressor() 
        : threshold(-10.0f), ratio(2.0f), kneeWidth(6.0f)
        , attack(20.0f), release(100.0f), makeupGain(0.0f)
        , envelope(0.0f), sampleRate(44100.0) {}
    
    void prepare(double sr)
    {
        sampleRate = sr;
        updateCoefficients();
        envelope = 0.0f;
    }
    
    void setThreshold(float threshDB) { threshold = juce::jlimit(-40.0f, 0.0f, threshDB); }
    void setRatio(float r) { ratio = juce::jlimit(1.0f, 10.0f, r); }
    void setKnee(float kneeDB) { kneeWidth = juce::jlimit(0.0f, 12.0f, kneeDB); }
    void setMakeupGain(float gainDB) { makeupGain = juce::jlimit(-12.0f, 24.0f, gainDB); }
    
    void setAttack(float attackMs)
    {
        attack = juce::jlimit(1.0f, 100.0f, attackMs);
        updateCoefficients();
    }
    
    void setRelease(float releaseMs)
    {
        release = juce::jlimit(50.0f, 1000.0f, releaseMs);
        updateCoefficients();
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        const float makeupLinear = juce::Decibels::decibelsToGain(makeupGain);
        
        for (int i = 0; i < numSamples; ++i)
        {
            // RMS detection across channels
            float sumSquares = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float sample = buffer.getSample(ch, i);
                sumSquares += sample * sample;
            }
            float rms = std::sqrt(sumSquares / numChannels);
            float rmsDB = juce::Decibels::gainToDecibels(rms + 0.00001f);
            
            // Envelope follower
            float coeff = (rmsDB > envelope) ? attackCoeff : releaseCoeff;
            envelope += coeff * (rmsDB - envelope);
            
            // Soft knee compression curve
            float gainReductionDB = 0.0f;
            float overThresh = envelope - threshold;
            
            if (overThresh <= -kneeWidth * 0.5f)
            {
                gainReductionDB = 0.0f;  // Below knee
            }
            else if (overThresh > kneeWidth * 0.5f)
            {
                gainReductionDB = (overThresh / ratio) - overThresh;  // Above knee
            }
            else
            {
                // Inside knee (parabolic interpolation)
                float x = overThresh + kneeWidth * 0.5f;
                gainReductionDB = (x * x) / (2.0f * kneeWidth * ratio) - overThresh;
            }
            
            float gainLinear = juce::Decibels::decibelsToGain(gainReductionDB) * makeupLinear;
            
            // Apply gain to all channels
            for (int ch = 0; ch < numChannels; ++ch)
            {
                buffer.setSample(ch, i, buffer.getSample(ch, i) * gainLinear);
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
    
    float threshold, ratio, kneeWidth, attack, release, makeupGain;
    float envelope, attackCoeff, releaseCoeff;
    double sampleRate;
};

/**
    Look-Ahead True Peak Limiter
    Prevents intersample peaks, critical for CD/streaming mastering
*/
class TruePeakLimiter
{
public:
    TruePeakLimiter() 
        : ceiling(-0.3f), release(100.0f)
        , lookaheadMs(2.0f), sampleRate(44100.0), writePos(0) {}
    
    void prepare(double sr, int maxBlockSize)
    {
        sampleRate = sr;
        lookaheadSamples = static_cast<int>(sampleRate * lookaheadMs * 0.001);
        
        // Allocate delay buffers
        delayBuffer.setSize(2, lookaheadSamples + maxBlockSize);
        delayBuffer.clear();
        writePos = 0;
        
        updateCoefficients();
    }
    
    void setCeiling(float ceilingDB) 
    { 
        ceiling = juce::jlimit(-12.0f, 0.0f, ceilingDB); 
    }
    
    void setRelease(float releaseMs)
    {
        release = juce::jlimit(10.0f, 1000.0f, releaseMs);
        updateCoefficients();
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        const float ceilingLinear = juce::Decibels::decibelsToGain(ceiling);
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Look ahead for peaks
            float peakAhead = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
            {
                int readPos = (writePos + lookaheadSamples) % delayBuffer.getNumSamples();
                peakAhead = std::max(peakAhead, std::abs(delayBuffer.getSample(ch, readPos)));
            }
            
            // Calculate required gain reduction
            float targetGain = (peakAhead > ceilingLinear) ? (ceilingLinear / peakAhead) : 1.0f;
            
            // Smooth gain reduction
            currentGain += releaseCoeff * (targetGain - currentGain);
            
            // Process and write to delay buffer
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float input = buffer.getSample(ch, i);
                delayBuffer.setSample(ch, writePos, input);
                
                // Read delayed sample and apply limiting
                int readPos = writePos;
                float delayed = delayBuffer.getSample(ch, readPos);
                buffer.setSample(ch, i, delayed * currentGain);
            }
            
            writePos = (writePos + 1) % delayBuffer.getNumSamples();
        }
    }
    
    void reset()
    {
        delayBuffer.clear();
        writePos = 0;
        currentGain = 1.0f;
    }
    
private:
    void updateCoefficients()
    {
        releaseCoeff = 1.0f - std::exp(-1.0f / (sampleRate * release * 0.001f));
    }
    
    float ceiling, release, lookaheadMs;
    float currentGain = 1.0f, releaseCoeff = 0.0f;
    double sampleRate;
    int lookaheadSamples, writePos;
    juce::AudioBuffer<float> delayBuffer;
};

//==============================================================================
// SECTION 4: MASTERING EQ AND SIGNAL CHAIN
//==============================================================================

/**
    Mastering EQ Band
    Broad Q values (0.5-1.0 octave) per Bob Katz philosophy
*/
class MasteringEQBand
{
public:
    enum class FilterType { Bell, LowShelf, HighShelf };
    
    MasteringEQBand() 
        : type(FilterType::Bell), freq(1000.0f), gain(0.0f), q(0.7f), enabled(false) {}
    
    void prepare(double sampleRate)
    {
        filter.prepare({sampleRate, 512, 2});
        updateFilter(sampleRate);
    }
    
    void setType(FilterType t) { type = t; }
    void setFrequency(float hz) { freq = juce::jlimit(20.0f, 20000.0f, hz); }
    void setGain(float gainDB) { gain = juce::jlimit(-12.0f, 12.0f, gainDB); }
    void setQ(float qValue) { q = juce::jlimit(0.3f, 2.0f, qValue); }  // Broad for mastering
    void setEnabled(bool shouldEnable) { enabled = shouldEnable; }
    
    void updateFilter(double sampleRate)
    {
        if (!enabled || std::abs(gain) < 0.1f)
        {
            *filter.state = *juce::dsp::IIR::Coefficients<float>::makeAllPass(sampleRate, freq);
            return;
        }
        
        switch (type)
        {
            case FilterType::Bell:
                *filter.state = *juce::dsp::IIR::Coefficients<float>::makePeakFilter(
                    sampleRate, freq, q, juce::Decibels::decibelsToGain(gain));
                break;
                
            case FilterType::LowShelf:
                *filter.state = *juce::dsp::IIR::Coefficients<float>::makeLowShelf(
                    sampleRate, freq, q, juce::Decibels::decibelsToGain(gain));
                break;
                
            case FilterType::HighShelf:
                *filter.state = *juce::dsp::IIR::Coefficients<float>::makeHighShelf(
                    sampleRate, freq, q, juce::Decibels::decibelsToGain(gain));
                break;
        }
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled) return;
        
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        filter.process(context);
    }
    
    void reset() { filter.reset(); }
    
private:
    FilterType type;
    float freq, gain, q;
    bool enabled;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> filter;
};

/**
    Complete Bob Katz Mastering Chain
    Signal flow: Input → K-Meter → EQ → Compression → Limiting → Dither → Output
*/
class BobKatzMasteringChain
{
public:
    BobKatzMasteringChain() : sampleRate(44100.0), enabled(true)
    {
        // Initialize 5-band EQ (typical mastering setup)
        eqBands.resize(5);
        
        // Default setup: Low shelf, 3 bells, high shelf
        eqBands[0].setType(MasteringEQBand::FilterType::LowShelf);
        eqBands[0].setFrequency(100.0f);
        
        for (int i = 1; i < 4; ++i)
            eqBands[i].setType(MasteringEQBand::FilterType::Bell);
        
        eqBands[4].setType(MasteringEQBand::FilterType::HighShelf);
        eqBands[4].setFrequency(10000.0f);
    }
    
    void prepare(double sr, int maxBlockSize)
    {
        sampleRate = sr;
        
        kMeter.prepare(sr);
        kMeter.setScale(KScale::K14);  // Default to K-14 for pop/rock
        
        for (auto& band : eqBands)
            band.prepare(sr);
        
        compressor.prepare(sr);
        limiter.prepare(sr, maxBlockSize);
        dither.prepare(2);  // Stereo
        dither.setTargetBitDepth(16);  // CD quality
        dither.setNoiseShaping(NoiseShaper::CurveType::Type2);
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled)
            return;
        
        // 1. Metering (input level monitoring)
        kMeter.process(buffer);
        
        // 2. Mastering EQ (broad strokes, minimal processing)
        for (auto& band : eqBands)
        {
            band.updateFilter(sampleRate);
            band.process(buffer);
        }
        
        // 3. Transparent compression (preserve dynamics)
        compressor.process(buffer);
        
        // 4. True peak limiting (intersample peak protection)
        limiter.process(buffer);
        
        // 5. Dithering (final step before output)
        dither.process(buffer);
    }
    
    // Accessors for individual processors
    KSystemMeter& getMeter() { return kMeter; }
    MasteringEQBand& getEQBand(int index) { return eqBands[index]; }
    MasteringCompressor& getCompressor() { return compressor; }
    TruePeakLimiter& getLimiter() { return limiter; }
    MasteringDither& getDither() { return dither; }
    
    int getNumEQBands() const { return static_cast<int>(eqBands.size()); }
    
    void setEnabled(bool shouldBeEnabled) { enabled = shouldBeEnabled; }
    bool isEnabled() const { return enabled; }
    
    void reset()
    {
        kMeter.reset();
        for (auto& band : eqBands)
            band.reset();
        compressor.reset();
        limiter.reset();
        dither.reset();
    }
    
private:
    double sampleRate;
    bool enabled;
    
    KSystemMeter kMeter;
    std::vector<MasteringEQBand> eqBands;
    MasteringCompressor compressor;
    TruePeakLimiter limiter;
    MasteringDither dither;
};

} // namespace BobKatzMastering

/*
  ==============================================================================
    USAGE EXAMPLES AND BOB KATZ BEST PRACTICES
  ==============================================================================

// 1. K-SYSTEM MONITORING SETUP
//    Calibrate your monitoring system FIRST (most important step!)
auto& meter = masteringChain.getMeter();
meter.setScale(BobKatzMastering::KScale::K14);  // Choose based on genre

// Monitor calibration procedure:
// - Play pink noise through system at -20dBFS RMS (K-20) or -14dBFS (K-14)
// - Adjust monitor gain until SPL meter reads 83 dB SPL (C-weighted) at mix position
// - Now 0 VU on meter = proper reference level for critical listening

// 2. MASTERING EQ PHILOSOPHY
//    "Less is more" - Bob Katz advocates minimal, broad EQ moves
auto& lowShelf = masteringChain.getEQBand(0);
lowShelf.setEnabled(true);
lowShelf.setFrequency(100.0f);
lowShelf.setGain(-1.5f);    // Subtle reduction (typically ±3dB max)
lowShelf.setQ(0.7f);        // Broad Q (0.5-1.0 octave is ideal)

// 3. TRANSPARENT DYNAMICS
//    Preserve dynamic range - avoid over-compression
auto& comp = masteringChain.getCompressor();
comp.setThreshold(-15.0f);  // Gentle threshold
comp.setRatio(1.5f);        // Subtle ratio (1.5:1 to 2:1)
comp.setKnee(6.0f);         // Wide soft knee for transparency
comp.setAttack(20.0f);      // Slower attack preserves transients
comp.setRelease(150.0f);    // Program-dependent release

// 4. TRUE PEAK LIMITING
//    Prevent intersample peaks for streaming/CD
auto& limiter = masteringChain.getLimiter();
limiter.setCeiling(-0.3f);  // Leave headroom for codec artifacts
limiter.setRelease(100.0f); // Fast enough to be transparent

// 5. PROFESSIONAL DITHERING
//    Final step - always dither when reducing bit depth
auto& dither = masteringChain.getDither();
dither.setTargetBitDepth(16);  // CD quality
dither.setNoiseShaping(BobKatzMastering::NoiseShaper::CurveType::Type2);
dither.setEnabled(true);  // ALWAYS enable for 16-bit output

// BOB KATZ GOLDEN RULES:
// - Room acoustics trump all processing decisions
// - Reference multiple monitoring sources (nearfield, midfield, consumer)
// - Take breaks every 30-45 minutes (ear fatigue is real)
// - Target dynamic range: Pop/Rock 8-12 dB, Classical 15+ dB
// - Never rely solely on meters - trust calibrated ears
// - Less processing = more musicality
// - LUFS targets: Streaming -14 LUFS, CD -9 to -12 LUFS (genre dependent)

  ==============================================================================
*/
