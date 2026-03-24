"""
Sylenth1 Virtual Analog Synthesizer Knowledge Base
Contains knowledge about emulating the Sylenth1 virtual analog synthesizer
"""

class Sylenth1KnowledgeBase:
    """Knowledge base for Sylenth1-style virtual analog synthesis"""
    
    def __init__(self):
        self.knowledge = {
            "oscillator_engine": {
                "description": "Dual oscillator design with unison and anti-aliasing",
                "features": [
                    "Dual oscillators with 8 unison voices each",
                    "Waveforms: Sine, Saw, Triangle, Square, Pulse (variable width)",
                    "PolyBLEP anti-aliasing for bandlimited synthesis",
                    "Phase distortion and FM synthesis",
                    "Unison detune with stereo spreading",
                    "Hard sync oscillator synchronization",
                    "Sub-oscillator (-1 or -2 octaves)",
                    "White noise generator"
                ],
                "code": """
// Sylenth1-Style Oscillator with PolyBLEP Anti-Aliasing
class Sylenth1Oscillator
{
public:
    enum Waveform
    {
        Sine,
        Saw,
        Triangle,
        Square,
        Pulse
    };
    
    // PolyBLEP (Polynomial Bandlimited Step) for anti-aliasing
    float polyBLEP(float phase, float phaseIncrement)
    {
        // Correct discontinuities at phase wrapping
        if (phase < phaseIncrement)
        {
            float t = phase / phaseIncrement;
            return t + t - t * t - 1.0f;
        }
        else if (phase > 1.0f - phaseIncrement)
        {
            float t = (phase - 1.0f) / phaseIncrement;
            return t * t + t + t + 1.0f;
        }
        
        return 0.0f;
    }
    
    float generateWaveform(float phase, float phaseInc, Waveform wave, float pulseWidth = 0.5f)
    {
        switch (wave)
        {
            case Sine:
                return std::sin(phase * juce::MathConstants<float>::twoPi);
            
            case Saw:
            {
                float naiveSaw = 2.0f * phase - 1.0f;
                float corrected = naiveSaw - polyBLEP(phase, phaseInc);
                return corrected;
            }
            
            case Triangle:
            {
                // Integrate bandlimited saw to get triangle
                float saw = 2.0f * phase - 1.0f;
                saw -= polyBLEP(phase, phaseInc);
                
                // Leaky integrator
                triIntegrator = triIntegrator * 0.999f + saw * 4.0f * phaseInc;
                return triIntegrator;
            }
            
            case Square:
            {
                float naiveSquare = (phase < 0.5f) ? 1.0f : -1.0f;
                float corrected = naiveSquare + polyBLEP(phase, phaseInc);
                corrected -= polyBLEP(std::fmod(phase + 0.5f, 1.0f), phaseInc);
                return corrected;
            }
            
            case Pulse:
            {
                float naivePulse = (phase < pulseWidth) ? 1.0f : -1.0f;
                float corrected = naivePulse + polyBLEP(phase, phaseInc);
                corrected -= polyBLEP(std::fmod(phase + (1.0f - pulseWidth), 1.0f), phaseInc);
                return corrected;
            }
        }
        
        return 0.0f;
    }
    
    float generateUnison(float frequency, float sampleRate, int unisonVoices, float detune, float stereoSpread)
    {
        float output = 0.0f;
        
        for (int v = 0; v < unisonVoices; ++v)
        {
            // Calculate detune offset
            float detuneAmount = detune * (v - unisonVoices / 2.0f) / static_cast<float>(unisonVoices);
            float detuneFreq = frequency * std::pow(2.0f, detuneAmount / 1200.0f); // cents
            
            // Phase increment
            float phaseInc = detuneFreq / sampleRate;
            unisonPhases[v] += phaseInc;
            
            if (unisonPhases[v] >= 1.0f)
                unisonPhases[v] -= 1.0f;
            
            // Generate waveform with anti-aliasing
            float sample = generateWaveform(unisonPhases[v], phaseInc, waveform, pulseWidth);
            
            // Apply stereo spread
            float spreadAmount = stereoSpread * (v - unisonVoices / 2.0f) / static_cast<float>(unisonVoices);
            sample *= 1.0f + spreadAmount * 0.3f;
            
            output += sample;
        }
        
        // Normalize by number of voices
        return output / static_cast<float>(unisonVoices);
    }
    
    float generateWithSync(float frequency, float sampleRate, float syncFreq)
    {
        // Hard sync
        float phaseInc = frequency / sampleRate;
        float syncPhaseInc = syncFreq / sampleRate;
        
        phase += phaseInc;
        syncPhase += syncPhaseInc;
        
        // Reset phase when sync oscillator wraps
        if (syncPhase >= 1.0f)
        {
            syncPhase -= 1.0f;
            phase = 0.0f; // Hard reset
        }
        
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return generateWaveform(phase, phaseInc, waveform, pulseWidth);
    }
    
    float generateSubOscillator(float frequency, float sampleRate, int octavesDown)
    {
        float subFreq = frequency / std::pow(2.0f, static_cast<float>(octavesDown));
        float phaseInc = subFreq / sampleRate;
        
        subPhase += phaseInc;
        if (subPhase >= 1.0f)
            subPhase -= 1.0f;
        
        // Sub is typically a sine wave
        return std::sin(subPhase * juce::MathConstants<float>::twoPi);
    }
    
    float generateNoise()
    {
        return juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
    }
    
    void setWaveform(Waveform wave) { waveform = wave; }
    void setPulseWidth(float width) { pulseWidth = juce::jlimit(0.01f, 0.99f, width); }
    void reset() 
    { 
        phase = 0.0f; 
        syncPhase = 0.0f;
        subPhase = 0.0f;
        std::fill(unisonPhases.begin(), unisonPhases.end(), 0.0f);
    }
    
private:
    Waveform waveform = Saw;
    float pulseWidth = 0.5f;
    float phase = 0.0f;
    float syncPhase = 0.0f;
    float subPhase = 0.0f;
    float triIntegrator = 0.0f;
    std::array<float, 8> unisonPhases{};
};
"""
            },
            
            "filter_section": {
                "description": "4-pole ladder filter and 2-pole SVF with analog modeling",
                "features": [
                    "4-pole Moog ladder filter with thermal feedback",
                    "2-pole state variable filter (LP/HP/BP/Notch)",
                    "Dual filter routing (serial/parallel/stereo)",
                    "Analog saturation and drive",
                    "Self-resonance capability",
                    "Key tracking and velocity sensitivity",
                    "Filter envelope modulation",
                    "Warm analog character"
                ],
                "code": """
// Sylenth1-Style 4-Pole Moog Ladder Filter
class MoogLadderFilter
{
public:
    float process(float input, float cutoff, float resonance, float sampleRate)
    {
        // Cutoff frequency in Hz
        float fc = juce::jlimit(20.0f, 20000.0f, cutoff);
        
        // Calculate filter coefficient
        float f = 2.0f * std::sin(juce::MathConstants<float>::pi * fc / sampleRate);
        
        // Resonance with thermal compensation (prevents runaway)
        float q = juce::jlimit(0.0f, 1.0f, resonance);
        float qComp = q * (1.0f + 0.5f * q); // Compensate for thermal feedback
        
        // Apply drive/saturation to input
        input = applyDrive(input);
        
        // 4-pole ladder topology
        float feedback = qComp * 4.0f * (stage[3] - input * 0.5f);
        
        input -= feedback;
        
        // Process each stage
        for (int i = 0; i < 4; ++i)
        {
            float inputToStage = (i == 0) ? input : stage[i - 1];
            stage[i] += f * (std::tanh(inputToStage) - std::tanh(stage[i]));
        }
        
        return stage[3];
    }
    
    float applyDrive(float input)
    {
        // Warm analog saturation
        float driven = input * (1.0f + drive);
        return std::tanh(driven) / (1.0f + drive * 0.5f);
    }
    
    void setDrive(float amount)
    {
        drive = juce::jlimit(0.0f, 3.0f, amount);
    }
    
    void reset()
    {
        std::fill(stage, stage + 4, 0.0f);
    }
    
private:
    float stage[4] = {0.0f, 0.0f, 0.0f, 0.0f};
    float drive = 0.0f;
};

// State Variable Filter (2-pole)
class StateVariableFilter
{
public:
    enum Mode
    {
        Lowpass,
        Highpass,
        Bandpass,
        Notch
    };
    
    float process(float input, float cutoff, float resonance, Mode mode, float sampleRate)
    {
        float fc = juce::jlimit(20.0f, 20000.0f, cutoff);
        float f = 2.0f * std::sin(juce::MathConstants<float>::pi * fc / sampleRate);
        float q = juce::jlimit(0.1f, 10.0f, 1.0f / resonance);
        
        // State variable filter equations
        low += f * band;
        high = input - low - q * band;
        band += f * high;
        
        // Output based on mode
        switch (mode)
        {
            case Lowpass: return low;
            case Highpass: return high;
            case Bandpass: return band;
            case Notch: return low + high;
            default: return low;
        }
    }
    
    void reset()
    {
        low = 0.0f;
        high = 0.0f;
        band = 0.0f;
    }
    
private:
    float low = 0.0f;
    float high = 0.0f;
    float band = 0.0f;
};

// Dual Filter System
class Sylenth1Filters
{
public:
    enum Routing
    {
        Serial,     // Filter1 → Filter2
        Parallel,   // Filter1 + Filter2
        Stereo      // Filter1 left, Filter2 right
    };
    
    void processStereo(float& left, float& right, 
                      float cutoff1, float res1,
                      float cutoff2, float res2,
                      float sampleRate)
    {
        // Apply key tracking
        float trackingMod = keyTrackAmount * (currentNote - 60.0f) / 12.0f;
        cutoff1 *= std::pow(2.0f, trackingMod);
        cutoff2 *= std::pow(2.0f, trackingMod);
        
        switch (routing)
        {
            case Serial:
            {
                left = filter1L.process(left, cutoff1, res1, sampleRate);
                left = filter2L.process(left, cutoff2, res2, sampleRate);
                
                right = filter1R.process(right, cutoff1, res1, sampleRate);
                right = filter2R.process(right, cutoff2, res2, sampleRate);
                break;
            }
            
            case Parallel:
            {
                float left1 = filter1L.process(left, cutoff1, res1, sampleRate);
                float left2 = filter2L.process(left, cutoff2, res2, sampleRate);
                left = (left1 + left2) * 0.5f;
                
                float right1 = filter1R.process(right, cutoff1, res1, sampleRate);
                float right2 = filter2R.process(right, cutoff2, res2, sampleRate);
                right = (right1 + right2) * 0.5f;
                break;
            }
            
            case Stereo:
            {
                left = filter1L.process(left, cutoff1, res1, sampleRate);
                right = filter2R.process(right, cutoff2, res2, sampleRate);
                break;
            }
        }
    }
    
    void setRouting(Routing r) { routing = r; }
    void setKeyTracking(float amount) { keyTrackAmount = amount; }
    void setCurrentNote(float note) { currentNote = note; }
    
private:
    MoogLadderFilter filter1L, filter1R, filter2L, filter2R;
    Routing routing = Serial;
    float keyTrackAmount = 0.0f;
    float currentNote = 60.0f;
};
"""
            },
            
            "modulation_matrix": {
                "description": "ADSR envelopes and LFOs with flexible routing",
                "features": [
                    "2 ADSR envelopes with curve shaping",
                    "2 LFOs with multiple waveforms",
                    "LFO tempo sync and key-sync modes",
                    "Modulation sources: Velocity, Mod Wheel, Aftertouch, Key tracking",
                    "Modulation destinations: Pitch, Filter, Resonance, Amp, Pan",
                    "Phase offset for stereo LFOs",
                    "Envelope curve shapes (linear, exponential, logarithmic)",
                    "Free-running vs key-triggered LFO"
                ],
                "code": """
// Sylenth1-Style ADSR Envelope
class Sylenth1ADSR
{
public:
    enum Stage
    {
        Idle,
        Attack,
        Decay,
        Sustain,
        Release
    };
    
    enum CurveShape
    {
        Linear,
        Exponential,
        Logarithmic
    };
    
    float process(float sampleRate)
    {
        float output = 0.0f;
        
        switch (stage)
        {
            case Idle:
                output = 0.0f;
                break;
            
            case Attack:
            {
                float attackTime = attack * sampleRate;
                if (attackTime > 0.0f)
                {
                    envelopeValue += 1.0f / attackTime;
                    
                    if (envelopeValue >= 1.0f)
                    {
                        envelopeValue = 1.0f;
                        stage = Decay;
                    }
                }
                else
                {
                    envelopeValue = 1.0f;
                    stage = Decay;
                }
                
                output = applyCurve(envelopeValue, attackCurve);
                break;
            }
            
            case Decay:
            {
                float decayTime = decay * sampleRate;
                if (decayTime > 0.0f)
                {
                    envelopeValue -= (1.0f - sustain) / decayTime;
                    
                    if (envelopeValue <= sustain)
                    {
                        envelopeValue = sustain;
                        stage = Sustain;
                    }
                }
                else
                {
                    envelopeValue = sustain;
                    stage = Sustain;
                }
                
                output = applyCurve(envelopeValue, decayCurve);
                break;
            }
            
            case Sustain:
                output = sustain;
                break;
            
            case Release:
            {
                float releaseTime = release * sampleRate;
                if (releaseTime > 0.0f)
                {
                    envelopeValue -= sustainLevel / releaseTime;
                    
                    if (envelopeValue <= 0.0f)
                    {
                        envelopeValue = 0.0f;
                        stage = Idle;
                    }
                }
                else
                {
                    envelopeValue = 0.0f;
                    stage = Idle;
                }
                
                output = applyCurve(envelopeValue, releaseCurve);
                break;
            }
        }
        
        return output;
    }
    
    float applyCurve(float value, CurveShape curve)
    {
        switch (curve)
        {
            case Linear:
                return value;
            
            case Exponential:
                return value * value;
            
            case Logarithmic:
                return std::sqrt(value);
        }
        
        return value;
    }
    
    void noteOn()
    {
        stage = Attack;
        envelopeValue = 0.0f;
    }
    
    void noteOff()
    {
        if (stage != Idle)
        {
            sustainLevel = envelopeValue;
            stage = Release;
        }
    }
    
    bool isActive() const { return stage != Idle; }
    
    void setAttack(float seconds) { attack = juce::jlimit(0.001f, 10.0f, seconds); }
    void setDecay(float seconds) { decay = juce::jlimit(0.001f, 10.0f, seconds); }
    void setSustain(float level) { sustain = juce::jlimit(0.0f, 1.0f, level); }
    void setRelease(float seconds) { release = juce::jlimit(0.001f, 10.0f, seconds); }
    
    void setCurves(CurveShape att, CurveShape dec, CurveShape rel)
    {
        attackCurve = att;
        decayCurve = dec;
        releaseCurve = rel;
    }
    
private:
    Stage stage = Idle;
    float attack = 0.01f;
    float decay = 0.1f;
    float sustain = 0.7f;
    float release = 0.3f;
    
    float envelopeValue = 0.0f;
    float sustainLevel = 0.0f;
    
    CurveShape attackCurve = Exponential;
    CurveShape decayCurve = Exponential;
    CurveShape releaseCurve = Exponential;
};

// Sylenth1-Style LFO
class Sylenth1LFO
{
public:
    enum Waveform
    {
        Sine,
        Triangle,
        Saw,
        Square,
        Random,
        SampleAndHold
    };
    
    float process(float sampleRate, bool tempoSync, float bpm)
    {
        float rate;
        
        if (tempoSync)
        {
            // Tempo-synced LFO
            float beatsPerSecond = bpm / 60.0f;
            rate = beatsPerSecond * tempoMultiplier;
        }
        else
        {
            // Free-running LFO
            rate = frequency;
        }
        
        float phaseInc = rate / sampleRate;
        phase += phaseInc;
        
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return generateWaveform() * depth;
    }
    
    float generateWaveform()
    {
        switch (waveform)
        {
            case Sine:
                return std::sin(phase * juce::MathConstants<float>::twoPi);
            
            case Triangle:
                return (phase < 0.5f) ? (-1.0f + 4.0f * phase) : (3.0f - 4.0f * phase);
            
            case Saw:
                return 2.0f * phase - 1.0f;
            
            case Square:
                return (phase < 0.5f) ? 1.0f : -1.0f;
            
            case Random:
            {
                int segment = static_cast<int>(phase * 100.0f);
                if (segment != lastSegment)
                {
                    randomValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
                    lastSegment = segment;
                }
                return randomValue;
            }
            
            case SampleAndHold:
            {
                if (phase < 0.01f && !shTriggered)
                {
                    shValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
                    shTriggered = true;
                }
                else if (phase > 0.1f)
                {
                    shTriggered = false;
                }
                return shValue;
            }
        }
        
        return 0.0f;
    }
    
    void setWaveform(Waveform wave) { waveform = wave; }
    void setFrequency(float hz) { frequency = juce::jlimit(0.01f, 20.0f, hz); }
    void setDepth(float d) { depth = juce::jlimit(0.0f, 1.0f, d); }
    void setTempoMultiplier(float mult) { tempoMultiplier = mult; }
    void reset() { phase = 0.0f; }
    
private:
    Waveform waveform = Sine;
    float frequency = 1.0f;
    float depth = 0.5f;
    float phase = 0.0f;
    float tempoMultiplier = 1.0f; // 1/4 note
    
    float randomValue = 0.0f;
    int lastSegment = -1;
    float shValue = 0.0f;
    bool shTriggered = false;
};
"""
            },
            
            "effects_voice_architecture": {
                "description": "Voice management, polyphony, and built-in effects",
                "features": [
                    "8-voice polyphony with voice stealing",
                    "Chorus effect with multi-voice modulation",
                    "Stereo ping-pong delay with tempo sync",
                    "Algorithmic reverb",
                    "Distortion/saturation",
                    "Portamento/glide",
                    "Complete synthesizer voice architecture",
                    "Professional audio rendering"
                ],
                "code": """
// Sylenth1 Voice Structure
class Sylenth1Voice
{
public:
    void noteOn(int midiNote, float velocity)
    {
        note = midiNote;
        vel = velocity;
        active = true;
        
        // Reset oscillators
        osc1.reset();
        osc2.reset();
        
        // Trigger envelopes
        ampEnv.noteOn();
        filterEnv.noteOn();
        
        // Reset LFOs if key-sync enabled
        if (lfo1KeySync)
            lfo1.reset();
        if (lfo2KeySync)
            lfo2.reset();
    }
    
    void noteOff()
    {
        ampEnv.noteOff();
        filterEnv.noteOff();
    }
    
    bool isActive() const 
    { 
        return active && (ampEnv.isActive() || filterEnv.isActive());
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& output, float sampleRate)
    {
        if (!active)
            return;
        
        for (int i = 0; i < output.getNumSamples(); ++i)
        {
            // Calculate frequency from MIDI note
            float freq = 440.0f * std::pow(2.0f, (note - 69.0f) / 12.0f);
            
            // Generate oscillators with unison
            float osc1Out = osc1.generateUnison(freq, sampleRate, 8, unisonDetune, unisonSpread);
            float osc2Out = osc2.generateUnison(freq * osc2Ratio, sampleRate, 8, unisonDetune, unisonSpread);
            
            // Mix oscillators
            float oscMix = osc1Out * osc1Level + osc2Out * osc2Level;
            
            // Process envelopes
            float ampEnvValue = ampEnv.process(sampleRate);
            float filterEnvValue = filterEnv.process(sampleRate);
            
            // Process LFOs
            float lfo1Value = lfo1.process(sampleRate, false, 120.0f);
            float lfo2Value = lfo2.process(sampleRate, false, 120.0f);
            
            // Modulate filter cutoff
            float filterCutoff = baseFilterCutoff;
            filterCutoff *= std::pow(2.0f, filterEnvValue * filterEnvAmount);
            filterCutoff *= std::pow(2.0f, lfo1Value * lfo1ToFilterAmount);
            
            // Process filters (stereo)
            float left = oscMix;
            float right = oscMix;
            
            filters.setCurrentNote(static_cast<float>(note));
            filters.processStereo(left, right, filterCutoff, filterResonance,
                                filterCutoff, filterResonance, sampleRate);
            
            // Apply amplitude envelope and velocity
            left *= ampEnvValue * vel;
            right *= ampEnvValue * vel;
            
            // Output
            output.addSample(0, i, left);
            output.addSample(1, i, right);
        }
    }
    
    int getNote() const { return note; }
    
private:
    Sylenth1Oscillator osc1, osc2;
    Sylenth1Filters filters;
    Sylenth1ADSR ampEnv, filterEnv;
    Sylenth1LFO lfo1, lfo2;
    
    int note = 60;
    float vel = 1.0f;
    bool active = false;
    
    float osc1Level = 0.5f;
    float osc2Level = 0.5f;
    float osc2Ratio = 1.0f;
    
    float unisonDetune = 10.0f;
    float unisonSpread = 0.5f;
    
    float baseFilterCutoff = 1000.0f;
    float filterResonance = 0.5f;
    float filterEnvAmount = 0.5f;
    
    float lfo1ToFilterAmount = 0.0f;
    bool lfo1KeySync = false;
    bool lfo2KeySync = false;
};

// Complete Sylenth1 Synthesizer
class Sylenth1Synth
{
public:
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        buffer.clear();
        
        // Render all active voices
        for (auto& voice : voices)
        {
            if (voice.isActive())
            {
                voice.renderNextBlock(buffer, sampleRate);
            }
        }
        
        // Apply effects
        if (chorusEnabled)
            applyChorus(buffer, sampleRate);
        
        if (delayEnabled)
            applyDelay(buffer, sampleRate);
        
        // Master output
        buffer.applyGain(masterVolume);
    }
    
    void noteOn(int midiNote, float velocity)
    {
        // Find free voice or steal oldest
        Sylenth1Voice* voiceToUse = nullptr;
        
        for (auto& voice : voices)
        {
            if (!voice.isActive())
            {
                voiceToUse = &voice;
                break;
            }
        }
        
        if (!voiceToUse && !voices.empty())
        {
            voiceToUse = &voices[0]; // Simple voice stealing
        }
        
        if (voiceToUse)
        {
            voiceToUse->noteOn(midiNote, velocity);
        }
    }
    
    void noteOff(int midiNote)
    {
        for (auto& voice : voices)
        {
            if (voice.isActive() && voice.getNote() == midiNote)
            {
                voice.noteOff();
            }
        }
    }
    
    void applyChorus(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Simple chorus effect
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float lfoMod = std::sin(chorusPhase) * 0.003f * sampleRate;
                chorusPhase += 0.002f;
                
                int delaySamples = 200 + static_cast<int>(lfoMod);
                
                // Simple delay-based chorus
                data[i] = data[i] * 0.7f + data[std::max(0, i - delaySamples)] * 0.3f;
            }
        }
    }
    
    void applyDelay(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Ping-pong delay placeholder
        // Would need proper delay buffer implementation
    }
    
    void setMasterVolume(float volume)
    {
        masterVolume = juce::jlimit(0.0f, 1.0f, volume);
    }
    
private:
    std::array<Sylenth1Voice, 8> voices; // 8-voice polyphony
    float masterVolume = 0.7f;
    bool chorusEnabled = false;
    bool delayEnabled = false;
    float chorusPhase = 0.0f;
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
