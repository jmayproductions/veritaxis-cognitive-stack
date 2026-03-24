/*
    EDM Lead Synthesis Engine
    Based on Berklee Electronic Music Production curriculum
    Implements: Supersaw Lead, Pluck Lead, Trance Lead, Acid Lead
    
    Author: Generated from Berklee EDM Handbook
    License: MIT
*/

#pragma once

#include <JuceHeader.h>
#include <array>
#include <vector>

namespace BerkleeEDM {

//==============================================================================
/**
    Supersaw Lead Generator - Massive detuned saw stack
    Berklee technique: 7-9 saws with stereo spread, the signature trance/EDM lead
*/
class SupersawLeadGenerator
{
public:
    struct Voice
    {
        float phase = 0.0f;
        float detune = 0.0f;
        float stereoPosition = 0.0f; // -1.0 (left) to 1.0 (right)
        float level = 1.0f;
    };
    
    SupersawLeadGenerator()
    {
        // Initialize 9 voices with spread detune and stereo positioning
        voices.resize(9);
        
        // Center voice - no detune
        voices[0].detune = 1.0f;
        voices[0].stereoPosition = 0.0f;
        voices[0].level = 1.0f;
        
        // Distribute other voices in stereo field
        float detuneValues[] = {0.995f, 1.005f, 0.99f, 1.01f, 0.985f, 1.015f, 0.98f, 1.02f};
        float stereoPositions[] = {-0.6f, 0.6f, -0.8f, 0.8f, -0.4f, 0.4f, -1.0f, 1.0f};
        
        for (int i = 0; i < 8; ++i)
        {
            voices[i + 1].detune = detuneValues[i];
            voices[i + 1].stereoPosition = stereoPositions[i];
            voices[i + 1].level = 0.9f; // Slightly lower for detuned voices
        }
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // High-pass to remove mud
        highpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        highpass.setCutoffFrequency(100.0f);
        highpass.setResonance(0.5f);
        
        // Low-pass for brightness control
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(8000.0f);
        lowpass.setResonance(0.3f);
        
        // Envelope for filter modulation
        filterEnvelope.setSampleRate(sampleRate);
        filterEnvelope.setParameters({0.01f, 0.5f, 0.6f, 0.3f});
        
        // Unison effect
        chorus.prepare({sampleRate, 512, 2});
        chorus.setRate(0.5f);
        chorus.setDepth(0.3f);
        chorus.setMix(0.4f);
        chorus.setCentreDelay(7.0f);
    }
    
    void setFrequency(float freq)
    {
        baseFrequency = freq;
        updateVoiceFrequencies();
    }
    
    void setDetuneAmount(float cents)
    {
        // Adjust detune spread (typical range: 5-25 cents)
        detuneAmount = juce::jlimit(0.0f, 50.0f, cents);
        updateVoiceFrequencies();
    }
    
    void setUnisonSpread(float spread)
    {
        // Controls stereo width (0.0 = mono, 1.0 = full stereo)
        unisonSpread = juce::jlimit(0.0f, 1.0f, spread);
    }
    
    void setFilterCutoff(float cutoff)
    {
        baseCutoff = juce::jlimit(500.0f, 20000.0f, cutoff);
        lowpass.setCutoffFrequency(baseCutoff);
    }
    
    void setFilterEnvAmount(float amount)
    {
        filterEnvAmount = juce::jlimit(0.0f, 10000.0f, amount);
    }
    
    void processStereo(float& leftOut, float& rightOut)
    {
        leftOut = 0.0f;
        rightOut = 0.0f;
        
        // Generate and sum all voices
        for (auto& voice : voices)
        {
            float sample = generateSaw(voice.phase);
            
            // Pan voice to stereo position
            float pan = voice.stereoPosition * unisonSpread;
            float leftGain = std::cos((pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
            float rightGain = std::sin((pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
            
            leftOut += sample * leftGain * voice.level;
            rightOut += sample * rightGain * voice.level;
            
            // Advance phase
            voice.phase += voice.frequency / sampleRate;
            if (voice.phase >= 1.0f)
                voice.phase -= 1.0f;
        }
        
        // Normalize
        float voiceNorm = 1.0f / std::sqrt(voices.size());
        leftOut *= voiceNorm;
        rightOut *= voiceNorm;
        
        // Apply filter envelope modulation
        float envValue = filterEnvelope.getNextSample();
        float modulatedCutoff = baseCutoff + (envValue * filterEnvAmount);
        lowpass.setCutoffFrequency(juce::jlimit(500.0f, 20000.0f, modulatedCutoff));
        
        // Apply filters
        leftOut = highpass.processSample(0, leftOut);
        leftOut = lowpass.processSample(0, leftOut);
        rightOut = highpass.processSample(1, rightOut);
        rightOut = lowpass.processSample(1, rightOut);
        
        // Saturation for analog warmth
        leftOut = std::tanh(leftOut * 1.5f) * 0.7f;
        rightOut = std::tanh(rightOut * 1.5f) * 0.7f;
    }
    
    void noteOn()
    {
        for (auto& voice : voices)
        {
            voice.phase = 0.0f;
        }
        filterEnvelope.noteOn();
    }
    
    void noteOff()
    {
        filterEnvelope.noteOff();
    }
    
private:
    void updateVoiceFrequencies()
    {
        for (auto& voice : voices)
        {
            // Apply detune in cents
            float detuneMultiplier = std::pow(2.0f, (voice.detune - 1.0f) * detuneAmount / 1200.0f);
            voice.frequency = baseFrequency * detuneMultiplier;
        }
    }
    
    float generateSaw(float phase)
    {
        // Anti-aliased sawtooth using polyBLEP
        float sample = 2.0f * phase - 1.0f;
        
        // PolyBLEP anti-aliasing
        float dt = voices[0].frequency / sampleRate;
        if (phase < dt)
        {
            float t = phase / dt;
            sample -= (t + t - t * t - 1.0f);
        }
        else if (phase > 1.0f - dt)
        {
            float t = (phase - 1.0f) / dt;
            sample -= (t + t + t * t + 1.0f);
        }
        
        return sample;
    }
    
    std::vector<Voice> voices;
    juce::dsp::StateVariableTPTFilter<float> highpass, lowpass;
    juce::dsp::Chorus<float> chorus;
    juce::ADSR filterEnvelope;
    
    double sampleRate = 44100.0;
    float baseFrequency = 440.0f;
    float detuneAmount = 12.0f; // cents
    float unisonSpread = 0.8f;
    float baseCutoff = 8000.0f;
    float filterEnvAmount = 3000.0f;
};

//==============================================================================
/**
    Pluck Lead Generator - Percussive synth lead with fast decay
    Berklee technique: Karplus-Strong inspired pluck with filter resonance
*/
class PluckLeadGenerator
{
public:
    PluckLeadGenerator()
    {
        delayBuffer.resize(4096, 0.0f);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Resonant filter for tonal shaping
        filter.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        filter.setCutoffFrequency(5000.0f);
        filter.setResonance(2.0f);
        
        // Fast decay envelope
        pluckEnvelope.setSampleRate(sampleRate);
        pluckEnvelope.setParameters({0.001f, 0.05f, 0.0f, 0.1f});
        
        // Filter envelope for dynamic brightness
        filterEnvelope.setSampleRate(sampleRate);
        filterEnvelope.setParameters({0.001f, 0.2f, 0.3f, 0.1f});
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        
        // Calculate delay length for pitch
        delayLength = (int)(sampleRate / freq);
        if (delayLength >= delayBuffer.size())
            delayLength = delayBuffer.size() - 1;
    }
    
    void setDecayTime(float seconds)
    {
        decayTime = juce::jlimit(0.05f, 2.0f, seconds);
        feedback = std::exp(-1.0f / (decayTime * sampleRate));
    }
    
    void setFilterCutoff(float cutoff)
    {
        baseCutoff = juce::jlimit(500.0f, 20000.0f, cutoff);
    }
    
    void setResonance(float q)
    {
        resonance = juce::jlimit(0.5f, 5.0f, q);
        filter.setResonance(resonance);
    }
    
    void setBrightness(float brightness)
    {
        this->brightness = juce::jlimit(0.0f, 1.0f, brightness);
    }
    
    float processSample()
    {
        // Read from delay line
        float delaySample = delayBuffer[readPos];
        
        // Generate excitation (noise burst at note-on)
        float excitation = 0.0f;
        if (pluckEnvelope.isActive() && excitationCounter < 100)
        {
            excitation = (random.nextFloat() * 2.0f - 1.0f) * pluckEnvelope.getNextSample();
            excitationCounter++;
        }
        
        // Karplus-Strong algorithm
        float output = delaySample + excitation;
        
        // Low-pass filtering in feedback loop (damping)
        float dampedOutput = lastOutput * 0.5f + output * 0.5f;
        lastOutput = output;
        
        // Write back to delay with feedback
        delayBuffer[writePos] = dampedOutput * feedback;
        
        // Advance delay pointers
        readPos = (readPos + 1) % delayLength;
        writePos = (writePos + 1) % delayLength;
        
        // Apply resonant filter with envelope
        float envValue = filterEnvelope.getNextSample();
        float modulatedCutoff = baseCutoff * (1.0f + envValue * brightness * 2.0f);
        filter.setCutoffFrequency(juce::jlimit(500.0f, 20000.0f, modulatedCutoff));
        
        output = filter.processSample(0, output);
        
        // Soft clipping
        output = std::tanh(output * 2.0f) * 0.5f;
        
        return output;
    }
    
    void noteOn()
    {
        // Clear delay buffer
        std::fill(delayBuffer.begin(), delayBuffer.end(), 0.0f);
        readPos = 0;
        writePos = 0;
        excitationCounter = 0;
        lastOutput = 0.0f;
        
        pluckEnvelope.noteOn();
        filterEnvelope.noteOn();
    }
    
    void noteOff()
    {
        pluckEnvelope.noteOff();
        filterEnvelope.noteOff();
    }
    
private:
    std::vector<float> delayBuffer;
    juce::dsp::StateVariableTPTFilter<float> filter;
    juce::ADSR pluckEnvelope, filterEnvelope;
    juce::Random random;
    
    double sampleRate = 44100.0;
    float frequency = 440.0f;
    int delayLength = 100;
    int readPos = 0;
    int writePos = 0;
    float feedback = 0.99f;
    float decayTime = 0.5f;
    float baseCutoff = 5000.0f;
    float resonance = 2.0f;
    float brightness = 0.7f;
    float lastOutput = 0.0f;
    int excitationCounter = 0;
};

//==============================================================================
/**
    Trance Lead Generator - Sweeping filter lead with portamento
    Berklee technique: Classic trance lead with evolving timbre
*/
class TranceLeadGenerator
{
public:
    TranceLeadGenerator()
    {
        osc1.setWaveType(BassOscillator::WaveType::Saw);
        osc2.setWaveType(BassOscillator::WaveType::Square);
        osc3.setWaveType(BassOscillator::WaveType::Saw);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        osc1.setSampleRate(sampleRate);
        osc2.setSampleRate(sampleRate);
        osc3.setSampleRate(sampleRate);
        
        // Resonant low-pass (signature trance filter sound)
        filter.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        filter.setCutoffFrequency(2000.0f);
        filter.setResonance(3.5f); // High resonance for "screaming" lead
        
        // Long, evolving envelopes
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({0.02f, 0.5f, 0.8f, 1.0f});
        
        filterEnvelope.setSampleRate(sampleRate);
        filterEnvelope.setParameters({0.05f, 2.0f, 0.4f, 1.5f}); // Slow filter sweep
        
        // Vibrato LFO
        vibratoPhase = 0.0f;
        vibratoRate = 5.0f;
        
        // Chorus for width
        chorus.prepare({sampleRate, 512, 2});
        chorus.setRate(0.4f);
        chorus.setDepth(0.25f);
        chorus.setMix(0.5f);
    }
    
    void setFrequency(float freq)
    {
        targetFrequency = freq;
        
        // Initialize current frequency on first note
        if (currentFrequency < 20.0f)
            currentFrequency = freq;
    }
    
    void setPortamentoTime(float seconds)
    {
        portamentoTime = juce::jlimit(0.0f, 2.0f, seconds);
    }
    
    void setDetune(float cents)
    {
        osc2Detune = std::pow(2.0f, cents / 1200.0f);
        osc3Detune = std::pow(2.0f, -cents / 1200.0f);
    }
    
    void setFilterCutoff(float cutoff)
    {
        baseCutoff = juce::jlimit(300.0f, 12000.0f, cutoff);
    }
    
    void setResonance(float q)
    {
        resonance = juce::jlimit(0.5f, 10.0f, q);
        filter.setResonance(resonance);
    }
    
    void setFilterEnvAmount(float amount)
    {
        filterEnvAmount = juce::jlimit(0.0f, 15000.0f, amount);
    }
    
    void setVibratoAmount(float depth)
    {
        vibratoAmount = juce::jlimit(0.0f, 50.0f, depth); // In cents
    }
    
    void setVibratoRate(float hz)
    {
        vibratoRate = juce::jlimit(0.1f, 20.0f, hz);
    }
    
    void processStereo(float& leftOut, float& rightOut)
    {
        // Portamento (frequency glide)
        if (portamentoTime > 0.01f)
        {
            float glideRate = 1.0f / (portamentoTime * sampleRate);
            if (currentFrequency < targetFrequency)
            {
                currentFrequency += (targetFrequency - currentFrequency) * glideRate;
                if (currentFrequency > targetFrequency)
                    currentFrequency = targetFrequency;
            }
            else if (currentFrequency > targetFrequency)
            {
                currentFrequency -= (currentFrequency - targetFrequency) * glideRate;
                if (currentFrequency < targetFrequency)
                    currentFrequency = targetFrequency;
            }
        }
        else
        {
            currentFrequency = targetFrequency;
        }
        
        // Vibrato
        float vibratoMod = std::sin(vibratoPhase * juce::MathConstants<float>::twoPi);
        vibratoMod *= vibratoAmount / 1200.0f; // Convert cents to ratio
        float vibratedFreq = currentFrequency * std::pow(2.0f, vibratoMod);
        
        vibratoPhase += vibratoRate / sampleRate;
        if (vibratoPhase >= 1.0f)
            vibratoPhase -= 1.0f;
        
        // Set oscillator frequencies
        osc1.setFrequency(vibratedFreq);
        osc2.setFrequency(vibratedFreq * osc2Detune);
        osc3.setFrequency(vibratedFreq * osc3Detune);
        
        // Generate oscillator mix
        float sample = osc1.getNextSample() * 0.4f +
                      osc2.getNextSample() * 0.3f +
                      osc3.getNextSample() * 0.3f;
        
        // Apply filter with envelope
        float filterEnv = filterEnvelope.getNextSample();
        float modulatedCutoff = baseCutoff + (filterEnv * filterEnvAmount);
        filter.setCutoffFrequency(juce::jlimit(300.0f, 20000.0f, modulatedCutoff));
        
        sample = filter.processSample(0, sample);
        
        // Apply amplitude envelope
        float ampEnv = ampEnvelope.getNextSample();
        sample *= ampEnv;
        
        // Saturation
        sample = std::tanh(sample * 2.0f) * 0.6f;
        
        // Copy to stereo
        leftOut = sample;
        rightOut = sample;
        
        // Apply chorus for width
        float chorusBuffer[2] = {leftOut, rightOut};
        juce::dsp::AudioBlock<float> block(chorusBuffer, 2, 1);
        juce::dsp::ProcessContextReplacing<float> context(block);
        chorus.process(context);
        
        leftOut = chorusBuffer[0];
        rightOut = chorusBuffer[1];
    }
    
    void noteOn()
    {
        osc1.reset();
        osc2.reset();
        osc3.reset();
        ampEnvelope.noteOn();
        filterEnvelope.noteOn();
    }
    
    void noteOff()
    {
        ampEnvelope.noteOff();
        filterEnvelope.noteOff();
    }
    
private:
    BassOscillator osc1, osc2, osc3;
    juce::dsp::StateVariableTPTFilter<float> filter;
    juce::dsp::Chorus<float> chorus;
    juce::ADSR ampEnvelope, filterEnvelope;
    
    double sampleRate = 44100.0;
    float currentFrequency = 440.0f;
    float targetFrequency = 440.0f;
    float portamentoTime = 0.1f;
    float osc2Detune = 1.01f;
    float osc3Detune = 0.99f;
    float baseCutoff = 2000.0f;
    float resonance = 3.5f;
    float filterEnvAmount = 8000.0f;
    float vibratoPhase = 0.0f;
    float vibratoRate = 5.0f;
    float vibratoAmount = 10.0f; // cents
};

//==============================================================================
/**
    Acid Lead Generator - TB-303 style lead with accent and slide
    Berklee technique: Classic acid house/techno lead sound
*/
class AcidLeadGenerator
{
public:
    AcidLeadGenerator()
    {
        oscillator.setWaveType(BassOscillator::WaveType::Saw);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        oscillator.setSampleRate(sampleRate);
        
        // The 303 filter - 24dB ladder filter with resonance
        filter.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        filter.setCutoffFrequency(1000.0f);
        filter.setResonance(4.0f); // High resonance for that squelch
        
        // VCA envelope
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({0.001f, 0.05f, 0.8f, 0.05f});
        
        // Filter envelope (exponential decay like 303)
        filterEnvelope.setSampleRate(sampleRate);
        filterEnvelope.setParameters({0.001f, 0.3f, 0.0f, 0.05f});
        
        // Distortion for grit
        waveshaper.functionToUse = [](float x) {
            return std::tanh(x * 2.0f);
        };
    }
    
    void setFrequency(float freq)
    {
        targetFrequency = freq;
    }
    
    void setSlideTime(float seconds)
    {
        slideTime = juce::jlimit(0.0f, 0.5f, seconds);
    }
    
    void setAccent(float amount)
    {
        accentAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setCutoff(float cutoff)
    {
        baseCutoff = juce::jlimit(200.0f, 8000.0f, cutoff);
    }
    
    void setResonance(float q)
    {
        resonance = juce::jlimit(0.5f, 10.0f, q);
        filter.setResonance(resonance);
    }
    
    void setEnvMod(float amount)
    {
        envModAmount = juce::jlimit(0.0f, 10000.0f, amount);
    }
    
    void setDecay(float seconds)
    {
        decayTime = juce::jlimit(0.05f, 2.0f, seconds);
        filterEnvelope.setParameters({0.001f, decayTime, 0.0f, 0.05f});
    }
    
    void setDistortion(float amount)
    {
        distortionAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample()
    {
        // Frequency slide (glide)
        if (slideTime > 0.001f && !isFirstNote)
        {
            float slideRate = 1.0f / (slideTime * sampleRate);
            float diff = targetFrequency - currentFrequency;
            currentFrequency += diff * slideRate;
        }
        else
        {
            currentFrequency = targetFrequency;
        }
        
        oscillator.setFrequency(currentFrequency);
        float sample = oscillator.getNextSample();
        
        // Apply filter with envelope modulation
        float filterEnv = filterEnvelope.getNextSample();
        
        // Accent boosts filter envelope
        float accentMultiplier = 1.0f + (accentAmount * 2.0f);
        float modulatedCutoff = baseCutoff + (filterEnv * envModAmount * accentMultiplier);
        filter.setCutoffFrequency(juce::jlimit(200.0f, 20000.0f, modulatedCutoff));
        
        // 24dB filter (process twice for 24dB/oct slope)
        sample = filter.processSample(0, sample);
        sample = filter.processSample(0, sample);
        
        // VCA envelope
        float ampEnv = ampEnvelope.getNextSample();
        sample *= ampEnv * (1.0f + accentAmount * 0.5f);
        
        // Distortion
        if (distortionAmount > 0.01f)
        {
            sample = std::tanh(sample * (1.0f + distortionAmount * 5.0f));
        }
        
        return sample * 0.7f;
    }
    
    void noteOn(bool accent = false, bool slide = false)
    {
        if (!slide)
        {
            currentFrequency = targetFrequency;
            oscillator.reset();
        }
        
        accentAmount = accent ? 1.0f : 0.0f;
        
        ampEnvelope.noteOn();
        filterEnvelope.noteOn();
        
        isFirstNote = false;
    }
    
    void noteOff()
    {
        ampEnvelope.noteOff();
        filterEnvelope.noteOff();
    }
    
private:
    BassOscillator oscillator;
    juce::dsp::StateVariableTPTFilter<float> filter;
    juce::ADSR ampEnvelope, filterEnvelope;
    juce::dsp::WaveShaper<float> waveshaper;
    
    double sampleRate = 44100.0;
    float currentFrequency = 440.0f;
    float targetFrequency = 440.0f;
    float slideTime = 0.1f;
    float accentAmount = 0.0f;
    float baseCutoff = 1000.0f;
    float resonance = 4.0f;
    float envModAmount = 5000.0f;
    float decayTime = 0.3f;
    float distortionAmount = 0.5f;
    bool isFirstNote = true;
};

} // namespace BerkleeEDM
