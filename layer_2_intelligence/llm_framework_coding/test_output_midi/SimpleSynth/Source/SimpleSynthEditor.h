/*
  ==============================================================================

    SimpleSynthEditor.h
    Created: 2026-01-10
    Author:  VST Agent

  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include "SimpleSynthProcessor.h"

//==============================================================================
/**
*/
class SimpleSynthEditor : public juce::AudioProcessorEditor
{
public:
    SimpleSynthEditor (SimpleSynthProcessor&);
    ~SimpleSynthEditor() override;

    //==============================================================================
    void paint (juce::Graphics&) override;
    void resized() override;

private:
    SimpleSynthProcessor& audioProcessor;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (SimpleSynthEditor)
};
