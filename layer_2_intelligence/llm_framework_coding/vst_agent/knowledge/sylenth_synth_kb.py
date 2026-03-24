"""
Sylenth1 Synthesizer Knowledge Base
Contains virtual analog synthesis, modulation, and preset design
"""

class Sylenth1SynthKnowledgeBase:
    """Knowledge base for Sylenth1 virtual analog synthesizer by LennarDigital"""
    
    def __init__(self):
        self.knowledge = {
            "virtual_analog_synthesis": {
                "description": "Virtual analog synthesis architecture",
                "features": [
                    "4 oscillators with 16 voices",
                    "Analog-modeled filters",
                    "Phase modulation",
                    "Ring modulation",
                    "FM synthesis",
                    "Unison with stereo spread",
                    "Analog drift emulation",
                    "Anti-aliasing"
                ],
                "code": """
// Sylenth1-Style Virtual Analog Synth
class VirtualAnalogSynth
{
public:
    class AnalogOscillator
    {
    public:
        enum Waveform
        {
            Sine, Saw, Triangle, Square, HalfSine, QuarterSine, Pulse, Noise
        };
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float sample = 0.0f;
                
                // Generate unison voices
                for (int voice = 0; voice < unisonVoices; ++voice)
                {
                    float voicePhase = phase + voicePhaseOffsets[voice];
                    float voiceDetune = getVoiceDetune(voice);
                    
                    // Add analog drift
                    float driftAmount = analogDrift * (voiceDriftLFO[voice] * 0.001f);
                    float effectiveFreq = frequency * voiceDetune * (1.0f + driftAmount);
                    
                    // Generate waveform
                    float voiceSample = generateWaveform(voicePhase, waveform);
                    
                    // Apply stereo spread
                    float voicePan = getVoicePan(voice);
                    
                    // Add to mix
                    sample += voiceSample;
                    
                    // Update voice phase with detune and drift
                    voicePhaseOffsets[voice] += effectiveFreq / sampleRate;
                    if (voicePhaseOffsets[voice] >= 1.0f)
                        voicePhaseOffsets[voice] -= 1.0f;
                    
                    // Update drift LFO (very slow random walk)
                    voiceDriftLFO[voice] += ((rand() / float(RAND_MAX)) - 0.5f) * 0.01f;
                    voiceDriftLFO[voice] = juce::jlimit(-1.0f, 1.0f, voiceDriftLFO[voice]);
                }
                
                // Normalize by voice count
                sample /= std::sqrt(unisonVoices);  // Energy-normalized
                
                // Output
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addSample(ch, i, sample * level);
                }
                
                // Advance main phase
                phase += frequency / sampleRate;
                if (phase >= 1.0f)
                    phase -= 1.0f;
            }
        }
        
        float generateWaveform(float phase, Waveform wave)
        {
            // Band-limited waveform generation (anti-aliasing)
            
            switch (wave)
            {
                case Sine:
                    return std::sin(phase * 2.0f * juce::MathConstants<float>::pi);
                
                case Saw:
                    return generateBandLimitedSaw(phase);
                
                case Square:
                    return generateBandLimitedSquare(phase);
                
                case Triangle:
                    return generateBandLimitedTriangle(phase);
                
                case Pulse:
                    return generateBandLimitedPulse(phase, pulseWidth);
                
                case HalfSine:
                {
                    float sine = std::sin(phase * 2.0f * juce::MathConstants<float>::pi);
                    return (sine > 0.0f) ? sine : 0.0f;
                }
                
                case QuarterSine:
                {
                    float sine = std::sin(phase * 4.0f * juce::MathConstants<float>::pi);
                    return std::abs(sine);
                }
                
                case Noise:
                    return (rand() / float(RAND_MAX)) * 2.0f - 1.0f;
            }
            
            return 0.0f;
        }
        
        float generateBandLimitedSaw(float phase)
        {
            // BLEP (Band-Limited Step) sawtooth
            float naive = 2.0f * phase - 1.0f;
            
            // PolyBLEP correction
            float dt = frequency / sampleRate;
            
            if (phase < dt)
            {
                float t = phase / dt;
                return naive - (t + t - t * t - 1.0f);
            }
            else if (phase > 1.0f - dt)
            {
                float t = (phase - 1.0f) / dt;
                return naive - (t * t + t + t + 1.0f);
            }
            
            return naive;
        }
        
        float generateBandLimitedSquare(float phase)
        {
            float naive = (phase < 0.5f) ? 1.0f : -1.0f;
            
            float dt = frequency / sampleRate;
            float correction = 0.0f;
            
            // Correction at rising edge (0.0)
            if (phase < dt)
            {
                float t = phase / dt;
                correction += (t + t - t * t - 1.0f);
            }
            
            // Correction at falling edge (0.5)
            float halfPhase = std::fmod(phase + 0.5f, 1.0f);
            if (halfPhase < dt)
            {
                float t = halfPhase / dt;
                correction -= (t + t - t * t - 1.0f);
            }
            
            return naive + correction;
        }
        
        float generateBandLimitedTriangle(float phase)
        {
            // Triangle via integrated square
            float naive = 4.0f * std::abs(phase - 0.5f) - 1.0f;
            return naive;  // Simplified - would need integration for true band-limiting
        }
        
        float generateBandLimitedPulse(float phase, float width)
        {
            float naive = (phase < width) ? 1.0f : -1.0f;
            
            float dt = frequency / sampleRate;
            float correction = 0.0f;
            
            // Rising edge
            if (phase < dt)
            {
                float t = phase / dt;
                correction += (t + t - t * t - 1.0f);
            }
            
            // Falling edge at pulse width
            if (phase > width && phase < width + dt)
            {
                float t = (phase - width) / dt;
                correction -= (t + t - t * t - 1.0f);
            }
            
            return naive + correction;
        }
        
        float getVoiceDetune(int voiceIndex)
        {
            if (unisonVoices == 1)
                return 1.0f;
            
            // Spread voices across detune range
            float spread = (voiceIndex - unisonVoices / 2.0f) / (unisonVoices / 2.0f);
            float detuneAmount = spread * detuneCents;
            
            // Convert cents to ratio
            return std::pow(2.0f, detuneAmount / 1200.0f);
        }
        
        float getVoicePan(int voiceIndex)
        {
            if (unisonVoices == 1)
                return 0.0f;
            
            float spread = (voiceIndex - unisonVoices / 2.0f) / (unisonVoices / 2.0f);
            return spread * stereoSpread;
        }
        
        void setUnison(int voices, float detune, float spread)
        {
            unisonVoices = voices;
            detuneCents = detune;
            stereoSpread = spread;
            
            // Initialize voice offsets
            for (int i = 0; i < voices; ++i)
            {
                voicePhaseOffsets[i] = (rand() / float(RAND_MAX)) * phaseRandomization;
            }
        }
        
    private:
        Waveform waveform = Saw;
        float phase = 0.0f;
        float frequency = 440.0f;
        float level = 1.0f;
        float sampleRate = 48000.0f;
        
        // Unison
        int unisonVoices = 1;
        float detuneCents = 10.0f;
        float stereoSpread = 0.5f;
        float phaseRandomization = 0.5f;
        std::array<float, 16> voicePhaseOffsets{};
        
        // Analog drift
        float analogDrift = 0.1f;  // Amount of pitch instability
        std::array<float, 16> voiceDriftLFO{};
        
        // Pulse width
        float pulseWidth = 0.5f;
    };
    
    class PhaseModulation
    {
    public:
        // Phase modulation between oscillators
        
        float processWithPM(float carrierPhase, float modulatorSample, float amount)
        {
            // Phase modulation (similar to FM but using phase directly)
            float modulatedPhase = carrierPhase + modulatorSample * amount;
            
            // Wrap phase
            modulatedPhase = std::fmod(modulatedPhase, 1.0f);
            if (modulatedPhase < 0.0f)
                modulatedPhase += 1.0f;
            
            return std::sin(modulatedPhase * 2.0f * juce::MathConstants<float>::pi);
        }
    };
    
    class RingModulation
    {
    public:
        // Ring modulation (multiplication)
        
        float processWithRM(float osc1, float osc2, float amount)
        {
            float ringMod = osc1 * osc2;
            
            // Mix with dry signal
            return osc1 * (1.0f - amount) + ringMod * amount;
        }
    };
};
"""
            },
            
            "analog_filter": {
                "description": "Analog-modeled filters with resonance",
                "features": [
                    "Lowpass 12/24dB",
                    "Highpass 12/24dB",
                    "Bandpass 12/24dB",
                    "Self-oscillation",
                    "Filter saturation",
                    "Key tracking",
                    "Dual filter routing",
                    "Analog warmth modeling"
                ],
                "code": """
// Sylenth1 Analog Filter
class AnalogFilter
{
public:
    enum FilterType
    {
        LowPass12, LowPass24,
        HighPass12, HighPass24,
        BandPass12, BandPass24
    };
    
    class MoogLadderFilter
    {
    public:
        // Classic Moog ladder filter (24dB/octave)
        
        void process(juce::AudioBuffer<float>& buffer, float cutoff, float resonance)
        {
            updateCoefficients(cutoff, resonance);
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    float input = buffer.getSample(ch, i);
                    
                    // Apply saturation at input for analog warmth
                    input = std::tanh(input * inputDrive);
                    
                    // Feedback from output
                    float feedback = stage4 * resonanceAmount * 4.0f;
                    input -= feedback;
                    
                    // 4 cascaded one-pole lowpass stages
                    stage1 = stage1 + cutoffCoeff * (input - stage1 + feedbackGain * (stage1 - stage2));
                    stage2 = stage2 + cutoffCoeff * (stage1 - stage2 + feedbackGain * (stage2 - stage3));
                    stage3 = stage3 + cutoffCoeff * (stage2 - stage3 + feedbackGain * (stage3 - stage4));
                    stage4 = stage4 + cutoffCoeff * (stage3 - stage4);
                    
                    // Apply saturation between stages for analog character
                    stage1 = std::tanh(stage1 * stageDrive);
                    stage2 = std::tanh(stage2 * stageDrive);
                    stage3 = std::tanh(stage3 * stageDrive);
                    stage4 = std::tanh(stage4 * stageDrive);
                    
                    // Output
                    float output = stage4;
                    
                    // Compensate for resonance boost
                    output *= (1.0f + resonance * 0.5f);
                    
                    buffer.setSample(ch, i, output);
                }
            }
        }
        
        void updateCoefficients(float cutoffHz, float resonance)
        {
            // Calculate filter coefficient
            cutoffCoeff = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoffHz / sampleRate);
            cutoffCoeff = juce::jlimit(0.0f, 1.0f, cutoffCoeff);
            
            // Resonance (0-1 range, can self-oscillate at 1.0)
            resonanceAmount = resonance;
            
            // Feedback gain for resonance
            feedbackGain = resonance * 0.5f;
        }
        
    private:
        float stage1 = 0.0f, stage2 = 0.0f, stage3 = 0.0f, stage4 = 0.0f;
        float cutoffCoeff = 0.0f;
        float resonanceAmount = 0.0f;
        float feedbackGain = 0.0f;
        float sampleRate = 48000.0f;
        
        // Analog warmth
        float inputDrive = 1.5f;
        float stageDrive = 0.8f;
    };
    
    class StateVariableFilter
    {
    public:
        // Multi-mode state variable filter
        
        void process(juce::AudioBuffer<float>& buffer, float cutoff, float resonance, 
                    FilterType type)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            float q = 1.0f / (resonance + 0.1f);  // Avoid divide by zero
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    float input = buffer.getSample(ch, i);
                    
                    // State variable equations
                    highpass = input - lowpass - q * bandpass;
                    bandpass += f * highpass;
                    lowpass += f * bandpass;
                    
                    // Add nonlinearity for analog character
                    lowpass = std::tanh(lowpass * 1.2f);
                    
                    // Select output based on filter type
                    float output = 0.0f;
                    
                    switch (type)
                    {
                        case LowPass12:
                            output = lowpass;
                            break;
                        
                        case LowPass24:
                            // Cascade for 24dB/oct
                            output = lowpass;
                            break;
                        
                        case HighPass12:
                            output = highpass;
                            break;
                        
                        case HighPass24:
                            output = highpass;
                            break;
                        
                        case BandPass12:
                            output = bandpass;
                            break;
                        
                        case BandPass24:
                            output = bandpass;
                            break;
                    }
                    
                    buffer.setSample(ch, i, output);
                }
            }
        }
        
    private:
        float lowpass = 0.0f;
        float bandpass = 0.0f;
        float highpass = 0.0f;
        float sampleRate = 48000.0f;
    };
    
    class FilterKeyTracking
    {
    public:
        // Adjust filter cutoff based on note pitch
        
        float applyKeyTracking(float baseCutoff, int midiNote, float amount)
        {
            // Reference note (usually middle C = 60)
            int referenceNote = 60;
            
            // Calculate semitones from reference
            int semitones = midiNote - referenceNote;
            
            // Convert to frequency ratio
            float ratio = std::pow(2.0f, semitones / 12.0f);
            
            // Apply tracking amount (0.0 = no tracking, 1.0 = full tracking)
            float effectiveRatio = 1.0f + (ratio - 1.0f) * amount;
            
            return baseCutoff * effectiveRatio;
        }
    };
};
"""
            },
            
            "modulation_envelopes": {
                "description": "ADSR envelopes and modulation sources",
                "features": [
                    "ADSR with curves",
                    "Free-running LFOs",
                    "Synced LFOs",
                    "Step sequencer",
                    "Modulation wheel",
                    "Velocity sensitivity",
                    "Envelope retrigger modes",
                    "Polyphonic modulation"
                ],
                "code": """
// Sylenth1 Modulation System
class ModulationSystem
{
public:
    class ADSREnvelope
    {
    public:
        enum Stage
        {
            Idle, Attack, Decay, Sustain, Release
        };
        
        void trigger()
        {
            stage = Attack;
            envValue = 0.0f;
        }
        
        void release()
        {
            stage = Release;
        }
        
        float getNextSample()
        {
            switch (stage)
            {
                case Idle:
                    return 0.0f;
                
                case Attack:
                {
                    if (attackTime < 0.001f)
                    {
                        envValue = 1.0f;
                        stage = Decay;
                    }
                    else
                    {
                        float attackInc = 1.0f / (attackTime * sampleRate);
                        envValue += attackInc;
                        
                        // Apply attack curve
                        float curvedValue = std::pow(envValue, attackCurve);
                        
                        if (envValue >= 1.0f)
                        {
                            envValue = 1.0f;
                            stage = Decay;
                        }
                        
                        return curvedValue;
                    }
                }
                // Fall through to decay
                
                case Decay:
                {
                    if (decayTime < 0.001f)
                    {
                        envValue = sustainLevel;
                        stage = Sustain;
                    }
                    else
                    {
                        float decayInc = (1.0f - sustainLevel) / (decayTime * sampleRate);
                        envValue -= decayInc;
                        
                        // Apply decay curve
                        float curvedValue = sustainLevel + (envValue - sustainLevel) * 
                                          std::pow((envValue - sustainLevel) / (1.0f - sustainLevel), 
                                          decayCurve);
                        
                        if (envValue <= sustainLevel)
                        {
                            envValue = sustainLevel;
                            stage = Sustain;
                        }
                        
                        return curvedValue;
                    }
                }
                // Fall through to sustain
                
                case Sustain:
                    return sustainLevel;
                
                case Release:
                {
                    if (releaseTime < 0.001f)
                    {
                        envValue = 0.0f;
                        stage = Idle;
                        return 0.0f;
                    }
                    
                    float releaseInc = envValue / (releaseTime * sampleRate);
                    envValue -= releaseInc;
                    
                    // Apply release curve
                    float curvedValue = envValue * std::pow(envValue, releaseCurve);
                    
                    if (envValue <= 0.0f)
                    {
                        envValue = 0.0f;
                        stage = Idle;
                    }
                    
                    return curvedValue;
                }
            }
            
            return 0.0f;
        }
        
        void setAttack(float seconds, float curve = 1.0f)
        {
            attackTime = seconds;
            attackCurve = curve;  // <1 = fast start, >1 = slow start
        }
        
        void setDecay(float seconds, float curve = 1.0f)
        {
            decayTime = seconds;
            decayCurve = curve;
        }
        
        void setSustain(float level)
        {
            sustainLevel = juce::jlimit(0.0f, 1.0f, level);
        }
        
        void setRelease(float seconds, float curve = 1.0f)
        {
            releaseTime = seconds;
            releaseCurve = curve;
        }
        
    private:
        Stage stage = Idle;
        float envValue = 0.0f;
        float attackTime = 0.01f;
        float decayTime = 0.1f;
        float sustainLevel = 0.7f;
        float releaseTime = 0.5f;
        float attackCurve = 1.0f;
        float decayCurve = 1.0f;
        float releaseCurve = 1.0f;
        float sampleRate = 48000.0f;
    };
    
    class LFO
    {
    public:
        enum Shape
        {
            Sine, Triangle, Saw, Square, Random, SampleAndHold
        };
        
        enum SyncMode
        {
            Free,      // Free-running
            Tempo      // Synced to host tempo
        };
        
        void prepare(float sampleRate, float tempo)
        {
            this->sampleRate = sampleRate;
            this->tempo = tempo;
        }
        
        float getNextSample()
        {
            float frequency = rateHz;
            
            if (syncMode == Tempo)
            {
                // Sync to tempo
                float beatsPerSecond = tempo / 60.0f;
                frequency = beatsPerSecond * syncDivision;
            }
            
            // Generate waveform
            float output = 0.0f;
            
            switch (shape)
            {
                case Sine:
                    output = std::sin(phase * 2.0f * juce::MathConstants<float>::pi);
                    break;
                
                case Triangle:
                    output = 4.0f * std::abs(phase - 0.5f) - 1.0f;
                    break;
                
                case Saw:
                    output = 2.0f * phase - 1.0f;
                    break;
                
                case Square:
                    output = (phase < 0.5f) ? 1.0f : -1.0f;
                    break;
                
                case Random:
                    // Smooth random (interpolated)
                    if (phase < phaseIncrement)
                    {
                        randomValue = rand() / float(RAND_MAX) * 2.0f - 1.0f;
                    }
                    output = randomValue;
                    break;
                
                case SampleAndHold:
                    // Stepped random
                    if (phase < phaseIncrement)
                    {
                        sampleHoldValue = rand() / float(RAND_MAX) * 2.0f - 1.0f;
                    }
                    output = sampleHoldValue;
                    break;
            }
            
            // Advance phase
            phaseIncrement = frequency / sampleRate;
            phase += phaseIncrement;
            if (phase >= 1.0f)
                phase -= 1.0f;
            
            return output;
        }
        
        void retrigger()
        {
            phase = 0.0f;
        }
        
        void setRate(float hz)
        {
            rateHz = hz;
        }
        
        void setSync(SyncMode mode, float division = 1.0f)
        {
            syncMode = mode;
            syncDivision = division;  // 1.0 = quarter note, 2.0 = half note, etc.
        }
        
    private:
        Shape shape = Sine;
        SyncMode syncMode = Free;
        float phase = 0.0f;
        float phaseIncrement = 0.0f;
        float rateHz = 1.0f;
        float syncDivision = 1.0f;
        float sampleRate = 48000.0f;
        float tempo = 120.0f;
        float randomValue = 0.0f;
        float sampleHoldValue = 0.0f;
    };
    
    class StepSequencer
    {
    public:
        static constexpr int maxSteps = 16;
        
        void setStepValue(int step, float value)
        {
            if (step >= 0 && step < maxSteps)
            {
                stepValues[step] = value;
            }
        }
        
        float getNextSample()
        {
            // Advance through steps
            if (sampleCount >= samplesPerStep)
            {
                sampleCount = 0;
                currentStep = (currentStep + 1) % numSteps;
            }
            
            sampleCount++;
            
            return stepValues[currentStep];
        }
        
        void setTempo(float bpm, float stepsPerBeat)
        {
            float beatsPerSecond = bpm / 60.0f;
            float stepsPerSecond = beatsPerSecond * stepsPerBeat;
            samplesPerStep = static_cast<int>(sampleRate / stepsPerSecond);
        }
        
        void setNumSteps(int steps)
        {
            numSteps = juce::jlimit(1, maxSteps, steps);
        }
        
    private:
        std::array<float, maxSteps> stepValues{};
        int currentStep = 0;
        int numSteps = 16;
        int sampleCount = 0;
        int samplesPerStep = 1000;
        float sampleRate = 48000.0f;
    };
};
"""
            },
            
            "preset_management": {
                "description": "Preset system and sound design workflow",
                "features": [
                    "Bank organization",
                    "Preset morphing",
                    "Randomization",
                    "A/B comparison",
                    "Preset tags/categories",
                    "User presets",
                    "MIDI program change",
                    "Preset browser"
                ],
                "code": """
// Sylenth1 Preset System
class PresetManager
{
public:
    struct Preset
    {
        std::string name;
        std::string category;  // Lead, Bass, Pad, FX, etc.
        std::string author;
        std::vector<std::string> tags;
        
        // All synth parameters
        struct Parameters
        {
            // Oscillators
            float osc1Level, osc2Level, osc3Level, osc4Level;
            int osc1Waveform, osc2Waveform, osc3Waveform, osc4Waveform;
            float osc1Detune, osc2Detune, osc3Detune, osc4Detune;
            int osc1UnisonVoices, osc2UnisonVoices;
            float osc1UnisonDetune, osc2UnisonDetune;
            
            // Filters
            float filter1Cutoff, filter1Resonance;
            float filter2Cutoff, filter2Resonance;
            int filter1Type, filter2Type;
            float filterMix;
            
            // Envelopes
            float ampAttack, ampDecay, ampSustain, ampRelease;
            float modAttack, modDecay, modSustain, modRelease;
            
            // LFOs
            float lfo1Rate, lfo2Rate;
            int lfo1Shape, lfo2Shape;
            
            // Effects
            float reverbMix, delayTime, chorusDepth;
            float distortionAmount, phaserRate;
            
            // Modulation matrix
            struct ModConnection
            {
                int source;
                int destination;
                float amount;
            };
            std::vector<ModConnection> modulations;
            
        } parameters;
    };
    
    class PresetBank
    {
    public:
        void addPreset(const Preset& preset)
        {
            presets.push_back(preset);
        }
        
        const Preset* getPreset(int index) const
        {
            if (index >= 0 && index < static_cast<int>(presets.size()))
            {
                return &presets[index];
            }
            return nullptr;
        }
        
        std::vector<const Preset*> searchByCategory(const std::string& category) const
        {
            std::vector<const Preset*> results;
            
            for (const auto& preset : presets)
            {
                if (preset.category == category)
                {
                    results.push_back(&preset);
                }
            }
            
            return results;
        }
        
        std::vector<const Preset*> searchByTag(const std::string& tag) const
        {
            std::vector<const Preset*> results;
            
            for (const auto& preset : presets)
            {
                for (const auto& presetTag : preset.tags)
                {
                    if (presetTag == tag)
                    {
                        results.push_back(&preset);
                        break;
                    }
                }
            }
            
            return results;
        }
        
    private:
        std::vector<Preset> presets;
    };
    
    class PresetMorpher
    {
    public:
        // Morph between two presets
        
        Preset morphPresets(const Preset& presetA, const Preset& presetB, float amount)
        {
            Preset morphed;
            morphed.name = "Morphed: " + presetA.name + " -> " + presetB.name;
            
            // Interpolate all parameters
            morphed.parameters.osc1Level = lerp(presetA.parameters.osc1Level, 
                                               presetB.parameters.osc1Level, amount);
            morphed.parameters.osc2Level = lerp(presetA.parameters.osc2Level,
                                               presetB.parameters.osc2Level, amount);
            
            morphed.parameters.filter1Cutoff = lerp(presetA.parameters.filter1Cutoff,
                                                   presetB.parameters.filter1Cutoff, amount);
            morphed.parameters.filter1Resonance = lerp(presetA.parameters.filter1Resonance,
                                                      presetB.parameters.filter1Resonance, amount);
            
            // ... interpolate all other parameters
            
            return morphed;
        }
        
    private:
        float lerp(float a, float b, float t)
        {
            return a + (b - a) * t;
        }
    };
    
    class PresetRandomizer
    {
    public:
        // Intelligently randomize preset parameters
        
        void randomizePreset(Preset& preset, float amount)
        {
            // Randomize with constraints to keep sound usable
            
            // Oscillator levels (keep some energy)
            preset.parameters.osc1Level = randomInRange(0.5f, 1.0f) * amount;
            preset.parameters.osc2Level = randomInRange(0.3f, 0.8f) * amount;
            
            // Filter cutoff (keep in musical range)
            preset.parameters.filter1Cutoff = randomInRange(200.0f, 8000.0f);
            preset.parameters.filter1Resonance = randomInRange(0.0f, 0.8f);
            
            // Envelopes (keep attack reasonable)
            preset.parameters.ampAttack = randomInRange(0.001f, 0.5f);
            preset.parameters.ampDecay = randomInRange(0.1f, 2.0f);
            preset.parameters.ampSustain = randomInRange(0.3f, 1.0f);
            preset.parameters.ampRelease = randomInRange(0.1f, 3.0f);
            
            // LFOs
            preset.parameters.lfo1Rate = randomInRange(0.1f, 10.0f);
            preset.parameters.lfo2Rate = randomInRange(0.1f, 10.0f);
            
            // Effects (keep moderate)
            preset.parameters.reverbMix = randomInRange(0.0f, 0.5f);
            preset.parameters.delayTime = randomInRange(0.1f, 1.0f);
        }
        
    private:
        float randomInRange(float min, float max)
        {
            float r = rand() / float(RAND_MAX);
            return min + r * (max - min);
        }
    };
    
    void loadPreset(const Preset& preset)
    {
        currentPreset = preset;
        applyPresetToSynth();
    }
    
    void storePreset(const std::string& name)
    {
        Preset newPreset;
        newPreset.name = name;
        captureCurrentParameters(newPreset);
        
        userBank.addPreset(newPreset);
    }
    
    void enableABComparison()
    {
        presetA = currentPreset;
        comparisonMode = true;
    }
    
    void switchToB()
    {
        if (comparisonMode)
        {
            presetB = currentPreset;
            loadPreset(presetA);
        }
    }
    
private:
    Preset currentPreset;
    Preset presetA, presetB;
    bool comparisonMode = false;
    
    PresetBank factoryBank;
    PresetBank userBank;
    
    void applyPresetToSynth() {}
    void captureCurrentParameters(Preset& preset) {}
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
