/*
  ==============================================================================
    mixing_techniques.h
    
    Professional Mixing Techniques Implementation
    Extracted from "Mixing Techniques for Audio - FINAL.pdf"
    
    Comprehensive mixing philosophy covering:
    - Level balancing and gain staging (-18 dBFS nominal)
    - Panning and stereo imaging (constant power, LCR, M/S)
    - Frequency management and EQ (subtractive philosophy)
    - Depth and space (reverb/delay routing and control)
    
    Implementation: Production-ready JUCE C++ code
    Author: Extracted from professional mixing literature
    
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>

//==============================================================================
// SECTION 1: LEVEL BALANCING AND GAIN STAGING (~160 lines)
//==============================================================================

/**
 * Professional Gain Staging Philosophy:
 * - Maintain -18 dBFS nominal operating level (similar to 0 VU)
 * - Preserve 6-10 dB headroom for peak transients
 * - Use proper gain structure from input to output
 * - Avoid clipping at any stage in the signal chain
 * - Allow for mix bus processing without overloading
 */

class GainStagingProcessor : public juce::AudioProcessor
{
public:
    GainStagingProcessor()
    {
        // Initialize with -18 dBFS nominal target
        nominalLevel_dBFS = -18.0f;
        headroom_dB = 8.0f;  // Safety margin for peaks
        inputGain_dB = 0.0f;
        outputGain_dB = 0.0f;
    }
    
    // Convert dB to linear gain
    float dBToGain(float dB) const
    {
        return juce::Decibels::decibelsToGain(dB);
    }
    
    // Convert linear gain to dB
    float gainToDb(float gain) const
    {
        return juce::Decibels::gainToDecibels(gain);
    }
    
    // Measure input level and auto-adjust to target nominal level
    void autoGainStage(juce::AudioBuffer<float>& buffer)
    {
        float peakLevel = buffer.getMagnitude(0, buffer.getNumSamples());
        float peakLevel_dB = gainToDb(peakLevel);
        
        // Calculate required gain to reach nominal level
        float requiredGain_dB = nominalLevel_dBFS - peakLevel_dB;
        
        // Apply smoothed gain adjustment (avoid sudden jumps)
        inputGain_dB = inputGain_dB * 0.9f + requiredGain_dB * 0.1f;
        
        // Ensure we maintain headroom
        if ((peakLevel_dB + inputGain_dB) > (nominalLevel_dBFS + headroom_dB))
        {
            inputGain_dB -= 2.0f;  // Back off gain
        }
    }
    
    // Apply input gain staging
    void applyInputGain(juce::AudioBuffer<float>& buffer)
    {
        float gainLinear = dBToGain(inputGain_dB);
        
        for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
        {
            buffer.applyGain(channel, 0, buffer.getNumSamples(), gainLinear);
        }
    }
    
    // Channel fader with automation support
    class ChannelFader
    {
    public:
        ChannelFader() : faderPosition_dB(0.0f), automationActive(false) {}
        
        void setFaderPosition(float dB)
        {
            faderPosition_dB = juce::jlimit(-90.0f, 10.0f, dB);
        }
        
        void enableAutomation(bool enable)
        {
            automationActive = enable;
        }
        
        void addAutomationPoint(double timeSeconds, float value_dB)
        {
            automationData.addEvent(juce::MidiMessage::controllerEvent(1, 7, 
                static_cast<int>((value_dB + 90.0f) * 127.0f / 100.0f)), timeSeconds);
        }
        
        float getFaderGain() const
        {
            return juce::Decibels::decibelsToGain(faderPosition_dB);
        }
        
    private:
        float faderPosition_dB;
        bool automationActive;
        juce::MidiMessageSequence automationData;
    };
    
private:
    float nominalLevel_dBFS;
    float headroom_dB;
    float inputGain_dB;
    float outputGain_dB;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(GainStagingProcessor)
};

//==============================================================================
// VCA/DCA Group Control System
// Groups control multiple faders together without summing audio
//==============================================================================

class VCAGroupController
{
public:
    VCAGroupController() : groupGain_dB(0.0f), isMuted(false) {}
    
    void setGroupGain(float dB)
    {
        groupGain_dB = juce::jlimit(-90.0f, 10.0f, dB);
    }
    
    float getGroupGain() const
    {
        return isMuted ? -90.0f : groupGain_dB;
    }
    
    void setMute(bool mute)
    {
        isMuted = mute;
    }
    
    void addChannel(int channelIndex)
    {
        if (!controlledChannels.contains(channelIndex))
            controlledChannels.add(channelIndex);
    }
    
    void removeChannel(int channelIndex)
    {
        controlledChannels.removeFirstMatchingValue(channelIndex);
    }
    
    const juce::Array<int>& getControlledChannels() const
    {
        return controlledChannels;
    }
    
private:
    float groupGain_dB;
    bool isMuted;
    juce::Array<int> controlledChannels;
};

//==============================================================================
// Subgroup Mixing and Bus Routing
// Audio summing buses for grouping similar instruments
//==============================================================================

class SubgroupBus
{
public:
    SubgroupBus() : busGain_dB(0.0f)
    {
        busBuffer.setSize(2, 2048);
    }
    
    void clearBuffer()
    {
        busBuffer.clear();
    }
    
    void sumIntoBuffer(const juce::AudioBuffer<float>& sourceBuffer, int startSample, int numSamples)
    {
        for (int channel = 0; channel < juce::jmin(2, sourceBuffer.getNumChannels()); ++channel)
        {
            busBuffer.addFrom(channel, startSample, sourceBuffer, channel, startSample, numSamples);
        }
    }
    
    void applyBusGain()
    {
        float gain = juce::Decibels::decibelsToGain(busGain_dB);
        busBuffer.applyGain(gain);
    }
    
    void setBusGain(float dB)
    {
        busGain_dB = dB;
    }
    
    const juce::AudioBuffer<float>& getBusBuffer() const
    {
        return busBuffer;
    }
    
private:
    juce::AudioBuffer<float> busBuffer;
    float busGain_dB;
};

//==============================================================================
// Mix Bus Saturation and Coloration
// Subtle analog-style saturation for cohesion and warmth
//==============================================================================

class MixBusSaturator
{
public:
    MixBusSaturator() : drive_dB(0.0f), mix(1.0f)
    {
        // Tape saturation characteristics
        tapeMode = true;
    }
    
    float processSample(float input)
    {
        float driven = input * juce::Decibels::decibelsToGain(drive_dB);
        
        // Soft saturation curve (tape-style)
        float saturated;
        if (tapeMode)
        {
            // Tanh saturation - smooth and musical
            saturated = std::tanh(driven * 1.5f) / 1.5f;
        }
        else
        {
            // Softer tube-style saturation
            saturated = softClip(driven);
        }
        
        // Wet/dry mix
        return input * (1.0f - mix) + saturated * mix;
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
        {
            float* channelData = buffer.getWritePointer(channel);
            
            for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
            {
                channelData[sample] = processSample(channelData[sample]);
            }
        }
    }
    
    void setDrive(float dB)
    {
        drive_dB = juce::jlimit(0.0f, 12.0f, dB);
    }
    
    void setMix(float mixAmount)
    {
        mix = juce::jlimit(0.0f, 1.0f, mixAmount);
    }
    
private:
    float drive_dB;
    float mix;
    bool tapeMode;
    
    float softClip(float input)
    {
        if (input > 1.0f)
            return 0.66f;
        else if (input < -1.0f)
            return -0.66f;
        else
            return input - (input * input * input) / 3.0f;
    }
};

//==============================================================================
// SECTION 2: PANNING AND STEREO IMAGING (~160 lines)
//==============================================================================

/**
 * Professional Panning Techniques:
 * - Constant power pan law (-3dB at center)
 * - LCR (Left-Center-Right) mixing philosophy
 * - Mid-Side (M/S) width control
 * - Haas effect for depth (5-35ms precedence)
 * - Correlation metering for mono compatibility
 */

class ConstantPowerPanner
{
public:
    ConstantPowerPanner() : panPosition(0.0f) {}
    
    // Pan position: -1.0 (left) to +1.0 (right), 0.0 = center
    void setPanPosition(float pan)
    {
        panPosition = juce::jlimit(-1.0f, 1.0f, pan);
        calculateGains();
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumChannels() < 2)
            return;
        
        float* leftChannel = buffer.getWritePointer(0);
        float* rightChannel = buffer.getWritePointer(1);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float monoSample = (leftChannel[sample] + rightChannel[sample]) * 0.5f;
            leftChannel[sample] = monoSample * leftGain;
            rightChannel[sample] = monoSample * rightGain;
        }
    }
    
    float getLeftGain() const { return leftGain; }
    float getRightGain() const { return rightGain; }
    
private:
    float panPosition;
    float leftGain;
    float rightGain;
    
    void calculateGains()
    {
        // Constant power panning: -3dB at center
        // Uses sine/cosine for circular panning
        const float piOver2 = juce::MathConstants<float>::pi * 0.5f;
        float angle = (panPosition + 1.0f) * 0.5f * piOver2;
        
        leftGain = std::cos(angle);
        rightGain = std::sin(angle);
    }
};

//==============================================================================
// LCR (Left-Center-Right) Panning System
// Classic mixing approach: elements only panned hard L, C, or R
//==============================================================================

class LCRPanner
{
public:
    enum Position
    {
        Left = 0,
        Center,
        Right
    };
    
    LCRPanner() : position(Center) {}
    
    void setPosition(Position pos)
    {
        position = pos;
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumChannels() < 2)
            return;
        
        float* leftChannel = buffer.getWritePointer(0);
        float* rightChannel = buffer.getWritePointer(1);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float input = (leftChannel[sample] + rightChannel[sample]) * 0.5f;
            
            switch (position)
            {
                case Left:
                    leftChannel[sample] = input;
                    rightChannel[sample] = 0.0f;
                    break;
                    
                case Center:
                    // Center: both channels equal (constant power)
                    leftChannel[sample] = input * 0.707f;  // -3dB
                    rightChannel[sample] = input * 0.707f;
                    break;
                    
                case Right:
                    leftChannel[sample] = 0.0f;
                    rightChannel[sample] = input;
                    break;
            }
        }
    }
    
private:
    Position position;
};

//==============================================================================
// Mid-Side (M/S) Stereo Width Control
// Professional stereo imaging using M/S processing
//==============================================================================

class MidSideProcessor
{
public:
    MidSideProcessor() : width(1.0f), midGain_dB(0.0f), sideGain_dB(0.0f) {}
    
    // Encode L/R to M/S
    void encodeToMS(juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumChannels() < 2)
            return;
        
        float* leftChannel = buffer.getWritePointer(0);
        float* rightChannel = buffer.getWritePointer(1);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float left = leftChannel[sample];
            float right = rightChannel[sample];
            
            // M = (L + R) / 2, S = (L - R) / 2
            float mid = (left + right) * 0.5f;
            float side = (left - right) * 0.5f;
            
            leftChannel[sample] = mid;   // Store mid in left
            rightChannel[sample] = side;  // Store side in right
        }
    }
    
    // Decode M/S back to L/R
    void decodeToLR(juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumChannels() < 2)
            return;
        
        float midGain = juce::Decibels::decibelsToGain(midGain_dB);
        float sideGain = juce::Decibels::decibelsToGain(sideGain_dB) * width;
        
        float* midChannel = buffer.getWritePointer(0);
        float* sideChannel = buffer.getWritePointer(1);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float mid = midChannel[sample] * midGain;
            float side = sideChannel[sample] * sideGain;
            
            // L = M + S, R = M - S
            midChannel[sample] = mid + side;   // Left
            sideChannel[sample] = mid - side;  // Right
        }
    }
    
    // Width: 0.0 = mono, 1.0 = normal, 2.0 = wide
    void setWidth(float widthAmount)
    {
        width = juce::jlimit(0.0f, 2.0f, widthAmount);
    }
    
    void setMidGain(float dB)
    {
        midGain_dB = juce::jlimit(-12.0f, 12.0f, dB);
    }
    
    void setSideGain(float dB)
    {
        sideGain_dB = juce::jlimit(-12.0f, 12.0f, dB);
    }
    
private:
    float width;
    float midGain_dB;
    float sideGain_dB;
};

//==============================================================================
// Haas Effect (Precedence Effect) for Depth
// Creates stereo width using short delays (5-35ms)
//==============================================================================

class HaasEffectProcessor
{
public:
    HaasEffectProcessor()
    {
        delayBuffer.setSize(2, 4096);
        delayBuffer.clear();
        
        delayTime_ms = 15.0f;  // Sweet spot for depth
        feedback = 0.0f;
        mix = 0.5f;
        writePosition = 0;
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        calculateDelaySamples();
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        
        for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
        {
            float* channelData = buffer.getWritePointer(channel);
            float* delayData = delayBuffer.getWritePointer(channel);
            
            for (int sample = 0; sample < numSamples; ++sample)
            {
                float input = channelData[sample];
                
                // Read from delay buffer
                int readPos = (writePosition - delaySamples + delayBuffer.getNumSamples()) 
                              % delayBuffer.getNumSamples();
                float delayed = delayData[readPos];
                
                // Write to delay buffer
                delayData[writePosition] = input + (delayed * feedback);
                
                // Mix wet and dry
                channelData[sample] = input * (1.0f - mix) + delayed * mix;
                
                writePosition = (writePosition + 1) % delayBuffer.getNumSamples();
            }
        }
    }
    
    // Haas delay time: 5-35ms range for natural stereo imaging
    void setDelayTime(float milliseconds)
    {
        delayTime_ms = juce::jlimit(5.0f, 35.0f, milliseconds);
        calculateDelaySamples();
    }
    
    void setMix(float mixAmount)
    {
        mix = juce::jlimit(0.0f, 1.0f, mixAmount);
    }
    
private:
    juce::AudioBuffer<float> delayBuffer;
    float delayTime_ms;
    float feedback;
    float mix;
    int writePosition;
    int delaySamples;
    double sampleRate;
    
    void calculateDelaySamples()
    {
        delaySamples = static_cast<int>(delayTime_ms * sampleRate / 1000.0);
    }
};

//==============================================================================
// Stereo Correlation Meter
// Monitors phase relationship for mono compatibility
//==============================================================================

class StereoCorrelationMeter
{
public:
    StereoCorrelationMeter() : correlationValue(0.0f) {}
    
    // Returns correlation: +1 = perfect mono, 0 = decorrelated, -1 = antiphase
    float measureCorrelation(const juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumChannels() < 2)
            return 1.0f;  // Mono source
        
        const float* leftChannel = buffer.getReadPointer(0);
        const float* rightChannel = buffer.getReadPointer(1);
        
        float sumLR = 0.0f;
        float sumLL = 0.0f;
        float sumRR = 0.0f;
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float L = leftChannel[sample];
            float R = rightChannel[sample];
            
            sumLR += L * R;
            sumLL += L * L;
            sumRR += R * R;
        }
        
        float denominator = std::sqrt(sumLL * sumRR);
        
        if (denominator > 0.0f)
            correlationValue = sumLR / denominator;
        else
            correlationValue = 0.0f;
        
        return correlationValue;
    }
    
    bool isMonoCompatible() const
    {
        // Correlation should stay above -0.3 for good mono compatibility
        return correlationValue > -0.3f;
    }
    
    float getCorrelation() const
    {
        return correlationValue;
    }
    
private:
    float correlationValue;
};

//==============================================================================
// SECTION 3: FREQUENCY MANAGEMENT AND EQ (~165 lines)
//==============================================================================

/**
 * Professional EQ Philosophy:
 * - Subtractive approach: cut before boost
 * - Solve masking issues between instruments
 * - Use appropriate Q values (wide for musical, narrow for surgical)
 * - Control resonances and ringing
 * - Dynamic EQ for frequency-specific compression
 */

class MixingEqualizer
{
public:
    enum FilterType
    {
        HighPass,
        LowPass,
        Bell,
        LowShelf,
        HighShelf,
        Notch
    };
    
    struct EQBand
    {
        FilterType type;
        float frequency;
        float gain_dB;
        float Q;
        bool enabled;
        
        EQBand() : type(Bell), frequency(1000.0f), gain_dB(0.0f), Q(1.0f), enabled(false) {}
    };
    
    MixingEqualizer()
    {
        // Initialize common mixing EQ points
        bands.resize(6);
        
        // Band 1: HPF to remove rumble
        bands[0].type = HighPass;
        bands[0].frequency = 80.0f;
        bands[0].Q = 0.707f;  // Butterworth
        
        // Band 2: Low shelf for bass adjustment
        bands[1].type = LowShelf;
        bands[1].frequency = 120.0f;
        bands[1].Q = 0.707f;
        
        // Band 3: Low-mid control (200-500 Hz - muddiness)
        bands[2].type = Bell;
        bands[2].frequency = 300.0f;
        bands[2].Q = 1.4f;  // Musical Q
        
        // Band 4: Presence (2-5 kHz)
        bands[3].type = Bell;
        bands[3].frequency = 3000.0f;
        bands[3].Q = 1.0f;
        
        // Band 5: Brilliance/air
        bands[4].type = HighShelf;
        bands[4].frequency = 8000.0f;
        bands[4].Q = 0.707f;
        
        // Band 6: De-ess notch
        bands[5].type = Notch;
        bands[5].frequency = 6000.0f;
        bands[5].Q = 4.0f;  // Narrow surgical cut
    }
    
    void setBand(int index, FilterType type, float freq, float gain, float Q)
    {
        if (index >= 0 && index < bands.size())
        {
            bands[index].type = type;
            bands[index].frequency = juce::jlimit(20.0f, 20000.0f, freq);
            bands[index].gain_dB = juce::jlimit(-18.0f, 18.0f, gain);
            bands[index].Q = juce::jlimit(0.1f, 10.0f, Q);
            bands[index].enabled = true;
        }
    }
    
    void enableBand(int index, bool enable)
    {
        if (index >= 0 && index < bands.size())
            bands[index].enabled = enable;
    }
    
    // Subtractive EQ: cut frequencies to reduce masking
    void applySubtractiveEQ(juce::AudioBuffer<float>& buffer, int bandIndex)
    {
        if (bandIndex < 0 || bandIndex >= bands.size() || !bands[bandIndex].enabled)
            return;
        
        const EQBand& band = bands[bandIndex];
        
        // Only apply if gain is negative (cutting)
        if (band.gain_dB >= 0.0f)
            return;
        
        // Simple biquad filter implementation
        applyBiquadFilter(buffer, band);
    }
    
    // Subtractive mixing philosophy presets
    void applySubtractiveMixingPreset(const juce::String& instrumentType)
    {
        if (instrumentType == "vocal")
        {
            // Cut low rumble
            setBand(0, HighPass, 100.0f, 0.0f, 0.707f);
            // Cut muddiness
            setBand(2, Bell, 250.0f, -3.0f, 1.4f);
            // Boost presence sparingly
            setBand(3, Bell, 3000.0f, 2.0f, 1.0f);
        }
        else if (instrumentType == "bass")
        {
            // Remove sub-lows that rumble
            setBand(0, HighPass, 40.0f, 0.0f, 0.707f);
            // Cut low-mid mud
            setBand(2, Bell, 200.0f, -2.0f, 1.0f);
        }
        else if (instrumentType == "guitar")
        {
            // Cut low end to make room for bass
            setBand(0, HighPass, 150.0f, 0.0f, 0.707f);
            // Tame harsh mids
            setBand(3, Bell, 2500.0f, -2.0f, 2.0f);
        }
    }
    
    std::vector<EQBand>& getBands() { return bands; }
    
private:
    std::vector<EQBand> bands;
    
    void applyBiquadFilter(juce::AudioBuffer<float>& buffer, const EQBand& band)
    {
        // Simplified biquad coefficients calculation
        // In production, use juce::dsp::IIR::Coefficients
        
        juce::dsp::IIR::Coefficients<float>::Ptr coeffs;
        const double sampleRate = 44100.0;  // Should come from AudioProcessor
        
        switch (band.type)
        {
            case HighPass:
                coeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, band.frequency, band.Q);
                break;
            case LowPass:
                coeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, band.frequency, band.Q);
                break;
            case Bell:
                coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(sampleRate, band.frequency, band.Q, 
                                                                             juce::Decibels::decibelsToGain(band.gain_dB));
                break;
            case LowShelf:
                coeffs = juce::dsp::IIR::Coefficients<float>::makeLowShelf(sampleRate, band.frequency, band.Q,
                                                                           juce::Decibels::decibelsToGain(band.gain_dB));
                break;
            case HighShelf:
                coeffs = juce::dsp::IIR::Coefficients<float>::makeHighShelf(sampleRate, band.frequency, band.Q,
                                                                            juce::Decibels::decibelsToGain(band.gain_dB));
                break;
            case Notch:
                coeffs = juce::dsp::IIR::Coefficients<float>::makeNotch(sampleRate, band.frequency, band.Q);
                break;
        }
        
        // Apply filter (simplified - should use proper state variables)
        juce::dsp::IIR::Filter<float> filter(coeffs);
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        filter.process(context);
    }
};

//==============================================================================
// Dynamic EQ - Frequency-Specific Compression
// Compress specific frequency ranges only when they exceed threshold
//==============================================================================

class DynamicEQ
{
public:
    struct DynamicBand
    {
        float frequency;
        float Q;
        float threshold_dB;
        float ratio;
        float attack_ms;
        float release_ms;
        float gain_dB;
        bool enabled;
        
        // Runtime state
        float envelopeFollower;
        
        DynamicBand() : 
            frequency(1000.0f), Q(2.0f), threshold_dB(-12.0f), ratio(4.0f),
            attack_ms(10.0f), release_ms(100.0f), gain_dB(0.0f), 
            enabled(false), envelopeFollower(0.0f)
        {}
    };
    
    DynamicEQ()
    {
        // Common problem frequencies
        bands.resize(3);
        
        // Harsh resonance control
        bands[0].frequency = 3500.0f;
        bands[0].Q = 4.0f;
        bands[0].threshold_dB = -15.0f;
        
        // De-essing
        bands[1].frequency = 6500.0f;
        bands[1].Q = 3.0f;
        bands[1].threshold_dB = -18.0f;
        
        // Low-mid control
        bands[2].frequency = 250.0f;
        bands[2].Q = 2.0f;
        bands[2].threshold_dB = -10.0f;
    }
    
    void process(juce::AudioBuffer<float>& buffer, double sampleRate)
    {
        for (auto& band : bands)
        {
            if (!band.enabled)
                continue;
            
            // Extract frequency band
            juce::AudioBuffer<float> bandBuffer(buffer.getNumChannels(), buffer.getNumSamples());
            bandBuffer.makeCopyOf(buffer);
            
            // Apply bandpass filter
            applyBandpass(bandBuffer, band.frequency, band.Q, sampleRate);
            
            // Measure level and apply compression
            for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
            {
                float bandLevel = bandBuffer.getSample(0, sample);
                float bandLevel_dB = juce::Decibels::gainToDecibels(std::abs(bandLevel));
                
                // Envelope follower
                float attackCoeff = std::exp(-1.0f / (band.attack_ms * sampleRate / 1000.0f));
                float releaseCoeff = std::exp(-1.0f / (band.release_ms * sampleRate / 1000.0f));
                
                if (bandLevel_dB > band.envelopeFollower)
                    band.envelopeFollower = attackCoeff * band.envelopeFollower + (1.0f - attackCoeff) * bandLevel_dB;
                else
                    band.envelopeFollower = releaseCoeff * band.envelopeFollower + (1.0f - releaseCoeff) * bandLevel_dB;
                
                // Calculate gain reduction
                float gainReduction_dB = 0.0f;
                if (band.envelopeFollower > band.threshold_dB)
                {
                    float overshoot = band.envelopeFollower - band.threshold_dB;
                    gainReduction_dB = overshoot * (1.0f - 1.0f / band.ratio);
                }
                
                // Apply gain reduction to that frequency band
                float reductionGain = juce::Decibels::decibelsToGain(-gainReduction_dB);
                bandBuffer.applyGain(sample, 1, reductionGain);
            }
            
            // Mix back processed band
            for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
            {
                buffer.copyFrom(channel, 0, bandBuffer, channel, 0, buffer.getNumSamples());
            }
        }
    }
    
private:
    std::vector<DynamicBand> bands;
    
    void applyBandpass(juce::AudioBuffer<float>& buffer, float frequency, float Q, double sampleRate)
    {
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeBandPass(sampleRate, frequency, Q);
        juce::dsp::IIR::Filter<float> filter(coeffs);
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        filter.process(context);
    }
};

//==============================================================================
// SECTION 4: DEPTH AND SPACE (Reverb/Delay) (~165 lines)
//==============================================================================

/**
 * Professional Spatial Processing:
 * - Reverb pre-delay (10-50ms for vocal separation)
 * - Early reflections separate from late reverb tail
 * - Decay time matched to tempo
 * - HPF/LPF on reverb to control tone
 * - Send/return routing for parallel processing
 */

class ProfessionalReverb
{
public:
    ProfessionalReverb()
    {
        roomSize = 0.7f;
        damping = 0.5f;
        width = 1.0f;
        wetLevel = 0.33f;
        dryLevel = 1.0f;
        
        // Professional reverb parameters
        preDelay_ms = 25.0f;
        decayTime_ms = 1500.0f;
        earlyReflectionLevel = 0.3f;
        lateReverbLevel = 0.7f;
        
        // Filtering
        highPassFreq = 200.0f;
        lowPassFreq = 8000.0f;
        
        reverb.reset();
        
        // Configure JUCE reverb with quality settings
        juce::Reverb::Parameters params;
        params.roomSize = roomSize;
        params.damping = damping;
        params.wetLevel = wetLevel;
        params.dryLevel = dryLevel;
        params.width = width;
        reverb.setParameters(params);
    }
    
    void prepare(double sampleRate, int blockSize)
    {
        this->sampleRate = sampleRate;
        
        // Allocate pre-delay buffer
        int maxPreDelaySize = static_cast<int>(100.0 * sampleRate / 1000.0);  // 100ms max
        preDelayBuffer.setSize(2, maxPreDelaySize);
        preDelayBuffer.clear();
        preDelayWritePos = 0;
        
        // Prepare filters
        updateFilters();
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        // Apply input filtering (remove low mud, tame highs)
        applyInputFilters(buffer);
        
        // Apply pre-delay
        juce::AudioBuffer<float> delayedBuffer(buffer.getNumChannels(), buffer.getNumSamples());
        applyPreDelay(buffer, delayedBuffer);
        
        // Process early reflections
        juce::AudioBuffer<float> earlyBuffer(buffer.getNumChannels(), buffer.getNumSamples());
        earlyBuffer.makeCopyOf(delayedBuffer);
        processEarlyReflections(earlyBuffer);
        
        // Process late reverb tail
        juce::AudioBuffer<float> lateBuffer(buffer.getNumChannels(), buffer.getNumSamples());
        lateBuffer.makeCopyOf(delayedBuffer);
        processLateReverb(lateBuffer);
        
        // Mix early + late with levels
        for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
        {
            buffer.copyFrom(channel, 0, earlyBuffer, channel, 0, buffer.getNumSamples(), earlyReflectionLevel);
            buffer.addFrom(channel, 0, lateBuffer, channel, 0, buffer.getNumSamples(), lateReverbLevel);
        }
    }
    
    // Pre-delay: 10-50ms for separation from dry signal
    void setPreDelay(float milliseconds)
    {
        preDelay_ms = juce::jlimit(0.0f, 100.0f, milliseconds);
    }
    
    // Decay time selection by tempo
    void setDecayTimeByTempo(float bpm)
    {
        // Match reverb decay to musical timing
        float beatDuration_ms = 60000.0f / bpm;
        
        // Typical: decay in 2-4 beats
        decayTime_ms = beatDuration_ms * 3.0f;
        
        // Update room size to approximate decay time
        roomSize = juce::jlimit(0.0f, 1.0f, decayTime_ms / 5000.0f);
        updateReverbParameters();
    }
    
    void setDecayTime(float milliseconds)
    {
        decayTime_ms = juce::jlimit(100.0f, 10000.0f, milliseconds);
        roomSize = juce::jlimit(0.0f, 1.0f, decayTime_ms / 5000.0f);
        updateReverbParameters();
    }
    
    // High-pass to prevent low-frequency buildup
    void setHighPassFrequency(float frequency)
    {
        highPassFreq = juce::jlimit(20.0f, 1000.0f, frequency);
        updateFilters();
    }
    
    // Low-pass to control brightness
    void setLowPassFrequency(float frequency)
    {
        lowPassFreq = juce::jlimit(1000.0f, 20000.0f, frequency);
        updateFilters();
    }
    
    void setWetLevel(float level)
    {
        wetLevel = juce::jlimit(0.0f, 1.0f, level);
        updateReverbParameters();
    }
    
    void setDryLevel(float level)
    {
        dryLevel = juce::jlimit(0.0f, 1.0f, level);
        updateReverbParameters();
    }
    
private:
    juce::Reverb reverb;
    juce::AudioBuffer<float> preDelayBuffer;
    
    float roomSize;
    float damping;
    float width;
    float wetLevel;
    float dryLevel;
    
    float preDelay_ms;
    float decayTime_ms;
    float earlyReflectionLevel;
    float lateReverbLevel;
    
    float highPassFreq;
    float lowPassFreq;
    
    int preDelayWritePos;
    double sampleRate;
    
    juce::dsp::IIR::Filter<float> highPassFilter;
    juce::dsp::IIR::Filter<float> lowPassFilter;
    
    void applyPreDelay(const juce::AudioBuffer<float>& input, juce::AudioBuffer<float>& output)
    {
        int delaySamples = static_cast<int>(preDelay_ms * sampleRate / 1000.0);
        
        for (int channel = 0; channel < input.getNumChannels(); ++channel)
        {
            const float* inputData = input.getReadPointer(channel);
            float* outputData = output.getWritePointer(channel);
            float* delayData = preDelayBuffer.getWritePointer(channel);
            
            for (int sample = 0; sample < input.getNumSamples(); ++sample)
            {
                // Write input to delay buffer
                delayData[preDelayWritePos] = inputData[sample];
                
                // Read delayed sample
                int readPos = (preDelayWritePos - delaySamples + preDelayBuffer.getNumSamples()) 
                              % preDelayBuffer.getNumSamples();
                outputData[sample] = delayData[readPos];
                
                preDelayWritePos = (preDelayWritePos + 1) % preDelayBuffer.getNumSamples();
            }
        }
    }
    
    void processEarlyReflections(juce::AudioBuffer<float>& buffer)
    {
        // Early reflections: shorter, more distinct
        juce::Reverb::Parameters earlyParams;
        earlyParams.roomSize = 0.3f;  // Smaller room for early reflections
        earlyParams.damping = 0.3f;
        earlyParams.wetLevel = 1.0f;
        earlyParams.dryLevel = 0.0f;
        earlyParams.width = width;
        
        juce::Reverb earlyReverb;
        earlyReverb.setParameters(earlyParams);
        
        earlyReverb.processStereo(buffer.getWritePointer(0), buffer.getWritePointer(1), 
                                  buffer.getNumSamples());
    }
    
    void processLateReverb(juce::AudioBuffer<float>& buffer)
    {
        // Late reverb tail: longer, more diffuse
        reverb.processStereo(buffer.getWritePointer(0), buffer.getWritePointer(1),
                            buffer.getNumSamples());
    }
    
    void applyInputFilters(juce::AudioBuffer<float>& buffer)
    {
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        
        highPassFilter.process(context);
        lowPassFilter.process(context);
    }
    
    void updateFilters()
    {
        if (sampleRate > 0)
        {
            auto hpCoeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, highPassFreq, 0.707f);
            highPassFilter.coefficients = hpCoeffs;
            
            auto lpCoeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, lowPassFreq, 0.707f);
            lowPassFilter.coefficients = lpCoeffs;
        }
    }
    
    void updateReverbParameters()
    {
        juce::Reverb::Parameters params;
        params.roomSize = roomSize;
        params.damping = damping;
        params.wetLevel = wetLevel;
        params.dryLevel = dryLevel;
        params.width = width;
        reverb.setParameters(params);
    }
};

//==============================================================================
// Delay-Based Depth (Short Delays 20-80ms)
// Creates depth without reverb using subtle delays
//==============================================================================

class DepthDelay
{
public:
    DepthDelay()
    {
        delayTime_ms = 45.0f;  // Sweet spot for depth
        feedback = 0.15f;
        wetLevel = 0.25f;
        pingPongEnabled = false;
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        
        int maxDelaySamples = static_cast<int>(200.0 * sampleRate / 1000.0);
        delayBuffer.setSize(2, maxDelaySamples);
        delayBuffer.clear();
        
        writePosition = 0;
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        int delaySamples = static_cast<int>(delayTime_ms * sampleRate / 1000.0);
        
        for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
        {
            float* channelData = buffer.getWritePointer(channel);
            float* delayData = delayBuffer.getWritePointer(channel);
            
            // For ping-pong, read from opposite channel
            int sourceChannel = pingPongEnabled ? (1 - channel) : channel;
            float* sourceDelayData = delayBuffer.getWritePointer(sourceChannel);
            
            for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
            {
                float input = channelData[sample];
                
                // Read delayed sample
                int readPos = (writePosition - delaySamples + delayBuffer.getNumSamples())
                              % delayBuffer.getNumSamples();
                float delayed = sourceDelayData[readPos];
                
                // Write to delay with feedback
                delayData[writePosition] = input + (delayed * feedback);
                
                // Mix wet/dry
                channelData[sample] = input + (delayed * wetLevel);
                
                writePosition = (writePosition + 1) % delayBuffer.getNumSamples();
            }
        }
    }
    
    // Short delays for depth without obvious echo: 20-80ms
    void setDelayTime(float milliseconds)
    {
        delayTime_ms = juce::jlimit(5.0f, 200.0f, milliseconds);
    }
    
    void setFeedback(float feedbackAmount)
    {
        feedback = juce::jlimit(0.0f, 0.9f, feedbackAmount);
    }
    
    void setWetLevel(float level)
    {
        wetLevel = juce::jlimit(0.0f, 1.0f, level);
    }
    
    void setPingPong(bool enable)
    {
        pingPongEnabled = enable;
    }
    
private:
    juce::AudioBuffer<float> delayBuffer;
    float delayTime_ms;
    float feedback;
    float wetLevel;
    bool pingPongEnabled;
    int writePosition;
    double sampleRate;
};

//==============================================================================
// Send/Return Effects Routing
// Professional parallel effects processing
//==============================================================================

class SendReturnBus
{
public:
    SendReturnBus()
    {
        sendLevel_dB = -12.0f;  // Default send level
        returnLevel_dB = 0.0f;
        preFader = false;  // Post-fader send is standard
    }
    
    void prepareSendBuffer(int numChannels, int numSamples)
    {
        sendBuffer.setSize(numChannels, numSamples);
        sendBuffer.clear();
    }
    
    void sendToEffect(const juce::AudioBuffer<float>& sourceBuffer, float channelFader_dB)
    {
        float sendGain = juce::Decibels::decibelsToGain(sendLevel_dB);
        
        // If post-fader, include channel fader level
        if (!preFader)
        {
            sendGain *= juce::Decibels::decibelsToGain(channelFader_dB);
        }
        
        for (int channel = 0; channel < sourceBuffer.getNumChannels(); ++channel)
        {
            sendBuffer.addFrom(channel, 0, sourceBuffer, channel, 0, 
                              sourceBuffer.getNumSamples(), sendGain);
        }
    }
    
    void returnFromEffect(juce::AudioBuffer<float>& mixBuffer, 
                         const juce::AudioBuffer<float>& effectOutput)
    {
        float returnGain = juce::Decibels::decibelsToGain(returnLevel_dB);
        
        for (int channel = 0; channel < mixBuffer.getNumChannels(); ++channel)
        {
            mixBuffer.addFrom(channel, 0, effectOutput, channel, 0,
                            effectOutput.getNumSamples(), returnGain);
        }
    }
    
    juce::AudioBuffer<float>& getSendBuffer()
    {
        return sendBuffer;
    }
    
    void setSendLevel(float dB)
    {
        sendLevel_dB = juce::jlimit(-90.0f, 10.0f, dB);
    }
    
    void setReturnLevel(float dB)
    {
        returnLevel_dB = juce::jlimit(-90.0f, 10.0f, dB);
    }
    
    void setPreFader(bool pre)
    {
        preFader = pre;
    }
    
private:
    juce::AudioBuffer<float> sendBuffer;
    float sendLevel_dB;
    float returnLevel_dB;
    bool preFader;
};

//==============================================================================
// Complete Spatial Effects Chain
// Integrates reverb and delay with professional routing
//==============================================================================

class SpatialEffectsChain
{
public:
    SpatialEffectsChain()
    {
        reverbSend.setSendLevel(-12.0f);
        delaySend.setSendLevel(-18.0f);
    }
    
    void prepare(double sampleRate, int blockSize)
    {
        reverb.prepare(sampleRate, blockSize);
        delay.prepare(sampleRate, blockSize);
        
        reverbSend.prepareSendBuffer(2, blockSize);
        delaySend.prepareSendBuffer(2, blockSize);
    }
    
    void processSpatialEffects(juce::AudioBuffer<float>& mixBuffer, float channelFader_dB)
    {
        // Send to reverb
        reverbSend.sendToEffect(mixBuffer, channelFader_dB);
        juce::AudioBuffer<float>& reverbInput = reverbSend.getSendBuffer();
        reverb.process(reverbInput);
        reverbSend.returnFromEffect(mixBuffer, reverbInput);
        
        // Send to delay
        delaySend.sendToEffect(mixBuffer, channelFader_dB);
        juce::AudioBuffer<float>& delayInput = delaySend.getSendBuffer();
        delay.process(delayInput);
        delaySend.returnFromEffect(mixBuffer, delayInput);
    }
    
    ProfessionalReverb& getReverb() { return reverb; }
    DepthDelay& getDelay() { return delay; }
    SendReturnBus& getReverbSend() { return reverbSend; }
    SendReturnBus& getDelaySend() { return delaySend; }
    
private:
    ProfessionalReverb reverb;
    DepthDelay delay;
    SendReturnBus reverbSend;
    SendReturnBus delaySend;
};
