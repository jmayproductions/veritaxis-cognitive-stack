"""
Serum Wavetable Synthesizer Knowledge Base
Contains wavetable synthesis, modulation, effects, and sound design
"""

class SerumWavetableSynthKnowledgeBase:
    """Knowledge base for Serum wavetable synthesizer by Xfer Records"""
    
    def __init__(self):
        self.knowledge = {
            "wavetable_synthesis": {
                "description": "Advanced wavetable synthesis engine",
                "features": [
                    "Wavetable oscillators",
                    "Wavetable position modulation",
                    "Warp modes (Bend, PWM, etc.)",
                    "Sub oscillator",
                    "Noise oscillator",
                    "Unison with detune",
                    "Phase randomization",
                    "High-quality resampling"
                ],
                "code": """
// Serum-Style Wavetable Synthesizer
class WavetableSynthesizer
{
public:
    struct Wavetable
    {
        static constexpr int numFrames = 256;      // Frames in wavetable
        static constexpr int samplesPerFrame = 2048; // Samples per frame
        
        std::array<std::array<float, samplesPerFrame>, numFrames> frames;
        
        void loadFromAudio(const juce::AudioBuffer<float>& audio)
        {
            // Convert audio to wavetable
            // Each frame is one cycle of waveform
            
            int samplesPerCycle = samplesPerFrame;
            int totalCycles = audio.getNumSamples() / samplesPerCycle;
            
            for (int frameIdx = 0; frameIdx < std::min(totalCycles, numFrames); ++frameIdx)
            {
                for (int i = 0; i < samplesPerCycle; ++i)
                {
                    int samplePos = frameIdx * samplesPerCycle + i;
                    frames[frameIdx][i] = audio.getSample(0, samplePos);
                }
            }
        }
        
        float getSample(float framePosition, float phasePosition)
        {
            // Interpolate between wavetable frames
            
            int frameA = static_cast<int>(framePosition);
            int frameB = (frameA + 1) % numFrames;
            float frameMix = framePosition - frameA;
            
            // Get sample from each frame with linear interpolation
            float sampleA = getInterpolatedSample(frameA, phasePosition);
            float sampleB = getInterpolatedSample(frameB, phasePosition);
            
            // Mix between frames
            return sampleA * (1.0f - frameMix) + sampleB * frameMix;
        }
        
        float getInterpolatedSample(int frameIndex, float phasePosition)
        {
            // High-quality interpolation within frame
            
            float exactPos = phasePosition * samplesPerFrame;
            int sampleA = static_cast<int>(exactPos);
            int sampleB = (sampleA + 1) % samplesPerFrame;
            float mix = exactPos - sampleA;
            
            // 4-point Hermite interpolation for smooth playback
            return hermiteInterpolate(
                frames[frameIndex][(sampleA - 1 + samplesPerFrame) % samplesPerFrame],
                frames[frameIndex][sampleA],
                frames[frameIndex][sampleB],
                frames[frameIndex][(sampleB + 1) % samplesPerFrame],
                mix
            );
        }
        
        float hermiteInterpolate(float y0, float y1, float y2, float y3, float mu)
        {
            // 4-point Hermite interpolation
            float mu2 = mu * mu;
            float a0 = -0.5f * y0 + 1.5f * y1 - 1.5f * y2 + 0.5f * y3;
            float a1 = y0 - 2.5f * y1 + 2.0f * y2 - 0.5f * y3;
            float a2 = -0.5f * y0 + 0.5f * y2;
            float a3 = y1;
            
            return a0 * mu * mu2 + a1 * mu2 + a2 * mu + a3;
        }
    };
    
    class WavetableOscillator
    {
    public:
        void process(juce::AudioBuffer<float>& buffer)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                // Get wavetable position (modulated)
                float wtPosition = wavetablePosition + wtPositionMod;
                wtPosition = juce::jlimit(0.0f, 255.0f, wtPosition);
                
                // Generate unison voices with detune
                float sample = 0.0f;
                
                for (int voice = 0; voice < unisonVoices; ++voice)
                {
                    float detune = getVoiceDetune(voice);
                    float voicePhase = phase + voicePhases[voice];
                    
                    // Get sample from wavetable
                    float voiceSample = wavetable.getSample(wtPosition, voicePhase);
                    
                    // Apply stereo spread
                    float pan = getVoicePan(voice);
                    
                    sample += voiceSample;
                    
                    // Advance phase with detune
                    voicePhases[voice] += (frequency * detune) / sampleRate;
                    if (voicePhases[voice] >= 1.0f)
                        voicePhases[voice] -= 1.0f;
                }
                
                // Normalize by voice count
                sample /= unisonVoices;
                
                // Write to buffer
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addSample(ch, i, sample);
                }
                
                // Advance main phase
                phase += frequency / sampleRate;
                if (phase >= 1.0f)
                    phase -= 1.0f;
            }
        }
        
        float getVoiceDetune(int voiceIndex)
        {
            // Spread voices across detune range
            if (unisonVoices == 1)
                return 1.0f;
            
            float spread = (voiceIndex - unisonVoices / 2.0f) / (unisonVoices / 2.0f);
            float detuneAmount = spread * unisonDetune;
            
            // Convert cents to ratio
            return std::pow(2.0f, detuneAmount / 1200.0f);
        }
        
        float getVoicePan(int voiceIndex)
        {
            // Spread voices in stereo field
            if (unisonVoices == 1)
                return 0.0f;
            
            float spread = (voiceIndex - unisonVoices / 2.0f) / (unisonVoices / 2.0f);
            return spread * unisonSpread;
        }
        
        void setWavetablePosition(float position)
        {
            wavetablePosition = position;
        }
        
        void setUnison(int voices, float detune, float spread)
        {
            unisonVoices = voices;
            unisonDetune = detune;
            unisonSpread = spread;
            
            // Initialize voice phases with random offset
            for (int i = 0; i < voices; ++i)
            {
                voicePhases[i] = (rand() / float(RAND_MAX)) * phaseRandomization;
            }
        }
        
    private:
        Wavetable wavetable;
        float phase = 0.0f;
        float frequency = 440.0f;
        float wavetablePosition = 0.0f;
        float wtPositionMod = 0.0f;
        float sampleRate = 48000.0f;
        
        // Unison
        int unisonVoices = 1;
        float unisonDetune = 10.0f;  // Cents
        float unisonSpread = 0.5f;   // Stereo width
        std::array<float, 16> voicePhases{};
        float phaseRandomization = 0.5f;
    };
    
    enum WarpMode
    {
        None,
        Sync,       // Hard sync
        Bend,       // Pitch bend per cycle
        PWM,        // Pulse width modulation
        Asym,       // Asymmetric waveform
        Flip,       // Mirror waveform
        Mirror,     // Reflect waveform
        Quantize    // Bit reduction effect
    };
    
    void applyWarpMode(Wavetable& wt, WarpMode mode, float amount)
    {
        switch (mode)
        {
            case PWM:
                applyPWM(wt, amount);
                break;
            
            case Bend:
                applyBend(wt, amount);
                break;
            
            case Quantize:
                applyQuantize(wt, amount);
                break;
            
            // ... other warp modes
        }
    }
    
    void applyPWM(Wavetable& wt, float amount)
    {
        // Pulse Width Modulation effect
        // Shifts waveform's duty cycle
        
        for (int frame = 0; frame < Wavetable::numFrames; ++frame)
        {
            std::array<float, Wavetable::samplesPerFrame> original = wt.frames[frame];
            
            int shift = static_cast<int>(amount * Wavetable::samplesPerFrame);
            
            for (int i = 0; i < Wavetable::samplesPerFrame; ++i)
            {
                int sourceIdx = (i + shift) % Wavetable::samplesPerFrame;
                wt.frames[frame][i] = original[sourceIdx];
            }
        }
    }
    
    void applyBend(Wavetable& wt, float amount)
    {
        // Bend pitch during cycle
        // Creates frequency modulation effect
        
        for (int frame = 0; frame < Wavetable::numFrames; ++frame)
        {
            for (int i = 0; i < Wavetable::samplesPerFrame; ++i)
            {
                float phasePos = i / float(Wavetable::samplesPerFrame);
                
                // Apply pitch bend curve
                float bend = std::sin(phasePos * 2.0f * juce::MathConstants<float>::pi) * amount;
                
                // Resample with bent phase
                float newPhase = phasePos + bend * 0.2f;
                newPhase = std::fmod(newPhase, 1.0f);
                
                wt.frames[frame][i] = wt.getInterpolatedSample(frame, newPhase);
            }
        }
    }
    
    void applyQuantize(Wavetable& wt, float amount)
    {
        // Bit reduction effect
        
        int bits = static_cast<int>(16.0f * (1.0f - amount) + 1.0f);
        float levels = std::pow(2.0f, bits);
        
        for (int frame = 0; frame < Wavetable::numFrames; ++frame)
        {
            for (int i = 0; i < Wavetable::samplesPerFrame; ++i)
            {
                float sample = wt.frames[frame][i];
                
                // Quantize to reduced bit depth
                sample = std::round(sample * levels) / levels;
                
                wt.frames[frame][i] = sample;
            }
        }
    }
};
"""
            },
            
            "modulation_matrix": {
                "description": "Advanced modulation routing system",
                "features": [
                    "32 modulation slots",
                    "Drag-and-drop routing",
                    "Bipolar/unipolar modes",
                    "Modulation curves",
                    "LFO per voice",
                    "Envelope followers",
                    "Modulation of modulators",
                    "Custom LFO shapes"
                ],
                "code": """
// Serum-Style Modulation Matrix
class SerumModulationMatrix
{
public:
    enum ModSource
    {
        LFO1, LFO2, LFO3, LFO4,
        Envelope1, Envelope2, Envelope3, Envelope4,
        Velocity, Aftertouch, ModWheel, PitchBend,
        MacroKnob1, MacroKnob2, MacroKnob3, MacroKnob4,
        Audio1, Audio2,  // Envelope followers
        Random, Chaos
    };
    
    enum ModDestination
    {
        // Oscillators
        OscAPitch, OscBPitch,
        OscAWTPos, OscBWTPos,
        OscALevel, OscBLevel,
        OscAPan, OscBPan,
        
        // Filters
        FilterCutoff, FilterResonance,
        FilterDrive, FilterMix,
        
        // Effects
        DistortionDrive, DelayTime, ReverbMix,
        ChorusRate, PhaserFreq,
        
        // Modulation (mod of mod)
        LFO1Rate, LFO2Rate,
        Env1Attack, Env2Decay
    };
    
    struct ModConnection
    {
        ModSource source;
        ModDestination destination;
        float amount;           // -1.0 to +1.0
        bool bipolar;
        
        enum Curve
        {
            Linear,
            Exponential,
            Logarithmic,
            SCurve
        } curve;
        
        float applyCurve(float input)
        {
            switch (curve)
            {
                case Linear:
                    return input;
                
                case Exponential:
                    return input * input * (input < 0 ? -1.0f : 1.0f);
                
                case Logarithmic:
                    return std::pow(std::abs(input), 0.5f) * (input < 0 ? -1.0f : 1.0f);
                
                case SCurve:
                    // Smooth S-curve
                    return (std::tanh(input * 3.0f) / std::tanh(3.0f));
            }
            
            return input;
        }
    };
    
    class CustomLFO
    {
    public:
        static constexpr int numPoints = 32;
        
        void setCustomShape(const std::array<float, numPoints>& points)
        {
            customPoints = points;
        }
        
        float getNextSample()
        {
            // Interpolate through custom points
            float exactPos = phase * numPoints;
            int pointA = static_cast<int>(exactPos);
            int pointB = (pointA + 1) % numPoints;
            float mix = exactPos - pointA;
            
            float valueA = customPoints[pointA];
            float valueB = customPoints[pointB];
            
            float value = valueA * (1.0f - mix) + valueB * mix;
            
            // Advance phase
            phase += frequency / sampleRate;
            if (phase >= 1.0f)
                phase -= 1.0f;
            
            return value;
        }
        
        void drawToWavetable()
        {
            // Users can draw custom LFO shapes
            // Like drawing automation curves
        }
        
    private:
        std::array<float, numPoints> customPoints;
        float phase = 0.0f;
        float frequency = 1.0f;
        float sampleRate = 48000.0f;
    };
    
    class AudioRateModulation
    {
    public:
        // Envelope follower at audio rate
        
        float process(float input)
        {
            float rectified = std::abs(input);
            
            // Fast attack, medium release
            if (rectified > envelope)
            {
                envelope += (rectified - envelope) * attackCoeff;
            }
            else
            {
                envelope += (rectified - envelope) * releaseCoeff;
            }
            
            return envelope;
        }
        
    private:
        float envelope = 0.0f;
        float attackCoeff = 0.1f;
        float releaseCoeff = 0.001f;
    };
    
    void addConnection(ModSource source, ModDestination dest, float amount)
    {
        ModConnection connection;
        connection.source = source;
        connection.destination = dest;
        connection.amount = amount;
        connection.bipolar = false;
        connection.curve = ModConnection::Linear;
        
        connections.push_back(connection);
    }
    
    float getModulationValue(ModDestination dest)
    {
        float totalMod = 0.0f;
        
        for (const auto& conn : connections)
        {
            if (conn.destination == dest)
            {
                float sourceValue = getSourceValue(conn.source);
                
                // Apply bipolar mode
                if (!conn.bipolar && sourceValue < 0.0f)
                    sourceValue = 0.0f;
                
                // Apply curve
                sourceValue = conn.applyCurve(sourceValue);
                
                totalMod += sourceValue * conn.amount;
            }
        }
        
        return juce::jlimit(-1.0f, 1.0f, totalMod);
    }
    
    float getSourceValue(ModSource source)
    {
        // Retrieve current value from modulation source
        switch (source)
        {
            case LFO1: return lfo1.getNextSample();
            case Envelope1: return env1.getNextSample();
            case Velocity: return currentVelocity;
            case ModWheel: return currentModWheel;
            case Audio1: return audioMod1.process(audioInput1);
            default: return 0.0f;
        }
    }
    
private:
    std::vector<ModConnection> connections;
    
    // Modulation sources (simplified)
    CustomLFO lfo1;
    struct Envelope { float getNextSample() { return 0.5f; } } env1;
    AudioRateModulation audioMod1;
    
    float currentVelocity = 0.7f;
    float currentModWheel = 0.0f;
    float audioInput1 = 0.0f;
};
"""
            },
            
            "filter_section": {
                "description": "Multi-mode filter with various types",
                "features": [
                    "State variable filters",
                    "Analog-modeled filters",
                    "Comb filters",
                    "Formant filters",
                    "Phaser filters",
                    "Filter drive/saturation",
                    "Dual filter routing",
                    "Filter key tracking"
                ],
                "code": """
// Serum Filter Section
class SerumFilterSection
{
public:
    enum FilterType
    {
        // Basic filters
        LowPass12, LowPass24,
        HighPass12, HighPass24,
        BandPass12, BandPass24,
        Notch12, Notch24,
        
        // Analog-modeled
        MS2, SEM, Japanese,
        
        // Special filters
        Comb, Phaser, Flanger,
        Formant
    };
    
    class StateVariableFilter
    {
    public:
        // 2-pole state variable filter
        // Can output LP, BP, HP simultaneously
        
        void process(juce::AudioBuffer<float>& buffer, float cutoffHz, float resonance)
        {
            updateCoefficients(cutoffHz, resonance);
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    float input = buffer.getSample(ch, i);
                    
                    // State variable filter equations
                    highpass = input - lowpass - q * bandpass;
                    bandpass += f * highpass;
                    lowpass += f * bandpass;
                    
                    // Output selected mode
                    float output = 0.0f;
                    
                    switch (currentType)
                    {
                        case LowPass24:
                            output = lowpass;
                            break;
                        
                        case HighPass24:
                            output = highpass;
                            break;
                        
                        case BandPass24:
                            output = bandpass;
                            break;
                        
                        case Notch24:
                            output = lowpass + highpass;
                            break;
                    }
                    
                    // Apply drive/saturation
                    output = applyDrive(output);
                    
                    buffer.setSample(ch, i, output);
                }
            }
        }
        
        void updateCoefficients(float cutoffHz, float resonance)
        {
            f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoffHz / sampleRate);
            q = 1.0f / resonance;
        }
        
        float applyDrive(float input)
        {
            // Soft saturation
            return std::tanh(input * drive) / std::tanh(drive);
        }
        
    private:
        float lowpass = 0.0f;
        float bandpass = 0.0f;
        float highpass = 0.0f;
        float f = 0.0f;
        float q = 1.0f;
        float drive = 1.0f;
        float sampleRate = 48000.0f;
        FilterType currentType = LowPass24;
    };
    
    class FormantFilter
    {
    public:
        // Vocal formant filter
        // Emphasizes vowel-like resonances
        
        struct Formant
        {
            float frequency;
            float bandwidth;
            float amplitude;
        };
        
        void setVowel(char vowel)
        {
            // Formant frequencies for different vowels
            formants.clear();
            
            switch (vowel)
            {
                case 'a':  // "ah"
                    formants.push_back({730.0f, 110.0f, 1.0f});
                    formants.push_back({1090.0f, 90.0f, 0.7f});
                    formants.push_back({2440.0f, 120.0f, 0.3f});
                    break;
                
                case 'e':  // "eh"
                    formants.push_back({530.0f, 60.0f, 1.0f});
                    formants.push_back({1840.0f, 90.0f, 0.5f});
                    formants.push_back({2480.0f, 120.0f, 0.3f});
                    break;
                
                case 'i':  // "ee"
                    formants.push_back({270.0f, 60.0f, 1.0f});
                    formants.push_back({2290.0f, 110.0f, 0.4f});
                    formants.push_back({3010.0f, 120.0f, 0.3f});
                    break;
                
                case 'o':  // "oh"
                    formants.push_back({570.0f, 70.0f, 1.0f});
                    formants.push_back({840.0f, 80.0f, 0.6f});
                    formants.push_back({2410.0f, 100.0f, 0.3f});
                    break;
                
                case 'u':  // "oo"
                    formants.push_back({300.0f, 60.0f, 1.0f});
                    formants.push_back({870.0f, 90.0f, 0.4f});
                    formants.push_back({2240.0f, 100.0f, 0.3f});
                    break;
            }
        }
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            // Apply formant peaks using bandpass filters
            for (const auto& formant : formants)
            {
                applyFormantPeak(buffer, formant);
            }
        }
        
        void applyFormantPeak(juce::AudioBuffer<float>& buffer, const Formant& formant)
        {
            // Bandpass filter at formant frequency
            // Using biquad for each formant peak
        }
        
    private:
        std::vector<Formant> formants;
    };
    
    class CombFilter
    {
    public:
        // Comb filter for flanger/chorus effects
        
        void process(juce::AudioBuffer<float>& buffer, float delayMs, float feedback)
        {
            int delaySamples = static_cast<int>(delayMs * 0.001f * sampleRate);
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    float input = buffer.getSample(ch, i);
                    
                    // Read from delay buffer
                    int readPos = (writePos - delaySamples + delayBufferSize) % delayBufferSize;
                    float delayed = delayBuffer[readPos];
                    
                    // Feedback
                    float output = input + delayed * feedback;
                    
                    // Write to delay buffer
                    delayBuffer[writePos] = output;
                    writePos = (writePos + 1) % delayBufferSize;
                    
                    buffer.setSample(ch, i, output);
                }
            }
        }
        
    private:
        static constexpr int delayBufferSize = 96000;
        std::array<float, delayBufferSize> delayBuffer{};
        int writePos = 0;
        float sampleRate = 48000.0f;
    };
};
"""
            },
            
            "effects_processor": {
                "description": "Built-in effects processing",
                "features": [
                    "Hyper/Dimension chorus",
                    "Reverb with modulation",
                    "Multi-tap delay",
                    "Distortion types",
                    "Phaser/flanger",
                    "Compressor/limiter",
                    "EQ with spectrum view",
                    "Effect chaining"
                ],
                "code": """
// Serum Effects Processor
class SerumEffectsProcessor
{
public:
    class HyperDimensionChorus
    {
    public:
        // Multi-voice chorus with depth
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            juce::AudioBuffer<float> chorused;
            chorused.setSize(buffer.getNumChannels(), buffer.getNumSamples());
            chorused.clear();
            
            // Multiple chorus voices
            for (int voice = 0; voice < numVoices; ++voice)
            {
                float lfoPhase = voicePhases[voice];
                
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    // LFO modulates delay time
                    float lfo = std::sin(lfoPhase * 2.0f * juce::MathConstants<float>::pi);
                    float delayMs = baseDelay + lfo * depth;
                    int delaySamples = static_cast<int>(delayMs * 0.001f * sampleRate);
                    
                    // Read from delay buffer
                    for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                    {
                        int readPos = (writePos - delaySamples + delayBufferSize) % delayBufferSize;
                        float delayed = delayBuffer[ch][readPos];
                        
                        chorused.addSample(ch, i, delayed);
                    }
                    
                    // Advance LFO
                    lfoPhase += rate / sampleRate;
                    if (lfoPhase >= 1.0f)
                        lfoPhase -= 1.0f;
                }
                
                voicePhases[voice] = lfoPhase;
            }
            
            // Write input to delay buffer
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    delayBuffer[ch][writePos] = buffer.getSample(ch, i);
                    writePos = (writePos + 1) % delayBufferSize;
                }
            }
            
            // Mix with original
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    float dry = buffer.getSample(ch, i) * (1.0f - mix);
                    float wet = chorused.getSample(ch, i) / numVoices * mix;
                    buffer.setSample(ch, i, dry + wet);
                }
            }
        }
        
    private:
        int numVoices = 4;
        float baseDelay = 10.0f;  // ms
        float depth = 5.0f;       // ms
        float rate = 0.5f;        // Hz
        float mix = 0.5f;
        float sampleRate = 48000.0f;
        
        static constexpr int delayBufferSize = 96000;
        std::array<std::array<float, delayBufferSize>, 2> delayBuffer{};
        int writePos = 0;
        
        std::array<float, 8> voicePhases{};
    };
    
    class MultiTapDelay
    {
    public:
        struct DelayTap
        {
            float time;      // Seconds
            float level;     // 0.0 to 1.0
            float pan;       // -1.0 to 1.0
        };
        
        void addTap(float time, float level, float pan)
        {
            DelayTap tap;
            tap.time = time;
            tap.level = level;
            tap.pan = pan;
            
            taps.push_back(tap);
        }
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            juce::AudioBuffer<float> delayed;
            delayed.setSize(buffer.getNumChannels(), buffer.getNumSamples());
            delayed.clear();
            
            // Process each tap
            for (const auto& tap : taps)
            {
                int delaySamples = static_cast<int>(tap.time * sampleRate);
                
                // Calculate stereo panning
                float leftGain = std::cos((tap.pan + 1.0f) * juce::MathConstants<float>::pi / 4.0f);
                float rightGain = std::sin((tap.pan + 1.0f) * juce::MathConstants<float>::pi / 4.0f);
                
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    int readPos = (writePos - delaySamples + delayBufferSize) % delayBufferSize;
                    float tapSample = (delayBufferL[readPos] + delayBufferR[readPos]) * 0.5f;
                    
                    delayed.addSample(0, i, tapSample * tap.level * leftGain);
                    delayed.addSample(1, i, tapSample * tap.level * rightGain);
                }
            }
            
            // Write to delay buffer
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                delayBufferL[writePos] = buffer.getSample(0, i) + delayed.getSample(0, i) * feedback;
                delayBufferR[writePos] = buffer.getSample(1, i) + delayed.getSample(1, i) * feedback;
                
                writePos = (writePos + 1) % delayBufferSize;
            }
            
            // Mix with original
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                buffer.addFrom(ch, 0, delayed, ch, 0, buffer.getNumSamples(), mix);
            }
        }
        
    private:
        std::vector<DelayTap> taps;
        float feedback = 0.3f;
        float mix = 0.5f;
        float sampleRate = 48000.0f;
        
        static constexpr int delayBufferSize = 480000;  // 10 seconds at 48kHz
        std::array<float, delayBufferSize> delayBufferL{};
        std::array<float, delayBufferSize> delayBufferR{};
        int writePos = 0;
    };
    
    class DistortionUnit
    {
    public:
        enum DistortionType
        {
            Soft,       // Soft clipping
            Hard,       // Hard clipping
            Tube,       // Tube saturation
            Foldback,   // Wavefolding
            Downsample, // Bit crushing
            Rectify     // Wave rectification
        };
        
        float processDistortion(float input, DistortionType type, float drive)
        {
            float driven = input * drive;
            
            switch (type)
            {
                case Soft:
                    return std::tanh(driven);
                
                case Hard:
                    return juce::jlimit(-1.0f, 1.0f, driven);
                
                case Tube:
                {
                    // Asymmetric soft clipping (tube-like)
                    float abs_x = std::abs(driven);
                    float sign = (driven < 0) ? -1.0f : 1.0f;
                    return sign * (abs_x / (1.0f + abs_x));
                }
                
                case Foldback:
                {
                    // Wavefolding
                    float folded = driven;
                    while (folded > 1.0f || folded < -1.0f)
                    {
                        if (folded > 1.0f)
                            folded = 2.0f - folded;
                        if (folded < -1.0f)
                            folded = -2.0f - folded;
                    }
                    return folded;
                }
                
                case Downsample:
                {
                    // Bit reduction
                    float bits = 16.0f * (1.0f - drive * 0.8f);
                    float levels = std::pow(2.0f, bits);
                    return std::round(driven * levels) / levels;
                }
                
                case Rectify:
                    // Half-wave rectification
                    return (driven > 0.0f) ? driven : driven * 0.1f;
            }
            
            return input;
        }
    };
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
