// DSP Implementation: synth_voice
#pragma once
#include <JuceHeader.h>


class SynthVoice : public juce::SynthesiserVoice
{
public:
    bool canPlaySound(juce::SynthesiserSound* sound) override
    {
        return dynamic_cast<SynthSound*>(sound) != nullptr;
    }
    
    void startNote(int midiNoteNumber, float velocity, juce::SynthesiserSound*, int) override
    {
        currentMidiNote = midiNoteNumber;
        currentVelocity = velocity;
        
        // Set oscillator frequency
        auto freq = juce::MidiMessage::getMidiNoteInHertz(midiNoteNumber);
        oscillator.setFrequency(freq);
        
        // Trigger envelope
        envelope.noteOn();
        
        isActive = true;
    }
    
    void stopNote(float velocity, bool allowTailOff) override
    {
        if (allowTailOff)
            envelope.noteOff();
        else
        {
            clearCurrentNote();
            envelope.reset();
            isActive = false;
        }
    }
    
    void pitchWheelMoved(int newPitchWheelValue) override
    {
        // Apply pitch bend (±2 semitones)
        auto bend = (newPitchWheelValue - 8192) / 8192.0f * 2.0f;  // ±2 semitones
        auto freq = juce::MidiMessage::getMidiNoteInHertz(currentMidiNote + bend);
        oscillator.setFrequency(freq);
    }
    
    void controllerMoved(int controllerNumber, int newControllerValue) override
    {
        auto normalizedValue = newControllerValue / 127.0f;
        
        if (controllerNumber == 74)  // Brightness/Filter Cutoff
            filter.setCutoff(500.0f + normalizedValue * 10000.0f);
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer, int startSample, int numSamples) override
    {
        if (!isActive)
            return;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Generate oscillator sample
            float oscSample = oscillator.processSample();
            
            // Apply envelope
            float envValue = envelope.getNextValue();
            
            // Apply filter
            float filtered = filter.processSample(oscSample);
            
            // Apply velocity sensitivity
            float output = filtered * envValue * currentVelocity;
            
            // Write to output buffer (stereo)
            for (int channel = 0; channel < outputBuffer.getNumChannels(); ++channel)
                outputBuffer.addSample(channel, startSample + sample, output);
            
            // Check if voice finished
            if (!envelope.isActive())
            {
                clearCurrentNote();
                isActive = false;
                break;
            }
        }
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        oscillator.prepare(sampleRate);
        filter.prepare(sampleRate);
        envelope.prepare(sampleRate);
    }
    
private:
    Oscillator oscillator;
    BiquadFilter filter;
    ADSREnvelope envelope;
    
    int currentMidiNote = 0;
    float currentVelocity = 0.0f;
    bool isActive = false;
};

class SynthSound : public juce::SynthesiserSound
{
public:
    bool appliesToNote(int) override { return true; }
    bool appliesToChannel(int) override { return true; }
};
