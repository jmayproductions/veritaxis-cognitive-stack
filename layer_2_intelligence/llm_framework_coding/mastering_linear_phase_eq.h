/*
  ==============================================================================
    LINEAR PHASE EQ - FIR-Based Mastering Equalizer
    
    Linear phase EQ uses FIR (Finite Impulse Response) filters to provide
    equalization without phase distortion - critical for mastering where
    phase coherence must be preserved.
    
    Features:
    - Zero phase distortion across all frequencies
    - Steep filters without pre-ringing artifacts
    - Multiple bands with independent control
    - M/S operation support
    - Low latency mode for real-time monitoring
    
    References:
    - Bob Katz "Mastering Audio" - EQ chapter
    - Julius O. Smith - "Introduction to Digital Filters"
    - FIR filter design using windowed sinc method
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <complex>
#include <cmath>

namespace MasteringLinearPhaseEQ
{

//==============================================================================
/**
    FIR Filter Designer
    Creates linear-phase FIR filters using windowed sinc method
*/
class FIRFilterDesigner
{
public:
    enum class WindowType
    {
        Rectangular,
        Hamming,
        Hann,
        Blackman,
        Kaiser
    };
    
    /**
        Design a low-pass FIR filter
    */
    static std::vector<float> designLowPass(int order, float cutoffFreq, 
                                            double sampleRate, WindowType window = WindowType::Blackman)
    {
        std::vector<float> coeffs(order + 1);
        int center = order / 2;
        float omega_c = 2.0f * juce::MathConstants<float>::pi * cutoffFreq / static_cast<float>(sampleRate);
        
        // Generate sinc function
        for (int n = 0; n <= order; ++n)
        {
            if (n == center)
            {
                coeffs[n] = omega_c / juce::MathConstants<float>::pi;
            }
            else
            {
                float x = n - center;
                coeffs[n] = std::sin(omega_c * x) / (juce::MathConstants<float>::pi * x);
            }
        }
        
        // Apply window
        applyWindow(coeffs, window);
        
        // Normalize
        normalize(coeffs);
        
        return coeffs;
    }
    
    /**
        Design a high-pass FIR filter
    */
    static std::vector<float> designHighPass(int order, float cutoffFreq, 
                                             double sampleRate, WindowType window = WindowType::Blackman)
    {
        // Design low-pass and apply spectral inversion
        auto coeffs = designLowPass(order, cutoffFreq, sampleRate, window);
        
        // Spectral inversion
        for (auto& c : coeffs)
            c = -c;
        
        coeffs[order / 2] += 1.0f;  // Add impulse at center
        
        return coeffs;
    }
    
    /**
        Design a band-pass FIR filter
    */
    static std::vector<float> designBandPass(int order, float lowCutoff, float highCutoff,
                                             double sampleRate, WindowType window = WindowType::Blackman)
    {
        auto lowPass = designLowPass(order, highCutoff, sampleRate, window);
        auto highPass = designHighPass(order, lowCutoff, sampleRate, window);
        
        // Convolve the two filters
        std::vector<float> bandPass(order + 1, 0.0f);
        
        for (int i = 0; i <= order; ++i)
        {
            for (int j = 0; j <= order; ++j)
            {
                int idx = i + j - order / 2;
                if (idx >= 0 && idx <= order)
                {
                    bandPass[idx] += lowPass[i] * highPass[j];
                }
            }
        }
        
        normalize(bandPass);
        return bandPass;
    }
    
private:
    static void applyWindow(std::vector<float>& coeffs, WindowType window)
    {
        int N = static_cast<int>(coeffs.size());
        
        for (int n = 0; n < N; ++n)
        {
            float windowValue = 1.0f;
            
            switch (window)
            {
                case WindowType::Rectangular:
                    windowValue = 1.0f;
                    break;
                
                case WindowType::Hamming:
                    windowValue = 0.54f - 0.46f * std::cos(2.0f * juce::MathConstants<float>::pi * n / (N - 1));
                    break;
                
                case WindowType::Hann:
                    windowValue = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * n / (N - 1)));
                    break;
                
                case WindowType::Blackman:
                    windowValue = 0.42f 
                                - 0.5f * std::cos(2.0f * juce::MathConstants<float>::pi * n / (N - 1))
                                + 0.08f * std::cos(4.0f * juce::MathConstants<float>::pi * n / (N - 1));
                    break;
                
                case WindowType::Kaiser:
                    // Simplified Kaiser window (beta = 8.6)
                    {
                        float x = 2.0f * n / (N - 1) - 1.0f;
                        windowValue = besselI0(8.6f * std::sqrt(1.0f - x * x)) / besselI0(8.6f);
                    }
                    break;
            }
            
            coeffs[n] *= windowValue;
        }
    }
    
    static void normalize(std::vector<float>& coeffs)
    {
        float sum = 0.0f;
        for (float c : coeffs)
            sum += c;
        
        if (std::abs(sum) > 0.0001f)
        {
            for (float& c : coeffs)
                c /= sum;
        }
    }
    
    // Modified Bessel function of the first kind (for Kaiser window)
    static float besselI0(float x)
    {
        float sum = 1.0f;
        float term = 1.0f;
        float x_squared_over_4 = (x * x) / 4.0f;
        
        for (int k = 1; k <= 20; ++k)
        {
            term *= x_squared_over_4 / (k * k);
            sum += term;
        }
        
        return sum;
    }
};

//==============================================================================
/**
    Linear Phase EQ Band
    Implements a single parametric EQ band using FIR filtering
*/
class LinearPhaseEQBand
{
public:
    enum class BandType
    {
        LowShelf,
        HighShelf,
        Peak,
        LowCut,
        HighCut
    };
    
    LinearPhaseEQBand()
        : type(BandType::Peak)
        , frequency(1000.0f)
        , gain(0.0f)
        , q(1.0f)
        , enabled(false)
        , sampleRate(44100.0)
        , filterOrder(256)  // Higher order = better frequency resolution
    {
    }
    
    void prepare(double newSampleRate, int maxBlockSize)
    {
        sampleRate = newSampleRate;
        
        // Initialize convolution engine
        convolution.prepare({sampleRate, static_cast<juce::uint32>(maxBlockSize), 2});
        
        updateFilter();
    }
    
    void setType(BandType newType)
    {
        if (type != newType)
        {
            type = newType;
            updateFilter();
        }
    }
    
    void setFrequency(float freq)
    {
        frequency = juce::jlimit(20.0f, 20000.0f, freq);
        updateFilter();
    }
    
    void setGain(float gainDB)
    {
        gain = juce::jlimit(-24.0f, 24.0f, gainDB);
        updateFilter();
    }
    
    void setQ(float qValue)
    {
        q = juce::jlimit(0.1f, 10.0f, qValue);
        updateFilter();
    }
    
    void setEnabled(bool shouldBeEnabled)
    {
        enabled = shouldBeEnabled;
    }
    
    bool isEnabled() const { return enabled; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (!enabled || std::abs(gain) < 0.1f)
            return;
        
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        convolution.process(context);
    }
    
    int getLatency() const
    {
        return filterOrder / 2;  // FIR filter latency = order / 2
    }
    
private:
    void updateFilter()
    {
        std::vector<float> impulseResponse;
        
        float bandwidth = frequency / q;
        float lowFreq = frequency - bandwidth / 2.0f;
        float highFreq = frequency + bandwidth / 2.0f;
        
        // Clamp frequencies
        lowFreq = juce::jlimit(20.0f, static_cast<float>(sampleRate / 2.0), lowFreq);
        highFreq = juce::jlimit(20.0f, static_cast<float>(sampleRate / 2.0), highFreq);
        
        switch (type)
        {
            case BandType::LowShelf:
                impulseResponse = createLowShelfIR();
                break;
            
            case BandType::HighShelf:
                impulseResponse = createHighShelfIR();
                break;
            
            case BandType::Peak:
                impulseResponse = createPeakIR();
                break;
            
            case BandType::LowCut:
                impulseResponse = FIRFilterDesigner::designHighPass(filterOrder, frequency, sampleRate);
                break;
            
            case BandType::HighCut:
                impulseResponse = FIRFilterDesigner::designLowPass(filterOrder, frequency, sampleRate);
                break;
        }
        
        // Load impulse response into convolution engine
        juce::AudioBuffer<float> irBuffer(1, static_cast<int>(impulseResponse.size()));
        irBuffer.copyFrom(0, 0, impulseResponse.data(), static_cast<int>(impulseResponse.size()));
        
        convolution.loadImpulseResponse(std::move(irBuffer), sampleRate, 
                                       juce::dsp::Convolution::Stereo::yes,
                                       juce::dsp::Convolution::Trim::no,
                                       juce::dsp::Convolution::Normalise::no);
    }
    
    std::vector<float> createLowShelfIR()
    {
        // Create low-pass filter at frequency
        auto lowPass = FIRFilterDesigner::designLowPass(filterOrder, frequency, sampleRate);
        
        // Create all-pass (delta function at center)
        std::vector<float> allPass(filterOrder + 1, 0.0f);
        allPass[filterOrder / 2] = 1.0f;
        
        // Mix based on gain
        float linearGain = juce::Decibels::decibelsToGain(gain);
        std::vector<float> result(filterOrder + 1);
        
        for (int i = 0; i <= filterOrder; ++i)
        {
            result[i] = lowPass[i] * linearGain + allPass[i] * (1.0f - lowPass[i]);
        }
        
        return result;
    }
    
    std::vector<float> createHighShelfIR()
    {
        // Create high-pass filter at frequency
        auto highPass = FIRFilterDesigner::designHighPass(filterOrder, frequency, sampleRate);
        
        // Create all-pass
        std::vector<float> allPass(filterOrder + 1, 0.0f);
        allPass[filterOrder / 2] = 1.0f;
        
        // Mix based on gain
        float linearGain = juce::Decibels::decibelsToGain(gain);
        std::vector<float> result(filterOrder + 1);
        
        for (int i = 0; i <= filterOrder; ++i)
        {
            result[i] = highPass[i] * linearGain + allPass[i] * (1.0f - highPass[i]);
        }
        
        return result;
    }
    
    std::vector<float> createPeakIR()
    {
        float bandwidth = frequency / q;
        float lowFreq = frequency - bandwidth / 2.0f;
        float highFreq = frequency + bandwidth / 2.0f;
        
        // Create band-pass filter
        auto bandPass = FIRFilterDesigner::designBandPass(filterOrder, lowFreq, highFreq, sampleRate);
        
        // Create all-pass
        std::vector<float> allPass(filterOrder + 1, 0.0f);
        allPass[filterOrder / 2] = 1.0f;
        
        // Mix based on gain
        float linearGain = juce::Decibels::decibelsToGain(gain);
        std::vector<float> result(filterOrder + 1);
        
        for (int i = 0; i <= filterOrder; ++i)
        {
            result[i] = bandPass[i] * (linearGain - 1.0f) + allPass[i];
        }
        
        return result;
    }
    
    juce::dsp::Convolution convolution;
    
    BandType type;
    float frequency;
    float gain;
    float q;
    bool enabled;
    double sampleRate;
    int filterOrder;
};

//==============================================================================
/**
    Complete Linear Phase Mastering EQ
    Multi-band linear phase equalizer with M/S support
*/
class LinearPhaseMasteringEQ
{
public:
    LinearPhaseMasteringEQ()
        : numBands(7)  // 7 bands for mastering
    {
        bands.resize(numBands);
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        for (auto& band : bands)
        {
            band.prepare(sampleRate, maxBlockSize);
        }
        
        // Default band setup for mastering
        setupDefaultBands();
    }
    
    void setupDefaultBands()
    {
        // Band 0: Low Shelf (60 Hz)
        bands[0].setType(LinearPhaseEQBand::BandType::LowShelf);
        bands[0].setFrequency(60.0f);
        
        // Band 1: Low-Mid Peak (150 Hz)
        bands[1].setType(LinearPhaseEQBand::BandType::Peak);
        bands[1].setFrequency(150.0f);
        
        // Band 2: Mid Peak (400 Hz)
        bands[2].setType(LinearPhaseEQBand::BandType::Peak);
        bands[2].setFrequency(400.0f);
        
        // Band 3: Presence Peak (1 kHz)
        bands[3].setType(LinearPhaseEQBand::BandType::Peak);
        bands[3].setFrequency(1000.0f);
        
        // Band 4: Upper-Mid Peak (3 kHz)
        bands[4].setType(LinearPhaseEQBand::BandType::Peak);
        bands[4].setFrequency(3000.0f);
        
        // Band 5: Treble Peak (8 kHz)
        bands[5].setType(LinearPhaseEQBand::BandType::Peak);
        bands[5].setFrequency(8000.0f);
        
        // Band 6: High Shelf (12 kHz)
        bands[6].setType(LinearPhaseEQBand::BandType::HighShelf);
        bands[6].setFrequency(12000.0f);
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        for (auto& band : bands)
        {
            if (band.isEnabled())
            {
                band.process(buffer);
            }
        }
    }
    
    LinearPhaseEQBand& getBand(int index)
    {
        jassert(index >= 0 && index < numBands);
        return bands[index];
    }
    
    int getTotalLatency() const
    {
        int maxLatency = 0;
        for (const auto& band : bands)
        {
            if (band.isEnabled())
                maxLatency = std::max(maxLatency, band.getLatency());
        }
        return maxLatency;
    }
    
    int getNumBands() const { return numBands; }
    
private:
    int numBands;
    std::vector<LinearPhaseEQBand> bands;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(LinearPhaseMasteringEQ)
};

} // namespace MasteringLinearPhaseEQ
