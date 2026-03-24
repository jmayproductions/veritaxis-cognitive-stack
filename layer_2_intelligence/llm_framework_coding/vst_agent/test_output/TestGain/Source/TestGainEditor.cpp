/*
  ==============================================================================

    TestGainEditor.cpp
    Created: 2026-01-10
    Author:  VST Agent

  ==============================================================================
*/

#include "TestGainProcessor.h"
#include "TestGainEditor.h"

//==============================================================================
TestGainEditor::TestGainEditor (TestGainProcessor& p)
    : AudioProcessorEditor (&p), audioProcessor (p)
{
    setSize (400, 300);
}

TestGainEditor::~TestGainEditor()
{
}

//==============================================================================
void TestGainEditor::paint (juce::Graphics& g)
{
    g.fillAll (getLookAndFeel().findColour (juce::ResizableWindow::backgroundColourId));

    g.setColour (juce::Colours::white);
    g.setFont (15.0f);
    g.drawFittedText ("TestGain", getLocalBounds(), juce::Justification::centred, 1);
}

void TestGainEditor::resized()
{
    // Layout components here
}
