"""
Glitch & IDM Effects Knowledge Base

Complete C++ implementations for creative glitch effects:
- Stutter (buffer capture & retrigger)
- Tape Stop/Start (speed ramping)
- Retrigger patterns
- Bit crushing
- Buffer shuffling & granular effects

Based on industry-standard IDM/glitch production techniques.
"""

GLITCH_FX_KB = {
    "category": "creative_effects",
    "difficulty": "intermediate",
    "tags": ["glitch", "idm", "stutter", "creative", "buffer_effects"]
}


#############################################################################
# 1. STUTTER EFFECT
#############################################################################

STUTTER_EFFECT = {
    "description": """
    Stutter effect captures audio into a buffer and retriggers it at variable rates.
    Features:
    - Buffer capture on trigger
    - Variable repeat/stutter rate (tempo-synced or free)
    - Smooth crossfading between repeats
    - Gate-style triggering
    """,
    
    "header": """
//==============================================================================
// StutterEffect.h
// Buffer-based stutter effect with tempo sync
//==============================================================================

#pragma once
#include <JuceHeader.h>
#include <vector>

class StutterEffect
{
public:
    StutterEffect();
    ~StutterEffect() = default;
    
    void prepare(double sampleRate, int maxBlockSize);
    void reset();
    
    // Process audio with stutter effect
    void process(float* leftChannel, float* rightChannel, int numSamples);
    
    // Parameters
    void setStutterLength(float lengthMs);           // Length of stutter buffer
    void setRepeatRate(float rateHz);                // Repeat rate in Hz
    void setTempoSync(bool shouldSync);              // Enable tempo sync
    void setTempo(double bpm);                       // Current tempo
    void setDivision(float division);                // Tempo division (1.0=quarter, 0.5=eighth, etc)
    void setMix(float mixAmount);                    // Dry/wet mix
    void setFeedback(float feedbackAmount);          // Feedback for repeated stutters
    void trigger(bool shouldTrigger);                // Capture new buffer
    
private:
    // Buffer for captured audio
    std::vector<float> stutterBufferL;
    std::vector<float> stutterBufferR;
    int bufferSize = 0;
    int readPosition = 0;
    int writePosition = 0;
    bool capturing = false;
    bool playing = false;
    
    // Parameters
    float stutterLengthMs = 125.0f;
    float repeatRateHz = 8.0f;
    bool tempoSync = false;
    double currentBPM = 120.0;
    float tempoDivision = 0.25f;  // 16th note
    float mix = 1.0f;
    float feedback = 0.0f;
    
    // Playback control
    double sampleRate = 44100.0;
    int samplesPerRepeat = 0;
    int repeatCounter = 0;
    
    // Crossfade for smooth transitions
    static constexpr int crossfadeLength = 64;
    int crossfadeCounter = 0;
    
    void updateBufferSize();
    void updateRepeatRate();
    float getCrossfadeGain(int position) const;
};
""",
    
    "implementation": """
//==============================================================================
// StutterEffect.cpp
//==============================================================================

#include "StutterEffect.h"
#include <cmath>

StutterEffect::StutterEffect()
{
}

void StutterEffect::prepare(double sampleRate, int maxBlockSize)
{
    this->sampleRate = sampleRate;
    updateBufferSize();
    updateRepeatRate();
    reset();
}

void StutterEffect::reset()
{
    stutterBufferL.clear();
    stutterBufferR.clear();
    stutterBufferL.resize(bufferSize, 0.0f);
    stutterBufferR.resize(bufferSize, 0.0f);
    readPosition = 0;
    writePosition = 0;
    repeatCounter = 0;
    crossfadeCounter = 0;
    capturing = false;
    playing = false;
}

void StutterEffect::process(float* leftChannel, float* rightChannel, int numSamples)
{
    for (int i = 0; i < numSamples; ++i)
    {
        float inputL = leftChannel[i];
        float inputR = rightChannel[i];
        float outputL = inputL;
        float outputR = inputR;
        
        // Handle buffer capture trigger
        if (capturing)
        {
            if (writePosition < bufferSize)
            {
                stutterBufferL[writePosition] = inputL;
                stutterBufferR[writePosition] = inputR;
                writePosition++;
            }
            else
            {
                capturing = false;
                playing = true;
                readPosition = 0;
                repeatCounter = 0;
                crossfadeCounter = 0;
            }
        }
        
        // Playback stuttered buffer
        if (playing && bufferSize > 0)
        {
            // Read from stutter buffer
            float stutterL = stutterBufferL[readPosition];
            float stutterR = stutterBufferR[readPosition];
            
            // Apply crossfade at loop point for smooth transitions
            if (crossfadeCounter < crossfadeLength)
            {
                float crossfadeGain = getCrossfadeGain(crossfadeCounter);
                int prevPos = readPosition - crossfadeLength + crossfadeCounter;
                if (prevPos < 0) prevPos += bufferSize;
                
                stutterL = stutterL * crossfadeGain + 
                          stutterBufferL[prevPos] * (1.0f - crossfadeGain);
                stutterR = stutterR * crossfadeGain + 
                          stutterBufferR[prevPos] * (1.0f - crossfadeGain);
                
                crossfadeCounter++;
            }
            
            // Apply feedback to buffer
            if (feedback > 0.0f)
            {
                stutterBufferL[readPosition] = stutterL * (1.0f - feedback) + 
                                               inputL * feedback;
                stutterBufferR[readPosition] = stutterR * (1.0f - feedback) + 
                                               inputR * feedback;
            }
            
            // Mix dry and stutter signals
            outputL = inputL * (1.0f - mix) + stutterL * mix;
            outputR = inputR * (1.0f - mix) + stutterR * mix;
            
            // Advance read position
            readPosition++;
            repeatCounter++;
            
            // Check if we need to restart the loop
            if (repeatCounter >= samplesPerRepeat || readPosition >= bufferSize)
            {
                readPosition = 0;
                repeatCounter = 0;
                crossfadeCounter = 0;
            }
        }
        
        leftChannel[i] = outputL;
        rightChannel[i] = outputR;
    }
}

void StutterEffect::setStutterLength(float lengthMs)
{
    stutterLengthMs = juce::jlimit(10.0f, 2000.0f, lengthMs);
    updateBufferSize();
}

void StutterEffect::setRepeatRate(float rateHz)
{
    repeatRateHz = juce::jlimit(0.1f, 100.0f, rateHz);
    if (!tempoSync)
        updateRepeatRate();
}

void StutterEffect::setTempoSync(bool shouldSync)
{
    tempoSync = shouldSync;
    updateRepeatRate();
}

void StutterEffect::setTempo(double bpm)
{
    currentBPM = bpm;
    if (tempoSync)
        updateRepeatRate();
}

void StutterEffect::setDivision(float division)
{
    tempoDivision = division;
    if (tempoSync)
        updateRepeatRate();
}

void StutterEffect::setMix(float mixAmount)
{
    mix = juce::jlimit(0.0f, 1.0f, mixAmount);
}

void StutterEffect::setFeedback(float feedbackAmount)
{
    feedback = juce::jlimit(0.0f, 0.95f, feedbackAmount);
}

void StutterEffect::trigger(bool shouldTrigger)
{
    if (shouldTrigger && !capturing)
    {
        capturing = true;
        writePosition = 0;
        playing = false;
    }
}

void StutterEffect::updateBufferSize()
{
    bufferSize = static_cast<int>((stutterLengthMs / 1000.0f) * sampleRate);
    if (stutterBufferL.size() != bufferSize)
    {
        stutterBufferL.resize(bufferSize, 0.0f);
        stutterBufferR.resize(bufferSize, 0.0f);
    }
}

void StutterEffect::updateRepeatRate()
{
    if (tempoSync)
    {
        // Calculate samples per repeat based on tempo and division
        double beatsPerSecond = currentBPM / 60.0;
        double secondsPerBeat = 1.0 / beatsPerSecond;
        double secondsPerDivision = secondsPerBeat * tempoDivision;
        samplesPerRepeat = static_cast<int>(secondsPerDivision * sampleRate);
    }
    else
    {
        // Free-running rate
        samplesPerRepeat = static_cast<int>(sampleRate / repeatRateHz);
    }
    
    // Clamp to buffer size
    samplesPerRepeat = juce::jlimit(64, bufferSize, samplesPerRepeat);
}

float StutterEffect::getCrossfadeGain(int position) const
{
    // Cosine crossfade for smooth transition
    float phase = static_cast<float>(position) / static_cast<float>(crossfadeLength);
    return 0.5f * (1.0f - std::cos(juce::MathConstants<float>::pi * phase));
}
""",
    
    "usage": """
// In your plugin processor:
StutterEffect stutterFX;

void prepare(const juce::dsp::ProcessSpec& spec)
{
    stutterFX.prepare(spec.sampleRate, spec.maximumBlockSize);
    stutterFX.setStutterLength(125.0f);  // 125ms buffer
    stutterFX.setTempoSync(true);
    stutterFX.setDivision(0.25f);  // 16th note
    stutterFX.setMix(1.0f);
}

void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    // Update tempo from host
    if (auto* playHead = getPlayHead())
    {
        if (auto position = playHead->getPosition())
        {
            if (position->getBpm())
                stutterFX.setTempo(*position->getBpm());
        }
    }
    
    // Trigger stutter on MIDI note or parameter change
    // stutterFX.trigger(true);
    
    float* leftChannel = buffer.getWritePointer(0);
    float* rightChannel = buffer.getWritePointer(1);
    stutterFX.process(leftChannel, rightChannel, buffer.getNumSamples());
}
"""
}


#############################################################################
# 2. TAPE STOP/START EFFECT
#############################################################################

TAPE_STOP_START = {
    "description": """
    Tape stop/start effect simulates analog tape machine behavior.
    Speed ramps down (stop) or up (start) with pitch following speed.
    """,
    
    "header": """
//==============================================================================
// TapeStopEffect.h
// Tape stop/start speed ramping with pitch control
//==============================================================================

#pragma once
#include <JuceHeader.h>
#include <vector>

class TapeStopEffect
{
public:
    TapeStopEffect();
    ~TapeStopEffect() = default;
    
    void prepare(double sampleRate, int maxBlockSize, int maxBufferSize = 192000);
    void reset();
    
    void process(float* leftChannel, float* rightChannel, int numSamples);
    
    // Control
    void triggerStop(float stopTimeSeconds = 1.0f);
    void triggerStart(float startTimeSeconds = 0.5f);
    void setStopCurve(float curve);     // 0.5=linear, <0.5=fast start, >0.5=slow start
    void setStartCurve(float curve);
    void setMix(float mixAmount);
    
    bool isActive() const { return active; }
    
private:
    std::vector<float> bufferL;
    std::vector<float> bufferR;
    int bufferSize = 0;
    int writePosition = 0;
    double readPosition = 0.0;
    
    double sampleRate = 44100.0;
    bool active = false;
    bool stopping = false;
    bool starting = false;
    
    // Speed ramping
    double currentSpeed = 1.0;
    double targetSpeed = 0.0;
    int rampSamples = 0;
    int rampCounter = 0;
    float stopCurve = 0.5f;
    float startCurve = 0.5f;
    float mix = 1.0f;
    
    // Resampling
    float interpolate(const std::vector<float>& buffer, double position) const;
    double calculateRampSpeed(int counter, int total, float curve, bool isStop) const;
};
""",
    
    "implementation": """
//==============================================================================
// TapeStopEffect.cpp
//==============================================================================

#include "TapeStopEffect.h"
#include <cmath>

TapeStopEffect::TapeStopEffect()
{
}

void TapeStopEffect::prepare(double sampleRate, int maxBlockSize, int maxBufferSize)
{
    this->sampleRate = sampleRate;
    bufferSize = maxBufferSize;
    bufferL.resize(bufferSize, 0.0f);
    bufferR.resize(bufferSize, 0.0f);
    reset();
}

void TapeStopEffect::reset()
{
    std::fill(bufferL.begin(), bufferL.end(), 0.0f);
    std::fill(bufferR.begin(), bufferR.end(), 0.0f);
    writePosition = 0;
    readPosition = 0.0;
    currentSpeed = 1.0;
    active = false;
    stopping = false;
    starting = false;
    rampCounter = 0;
}

void TapeStopEffect::process(float* leftChannel, float* rightChannel, int numSamples)
{
    for (int i = 0; i < numSamples; ++i)
    {
        float inputL = leftChannel[i];
        float inputR = rightChannel[i];
        
        // Write input to circular buffer
        bufferL[writePosition] = inputL;
        bufferR[writePosition] = inputR;
        writePosition = (writePosition + 1) % bufferSize;
        
        float outputL = inputL;
        float outputR = inputR;
        
        if (active)
        {
            // Calculate current speed based on ramp
            if (stopping || starting)
            {
                currentSpeed = calculateRampSpeed(
                    rampCounter, 
                    rampSamples, 
                    stopping ? stopCurve : startCurve,
                    stopping
                );
                rampCounter++;
                
                if (rampCounter >= rampSamples)
                {
                    if (stopping)
                    {
                        stopping = false;
                        active = false;
                        currentSpeed = 1.0;
                    }
                    else if (starting)
                    {
                        starting = false;
                        active = false;
                        currentSpeed = 1.0;
                    }
                }
            }
            
            // Read from buffer with variable speed (resampling)
            if (currentSpeed > 0.001)
            {
                outputL = interpolate(bufferL, readPosition);
                outputR = interpolate(bufferR, readPosition);
                
                // Advance read position based on current speed
                readPosition += currentSpeed;
                
                // Wrap read position
                while (readPosition >= bufferSize)
                    readPosition -= bufferSize;
                while (readPosition < 0)
                    readPosition += bufferSize;
            }
            else
            {
                // Speed is essentially zero, hold last value
                outputL = interpolate(bufferL, readPosition);
                outputR = interpolate(bufferR, readPosition);
            }
        }
        
        // Mix
        leftChannel[i] = inputL * (1.0f - mix) + outputL * mix;
        rightChannel[i] = inputR * (1.0f - mix) + outputR * mix;
    }
}

void TapeStopEffect::triggerStop(float stopTimeSeconds)
{
    active = true;
    stopping = true;
    starting = false;
    currentSpeed = 1.0;
    readPosition = static_cast<double>((writePosition - 1 + bufferSize) % bufferSize);
    rampSamples = static_cast<int>(stopTimeSeconds * sampleRate);
    rampCounter = 0;
}

void TapeStopEffect::triggerStart(float startTimeSeconds)
{
    active = true;
    starting = true;
    stopping = false;
    currentSpeed = 0.0;
    readPosition = static_cast<double>((writePosition - 1 + bufferSize) % bufferSize);
    rampSamples = static_cast<int>(startTimeSeconds * sampleRate);
    rampCounter = 0;
}

void TapeStopEffect::setStopCurve(float curve)
{
    stopCurve = juce::jlimit(0.1f, 2.0f, curve);
}

void TapeStopEffect::setStartCurve(float curve)
{
    startCurve = juce::jlimit(0.1f, 2.0f, curve);
}

void TapeStopEffect::setMix(float mixAmount)
{
    mix = juce::jlimit(0.0f, 1.0f, mixAmount);
}

float TapeStopEffect::interpolate(const std::vector<float>& buffer, double position) const
{
    // Cubic interpolation for smooth pitch shifting
    int index0 = static_cast<int>(std::floor(position));
    double frac = position - index0;
    
    int index1 = (index0 + 1) % bufferSize;
    int indexMinus1 = (index0 - 1 + bufferSize) % bufferSize;
    int index2 = (index0 + 2) % bufferSize;
    
    float y0 = buffer[indexMinus1];
    float y1 = buffer[index0];
    float y2 = buffer[index1];
    float y3 = buffer[index2];
    
    // 4-point cubic interpolation
    float c0 = y1;
    float c1 = 0.5f * (y2 - y0);
    float c2 = y0 - 2.5f * y1 + 2.0f * y2 - 0.5f * y3;
    float c3 = 0.5f * (y3 - y0) + 1.5f * (y1 - y2);
    
    return ((c3 * frac + c2) * frac + c1) * frac + c0;
}

double TapeStopEffect::calculateRampSpeed(int counter, int total, float curve, bool isStop) const
{
    if (total <= 0) return isStop ? 0.0 : 1.0;
    
    // Normalized position in ramp (0 to 1)
    double t = static_cast<double>(counter) / static_cast<double>(total);
    t = juce::jlimit(0.0, 1.0, t);
    
    // Apply curve (power function)
    double curved = std::pow(t, static_cast<double>(curve));
    
    if (isStop)
    {
        // Ramp from 1.0 to 0.0
        return 1.0 - curved;
    }
    else
    {
        // Ramp from 0.0 to 1.0
        return curved;
    }
}
""",
    
    "usage": """
// Usage in plugin:
TapeStopEffect tapeStop;

void prepare(const juce::dsp::ProcessSpec& spec)
{
    tapeStop.prepare(spec.sampleRate, spec.maximumBlockSize);
    tapeStop.setStopCurve(0.7f);  // Exponential slow-down
    tapeStop.setMix(1.0f);
}

void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    // Trigger on button press or MIDI
    if (stopButtonPressed)
        tapeStop.triggerStop(1.5f);  // 1.5 second stop
    
    if (startButtonPressed)
        tapeStop.triggerStart(0.5f);  // 0.5 second start
    
    float* leftChannel = buffer.getWritePointer(0);
    float* rightChannel = buffer.getWritePointer(1);
    tapeStop.process(leftChannel, rightChannel, buffer.getNumSamples());
}
"""
}


#############################################################################
# 3. RETRIGGER PATTERN EFFECT
#############################################################################

RETRIGGER_PATTERN = {
    "description": """
    Retrigger effect with pattern sequencing. Creates gate-style rhythmic effects
    with programmable patterns.
    """,
    
    "header": """
//==============================================================================
// RetriggerEffect.h
// Pattern-based retriggering with gate sequencing
//==============================================================================

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <array>

class RetriggerEffect
{
public:
    RetriggerEffect();
    ~RetriggerEffect() = default;
    
    void prepare(double sampleRate, int maxBlockSize);
    void reset();
    
    void process(float* leftChannel, float* rightChannel, int numSamples);
    
    // Pattern control
    void setPattern(const std::vector<bool>& gatePattern);  // True = play, False = mute
    void setPatternLength(int steps);                       // 4, 8, 16, 32 steps
    void setStepDuration(float durationMs);                 // Duration per step
    void setTempoSync(bool shouldSync);
    void setTempo(double bpm);
    void setDivision(float division);  // 1.0 = quarter note, 0.5 = eighth, etc
    void setMix(float mixAmount);
    void setGateSmoothing(float smoothingMs);  // Smooth gate transitions
    
    void enable(bool shouldEnable);
    bool isEnabled() const { return enabled; }
    
private:
    std::vector<bool> pattern;
    int patternLength = 16;
    int currentStep = 0;
    
    double sampleRate = 44100.0;
    bool enabled = false;
    bool tempoSync = false;
    double currentBPM = 120.0;
    float tempoDivision = 0.25f;
    float stepDurationMs = 62.5f;  // 16th note at 120 BPM
    int samplesPerStep = 0;
    int stepCounter = 0;
    
    float mix = 1.0f;
    float currentGain = 1.0f;
    float targetGain = 1.0f;
    float gateSmoothingMs = 5.0f;
    int smoothingSamples = 0;
    
    void updateStepDuration();
    void advanceStep();
};
""",
    
    "implementation": """
//==============================================================================
// RetriggerEffect.cpp
//==============================================================================

#include "RetriggerEffect.h"
#include <cmath>

RetriggerEffect::RetriggerEffect()
{
    // Default pattern: alternating 16th notes
    pattern = {true, false, true, false, true, false, true, false,
               true, false, true, false, true, false, true, false};
    patternLength = 16;
}

void RetriggerEffect::prepare(double sampleRate, int maxBlockSize)
{
    this->sampleRate = sampleRate;
    updateStepDuration();
    reset();
}

void RetriggerEffect::reset()
{
    currentStep = 0;
    stepCounter = 0;
    currentGain = 1.0f;
    targetGain = 1.0f;
}

void RetriggerEffect::process(float* leftChannel, float* rightChannel, int numSamples)
{
    if (!enabled)
    {
        return;  // Pass through
    }
    
    for (int i = 0; i < numSamples; ++i)
    {
        // Check if we need to advance to next step
        if (stepCounter >= samplesPerStep)
        {
            advanceStep();
            stepCounter = 0;
        }
        
        // Smooth gain transitions
        if (std::abs(currentGain - targetGain) > 0.001f)
        {
            float gainSlew = 1.0f / static_cast<float>(smoothingSamples);
            if (currentGain < targetGain)
                currentGain = std::min(currentGain + gainSlew, targetGain);
            else
                currentGain = std::max(currentGain - gainSlew, targetGain);
        }
        
        // Apply gate
        float gateGain = currentGain * mix + (1.0f - mix);
        leftChannel[i] *= gateGain;
        rightChannel[i] *= gateGain;
        
        stepCounter++;
    }
}

void RetriggerEffect::setPattern(const std::vector<bool>& gatePattern)
{
    pattern = gatePattern;
    patternLength = static_cast<int>(pattern.size());
    if (currentStep >= patternLength)
        currentStep = 0;
}

void RetriggerEffect::setPatternLength(int steps)
{
    patternLength = juce::jlimit(2, 64, steps);
    pattern.resize(patternLength, true);
    if (currentStep >= patternLength)
        currentStep = 0;
}

void RetriggerEffect::setStepDuration(float durationMs)
{
    stepDurationMs = juce::jlimit(10.0f, 1000.0f, durationMs);
    if (!tempoSync)
        updateStepDuration();
}

void RetriggerEffect::setTempoSync(bool shouldSync)
{
    tempoSync = shouldSync;
    updateStepDuration();
}

void RetriggerEffect::setTempo(double bpm)
{
    currentBPM = bpm;
    if (tempoSync)
        updateStepDuration();
}

void RetriggerEffect::setDivision(float division)
{
    tempoDivision = division;
    if (tempoSync)
        updateStepDuration();
}

void RetriggerEffect::setMix(float mixAmount)
{
    mix = juce::jlimit(0.0f, 1.0f, mixAmount);
}

void RetriggerEffect::setGateSmoothing(float smoothingMs)
{
    gateSmoothingMs = juce::jlimit(1.0f, 50.0f, smoothingMs);
    smoothingSamples = static_cast<int>((gateSmoothingMs / 1000.0f) * sampleRate);
    smoothingSamples = std::max(1, smoothingSamples);
}

void RetriggerEffect::enable(bool shouldEnable)
{
    enabled = shouldEnable;
    if (enabled)
    {
        currentStep = 0;
        stepCounter = 0;
    }
}

void RetriggerEffect::updateStepDuration()
{
    if (tempoSync)
    {
        double beatsPerSecond = currentBPM / 60.0;
        double secondsPerBeat = 1.0 / beatsPerSecond;
        double secondsPerDivision = secondsPerBeat * tempoDivision;
        samplesPerStep = static_cast<int>(secondsPerDivision * sampleRate);
    }
    else
    {
        samplesPerStep = static_cast<int>((stepDurationMs / 1000.0f) * sampleRate);
    }
    
    samplesPerStep = std::max(64, samplesPerStep);
}

void RetriggerEffect::advanceStep()
{
    currentStep = (currentStep + 1) % patternLength;
    
    // Set target gain based on pattern
    if (currentStep < pattern.size())
    {
        targetGain = pattern[currentStep] ? 1.0f : 0.0f;
    }
    else
    {
        targetGain = 1.0f;  // Failsafe
    }
}
""",
    
    "usage": """
// Usage:
RetriggerEffect retrigger;

void prepare(const juce::dsp::ProcessSpec& spec)
{
    retrigger.prepare(spec.sampleRate, spec.maximumBlockSize);
    
    // Create custom pattern: 16th note triplets
    std::vector<bool> pattern = {
        true, false, false,  true, false, false,
        true, false, false,  true, false, false,
        true, false, false,  true
    };
    retrigger.setPattern(pattern);
    retrigger.setTempoSync(true);
    retrigger.setDivision(0.25f);  // 16th notes
    retrigger.setGateSmoothing(5.0f);  // 5ms smoothing
    retrigger.enable(true);
}

// Common patterns:
// Alternating: {true, false, true, false, ...}
// Triplets: {true, false, false, true, false, false, ...}
// Gallop: {true, false, true, true, false, true, ...}
// Random: Generate randomly for glitch effects
"""
}


#############################################################################
# 4. BIT CRUSHER EFFECT
#############################################################################

BIT_CRUSHER = {
    "description": """
    Bit crusher reduces sample rate and bit depth for lo-fi digital distortion.
    Features sample rate reduction and bit depth quantization.
    """,
    
    "header": """
//==============================================================================
// BitCrusher.h
// Sample rate and bit depth reduction for lo-fi effects
//==============================================================================

#pragma once
#include <JuceHeader.h>
#include <cmath>

class BitCrusher
{
public:
    BitCrusher() = default;
    ~BitCrusher() = default;
    
    void prepare(double sampleRate, int maxBlockSize);
    void reset();
    
    void process(float* leftChannel, float* rightChannel, int numSamples);
    
    // Parameters
    void setSampleRateReduction(float factor);  // 1.0 = no reduction, 32.0 = heavy reduction
    void setBitDepth(float bits);               // 1-16 bits
    void setMix(float mixAmount);
    void setDither(bool shouldDither);          // Add dither to reduce quantization noise
    
private:
    double sampleRate = 44100.0;
    
    // Sample rate reduction
    float reductionFactor = 1.0f;
    int holdSamples = 1;
    int holdCounter = 0;
    float heldSampleL = 0.0f;
    float heldSampleR = 0.0f;
    
    // Bit depth reduction
    float bitDepth = 16.0f;
    float quantizationStep = 1.0f;
    bool enableDither = false;
    
    float mix = 1.0f;
    
    // Random number generation for dither
    juce::Random random;
    
    float quantize(float input, float step, bool useDither);
    void updateQuantizationStep();
};
""",
    
    "implementation": """
//==============================================================================
// BitCrusher.cpp
//==============================================================================

#include "BitCrusher.h"

void BitCrusher::prepare(double sampleRate, int maxBlockSize)
{
    this->sampleRate = sampleRate;
    reset();
}

void BitCrusher::reset()
{
    holdCounter = 0;
    heldSampleL = 0.0f;
    heldSampleR = 0.0f;
    updateQuantizationStep();
}

void BitCrusher::process(float* leftChannel, float* rightChannel, int numSamples)
{
    for (int i = 0; i < numSamples; ++i)
    {
        float inputL = leftChannel[i];
        float inputR = rightChannel[i];
        
        // Sample rate reduction (sample and hold)
        if (holdCounter == 0)
        {
            heldSampleL = inputL;
            heldSampleR = inputR;
        }
        
        holdCounter++;
        if (holdCounter >= holdSamples)
            holdCounter = 0;
        
        // Bit depth reduction (quantization)
        float crushedL = quantize(heldSampleL, quantizationStep, enableDither);
        float crushedR = quantize(heldSampleR, quantizationStep, enableDither);
        
        // Mix
        leftChannel[i] = inputL * (1.0f - mix) + crushedL * mix;
        rightChannel[i] = inputR * (1.0f - mix) + crushedR * mix;
    }
}

void BitCrusher::setSampleRateReduction(float factor)
{
    reductionFactor = juce::jlimit(1.0f, 100.0f, factor);
    holdSamples = static_cast<int>(reductionFactor);
    holdSamples = std::max(1, holdSamples);
}

void BitCrusher::setBitDepth(float bits)
{
    bitDepth = juce::jlimit(1.0f, 16.0f, bits);
    updateQuantizationStep();
}

void BitCrusher::setMix(float mixAmount)
{
    mix = juce::jlimit(0.0f, 1.0f, mixAmount);
}

void BitCrusher::setDither(bool shouldDither)
{
    enableDither = shouldDither;
}

float BitCrusher::quantize(float input, float step, bool useDither)
{
    if (step < 0.00001f)
        return input;
    
    float dither = 0.0f;
    if (useDither)
    {
        // Triangular dither
        dither = (random.nextFloat() - 0.5f + random.nextFloat() - 0.5f) * step * 0.5f;
    }
    
    float dithered = input + dither;
    float quantized = std::round(dithered / step) * step;
    
    // Clamp to valid range
    return juce::jlimit(-1.0f, 1.0f, quantized);
}

void BitCrusher::updateQuantizationStep()
{
    // Calculate quantization step based on bit depth
    // For N bits, we have 2^N levels between -1 and +1
    int levels = static_cast<int>(std::pow(2.0f, bitDepth));
    quantizationStep = 2.0f / static_cast<float>(levels);
}
""",
    
    "usage": """
// Usage:
BitCrusher crusher;

void prepare(const juce::dsp::ProcessSpec& spec)
{
    crusher.prepare(spec.sampleRate, spec.maximumBlockSize);
    crusher.setSampleRateReduction(8.0f);  // Reduce by 8x
    crusher.setBitDepth(8.0f);              // 8-bit quantization
    crusher.setDither(true);                // Add dither
    crusher.setMix(0.75f);                  // 75% wet
}

void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    float* leftChannel = buffer.getWritePointer(0);
    float* rightChannel = buffer.getWritePointer(1);
    crusher.process(leftChannel, rightChannel, buffer.getNumSamples());
}

// Parameter ranges:
// Sample rate reduction: 1.0 (none) to 32.0+ (extreme)
// Bit depth: 1.0 (extreme) to 16.0 (minimal)
"""
}


#############################################################################
# 5. BUFFER SHUFFLING / GRANULAR GLITCH
#############################################################################

BUFFER_SHUFFLING = {
    "description": """
    Buffer shuffling effect slices audio into grains and reorders them randomly
    or according to patterns. Creates granular glitch effects.
    """,
    
    "header": """
//==============================================================================
// BufferShuffler.h
// Granular buffer shuffling and slice reordering
//==============================================================================

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <algorithm>

class BufferShuffler
{
public:
    BufferShuffler();
    ~BufferShuffler() = default;
    
    void prepare(double sampleRate, int maxBlockSize);
    void reset();
    
    void process(float* leftChannel, float* rightChannel, int numSamples);
    
    // Parameters
    void setBufferLength(float lengthMs);       // Total buffer length
    void setSliceCount(int numSlices);          // Number of slices (grains)
    void setShuffleAmount(float amount);        // 0.0 = no shuffle, 1.0 = full random
    void setShuffleRate(float rateHz);          // How often to reshuffle
    void setGrainEnvelope(bool useEnvelope);    // Apply envelope to each grain
    void setReverse(bool shouldReverse);        // Reverse some slices
    void setReverseProb(float probability);     // Probability of reversing a slice
    void setMix(float mixAmount);
    
    void trigger();  // Trigger new shuffle
    
private:
    struct Slice
    {
        int startSample = 0;
        int length = 0;
        int playOrder = 0;
        bool reversed = false;
    };
    
    std::vector<float> bufferL;
    std::vector<float> bufferR;
    int bufferSize = 0;
    int writePosition = 0;
    
    std::vector<Slice> slices;
    int currentSlice = 0;
    int slicePlayPosition = 0;
    
    double sampleRate = 44100.0;
    float bufferLengthMs = 500.0f;
    int numSlices = 16;
    float shuffleAmount = 1.0f;
    float shuffleRateHz = 2.0f;
    bool useGrainEnvelope = true;
    bool enableReverse = false;
    float reverseProbability = 0.5f;
    float mix = 1.0f;
    
    int samplesUntilShuffle = 0;
    juce::Random random;
    
    void updateBufferSize();
    void createSlices();
    void shuffleSlices();
    float getGrainEnvelope(int position, int length) const;
};
""",
    
    "implementation": """
//==============================================================================
// BufferShuffler.cpp
//==============================================================================

#include "BufferShuffler.h"
#include <cmath>

BufferShuffler::BufferShuffler()
{
}

void BufferShuffler::prepare(double sampleRate, int maxBlockSize)
{
    this->sampleRate = sampleRate;
    updateBufferSize();
    createSlices();
    reset();
}

void BufferShuffler::reset()
{
    std::fill(bufferL.begin(), bufferL.end(), 0.0f);
    std::fill(bufferR.begin(), bufferR.end(), 0.0f);
    writePosition = 0;
    currentSlice = 0;
    slicePlayPosition = 0;
    samplesUntilShuffle = static_cast<int>(sampleRate / shuffleRateHz);
}

void BufferShuffler::process(float* leftChannel, float* rightChannel, int numSamples)
{
    for (int i = 0; i < numSamples; ++i)
    {
        float inputL = leftChannel[i];
        float inputR = rightChannel[i];
        
        // Write to circular buffer
        bufferL[writePosition] = inputL;
        bufferR[writePosition] = inputR;
        writePosition = (writePosition + 1) % bufferSize;
        
        // Check if we need to reshuffle
        samplesUntilShuffle--;
        if (samplesUntilShuffle <= 0)
        {
            shuffleSlices();
            samplesUntilShuffle = static_cast<int>(sampleRate / shuffleRateHz);
            currentSlice = 0;
            slicePlayPosition = 0;
        }
        
        // Read from shuffled buffer
        if (currentSlice < slices.size())
        {
            const Slice& slice = slices[currentSlice];
            
            // Calculate read position
            int readPos;
            if (slice.reversed)
            {
                readPos = slice.startSample + (slice.length - 1 - slicePlayPosition);
            }
            else
            {
                readPos = slice.startSample + slicePlayPosition;
            }
            
            readPos = readPos % bufferSize;
            if (readPos < 0) readPos += bufferSize;
            
            float outputL = bufferL[readPos];
            float outputR = bufferR[readPos];
            
            // Apply grain envelope if enabled
            if (useGrainEnvelope)
            {
                float envelope = getGrainEnvelope(slicePlayPosition, slice.length);
                outputL *= envelope;
                outputR *= envelope;
            }
            
            // Mix
            leftChannel[i] = inputL * (1.0f - mix) + outputL * mix;
            rightChannel[i] = inputR * (1.0f - mix) + outputR * mix;
            
            // Advance slice position
            slicePlayPosition++;
            if (slicePlayPosition >= slice.length)
            {
                currentSlice++;
                slicePlayPosition = 0;
                
                // Loop back to start if we've played all slices
                if (currentSlice >= slices.size())
                {
                    currentSlice = 0;
                }
            }
        }
        else
        {
            // Fallback: pass through
            leftChannel[i] = inputL;
            rightChannel[i] = inputR;
        }
    }
}

void BufferShuffler::setBufferLength(float lengthMs)
{
    bufferLengthMs = juce::jlimit(50.0f, 5000.0f, lengthMs);
    updateBufferSize();
    createSlices();
}

void BufferShuffler::setSliceCount(int numSlices_)
{
    numSlices = juce::jlimit(2, 128, numSlices_);
    createSlices();
}

void BufferShuffler::setShuffleAmount(float amount)
{
    shuffleAmount = juce::jlimit(0.0f, 1.0f, amount);
}

void BufferShuffler::setShuffleRate(float rateHz)
{
    shuffleRateHz = juce::jlimit(0.1f, 50.0f, rateHz);
}

void BufferShuffler::setGrainEnvelope(bool useEnvelope)
{
    useGrainEnvelope = useEnvelope;
}

void BufferShuffler::setReverse(bool shouldReverse)
{
    enableReverse = shouldReverse;
}

void BufferShuffler::setReverseProb(float probability)
{
    reverseProbability = juce::jlimit(0.0f, 1.0f, probability);
}

void BufferShuffler::setMix(float mixAmount)
{
    mix = juce::jlimit(0.0f, 1.0f, mixAmount);
}

void BufferShuffler::trigger()
{
    shuffleSlices();
    currentSlice = 0;
    slicePlayPosition = 0;
}

void BufferShuffler::updateBufferSize()
{
    bufferSize = static_cast<int>((bufferLengthMs / 1000.0f) * sampleRate);
    bufferL.resize(bufferSize, 0.0f);
    bufferR.resize(bufferSize, 0.0f);
}

void BufferShuffler::createSlices()
{
    slices.clear();
    
    if (numSlices <= 0 || bufferSize <= 0)
        return;
    
    int samplesPerSlice = bufferSize / numSlices;
    
    for (int i = 0; i < numSlices; ++i)
    {
        Slice slice;
        slice.startSample = i * samplesPerSlice;
        slice.length = samplesPerSlice;
        slice.playOrder = i;
        slice.reversed = false;
        slices.push_back(slice);
    }
    
    // Initial shuffle
    shuffleSlices();
}

void BufferShuffler::shuffleSlices()
{
    if (shuffleAmount < 0.01f)
        return;  // No shuffling
    
    // Create a vector of original positions
    std::vector<int> positions;
    for (int i = 0; i < numSlices; ++i)
        positions.push_back(i);
    
    // Shuffle positions based on shuffle amount
    for (int i = numSlices - 1; i > 0; --i)
    {
        if (random.nextFloat() < shuffleAmount)
        {
            int j = random.nextInt(i + 1);
            std::swap(positions[i], positions[j]);
        }
    }
    
    // Apply shuffled positions
    for (int i = 0; i < numSlices && i < slices.size(); ++i)
    {
        slices[i].playOrder = positions[i];
        
        // Randomly reverse some slices
        if (enableReverse && random.nextFloat() < reverseProbability)
            slices[i].reversed = true;
        else
            slices[i].reversed = false;
    }
    
    // Sort slices by play order
    std::sort(slices.begin(), slices.end(), 
              [](const Slice& a, const Slice& b) { return a.playOrder < b.playOrder; });
}

float BufferShuffler::getGrainEnvelope(int position, int length) const
{
    if (length <= 0)
        return 1.0f;
    
    // Hann window envelope
    float phase = static_cast<float>(position) / static_cast<float>(length);
    return 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * phase));
}
""",
    
    "usage": """
// Usage:
BufferShuffler shuffler;

void prepare(const juce::dsp::ProcessSpec& spec)
{
    shuffler.prepare(spec.sampleRate, spec.maximumBlockSize);
    shuffler.setBufferLength(250.0f);    // 250ms buffer
    shuffler.setSliceCount(16);          // 16 grains
    shuffler.setShuffleAmount(0.8f);     // 80% shuffle intensity
    shuffler.setShuffleRate(4.0f);       // Reshuffle 4 times per second
    shuffler.setGrainEnvelope(true);     // Smooth grain transitions
    shuffler.setReverse(true);           // Enable random reversing
    shuffler.setReverseProb(0.3f);       // 30% chance of reverse
    shuffler.setMix(1.0f);
}

void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    float* leftChannel = buffer.getWritePointer(0);
    float* rightChannel = buffer.getWritePointer(1);
    shuffler.process(leftChannel, rightChannel, buffer.getNumSamples());
}

// Can trigger manual reshuffle on MIDI or button:
// shuffler.trigger();
"""
}


#############################################################################
# COMBINED GLITCH PROCESSOR
#############################################################################

COMBINED_GLITCH_PROCESSOR = {
    "description": """
    Combined glitch processor that integrates all effects into a single
    processing chain with routing and effect selection.
    """,
    
    "header": """
//==============================================================================
// GlitchProcessor.h
// Combined glitch effect processor with multiple effects
//==============================================================================

#pragma once
#include "StutterEffect.h"
#include "TapeStopEffect.h"
#include "RetriggerEffect.h"
#include "BitCrusher.h"
#include "BufferShuffler.h"

class GlitchProcessor
{
public:
    enum EffectType
    {
        None = 0,
        Stutter,
        TapeStop,
        TapeStart,
        Retrigger,
        BitCrush,
        BufferShuffle
    };
    
    GlitchProcessor();
    ~GlitchProcessor() = default;
    
    void prepare(double sampleRate, int maxBlockSize);
    void reset();
    
    void processBlock(juce::AudioBuffer<float>& buffer);
    
    // Effect selection and triggering
    void setActiveEffect(EffectType effect);
    void triggerEffect();
    
    // Individual effect access
    StutterEffect& getStutter() { return stutter; }
    TapeStopEffect& getTapeStop() { return tapeStop; }
    RetriggerEffect& getRetrigger() { return retrigger; }
    BitCrusher& getBitCrusher() { return bitCrusher; }
    BufferShuffler& getBufferShuffler() { return shuffler; }
    
    // Global parameters
    void setTempo(double bpm);
    void setMasterMix(float mixAmount);
    
private:
    StutterEffect stutter;
    TapeStopEffect tapeStop;
    RetriggerEffect retrigger;
    BitCrusher bitCrusher;
    BufferShuffler shuffler;
    
    EffectType activeEffect = None;
    float masterMix = 1.0f;
    double currentBPM = 120.0;
};
""",
    
    "implementation": """
//==============================================================================
// GlitchProcessor.cpp
//==============================================================================

#include "GlitchProcessor.h"

GlitchProcessor::GlitchProcessor()
{
}

void GlitchProcessor::prepare(double sampleRate, int maxBlockSize)
{
    stutter.prepare(sampleRate, maxBlockSize);
    tapeStop.prepare(sampleRate, maxBlockSize);
    retrigger.prepare(sampleRate, maxBlockSize);
    bitCrusher.prepare(sampleRate, maxBlockSize);
    shuffler.prepare(sampleRate, maxBlockSize);
}

void GlitchProcessor::reset()
{
    stutter.reset();
    tapeStop.reset();
    retrigger.reset();
    bitCrusher.reset();
    shuffler.reset();
}

void GlitchProcessor::processBlock(juce::AudioBuffer<float>& buffer)
{
    const int numSamples = buffer.getNumSamples();
    const int numChannels = buffer.getNumChannels();
    
    if (numChannels < 2)
        return;
    
    float* leftChannel = buffer.getWritePointer(0);
    float* rightChannel = buffer.getWritePointer(1);
    
    // Route to active effect
    switch (activeEffect)
    {
        case Stutter:
            stutter.process(leftChannel, rightChannel, numSamples);
            break;
            
        case TapeStop:
        case TapeStart:
            tapeStop.process(leftChannel, rightChannel, numSamples);
            break;
            
        case Retrigger:
            retrigger.process(leftChannel, rightChannel, numSamples);
            break;
            
        case BitCrush:
            bitCrusher.process(leftChannel, rightChannel, numSamples);
            break;
            
        case BufferShuffle:
            shuffler.process(leftChannel, rightChannel, numSamples);
            break;
            
        case None:
        default:
            // Pass through
            break;
    }
}

void GlitchProcessor::setActiveEffect(EffectType effect)
{
    activeEffect = effect;
}

void GlitchProcessor::triggerEffect()
{
    switch (activeEffect)
    {
        case Stutter:
            stutter.trigger(true);
            break;
            
        case TapeStop:
            tapeStop.triggerStop(1.0f);
            break;
            
        case TapeStart:
            tapeStop.triggerStart(0.5f);
            break;
            
        case Retrigger:
            retrigger.enable(true);
            break;
            
        case BufferShuffle:
            shuffler.trigger();
            break;
            
        default:
            break;
    }
}

void GlitchProcessor::setTempo(double bpm)
{
    currentBPM = bpm;
    stutter.setTempo(bpm);
    retrigger.setTempo(bpm);
}

void GlitchProcessor::setMasterMix(float mixAmount)
{
    masterMix = juce::jlimit(0.0f, 1.0f, mixAmount);
    stutter.setMix(masterMix);
    tapeStop.setMix(masterMix);
    retrigger.setMix(masterMix);
    bitCrusher.setMix(masterMix);
    shuffler.setMix(masterMix);
}
"""
}


class GlitchEffectsKnowledgeBase:
    """Knowledge base for glitch and creative effects."""
    
    def __init__(self):
        self.stutter = STUTTER_EFFECT
        self.tape_stop = TAPE_STOP_START
        self.retrigger = RETRIGGER_PATTERN
        self.bit_crusher = BIT_CRUSHER
        self.buffer_shuffle = BUFFER_SHUFFLING
        self.combined = COMBINED_GLITCH_PROCESSOR
    
    def get_stutter_effect(self):
        """Get stutter/buffer retrigger implementation."""
        return self.stutter
    
    def get_tape_stop_effect(self):
        """Get tape stop/start implementation."""
        return self.tape_stop
    
    def get_retrigger_effect(self):
        """Get retrigger pattern sequencer."""
        return self.retrigger
    
    def get_bit_crusher(self):
        """Get bit crushing implementation."""
        return self.bit_crusher
    
    def get_buffer_shuffle(self):
        """Get granular buffer shuffling."""
        return self.buffer_shuffle
    
    def get_combined_processor(self):
        """Get combined glitch processor."""
        return self.combined
    
    def list_effects(self):
        """List all available glitch effects."""
        return [
            "stutter",
            "tape_stop",
            "retrigger",
            "bit_crusher",
            "buffer_shuffle"
        ]


# Export all components
__all__ = [
    'GLITCH_FX_KB',
    'STUTTER_EFFECT',
    'TAPE_STOP_START',
    'RETRIGGER_PATTERN',
    'BIT_CRUSHER',
    'BUFFER_SHUFFLING',
    'COMBINED_GLITCH_PROCESSOR',
    'GlitchEffectsKnowledgeBase'
]
