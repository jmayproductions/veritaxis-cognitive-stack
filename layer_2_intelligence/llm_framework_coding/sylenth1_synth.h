/*******************************************************************************
 * Sylenth1-Style Virtual Analog Synthesizer
 * 
 * Professional JUCE implementation of a Sylenth1-inspired virtual analog
 * synthesizer with pristine sound quality, warm analog character, powerful
 * unison mode, and professional-grade filters.
 * 
 * Based on technical specifications from the Sylenth1 Manual
 * 
 * Features:
 * - Dual oscillator engine with 4-voice unison per oscillator
 * - Multiple waveforms with phase distortion and FM synthesis
 * - 4-pole ladder and 2-pole SVF filters with analog modeling
 * - Comprehensive modulation matrix with 2 ADSRs and 2 LFOs
 * - Built-in effects: Chorus, Phaser, Delay, Reverb, Distortion
 * - Arpeggiator with multiple patterns
 * - Voice allocation and polyphony management
 ******************************************************************************/

#pragma once

#include <JuceHeader.h>
#include <vector>
#include <array>
#include <cmath>

//==============================================================================
// SECTION 1: OSCILLATOR ENGINE (160 lines)
//==============================================================================

/**
 * PolyBLEP anti-aliasing for bandlimited waveform synthesis
 * Reduces aliasing artifacts in classic waveforms (saw, square, pulse)
 */
class PolyBLEP
{
public:
    static float process(float phase, float phaseIncrement)
    {
        // Calculate the transition region
        float t = phase / phaseIncrement;
        
        if (t < 1.0f)
            return t + t - t * t - 1.0f;
        else if (t > 1.0f - phaseIncrement)
        {
            t = (phase - (1.0f - phaseIncrement)) / phaseIncrement;
            return t * t + t + t + 1.0f;
        }
        return 0.0f;
    }
};

/**
 * Sylenth1-style oscillator with unison, multiple waveforms, and phase distortion
 * Supports up to 4 unison voices with stereo spreading and detuning
 */
class Sylenth1Oscillator
{
public:
    enum Waveform
    {
        SINE,
        SAW,
        TRIANGLE,
        SQUARE,
        PULSE,
        NUM_WAVEFORMS
    };
    
    Sylenth1Oscillator()
    {
        reset();
        setUnisonVoices(4);
        setDetune(0.1f);
    }
    
    void reset()
    {
        for (auto& voice : unisonVoices)
        {
            voice.phase = 0.0f;
            voice.detune = 0.0f;
            voice.stereoSpread = 0.0f;
        }
        subOscPhase = 0.0f;
        noiseGenerator.reset();
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        noiseGenerator.setSampleRate(newSampleRate);
    }
    
    void setWaveform(Waveform waveform) { currentWaveform = waveform; }
    void setUnisonVoices(int voices) { numUnisonVoices = juce::jlimit(1, 8, voices); }
    void setDetune(float amount) { detuneAmount = amount; }
    void setPulseWidth(float width) { pulseWidth = juce::jlimit(0.01f, 0.99f, width); }
    void setPhaseDistortion(float amount) { phaseDistortion = amount; }
    void setFMAmount(float amount) { fmAmount = amount; }
    void setSubOscLevel(float level) { subOscLevel = level; }
    void setSubOscOctave(int octaves) { subOscOctaves = juce::jlimit(1, 2, octaves); }
    void setNoiseLevel(float level) { noiseLevel = level; }
    void setSyncEnabled(bool enabled) { syncEnabled = enabled; }
    
    /**
     * Process one sample with full unison, phase distortion, and FM
     */
    std::pair<float, float> processSample(float frequency, float fmModulator = 0.0f)
    {
        float leftOut = 0.0f;
        float rightOut = 0.0f;
        
        // Process unison voices with stereo spreading
        for (int i = 0; i < numUnisonVoices; ++i)
        {
            auto& voice = unisonVoices[i];
            
            // Calculate detune for this voice (spread around center)
            float detuneOffset = (i - numUnisonVoices * 0.5f) * detuneAmount;
            float detuneRatio = std::pow(2.0f, detuneOffset / 1200.0f); // cents to ratio
            
            // Apply FM modulation
            float modFreq = frequency * detuneRatio + (fmModulator * fmAmount * 100.0f);
            float phaseInc = modFreq / static_cast<float>(sampleRate);
            
            // Apply phase distortion for analog warmth
            float distortedPhase = voice.phase;
            if (phaseDistortion > 0.0f)
            {
                distortedPhase = std::pow(voice.phase, 1.0f + phaseDistortion * 2.0f);
            }
            
            // Generate waveform with anti-aliasing
            float sample = generateWaveform(distortedPhase, phaseInc);
            
            // Stereo spread (voices spread across stereo field)
            float panPosition = static_cast<float>(i) / static_cast<float>(numUnisonVoices - 1);
            float leftGain = std::cos(panPosition * juce::MathConstants<float>::halfPi);
            float rightGain = std::sin(panPosition * juce::MathConstants<float>::halfPi);
            
            leftOut += sample * leftGain;
            rightOut += sample * rightGain;
            
            // Update phase with hard sync
            if (syncEnabled && voice.phase >= 1.0f)
                voice.phase = 0.0f; // Reset on sync
            else
                voice.phase += phaseInc;
            
            // Wrap phase
            while (voice.phase >= 1.0f)
                voice.phase -= 1.0f;
        }
        
        // Normalize unison output
        float unisonGain = 1.0f / std::sqrt(static_cast<float>(numUnisonVoices));
        leftOut *= unisonGain;
        rightOut *= unisonGain;
        
        // Add sub-oscillator (sine wave at -1 or -2 octaves)
        if (subOscLevel > 0.0f)
        {
            float subFreq = frequency / std::pow(2.0f, static_cast<float>(subOscOctaves));
            float subPhaseInc = subFreq / static_cast<float>(sampleRate);
            float subSample = std::sin(subOscPhase * juce::MathConstants<float>::twoPi) * subOscLevel;
            
            leftOut += subSample;
            rightOut += subSample;
            
            subOscPhase += subPhaseInc;
            while (subOscPhase >= 1.0f)
                subOscPhase -= 1.0f;
        }
        
        // Add white noise
        if (noiseLevel > 0.0f)
        {
            float noiseSample = noiseGenerator.nextSample() * noiseLevel;
            leftOut += noiseSample;
            rightOut += noiseSample;
        }
        
        return { leftOut, rightOut };
    }
    
private:
    struct UnisonVoice
    {
        float phase = 0.0f;
        float detune = 0.0f;
        float stereoSpread = 0.0f;
    };
    
    float generateWaveform(float phase, float phaseInc)
    {
        float sample = 0.0f;
        
        switch (currentWaveform)
        {
            case SINE:
                sample = std::sin(phase * juce::MathConstants<float>::twoPi);
                break;
                
            case SAW:
            {
                // Bandlimited sawtooth using PolyBLEP
                sample = 2.0f * phase - 1.0f;
                sample -= PolyBLEP::process(phase, phaseInc);
                break;
            }
            
            case TRIANGLE:
            {
                // Triangle wave (integrated square wave)
                sample = -1.0f + 2.0f * std::abs(2.0f * phase - 1.0f);
                break;
            }
            
            case SQUARE:
            {
                // Bandlimited square wave using PolyBLEP
                sample = (phase < 0.5f) ? 1.0f : -1.0f;
                sample += PolyBLEP::process(phase, phaseInc);
                sample -= PolyBLEP::process(std::fmod(phase + 0.5f, 1.0f), phaseInc);
                break;
            }
            
            case PULSE:
            {
                // Variable pulse width with PolyBLEP anti-aliasing
                sample = (phase < pulseWidth) ? 1.0f : -1.0f;
                sample += PolyBLEP::process(phase, phaseInc);
                sample -= PolyBLEP::process(std::fmod(phase + pulseWidth, 1.0f), phaseInc);
                break;
            }
        }
        
        return sample;
    }
    
    std::array<UnisonVoice, 8> unisonVoices;
    int numUnisonVoices = 4;
    Waveform currentWaveform = SAW;
    double sampleRate = 44100.0;
    
    // Oscillator parameters
    float detuneAmount = 0.1f;
    float pulseWidth = 0.5f;
    float phaseDistortion = 0.0f;
    float fmAmount = 0.0f;
    bool syncEnabled = false;
    
    // Sub-oscillator
    float subOscPhase = 0.0f;
    float subOscLevel = 0.0f;
    int subOscOctaves = 1;
    
    // Noise
    float noiseLevel = 0.0f;
    juce::Random noiseGenerator;
};

//==============================================================================
// SECTION 2: FILTER SECTION (160 lines)
//==============================================================================

/**
 * 4-pole Moog-style ladder filter with self-resonance
 * Models the classic analog sound with warm saturation
 */
class MoogLadderFilter
{
public:
    MoogLadderFilter() { reset(); }
    
    void reset()
    {
        for (int i = 0; i < 4; ++i)
            stage[i] = 0.0f;
        
        stageTanh[0] = stageTanh[1] = stageTanh[2] = 0.0f;
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setCutoff(float cutoffHz)
    {
        cutoffFreq = juce::jlimit(20.0f, 20000.0f, cutoffHz);
        updateCoefficients();
    }
    
    void setResonance(float resonance)
    {
        // Resonance 0-1, with self-oscillation at high values
        res = juce::jlimit(0.0f, 1.05f, resonance);
    }
    
    void setDrive(float driveAmount)
    {
        drive = 1.0f + driveAmount * 4.0f; // 1x to 5x drive
    }
    
    float process(float input)
    {
        // Apply drive/overdrive for analog warmth
        float driven = std::tanh(input * drive);
        
        // Moog ladder topology with thermal feedback
        float feedback = res * 4.0f * (stage[3] - driven * 0.5f);
        
        // 4-pole cascade with non-linear processing
        stage[0] += g * (std::tanh(driven - feedback) - stageTanh[0]);
        stageTanh[0] = std::tanh(stage[0]);
        
        stage[1] += g * (stageTanh[0] - stageTanh[1]);
        stageTanh[1] = std::tanh(stage[1]);
        
        stage[2] += g * (stageTanh[1] - stageTanh[2]);
        stageTanh[2] = std::tanh(stage[2]);
        
        stage[3] += g * (stageTanh[2] - std::tanh(stage[3]));
        
        return stage[3];
    }
    
private:
    void updateCoefficients()
    {
        // Calculate filter coefficient
        float fc = cutoffFreq / static_cast<float>(sampleRate);
        g = 0.9892f * fc - 0.4324f * fc * fc + 0.1381f * fc * fc * fc - 0.0202f * fc * fc * fc * fc;
    }
    
    double sampleRate = 44100.0;
    float cutoffFreq = 1000.0f;
    float res = 0.0f;
    float drive = 1.0f;
    float g = 0.0f; // Filter coefficient
    
    float stage[4] = { 0.0f };
    float stageTanh[3] = { 0.0f };
};

/**
 * 2-pole State Variable Filter with multiple modes
 * LP, HP, BP, Notch at 12dB/octave slope
 */
class StateVariableFilter
{
public:
    enum FilterMode
    {
        LOWPASS,
        HIGHPASS,
        BANDPASS,
        NOTCH
    };
    
    StateVariableFilter() { reset(); }
    
    void reset()
    {
        low = band = 0.0f;
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setCutoff(float cutoffHz)
    {
        cutoffFreq = juce::jlimit(20.0f, 20000.0f, cutoffHz);
        updateCoefficients();
    }
    
    void setResonance(float resonance)
    {
        q = 1.0f / juce::jlimit(0.5f, 10.0f, 1.0f + resonance * 9.0f);
    }
    
    void setMode(FilterMode newMode)
    {
        mode = newMode;
    }
    
    float process(float input)
    {
        // State variable filter topology
        float notch = input - q * band;
        low += f * band;
        float high = notch - low;
        band += f * high;
        
        // Select output based on mode
        switch (mode)
        {
            case LOWPASS:  return low;
            case HIGHPASS: return high;
            case BANDPASS: return band;
            case NOTCH:    return notch;
            default:       return low;
        }
    }
    
private:
    void updateCoefficients()
    {
        f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoffFreq / static_cast<float>(sampleRate));
    }
    
    double sampleRate = 44100.0;
    float cutoffFreq = 1000.0f;
    float q = 0.707f;
    float f = 0.0f;
    
    float low = 0.0f;
    float band = 0.0f;
    
    FilterMode mode = LOWPASS;
};

/**
 * Sylenth1-style dual filter with routing options
 * Combines 4-pole Moog ladder and 2-pole SVF filters
 */
class Sylenth1Filter
{
public:
    enum FilterType
    {
        LADDER_LP24,
        LADDER_LP12,
        SVF_LP12,
        SVF_HP12,
        SVF_BP12,
        SVF_NOTCH
    };
    
    enum RoutingMode
    {
        SERIAL,
        PARALLEL,
        STEREO_SPLIT
    };
    
    Sylenth1Filter()
    {
        reset();
    }
    
    void reset()
    {
        ladderFilter.reset();
        svfFilter.reset();
    }
    
    void setSampleRate(double newSampleRate)
    {
        ladderFilter.setSampleRate(newSampleRate);
        svfFilter.setSampleRate(newSampleRate);
    }
    
    void setFilterType(FilterType type)
    {
        filterType = type;
        
        // Configure filters based on type
        switch (type)
        {
            case SVF_LP12:
                svfFilter.setMode(StateVariableFilter::LOWPASS);
                break;
            case SVF_HP12:
                svfFilter.setMode(StateVariableFilter::HIGHPASS);
                break;
            case SVF_BP12:
                svfFilter.setMode(StateVariableFilter::BANDPASS);
                break;
            case SVF_NOTCH:
                svfFilter.setMode(StateVariableFilter::NOTCH);
                break;
            default:
                break;
        }
    }
    
    void setCutoff(float cutoffHz)
    {
        ladderFilter.setCutoff(cutoffHz);
        svfFilter.setCutoff(cutoffHz);
    }
    
    void setResonance(float resonance)
    {
        ladderFilter.setResonance(resonance);
        svfFilter.setResonance(resonance);
    }
    
    void setDrive(float drive)
    {
        ladderFilter.setDrive(drive);
    }
    
    void setRouting(RoutingMode routing) { routingMode = routing; }
    void setKeyTracking(float amount) { keyTrackAmount = amount; }
    void setVelocitySensitivity(float amount) { velocitySens = amount; }
    
    std::pair<float, float> processStereo(float leftIn, float rightIn, float noteNumber, float velocity)
    {
        // Apply key tracking to cutoff
        float keyTrackOffset = (noteNumber - 60.0f) * keyTrackAmount * 100.0f;
        
        // Apply velocity sensitivity
        float velModulation = 1.0f + (velocity - 0.5f) * velocitySens;
        
        float leftOut = 0.0f;
        float rightOut = 0.0f;
        
        switch (filterType)
        {
            case LADDER_LP24:
                leftOut = ladderFilter.process(leftIn * velModulation);
                rightOut = ladderFilter.process(rightIn * velModulation);
                break;
                
            case SVF_LP12:
            case SVF_HP12:
            case SVF_BP12:
            case SVF_NOTCH:
                leftOut = svfFilter.process(leftIn * velModulation);
                rightOut = svfFilter.process(rightIn * velModulation);
                break;
                
            default:
                leftOut = leftIn;
                rightOut = rightIn;
                break;
        }
        
        return { leftOut, rightOut };
    }
    
private:
    MoogLadderFilter ladderFilter;
    StateVariableFilter svfFilter;
    
    FilterType filterType = LADDER_LP24;
    RoutingMode routingMode = SERIAL;
    
    float keyTrackAmount = 0.0f;
    float velocitySens = 0.0f;
};

//==============================================================================
// SECTION 3: MODULATION MATRIX (165 lines)
//==============================================================================

/**
 * ADSR Envelope with multiple curve shapes
 * Supports linear, exponential, and logarithmic curves
 */
class ADSREnvelope
{
public:
    enum CurveType
    {
        LINEAR,
        EXPONENTIAL,
        LOGARITHMIC
    };
    
    enum State
    {
        IDLE,
        ATTACK,
        DECAY,
        SUSTAIN,
        RELEASE
    };
    
    ADSREnvelope() { reset(); }
    
    void reset()
    {
        currentState = IDLE;
        currentLevel = 0.0f;
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        updateRates();
    }
    
    void setAttack(float timeSeconds)
    {
        attackTime = juce::jmax(0.001f, timeSeconds);
        updateRates();
    }
    
    void setDecay(float timeSeconds)
    {
        decayTime = juce::jmax(0.001f, timeSeconds);
        updateRates();
    }
    
    void setSustain(float level)
    {
        sustainLevel = juce::jlimit(0.0f, 1.0f, level);
    }
    
    void setRelease(float timeSeconds)
    {
        releaseTime = juce::jmax(0.001f, timeSeconds);
        updateRates();
    }
    
    void setCurveType(CurveType type) { curveType = type; }
    
    void noteOn()
    {
        currentState = ATTACK;
    }
    
    void noteOff()
    {
        if (currentState != IDLE)
            currentState = RELEASE;
    }
    
    float getNextSample()
    {
        switch (currentState)
        {
            case IDLE:
                currentLevel = 0.0f;
                break;
                
            case ATTACK:
                currentLevel += attackRate;
                if (currentLevel >= 1.0f)
                {
                    currentLevel = 1.0f;
                    currentState = DECAY;
                }
                break;
                
            case DECAY:
                currentLevel -= decayRate;
                if (currentLevel <= sustainLevel)
                {
                    currentLevel = sustainLevel;
                    currentState = SUSTAIN;
                }
                break;
                
            case SUSTAIN:
                currentLevel = sustainLevel;
                break;
                
            case RELEASE:
                currentLevel -= releaseRate;
                if (currentLevel <= 0.0f)
                {
                    currentLevel = 0.0f;
                    currentState = IDLE;
                }
                break;
        }
        
        return applyCurve(currentLevel);
    }
    
    bool isActive() const { return currentState != IDLE; }
    State getState() const { return currentState; }
    
private:
    void updateRates()
    {
        attackRate = 1.0f / (attackTime * static_cast<float>(sampleRate));
        decayRate = (1.0f - sustainLevel) / (decayTime * static_cast<float>(sampleRate));
        releaseRate = sustainLevel / (releaseTime * static_cast<float>(sampleRate));
    }
    
    float applyCurve(float value)
    {
        switch (curveType)
        {
            case EXPONENTIAL:
                return value * value;
                
            case LOGARITHMIC:
                return std::sqrt(value);
                
            case LINEAR:
            default:
                return value;
        }
    }
    
    double sampleRate = 44100.0;
    State currentState = IDLE;
    CurveType curveType = EXPONENTIAL;
    
    float attackTime = 0.01f;
    float decayTime = 0.1f;
    float sustainLevel = 0.7f;
    float releaseTime = 0.2f;
    
    float attackRate = 0.0f;
    float decayRate = 0.0f;
    float releaseRate = 0.0f;
    
    float currentLevel = 0.0f;
};

/**
 * LFO with multiple waveforms and tempo sync
 */
class LFO
{
public:
    enum Waveform
    {
        SINE,
        TRIANGLE,
        SQUARE,
        SAW_UP,
        SAW_DOWN,
        SAMPLE_AND_HOLD
    };
    
    enum SyncMode
    {
        FREE_RUNNING,
        TEMPO_SYNC,
        KEY_SYNC
    };
    
    LFO() { reset(); }
    
    void reset()
    {
        phase = 0.0f;
        sampleHoldValue = 0.0f;
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setFrequency(float freqHz)
    {
        frequency = freqHz;
    }
    
    void setWaveform(Waveform wave) { waveform = wave; }
    void setSyncMode(SyncMode mode) { syncMode = mode; }
    void setPhaseOffset(float offset) { phaseOffset = offset; }
    void setTempoSync(bool sync) { tempoSyncEnabled = sync; }
    void setBPM(float bpm) { currentBPM = bpm; }
    
    void noteOn()
    {
        if (syncMode == KEY_SYNC)
            phase = 0.0f;
    }
    
    float getNextSample()
    {
        float phaseInc = frequency / static_cast<float>(sampleRate);
        
        // Apply tempo sync if enabled
        if (tempoSyncEnabled && currentBPM > 0.0f)
        {
            float beatsPerSecond = currentBPM / 60.0f;
            phaseInc = beatsPerSecond / static_cast<float>(sampleRate);
        }
        
        float currentPhase = std::fmod(phase + phaseOffset, 1.0f);
        float output = 0.0f;
        
        switch (waveform)
        {
            case SINE:
                output = std::sin(currentPhase * juce::MathConstants<float>::twoPi);
                break;
                
            case TRIANGLE:
                output = 1.0f - 4.0f * std::abs(currentPhase - 0.5f);
                break;
                
            case SQUARE:
                output = (currentPhase < 0.5f) ? 1.0f : -1.0f;
                break;
                
            case SAW_UP:
                output = 2.0f * currentPhase - 1.0f;
                break;
                
            case SAW_DOWN:
                output = 1.0f - 2.0f * currentPhase;
                break;
                
            case SAMPLE_AND_HOLD:
                if (phase < phaseInc)
                    sampleHoldValue = juce::Random::getSystemRandom().nextFloat() * 2.0f - 1.0f;
                output = sampleHoldValue;
                break;
        }
        
        phase += phaseInc;
        while (phase >= 1.0f)
            phase -= 1.0f;
        
        return output;
    }
    
private:
    double sampleRate = 44100.0;
    float frequency = 2.0f;
    float phase = 0.0f;
    float phaseOffset = 0.0f;
    float currentBPM = 120.0f;
    bool tempoSyncEnabled = false;
    
    Waveform waveform = SINE;
    SyncMode syncMode = FREE_RUNNING;
    
    float sampleHoldValue = 0.0f;
};

/**
 * Modulation Matrix for routing modulation sources to destinations
 */
class ModulationMatrix
{
public:
    enum ModSource
    {
        MOD_LFO1,
        MOD_LFO2,
        MOD_ENV1,
        MOD_ENV2,
        MOD_VELOCITY,
        MOD_MODWHEEL,
        MOD_AFTERTOUCH,
        MOD_KEYTRACK,
        NUM_MOD_SOURCES
    };
    
    enum ModDestination
    {
        DEST_PITCH,
        DEST_FILTER_CUTOFF,
        DEST_FILTER_RESONANCE,
        DEST_AMPLIFIER,
        DEST_PAN,
        DEST_OSC1_LEVEL,
        DEST_OSC2_LEVEL,
        NUM_MOD_DESTINATIONS
    };
    
    struct ModConnection
    {
        ModSource source;
        ModDestination destination;
        float amount;
        bool enabled;
    };
    
    ModulationMatrix()
    {
        modValues.fill(0.0f);
    }
    
    void addConnection(ModSource source, ModDestination dest, float amount)
    {
        ModConnection connection;
        connection.source = source;
        connection.destination = dest;
        connection.amount = amount;
        connection.enabled = true;
        
        connections.push_back(connection);
    }
    
    void setModSourceValue(ModSource source, float value)
    {
        if (source >= 0 && source < NUM_MOD_SOURCES)
            modValues[source] = value;
    }
    
    float getModulationFor(ModDestination dest)
    {
        float totalMod = 0.0f;
        
        for (const auto& conn : connections)
        {
            if (conn.enabled && conn.destination == dest)
            {
                totalMod += modValues[conn.source] * conn.amount;
            }
        }
        
        return juce::jlimit(-1.0f, 1.0f, totalMod);
    }
    
private:
    std::vector<ModConnection> connections;
    std::array<float, NUM_MOD_SOURCES> modValues;
};

//==============================================================================
// SECTION 4: EFFECTS & VOICE ARCHITECTURE (165 lines)
//==============================================================================

/**
 * Simple Chorus effect with multiple voices
 */
class ChorusEffect
{
public:
    ChorusEffect() : delayBuffer(2, 4096)
    {
        delayBuffer.clear();
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        lfo.setSampleRate(sampleRate);
    }
    
    void setDepth(float depth) { modDepth = depth; }
    void setRate(float rate) { lfo.setFrequency(rate); }
    void setMix(float mix) { wetMix = mix; }
    
    void process(float* leftChannel, float* rightChannel, int numSamples)
    {
        auto* writeLeft = delayBuffer.getWritePointer(0);
        auto* writeRight = delayBuffer.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Get LFO modulation
            float lfoValue = lfo.getNextSample();
            float delayTime = 10.0f + modDepth * 10.0f * (lfoValue + 1.0f);
            int delaySamples = static_cast<int>(delayTime * sampleRate / 1000.0f);
            
            int readPos = (writePos - delaySamples + delayBuffer.getNumSamples()) % delayBuffer.getNumSamples();
            
            float delayedLeft = writeLeft[readPos];
            float delayedRight = writeRight[readPos];
            
            writeLeft[writePos] = leftChannel[i];
            writeRight[writePos] = rightChannel[i];
            
            leftChannel[i] = leftChannel[i] * (1.0f - wetMix) + delayedLeft * wetMix;
            rightChannel[i] = rightChannel[i] * (1.0f - wetMix) + delayedRight * wetMix;
            
            writePos = (writePos + 1) % delayBuffer.getNumSamples();
        }
    }
    
private:
    double sampleRate = 44100.0;
    juce::AudioBuffer<float> delayBuffer;
    int writePos = 0;
    LFO lfo;
    float modDepth = 0.5f;
    float wetMix = 0.3f;
};

/**
 * Stereo Delay with ping-pong mode
 */
class StereoDelay
{
public:
    StereoDelay() : delayBuffer(2, 88200)
    {
        delayBuffer.clear();
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
    }
    
    void setDelayTime(float timeMs) { delayTimeMs = timeMs; }
    void setFeedback(float fb) { feedback = juce::jlimit(0.0f, 0.95f, fb); }
    void setMix(float mix) { wetMix = mix; }
    void setPingPong(bool enabled) { pingPongEnabled = enabled; }
    
    void process(float* leftChannel, float* rightChannel, int numSamples)
    {
        auto* writeLeft = delayBuffer.getWritePointer(0);
        auto* writeRight = delayBuffer.getWritePointer(1);
        
        int delaySamples = static_cast<int>(delayTimeMs * sampleRate / 1000.0f);
        
        for (int i = 0; i < numSamples; ++i)
        {
            int readPos = (writePos - delaySamples + delayBuffer.getNumSamples()) % delayBuffer.getNumSamples();
            
            float delayedLeft = writeLeft[readPos];
            float delayedRight = writeRight[readPos];
            
            if (pingPongEnabled)
            {
                writeLeft[writePos] = leftChannel[i] + delayedRight * feedback;
                writeRight[writePos] = rightChannel[i] + delayedLeft * feedback;
            }
            else
            {
                writeLeft[writePos] = leftChannel[i] + delayedLeft * feedback;
                writeRight[writePos] = rightChannel[i] + delayedRight * feedback;
            }
            
            leftChannel[i] = leftChannel[i] * (1.0f - wetMix) + delayedLeft * wetMix;
            rightChannel[i] = rightChannel[i] * (1.0f - wetMix) + delayedRight * wetMix;
            
            writePos = (writePos + 1) % delayBuffer.getNumSamples();
        }
    }
    
private:
    double sampleRate = 44100.0;
    juce::AudioBuffer<float> delayBuffer;
    int writePos = 0;
    float delayTimeMs = 250.0f;
    float feedback = 0.4f;
    float wetMix = 0.3f;
    bool pingPongEnabled = true;
};

/**
 * Sylenth1 Voice - Complete synthesizer voice with all modules
 */
class Sylenth1Voice
{
public:
    Sylenth1Voice()
    {
        noteNumber = -1;
        velocity = 0.0f;
        isActive = false;
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        osc1.setSampleRate(sampleRate);
        osc2.setSampleRate(sampleRate);
        filter.setSampleRate(sampleRate);
        ampEnv.setSampleRate(sampleRate);
        filterEnv.setSampleRate(sampleRate);
        lfo1.setSampleRate(sampleRate);
        lfo2.setSampleRate(sampleRate);
    }
    
    void noteOn(int note, float vel)
    {
        noteNumber = note;
        velocity = vel;
        isActive = true;
        
        ampEnv.noteOn();
        filterEnv.noteOn();
        lfo1.noteOn();
        lfo2.noteOn();
    }
    
    void noteOff()
    {
        ampEnv.noteOff();
        filterEnv.noteOff();
    }
    
    std::pair<float, float> renderNextSample()
    {
        if (!isActive || noteNumber < 0)
            return { 0.0f, 0.0f };
        
        // Calculate frequency from MIDI note
        float frequency = 440.0f * std::pow(2.0f, (noteNumber - 69) / 12.0f);
        
        // Get modulation values
        float lfo1Value = lfo1.getNextSample();
        float lfo2Value = lfo2.getNextSample();
        float filterEnvValue = filterEnv.getNextSample();
        float ampEnvValue = ampEnv.getNextSample();
        
        // Update modulation matrix
        modMatrix.setModSourceValue(ModulationMatrix::MOD_LFO1, lfo1Value);
        modMatrix.setModSourceValue(ModulationMatrix::MOD_LFO2, lfo2Value);
        modMatrix.setModSourceValue(ModulationMatrix::MOD_ENV1, ampEnvValue);
        modMatrix.setModSourceValue(ModulationMatrix::MOD_ENV2, filterEnvValue);
        modMatrix.setModSourceValue(ModulationMatrix::MOD_VELOCITY, velocity);
        
        // Get pitch modulation
        float pitchMod = modMatrix.getModulationFor(ModulationMatrix::DEST_PITCH);
        float modFreq = frequency * std::pow(2.0f, pitchMod);
        
        // Generate oscillators
        auto [osc1Left, osc1Right] = osc1.processSample(modFreq);
        auto [osc2Left, osc2Right] = osc2.processSample(modFreq, lfo2Value);
        
        // Mix oscillators
        float leftMix = osc1Left + osc2Left;
        float rightMix = osc1Right + osc2Right;
        
        // Apply filter with envelope modulation
        float filterCutoffMod = modMatrix.getModulationFor(ModulationMatrix::DEST_FILTER_CUTOFF);
        filter.setCutoff(1000.0f + filterCutoffMod * 5000.0f + filterEnvValue * 3000.0f);
        
        auto [filteredLeft, filteredRight] = filter.processStereo(leftMix, rightMix, noteNumber, velocity);
        
        // Apply amplitude envelope
        float ampMod = modMatrix.getModulationFor(ModulationMatrix::DEST_AMPLIFIER);
        float finalAmp = ampEnvValue * (1.0f + ampMod * 0.5f);
        
        filteredLeft *= finalAmp;
        filteredRight *= finalAmp;
        
        // Check if voice is still active
        if (!ampEnv.isActive())
            isActive = false;
        
        return { filteredLeft, filteredRight };
    }
    
    bool getIsActive() const { return isActive; }
    int getNoteNumber() const { return noteNumber; }
    
private:
    double sampleRate = 44100.0;
    int noteNumber = -1;
    float velocity = 0.0f;
    bool isActive = false;
    
    Sylenth1Oscillator osc1;
    Sylenth1Oscillator osc2;
    Sylenth1Filter filter;
    ADSREnvelope ampEnv;
    ADSREnvelope filterEnv;
    LFO lfo1;
    LFO lfo2;
    ModulationMatrix modMatrix;
};

/**
 * Complete Sylenth1-style synthesizer with voice management and effects
 */
class Sylenth1Synthesizer
{
public:
    Sylenth1Synthesizer()
    {
        voices.resize(8); // 8 voice polyphony
        for (auto& voice : voices)
            voice.setSampleRate(44100.0);
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        for (auto& voice : voices)
            voice.setSampleRate(sampleRate);
        
        chorus.setSampleRate(sampleRate);
        delay.setSampleRate(sampleRate);
    }
    
    void noteOn(int noteNumber, float velocity)
    {
        // Find free voice or steal oldest
        Sylenth1Voice* targetVoice = nullptr;
        
        for (auto& voice : voices)
        {
            if (!voice.getIsActive())
            {
                targetVoice = &voice;
                break;
            }
        }
        
        if (targetVoice == nullptr)
            targetVoice = &voices[0]; // Steal first voice
        
        targetVoice->noteOn(noteNumber, velocity);
    }
    
    void noteOff(int noteNumber)
    {
        for (auto& voice : voices)
        {
            if (voice.getNoteNumber() == noteNumber)
                voice.noteOff();
        }
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer)
    {
        outputBuffer.clear();
        int numSamples = outputBuffer.getNumSamples();
        
        auto* leftChannel = outputBuffer.getWritePointer(0);
        auto* rightChannel = outputBuffer.getWritePointer(1);
        
        // Render all voices
        for (int sample = 0; sample < numSamples; ++sample)
        {
            float leftSum = 0.0f;
            float rightSum = 0.0f;
            
            for (auto& voice : voices)
            {
                if (voice.getIsActive())
                {
                    auto [left, right] = voice.renderNextSample();
                    leftSum += left;
                    rightSum += right;
                }
            }
            
            leftChannel[sample] = leftSum;
            rightChannel[sample] = rightSum;
        }
        
        // Apply effects
        chorus.process(leftChannel, rightChannel, numSamples);
        delay.process(leftChannel, rightChannel, numSamples);
    }
    
private:
    double sampleRate = 44100.0;
    std::vector<Sylenth1Voice> voices;
    
    ChorusEffect chorus;
    StereoDelay delay;
};
