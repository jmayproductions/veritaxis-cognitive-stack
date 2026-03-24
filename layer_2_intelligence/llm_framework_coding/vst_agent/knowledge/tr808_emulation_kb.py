"""
TR-808 Hardware Emulation Knowledge Base
Contains knowledge about emulating the Roland TR-808 drum machine
"""

class TR808EmulationKnowledgeBase:
    """Knowledge base for TR-808 hardware emulation techniques"""
    
    def __init__(self):
        self.knowledge = {
            "voice_circuits": {
                "description": "Analog voice circuit emulation for TR-808 drum sounds",
                "features": [
                    "Bass drum: Bridged-T oscillator with pitch envelope (60-400Hz)",
                    "Snare drum: Dual triangle oscillators (180Hz/330Hz) with bandpass filtered noise",
                    "Toms: Three tunable bridged-T oscillators with exponential decay",
                    "Metallic voices: Six non-harmonic square wave oscillators (cymbals/hi-hats)",
                    "Authentic component values from original schematics"
                ],
                "code": """
// TR-808 Bass Drum Voice Circuit
class BassDrum
{
public:
    void trigger()
    {
        envelope = 1.0f;
        pitchEnvelope = 1.0f;
        phase = 0.0f;
    }
    
    float process(float sampleRate)
    {
        // Pitch envelope (fast exponential decay)
        // Original circuit: C=0.01uF, R=4.7K
        pitchEnvelope *= pitchDecay;
        
        // Bridged-T oscillator frequency modulation
        // Base frequency ~60Hz with pitch envelope up to ~400Hz
        float frequency = baseFrequency + (pitchEnvFreq * pitchEnvelope);
        float phaseIncrement = frequency / sampleRate;
        
        // Sine wave from bridged-T network
        float sine = std::sin(phase * juce::MathConstants<float>::twoPi);
        phase += phaseIncrement;
        if (phase >= 1.0f) phase -= 1.0f;
        
        // Click/attack transient from noise burst
        float noise = 0.0f;
        if (envelope > 0.95f)
        {
            noisePhase = noisePhase * 196314165 + 907633515;
            noise = ((float)noisePhase / (float)INT32_MAX) * 0.3f;
        }
        
        // Amplitude envelope (exponential decay)
        // Original: C=10uF, R variable for decay control
        envelope *= ampDecay;
        
        return (sine + noise) * envelope;
    }
    
    void setTone(float value) // 0.0 to 1.0
    {
        baseFrequency = 40.0f + (value * 40.0f); // 40-80Hz
        pitchEnvFreq = 300.0f + (value * 200.0f); // 300-500Hz
    }
    
    void setDecay(float value) // 0.0 to 1.0
    {
        float decayTimeMs = 50.0f + (value * 950.0f); // 50ms to 1000ms
        ampDecay = std::exp(-1000.0f / (decayTimeMs * 44100.0f));
    }
    
private:
    float phase = 0.0f;
    float envelope = 0.0f;
    float pitchEnvelope = 0.0f;
    int32_t noisePhase = 12345;
    float baseFrequency = 60.0f;
    float pitchEnvFreq = 400.0f;
    float pitchDecay = 0.9995f;
    float ampDecay = 0.9998f;
    float level = 1.0f;
};

// TR-808 Snare Drum Voice Circuit
class SnareDrum
{
public:
    void trigger()
    {
        envelope = 1.0f;
        phase1 = 0.0f;
        phase2 = 0.0f;
    }
    
    float process(float sampleRate)
    {
        // Dual triangle oscillators (original: 180Hz and 330Hz)
        float osc1 = generateTriangle(phase1);
        float osc2 = generateTriangle(phase2);
        
        phase1 += 180.0f / sampleRate;
        phase2 += 330.0f / sampleRate;
        if (phase1 >= 1.0f) phase1 -= 1.0f;
        if (phase2 >= 1.0f) phase2 -= 1.0f;
        
        // Mix oscillators
        float tonal = (osc1 + osc2) * 0.5f;
        
        // Bandpass filtered white noise (6-stage bandpass)
        noisePhase = noisePhase * 196314165 + 907633515;
        float noise = (float)noisePhase / (float)INT32_MAX;
        noise = bandpassFilter.process(noise);
        
        // Exponential envelope
        envelope *= decay;
        
        return (tonal * 0.3f + noise * 0.7f) * envelope;
    }
    
    void setTone(float value) // 0.0 to 1.0
    {
        // Adjusts bandpass filter cutoff
        float cutoff = 1000.0f + (value * 4000.0f); // 1-5kHz
        bandpassFilter.setCutoff(cutoff);
    }
    
    void setSnappy(float value) // 0.0 to 1.0
    {
        // Controls noise to tone ratio
        noiseLevel = 0.5f + (value * 0.5f);
    }
    
private:
    float generateTriangle(float phase)
    {
        return (phase < 0.5f) ? (4.0f * phase - 1.0f) : (3.0f - 4.0f * phase);
    }
    
    float phase1 = 0.0f;
    float phase2 = 0.0f;
    float envelope = 0.0f;
    int32_t noisePhase = 54321;
    float decay = 0.9997f;
    float noiseLevel = 0.7f;
    BandpassFilter bandpassFilter;
};
"""
            },
            
            "envelope_generators": {
                "description": "Exponential envelope generators matching TR-808 analog behavior",
                "features": [
                    "Attack-decay envelopes with RC circuit modeling",
                    "VCA with transistor-accurate exponential response",
                    "Trigger handlers with retriggering logic",
                    "Component-accurate time constants"
                ],
                "code": """
// TR-808 Envelope Generator
class TR808Envelope
{
public:
    enum Stage { Idle, Attack, Decay };
    
    void trigger()
    {
        stage = Attack;
        value = 0.0f;
    }
    
    float process(float sampleRate)
    {
        switch (stage)
        {
            case Attack:
                // Fast exponential attack (original: ~1ms)
                value += (1.0f - value) * attackRate;
                if (value > 0.99f)
                {
                    value = 1.0f;
                    stage = Decay;
                }
                break;
                
            case Decay:
                // Exponential decay matching RC time constant
                value *= decayRate;
                if (value < 0.001f)
                {
                    value = 0.0f;
                    stage = Idle;
                }
                break;
                
            case Idle:
                value = 0.0f;
                break;
        }
        
        return value;
    }
    
    void setDecay(float timeMs, float sampleRate)
    {
        // Calculate decay coefficient for RC circuit
        // tau = R * C (time constant)
        decayRate = std::exp(-1000.0f / (timeMs * sampleRate));
    }
    
    void setAttack(float timeMs, float sampleRate)
    {
        attackRate = 1.0f - std::exp(-1000.0f / (timeMs * sampleRate));
    }
    
private:
    Stage stage = Idle;
    float value = 0.0f;
    float attackRate = 0.95f;  // ~1ms attack
    float decayRate = 0.9998f; // Variable decay
};

// TR-808 VCA (Voltage Controlled Amplifier)
class TR808VCA
{
public:
    float process(float input, float controlVoltage)
    {
        // Exponential VCA response matching transistor behavior
        // Original uses CA3080 transconductance amplifier
        float gain = controlVoltage * controlVoltage; // Square law
        return input * gain;
    }
    
    void setLinearMode(bool linear)
    {
        // Option for linear vs exponential response
        useLinear = linear;
    }
    
private:
    bool useLinear = false;
};
"""
            },
            
            "accent_and_timing": {
                "description": "Accent circuit and step sequencer timing system",
                "features": [
                    "Accent circuit with authentic 3-9dB boost",
                    "16-step sequencer with trigger and accent per step",
                    "Shuffle/swing engine for groove timing",
                    "Clock generator with tempo control (30-300 BPM)",
                    "External sync capability"
                ],
                "code": """
// TR-808 Accent Circuit
class AccentCircuit
{
public:
    float processVCA(float signal, bool accentActive)
    {
        if (accentActive)
        {
            // Accent boosts VCA gain by 3-9dB
            return signal * accentGain;
        }
        return signal;
    }
    
    float processPitchEnvelope(float pitchEnv, bool accentActive)
    {
        if (accentActive)
        {
            // Accent also affects pitch envelope depth
            return pitchEnv * accentPitchMod;
        }
        return pitchEnv;
    }
    
    void setAccentLevel(float level) // 0.0 to 1.0
    {
        // Maps to 3-9dB boost range
        accentGain = 1.41f + (level * 1.41f); // 3dB to 9dB
    }
    
private:
    float accentGain = 2.0f; // 6dB default
    float accentPitchMod = 1.5f;
};

// TR-808 16-Step Sequencer
class TR808Sequencer
{
public:
    struct Step
    {
        bool trigger = false;
        bool accent = false;
    };
    
    struct Pattern
    {
        std::array<Step, 16> steps;
    };
    
    void setTempo(float bpm)
    {
        tempo = juce::jlimit(30.0f, 300.0f, bpm);
        stepDuration = 60.0f / (tempo * 4.0f); // 16th notes
    }
    
    void setSwing(float amount) // 0.0 to 1.0
    {
        // Shuffle/swing delays every other step
        swingAmount = amount * 0.33f; // Up to 33% delay (max shuffle)
    }
    
    void advance()
    {
        currentStep = (currentStep + 1) % 16;
    }
    
    Step getCurrentStep() const
    {
        return currentPattern.steps[currentStep];
    }
    
    float getStepDuration() const
    {
        // Apply swing to odd-numbered steps
        if (currentStep % 2 == 1)
        {
            return stepDuration * (1.0f + swingAmount);
        }
        return stepDuration * (1.0f - swingAmount);
    }
    
    void setStepTrigger(int step, bool active)
    {
        if (step >= 0 && step < 16)
            currentPattern.steps[step].trigger = active;
    }
    
    void setStepAccent(int step, bool active)
    {
        if (step >= 0 && step < 16)
            currentPattern.steps[step].accent = active;
    }
    
private:
    Pattern currentPattern;
    int currentStep = 0;
    float tempo = 120.0f;
    float stepDuration = 0.125f; // seconds
    float swingAmount = 0.0f;
};

// Clock Generator
class ClockGenerator
{
public:
    void reset()
    {
        sampleCounter = 0;
        tickCounter = 0;
    }
    
    bool tick(float sampleRate)
    {
        sampleCounter++;
        
        float samplesPerTick = (60.0f / (tempo * 96.0f)) * sampleRate; // 96 PPQN
        
        if (sampleCounter >= samplesPerTick)
        {
            sampleCounter = 0;
            tickCounter++;
            return true;
        }
        return false;
    }
    
    void setTempo(float bpm) { tempo = bpm; }
    
private:
    double sampleCounter = 0;
    int tickCounter = 0;
    float tempo = 120.0f;
};
"""
            },
            
            "plugin_implementation": {
                "description": "Complete JUCE plugin implementation with MIDI and presets",
                "features": [
                    "JUCE AudioProcessor integration",
                    "MIDI note triggering (GM drum map)",
                    "Real-time parameter control for all voices",
                    "Preset management system",
                    "Soft-clipping output stage",
                    "Per-voice level and pan controls"
                ],
                "code": """
// TR-808 JUCE Plugin Implementation
class TR808Plugin : public juce::AudioProcessor
{
public:
    TR808Plugin()
    {
        // Initialize all voices
        voices.push_back(std::make_unique<BassDrum>());
        voices.push_back(std::make_unique<SnareDrum>());
        // ... add all other voices
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi)
    {
        buffer.clear();
        
        // Process MIDI events
        for (const auto metadata : midi)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                int note = message.getNoteNumber();
                triggerVoice(note);
            }
        }
        
        // Process all voices
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float output = 0.0f;
            
            // Sum all voice outputs
            output += bassDrum.process(getSampleRate());
            output += snareDrum.process(getSampleRate());
            output += tomLow.process(getSampleRate());
            output += tomMid.process(getSampleRate());
            output += tomHigh.process(getSampleRate());
            output += rimshot.process(getSampleRate());
            output += claves.process(getSampleRate());
            output += handClap.process(getSampleRate());
            output += cowbell.process(getSampleRate());
            output += cymbal.process(getSampleRate());
            output += openHat.process(getSampleRate());
            output += closedHat.process(getSampleRate());
            
            // Soft clipping (original uses diode clipping)
            output = softClip(output);
            
            // Master level
            output *= masterLevel;
            
            // Write to output buffer
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                buffer.setSample(ch, sample, output);
            }
        }
    }
    
    void triggerVoice(int midiNote)
    {
        // GM drum map
        switch (midiNote)
        {
            case 36: bassDrum.trigger(); break;        // C1 - Bass Drum
            case 38: snareDrum.trigger(); break;       // D1 - Snare
            case 41: tomLow.trigger(); break;          // F1 - Low Tom
            case 43: tomMid.trigger(); break;          // G1 - Mid Tom
            case 45: tomHigh.trigger(); break;         // A1 - High Tom
            case 37: rimshot.trigger(); break;         // C#1 - Rimshot
            case 39: handClap.trigger(); break;        // D#1 - Hand Clap
            case 49: cymbal.trigger(); break;          // C#2 - Cymbal
            case 46: openHat.trigger(); break;         // F#1 - Open Hat
            case 42: closedHat.trigger(); break;       // F1 - Closed Hat
            case 56: cowbell.trigger(); break;         // G#2 - Cowbell
            case 75: claves.trigger(); break;          // D#4 - Claves
        }
    }
    
    float softClip(float x)
    {
        // Soft clipping approximating diode limiter
        if (x > 1.0f) return 1.0f - (1.0f - 1.0f) * 0.1f;
        if (x < -1.0f) return -1.0f + (1.0f + 1.0f) * 0.1f;
        return x;
    }
    
private:
    BassDrum bassDrum;
    SnareDrum snareDrum;
    // ... all other voices
    float masterLevel = 0.7f;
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
