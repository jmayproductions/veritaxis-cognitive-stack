"""
Xfer Serum Wavetable Synthesizer Knowledge Base
Contains knowledge about emulating the Xfer Records Serum wavetable synthesizer
"""

class XferSerumKnowledgeBase:
    """Knowledge base for Serum-style wavetable synthesis"""
    
    def __init__(self):
        self.knowledge = {
            "wavetable_oscillator": {
                "description": "High-quality wavetable synthesis with morphing and warp modes",
                "features": [
                    "Wavetable synthesis with 2048 samples per frame",
                    "Cubic Hermite interpolation for smooth morphing",
                    "Warp modes: Sync, Bend, PWM, Mirror, Quantize",
                    "Unison mode with up to 16 voices",
                    "Phase modulation and FM synthesis",
                    "Sub-oscillator with independent waveforms",
                    "Real-time wavetable position scanning",
                    "Ultra-clean aliasing-free oscillators"
                ],
                "code": """
// Serum-Style Wavetable Oscillator
class SerumWavetableOscillator
{
public:
    static constexpr int WAVETABLE_SIZE = 2048;
    static constexpr int NUM_FRAMES = 256;
    
    enum WarpMode
    {
        None,
        Sync,
        Bend,
        PWM,
        Mirror,
        Quantize
    };
    
    // Cubic Hermite interpolation for smooth wavetable reading
    float cubicInterpolate(float y0, float y1, float y2, float y3, float mu)
    {
        float a0 = y3 - y2 - y0 + y1;
        float a1 = y0 - y1 - a0;
        float a2 = y2 - y0;
        float a3 = y1;
        
        return a0 * mu * mu * mu + a1 * mu * mu + a2 * mu + a3;
    }
    
    float readWavetable(float position, float framePosition)
    {
        // Frame interpolation (which wavetable frame to use)
        int frame1 = static_cast<int>(framePosition * (NUM_FRAMES - 1));
        int frame2 = (frame1 + 1) % NUM_FRAMES;
        float frameFrac = std::fmod(framePosition * (NUM_FRAMES - 1), 1.0f);
        
        // Position within wavetable (0.0 to 1.0)
        float tablePos = position * WAVETABLE_SIZE;
        int idx = static_cast<int>(tablePos);
        float frac = tablePos - idx;
        
        // Get 4 samples for cubic interpolation
        int idx0 = (idx - 1 + WAVETABLE_SIZE) % WAVETABLE_SIZE;
        int idx1 = idx % WAVETABLE_SIZE;
        int idx2 = (idx + 1) % WAVETABLE_SIZE;
        int idx3 = (idx + 2) % WAVETABLE_SIZE;
        
        // Interpolate frame 1
        float sample1 = cubicInterpolate(
            wavetable[frame1][idx0],
            wavetable[frame1][idx1],
            wavetable[frame1][idx2],
            wavetable[frame1][idx3],
            frac
        );
        
        // Interpolate frame 2
        float sample2 = cubicInterpolate(
            wavetable[frame2][idx0],
            wavetable[frame2][idx1],
            wavetable[frame2][idx2],
            wavetable[frame2][idx3],
            frac
        );
        
        // Blend between frames
        return sample1 * (1.0f - frameFrac) + sample2 * frameFrac;
    }
    
    float applyWarpMode(float phase, WarpMode mode, float warpAmount)
    {
        switch (mode)
        {
            case Sync:
            {
                // Hard sync effect
                float syncRate = 1.0f + warpAmount * 8.0f;
                return std::fmod(phase * syncRate, 1.0f);
            }
            
            case Bend:
            {
                // Phase bending
                return std::pow(phase, 1.0f + warpAmount * 3.0f);
            }
            
            case PWM:
            {
                // Pulse width modulation
                float threshold = 0.5f + warpAmount * 0.45f;
                return (phase < threshold) ? phase / threshold : (phase - threshold) / (1.0f - threshold);
            }
            
            case Mirror:
            {
                // Mirror waveform
                if (phase < 0.5f)
                    return phase * 2.0f;
                else
                    return 2.0f - phase * 2.0f;
            }
            
            case Quantize:
            {
                // Bit crushing / quantization
                int steps = static_cast<int>(2.0f + warpAmount * 30.0f);
                return std::floor(phase * steps) / steps;
            }
            
            default:
                return phase;
        }
    }
    
    float generateUnison(float frequency, float sampleRate, int voices, float detune, float spread)
    {
        float output = 0.0f;
        
        for (int v = 0; v < voices; ++v)
        {
            // Calculate detune per voice
            float detuneOffset = detune * (v - voices / 2.0f) / static_cast<float>(voices);
            float detunedFreq = frequency * std::pow(2.0f, detuneOffset / 1200.0f);
            
            // Phase increment
            float phaseInc = detunedFreq / sampleRate;
            unisonPhases[v] += phaseInc;
            
            if (unisonPhases[v] >= 1.0f)
                unisonPhases[v] -= 1.0f;
            
            // Apply warp mode
            float warpedPhase = applyWarpMode(unisonPhases[v], warpMode, warpAmount);
            
            // Read wavetable
            float sample = readWavetable(warpedPhase, wavetablePosition);
            
            // Apply stereo spread
            float panOffset = spread * (v - voices / 2.0f) / static_cast<float>(voices);
            sample *= 1.0f + panOffset * 0.2f;
            
            output += sample;
        }
        
        return output / static_cast<float>(voices);
    }
    
    float generateSubOscillator(float frequency, float sampleRate)
    {
        // Sub oscillator (typically -1 octave sine)
        float subFreq = frequency * 0.5f;
        float phaseInc = subFreq / sampleRate;
        
        subPhase += phaseInc;
        if (subPhase >= 1.0f)
            subPhase -= 1.0f;
        
        return std::sin(subPhase * juce::MathConstants<float>::twoPi);
    }
    
    void setWavetablePosition(float pos)
    {
        wavetablePosition = juce::jlimit(0.0f, 1.0f, pos);
    }
    
    void setWarpMode(WarpMode mode, float amount)
    {
        warpMode = mode;
        warpAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void loadWavetable(const std::vector<std::vector<float>>& newTable)
    {
        // Load custom wavetable (256 frames x 2048 samples)
        for (int f = 0; f < NUM_FRAMES && f < newTable.size(); ++f)
        {
            for (int s = 0; s < WAVETABLE_SIZE && s < newTable[f].size(); ++s)
            {
                wavetable[f][s] = newTable[f][s];
            }
        }
    }
    
private:
    std::array<std::array<float, WAVETABLE_SIZE>, NUM_FRAMES> wavetable;
    std::array<float, 16> unisonPhases{};
    float subPhase = 0.0f;
    float wavetablePosition = 0.0f;
    WarpMode warpMode = None;
    float warpAmount = 0.0f;
};
"""
            },
            
            "advanced_filters": {
                "description": "Multiple filter types with morphing and specialized modes",
                "features": [
                    "MS2 (Moog-style 24dB) ladder filter",
                    "18dB ladder filter variant",
                    "Comb filter for metallic tones",
                    "Flanger and phaser filters",
                    "Formant filter for vowel sounds",
                    "Filter drive and saturation",
                    "Self-oscillation at high resonance",
                    "Dual filter routing (serial/parallel/stereo)"
                ],
                "code": """
// Serum MS2 Filter (Moog-Style 24dB Ladder)
class SerumMS2Filter
{
public:
    float process(float input, float cutoff, float resonance, float sampleRate)
    {
        // Cutoff frequency
        float fc = juce::jlimit(20.0f, 20000.0f, cutoff);
        float f = 2.0f * std::sin(juce::MathConstants<float>::pi * fc / sampleRate);
        
        // Resonance with compensation
        float res = juce::jlimit(0.0f, 1.0f, resonance);
        float q = res * 4.0f;
        
        // Apply filter drive
        input = applyDrive(input, drive);
        
        // Feedback for self-oscillation
        float feedback = q * stage3;
        input -= feedback;
        
        // 4-stage ladder topology
        stage0 += f * (std::tanh(input) - std::tanh(stage0));
        stage1 += f * (std::tanh(stage0) - std::tanh(stage1));
        stage2 += f * (std::tanh(stage1) - std::tanh(stage2));
        stage3 += f * (std::tanh(stage2) - std::tanh(stage3));
        
        return stage3;
    }
    
    float applyDrive(float input, float driveAmount)
    {
        if (driveAmount < 0.01f)
            return input;
        
        // Soft saturation
        float driven = input * (1.0f + driveAmount * 5.0f);
        return std::tanh(driven) / (1.0f + driveAmount * 0.5f);
    }
    
    void setDrive(float amount)
    {
        drive = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void reset()
    {
        stage0 = stage1 = stage2 = stage3 = 0.0f;
    }
    
private:
    float stage0 = 0.0f, stage1 = 0.0f, stage2 = 0.0f, stage3 = 0.0f;
    float drive = 0.0f;
};

// Serum Comb Filter
class SerumCombFilter
{
public:
    float process(float input, float frequency, float feedback, float sampleRate)
    {
        // Calculate delay time from frequency
        float delayTime = 1.0f / juce::jlimit(20.0f, 5000.0f, frequency);
        int delaySamples = static_cast<int>(delayTime * sampleRate);
        
        // Write to buffer
        buffer[writePos] = input + buffer[readPos] * feedback;
        
        // Read from buffer
        readPos = (writePos - delaySamples + BUFFER_SIZE) % BUFFER_SIZE;
        float output = buffer[readPos];
        
        writePos = (writePos + 1) % BUFFER_SIZE;
        
        return output;
    }
    
    void reset()
    {
        std::fill(buffer.begin(), buffer.end(), 0.0f);
        writePos = 0;
        readPos = 0;
    }
    
private:
    static constexpr int BUFFER_SIZE = 48000; // 1 second at 48kHz
    std::array<float, BUFFER_SIZE> buffer{};
    int writePos = 0;
    int readPos = 0;
};

// Serum Formant Filter (Vowel Sounds)
class SerumFormantFilter
{
public:
    enum Vowel
    {
        A, E, I, O, U
    };
    
    struct FormantPeak
    {
        float frequency;
        float bandwidth;
        float gain;
    };
    
    float process(float input, Vowel vowel, float morph, float sampleRate)
    {
        // Get formant peaks for current vowel
        auto peaks = getFormantPeaks(vowel);
        
        float output = 0.0f;
        
        // Apply bandpass filters at formant frequencies
        for (const auto& peak : peaks)
        {
            float filtered = applyBandpass(input, peak.frequency, peak.bandwidth, sampleRate);
            output += filtered * peak.gain;
        }
        
        return output * morph + input * (1.0f - morph);
    }
    
    std::vector<FormantPeak> getFormantPeaks(Vowel vowel)
    {
        // Approximate formant frequencies for vowels
        switch (vowel)
        {
            case A: return {{800, 80, 1.0f}, {1150, 90, 0.5f}, {2900, 120, 0.25f}};
            case E: return {{350, 60, 1.0f}, {2000, 100, 0.5f}, {2800, 120, 0.25f}};
            case I: return {{270, 60, 1.0f}, {2140, 110, 0.5f}, {2950, 120, 0.25f}};
            case O: return {{450, 70, 1.0f}, {800, 80, 0.5f}, {2830, 100, 0.25f}};
            case U: return {{325, 50, 1.0f}, {700, 80, 0.5f}, {2530, 100, 0.25f}};
        }
        return {};
    }
    
    float applyBandpass(float input, float freq, float bw, float sampleRate)
    {
        // Simple bandpass filter
        float omega = juce::MathConstants<float>::twoPi * freq / sampleRate;
        float q = freq / bw;
        
        // State variable filter
        return input; // Simplified - would use proper SVF implementation
    }
    
private:
    float low = 0.0f, band = 0.0f, high = 0.0f;
};
"""
            },
            
            "modulation_matrix": {
                "description": "Visual modulation matrix with extensive routing",
                "features": [
                    "32-slot modulation matrix",
                    "4 LFOs with custom waveform drawing",
                    "16 modulation sources (LFOs, envelopes, MIDI CC, MPE)",
                    "Bipolar and unipolar modulation modes",
                    "Tempo sync and key-sync options",
                    "Macro controls for parameter grouping",
                    "Audio-rate modulation support",
                    "Visual drag-and-drop routing"
                ],
                "code": """
// Serum Modulation Matrix
class SerumModulationMatrix
{
public:
    enum ModSource
    {
        LFO1, LFO2, LFO3, LFO4,
        Env1, Env2, Env3,
        Velocity, ModWheel, Aftertouch,
        Note, KeyTrack,
        Macro1, Macro2, Macro3, Macro4
    };
    
    enum ModDestination
    {
        OscPitch, OscLevel, OscPan,
        FilterCutoff, FilterResonance,
        AmpLevel, AmpPan,
        FX_Mix, FX_Rate, FX_Depth
    };
    
    struct ModulationSlot
    {
        ModSource source;
        ModDestination destination;
        float amount;       // -1.0 to +1.0
        bool bipolar;       // true = -1 to +1, false = 0 to +1
        bool active;
    };
    
    void addModulation(ModSource src, ModDestination dst, float amt, bool bipolar = true)
    {
        for (auto& slot : slots)
        {
            if (!slot.active)
            {
                slot.source = src;
                slot.destination = dst;
                slot.amount = amt;
                slot.bipolar = bipolar;
                slot.active = true;
                break;
            }
        }
    }
    
    float getModulatedValue(ModDestination dst, float baseValue)
    {
        float modulation = 0.0f;
        
        for (const auto& slot : slots)
        {
            if (slot.active && slot.destination == dst)
            {
                float sourceValue = getSourceValue(slot.source);
                
                if (!slot.bipolar)
                    sourceValue = (sourceValue + 1.0f) * 0.5f; // Convert to 0-1
                
                modulation += sourceValue * slot.amount;
            }
        }
        
        return baseValue + modulation;
    }
    
    float getSourceValue(ModSource src)
    {
        // Return current value of modulation source
        switch (src)
        {
            case LFO1: return lfo1Value;
            case LFO2: return lfo2Value;
            case LFO3: return lfo3Value;
            case LFO4: return lfo4Value;
            case Env1: return env1Value;
            case Env2: return env2Value;
            case Env3: return env3Value;
            case Velocity: return velocityValue;
            case ModWheel: return modWheelValue;
            case Aftertouch: return aftertouchValue;
            case Note: return noteValue;
            case KeyTrack: return keyTrackValue;
            case Macro1: return macro1Value;
            case Macro2: return macro2Value;
            case Macro3: return macro3Value;
            case Macro4: return macro4Value;
        }
        return 0.0f;
    }
    
    void updateSourceValues(float lfo1, float lfo2, float lfo3, float lfo4)
    {
        lfo1Value = lfo1;
        lfo2Value = lfo2;
        lfo3Value = lfo3;
        lfo4Value = lfo4;
    }
    
private:
    std::array<ModulationSlot, 32> slots; // 32 modulation slots
    
    // Cached source values
    float lfo1Value = 0.0f, lfo2Value = 0.0f, lfo3Value = 0.0f, lfo4Value = 0.0f;
    float env1Value = 0.0f, env2Value = 0.0f, env3Value = 0.0f;
    float velocityValue = 1.0f, modWheelValue = 0.0f, aftertouchValue = 0.0f;
    float noteValue = 0.0f, keyTrackValue = 0.0f;
    float macro1Value = 0.0f, macro2Value = 0.0f, macro3Value = 0.0f, macro4Value = 0.0f;
};

// Serum Advanced LFO with Custom Waveform Drawing
class SerumLFO
{
public:
    static constexpr int WAVEFORM_POINTS = 256;
    
    enum Waveform
    {
        Sine, Triangle, Saw, Square, Random, Custom
    };
    
    float process(float sampleRate, bool tempoSync, float bpm)
    {
        float rate = tempoSync ? (bpm / 60.0f) * tempoMultiplier : frequency;
        
        phase += rate / sampleRate;
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return generateWaveform();
    }
    
    float generateWaveform()
    {
        if (waveform == Custom)
        {
            // Read from custom drawn waveform
            int idx = static_cast<int>(phase * (WAVEFORM_POINTS - 1));
            int nextIdx = (idx + 1) % WAVEFORM_POINTS;
            float frac = std::fmod(phase * (WAVEFORM_POINTS - 1), 1.0f);
            
            // Linear interpolation
            return customWaveform[idx] * (1.0f - frac) + customWaveform[nextIdx] * frac;
        }
        
        // Standard waveforms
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
                int segment = static_cast<int>(phase * 20.0f);
                if (segment != lastSegment)
                {
                    randomValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
                    lastSegment = segment;
                }
                return randomValue;
            }
        }
        
        return 0.0f;
    }
    
    void setCustomWaveform(const std::array<float, WAVEFORM_POINTS>& wave)
    {
        customWaveform = wave;
        waveform = Custom;
    }
    
    void setWaveform(Waveform wave) { waveform = wave; }
    void setFrequency(float hz) { frequency = hz; }
    void setTempoMultiplier(float mult) { tempoMultiplier = mult; }
    
private:
    Waveform waveform = Sine;
    float frequency = 1.0f;
    float phase = 0.0f;
    float tempoMultiplier = 1.0f;
    float randomValue = 0.0f;
    int lastSegment = -1;
    std::array<float, WAVEFORM_POINTS> customWaveform{};
};
"""
            },
            
            "effects_voice_management": {
                "description": "Built-in effects rack and polyphonic voice management",
                "features": [
                    "Distortion with multiple algorithms",
                    "Compressor with sidechain",
                    "Reverb (algorithmic)",
                    "Stereo delay with ping-pong",
                    "Chorus and phaser effects",
                    "Hyper/Dimension stereo widener",
                    "16-voice polyphony",
                    "JUCE synthesizer voice integration"
                ],
                "code": """
// Serum Hyper/Dimension Effect (Stereo Widener)
class SerumHyperEffect
{
public:
    void process(juce::AudioBuffer<float>& buffer, float amount, float sampleRate)
    {
        if (buffer.getNumChannels() < 2)
            return;
        
        for (int i = 0; i < buffer.getNumSamples(); ++i)
        {
            float left = buffer.getSample(0, i);
            float right = buffer.getSample(1, i);
            
            // Mid-side processing
            float mid = (left + right) * 0.5f;
            float side = (left - right) * 0.5f;
            
            // Apply stereo widening
            side *= (1.0f + amount * 2.0f);
            
            // Subtle phase shifting for width
            float phaseMod = std::sin(phaseL) * 0.001f * sampleRate;
            phaseL += 0.0002f;
            phaseR += 0.00025f; // Slightly different rate
            
            // Convert back to L/R
            left = mid + side;
            right = mid - side;
            
            buffer.setSample(0, i, left);
            buffer.setSample(1, i, right);
        }
    }
    
private:
    float phaseL = 0.0f, phaseR = 0.0f;
};

// Serum Distortion Effect
class SerumDistortion
{
public:
    enum Algorithm
    {
        SoftClip,
        HardClip,
        Tube,
        BitCrush,
        Foldback
    };
    
    float process(float input, Algorithm algo, float drive)
    {
        float driven = input * (1.0f + drive * 10.0f);
        
        switch (algo)
        {
            case SoftClip:
                return std::tanh(driven) / (1.0f + drive * 0.3f);
            
            case HardClip:
                return juce::jlimit(-1.0f, 1.0f, driven);
            
            case Tube:
            {
                float x = driven;
                return (x / (1.0f + std::abs(x))) * 1.5f;
            }
            
            case BitCrush:
            {
                int bits = static_cast<int>(2.0f + drive * 14.0f);
                float steps = std::pow(2.0f, static_cast<float>(bits));
                return std::round(driven * steps) / steps;
            }
            
            case Foldback:
            {
                float x = driven;
                while (std::abs(x) > 1.0f)
                {
                    if (x > 1.0f)
                        x = 2.0f - x;
                    else if (x < -1.0f)
                        x = -2.0f - x;
                }
                return x;
            }
        }
        
        return input;
    }
};

// Serum Voice (JUCE Synthesiser Integration)
class SerumVoice : public juce::SynthesiserVoice
{
public:
    bool canPlaySound(juce::SynthesiserSound* sound) override
    {
        return dynamic_cast<juce::SynthesiserSound*>(sound) != nullptr;
    }
    
    void startNote(int midiNoteNumber, float velocity,
                   juce::SynthesiserSound*, int) override
    {
        currentNote = midiNoteNumber;
        currentVelocity = velocity;
        
        // Reset oscillators and envelopes
        oscillator.reset();
        envelope.noteOn();
        
        noteActive = true;
    }
    
    void stopNote(float, bool allowTailOff) override
    {
        envelope.noteOff();
        
        if (!allowTailOff)
            clearCurrentNote();
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer,
                        int startSample, int numSamples) override
    {
        if (!noteActive)
            return;
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Calculate frequency
            float freq = juce::MidiMessage::getMidiNoteInHertz(currentNote);
            
            // Generate wavetable oscillator
            float sample = oscillator.generateUnison(freq, getSampleRate(), 
                                                     8, 10.0f, 0.5f);
            
            // Apply envelope
            float envValue = envelope.process(getSampleRate());
            sample *= envValue * currentVelocity;
            
            // Output to buffer
            for (int ch = 0; ch < outputBuffer.getNumChannels(); ++ch)
            {
                outputBuffer.addSample(ch, startSample + i, sample);
            }
        }
        
        if (!envelope.isActive())
        {
            clearCurrentNote();
            noteActive = false;
        }
    }
    
private:
    SerumWavetableOscillator oscillator;
    Sylenth1ADSR envelope; // Reuse ADSR from previous KB
    int currentNote = 60;
    float currentVelocity = 1.0f;
    bool noteActive = false;
};

// Complete Serum Synthesizer
class XferSerumSynth
{
public:
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        buffer.clear();
        
        // Render voices through JUCE synthesizer
        synthesiser.renderNextBlock(buffer, juce::MidiBuffer(), 0, buffer.getNumSamples());
        
        // Apply effects chain
        if (distortionEnabled)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                auto* data = buffer.getWritePointer(ch);
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    data[i] = distortion.process(data[i], 
                                                 SerumDistortion::SoftClip, 0.5f);
                }
            }
        }
        
        if (hyperEnabled)
        {
            hyper.process(buffer, hyperAmount, sampleRate);
        }
        
        // Master output
        buffer.applyGain(masterVolume);
    }
    
    void noteOn(int note, float velocity)
    {
        synthesiser.noteOn(1, note, velocity);
    }
    
    void noteOff(int note)
    {
        synthesiser.noteOff(1, note, 0.0f, true);
    }
    
private:
    juce::Synthesiser synthesiser;
    SerumDistortion distortion;
    SerumHyperEffect hyper;
    
    bool distortionEnabled = false;
    bool hyperEnabled = true;
    float hyperAmount = 0.5f;
    float masterVolume = 0.7f;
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
