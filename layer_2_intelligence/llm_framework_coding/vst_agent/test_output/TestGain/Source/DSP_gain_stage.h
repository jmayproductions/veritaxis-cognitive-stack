// DSP Implementation: gain_stage
#pragma once
#include <JuceHeader.h>


class GainStage
{
public:
    void prepare(double sampleRate)
    {
        gainSmoothed.reset(sampleRate, 0.05); // 50ms ramp
    }
    
    void setGain(float newGain)
    {
        gainSmoothed.setTargetValue(newGain);
    }
    
    float processSample(float input)
    {
        return input * gainSmoothed.getNextValue();
    }
    
private:
    juce::LinearSmoothedValue<float> gainSmoothed;
};
