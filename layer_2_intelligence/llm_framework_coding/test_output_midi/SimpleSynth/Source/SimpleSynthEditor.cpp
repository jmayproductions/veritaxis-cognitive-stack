/*
  ==============================================================================

    SimpleSynthEditor.cpp
    Created: 2026-01-10
    Author:  VST Agent

  ==============================================================================
*/

#include "SimpleSynthProcessor.h"
#include "SimpleSynthEditor.h"

//==============================================================================
SimpleSynthEditor::SimpleSynthEditor (SimpleSynthProcessor& p)
    : AudioProcessorEditor (&p), audioProcessor (p)
{
    setSize (400, 300);
}

SimpleSynthEditor::~SimpleSynthEditor()
{
}

//==============================================================================
void SimpleSynthEditor::paint (juce::Graphics& g)
{
    g.fillAll (getLookAndFeel().findColour (juce::ResizableWindow::backgroundColourId));

    g.setColour (juce::Colours::white);
    g.setFont (15.0f);
    g.drawFittedText ("SimpleSynth", getLocalBounds(), juce::Justification::centred, 1);
}

void SimpleSynthEditor::resized()
{
    // Layout components here
}
