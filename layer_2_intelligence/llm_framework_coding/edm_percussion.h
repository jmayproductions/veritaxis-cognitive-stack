/*
    EDM Percussion Synthesis Engine
    Based on Berklee Electronic Music Production curriculum
    Implements: Kick Design, Snare Layering, Hi-Hat Programming, Clap Synthesis
    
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
    Kick Drum Synthesizer - 808/909 style EDM kicks
    Berklee technique: Pitch envelope + body tone + click transient
*/
class KickDrumSynthesizer
{
public:
    KickDrumSynthesizer() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Pitch envelope for kick punch
        pitchEnvelope.setSampleRate(sampleRate);
        pitchEnvelope.setParameters({0.0f, 0.05f, 0.0f, 0.01f});
        
        // Amplitude envelope for kick body
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({0.0f, 0.5f, 0.0f, 0.1f});
        
        // Click envelope for attack transient
        clickEnvelope.setSampleRate(sampleRate);
        clickEnvelope.setParameters({0.0f, 0.01f, 0.0f, 0.005f});
        
        // Low-pass for shaping
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(8000.0f);
        lowpass.setResonance(0.5f);
        
        // High-pass for removing DC offset
        highpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        highpass.setCutoffFrequency(20.0f);
        highpass.setResonance(0.5f);
    }
    
    void setBodyFrequency(float freq)
    {
        bodyFreq = juce::jlimit(30.0f, 100.0f, freq);
    }
    
    void setPitchEnvAmount(float semitones)
    {
        pitchEnvAmount = juce::jlimit(0.0f, 24.0f, semitones);
    }
    
    void setDecayTime(float seconds)
    {
        ampEnvelope.setParameters({0.0f, seconds, 0.0f, 0.1f});
    }
    
    void setClickAmount(float amount)
    {
        clickAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setDistortion(float amount)
    {
        distortion = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setToneBalance(float balance)
    {
        // 0.0 = pure sine, 1.0 = square wave character
        toneBalance = juce::jlimit(0.0f, 1.0f, balance);
    }
    
    float processSample()
    {
        if (!isActive && !ampEnvelope.isActive())
            return 0.0f;
        
        // Get envelope values
        float pitchEnv = pitchEnvelope.getNextSample();
        float ampEnv = ampEnvelope.getNextSample();
        float clickEnv = clickEnvelope.getNextSample();
        
        // Calculate instantaneous pitch with envelope
        float pitchMultiplier = std::pow(2.0f, (pitchEnv * pitchEnvAmount) / 12.0f);
        float instantFreq = bodyFreq * pitchMultiplier;
        
        // Generate body tone
        float bodyPhaseIncrement = instantFreq / sampleRate;
        bodyPhase += bodyPhaseIncrement;
        if (bodyPhase >= 1.0f)
            bodyPhase -= 1.0f;
        
        // Mix sine and square for tone character
        float sineTone = std::sin(bodyPhase * juce::MathConstants<float>::twoPi);
        float squareTone = bodyPhase < 0.5f ? 1.0f : -1.0f;
        float bodyTone = sineTone * (1.0f - toneBalance) + squareTone * toneBalance;
        
        // Generate click (noise burst with high-pass)
        float clickNoise = (random.nextFloat() * 2.0f - 1.0f) * clickEnv * clickAmount;
        
        // Combine body and click
        float output = bodyTone * ampEnv + clickNoise;
        
        // Apply distortion if needed
        if (distortion > 0.01f)
        {
            output = std::tanh(output * (1.0f + distortion * 5.0f));
        }
        
        // Filter
        output = lowpass.processSample(0, output);
        output = highpass.processSample(0, output);
        
        return output * 0.9f;
    }
    
    void trigger()
    {
        isActive = true;
        bodyPhase = 0.0f;
        
        pitchEnvelope.noteOn();
        ampEnvelope.noteOn();
        clickEnvelope.noteOn();
    }
    
    bool isPlaying() const
    {
        return isActive || ampEnvelope.isActive();
    }
    
private:
    juce::ADSR pitchEnvelope, ampEnvelope, clickEnvelope;
    juce::dsp::StateVariableTPTFilter<float> lowpass, highpass;
    juce::Random random;
    
    double sampleRate = 44100.0;
    float bodyFreq = 50.0f;
    float pitchEnvAmount = 12.0f;
    float bodyPhase = 0.0f;
    float clickAmount = 0.3f;
    float distortion = 0.2f;
    float toneBalance = 0.0f;
    bool isActive = false;
};

//==============================================================================
/**
    Snare Drum Synthesizer - Layered tone + noise snare
    Berklee technique: 200Hz body + filtered noise for EDM snares
*/
class SnareDrumSynthesizer
{
public:
    SnareDrumSynthesizer() = default;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Tone envelopes (two tones for complexity)
        tone1Envelope.setSampleRate(sampleRate);
        tone1Envelope.setParameters({0.0f, 0.08f, 0.0f, 0.05f});
        
        tone2Envelope.setSampleRate(sampleRate);
        tone2Envelope.setParameters({0.0f, 0.12f, 0.0f, 0.06f});
        
        // Noise envelope (snare "snappy" sound)
        noiseEnvelope.setSampleRate(sampleRate);
        noiseEnvelope.setParameters({0.0f, 0.15f, 0.0f, 0.08f});
        
        // Bandpass filter for noise (creates snare character)
        noiseBandpass.setType(juce::dsp::StateVariableTPTFilterType::bandpass);
        noiseBandpass.setCutoffFrequency(3000.0f);
        noiseBandpass.setResonance(2.0f);
        
        // High-pass for noise brightness
        noiseHighpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        noiseHighpass.setCutoffFrequency(1500.0f);
        noiseHighpass.setResonance(0.7f);
    }
    
    void setToneFrequency(float freq)
    {
        tone1Freq = juce::jlimit(150.0f, 300.0f, freq);
        tone2Freq = freq * 1.5f; // Harmonic overtone
    }
    
    void setToneDecay(float seconds)
    {
        tone1Envelope.setParameters({0.0f, seconds, 0.0f, 0.05f});
        tone2Envelope.setParameters({0.0f, seconds * 1.5f, 0.0f, 0.06f});
    }
    
    void setNoiseDecay(float seconds)
    {
        noiseEnvelope.setParameters({0.0f, seconds, 0.0f, 0.08f});
    }
    
    void setNoiseFilterFrequency(float freq)
    {
        noiseFilterFreq = juce::jlimit(1000.0f, 8000.0f, freq);
        noiseBandpass.setCutoffFrequency(noiseFilterFreq);
    }
    
    void setNoiseResonance(float q)
    {
        noiseResonance = juce::jlimit(0.5f, 8.0f, q);
        noiseBandpass.setResonance(noiseResonance);
    }
    
    void setToneNoiseBalance(float balance)
    {
        // 0.0 = all tone, 1.0 = all noise
        toneNoiseBalance = juce::jlimit(0.0f, 1.0f, balance);
    }
    
    void setSnap(float amount)
    {
        // Controls the "snappy" character
        snap = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample()
    {
        if (!isActive && !noiseEnvelope.isActive())
            return 0.0f;
        
        // Generate tone components
        float tone1Env = tone1Envelope.getNextSample();
        float tone2Env = tone2Envelope.getNextSample();
        
        tone1Phase += tone1Freq / sampleRate;
        if (tone1Phase >= 1.0f) tone1Phase -= 1.0f;
        
        tone2Phase += tone2Freq / sampleRate;
        if (tone2Phase >= 1.0f) tone2Phase -= 1.0f;
        
        float tone1 = std::sin(tone1Phase * juce::MathConstants<float>::twoPi) * tone1Env;
        float tone2 = std::sin(tone2Phase * juce::MathConstants<float>::twoPi) * tone2Env * 0.5f;
        
        float toneOut = tone1 + tone2;
        
        // Generate noise component
        float noiseEnv = noiseEnvelope.getNextSample();
        float noise = (random.nextFloat() * 2.0f - 1.0f);
        
        // Filter noise
        noise = noiseBandpass.processSample(0, noise);
        noise = noiseHighpass.processSample(0, noise);
        noise *= noiseEnv;
        
        // Add extra snap with short burst
        if (snapCounter < 50)
        {
            float snapEnv = std::exp(-snapCounter * 0.1f);
            noise += (random.nextFloat() * 2.0f - 1.0f) * snapEnv * snap;
            snapCounter++;
        }
        
        // Mix tone and noise
        float output = toneOut * (1.0f - toneNoiseBalance) + noise * toneNoiseBalance;
        
        // Soft clipping
        output = std::tanh(output * 2.0f) * 0.7f;
        
        return output;
    }
    
    void trigger()
    {
        isActive = true;
        tone1Phase = 0.0f;
        tone2Phase = 0.0f;
        snapCounter = 0;
        
        tone1Envelope.noteOn();
        tone2Envelope.noteOn();
        noiseEnvelope.noteOn();
    }
    
    bool isPlaying() const
    {
        return isActive || noiseEnvelope.isActive();
    }
    
private:
    juce::ADSR tone1Envelope, tone2Envelope, noiseEnvelope;
    juce::dsp::StateVariableTPTFilter<float> noiseBandpass, noiseHighpass;
    juce::Random random;
    
    double sampleRate = 44100.0;
    float tone1Freq = 200.0f;
    float tone2Freq = 300.0f;
    float tone1Phase = 0.0f;
    float tone2Phase = 0.0f;
    float noiseFilterFreq = 3000.0f;
    float noiseResonance = 2.0f;
    float toneNoiseBalance = 0.5f;
    float snap = 0.5f;
    int snapCounter = 0;
    bool isActive = false;
};

//==============================================================================
/**
    Hi-Hat Synthesizer - Metallic percussion synthesis
    Berklee technique: Multiple square waves + noise for metallic timbre
*/
class HiHatSynthesizer
{
public:
    HiHatSynthesizer()
    {
        // Hi-hat uses 6 inharmonic oscillators for metallic sound
        // Based on cymbal synthesis ratios
        oscillatorRatios = {1.0f, 1.34f, 1.71f, 2.19f, 2.89f, 3.67f};
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Envelope
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({0.0f, 0.05f, 0.0f, 0.02f}); // Closed hi-hat
        
        // High-pass filter (hi-hats are bright)
        highpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        highpass.setCutoffFrequency(7000.0f);
        highpass.setResonance(0.8f);
        
        // Bandpass for tonal shaping
        bandpass.setType(juce::dsp::StateVariableTPTFilterType::bandpass);
        bandpass.setCutoffFrequency(9000.0f);
        bandpass.setResonance(1.5f);
    }
    
    void setType(bool isOpen)
    {
        this->isOpen = isOpen;
        
        if (isOpen)
        {
            // Open hi-hat - longer decay
            ampEnvelope.setParameters({0.0f, 0.4f, 0.0f, 0.2f});
        }
        else
        {
            // Closed hi-hat - short decay
            ampEnvelope.setParameters({0.0f, 0.05f, 0.0f, 0.02f});
        }
    }
    
    void setTone(float tone)
    {
        // Adjusts the brightness
        float cutoff = 7000.0f + (tone * 6000.0f);
        highpass.setCutoffFrequency(juce::jlimit(5000.0f, 15000.0f, cutoff));
    }
    
    void setMetallic(float amount)
    {
        // Controls the inharmonic/metallic character
        metallicAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setNoiseAmount(float amount)
    {
        noiseAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample()
    {
        if (!isActive && !ampEnvelope.isActive())
            return 0.0f;
        
        float ampEnv = ampEnvelope.getNextSample();
        
        // Generate metallic tones (square waves at inharmonic ratios)
        float toneSum = 0.0f;
        for (size_t i = 0; i < oscillatorRatios.size(); ++i)
        {
            float freq = fundamentalFreq * oscillatorRatios[i];
            oscillatorPhases[i] += freq / sampleRate;
            if (oscillatorPhases[i] >= 1.0f)
                oscillatorPhases[i] -= 1.0f;
            
            // Square wave for metallic character
            float square = oscillatorPhases[i] < 0.5f ? 1.0f : -1.0f;
            toneSum += square / (i + 1.0f); // Decreasing amplitude for higher ratios
        }
        toneSum /= oscillatorRatios.size();
        
        // Generate noise
        float noise = (random.nextFloat() * 2.0f - 1.0f);
        
        // Mix tone and noise
        float output = toneSum * metallicAmount + noise * noiseAmount;
        
        // Apply filters
        output = highpass.processSample(0, output);
        output = bandpass.processSample(0, output);
        
        // Apply envelope
        output *= ampEnv;
        
        // Soft clipping
        output = std::tanh(output * 3.0f) * 0.5f;
        
        return output;
    }
    
    void trigger()
    {
        isActive = true;
        
        // Reset oscillator phases
        for (auto& phase : oscillatorPhases)
        {
            phase = 0.0f;
        }
        
        ampEnvelope.noteOn();
    }
    
    void choke()
    {
        // Immediate stop (for closed hi-hat choking open hi-hat)
        ampEnvelope.noteOff();
        isActive = false;
    }
    
    bool isPlaying() const
    {
        return isActive || ampEnvelope.isActive();
    }
    
private:
    juce::ADSR ampEnvelope;
    juce::dsp::StateVariableTPTFilter<float> highpass, bandpass;
    juce::Random random;
    
    std::array<float, 6> oscillatorRatios;
    std::array<float, 6> oscillatorPhases = {0.0f};
    
    double sampleRate = 44100.0;
    float fundamentalFreq = 320.0f; // Base frequency for metallic ratios
    float metallicAmount = 0.6f;
    float noiseAmount = 0.7f;
    bool isOpen = false;
    bool isActive = false;
};

//==============================================================================
/**
    Clap Synthesizer - Filtered noise burst with density
    Berklee technique: Multiple short noise bursts for hand clap simulation
*/
class ClapSynthesizer
{
public:
    struct ClapBurst
    {
        float delay = 0.0f;      // In samples
        float amplitude = 1.0f;
        int samplesUntilBurst = 0;
        bool triggered = false;
    };
    
    ClapSynthesizer()
    {
        // Initialize clap bursts (simulates multiple hands clapping)
        bursts.resize(7);
        
        // First burst (loudest, earliest)
        bursts[0] = {0.0f, 1.0f, 0, false};
        
        // Subsequent bursts with slight delays
        bursts[1] = {200.0f, 0.8f, 0, false};
        bursts[2] = {350.0f, 0.9f, 0, false};
        bursts[3] = {500.0f, 0.7f, 0, false};
        bursts[4] = {650.0f, 0.6f, 0, false};
        bursts[5] = {800.0f, 0.5f, 0, false};
        bursts[6] = {950.0f, 0.4f, 0, false};
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Envelope for each burst
        burstEnvelope.setSampleRate(sampleRate);
        burstEnvelope.setParameters({0.0f, 0.03f, 0.0f, 0.02f});
        
        // Bandpass filter for clap tone (1-3kHz range)
        bandpass1.setType(juce::dsp::StateVariableTPTFilterType::bandpass);
        bandpass1.setCutoffFrequency(1200.0f);
        bandpass1.setResonance(3.0f);
        
        bandpass2.setType(juce::dsp::StateVariableTPTFilterType::bandpass);
        bandpass2.setCutoffFrequency(2800.0f);
        bandpass2.setResonance(2.5f);
        
        // High-pass to clean up lows
        highpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        highpass.setCutoffFrequency(800.0f);
        highpass.setResonance(0.5f);
    }
    
    void setDensity(float density)
    {
        // Controls the tightness of the clap (0.0 = loose, 1.0 = tight)
        this->density = juce::jlimit(0.0f, 1.0f, density);
        
        // Adjust burst delays based on density
        float spread = 1200.0f * (1.0f - density);
        for (size_t i = 1; i < bursts.size(); ++i)
        {
            bursts[i].delay = i * (spread / bursts.size());
        }
    }
    
    void setTone(float tone)
    {
        // Adjusts the frequency content (0.0 = dark, 1.0 = bright)
        float freq1 = 800.0f + (tone * 1200.0f);
        float freq2 = 2000.0f + (tone * 2000.0f);
        
        bandpass1.setCutoffFrequency(juce::jlimit(800.0f, 2000.0f, freq1));
        bandpass2.setCutoffFrequency(juce::jlimit(2000.0f, 4000.0f, freq2));
    }
    
    void setDecay(float seconds)
    {
        burstEnvelope.setParameters({0.0f, seconds, 0.0f, seconds * 0.5f});
    }
    
    float processSample()
    {
        if (!isActive)
            return 0.0f;
        
        float output = 0.0f;
        bool anyBurstActive = false;
        
        // Process each burst
        for (auto& burst : bursts)
        {
            if (burst.samplesUntilBurst > 0)
            {
                burst.samplesUntilBurst--;
                anyBurstActive = true;
            }
            else if (!burst.triggered)
            {
                burst.triggered = true;
                burstEnvelope.noteOn();
            }
            
            if (burst.triggered)
            {
                // Generate noise burst
                float env = burstEnvelope.getNextSample();
                float noise = (random.nextFloat() * 2.0f - 1.0f) * burst.amplitude;
                output += noise * env;
                
                if (env > 0.001f)
                    anyBurstActive = true;
            }
        }
        
        if (!anyBurstActive)
        {
            isActive = false;
            return 0.0f;
        }
        
        // Apply filters for clap tone
        output = highpass.processSample(0, output);
        output = bandpass1.processSample(0, output) * 0.5f +
                 bandpass2.processSample(0, output) * 0.5f;
        
        // Soft clipping
        output = std::tanh(output * 2.5f) * 0.6f;
        
        return output;
    }
    
    void trigger()
    {
        isActive = true;
        
        // Reset all bursts
        for (auto& burst : bursts)
        {
            burst.samplesUntilBurst = (int)burst.delay;
            burst.triggered = false;
        }
        
        burstEnvelope.reset();
    }
    
    bool isPlaying() const
    {
        return isActive;
    }
    
private:
    std::vector<ClapBurst> bursts;
    juce::ADSR burstEnvelope;
    juce::dsp::StateVariableTPTFilter<float> bandpass1, bandpass2, highpass;
    juce::Random random;
    
    double sampleRate = 44100.0;
    float density = 0.7f;
    bool isActive = false;
};

//==============================================================================
/**
    Complete Percussion Engine
    Unified interface for all percussion types
*/
class PercussionEngine
{
public:
    PercussionEngine() = default;
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        kick.prepare(sampleRate);
        snare.prepare(sampleRate);
        hihatClosed.prepare(sampleRate);
        hihatOpen.prepare(sampleRate);
        clap.prepare(sampleRate);
        
        hihatClosed.setType(false);
        hihatOpen.setType(true);
    }
    
    void triggerKick()
    {
        kick.trigger();
    }
    
    void triggerSnare()
    {
        snare.trigger();
    }
    
    void triggerHihatClosed()
    {
        hihatOpen.choke(); // Close the open hi-hat
        hihatClosed.trigger();
    }
    
    void triggerHihatOpen()
    {
        hihatOpen.trigger();
    }
    
    void triggerClap()
    {
        clap.trigger();
    }
    
    float getNextSample()
    {
        float output = 0.0f;
        
        output += kick.processSample();
        output += snare.processSample();
        output += hihatClosed.processSample();
        output += hihatOpen.processSample();
        output += clap.processSample();
        
        // Master limiter
        output = std::tanh(output * 0.9f);
        
        return output;
    }
    
    // Parameter access
    KickDrumSynthesizer& getKick() { return kick; }
    SnareDrumSynthesizer& getSnare() { return snare; }
    HiHatSynthesizer& getHihatClosed() { return hihatClosed; }
    HiHatSynthesizer& getHihatOpen() { return hihatOpen; }
    ClapSynthesizer& getClap() { return clap; }
    
private:
    KickDrumSynthesizer kick;
    SnareDrumSynthesizer snare;
    HiHatSynthesizer hihatClosed;
    HiHatSynthesizer hihatOpen;
    ClapSynthesizer clap;
};

} // namespace BerkleeEDM
