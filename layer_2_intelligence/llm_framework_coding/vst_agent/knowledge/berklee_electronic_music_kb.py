"""
Berklee Electronic Music Production Knowledge Base
Contains synthesis fundamentals, sound design techniques, and production workflow
"""

class BerkleeElectronicMusicKnowledgeBase:
    """Knowledge base for electronic music production and sound design from Berklee Online"""
    
    def __init__(self):
        self.knowledge = {
            "synthesis_fundamentals": {
                "description": "Core synthesis concepts and architectures",
                "features": [
                    "Subtractive synthesis workflow",
                    "Additive synthesis harmonics",
                    "FM synthesis algorithms",
                    "Wavetable synthesis",
                    "Granular synthesis",
                    "Physical modeling",
                    "Sample-based synthesis",
                    "Modulation routing matrix"
                ],
                "code": """
// Synthesis Architecture Manager
class SynthesisArchitecture
{
public:
    enum SynthType
    {
        Subtractive,
        Additive,
        FM,
        Wavetable,
        Granular,
        PhysicalModeling
    };
    
    struct SubtractiveSynth
    {
        // Classic analog-style synthesis
        // Oscillator -> Filter -> Amplifier
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            // Generate rich harmonic content
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                // Multi-oscillator with detune
                float osc1 = generateSaw(phase1) * mix1;
                float osc2 = generateSquare(phase2) * mix2;
                float osc3 = generateTriangle(phase3) * mix3;
                
                float oscillatorSum = osc1 + osc2 + osc3;
                
                // State variable filter (LP/BP/HP simultaneously)
                processStateVariableFilter(oscillatorSum);
                
                // ADSR envelope
                float envelope = adsrEnvelope.getNextSample();
                
                // Output
                float output = filteredSample * envelope * masterVolume;
                
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addSample(ch, i, output);
                }
                
                // Advance oscillator phases
                phase1 += frequency1 * phaseIncrement;
                phase2 += (frequency1 * detune2) * phaseIncrement;
                phase3 += (frequency1 * detune3) * phaseIncrement;
            }
        }
        
        float generateSaw(float phase)
        {
            // Band-limited sawtooth using PolyBLEP
            float naive = 2.0f * (phase - std::floor(phase)) - 1.0f;
            float correction = polyBlepCorrection(phase);
            return naive - correction;
        }
        
        float generateSquare(float phase)
        {
            // Band-limited square wave
            float t = std::fmod(phase, 1.0f);
            float naive = (t < 0.5f) ? 1.0f : -1.0f;
            
            // PolyBLEP correction at discontinuities
            float correction = polyBlepCorrection(phase);
            correction -= polyBlepCorrection(std::fmod(phase + 0.5f, 1.0f));
            
            return naive + correction;
        }
        
        float generateTriangle(float phase)
        {
            // Triangle wave from integrated square
            float t = std::fmod(phase, 1.0f);
            return 4.0f * std::abs(t - 0.5f) - 1.0f;
        }
        
        float polyBlepCorrection(float phase)
        {
            // PolyBLEP (Polynomial Band-Limited Step)
            float dt = phaseIncrement;
            float t = std::fmod(phase, 1.0f);
            
            if (t < dt)
            {
                t /= dt;
                return t + t - t * t - 1.0f;
            }
            else if (t > 1.0f - dt)
            {
                t = (t - 1.0f) / dt;
                return t * t + t + t + 1.0f;
            }
            
            return 0.0f;
        }
        
        void processStateVariableFilter(float input)
        {
            // State variable filter (SVF)
            // Outputs LP, BP, HP simultaneously
            
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            float q = 1.0f / resonance;
            
            lowpass += f * bandpass;
            highpass = input - lowpass - q * bandpass;
            bandpass += f * highpass;
            
            // Select filter mode
            switch (filterMode)
            {
                case LowPass:  filteredSample = lowpass; break;
                case BandPass: filteredSample = bandpass; break;
                case HighPass: filteredSample = highpass; break;
                case Notch:    filteredSample = lowpass + highpass; break;
            }
        }
        
    private:
        float phase1 = 0.0f, phase2 = 0.0f, phase3 = 0.0f;
        float frequency1 = 440.0f;
        float detune2 = 1.01f;  // Slight detune for thickness
        float detune3 = 0.99f;
        float mix1 = 0.5f, mix2 = 0.3f, mix3 = 0.2f;
        float phaseIncrement = 1.0f / 48000.0f;
        float sampleRate = 48000.0f;
        
        // Filter state
        float lowpass = 0.0f, bandpass = 0.0f, highpass = 0.0f;
        float cutoff = 1000.0f;
        float resonance = 1.0f;
        float filteredSample = 0.0f;
        enum FilterMode { LowPass, BandPass, HighPass, Notch } filterMode = LowPass;
        float masterVolume = 0.5f;
        
        struct ADSR { float getNextSample() { return 1.0f; } } adsrEnvelope;
    };
    
    struct AdditiveSynth
    {
        // Additive synthesis by summing harmonics
        // Precise control over each partial
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float sample = 0.0f;
                
                // Sum harmonics with individual amplitudes
                for (int h = 0; h < numHarmonics; ++h)
                {
                    float harmonicFreq = fundamental * (h + 1);
                    float amplitude = harmonicAmplitudes[h];
                    
                    sample += std::sin(harmonicPhases[h]) * amplitude;
                    
                    // Advance phase
                    harmonicPhases[h] += 2.0f * juce::MathConstants<float>::pi * 
                                         harmonicFreq / sampleRate;
                    
                    // Wrap phase
                    if (harmonicPhases[h] > 2.0f * juce::MathConstants<float>::pi)
                        harmonicPhases[h] -= 2.0f * juce::MathConstants<float>::pi;
                }
                
                // Normalize
                sample /= numHarmonics;
                
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addSample(ch, i, sample);
                }
            }
        }
        
        void setHarmonicProfile(const std::string& profile)
        {
            if (profile == "saw")
            {
                // Sawtooth: amplitude = 1/n
                for (int h = 0; h < numHarmonics; ++h)
                {
                    harmonicAmplitudes[h] = 1.0f / (h + 1);
                }
            }
            else if (profile == "square")
            {
                // Square: odd harmonics only, amplitude = 1/n
                for (int h = 0; h < numHarmonics; ++h)
                {
                    harmonicAmplitudes[h] = (h % 2 == 0) ? 1.0f / (h + 1) : 0.0f;
                }
            }
            else if (profile == "triangle")
            {
                // Triangle: odd harmonics, amplitude = 1/n^2
                for (int h = 0; h < numHarmonics; ++h)
                {
                    if (h % 2 == 0)
                    {
                        float n = h + 1;
                        harmonicAmplitudes[h] = 1.0f / (n * n);
                    }
                    else
                    {
                        harmonicAmplitudes[h] = 0.0f;
                    }
                }
            }
        }
        
    private:
        static constexpr int numHarmonics = 64;
        float fundamental = 440.0f;
        float sampleRate = 48000.0f;
        std::array<float, numHarmonics> harmonicAmplitudes;
        std::array<float, numHarmonics> harmonicPhases{};
    };
    
    struct FMSynth
    {
        // Frequency Modulation synthesis
        // DX7-style with multiple operators
        
        struct Operator
        {
            float phase = 0.0f;
            float frequency = 440.0f;
            float ratio = 1.0f;        // Frequency ratio (1.0, 2.0, 3.5, etc.)
            float level = 1.0f;
            
            float process(float modulation)
            {
                // FM: frequency is modulated by another operator
                float modulatedPhase = phase + modulation;
                float output = std::sin(modulatedPhase) * level;
                
                // Advance phase
                phase += 2.0f * juce::MathConstants<float>::pi * 
                        (frequency * ratio) / 48000.0f;
                
                // Wrap phase
                if (phase > 2.0f * juce::MathConstants<float>::pi)
                    phase -= 2.0f * juce::MathConstants<float>::pi;
                
                return output;
            }
        };
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            // 4-operator FM (DX7 uses 6 operators)
            // Algorithm: 1 -> 2 -> 3 -> 4 (cascade)
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                // Process operators in cascade
                float mod1 = operators[0].process(0.0f);
                float mod2 = operators[1].process(mod1 * modulationIndex);
                float mod3 = operators[2].process(mod2 * modulationIndex);
                float output = operators[3].process(mod3 * modulationIndex);
                
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addSample(ch, i, output * 0.5f);
                }
            }
        }
        
        void setAlgorithm(int algorithmNumber)
        {
            // Different operator routing configurations
            // Algorithm 1: 1->2->3->4 (cascade - bell-like)
            // Algorithm 2: (1->2) + (3->4) (dual carrier - brass-like)
            // Algorithm 3: 1 + 2 + 3 + 4 (parallel - organ-like)
            
            currentAlgorithm = algorithmNumber;
        }
        
    private:
        std::array<Operator, 4> operators;
        float modulationIndex = 5.0f;  // Higher = more harmonics
        int currentAlgorithm = 1;
    };
};
"""
            },
            
            "sound_design_techniques": {
                "description": "Creative sound design and synthesis techniques",
                "features": [
                    "Pad sound creation",
                    "Bass sound design",
                    "Lead synthesis",
                    "Pluck and stab sounds",
                    "Ambient textures",
                    "Effect sound design",
                    "Layer blending",
                    "Timbre morphing"
                ],
                "code": """
// Sound Design Techniques
class SoundDesignEngine
{
public:
    struct PadSound
    {
        // Lush pad synthesis
        // Multiple detuned voices + slow modulation + reverb
        
        void design()
        {
            // 1. Multiple oscillators with wide detune
            numVoices = 7;
            detuneAmount = 0.05f; // ±5% frequency spread
            
            // 2. Slow unison spread
            for (int v = 0; v < numVoices; ++v)
            {
                float spread = (v - numVoices / 2) * (detuneAmount / numVoices);
                voiceDetune[v] = 1.0f + spread;
            }
            
            // 3. Slow attack and release
            envelope.attack = 1.5f;   // 1.5 second attack
            envelope.decay = 0.5f;
            envelope.sustain = 0.7f;
            envelope.release = 2.0f;  // 2 second release
            
            // 4. Gentle filter cutoff
            filterCutoff = 2000.0f;   // Not too bright
            filterResonance = 0.3f;   // Low resonance for smooth sound
            
            // 5. Slow LFO modulation
            lfo.rate = 0.2f;          // 0.2 Hz (5 seconds per cycle)
            lfo.shape = LFO::Sine;
            lfo.depth = 0.3f;
            lfo.destination = LFO::FilterCutoff;
            
            // 6. Stereo width from chorus
            chorusEnabled = true;
            chorusRate = 0.5f;
            chorusDepth = 0.3f;
            
            // 7. Long reverb tail
            reverbSize = 0.9f;        // Large room
            reverbDamping = 0.6f;     // Some high frequency absorption
            reverbMix = 0.4f;         // 40% wet
        }
        
    private:
        int numVoices = 7;
        float detuneAmount = 0.05f;
        std::array<float, 16> voiceDetune;
        
        struct Envelope
        {
            float attack, decay, sustain, release;
        } envelope;
        
        float filterCutoff = 2000.0f;
        float filterResonance = 0.3f;
        
        struct LFO
        {
            enum Shape { Sine, Triangle, Square, Random };
            enum Destination { FilterCutoff, Pitch, Amplitude, Pan };
            float rate, depth;
            Shape shape;
            Destination destination;
        } lfo;
        
        bool chorusEnabled = true;
        float chorusRate = 0.5f, chorusDepth = 0.3f;
        float reverbSize = 0.9f, reverbDamping = 0.6f, reverbMix = 0.4f;
    };
    
    struct BassSound
    {
        // Punchy bass synthesis
        // Sub oscillator + harmonic layer + compression
        
        void design()
        {
            // 1. Sub oscillator (sine wave one octave down)
            subOscillator.enabled = true;
            subOscillator.octave = -1;
            subOscillator.level = 0.7f;
            subOscillator.waveform = Waveform::Sine;
            
            // 2. Main oscillator (sawtooth for harmonics)
            mainOscillator.waveform = Waveform::Sawtooth;
            mainOscillator.level = 0.5f;
            
            // 3. Fast attack, medium release
            envelope.attack = 0.005f;  // 5ms attack for punch
            envelope.decay = 0.3f;
            envelope.sustain = 0.6f;
            envelope.release = 0.2f;
            
            // 4. Low-pass filter for warmth
            filterType = Filter::LowPass;
            filterCutoff = 800.0f;     // Remove highs
            filterResonance = 0.5f;    // Some character
            
            // 5. Filter envelope for dynamic movement
            filterEnvelope.amount = 2000.0f;  // Opens filter 2kHz
            filterEnvelope.attack = 0.01f;
            filterEnvelope.decay = 0.4f;
            filterEnvelope.sustain = 0.0f;   // Returns to base cutoff
            
            // 6. Slight saturation for grit
            saturation.enabled = true;
            saturation.amount = 0.3f;
            saturation.type = Saturation::Soft;  // Gentle distortion
            
            // 7. Compression for consistency
            compressor.ratio = 4.0f;
            compressor.threshold = -12.0f;
            compressor.attack = 5.0f;
            compressor.release = 50.0f;
        }
        
    private:
        enum class Waveform { Sine, Sawtooth, Square, Triangle };
        
        struct Oscillator
        {
            bool enabled;
            int octave;
            float level;
            Waveform waveform;
        } subOscillator, mainOscillator;
        
        struct Envelope
        {
            float attack, decay, sustain, release, amount;
        } envelope, filterEnvelope;
        
        enum class Filter { LowPass, HighPass, BandPass };
        Filter filterType;
        float filterCutoff, filterResonance;
        
        struct Saturation
        {
            bool enabled;
            float amount;
            enum Type { Soft, Hard, Tube } type;
        } saturation;
        
        struct Compressor
        {
            float ratio, threshold, attack, release;
        } compressor;
    };
    
    struct LeadSound
    {
        // Cutting lead synthesis
        // Bright harmonics + portamento + vibrato
        
        void design()
        {
            // 1. Bright waveform (sawtooth or square)
            oscillator.waveform = Waveform::Sawtooth;
            oscillator.level = 0.8f;
            
            // 2. Fast attack for articulation
            envelope.attack = 0.01f;   // 10ms
            envelope.decay = 0.2f;
            envelope.sustain = 0.8f;
            envelope.release = 0.1f;
            
            // 3. High filter cutoff for brightness
            filterCutoff = 8000.0f;
            filterResonance = 0.7f;    // Emphasize cutoff frequency
            
            // 4. Portamento for smooth pitch transitions
            portamento.enabled = true;
            portamento.time = 0.05f;   // 50ms glide
            portamento.mode = Portamento::Legato; // Only when playing legato
            
            // 5. Vibrato (pitch LFO)
            vibrato.rate = 5.0f;       // 5 Hz
            vibrato.depth = 0.05f;     // ±5% pitch
            vibrato.delay = 0.3f;      // Start after 300ms
            
            // 6. Unison detune for width
            unison.voices = 3;
            unison.detune = 0.03f;     // ±3%
            unison.spread = 0.5f;      // Stereo spread
            
            // 7. Slight distortion for edge
            distortion.amount = 0.2f;
            distortion.type = Distortion::Clip;
        }
        
    private:
        enum class Waveform { Sine, Sawtooth, Square, Triangle };
        struct Oscillator { Waveform waveform; float level; } oscillator;
        struct Envelope { float attack, decay, sustain, release; } envelope;
        float filterCutoff, filterResonance;
        
        struct Portamento
        {
            bool enabled;
            float time;
            enum Mode { Always, Legato } mode;
        } portamento;
        
        struct Vibrato
        {
            float rate, depth, delay;
        } vibrato;
        
        struct Unison
        {
            int voices;
            float detune, spread;
        } unison;
        
        struct Distortion
        {
            float amount;
            enum Type { Clip, Fold, Crush } type;
        } distortion;
    };
    
    struct PluckSound
    {
        // Percussive pluck synthesis
        // Fast decay + pitch envelope + noise burst
        
        void design()
        {
            // 1. Very fast attack
            envelope.attack = 0.001f;  // 1ms
            envelope.decay = 0.5f;
            envelope.sustain = 0.0f;   // No sustain (dies away)
            envelope.release = 0.1f;
            
            // 2. Pitch envelope for "pluck" character
            pitchEnvelope.amount = 12.0f;  // +1 octave at start
            pitchEnvelope.attack = 0.001f;
            pitchEnvelope.decay = 0.05f;   // Quick return to base pitch
            pitchEnvelope.sustain = 0.0f;
            
            // 3. Noise burst for attack transient
            noiseBurst.enabled = true;
            noiseBurst.level = 0.3f;
            noiseBurst.duration = 0.01f;   // 10ms burst
            
            // 4. Bright filter
            filterCutoff = 10000.0f;
            filterResonance = 0.8f;
            
            // 5. Filter follows envelope for dynamic tone
            filterEnvelope.amount = 8000.0f;
            filterEnvelope.attack = 0.001f;
            filterEnvelope.decay = 0.3f;
            filterEnvelope.sustain = 0.0f;
        }
        
    private:
        struct Envelope { float attack, decay, sustain, release, amount; } envelope, pitchEnvelope, filterEnvelope;
        struct NoiseBurst { bool enabled; float level, duration; } noiseBurst;
        float filterCutoff, filterResonance;
    };
};
"""
            },
            
            "modulation_system": {
                "description": "Flexible modulation routing and sources",
                "features": [
                    "Modulation matrix",
                    "LFO with sync/retrigger",
                    "Envelope followers",
                    "Step sequencer modulation",
                    "Macro controls",
                    "Velocity/aftertouch routing",
                    "Sidechain modulation",
                    "Sample and hold"
                ],
                "code": """
// Modulation System
class ModulationSystem
{
public:
    enum class ModSource
    {
        LFO1, LFO2, LFO3,
        Envelope1, Envelope2, Envelope3,
        Velocity, Aftertouch, ModWheel,
        StepSequencer,
        EnvelopeFollower,
        RandomSampleHold,
        MacroKnob1, MacroKnob2, MacroKnob3, MacroKnob4
    };
    
    enum class ModDestination
    {
        Oscillator1Pitch, Oscillator2Pitch,
        FilterCutoff, FilterResonance,
        Amplitude, Pan,
        LFO1Rate, LFO2Rate,
        EffectMix, ReverbSize,
        WavetablePosition
    };
    
    struct ModulationConnection
    {
        ModSource source;
        ModDestination destination;
        float amount;           // -1.0 to +1.0
        bool bipolar;           // true = -1 to +1, false = 0 to +1
        float curve;            // Exponential curve (1.0 = linear)
    };
    
    class ModulationMatrix
    {
    public:
        void addConnection(ModSource source, ModDestination dest, float amount)
        {
            ModulationConnection connection;
            connection.source = source;
            connection.destination = dest;
            connection.amount = amount;
            connection.bipolar = false;
            connection.curve = 1.0f;
            
            connections.push_back(connection);
        }
        
        float calculateModulation(ModDestination dest)
        {
            float totalModulation = 0.0f;
            
            for (const auto& connection : connections)
            {
                if (connection.destination == dest)
                {
                    float sourceValue = getSourceValue(connection.source);
                    
                    // Apply bipolar mode
                    if (!connection.bipolar && sourceValue < 0.0f)
                    {
                        sourceValue = 0.0f;
                    }
                    
                    // Apply curve
                    if (connection.curve != 1.0f)
                    {
                        sourceValue = std::pow(std::abs(sourceValue), connection.curve) *
                                     (sourceValue < 0.0f ? -1.0f : 1.0f);
                    }
                    
                    totalModulation += sourceValue * connection.amount;
                }
            }
            
            return juce::jlimit(-1.0f, 1.0f, totalModulation);
        }
        
        float getSourceValue(ModSource source)
        {
            // Retrieve current value from modulation source
            switch (source)
            {
                case ModSource::LFO1: return lfo1Value;
                case ModSource::LFO2: return lfo2Value;
                case ModSource::Envelope1: return envelope1Value;
                case ModSource::Velocity: return velocityValue;
                case ModSource::ModWheel: return modWheelValue;
                default: return 0.0f;
            }
        }
        
    private:
        std::vector<ModulationConnection> connections;
        
        // Cached modulation source values
        float lfo1Value = 0.0f;
        float lfo2Value = 0.0f;
        float envelope1Value = 0.0f;
        float velocityValue = 0.0f;
        float modWheelValue = 0.0f;
    };
    
    class LFOWithSync
    {
    public:
        enum Shape
        {
            Sine, Triangle, Square, Sawtooth, Random, SampleAndHold
        };
        
        void prepare(float sampleRate, float tempo)
        {
            this->sampleRate = sampleRate;
            this->tempo = tempo;
        }
        
        float getNextSample()
        {
            if (syncToTempo)
            {
                // Sync to host tempo
                float beatsPerSecond = tempo / 60.0f;
                float cyclesPerSecond = beatsPerSecond * syncDivision;
                frequency = cyclesPerSecond;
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
                
                case Square:
                    output = (phase < 0.5f) ? 1.0f : -1.0f;
                    break;
                
                case Sawtooth:
                    output = 2.0f * phase - 1.0f;
                    break;
                
                case Random:
                    // Random walk
                    output = randomValue + (rand() / float(RAND_MAX) - 0.5f) * 0.1f;
                    output = juce::jlimit(-1.0f, 1.0f, output);
                    randomValue = output;
                    break;
                
                case SampleAndHold:
                    // Hold random value for entire cycle
                    if (phase < phaseIncrement)
                    {
                        sampleHoldValue = rand() / float(RAND_MAX) * 2.0f - 1.0f;
                    }
                    output = sampleHoldValue;
                    break;
            }
            
            // Advance phase
            phase += phaseIncrement;
            if (phase >= 1.0f)
            {
                phase -= 1.0f;
            }
            
            return output;
        }
        
        void retrigger()
        {
            // Reset phase to start (for synced playback)
            phase = 0.0f;
        }
        
        void setRate(float hz)
        {
            frequency = hz;
            phaseIncrement = frequency / sampleRate;
        }
        
        void setSyncDivision(float division)
        {
            // Musical divisions: 4.0 = whole note, 2.0 = half, 1.0 = quarter, 0.5 = eighth
            syncDivision = division;
        }
        
    private:
        Shape shape = Sine;
        float phase = 0.0f;
        float frequency = 1.0f;
        float phaseIncrement = 0.0f;
        float sampleRate = 48000.0f;
        float tempo = 120.0f;
        bool syncToTempo = false;
        float syncDivision = 1.0f;  // Quarter note
        float randomValue = 0.0f;
        float sampleHoldValue = 0.0f;
    };
    
    class EnvelopeFollower
    {
    public:
        float process(float input)
        {
            // Track amplitude of input signal
            float rectified = std::abs(input);
            
            // Smooth with attack/release ballistics
            if (rectified > envelope)
            {
                // Attack
                envelope += (rectified - envelope) * attackCoeff;
            }
            else
            {
                // Release
                envelope += (rectified - envelope) * releaseCoeff;
            }
            
            return envelope;
        }
        
        void setAttackTime(float milliseconds, float sampleRate)
        {
            attackCoeff = 1.0f - std::exp(-1.0f / (milliseconds * 0.001f * sampleRate));
        }
        
        void setReleaseTime(float milliseconds, float sampleRate)
        {
            releaseCoeff = 1.0f - std::exp(-1.0f / (milliseconds * 0.001f * sampleRate));
        }
        
    private:
        float envelope = 0.0f;
        float attackCoeff = 0.01f;
        float releaseCoeff = 0.001f;
    };
};
"""
            },
            
            "production_workflow": {
                "description": "Electronic music production best practices",
                "features": [
                    "Track layering strategies",
                    "Frequency spectrum management",
                    "Sidechain ducking",
                    "Parallel processing",
                    "Reference monitoring",
                    "Gain staging",
                    "Automation techniques",
                    "Mix preparation"
                ],
                "code": """
// Production Workflow Tools
class ProductionWorkflow
{
public:
    struct FrequencyManager
    {
        // Manage frequency spectrum to avoid masking
        
        struct TrackFrequencyRange
        {
            std::string trackName;
            float lowFreq;
            float highFreq;
            float fundamentalFreq;  // Most important frequency
        };
        
        void analyzeSpectrum()
        {
            // Define frequency ranges for common elements
            tracks.push_back({"Kick", 40.0f, 150.0f, 60.0f});
            tracks.push_back({"Bass", 50.0f, 250.0f, 80.0f});
            tracks.push_back({"Snare", 150.0f, 8000.0f, 200.0f});
            tracks.push_back({"Hihat", 5000.0f, 16000.0f, 8000.0f});
            tracks.push_back({"Pad", 200.0f, 4000.0f, 500.0f});
            tracks.push_back({"Lead", 400.0f, 10000.0f, 1000.0f});
            tracks.push_back({"Vocal", 300.0f, 8000.0f, 1200.0f});
        }
        
        void avoidMasking()
        {
            // Recommendations to prevent frequency masking
            
            // 1. High-pass everything except kick and bass
            // Kick: keep 40-150 Hz
            // Bass: keep 50-250 Hz
            // Everything else: HPF at 100-200 Hz
            
            // 2. EQ complementary cuts
            // If bass has peak at 80 Hz, cut kick at 80 Hz
            // If lead has presence at 2 kHz, reduce pad at 2 kHz
            
            // 3. Sidechain compression
            // Duck bass when kick hits
            // Duck pads when vocals present
        }
        
        std::vector<TrackFrequencyRange> tracks;
    };
    
    class SidechainDucker
    {
    public:
        float process(float input, float keyInput)
        {
            // Sidechain compression: duck input based on key signal
            
            // Detect key signal amplitude
            float keyLevel = std::abs(keyInput);
            
            // Smooth detection
            if (keyLevel > detectionLevel)
            {
                detectionLevel += (keyLevel - detectionLevel) * attackCoeff;
            }
            else
            {
                detectionLevel += (keyLevel - detectionLevel) * releaseCoeff;
            }
            
            // Calculate gain reduction
            float gainReduction = 1.0f;
            
            if (detectionLevel > threshold)
            {
                float excess = detectionLevel - threshold;
                gainReduction = 1.0f - (excess * ratio * depth);
                gainReduction = std::max(0.0f, gainReduction);
            }
            
            return input * gainReduction;
        }
        
        void setAttackRelease(float attackMs, float releaseMs, float sampleRate)
        {
            attackCoeff = 1.0f - std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
            releaseCoeff = 1.0f - std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
        }
        
    private:
        float threshold = 0.5f;
        float ratio = 0.8f;
        float depth = 0.7f;
        float detectionLevel = 0.0f;
        float attackCoeff = 0.01f;
        float releaseCoeff = 0.001f;
    };
    
    class GainStaging
    {
    public:
        void setupOptimalLevels()
        {
            // Recommended gain staging for electronic music
            
            // Individual track levels (peak)
            targetLevels["Kick"] = -12.0f;       // -12 dBFS peak
            targetLevels["Bass"] = -15.0f;       // -15 dBFS peak
            targetLevels["Snare"] = -14.0f;      // -14 dBFS peak
            targetLevels["Hihat"] = -20.0f;      // -20 dBFS peak
            targetLevels["Lead"] = -12.0f;       // -12 dBFS peak
            targetLevels["Pad"] = -18.0f;        // -18 dBFS peak
            targetLevels["Vocal"] = -12.0f;      // -12 dBFS peak
            
            // Group bus levels
            targetLevels["Drums Bus"] = -10.0f;  // -10 dBFS peak
            targetLevels["Bass Bus"] = -12.0f;   // -12 dBFS peak
            targetLevels["Synth Bus"] = -12.0f;  // -12 dBFS peak
            
            // Master bus level (before limiter)
            targetLevels["Master"] = -6.0f;      // -6 dBFS peak (leave headroom)
            
            // Final output (after limiter)
            targetLevels["Final Output"] = -0.5f; // -0.5 dBFS peak (avoid clipping)
        }
        
        std::map<std::string, float> targetLevels;
    };
    
    struct AutomationTechniques
    {
        // Common automation patterns
        
        void filterSweep()
        {
            // Automate filter cutoff for build/drop
            // Build: slowly open from 200 Hz to 10 kHz over 16 bars
            // Drop: instant jump to full brightness
        }
        
        void volumeFades()
        {
            // Smooth volume automation
            // Use exponential curves for natural-sounding fades
        }
        
        void effectThrows()
        {
            // Delay/reverb throws on last word of phrase
            // Automate effect send from 0% to 100% at end of vocal phrase
        }
        
        void panMovement()
        {
            // Automate pan for interest
            // LFO-style auto-pan at 1/4 note for rhythmic elements
        }
        
        void sidechainDucking()
        {
            // Automate volume to simulate sidechain
            // Duck other elements when kick hits (if no sidechain compressor)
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
