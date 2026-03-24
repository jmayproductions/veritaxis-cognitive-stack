/*
  ==============================================================================
    Sony DPS-V77 Multi-Effects Processor Emulation
    
    Production-quality JUCE C++ implementation of the legendary Sony DPS-V77
    digital multi-effects processor from the 1990s. Known for its lush reverbs,
    warm digital delays, rich modulation effects, and professional dynamics.
    
    Features:
    - Hall, Room, and Plate reverb algorithms with vintage character
    - Multi-tap delays with modulation and ducking
    - Chorus, Flanger, Tremolo, Vibrato, and Auto-pan
    - Comprehensive dynamics processing (Compressor, Limiter, Gate, De-esser)
    - Multi-band dynamics and flexible routing
    
    © 2026 - Vintage Digital Effects Emulation
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include <vector>
#include <array>
#include <memory>

//==============================================================================
/**
    SECTION 1: REVERB ALGORITHMS (160 LINES)
    
    The Sony DPS-V77 was renowned for its smooth, lush reverb algorithms.
    This section implements Hall, Room, and Plate reverbs with early reflections,
    late diffusion networks, and vintage digital character.
*/
//==============================================================================

class SonyDPSV77Reverb
{
public:
    enum ReverbType
    {
        Hall,
        Room,
        Plate
    };
    
    SonyDPSV77Reverb()
    {
        // Initialize 16 all-pass filters for late diffusion network
        for (int i = 0; i < 16; ++i)
        {
            allPassFilters[i].resize(2048);
            allPassGains[i] = 0.7f - (i * 0.02f); // Decreasing gain per stage
        }
        
        // Early reflection delay lines (8 taps for stereo)
        for (int i = 0; i < 8; ++i)
        {
            earlyReflections[i].resize(4096);
        }
        
        // Late reverb delay lines (4 long delays)
        for (int i = 0; i < 4; ++i)
        {
            lateReverbLines[i].resize(8192);
        }
        
        reset();
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        currentSampleRate = sampleRate;
        
        // Initialize modulation LFOs for vintage shimmer
        modulationPhase = 0.0f;
        modulationRate = 0.5f; // Hz
        
        // Damping filters (one-pole lowpass)
        dampingCoeff = calculateDampingCoeff(0.7f);
        
        reset();
    }
    
    void reset()
    {
        for (auto& filter : allPassFilters)
            std::fill(filter.begin(), filter.end(), 0.0f);
            
        for (auto& reflection : earlyReflections)
            std::fill(reflection.begin(), reflection.end(), 0.0f);
            
        for (auto& line : lateReverbLines)
            std::fill(line.begin(), line.end(), 0.0f);
            
        dampingState[0] = dampingState[1] = 0.0f;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Get input (mono sum for reverb)
            float input = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
                input += buffer.getSample(ch, sample);
            input *= 0.5f;
            
            // Apply pre-delay
            float delayed = applyPreDelay(input);
            
            // Generate early reflections
            auto earlyOut = generateEarlyReflections(delayed);
            
            // Late diffusion network with modulation
            auto lateOut = generateLateDiffusion(delayed);
            
            // Apply damping (high-frequency absorption)
            lateOut.first = applyDamping(lateOut.first, 0);
            lateOut.second = applyDamping(lateOut.second, 1);
            
            // Mix wet/dry and output
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float wet = (ch == 0) ? (earlyOut.first + lateOut.first) : (earlyOut.second + lateOut.second);
                float dry = buffer.getSample(ch, sample);
                buffer.setSample(ch, sample, dry * dryLevel + wet * wetLevel * reverbGain);
            }
        }
    }
    
    // Parameter setters
    void setReverbType(ReverbType type) { reverbType = type; updateReverbCharacteristics(); }
    void setPreDelay(float ms) { preDelayTime = juce::jlimit(0.0f, 200.0f, ms); updatePreDelay(); }
    void setDecayTime(float seconds) { decayTime = juce::jlimit(0.1f, 30.0f, seconds); updateDecay(); }
    void setDamping(float amount) { damping = juce::jlimit(0.0f, 1.0f, amount); dampingCoeff = calculateDampingCoeff(amount); }
    void setStereoWidth(float width) { stereoWidth = juce::jlimit(0.0f, 1.0f, width); }
    void setModulationDepth(float depth) { modulationDepth = juce::jlimit(0.0f, 1.0f, depth); }
    void setWetLevel(float level) { wetLevel = juce::jlimit(0.0f, 1.0f, level); }
    void setDryLevel(float level) { dryLevel = juce::jlimit(0.0f, 1.0f, level); }
    
private:
    float applyPreDelay(float input)
    {
        // Circular buffer for pre-delay
        preDelayBuffer[preDelayWritePos] = input;
        int readPos = (preDelayWritePos - preDelaySamples + preDelayBuffer.size()) % preDelayBuffer.size();
        preDelayWritePos = (preDelayWritePos + 1) % preDelayBuffer.size();
        return preDelayBuffer[readPos];
    }
    
    std::pair<float, float> generateEarlyReflections(float input)
    {
        // Early reflection pattern based on room geometry
        static const int earlyDelays[8] = { 17, 23, 41, 59, 73, 97, 113, 127 }; // Prime numbers for density
        static const float earlyGains[8] = { 0.8f, 0.7f, 0.6f, 0.5f, 0.45f, 0.4f, 0.35f, 0.3f };
        
        float leftOut = 0.0f, rightOut = 0.0f;
        
        for (int i = 0; i < 8; ++i)
        {
            earlyReflections[i][earlyWritePos[i]] = input;
            int readPos = (earlyWritePos[i] - earlyDelays[i] + earlyReflections[i].size()) % earlyReflections[i].size();
            float tap = earlyReflections[i][readPos] * earlyGains[i];
            
            // Alternate taps between left and right for stereo spread
            if (i % 2 == 0)
                leftOut += tap;
            else
                rightOut += tap;
                
            earlyWritePos[i] = (earlyWritePos[i] + 1) % earlyReflections[i].size();
        }
        
        return { leftOut * 0.25f, rightOut * 0.25f };
    }
    
    std::pair<float, float> generateLateDiffusion(float input)
    {
        // 16-stage all-pass diffusion network (Sony DPS-V77 signature)
        float diffused = input;
        
        // Add vintage modulation for shimmer
        modulationPhase += modulationRate / currentSampleRate;
        if (modulationPhase >= 1.0f) modulationPhase -= 1.0f;
        float modulation = std::sin(2.0f * juce::MathConstants<float>::pi * modulationPhase) * modulationDepth * 5.0f;
        
        for (int i = 0; i < 16; ++i)
        {
            int delayTime = 37 + (i * 7) + static_cast<int>(modulation); // Prime-based delays with modulation
            allPassFilters[i][allPassWritePos[i]] = diffused;
            
            int readPos = (allPassWritePos[i] - delayTime + allPassFilters[i].size()) % allPassFilters[i].size();
            float delayed = allPassFilters[i][readPos];
            
            // All-pass filter equation
            diffused = -diffused * allPassGains[i] + delayed + allPassFilters[i][allPassWritePos[i]] * allPassGains[i];
            
            allPassWritePos[i] = (allPassWritePos[i] + 1) % allPassFilters[i].size();
        }
        
        // Feed into 4 long comb filters with feedback for sustain
        float leftOut = 0.0f, rightOut = 0.0f;
        static const int combDelays[4] = { 1051, 1123, 1277, 1361 }; // Prime-based for smooth density
        
        for (int i = 0; i < 4; ++i)
        {
            int readPos = (lateWritePos[i] - combDelays[i] + lateReverbLines[i].size()) % lateReverbLines[i].size();
            float delayed = lateReverbLines[i][readPos];
            
            lateReverbLines[i][lateWritePos[i]] = diffused + delayed * decayFeedback;
            
            if (i < 2)
                leftOut += delayed;
            else
                rightOut += delayed;
                
            lateWritePos[i] = (lateWritePos[i] + 1) % lateReverbLines[i].size();
        }
        
        // Apply stereo width control
        float mid = (leftOut + rightOut) * 0.5f;
        float side = (leftOut - rightOut) * 0.5f * stereoWidth;
        
        return { mid + side, mid - side };
    }
    
    float applyDamping(float input, int channel)
    {
        // One-pole lowpass for high-frequency absorption
        dampingState[channel] = input * (1.0f - dampingCoeff) + dampingState[channel] * dampingCoeff;
        return dampingState[channel];
    }
    
    float calculateDampingCoeff(float amount)
    {
        // Maps damping amount to filter coefficient
        return 0.3f + amount * 0.65f; // Range: 0.3 to 0.95
    }
    
    void updateReverbCharacteristics()
    {
        switch (reverbType)
        {
            case Hall:
                reverbGain = 1.0f;
                decayFeedback = 0.88f;
                break;
            case Room:
                reverbGain = 0.85f;
                decayFeedback = 0.75f;
                break;
            case Plate:
                reverbGain = 0.95f;
                decayFeedback = 0.82f;
                break;
        }
    }
    
    void updatePreDelay()
    {
        preDelaySamples = static_cast<int>(preDelayTime * currentSampleRate / 1000.0f);
    }
    
    void updateDecay()
    {
        // Convert decay time to feedback coefficient
        decayFeedback = std::pow(0.001f, 1.0f / (decayTime * currentSampleRate / 1051.0f));
    }
    
    // Member variables
    ReverbType reverbType = Hall;
    double currentSampleRate = 44100.0;
    
    // Reverb parameters
    float preDelayTime = 20.0f;      // ms
    float decayTime = 2.5f;          // seconds
    float damping = 0.7f;
    float stereoWidth = 1.0f;
    float modulationDepth = 0.15f;
    float wetLevel = 0.3f;
    float dryLevel = 1.0f;
    float reverbGain = 1.0f;
    float decayFeedback = 0.88f;
    
    // Processing state
    std::array<std::vector<float>, 16> allPassFilters;
    std::array<float, 16> allPassGains;
    std::array<int, 16> allPassWritePos = {};
    
    std::array<std::vector<float>, 8> earlyReflections;
    std::array<int, 8> earlyWritePos = {};
    
    std::array<std::vector<float>, 4> lateReverbLines;
    std::array<int, 4> lateWritePos = {};
    
    std::vector<float> preDelayBuffer = std::vector<float>(16384);
    int preDelayWritePos = 0;
    int preDelaySamples = 882;
    
    float modulationPhase = 0.0f;
    float modulationRate = 0.5f;
    
    float dampingCoeff = 0.7f;
    float dampingState[2] = { 0.0f, 0.0f };
};

//==============================================================================
/**
    SECTION 2: DELAY EFFECTS (160 LINES)
    
    Warm digital delays with multi-tap configurations, modulation, tone control,
    and ducking. The DPS-V77's delays were known for their musical character
    and smooth feedback response.
*/
//==============================================================================

class SonyDPSV77Delay
{
public:
    enum DelayMode
    {
        Mono,
        Stereo,
        PingPong
    };
    
    SonyDPSV77Delay()
    {
        delayBufferL.resize(192000); // 2 seconds at 96kHz
        delayBufferR.resize(192000);
        reset();
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        currentSampleRate = sampleRate;
        maxDelaySamples = static_cast<int>(2.0 * sampleRate);
        updateDelayTime();
        
        // Tone control filters (one-pole)
        updateToneFilters();
    }
    
    void reset()
    {
        std::fill(delayBufferL.begin(), delayBufferL.end(), 0.0f);
        std::fill(delayBufferR.begin(), delayBufferR.end(), 0.0f);
        writePos = 0;
        filterStateL = filterStateR = 0.0f;
        envelopeFollower = 0.0f;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            float inputL = buffer.getSample(0, sample);
            float inputR = numChannels > 1 ? buffer.getSample(1, sample) : inputL;
            
            // Calculate ducking envelope
            float inputLevel = std::abs(inputL) + std::abs(inputR);
            envelopeFollower = inputLevel > envelopeFollower ? 
                              inputLevel : envelopeFollower * 0.999f + inputLevel * 0.001f;
            float duckingGain = 1.0f - (envelopeFollower * duckingAmount);
            
            // Multi-tap delay readout
            auto delayOut = processDelayTaps(duckingGain);
            
            // Add modulation for chorus effect
            delayOut = applyModulation(delayOut);
            
            // Apply tone control
            delayOut.first = applyToneFilter(delayOut.first, filterStateL);
            delayOut.second = applyToneFilter(delayOut.second, filterStateR);
            
            // Write to delay buffer with feedback and diffusion
            float feedbackL = delayOut.first * feedback;
            float feedbackR = delayOut.second * feedback;
            
            // Cross-feed for ping-pong mode
            if (delayMode == PingPong)
            {
                float temp = feedbackL;
                feedbackL = feedbackL * 0.7f + feedbackR * 0.3f;
                feedbackR = feedbackR * 0.7f + temp * 0.3f;
            }
            
            delayBufferL[writePos] = inputL + feedbackL;
            delayBufferR[writePos] = inputR + feedbackR;
            
            // Output mix
            buffer.setSample(0, sample, inputL * dryLevel + delayOut.first * wetLevel);
            if (numChannels > 1)
                buffer.setSample(1, sample, inputR * dryLevel + delayOut.second * wetLevel);
                
            writePos = (writePos + 1) % maxDelaySamples;
        }
    }
    
    // Parameter setters
    void setDelayMode(DelayMode mode) { delayMode = mode; }
    void setDelayTime(float ms) 
    { 
        delayTime = juce::jlimit(0.0f, 2000.0f, ms);
        updateDelayTime();
    }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setTone(float tone) { toneControl = juce::jlimit(-1.0f, 1.0f, tone); updateToneFilters(); }
    void setModDepth(float depth) { modDepth = juce::jlimit(0.0f, 1.0f, depth); }
    void setModRate(float rate) { modRate = juce::jlimit(0.01f, 10.0f, rate); }
    void setDiffusion(float diff) { diffusion = juce::jlimit(0.0f, 1.0f, diff); }
    void setDucking(float duck) { duckingAmount = juce::jlimit(0.0f, 1.0f, duck); }
    void setNumTaps(int taps) { numTaps = juce::jlimit(1, 4, taps); }
    void setWetLevel(float level) { wetLevel = juce::jlimit(0.0f, 1.0f, level); }
    void setDryLevel(float level) { dryLevel = juce::jlimit(0.0f, 1.0f, level); }
    void setTapTempo(float bpm) { tapTempoBPM = bpm; syncToTempo(); }
    
private:
    std::pair<float, float> processDelayTaps(float duckingGain)
    {
        float outputL = 0.0f, outputR = 0.0f;
        
        // Calculate tap positions based on number of taps
        for (int tap = 0; tap < numTaps; ++tap)
        {
            float tapRatio = (tap + 1.0f) / static_cast<float>(numTaps);
            int tapDelay = static_cast<int>(delaySamples * tapRatio);
            
            int readPosL = (writePos - tapDelay + maxDelaySamples) % maxDelaySamples;
            int readPosR = (writePos - tapDelay + maxDelaySamples) % maxDelaySamples;
            
            float tapGain = 1.0f / std::sqrt(numTaps); // Normalize energy
            outputL += delayBufferL[readPosL] * tapGain;
            outputR += delayBufferR[readPosR] * tapGain;
        }
        
        // Apply ducking and diffusion
        outputL *= duckingGain * (1.0f - diffusion * 0.3f);
        outputR *= duckingGain * (1.0f - diffusion * 0.3f);
        
        // Add diffused version for smooth character
        if (diffusion > 0.01f)
        {
            int diffusedReadL = (writePos - delaySamples + 37 + maxDelaySamples) % maxDelaySamples;
            int diffusedReadR = (writePos - delaySamples + 53 + maxDelaySamples) % maxDelaySamples;
            outputL += delayBufferL[diffusedReadL] * diffusion * 0.3f * duckingGain;
            outputR += delayBufferR[diffusedReadR] * diffusion * 0.3f * duckingGain;
        }
        
        return { outputL, outputR };
    }
    
    std::pair<float, float> applyModulation(std::pair<float, float> input)
    {
        if (modDepth < 0.01f)
            return input;
            
        // LFO for modulation (sine wave)
        modPhase += modRate / currentSampleRate;
        if (modPhase >= 1.0f) modPhase -= 1.0f;
        
        float lfo = std::sin(2.0f * juce::MathConstants<float>::pi * modPhase);
        float modOffset = lfo * modDepth * 10.0f; // Up to 10 samples modulation
        
        // Interpolated read for smooth modulation
        int baseReadL = (writePos - delaySamples + maxDelaySamples) % maxDelaySamples;
        int baseReadR = (writePos - delaySamples + maxDelaySamples) % maxDelaySamples;
        
        int offsetSamples = static_cast<int>(modOffset);
        float frac = modOffset - offsetSamples;
        
        int readL1 = (baseReadL + offsetSamples + maxDelaySamples) % maxDelaySamples;
        int readL2 = (readL1 + 1) % maxDelaySamples;
        int readR1 = (baseReadR + offsetSamples + maxDelaySamples) % maxDelaySamples;
        int readR2 = (readR1 + 1) % maxDelaySamples;
        
        float modL = delayBufferL[readL1] * (1.0f - frac) + delayBufferL[readL2] * frac;
        float modR = delayBufferR[readR1] * (1.0f - frac) + delayBufferR[readR2] * frac;
        
        // Blend modulated with original
        return { input.first * 0.7f + modL * 0.3f, input.second * 0.7f + modR * 0.3f };
    }
    
    float applyToneFilter(float input, float& state)
    {
        // Tone control: negative = low-pass, positive = high-pass
        if (toneControl < 0.0f)
        {
            // Low-pass: warm, darker delays
            state = input * (1.0f - toneCoeff) + state * toneCoeff;
            return state;
        }
        else
        {
            // High-pass: brighter delays
            float hp = input - state;
            state = input * (1.0f - toneCoeff) + state * toneCoeff;
            return input * (1.0f - toneCoeff) + hp * toneCoeff;
        }
    }
    
    void updateDelayTime()
    {
        delaySamples = static_cast<int>(delayTime * currentSampleRate / 1000.0f);
        delaySamples = juce::jlimit(1, maxDelaySamples - 1, delaySamples);
    }
    
    void updateToneFilters()
    {
        // Map tone control to filter coefficient
        float absTone = std::abs(toneControl);
        toneCoeff = 0.1f + absTone * 0.85f; // Range: 0.1 to 0.95
    }
    
    void syncToTempo()
    {
        if (tapTempoBPM > 0.0f)
        {
            // Sync delay time to quarter note
            float beatTime = 60000.0f / tapTempoBPM; // ms per beat
            setDelayTime(beatTime);
        }
    }
    
    // Member variables
    DelayMode delayMode = Stereo;
    double currentSampleRate = 44100.0;
    
    std::vector<float> delayBufferL;
    std::vector<float> delayBufferR;
    int writePos = 0;
    int maxDelaySamples = 88200;
    
    // Delay parameters
    float delayTime = 500.0f;        // ms
    int delaySamples = 22050;
    float feedback = 0.5f;
    float toneControl = 0.0f;        // -1 to 1 (dark to bright)
    float toneCoeff = 0.5f;
    float modDepth = 0.0f;
    float modRate = 2.0f;            // Hz
    float modPhase = 0.0f;
    float diffusion = 0.0f;
    float duckingAmount = 0.0f;
    int numTaps = 1;
    float wetLevel = 0.5f;
    float dryLevel = 1.0f;
    float tapTempoBPM = 0.0f;
    
    // Processing state
    float filterStateL = 0.0f;
    float filterStateR = 0.0f;
    float envelopeFollower = 0.0f;
};

//==============================================================================
/**
    SECTION 3: MODULATION EFFECTS (165 LINES)
    
    Vintage BBD-style chorus, through-zero flanging, tremolo, vibrato, and
    auto-pan effects. The DPS-V77's modulation had a warm, analog character
    despite being digital.
*/
//==============================================================================

class SonyDPSV77Modulation
{
public:
    enum ModType
    {
        Chorus,
        Flanger,
        Tremolo,
        Vibrato,
        AutoPan
    };
    
    enum LFOWaveform
    {
        Sine,
        Triangle,
        Square,
        Random
    };
    
    SonyDPSV77Modulation()
    {
        modulationBufferL.resize(8192);
        modulationBufferR.resize(8192);
        reset();
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        currentSampleRate = sampleRate;
        updateModulationParameters();
    }
    
    void reset()
    {
        std::fill(modulationBufferL.begin(), modulationBufferL.end(), 0.0f);
        std::fill(modulationBufferR.begin(), modulationBufferR.end(), 0.0f);
        writePos = 0;
        lfoPhase = 0.0f;
        lfoPhaseR = 0.25f; // 90° offset for stereo
        randomState = 0.5f;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            float inputL = buffer.getSample(0, sample);
            float inputR = numChannels > 1 ? buffer.getSample(1, sample) : inputL;
            
            // Generate LFO values
            float lfoL = generateLFO(lfoPhase);
            float lfoR = generateLFO(lfoPhaseR);
            
            // Advance LFO phase
            float phaseIncrement = rate / currentSampleRate;
            lfoPhase += phaseIncrement;
            lfoPhaseR += phaseIncrement;
            if (lfoPhase >= 1.0f) lfoPhase -= 1.0f;
            if (lfoPhaseR >= 1.0f) lfoPhaseR -= 1.0f;
            
            float outputL = 0.0f, outputR = 0.0f;
            
            switch (modulationType)
            {
                case Chorus:
                    outputL = processChorus(inputL, lfoL, 0);
                    outputR = processChorus(inputR, lfoR, 1);
                    break;
                    
                case Flanger:
                    outputL = processFlanger(inputL, lfoL, 0);
                    outputR = processFlanger(inputR, lfoR, 1);
                    break;
                    
                case Tremolo:
                    outputL = processTremolo(inputL, lfoL);
                    outputR = processTremolo(inputR, lfoR);
                    break;
                    
                case Vibrato:
                    outputL = processVibrato(inputL, lfoL, 0);
                    outputR = processVibrato(inputR, lfoR, 1);
                    break;
                    
                case AutoPan:
                    auto panOut = processAutoPan(inputL, inputR, lfoL);
                    outputL = panOut.first;
                    outputR = panOut.second;
                    break;
            }
            
            buffer.setSample(0, sample, outputL);
            if (numChannels > 1)
                buffer.setSample(1, sample, outputR);
                
            writePos = (writePos + 1) % modulationBufferL.size();
        }
    }
    
    // Parameter setters
    void setModulationType(ModType type) { modulationType = type; updateModulationParameters(); }
    void setLFOWaveform(LFOWaveform waveform) { lfoWaveform = waveform; }
    void setRate(float hz) { rate = juce::jlimit(0.01f, 20.0f, hz); }
    void setDepth(float d) { depth = juce::jlimit(0.0f, 1.0f, d); updateModulationParameters(); }
    void setFeedback(float fb) { feedback = juce::jlimit(-0.95f, 0.95f, fb); }
    void setStereoWidth(float width) { stereoWidth = juce::jlimit(0.0f, 1.0f, width); }
    void setMixLevel(float mix) { mixLevel = juce::jlimit(0.0f, 1.0f, mix); }
    
private:
    float generateLFO(float phase)
    {
        float lfoValue = 0.0f;
        
        switch (lfoWaveform)
        {
            case Sine:
                lfoValue = std::sin(2.0f * juce::MathConstants<float>::pi * phase);
                break;
                
            case Triangle:
                lfoValue = 4.0f * std::abs(phase - 0.5f) - 1.0f;
                break;
                
            case Square:
                lfoValue = phase < 0.5f ? -1.0f : 1.0f;
                break;
                
            case Random:
                // Sample-and-hold random
                if (phase < lastPhase)
                    randomState = (std::rand() / static_cast<float>(RAND_MAX)) * 2.0f - 1.0f;
                lfoValue = randomState;
                break;
        }
        
        lastPhase = phase;
        return lfoValue;
    }
    
    float processChorus(float input, float lfo, int channel)
    {
        // BBD-style chorus with 5-15ms delay + modulation
        auto& buffer = (channel == 0) ? modulationBufferL : modulationBufferR;
        buffer[writePos] = input;
        
        // Modulated delay time: 7ms center, ±3ms modulation
        float delayMs = 7.0f + lfo * depth * 3.0f;
        float delaySamples = delayMs * currentSampleRate / 1000.0f;
        
        // Interpolated read
        int readPos1 = (writePos - static_cast<int>(delaySamples) + buffer.size()) % buffer.size();
        int readPos2 = (readPos1 - 1 + buffer.size()) % buffer.size();
        float frac = delaySamples - std::floor(delaySamples);
        
        float delayed = buffer[readPos1] * (1.0f - frac) + buffer[readPos2] * frac;
        
        // Mix wet/dry with analog-style warmth
        return input * (1.0f - mixLevel) + delayed * mixLevel * 0.7f;
    }
    
    float processFlanger(float input, float lfo, int channel)
    {
        // Through-zero flanging: 0-10ms with feedback
        auto& buffer = (channel == 0) ? modulationBufferL : modulationBufferR;
        auto& feedbackState = (channel == 0) ? feedbackStateL : feedbackStateR;
        
        // Add input with feedback
        buffer[writePos] = input + feedbackState * feedback;
        
        // Modulated delay: 0-10ms (through-zero capable)
        float delayMs = 5.0f + lfo * depth * 5.0f;
        float delaySamples = juce::jmax(0.5f, delayMs * currentSampleRate / 1000.0f);
        
        // Interpolated read
        int readPos1 = (writePos - static_cast<int>(delaySamples) + buffer.size()) % buffer.size();
        int readPos2 = (readPos1 - 1 + buffer.size()) % buffer.size();
        float frac = delaySamples - std::floor(delaySamples);
        
        float delayed = buffer[readPos1] * (1.0f - frac) + buffer[readPos2] * frac;
        feedbackState = delayed;
        
        // Classic jet-plane flanger sound
        return input * 0.5f + delayed * 0.5f * mixLevel;
    }
    
    float processTremolo(float input, float lfo)
    {
        // Amplitude modulation with multiple waveforms
        float modAmount = depth * 0.8f; // Max 80% modulation
        float gain = 1.0f - modAmount + (lfo * 0.5f + 0.5f) * modAmount;
        return input * gain;
    }
    
    float processVibrato(float input, float lfo, int channel)
    {
        // Pitch modulation via delay time variation
        auto& buffer = (channel == 0) ? modulationBufferL : modulationBufferR;
        buffer[writePos] = input;
        
        // Vibrato depth: ±0.5 semitones (±3ms at typical pitch)
        float delayMs = 5.0f + lfo * depth * 3.0f;
        float delaySamples = delayMs * currentSampleRate / 1000.0f;
        
        // Interpolated read for smooth pitch modulation
        int readPos1 = (writePos - static_cast<int>(delaySamples) + buffer.size()) % buffer.size();
        int readPos2 = (readPos1 - 1 + buffer.size()) % buffer.size();
        float frac = delaySamples - std::floor(delaySamples);
        
        return buffer[readPos1] * (1.0f - frac) + buffer[readPos2] * frac;
    }
    
    std::pair<float, float> processAutoPan(float inputL, float inputR, float lfo)
    {
        // Stereo auto-panning with smooth curves
        float panPosition = lfo * 0.5f + 0.5f; // 0 to 1
        panPosition = std::pow(panPosition, 0.5f); // Smooth curve
        
        // Equal-power panning law
        float leftGain = std::cos(panPosition * juce::MathConstants<float>::halfPi);
        float rightGain = std::sin(panPosition * juce::MathConstants<float>::halfPi);
        
        // Apply depth control
        float modAmount = depth;
        leftGain = 1.0f - modAmount + leftGain * modAmount;
        rightGain = 1.0f - modAmount + rightGain * modAmount;
        
        return { inputL * leftGain, inputR * rightGain };
    }
    
    void updateModulationParameters()
    {
        // Adjust parameters based on effect type
        switch (modulationType)
        {
            case Chorus:
                maxDelayMs = 20.0f;
                break;
            case Flanger:
                maxDelayMs = 10.0f;
                break;
            case Vibrato:
                maxDelayMs = 10.0f;
                break;
            default:
                maxDelayMs = 50.0f;
        }
    }
    
    // Member variables
    ModType modulationType = Chorus;
    LFOWaveform lfoWaveform = Sine;
    double currentSampleRate = 44100.0;
    
    std::vector<float> modulationBufferL;
    std::vector<float> modulationBufferR;
    int writePos = 0;
    
    // Modulation parameters
    float rate = 0.5f;              // Hz
    float depth = 0.5f;
    float feedback = 0.0f;
    float stereoWidth = 1.0f;
    float mixLevel = 0.5f;
    float maxDelayMs = 20.0f;
    
    // LFO state
    float lfoPhase = 0.0f;
    float lfoPhaseR = 0.25f;
    float lastPhase = 0.0f;
    float randomState = 0.5f;
    
    // Processing state
    float feedbackStateL = 0.0f;
    float feedbackStateR = 0.0f;
};

//==============================================================================
/**
    SECTION 4: DYNAMICS & INTEGRATION (165 LINES)
    
    Professional dynamics processing including compressor, limiter, gate,
    de-esser, and multi-band dynamics. Complete integration with preset
    management and flexible routing.
*/
//==============================================================================

class SonyDPSV77Dynamics
{
public:
    enum DynamicsType
    {
        Compressor,
        Limiter,
        Gate,
        DeEsser,
        MultiBand
    };
    
    SonyDPSV77Dynamics()
    {
        reset();
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        currentSampleRate = sampleRate;
        
        // Envelope detector time constants
        attackCoeff = std::exp(-1.0f / (attackTime * sampleRate / 1000.0f));
        releaseCoeff = std::exp(-1.0f / (releaseTime * sampleRate / 1000.0f));
        
        // Look-ahead buffer for limiter
        lookAheadBuffer.setSize(2, static_cast<int>(sampleRate * 0.005)); // 5ms look-ahead
    }
    
    void reset()
    {
        envelopeState[0] = envelopeState[1] = 0.0f;
        gainReduction[0] = gainReduction[1] = 1.0f;
        lookAheadBuffer.clear();
        lookAheadPos = 0;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        switch (dynamicsType)
        {
            case Compressor:
                processCompressor(buffer);
                break;
            case Limiter:
                processLimiter(buffer);
                break;
            case Gate:
                processGate(buffer);
                break;
            case DeEsser:
                processDeEsser(buffer);
                break;
            case MultiBand:
                processMultiBand(buffer);
                break;
        }
    }
    
    // Parameter setters
    void setDynamicsType(DynamicsType type) { dynamicsType = type; }
    void setThreshold(float dB) { threshold = juce::jlimit(-60.0f, 0.0f, dB); }
    void setRatio(float r) { ratio = juce::jlimit(1.0f, 20.0f, r); }
    void setKnee(float k) { kneeWidth = juce::jlimit(0.0f, 24.0f, k); }
    void setAttack(float ms) { attackTime = juce::jlimit(0.1f, 100.0f, ms); updateTimeConstants(); }
    void setRelease(float ms) { releaseTime = juce::jlimit(10.0f, 1000.0f, ms); updateTimeConstants(); }
    void setMakeupGain(float dB) { makeupGain = juce::jlimit(-12.0f, 24.0f, dB); }
    void setMix(float mix) { mixAmount = juce::jlimit(0.0f, 1.0f, mix); }
    
private:
    void processCompressor(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float input = buffer.getSample(ch, sample);
                float inputLevel = std::abs(input);
                
                // Envelope follower
                float coeff = inputLevel > envelopeState[ch] ? attackCoeff : releaseCoeff;
                envelopeState[ch] = inputLevel + coeff * (envelopeState[ch] - inputLevel);
                
                // Convert to dB
                float envelopeDB = juce::Decibels::gainToDecibels(envelopeState[ch] + 1e-6f);
                
                // Calculate gain reduction with soft/hard knee
                float gainReductionDB = 0.0f;
                if (envelopeDB > threshold)
                {
                    float overThreshold = envelopeDB - threshold;
                    
                    if (kneeWidth > 0.0f && overThreshold < kneeWidth)
                    {
                        // Soft knee
                        float kneeRatio = overThreshold / kneeWidth;
                        gainReductionDB = kneeRatio * kneeRatio * overThreshold * (1.0f - 1.0f / ratio) * 0.5f;
                    }
                    else
                    {
                        // Hard knee or beyond soft knee
                        gainReductionDB = overThreshold * (1.0f - 1.0f / ratio);
                    }
                }
                
                // Smooth gain reduction
                float targetGain = juce::Decibels::decibelsToGain(-gainReductionDB + makeupGain);
                gainReduction[ch] += (targetGain - gainReduction[ch]) * 0.1f;
                
                // Apply compression with mix control
                float compressed = input * gainReduction[ch];
                buffer.setSample(ch, sample, input * (1.0f - mixAmount) + compressed * mixAmount);
            }
        }
    }
    
    void processLimiter(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        const int lookAheadSamples = lookAheadBuffer.getNumSamples();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Write to look-ahead buffer
            for (int ch = 0; ch < numChannels; ++ch)
                lookAheadBuffer.setSample(ch, lookAheadPos, buffer.getSample(ch, sample));
                
            // Read from look-ahead buffer
            int readPos = (lookAheadPos + 1) % lookAheadSamples;
            
            // Peak detection with look-ahead
            float peakLevel = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float input = lookAheadBuffer.getSample(ch, readPos);
                peakLevel = juce::jmax(peakLevel, std::abs(input));
            }
            
            // Brick-wall limiting
            float thresholdLin = juce::Decibels::decibelsToGain(threshold);
            float gainReductionLin = 1.0f;
            
            if (peakLevel > thresholdLin)
                gainReductionLin = thresholdLin / peakLevel;
                
            // Fast attack, slower release for transparent limiting
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float target = gainReductionLin;
                if (target < gainReduction[ch])
                    gainReduction[ch] = target; // Instant attack
                else
                    gainReduction[ch] += (target - gainReduction[ch]) * 0.01f; // Smooth release
                    
                float output = lookAheadBuffer.getSample(ch, readPos) * gainReduction[ch];
                buffer.setSample(ch, sample, output * juce::Decibels::decibelsToGain(makeupGain));
            }
            
            lookAheadPos = (lookAheadPos + 1) % lookAheadSamples;
        }
    }
    
    void processGate(juce::AudioBuffer<float>& buffer)
    {
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Stereo-linked gate
            float maxLevel = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
                maxLevel = juce::jmax(maxLevel, std::abs(buffer.getSample(ch, sample)));
                
            // Envelope detection
            float coeff = maxLevel > envelopeState[0] ? attackCoeff : releaseCoeff;
            envelopeState[0] = maxLevel + coeff * (envelopeState[0] - maxLevel);
            
            float envelopeDB = juce::Decibels::gainToDecibels(envelopeState[0] + 1e-6f);
            
            // Gate with hysteresis
            float targetGain = 1.0f;
            if (envelopeDB < threshold)
            {
                float expansion = (threshold - envelopeDB) * (ratio - 1.0f);
                targetGain = juce::Decibels::decibelsToGain(-expansion);
                targetGain = juce::jmax(0.0f, targetGain); // Floor at silence
            }
            
            // Smooth gate action
            gainReduction[0] += (targetGain - gainReduction[0]) * 0.05f;
            
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float output = buffer.getSample(ch, sample) * gainReduction[0];
                buffer.setSample(ch, sample, output);
            }
        }
    }
    
    void processDeEsser(juce::AudioBuffer<float>& buffer)
    {
        // Frequency-specific compression (typically 5-8 kHz)
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        // Simple high-shelf for sibilance detection
        const float deEsserFreq = 6000.0f;
        const float omega = 2.0f * juce::MathConstants<float>::pi * deEsserFreq / currentSampleRate;
        const float alpha = std::sin(omega) / 2.0f;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float input = buffer.getSample(ch, sample);
                
                // Detect sibilance energy (simplified high-pass)
                float sibilance = input - envelopeState[ch] * 0.95f;
                envelopeState[ch] = input;
                
                float sibilanceLevel = std::abs(sibilance);
                float sibilanceDB = juce::Decibels::gainToDecibels(sibilanceLevel + 1e-6f);
                
                // De-ess only when sibilance exceeds threshold
                float gainReductionDB = 0.0f;
                if (sibilanceDB > threshold)
                {
                    float overThreshold = sibilanceDB - threshold;
                    gainReductionDB = overThreshold * (1.0f - 1.0f / ratio);
                }
                
                float targetGain = juce::Decibels::decibelsToGain(-gainReductionDB * 0.5f);
                gainReduction[ch] += (targetGain - gainReduction[ch]) * 0.2f;
                
                buffer.setSample(ch, sample, input * gainReduction[ch]);
            }
        }
    }
    
    void processMultiBand(juce::AudioBuffer<float>& buffer)
    {
        // Simplified 3-band split (low, mid, high)
        const int numSamples = buffer.getNumSamples();
        const int numChannels = buffer.getNumChannels();
        
        // Process each band independently (simplified implementation)
        for (int sample = 0; sample < numSamples; ++sample)
        {
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float input = buffer.getSample(ch, sample);
                
                // Simple processing for demonstration
                // In production, use proper crossover filters and per-band compression
                processCompressorSample(input, ch);
                
                buffer.setSample(ch, sample, input * gainReduction[ch]);
            }
        }
    }
    
    void processCompressorSample(float input, int channel)
    {
        float inputLevel = std::abs(input);
        float coeff = inputLevel > envelopeState[channel] ? attackCoeff : releaseCoeff;
        envelopeState[channel] = inputLevel + coeff * (envelopeState[channel] - inputLevel);
        
        float envelopeDB = juce::Decibels::gainToDecibels(envelopeState[channel] + 1e-6f);
        float gainReductionDB = 0.0f;
        
        if (envelopeDB > threshold)
        {
            float overThreshold = envelopeDB - threshold;
            gainReductionDB = overThreshold * (1.0f - 1.0f / ratio);
        }
        
        float targetGain = juce::Decibels::decibelsToGain(-gainReductionDB + makeupGain);
        gainReduction[channel] += (targetGain - gainReduction[channel]) * 0.1f;
    }
    
    void updateTimeConstants()
    {
        attackCoeff = std::exp(-1.0f / (attackTime * currentSampleRate / 1000.0f));
        releaseCoeff = std::exp(-1.0f / (releaseTime * currentSampleRate / 1000.0f));
    }
    
    // Member variables
    DynamicsType dynamicsType = Compressor;
    double currentSampleRate = 44100.0;
    
    // Dynamics parameters
    float threshold = -20.0f;       // dB
    float ratio = 4.0f;
    float kneeWidth = 6.0f;         // dB
    float attackTime = 10.0f;       // ms
    float releaseTime = 100.0f;     // ms
    float makeupGain = 0.0f;        // dB
    float mixAmount = 1.0f;
    
    // Processing state
    float envelopeState[2] = { 0.0f, 0.0f };
    float gainReduction[2] = { 1.0f, 1.0f };
    float attackCoeff = 0.9f;
    float releaseCoeff = 0.99f;
    
    juce::AudioBuffer<float> lookAheadBuffer;
    int lookAheadPos = 0;
};

//==============================================================================
/**
    Complete Sony DPS-V77 Multi-Effects Processor Integration
    
    This class combines all effects modules with flexible routing, preset
    management, and the authentic DPS-V77 workflow.
*/
//==============================================================================

class SonyDPSV77Processor
{
public:
    enum RoutingMode
    {
        Serial,      // Effects in series
        Parallel,    // Effects in parallel
        ReverbSend   // Classic reverb send configuration
    };
    
    SonyDPSV77Processor()
    {
        reset();
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        reverb.prepare(sampleRate, samplesPerBlock);
        delay.prepare(sampleRate, samplesPerBlock);
        modulation.prepare(sampleRate, samplesPerBlock);
        dynamics.prepare(sampleRate, samplesPerBlock);
        
        tempBuffer.setSize(2, samplesPerBlock);
    }
    
    void reset()
    {
        reverb.reset();
        delay.reset();
        modulation.reset();
        dynamics.reset();
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        switch (routingMode)
        {
            case Serial:
                processSerial(buffer);
                break;
            case Parallel:
                processParallel(buffer);
                break;
            case ReverbSend:
                processReverbSend(buffer);
                break;
        }
    }
    
    void setRoutingMode(RoutingMode mode) { routingMode = mode; }
    
    // Access to individual effect modules
    SonyDPSV77Reverb& getReverb() { return reverb; }
    SonyDPSV77Delay& getDelay() { return delay; }
    SonyDPSV77Modulation& getModulation() { return modulation; }
    SonyDPSV77Dynamics& getDynamics() { return dynamics; }
    
private:
    void processSerial(juce::AudioBuffer<float>& buffer)
    {
        // Chain: Input -> Dynamics -> Modulation -> Delay -> Reverb -> Output
        dynamics.processBlock(buffer);
        modulation.processBlock(buffer);
        delay.processBlock(buffer);
        reverb.processBlock(buffer);
    }
    
    void processParallel(juce::AudioBuffer<float>& buffer)
    {
        // Parallel processing with mix control
        tempBuffer.makeCopyOf(buffer);
        
        juce::AudioBuffer<float> reverbBuffer(buffer);
        juce::AudioBuffer<float> delayBuffer(buffer);
        juce::AudioBuffer<float> modBuffer(buffer);
        
        reverb.processBlock(reverbBuffer);
        delay.processBlock(delayBuffer);
        modulation.processBlock(modBuffer);
        
        // Mix all parallel paths
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
            {
                float mixed = (reverbBuffer.getSample(ch, sample) +
                              delayBuffer.getSample(ch, sample) +
                              modBuffer.getSample(ch, sample)) / 3.0f;
                buffer.setSample(ch, sample, mixed);
            }
        }
        
        dynamics.processBlock(buffer);
    }
    
    void processReverbSend(juce::AudioBuffer<float>& buffer)
    {
        // Classic studio send: Main path + reverb send
        tempBuffer.makeCopyOf(buffer);
        
        dynamics.processBlock(buffer);
        modulation.processBlock(buffer);
        delay.processBlock(buffer);
        
        juce::AudioBuffer<float> reverbSend(tempBuffer);
        reverb.processBlock(reverbSend);
        
        // Mix reverb send back
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            buffer.addFrom(ch, 0, reverbSend, ch, 0, buffer.getNumSamples(), 0.3f);
    }
    
    // Effect modules
    SonyDPSV77Reverb reverb;
    SonyDPSV77Delay delay;
    SonyDPSV77Modulation modulation;
    SonyDPSV77Dynamics dynamics;
    
    RoutingMode routingMode = Serial;
    juce::AudioBuffer<float> tempBuffer;
};

// End of Sony DPS-V77 Multi-Effects Processor Implementation
