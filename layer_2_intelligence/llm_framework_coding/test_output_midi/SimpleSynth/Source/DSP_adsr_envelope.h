// DSP Implementation: adsr_envelope
#pragma once
#include <JuceHeader.h>


class ADSREnvelope
{
public:
    enum class State { Idle, Attack, Decay, Sustain, Release };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void reset()
    {
        currentLevel = 0.0f;
        state = State::Idle;
    }
    
    void noteOn()
    {
        state = State::Attack;
    }
    
    void noteOff()
    {
        if (state != State::Idle)
            state = State::Release;
    }
    
    void setParameters(float attackTime, float decayTime, float sustainLevel, float releaseTime)
    {
        // Convert times to increment per sample
        attackRate = 1.0f / (attackTime * sampleRate + 1.0f);
        decayRate = (1.0f - sustainLevel) / (decayTime * sampleRate + 1.0f);
        releaseRate = sustainLevel / (releaseTime * sampleRate + 1.0f);
        this->sustainLevel = sustainLevel;
    }
    
    float getNextValue()
    {
        switch (state)
        {
            case State::Idle:
                return 0.0f;
                
            case State::Attack:
                currentLevel += attackRate;
                if (currentLevel >= 1.0f)
                {
                    currentLevel = 1.0f;
                    state = State::Decay;
                }
                break;
                
            case State::Decay:
                currentLevel -= decayRate;
                if (currentLevel <= sustainLevel)
                {
                    currentLevel = sustainLevel;
                    state = State::Sustain;
                }
                break;
                
            case State::Sustain:
                currentLevel = sustainLevel;
                break;
                
            case State::Release:
                currentLevel -= releaseRate;
                if (currentLevel <= 0.0f)
                {
                    currentLevel = 0.0f;
                    state = State::Idle;
                }
                break;
        }
        
        return currentLevel;
    }
    
    bool isActive() const { return state != State::Idle; }
    
private:
    float sampleRate = 44100.0f;
    float currentLevel = 0.0f;
    State state = State::Idle;
    
    float attackRate = 0.01f;
    float decayRate = 0.001f;
    float sustainLevel = 0.7f;
    float releaseRate = 0.001f;
};
