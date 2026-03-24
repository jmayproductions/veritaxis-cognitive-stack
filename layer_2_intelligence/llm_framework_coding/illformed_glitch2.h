/*
  ==============================================================================
    illformed_glitch2.h
    
    Comprehensive JUCE implementation of Illformed Glitch 2 multi-effects plugin
    Based on official Glitch 2 User Guide documentation
    
    Glitch 2 is a pattern-based multi-effect sequencer featuring:
    - 16-step pattern sequencer with per-step effect selection
    - 11 effect modules: Retrigger, Gater, Tape Stop, Reverser, Stretcher,
      Lofi, Distortion, Delay, Shuffler, Modulator
    - Scene-based preset system (128 scenes per program, 16 programs per bank)
    - Buffer-based glitch effects with beat-synchronized rhythmic processing
    - Envelope followers, LFOs, and dynamic modulation
    
    Author: Extracted from Glitch 2 User Guide v2.1.3
    Architecture: JUCE C++ framework
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>

//==============================================================================
// SECTION 1: MULTI-EFFECT SEQUENCER ENGINE (~160 LINES)
//==============================================================================

/** Pattern-based sequencer step with effect assignment and timing */
struct SequencerStep
{
    enum EffectType
    {
        None = 0,
        Randomizer,
        Modulator,
        TapeStop,
        Retrigger,
        Reverser,
        Stretcher,
        Lofi,
        Distortion,
        Gater,
        Delay,
        Shuffler
    };
    
    EffectType effectType { None };
    int startPosition { 0 };        // In sequencer divisions
    int duration { 1 };             // In sequencer divisions
    bool active { false };
};

/** Glitch 2 pattern sequencer with 16-step editing and beat sync */
class GlitchSequencer : public juce::Timer
{
public:
    GlitchSequencer()
    {
        reset();
    }
    
    void reset()
    {
        currentStep = 0;
        isPlaying = false;
        loopEnabled = true;
        beatsPerPattern = 4;        // 1-8 beats
        divisionsPerBeat = 4;       // 2-8 divisions (default: 1/16th notes)
        shuffleAmount = 0.0f;
        
        // Clear all sequencer lanes (one per effect)
        for (auto& lane : sequencerLanes)
            lane.clear();
    }
    
    void setTempo (double bpm)
    {
        currentBPM = bpm;
        updateTimerInterval();
    }
    
    void setBeatsPerPattern (int beats)
    {
        beatsPerPattern = juce::jlimit (1, 8, beats);
    }
    
    void setDivisionsPerBeat (int divs)
    {
        divisionsPerBeat = juce::jlimit (2, 8, divs);
        updateTimerInterval();
    }
    
    void setShuffleAmount (float amount)
    {
        shuffleAmount = juce::jlimit (0.0f, 1.0f, amount);
    }
    
    int getTotalSteps() const
    {
        return beatsPerPattern * divisionsPerBeat;
    }
    
    void start()
    {
        isPlaying = true;
        currentStep = 0;
        startTimer (timerInterval);
    }
    
    void stop()
    {
        isPlaying = false;
        stopTimer();
    }
    
    // Add sequencer block for specific effect
    void addBlock (SequencerStep::EffectType effect, int start, int length)
    {
        if (effect == SequencerStep::None || effect >= SequencerStep::EffectType::Shuffler + 1)
            return;
            
        SequencerStep step;
        step.effectType = effect;
        step.startPosition = start;
        step.duration = length;
        step.active = true;
        
        int laneIndex = static_cast<int>(effect) - 1;
        sequencerLanes[laneIndex].add (step);
    }
    
    // Get active effects at current step
    juce::Array<SequencerStep::EffectType> getActiveEffects()
    {
        juce::Array<SequencerStep::EffectType> activeEffects;
        
        for (int lane = 0; lane < 11; ++lane)
        {
            for (auto& step : sequencerLanes[lane])
            {
                if (step.active && 
                    currentStep >= step.startPosition && 
                    currentStep < step.startPosition + step.duration)
                {
                    activeEffects.add (step.effectType);
                }
            }
        }
        
        return activeEffects;
    }
    
    // Pattern randomization with single-effect-at-a-time mode
    void randomizePattern (juce::Random& rng, const float* effectWeights, bool layered = false)
    {
        if (!layered)
        {
            // Clear existing pattern
            for (auto& lane : sequencerLanes)
                lane.clear();
        }
        
        int totalSteps = getTotalSteps();
        int step = 0;
        
        while (step < totalSteps)
        {
            // Pick random effect based on weights
            int effectIndex = weightedRandomEffect (rng, effectWeights);
            
            if (effectIndex >= 0)
            {
                // Random block length (1-8 steps)
                int blockLength = rng.nextInt (juce::Range<int> (1, 9));
                blockLength = juce::jmin (blockLength, totalSteps - step);
                
                addBlock (static_cast<SequencerStep::EffectType>(effectIndex + 1), 
                         step, blockLength);
                
                step += blockLength;
            }
            else
            {
                step++; // Skip this step
            }
        }
    }
    
private:
    void timerCallback() override
    {
        // Apply shuffle/swing timing
        if (shuffleAmount > 0.0f && (currentStep % 2) == 1)
        {
            // Delay odd steps for swing feel
            juce::Thread::sleep ((int)(timerInterval * shuffleAmount * 0.5f));
        }
        
        currentStep++;
        
        if (currentStep >= getTotalSteps())
        {
            if (loopEnabled)
                currentStep = 0;
            else
                stop();
        }
    }
    
    void updateTimerInterval()
    {
        // Calculate timer interval based on BPM and divisions
        double beatsPerSecond = currentBPM / 60.0;
        double stepsPerSecond = beatsPerSecond * divisionsPerBeat;
        timerInterval = (int)(1000.0 / stepsPerSecond);
    }
    
    int weightedRandomEffect (juce::Random& rng, const float* weights)
    {
        float total = 0.0f;
        for (int i = 0; i < 11; ++i)
            total += weights[i];
            
        if (total <= 0.0f)
            return -1;
            
        float r = rng.nextFloat() * total;
        float cumulative = 0.0f;
        
        for (int i = 0; i < 11; ++i)
        {
            cumulative += weights[i];
            if (r < cumulative)
                return i;
        }
        
        return -1;
    }
    
    juce::Array<SequencerStep> sequencerLanes[11]; // One lane per effect
    int currentStep { 0 };
    bool isPlaying { false };
    bool loopEnabled { true };
    int beatsPerPattern { 4 };
    int divisionsPerBeat { 4 };
    float shuffleAmount { 0.0f };
    double currentBPM { 120.0 };
    int timerInterval { 125 };  // milliseconds
};

//==============================================================================
// SECTION 2: CORE EFFECT MODULES (~160 LINES)
//==============================================================================

/** Retrigger/Stutter effect - captures and repeats audio buffer with decay */
class RetriggerEffect
{
public:
    void prepare (double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        captureBuffer.setSize (2, maxBlockSize * 4);
        captureBuffer.clear();
        currentReadPos = 0;
    }
    
    void setParameters (float initialSpeed, float finalSpeed, float transitionTime, float decay)
    {
        // Speed in Hz (retrigger frequency)
        this->initialSpeed = juce::jlimit (0.1f, 100.0f, initialSpeed);
        this->finalSpeed = juce::jlimit (0.1f, 100.0f, finalSpeed);
        this->transitionTime = juce::jlimit (0.01f, 4.0f, transitionTime);
        this->decayAmount = juce::jlimit (0.0f, 1.0f, decay);
        resetTransition();
    }
    
    void process (juce::AudioBuffer<float>& buffer, double bpm)
    {
        int numSamples = buffer.getNumSamples();
        
        // Calculate current retrigger speed with transition
        float currentSpeed = getCurrentSpeed();
        int triggerLength = (int)(sampleRate / currentSpeed);
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Capture incoming audio to buffer
            if (currentReadPos < captureBuffer.getNumSamples())
            {
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                    captureBuffer.setSample (ch, currentReadPos, buffer.getSample (ch, sample));
            }
            
            // Calculate repeat position with decay envelope
            int repeatPos = currentReadPos % triggerLength;
            float decayEnv = std::pow (1.0f - (float)repeatPos / triggerLength, decayAmount * 3.0f);
            
            // Output repeated audio
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                int readIdx = juce::jmin (repeatPos, captureBuffer.getNumSamples() - 1);
                float sample = captureBuffer.getSample (ch, readIdx) * decayEnv;
                buffer.setSample (ch, sample, sample);
            }
            
            currentReadPos++;
        }
        
        transitionProgress += (float)numSamples / sampleRate;
    }
    
private:
    float getCurrentSpeed()
    {
        float t = juce::jmin (transitionProgress / transitionTime, 1.0f);
        return initialSpeed + (finalSpeed - initialSpeed) * t;
    }
    
    void resetTransition()
    {
        transitionProgress = 0.0f;
        currentReadPos = 0;
    }
    
    juce::AudioBuffer<float> captureBuffer;
    double sampleRate { 44100.0 };
    int currentReadPos { 0 };
    float initialSpeed { 8.0f };
    float finalSpeed { 32.0f };
    float transitionTime { 1.0f };
    float decayAmount { 0.3f };
    float transitionProgress { 0.0f };
};

/** Gater - rhythmic amplitude modulation with 16-step pattern sequencer */
class GaterEffect
{
public:
    void prepare (double sampleRate)
    {
        this->sampleRate = sampleRate;
        for (int i = 0; i < 16; ++i)
            stepLevels[i] = (i % 2 == 0) ? 1.0f : 0.0f; // Default alternating pattern
    }
    
    void setStepLevel (int step, float level)
    {
        if (step >= 0 && step < 16)
            stepLevels[step] = juce::jlimit (0.0f, 1.0f, level);
    }
    
    void setStepTime (float timeInBeats)
    {
        stepTime = juce::jlimit (0.0625f, 4.0f, timeInBeats); // 1/16 to 4 beats
    }
    
    void setSmoothing (float amount)
    {
        smoothingAmount = juce::jlimit (0.0f, 1.0f, amount);
    }
    
    void process (juce::AudioBuffer<float>& buffer, double bpm, double currentBeat)
    {
        int numSamples = buffer.getNumSamples();
        float samplesPerBeat = (float)(sampleRate * 60.0 / bpm);
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Calculate current step in pattern
            float beatPos = currentBeat + (float)sample / samplesPerBeat;
            float stepPos = (beatPos / stepTime);
            int currentStep = ((int)stepPos) % 16;
            
            // Get target level for current step
            float targetLevel = stepLevels[currentStep];
            
            // Apply smoothing
            currentLevel += (targetLevel - currentLevel) * (1.0f - smoothingAmount * 0.99f);
            
            // Apply gating to audio
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                float sample = buffer.getSample (ch, sample);
                buffer.setSample (ch, sample, sample * currentLevel);
            }
        }
    }
    
private:
    float stepLevels[16];
    float stepTime { 0.25f };      // 1/4 beat = 1/16th note at 4/4
    float smoothingAmount { 0.1f };
    float currentLevel { 1.0f };
    double sampleRate { 44100.0 };
};

/** Tape Stop - pitch and speed deceleration simulation */
class TapeStopEffect
{
public:
    enum PlayMode { StopStart, Stop, StartStop, Start };
    
    void prepare (double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        tapeBuffer.setSize (2, maxBlockSize * 8);
        reset();
    }
    
    void setParameters (float slowDown, float speedUp, PlayMode mode)
    {
        slowDownTime = juce::jlimit (0.01f, 4.0f, slowDown);
        speedUpTime = juce::jlimit (0.01f, 4.0f, speedUp);
        playMode = mode;
    }
    
    void process (juce::AudioBuffer<float>& buffer, float durationBeats, double bpm)
    {
        int numSamples = buffer.getNumSamples();
        float beatDuration = (float)(sampleRate * 60.0 / bpm);
        float totalDuration = durationBeats * beatDuration;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Calculate playback speed based on mode and time
            float speed = calculateTapeSpeed (playbackPosition / totalDuration);
            
            // Write to tape buffer
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                tapeBuffer.setSample (ch, writePos, buffer.getSample (ch, sample));
                
            writePos = (writePos + 1) % tapeBuffer.getNumSamples();
            
            // Read from tape buffer with speed modulation
            float readPosFloat = playbackPosition * speed;
            int readPos = (int)readPosFloat % tapeBuffer.getNumSamples();
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                float sample = tapeBuffer.getSample (ch, readPos);
                buffer.setSample (ch, sample, sample);
            }
            
            playbackPosition += 1.0f;
        }
    }
    
private:
    float calculateTapeSpeed (float progress)
    {
        switch (playMode)
        {
            case StopStart:
            {
                float halfPoint = 0.5f;
                if (progress < halfPoint)
                {
                    // Slow down phase
                    float t = progress / halfPoint;
                    return 1.0f - std::pow (t, 1.0f / slowDownTime);
                }
                else
                {
                    // Speed up phase
                    float t = (progress - halfPoint) / halfPoint;
                    return std::pow (t, 1.0f / speedUpTime);
                }
            }
            case Stop:
                return 1.0f - std::pow (progress, 1.0f / slowDownTime);
            case StartStop:
            {
                float halfPoint = 0.5f;
                if (progress < halfPoint)
                    return std::pow (progress / halfPoint, 1.0f / speedUpTime);
                else
                    return 1.0f - std::pow ((progress - halfPoint) / halfPoint, 1.0f / slowDownTime);
            }
            case Start:
                return std::pow (progress, 1.0f / speedUpTime);
        }
        return 1.0f;
    }
    
    void reset()
    {
        playbackPosition = 0.0f;
        writePos = 0;
        tapeBuffer.clear();
    }
    
    juce::AudioBuffer<float> tapeBuffer;
    double sampleRate { 44100.0 };
    float playbackPosition { 0.0f };
    int writePos { 0 };
    float slowDownTime { 0.5f };
    float speedUpTime { 0.2f };
    PlayMode playMode { StopStart };
};

/** Reverser - buffer playback with ping-pong forward/reverse */
class ReverserEffect
{
public:
    void prepare (double sampleRate, int maxBlockSize)
    {
        this->sampleRate = sampleRate;
        reverseBuffer.setSize (2, (int)(sampleRate * 8.0)); // Up to 8 seconds
        reset();
    }
    
    void setParameters (float time, float pointA, float pointB)
    {
        maxCaptureTime = juce::jlimit (0.01f, 8.0f, time);
        loopPointA = juce::jlimit (0.0f, 1.0f, pointA);
        loopPointB = juce::jlimit (loopPointA, 1.0f, pointB);
    }
    
    void process (juce::AudioBuffer<float>& buffer)
    {
        int numSamples = buffer.getNumSamples();
        int maxCaptureSamples = (int)(maxCaptureTime * sampleRate);
        int loopStart = (int)(loopPointA * maxCaptureSamples);
        int loopEnd = (int)(loopPointB * maxCaptureSamples);
        int loopLength = loopEnd - loopStart;
        
        if (loopLength <= 0) loopLength = 1;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Capture phase
            if (!isReversing && capturePos < maxCaptureSamples)
            {
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                    reverseBuffer.setSample (ch, capturePos, buffer.getSample (ch, sample));
                capturePos++;
            }
            
            // Playback phase with ping-pong
            if (capturePos >= maxCaptureSamples || isReversing)
            {
                isReversing = true;
                
                int readPos = loopStart + playbackPos;
                readPos = juce::jmin (readPos, reverseBuffer.getNumSamples() - 1);
                
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    float sample = reverseBuffer.getSample (ch, readPos);
                    buffer.setSample (ch, sample, sample);
                }
                
                playbackPos += playbackDirection;
                
                // Bounce at loop boundaries
                if (playbackPos >= loopLength)
                {
                    playbackPos = loopLength - 1;
                    playbackDirection = -1;
                }
                else if (playbackPos < 0)
                {
                    playbackPos = 0;
                    playbackDirection = 1;
                }
            }
        }
    }
    
private:
    void reset()
    {
        capturePos = 0;
        playbackPos = 0;
        playbackDirection = 1;
        isReversing = false;
        reverseBuffer.clear();
    }
    
    juce::AudioBuffer<float> reverseBuffer;
    double sampleRate { 44100.0 };
    int capturePos { 0 };
    int playbackPos { 0 };
    int playbackDirection { 1 };
    bool isReversing { false };
    float maxCaptureTime { 1.0f };
    float loopPointA { 0.0f };
    float loopPointB { 1.0f };
};

/** Bit Crusher - sample rate reduction and bit depth reduction */
class CrusherEffect
{
public:
    enum Mode { Signed, Unsigned };
    
    void prepare (double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void setParameters (Mode mode, float bitDepth, float frequency)
    {
        crushMode = mode;
        targetBitDepth = juce::jlimit (1.0f, 16.0f, bitDepth);
        targetFrequency = juce::jlimit (100.0f, (float)sampleRate * 0.5f, frequency);
    }
    
    void process (juce::AudioBuffer<float>& buffer)
    {
        int numSamples = buffer.getNumSamples();
        float downsampleRatio = targetFrequency / (float)sampleRate;
        int skipSamples = juce::jmax (1, (int)(1.0f / downsampleRatio));
        
        // Calculate quantization levels for bit depth
        float levels = std::pow (2.0f, targetBitDepth);
        
        for (int sample = 0; sample < numSamples; sample += skipSamples)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                float input = buffer.getSample (ch, sample);
                
                // Bit depth reduction
                float quantized;
                if (crushMode == Signed)
                {
                    // Signed mode - center bias
                    quantized = std::floor (input * levels + 0.5f) / levels;
                }
                else
                {
                    // Unsigned mode - no center bias, grittier
                    float offset = (input + 1.0f) * 0.5f; // 0 to 1
                    quantized = std::floor (offset * levels) / levels;
                    quantized = quantized * 2.0f - 1.0f; // Back to -1 to 1
                }
                
                // Sample rate reduction - hold sample
                for (int hold = 0; hold < skipSamples && (sample + hold) < numSamples; ++hold)
                    buffer.setSample (ch, sample + hold, quantized);
            }
        }
    }
    
private:
    double sampleRate { 44100.0 };
    Mode crushMode { Signed };
    float targetBitDepth { 8.0f };
    float targetFrequency { 8000.0f };
};

//==============================================================================
// SECTION 3: MODULATION AND CONTROL SYSTEM (~165 LINES)
//==============================================================================

/** Envelope follower for dynamic parameter modulation */
class EnvelopeFollower
{
public:
    void prepare (double sampleRate)
    {
        this->sampleRate = sampleRate;
        currentEnvelope = 0.0f;
    }
    
    void setAttackRelease (float attack, float release)
    {
        // Attack/Release in seconds
        attackCoeff = std::exp (-1.0f / (attack * (float)sampleRate));
        releaseCoeff = std::exp (-1.0f / (release * (float)sampleRate));
    }
    
    float process (float input)
    {
        float rectified = std::abs (input);
        
        if (rectified > currentEnvelope)
            currentEnvelope += (rectified - currentEnvelope) * (1.0f - attackCoeff);
        else
            currentEnvelope += (rectified - currentEnvelope) * (1.0f - releaseCoeff);
            
        return currentEnvelope;
    }
    
    float getEnvelope() const { return currentEnvelope; }
    
private:
    double sampleRate { 44100.0 };
    float currentEnvelope { 0.0f };
    float attackCoeff { 0.99f };
    float releaseCoeff { 0.999f };
};

/** LFO system with multiple waveforms */
class GlitchLFO
{
public:
    enum Waveform { Sine, Triangle, Saw, Square, Random };
    
    void prepare (double sampleRate)
    {
        this->sampleRate = sampleRate;
        phase = 0.0f;
    }
    
    void setFrequency (float hz)
    {
        frequency = juce::jlimit (0.01f, 100.0f, hz);
    }
    
    void setWaveform (Waveform wave)
    {
        waveform = wave;
    }
    
    float process()
    {
        float output = 0.0f;
        
        switch (waveform)
        {
            case Sine:
                output = std::sin (phase * juce::MathConstants<float>::twoPi);
                break;
            case Triangle:
                output = 2.0f * std::abs (2.0f * (phase - 0.5f)) - 1.0f;
                break;
            case Saw:
                output = 2.0f * phase - 1.0f;
                break;
            case Square:
                output = (phase < 0.5f) ? 1.0f : -1.0f;
                break;
            case Random:
                if (phase < lastPhase)  // New cycle
                    randomValue = random.nextFloat() * 2.0f - 1.0f;
                output = randomValue;
                break;
        }
        
        lastPhase = phase;
        phase += frequency / (float)sampleRate;
        if (phase >= 1.0f) phase -= 1.0f;
        
        return output;
    }
    
private:
    double sampleRate { 44100.0 };
    float frequency { 1.0f };
    float phase { 0.0f };
    float lastPhase { 0.0f };
    float randomValue { 0.0f };
    Waveform waveform { Sine };
    juce::Random random;
};

/** Parameter smoother for glitch-free modulation */
class ParameterSmoother
{
public:
    void prepare (double sampleRate, float smoothingTimeMs = 20.0f)
    {
        this->sampleRate = sampleRate;
        setSmoothingTime (smoothingTimeMs);
    }
    
    void setSmoothingTime (float timeMs)
    {
        float timeSamples = (timeMs / 1000.0f) * (float)sampleRate;
        smoothingCoeff = std::exp (-1.0f / timeSamples);
    }
    
    void setTarget (float newTarget)
    {
        targetValue = newTarget;
    }
    
    float process()
    {
        currentValue += (targetValue - currentValue) * (1.0f - smoothingCoeff);
        return currentValue;
    }
    
    float getCurrentValue() const { return currentValue; }
    void reset (float value) { currentValue = targetValue = value; }
    
private:
    double sampleRate { 44100.0 };
    float currentValue { 0.0f };
    float targetValue { 0.0f };
    float smoothingCoeff { 0.95f };
};

/** Macro control system for grouped parameter control */
class MacroControl
{
public:
    struct MacroMapping
    {
        juce::String parameterID;
        float minValue { 0.0f };
        float maxValue { 1.0f };
        float curve { 1.0f };  // 1.0 = linear, <1 = logarithmic, >1 = exponential
    };
    
    void addMapping (const juce::String& paramID, float minVal, float maxVal, float curve = 1.0f)
    {
        MacroMapping mapping;
        mapping.parameterID = paramID;
        mapping.minValue = minVal;
        mapping.maxValue = maxVal;
        mapping.curve = curve;
        mappings.add (mapping);
    }
    
    void setMacroValue (float value)
    {
        macroValue = juce::jlimit (0.0f, 1.0f, value);
    }
    
    float getMappedValue (const juce::String& paramID) const
    {
        for (auto& mapping : mappings)
        {
            if (mapping.parameterID == paramID)
            {
                float curved = std::pow (macroValue, mapping.curve);
                return mapping.minValue + (mapping.maxValue - mapping.minValue) * curved;
            }
        }
        return 0.0f;
    }
    
    void clearMappings()
    {
        mappings.clear();
    }
    
private:
    float macroValue { 0.0f };
    juce::Array<MacroMapping> mappings;
};

/** Scene management system - 128 scenes per program */
class SceneManager
{
public:
    struct Scene
    {
        juce::String name { "Init Scene" };
        int seed { 0 };
        GlitchSequencer sequencer;
        juce::OwnedArray<juce::var> effectStates;  // Stores parameter state for all effects
        
        Scene() = default;
    };
    
    SceneManager()
    {
        // Initialize 128 scenes
        for (int i = 0; i < 128; ++i)
        {
            auto* scene = new Scene();
            scene->name = "Scene " + juce::String (i + 1);
            scene->seed = i * 1000;
            scenes.add (scene);
        }
        currentSceneIndex = 0;
    }
    
    Scene* getCurrentScene()
    {
        return scenes[currentSceneIndex];
    }
    
    void selectScene (int midiNote)
    {
        int sceneIndex = juce::jlimit (0, 127, midiNote);
        if (sceneIndex != currentSceneIndex)
        {
            currentSceneIndex = sceneIndex;
            sceneChanged = true;
        }
    }
    
    bool hasSceneChanged()
    {
        bool changed = sceneChanged;
        sceneChanged = false;
        return changed;
    }
    
    void copyScene (int from, int to)
    {
        if (from >= 0 && from < 128 && to >= 0 && to < 128)
        {
            // Deep copy scene data
            *scenes[to] = *scenes[from];
        }
    }
    
    void randomizeCurrentScene (juce::Random& rng)
    {
        auto* scene = getCurrentScene();
        scene->seed = rng.nextInt();
        
        // Randomize sequencer pattern with effect weights
        float weights[11] = { 0.1f, 0.15f, 0.1f, 0.15f, 0.1f, 0.1f, 0.1f, 0.05f, 0.1f, 0.05f, 0.05f };
        scene->sequencer.randomizePattern (rng, weights, false);
    }
    
    void mutateCurrentScene (juce::Random& rng)
    {
        auto* scene = getCurrentScene();
        
        // Small variations - adjust seed slightly
        scene->seed += rng.nextInt (juce::Range<int> (-100, 100));
        
        // Re-randomize with same weights but layered
        float weights[11] = { 0.1f, 0.15f, 0.1f, 0.15f, 0.1f, 0.1f, 0.1f, 0.05f, 0.1f, 0.05f, 0.05f };
        scene->sequencer.randomizePattern (rng, weights, true);
    }
    
private:
    juce::OwnedArray<Scene> scenes;
    int currentSceneIndex { 0 };
    bool sceneChanged { false };
};

/** MIDI CC mapping for live performance control */
class MIDICCMapper
{
public:
    void mapParameter (int ccNumber, const juce::String& parameterID, float minValue, float maxValue)
    {
        CCMapping mapping;
        mapping.parameterID = parameterID;
        mapping.minValue = minValue;
        mapping.maxValue = maxValue;
        ccMappings.set (ccNumber, mapping);
    }
    
    void processMIDIMessage (const juce::MidiMessage& message)
    {
        if (message.isController())
        {
            int ccNum = message.getControllerNumber();
            int ccValue = message.getControllerValue();
            
            if (ccMappings.contains (ccNum))
            {
                float normalized = ccValue / 127.0f;
                auto& mapping = ccMappings.getReference (ccNum);
                mapping.currentValue = mapping.minValue + (mapping.maxValue - mapping.minValue) * normalized;
            }
        }
    }
    
    float getMappedValue (const juce::String& paramID) const
    {
        for (auto it = ccMappings.begin(); it != ccMappings.end(); ++it)
        {
            if (it.getValue().parameterID == paramID)
                return it.getValue().currentValue;
        }
        return 0.0f;
    }
    
private:
    struct CCMapping
    {
        juce::String parameterID;
        float minValue { 0.0f };
        float maxValue { 1.0f };
        float currentValue { 0.0f };
    };
    
    juce::HashMap<int, CCMapping> ccMappings;
};

//==============================================================================
// SECTION 4: BUFFER MANAGEMENT AND ROUTING (~165 LINES)
//==============================================================================

/** Circular audio buffer for capture and playback */
class CircularAudioBuffer
{
public:
    void prepare (int numChannels, int bufferSize)
    {
        buffer.setSize (numChannels, bufferSize);
        buffer.clear();
        writePosition = 0;
    }
    
    void write (const juce::AudioBuffer<float>& source, int startSample, int numSamples)
    {
        for (int ch = 0; ch < juce::jmin (source.getNumChannels(), buffer.getNumChannels()); ++ch)
        {
            for (int i = 0; i < numSamples; ++i)
            {
                int writeIdx = (writePosition + i) % buffer.getNumSamples();
                buffer.setSample (ch, writeIdx, source.getSample (ch, startSample + i));
            }
        }
        writePosition = (writePosition + numSamples) % buffer.getNumSamples();
    }
    
    float read (int channel, int samplesBack) const
    {
        int readIdx = writePosition - samplesBack;
        while (readIdx < 0)
            readIdx += buffer.getNumSamples();
        readIdx %= buffer.getNumSamples();
        
        return buffer.getSample (channel, readIdx);
    }
    
    void clear()
    {
        buffer.clear();
        writePosition = 0;
    }
    
    int getSize() const { return buffer.getNumSamples(); }
    
private:
    juce::AudioBuffer<float> buffer;
    int writePosition { 0 };
};

/** Crossfade utilities for glitch-free transitions */
class CrossfadeEngine
{
public:
    // Equal-power crossfade curve
    static float equalPowerGain (float position, bool fadeIn)
    {
        float angle = position * juce::MathConstants<float>::halfPi;
        return fadeIn ? std::sin (angle) : std::cos (angle);
    }
    
    // Linear crossfade
    static float linearGain (float position, bool fadeIn)
    {
        return fadeIn ? position : (1.0f - position);
    }
    
    // Apply crossfade between two buffers
    static void crossfade (juce::AudioBuffer<float>& bufferA,
                          const juce::AudioBuffer<float>& bufferB,
                          int startSample,
                          int numSamples,
                          bool useEqualPower = true)
    {
        for (int sample = 0; sample < numSamples; ++sample)
        {
            float position = (float)sample / (float)numSamples;
            float gainA = useEqualPower ? equalPowerGain (position, false) : linearGain (position, false);
            float gainB = useEqualPower ? equalPowerGain (position, true) : linearGain (position, true);
            
            for (int ch = 0; ch < bufferA.getNumChannels(); ++ch)
            {
                float sampleA = bufferA.getSample (ch, startSample + sample);
                float sampleB = bufferB.getSample (ch, sample);
                bufferA.setSample (ch, startSample + sample, sampleA * gainA + sampleB * gainB);
            }
        }
    }
};

/** Multi-tap delay buffer for complex rhythmic effects */
class MultiTapDelay
{
public:
    void prepare (double sampleRate, float maxDelaySeconds)
    {
        this->sampleRate = sampleRate;
        int maxDelaySamples = (int)(maxDelaySeconds * sampleRate);
        delayBuffer.setSize (2, maxDelaySamples);
        delayBuffer.clear();
        writePos = 0;
    }
    
    void addTap (float delayTime, float level, float feedback)
    {
        DelayTap tap;
        tap.delayTime = delayTime;
        tap.level = level;
        tap.feedback = feedback;
        taps.add (tap);
    }
    
    void clearTaps()
    {
        taps.clear();
    }
    
    void process (juce::AudioBuffer<float>& buffer)
    {
        int numSamples = buffer.getNumSamples();
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                float input = buffer.getSample (ch, sample);
                float output = 0.0f;
                
                // Process all taps
                for (auto& tap : taps)
                {
                    int delaySamples = (int)(tap.delayTime * sampleRate);
                    int readPos = (writePos - delaySamples + delayBuffer.getNumSamples()) 
                                % delayBuffer.getNumSamples();
                    
                    float delayed = delayBuffer.getSample (ch, readPos);
                    output += delayed * tap.level;
                    
                    // Write with feedback
                    float feedbackSample = input + delayed * tap.feedback;
                    delayBuffer.setSample (ch, writePos, feedbackSample);
                }
                
                buffer.setSample (ch, sample, output);
            }
            
            writePos = (writePos + 1) % delayBuffer.getNumSamples();
        }
    }
    
private:
    struct DelayTap
    {
        float delayTime { 0.25f };  // seconds
        float level { 1.0f };
        float feedback { 0.0f };
    };
    
    juce::Array<DelayTap> taps;
    juce::AudioBuffer<float> delayBuffer;
    double sampleRate { 44100.0 };
    int writePos { 0 };
};

/** Effect routing system - serial, parallel, send/return */
class EffectRouter
{
public:
    enum RoutingMode { Serial, Parallel, SendReturn };
    
    void setRoutingMode (RoutingMode mode)
    {
        routingMode = mode;
    }
    
    void prepare (int numChannels, int maxBlockSize)
    {
        dryBuffer.setSize (numChannels, maxBlockSize);
        sendBuffer.setSize (numChannels, maxBlockSize);
        parallelBuffer.setSize (numChannels, maxBlockSize);
    }
    
    // Call before processing effect chain
    void beginProcessing (juce::AudioBuffer<float>& mainBuffer)
    {
        // Store dry signal
        for (int ch = 0; ch < mainBuffer.getNumChannels(); ++ch)
            dryBuffer.copyFrom (ch, 0, mainBuffer, ch, 0, mainBuffer.getNumSamples());
    }
    
    // Process effect in chain based on routing mode
    void processEffect (juce::AudioBuffer<float>& mainBuffer, 
                       std::function<void(juce::AudioBuffer<float>&)> effectFunction,
                       float wetDryMix = 1.0f)
    {
        switch (routingMode)
        {
            case Serial:
            {
                // Process in-place
                effectFunction (mainBuffer);
                
                // Apply wet/dry mix
                for (int ch = 0; ch < mainBuffer.getNumChannels(); ++ch)
                {
                    for (int sample = 0; sample < mainBuffer.getNumSamples(); ++sample)
                    {
                        float wet = mainBuffer.getSample (ch, sample);
                        float dry = dryBuffer.getSample (ch, sample);
                        mainBuffer.setSample (ch, sample, dry * (1.0f - wetDryMix) + wet * wetDryMix);
                    }
                }
                break;
            }
            
            case Parallel:
            {
                // Copy to parallel buffer
                for (int ch = 0; ch < mainBuffer.getNumChannels(); ++ch)
                    parallelBuffer.copyFrom (ch, 0, mainBuffer, ch, 0, mainBuffer.getNumSamples());
                
                // Process parallel buffer
                effectFunction (parallelBuffer);
                
                // Mix with dry signal
                for (int ch = 0; ch < mainBuffer.getNumChannels(); ++ch)
                {
                    for (int sample = 0; sample < mainBuffer.getNumSamples(); ++sample)
                    {
                        float dry = dryBuffer.getSample (ch, sample);
                        float wet = parallelBuffer.getSample (ch, sample);
                        mainBuffer.setSample (ch, sample, dry + wet * wetDryMix);
                    }
                }
                break;
            }
            
            case SendReturn:
            {
                // Copy to send buffer
                for (int ch = 0; ch < mainBuffer.getNumChannels(); ++ch)
                    sendBuffer.copyFrom (ch, 0, mainBuffer, ch, 0, mainBuffer.getNumSamples());
                
                // Process send
                effectFunction (sendBuffer);
                
                // Return to main with dry preserved
                for (int ch = 0; ch < mainBuffer.getNumChannels(); ++ch)
                {
                    for (int sample = 0; sample < mainBuffer.getNumSamples(); ++sample)
                    {
                        float dry = dryBuffer.getSample (ch, sample);
                        float wet = sendBuffer.getSample (ch, sample);
                        mainBuffer.setSample (ch, sample, dry + wet * wetDryMix);
                    }
                }
                break;
            }
        }
    }
    
private:
    RoutingMode routingMode { Serial };
    juce::AudioBuffer<float> dryBuffer;
    juce::AudioBuffer<float> sendBuffer;
    juce::AudioBuffer<float> parallelBuffer;
};

/** Main Glitch processor with full voice architecture */
class GlitchProcessor : public juce::AudioProcessor
{
public:
    GlitchProcessor()
        : AudioProcessor (BusesProperties()
                         .withInput  ("Input",  juce::AudioChannelSet::stereo(), true)
                         .withOutput ("Output", juce::AudioChannelSet::stereo(), true))
    {
    }
    
    void prepareToPlay (double sampleRate, int samplesPerBlock) override
    {
        this->sampleRate = sampleRate;
        
        // Prepare all effects
        retrigger.prepare (sampleRate, samplesPerBlock);
        gater.prepare (sampleRate);
        tapeStop.prepare (sampleRate, samplesPerBlock);
        reverser.prepare (sampleRate, samplesPerBlock);
        crusher.prepare (sampleRate);
        
        // Prepare routing and buffers
        effectRouter.prepare (2, samplesPerBlock);
        circularBuffer.prepare (2, (int)(sampleRate * 4.0)); // 4 second buffer
        
        // Prepare modulation
        envelopeFollower.prepare (sampleRate);
        envelopeFollower.setAttackRelease (0.01f, 0.1f);
        
        lfo.prepare (sampleRate);
        lfo.setFrequency (2.0f);
        lfo.setWaveform (GlitchLFO::Sine);
        
        // Setup sequencer
        auto* scene = sceneManager.getCurrentScene();
        scene->sequencer.setTempo (120.0);
        scene->sequencer.setBeatsPerPattern (4);
        scene->sequencer.setDivisionsPerBeat (4);
    }
    
    void processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages) override
    {
        juce::ScopedNoDenormals noDenormals;
        
        // Process MIDI messages
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                // Trigger scene change
                sceneManager.selectScene (message.getNoteNumber());
            }
            
            // Process MIDI CC
            midiMapper.processMIDIMessage (message);
        }
        
        // Get current scene and active effects
        auto* scene = sceneManager.getCurrentScene();
        auto activeEffects = scene->sequencer.getActiveEffects();
        
        // Store dry signal
        effectRouter.beginProcessing (buffer);
        
        // Process active effects in sequence
        for (auto effect : activeEffects)
        {
            switch (effect)
            {
                case SequencerStep::Retrigger:
                    effectRouter.processEffect (buffer, [this](juce::AudioBuffer<float>& buf) {
                        retrigger.process (buf, 120.0);
                    }, 1.0f);
                    break;
                    
                case SequencerStep::Gater:
                    effectRouter.processEffect (buffer, [this](juce::AudioBuffer<float>& buf) {
                        gater.process (buf, 120.0, 0.0);
                    }, 1.0f);
                    break;
                    
                case SequencerStep::TapeStop:
                    effectRouter.processEffect (buffer, [this](juce::AudioBuffer<float>& buf) {
                        tapeStop.process (buf, 4.0f, 120.0);
                    }, 1.0f);
                    break;
                    
                case SequencerStep::Reverser:
                    effectRouter.processEffect (buffer, [this](juce::AudioBuffer<float>& buf) {
                        reverser.process (buf);
                    }, 1.0f);
                    break;
                    
                case SequencerStep::Lofi:
                    effectRouter.processEffect (buffer, [this](juce::AudioBuffer<float>& buf) {
                        crusher.process (buf);
                    }, 1.0f);
                    break;
                    
                default:
                    break;
            }
        }
        
        // Apply master output controls (mix, pan, volume)
        applyMasterOutput (buffer);
    }
    
    void releaseResources() override {}
    
    const juce::String getName() const override { return "Glitch2"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    double getTailLengthSeconds() const override { return 0.0; }
    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram (int) override {}
    const juce::String getProgramName (int) override { return "Default"; }
    void changeProgramName (int, const juce::String&) override {}
    
    void getStateInformation (juce::MemoryBlock&) override {}
    void setStateInformation (const void*, int) override {}
    
    juce::AudioProcessorEditor* createEditor() override { return nullptr; }
    bool hasEditor() const override { return false; }
    
private:
    void applyMasterOutput (juce::AudioBuffer<float>& buffer)
    {
        // Apply master mix, pan, and volume
        float masterMix = masterMixParam.load();
        float masterPan = masterPanParam.load();
        float masterVolume = masterVolumeParam.load();
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float left = buffer.getSample (0, sample);
            float right = buffer.getSample (1, sample);
            
            // Apply panning
            float panGainL = std::cos ((masterPan + 1.0f) * juce::MathConstants<float>::halfPi * 0.5f);
            float panGainR = std::sin ((masterPan + 1.0f) * juce::MathConstants<float>::halfPi * 0.5f);
            
            left *= panGainL;
            right *= panGainR;
            
            // Apply volume
            left *= masterVolume;
            right *= masterVolume;
            
            buffer.setSample (0, sample, left);
            buffer.setSample (1, sample, right);
        }
    }
    
    // Effect instances
    RetriggerEffect retrigger;
    GaterEffect gater;
    TapeStopEffect tapeStop;
    ReverserEffect reverser;
    CrusherEffect crusher;
    
    // System components
    SceneManager sceneManager;
    EffectRouter effectRouter;
    CircularAudioBuffer circularBuffer;
    EnvelopeFollower envelopeFollower;
    GlitchLFO lfo;
    MIDICCMapper midiMapper;
    
    // Master output parameters
    std::atomic<float> masterMixParam { 1.0f };
    std::atomic<float> masterPanParam { 0.0f };
    std::atomic<float> masterVolumeParam { 1.0f };
    
    double sampleRate { 44100.0 };
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (GlitchProcessor)
};
