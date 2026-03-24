/*
  ==============================================================================
    PHYSICAL MODELING SYNTHESIS - COMPLETE JUCE IMPLEMENTATION
    
    Production-ready physical modeling synthesizers with authentic algorithms.
    Implements waveguide synthesis, modal synthesis, and complete physical models.
    
    CONTENTS:
    1. WAVEGUIDE SYNTHESIS - Karplus-Strong, digital waveguides
    2. MODAL SYNTHESIS - Resonant modes with damping
    3. PHYSICAL MODELS - Strings, winds, percussion
    4. EXCITATION SOURCES - Noise, bow, mallet, breath
    
    Architecture: Real-time optimized, accurate physical modeling
    Author: Physical Modeling Synthesis System
    Version: 1.0.0
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <cmath>
#include <random>

namespace PhysicalModeling
{

//==============================================================================
/** EXCITATION SOURCES - Various physical excitation models */
//==============================================================================

class ExcitationSource
{
public:
    ExcitationSource() {}
    virtual ~ExcitationSource() {}
    virtual float generateSample() = 0;
    virtual void trigger() = 0;
    virtual void setSampleRate(double sr) { sampleRate = sr; }
    
protected:
    double sampleRate = 44100.0;
};

//==============================================================================
/** Noise burst excitation for plucked strings */
class NoiseBurstExcitation : public ExcitationSource
{
public:
    NoiseBurstExcitation() 
        : distribution(-1.0f, 1.0f)
    {
        std::random_device rd;
        generator.seed(rd());
    }
    
    void trigger() override
    {
        currentSample = 0;
        isActive = true;
    }
    
    void setDuration(float milliseconds)
    {
        durationSamples = static_cast<int>(milliseconds * 0.001f * sampleRate);
    }
    
    void setAmplitude(float amp) { amplitude = amp; }
    
    float generateSample() override
    {
        if (!isActive) return 0.0f;
        
        if (currentSample >= durationSamples)
        {
            isActive = false;
            return 0.0f;
        }
        
        // Generate shaped noise burst
        float noise = distribution(generator);
        float envelope = 1.0f - (static_cast<float>(currentSample) / durationSamples);
        envelope = envelope * envelope; // Exponential decay
        
        currentSample++;
        return noise * envelope * amplitude;
    }
    
private:
    std::mt19937 generator;
    std::uniform_real_distribution<float> distribution;
    int durationSamples = 441; // 10ms at 44.1kHz
    int currentSample = 0;
    float amplitude = 1.0f;
    bool isActive = false;
};

//==============================================================================
/** Bow friction excitation for bowed strings */
class BowFrictionExcitation : public ExcitationSource
{
public:
    BowFrictionExcitation()
        : distribution(-1.0f, 1.0f)
    {
        std::random_device rd;
        generator.seed(rd());
    }
    
    void trigger() override
    {
        isActive = true;
        phase = 0.0f;
    }
    
    void release()
    {
        isActive = false;
    }
    
    void setBowForce(float force) { bowForce = juce::jlimit(0.0f, 1.0f, force); }
    void setBowVelocity(float vel) { bowVelocity = juce::jlimit(0.0f, 1.0f, vel); }
    void setBowPosition(float pos) { bowPosition = juce::jlimit(0.01f, 0.99f, pos); }
    
    float generateSample() override
    {
        if (!isActive) return 0.0f;
        
        // Simulate bow-string interaction using hyperbolic tangent friction curve
        float stringVelocity = lastStringVelocity;
        float relativeVelocity = bowVelocity - stringVelocity;
        
        // Non-linear friction model
        float friction = std::tanh(relativeVelocity * 10.0f) * bowForce;
        
        // Add slight noise for realism
        float noise = distribution(generator) * 0.02f;
        
        lastStringVelocity = friction; // Simplified feedback
        
        return (friction + noise) * amplitude;
    }
    
    void feedbackVelocity(float velocity)
    {
        lastStringVelocity = velocity;
    }
    
private:
    std::mt19937 generator;
    std::uniform_real_distribution<float> distribution;
    float bowForce = 0.5f;
    float bowVelocity = 0.5f;
    float bowPosition = 0.125f; // 1/8 from bridge
    float amplitude = 0.8f;
    float phase = 0.0f;
    float lastStringVelocity = 0.0f;
    bool isActive = false;
};

//==============================================================================
/** Mallet strike excitation for percussion */
class MalletStrikeExcitation : public ExcitationSource
{
public:
    enum MalletType
    {
        Soft,
        Medium,
        Hard,
        Wood
    };
    
    MalletStrikeExcitation()
    {
        setMalletType(Medium);
    }
    
    void trigger() override
    {
        currentSample = 0;
        isActive = true;
    }
    
    void setMalletType(MalletType type)
    {
        malletType = type;
        
        // Configure strike characteristics based on mallet type
        switch (type)
        {
            case Soft:
                stiffness = 0.3f;
                contactTime = 8.0f; // milliseconds
                spectralTilt = 0.7f;
                break;
            case Medium:
                stiffness = 0.6f;
                contactTime = 4.0f;
                spectralTilt = 0.5f;
                break;
            case Hard:
                stiffness = 0.9f;
                contactTime = 2.0f;
                spectralTilt = 0.3f;
                break;
            case Wood:
                stiffness = 1.0f;
                contactTime = 1.0f;
                spectralTilt = 0.1f;
                break;
        }
        
        updateContactSamples();
    }
    
    void setVelocity(float vel) { velocity = juce::jlimit(0.0f, 1.0f, vel); }
    
    float generateSample() override
    {
        if (!isActive) return 0.0f;
        
        if (currentSample >= contactSamples)
        {
            isActive = false;
            return 0.0f;
        }
        
        // Model mallet-surface interaction using raised cosine
        float t = static_cast<float>(currentSample) / contactSamples;
        float window = 0.5f * (1.0f - std::cos(juce::MathConstants<float>::twoPi * t));
        
        // Add spectral shaping
        float signal = window * velocity;
        
        // Apply high-frequency content based on stiffness
        if (currentSample < contactSamples / 4)
        {
            float impulse = (1.0f - spectralTilt) * stiffness;
            signal += impulse * std::exp(-5.0f * t);
        }
        
        currentSample++;
        return signal;
    }
    
private:
    void updateContactSamples()
    {
        contactSamples = static_cast<int>(contactTime * 0.001f * sampleRate);
    }
    
    MalletType malletType = Medium;
    float stiffness = 0.6f;
    float contactTime = 4.0f; // milliseconds
    float spectralTilt = 0.5f;
    float velocity = 0.8f;
    int contactSamples = 176;
    int currentSample = 0;
    bool isActive = false;
};

//==============================================================================
/** Breath pressure excitation for wind instruments */
class BreathPressureExcitation : public ExcitationSource
{
public:
    BreathPressureExcitation()
        : distribution(-1.0f, 1.0f)
    {
        std::random_device rd;
        generator.seed(rd());
    }
    
    void trigger() override
    {
        isActive = true;
        attackPhase = 0;
    }
    
    void release()
    {
        isReleasing = true;
        releasePhase = 0;
    }
    
    void setPressure(float press) { pressure = juce::jlimit(0.0f, 1.0f, press); }
    void setNoiseAmount(float amount) { noiseAmount = juce::jlimit(0.0f, 1.0f, amount); }
    void setVibrato(float rate, float depth) 
    { 
        vibratoRate = rate; 
        vibratoDepth = depth;
    }
    
    float generateSample() override
    {
        if (!isActive && !isReleasing) return 0.0f;
        
        // Attack envelope
        float envelope = 1.0f;
        if (attackPhase < attackSamples)
        {
            float t = static_cast<float>(attackPhase) / attackSamples;
            envelope = t * t * (3.0f - 2.0f * t); // Smooth step
            attackPhase++;
        }
        
        // Release envelope
        if (isReleasing)
        {
            float t = static_cast<float>(releasePhase) / releaseSamples;
            envelope *= 1.0f - t;
            releasePhase++;
            
            if (releasePhase >= releaseSamples)
            {
                isReleasing = false;
                isActive = false;
                return 0.0f;
            }
        }
        
        // Add vibrato
        vibratoPhase += vibratoRate * juce::MathConstants<float>::twoPi / sampleRate;
        if (vibratoPhase > juce::MathConstants<float>::twoPi)
            vibratoPhase -= juce::MathConstants<float>::twoPi;
        
        float vibrato = 1.0f + vibratoDepth * std::sin(vibratoPhase);
        
        // Add breath noise
        float noise = distribution(generator) * noiseAmount * 0.1f;
        
        // Combine pressure, vibrato, and noise
        float breathSignal = (pressure * vibrato + noise) * envelope;
        
        return breathSignal;
    }
    
private:
    std::mt19937 generator;
    std::uniform_real_distribution<float> distribution;
    float pressure = 0.7f;
    float noiseAmount = 0.2f;
    float vibratoRate = 5.0f; // Hz
    float vibratoDepth = 0.02f;
    float vibratoPhase = 0.0f;
    int attackSamples = 2205; // 50ms at 44.1kHz
    int releaseSamples = 4410; // 100ms
    int attackPhase = 0;
    int releasePhase = 0;
    bool isActive = false;
    bool isReleasing = false;
};

//==============================================================================
/** WAVEGUIDE SYNTHESIS - Digital waveguide string model */
//==============================================================================

class KarplusStrongString
{
public:
    KarplusStrongString()
    {
        noiseExcitation = std::make_unique<NoiseBurstExcitation>();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        noiseExcitation->setSampleRate(sr);
        updateDelayLength();
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        updateDelayLength();
    }
    
    void setDamping(float damp)
    {
        damping = juce::jlimit(0.0f, 0.999f, damp);
        updateFilterCoefficients();
    }
    
    void setStretch(float str)
    {
        stretch = juce::jlimit(0.0f, 1.0f, str);
    }
    
    void setPickPosition(float pos)
    {
        pickPosition = juce::jlimit(0.01f, 0.5f, pos);
    }
    
    void trigger(float velocity)
    {
        // Reset state
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
        writeIndex = 0;
        
        // Trigger excitation
        noiseExcitation->setAmplitude(velocity);
        noiseExcitation->setDuration(1.0f); // 1ms burst
        noiseExcitation->trigger();
        
        // Fill delay line with initial excitation
        for (int i = 0; i < delayLength; ++i)
        {
            float excitation = noiseExcitation->generateSample();
            
            // Apply pick position filtering
            int pickSample = static_cast<int>(pickPosition * delayLength);
            if (i == pickSample)
                excitation *= 2.0f; // Emphasize pick position
            
            delayLine[i] = excitation;
        }
    }
    
    float process()
    {
        if (delayLength <= 0) return 0.0f;
        
        // Read from delay line
        float output = delayLine[writeIndex];
        
        // Apply loop filter (damping)
        float filtered = (1.0f - damping) * output + damping * lastOutput;
        
        // Apply DC blocker
        filtered = filtered - dcBlockerState + 0.995f * lastFiltered;
        dcBlockerState = output;
        lastFiltered = filtered;
        
        // Apply string stretch (all-pass dispersion)
        if (stretch > 0.0f)
        {
            float stretched = allPassCoeff * (filtered - lastAllPassOut) + lastAllPassIn;
            lastAllPassIn = filtered;
            lastAllPassOut = stretched;
            filtered = stretched;
        }
        
        // Write back to delay line
        delayLine[writeIndex] = filtered;
        
        // Advance write pointer
        writeIndex = (writeIndex + 1) % delayLength;
        
        lastOutput = output;
        return output * 0.5f; // Scale output
    }
    
private:
    void updateDelayLength()
    {
        if (frequency > 0.0f)
        {
            delayLength = static_cast<int>(sampleRate / frequency);
            delayLength = juce::jmax(1, delayLength);
            delayLine.resize(delayLength + 1, 0.0f);
        }
    }
    
    void updateFilterCoefficients()
    {
        // Update all-pass coefficient for stretch
        allPassCoeff = (1.0f - stretch) / (1.0f + stretch);
    }
    
    std::unique_ptr<NoiseBurstExcitation> noiseExcitation;
    std::vector<float> delayLine;
    int delayLength = 0;
    int writeIndex = 0;
    double sampleRate = 44100.0;
    float frequency = 440.0f;
    float damping = 0.5f;
    float stretch = 0.0f;
    float pickPosition = 0.125f;
    float lastOutput = 0.0f;
    float lastFiltered = 0.0f;
    float dcBlockerState = 0.0f;
    float allPassCoeff = 0.0f;
    float lastAllPassIn = 0.0f;
    float lastAllPassOut = 0.0f;
};

//==============================================================================
/** Digital waveguide for wind instruments */
class DigitalWaveguide
{
public:
    DigitalWaveguide()
    {
        breathExcitation = std::make_unique<BreathPressureExcitation>();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        breathExcitation->setSampleRate(sr);
        updateBoreLength();
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        updateBoreLength();
    }
    
    void setBoreDiameter(float diameter)
    {
        boreDiameter = juce::jlimit(0.1f, 2.0f, diameter);
        updateReflectionCoefficient();
    }
    
    void setBlowPressure(float pressure)
    {
        breathExcitation->setPressure(pressure);
    }
    
    void trigger(float velocity)
    {
        breathExcitation->setPressure(velocity);
        breathExcitation->setNoiseAmount(0.15f);
        breathExcitation->setVibrato(5.5f, 0.03f);
        breathExcitation->trigger();
        
        // Reset waveguide state
        std::fill(forwardWave.begin(), forwardWave.end(), 0.0f);
        std::fill(backwardWave.begin(), backwardWave.end(), 0.0f);
        writeIndex = 0;
    }
    
    void release()
    {
        breathExcitation->release();
    }
    
    float process()
    {
        if (boreLength <= 0) return 0.0f;
        
        // Get excitation (breath pressure modulated by reed/embouchure)
        float excitation = breathExcitation->generateSample();
        
        // Read from backward traveling wave (reflection from bell)
        float backward = backwardWave[writeIndex];
        
        // Non-linear reed/embouchure model
        float pressureDiff = excitation - backward;
        float reedOpening = std::tanh(pressureDiff * 2.0f);
        float airflow = reedOpening * excitation;
        
        // Forward traveling wave
        forwardWave[writeIndex] = airflow;
        
        // Calculate output at bell (with radiation)
        int bellIndex = (writeIndex + boreLength / 2) % boreLength;
        float output = forwardWave[bellIndex] * (1.0f + reflectionCoeff);
        
        // Calculate reflection from bell
        float reflected = forwardWave[bellIndex] * (-reflectionCoeff);
        backwardWave[bellIndex] = reflected;
        
        // Apply losses
        output *= 0.9995f; // Slight damping
        
        // Advance pointers
        writeIndex = (writeIndex + 1) % boreLength;
        
        return output * 0.3f;
    }
    
private:
    void updateBoreLength()
    {
        if (frequency > 0.0f)
        {
            boreLength = static_cast<int>(sampleRate / (2.0f * frequency));
            boreLength = juce::jmax(2, boreLength);
            forwardWave.resize(boreLength, 0.0f);
            backwardWave.resize(boreLength, 0.0f);
        }
    }
    
    void updateReflectionCoefficient()
    {
        // Bell reflection coefficient based on bore diameter
        reflectionCoeff = -0.5f * boreDiameter;
        reflectionCoeff = juce::jlimit(-0.95f, -0.1f, reflectionCoeff);
    }
    
    std::unique_ptr<BreathPressureExcitation> breathExcitation;
    std::vector<float> forwardWave;
    std::vector<float> backwardWave;
    int boreLength = 0;
    int writeIndex = 0;
    double sampleRate = 44100.0;
    float frequency = 440.0f;
    float boreDiameter = 1.0f;
    float reflectionCoeff = -0.5f;
};

//==============================================================================
/** MODAL SYNTHESIS - Resonant modes with damping */
//==============================================================================

class ModalResonator
{
public:
    struct Mode
    {
        float frequency;      // Modal frequency in Hz
        float amplitude;      // Relative amplitude
        float decay;          // Decay time in seconds
        
        Mode(float f, float a, float d)
            : frequency(f), amplitude(a), decay(d) {}
    };
    
    ModalResonator()
    {
        malletExcitation = std::make_unique<MalletStrikeExcitation>();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        malletExcitation->setSampleRate(sr);
        updateFilters();
    }
    
    void addMode(float frequency, float amplitude, float decay)
    {
        modes.push_back(Mode(frequency, amplitude, decay));
        updateFilters();
    }
    
    void clearModes()
    {
        modes.clear();
        resonators.clear();
    }
    
    void setMalletType(MalletStrikeExcitation::MalletType type)
    {
        malletExcitation->setMalletType(type);
    }
    
    void trigger(float velocity)
    {
        malletExcitation->setVelocity(velocity);
        malletExcitation->trigger();
        
        // Reset all resonators
        for (auto& res : resonators)
        {
            res.z1 = 0.0f;
            res.z2 = 0.0f;
        }
    }
    
    float process()
    {
        // Generate excitation
        float excitation = malletExcitation->generateSample();
        
        // Process through all modal resonators
        float output = 0.0f;
        
        for (auto& res : resonators)
        {
            // Second-order resonator (biquad)
            float input = excitation * res.amplitude;
            float out = res.b0 * input + res.b1 * res.z1 + res.b2 * res.z2
                      - res.a1 * res.z1 - res.a2 * res.z2;
            
            res.z2 = res.z1;
            res.z1 = out;
            
            output += out;
        }
        
        return output * 0.5f;
    }
    
private:
    struct ResonatorState
    {
        float b0, b1, b2;  // Feedforward coefficients
        float a1, a2;      // Feedback coefficients
        float z1, z2;      // State variables
        float amplitude;
    };
    
    void updateFilters()
    {
        resonators.clear();
        
        for (const auto& mode : modes)
        {
            ResonatorState res;
            
            // Calculate resonator coefficients
            float omega = juce::MathConstants<float>::twoPi * mode.frequency / sampleRate;
            float r = std::exp(-1.0f / (mode.decay * sampleRate));
            
            res.b0 = 1.0f - r;
            res.b1 = 0.0f;
            res.b2 = 0.0f;
            res.a1 = -2.0f * r * std::cos(omega);
            res.a2 = r * r;
            res.z1 = 0.0f;
            res.z2 = 0.0f;
            res.amplitude = mode.amplitude;
            
            resonators.push_back(res);
        }
    }
    
    std::unique_ptr<MalletStrikeExcitation> malletExcitation;
    std::vector<Mode> modes;
    std::vector<ResonatorState> resonators;
    double sampleRate = 44100.0;
};

//==============================================================================
/** COMPLETE PHYSICAL MODELS */
//==============================================================================

/** Plucked string model (guitar, harp, etc.) */
class PluckedStringModel
{
public:
    PluckedStringModel()
    {
        karplusStrong = std::make_unique<KarplusStrongString>();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        karplusStrong->setSampleRate(sr);
    }
    
    void setNote(int midiNote, float velocity)
    {
        float freq = 440.0f * std::pow(2.0f, (midiNote - 69) / 12.0f);
        karplusStrong->setFrequency(freq);
        karplusStrong->trigger(velocity);
    }
    
    void setBrightness(float brightness)
    {
        // Brightness controls damping (inverse relationship)
        float damping = 1.0f - brightness;
        karplusStrong->setDamping(damping * 0.7f);
    }
    
    void setInharmonicity(float inharmonic)
    {
        karplusStrong->setStretch(inharmonic);
    }
    
    void setPickPosition(float position)
    {
        karplusStrong->setPickPosition(position);
    }
    
    float process()
    {
        return karplusStrong->process();
    }
    
private:
    std::unique_ptr<KarplusStrongString> karplusStrong;
    double sampleRate = 44100.0;
};

//==============================================================================
/** Bowed string model (violin, cello, etc.) */
class BowedStringModel
{
public:
    BowedStringModel()
    {
        bowExcitation = std::make_unique<BowFrictionExcitation>();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        bowExcitation->setSampleRate(sr);
        updateDelayLength();
    }
    
    void setNote(int midiNote)
    {
        frequency = 440.0f * std::pow(2.0f, (midiNote - 69) / 12.0f);
        updateDelayLength();
    }
    
    void setBowPressure(float pressure)
    {
        bowExcitation->setBowForce(pressure);
    }
    
    void setBowVelocity(float velocity)
    {
        bowExcitation->setBowVelocity(velocity);
    }
    
    void setBowPosition(float position)
    {
        bowExcitation->setBowPosition(position);
    }
    
    void trigger()
    {
        bowExcitation->trigger();
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
        writeIndex = 0;
    }
    
    void release()
    {
        bowExcitation->release();
    }
    
    float process()
    {
        if (delayLength <= 0) return 0.0f;
        
        // Get bow excitation
        float excitation = bowExcitation->generateSample();
        
        // Read from delay line (string displacement)
        float stringOutput = delayLine[writeIndex];
        
        // Bow-string interaction point
        float interaction = excitation + stringOutput * 0.5f;
        
        // Apply reflection filter (damping + dispersion)
        float filtered = reflectionFilter(interaction);
        
        // Write to delay line
        delayLine[writeIndex] = filtered;
        
        // Feedback string velocity to bow model
        bowExcitation->feedbackVelocity(stringOutput);
        
        // Advance delay line
        writeIndex = (writeIndex + 1) % delayLength;
        
        return stringOutput * 0.4f;
    }
    
private:
    float reflectionFilter(float input)
    {
        // One-pole lowpass for damping
        float damped = input * 0.3f + filterState * 0.7f;
        filterState = damped;
        return damped;
    }
    
    void updateDelayLength()
    {
        if (frequency > 0.0f)
        {
            delayLength = static_cast<int>(sampleRate / frequency);
            delayLength = juce::jmax(2, delayLength);
            delayLine.resize(delayLength, 0.0f);
        }
    }
    
    std::unique_ptr<BowFrictionExcitation> bowExcitation;
    std::vector<float> delayLine;
    int delayLength = 0;
    int writeIndex = 0;
    double sampleRate = 44100.0;
    float frequency = 440.0f;
    float filterState = 0.0f;
};

//==============================================================================
/** Wind instrument model (flute, clarinet, etc.) */
class WindInstrumentModel
{
public:
    enum InstrumentType
    {
        Flute,      // Open-open tube
        Clarinet,   // Closed-open tube
        Oboe,       // Double reed
        Saxophone   // Single reed with conical bore
    };
    
    WindInstrumentModel()
    {
        waveguide = std::make_unique<DigitalWaveguide>();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        waveguide->setSampleRate(sr);
    }
    
    void setInstrumentType(InstrumentType type)
    {
        instrumentType = type;
        
        switch (type)
        {
            case Flute:
                waveguide->setBoreDiameter(0.8f);
                break;
            case Clarinet:
                waveguide->setBoreDiameter(1.2f);
                break;
            case Oboe:
                waveguide->setBoreDiameter(0.6f);
                break;
            case Saxophone:
                waveguide->setBoreDiameter(1.5f);
                break;
        }
    }
    
    void setNote(int midiNote, float velocity)
    {
        float freq = 440.0f * std::pow(2.0f, (midiNote - 69) / 12.0f);
        
        // Clarinets sound an octave lower (closed tube)
        if (instrumentType == Clarinet)
            freq *= 0.5f;
        
        waveguide->setFrequency(freq);
        waveguide->trigger(velocity);
    }
    
    void release()
    {
        waveguide->release();
    }
    
    void setBreathPressure(float pressure)
    {
        waveguide->setBlowPressure(pressure);
    }
    
    float process()
    {
        return waveguide->process();
    }
    
private:
    std::unique_ptr<DigitalWaveguide> waveguide;
    InstrumentType instrumentType = Flute;
    double sampleRate = 44100.0;
};

//==============================================================================
/** Percussion model (bells, bars, drums) */
class PercussionModel
{
public:
    enum PercussionType
    {
        Bell,
        MetalBar,
        WoodenBar,
        Drum
    };
    
    PercussionModel()
    {
        modalSynth = std::make_unique<ModalResonator>();
        initializeBellModes();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        modalSynth->setSampleRate(sr);
    }
    
    void setPercussionType(PercussionType type)
    {
        percussionType = type;
        
        switch (type)
        {
            case Bell:
                initializeBellModes();
                modalSynth->setMalletType(MalletStrikeExcitation::Medium);
                break;
            case MetalBar:
                initializeMetalBarModes();
                modalSynth->setMalletType(MalletStrikeExcitation::Hard);
                break;
            case WoodenBar:
                initializeWoodenBarModes();
                modalSynth->setMalletType(MalletStrikeExcitation::Wood);
                break;
            case Drum:
                initializeDrumModes();
                modalSynth->setMalletType(MalletStrikeExcitation::Soft);
                break;
        }
    }
    
    void setNote(int midiNote, float velocity)
    {
        fundamentalFreq = 440.0f * std::pow(2.0f, (midiNote - 69) / 12.0f);
        updateModes();
        modalSynth->trigger(velocity);
    }
    
    float process()
    {
        return modalSynth->process();
    }
    
private:
    void initializeBellModes()
    {
        modalSynth->clearModes();
        // Bell has inharmonic partials
        modeRatios = {1.0f, 2.76f, 5.40f, 8.93f, 13.34f, 18.64f};
        modeAmplitudes = {1.0f, 0.7f, 0.5f, 0.3f, 0.2f, 0.1f};
        modeDecays = {3.0f, 2.5f, 2.0f, 1.5f, 1.0f, 0.8f};
    }
    
    void initializeMetalBarModes()
    {
        modalSynth->clearModes();
        // Metal bar has harmonic-like partials
        modeRatios = {1.0f, 2.76f, 5.40f, 8.93f};
        modeAmplitudes = {1.0f, 0.6f, 0.4f, 0.2f};
        modeDecays = {4.0f, 3.5f, 3.0f, 2.5f};
    }
    
    void initializeWoodenBarModes()
    {
        modalSynth->clearModes();
        // Wooden bar has slightly inharmonic partials
        modeRatios = {1.0f, 2.57f, 4.64f, 6.99f};
        modeAmplitudes = {1.0f, 0.5f, 0.3f, 0.15f};
        modeDecays = {2.0f, 1.5f, 1.2f, 1.0f};
    }
    
    void initializeDrumModes()
    {
        modalSynth->clearModes();
        // Drum has very inharmonic partials (circular membrane)
        modeRatios = {1.0f, 1.59f, 2.14f, 2.30f, 2.65f, 2.92f};
        modeAmplitudes = {1.0f, 0.8f, 0.6f, 0.5f, 0.4f, 0.3f};
        modeDecays = {0.8f, 0.7f, 0.6f, 0.5f, 0.4f, 0.3f};
    }
    
    void updateModes()
    {
        modalSynth->clearModes();
        
        for (size_t i = 0; i < modeRatios.size(); ++i)
        {
            float freq = fundamentalFreq * modeRatios[i];
            float amp = modeAmplitudes[i];
            float decay = modeDecays[i];
            
            modalSynth->addMode(freq, amp, decay);
        }
    }
    
    std::unique_ptr<ModalResonator> modalSynth;
    PercussionType percussionType = Bell;
    std::vector<float> modeRatios;
    std::vector<float> modeAmplitudes;
    std::vector<float> modeDecays;
    float fundamentalFreq = 440.0f;
    double sampleRate = 44100.0;
};

//==============================================================================
/** JUCE AUDIO PROCESSOR - Physical Modeling Synthesizer */
//==============================================================================

class PhysicalModelingSynthesizer : public juce::AudioProcessor
{
public:
    PhysicalModelingSynthesizer()
        : AudioProcessor(BusesProperties()
                        .withOutput("Output", juce::AudioChannelSet::stereo(), true))
    {
        // Initialize all models
        pluckedString = std::make_unique<PluckedStringModel>();
        bowedString = std::make_unique<BowedStringModel>();
        windInstrument = std::make_unique<WindInstrumentModel>();
        percussion = std::make_unique<PercussionModel>();
        
        // Set default instrument
        currentModel = ModelType::PluckedString;
    }
    
    enum ModelType
    {
        PluckedString,
        BowedString,
        WindInstrument,
        Percussion
    };
    
    void setModel(ModelType model) { currentModel = model; }
    
    void prepareToPlay(double sampleRate, int samplesPerBlock) override
    {
        pluckedString->setSampleRate(sampleRate);
        bowedString->setSampleRate(sampleRate);
        windInstrument->setSampleRate(sampleRate);
        percussion->setSampleRate(sampleRate);
        
        // Configure wind instrument
        windInstrument->setInstrumentType(WindInstrumentModel::Flute);
        
        // Configure percussion
        percussion->setPercussionType(PercussionModel::Bell);
    }
    
    void releaseResources() override {}
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages) override
    {
        buffer.clear();
        
        // Process MIDI events
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                int note = message.getNoteNumber();
                float velocity = message.getFloatVelocity();
                
                switch (currentModel)
                {
                    case PluckedString:
                        pluckedString->setNote(note, velocity);
                        break;
                    case BowedString:
                        bowedString->setNote(note);
                        bowedString->setBowVelocity(velocity);
                        bowedString->trigger();
                        break;
                    case WindInstrument:
                        windInstrument->setNote(note, velocity);
                        break;
                    case Percussion:
                        percussion->setNote(note, velocity);
                        break;
                }
            }
            else if (message.isNoteOff())
            {
                if (currentModel == BowedString)
                    bowedString->release();
                else if (currentModel == WindInstrument)
                    windInstrument->release();
            }
        }
        
        // Generate audio
        auto* leftChannel = buffer.getWritePointer(0);
        auto* rightChannel = buffer.getWritePointer(1);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            float output = 0.0f;
            
            switch (currentModel)
            {
                case PluckedString:
                    output = pluckedString->process();
                    break;
                case BowedString:
                    output = bowedString->process();
                    break;
                case WindInstrument:
                    output = windInstrument->process();
                    break;
                case Percussion:
                    output = percussion->process();
                    break;
            }
            
            // Apply master gain
            output *= 0.7f;
            
            leftChannel[sample] = output;
            rightChannel[sample] = output;
        }
    }
    
    //==============================================================================
    const juce::String getName() const override { return "Physical Modeling Synth"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    double getTailLengthSeconds() const override { return 2.0; }
    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram(int) override {}
    const juce::String getProgramName(int) override { return "Default"; }
    void changeProgramName(int, const juce::String&) override {}
    void getStateInformation(juce::MemoryBlock&) override {}
    void setStateInformation(const void*, int) override {}
    
    juce::AudioProcessorEditor* createEditor() override { return nullptr; }
    bool hasEditor() const override { return false; }
    
private:
    std::unique_ptr<PluckedStringModel> pluckedString;
    std::unique_ptr<BowedStringModel> bowedString;
    std::unique_ptr<WindInstrumentModel> windInstrument;
    std::unique_ptr<PercussionModel> percussion;
    
    ModelType currentModel = PluckedString;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(PhysicalModelingSynthesizer)
};

} // namespace PhysicalModeling
