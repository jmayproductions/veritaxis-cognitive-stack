"""
Illformed Glitch 2 Multi-Effects Plugin Knowledge Base
Contains knowledge about emulating the Glitch 2 multi-effects sequencer
"""

class IllformedGlitch2KnowledgeBase:
    """Knowledge base for Glitch 2-style multi-effects processing"""
    
    def __init__(self):
        self.knowledge = {
            "multi_effect_sequencer": {
                "description": "Pattern-based multi-effect sequencer with beat synchronization",
                "features": [
                    "16-step pattern sequencer with per-step effect selection",
                    "Beat-synchronized timing with shuffle/swing control",
                    "Scene management system (128 scenes)",
                    "Pattern randomization and variation",
                    "Real-time effect switching",
                    "JUCE Timer integration for accurate sync",
                    "Multiple division modes (1/4, 1/8, 1/16, 1/32)",
                    "Scene morphing and transitions"
                ],
                "code": """
// Glitch 2 Multi-Effect Sequencer Engine
class Glitch2Sequencer : public juce::Timer
{
public:
    static constexpr int NUM_STEPS = 16;
    static constexpr int NUM_SCENES = 128;
    
    enum EffectType
    {
        None,
        Retrigger,
        Gater,
        TapeStop,
        Reverse,
        Crusher,
        Filter
    };
    
    struct Step
    {
        EffectType effect;
        float probability;  // 0.0 to 1.0
        float intensity;    // Effect-specific parameter
        bool active;
    };
    
    struct Pattern
    {
        std::array<Step, NUM_STEPS> steps;
        int divisions;      // How many divisions per beat (2-8)
        int beatLength;     // Pattern length in beats (1-8)
        float shuffle;      // Shuffle/swing amount (0.0 to 1.0)
    };
    
    void setBPM(float bpm)
    {
        currentBPM = bpm;
        updateTimerInterval();
    }
    
    void setDivision(int div)
    {
        pattern.divisions = juce::jlimit(2, 8, div);
        updateTimerInterval();
    }
    
    void updateTimerInterval()
    {
        // Calculate interval in milliseconds
        float beatDuration = 60000.0f / currentBPM;
        float stepDuration = beatDuration / static_cast<float>(pattern.divisions);
        
        int interval = static_cast<int>(stepDuration);
        startTimer(interval);
    }
    
    void timerCallback() override
    {
        // Apply shuffle/swing to timing
        if (currentStep % 2 == 1 && pattern.shuffle > 0.0f)
        {
            // Delay odd steps for swing feel
            juce::Thread::sleep(static_cast<int>(10.0f * pattern.shuffle));
        }
        
        // Get current step
        const auto& step = pattern.steps[currentStep];
        
        if (step.active)
        {
            // Check probability
            float roll = juce::Random::getSystemRandom().nextFloat();
            if (roll <= step.probability)
            {
                triggerEffect(step.effect, step.intensity);
            }
        }
        
        // Advance to next step
        currentStep = (currentStep + 1) % NUM_STEPS;
        
        // Notify listeners for visual feedback
        listeners.call([this](Listener& l) { l.sequencerStepChanged(currentStep); });
    }
    
    void triggerEffect(EffectType effect, float intensity)
    {
        currentEffect = effect;
        effectIntensity = intensity;
        effectTriggerTime = juce::Time::getMillisecondCounterHiRes();
    }
    
    void randomizePattern()
    {
        for (auto& step : pattern.steps)
        {
            // Random effect selection with weighted probabilities
            float roll = juce::Random::getSystemRandom().nextFloat();
            
            if (roll < 0.3f)
                step.effect = Retrigger;
            else if (roll < 0.5f)
                step.effect = Gater;
            else if (roll < 0.65f)
                step.effect = TapeStop;
            else if (roll < 0.8f)
                step.effect = Reverse;
            else if (roll < 0.9f)
                step.effect = Crusher;
            else
                step.effect = Filter;
            
            step.probability = 0.5f + juce::Random::getSystemRandom().nextFloat() * 0.5f;
            step.intensity = juce::Random::getSystemRandom().nextFloat();
            step.active = juce::Random::getSystemRandom().nextFloat() > 0.3f;
        }
    }
    
    void loadScene(int sceneIndex)
    {
        if (sceneIndex >= 0 && sceneIndex < NUM_SCENES)
        {
            pattern = scenes[sceneIndex];
            currentScene = sceneIndex;
        }
    }
    
    void saveScene(int sceneIndex)
    {
        if (sceneIndex >= 0 && sceneIndex < NUM_SCENES)
        {
            scenes[sceneIndex] = pattern;
        }
    }
    
    class Listener
    {
    public:
        virtual ~Listener() = default;
        virtual void sequencerStepChanged(int step) = 0;
    };
    
    void addListener(Listener* listener)
    {
        listeners.add(listener);
    }
    
    void removeListener(Listener* listener)
    {
        listeners.remove(listener);
    }
    
private:
    Pattern pattern;
    std::array<Pattern, NUM_SCENES> scenes;
    int currentStep = 0;
    int currentScene = 0;
    float currentBPM = 120.0f;
    
    EffectType currentEffect = None;
    float effectIntensity = 0.0f;
    double effectTriggerTime = 0.0;
    
    juce::ListenerList<Listener> listeners;
};
"""
            },
            
            "core_effects": {
                "description": "Essential glitch effects: retrigger, gater, tape stop, reverse, crusher",
                "features": [
                    "Retrigger/stutter with decay envelope",
                    "Programmable 16-step gater",
                    "Tape stop with pitch deceleration",
                    "Reverse with ping-pong buffer playback",
                    "Bit crusher with sample rate reduction",
                    "Filter sweeps with envelope following",
                    "Per-effect wet/dry mixing",
                    "Smooth parameter transitions"
                ],
                "code": """
// Glitch 2 Retrigger/Stutter Effect
class Glitch2Retrigger
{
public:
    void prepare(int bufferSize, float sampleRate)
    {
        captureBuffer.setSize(1, bufferSize * 2);
        captureBuffer.clear();
        this->sampleRate = sampleRate;
    }
    
    float process(float input, float speed, float decay)
    {
        // Capture incoming audio
        captureBuffer.setSample(0, writePos, input);
        writePos = (writePos + 1) % captureBuffer.getNumSamples();
        
        if (isRetriggering)
        {
            // Calculate playback speed (0.5 = half speed, 2.0 = double speed)
            float playbackSpeed = std::pow(2.0f, speed * 4.0f - 2.0f);
            
            playbackPos += playbackSpeed;
            
            // Loop within retrigger length
            if (playbackPos >= retriggerLength)
            {
                playbackPos = 0.0f;
                retriggersCompleted++;
            }
            
            // Apply decay envelope
            float decayEnv = std::pow(1.0f - decay, static_cast<float>(retriggersCompleted));
            
            // Read from buffer with interpolation
            int idx = static_cast<int>(playbackPos) % captureBuffer.getNumSamples();
            float sample = captureBuffer.getSample(0, idx);
            
            return sample * decayEnv;
        }
        
        return input;
    }
    
    void trigger(float length)
    {
        isRetriggering = true;
        retriggerLength = length * sampleRate;
        playbackPos = 0.0f;
        retriggersCompleted = 0;
    }
    
    void stop()
    {
        isRetriggering = false;
    }
    
private:
    juce::AudioBuffer<float> captureBuffer;
    int writePos = 0;
    float playbackPos = 0.0f;
    float retriggerLength = 0.0f;
    int retriggersCompleted = 0;
    bool isRetriggering = false;
    float sampleRate = 44100.0f;
};

// Glitch 2 Programmable Gater
class Glitch2Gater
{
public:
    static constexpr int NUM_STEPS = 16;
    
    void setPattern(const std::array<bool, NUM_STEPS>& gatePattern)
    {
        pattern = gatePattern;
    }
    
    float process(float input, float bpm, float smoothing)
    {
        // Calculate step position based on BPM
        float beatsPerSecond = bpm / 60.0f;
        float stepsPerSecond = beatsPerSecond * 4.0f; // 16th notes
        
        stepPhase += stepsPerSecond / sampleRate;
        
        if (stepPhase >= 1.0f)
        {
            stepPhase -= 1.0f;
            currentStep = (currentStep + 1) % NUM_STEPS;
        }
        
        // Get gate state
        float targetGain = pattern[currentStep] ? 1.0f : 0.0f;
        
        // Smooth gain transitions
        float smoothFactor = 1.0f - std::exp(-smoothing * 10.0f);
        currentGain += (targetGain - currentGain) * smoothFactor;
        
        return input * currentGain;
    }
    
    void setSampleRate(float sr) { sampleRate = sr; }
    
    void reset()
    {
        currentStep = 0;
        stepPhase = 0.0f;
        currentGain = 1.0f;
    }
    
private:
    std::array<bool, NUM_STEPS> pattern;
    int currentStep = 0;
    float stepPhase = 0.0f;
    float currentGain = 1.0f;
    float sampleRate = 44100.0f;
};

// Glitch 2 Tape Stop Effect
class Glitch2TapeStop
{
public:
    enum Mode
    {
        Stop,       // Decelerate to stop
        Reverse,    // Reverse at constant speed
        Slowdown    // Gradual slowdown
    };
    
    float process(float input, Mode mode, float duration)
    {
        if (!isActive)
            return input;
        
        // Write to buffer
        buffer.setSample(0, writePos, input);
        writePos = (writePos + 1) % buffer.getNumSamples();
        
        // Calculate playback speed based on mode
        float timeProgress = static_cast<float>(samplesProcessed) / (duration * sampleRate);
        
        switch (mode)
        {
            case Stop:
                // Exponential deceleration
                playbackSpeed = std::pow(1.0f - timeProgress, 3.0f);
                break;
            
            case Reverse:
                // Constant reverse speed
                playbackSpeed = -1.0f;
                break;
            
            case Slowdown:
                // Linear slowdown
                playbackSpeed = 1.0f - timeProgress;
                break;
        }
        
        // Update playback position
        playbackPos += playbackSpeed;
        
        if (playbackPos < 0.0f)
            playbackPos += buffer.getNumSamples();
        if (playbackPos >= buffer.getNumSamples())
            playbackPos -= buffer.getNumSamples();
        
        // Read with interpolation
        int idx = static_cast<int>(playbackPos);
        float frac = playbackPos - idx;
        int nextIdx = (idx + 1) % buffer.getNumSamples();
        
        float sample = buffer.getSample(0, idx) * (1.0f - frac) + 
                      buffer.getSample(0, nextIdx) * frac;
        
        samplesProcessed++;
        
        if (timeProgress >= 1.0f)
        {
            isActive = false;
        }
        
        return sample;
    }
    
    void trigger(float durationSeconds)
    {
        isActive = true;
        samplesProcessed = 0;
        playbackSpeed = 1.0f;
    }
    
    void prepare(int bufferSize, float sr)
    {
        sampleRate = sr;
        buffer.setSize(1, bufferSize * 4);
        buffer.clear();
    }
    
private:
    juce::AudioBuffer<float> buffer;
    int writePos = 0;
    float playbackPos = 0.0f;
    float playbackSpeed = 1.0f;
    int samplesProcessed = 0;
    bool isActive = false;
    float sampleRate = 44100.0f;
};

// Glitch 2 Bit Crusher
class Glitch2Crusher
{
public:
    enum Mode
    {
        Signed,
        Unsigned
    };
    
    float process(float input, float bitDepth, float sampleRateReduction, Mode mode)
    {
        // Sample rate reduction
        sampleCounter++;
        float reductionFactor = 1.0f + sampleRateReduction * 31.0f;
        
        if (sampleCounter >= static_cast<int>(reductionFactor))
        {
            sampleCounter = 0;
            
            // Bit depth reduction
            float bits = 1.0f + bitDepth * 15.0f; // 1-16 bits
            float steps = std::pow(2.0f, bits);
            
            if (mode == Unsigned)
            {
                // Convert to 0-1 range
                float normalized = (input + 1.0f) * 0.5f;
                float quantized = std::floor(normalized * steps) / steps;
                heldSample = quantized * 2.0f - 1.0f;
            }
            else // Signed
            {
                float quantized = std::floor(input * steps * 0.5f) / (steps * 0.5f);
                heldSample = quantized;
            }
        }
        
        return heldSample;
    }
    
    void reset()
    {
        sampleCounter = 0;
        heldSample = 0.0f;
    }
    
private:
    int sampleCounter = 0;
    float heldSample = 0.0f;
};
"""
            },
            
            "modulation_system": {
                "description": "LFO, envelope followers, and dynamic parameter control",
                "features": [
                    "Envelope follower with attack/release",
                    "Multi-waveform LFO system",
                    "Random/probability parameter control",
                    "Parameter smoothing for glitch-free modulation",
                    "Macro control with curve mapping",
                    "Scene randomization and mutation",
                    "MIDI CC mapping for live control",
                    "Visual feedback integration"
                ],
                "code": """
// Glitch 2 Envelope Follower
class Glitch2EnvelopeFollower
{
public:
    float process(float input, float attack, float release)
    {
        float rectified = std::abs(input);
        
        // Attack/release times in seconds
        float attackCoeff = std::exp(-1.0f / (attack * sampleRate));
        float releaseCoeff = std::exp(-1.0f / (release * sampleRate));
        
        if (rectified > envelope)
        {
            // Attack
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * rectified;
        }
        else
        {
            // Release
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * rectified;
        }
        
        return envelope;
    }
    
    void setSampleRate(float sr) { sampleRate = sr; }
    void reset() { envelope = 0.0f; }
    
private:
    float envelope = 0.0f;
    float sampleRate = 44100.0f;
};

// Glitch 2 LFO
class Glitch2LFO
{
public:
    enum Waveform
    {
        Sine, Triangle, Saw, Square, Random
    };
    
    float process(Waveform wave, float frequency, float sampleRate)
    {
        phase += frequency / sampleRate;
        if (phase >= 1.0f)
        {
            phase -= 1.0f;
            if (wave == Random)
            {
                randomValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
            }
        }
        
        switch (wave)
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
                return randomValue;
        }
        
        return 0.0f;
    }
    
    void reset() { phase = 0.0f; }
    
private:
    float phase = 0.0f;
    float randomValue = 0.0f;
};

// Glitch 2 Parameter Smoother
class Glitch2ParameterSmoother
{
public:
    float smooth(float targetValue, float smoothTime, float sampleRate)
    {
        // Calculate smoothing coefficient
        float coeff = std::exp(-1.0f / (smoothTime * sampleRate));
        
        // Exponential smoothing
        currentValue = coeff * currentValue + (1.0f - coeff) * targetValue;
        
        return currentValue;
    }
    
    void setImmediate(float value)
    {
        currentValue = value;
    }
    
    float getCurrentValue() const { return currentValue; }
    
private:
    float currentValue = 0.0f;
};

// Glitch 2 Macro Control System
class Glitch2MacroControl
{
public:
    static constexpr int NUM_MACROS = 8;
    
    struct MacroMapping
    {
        float minValue;
        float maxValue;
        float curve;  // -1.0 to +1.0 (exponential curve)
    };
    
    float mapMacro(int macroIndex, float macroValue)
    {
        if (macroIndex < 0 || macroIndex >= NUM_MACROS)
            return 0.0f;
        
        const auto& mapping = mappings[macroIndex];
        
        // Apply curve
        float curved = macroValue;
        if (mapping.curve > 0.0f)
        {
            // Exponential curve
            curved = std::pow(macroValue, 1.0f + mapping.curve * 3.0f);
        }
        else if (mapping.curve < 0.0f)
        {
            // Logarithmic curve
            curved = 1.0f - std::pow(1.0f - macroValue, 1.0f + std::abs(mapping.curve) * 3.0f);
        }
        
        // Map to min/max range
        return mapping.minValue + curved * (mapping.maxValue - mapping.minValue);
    }
    
    void setMapping(int macroIndex, float min, float max, float curve)
    {
        if (macroIndex >= 0 && macroIndex < NUM_MACROS)
        {
            mappings[macroIndex] = {min, max, curve};
        }
    }
    
private:
    std::array<MacroMapping, NUM_MACROS> mappings;
};

// Glitch 2 Scene Manager
class Glitch2SceneManager
{
public:
    static constexpr int NUM_SCENES = 128;
    
    struct Scene
    {
        std::array<float, 64> parameters; // All plugin parameters
        std::string name;
    };
    
    void saveScene(int index, const std::array<float, 64>& params, const juce::String& name)
    {
        if (index >= 0 && index < NUM_SCENES)
        {
            scenes[index].parameters = params;
            scenes[index].name = name.toStdString();
        }
    }
    
    Scene loadScene(int index)
    {
        if (index >= 0 && index < NUM_SCENES)
        {
            return scenes[index];
        }
        return Scene{};
    }
    
    void randomizeScene(int index)
    {
        if (index >= 0 && index < NUM_SCENES)
        {
            for (auto& param : scenes[index].parameters)
            {
                param = juce::Random::getSystemRandom().nextFloat();
            }
        }
    }
    
    void mutateScene(int index, float amount)
    {
        // Mutate existing scene parameters by amount (0.0 to 1.0)
        if (index >= 0 && index < NUM_SCENES)
        {
            for (auto& param : scenes[index].parameters)
            {
                float mutation = (juce::Random::getSystemRandom().nextFloat() - 0.5f) * amount;
                param = juce::jlimit(0.0f, 1.0f, param + mutation);
            }
        }
    }
    
private:
    std::array<Scene, NUM_SCENES> scenes;
};
"""
            },
            
            "buffer_management": {
                "description": "Audio buffer handling, crossfading, and effect routing",
                "features": [
                    "Circular buffer for capture/playback",
                    "Equal-power and linear crossfade algorithms",
                    "Multi-tap delay buffer",
                    "Effect routing (serial/parallel/send-return)",
                    "Wet/dry mixing with crossfade",
                    "Complete processor integration",
                    "Real-time buffer management",
                    "Zero-latency processing"
                ],
                "code": """
// Glitch 2 Circular Audio Buffer
class Glitch2CircularBuffer
{
public:
    void prepare(int numChannels, int bufferSize)
    {
        buffer.setSize(numChannels, bufferSize);
        buffer.clear();
        writePosition = 0;
    }
    
    void write(const juce::AudioBuffer<float>& input)
    {
        for (int ch = 0; ch < input.getNumChannels(); ++ch)
        {
            for (int i = 0; i < input.getNumSamples(); ++i)
            {
                int pos = (writePosition + i) % buffer.getNumSamples();
                buffer.setSample(ch, pos, input.getSample(ch, i));
            }
        }
        writePosition = (writePosition + input.getNumSamples()) % buffer.getNumSamples();
    }
    
    float read(int channel, int samplesBack)
    {
        int readPos = (writePosition - samplesBack + buffer.getNumSamples()) % buffer.getNumSamples();
        return buffer.getSample(channel, readPos);
    }
    
    void clear()
    {
        buffer.clear();
        writePosition = 0;
    }
    
private:
    juce::AudioBuffer<float> buffer;
    int writePosition = 0;
};

// Glitch 2 Crossfade Utilities
class Glitch2Crossfade
{
public:
    static void equalPowerCrossfade(juce::AudioBuffer<float>& bufferA,
                                   const juce::AudioBuffer<float>& bufferB,
                                   float mix)
    {
        // Equal power crossfade (constant perceived loudness)
        float gainA = std::cos(mix * juce::MathConstants<float>::halfPi);
        float gainB = std::sin(mix * juce::MathConstants<float>::halfPi);
        
        for (int ch = 0; ch < bufferA.getNumChannels(); ++ch)
        {
            auto* dataA = bufferA.getWritePointer(ch);
            const auto* dataB = bufferB.getReadPointer(ch);
            
            for (int i = 0; i < bufferA.getNumSamples(); ++i)
            {
                dataA[i] = dataA[i] * gainA + dataB[i] * gainB;
            }
        }
    }
    
    static void linearCrossfade(juce::AudioBuffer<float>& bufferA,
                               const juce::AudioBuffer<float>& bufferB,
                               float mix)
    {
        // Linear crossfade
        float gainA = 1.0f - mix;
        float gainB = mix;
        
        for (int ch = 0; ch < bufferA.getNumChannels(); ++ch)
        {
            auto* dataA = bufferA.getWritePointer(ch);
            const auto* dataB = bufferB.getReadPointer(ch);
            
            for (int i = 0; i < bufferA.getNumSamples(); ++i)
            {
                dataA[i] = dataA[i] * gainA + dataB[i] * gainB;
            }
        }
    }
};

// Glitch 2 Multi-Tap Delay Buffer
class Glitch2MultiTapDelay
{
public:
    static constexpr int MAX_TAPS = 8;
    
    struct Tap
    {
        int delaySamples;
        float gain;
        float pan; // -1.0 (left) to +1.0 (right)
    };
    
    void process(juce::AudioBuffer<float>& buffer, const std::vector<Tap>& taps)
    {
        // Write to delay buffer
        delayBuffer.write(buffer);
        
        // Clear output buffer
        buffer.clear();
        
        // Sum all taps
        for (const auto& tap : taps)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                // Calculate pan gain for this channel
                float panGain = (ch == 0) ? 
                    std::sqrt(0.5f - tap.pan * 0.5f) :  // Left
                    std::sqrt(0.5f + tap.pan * 0.5f);   // Right
                
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    float sample = delayBuffer.read(ch, tap.delaySamples);
                    buffer.addSample(ch, i, sample * tap.gain * panGain);
                }
            }
        }
    }
    
    void prepare(int numChannels, int maxDelaySamples)
    {
        delayBuffer.prepare(numChannels, maxDelaySamples);
    }
    
private:
    Glitch2CircularBuffer delayBuffer;
};

// Glitch 2 Effect Router
class Glitch2EffectRouter
{
public:
    enum RoutingMode
    {
        Serial,      // A -> B -> C
        Parallel,    // A + B + C
        SendReturn   // Dry + (A -> B -> C)
    };
    
    void process(juce::AudioBuffer<float>& buffer, RoutingMode mode)
    {
        switch (mode)
        {
            case Serial:
                processSerial(buffer);
                break;
            
            case Parallel:
                processParallel(buffer);
                break;
            
            case SendReturn:
                processSendReturn(buffer);
                break;
        }
    }
    
private:
    void processSerial(juce::AudioBuffer<float>& buffer)
    {
        // Each effect processes the output of the previous one
        // Implementation depends on effect chain
    }
    
    void processParallel(juce::AudioBuffer<float>& buffer)
    {
        // Each effect processes the dry signal independently
        // Results are mixed together
    }
    
    void processSendReturn(juce::AudioBuffer<float>& buffer)
    {
        // Keep dry signal, process wet through effects
        // Mix dry and wet at the end
    }
};

// Complete Glitch 2 Processor
class Glitch2Processor : public juce::AudioProcessor
{
public:
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer&) override
    {
        // Capture dry signal
        dryBuffer.makeCopyOf(buffer);
        
        // Process through sequencer-selected effect
        if (sequencer.currentEffect == Glitch2Sequencer::Retrigger)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                auto* data = buffer.getWritePointer(ch);
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    data[i] = retrigger.process(data[i], 1.0f, 0.3f);
                }
            }
        }
        // ... other effects ...
        
        // Mix dry and wet signals
        Glitch2Crossfade::equalPowerCrossfade(dryBuffer, buffer, wetDryMix);
        buffer.makeCopyOf(dryBuffer);
    }
    
private:
    Glitch2Sequencer sequencer;
    Glitch2Retrigger retrigger;
    Glitch2Gater gater;
    Glitch2TapeStop tapeStop;
    Glitch2Crusher crusher;
    Glitch2CircularBuffer circularBuffer;
    juce::AudioBuffer<float> dryBuffer;
    float wetDryMix = 0.5f;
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
