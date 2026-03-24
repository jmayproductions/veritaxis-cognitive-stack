/*
    EDM Pad Synthesis Engine
    Based on Berklee Electronic Music Production curriculum
    Implements: Ambient Pad, String Pad, Vocal Chop Pad
    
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
    Ambient Pad Generator - Lush, evolving atmospheric pad
    Berklee technique: Multiple detuned layers with slow LFO modulation
*/
class AmbientPadGenerator
{
public:
    struct PadVoice
    {
        float phase = 0.0f;
        float frequency = 440.0f;
        float detune = 1.0f;
        float lfoPhase = 0.0f;
        float lfoRate = 0.1f;
        float panPosition = 0.0f;
        
        float advance(double sampleRate)
        {
            phase += frequency / sampleRate;
            if (phase >= 1.0f) phase -= 1.0f;
            
            lfoPhase += lfoRate / sampleRate;
            if (lfoPhase >= 1.0f) lfoPhase -= 1.0f;
            
            return phase;
        }
    };
    
    AmbientPadGenerator()
    {
        // Initialize 12 voices for rich texture
        voices.resize(12);
        
        // Set up detune and stereo spread
        for (int i = 0; i < 12; ++i)
        {
            float detuneAmount = (i - 5.5f) * 0.003f; // Subtle detune
            voices[i].detune = 1.0f + detuneAmount;
            voices[i].panPosition = std::sin(i * 0.523f); // Distributed pan
            voices[i].lfoPhase = i / 12.0f; // Staggered LFO phases
            voices[i].lfoRate = 0.07f + (i * 0.01f); // Different LFO rates
        }
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Multi-pole low-pass for warmth
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(3000.0f);
        lowpass.setResonance(0.3f);
        
        // High-pass to remove rumble
        highpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        highpass.setCutoffFrequency(150.0f);
        highpass.setResonance(0.5f);
        
        // Long, smooth envelopes
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({2.0f, 1.0f, 0.9f, 4.0f}); // Very slow
        
        filterEnvelope.setSampleRate(sampleRate);
        filterEnvelope.setParameters({3.0f, 2.0f, 0.7f, 3.0f});
        
        // Reverb for space
        reverb.setParameters({
            0.8f,   // roomSize
            0.7f,   // damping
            0.5f,   // wetLevel
            0.3f,   // dryLevel
            0.95f,  // width
            0.0f    // freezeMode
        });
        
        // Chorus for movement
        chorus.prepare({sampleRate, 512, 2});
        chorus.setRate(0.2f);
        chorus.setDepth(0.15f);
        chorus.setMix(0.4f);
        chorus.setCentreDelay(10.0f);
    }
    
    void setFrequency(float freq)
    {
        baseFrequency = freq;
        updateVoiceFrequencies();
    }
    
    void setDetuneAmount(float amount)
    {
        detuneSpread = juce::jlimit(0.0f, 0.1f, amount);
        updateVoiceFrequencies();
    }
    
    void setFilterCutoff(float cutoff)
    {
        baseCutoff = juce::jlimit(500.0f, 12000.0f, cutoff);
    }
    
    void setBrightness(float brightness)
    {
        this->brightness = juce::jlimit(0.0f, 1.0f, brightness);
    }
    
    void setReverbAmount(float amount)
    {
        auto params = reverb.getParameters();
        params.wetLevel = juce::jlimit(0.0f, 1.0f, amount);
        reverb.setParameters(params);
    }
    
    void setLFODepth(float depth)
    {
        lfoDepth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    void processStereo(float& leftOut, float& rightOut)
    {
        leftOut = 0.0f;
        rightOut = 0.0f;
        
        // Generate all voices
        for (auto& voice : voices)
        {
            // Triangle wave for smooth pad sound
            float phase = voice.advance(sampleRate);
            float sample = phase < 0.5f ? (4.0f * phase - 1.0f) : (3.0f - 4.0f * phase);
            
            // Add subtle sine component for warmth
            sample = sample * 0.7f + std::sin(phase * juce::MathConstants<float>::twoPi) * 0.3f;
            
            // Apply slow LFO modulation to amplitude
            float lfoMod = std::sin(voice.lfoPhase * juce::MathConstants<float>::twoPi);
            lfoMod = 1.0f + (lfoMod * lfoDepth * 0.3f);
            sample *= lfoMod;
            
            // Pan to stereo field
            float pan = voice.panPosition;
            float leftGain = std::cos((pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
            float rightGain = std::sin((pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
            
            leftOut += sample * leftGain;
            rightOut += sample * rightGain;
        }
        
        // Normalize
        float norm = 1.0f / std::sqrt(voices.size());
        leftOut *= norm;
        rightOut *= norm;
        
        // Apply filter with envelope modulation
        float filterEnv = filterEnvelope.getNextSample();
        float modulatedCutoff = baseCutoff * (1.0f + filterEnv * brightness);
        lowpass.setCutoffFrequency(juce::jlimit(500.0f, 12000.0f, modulatedCutoff));
        
        leftOut = highpass.processSample(0, leftOut);
        leftOut = lowpass.processSample(0, leftOut);
        rightOut = highpass.processSample(1, rightOut);
        rightOut = lowpass.processSample(1, rightOut);
        
        // Apply amplitude envelope
        float ampEnv = ampEnvelope.getNextSample();
        leftOut *= ampEnv;
        rightOut *= ampEnv;
        
        // Chorus for movement
        float chorusBuffer[2] = {leftOut, rightOut};
        juce::dsp::AudioBlock<float> block(chorusBuffer, 2, 1);
        juce::dsp::ProcessContextReplacing<float> context(block);
        chorus.process(context);
        leftOut = chorusBuffer[0];
        rightOut = chorusBuffer[1];
        
        // Reverb for space
        float reverbInL = leftOut;
        float reverbInR = rightOut;
        reverb.processStereo(&reverbInL, &reverbInR, &leftOut, &rightOut, 1);
        
        // Gentle compression
        leftOut = std::tanh(leftOut * 1.2f) * 0.85f;
        rightOut = std::tanh(rightOut * 1.2f) * 0.85f;
    }
    
    void noteOn()
    {
        ampEnvelope.noteOn();
        filterEnvelope.noteOn();
        
        // Randomize voice phases slightly for organic start
        for (auto& voice : voices)
        {
            voice.phase = random.nextFloat() * 0.1f;
        }
    }
    
    void noteOff()
    {
        ampEnvelope.noteOff();
        filterEnvelope.noteOff();
    }
    
private:
    void updateVoiceFrequencies()
    {
        for (auto& voice : voices)
        {
            voice.frequency = baseFrequency * voice.detune * (1.0f + detuneSpread);
        }
    }
    
    std::vector<PadVoice> voices;
    juce::dsp::StateVariableTPTFilter<float> lowpass, highpass;
    juce::dsp::Chorus<float> chorus;
    juce::dsp::Reverb reverb;
    juce::ADSR ampEnvelope, filterEnvelope;
    juce::Random random;
    
    double sampleRate = 44100.0;
    float baseFrequency = 440.0f;
    float detuneSpread = 0.02f;
    float baseCutoff = 3000.0f;
    float brightness = 0.7f;
    float lfoDepth = 0.3f;
};

//==============================================================================
/**
    String Pad Generator - Emulates string ensemble synthesizer
    Berklee technique: Filtered sawtooth ensemble with chorus
*/
class StringPadGenerator
{
public:
    struct StringVoice
    {
        float phase = 0.0f;
        float frequency = 440.0f;
        float detune = 1.0f;
        float sawPhase = 0.0f;
        float pulsePhase = 0.0f;
        
        void advance(double sampleRate)
        {
            float increment = frequency / sampleRate;
            sawPhase += increment;
            if (sawPhase >= 1.0f) sawPhase -= 1.0f;
            
            pulsePhase += increment;
            if (pulsePhase >= 1.0f) pulsePhase -= 1.0f;
        }
    };
    
    StringPadGenerator()
    {
        // 8 voices for string ensemble
        voices.resize(8);
        
        for (int i = 0; i < 8; ++i)
        {
            voices[i].detune = 1.0f + ((i - 4) * 0.004f);
        }
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Low-pass for string character
        lowpass.setType(juce::dsp::StateVariableTPTFilterType::lowpass);
        lowpass.setCutoffFrequency(2500.0f);
        lowpass.setResonance(0.6f);
        
        // High-pass to clean up lows
        highpass.setType(juce::dsp::StateVariableTPTFilterType::highpass);
        highpass.setCutoffFrequency(200.0f);
        highpass.setResonance(0.5f);
        
        // Envelope - medium attack for string swell
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({0.8f, 0.5f, 0.85f, 1.5f});
        
        filterEnvelope.setSampleRate(sampleRate);
        filterEnvelope.setParameters({1.0f, 0.8f, 0.6f, 1.0f});
        
        // Ensemble chorus (essential for strings)
        chorus.prepare({sampleRate, 1024, 2});
        chorus.setRate(0.5f);
        chorus.setDepth(0.3f);
        chorus.setMix(0.7f); // Heavy chorus
        chorus.setCentreDelay(15.0f);
        
        // Vibrato for realism
        vibratoPhase = 0.0f;
    }
    
    void setFrequency(float freq)
    {
        baseFrequency = freq;
        updateVoiceFrequencies();
    }
    
    void setAttackTime(float seconds)
    {
        attackTime = juce::jlimit(0.01f, 5.0f, seconds);
        ampEnvelope.setParameters({attackTime, 0.5f, 0.85f, 1.5f});
    }
    
    void setFilterCutoff(float cutoff)
    {
        baseCutoff = juce::jlimit(800.0f, 8000.0f, cutoff);
    }
    
    void setBrightness(float brightness)
    {
        this->brightness = juce::jlimit(0.0f, 1.0f, brightness);
    }
    
    void setChorusAmount(float amount)
    {
        chorus.setMix(juce::jlimit(0.0f, 1.0f, amount));
    }
    
    void setVibratoDepth(float depth)
    {
        vibratoDepth = juce::jlimit(0.0f, 20.0f, depth); // cents
    }
    
    void processStereo(float& leftOut, float& rightOut)
    {
        // Vibrato modulation
        float vibratoMod = std::sin(vibratoPhase * juce::MathConstants<float>::twoPi);
        vibratoMod *= vibratoDepth / 1200.0f;
        
        vibratoPhase += 5.5f / sampleRate; // 5.5 Hz vibrato
        if (vibratoPhase >= 1.0f) vibratoPhase -= 1.0f;
        
        float sample = 0.0f;
        
        // Generate voices
        for (auto& voice : voices)
        {
            // Apply vibrato
            float vibratedFreq = voice.frequency * std::pow(2.0f, vibratoMod);
            voice.frequency = vibratedFreq;
            voice.advance(sampleRate);
            
            // String ensemble uses saw + filtered pulse
            float sawSample = (2.0f * voice.sawPhase) - 1.0f;
            float pulseSample = voice.pulsePhase < 0.5f ? 1.0f : -1.0f;
            
            // Blend waveforms
            sample += sawSample * 0.6f + pulseSample * 0.4f;
        }
        
        sample /= voices.size();
        
        // Apply filter with envelope
        float filterEnv = filterEnvelope.getNextSample();
        float modulatedCutoff = baseCutoff * (0.5f + filterEnv * brightness * 0.5f);
        lowpass.setCutoffFrequency(juce::jlimit(800.0f, 8000.0f, modulatedCutoff));
        
        sample = highpass.processSample(0, sample);
        sample = lowpass.processSample(0, sample);
        
        // Apply amplitude envelope
        float ampEnv = ampEnvelope.getNextSample();
        sample *= ampEnv;
        
        // Copy to stereo
        leftOut = sample;
        rightOut = sample;
        
        // Apply chorus (essential for strings)
        float chorusBuffer[2] = {leftOut, rightOut};
        juce::dsp::AudioBlock<float> block(chorusBuffer, 2, 1);
        juce::dsp::ProcessContextReplacing<float> context(block);
        chorus.process(context);
        
        leftOut = chorusBuffer[0] * 0.8f;
        rightOut = chorusBuffer[1] * 0.8f;
    }
    
    void noteOn()
    {
        ampEnvelope.noteOn();
        filterEnvelope.noteOn();
    }
    
    void noteOff()
    {
        ampEnvelope.noteOff();
        filterEnvelope.noteOff();
    }
    
private:
    void updateVoiceFrequencies()
    {
        for (auto& voice : voices)
        {
            voice.frequency = baseFrequency * voice.detune;
        }
    }
    
    std::vector<StringVoice> voices;
    juce::dsp::StateVariableTPTFilter<float> lowpass, highpass;
    juce::dsp::Chorus<float> chorus;
    juce::ADSR ampEnvelope, filterEnvelope;
    
    double sampleRate = 44100.0;
    float baseFrequency = 440.0f;
    float baseCutoff = 2500.0f;
    float brightness = 0.7f;
    float attackTime = 0.8f;
    float vibratoPhase = 0.0f;
    float vibratoDepth = 8.0f; // cents
};

//==============================================================================
/**
    Vocal Chop Pad Generator - Formant-filtered pad with vowel morphing
    Berklee technique: Vocal formant synthesis for modern EDM pads
*/
class VocalChopPadGenerator
{
public:
    struct FormantFilter
    {
        float frequency;
        float q;
        float gain;
    };
    
    struct VowelFormants
    {
        std::array<FormantFilter, 4> formants;
    };
    
    VocalChopPadGenerator()
    {
        // Define formant frequencies for different vowels (based on human speech)
        
        // Vowel "AH" (as in "father")
        vowels[0] = {{
            {730.0f, 6.0f, 1.0f},
            {1090.0f, 8.0f, 0.8f},
            {2440.0f, 5.0f, 0.6f},
            {3400.0f, 4.0f, 0.4f}
        }};
        
        // Vowel "EH" (as in "bed")
        vowels[1] = {{
            {530.0f, 6.0f, 1.0f},
            {1840.0f, 7.0f, 0.8f},
            {2480.0f, 5.0f, 0.6f},
            {3500.0f, 4.0f, 0.4f}
        }};
        
        // Vowel "IH" (as in "bit")
        vowels[2] = {{
            {400.0f, 6.0f, 1.0f},
            {2000.0f, 8.0f, 0.8f},
            {2550.0f, 5.0f, 0.6f},
            {3700.0f, 4.0f, 0.4f}
        }};
        
        // Vowel "OH" (as in "boat")
        vowels[3] = {{
            {450.0f, 6.0f, 1.0f},
            {800.0f, 7.0f, 0.8f},
            {2830.0f, 5.0f, 0.6f},
            {3500.0f, 4.0f, 0.4f}
        }};
        
        // Vowel "OO" (as in "boot")
        vowels[4] = {{
            {320.0f, 6.0f, 1.0f},
            {800.0f, 7.0f, 0.8f},
            {2200.0f, 5.0f, 0.6f},
            {3400.0f, 4.0f, 0.4f}
        }};
        
        // Initialize oscillators
        for (int i = 0; i < 6; ++i)
        {
            oscillatorPhases[i] = (float)i / 6.0f;
        }
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Initialize formant filters (4 bandpass filters per formant)
        for (int i = 0; i < 4; ++i)
        {
            formantFilters[i].setType(juce::dsp::StateVariableTPTFilterType::bandpass);
        }
        
        // Amplitude envelope
        ampEnvelope.setSampleRate(sampleRate);
        ampEnvelope.setParameters({0.3f, 0.5f, 0.8f, 1.0f});
        
        // LFO for vowel morphing
        morphLFOPhase = 0.0f;
    }
    
    void setFrequency(float freq)
    {
        baseFrequency = freq;
    }
    
    void setVowelMorphRate(float hz)
    {
        morphRate = juce::jlimit(0.05f, 5.0f, hz);
    }
    
    void setVowelMorphDepth(float depth)
    {
        morphDepth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    void setFormantShift(float shift)
    {
        // Shifts all formants up or down
        formantShift = juce::jlimit(-12.0f, 12.0f, shift); // semitones
    }
    
    void setResonance(float q)
    {
        formantQ = juce::jlimit(2.0f, 15.0f, q);
    }
    
    void processStereo(float& leftOut, float& rightOut)
    {
        // Generate source signal (detuned sawtooths)
        float source = 0.0f;
        for (int i = 0; i < 6; ++i)
        {
            float detune = 1.0f + ((i - 2.5f) * 0.005f);
            float freq = baseFrequency * detune;
            
            // Sawtooth
            float sample = (2.0f * oscillatorPhases[i]) - 1.0f;
            source += sample;
            
            oscillatorPhases[i] += freq / sampleRate;
            if (oscillatorPhases[i] >= 1.0f)
                oscillatorPhases[i] -= 1.0f;
        }
        source /= 6.0f;
        
        // Generate LFO for vowel morphing
        float morphLFO = std::sin(morphLFOPhase * juce::MathConstants<float>::twoPi);
        morphLFO = (morphLFO + 1.0f) * 0.5f; // Unipolar 0-1
        
        morphLFOPhase += morphRate / sampleRate;
        if (morphLFOPhase >= 1.0f)
            morphLFOPhase -= 1.0f;
        
        // Interpolate between vowels based on LFO
        float vowelIndex = morphLFO * morphDepth * 4.0f;
        int vowel1 = (int)vowelIndex;
        int vowel2 = (vowel1 + 1) % 5;
        float blend = vowelIndex - vowel1;
        
        // Apply formant filters
        float filtered = source;
        for (int i = 0; i < 4; ++i)
        {
            // Interpolate formant parameters
            float freq1 = vowels[vowel1].formants[i].frequency;
            float freq2 = vowels[vowel2].formants[i].frequency;
            float targetFreq = freq1 + (freq2 - freq1) * blend;
            
            // Apply formant shift
            targetFreq *= std::pow(2.0f, formantShift / 12.0f);
            
            formantFilters[i].setCutoffFrequency(juce::jlimit(200.0f, 8000.0f, targetFreq));
            formantFilters[i].setResonance(formantQ);
            
            // Filter and blend
            float formantOut = formantFilters[i].processSample(0, filtered);
            
            // Interpolate gain
            float gain1 = vowels[vowel1].formants[i].gain;
            float gain2 = vowels[vowel2].formants[i].gain;
            float targetGain = gain1 + (gain2 - gain1) * blend;
            
            filtered = filtered * 0.3f + formantOut * targetGain * 0.7f;
        }
        
        // Apply envelope
        float ampEnv = ampEnvelope.getNextSample();
        filtered *= ampEnv;
        
        // Soft clipping
        filtered = std::tanh(filtered * 1.5f) * 0.7f;
        
        leftOut = filtered;
        rightOut = filtered;
    }
    
    void noteOn()
    {
        ampEnvelope.noteOn();
    }
    
    void noteOff()
    {
        ampEnvelope.noteOff();
    }
    
private:
    std::array<VowelFormants, 5> vowels;
    std::array<juce::dsp::StateVariableTPTFilter<float>, 4> formantFilters;
    std::array<float, 6> oscillatorPhases;
    juce::ADSR ampEnvelope;
    
    double sampleRate = 44100.0;
    float baseFrequency = 440.0f;
    float morphLFOPhase = 0.0f;
    float morphRate = 0.2f; // Hz
    float morphDepth = 1.0f;
    float formantShift = 0.0f;
    float formantQ = 8.0f;
};

//==============================================================================
/**
    Complete Pad Synthesis Engine
    Unified interface for all pad types
*/
class PadSynthesisEngine
{
public:
    enum class PadType
    {
        AmbientPad,
        StringPad,
        VocalChopPad
    };
    
    PadSynthesisEngine() = default;
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = sampleRate;
        
        ambientPad.prepare(sampleRate);
        stringPad.prepare(sampleRate);
        vocalChopPad.prepare(sampleRate);
    }
    
    void setPadType(PadType type)
    {
        currentPadType = type;
    }
    
    void noteOn(int midiNote, float velocity)
    {
        isNoteActive = true;
        currentVelocity = velocity;
        currentFrequency = juce::MidiMessage::getMidiNoteInHertz(midiNote);
        
        ambientPad.setFrequency(currentFrequency);
        stringPad.setFrequency(currentFrequency);
        vocalChopPad.setFrequency(currentFrequency);
        
        ambientPad.noteOn();
        stringPad.noteOn();
        vocalChopPad.noteOn();
    }
    
    void noteOff()
    {
        isNoteActive = false;
        
        ambientPad.noteOff();
        stringPad.noteOff();
        vocalChopPad.noteOff();
    }
    
    void getNextStereoSample(float& leftOut, float& rightOut)
    {
        switch (currentPadType)
        {
            case PadType::AmbientPad:
                ambientPad.processStereo(leftOut, rightOut);
                break;
                
            case PadType::StringPad:
                stringPad.processStereo(leftOut, rightOut);
                break;
                
            case PadType::VocalChopPad:
                vocalChopPad.processStereo(leftOut, rightOut);
                break;
        }
        
        leftOut *= currentVelocity;
        rightOut *= currentVelocity;
    }
    
    // Parameter access
    AmbientPadGenerator& getAmbientPad() { return ambientPad; }
    StringPadGenerator& getStringPad() { return stringPad; }
    VocalChopPadGenerator& getVocalChopPad() { return vocalChopPad; }
    
private:
    AmbientPadGenerator ambientPad;
    StringPadGenerator stringPad;
    VocalChopPadGenerator vocalChopPad;
    
    PadType currentPadType = PadType::AmbientPad;
    double sampleRate = 44100.0;
    float currentFrequency = 440.0f;
    float currentVelocity = 1.0f;
    bool isNoteActive = false;
};

} // namespace BerkleeEDM
