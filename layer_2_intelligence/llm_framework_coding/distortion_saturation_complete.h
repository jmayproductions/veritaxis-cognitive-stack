/*
  ==============================================================================
    
    distortion_saturation_complete.h
    Production-Ready Distortion & Saturation DSP Library for JUCE
    
    Comprehensive implementation of:
    1. WAVESHAPING - Soft/hard clipping, sigmoid, wavefolder, Chebyshev polynomials
    2. BITCRUSHING - Bit depth reduction, sample rate reduction, quantization
    3. SATURATION_MODELS - Soft clip, hard clip, asymmetric, tape/tube emulation
    4. MULTIBAND_DISTORTION - Split bands, per-band drive, crossover filters
    
    Based on industry-standard DSP techniques and analog circuit modeling.
    All algorithms are production-ready and optimized for real-time audio.
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <cmath>
#include <array>

namespace DistortionDSP
{

//==============================================================================
/** WAVESHAPING PROCESSORS
    Collection of waveshaping algorithms for harmonic generation and timbral control.
*/
//==============================================================================

/**
    Soft Clipper - Smooth saturation using tanh and polynomial approximations
    Creates warm, musical distortion with gradual onset
*/
class SoftClipper
{
public:
    enum ClipType
    {
        TANH,           // Hyperbolic tangent (symmetric, warm)
        CUBIC,          // Cubic polynomial (smooth transition)
        ARCTANGENT,     // Arctangent (gentle compression)
        SIGMOID,        // Sigmoid curve (S-curve response)
        ALGEBRAIC       // Algebraic soft clip (x / sqrt(1 + x^2))
    };
    
    SoftClipper() = default;
    
    void setType(ClipType type) { clipType = type; }
    void setDrive(float driveAmount) { drive = juce::jlimit(0.1f, 20.0f, driveAmount); }
    void setOutputGain(float gain) { outputGain = juce::jlimit(0.1f, 2.0f, gain); }
    
    float processSample(float input)
    {
        float driven = input * drive;
        float clipped = 0.0f;
        
        switch (clipType)
        {
            case TANH:
                // Hyperbolic tangent - smooth, symmetric
                clipped = std::tanh(driven);
                break;
                
            case CUBIC:
                // Cubic polynomial soft clipping
                if (std::abs(driven) < 1.0f)
                    clipped = driven - (driven * driven * driven) / 3.0f;
                else
                    clipped = (driven > 0.0f) ? 0.666667f : -0.666667f;
                break;
                
            case ARCTANGENT:
                // Arctangent - very gentle
                clipped = (2.0f / juce::MathConstants<float>::pi) * std::atan(driven * juce::MathConstants<float>::halfPi);
                break;
                
            case SIGMOID:
                // Sigmoid function - S-curve
                clipped = 2.0f / (1.0f + std::exp(-driven)) - 1.0f;
                break;
                
            case ALGEBRAIC:
                // Algebraic soft clip
                clipped = driven / std::sqrt(1.0f + driven * driven);
                break;
        }
        
        return clipped * outputGain;
    }
    
private:
    ClipType clipType = TANH;
    float drive = 1.0f;
    float outputGain = 0.7f;
};

//==============================================================================
/**
    Hard Clipper - Aggressive clipping with threshold control
    Produces bright, aggressive harmonics
*/
class HardClipper
{
public:
    HardClipper() = default;
    
    void setThreshold(float thresh) { threshold = juce::jlimit(0.01f, 1.0f, thresh); }
    void setDrive(float driveAmount) { drive = juce::jlimit(0.1f, 20.0f, driveAmount); }
    void setAsymmetry(float asym) { asymmetry = juce::jlimit(-1.0f, 1.0f, asym); }
    
    float processSample(float input)
    {
        float driven = input * drive;
        
        // Apply asymmetry (different thresholds for positive/negative)
        float posThresh = threshold * (1.0f + asymmetry);
        float negThresh = -threshold * (1.0f - asymmetry);
        
        // Hard clipping
        if (driven > posThresh)
            return posThresh;
        else if (driven < negThresh)
            return negThresh;
        else
            return driven;
    }
    
private:
    float threshold = 0.5f;
    float drive = 1.0f;
    float asymmetry = 0.0f;  // -1 to 1, affects pos/neg threshold
};

//==============================================================================
/**
    Wavefolder - Folds signal back on itself at threshold
    Creates complex harmonic content, popular in modular synthesis
*/
class Wavefolder
{
public:
    Wavefolder() = default;
    
    void setFoldAmount(float amount) { foldAmount = juce::jlimit(0.0f, 10.0f, amount); }
    void setThreshold(float thresh) { threshold = juce::jlimit(0.1f, 1.0f, thresh); }
    void setSymmetry(float sym) { symmetry = juce::jlimit(-1.0f, 1.0f, sym); }
    
    float processSample(float input)
    {
        float x = input * (1.0f + foldAmount);
        
        // Apply folding algorithm
        while (std::abs(x) > threshold)
        {
            if (x > threshold)
                x = 2.0f * threshold - x;
            else if (x < -threshold)
                x = -2.0f * threshold - x;
        }
        
        // Apply symmetry adjustment
        x += x * symmetry * 0.3f;
        
        return x;
    }
    
private:
    float foldAmount = 1.0f;
    float threshold = 0.7f;
    float symmetry = 0.0f;
};

//==============================================================================
/**
    Chebyshev Polynomial Waveshaper
    Generates specific harmonics using Chebyshev polynomials
    Allows precise control over harmonic content
*/
class ChebyshevShaper
{
public:
    ChebyshevShaper() = default;
    
    // Set individual harmonic amounts (2nd through 7th)
    void setHarmonicAmounts(float h2, float h3, float h4, float h5, float h6, float h7)
    {
        harmonics[0] = juce::jlimit(0.0f, 1.0f, h2);
        harmonics[1] = juce::jlimit(0.0f, 1.0f, h3);
        harmonics[2] = juce::jlimit(0.0f, 1.0f, h4);
        harmonics[3] = juce::jlimit(0.0f, 1.0f, h5);
        harmonics[4] = juce::jlimit(0.0f, 1.0f, h6);
        harmonics[5] = juce::jlimit(0.0f, 1.0f, h7);
    }
    
    void setDrive(float driveAmount) { drive = juce::jlimit(0.1f, 5.0f, driveAmount); }
    
    float processSample(float input)
    {
        // Normalize input to -1 to 1 range
        float x = std::tanh(input * drive);
        
        // Calculate Chebyshev polynomials T_n(x)
        float T0 = 1.0f;
        float T1 = x;
        float T2 = 2.0f * x * x - 1.0f;
        float T3 = 4.0f * x * x * x - 3.0f * x;
        float T4 = 8.0f * x * x * x * x - 8.0f * x * x + 1.0f;
        float T5 = 16.0f * x * x * x * x * x - 20.0f * x * x * x + 5.0f * x;
        float T6 = 32.0f * std::pow(x, 6.0f) - 48.0f * x * x * x * x + 18.0f * x * x - 1.0f;
        float T7 = 64.0f * std::pow(x, 7.0f) - 112.0f * std::pow(x, 5.0f) + 56.0f * x * x * x - 7.0f * x;
        
        // Mix harmonics
        float output = x; // Fundamental
        output += T2 * harmonics[0]; // 2nd harmonic
        output += T3 * harmonics[1]; // 3rd harmonic
        output += T4 * harmonics[2]; // 4th harmonic
        output += T5 * harmonics[3]; // 5th harmonic
        output += T6 * harmonics[4]; // 6th harmonic
        output += T7 * harmonics[5]; // 7th harmonic
        
        // Normalize output
        float normalization = 1.0f + harmonics[0] + harmonics[1] + harmonics[2] + 
                             harmonics[3] + harmonics[4] + harmonics[5];
        
        return output / normalization;
    }
    
private:
    std::array<float, 6> harmonics = {0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f};
    float drive = 1.0f;
};

//==============================================================================
/** BITCRUSHING PROCESSORS
    Lo-fi digital degradation effects
*/
//==============================================================================

/**
    Bit Crusher - Reduces bit depth and sample rate
    Creates lo-fi digital artifacts and aliasing
*/
class BitCrusher
{
public:
    BitCrusher() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void setBitDepth(float bits)
    {
        bitDepth = juce::jlimit(1.0f, 32.0f, bits);
        // Calculate quantization levels
        levels = std::pow(2.0f, bitDepth);
    }
    
    void setSampleRateReduction(float rate)
    {
        // Rate from 1 (no reduction) to high values (heavy reduction)
        sampleRateReduction = juce::jlimit(1.0f, 50.0f, rate);
    }
    
    void setMix(float mixAmount)
    {
        mix = juce::jlimit(0.0f, 1.0f, mixAmount);
    }
    
    float processSample(float input)
    {
        // Sample rate reduction
        sampleCounter++;
        if (sampleCounter >= sampleRateReduction)
        {
            sampleCounter = 0;
            
            // Bit depth reduction (quantization)
            float normalized = (input + 1.0f) * 0.5f; // 0 to 1
            float quantized = std::floor(normalized * levels) / levels;
            holdSample = quantized * 2.0f - 1.0f; // Back to -1 to 1
        }
        
        // Mix dry/wet
        return input * (1.0f - mix) + holdSample * mix;
    }
    
    void reset()
    {
        sampleCounter = 0;
        holdSample = 0.0f;
    }
    
private:
    double sampleRate = 44100.0;
    float bitDepth = 16.0f;
    float sampleRateReduction = 1.0f;
    float levels = 65536.0f;
    float mix = 1.0f;
    
    float sampleCounter = 0.0f;
    float holdSample = 0.0f;
};

//==============================================================================
/**
    Advanced Quantizer - Multiple quantization modes
    Includes dithering options for smoother degradation
*/
class AdvancedQuantizer
{
public:
    enum QuantMode
    {
        TRUNCATE,       // Simple truncation (harsh)
        ROUND,          // Rounding (smoother)
        DITHER_RECT,    // Rectangular dithering
        DITHER_TRI      // Triangular dithering (best quality)
    };
    
    AdvancedQuantizer() = default;
    
    void setBitDepth(float bits)
    {
        bitDepth = juce::jlimit(1.0f, 32.0f, bits);
        levels = std::pow(2.0f, bitDepth) - 1.0f;
        stepSize = 2.0f / levels;
    }
    
    void setMode(QuantMode mode) { quantMode = mode; }
    
    float processSample(float input)
    {
        float normalized = (input + 1.0f) * 0.5f; // 0 to 1
        float quantized = 0.0f;
        
        switch (quantMode)
        {
            case TRUNCATE:
                quantized = std::floor(normalized * levels) / levels;
                break;
                
            case ROUND:
                quantized = std::round(normalized * levels) / levels;
                break;
                
            case DITHER_RECT:
            {
                // Rectangular dithering
                float dither = (random.nextFloat() - 0.5f) * stepSize;
                quantized = std::floor((normalized + dither) * levels) / levels;
                break;
            }
            
            case DITHER_TRI:
            {
                // Triangular dithering (TPDF)
                float dither = (random.nextFloat() + random.nextFloat() - 1.0f) * stepSize * 0.5f;
                quantized = std::floor((normalized + dither) * levels) / levels;
                break;
            }
        }
        
        return quantized * 2.0f - 1.0f; // Back to -1 to 1
    }
    
private:
    QuantMode quantMode = TRUNCATE;
    float bitDepth = 16.0f;
    float levels = 65535.0f;
    float stepSize = 0.0f;
    juce::Random random;
};

//==============================================================================
/** SATURATION MODELS
    Analog-style saturation algorithms
*/
//==============================================================================

/**
    Tape Saturation - Authentic magnetic tape emulation
    Models hysteresis, compression, harmonic generation
*/
class TapeSaturation
{
public:
    TapeSaturation() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        designFilters();
    }
    
    void setDrive(float driveAmount)
    {
        drive = juce::jlimit(0.1f, 10.0f, driveAmount);
    }
    
    void setTapeSpeed(float speed)
    {
        // IPS: 7.5, 15, 30
        tapeSpeed = juce::jlimit(7.5f, 30.0f, speed);
    }
    
    void setHysteresis(float amount)
    {
        hysteresisAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        // Apply drive
        float driven = input * drive;
        
        // Magnetic hysteresis modeling (memory effect)
        float hysteresis = driven + (lastOutput - driven) * hysteresisAmount * 0.5f;
        
        // Tape saturation curve (arctangent with compression)
        float saturated = std::tanh(hysteresis * 1.2f);
        
        // Add subtle even-order harmonics (tape characteristic)
        saturated += saturated * saturated * 0.1f;
        
        // Apply head bump (low-frequency resonance around 60Hz)
        saturated = applyHeadBump(saturated);
        
        // High frequency loss (tape roll-off)
        saturated = applyHFLoss(saturated);
        
        // Store for hysteresis
        lastOutput = saturated;
        
        return saturated * 0.8f;
    }
    
    void reset()
    {
        lastOutput = 0.0f;
        headBumpZ1 = headBumpZ2 = 0.0f;
        hfLossZ1 = 0.0f;
    }
    
private:
    void designFilters()
    {
        // Head bump filter (resonant peak around 60Hz)
        float freq = 60.0f / static_cast<float>(sampleRate);
        float Q = 2.0f;
        float w0 = juce::MathConstants<float>::twoPi * freq;
        float alpha = std::sin(w0) / (2.0f * Q);
        
        headBumpB0 = alpha;
        headBumpB1 = 0.0f;
        headBumpB2 = -alpha;
        headBumpA1 = -2.0f * std::cos(w0);
        headBumpA2 = 1.0f - alpha;
        float a0 = 1.0f + alpha;
        
        headBumpB0 /= a0;
        headBumpB1 /= a0;
        headBumpB2 /= a0;
        headBumpA1 /= a0;
        headBumpA2 /= a0;
        
        // HF loss filter (1-pole lowpass)
        float hfCutoff = 15000.0f / static_cast<float>(sampleRate);
        hfLossCoeff = std::exp(-juce::MathConstants<float>::twoPi * hfCutoff);
    }
    
    float applyHeadBump(float input)
    {
        float output = headBumpB0 * input + headBumpB1 * headBumpZ1 + headBumpB2 * headBumpZ2
                     - headBumpA1 * headBumpZ1 - headBumpA2 * headBumpZ2;
        
        headBumpZ2 = headBumpZ1;
        headBumpZ1 = output;
        
        return input + output * 0.3f; // Mix bump with dry
    }
    
    float applyHFLoss(float input)
    {
        hfLossZ1 = input + hfLossCoeff * (hfLossZ1 - input);
        return hfLossZ1;
    }
    
    double sampleRate = 44100.0;
    float drive = 1.0f;
    float tapeSpeed = 15.0f;
    float hysteresisAmount = 0.5f;
    
    float lastOutput = 0.0f;
    
    // Head bump biquad
    float headBumpB0 = 0.0f, headBumpB1 = 0.0f, headBumpB2 = 0.0f;
    float headBumpA1 = 0.0f, headBumpA2 = 0.0f;
    float headBumpZ1 = 0.0f, headBumpZ2 = 0.0f;
    
    // HF loss filter
    float hfLossCoeff = 0.0f;
    float hfLossZ1 = 0.0f;
};

//==============================================================================
/**
    Tube Saturation - Vacuum tube amplifier emulation
    Models triode/pentode behavior with asymmetric clipping
*/
class TubeSaturation
{
public:
    enum TubeType
    {
        TRIODE_12AX7,   // High-gain preamp tube
        PENTODE_EL34,   // British power tube
        TRIODE_6L6      // American power tube
    };
    
    TubeSaturation() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        designCathodeFilter();
    }
    
    void setTubeType(TubeType type)
    {
        tubeType = type;
        
        // Set tube parameters (Norman Koren model)
        switch (type)
        {
            case TRIODE_12AX7:
                mu = 100.0f;  // Amplification factor
                Ex = 1.4f;    // Transition voltage
                Kg = 1060.0f;
                Kp = 600.0f;
                break;
                
            case PENTODE_EL34:
                mu = 15.0f;
                Ex = 1.3f;
                Kg = 1100.0f;
                Kp = 1000.0f;
                break;
                
            case TRIODE_6L6:
                mu = 8.7f;
                Ex = 1.35f;
                Kg = 1500.0f;
                Kp = 1200.0f;
                break;
        }
    }
    
    void setDrive(float driveAmount)
    {
        drive = juce::jlimit(0.1f, 10.0f, driveAmount);
    }
    
    void setBias(float biasAmount)
    {
        bias = juce::jlimit(-2.0f, 2.0f, biasAmount);
    }
    
    float processSample(float input)
    {
        // Apply drive and bias
        float vg = input * drive + bias;
        
        // Grid leak (high-pass behavior)
        vg = applyGridLeak(vg);
        
        // Tube transfer function (Norman Koren model)
        float E1 = vg / mu + 1.0f;
        float ip = 0.0f;
        
        if (E1 < 0.0f)
            ip = 0.0f;
        else
        {
            float E2 = std::pow(E1, Ex / Kp);
            ip = (2.0f * E2) / (1.0f + E2) - 1.0f;
        }
        
        // Apply cathode coupling (adds even harmonics)
        ip = applyCathodeFilter(ip);
        
        // Add warmth (subtle even harmonic)
        ip += ip * ip * 0.08f;
        
        return ip * 0.6f;
    }
    
    void reset()
    {
        gridLeakZ1 = 0.0f;
        cathodeZ1 = cathodeZ2 = 0.0f;
    }
    
private:
    void designCathodeFilter()
    {
        // Simple 1-pole high-pass (cathode coupling cap)
        float cutoff = 20.0f / static_cast<float>(sampleRate);
        cathodeCoeff = std::exp(-juce::MathConstants<float>::twoPi * cutoff);
    }
    
    float applyGridLeak(float input)
    {
        // Grid leak high-pass
        float hpCoeff = 0.999f;
        float output = input - gridLeakZ1 + hpCoeff * gridLeakZ1;
        gridLeakZ1 = output;
        return output;
    }
    
    float applyCathodeFilter(float input)
    {
        // Simple cathode coupling
        cathodeZ1 = input + cathodeCoeff * (cathodeZ1 - input);
        return input + (input - cathodeZ1) * 0.2f;
    }
    
    double sampleRate = 44100.0;
    TubeType tubeType = TRIODE_12AX7;
    
    // Tube model parameters
    float mu = 100.0f;
    float Ex = 1.4f;
    float Kg = 1060.0f;
    float Kp = 600.0f;
    
    float drive = 1.0f;
    float bias = 0.0f;
    
    // Filter states
    float gridLeakZ1 = 0.0f;
    float cathodeZ1 = 0.0f;
    float cathodeZ2 = 0.0f;
    float cathodeCoeff = 0.0f;
};

//==============================================================================
/**
    Asymmetric Saturation - Different response for positive/negative
    Creates even-order harmonics
*/
class AsymmetricSaturation
{
public:
    AsymmetricSaturation() = default;
    
    void setDrive(float driveAmount)
    {
        drive = juce::jlimit(0.1f, 20.0f, driveAmount);
    }
    
    void setAsymmetry(float asym)
    {
        // -1 to 1: affects how much positive/negative differ
        asymmetry = juce::jlimit(-1.0f, 1.0f, asym);
    }
    
    void setCurve(float curveAmount)
    {
        // Controls sharpness of saturation
        curve = juce::jlimit(0.5f, 3.0f, curveAmount);
    }
    
    float processSample(float input)
    {
        float driven = input * drive;
        
        // Different saturation for positive and negative
        if (driven > 0.0f)
        {
            // Positive side
            float posGain = 1.0f + asymmetry;
            return std::tanh(driven * posGain * curve) / posGain;
        }
        else
        {
            // Negative side
            float negGain = 1.0f - asymmetry;
            return std::tanh(driven * negGain * curve) / negGain;
        }
    }
    
private:
    float drive = 1.0f;
    float asymmetry = 0.3f;  // Default slight asymmetry
    float curve = 1.5f;
};

//==============================================================================
/**
    Diode Clipper - Models diode clipping circuits
    Simulates classic guitar pedal circuits (e.g., Tube Screamer)
*/
class DiodeClipper
{
public:
    enum DiodeType
    {
        SILICON,        // Standard silicon diodes (0.7V forward)
        GERMANIUM,      // Vintage germanium (0.3V forward)
        LED,            // LED clipping (higher threshold)
        SCHOTTKY        // Fast, low-threshold
    };
    
    DiodeClipper() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        designPreEmphasis();
    }
    
    void setDiodeType(DiodeType type)
    {
        diodeType = type;
        
        // Set forward voltage threshold
        switch (type)
        {
            case SILICON:   threshold = 0.7f; break;
            case GERMANIUM: threshold = 0.3f; break;
            case LED:       threshold = 1.2f; break;
            case SCHOTTKY:  threshold = 0.4f; break;
        }
    }
    
    void setDrive(float driveAmount)
    {
        drive = juce::jlimit(0.1f, 20.0f, driveAmount);
    }
    
    float processSample(float input)
    {
        // Pre-emphasis (boost highs before clipping)
        float emphasized = applyPreEmphasis(input);
        
        float driven = emphasized * drive;
        
        // Diode clipping model (exponential I-V curve)
        float Vt = 0.0258f; // Thermal voltage at room temp
        float Is = 1e-12f;  // Saturation current
        
        float output = 0.0f;
        if (driven > threshold)
        {
            float excess = driven - threshold;
            output = threshold + Vt * std::log(1.0f + excess / (Is * Vt));
        }
        else if (driven < -threshold)
        {
            float excess = -driven - threshold;
            output = -threshold - Vt * std::log(1.0f + excess / (Is * Vt));
        }
        else
        {
            output = driven;
        }
        
        // De-emphasis
        output = applyDeEmphasis(output);
        
        return output * 0.5f;
    }
    
    void reset()
    {
        preEmphZ1 = 0.0f;
        deEmphZ1 = 0.0f;
    }
    
private:
    void designPreEmphasis()
    {
        // Simple high-pass emphasis
        float cutoff = 720.0f / static_cast<float>(sampleRate);
        emphasisCoeff = std::exp(-juce::MathConstants<float>::twoPi * cutoff);
    }
    
    float applyPreEmphasis(float input)
    {
        float output = input - preEmphZ1;
        preEmphZ1 = input - emphasisCoeff * output;
        return input + output * 0.5f;
    }
    
    float applyDeEmphasis(float input)
    {
        deEmphZ1 = input + emphasisCoeff * (deEmphZ1 - input);
        return deEmphZ1;
    }
    
    double sampleRate = 44100.0;
    DiodeType diodeType = SILICON;
    float threshold = 0.7f;
    float drive = 1.0f;
    
    float emphasisCoeff = 0.0f;
    float preEmphZ1 = 0.0f;
    float deEmphZ1 = 0.0f;
};

//==============================================================================
/** MULTIBAND DISTORTION
    Split signal into bands, apply distortion per-band, recombine
*/
//==============================================================================

/**
    Linkwitz-Riley Crossover Filter - 4th order, phase-aligned
    Used for clean band splitting
*/
class LinkwitzRileyCrossover
{
public:
    LinkwitzRileyCrossover() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void setCrossoverFrequency(float freq)
    {
        frequency = juce::jlimit(20.0f, 20000.0f, freq);
        designFilters();
    }
    
    void processSample(float input, float& low, float& high)
    {
        // First Butterworth stage
        float lp1 = applyLowpass1(input);
        float hp1 = input - lp1;
        
        // Second Butterworth stage (creates 4th order LR)
        low = applyLowpass2(lp1);
        high = hp1 - applyLowpass2(hp1);
    }
    
    void reset()
    {
        lp1Z1 = lp1Z2 = 0.0f;
        lp2Z1 = lp2Z2 = 0.0f;
    }
    
private:
    void designFilters()
    {
        float w0 = juce::MathConstants<float>::twoPi * frequency / static_cast<float>(sampleRate);
        float Q = 0.707f; // Butterworth Q
        float alpha = std::sin(w0) / (2.0f * Q);
        float cosw0 = std::cos(w0);
        
        // Lowpass coefficients
        lpB0 = (1.0f - cosw0) / 2.0f;
        lpB1 = 1.0f - cosw0;
        lpB2 = lpB0;
        lpA1 = -2.0f * cosw0;
        lpA2 = 1.0f - alpha;
        float a0 = 1.0f + alpha;
        
        lpB0 /= a0;
        lpB1 /= a0;
        lpB2 /= a0;
        lpA1 /= a0;
        lpA2 /= a0;
    }
    
    float applyLowpass1(float input)
    {
        float output = lpB0 * input + lpB1 * lp1Z1 + lpB2 * lp1Z2
                     - lpA1 * lp1Z1 - lpA2 * lp1Z2;
        lp1Z2 = lp1Z1;
        lp1Z1 = output;
        return output;
    }
    
    float applyLowpass2(float input)
    {
        float output = lpB0 * input + lpB1 * lp2Z1 + lpB2 * lp2Z2
                     - lpA1 * lp2Z1 - lpA2 * lp2Z2;
        lp2Z2 = lp2Z1;
        lp2Z1 = output;
        return output;
    }
    
    double sampleRate = 44100.0;
    float frequency = 1000.0f;
    
    // Biquad coefficients
    float lpB0 = 0.0f, lpB1 = 0.0f, lpB2 = 0.0f;
    float lpA1 = 0.0f, lpA2 = 0.0f;
    
    // Filter states
    float lp1Z1 = 0.0f, lp1Z2 = 0.0f;
    float lp2Z1 = 0.0f, lp2Z2 = 0.0f;
};

//==============================================================================
/**
    Three-Band Multiband Distortion
    Independent distortion control for low/mid/high bands
*/
class MultibandDistortion
{
public:
    MultibandDistortion() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        crossover1.prepare(sampleRate);
        crossover2.prepare(sampleRate);
        
        lowSaturator.prepare(sampleRate);
        midSaturator.prepare(sampleRate);
        highSaturator.prepare(sampleRate);
    }
    
    void setCrossoverFrequencies(float lowMid, float midHigh)
    {
        crossover1.setCrossoverFrequency(lowMid);
        crossover2.setCrossoverFrequency(midHigh);
    }
    
    void setLowDrive(float drive) { lowDrive = juce::jlimit(0.1f, 20.0f, drive); }
    void setMidDrive(float drive) { midDrive = juce::jlimit(0.1f, 20.0f, drive); }
    void setHighDrive(float drive) { highDrive = juce::jlimit(0.1f, 20.0f, drive); }
    
    void setLowGain(float gain) { lowGain = juce::jlimit(0.1f, 2.0f, gain); }
    void setMidGain(float gain) { midGain = juce::jlimit(0.1f, 2.0f, gain); }
    void setHighGain(float gain) { highGain = juce::jlimit(0.1f, 2.0f, gain); }
    
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    float processSample(float input)
    {
        // Split into bands
        float low, midHigh;
        crossover1.processSample(input, low, midHigh);
        
        float mid, high;
        crossover2.processSample(midHigh, mid, high);
        
        // Apply distortion to each band
        lowSaturator.setDrive(lowDrive);
        midSaturator.setDrive(midDrive);
        highSaturator.setDrive(highDrive);
        
        float lowProcessed = lowSaturator.processSample(low) * lowGain;
        float midProcessed = midSaturator.processSample(mid) * midGain;
        float highProcessed = highSaturator.processSample(high) * highGain;
        
        // Recombine bands
        float wet = lowProcessed + midProcessed + highProcessed;
        
        // Mix with dry
        return input * (1.0f - mix) + wet * mix;
    }
    
    void reset()
    {
        crossover1.reset();
        crossover2.reset();
        lowSaturator.reset();
        midSaturator.reset();
        highSaturator.reset();
    }
    
private:
    double sampleRate = 44100.0;
    
    LinkwitzRileyCrossover crossover1; // Low/Mid split
    LinkwitzRileyCrossover crossover2; // Mid/High split
    
    TapeSaturation lowSaturator;
    TubeSaturation midSaturator;
    TapeSaturation highSaturator;
    
    float lowDrive = 1.0f;
    float midDrive = 1.0f;
    float highDrive = 1.0f;
    
    float lowGain = 1.0f;
    float midGain = 1.0f;
    float highGain = 1.0f;
    
    float mix = 1.0f;
};

//==============================================================================
/**
    Complete Distortion/Saturation Processor
    Combines all distortion types with master controls
*/
class DistortionProcessor
{
public:
    enum DistortionType
    {
        SOFT_CLIP_TANH,
        SOFT_CLIP_CUBIC,
        HARD_CLIP,
        WAVEFOLD,
        CHEBYSHEV,
        TAPE_SAT,
        TUBE_SAT,
        ASYMMETRIC,
        DIODE_CLIP,
        BITCRUSH,
        MULTIBAND
    };
    
    DistortionProcessor() = default;
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        
        tapeSat.prepare(sampleRate);
        tubeSat.prepare(sampleRate);
        diodeClipper.prepare(sampleRate);
        bitCrusher.prepare(sampleRate);
        multibandDist.prepare(sampleRate);
        
        // Initialize multiband crossovers
        multibandDist.setCrossoverFrequencies(250.0f, 2500.0f);
    }
    
    void setDistortionType(DistortionType type) { distType = type; }
    void setDrive(float driveAmount) { drive = juce::jlimit(0.1f, 20.0f, driveAmount); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    void setOutputGain(float gain) { outputGain = juce::jlimit(0.1f, 2.0f, gain); }
    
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
                float processed = processDistortion(input);
                
                // Mix dry/wet
                channelData[sample] = input * (1.0f - mix) + processed * mix * outputGain;
            }
        }
    }
    
    void reset()
    {
        softClipper = SoftClipper();
        hardClipper = HardClipper();
        wavefolder = Wavefolder();
        chebyshev = ChebyshevShaper();
        tapeSat.reset();
        tubeSat.reset();
        asymmetric = AsymmetricSaturation();
        diodeClipper.reset();
        bitCrusher.reset();
        multibandDist.reset();
    }
    
    // Access to individual processors for parameter control
    SoftClipper& getSoftClipper() { return softClipper; }
    HardClipper& getHardClipper() { return hardClipper; }
    Wavefolder& getWavefolder() { return wavefolder; }
    ChebyshevShaper& getChebyshev() { return chebyshev; }
    TapeSaturation& getTapeSat() { return tapeSat; }
    TubeSaturation& getTubeSat() { return tubeSat; }
    AsymmetricSaturation& getAsymmetric() { return asymmetric; }
    DiodeClipper& getDiodeClipper() { return diodeClipper; }
    BitCrusher& getBitCrusher() { return bitCrusher; }
    MultibandDistortion& getMultiband() { return multibandDist; }
    
private:
    float processDistortion(float input)
    {
        switch (distType)
        {
            case SOFT_CLIP_TANH:
                softClipper.setType(SoftClipper::TANH);
                softClipper.setDrive(drive);
                return softClipper.processSample(input);
                
            case SOFT_CLIP_CUBIC:
                softClipper.setType(SoftClipper::CUBIC);
                softClipper.setDrive(drive);
                return softClipper.processSample(input);
                
            case HARD_CLIP:
                hardClipper.setDrive(drive);
                return hardClipper.processSample(input);
                
            case WAVEFOLD:
                wavefolder.setFoldAmount(drive);
                return wavefolder.processSample(input);
                
            case CHEBYSHEV:
                chebyshev.setDrive(drive);
                return chebyshev.processSample(input);
                
            case TAPE_SAT:
                tapeSat.setDrive(drive);
                return tapeSat.processSample(input);
                
            case TUBE_SAT:
                tubeSat.setDrive(drive);
                return tubeSat.processSample(input);
                
            case ASYMMETRIC:
                asymmetric.setDrive(drive);
                return asymmetric.processSample(input);
                
            case DIODE_CLIP:
                diodeClipper.setDrive(drive);
                return diodeClipper.processSample(input);
                
            case BITCRUSH:
                return bitCrusher.processSample(input);
                
            case MULTIBAND:
                return multibandDist.processSample(input);
                
            default:
                return input;
        }
    }
    
    double sampleRate = 44100.0;
    DistortionType distType = SOFT_CLIP_TANH;
    float drive = 1.0f;
    float mix = 1.0f;
    float outputGain = 0.8f;
    
    // All distortion processors
    SoftClipper softClipper;
    HardClipper hardClipper;
    Wavefolder wavefolder;
    ChebyshevShaper chebyshev;
    TapeSaturation tapeSat;
    TubeSaturation tubeSat;
    AsymmetricSaturation asymmetric;
    DiodeClipper diodeClipper;
    BitCrusher bitCrusher;
    MultibandDistortion multibandDist;
};

} // namespace DistortionDSP

/*
  ==============================================================================
    USAGE EXAMPLE
  ==============================================================================

    // In your audio processor class:
    DistortionDSP::DistortionProcessor distortion;
    
    void prepareToPlay(double sampleRate, int samplesPerBlock) override
    {
        distortion.prepare(sampleRate, samplesPerBlock);
        
        // Configure specific distortion type
        distortion.setDistortionType(DistortionDSP::DistortionProcessor::TUBE_SAT);
        distortion.setDrive(3.5f);
        distortion.setMix(0.7f);
        
        // For tube saturation specifically:
        distortion.getTubeSat().setTubeType(DistortionDSP::TubeSaturation::TRIODE_12AX7);
        distortion.getTubeSat().setBias(0.2f);
        
        // For multiband distortion:
        // distortion.setDistortionType(DistortionDSP::DistortionProcessor::MULTIBAND);
        // distortion.getMultiband().setLowDrive(2.0f);
        // distortion.getMultiband().setMidDrive(4.0f);
        // distortion.getMultiband().setHighDrive(1.5f);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer&) override
    {
        distortion.processBlock(buffer);
    }
    
  ==============================================================================
*/
