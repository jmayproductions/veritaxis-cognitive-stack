/*
  ==============================================================================
    DITHERING - Professional Bit Depth Reduction
    
    Dithering adds noise to audio before bit depth reduction to prevent
    quantization distortion and preserve low-level detail. Critical final
    step in mastering chain when exporting to 16-bit or lower formats.
    
    Features:
    - TPDF (Triangular Probability Density Function) dither
    - Triangular dither with high-pass filtering
    - POW-R (Psychoacoustically Optimized Wordlength Reduction) dithering
    - Noise shaping for perceptual noise reduction
    - Adjustable bit depth (8, 16, 20, 24-bit)
    
    References:
    - Bob Katz "Mastering Audio" - Dithering chapter
    - Lipshitz, Wannamaker, Vanderkooy: "Quantization and Dither"
    - POW-R dithering algorithms
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <random>
#include <cmath>
#include <array>

namespace MasteringDithering
{

//==============================================================================
/**
    Random Number Generator for Dither
    Uses high-quality random number generation
*/
class DitheringRNG
{
public:
    DitheringRNG()
        : generator(std::random_device{}())
        , distribution(-1.0f, 1.0f)
    {
    }
    
    void seed(unsigned int s)
    {
        generator.seed(s);
    }
    
    float getRandomFloat()
    {
        return distribution(generator);
    }
    
    // TPDF: Sum of two uniform random numbers = triangular distribution
    float getTPDF()
    {
        return (distribution(generator) + distribution(generator)) * 0.5f;
    }
    
private:
    std::mt19937 generator;
    std::uniform_real_distribution<float> distribution;
};

//==============================================================================
/**
    Noise Shaping Filter
    Pushes quantization noise to higher frequencies where it's less audible
*/
class NoiseShapingFilter
{
public:
    enum class ShapingType
    {
        None,           // No noise shaping
        Simple,         // Simple 1st-order high-pass
        F_Weighted,     // F-weighted (matches equal loudness curves)
        Modified_E,     // Modified E-weighted (improved from standard)
        POW_R_1,        // POW-R algorithm 1
        POW_R_2,        // POW-R algorithm 2 (more aggressive)
        POW_R_3         // POW-R algorithm 3 (most aggressive)
    };
    
    NoiseShapingFilter()
        : type(ShapingType::None)
    {
        reset();
    }
    
    void setType(ShapingType newType)
    {
        type = newType;
        reset();
    }
    
    float process(float quantizationError)
    {
        float shapedError = 0.0f;
        
        switch (type)
        {
            case ShapingType::None:
                shapedError = 0.0f;
                break;
            
            case ShapingType::Simple:
                // Simple 1st-order: H(z) = 1 - z^-1
                shapedError = quantizationError - error1;
                error1 = quantizationError;
                break;
            
            case ShapingType::F_Weighted:
                // F-weighted: 2.033z^-1 - 0.999z^-2
                shapedError = quantizationError 
                            - (2.033f * error1 - 0.999f * error2);
                error2 = error1;
                error1 = quantizationError;
                break;
            
            case ShapingType::Modified_E:
                // Modified E-weighted: 2.412z^-1 - 1.758z^-2 + 0.341z^-3
                shapedError = quantizationError
                            - (2.412f * error1 - 1.758f * error2 + 0.341f * error3);
                error3 = error2;
                error2 = error1;
                error1 = quantizationError;
                break;
            
            case ShapingType::POW_R_1:
                // POW-R 1: Gentle curve
                shapedError = quantizationError
                            - (0.95f * error1 - 0.25f * error2);
                error2 = error1;
                error1 = quantizationError;
                break;
            
            case ShapingType::POW_R_2:
                // POW-R 2: More aggressive
                shapedError = quantizationError
                            - (1.53f * error1 - 0.87f * error2 + 0.27f * error3);
                error3 = error2;
                error2 = error1;
                error1 = quantizationError;
                break;
            
            case ShapingType::POW_R_3:
                // POW-R 3: Most aggressive (highest SNR in midrange)
                shapedError = quantizationError
                            - (2.033f * error1 - 1.647f * error2 + 0.640f * error3);
                error3 = error2;
                error2 = error1;
                error1 = quantizationError;
                break;
        }
        
        return shapedError;
    }
    
    void reset()
    {
        error1 = 0.0f;
        error2 = 0.0f;
        error3 = 0.0f;
    }
    
private:
    ShapingType type;
    float error1 = 0.0f;
    float error2 = 0.0f;
    float error3 = 0.0f;
};

//==============================================================================
/**
    Quantizer
    Reduces bit depth with proper rounding
*/
class Quantizer
{
public:
    Quantizer()
        : targetBits(16)
    {
        updateQuantizationStep();
    }
    
    void setTargetBitDepth(int bits)
    {
        targetBits = juce::jlimit(8, 24, bits);
        updateQuantizationStep();
    }
    
    int getTargetBitDepth() const { return targetBits; }
    
    float quantize(float input, float dither)
    {
        // Add dither
        float dithered = input + dither * quantizationStep;
        
        // Quantize
        float quantized = std::floor(dithered / quantizationStep + 0.5f) * quantizationStep;
        
        // Clamp to valid range
        quantized = juce::jlimit(-1.0f, 1.0f, quantized);
        
        // Calculate quantization error for noise shaping
        lastQuantizationError = input - quantized;
        
        return quantized;
    }
    
    float getLastQuantizationError() const
    {
        return lastQuantizationError;
    }
    
private:
    void updateQuantizationStep()
    {
        // Calculate step size for target bit depth
        int numLevels = 1 << targetBits;  // 2^targetBits
        quantizationStep = 2.0f / numLevels;  // Range is -1.0 to 1.0
    }
    
    int targetBits;
    float quantizationStep;
    float lastQuantizationError = 0.0f;
};

//==============================================================================
/**
    Complete Dithering System
    Combines dither generation, quantization, and noise shaping
*/
class DitheringProcessor
{
public:
    enum class DitheringType
    {
        None,              // No dithering (truncation only)
        Rectangular,       // Simple rectangular PDF dither
        Triangular,        // TPDF - industry standard
        Triangular_HP,     // TPDF with high-pass filtered dither
        POW_R_1,          // POW-R algorithm 1 (gentle)
        POW_R_2,          // POW-R algorithm 2 (moderate)
        POW_R_3           // POW-R algorithm 3 (aggressive)
    };
    
    DitheringProcessor()
        : ditheringType(DitheringType::Triangular)
        , enabled(true)
        , autoBlackBit(true)
    {
    }
    
    void prepare(int numChannels)
    {
        // Create RNG and noise shaper for each channel
        rngPerChannel.clear();
        noiseShapersPerChannel.clear();
        quantizersPerChannel.clear();
        hpFiltersPerChannel.clear();
        
        for (int ch = 0; ch < numChannels; ++ch)
        {
            rngPerChannel.emplace_back();
            rngPerChannel.back().seed(ch + 12345);  // Different seed per channel
            
            noiseShapersPerChannel.emplace_back();
            quantizersPerChannel.emplace_back();
            hpFiltersPerChannel.emplace_back();
        }
        
        updateNoiseShaping();
    }
    
    void setDitheringType(DitheringType type)
    {
        ditheringType = type;
        updateNoiseShaping();
    }
    
    void setTargetBitDepth(int bits)
    {
        for (auto& quantizer : quantizersPerChannel)
        {
            quantizer.setTargetBitDepth(bits);
        }
    }
    
    void setEnabled(bool shouldBeEnabled)
    {
        enabled = shouldBeEnabled;
    }
    
    void setAutoBlackBit(bool shouldUseAutoBlack)
    {
        autoBlackBit = shouldUseAutoBlack;
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled)
            return;
        
        const int numChannels = buffer.getNumChannels();
        const int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels; ++ch)
        {
            float* channelData = buffer.getWritePointer(ch);
            auto& rng = rngPerChannel[ch];
            auto& noiseShaper = noiseShapersPerChannel[ch];
            auto& quantizer = quantizersPerChannel[ch];
            
            for (int i = 0; i < numSamples; ++i)
            {
                float input = channelData[i];
                
                // Auto black-bit: DC offset to center quantization
                if (autoBlackBit)
                {
                    input += quantizer.getTargetBitDepth() == 16 ? (1.0f / 65536.0f) : 0.0f;
                }
                
                // Generate dither
                float dither = generateDither(rng, ch);
                
                // Apply noise shaping to previous quantization error
                float shapedError = noiseShaper.process(quantizer.getLastQuantizationError());
                
                // Add shaped error back to signal
                input += shapedError;
                
                // Quantize with dither
                float output = quantizer.quantize(input, dither);
                
                channelData[i] = output;
            }
        }
    }
    
    void reset()
    {
        for (auto& shaper : noiseShapersPerChannel)
        {
            shaper.reset();
        }
    }
    
    DitheringType getDitheringType() const { return ditheringType; }
    bool isEnabled() const { return enabled; }
    
private:
    float generateDither(DitheringRNG& rng, int channel)
    {
        float dither = 0.0f;
        
        switch (ditheringType)
        {
            case DitheringType::None:
                dither = 0.0f;
                break;
            
            case DitheringType::Rectangular:
                dither = rng.getRandomFloat();
                break;
            
            case DitheringType::Triangular:
            case DitheringType::POW_R_1:
            case DitheringType::POW_R_2:
            case DitheringType::POW_R_3:
                dither = rng.getTPDF();
                break;
            
            case DitheringType::Triangular_HP:
                // TPDF with high-pass filtering
                dither = rng.getTPDF();
                dither = hpFiltersPerChannel[channel].process(dither);
                break;
        }
        
        return dither;
    }
    
    void updateNoiseShaping()
    {
        NoiseShapingFilter::ShapingType shapingType;
        
        switch (ditheringType)
        {
            case DitheringType::None:
            case DitheringType::Rectangular:
            case DitheringType::Triangular:
            case DitheringType::Triangular_HP:
                shapingType = NoiseShapingFilter::ShapingType::None;
                break;
            
            case DitheringType::POW_R_1:
                shapingType = NoiseShapingFilter::ShapingType::POW_R_1;
                break;
            
            case DitheringType::POW_R_2:
                shapingType = NoiseShapingFilter::ShapingType::POW_R_2;
                break;
            
            case DitheringType::POW_R_3:
                shapingType = NoiseShapingFilter::ShapingType::POW_R_3;
                break;
        }
        
        for (auto& shaper : noiseShapersPerChannel)
        {
            shaper.setType(shapingType);
        }
    }
    
    // Simple high-pass filter for dither
    class SimpleHighPass
    {
    public:
        float process(float input)
        {
            float output = input - lastInput + 0.99f * lastOutput;
            lastInput = input;
            lastOutput = output;
            return output;
        }
        
    private:
        float lastInput = 0.0f;
        float lastOutput = 0.0f;
    };
    
    DitheringType ditheringType;
    bool enabled;
    bool autoBlackBit;
    
    std::vector<DitheringRNG> rngPerChannel;
    std::vector<NoiseShapingFilter> noiseShapersPerChannel;
    std::vector<Quantizer> quantizersPerChannel;
    std::vector<SimpleHighPass> hpFiltersPerChannel;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(DitheringProcessor)
};

//==============================================================================
/**
    Dithering Utility Functions
*/
class DitheringUtilities
{
public:
    /**
        Calculate theoretical SNR for given bit depth
    */
    static float calculateTheoreticalSNR(int bitDepth)
    {
        // SNR = 6.02 * N + 1.76 dB (where N = bit depth)
        return 6.02f * bitDepth + 1.76f;
    }
    
    /**
        Calculate noise floor for given bit depth
    */
    static float calculateNoiseFloor(int bitDepth)
    {
        int numLevels = 1 << bitDepth;
        float stepSize = 2.0f / numLevels;
        return juce::Decibels::gainToDecibels(stepSize / std::sqrt(12.0f));
    }
    
    /**
        Recommend dithering type based on target bit depth
    */
    static DitheringProcessor::DitheringType recommendDitheringType(int targetBits)
    {
        if (targetBits >= 24)
            return DitheringProcessor::DitheringType::None;  // Not needed for 24-bit
        else if (targetBits == 16)
            return DitheringProcessor::DitheringType::POW_R_2;  // CD quality
        else
            return DitheringProcessor::DitheringType::POW_R_3;  // Aggressive for low bit depths
    }
};

} // namespace MasteringDithering
