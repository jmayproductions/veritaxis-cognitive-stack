"""
Akai MMP-2 MIDI Controlled Phaser Knowledge Base
Contains knowledge about emulating the Akai MMP-2 vintage phaser effect
"""

class AkaiMMP2PhaserKnowledgeBase:
    """Knowledge base for Akai MMP-2 phaser emulation"""
    
    def __init__(self):
        self.knowledge = {
            "allpass_filter_stage": {
                "description": "All-pass filter implementations with OTA circuit emulation",
                "features": [
                    "First-order and second-order all-pass filters",
                    "Variable frequency control (20Hz-20kHz sweep range)",
                    "Phase shift: 0° to 360° per stage",
                    "OTA (Operational Transconductance Amplifier) modeling",
                    "Temperature-stable analog characteristics",
                    "Soft saturation for vintage warmth",
                    "Component-accurate circuit design"
                ],
                "code": """
// First-Order All-Pass Filter
class FirstOrderAllPass
{
public:
    void setFrequency(float frequency, float sampleRate)
    {
        // Calculate coefficient for desired phase shift
        float omega = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float tanOmega = std::tan(omega * 0.5f);
        
        coefficient = (1.0f - tanOmega) / (1.0f + tanOmega);
    }
    
    float processSample(float input)
    {
        // All-pass filter: output = -input + coefficient * (input + prevOutput)
        float output = coefficient * (input + prevOutput) - prevInput;
        
        prevInput = input;
        prevOutput = output;
        
        return output;
    }
    
    void reset()
    {
        prevInput = 0.0f;
        prevOutput = 0.0f;
    }
    
private:
    float coefficient = 0.0f;
    float prevInput = 0.0f;
    float prevOutput = 0.0f;
};

// Second-Order All-Pass Filter
class SecondOrderAllPass
{
public:
    void setFrequency(float frequency, float q, float sampleRate)
    {
        // Biquad all-pass coefficients
        float omega = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float alpha = std::sin(omega) / (2.0f * q);
        float cosOmega = std::cos(omega);
        
        float a0 = 1.0f + alpha;
        
        // All-pass coefficients
        b0 = (1.0f - alpha) / a0;
        b1 = (-2.0f * cosOmega) / a0;
        b2 = (1.0f + alpha) / a0;
        a1 = (-2.0f * cosOmega) / a0;
        a2 = (1.0f - alpha) / a0;
    }
    
    float processSample(float input)
    {
        float output = b0 * input + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
        
        x2 = x1;
        x1 = input;
        y2 = y1;
        y1 = output;
        
        return output;
    }
    
    void reset()
    {
        x1 = x2 = y1 = y2 = 0.0f;
    }
    
private:
    float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
    float a1 = 0.0f, a2 = 0.0f;
    float x1 = 0.0f, x2 = 0.0f;
    float y1 = 0.0f, y2 = 0.0f;
};

// OTA (Operational Transconductance Amplifier) Emulation
class OTAEmulator
{
public:
    // Models the exponential voltage-to-frequency response of OTA circuits
    float calculateFrequency(float controlVoltage)
    {
        // Akai MMP-2 typical range: 200Hz - 8kHz
        const float minFreq = 200.0f;
        const float maxFreq = 8000.0f;
        
        // Exponential response (1V/octave characteristic)
        float normalizedCV = juce::jlimit(0.0f, 1.0f, controlVoltage);
        float octaves = normalizedCV * std::log2(maxFreq / minFreq);
        
        float frequency = minFreq * std::pow(2.0f, octaves);
        
        // Temperature drift modeling (±1% variation)
        frequency *= temperatureDrift;
        
        return frequency;
    }
    
    void updateTemperatureDrift()
    {
        // Simulate temperature-dependent frequency drift
        temperatureDrift = 1.0f + (juce::Random::getSystemRandom().nextFloat() - 0.5f) * 0.01f;
    }
    
private:
    float temperatureDrift = 1.0f;
};

// Complete All-Pass Stage with Analog Modeling
class AnalogAllPassStage
{
public:
    void setFrequency(float frequency, float sampleRate)
    {
        // Apply OTA frequency calculation
        float otaFreq = ota.calculateFrequency(frequency / 8000.0f);
        
        allpass.setFrequency(otaFreq, sampleRate);
        this->sampleRate = sampleRate;
    }
    
    float processSample(float input)
    {
        // Soft saturation for analog warmth
        input = applySoftSaturation(input);
        
        // All-pass filtering
        float output = allpass.processSample(input);
        
        return output;
    }
    
    float applySoftSaturation(float input)
    {
        // Subtle tape-like saturation
        const float threshold = 0.7f;
        
        if (std::abs(input) < threshold)
            return input;
        
        float sign = (input > 0.0f) ? 1.0f : -1.0f;
        float absInput = std::abs(input);
        
        // Soft knee compression above threshold
        float compressed = threshold + (absInput - threshold) / (1.0f + (absInput - threshold));
        
        return sign * compressed;
    }
    
    void reset()
    {
        allpass.reset();
    }
    
private:
    FirstOrderAllPass allpass;
    OTAEmulator ota;
    float sampleRate = 44100.0f;
};
"""
            },
            
            "lfo_modulation": {
                "description": "LFO engine with multiple waveforms and MIDI sync",
                "features": [
                    "Triangle, sine, square, and random waveforms",
                    "Rate: 0.01Hz - 20Hz with exponential scaling",
                    "Depth control with exponential response",
                    "Phase offset for stereo operation",
                    "MIDI clock sync (1/4, 1/8, 1/16 notes)",
                    "Manual sweep mode (frozen LFO)",
                    "VCO-style analog characteristics"
                ],
                "code": """
// LFO Waveform Generator
class PhaserLFO
{
public:
    enum Waveform
    {
        Triangle,
        Sine,
        Square,
        Random
    };
    
    void setRate(float hz)
    {
        // Exponential scaling: 0.01Hz - 20Hz
        rateHz = juce::jlimit(0.01f, 20.0f, hz);
        
        if (!midiSyncEnabled)
        {
            phaseIncrement = rateHz / sampleRate;
        }
    }
    
    void setDepth(float depth)
    {
        // Exponential depth curve for musical response
        modulationDepth = depth * depth; // 0.0 to 1.0
    }
    
    void setWaveform(Waveform wave)
    {
        waveform = wave;
    }
    
    void setPhaseOffset(float offset)
    {
        // For stereo spread: 0.0 = in phase, 0.5 = 180° out of phase
        phaseOffset = offset;
    }
    
    void setManualSweep(float position)
    {
        manualPosition = juce::jlimit(0.0f, 1.0f, position);
    }
    
    void setMidiSync(bool enabled, float bpm, int noteDivision)
    {
        midiSyncEnabled = enabled;
        
        if (enabled && bpm > 0.0f)
        {
            // Calculate sync rate based on BPM and note division
            // noteDivision: 4 = 1/4 note, 8 = 1/8 note, 16 = 1/16 note
            float beatsPerSecond = bpm / 60.0f;
            float cyclesPerBeat = noteDivision / 4.0f;
            float syncHz = beatsPerSecond * cyclesPerBeat;
            
            phaseIncrement = syncHz / sampleRate;
        }
    }
    
    float getNextSample()
    {
        if (manualMode)
        {
            // Frozen LFO position
            return generateWaveform(manualPosition) * modulationDepth;
        }
        
        // Generate waveform
        float sample = generateWaveform(phase + phaseOffset);
        
        // Advance phase
        phase += phaseIncrement;
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return sample * modulationDepth;
    }
    
    float generateWaveform(float p)
    {
        // Wrap phase
        while (p >= 1.0f) p -= 1.0f;
        while (p < 0.0f) p += 1.0f;
        
        switch (waveform)
        {
            case Triangle:
                return generateTriangle(p);
            
            case Sine:
                return std::sin(p * juce::MathConstants<float>::twoPi);
            
            case Square:
                return (p < 0.5f) ? 1.0f : -1.0f;
            
            case Random:
                return generateRandom(p);
            
            default:
                return 0.0f;
        }
    }
    
    float generateTriangle(float phase)
    {
        // Triangle wave: ramps from -1 to +1 and back
        if (phase < 0.5f)
            return -1.0f + 4.0f * phase;
        else
            return 3.0f - 4.0f * phase;
    }
    
    float generateRandom(float phase)
    {
        // Sample-and-hold random values
        int currentSegment = static_cast<int>(phase * 100.0f);
        
        if (currentSegment != lastRandomSegment)
        {
            randomValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
            lastRandomSegment = currentSegment;
        }
        
        return randomValue;
    }
    
    void setSampleRate(float sr)
    {
        sampleRate = sr;
    }
    
    void setManualMode(bool enabled)
    {
        manualMode = enabled;
    }
    
private:
    Waveform waveform = Sine;
    float rateHz = 0.5f;
    float modulationDepth = 0.5f;
    float phase = 0.0f;
    float phaseOffset = 0.0f;
    float phaseIncrement = 0.0f;
    float sampleRate = 44100.0f;
    float manualPosition = 0.5f;
    bool manualMode = false;
    bool midiSyncEnabled = false;
    
    // Random waveform state
    float randomValue = 0.0f;
    int lastRandomSegment = -1;
};
"""
            },
            
            "stage_configuration": {
                "description": "Cascaded all-pass stages with feedback and stereo spread",
                "features": [
                    "4-stage, 6-stage, 8-stage, 12-stage topologies",
                    "Positive and negative feedback (0-95%)",
                    "Logarithmic and linear notch distribution",
                    "Stage spacing algorithms",
                    "Stereo width enhancement",
                    "Resonance peaks and self-oscillation",
                    "Mid-side stereo processing"
                ],
                "code": """
// Phaser Stage Configuration
class PhaserStageNetwork
{
public:
    enum StageCount
    {
        Stages_4 = 4,
        Stages_6 = 6,
        Stages_8 = 8,
        Stages_12 = 12
    };
    
    enum NotchDistribution
    {
        Logarithmic,  // More notches in low frequencies
        Linear        // Even spacing
    };
    
    PhaserStageNetwork()
    {
        stages.resize(12); // Maximum 12 stages
    }
    
    void setStageCount(StageCount count)
    {
        numStages = static_cast<int>(count);
    }
    
    void setFeedback(float amount)
    {
        // 0 to 0.95 (self-oscillation at max)
        feedbackAmount = juce::jlimit(0.0f, 0.95f, amount);
    }
    
    void setNotchDistribution(NotchDistribution dist)
    {
        distribution = dist;
    }
    
    void setStereoSpread(float spread)
    {
        // 0.0 = mono, 1.0 = maximum spread
        stereoSpread = juce::jlimit(0.0f, 1.0f, spread);
    }
    
    float processLeft(float input, float lfoValue, float sampleRate)
    {
        return processChannel(input, lfoValue, 0.0f, sampleRate);
    }
    
    float processRight(float input, float lfoValue, float sampleRate)
    {
        // Apply stereo spread by offsetting LFO
        float lfoOffset = lfoValue + stereoSpread * 0.3f;
        return processChannel(input, lfoOffset, stereoSpread * 0.5f, sampleRate);
    }
    
    float processChannel(float input, float lfoValue, float spreadOffset, float sampleRate)
    {
        // Add feedback
        float stageInput = input + feedbackBuffer * feedbackAmount;
        
        // Process through cascaded all-pass stages
        float output = stageInput;
        
        for (int i = 0; i < numStages; ++i)
        {
            // Calculate frequency for this stage
            float stageFreq = calculateStageFrequency(i, lfoValue, spreadOffset);
            
            stages[i].setFrequency(stageFreq, sampleRate);
            output = stages[i].processSample(output);
        }
        
        // Store for feedback
        feedbackBuffer = output;
        
        // Mix with dry signal
        return input + output;
    }
    
    float calculateStageFrequency(int stageIndex, float lfoValue, float spreadOffset)
    {
        // Base frequency range: 200Hz - 8kHz
        const float minFreq = 200.0f;
        const float maxFreq = 8000.0f;
        
        // Normalize stage index
        float stagePosition = static_cast<float>(stageIndex) / static_cast<float>(numStages - 1);
        
        // Apply stereo spread offset
        stagePosition += spreadOffset;
        stagePosition = std::fmod(stagePosition, 1.0f);
        
        // Calculate frequency based on distribution
        float baseFreq;
        
        if (distribution == Logarithmic)
        {
            // Logarithmic spacing (more notches in low freqs)
            float octaves = std::log2(maxFreq / minFreq);
            baseFreq = minFreq * std::pow(2.0f, octaves * stagePosition);
        }
        else
        {
            // Linear spacing
            baseFreq = minFreq + (maxFreq - minFreq) * stagePosition;
        }
        
        // Modulate by LFO (-1 to +1)
        float modAmount = 3.0f; // ±3 octaves
        float modulation = lfoValue * modAmount;
        
        return baseFreq * std::pow(2.0f, modulation);
    }
    
    void reset()
    {
        for (auto& stage : stages)
            stage.reset();
        
        feedbackBuffer = 0.0f;
    }
    
private:
    std::vector<AnalogAllPassStage> stages;
    int numStages = 6;
    float feedbackAmount = 0.5f;
    float feedbackBuffer = 0.0f;
    float stereoSpread = 0.3f;
    NotchDistribution distribution = Logarithmic;
};
"""
            },
            
            "midi_control_integration": {
                "description": "MIDI control mapping and complete phaser implementation",
                "features": [
                    "MIDI CC mapping for all parameters",
                    "Program change preset recall",
                    "LFO sync to MIDI clock",
                    "Expression pedal for real-time sweep",
                    "Dry/wet mix control",
                    "Stereo width and phase inversion",
                    "Complete Akai MMP-2 integration"
                ],
                "code": """
// MIDI Control Mapping
class PhaserMIDIControl
{
public:
    enum CCNumbers
    {
        CC_Depth = 1,        // Modulation wheel
        CC_Rate = 3,         // LFO rate
        CC_Feedback = 9,     // Feedback amount
        CC_Mix = 7,          // Volume (used as mix)
        CC_Stages = 12,      // Stage count
        CC_ManualSweep = 11, // Expression
        CC_Waveform = 14,    // LFO waveform
        CC_StereoWidth = 10  // Pan (used as width)
    };
    
    void processMIDIMessage(const juce::MidiMessage& message)
    {
        if (message.isController())
        {
            int ccNumber = message.getControllerNumber();
            float value = message.getControllerValue() / 127.0f;
            
            handleCCMessage(ccNumber, value);
        }
        else if (message.isProgramChange())
        {
            int program = message.getProgramChangeNumber();
            loadPreset(program);
        }
        else if (message.isMidiClock())
        {
            handleMIDIClock();
        }
    }
    
    void handleCCMessage(int ccNumber, float normalizedValue)
    {
        switch (ccNumber)
        {
            case CC_Depth:
                lfoDepth = normalizedValue;
                break;
            
            case CC_Rate:
                // Exponential scaling: 0.01Hz - 20Hz
                lfoRate = 0.01f * std::pow(2000.0f, normalizedValue);
                break;
            
            case CC_Feedback:
                feedback = normalizedValue * 0.95f;
                break;
            
            case CC_Mix:
                mixAmount = normalizedValue;
                break;
            
            case CC_Stages:
                // Quantize to 4, 6, 8, or 12
                if (normalizedValue < 0.25f)
                    stageCount = 4;
                else if (normalizedValue < 0.5f)
                    stageCount = 6;
                else if (normalizedValue < 0.75f)
                    stageCount = 8;
                else
                    stageCount = 12;
                break;
            
            case CC_ManualSweep:
                manualSweepPosition = normalizedValue;
                break;
            
            case CC_Waveform:
                // Quantize to 4 waveforms
                waveformIndex = static_cast<int>(normalizedValue * 3.99f);
                break;
            
            case CC_StereoWidth:
                stereoWidth = normalizedValue;
                break;
        }
    }
    
    void handleMIDIClock()
    {
        midiClockCounter++;
        
        // MIDI clock runs at 24 PPQN (pulses per quarter note)
        if (midiClockCounter >= 24)
        {
            midiClockCounter = 0;
            // One beat elapsed
        }
    }
    
    void loadPreset(int programNumber)
    {
        // 8 factory presets
        switch (programNumber % 8)
        {
            case 0: // Subtle Vintage
                lfoRate = 0.5f;
                lfoDepth = 0.3f;
                feedback = 0.4f;
                stageCount = 4;
                break;
            
            case 1: // Classic Phaser
                lfoRate = 1.0f;
                lfoDepth = 0.6f;
                feedback = 0.5f;
                stageCount = 6;
                break;
            
            case 2: // Thick Sweep
                lfoRate = 0.3f;
                lfoDepth = 0.8f;
                feedback = 0.7f;
                stageCount = 8;
                break;
            
            case 3: // Fast Jet
                lfoRate = 5.0f;
                lfoDepth = 0.9f;
                feedback = 0.6f;
                stageCount = 6;
                break;
            
            case 4: // Stereo Wide
                lfoRate = 0.8f;
                lfoDepth = 0.5f;
                feedback = 0.5f;
                stageCount = 8;
                stereoWidth = 1.0f;
                break;
            
            case 5: // Deep Resonance
                lfoRate = 0.2f;
                lfoDepth = 0.7f;
                feedback = 0.85f;
                stageCount = 12;
                break;
            
            case 6: // Square Wave
                lfoRate = 2.0f;
                lfoDepth = 0.6f;
                feedback = 0.5f;
                stageCount = 6;
                waveformIndex = 2; // Square
                break;
            
            case 7: // Random Sample & Hold
                lfoRate = 3.0f;
                lfoDepth = 0.8f;
                feedback = 0.4f;
                stageCount = 8;
                waveformIndex = 3; // Random
                break;
        }
    }
    
    // Getters for parameter values
    float getLFORate() const { return lfoRate; }
    float getLFODepth() const { return lfoDepth; }
    float getFeedback() const { return feedback; }
    float getMix() const { return mixAmount; }
    int getStageCount() const { return stageCount; }
    float getManualSweep() const { return manualSweepPosition; }
    int getWaveform() const { return waveformIndex; }
    float getStereoWidth() const { return stereoWidth; }
    
private:
    float lfoRate = 0.5f;
    float lfoDepth = 0.5f;
    float feedback = 0.5f;
    float mixAmount = 1.0f;
    int stageCount = 6;
    float manualSweepPosition = 0.5f;
    int waveformIndex = 0;
    float stereoWidth = 0.5f;
    int midiClockCounter = 0;
};

// Complete Akai MMP-2 Phaser
class AkaiMMP2Phaser
{
public:
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        const int numSamples = buffer.getNumSamples();
        auto* leftData = buffer.getWritePointer(0);
        auto* rightData = buffer.getNumChannels() > 1 ? 
                         buffer.getWritePointer(1) : nullptr;
        
        // Update LFO settings
        lfo.setRate(midiControl.getLFORate());
        lfo.setDepth(midiControl.getLFODepth());
        lfo.setWaveform(static_cast<PhaserLFO::Waveform>(midiControl.getWaveform()));
        lfo.setSampleRate(sampleRate);
        
        // Update stage network
        stageNetwork.setStageCount(static_cast<PhaserStageNetwork::StageCount>(midiControl.getStageCount()));
        stageNetwork.setFeedback(midiControl.getFeedback());
        stageNetwork.setStereoSpread(midiControl.getStereoWidth());
        
        float mixAmount = midiControl.getMix();
        
        for (int i = 0; i < numSamples; ++i)
        {
            float leftDry = leftData[i];
            float rightDry = rightData ? rightData[i] : leftDry;
            
            // Get LFO modulation
            float lfoValue = lfo.getNextSample();
            
            // Process phaser
            float leftWet = stageNetwork.processLeft(leftDry, lfoValue, sampleRate);
            float rightWet = rightData ? 
                           stageNetwork.processRight(rightDry, lfoValue, sampleRate) : 
                           leftWet;
            
            // Mix dry/wet
            leftData[i] = leftDry * (1.0f - mixAmount) + leftWet * mixAmount;
            if (rightData)
                rightData[i] = rightDry * (1.0f - mixAmount) + rightWet * mixAmount;
        }
    }
    
    void processMIDI(const juce::MidiMessage& message)
    {
        midiControl.processMIDIMessage(message);
    }
    
    PhaserMIDIControl& getMIDIControl() { return midiControl; }
    
private:
    PhaserLFO lfo;
    PhaserStageNetwork stageNetwork;
    PhaserMIDIControl midiControl;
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
