/*
    EDM Bass Synthesis Engine
    Based on Berklee Electronic Music Production curriculum
    Implements: Sub Bass, Reese Bass, FM Bass, Wobble Bass
    
    Author: Generated from Berklee EDM Handbook
    License: MIT
*/

#pragma once

#include <JuceHeader.h>
#include <array>
#include <vector>
#include <cmath>

namespace BerkleeEDM {

//==============================================================================
/**
    Wavetable oscillator for bass synthesis with multiple waveforms
*/
class BassOscillator
{
public:
    enum class WaveType
    {
        Sine,
        Saw,
        Square,
        Triangle,
        Pulse,
        SuperSaw,
        Noise
    };
    
    BassOscillator()
    {
        initializeWavetables();
    }
    
    void setSampleRate(double newSampleRate)
    {
        sampleRate = newSampleRate;
        updateIncrement();
    }
    
    void setFrequency(double newFrequency)
    {
        frequency = newFrequency;
        updateIncrement();
    }
    
    void setWaveType(WaveType type)
    {
        waveType = type;
    }
    
    void setPulseWidth(float width)
    {
        pulseWidth = juce::jlimit(0.01f, 0.99f, width);
    }
    
    void setDetuneAmount(float amount)
    {
        detuneAmount = amount; // In cents
    }
    
    float getNextSample()
    {
        float sample = 0.0f;
        
        switch (waveType)
        {
            case WaveType::Sine:
                sample = std::sin(phase * juce::MathConstants<float>::twoPi);
                break;
                
            case WaveType::Saw:
                sample = (2.0f * phase) - 1.0f;
                break;
                
            case WaveType::Square:
                sample = phase < 0.5f ? 1.0f : -1.0f;
                break;
                
            case WaveType::Triangle:
                sample = phase < 0.5f ? (4.0f * phase - 1.0f) : (3.0f - 4.0f * phase);
                break;
                
            case WaveType::Pulse:
                sample = phase < pulseWidth ? 1.0f : -1.0f;
                break;
                
            case WaveType::SuperSaw:
                sample = generateSuperSaw();
                break;
                
            case WaveType::Noise:
                sample = random.nextFloat() * 2.0f - 1.0f;
                break;
        }
        
        phase += increment;
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return sample;
    }
    
    void reset()
    {
        phase = 0.0f;
    }
    
private:
    void initializeWavetables()
    {
        // Pre-calculated wavetables for efficiency
        wavetableSize = 2048;
        sineTable.resize(wavetableSize);
        sawTable.resize(wavetableSize);
        
        for (int i = 0; i < wavetableSize; ++i)
        {
            float angle = (float)i / (float)wavetableSize * juce::MathConstants<float>::twoPi;
            sineTable[i] = std::sin(angle);
            sawTable[i] = (2.0f * i / wavetableSize) - 1.0f;
        }
    }
    
    void updateIncrement()
    {
        increment = frequency / sampleRate;
    }
    
    float generateSuperSaw()
    {
        // SuperSaw algorithm: 7 detuned saw waves
        float output = 0.0f;
        const int numSaws = 7;
        const float detuneSpread = detuneAmount / 100.0f; // Convert cents to ratio
        
        for (int i = 0; i < numSaws; ++i)
        {
            float detuneOffset = (i - 3) * detuneSpread * 0.01f;
            float detunedPhase = phase + detuneOffset;
            if (detunedPhase >= 1.0f) detunedPhase -= 1.0f;
            if (detunedPhase < 0.0f) detunedPhase += 1.0f;
            
            output += (2.0f * detunedPhase) - 1.0f;
        }
        
        return output / numSaws;
    }
    
    double sampleRate = 44100.0;
    double frequency = 440.0;
    float phase = 0.0f;
    float increment = 0.0f;
    WaveType waveType = WaveType::Sine;
    float pulseWidth = 0.5f;
    float detuneAmount = 10.0f; // cents
    
    juce::Random random;
    std::vector<float> sineTable;
    std::vector<float> sawTable;
    int wavetableSize = 0;
};

//==============================================================================
/**
    Sub Bass Generator - Pure sine wave with octave switching
    Berklee technique: Clean sub-bass at 40-60Hz for club systems
*/
class SubBassGenerator
{
public:
    SubBassGenerator()
    {
        oscillator.setWaveType(BassOscillator::WaveType::Sine);
    }
    
    void prepare(double sampleRate)
    {
        oscillator.setSampleRate(sampleRate);
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(120.0f); // Tight sub-bass filter
        lowpass.setResonance(0.7f);
    }
    
    void setFrequency(float freq)
    {
        // Force sub-bass to be in optimal range (30-80Hz)
        float subFreq = freq;
        while (subFreq > 80.0f) subFreq *= 0.5f;
        while (subFreq < 30.0f) subFreq *= 2.0f;
        
        oscillator.setFrequency(subFreq);
    }
    
    void setOctave(int octaveShift)
    {
        octaveMultiplier = std::pow(2.0f, octaveShift);
    }
    
    float processSample(float input = 0.0f)
    {
        float sample = oscillator.getNextSample();
        
        // Apply gentle saturation for warmth
        sample = std::tanh(sample * 1.5f);
        
        // Low-pass filter to ensure pure sub frequency
        sample = lowpass.processSample(0, sample);
        
        return sample * 0.8f; // Leave headroom
    }
    
    void noteOn()
    {
        oscillator.reset();
    }
    
private:
    BassOscillator oscillator;
    juce::dsp::StateVariableTPTFilter<float> lowpass;
    float octaveMultiplier = 1.0f;
};

//==============================================================================
/**
    Reese Bass Generator - Dual detuned saws with chorus effect
    Berklee technique: Classic DnB/Jungle bass sound
*/
class ReeseBassGenerator
{
public:
    ReeseBassGenerator()
    {
        osc1.setWaveType(BassOscillator::WaveType::Saw);
        osc2.setWaveType(BassOscillator::WaveType::Saw);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        osc1.setSampleRate(sampleRate);
        osc2.setSampleRate(sampleRate);
        
        // Multi-pole low-pass for warm Reese tone
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(800.0f);
        lowpass.setResonance(0.5f);
        
        // Chorus for movement
        chorus.prepare({sampleRate, 512, 1});
        chorus.setRate(0.3f);
        chorus.setDepth(0.4f);
        chorus.setMix(0.6f);
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        osc1.setFrequency(freq);
        osc2.setFrequency(freq * detuneRatio);
    }
    
    void setDetune(float cents)
    {
        // Convert cents to frequency ratio
        detuneRatio = std::pow(2.0f, cents / 1200.0f);
        osc2.setFrequency(frequency * detuneRatio);
    }
    
    void setFilterCutoff(float cutoff)
    {
        lowpass.setCutoffFrequency(juce::jlimit(100.0f, 5000.0f, cutoff));
    }
    
    void setFilterResonance(float resonance)
    {
        lowpass.setResonance(juce::jlimit(0.1f, 2.0f, resonance));
    }
    
    void setChorusAmount(float amount)
    {
        chorus.setMix(juce::jlimit(0.0f, 1.0f, amount));
    }
    
    float processSample()
    {
        float sample1 = osc1.getNextSample();
        float sample2 = osc2.getNextSample();
        
        // Blend detuned oscillators
        float mixed = (sample1 + sample2) * 0.5f;
        
        // Apply low-pass filter
        mixed = lowpass.processSample(0, mixed);
        
        // Saturation for analog character
        mixed = std::tanh(mixed * 2.0f) * 0.7f;
        
        // Chorus for width and movement
        juce::dsp::AudioBlock<float> block(&mixed, 1, 1);
        juce::dsp::ProcessContextReplacing<float> context(block);
        chorus.process(context);
        
        return mixed;
    }
    
    void noteOn()
    {
        osc1.reset();
        osc2.reset();
    }
    
private:
    BassOscillator osc1, osc2;
    juce::dsp::StateVariableTPTFilter<float> lowpass;
    juce::dsp::Chorus<float> chorus;
    double sampleRate = 44100.0;
    float frequency = 100.0f;
    float detuneRatio = 1.01f;
};

//==============================================================================
/**
    FM Bass Generator - Frequency modulation bass synthesis
    Berklee technique: Aggressive, harmonically rich bass tones
*/
class FMBassGenerator
{
public:
    FMBassGenerator()
    {
        carrier.setWaveType(BassOscillator::WaveType::Sine);
        modulator.setWaveType(BassOscillator::WaveType::Sine);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        carrier.setSampleRate(sampleRate);
        modulator.setSampleRate(sampleRate);
        
        // Envelope for FM depth modulation
        fmEnvelope.setSampleRate(sampleRate);
        fmEnvelope.setParameters({0.01f, 0.3f, 0.4f, 0.5f});
        
        // Filter to shape tone
        filter.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        filter.setCutoffFrequency(2000.0f);
        filter.setResonance(0.8f);
    }
    
    void setFrequency(float freq)
    {
        carrierFreq = freq;
        carrier.setFrequency(freq);
        updateModulatorFrequency();
    }
    
    void setModulatorRatio(float ratio)
    {
        modRatio = ratio;
        updateModulatorFrequency();
    }
    
    void setModulationIndex(float index)
    {
        modIndex = juce::jlimit(0.0f, 100.0f, index);
    }
    
    void setFeedback(float amount)
    {
        feedback = juce::jlimit(0.0f, 0.95f, amount);
    }
    
    void setFilterCutoff(float cutoff)
    {
        filter.setCutoffFrequency(juce::jlimit(200.0f, 8000.0f, cutoff));
    }
    
    float processSample()
    {
        // Get modulator output with feedback
        float modSample = modulator.getNextSample();
        modSample = modSample + (lastModSample * feedback);
        lastModSample = modSample;
        
        // Apply envelope to modulation depth
        float envValue = fmEnvelope.getNextSample();
        float modulation = modSample * modIndex * envValue;
        
        // Modulate carrier frequency
        float instantFreq = carrierFreq + (modulation * carrierFreq);
        carrier.setFrequency(instantFreq);
        float output = carrier.getNextSample();
        
        // Apply filter
        output = filter.processSample(0, output);
        
        // Soft clipping
        output = std::tanh(output * 1.5f) * 0.7f;
        
        return output;
    }
    
    void noteOn()
    {
        carrier.reset();
        modulator.reset();
        fmEnvelope.noteOn();
        lastModSample = 0.0f;
    }
    
    void noteOff()
    {
        fmEnvelope.noteOff();
    }
    
private:
    void updateModulatorFrequency()
    {
        modulator.setFrequency(carrierFreq * modRatio);
    }
    
    BassOscillator carrier, modulator;
    juce::ADSR fmEnvelope;
    juce::dsp::StateVariableTPTFilter<float> filter;
    double sampleRate = 44100.0;
    float carrierFreq = 100.0f;
    float modRatio = 2.0f;
    float modIndex = 10.0f;
    float feedback = 0.3f;
    float lastModSample = 0.0f;
};

//==============================================================================
/**
    Wobble Bass Generator - LFO-modulated filter bass
    Berklee technique: Dubstep/brostep wobble bass with complex LFO routing
*/
class WobbleBassGenerator
{
public:
    enum class LFOWaveform
    {
        Sine,
        Triangle,
        Square,
        Saw,
        Random
    };
    
    WobbleBassGenerator()
    {
        for (int i = 0; i < 3; ++i)
        {
            oscillators[i].setWaveType(BassOscillator::WaveType::Saw);
        }
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        for (auto& osc : oscillators)
        {
            osc.setSampleRate(sampleRate);
        }
        
        // Main formant filter
        filter.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        filter.setCutoffFrequency(1000.0f);
        filter.setResonance(2.5f); // High resonance for "wub" effect
        
        // Secondary bandpass for vowel sounds
        bandpass.setType(juce::dsp::StateVariableTPTFilterType::bandpass);
        bandpass.setCutoffFrequency(800.0f);
        bandpass.setResonance(3.0f);
        
        // LFO initialization
        lfoPhase = 0.0f;
        lfoRate = 4.0f; // 4 Hz default wobble
    }
    
    void setFrequency(float freq)
    {
        baseFreq = freq;
        oscillators[0].setFrequency(freq);
        oscillators[1].setFrequency(freq * 0.995f); // Slight detune
        oscillators[2].setFrequency(freq * 1.005f); // Slight detune
    }
    
    void setLFORate(float hz)
    {
        lfoRate = juce::jlimit(0.1f, 20.0f, hz);
    }
    
    void setLFOWaveform(LFOWaveform waveform)
    {
        lfoWaveform = waveform;
    }
    
    void setLFODepth(float depth)
    {
        lfoDepth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    void setFilterMin(float minCutoff)
    {
        filterMin = juce::jlimit(100.0f, 2000.0f, minCutoff);
    }
    
    void setFilterMax(float maxCutoff)
    {
        filterMax = juce::jlimit(500.0f, 8000.0f, maxCutoff);
    }
    
    void setResonance(float q)
    {
        resonance = juce::jlimit(0.5f, 10.0f, q);
        filter.setResonance(resonance);
    }
    
    void setFormantShift(float shift)
    {
        formantShift = juce::jlimit(-1.0f, 1.0f, shift);
    }
    
    void setDistortion(float amount)
    {
        distortion = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample()
    {
        // Generate LFO value
        float lfoValue = generateLFOSample();
        
        // Map LFO to filter cutoff (exponential for musical response)
        float cutoffRange = filterMax - filterMin;
        float cutoff = filterMin + (lfoValue * cutoffRange);
        filter.setCutoffFrequency(cutoff);
        
        // Apply formant shift to bandpass
        float formantFreq = 800.0f * std::pow(2.0f, formantShift);
        bandpass.setCutoffFrequency(formantFreq);
        
        // Generate oscillator mix
        float sample = 0.0f;
        for (auto& osc : oscillators)
        {
            sample += osc.getNextSample();
        }
        sample /= 3.0f;
        
        // Pre-filter distortion (creates harmonics for filter to work with)
        float distortedSample = sample;
        if (distortion > 0.01f)
        {
            distortedSample = std::tanh(sample * (1.0f + distortion * 10.0f));
        }
        
        // Apply main formant filter
        float filtered = filter.processSample(0, distortedSample);
        
        // Blend in bandpass for vowel formants
        float bandpassed = bandpass.processSample(0, distortedSample);
        filtered = filtered * 0.7f + bandpassed * 0.3f;
        
        // Final soft clipping
        filtered = std::tanh(filtered * 1.2f) * 0.8f;
        
        return filtered;
    }
    
    void noteOn()
    {
        for (auto& osc : oscillators)
        {
            osc.reset();
        }
        lfoPhase = 0.0f;
    }
    
    void syncLFO()
    {
        lfoPhase = 0.0f;
    }
    
private:
    float generateLFOSample()
    {
        float lfoOut = 0.0f;
        
        switch (lfoWaveform)
        {
            case LFOWaveform::Sine:
                lfoOut = std::sin(lfoPhase * juce::MathConstants<float>::twoPi);
                break;
                
            case LFOWaveform::Triangle:
                lfoOut = lfoPhase < 0.5f ? (4.0f * lfoPhase - 1.0f) : (3.0f - 4.0f * lfoPhase);
                break;
                
            case LFOWaveform::Square:
                lfoOut = lfoPhase < 0.5f ? 1.0f : -1.0f;
                break;
                
            case LFOWaveform::Saw:
                lfoOut = (2.0f * lfoPhase) - 1.0f;
                break;
                
            case LFOWaveform::Random:
                if (lfoPhase < lastLFOPhase) // Zero crossing, new random value
                {
                    randomLFOTarget = random.nextFloat() * 2.0f - 1.0f;
                }
                // Smooth random stepping
                lfoOut = lastRandomLFO + (randomLFOTarget - lastRandomLFO) * 0.05f;
                lastRandomLFO = lfoOut;
                break;
        }
        
        lastLFOPhase = lfoPhase;
        
        // Advance LFO phase
        lfoPhase += lfoRate / sampleRate;
        if (lfoPhase >= 1.0f)
            lfoPhase -= 1.0f;
        
        // Convert bipolar (-1 to 1) to unipolar (0 to 1) and apply depth
        lfoOut = (lfoOut + 1.0f) * 0.5f;
        lfoOut = lfoOut * lfoDepth;
        
        return lfoOut;
    }
    
    std::array<BassOscillator, 3> oscillators;
    juce::dsp::StateVariableTPTFilter<float> filter;
    juce::dsp::StateVariableTPTFilter<float> bandpass;
    
    double sampleRate = 44100.0;
    float baseFreq = 100.0f;
    float lfoRate = 4.0f;
    float lfoPhase = 0.0f;
    float lastLFOPhase = 0.0f;
    float lfoDepth = 1.0f;
    float filterMin = 300.0f;
    float filterMax = 3000.0f;
    float resonance = 2.5f;
    float formantShift = 0.0f;
    float distortion = 0.5f;
    
    LFOWaveform lfoWaveform = LFOWaveform::Sine;
    juce::Random random;
    float randomLFOTarget = 0.0f;
    float lastRandomLFO = 0.0f;
};

//==============================================================================
/**
    Complete Bass Synthesis Engine with all bass types
    Provides unified interface for all Berklee EDM bass techniques
*/
class BassSynthesisEngine
{
public:
    enum class BassType
    {
        SubBass,
        ReeseBass,
        FMBass,
        WobbleBass
    };
    
    BassSynthesisEngine()
    {
        ampEnvelope.setParameters({0.01f, 0.2f, 0.7f, 0.5f});
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = sampleRate;
        
        subBass.prepare(sampleRate);
        reeseBass.prepare(sampleRate);
        fmBass.prepare(sampleRate);
        wobbleBass.prepare(sampleRate);
        
        ampEnvelope.setSampleRate(sampleRate);
        
        // Limiter for output protection
        limiter.setThreshold(-3.0f);
        limiter.setRelease(50.0f);
    }
    
    void setBassType(BassType type)
    {
        currentBassType = type;
    }
    
    void noteOn(int midiNote, float velocity)
    {
        isNoteActive = true;
        currentVelocity = velocity;
        currentFrequency = juce::MidiMessage::getMidiNoteInHertz(midiNote);
        
        subBass.setFrequency(currentFrequency);
        reeseBass.setFrequency(currentFrequency);
        fmBass.setFrequency(currentFrequency);
        wobbleBass.setFrequency(currentFrequency);
        
        subBass.noteOn();
        reeseBass.noteOn();
        fmBass.noteOn();
        wobbleBass.noteOn();
        
        ampEnvelope.noteOn();
    }
    
    void noteOff()
    {
        isNoteActive = false;
        ampEnvelope.noteOff();
        fmBass.noteOff();
    }
    
    float getNextSample()
    {
        if (!isNoteActive && !ampEnvelope.isActive())
            return 0.0f;
        
        float sample = 0.0f;
        
        switch (currentBassType)
        {
            case BassType::SubBass:
                sample = subBass.processSample();
                break;
                
            case BassType::ReeseBass:
                sample = reeseBass.processSample();
                break;
                
            case BassType::FMBass:
                sample = fmBass.processSample();
                break;
                
            case BassType::WobbleBass:
                sample = wobbleBass.processSample();
                break;
        }
        
        // Apply amplitude envelope
        float envValue = ampEnvelope.getNextSample();
        sample *= envValue * currentVelocity;
        
        // Soft limiting
        sample = std::tanh(sample * 0.9f);
        
        return sample;
    }
    
    // Parameter access for each bass type
    SubBassGenerator& getSubBass() { return subBass; }
    ReeseBassGenerator& getReeseBass() { return reeseBass; }
    FMBassGenerator& getFMBass() { return fmBass; }
    WobbleBassGenerator& getWobbleBass() { return wobbleBass; }
    
    void setAmpEnvelope(float attack, float decay, float sustain, float release)
    {
        ampEnvelope.setParameters({attack, decay, sustain, release});
    }
    
private:
    SubBassGenerator subBass;
    ReeseBassGenerator reeseBass;
    FMBassGenerator fmBass;
    WobbleBassGenerator wobbleBass;
    
    juce::ADSR ampEnvelope;
    juce::dsp::Limiter<float> limiter;
    
    BassType currentBassType = BassType::SubBass;
    double sampleRate = 44100.0;
    float currentFrequency = 100.0f;
    float currentVelocity = 1.0f;
    bool isNoteActive = false;
};

} // namespace BerkleeEDM
