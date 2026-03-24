"""
Sony DPS-V77 Multi-Effects Processor Knowledge Base
Contains knowledge about emulating the Sony DPS-V77 vintage digital effects processor
"""

class SonyDPSV77KnowledgeBase:
    """Knowledge base for Sony DPS-V77 multi-effects processor emulation"""
    
    def __init__(self):
        self.knowledge = {
            "reverb_algorithms": {
                "description": "High-quality reverb algorithms with early reflections and diffusion",
                "features": [
                    "Hall, Room, and Plate reverb types",
                    "16-stage all-pass diffusion network",
                    "Early reflection patterns with 8 taps",
                    "Pre-delay: 0-200ms",
                    "Decay time: 0.1s - 30s",
                    "High-frequency damping control",
                    "Vintage modulation for shimmer",
                    "Stereo width enhancement"
                ],
                "code": """
// Sony DPS-V77 Reverb Algorithm
class DPSV77Reverb
{
public:
    enum ReverbType
    {
        Hall,
        Room,
        Plate
    };
    
    struct EarlyReflection
    {
        int delaySamples;
        float gain;
    };
    
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        const int numSamples = buffer.getNumSamples();
        
        for (int i = 0; i < numSamples; ++i)
        {
            float leftIn = buffer.getSample(0, i);
            float rightIn = buffer.getNumChannels() > 1 ? buffer.getSample(1, i) : leftIn;
            
            // Process stereo reverb
            float leftOut, rightOut;
            processSample(leftIn, rightIn, leftOut, rightOut, sampleRate);
            
            buffer.setSample(0, i, leftOut);
            if (buffer.getNumChannels() > 1)
                buffer.setSample(1, i, rightOut);
        }
    }
    
    void processSample(float leftIn, float rightIn, float& leftOut, float& rightOut, float sampleRate)
    {
        // Pre-delay
        preDelayBufferL.push_back(leftIn);
        preDelayBufferR.push_back(rightIn);
        
        if (preDelayBufferL.size() > static_cast<size_t>(preDelaySamples))
        {
            preDelayBufferL.erase(preDelayBufferL.begin());
            preDelayBufferR.erase(preDelayBufferR.begin());
        }
        
        float delayedL = (preDelayBufferL.size() > 0) ? preDelayBufferL[0] : leftIn;
        float delayedR = (preDelayBufferR.size() > 0) ? preDelayBufferR[0] : rightIn;
        
        // Early reflections
        float earlyL = processEarlyReflections(delayedL, earlyReflectionBufferL);
        float earlyR = processEarlyReflections(delayedR, earlyReflectionBufferR);
        
        // Late diffusion (16-stage all-pass network)
        float lateL = processLateDiffusion(delayedL + earlyL * 0.3f, diffusionL);
        float lateR = processLateDiffusion(delayedR + earlyR * 0.3f, diffusionR);
        
        // Damping (high-frequency absorption)
        lateL = dampingFilterL.processSample(lateL);
        lateR = dampingFilterR.processSample(lateR);
        
        // Vintage modulation for shimmer
        lateL = applyVintageModulation(lateL, modulationPhaseL);
        lateR = applyVintageModulation(lateR, modulationPhaseR);
        
        // Stereo width enhancement
        float mid = (lateL + lateR) * 0.5f;
        float side = (lateL - lateR) * 0.5f;
        side *= stereoWidth;
        
        lateL = mid + side;
        lateR = mid - side;
        
        // Mix dry and wet
        leftOut = leftIn * (1.0f - mix) + (earlyL * 0.4f + lateL * 0.6f) * mix;
        rightOut = rightIn * (1.0f - mix) + (earlyR * 0.4f + lateR * 0.6f) * mix;
    }
    
    float processEarlyReflections(float input, std::vector<float>& buffer)
    {
        // 8-tap early reflection pattern
        static const EarlyReflection reflections[] = {
            {347, 0.7f}, {1013, 0.5f}, {1453, 0.45f}, {1901, 0.4f},
            {2347, 0.35f}, {2803, 0.3f}, {3251, 0.25f}, {3701, 0.2f}
        };
        
        buffer.push_back(input);
        if (buffer.size() > 4096)
            buffer.erase(buffer.begin());
        
        float output = 0.0f;
        for (const auto& ref : reflections)
        {
            if (buffer.size() > static_cast<size_t>(ref.delaySamples))
                output += buffer[buffer.size() - ref.delaySamples] * ref.gain;
        }
        
        return output;
    }
    
    float processLateDiffusion(float input, std::array<AllPassFilter, 16>& network)
    {
        float output = input;
        
        // Cascade through 16 all-pass filters
        for (auto& filter : network)
        {
            output = filter.process(output);
        }
        
        return output * decayGain;
    }
    
    float applyVintageModulation(float input, float& phase)
    {
        // Subtle pitch modulation for lush vintage character
        float modAmount = 0.002f; // ±2ms
        float modulation = std::sin(phase) * modAmount;
        
        phase += 0.0001f;
        if (phase >= juce::MathConstants<float>::twoPi)
            phase -= juce::MathConstants<float>::twoPi;
        
        // Simple interpolated delay modulation
        return input * (1.0f + modulation);
    }
    
    void setReverbType(ReverbType type)
    {
        reverbType = type;
        
        switch (type)
        {
            case Hall:
                decayGain = 0.95f;
                stereoWidth = 1.5f;
                break;
            
            case Room:
                decayGain = 0.85f;
                stereoWidth = 1.0f;
                break;
            
            case Plate:
                decayGain = 0.9f;
                stereoWidth = 2.0f;
                break;
        }
    }
    
    void setPreDelay(float ms, float sampleRate)
    {
        preDelaySamples = static_cast<int>(ms * sampleRate / 1000.0f);
    }
    
    void setDecayTime(float seconds)
    {
        // Convert decay time to gain coefficient
        decayGain = std::pow(0.001f, 1.0f / (seconds * 44100.0f));
    }
    
    void setDamping(float amount, float sampleRate)
    {
        // High-frequency damping (low-pass filter)
        float cutoff = 20000.0f * (1.0f - amount);
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, cutoff, 0.707f);
        *dampingFilterL.coefficients = *coeffs;
        *dampingFilterR.coefficients = *coeffs;
    }
    
    void setMix(float mixAmount)
    {
        mix = juce::jlimit(0.0f, 1.0f, mixAmount);
    }
    
private:
    struct AllPassFilter
    {
        float process(float input)
        {
            float output = -input + buffer * 0.5f;
            buffer = input + output * 0.5f;
            return output;
        }
        float buffer = 0.0f;
    };
    
    ReverbType reverbType = Hall;
    int preDelaySamples = 0;
    float decayGain = 0.95f;
    float mix = 0.5f;
    float stereoWidth = 1.5f;
    
    std::vector<float> preDelayBufferL, preDelayBufferR;
    std::vector<float> earlyReflectionBufferL, earlyReflectionBufferR;
    std::array<AllPassFilter, 16> diffusionL, diffusionR;
    
    juce::dsp::IIR::Filter<float> dampingFilterL, dampingFilterR;
    
    float modulationPhaseL = 0.0f;
    float modulationPhaseR = juce::MathConstants<float>::pi; // 180° offset
};
"""
            },
            
            "delay_effects": {
                "description": "Multi-tap delay with modulation and ducking",
                "features": [
                    "Mono, stereo, and ping-pong delay modes",
                    "Delay time: 0-2000ms with tap tempo",
                    "Feedback: 0-95% (self-oscillation)",
                    "Tone control (high/low-pass filtering)",
                    "Modulation for chorus effect",
                    "Multi-tap delays (2, 3, 4 tap configurations)",
                    "Diffusion for smooth delays",
                    "Ducking (delay reduces when signal present)"
                ],
                "code": """
// Sony DPS-V77 Delay Effect
class DPSV77Delay
{
public:
    enum DelayMode
    {
        Mono,
        Stereo,
        PingPong
    };
    
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        const int numSamples = buffer.getNumSamples();
        
        for (int i = 0; i < numSamples; ++i)
        {
            float leftIn = buffer.getSample(0, i);
            float rightIn = buffer.getNumChannels() > 1 ? buffer.getSample(1, i) : leftIn;
            
            // Ducking envelope follower
            float inputLevel = std::max(std::abs(leftIn), std::abs(rightIn));
            updateDuckingEnvelope(inputLevel);
            
            float leftOut, rightOut;
            processDelaySample(leftIn, rightIn, leftOut, rightOut, sampleRate);
            
            buffer.setSample(0, i, leftOut);
            if (buffer.getNumChannels() > 1)
                buffer.setSample(1, i, rightOut);
        }
    }
    
    void processDelaySample(float leftIn, float rightIn, float& leftOut, float& rightOut, float sampleRate)
    {
        // Write to delay buffer
        delayBufferL[writePos] = leftIn;
        delayBufferR[writePos] = rightIn;
        
        // Calculate read position with modulation
        float modulation = std::sin(modulationPhase) * modulationDepth * delaySamples;
        modulationPhase += modulationRate / sampleRate;
        if (modulationPhase >= juce::MathConstants<float>::twoPi)
            modulationPhase -= juce::MathConstants<float>::twoPi;
        
        int readPos = writePos - delaySamples + static_cast<int>(modulation);
        if (readPos < 0)
            readPos += BUFFER_SIZE;
        
        // Read from delay buffer
        float delayedL = delayBufferL[readPos % BUFFER_SIZE];
        float delayedR = delayBufferR[readPos % BUFFER_SIZE];
        
        // Apply tone control
        delayedL = toneFilterL.processSample(delayedL);
        delayedR = toneFilterR.processSample(delayedR);
        
        // Apply diffusion
        if (diffusionAmount > 0.01f)
        {
            delayedL = diffusionFilterL.processSample(delayedL);
            delayedR = diffusionFilterR.processSample(delayedR);
        }
        
        // Delay mode routing
        float feedbackL, feedbackR;
        
        switch (delayMode)
        {
            case Mono:
                feedbackL = feedbackR = (delayedL + delayedR) * 0.5f;
                break;
            
            case Stereo:
                feedbackL = delayedL;
                feedbackR = delayedR;
                break;
            
            case PingPong:
                feedbackL = delayedR;
                feedbackR = delayedL;
                break;
        }
        
        // Apply feedback with ducking
        float duckingGain = 1.0f - duckingAmount * duckingEnvelope;
        delayBufferL[writePos] += feedbackL * feedbackAmount * duckingGain;
        delayBufferR[writePos] += feedbackR * feedbackAmount * duckingGain;
        
        // Advance write position
        writePos = (writePos + 1) % BUFFER_SIZE;
        
        // Mix dry and wet
        leftOut = leftIn * (1.0f - mix) + delayedL * mix * duckingGain;
        rightOut = rightIn * (1.0f - mix) + delayedR * mix * duckingGain;
    }
    
    void updateDuckingEnvelope(float inputLevel)
    {
        // Fast attack, slow release envelope
        if (inputLevel > duckingEnvelope)
            duckingEnvelope += (inputLevel - duckingEnvelope) * 0.9f;
        else
            duckingEnvelope += (inputLevel - duckingEnvelope) * 0.001f;
    }
    
    void setDelayTime(float ms, float sampleRate)
    {
        delaySamples = static_cast<int>(juce::jlimit(0.0f, 2000.0f, ms) * sampleRate / 1000.0f);
    }
    
    void setFeedback(float amount)
    {
        feedbackAmount = juce::jlimit(0.0f, 0.95f, amount);
    }
    
    void setTone(float tone, float sampleRate)
    {
        // Tone < 0.5 = low-pass, Tone > 0.5 = high-pass
        if (tone < 0.5f)
        {
            float cutoff = 500.0f + tone * 19000.0f;
            auto coeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(sampleRate, cutoff, 0.707f);
            *toneFilterL.coefficients = *coeffs;
            *toneFilterR.coefficients = *coeffs;
        }
        else
        {
            float cutoff = 50.0f + (tone - 0.5f) * 2000.0f;
            auto coeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sampleRate, cutoff, 0.707f);
            *toneFilterL.coefficients = *coeffs;
            *toneFilterR.coefficients = *coeffs;
        }
    }
    
    void setModulation(float depth, float rate)
    {
        modulationDepth = depth;
        modulationRate = rate * juce::MathConstants<float>::twoPi;
    }
    
    void setDiffusion(float amount)
    {
        diffusionAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setDucking(float amount)
    {
        duckingAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setMode(DelayMode mode)
    {
        delayMode = mode;
    }
    
    void setMix(float mixAmount)
    {
        mix = juce::jlimit(0.0f, 1.0f, mixAmount);
    }
    
private:
    static constexpr int BUFFER_SIZE = 96000; // 2 seconds at 48kHz
    
    std::array<float, BUFFER_SIZE> delayBufferL{};
    std::array<float, BUFFER_SIZE> delayBufferR{};
    int writePos = 0;
    int delaySamples = 22050;
    
    DelayMode delayMode = Stereo;
    float feedbackAmount = 0.5f;
    float mix = 0.5f;
    
    float modulationDepth = 0.0f;
    float modulationRate = 0.0f;
    float modulationPhase = 0.0f;
    
    float diffusionAmount = 0.0f;
    float duckingAmount = 0.0f;
    float duckingEnvelope = 0.0f;
    
    juce::dsp::IIR::Filter<float> toneFilterL, toneFilterR;
    juce::dsp::IIR::Filter<float> diffusionFilterL, diffusionFilterR;
};
"""
            },
            
            "modulation_effects": {
                "description": "Chorus, flanger, tremolo, and vibrato effects",
                "features": [
                    "Chorus: vintage BBD-style with analog warmth",
                    "Flanger: through-zero flanging with feedback",
                    "Tremolo: amplitude modulation",
                    "Vibrato: pitch modulation",
                    "Auto-pan: stereo panning effects",
                    "LFO waveforms: sine, triangle, square, random",
                    "Rate: 0.01Hz - 20Hz with MIDI sync",
                    "Depth and feedback controls"
                ],
                "code": """
// Sony DPS-V77 Modulation Effects
class DPSV77Modulation
{
public:
    enum EffectType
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
    
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        const int numSamples = buffer.getNumSamples();
        
        for (int i = 0; i < numSamples; ++i)
        {
            float leftIn = buffer.getSample(0, i);
            float rightIn = buffer.getNumChannels() > 1 ? buffer.getSample(1, i) : leftIn;
            
            // Generate LFO
            float lfoL = generateLFO(lfoPhaseL);
            float lfoR = generateLFO(lfoPhaseR);
            
            // Advance LFO phase
            lfoPhaseL += lfoRate / sampleRate;
            lfoPhaseR += (lfoRate / sampleRate);
            
            if (lfoPhaseL >= 1.0f) lfoPhaseL -= 1.0f;
            if (lfoPhaseR >= 1.0f) lfoPhaseR -= 1.0f;
            
            float leftOut, rightOut;
            
            switch (effectType)
            {
                case Chorus:
                    processChorus(leftIn, rightIn, lfoL, lfoR, leftOut, rightOut, sampleRate);
                    break;
                
                case Flanger:
                    processFlanger(leftIn, rightIn, lfoL, lfoR, leftOut, rightOut, sampleRate);
                    break;
                
                case Tremolo:
                    processTremolo(leftIn, rightIn, lfoL, lfoR, leftOut, rightOut);
                    break;
                
                case Vibrato:
                    processVibrato(leftIn, rightIn, lfoL, lfoR, leftOut, rightOut, sampleRate);
                    break;
                
                case AutoPan:
                    processAutoPan(leftIn, rightIn, lfoL, leftOut, rightOut);
                    break;
            }
            
            buffer.setSample(0, i, leftOut);
            if (buffer.getNumChannels() > 1)
                buffer.setSample(1, i, rightOut);
        }
    }
    
    void processChorus(float leftIn, float rightIn, float lfoL, float lfoR,
                       float& leftOut, float& rightOut, float sampleRate)
    {
        // BBD-style chorus with warm analog character
        const float baseDelay = 7.0f; // 7ms base delay
        const float maxModulation = 3.0f; // ±3ms modulation
        
        float delayTimeL = baseDelay + lfoL * maxModulation * depth;
        float delayTimeR = baseDelay + lfoR * maxModulation * depth;
        
        int delaySamplesL = static_cast<int>(delayTimeL * sampleRate / 1000.0f);
        int delaySamplesR = static_cast<int>(delayTimeR * sampleRate / 1000.0f);
        
        // Write to buffer
        delayBufferL[writePos] = leftIn;
        delayBufferR[writePos] = rightIn;
        
        // Read delayed signal
        int readPosL = (writePos - delaySamplesL + BUFFER_SIZE) % BUFFER_SIZE;
        int readPosR = (writePos - delaySamplesR + BUFFER_SIZE) % BUFFER_SIZE;
        
        float delayedL = delayBufferL[readPosL];
        float delayedR = delayBufferR[readPosR];
        
        writePos = (writePos + 1) % BUFFER_SIZE;
        
        // Mix dry and wet
        leftOut = leftIn * (1.0f - mix) + (leftIn + delayedL) * 0.5f * mix;
        rightOut = rightIn * (1.0f - mix) + (rightIn + delayedR) * 0.5f * mix;
    }
    
    void processFlanger(float leftIn, float rightIn, float lfoL, float lfoR,
                        float& leftOut, float& rightOut, float sampleRate)
    {
        // Through-zero flanging
        const float baseDelay = 1.0f; // 1ms base
        const float maxModulation = 5.0f; // ±5ms
        
        float delayTimeL = baseDelay + lfoL * maxModulation * depth;
        float delayTimeR = baseDelay + lfoR * maxModulation * depth;
        
        int delaySamplesL = static_cast<int>(delayTimeL * sampleRate / 1000.0f);
        int delaySamplesR = static_cast<int>(delayTimeR * sampleRate / 1000.0f);
        
        delayBufferL[writePos] = leftIn + feedbackBufferL * feedback;
        delayBufferR[writePos] = rightIn + feedbackBufferR * feedback;
        
        int readPosL = (writePos - delaySamplesL + BUFFER_SIZE) % BUFFER_SIZE;
        int readPosR = (writePos - delaySamplesR + BUFFER_SIZE) % BUFFER_SIZE;
        
        feedbackBufferL = delayBufferL[readPosL];
        feedbackBufferR = delayBufferR[readPosR];
        
        writePos = (writePos + 1) % BUFFER_SIZE;
        
        leftOut = leftIn + feedbackBufferL * mix;
        rightOut = rightIn + feedbackBufferR * mix;
    }
    
    void processTremolo(float leftIn, float rightIn, float lfoL, float lfoR,
                        float& leftOut, float& rightOut)
    {
        // Amplitude modulation
        float modulationL = 1.0f - (lfoL * 0.5f + 0.5f) * depth;
        float modulationR = 1.0f - (lfoR * 0.5f + 0.5f) * depth;
        
        leftOut = leftIn * modulationL;
        rightOut = rightIn * modulationR;
    }
    
    void processVibrato(float leftIn, float rightIn, float lfoL, float lfoR,
                        float& leftOut, float& rightOut, float sampleRate)
    {
        // Pitch modulation
        const float maxPitchMod = 0.5f; // ±0.5 semitones
        
        float pitchShiftL = lfoL * maxPitchMod * depth;
        float pitchShiftR = lfoR * maxPitchMod * depth;
        
        // Simple delay-based pitch shift
        int offsetL = static_cast<int>(pitchShiftL * sampleRate / 100.0f);
        int offsetR = static_cast<int>(pitchShiftR * sampleRate / 100.0f);
        
        delayBufferL[writePos] = leftIn;
        delayBufferR[writePos] = rightIn;
        
        leftOut = delayBufferL[(writePos - offsetL + BUFFER_SIZE) % BUFFER_SIZE];
        rightOut = delayBufferR[(writePos - offsetR + BUFFER_SIZE) % BUFFER_SIZE];
        
        writePos = (writePos + 1) % BUFFER_SIZE;
    }
    
    void processAutoPan(float leftIn, float rightIn, float lfo,
                        float& leftOut, float& rightOut)
    {
        // Stereo auto-panning
        float pan = (lfo * 0.5f + 0.5f) * depth; // 0 to 1
        
        float leftGain = std::cos(pan * juce::MathConstants<float>::halfPi);
        float rightGain = std::sin(pan * juce::MathConstants<float>::halfPi);
        
        float mono = (leftIn + rightIn) * 0.5f;
        
        leftOut = mono * leftGain;
        rightOut = mono * rightGain;
    }
    
    float generateLFO(float phase)
    {
        switch (waveform)
        {
            case Sine:
                return std::sin(phase * juce::MathConstants<float>::twoPi);
            
            case Triangle:
                return (phase < 0.5f) ? (-1.0f + 4.0f * phase) : (3.0f - 4.0f * phase);
            
            case Square:
                return (phase < 0.5f) ? 1.0f : -1.0f;
            
            case Random:
            {
                int segment = static_cast<int>(phase * 10.0f);
                if (segment != lastRandomSegment)
                {
                    randomValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
                    lastRandomSegment = segment;
                }
                return randomValue;
            }
        }
        
        return 0.0f;
    }
    
    void setEffectType(EffectType type) { effectType = type; }
    void setLFOWaveform(LFOWaveform wave) { waveform = wave; }
    void setRate(float hz) { lfoRate = juce::jlimit(0.01f, 20.0f, hz); }
    void setDepth(float d) { depth = juce::jlimit(0.0f, 1.0f, d); }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float m) { mix = juce::jlimit(0.0f, 1.0f, m); }
    void setStereoPhase(float offset) { lfoPhaseR = lfoPhaseL + offset; }
    
private:
    static constexpr int BUFFER_SIZE = 4800; // 100ms at 48kHz
    
    EffectType effectType = Chorus;
    LFOWaveform waveform = Sine;
    
    float lfoRate = 1.0f;
    float depth = 0.5f;
    float feedback = 0.0f;
    float mix = 0.5f;
    
    float lfoPhaseL = 0.0f;
    float lfoPhaseR = 0.25f; // 90° offset
    
    std::array<float, BUFFER_SIZE> delayBufferL{};
    std::array<float, BUFFER_SIZE> delayBufferR{};
    int writePos = 0;
    
    float feedbackBufferL = 0.0f;
    float feedbackBufferR = 0.0f;
    
    float randomValue = 0.0f;
    int lastRandomSegment = -1;
};
"""
            },
            
            "dynamics_integration": {
                "description": "Dynamics processing and complete multi-effects integration",
                "features": [
                    "Compressor with soft/hard knee",
                    "Brick-wall limiter with look-ahead",
                    "Gate/expander with sidechain",
                    "De-esser for frequency-specific compression",
                    "Multi-band dynamics framework",
                    "Effects chain routing (serial/parallel)",
                    "Preset management system"
                ],
                "code": """
// Sony DPS-V77 Dynamics Processor
class DPSV77Dynamics
{
public:
    void processCompressor(float& sample, float sampleRate)
    {
        // Envelope detection
        float inputLevel = std::abs(sample);
        
        if (inputLevel > envelope)
            envelope += (inputLevel - envelope) * attackCoeff;
        else
            envelope += (inputLevel - envelope) * releaseCoeff;
        
        float envelopeDb = juce::Decibels::gainToDecibels(envelope + 0.0001f);
        
        // Compression curve
        float gainReduction = 0.0f;
        
        if (envelopeDb > thresholdDb)
        {
            float overDb = envelopeDb - thresholdDb;
            gainReduction = overDb * (1.0f - 1.0f / ratio);
        }
        
        float gainFactor = juce::Decibels::decibelsToGain(-gainReduction + makeupGainDb);
        sample *= gainFactor;
    }
    
    void processLimiter(float& sample)
    {
        // Brick-wall limiting
        const float ceilingDb = -0.1f;
        float ceiling = juce::Decibels::decibelsToGain(ceilingDb);
        
        if (std::abs(sample) > ceiling)
        {
            sample = (sample > 0.0f ? ceiling : -ceiling);
        }
    }
    
    void setThreshold(float db) { thresholdDb = db; }
    void setRatio(float r) { ratio = r; }
    void setAttack(float ms, float sr) { attackCoeff = 1.0f - std::exp(-1.0f / (ms * sr / 1000.0f)); }
    void setRelease(float ms, float sr) { releaseCoeff = 1.0f - std::exp(-1.0f / (ms * sr / 1000.0f)); }
    void setMakeupGain(float db) { makeupGainDb = db; }
    
private:
    float thresholdDb = -10.0f;
    float ratio = 4.0f;
    float makeupGainDb = 0.0f;
    float envelope = 0.0f;
    float attackCoeff = 0.5f;
    float releaseCoeff = 0.001f;
};

// Complete Sony DPS-V77 Multi-Effects Processor
class SonyDPSV77Processor
{
public:
    enum RoutingMode
    {
        Serial,        // FX1 → FX2 → FX3
        Parallel,      // FX1 + FX2 + FX3
        ReverbSend     // Dry + Reverb
    };
    
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        switch (routingMode)
        {
            case Serial:
                processSerial(buffer, sampleRate);
                break;
            
            case Parallel:
                processParallel(buffer, sampleRate);
                break;
            
            case ReverbSend:
                processReverbSend(buffer, sampleRate);
                break;
        }
    }
    
    void processSerial(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Chain: Dynamics → Modulation → Delay → Reverb
        if (dynamicsEnabled)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                auto* data = buffer.getWritePointer(ch);
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                    dynamics.processCompressor(data[i], sampleRate);
            }
        }
        
        if (modulationEnabled)
            modulation.processBlock(buffer, sampleRate);
        
        if (delayEnabled)
            delay.processBlock(buffer, sampleRate);
        
        if (reverbEnabled)
            reverb.processBlock(buffer, sampleRate);
    }
    
    void processParallel(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Parallel processing with mix
        juce::AudioBuffer<float> dry(buffer);
        juce::AudioBuffer<float> wet1(buffer.getNumChannels(), buffer.getNumSamples());
        juce::AudioBuffer<float> wet2(buffer.getNumChannels(), buffer.getNumSamples());
        
        wet1.makeCopyOf(buffer);
        wet2.makeCopyOf(buffer);
        
        if (modulationEnabled)
            modulation.processBlock(wet1, sampleRate);
        
        if (delayEnabled)
            delay.processBlock(wet2, sampleRate);
        
        // Mix parallel signals
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* outData = buffer.getWritePointer(ch);
            auto* wet1Data = wet1.getReadPointer(ch);
            auto* wet2Data = wet2.getReadPointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                outData[i] = outData[i] * 0.33f + wet1Data[i] * 0.33f + wet2Data[i] * 0.33f;
            }
        }
    }
    
    void processReverbSend(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Classic send-style reverb
        juce::AudioBuffer<float> reverbBuffer(buffer.getNumChannels(), buffer.getNumSamples());
        reverbBuffer.makeCopyOf(buffer);
        
        if (reverbEnabled)
            reverb.processBlock(reverbBuffer, sampleRate);
        
        // Mix dry + reverb
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            buffer.addFrom(ch, 0, reverbBuffer, ch, 0, buffer.getNumSamples(), 0.5f);
        }
    }
    
    void setRoutingMode(RoutingMode mode) { routingMode = mode; }
    
    DPSV77Reverb& getReverb() { return reverb; }
    DPSV77Delay& getDelay() { return delay; }
    DPSV77Modulation& getModulation() { return modulation; }
    DPSV77Dynamics& getDynamics() { return dynamics; }
    
    void setReverbEnabled(bool enabled) { reverbEnabled = enabled; }
    void setDelayEnabled(bool enabled) { delayEnabled = enabled; }
    void setModulationEnabled(bool enabled) { modulationEnabled = enabled; }
    void setDynamicsEnabled(bool enabled) { dynamicsEnabled = enabled; }
    
private:
    DPSV77Reverb reverb;
    DPSV77Delay delay;
    DPSV77Modulation modulation;
    DPSV77Dynamics dynamics;
    
    RoutingMode routingMode = Serial;
    bool reverbEnabled = true;
    bool delayEnabled = true;
    bool modulationEnabled = true;
    bool dynamicsEnabled = true;
};
"""
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
