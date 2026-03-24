/*
  ==============================================================================
    DELAY_EFFECTS_COMPLETE.H
    Production-Ready Delay Effect Implementations
    
    Contains:
    1. BASIC_DELAYS - Simple, ping-pong, multi-tap, feedback networks
    2. MODULATED_DELAYS - Chorus, flanger, phaser with LFO modulation
    3. TAPE_DELAYS - Vintage tape simulation with wow/flutter
    4. RHYTHMIC_DELAYS - BPM-synced delays with musical timing
    
    Dependencies: JUCE Framework
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <cmath>

//==============================================================================
// SECTION 1: BASIC DELAYS
//==============================================================================

/**
 * Simple Delay Line - Fundamental building block for all delay effects
 */
class SimpleDelayLine
{
public:
    SimpleDelayLine() : writeIndex(0) {}
    
    void prepare(double sampleRate, double maxDelaySeconds = 2.0)
    {
        bufferSize = static_cast<int>(sampleRate * maxDelaySeconds);
        buffer.resize(bufferSize);
        std::fill(buffer.begin(), buffer.end(), 0.0f);
        writeIndex = 0;
    }
    
    void write(float sample)
    {
        buffer[writeIndex] = sample;
        writeIndex = (writeIndex + 1) % bufferSize;
    }
    
    float read(int delaySamples) const
    {
        int readIndex = writeIndex - delaySamples;
        while (readIndex < 0) readIndex += bufferSize;
        return buffer[readIndex % bufferSize];
    }
    
    // Fractional delay with linear interpolation
    float readFractional(double delaySamples) const
    {
        int delayInt = static_cast<int>(delaySamples);
        float fraction = delaySamples - delayInt;
        
        float sample1 = read(delayInt);
        float sample2 = read(delayInt + 1);
        
        return sample1 + fraction * (sample2 - sample1);
    }
    
private:
    std::vector<float> buffer;
    int bufferSize;
    int writeIndex;
};

/**
 * Stereo Delay - Basic delay with independent left/right channels
 */
class StereoDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        leftDelay.prepare(sampleRate, 2.0);
        rightDelay.prepare(sampleRate, 2.0);
    }
    
    void setDelayTime(float leftMs, float rightMs)
    {
        leftDelaySamples = (leftMs / 1000.0) * sampleRate;
        rightDelaySamples = (rightMs / 1000.0) * sampleRate;
    }
    
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    void process(float& left, float& right)
    {
        // Read delayed samples
        float delayedLeft = leftDelay.readFractional(leftDelaySamples);
        float delayedRight = rightDelay.readFractional(rightDelaySamples);
        
        // Write input + feedback
        leftDelay.write(left + delayedLeft * feedback);
        rightDelay.write(right + delayedRight * feedback);
        
        // Mix dry/wet
        left = left * (1.0f - mix) + delayedLeft * mix;
        right = right * (1.0f - mix) + delayedRight * mix;
    }
    
private:
    SimpleDelayLine leftDelay, rightDelay;
    double sampleRate = 44100.0;
    double leftDelaySamples = 0.0, rightDelaySamples = 0.0;
    float feedback = 0.5f;
    float mix = 0.5f;
};

/**
 * Ping-Pong Delay - Alternating stereo delay effect
 */
class PingPongDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        leftDelay.prepare(sampleRate, 2.0);
        rightDelay.prepare(sampleRate, 2.0);
    }
    
    void setDelayTime(float ms)
    {
        delaySamples = (ms / 1000.0) * sampleRate;
    }
    
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    void setStereoWidth(float width) { stereoWidth = juce::jlimit(0.0f, 1.0f, width); }
    
    void process(float& left, float& right)
    {
        // Read delayed samples
        float delayedLeft = leftDelay.readFractional(delaySamples);
        float delayedRight = rightDelay.readFractional(delaySamples);
        
        // Cross-feedback creates ping-pong effect
        leftDelay.write(left + delayedRight * feedback * stereoWidth);
        rightDelay.write(right + delayedLeft * feedback * stereoWidth);
        
        // Mix output
        left = left * (1.0f - mix) + delayedLeft * mix;
        right = right * (1.0f - mix) + delayedRight * mix;
    }
    
private:
    SimpleDelayLine leftDelay, rightDelay;
    double sampleRate = 44100.0;
    double delaySamples = 0.0;
    float feedback = 0.5f;
    float mix = 0.5f;
    float stereoWidth = 1.0f;
};

/**
 * Multi-Tap Delay - Multiple delay taps with independent timing
 */
class MultiTapDelay
{
public:
    struct TapConfig
    {
        float delayMs;
        float gain;
        float pan; // -1.0 (left) to 1.0 (right)
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        delayLine.prepare(sampleRate, 4.0);
    }
    
    void setTaps(const std::vector<TapConfig>& newTaps)
    {
        taps = newTaps;
    }
    
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.9f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    void process(float& left, float& right)
    {
        float inputMono = (left + right) * 0.5f;
        
        // Accumulate all taps
        float wetLeft = 0.0f, wetRight = 0.0f;
        
        for (const auto& tap : taps)
        {
            double delaySamples = (tap.delayMs / 1000.0) * sampleRate;
            float delayed = delayLine.readFractional(delaySamples);
            
            // Pan the tap
            float panLeft = std::sqrt((1.0f - tap.pan) * 0.5f);
            float panRight = std::sqrt((1.0f + tap.pan) * 0.5f);
            
            wetLeft += delayed * tap.gain * panLeft;
            wetRight += delayed * tap.gain * panRight;
        }
        
        // Write to delay line with feedback
        delayLine.write(inputMono + (wetLeft + wetRight) * 0.5f * feedback);
        
        // Mix dry/wet
        left = left * (1.0f - mix) + wetLeft * mix;
        right = right * (1.0f - mix) + wetRight * mix;
    }
    
private:
    SimpleDelayLine delayLine;
    std::vector<TapConfig> taps;
    double sampleRate = 44100.0;
    float feedback = 0.3f;
    float mix = 0.5f;
};

/**
 * Feedback Delay Network - Complex spatial delay effect
 */
class FeedbackDelayNetwork
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // 4 delay lines with prime-number lengths to avoid periodicity
        delays.resize(4);
        delays[0].prepare(sampleRate, 0.5);
        delays[1].prepare(sampleRate, 0.5);
        delays[2].prepare(sampleRate, 0.5);
        delays[3].prepare(sampleRate, 0.5);
        
        setDelayTimes(37.0f, 83.0f, 127.0f, 191.0f);
        
        state.resize(4, 0.0f);
    }
    
    void setDelayTimes(float d1, float d2, float d3, float d4)
    {
        delaySamples[0] = (d1 / 1000.0) * sampleRate;
        delaySamples[1] = (d2 / 1000.0) * sampleRate;
        delaySamples[2] = (d3 / 1000.0) * sampleRate;
        delaySamples[3] = (d4 / 1000.0) * sampleRate;
    }
    
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.9f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    void process(float& left, float& right)
    {
        float input = (left + right) * 0.5f;
        
        // Read from all delay lines
        float d0 = delays[0].readFractional(delaySamples[0]);
        float d1 = delays[1].readFractional(delaySamples[1]);
        float d2 = delays[2].readFractional(delaySamples[2]);
        float d3 = delays[3].readFractional(delaySamples[3]);
        
        // Hadamard feedback matrix for diffusion
        float temp0 = d0 + d1;
        float temp1 = d0 - d1;
        float temp2 = d2 + d3;
        float temp3 = d2 - d3;
        
        state[0] = (temp0 + temp2) * 0.5f;
        state[1] = (temp1 + temp3) * 0.5f;
        state[2] = (temp0 - temp2) * 0.5f;
        state[3] = (temp1 - temp3) * 0.5f;
        
        // Write back with input injection
        for (int i = 0; i < 4; ++i)
            delays[i].write(input + state[i] * feedback);
        
        // Output mix
        float wetLeft = (state[0] + state[2]) * 0.5f;
        float wetRight = (state[1] + state[3]) * 0.5f;
        
        left = left * (1.0f - mix) + wetLeft * mix;
        right = right * (1.0f - mix) + wetRight * mix;
    }
    
private:
    std::vector<SimpleDelayLine> delays;
    std::vector<float> state;
    double sampleRate = 44100.0;
    double delaySamples[4];
    float feedback = 0.7f;
    float mix = 0.5f;
};

//==============================================================================
// SECTION 2: MODULATED DELAYS
//==============================================================================

/**
 * LFO - Low Frequency Oscillator for modulation
 */
class LFO
{
public:
    enum WaveType { Sine, Triangle, Sawtooth, Square };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        phase = 0.0;
    }
    
    void setFrequency(float hz) { frequency = hz; }
    void setWaveType(WaveType type) { waveType = type; }
    
    float getNextSample()
    {
        float output = 0.0f;
        
        switch (waveType)
        {
            case Sine:
                output = std::sin(2.0 * juce::MathConstants<double>::pi * phase);
                break;
            case Triangle:
                output = 2.0f * std::abs(2.0f * (phase - 0.5f)) - 1.0f;
                break;
            case Sawtooth:
                output = 2.0f * phase - 1.0f;
                break;
            case Square:
                output = phase < 0.5 ? 1.0f : -1.0f;
                break;
        }
        
        phase += frequency / sampleRate;
        while (phase >= 1.0) phase -= 1.0;
        
        return output;
    }
    
    void reset() { phase = 0.0; }
    
private:
    double sampleRate = 44100.0;
    double phase = 0.0;
    float frequency = 1.0f;
    WaveType waveType = Sine;
};

/**
 * Chorus - Modulated delay for thickening effect
 */
class ChorusEffect
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        for (int i = 0; i < 3; ++i)
        {
            delayLines[i].prepare(sampleRate, 0.1);
            lfos[i].prepare(sampleRate);
        }
        
        // Set slightly different LFO rates for richer chorus
        lfos[0].setFrequency(0.5f);
        lfos[1].setFrequency(0.7f);
        lfos[2].setFrequency(0.9f);
    }
    
    void setRate(float hz)
    {
        lfos[0].setFrequency(hz * 0.8f);
        lfos[1].setFrequency(hz);
        lfos[2].setFrequency(hz * 1.2f);
    }
    
    void setDepth(float depthMs) { depth = depthMs; }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    void setVoices(int numVoices) { voices = juce::jlimit(1, 3, numVoices); }
    
    void process(float& left, float& right)
    {
        float input = (left + right) * 0.5f;
        float wetLeft = 0.0f, wetRight = 0.0f;
        
        for (int i = 0; i < voices; ++i)
        {
            // Modulate delay time
            float lfoValue = lfos[i].getNextSample();
            float baseDelay = 20.0f; // Base delay in ms
            float modulatedDelay = baseDelay + depth * lfoValue;
            double delaySamples = (modulatedDelay / 1000.0) * sampleRate;
            
            delayLines[i].write(input);
            float delayed = delayLines[i].readFractional(delaySamples);
            
            // Pan each voice slightly differently
            float pan = (i - 1.0f) / 2.0f; // -0.5, 0, 0.5
            wetLeft += delayed * std::sqrt((1.0f - pan) * 0.5f);
            wetRight += delayed * std::sqrt((1.0f + pan) * 0.5f);
        }
        
        float scale = 1.0f / voices;
        wetLeft *= scale;
        wetRight *= scale;
        
        left = left * (1.0f - mix) + wetLeft * mix;
        right = right * (1.0f - mix) + wetRight * mix;
    }
    
private:
    SimpleDelayLine delayLines[3];
    LFO lfos[3];
    double sampleRate = 44100.0;
    float depth = 5.0f;
    float mix = 0.5f;
    int voices = 2;
};

/**
 * Flanger - Short modulated delay for metallic sweeping effect
 */
class FlangerEffect
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        delayLine.prepare(sampleRate, 0.05);
        lfo.prepare(sampleRate);
        lfo.setWaveType(LFO::Sine);
        
        lastOutput = 0.0f;
    }
    
    void setRate(float hz) { lfo.setFrequency(hz); }
    void setDepth(float depthMs) { depth = depthMs; }
    void setFeedback(float fb) { feedback = juce::jlimit(-0.95f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    void process(float& sample)
    {
        // Very short delay modulated by LFO
        float lfoValue = lfo.getNextSample();
        float baseDelay = 1.0f; // 1ms base
        float modulatedDelay = baseDelay + depth * (lfoValue + 1.0f) * 0.5f;
        double delaySamples = (modulatedDelay / 1000.0) * sampleRate;
        
        float delayed = delayLine.readFractional(delaySamples);
        
        // Write input + feedback for resonant effect
        delayLine.write(sample + delayed * feedback);
        
        // Mix
        float wet = delayed;
        sample = sample * (1.0f - mix) + wet * mix;
        lastOutput = delayed;
    }
    
private:
    SimpleDelayLine delayLine;
    LFO lfo;
    double sampleRate = 44100.0;
    float depth = 5.0f;
    float feedback = 0.7f;
    float mix = 0.5f;
    float lastOutput = 0.0f;
};

/**
 * Phaser - All-pass filter based modulation effect
 */
class PhaserEffect
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        lfo.prepare(sampleRate);
        lfo.setWaveType(LFO::Sine);
        
        for (int i = 0; i < 6; ++i)
            allpassStates[i] = 0.0f;
    }
    
    void setRate(float hz) { lfo.setFrequency(hz); }
    void setDepth(float d) { depth = juce::jlimit(0.0f, 1.0f, d); }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    void setStages(int numStages) { stages = juce::jlimit(2, 6, numStages); }
    
    void process(float& sample)
    {
        float lfoValue = lfo.getNextSample();
        
        // Map LFO to allpass coefficient (-0.95 to 0.95)
        float coefficient = depth * 0.95f * lfoValue;
        
        // Process through allpass stages
        float filtered = sample + lastOutput * feedback;
        
        for (int i = 0; i < stages; ++i)
        {
            float y = coefficient * filtered + allpassStates[i];
            allpassStates[i] = filtered - coefficient * y;
            filtered = y;
        }
        
        lastOutput = filtered;
        
        // Mix dry/wet
        sample = sample * (1.0f - mix) + filtered * mix;
    }
    
private:
    LFO lfo;
    double sampleRate = 44100.0;
    float allpassStates[6] = {0};
    float lastOutput = 0.0f;
    float depth = 0.7f;
    float feedback = 0.6f;
    float mix = 0.5f;
    int stages = 4;
};

//==============================================================================
// SECTION 3: TAPE DELAYS
//==============================================================================

/**
 * Wow & Flutter - Tape speed variation simulation
 */
class WowFlutter
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        wowLFO.prepare(sampleRate);
        flutterLFO.prepare(sampleRate);
        
        wowLFO.setWaveType(LFO::Sine);
        wowLFO.setFrequency(0.5f); // Slow wow
        
        flutterLFO.setWaveType(LFO::Sine);
        flutterLFO.setFrequency(6.0f); // Fast flutter
    }
    
    void setWowAmount(float amount) { wowAmount = amount; }
    void setFlutterAmount(float amount) { flutterAmount = amount; }
    
    float getModulation()
    {
        float wow = wowLFO.getNextSample() * wowAmount;
        float flutter = flutterLFO.getNextSample() * flutterAmount;
        return wow + flutter;
    }
    
private:
    LFO wowLFO, flutterLFO;
    double sampleRate = 44100.0;
    float wowAmount = 0.002f;
    float flutterAmount = 0.001f;
};

/**
 * Tape Saturation - Non-linear soft clipping
 */
class TapeSaturation
{
public:
    float process(float input, float drive)
    {
        // Soft clipping with tanh
        float gained = input * (1.0f + drive * 5.0f);
        return std::tanh(gained) * (1.0f / (1.0f + drive * 0.5f));
    }
    
    float processAsymmetric(float input, float drive)
    {
        // Asymmetric clipping for tape-like character
        float gained = input * (1.0f + drive * 5.0f);
        if (gained > 0.0f)
            return std::tanh(gained * 1.2f) * 0.9f;
        else
            return std::tanh(gained * 0.8f) * 1.1f;
    }
};

/**
 * Tape Head - Single tape head with spacing and response
 */
class TapeHead
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Simple one-pole lowpass for head response
        lowpassCoeff = std::exp(-2.0 * juce::MathConstants<double>::pi * 8000.0 / sampleRate);
        lowpassState = 0.0f;
        
        // Simple highpass for tape rumble removal
        highpassCoeff = std::exp(-2.0 * juce::MathConstants<double>::pi * 50.0 / sampleRate);
        highpassState = 0.0f;
    }
    
    void setHeadGap(float gapMicrons)
    {
        // Head gap affects high frequency response
        float cutoff = 20000.0f / (1.0f + gapMicrons * 0.1f);
        lowpassCoeff = std::exp(-2.0 * juce::MathConstants<double>::pi * cutoff / sampleRate);
    }
    
    float process(float input)
    {
        // Highpass (DC blocking + rumble)
        float highpassed = input - highpassState;
        highpassState += highpassed * (1.0f - highpassCoeff);
        
        // Lowpass (head response)
        lowpassState += (highpassed - lowpassState) * (1.0f - lowpassCoeff);
        
        return lowpassState;
    }
    
private:
    double sampleRate = 44100.0;
    float lowpassCoeff, lowpassState;
    float highpassCoeff, highpassState;
};

/**
 * Complete Tape Delay - Vintage tape echo simulation
 */
class TapeDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        delayLine.prepare(sampleRate, 2.0);
        wowFlutter.prepare(sampleRate);
        recordHead.prepare(sampleRate);
        playbackHead.prepare(sampleRate);
    }
    
    void setDelayTime(float ms) { baseDelayMs = ms; }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    void setDrive(float d) { drive = juce::jlimit(0.0f, 1.0f, d); }
    void setWow(float w) { wowFlutter.setWowAmount(w * 0.01f); }
    void setFlutter(float f) { wowFlutter.setFlutterAmount(f * 0.01f); }
    void setHeadGap(float gap) { playbackHead.setHeadGap(gap); }
    
    void process(float& left, float& right)
    {
        float input = (left + right) * 0.5f;
        
        // Record head processing
        float recorded = recordHead.process(input);
        
        // Apply saturation
        recorded = saturation.processAsymmetric(recorded, drive);
        
        // Modulated delay time (wow & flutter)
        float modulation = wowFlutter.getModulation();
        float modulatedDelay = baseDelayMs * (1.0f + modulation);
        double delaySamples = (modulatedDelay / 1000.0) * sampleRate;
        
        // Read from tape
        float delayed = delayLine.readFractional(delaySamples);
        
        // Playback head processing
        delayed = playbackHead.process(delayed);
        
        // Write to tape with feedback
        delayLine.write(recorded + delayed * feedback);
        
        // Mix
        float wet = delayed;
        left = left * (1.0f - mix) + wet * mix;
        right = right * (1.0f - mix) + wet * mix;
    }
    
private:
    SimpleDelayLine delayLine;
    WowFlutter wowFlutter;
    TapeSaturation saturation;
    TapeHead recordHead, playbackHead;
    double sampleRate = 44100.0;
    float baseDelayMs = 500.0f;
    float feedback = 0.5f;
    float mix = 0.5f;
    float drive = 0.3f;
};

//==============================================================================
// SECTION 4: RHYTHMIC DELAYS
//==============================================================================

/**
 * Tempo Sync - BPM to milliseconds conversion
 */
class TempoSync
{
public:
    enum NoteDivision
    {
        Whole = 0,      // 1/1
        Half,           // 1/2
        Quarter,        // 1/4
        Eighth,         // 1/8
        Sixteenth,      // 1/16
        DottedHalf,     // 1/2 dotted
        DottedQuarter,  // 1/4 dotted
        DottedEighth,   // 1/8 dotted
        TripletHalf,    // 1/2 triplet
        TripletQuarter, // 1/4 triplet
        TripletEighth   // 1/8 triplet
    };
    
    static float divisionToBeats(NoteDivision division)
    {
        switch (division)
        {
            case Whole: return 4.0f;
            case Half: return 2.0f;
            case Quarter: return 1.0f;
            case Eighth: return 0.5f;
            case Sixteenth: return 0.25f;
            case DottedHalf: return 3.0f;
            case DottedQuarter: return 1.5f;
            case DottedEighth: return 0.75f;
            case TripletHalf: return 4.0f / 3.0f;
            case TripletQuarter: return 2.0f / 3.0f;
            case TripletEighth: return 1.0f / 3.0f;
            default: return 1.0f;
        }
    }
    
    static float bpmToMs(float bpm, NoteDivision division)
    {
        float beatDuration = 60000.0f / bpm; // Quarter note in ms
        return beatDuration * divisionToBeats(division);
    }
};

/**
 * BPM Synced Delay - Musical timing delay
 */
class BPMSyncedDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        leftDelay.prepare(sampleRate, 4.0);
        rightDelay.prepare(sampleRate, 4.0);
    }
    
    void setBPM(float bpm) { this->bpm = bpm; updateDelayTimes(); }
    void setLeftDivision(TempoSync::NoteDivision div) { leftDivision = div; updateDelayTimes(); }
    void setRightDivision(TempoSync::NoteDivision div) { rightDivision = div; updateDelayTimes(); }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    void setPingPong(bool enable) { pingPong = enable; }
    
    void process(float& left, float& right)
    {
        float delayedLeft = leftDelay.readFractional(leftDelaySamples);
        float delayedRight = rightDelay.readFractional(rightDelaySamples);
        
        if (pingPong)
        {
            // Cross-feedback for ping-pong
            leftDelay.write(left + delayedRight * feedback);
            rightDelay.write(right + delayedLeft * feedback);
        }
        else
        {
            // Normal feedback
            leftDelay.write(left + delayedLeft * feedback);
            rightDelay.write(right + delayedRight * feedback);
        }
        
        left = left * (1.0f - mix) + delayedLeft * mix;
        right = right * (1.0f - mix) + delayedRight * mix;
    }
    
private:
    void updateDelayTimes()
    {
        float leftMs = TempoSync::bpmToMs(bpm, leftDivision);
        float rightMs = TempoSync::bpmToMs(bpm, rightDivision);
        leftDelaySamples = (leftMs / 1000.0) * sampleRate;
        rightDelaySamples = (rightMs / 1000.0) * sampleRate;
    }
    
    SimpleDelayLine leftDelay, rightDelay;
    double sampleRate = 44100.0;
    double leftDelaySamples = 0.0, rightDelaySamples = 0.0;
    float bpm = 120.0f;
    TempoSync::NoteDivision leftDivision = TempoSync::Quarter;
    TempoSync::NoteDivision rightDivision = TempoSync::Quarter;
    float feedback = 0.5f;
    float mix = 0.5f;
    bool pingPong = false;
};

/**
 * Groove Delay - Delay with swing/shuffle timing
 */
class GrooveDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        delayLine.prepare(sampleRate, 4.0);
        stepCounter = 0;
    }
    
    void setBPM(float bpm) { this->bpm = bpm; }
    void setSwing(float amount) { swing = juce::jlimit(0.0f, 1.0f, amount); }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    void process(float& sample)
    {
        // Calculate base 16th note duration
        float sixteenthMs = (60000.0f / bpm) / 4.0f;
        
        // Apply swing to even steps (swing affects 2nd of each pair)
        float currentDelay = sixteenthMs;
        if (stepCounter % 2 == 1)
        {
            // Swing makes even 16ths longer
            currentDelay *= (1.0f + swing * 0.5f);
        }
        else if (stepCounter % 2 == 0 && stepCounter > 0)
        {
            // Compensate by making odd 16ths shorter
            currentDelay *= (1.0f - swing * 0.3f);
        }
        
        double delaySamples = (currentDelay / 1000.0) * sampleRate;
        float delayed = delayLine.readFractional(delaySamples);
        
        delayLine.write(sample + delayed * feedback);
        
        sample = sample * (1.0f - mix) + delayed * mix;
        
        // Advance step counter
        stepCounter++;
        if (stepCounter >= 16) stepCounter = 0;
    }
    
private:
    SimpleDelayLine delayLine;
    double sampleRate = 44100.0;
    float bpm = 120.0f;
    float swing = 0.0f;
    float feedback = 0.5f;
    float mix = 0.5f;
    int stepCounter;
};

/**
 * Polyrhythmic Delay - Multiple delays with different note divisions
 */
class PolyrhythmicDelay
{
public:
    struct RhythmTap
    {
        TempoSync::NoteDivision division;
        float gain;
        float feedback;
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        for (int i = 0; i < 8; ++i)
            delayLines[i].prepare(sampleRate, 4.0);
    }
    
    void setBPM(float bpm) { this->bpm = bpm; }
    
    void setRhythmPattern(const std::vector<RhythmTap>& pattern)
    {
        rhythmPattern = pattern;
        if (rhythmPattern.size() > 8)
            rhythmPattern.resize(8);
    }
    
    void setMix(float mixAmount) { mix = juce::jlimit(0.0f, 1.0f, mixAmount); }
    
    void process(float& left, float& right)
    {
        float input = (left + right) * 0.5f;
        float wetSum = 0.0f;
        
        for (size_t i = 0; i < rhythmPattern.size(); ++i)
        {
            const auto& tap = rhythmPattern[i];
            
            float delayMs = TempoSync::bpmToMs(bpm, tap.division);
            double delaySamples = (delayMs / 1000.0) * sampleRate;
            
            float delayed = delayLines[i].readFractional(delaySamples);
            delayLines[i].write(input + delayed * tap.feedback);
            
            wetSum += delayed * tap.gain;
        }
        
        float wet = wetSum / std::max(1.0f, static_cast<float>(rhythmPattern.size()));
        
        left = left * (1.0f - mix) + wet * mix;
        right = right * (1.0f - mix) + wet * mix;
    }
    
private:
    SimpleDelayLine delayLines[8];
    std::vector<RhythmTap> rhythmPattern;
    double sampleRate = 44100.0;
    float bpm = 120.0f;
    float mix = 0.5f;
};

//==============================================================================
// COMPLETE DELAY PROCESSOR - All-in-one delay effect
//==============================================================================

/**
 * Complete Delay Processor - Production-ready delay with all features
 */
class CompleteDelayProcessor
{
public:
    enum DelayType
    {
        Simple,
        Stereo,
        PingPong,
        MultiTap,
        FeedbackNetwork,
        Chorus,
        Flanger,
        Phaser,
        Tape,
        BPMSynced,
        Groove,
        Polyrhythmic
    };
    
    void prepare(double sampleRate)
    {
        stereoDelay.prepare(sampleRate);
        pingPongDelay.prepare(sampleRate);
        multiTapDelay.prepare(sampleRate);
        feedbackNetwork.prepare(sampleRate);
        chorus.prepare(sampleRate);
        flanger.prepare(sampleRate);
        phaser.prepare(sampleRate);
        tapeDelay.prepare(sampleRate);
        bpmSyncedDelay.prepare(sampleRate);
        grooveDelay.prepare(sampleRate);
        polyrhythmicDelay.prepare(sampleRate);
        
        // Default multi-tap configuration
        std::vector<MultiTapDelay::TapConfig> defaultTaps = {
            {250.0f, 0.8f, -0.5f},
            {500.0f, 0.6f, 0.5f},
            {750.0f, 0.4f, 0.0f}
        };
        multiTapDelay.setTaps(defaultTaps);
    }
    
    void setDelayType(DelayType type) { currentType = type; }
    DelayType getDelayType() const { return currentType; }
    
    // Access individual delay units for parameter control
    StereoDelay& getStereoDelay() { return stereoDelay; }
    PingPongDelay& getPingPongDelay() { return pingPongDelay; }
    MultiTapDelay& getMultiTapDelay() { return multiTapDelay; }
    ChorusEffect& getChorus() { return chorus; }
    TapeDelay& getTapeDelay() { return tapeDelay; }
    BPMSyncedDelay& getBPMSyncedDelay() { return bpmSyncedDelay; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float left = buffer.getSample(0, sample);
            float right = buffer.getNumChannels() > 1 ? buffer.getSample(1, sample) : left;
            
            switch (currentType)
            {
                case Stereo:
                    stereoDelay.process(left, right);
                    break;
                case PingPong:
                    pingPongDelay.process(left, right);
                    break;
                case MultiTap:
                    multiTapDelay.process(left, right);
                    break;
                case FeedbackNetwork:
                    feedbackNetwork.process(left, right);
                    break;
                case Chorus:
                    chorus.process(left, right);
                    break;
                case Flanger:
                    flanger.process(left);
                    flanger.process(right);
                    break;
                case Phaser:
                    phaser.process(left);
                    phaser.process(right);
                    break;
                case Tape:
                    tapeDelay.process(left, right);
                    break;
                case BPMSynced:
                    bpmSyncedDelay.process(left, right);
                    break;
                case Groove:
                    grooveDelay.process(left);
                    grooveDelay.process(right);
                    break;
                case Polyrhythmic:
                    polyrhythmicDelay.process(left, right);
                    break;
                default:
                    break;
            }
            
            buffer.setSample(0, sample, left);
            if (buffer.getNumChannels() > 1)
                buffer.setSample(1, sample, right);
        }
    }
    
private:
    DelayType currentType = Stereo;
    
    StereoDelay stereoDelay;
    PingPongDelay pingPongDelay;
    MultiTapDelay multiTapDelay;
    FeedbackDelayNetwork feedbackNetwork;
    ChorusEffect chorus;
    FlangerEffect flanger;
    PhaserEffect phaser;
    TapeDelay tapeDelay;
    BPMSyncedDelay bpmSyncedDelay;
    GrooveDelay grooveDelay;
    PolyrhythmicDelay polyrhythmicDelay;
};

/*
  ==============================================================================
    USAGE EXAMPLES
  ==============================================================================

// Example 1: Basic Stereo Delay
CompleteDelayProcessor processor;
processor.prepare(44100.0);
processor.setDelayType(CompleteDelayProcessor::Stereo);
processor.getStereoDelay().setDelayTime(250.0f, 500.0f);
processor.getStereoDelay().setFeedback(0.5f);
processor.getStereoDelay().setMix(0.3f);

// Example 2: Tape Delay with Character
processor.setDelayType(CompleteDelayProcessor::Tape);
processor.getTapeDelay().setDelayTime(375.0f);
processor.getTapeDelay().setFeedback(0.6f);
processor.getTapeDelay().setDrive(0.4f);
processor.getTapeDelay().setWow(0.3f);
processor.getTapeDelay().setFlutter(0.5f);

// Example 3: BPM-Synced Dotted Eighth
processor.setDelayType(CompleteDelayProcessor::BPMSynced);
processor.getBPMSyncedDelay().setBPM(120.0f);
processor.getBPMSyncedDelay().setLeftDivision(TempoSync::DottedEighth);
processor.getBPMSyncedDelay().setRightDivision(TempoSync::Quarter);
processor.getBPMSyncedDelay().setPingPong(true);

// Process audio
processor.process(audioBuffer);

  ==============================================================================
*/
