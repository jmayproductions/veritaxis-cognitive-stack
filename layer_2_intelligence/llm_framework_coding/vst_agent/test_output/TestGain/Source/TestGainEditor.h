/*
  ==============================================================================

    TestGainEditor.h
    Created: 2026-01-10
    Author:  VST Agent

  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include "TestGainProcessor.h"

//==============================================================================
/**
*/
class TestGainEditor : public juce::AudioProcessorEditor
{
public:
    TestGainEditor (TestGainProcessor&);
    ~TestGainEditor() override;

    //==============================================================================
    void paint (juce::Graphics&) override;
    void resized() override;

private:
    TestGainProcessor& audioProcessor;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (TestGainEditor)
};
