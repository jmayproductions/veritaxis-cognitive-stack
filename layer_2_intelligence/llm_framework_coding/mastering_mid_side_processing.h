/*
  ==============================================================================
    MID/SIDE PROCESSING - Professional M/S Mastering Toolkit
    
    Mid/Side processing allows independent control of center (Mid) and 
    stereo width (Side) components for surgical mastering adjustments.
    
    Features:
    - M/S encoder/decoder with perfect reconstruction
    - Independent M/S EQ
    - Independent M/S compression
    - Stereo width control
    - Phase correlation metering
    - Mono compatibility checking
    
    References:
    - Bob Katz "Mastering Audio" - M/S Processing chapter
    - Michael Gerzon - Stereo theory and applications
    
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <cmath>
#include <vector>

namespace MasteringMidSide
{

//==============================================================================
/**
    M/S Encoder - Converts L/R to Mid/Side
    Mid = (L + R) / 2
    Side = (L - R) / 2
*/
class MSEncoder
{
public:
    static void encode(float left, float right, float& mid, float& side)
    {
        mid = (left + right) * 0.5f;
        side = (left - right) * 0.5f;
    }
    
    static void encodeBuffer(const juce::AudioBuffer<float>& inputLR,
                            juce::AudioBuffer<float>& outputMS)
    {
        jassert(inputLR.getNumChannels() >= 2);
        jassert(outputMS.getNumChannels() >= 2);
        
        const int numSamples = inputLR.getNumSamples();
        const float* left = inputLR.getReadPointer(0);
        const float* right = inputLR.getReadPointer(1);
        float* mid = outputMS.getWritePointer(0);
        float* side = outputMS.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            mid[i] = (left[i] + right[i]) * 0.5f;
            side[i] = (left[i] - right[i]) * 0.5f;
        }
    }
};

//==============================================================================
/**
    M/S Decoder - Converts Mid/Side back to L/R
    Left = Mid + Side
    Right = Mid - Side
*/
class MSDecoder
{
public:
    static void decode(float mid, float side, float& left, float& right)
    {
        left = mid + side;
        right = mid - side;
    }
    
    static void decodeBuffer(const juce::AudioBuffer<float>& inputMS,
                            juce::AudioBuffer<float>& outputLR)
    {
        jassert(inputMS.getNumChannels() >= 2);
        jassert(outputLR.getNumChannels() >= 2);
        
        const int numSamples = inputMS.getNumSamples();
        const float* mid = inputMS.getReadPointer(0);
        const float* side = inputMS.getReadPointer(1);
        float* left = outputLR.getWritePointer(0);
        float* right = outputLR.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            left[i] = mid[i] + side[i];
            right[i] = mid[i] - side[i];
        }
    }
};

//==============================================================================
/**
    Stereo Width Control
    Adjusts the balance between Mid and Side components
    Width = 0: Mono (Side = 0)
    Width = 1: Normal stereo
    Width > 1: Enhanced width (Side amplified)
*/
class StereoWidthControl
{
public:
    StereoWidthControl()
        : width(1.0f)
    {
    }
    
    void setWidth(float newWidth)
    {
        // 0.0 = mono, 1.0 = normal, 2.0 = double width
        width = juce::jlimit(0.0f, 2.0f, newWidth);
    }
    
    float getWidth() const { return width; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        jassert(buffer.getNumChannels() >= 2);
        
        const int numSamples = buffer.getNumSamples();
        float* left = buffer.getWritePointer(0);
        float* right = buffer.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Convert to M/S
            float mid = (left[i] + right[i]) * 0.5f;
            float side = (left[i] - right[i]) * 0.5f;
            
            // Apply width control to side
            side *= width;
            
            // Convert back to L/R
            left[i] = mid + side;
            right[i] = mid - side;
        }
    }
    
private:
    float width;
};

//==============================================================================
/**
    Phase Correlation Meter
    Measures stereo phase relationship
    +1.0 = Perfect correlation (mono)
    0.0 = Uncorrelated (wide stereo)
    -1.0 = Perfect anti-correlation (phase reversed)
*/
class PhaseCorrelationMeter
{
public:
    PhaseCorrelationMeter()
        : correlation(0.0f)
        , integrationTime(0.3f)
    {
    }
    
    void prepare(double sampleRate)
    {
        // Integration window for correlation measurement
        windowSize = static_cast<int>(sampleRate * integrationTime);
        leftBuffer.resize(windowSize, 0.0f);
        rightBuffer.resize(windowSize, 0.0f);
        bufferIndex = 0;
    }
    
    void process(const juce::AudioBuffer<float>& buffer)
    {
        jassert(buffer.getNumChannels() >= 2);
        
        const int numSamples = buffer.getNumSamples();
        const float* left = buffer.getReadPointer(0);
        const float* right = buffer.getReadPointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Store samples in circular buffer
            leftBuffer[bufferIndex] = left[i];
            rightBuffer[bufferIndex] = right[i];
            bufferIndex = (bufferIndex + 1) % windowSize;
        }
        
        // Calculate correlation
        updateCorrelation();
    }
    
    float getCorrelation() const
    {
        return correlation.load();
    }
    
    bool isMonoCompatible() const
    {
        // Warn if correlation is negative (phase issues)
        return correlation.load() >= -0.3f;
    }
    
    void reset()
    {
        std::fill(leftBuffer.begin(), leftBuffer.end(), 0.0f);
        std::fill(rightBuffer.begin(), rightBuffer.end(), 0.0f);
        bufferIndex = 0;
        correlation = 0.0f;
    }
    
private:
    void updateCorrelation()
    {
        double sumLR = 0.0;
        double sumLL = 0.0;
        double sumRR = 0.0;
        
        for (int i = 0; i < windowSize; ++i)
        {
            float l = leftBuffer[i];
            float r = rightBuffer[i];
            
            sumLR += l * r;
            sumLL += l * l;
            sumRR += r * r;
        }
        
        double denominator = std::sqrt(sumLL * sumRR);
        if (denominator > 0.0)
        {
            correlation = static_cast<float>(sumLR / denominator);
        }
        else
        {
            correlation = 0.0f;
        }
        
        // Clamp to valid range
        correlation = juce::jlimit(-1.0f, 1.0f, correlation.load());
    }
    
    std::vector<float> leftBuffer;
    std::vector<float> rightBuffer;
    int windowSize;
    int bufferIndex;
    float integrationTime;
    std::atomic<float> correlation;
};

//==============================================================================
/**
    Independent M/S EQ
    Allows different EQ curves for Mid and Side channels
*/
class MSEqualizerBand
{
public:
    enum class FilterType
    {
        LowShelf,
        HighShelf,
        Peak,
        LowPass,
        HighPass
    };
    
    MSEqualizerBand()
        : type(FilterType::Peak)
        , frequency(1000.0f)
        , gain(0.0f)
        , q(0.707f)
        , enabled(false)
    {
    }
    
    void prepare(double sampleRate)
    {
        midFilter.prepare({sampleRate, 512, 1});
        sideFilter.prepare({sampleRate, 512, 1});
        updateCoefficients(sampleRate);
    }
    
    void setType(FilterType newType)
    {
        type = newType;
    }
    
    void setFrequency(float freq)
    {
        frequency = juce::jlimit(20.0f, 20000.0f, freq);
    }
    
    void setGain(float gainDB)
    {
        gain = juce::jlimit(-24.0f, 24.0f, gainDB);
    }
    
    void setQ(float qValue)
    {
        q = juce::jlimit(0.1f, 10.0f, qValue);
    }
    
    void setEnabled(bool shouldBeEnabled)
    {
        enabled = shouldBeEnabled;
    }
    
    void updateCoefficients(double sampleRate)
    {
        auto coeffs = makeCoefficients(sampleRate);
        
        *midFilter.state = *coeffs;
        *sideFilter.state = *coeffs;
    }
    
    void processMid(juce::AudioBuffer<float>& midBuffer)
    {
        if (!enabled) return;
        
        juce::dsp::AudioBlock<float> block(midBuffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        midFilter.process(context);
    }
    
    void processSide(juce::AudioBuffer<float>& sideBuffer)
    {
        if (!enabled) return;
        
        juce::dsp::AudioBlock<float> block(sideBuffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        sideFilter.process(context);
    }
    
private:
    juce::dsp::IIR::Coefficients<float>::Ptr makeCoefficients(double sampleRate)
    {
        float linearGain = juce::Decibels::decibelsToGain(gain);
        
        switch (type)
        {
            case FilterType::LowShelf:
                return juce::dsp::IIR::Coefficients<float>::makeLowShelf(sampleRate, frequency, q, linearGain);
            
            case FilterType::HighShelf:
                return juce::dsp::IIR::Coefficients<float>::makeHighShelf(sampleRate, frequency, q, linearGain);
            
            case FilterType::Peak:
                return juce::dsp::IIR::Coefficients<float>::makePeakFilter(sampleRate, frequency, q, linearGain);
            
            case FilterType::LowPass:
                return juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, frequency, q);
            
            case FilterType::HighPass:
                return juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, frequency, q);
            
            default:
                return juce::dsp::IIR::Coefficients<float>::makePeakFilter(sampleRate, frequency, q, linearGain);
        }
    }
    
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> midFilter;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>,
                                    juce::dsp::IIR::Coefficients<float>> sideFilter;
    
    FilterType type;
    float frequency;
    float gain;
    float q;
    bool enabled;
};

//==============================================================================
/**
    Complete M/S Processing System
    Encode → Process Mid/Side independently → Decode
*/
class MSProcessor
{
public:
    MSProcessor()
    {
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        msBuffer.setSize(2, samplesPerBlock);
        
        widthControl.setWidth(1.0f);
        phaseCorrelation.prepare(sampleRate);
        
        // Prepare EQ bands (example: 5-band)
        for (int i = 0; i < 5; ++i)
        {
            midEQBands[i].prepare(sampleRate);
            sideEQBands[i].prepare(sampleRate);
        }
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        jassert(buffer.getNumChannels() >= 2);
        
        const int numSamples = buffer.getNumSamples();
        
        // Encode L/R to M/S
        MSEncoder::encodeBuffer(buffer, msBuffer);
        
        // Create separate Mid and Side buffers
        juce::AudioBuffer<float> midBuffer(1, numSamples);
        juce::AudioBuffer<float> sideBuffer(1, numSamples);
        
        midBuffer.copyFrom(0, 0, msBuffer, 0, 0, numSamples);
        sideBuffer.copyFrom(0, 0, msBuffer, 1, 0, numSamples);
        
        // Process Mid channel
        for (auto& band : midEQBands)
            band.processMid(midBuffer);
        
        // Process Side channel
        for (auto& band : sideEQBands)
            band.processSide(sideBuffer);
        
        // Copy processed M/S back
        msBuffer.copyFrom(0, 0, midBuffer, 0, 0, numSamples);
        msBuffer.copyFrom(1, 0, sideBuffer, 0, 0, numSamples);
        
        // Decode M/S back to L/R
        MSDecoder::decodeBuffer(msBuffer, buffer);
        
        // Apply width control
        widthControl.process(buffer);
        
        // Update phase correlation meter
        phaseCorrelation.process(buffer);
    }
    
    // Accessors
    StereoWidthControl& getWidthControl() { return widthControl; }
    const PhaseCorrelationMeter& getPhaseCorrelation() const { return phaseCorrelation; }
    
    MSEqualizerBand& getMidEQBand(int index) 
    { 
        jassert(index >= 0 && index < 5);
        return midEQBands[index]; 
    }
    
    MSEqualizerBand& getSideEQBand(int index) 
    { 
        jassert(index >= 0 && index < 5);
        return sideEQBands[index]; 
    }
    
private:
    juce::AudioBuffer<float> msBuffer;
    
    StereoWidthControl widthControl;
    PhaseCorrelationMeter phaseCorrelation;
    
    MSEqualizerBand midEQBands[5];
    MSEqualizerBand sideEQBands[5];
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(MSProcessor)
};

} // namespace MasteringMidSide
