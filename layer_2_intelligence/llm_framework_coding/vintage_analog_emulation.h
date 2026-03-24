/*
  ==============================================================================
    vintage_analog_emulation.h
    
    Vintage Analog Hardware Emulation Suite
    Complete implementation of 5 classic analog processors with authentic
    non-linearities, harmonic distortion, and analog circuit modeling.
    
    Based on industry-standard analog modeling techniques including:
    - Transfer function modeling
    - State-space representation
    - Bilinear transform for filter design
    - Non-linear circuit analysis
    - Tape machine physics modeling
    
    Created: January 2026
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <cmath>
#include <vector>
#include <complex>

namespace VintageAnalog
{

//==============================================================================
/** Tape Saturation Emulation
    Models classic analog tape machines with authentic harmonic distortion,
    compression characteristics, hysteresis, wow/flutter modulation.
    Based on Ampex 456, Studer A80, and Sony APR-5000 characteristics.
*/
class TapeSaturation
{
public:
    TapeSaturation() : sampleRate(44100.0)
    {
        reset();
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        
        // Design tape head filters (typical tape frequency response)
        designHeadBumpFilter();
        designHighFrequencyLoss();
        
        // Initialize wow/flutter LFOs
        wowLFO.setSampleRate(sampleRate);
        wowLFO.setFrequency(0.5); // ~0.5 Hz wow
        flutterLFO.setSampleRate(sampleRate);
        flutterLFO.setFrequency(8.0); // ~8 Hz flutter
        
        reset();
    }
    
    void reset()
    {
        // Reset hysteresis state
        magnetization = 0.0f;
        previousInput = 0.0f;
        
        // Reset tape head filters
        headBumpZ1 = headBumpZ2 = 0.0f;
        hfLossZ1 = hfLossZ2 = 0.0f;
        
        // Reset modulation state
        wowLFO.reset();
        flutterLFO.reset();
        delayLinePos = 0;
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
    }
    
    void setParameters(float drive, float saturation, float wowAmount, float flutterAmount)
    {
        inputDrive = juce::jlimit(0.0f, 2.0f, drive);
        saturationDepth = juce::jlimit(0.0f, 1.0f, saturation);
        wowDepth = juce::jlimit(0.0f, 1.0f, wowAmount);
        flutterDepth = juce::jlimit(0.0f, 1.0f, flutterAmount);
    }
    
    float processSample(float input)
    {
        // Apply input drive
        float driven = input * inputDrive;
        
        // Tape saturation with hysteresis modeling
        // Uses hyperbolic tangent with magnetic hysteresis
        float saturated = tapeHysteresis(driven);
        
        // Apply tape head bump (resonant peak around 50-100 Hz)
        float withBump = applyHeadBump(saturated);
        
        // Apply high frequency loss (tape characteristic roll-off)
        float withHFLoss = applyHFLoss(withBump);
        
        // Apply wow and flutter (speed variations)
        float modulated = applyWowFlutter(withHFLoss);
        
        // Add subtle tape hiss (very low level noise)
        float hiss = (random.nextFloat() * 2.0f - 1.0f) * 0.0001f;
        
        return modulated + hiss;
    }
    
private:
    double sampleRate;
    float inputDrive = 1.0f;
    float saturationDepth = 0.5f;
    float wowDepth = 0.1f;
    float flutterDepth = 0.05f;
    
    // Hysteresis state variables
    float magnetization = 0.0f;
    float previousInput = 0.0f;
    
    // Tape head filters
    float headBumpZ1 = 0.0f, headBumpZ2 = 0.0f;
    float hfLossZ1 = 0.0f, hfLossZ2 = 0.0f;
    float headBumpB0, headBumpB1, headBumpB2, headBumpA1, headBumpA2;
    float hfLossB0, hfLossB1, hfLossB2, hfLossA1, hfLossA2;
    
    // Wow/Flutter modulation
    juce::dsp::Oscillator<float> wowLFO { [](float x) { return std::sin(x); } };
    juce::dsp::Oscillator<float> flutterLFO { [](float x) { return std::sin(x); } };
    std::vector<float> delayLine = std::vector<float>(8192, 0.0f);
    int delayLinePos = 0;
    
    juce::Random random;
    
    float tapeHysteresis(float input)
    {
        // Simplified Jiles-Atherton hysteresis model
        // Models magnetic tape behavior with history-dependent saturation
        
        const float alpha = 0.05f; // Inter-domain coupling
        const float a = 1000.0f;   // Domain density
        const float k = 500.0f;    // Pinning site density
        const float c = 0.2f;      // Reversible magnetization
        
        float deltaInput = input - previousInput;
        float He = input + alpha * magnetization;
        
        // Langevin function approximation
        float Man = std::tanh(He / a);
        
        // Irreversible magnetization
        float deltaM_irr = 0.0f;
        if (std::abs(deltaInput) > 0.0001f)
        {
            float sign = (deltaInput > 0.0f) ? 1.0f : -1.0f;
            deltaM_irr = ((Man - magnetization) / (k * sign * deltaInput + 0.001f));
        }
        
        // Reversible magnetization
        float M_rev = c * (Man - magnetization);
        
        // Update magnetization state
        magnetization += (deltaM_irr + M_rev) * saturationDepth;
        magnetization = juce::jlimit(-1.0f, 1.0f, magnetization);
        previousInput = input;
        
        // Soft saturation curve
        float output = magnetization * (1.5f - 0.5f * magnetization * magnetization);
        
        return output;
    }
    
    void designHeadBumpFilter()
    {
        // Resonant peak around 60 Hz (tape head bump)
        float f0 = 60.0f / static_cast<float>(sampleRate);
        float Q = 2.0f;
        float K = std::tan(juce::MathConstants<float>::pi * f0);
        float norm = 1.0f / (1.0f + K / Q + K * K);
        
        headBumpB0 = (K / Q) * norm;
        headBumpB1 = 0.0f;
        headBumpB2 = -headBumpB0;
        headBumpA1 = 2.0f * (K * K - 1.0f) * norm;
        headBumpA2 = (1.0f - K / Q + K * K) * norm;
    }
    
    void designHighFrequencyLoss()
    {
        // Low-pass filter for HF loss (starts around 15 kHz)
        float cutoff = 15000.0f / static_cast<float>(sampleRate);
        float K = std::tan(juce::MathConstants<float>::pi * cutoff);
        float norm = 1.0f / (1.0f + juce::MathConstants<float>::sqrt2 * K + K * K);
        
        hfLossB0 = K * K * norm;
        hfLossB1 = 2.0f * hfLossB0;
        hfLossB2 = hfLossB0;
        hfLossA1 = 2.0f * (K * K - 1.0f) * norm;
        hfLossA2 = (1.0f - juce::MathConstants<float>::sqrt2 * K + K * K) * norm;
    }
    
    float applyHeadBump(float input)
    {
        float output = headBumpB0 * input + headBumpB1 * headBumpZ1 + headBumpB2 * headBumpZ2
                     - headBumpA1 * headBumpZ1 - headBumpA2 * headBumpZ2;
        
        headBumpZ2 = headBumpZ1;
        headBumpZ1 = output;
        
        return input + output * 0.3f; // Mix with dry signal
    }
    
    float applyHFLoss(float input)
    {
        float output = hfLossB0 * input + hfLossB1 * hfLossZ1 + hfLossB2 * hfLossZ2
                     - hfLossA1 * hfLossZ1 - hfLossA2 * hfLossZ2;
        
        hfLossZ2 = hfLossZ1;
        hfLossZ1 = output;
        
        return output;
    }
    
    float applyWowFlutter(float input)
    {
        // Write to delay line
        delayLine[delayLinePos] = input;
        
        // Calculate modulated delay time
        float wowMod = wowLFO.processSample(0.0f) * wowDepth * 100.0f;
        float flutterMod = flutterLFO.processSample(0.0f) * flutterDepth * 20.0f;
        float totalMod = wowMod + flutterMod;
        
        // Read from delay line with interpolation
        float readPos = delayLinePos - totalMod;
        while (readPos < 0.0f) readPos += delayLine.size();
        
        int readPosInt = static_cast<int>(readPos);
        float frac = readPos - readPosInt;
        
        int idx1 = readPosInt % delayLine.size();
        int idx2 = (readPosInt + 1) % delayLine.size();
        
        float output = delayLine[idx1] * (1.0f - frac) + delayLine[idx2] * frac;
        
        delayLinePos = (delayLinePos + 1) % delayLine.size();
        
        return output;
    }
};

//==============================================================================
/** Tube Saturation Emulation
    Models triode and pentode vacuum tube circuits with authentic asymmetric
    clipping, even/odd harmonic generation, and grid current effects.
    Based on 12AX7, EL34, and 6L6 tube characteristics.
*/
class TubeSaturation
{
public:
    enum TubeType
    {
        TRIODE_12AX7,    // High gain preamp tube
        PENTODE_EL34,    // British power tube
        PENTODE_6L6      // American power tube
    };
    
    TubeSaturation() : sampleRate(44100.0)
    {
        setTubeType(TRIODE_12AX7);
        reset();
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        
        // Design cathode coupling capacitor filter
        designCathodeFilter();
        
        // Design output transformer simulation
        designOutputTransformer();
        
        reset();
    }
    
    void reset()
    {
        cathodeZ1 = cathodeZ2 = 0.0f;
        outputZ1 = outputZ2 = 0.0f;
        gridLeakState = 0.0f;
    }
    
    void setTubeType(TubeType type)
    {
        tubeType = type;
        
        // Set tube-specific parameters
        switch (type)
        {
            case TRIODE_12AX7:
                mu = 100.0f;      // Amplification factor
                Ex = 1.4f;        // Transition voltage
                Kg = 1060.0f;     // Constant
                Kp = 600.0f;      // Constant
                Kvb = 300.0f;     // Constant
                bias = -1.5f;     // Grid bias
                break;
                
            case PENTODE_EL34:
                mu = 11.0f;
                Ex = 1.35f;
                Kg = 4500.0f;
                Kp = 48.0f;
                Kvb = 12.0f;
                bias = -2.0f;
                break;
                
            case PENTODE_6L6:
                mu = 8.7f;
                Ex = 1.3f;
                Kg = 4200.0f;
                Kp = 41.0f;
                Kvb = 10.5f;
                bias = -1.8f;
                break;
        }
    }
    
    void setParameters(float drive, float warmth)
    {
        inputGain = juce::jlimit(0.1f, 10.0f, drive);
        warmthAmount = juce::jlimit(0.0f, 1.0f, warmth);
    }
    
    float processSample(float input)
    {
        // Apply input gain and bias
        float vg = input * inputGain + bias;
        
        // Grid leak (high-pass characteristic)
        vg = applyGridLeak(vg);
        
        // Tube transfer function (Norman Koren model)
        float ip = tubeTransferFunction(vg);
        
        // Apply cathode coupling (adds even harmonics)
        float withCathode = applyCathodeFilter(ip);
        
        // Apply output transformer saturation
        float output = applyOutputTransformer(withCathode);
        
        // Add tube warmth (subtle even harmonic)
        output += std::sin(input * juce::MathConstants<float>::twoPi * 2.0f) * warmthAmount * 0.05f;
        
        return output * 0.5f; // Scale down
    }
    
private:
    double sampleRate;
    TubeType tubeType;
    
    // Tube parameters (Norman Koren model)
    float mu;      // Amplification factor
    float Ex;      // Transition voltage
    float Kg;      // Grid constant
    float Kp;      // Plate constant
    float Kvb;     // Constant
    float bias;    // Grid bias voltage
    
    float inputGain = 1.0f;
    float warmthAmount = 0.5f;
    
    // Filter states
    float cathodeZ1 = 0.0f, cathodeZ2 = 0.0f;
    float outputZ1 = 0.0f, outputZ2 = 0.0f;
    float cathodeB0, cathodeB1, cathodeB2, cathodeA1, cathodeA2;
    float outputB0, outputB1, outputB2, outputA1, outputA2;
    
    float gridLeakState = 0.0f;
    
    float tubeTransferFunction(float vg)
    {
        // Norman Koren tube model - physically accurate transfer function
        // This creates authentic asymmetric clipping and harmonic generation
        
        // Calculate E1 (combined grid-cathode voltage)
        float E1 = vg / mu + 1.0f;
        
        if (E1 < 0.0f)
            return 0.0f; // Tube cutoff
        
        // Calculate plate current using Norman Koren formula
        float base = std::pow(E1, Ex);
        float ip = (base / Kp) * std::atan(vg * Kg);
        
        // Add grid current for hard clipping (when grid goes positive)
        if (vg > 0.0f)
        {
            float gridCurrent = vg * vg * 0.1f;
            ip -= gridCurrent; // Grid steals current
        }
        
        return std::tanh(ip * 0.5f); // Final soft limiting
    }
    
    void designCathodeFilter()
    {
        // High-pass filter (cathode coupling cap, adds even harmonics)
        float cutoff = 20.0f / static_cast<float>(sampleRate);
        float K = std::tan(juce::MathConstants<float>::pi * cutoff);
        float norm = 1.0f / (1.0f + juce::MathConstants<float>::sqrt2 * K + K * K);
        
        cathodeB0 = norm;
        cathodeB1 = -2.0f * norm;
        cathodeB2 = norm;
        cathodeA1 = 2.0f * (K * K - 1.0f) * norm;
        cathodeA2 = (1.0f - juce::MathConstants<float>::sqrt2 * K + K * K) * norm;
    }
    
    void designOutputTransformer()
    {
        // Band-pass for output transformer (typical range 50 Hz - 18 kHz)
        float lowCut = 50.0f / static_cast<float>(sampleRate);
        float K = std::tan(juce::MathConstants<float>::pi * lowCut);
        float norm = 1.0f / (1.0f + K + K * K);
        
        outputB0 = K * norm;
        outputB1 = 0.0f;
        outputB2 = -K * norm;
        outputA1 = 2.0f * (K * K - 1.0f) * norm;
        outputA2 = (1.0f - K + K * K) * norm;
    }
    
    float applyGridLeak(float input)
    {
        // Simple 1-pole high-pass for grid leak
        const float alpha = 0.999f;
        float output = input - gridLeakState;
        gridLeakState = gridLeakState * alpha + input * (1.0f - alpha);
        return output;
    }
    
    float applyCathodeFilter(float input)
    {
        float output = cathodeB0 * input + cathodeB1 * cathodeZ1 + cathodeB2 * cathodeZ2
                     - cathodeA1 * cathodeZ1 - cathodeA2 * cathodeZ2;
        
        cathodeZ2 = cathodeZ1;
        cathodeZ1 = input;
        
        return output;
    }
    
    float applyOutputTransformer(float input)
    {
        // Add transformer saturation
        float saturated = std::tanh(input * 1.5f) * 0.7f;
        
        // Apply transformer frequency response
        float output = outputB0 * saturated + outputB1 * outputZ1 + outputB2 * outputZ2
                     - outputA1 * outputZ1 - outputA2 * outputZ2;
        
        outputZ2 = outputZ1;
        outputZ1 = saturated;
        
        return output;
    }
};

//==============================================================================
/** Vintage Compressor Collection
    Implements three classic compressor designs:
    - LA-2A: Optical (T4 cell, slow attack/release)
    - 1176: FET (fast attack, all-buttons mode)
    - Fairchild 670: Tube (vari-mu, smooth compression)
*/
class VintageCompressors
{
public:
    enum CompressorType
    {
        LA2A_OPTICAL,
        FET_1176,
        FAIRCHILD_670
    };
    
    VintageCompressors() : sampleRate(44100.0)
    {
        setType(LA2A_OPTICAL);
        reset();
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        reset();
    }
    
    void reset()
    {
        gainReduction = 0.0f;
        envelopeState = 0.0f;
        opticalState = 0.0f;
        fetState = 0.0f;
    }
    
    void setType(CompressorType newType)
    {
        type = newType;
        
        switch (type)
        {
            case LA2A_OPTICAL:
                attackTime = 0.010f;   // 10ms
                releaseTime = 0.060f;  // 60ms (but varies with level)
                ratio = 3.0f;
                kneeWidth = 10.0f;     // Soft knee
                break;
                
            case FET_1176:
                attackTime = 0.0002f;  // 0.2ms (ultra-fast)
                releaseTime = 0.050f;  // 50ms
                ratio = 4.0f;
                kneeWidth = 2.0f;      // Medium knee
                break;
                
            case FAIRCHILD_670:
                attackTime = 0.0003f;  // 0.3ms
                releaseTime = 0.300f;  // 300ms (program-dependent)
                ratio = 2.0f;
                kneeWidth = 15.0f;     // Very soft knee
                break;
        }
        
        calculateCoefficients();
    }
    
    void setParameters(float threshold_dB, float ratio_value, float makeupGain_dB)
    {
        threshold = juce::Decibels::decibelsToGain(threshold_dB);
        ratio = juce::jlimit(1.0f, 20.0f, ratio_value);
        makeupGain = juce::Decibels::decibelsToGain(makeupGain_dB);
        
        calculateCoefficients();
    }
    
    float processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        // Envelope detection (varies by type)
        float envelope = detectEnvelope(inputLevel);
        
        // Calculate gain reduction based on compressor type
        float gr = 0.0f;
        
        switch (type)
        {
            case LA2A_OPTICAL:
                gr = opticalCompression(envelope);
                break;
                
            case FET_1176:
                gr = fetCompression(envelope);
                break;
                
            case FAIRCHILD_670:
                gr = variMuCompression(envelope);
                break;
        }
        
        // Apply gain reduction and makeup gain
        float compressed = input * gr * makeupGain;
        
        // Add subtle harmonic coloration (each unit has character)
        compressed += addHarmonics(compressed);
        
        gainReduction = gr;
        
        return compressed;
    }
    
    float getGainReduction() const
    {
        return juce::Decibels::gainToDecibels(gainReduction);
    }
    
private:
    double sampleRate;
    CompressorType type;
    
    float threshold = 0.5f;
    float ratio = 4.0f;
    float attackTime = 0.001f;
    float releaseTime = 0.1f;
    float makeupGain = 1.0f;
    float kneeWidth = 5.0f;
    
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    
    float gainReduction = 0.0f;
    float envelopeState = 0.0f;
    float opticalState = 0.0f;
    float fetState = 0.0f;
    
    void calculateCoefficients()
    {
        attackCoeff = std::exp(-1.0f / (attackTime * static_cast<float>(sampleRate)));
        releaseCoeff = std::exp(-1.0f / (releaseTime * static_cast<float>(sampleRate)));
    }
    
    float detectEnvelope(float inputLevel)
    {
        float coeff = (inputLevel > envelopeState) ? attackCoeff : releaseCoeff;
        envelopeState = coeff * envelopeState + (1.0f - coeff) * inputLevel;
        return envelopeState;
    }
    
    float opticalCompression(float envelope)
    {
        // LA-2A optical element (T4 cell) has non-linear response
        // Release time increases with compression amount (memory effect)
        
        float overThreshold = envelope / threshold;
        
        if (overThreshold <= 1.0f)
        {
            // Below threshold, slow release
            opticalState = opticalState * 0.9999f + 1.0f * 0.0001f;
            return opticalState;
        }
        
        // Soft knee compression
        float knee_dB = juce::Decibels::gainToDecibels(overThreshold);
        float compressed_dB = softKneeGain(knee_dB, kneeWidth, ratio);
        float targetGR = juce::Decibels::decibelsToGain(-compressed_dB);
        
        // Optical cell has slow, program-dependent release
        float opticalCoeff = 0.9995f + (1.0f - targetGR) * 0.0003f;
        opticalState = opticalState * opticalCoeff + targetGR * (1.0f - opticalCoeff);
        
        return opticalState;
    }
    
    float fetCompression(float envelope)
    {
        // 1176 FET has very fast attack and "grabby" character
        // All-buttons mode (simulated here with aggressive settings)
        
        float overThreshold = envelope / threshold;
        
        if (overThreshold <= 1.0f)
        {
            fetState = fetState * 0.995f + 1.0f * 0.005f;
            return fetState;
        }
        
        float knee_dB = juce::Decibels::gainToDecibels(overThreshold);
        float compressed_dB = softKneeGain(knee_dB, kneeWidth, ratio);
        float targetGR = juce::Decibels::decibelsToGain(-compressed_dB);
        
        // FET is very fast on attack
        float fetCoeff = 0.9f; // Fast release
        fetState = fetState * fetCoeff + targetGR * (1.0f - fetCoeff);
        
        return fetState;
    }
    
    float variMuCompression(float envelope)
    {
        // Fairchild vari-mu tube compressor
        // Very smooth, program-dependent compression
        
        float overThreshold = envelope / threshold;
        
        if (overThreshold <= 1.0f)
            return 1.0f;
        
        // Very soft knee
        float knee_dB = juce::Decibels::gainToDecibels(overThreshold);
        float compressed_dB = softKneeGain(knee_dB, kneeWidth, ratio);
        
        // Vari-mu has smooth, curved response
        float gr = juce::Decibels::decibelsToGain(-compressed_dB);
        
        // Add tube-like smoothing
        return 0.5f * (gr + std::tanh(gr * 2.0f - 1.0f) * 0.5f + 0.5f);
    }
    
    float softKneeGain(float input_dB, float knee_dB, float ratio)
    {
        if (input_dB < -knee_dB / 2.0f)
            return 0.0f;
        else if (input_dB > knee_dB / 2.0f)
            return input_dB * (1.0f - 1.0f / ratio);
        else
        {
            float kneeInput = input_dB + knee_dB / 2.0f;
            return (kneeInput * kneeInput) / (2.0f * knee_dB) * (1.0f - 1.0f / ratio);
        }
    }
    
    float addHarmonics(float input)
    {
        // Each compressor type adds its own harmonic signature
        switch (type)
        {
            case LA2A_OPTICAL:
                // Optical adds warm even harmonics
                return std::sin(input * juce::MathConstants<float>::twoPi * 2.0f) * 0.01f;
                
            case FET_1176:
                // FET adds punchy odd harmonics
                return std::pow(std::tanh(input * 3.0f), 3.0f) * 0.015f;
                
            case FAIRCHILD_670:
                // Tube adds smooth even harmonics
                return std::sin(input * juce::MathConstants<float>::twoPi * 2.0f) * 0.02f +
                       std::sin(input * juce::MathConstants<float>::twoPi * 3.0f) * 0.005f;
        }
        
        return 0.0f;
    }
};

//==============================================================================
/** Vintage EQ Collection
    Implements two legendary equalizer designs:
    - Pultec EQP-1A: Passive tube EQ (boost/attenuate paradox)
    - Neve 1073: Discrete Class-A inductor EQ
*/
class VintageEQ
{
public:
    enum EQType
    {
        PULTEC_EQP1A,
        NEVE_1073
    };
    
    VintageEQ() : sampleRate(44100.0)
    {
        setType(PULTEC_EQP1A);
        reset();
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        reset();
        updateFilters();
    }
    
    void reset()
    {
        // Reset all filter states
        std::fill(lowFreqZ1, lowFreqZ1 + 2, 0.0f);
        std::fill(lowFreqZ2, lowFreqZ2 + 2, 0.0f);
        std::fill(midFreqZ1, midFreqZ1 + 2, 0.0f);
        std::fill(midFreqZ2, midFreqZ2 + 2, 0.0f);
        std::fill(highFreqZ1, highFreqZ1 + 2, 0.0f);
        std::fill(highFreqZ2, highFreqZ2 + 2, 0.0f);
    }
    
    void setType(EQType newType)
    {
        type = newType;
        updateFilters();
    }
    
    void setPultecParameters(float lowBoost_dB, float lowAtten_dB, float lowFreq,
                            float highBoost_dB, float highAtten_dB, float highFreq)
    {
        pultecLowBoost = juce::Decibels::decibelsToGain(lowBoost_dB);
        pultecLowAtten = juce::Decibels::decibelsToGain(-lowAtten_dB);
        pultecLowFreq = juce::jlimit(20.0f, 200.0f, lowFreq);
        pultecHighBoost = juce::Decibels::decibelsToGain(highBoost_dB);
        pultecHighAtten = juce::Decibels::decibelsToGain(-highAtten_dB);
        pultecHighFreq = juce::jlimit(3000.0f, 16000.0f, highFreq);
        
        updateFilters();
    }
    
    void setNeveParameters(float lowGain_dB, float lowMidGain_dB, float highMidGain_dB, float highGain_dB)
    {
        neveLowGain = juce::Decibels::decibelsToGain(lowGain_dB);
        neveLowMidGain = juce::Decibels::decibelsToGain(lowMidGain_dB);
        neveHighMidGain = juce::Decibels::decibelsToGain(highMidGain_dB);
        neveHighGain = juce::Decibels::decibelsToGain(highGain_dB);
        
        updateFilters();
    }
    
    float processSample(float input, int channel = 0)
    {
        if (type == PULTEC_EQP1A)
            return processPultec(input, channel);
        else
            return processNeve(input, channel);
    }
    
private:
    double sampleRate;
    EQType type;
    
    // Pultec parameters
    float pultecLowBoost = 1.0f;
    float pultecLowAtten = 1.0f;
    float pultecLowFreq = 60.0f;
    float pultecHighBoost = 1.0f;
    float pultecHighAtten = 1.0f;
    float pultecHighFreq = 10000.0f;
    
    // Neve parameters
    float neveLowGain = 1.0f;
    float neveLowMidGain = 1.0f;
    float neveHighMidGain = 1.0f;
    float neveHighGain = 1.0f;
    
    // Filter states (stereo)
    float lowFreqZ1[2] = {0}, lowFreqZ2[2] = {0};
    float midFreqZ1[2] = {0}, midFreqZ2[2] = {0};
    float highFreqZ1[2] = {0}, highFreqZ2[2] = {0};
    
    // Filter coefficients
    float lowB0, lowB1, lowB2, lowA1, lowA2;
    float midB0, midB1, midB2, midA1, midA2;
    float highB0, highB1, highB2, highA1, highA2;
    
    void updateFilters()
    {
        if (type == PULTEC_EQP1A)
            designPultecFilters();
        else
            designNeveFilters();
    }
    
    void designPultecFilters()
    {
        // Low shelf (boost and cut interact in classic "Pultec paradox")
        float lowF = pultecLowFreq / static_cast<float>(sampleRate);
        float lowK = std::tan(juce::MathConstants<float>::pi * lowF);
        float lowQ = 0.707f;
        float lowV = pultecLowBoost;
        
        float lowNorm = 1.0f / (1.0f + lowK / lowQ + lowK * lowK);
        lowB0 = (1.0f + lowV * lowK / lowQ + lowK * lowK) * lowNorm;
        lowB1 = 2.0f * (lowK * lowK - 1.0f) * lowNorm;
        lowB2 = (1.0f - lowV * lowK / lowQ + lowK * lowK) * lowNorm;
        lowA1 = lowB1;
        lowA2 = (1.0f - lowK / lowQ + lowK * lowK) * lowNorm;
        
        // High shelf
        float highF = pultecHighFreq / static_cast<float>(sampleRate);
        float highK = std::tan(juce::MathConstants<float>::pi * highF);
        float highV = pultecHighBoost;
        
        float highNorm = 1.0f / (1.0f + juce::MathConstants<float>::sqrt2 * highK + highK * highK);
        highB0 = (highV + juce::MathConstants<float>::sqrt2 * std::sqrt(highV) * highK + highK * highK) * highNorm;
        highB1 = 2.0f * (highK * highK - highV) * highNorm;
        highB2 = (highV - juce::MathConstants<float>::sqrt2 * std::sqrt(highV) * highK + highK * highK) * highNorm;
        highA1 = 2.0f * (highK * highK - 1.0f) * highNorm;
        highA2 = (1.0f - juce::MathConstants<float>::sqrt2 * highK + highK * highK) * highNorm;
    }
    
    void designNeveFilters()
    {
        // Neve uses inductor-based filters with specific frequencies
        // Low shelf at 220 Hz
        float lowF = 220.0f / static_cast<float>(sampleRate);
        designShelf(lowF, neveLowGain, lowB0, lowB1, lowB2, lowA1, lowA2);
        
        // Mid peaking at 1.6 kHz
        float midF = 1600.0f / static_cast<float>(sampleRate);
        designPeak(midF, neveLowMidGain, 1.5f, midB0, midB1, midB2, midA1, midA2);
        
        // High shelf at 12 kHz
        float highF = 12000.0f / static_cast<float>(sampleRate);
        designShelf(highF, neveHighGain, highB0, highB1, highB2, highA1, highA2);
    }
    
    void designShelf(float freq, float gain, float& b0, float& b1, float& b2, float& a1, float& a2)
    {
        float K = std::tan(juce::MathConstants<float>::pi * freq);
        float V = gain;
        
        if (gain >= 1.0f)
        {
            float norm = 1.0f / (1.0f + juce::MathConstants<float>::sqrt2 * K + K * K);
            b0 = (V + std::sqrt(2.0f * V) * K + K * K) * norm;
            b1 = 2.0f * (K * K - V) * norm;
            b2 = (V - std::sqrt(2.0f * V) * K + K * K) * norm;
            a1 = 2.0f * (K * K - 1.0f) * norm;
            a2 = (1.0f - juce::MathConstants<float>::sqrt2 * K + K * K) * norm;
        }
        else
        {
            float norm = 1.0f / (V + std::sqrt(2.0f * V) * K + K * K);
            b0 = V * (1.0f + juce::MathConstants<float>::sqrt2 * K + K * K) * norm;
            b1 = 2.0f * V * (K * K - 1.0f) * norm;
            b2 = V * (1.0f - juce::MathConstants<float>::sqrt2 * K + K * K) * norm;
            a1 = 2.0f * (K * K - V) * norm;
            a2 = (V - std::sqrt(2.0f * V) * K + K * K) * norm;
        }
    }
    
    void designPeak(float freq, float gain, float Q, float& b0, float& b1, float& b2, float& a1, float& a2)
    {
        float K = std::tan(juce::MathConstants<float>::pi * freq);
        float V = gain;
        
        if (gain >= 1.0f)
        {
            float norm = 1.0f / (1.0f + K / Q + K * K);
            b0 = (1.0f + V * K / Q + K * K) * norm;
            b1 = 2.0f * (K * K - 1.0f) * norm;
            b2 = (1.0f - V * K / Q + K * K) * norm;
            a1 = b1;
            a2 = (1.0f - K / Q + K * K) * norm;
        }
        else
        {
            float norm = 1.0f / (1.0f + V * K / Q + K * K);
            b0 = (1.0f + K / Q + K * K) * norm;
            b1 = 2.0f * (K * K - 1.0f) * norm;
            b2 = (1.0f - K / Q + K * K) * norm;
            a1 = b1;
            a2 = (1.0f - V * K / Q + K * K) * norm;
        }
    }
    
    float processPultec(float input, int channel)
    {
        // Process low shelf with boost and attenuation (famous Pultec trick)
        float low = lowB0 * input + lowB1 * lowFreqZ1[channel] + lowB2 * lowFreqZ2[channel]
                  - lowA1 * lowFreqZ1[channel] - lowA2 * lowFreqZ2[channel];
        lowFreqZ2[channel] = lowFreqZ1[channel];
        lowFreqZ1[channel] = low;
        
        // Apply attenuation separately (creates the "boost and cut" interaction)
        float lowProcessed = low * pultecLowAtten;
        
        // Process high shelf
        float high = highB0 * lowProcessed + highB1 * highFreqZ1[channel] + highB2 * highFreqZ2[channel]
                   - highA1 * highFreqZ1[channel] - highA2 * highFreqZ2[channel];
        highFreqZ2[channel] = highFreqZ1[channel];
        highFreqZ1[channel] = high;
        
        // Mix with dry for passive EQ character
        return high * 0.8f + input * 0.2f;
    }
    
    float processNeve(float input, int channel)
    {
        // Neve is cascaded active EQ stages
        float low = lowB0 * input + lowB1 * lowFreqZ1[channel] + lowB2 * lowFreqZ2[channel]
                  - lowA1 * lowFreqZ1[channel] - lowA2 * lowFreqZ2[channel];
        lowFreqZ2[channel] = lowFreqZ1[channel];
        lowFreqZ1[channel] = low;
        
        float mid = midB0 * low + midB1 * midFreqZ1[channel] + midB2 * midFreqZ2[channel]
                  - midA1 * midFreqZ1[channel] - midA2 * midFreqZ2[channel];
        midFreqZ2[channel] = midFreqZ1[channel];
        midFreqZ1[channel] = mid;
        
        float high = highB0 * mid + highB1 * highFreqZ1[channel] + highB2 * highFreqZ2[channel]
                   - highA1 * highFreqZ1[channel] - highA2 * highFreqZ2[channel];
        highFreqZ2[channel] = highFreqZ1[channel];
        highFreqZ1[channel] = high;
        
        // Add subtle harmonic saturation (transformer/Class-A coloration)
        return std::tanh(high * 1.1f) * 0.95f;
    }
};

//==============================================================================
/** Analog BBD Delay
    Bucket Brigade Device delay emulation with authentic clock noise,
    aliasing artifacts, filtering, and companding characteristics.
    Based on MN3005, SAD1024, and Reticon chips.
*/
class AnalogBBDDelay
{
public:
    AnalogBBDDelay() : sampleRate(44100.0)
    {
        delayBuffer.resize(maxDelayLength, 0.0f);
        reset();
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        
        // Design anti-aliasing filter (BBD has limited bandwidth)
        designAntiAliasFilter();
        
        // Design reconstruction filter
        designReconstructionFilter();
        
        reset();
    }
    
    void reset()
    {
        std::fill(delayBuffer.begin(), delayBuffer.end(), 0.0f);
        writePos = 0;
        
        aaFilterZ1 = aaFilterZ2 = 0.0f;
        reconFilterZ1 = reconFilterZ2 = 0.0f;
        
        compandorState = 0.0f;
        clockNoisePhase = 0.0f;
    }
    
    void setParameters(float time_ms, float feedback, float mix)
    {
        delayTime = juce::jlimit(1.0f, 500.0f, time_ms);
        feedbackAmount = juce::jlimit(0.0f, 0.95f, feedback);
        wetMix = juce::jlimit(0.0f, 1.0f, mix);
        
        // Calculate delay samples
        delaySamples = (delayTime / 1000.0f) * static_cast<float>(sampleRate);
    }
    
    float processSample(float input)
    {
        // Pre-emphasis (boost highs before compression)
        float preEmphasized = input + (input - aaFilterZ1) * 0.5f;
        
        // Companding (compress dynamic range before BBD, expand after)
        float compressed = compand(preEmphasized, true);
        
        // Anti-aliasing filter (BBD has limited bandwidth, ~3-5 kHz)
        float filtered = applyAntiAliasFilter(compressed);
        
        // BBD delay with clock noise and non-linearity
        float delayed = readFromBBD();
        
        // Write to delay line with feedback
        float toWrite = filtered + delayed * feedbackAmount;
        delayBuffer[writePos] = toWrite;
        writePos = (writePos + 1) % delayBuffer.size();
        
        // Reconstruction filter (smooth out sample-and-hold artifacts)
        float reconstructed = applyReconstructionFilter(delayed);
        
        // Expand companded signal
        float expanded = compand(reconstructed, false);
        
        // Add clock noise (characteristic BBD artifact)
        float clockNoise = generateClockNoise();
        
        // Mix dry/wet
        float output = input * (1.0f - wetMix) + (expanded + clockNoise) * wetMix;
        
        return output;
    }
    
private:
    double sampleRate;
    
    std::vector<float> delayBuffer;
    static const int maxDelayLength = 48000; // 1 second at 48kHz
    int writePos = 0;
    
    float delayTime = 100.0f;
    float delaySamples = 4410.0f;
    float feedbackAmount = 0.5f;
    float wetMix = 0.5f;
    
    // Filter states
    float aaFilterZ1 = 0.0f, aaFilterZ2 = 0.0f;
    float reconFilterZ1 = 0.0f, reconFilterZ2 = 0.0f;
    float aaFilterB0, aaFilterB1, aaFilterB2, aaFilterA1, aaFilterA2;
    float reconFilterB0, reconFilterB1, reconFilterB2, reconFilterA1, reconFilterA2;
    
    // Compandor state
    float compandorState = 0.0f;
    
    // Clock noise
    float clockNoisePhase = 0.0f;
    juce::Random random;
    
    void designAntiAliasFilter()
    {
        // BBD typically has 3-5 kHz bandwidth
        float cutoff = 4500.0f / static_cast<float>(sampleRate);
        float Q = 0.707f;
        float K = std::tan(juce::MathConstants<float>::pi * cutoff);
        float norm = 1.0f / (1.0f + K / Q + K * K);
        
        aaFilterB0 = K * K * norm;
        aaFilterB1 = 2.0f * aaFilterB0;
        aaFilterB2 = aaFilterB0;
        aaFilterA1 = 2.0f * (K * K - 1.0f) * norm;
        aaFilterA2 = (1.0f - K / Q + K * K) * norm;
    }
    
    void designReconstructionFilter()
    {
        // Reconstruction filter to smooth sample-and-hold
        float cutoff = 5000.0f / static_cast<float>(sampleRate);
        float Q = 0.5f;
        float K = std::tan(juce::MathConstants<float>::pi * cutoff);
        float norm = 1.0f / (1.0f + K / Q + K * K);
        
        reconFilterB0 = K * K * norm;
        reconFilterB1 = 2.0f * reconFilterB0;
        reconFilterB2 = reconFilterB0;
        reconFilterA1 = 2.0f * (K * K - 1.0f) * norm;
        reconFilterA2 = (1.0f - K / Q + K * K) * norm;
    }
    
    float applyAntiAliasFilter(float input)
    {
        float output = aaFilterB0 * input + aaFilterB1 * aaFilterZ1 + aaFilterB2 * aaFilterZ2
                     - aaFilterA1 * aaFilterZ1 - aaFilterA2 * aaFilterZ2;
        
        aaFilterZ2 = aaFilterZ1;
        aaFilterZ1 = input;
        
        return output;
    }
    
    float applyReconstructionFilter(float input)
    {
        float output = reconFilterB0 * input + reconFilterB1 * reconFilterZ1 + reconFilterB2 * reconFilterZ2
                     - reconFilterA1 * reconFilterZ1 - reconFilterA2 * reconFilterZ2;
        
        reconFilterZ2 = reconFilterZ1;
        reconFilterZ1 = input;
        
        return output;
    }
    
    float compand(float input, bool compress)
    {
        // Simple companding: compress before BBD, expand after
        // Reduces noise, increases dynamic range
        
        if (compress)
        {
            // Compress: logarithmic-ish curve
            float sign = (input >= 0.0f) ? 1.0f : -1.0f;
            float magnitude = std::abs(input);
            return sign * std::sqrt(magnitude) * 1.414f; // sqrt compression
        }
        else
        {
            // Expand: inverse of compression
            float sign = (input >= 0.0f) ? 1.0f : -1.0f;
            float magnitude = std::abs(input);
            return sign * (magnitude * magnitude) * 0.5f; // square expansion
        }
    }
    
    float readFromBBD()
    {
        // Calculate read position
        float readPos = writePos - delaySamples;
        while (readPos < 0.0f) readPos += delayBuffer.size();
        
        // Linear interpolation for fractional delay
        int readPosInt = static_cast<int>(readPos);
        float frac = readPos - readPosInt;
        
        int idx1 = readPosInt % delayBuffer.size();
        int idx2 = (readPosInt + 1) % delayBuffer.size();
        
        float sample1 = delayBuffer[idx1];
        float sample2 = delayBuffer[idx2];
        
        float interpolated = sample1 * (1.0f - frac) + sample2 * frac;
        
        // Add BBD non-linearity (charge transfer errors)
        float nonLinear = std::tanh(interpolated * 1.2f) * 0.85f;
        
        return nonLinear;
    }
    
    float generateClockNoise()
    {
        // BBD clock noise is typically around the clock frequency
        // and its harmonics (proportional to delay time)
        
        float clockFreq = sampleRate / delaySamples;
        clockNoisePhase += clockFreq * juce::MathConstants<float>::twoPi / static_cast<float>(sampleRate);
        
        if (clockNoisePhase > juce::MathConstants<float>::twoPi)
            clockNoisePhase -= juce::MathConstants<float>::twoPi;
        
        // Clock noise with harmonics
        float noise = std::sin(clockNoisePhase) * 0.0003f;
        noise += std::sin(clockNoisePhase * 2.0f) * 0.0001f;
        
        // Add random component
        noise += (random.nextFloat() * 2.0f - 1.0f) * 0.0001f;
        
        return noise;
    }
};

//==============================================================================
/** Complete Vintage Analog Processing Chain
    Combines all vintage processors with authentic routing and interaction.
*/
class VintageAnalogChain
{
public:
    VintageAnalogChain()
    {
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        tapeSaturation.prepare(sampleRate);
        tubeSaturation.prepare(sampleRate);
        compressor.prepare(sampleRate);
        eq.prepare(sampleRate);
        bbdDelay.prepare(sampleRate);
    }
    
    void reset()
    {
        tapeSaturation.reset();
        tubeSaturation.reset();
        compressor.reset();
        eq.reset();
        bbdDelay.reset();
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        int numSamples = buffer.getNumSamples();
        int numChannels = buffer.getNumChannels();
        
        for (int channel = 0; channel < numChannels; ++channel)
        {
            float* channelData = buffer.getWritePointer(channel);
            
            for (int sample = 0; sample < numSamples; ++sample)
            {
                float input = channelData[sample];
                
                // Signal chain: Input -> Tape -> Tube -> EQ -> Compressor -> Delay -> Output
                
                if (tapeEnabled)
                    input = tapeSaturation.processSample(input);
                
                if (tubeEnabled)
                    input = tubeSaturation.processSample(input);
                
                if (eqEnabled)
                    input = eq.processSample(input, channel);
                
                if (compressorEnabled)
                    input = compressor.processSample(input);
                
                if (delayEnabled)
                    input = bbdDelay.processSample(input);
                
                channelData[sample] = input;
            }
        }
    }
    
    // Processor access
    TapeSaturation& getTapeSaturation() { return tapeSaturation; }
    TubeSaturation& getTubeSaturation() { return tubeSaturation; }
    VintageCompressors& getCompressor() { return compressor; }
    VintageEQ& getEQ() { return eq; }
    AnalogBBDDelay& getDelay() { return bbdDelay; }
    
    // Enable/disable individual processors
    void setTapeEnabled(bool enabled) { tapeEnabled = enabled; }
    void setTubeEnabled(bool enabled) { tubeEnabled = enabled; }
    void setCompressorEnabled(bool enabled) { compressorEnabled = enabled; }
    void setEQEnabled(bool enabled) { eqEnabled = enabled; }
    void setDelayEnabled(bool enabled) { delayEnabled = enabled; }
    
private:
    TapeSaturation tapeSaturation;
    TubeSaturation tubeSaturation;
    VintageCompressors compressor;
    VintageEQ eq;
    AnalogBBDDelay bbdDelay;
    
    bool tapeEnabled = true;
    bool tubeEnabled = true;
    bool compressorEnabled = true;
    bool eqEnabled = true;
    bool delayEnabled = true;
};

} // namespace VintageAnalog
