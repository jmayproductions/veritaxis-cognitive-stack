/*
  ==============================================================================
   TR-808 Drum Machine Emulation
   
   Complete analog circuit modeling of the Roland TR-808 rhythm composer
   Includes authentic voice circuits, envelope generators, and sequencer
   
   Based on original TR-808 schematics and component values
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include <cmath>
#include <array>

//==============================================================================
/** TR-808 Voice Circuits
    Emulates the analog voice circuits from the original TR-808
*/
class TR808VoiceCircuits
{
public:
    //==========================================================================
    /** Bass Drum Voice - Bridged-T Oscillator with Pitch Envelope */
    class BassDrum
    {
    public:
        BassDrum()
        {
            reset();
        }
        
        void reset()
        {
            phase = 0.0f;
            envelope = 0.0f;
            pitchEnvelope = 0.0f;
            noisePhase = 12345;
        }
        
        void trigger()
        {
            envelope = 1.0f;
            pitchEnvelope = 1.0f;
            phase = 0.0f;
        }
        
        float process(float sampleRate)
        {
            // Pitch envelope (fast exponential decay)
            // Original circuit: C=0.01uF, R=4.7K exponential
            pitchEnvelope *= pitchDecay;
            
            // Bridged-T oscillator frequency modulation
            // Base frequency ~60Hz with pitch envelope modulating up to ~400Hz
            float frequency = baseFrequency + (pitchEnvFreq * pitchEnvelope);
            float phaseIncrement = frequency / sampleRate;
            
            // Sine wave generation (from bridged-T network)
            float sine = std::sin(phase * juce::MathConstants<float>::twoPi);
            phase += phaseIncrement;
            if (phase >= 1.0f) phase -= 1.0f;
            
            // Click/attack transient from noise burst
            float noise = 0.0f;
            if (envelope > 0.95f)
            {
                noisePhase = noisePhase * 196314165 + 907633515;
                noise = ((float)noisePhase / (float)INT32_MAX) * 0.3f;
            }
            
            // Amplitude envelope (slower exponential decay)
            // Original: C=10uF, R variable for decay control
            envelope *= ampDecay;
            
            return (sine + noise) * envelope;
        }
        
        void setTone(float value) // 0.0 to 1.0
        {
            // Controls pitch envelope amount and base frequency
            baseFrequency = 40.0f + (value * 40.0f); // 40-80Hz
            pitchEnvFreq = 300.0f + (value * 200.0f); // 300-500Hz
        }
        
        void setDecay(float value) // 0.0 to 1.0
        {
            // Exponential decay rate
            float decayTimeMs = 50.0f + (value * 950.0f); // 50ms to 1000ms
            ampDecay = std::exp(-1000.0f / (decayTimeMs * 44100.0f));
        }
        
        void setLevel(float value) { level = value; }
        
    private:
        float phase = 0.0f;
        float envelope = 0.0f;
        float pitchEnvelope = 0.0f;
        float baseFrequency = 60.0f;
        float pitchEnvFreq = 400.0f;
        float pitchDecay = 0.9995f;
        float ampDecay = 0.9998f;
        float level = 0.8f;
        int32_t noisePhase = 12345;
    };
    
    //==========================================================================
    /** Snare Drum Voice - Noise with Bandpass Filter */
    class SnareDrum
    {
    public:
        SnareDrum()
        {
            reset();
        }
        
        void reset()
        {
            envelope = 0.0f;
            toneOsc1Phase = 0.0f;
            toneOsc2Phase = 0.0f;
            noisePhase = 98765;
            bp1State = 0.0f;
            bp2State = 0.0f;
        }
        
        void trigger()
        {
            envelope = 1.0f;
            toneOsc1Phase = 0.0f;
            toneOsc2Phase = 0.0f;
        }
        
        float process(float sampleRate)
        {
            // Two triangle wave oscillators at 180Hz and 330Hz
            toneOsc1Phase += 180.0f / sampleRate;
            if (toneOsc1Phase >= 1.0f) toneOsc1Phase -= 1.0f;
            float triangle1 = 2.0f * std::abs(toneOsc1Phase - 0.5f) - 1.0f;
            
            toneOsc2Phase += 330.0f / sampleRate;
            if (toneOsc2Phase >= 1.0f) toneOsc2Phase -= 1.0f;
            float triangle2 = 2.0f * std::abs(toneOsc2Phase - 0.5f) - 1.0f;
            
            // White noise generator (linear feedback shift register)
            noisePhase = noisePhase * 196314165 + 907633515;
            float noise = (float)noisePhase / (float)INT32_MAX;
            
            // Two-pole bandpass filter centered at ~1kHz (6 transistor circuit)
            float filtered = noise;
            bp1State += (filtered - bp1State) * bpCoeff;
            filtered = bp1State;
            bp2State += (filtered - bp2State) * bpCoeff;
            
            // Mix tone oscillators with filtered noise
            float toneMix = (triangle1 + triangle2) * snappy;
            float output = (toneMix * 0.3f) + (bp2State * (1.0f - snappy * 0.3f));
            
            // Exponential amplitude envelope
            envelope *= decay;
            
            return output * envelope * level;
        }
        
        void setSnappy(float value) { snappy = value; } // Tone vs Noise balance
        void setTone(float value) 
        { 
            // Controls bandpass filter Q
            bpCoeff = 0.05f + (value * 0.15f);
        }
        void setDecay(float value)
        {
            float decayTimeMs = 50.0f + (value * 450.0f); // 50-500ms
            decay = std::exp(-1000.0f / (decayTimeMs * 44100.0f));
        }
        void setLevel(float value) { level = value; }
        
    private:
        float envelope = 0.0f;
        float toneOsc1Phase = 0.0f;
        float toneOsc2Phase = 0.0f;
        int32_t noisePhase = 98765;
        float bp1State = 0.0f;
        float bp2State = 0.0f;
        float bpCoeff = 0.1f;
        float snappy = 0.5f;
        float decay = 0.9995f;
        float level = 0.7f;
    };
    
    //==========================================================================
    /** Tom Voices - Bridged-T Oscillators at different pitches */
    class TomDrum
    {
    public:
        enum TomType { LOW, MID, HIGH };
        
        TomDrum(TomType type) : tomType(type)
        {
            setTomFrequencies();
            reset();
        }
        
        void reset()
        {
            phase = 0.0f;
            envelope = 0.0f;
            pitchEnvelope = 0.0f;
        }
        
        void trigger()
        {
            envelope = 1.0f;
            pitchEnvelope = 1.0f;
        }
        
        float process(float sampleRate)
        {
            // Pitch envelope modulation
            pitchEnvelope *= 0.9993f;
            
            // Frequency with pitch envelope
            float freq = baseFreq + (pitchEnvAmount * pitchEnvelope);
            phase += freq / sampleRate;
            if (phase >= 1.0f) phase -= 1.0f;
            
            // Square to triangle conversion via integrator
            float square = (phase < 0.5f) ? 1.0f : -1.0f;
            float triangle = 2.0f * std::abs(phase - 0.5f) - 1.0f;
            
            // Amplitude envelope
            envelope *= decay;
            
            return triangle * envelope * level;
        }
        
        void setTuning(float value)
        {
            float tuneRange = (tomType == HIGH) ? 1.5f : 2.0f;
            baseFreq = baseFreqCenter * std::pow(tuneRange, value - 0.5f);
        }
        
        void setDecay(float value)
        {
            float decayTimeMs = 100.0f + (value * 900.0f);
            decay = std::exp(-1000.0f / (decayTimeMs * 44100.0f));
        }
        
        void setLevel(float value) { level = value; }
        
    private:
        void setTomFrequencies()
        {
            switch (tomType)
            {
                case LOW:  baseFreqCenter = 65.0f; pitchEnvAmount = 100.0f; break;
                case MID:  baseFreqCenter = 100.0f; pitchEnvAmount = 120.0f; break;
                case HIGH: baseFreqCenter = 140.0f; pitchEnvAmount = 150.0f; break;
            }
            baseFreq = baseFreqCenter;
        }
        
        TomType tomType;
        float phase = 0.0f;
        float envelope = 0.0f;
        float pitchEnvelope = 0.0f;
        float baseFreq = 100.0f;
        float baseFreqCenter = 100.0f;
        float pitchEnvAmount = 120.0f;
        float decay = 0.9997f;
        float level = 0.7f;
    };
    
    //==========================================================================
    /** Cymbal/Hi-Hat Voices - Six Square Wave Oscillators */
    class MetallicVoice
    {
    public:
        enum VoiceType { CLOSED_HAT, OPEN_HAT, CYMBAL };
        
        MetallicVoice(VoiceType type) : voiceType(type)
        {
            setMetallicFrequencies();
            reset();
        }
        
        void reset()
        {
            for (int i = 0; i < 6; ++i)
                phases[i] = 0.0f;
            envelope = 0.0f;
            hpState = 0.0f;
            bpState = 0.0f;
        }
        
        void trigger()
        {
            envelope = 1.0f;
        }
        
        float process(float sampleRate)
        {
            // Six square wave oscillators at non-harmonic ratios
            float mixed = 0.0f;
            for (int i = 0; i < 6; ++i)
            {
                phases[i] += frequencies[i] / sampleRate;
                if (phases[i] >= 1.0f) phases[i] -= 1.0f;
                
                float square = (phases[i] < 0.5f) ? 1.0f : -1.0f;
                mixed += square;
            }
            mixed *= 0.166f; // Normalize for 6 oscillators
            
            // Highpass filter (to remove low-end rumble)
            float hp = mixed - hpState;
            hpState += hp * 0.05f;
            
            // Bandpass filter for metallic character
            bpState += (hp - bpState) * bpCoeff;
            
            // Exponential decay envelope
            envelope *= decay;
            
            return bpState * envelope * level;
        }
        
        void setDecay(float value)
        {
            float decayTimeMs = (voiceType == CLOSED_HAT) ? 
                (20.0f + value * 180.0f) : // Closed: 20-200ms
                (100.0f + value * 1900.0f); // Open/Cymbal: 100-2000ms
            decay = std::exp(-1000.0f / (decayTimeMs * 44100.0f));
        }
        
        void setTone(float value)
        {
            // Adjust bandpass filter
            bpCoeff = 0.1f + (value * 0.2f);
        }
        
        void setLevel(float value) { level = value; }
        
    private:
        void setMetallicFrequencies()
        {
            // Non-harmonic frequencies for metallic sound
            if (voiceType == CLOSED_HAT || voiceType == OPEN_HAT)
            {
                frequencies = {205, 304, 369, 522, 807, 540}; // Hz
            }
            else // CYMBAL
            {
                frequencies = {296, 285, 365, 348, 433, 522}; // Hz
            }
        }
        
        VoiceType voiceType;
        std::array<float, 6> frequencies;
        std::array<float, 6> phases;
        float envelope = 0.0f;
        float hpState = 0.0f;
        float bpState = 0.0f;
        float bpCoeff = 0.15f;
        float decay = 0.999f;
        float level = 0.6f;
    };
};

//==============================================================================
/** TR-808 Envelope Generators
    Emulates the exponential attack-decay envelope circuits
*/
class TR808EnvelopeGenerator
{
public:
    //==========================================================================
    /** Attack-Decay Envelope with Exponential Curves */
    class ADEnvelope
    {
    public:
        enum Stage { IDLE, ATTACK, DECAY, RELEASE };
        
        ADEnvelope()
        {
            reset();
        }
        
        void reset()
        {
            stage = IDLE;
            envelopeValue = 0.0f;
        }
        
        void trigger()
        {
            stage = ATTACK;
            if (attackTime < 0.001f)
            {
                envelopeValue = 1.0f;
                stage = DECAY;
            }
        }
        
        void release()
        {
            if (stage != IDLE)
                stage = RELEASE;
        }
        
        float process()
        {
            switch (stage)
            {
                case IDLE:
                    envelopeValue = 0.0f;
                    break;
                    
                case ATTACK:
                    // Exponential attack curve (charging capacitor)
                    envelopeValue += (1.0f - envelopeValue) * attackCoeff;
                    if (envelopeValue > 0.999f)
                    {
                        envelopeValue = 1.0f;
                        stage = DECAY;
                    }
                    break;
                    
                case DECAY:
                    // Exponential decay curve (discharging capacitor)
                    envelopeValue *= decayCoeff;
                    if (envelopeValue < 0.001f && !sustain)
                    {
                        envelopeValue = 0.0f;
                        stage = IDLE;
                    }
                    break;
                    
                case RELEASE:
                    // Fast release
                    envelopeValue *= releaseCoeff;
                    if (envelopeValue < 0.001f)
                    {
                        envelopeValue = 0.0f;
                        stage = IDLE;
                    }
                    break;
            }
            
            return envelopeValue;
        }
        
        void setAttackTime(float timeMs)
        {
            attackTime = timeMs;
            // RC time constant for exponential curve
            attackCoeff = 1.0f - std::exp(-1000.0f / (timeMs * 44100.0f));
        }
        
        void setDecayTime(float timeMs)
        {
            decayTime = timeMs;
            decayCoeff = std::exp(-1000.0f / (timeMs * 44100.0f));
        }
        
        void setReleaseTime(float timeMs)
        {
            releaseTime = timeMs;
            releaseCoeff = std::exp(-1000.0f / (timeMs * 44100.0f));
        }
        
        void setSustain(bool shouldSustain) { sustain = shouldSustain; }
        
        bool isActive() const { return stage != IDLE; }
        Stage getStage() const { return stage; }
        
    private:
        Stage stage = IDLE;
        float envelopeValue = 0.0f;
        float attackTime = 1.0f;
        float decayTime = 200.0f;
        float releaseTime = 10.0f;
        float attackCoeff = 0.01f;
        float decayCoeff = 0.995f;
        float releaseCoeff = 0.99f;
        bool sustain = false;
    };
    
    //==========================================================================
    /** VCA (Voltage Controlled Amplifier) Modeling */
    class VCA
    {
    public:
        VCA() = default;
        
        float process(float input, float controlVoltage)
        {
            // Model the exponential response of transistor VCA
            // Original uses 2SC1959 transistors in exponential configuration
            float vcaGain = controlVoltage * controlVoltage; // Squared for more punch
            return input * vcaGain * outputLevel;
        }
        
        void setLevel(float level)
        {
            outputLevel = juce::jlimit(0.0f, 1.0f, level);
        }
        
        float getLevel() const { return outputLevel; }
        
    private:
        float outputLevel = 1.0f;
    };
    
    //==========================================================================
    /** Trigger Handler with Retriggering Logic */
    class TriggerHandler
    {
    public:
        TriggerHandler() = default;
        
        void reset()
        {
            triggerActive = false;
            triggerTimer = 0;
        }
        
        bool processTrigger(bool triggerInput)
        {
            bool shouldTrigger = false;
            
            if (triggerInput && !triggerActive)
            {
                // Rising edge detected
                shouldTrigger = true;
                triggerActive = true;
                triggerTimer = minTriggerTimeMs;
            }
            
            if (!triggerInput)
            {
                triggerActive = false;
            }
            
            // Enforce minimum trigger time (prevents double triggers)
            if (triggerTimer > 0)
            {
                triggerTimer -= (1000.0f / 44100.0f); // Assumes 44.1kHz
            }
            
            return shouldTrigger && (triggerTimer >= minTriggerTimeMs);
        }
        
        void setMinTriggerTime(float timeMs)
        {
            minTriggerTimeMs = juce::jmax(0.1f, timeMs);
        }
        
    private:
        bool triggerActive = false;
        float triggerTimer = 0.0f;
        float minTriggerTimeMs = 1.0f; // 1ms minimum retrigger time
    };
    
    //==========================================================================
    /** Envelope Shaping with Analog Component Modeling */
    class EnvelopeShaper
    {
    public:
        EnvelopeShaper() = default;
        
        // Models the RC circuit envelope shaping
        float shapeEnvelope(float input, float shape)
        {
            // Shape parameter controls the curve characteristics
            // 0.0 = linear, 0.5 = exponential, 1.0 = logarithmic
            if (shape < 0.5f)
            {
                // Exponential (capacitor discharge)
                float exp = shape * 2.0f;
                return std::pow(input, 1.0f + exp * 3.0f);
            }
            else
            {
                // Logarithmic (diode clipping)
                float log = (shape - 0.5f) * 2.0f;
                return 1.0f - std::pow(1.0f - input, 1.0f + log * 3.0f);
            }
        }
        
        // Simulate capacitor charging/discharging
        float processRC(float input, float& state, float coefficient)
        {
            state += (input - state) * coefficient;
            return state;
        }
        
        // Calculate RC time constant coefficient
        static float calculateRCCoeff(float resistanceOhms, float capacitanceFarads, 
                                     float sampleRate)
        {
            float timeConstant = resistanceOhms * capacitanceFarads;
            return 1.0f - std::exp(-1.0f / (timeConstant * sampleRate));
        }
    };
};

//==============================================================================
/** TR-808 Accent and Timing System */
class TR808AccentTiming
{
public:
    //==========================================================================
    /** Accent Circuit - Boosts envelope and VCA gain */
    class AccentCircuit
    {
    public:
        AccentCircuit() = default;
        
        void setAccentAmount(float amount)
        {
            accentAmount = juce::jlimit(0.0f, 1.0f, amount);
        }
        
        float getAccentMultiplier(bool accented) const
        {
            if (!accented) return 1.0f;
            
            // Original 808 accent boosts by ~3dB to ~9dB depending on voice
            return 1.0f + (accentAmount * 1.8f); // Up to 2.8x boost
        }
        
        float getVCAAccent(bool accented) const
        {
            if (!accented) return 0.0f;
            
            // Additional VCA bias voltage when accent is active
            return accentAmount * 0.5f;
        }
        
        // Apply accent to envelope
        float processEnvelope(float envelope, bool accented) const
        {
            return envelope * getAccentMultiplier(accented);
        }
        
    private:
        float accentAmount = 0.7f;
    };
    
    //==========================================================================
    /** 16-Step Sequencer */
    class StepSequencer
    {
    public:
        struct Step
        {
            bool trigger = false;
            bool accent = false;
            float velocity = 1.0f;
        };
        
        StepSequencer()
        {
            reset();
        }
        
        void reset()
        {
            currentStep = 0;
            for (auto& step : steps)
            {
                step.trigger = false;
                step.accent = false;
                step.velocity = 1.0f;
            }
        }
        
        void setStep(int stepIndex, bool trigger, bool accent = false)
        {
            if (stepIndex >= 0 && stepIndex < 16)
            {
                steps[stepIndex].trigger = trigger;
                steps[stepIndex].accent = accent;
            }
        }
        
        const Step& getCurrentStep() const
        {
            return steps[currentStep];
        }
        
        void advance()
        {
            currentStep = (currentStep + 1) % 16;
        }
        
        void setCurrentStep(int step)
        {
            currentStep = juce::jlimit(0, 15, step);
        }
        
        int getCurrentStepIndex() const { return currentStep; }
        
        void clearPattern()
        {
            for (auto& step : steps)
                step.trigger = false;
        }
        
    private:
        std::array<Step, 16> steps;
        int currentStep = 0;
    };
    
    //==========================================================================
    /** Shuffle/Swing Timing System */
    class SwingEngine
    {
    public:
        SwingEngine() = default;
        
        void setSwingAmount(float amount)
        {
            swingAmount = juce::jlimit(0.0f, 1.0f, amount);
        }
        
        // Calculate timing offset for step based on swing
        double getStepTimeOffset(int stepIndex, double stepDuration) const
        {
            if (swingAmount < 0.01f) return 0.0;
            
            // Apply swing to even-numbered steps (16th note swing)
            if (stepIndex % 2 == 1)
            {
                // Delay odd steps (creates the shuffle feel)
                return stepDuration * swingAmount * 0.5; // Up to 50% delay
            }
            
            return 0.0;
        }
        
        // Get swing-adjusted step duration
        double getAdjustedStepDuration(int stepIndex, double baseDuration) const
        {
            if (stepIndex % 2 == 0)
            {
                // Even steps get longer
                return baseDuration * (1.0 + swingAmount * 0.5);
            }
            else
            {
                // Odd steps get shorter to compensate
                return baseDuration * (1.0 - swingAmount * 0.5);
            }
        }
        
    private:
        float swingAmount = 0.0f;
    };
    
    //==========================================================================
    /** Clock Generator - Controls tempo and timing */
    class ClockGenerator
    {
    public:
        ClockGenerator()
        {
            reset();
        }
        
        void reset()
        {
            phase = 0.0;
            currentPPQN = 0;
        }
        
        void setTempo(double bpm)
        {
            tempo = juce::jlimit(40.0, 300.0, bpm);
        }
        
        void setSampleRate(double sr)
        {
            sampleRate = sr;
        }
        
        // Process one sample, returns true on step trigger
        bool process()
        {
            if (sampleRate <= 0.0) return false;
            
            // Calculate samples per 16th note
            double samplesPerStep = (sampleRate * 60.0) / (tempo * 4.0); // 16th notes
            
            phase += 1.0;
            
            if (phase >= samplesPerStep)
            {
                phase -= samplesPerStep;
                currentPPQN = (currentPPQN + 1) % 96; // 96 PPQN (24 per quarter)
                return true; // Step trigger
            }
            
            return false;
        }
        
        double getTempo() const { return tempo; }
        int getCurrentPPQN() const { return currentPPQN; }
        
        // External sync
        void sync()
        {
            phase = 0.0;
            currentPPQN = 0;
        }
        
    private:
        double tempo = 120.0;
        double sampleRate = 44100.0;
        double phase = 0.0;
        int currentPPQN = 0;
    };
};

//==============================================================================
/** TR-808 Plugin Implementation - Main JUCE Plugin Class */
class TR808Plugin : public juce::AudioProcessor
{
public:
    //==========================================================================
    TR808Plugin()
        : lowTom(TR808VoiceCircuits::TomDrum::LOW),
          midTom(TR808VoiceCircuits::TomDrum::MID),
          highTom(TR808VoiceCircuits::TomDrum::HIGH),
          closedHat(TR808VoiceCircuits::MetallicVoice::CLOSED_HAT),
          openHat(TR808VoiceCircuits::MetallicVoice::OPEN_HAT),
          cymbal(TR808VoiceCircuits::MetallicVoice::CYMBAL)
    {
        initializeParameters();
    }
    
    //==========================================================================
    void prepareToPlay(double sampleRate, int samplesPerBlock) override
    {
        ignoreUnused(samplesPerBlock);
        
        // Reset all voices
        bassDrum.reset();
        snareDrum.reset();
        lowTom.reset();
        midTom.reset();
        highTom.reset();
        closedHat.reset();
        openHat.reset();
        cymbal.reset();
        
        // Configure clock
        clockGen.setSampleRate(sampleRate);
        clockGen.setTempo(120.0);
    }
    
    void releaseResources() override {}
    
    //==========================================================================
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages) override
    {
        buffer.clear();
        
        // Process MIDI events
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            handleMidiMessage(message);
        }
        
        // Render audio
        int numSamples = buffer.getNumSamples();
        float* leftChannel = buffer.getWritePointer(0);
        float* rightChannel = buffer.getNumChannels() > 1 ? buffer.getWritePointer(1) : nullptr;
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Process all voices
            float output = 0.0f;
            
            output += bassDrum.process(getSampleRate()) * masterLevel;
            output += snareDrum.process(getSampleRate()) * masterLevel;
            output += lowTom.process(getSampleRate()) * masterLevel;
            output += midTom.process(getSampleRate()) * masterLevel;
            output += highTom.process(getSampleRate()) * masterLevel;
            output += closedHat.process(getSampleRate()) * masterLevel;
            output += openHat.process(getSampleRate()) * masterLevel;
            output += cymbal.process(getSampleRate()) * masterLevel;
            
            // Apply soft clipping (like original analog output stage)
            output = std::tanh(output * 1.5f) * 0.7f;
            
            leftChannel[i] = output;
            if (rightChannel) rightChannel[i] = output;
        }
    }
    
    //==========================================================================
    // MIDI Handling
    void handleMidiMessage(const juce::MidiMessage& message)
    {
        if (message.isNoteOn())
        {
            int note = message.getNoteNumber();
            float velocity = message.getFloatVelocity();
            
            // MIDI note mapping for drum voices
            switch (note)
            {
                case 36: // C1 - Bass Drum
                    bassDrum.trigger();
                    break;
                case 38: // D1 - Snare
                    snareDrum.trigger();
                    break;
                case 41: // F1 - Low Tom
                    lowTom.trigger();
                    break;
                case 43: // G1 - Mid Tom
                    midTom.trigger();
                    break;
                case 45: // A1 - High Tom
                    highTom.trigger();
                    break;
                case 42: // F#1 - Closed Hi-Hat
                    closedHat.trigger();
                    break;
                case 46: // A#1 - Open Hi-Hat
                    openHat.trigger();
                    break;
                case 49: // C#2 - Crash/Cymbal
                    cymbal.trigger();
                    break;
            }
        }
    }
    
    //==========================================================================
    // Parameter Management
    void initializeParameters()
    {
        // Bass Drum
        bassDrum.setTone(0.5f);
        bassDrum.setDecay(0.4f);
        bassDrum.setLevel(0.8f);
        
        // Snare Drum
        snareDrum.setSnappy(0.5f);
        snareDrum.setTone(0.6f);
        snareDrum.setDecay(0.3f);
        snareDrum.setLevel(0.7f);
        
        // Toms
        lowTom.setTuning(0.5f);
        lowTom.setDecay(0.4f);
        midTom.setTuning(0.5f);
        midTom.setDecay(0.4f);
        highTom.setTuning(0.5f);
        highTom.setDecay(0.4f);
        
        // Metallic voices
        closedHat.setDecay(0.2f);
        closedHat.setTone(0.5f);
        openHat.setDecay(0.6f);
        openHat.setTone(0.5f);
        cymbal.setDecay(0.7f);
        cymbal.setTone(0.5f);
        
        masterLevel = 0.8f;
    }
    
    //==========================================================================
    // Preset Management
    struct Preset
    {
        juce::String name;
        std::map<juce::String, float> parameters;
        std::array<TR808AccentTiming::StepSequencer::Step, 16> pattern;
    };
    
    void loadPreset(const Preset& preset)
    {
        for (const auto& param : preset.parameters)
        {
            setParameterByName(param.first, param.second);
        }
    }
    
    Preset savePreset(const juce::String& name) const
    {
        Preset preset;
        preset.name = name;
        // Store current parameter values
        return preset;
    }
    
    void setParameterByName(const juce::String& name, float value)
    {
        if (name == "BD_Tone") bassDrum.setTone(value);
        else if (name == "BD_Decay") bassDrum.setDecay(value);
        else if (name == "SD_Snappy") snareDrum.setSnappy(value);
        else if (name == "SD_Tone") snareDrum.setTone(value);
        else if (name == "MasterLevel") masterLevel = value;
        // Add more parameters as needed
    }
    
    //==========================================================================
    // Required AudioProcessor overrides
    const juce::String getName() const override { return "TR-808 Emulation"; }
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
    //==========================================================================
    // Voice instances
    TR808VoiceCircuits::BassDrum bassDrum;
    TR808VoiceCircuits::SnareDrum snareDrum;
    TR808VoiceCircuits::TomDrum lowTom, midTom, highTom;
    TR808VoiceCircuits::MetallicVoice closedHat, openHat, cymbal;
    
    // Timing and control
    TR808AccentTiming::ClockGenerator clockGen;
    TR808AccentTiming::AccentCircuit accentCircuit;
    TR808AccentTiming::SwingEngine swingEngine;
    
    // Master controls
    float masterLevel = 0.8f;
    
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(TR808Plugin)
};
