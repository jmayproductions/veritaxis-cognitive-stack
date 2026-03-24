/*
  ==============================================================================
   
   ADVANCED MODULATION SYSTEMS - Production-Ready JUCE Implementation
   
   Comprehensive modulation architecture featuring:
   - Flexible 8×8 modulation matrix with bipolar/unipolar routing
   - Multi-shape LFO systems with tempo sync and phase control
   - Advanced envelope generators (ADSR, AHDSR, MSEG) with curves
   - Modulation effects (Ring mod, AM/FM, PWM, Phase mod)
   
   Author: VST Development System
   Date: January 2026
   
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include <array>
#include <vector>
#include <functional>
#include <cmath>

namespace ModulationSystems
{

//==============================================================================
// MODULATION SOURCE TYPES
//==============================================================================

enum class ModulationSourceType
{
    None = 0,
    LFO1,
    LFO2,
    LFO3,
    LFO4,
    Envelope1,
    Envelope2,
    Envelope3,
    Envelope4,
    VelocityMod,
    ModWheel,
    Aftertouch,
    KeyTracking,
    RandomMod,
    StepSequencer,
    ExternalCV1,
    ExternalCV2,
    NumSources
};

enum class ModulationDestination
{
    None = 0,
    OscillatorPitch,
    OscillatorPWM,
    OscillatorWaveform,
    FilterCutoff,
    FilterResonance,
    FilterDrive,
    Amplitude,
    Pan,
    LFORate,
    LFOAmount,
    EnvelopeAttack,
    EnvelopeDecay,
    EnvelopeRelease,
    EffectMix,
    PhaseMod,
    FrequencyMod,
    RingModAmount,
    NumDestinations
};

//==============================================================================
// LFO WAVE SHAPES
//==============================================================================

enum class LFOWaveShape
{
    Sine = 0,
    Triangle,
    Sawtooth,
    Square,
    RandomSH,      // Sample & Hold
    RandomSmooth,  // Smoothed Random
    Exponential,
    Logarithmic,
    NumShapes
};

//==============================================================================
// ENVELOPE TYPES
//==============================================================================

enum class EnvelopeType
{
    ADSR = 0,      // Attack, Decay, Sustain, Release
    AHDSR,         // Attack, Hold, Decay, Sustain, Release
    MSEG,          // Multi-Segment Envelope Generator
    NumTypes
};

enum class EnvelopeStage
{
    Idle,
    Attack,
    Hold,
    Decay,
    Sustain,
    Release
};

//==============================================================================
// CURVE TYPES FOR ENVELOPES
//==============================================================================

enum class CurveType
{
    Linear = 0,
    Exponential,
    Logarithmic,
    SCurve,
    Custom
};

//==============================================================================
// LFO SYSTEM - Advanced Low Frequency Oscillator
//==============================================================================

class AdvancedLFO
{
public:
    AdvancedLFO()
        : phase(0.0)
        , frequency(1.0)
        , amplitude(1.0)
        , phaseOffset(0.0)
        , currentShape(LFOWaveShape::Sine)
        , tempoSync(false)
        , syncDivision(1.0)
        , keyTracking(false)
        , keyTrackAmount(0.0)
        , bipolar(true)
        , smoothing(0.0)
        , sampleRate(44100.0)
        , randomValue(0.0)
        , smoothedRandom(0.0)
    {
        random.setSeedRandomly();
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setFrequency(double freq)
    {
        frequency = juce::jlimit(0.001, 100.0, freq);
    }
    
    void setAmplitude(double amp)
    {
        amplitude = juce::jlimit(0.0, 1.0, amp);
    }
    
    void setPhaseOffset(double offset)
    {
        phaseOffset = std::fmod(offset, 1.0);
    }
    
    void setShape(LFOWaveShape shape)
    {
        currentShape = shape;
    }
    
    void setTempoSync(bool sync, double bpm = 120.0, double division = 1.0)
    {
        tempoSync = sync;
        if (tempoSync)
        {
            // division: 1.0 = quarter note, 0.5 = eighth, 2.0 = half note, etc.
            syncDivision = division;
            frequency = (bpm / 60.0) * division;
        }
    }
    
    void setKeyTracking(bool enabled, double amount)
    {
        keyTracking = enabled;
        keyTrackAmount = amount;
    }
    
    void setBipolar(bool isBipolar)
    {
        bipolar = isBipolar;
    }
    
    void setSmoothing(double smoothAmount)
    {
        smoothing = juce::jlimit(0.0, 0.999, smoothAmount);
    }
    
    void reset()
    {
        phase = 0.0;
        randomValue = 0.0;
        smoothedRandom = 0.0;
    }
    
    void triggerNote(int midiNote)
    {
        if (keyTracking)
        {
            // Adjust frequency based on MIDI note
            double noteFreq = 440.0 * std::pow(2.0, (midiNote - 69) / 12.0);
            frequency *= (1.0 + keyTrackAmount * (noteFreq / 440.0 - 1.0));
        }
    }
    
    double process()
    {
        double output = 0.0;
        double adjustedPhase = std::fmod(phase + phaseOffset, 1.0);
        
        switch (currentShape)
        {
            case LFOWaveShape::Sine:
                output = std::sin(adjustedPhase * 2.0 * juce::MathConstants<double>::pi);
                break;
                
            case LFOWaveShape::Triangle:
                output = 2.0 * std::abs(2.0 * adjustedPhase - 1.0) - 1.0;
                break;
                
            case LFOWaveShape::Sawtooth:
                output = 2.0 * adjustedPhase - 1.0;
                break;
                
            case LFOWaveShape::Square:
                output = adjustedPhase < 0.5 ? 1.0 : -1.0;
                break;
                
            case LFOWaveShape::RandomSH:
                // Sample & Hold: update at cycle boundaries
                if (phase < (frequency / sampleRate))
                {
                    randomValue = random.nextDouble() * 2.0 - 1.0;
                }
                output = randomValue;
                break;
                
            case LFOWaveShape::RandomSmooth:
                // Smoothed random
                if (phase < (frequency / sampleRate))
                {
                    randomValue = random.nextDouble() * 2.0 - 1.0;
                }
                smoothedRandom += (randomValue - smoothedRandom) * 0.01;
                output = smoothedRandom;
                break;
                
            case LFOWaveShape::Exponential:
                output = std::pow(adjustedPhase, 2.0) * 2.0 - 1.0;
                break;
                
            case LFOWaveShape::Logarithmic:
                output = std::log(adjustedPhase + 0.01) / std::log(1.01) * 2.0 - 1.0;
                break;
                
            default:
                output = 0.0;
        }
        
        // Apply amplitude
        output *= amplitude;
        
        // Convert to unipolar if needed
        if (!bipolar)
        {
            output = (output + 1.0) * 0.5;
        }
        
        // Apply smoothing
        if (smoothing > 0.0)
        {
            static double lastOutput = 0.0;
            output = lastOutput + (output - lastOutput) * (1.0 - smoothing);
            lastOutput = output;
        }
        
        // Advance phase
        phase += frequency / sampleRate;
        while (phase >= 1.0)
            phase -= 1.0;
        
        return output;
    }
    
private:
    double phase;
    double frequency;
    double amplitude;
    double phaseOffset;
    LFOWaveShape currentShape;
    bool tempoSync;
    double syncDivision;
    bool keyTracking;
    double keyTrackAmount;
    bool bipolar;
    double smoothing;
    double sampleRate;
    double randomValue;
    double smoothedRandom;
    juce::Random random;
};

//==============================================================================
// ADVANCED ENVELOPE GENERATOR
//==============================================================================

class AdvancedEnvelope
{
public:
    AdvancedEnvelope()
        : currentStage(EnvelopeStage::Idle)
        , currentValue(0.0)
        , attackTime(0.01)
        , holdTime(0.0)
        , decayTime(0.3)
        , sustainLevel(0.7)
        , releaseTime(0.5)
        , attackCurve(CurveType::Exponential)
        , decayCurve(CurveType::Exponential)
        , releaseCurve(CurveType::Exponential)
        , looping(false)
        , velocity(1.0)
        , sampleRate(44100.0)
        , stageTime(0.0)
        , envType(EnvelopeType::ADSR)
    {
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setEnvelopeType(EnvelopeType type)
    {
        envType = type;
    }
    
    void setAttack(double seconds, CurveType curve = CurveType::Exponential)
    {
        attackTime = juce::jlimit(0.0001, 10.0, seconds);
        attackCurve = curve;
    }
    
    void setHold(double seconds)
    {
        holdTime = juce::jlimit(0.0, 10.0, seconds);
    }
    
    void setDecay(double seconds, CurveType curve = CurveType::Exponential)
    {
        decayTime = juce::jlimit(0.001, 10.0, seconds);
        decayCurve = curve;
    }
    
    void setSustain(double level)
    {
        sustainLevel = juce::jlimit(0.0, 1.0, level);
    }
    
    void setRelease(double seconds, CurveType curve = CurveType::Exponential)
    {
        releaseTime = juce::jlimit(0.001, 10.0, seconds);
        releaseCurve = curve;
    }
    
    void setLooping(bool shouldLoop)
    {
        looping = shouldLoop;
    }
    
    void noteOn(float noteVelocity = 1.0f)
    {
        velocity = noteVelocity;
        currentStage = EnvelopeStage::Attack;
        stageTime = 0.0;
    }
    
    void noteOff()
    {
        if (currentStage != EnvelopeStage::Idle)
        {
            currentStage = EnvelopeStage::Release;
            stageTime = 0.0;
        }
    }
    
    bool isActive() const
    {
        return currentStage != EnvelopeStage::Idle;
    }
    
    EnvelopeStage getCurrentStage() const
    {
        return currentStage;
    }
    
    double process()
    {
        switch (currentStage)
        {
            case EnvelopeStage::Idle:
                currentValue = 0.0;
                break;
                
            case EnvelopeStage::Attack:
            {
                double attackProgress = stageTime / attackTime;
                if (attackProgress >= 1.0)
                {
                    currentValue = 1.0;
                    stageTime = 0.0;
                    currentStage = (envType == EnvelopeType::AHDSR) 
                                    ? EnvelopeStage::Hold 
                                    : EnvelopeStage::Decay;
                }
                else
                {
                    currentValue = applyCurve(attackProgress, attackCurve);
                }
                break;
            }
            
            case EnvelopeStage::Hold:
            {
                currentValue = 1.0;
                if (stageTime >= holdTime)
                {
                    stageTime = 0.0;
                    currentStage = EnvelopeStage::Decay;
                }
                break;
            }
            
            case EnvelopeStage::Decay:
            {
                double decayProgress = stageTime / decayTime;
                if (decayProgress >= 1.0)
                {
                    currentValue = sustainLevel;
                    stageTime = 0.0;
                    currentStage = EnvelopeStage::Sustain;
                }
                else
                {
                    double curvedProgress = applyCurve(decayProgress, decayCurve);
                    currentValue = 1.0 - curvedProgress * (1.0 - sustainLevel);
                }
                break;
            }
            
            case EnvelopeStage::Sustain:
                currentValue = sustainLevel;
                if (looping)
                {
                    // Loop back to attack
                    currentStage = EnvelopeStage::Attack;
                    stageTime = 0.0;
                }
                break;
                
            case EnvelopeStage::Release:
            {
                double releaseProgress = stageTime / releaseTime;
                if (releaseProgress >= 1.0)
                {
                    currentValue = 0.0;
                    currentStage = EnvelopeStage::Idle;
                }
                else
                {
                    double curvedProgress = applyCurve(releaseProgress, releaseCurve);
                    double startValue = sustainLevel;
                    currentValue = startValue * (1.0 - curvedProgress);
                }
                break;
            }
        }
        
        stageTime += 1.0 / sampleRate;
        return currentValue * velocity;
    }
    
private:
    double applyCurve(double linearValue, CurveType curve)
    {
        switch (curve)
        {
            case CurveType::Linear:
                return linearValue;
                
            case CurveType::Exponential:
                return 1.0 - std::exp(-5.0 * linearValue);
                
            case CurveType::Logarithmic:
                return std::pow(linearValue, 0.3);
                
            case CurveType::SCurve:
                return 0.5 - 0.5 * std::cos(linearValue * juce::MathConstants<double>::pi);
                
            default:
                return linearValue;
        }
    }
    
    EnvelopeStage currentStage;
    double currentValue;
    double attackTime;
    double holdTime;
    double decayTime;
    double sustainLevel;
    double releaseTime;
    CurveType attackCurve;
    CurveType decayCurve;
    CurveType releaseCurve;
    bool looping;
    float velocity;
    double sampleRate;
    double stageTime;
    EnvelopeType envType;
};

//==============================================================================
// MODULATION ROUTING SLOT
//==============================================================================

struct ModulationRouting
{
    ModulationSourceType source;
    ModulationDestination destination;
    double amount;           // -1.0 to +1.0
    bool bipolar;            // true = -1 to +1, false = 0 to 1
    bool enabled;
    double curve;            // Curve response (0.5 = linear, <0.5 = exponential, >0.5 = logarithmic)
    
    ModulationRouting()
        : source(ModulationSourceType::None)
        , destination(ModulationDestination::None)
        , amount(0.0)
        , bipolar(true)
        , enabled(false)
        , curve(0.5)
    {
    }
};

//==============================================================================
// MODULATION MATRIX - 8×8 Routing System
//==============================================================================

class ModulationMatrix
{
public:
    static constexpr int MaxRoutings = 64; // 8×8 matrix
    
    ModulationMatrix()
    {
        routings.resize(MaxRoutings);
        sourceValues.fill(0.0);
        destinationValues.fill(0.0);
    }
    
    void setRouting(int slot, ModulationSourceType source, 
                   ModulationDestination dest, double amount,
                   bool bipolar = true, double curve = 0.5)
    {
        if (slot >= 0 && slot < MaxRoutings)
        {
            routings[slot].source = source;
            routings[slot].destination = dest;
            routings[slot].amount = juce::jlimit(-1.0, 1.0, amount);
            routings[slot].bipolar = bipolar;
            routings[slot].curve = juce::jlimit(0.0, 1.0, curve);
            routings[slot].enabled = (source != ModulationSourceType::None && 
                                     dest != ModulationDestination::None);
        }
    }
    
    void clearRouting(int slot)
    {
        if (slot >= 0 && slot < MaxRoutings)
        {
            routings[slot] = ModulationRouting();
        }
    }
    
    void clearAllRoutings()
    {
        for (auto& routing : routings)
        {
            routing = ModulationRouting();
        }
    }
    
    void setSourceValue(ModulationSourceType source, double value)
    {
        int index = static_cast<int>(source);
        if (index >= 0 && index < sourceValues.size())
        {
            sourceValues[index] = value;
        }
    }
    
    double getDestinationValue(ModulationDestination dest) const
    {
        int index = static_cast<int>(dest);
        if (index >= 0 && index < destinationValues.size())
        {
            return destinationValues[index];
        }
        return 0.0;
    }
    
    void process()
    {
        // Clear destination accumulation
        destinationValues.fill(0.0);
        
        // Process all routings
        for (const auto& routing : routings)
        {
            if (!routing.enabled)
                continue;
            
            // Get source value
            int sourceIdx = static_cast<int>(routing.source);
            if (sourceIdx < 0 || sourceIdx >= sourceValues.size())
                continue;
            
            double sourceValue = sourceValues[sourceIdx];
            
            // Apply curve
            if (routing.curve != 0.5)
            {
                if (routing.curve < 0.5)
                {
                    // Exponential
                    double factor = (0.5 - routing.curve) * 4.0;
                    sourceValue = std::pow(std::abs(sourceValue), 1.0 + factor) 
                                 * (sourceValue >= 0 ? 1.0 : -1.0);
                }
                else
                {
                    // Logarithmic
                    double factor = (routing.curve - 0.5) * 4.0;
                    sourceValue = std::pow(std::abs(sourceValue), 1.0 / (1.0 + factor)) 
                                 * (sourceValue >= 0 ? 1.0 : -1.0);
                }
            }
            
            // Apply amount
            sourceValue *= routing.amount;
            
            // Convert to unipolar if needed
            if (!routing.bipolar)
            {
                sourceValue = (sourceValue + 1.0) * 0.5;
            }
            
            // Accumulate to destination
            int destIdx = static_cast<int>(routing.destination);
            if (destIdx >= 0 && destIdx < destinationValues.size())
            {
                destinationValues[destIdx] += sourceValue;
            }
        }
        
        // Clamp destination values
        for (auto& value : destinationValues)
        {
            value = juce::jlimit(-1.0, 1.0, value);
        }
    }
    
    const std::vector<ModulationRouting>& getRoutings() const { return routings; }
    
private:
    std::vector<ModulationRouting> routings;
    std::array<double, static_cast<int>(ModulationSourceType::NumSources)> sourceValues;
    std::array<double, static_cast<int>(ModulationDestination::NumDestinations)> destinationValues;
};

//==============================================================================
// MODULATION EFFECTS
//==============================================================================

class ModulationEffects
{
public:
    ModulationEffects()
        : sampleRate(44100.0)
        , ringModAmount(0.0)
        , amplitudeModAmount(0.0)
        , frequencyModAmount(0.0)
        , phaseModAmount(0.0)
        , pwmAmount(0.0)
        , carrierPhase(0.0)
        , modulatorPhase(0.0)
    {
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setRingModAmount(double amount)
    {
        ringModAmount = juce::jlimit(0.0, 1.0, amount);
    }
    
    void setAmplitudeModAmount(double amount)
    {
        amplitudeModAmount = juce::jlimit(0.0, 1.0, amount);
    }
    
    void setFrequencyModAmount(double amount)
    {
        frequencyModAmount = juce::jlimit(0.0, 1.0, amount);
    }
    
    void setPhaseModAmount(double amount)
    {
        phaseModAmount = juce::jlimit(0.0, 10.0, amount);
    }
    
    void setPWMAmount(double amount)
    {
        pwmAmount = juce::jlimit(0.0, 1.0, amount);
    }
    
    // Ring Modulation: multiply carrier by modulator
    double processRingMod(double carrierSample, double modulatorSample)
    {
        if (ringModAmount <= 0.0)
            return carrierSample;
        
        double modulated = carrierSample * modulatorSample;
        return carrierSample + ringModAmount * (modulated - carrierSample);
    }
    
    // Amplitude Modulation: carrier * (1 + depth * modulator)
    double processAM(double carrierSample, double modulatorSample)
    {
        if (amplitudeModAmount <= 0.0)
            return carrierSample;
        
        double modulator = (modulatorSample + 1.0) * 0.5; // Convert to 0..1
        double modulated = carrierSample * (1.0 - amplitudeModAmount + amplitudeModAmount * modulator);
        return modulated;
    }
    
    // Frequency Modulation: generate new oscillator with modulated frequency
    double processFM(double carrierFreq, double modulatorSample, double modulatorFreq)
    {
        if (frequencyModAmount <= 0.0)
        {
            // Standard oscillator
            double sample = std::sin(carrierPhase * 2.0 * juce::MathConstants<double>::pi);
            carrierPhase += carrierFreq / sampleRate;
            while (carrierPhase >= 1.0) carrierPhase -= 1.0;
            return sample;
        }
        
        // FM synthesis
        double modulatorSample = std::sin(modulatorPhase * 2.0 * juce::MathConstants<double>::pi);
        double modulation = modulatorSample * frequencyModAmount * modulatorFreq;
        double instantFreq = carrierFreq + modulation;
        
        double sample = std::sin(carrierPhase * 2.0 * juce::MathConstants<double>::pi);
        
        carrierPhase += instantFreq / sampleRate;
        modulatorPhase += modulatorFreq / sampleRate;
        
        while (carrierPhase >= 1.0) carrierPhase -= 1.0;
        while (modulatorPhase >= 1.0) modulatorPhase -= 1.0;
        
        return sample;
    }
    
    // Phase Modulation: modulate the phase of carrier
    double processPhaseMod(double carrierSample, double modulatorSample, double carrierFreq)
    {
        if (phaseModAmount <= 0.0)
            return carrierSample;
        
        // Phase modulation index
        double phaseOffset = modulatorSample * phaseModAmount;
        double modulatedPhase = carrierPhase + phaseOffset;
        
        double sample = std::sin(modulatedPhase * 2.0 * juce::MathConstants<double>::pi);
        
        carrierPhase += carrierFreq / sampleRate;
        while (carrierPhase >= 1.0) carrierPhase -= 1.0;
        
        return sample;
    }
    
    // Pulse Width Modulation: modulate duty cycle of square wave
    double processPWM(double modulatorSample, double carrierFreq)
    {
        if (pwmAmount <= 0.0)
        {
            // Standard square wave (50% duty cycle)
            double sample = carrierPhase < 0.5 ? 1.0 : -1.0;
            carrierPhase += carrierFreq / sampleRate;
            while (carrierPhase >= 1.0) carrierPhase -= 1.0;
            return sample;
        }
        
        // Modulate pulse width
        double modulator = (modulatorSample + 1.0) * 0.5; // Convert to 0..1
        double pulseWidth = 0.5 + pwmAmount * (modulator - 0.5);
        pulseWidth = juce::jlimit(0.01, 0.99, pulseWidth);
        
        double sample = carrierPhase < pulseWidth ? 1.0 : -1.0;
        
        carrierPhase += carrierFreq / sampleRate;
        while (carrierPhase >= 1.0) carrierPhase -= 1.0;
        
        return sample;
    }
    
    void reset()
    {
        carrierPhase = 0.0;
        modulatorPhase = 0.0;
    }
    
private:
    double sampleRate;
    double ringModAmount;
    double amplitudeModAmount;
    double frequencyModAmount;
    double phaseModAmount;
    double pwmAmount;
    double carrierPhase;
    double modulatorPhase;
};

//==============================================================================
// COMPLETE MODULATION SYSTEM - Integrated System
//==============================================================================

class CompleteModulationSystem
{
public:
    CompleteModulationSystem()
        : sampleRate(44100.0)
        , currentBPM(120.0)
    {
        // Initialize LFOs
        for (int i = 0; i < 4; ++i)
        {
            lfos[i].setSampleRate(sampleRate);
            lfos[i].setFrequency(1.0 + i * 0.5); // Different default rates
        }
        
        // Initialize envelopes
        for (int i = 0; i < 4; ++i)
        {
            envelopes[i].setSampleRate(sampleRate);
        }
        
        // Initialize modulation effects
        modulationEffects.setSampleRate(sampleRate);
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        
        for (auto& lfo : lfos)
            lfo.setSampleRate(sampleRate);
        
        for (auto& env : envelopes)
            env.setSampleRate(sampleRate);
        
        modulationEffects.setSampleRate(sampleRate);
    }
    
    void setBPM(double bpm)
    {
        currentBPM = bpm;
    }
    
    // LFO Access
    AdvancedLFO& getLFO(int index)
    {
        jassert(index >= 0 && index < 4);
        return lfos[index];
    }
    
    // Envelope Access
    AdvancedEnvelope& getEnvelope(int index)
    {
        jassert(index >= 0 && index < 4);
        return envelopes[index];
    }
    
    // Matrix Access
    ModulationMatrix& getMatrix()
    {
        return modulationMatrix;
    }
    
    // Effects Access
    ModulationEffects& getEffects()
    {
        return modulationEffects;
    }
    
    void noteOn(int midiNote, float velocity)
    {
        // Trigger envelopes
        for (auto& env : envelopes)
        {
            env.noteOn(velocity);
        }
        
        // Trigger LFOs with key tracking
        for (auto& lfo : lfos)
        {
            lfo.triggerNote(midiNote);
        }
    }
    
    void noteOff()
    {
        for (auto& env : envelopes)
        {
            env.noteOff();
        }
    }
    
    void processModulation()
    {
        // Process all LFOs
        for (int i = 0; i < 4; ++i)
        {
            double lfoValue = lfos[i].process();
            ModulationSourceType source = static_cast<ModulationSourceType>(
                static_cast<int>(ModulationSourceType::LFO1) + i);
            modulationMatrix.setSourceValue(source, lfoValue);
        }
        
        // Process all envelopes
        for (int i = 0; i < 4; ++i)
        {
            double envValue = envelopes[i].process();
            ModulationSourceType source = static_cast<ModulationSourceType>(
                static_cast<int>(ModulationSourceType::Envelope1) + i);
            modulationMatrix.setSourceValue(source, envValue);
        }
        
        // Process modulation matrix
        modulationMatrix.process();
    }
    
    // Get modulation value for a destination
    double getModulationValue(ModulationDestination dest) const
    {
        return modulationMatrix.getDestinationValue(dest);
    }
    
    // Apply modulation to a base value
    double applyModulation(double baseValue, ModulationDestination dest, 
                          double modulationDepth = 1.0) const
    {
        double modValue = getModulationValue(dest);
        return baseValue + (modValue * modulationDepth);
    }
    
    // Apply modulation as a multiplier (for amplitude, etc.)
    double applyModulationMultiplier(double baseValue, ModulationDestination dest,
                                    double modulationDepth = 1.0) const
    {
        double modValue = getModulationValue(dest);
        double multiplier = 1.0 + (modValue * modulationDepth);
        return baseValue * juce::jlimit(0.0, 2.0, multiplier);
    }
    
private:
    double sampleRate;
    double currentBPM;
    
    std::array<AdvancedLFO, 4> lfos;
    std::array<AdvancedEnvelope, 4> envelopes;
    ModulationMatrix modulationMatrix;
    ModulationEffects modulationEffects;
};

//==============================================================================
// USAGE EXAMPLE - Demonstration of complete system
//==============================================================================

class ModulationSystemDemo
{
public:
    ModulationSystemDemo()
    {
        setupModulationSystem();
    }
    
    void setupModulationSystem()
    {
        auto& system = modulationSystem;
        
        // Configure LFO 1 - Slow sine for filter cutoff
        auto& lfo1 = system.getLFO(0);
        lfo1.setShape(LFOWaveShape::Sine);
        lfo1.setFrequency(0.5); // 0.5 Hz
        lfo1.setBipolar(true);
        
        // Configure LFO 2 - Fast triangle for vibrato
        auto& lfo2 = system.getLFO(1);
        lfo2.setShape(LFOWaveShape::Triangle);
        lfo2.setFrequency(5.0); // 5 Hz
        lfo2.setBipolar(true);
        
        // Configure Envelope 1 - ADSR for amplitude
        auto& env1 = system.getEnvelope(0);
        env1.setEnvelopeType(EnvelopeType::ADSR);
        env1.setAttack(0.01, CurveType::Exponential);
        env1.setDecay(0.3, CurveType::Exponential);
        env1.setSustain(0.7);
        env1.setRelease(0.5, CurveType::Exponential);
        
        // Configure Envelope 2 - AHDSR for filter
        auto& env2 = system.getEnvelope(1);
        env2.setEnvelopeType(EnvelopeType::AHDSR);
        env2.setAttack(0.05, CurveType::Exponential);
        env2.setHold(0.1);
        env2.setDecay(0.5, CurveType::Exponential);
        env2.setSustain(0.5);
        env2.setRelease(0.8, CurveType::Exponential);
        
        // Setup modulation matrix routings
        auto& matrix = system.getMatrix();
        
        // LFO1 -> Filter Cutoff (moderate depth)
        matrix.setRouting(0, 
                         ModulationSourceType::LFO1,
                         ModulationDestination::FilterCutoff,
                         0.5,  // 50% depth
                         true, // bipolar
                         0.5); // linear curve
        
        // LFO2 -> Oscillator Pitch (vibrato)
        matrix.setRouting(1,
                         ModulationSourceType::LFO2,
                         ModulationDestination::OscillatorPitch,
                         0.05, // Small amount for vibrato
                         true,
                         0.5);
        
        // Envelope1 -> Amplitude
        matrix.setRouting(2,
                         ModulationSourceType::Envelope1,
                         ModulationDestination::Amplitude,
                         1.0,  // Full depth
                         false, // unipolar (0 to 1)
                         0.5);
        
        // Envelope2 -> Filter Cutoff
        matrix.setRouting(3,
                         ModulationSourceType::Envelope2,
                         ModulationDestination::FilterCutoff,
                         0.8,
                         false,
                         0.3); // Exponential curve
        
        // Mod Wheel -> LFO Amount
        matrix.setRouting(4,
                         ModulationSourceType::ModWheel,
                         ModulationDestination::LFOAmount,
                         1.0,
                         false,
                         0.5);
        
        // Velocity -> Envelope Attack (velocity sensitive attack)
        matrix.setRouting(5,
                         ModulationSourceType::VelocityMod,
                         ModulationDestination::EnvelopeAttack,
                         -0.5, // Negative: higher velocity = shorter attack
                         false,
                         0.5);
        
        // Configure modulation effects
        auto& effects = system.getEffects();
        effects.setRingModAmount(0.3);
        effects.setAmplitudeModAmount(0.2);
        effects.setFrequencyModAmount(0.5);
        effects.setPWMAmount(0.4);
    }
    
    void processSample(double& leftSample, double& rightSample)
    {
        // Process all modulation sources
        modulationSystem.processModulation();
        
        // Get modulation values
        double filterMod = modulationSystem.getModulationValue(
            ModulationDestination::FilterCutoff);
        double pitchMod = modulationSystem.getModulationValue(
            ModulationDestination::OscillatorPitch);
        double ampMod = modulationSystem.getModulationValue(
            ModulationDestination::Amplitude);
        
        // Apply modulations to your audio processing here
        // Example: modulate filter cutoff
        double baseCutoff = 1000.0; // Hz
        double modulatedCutoff = modulationSystem.applyModulation(
            baseCutoff, 
            ModulationDestination::FilterCutoff,
            500.0); // Modulation depth of ±500 Hz
        
        // Example: apply amplitude envelope
        leftSample = modulationSystem.applyModulationMultiplier(
            leftSample,
            ModulationDestination::Amplitude,
            1.0);
        rightSample = modulationSystem.applyModulationMultiplier(
            rightSample,
            ModulationDestination::Amplitude,
            1.0);
    }
    
private:
    CompleteModulationSystem modulationSystem;
};

} // namespace ModulationSystems
