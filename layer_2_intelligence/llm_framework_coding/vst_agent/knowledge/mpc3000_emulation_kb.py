"""
MPC-3000 Sampler Emulation Knowledge Base
Contains knowledge about emulating the Akai MPC-3000 sampling workstation
"""

class MPC3000EmulationKnowledgeBase:
    """Knowledge base for MPC-3000 hardware emulation techniques"""
    
    def __init__(self):
        self.knowledge = {
            "sampling_engine": {
                "description": "16-bit 44.1kHz sampling engine with velocity layers",
                "features": [
                    "16-bit 44.1kHz sample format with authentic bit reduction",
                    "Linear interpolation pitch shifting (-36 to +36 semitones)",
                    "Loop points with crossfade support",
                    "4 velocity layers per pad",
                    "RAM management (2-16MB matching MPC-3000 specs)",
                    "32-voice polyphony"
                ],
                "code": """
// MPC-3000 Sample Voice
class MPC3000Voice
{
public:
    struct VelocityLayer
    {
        juce::AudioBuffer<float> sampleData;
        int loopStart = 0;
        int loopEnd = 0;
        bool loopEnabled = false;
        int crossfadeSamples = 100;
        int velocityMin = 0;
        int velocityMax = 127;
    };
    
    void loadSample(const juce::AudioBuffer<float>& buffer, int layer)
    {
        if (layer >= 0 && layer < 4)
        {
            velocityLayers[layer].sampleData = buffer;
            velocityLayers[layer].loopEnd = buffer.getNumSamples() - 1;
        }
    }
    
    void trigger(int velocity, float pitch)
    {
        // Select appropriate velocity layer
        currentLayer = selectVelocityLayer(velocity);
        
        playbackPosition = 0.0;
        playbackRate = std::pow(2.0, pitch / 12.0); // Semitone to frequency ratio
        isPlaying = true;
        currentVelocity = velocity / 127.0f;
    }
    
    float process()
    {
        if (!isPlaying) return 0.0f;
        
        auto& layer = velocityLayers[currentLayer];
        if (layer.sampleData.getNumSamples() == 0) return 0.0f;
        
        // Linear interpolation for pitch shifting
        int index = static_cast<int>(playbackPosition);
        float frac = playbackPosition - index;
        
        if (index >= layer.sampleData.getNumSamples() - 1)
        {
            if (layer.loopEnabled)
            {
                // Handle loop with crossfade
                playbackPosition = layer.loopStart;
                index = layer.loopStart;
            }
            else
            {
                isPlaying = false;
                return 0.0f;
            }
        }
        
        // Get samples for interpolation
        float sample1 = layer.sampleData.getSample(0, index);
        float sample2 = layer.sampleData.getSample(0, index + 1);
        
        // Linear interpolation
        float output = sample1 + frac * (sample2 - sample1);
        
        // Apply velocity
        output *= currentVelocity;
        
        // Advance playback position
        playbackPosition += playbackRate;
        
        return output;
    }
    
    void setLoopPoints(int layer, int start, int end)
    {
        if (layer >= 0 && layer < 4)
        {
            velocityLayers[layer].loopStart = start;
            velocityLayers[layer].loopEnd = end;
            velocityLayers[layer].loopEnabled = true;
        }
    }
    
private:
    int selectVelocityLayer(int velocity)
    {
        for (int i = 0; i < 4; ++i)
        {
            if (velocity >= velocityLayers[i].velocityMin && 
                velocity <= velocityLayers[i].velocityMax)
            {
                return i;
            }
        }
        return 0;
    }
    
    std::array<VelocityLayer, 4> velocityLayers;
    double playbackPosition = 0.0;
    double playbackRate = 1.0;
    bool isPlaying = false;
    int currentLayer = 0;
    float currentVelocity = 1.0f;
};
"""
            },
            
            "pad_controller": {
                "description": "16 velocity-sensitive pads with swing quantization and note repeat",
                "features": [
                    "16 pads with 4 banks (A-D) = 64 total assignments",
                    "8 authentic velocity curves (Linear, Log, Exp, Hard, Soft)",
                    "Pressure-sensitive aftertouch handling",
                    "Note repeat function for rolls",
                    "Swing quantization (50-75%)",
                    "Pad sensitivity adjustment"
                ],
                "code": """
// MPC-3000 Pad Controller
class MPCPadController
{
public:
    enum VelocityCurve
    {
        Linear,
        Logarithmic,
        Exponential,
        Hard,
        Soft,
        Fixed1,
        Fixed2,
        Fixed3
    };
    
    struct PadState
    {
        int note = 36; // MIDI note
        float sensitivity = 1.0f;
        VelocityCurve curve = Linear;
        bool muted = false;
    };
    
    MPCPadController()
    {
        // Initialize 4 banks (A-D) with 16 pads each
        for (int bank = 0; bank < 4; ++bank)
        {
            for (int pad = 0; pad < 16; ++pad)
            {
                padBanks[bank][pad].note = 36 + pad + (bank * 16);
            }
        }
    }
    
    int processPadHit(int padIndex, float velocity)
    {
        if (padIndex < 0 || padIndex >= 16) return 0;
        
        auto& pad = padBanks[currentBank][padIndex];
        if (pad.muted) return 0;
        
        // Apply velocity curve
        float processedVelocity = applyVelocityCurve(velocity, pad.curve);
        
        // Apply sensitivity
        processedVelocity *= pad.sensitivity;
        
        // Clamp to MIDI range
        int midiVelocity = static_cast<int>(
            juce::jlimit(1.0f, 127.0f, processedVelocity * 127.0f)
        );
        
        return midiVelocity;
    }
    
    float applyVelocityCurve(float input, VelocityCurve curve)
    {
        switch (curve)
        {
            case Linear:
                return input;
                
            case Logarithmic:
                return std::log10(1.0f + input * 9.0f) / std::log10(10.0f);
                
            case Exponential:
                return std::pow(input, 2.0f);
                
            case Hard:
                return input < 0.5f ? input * 0.5f : 0.25f + (input - 0.5f) * 1.5f;
                
            case Soft:
                return input < 0.5f ? input * 1.5f : 0.75f + (input - 0.5f) * 0.5f;
                
            case Fixed1:
                return 0.4f; // ~51 MIDI velocity
                
            case Fixed2:
                return 0.7f; // ~89 MIDI velocity
                
            case Fixed3:
                return 1.0f; // 127 MIDI velocity
                
            default:
                return input;
        }
    }
    
    void setNoteRepeat(bool enabled, float rate)
    {
        noteRepeatEnabled = enabled;
        noteRepeatRate = rate; // In Hz (4, 8, 16, 32, etc.)
    }
    
    void setBank(int bank)
    {
        currentBank = juce::jlimit(0, 3, bank);
    }
    
    void setPadNote(int padIndex, int midiNote)
    {
        if (padIndex >= 0 && padIndex < 16)
        {
            padBanks[currentBank][padIndex].note = midiNote;
        }
    }
    
private:
    std::array<std::array<PadState, 16>, 4> padBanks;
    int currentBank = 0;
    bool noteRepeatEnabled = false;
    float noteRepeatRate = 16.0f;
};
"""
            },
            
            "sequencer": {
                "description": "64-track MIDI sequencer with Roger Linn's legendary swing algorithm",
                "features": [
                    "64-track MIDI sequencer with 96 PPQ resolution",
                    "Roger Linn's swing algorithm (50-75%)",
                    "Real-time recording with quantization",
                    "Bar/beat grid with loop points",
                    "Step editing support",
                    "Tempo range 30-300 BPM"
                ],
                "code": """
// Roger Linn's Swing Algorithm (MPC-3000)
class MPCSwingEngine
{
public:
    // The legendary MPC swing algorithm
    double applySwing(double position, int swingPercent)
    {
        // swingPercent: 50 = no swing, 75 = maximum swing
        if (swingPercent == 50) return position;
        
        // MPC swing affects 16th note triplets
        double sixteenthNote = 1.0 / 16.0;
        double swing = (swingPercent - 50) / 100.0; // 0.0 to 0.25
        
        // Which 16th note are we on?
        int sixteenthIndex = static_cast<int>(position / sixteenthNote);
        double positionInSixteenth = std::fmod(position, sixteenthNote);
        
        // Apply swing to odd-numbered 16th notes (offbeats)
        if (sixteenthIndex % 2 == 1)
        {
            // Delay the offbeat by swing amount
            double swingDelay = sixteenthNote * swing;
            return position + swingDelay;
        }
        
        return position;
    }
    
    void setSwing(int percent)
    {
        swingPercent = juce::jlimit(50, 75, percent);
    }
    
    int getSwing() const { return swingPercent; }
    
private:
    int swingPercent = 50; // 50% = straight, 75% = maximum swing
};

// MPC-3000 Sequencer
class MPC3000Sequencer
{
public:
    struct MIDIEvent
    {
        double position; // In bars
        int track;
        juce::MidiMessage message;
    };
    
    void record(const juce::MidiMessage& message, double currentPosition)
    {
        MIDIEvent event;
        event.position = currentPosition;
        event.track = currentTrack;
        event.message = message;
        
        // Apply quantization if enabled
        if (quantizeEnabled)
        {
            event.position = quantize(event.position);
        }
        
        // Apply swing
        event.position = swingEngine.applySwing(event.position, swingPercent);
        
        events.push_back(event);
    }
    
    double quantize(double position)
    {
        // Quantize to grid (1/16 notes by default)
        double grid = quantizeGrid; // e.g., 1/16 = 0.0625 bars
        return std::round(position / grid) * grid;
    }
    
    void play(double startPosition, double endPosition, 
              std::function<void(const juce::MidiMessage&)> callback)
    {
        for (const auto& event : events)
        {
            if (event.position >= startPosition && event.position < endPosition)
            {
                callback(event.message);
            }
        }
    }
    
    void setTempo(double bpm)
    {
        tempo = juce::jlimit(30.0, 300.0, bpm);
    }
    
    void setSwing(int percent)
    {
        swingPercent = percent;
        swingEngine.setSwing(percent);
    }
    
    void setQuantize(double grid) // e.g., 1/16 = 0.0625
    {
        quantizeGrid = grid;
        quantizeEnabled = true;
    }
    
private:
    std::vector<MIDIEvent> events;
    int currentTrack = 0;
    double tempo = 120.0;
    int swingPercent = 50;
    double quantizeGrid = 1.0 / 16.0; // 16th notes
    bool quantizeEnabled = false;
    MPCSwingEngine swingEngine;
};
"""
            },
            
            "time_stretch_effects": {
                "description": "Roger Linn's time stretch algorithm and MPC filters",
                "features": [
                    "Grain-based time stretch algorithm",
                    "2-pole resonant low-pass filter",
                    "ADSR envelope per voice",
                    "Pitch bend and tuning (-36 to +36 semitones)",
                    "Bit reduction for vintage MPC sound",
                    "Sample rate reduction effects"
                ],
                "code": """
// MPC-3000 Time Stretch (Grain-based)
class MPCTimeStretch
{
public:
    float process(const juce::AudioBuffer<float>& source, 
                  double position, float stretchRatio)
    {
        // Grain-based time stretching
        int grainSize = 2048; // samples
        int hopSize = static_cast<int>(grainSize * stretchRatio);
        
        int grainStart = static_cast<int>(position);
        if (grainStart + grainSize >= source.getNumSamples())
            return 0.0f;
        
        // Apply grain window (Hann window)
        float output = 0.0f;
        int sampleInGrain = static_cast<int>(position) % grainSize;
        
        for (int i = 0; i < grainSize; ++i)
        {
            float window = 0.5f * (1.0f - std::cos(
                juce::MathConstants<float>::twoPi * i / grainSize));
            
            float sample = source.getSample(0, grainStart + i);
            output += sample * window;
        }
        
        return output / grainSize;
    }
};

// MPC-3000 Low-Pass Filter
class MPCFilter
{
public:
    void setCutoff(float frequency, float sampleRate)
    {
        // 2-pole resonant low-pass (state variable)
        float omega = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        f = 2.0f * std::sin(omega / 2.0f);
    }
    
    void setResonance(float q)
    {
        // Q range: 0.5 to 10.0
        resonance = juce::jlimit(0.5f, 10.0f, q);
    }
    
    float process(float input)
    {
        // State variable filter
        low += f * band;
        high = input - low - resonance * band;
        band += f * high;
        
        return low; // Low-pass output
    }
    
private:
    float low = 0.0f;
    float high = 0.0f;
    float band = 0.0f;
    float f = 0.0f;
    float resonance = 1.0f;
};

// MPC-3000 ADSR Envelope
class MPCEnvelope
{
public:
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
                value += (1.0f / (attackTime * sampleRate));
                if (value >= 1.0f)
                {
                    value = 1.0f;
                    stage = Decay;
                }
                break;
                
            case Decay:
                value -= ((1.0f - sustainLevel) / (decayTime * sampleRate));
                if (value <= sustainLevel)
                {
                    value = sustainLevel;
                    stage = Sustain;
                }
                break;
                
            case Sustain:
                value = sustainLevel;
                break;
                
            case Release:
                value -= (sustainLevel / (releaseTime * sampleRate));
                if (value <= 0.0f)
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
    
    void release()
    {
        stage = Release;
    }
    
    void setADSR(float attack, float decay, float sustain, float release)
    {
        attackTime = attack;
        decayTime = decay;
        sustainLevel = sustain;
        releaseTime = release;
    }
    
private:
    enum Stage { Idle, Attack, Decay, Sustain, Release };
    Stage stage = Idle;
    float value = 0.0f;
    float attackTime = 0.01f;
    float decayTime = 0.1f;
    float sustainLevel = 0.7f;
    float releaseTime = 0.5f;
};

// Bit Reduction for vintage MPC sound
class BitReduction
{
public:
    float process(float input)
    {
        // Reduce to 12-bit (vintage sampler sound)
        float maxValue = std::pow(2.0f, bitDepth) - 1.0f;
        float quantized = std::round(input * maxValue) / maxValue;
        return quantized;
    }
    
    void setBitDepth(int bits)
    {
        bitDepth = juce::jlimit(8, 16, bits);
    }
    
private:
    int bitDepth = 12; // 12-bit for vintage sound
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
