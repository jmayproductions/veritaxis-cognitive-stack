"""JUCE Plugin Templates - Production-ready scaffolding."""

BASIC_PROCESSOR_HEADER = '''/*
  ==============================================================================

    {plugin_name}Processor.h
    Created: {date}
    Author:  VST Agent

  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>

//==============================================================================
/**
*/
class {plugin_name}Processor : public juce::AudioProcessor
{{
public:
    //==============================================================================
    {plugin_name}Processor();
    ~{plugin_name}Processor() override;

    //==============================================================================
    void prepareToPlay (double sampleRate, int samplesPerBlock) override;
    void releaseResources() override;

   #ifndef JucePlugin_PreferredChannelConfigurations
    bool isBusesLayoutSupported (const BusesLayout& layouts) const override;
   #endif

    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;

    //==============================================================================
    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override;

    //==============================================================================
    const juce::String getName() const override;

    bool acceptsMidi() const override;
    bool producesMidi() const override;
    bool isMidiEffect() const override;
    double getTailLengthSeconds() const override;

    //==============================================================================
    int getNumPrograms() override;
    int getCurrentProgram() override;
    void setCurrentProgram (int index) override;
    const juce::String getProgramName (int index) override;
    void changeProgramName (int index, const juce::String& newName) override;

    //==============================================================================
    void getStateInformation (juce::MemoryBlock& destData) override;
    void setStateInformation (const void* data, int sizeInBytes) override;

    //==============================================================================
    // Parameter access (thread-safe)
    juce::AudioProcessorValueTreeState& getValueTreeState() {{ return parameters; }}

private:
    //==============================================================================
    // Parameter tree
    juce::AudioProcessorValueTreeState parameters;

    // Parameter layout
    static juce::AudioProcessorValueTreeState::ParameterLayout createParameterLayout();

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR ({plugin_name}Processor)
}};
'''

BASIC_PROCESSOR_CPP = '''/*
  ==============================================================================

    {plugin_name}Processor.cpp
    Created: {date}
    Author:  VST Agent

  ==============================================================================
*/

#include "{plugin_name}Processor.h"
#include "{plugin_name}Editor.h"

//==============================================================================
{plugin_name}Processor::{plugin_name}Processor()
     : AudioProcessor (BusesProperties()
                     #if ! JucePlugin_IsMidiEffect
                      #if ! JucePlugin_IsSynth
                       .withInput  ("Input",  juce::AudioChannelSet::stereo(), true)
                      #endif
                       .withOutput ("Output", juce::AudioChannelSet::stereo(), true)
                     #endif
                       ),
       parameters (*this, nullptr, juce::Identifier("{plugin_id}"),
                   createParameterLayout())
{{
    // Enable denormal protection
    juce::FloatVectorOperations::disableDenormalisedNumberSupport();
}}

{plugin_name}Processor::~{plugin_name}Processor()
{{
}}

//==============================================================================
juce::AudioProcessorValueTreeState::ParameterLayout {plugin_name}Processor::createParameterLayout()
{{
    juce::AudioProcessorValueTreeState::ParameterLayout layout;

    // Add parameters here
    // Example:
    // layout.add (std::make_unique<juce::AudioParameterFloat> (
    //     "gain",
    //     "Gain",
    //     juce::NormalisableRange<float> (0.0f, 1.0f),
    //     0.5f));

    return layout;
}}

//==============================================================================
const juce::String {plugin_name}Processor::getName() const
{{
    return JucePlugin_Name;
}}

bool {plugin_name}Processor::acceptsMidi() const
{{
   #if JucePlugin_WantsMidiInput
    return true;
   #else
    return false;
   #endif
}}

bool {plugin_name}Processor::producesMidi() const
{{
   #if JucePlugin_ProducesMidiOutput
    return true;
   #else
    return false;
   #endif
}}

bool {plugin_name}Processor::isMidiEffect() const
{{
   #if JucePlugin_IsMidiEffect
    return true;
   #else
    return false;
   #endif
}}

double {plugin_name}Processor::getTailLengthSeconds() const
{{
    return 0.0;
}}

int {plugin_name}Processor::getNumPrograms()
{{
    return 1;
}}

int {plugin_name}Processor::getCurrentProgram()
{{
    return 0;
}}

void {plugin_name}Processor::setCurrentProgram (int index)
{{
}}

const juce::String {plugin_name}Processor::getProgramName (int index)
{{
    return {{}};
}}

void {plugin_name}Processor::changeProgramName (int index, const juce::String& newName)
{{
}}

//==============================================================================
void {plugin_name}Processor::prepareToPlay (double sampleRate, int samplesPerBlock)
{{
    // Initialize DSP here
    // - Reset state
    // - Allocate buffers
    // - Configure sample rate dependent parameters
}}

void {plugin_name}Processor::releaseResources()
{{
    // Release any pre-allocated resources
}}

#ifndef JucePlugin_PreferredChannelConfigurations
bool {plugin_name}Processor::isBusesLayoutSupported (const BusesLayout& layouts) const
{{
  #if JucePlugin_IsMidiEffect
    juce::ignoreUnused (layouts);
    return true;
  #else
    if (layouts.getMainOutputChannelSet() != juce::AudioChannelSet::mono()
     && layouts.getMainOutputChannelSet() != juce::AudioChannelSet::stereo())
        return false;

   #if ! JucePlugin_IsSynth
    if (layouts.getMainOutputChannelSet() != layouts.getMainInputChannelSet())
        return false;
   #endif

    return true;
  #endif
}}
#endif

void {plugin_name}Processor::processBlock (juce::AudioBuffer<float>& buffer,
                                            juce::MidiBuffer& midiMessages)
{{
    juce::ScopedNoDenormals noDenormals;
    auto totalNumInputChannels  = getTotalNumInputChannels();
    auto totalNumOutputChannels = getTotalNumOutputChannels();

    // Clear any output channels that didn't contain input data
    for (auto i = totalNumInputChannels; i < totalNumOutputChannels; ++i)
        buffer.clear (i, 0, buffer.getNumSamples());

    // Real-time audio processing here
    // - No allocations
    // - No locks
    // - No I/O
    // - Sample-accurate parameter updates

    for (int channel = 0; channel < totalNumInputChannels; ++channel)
    {{
        auto* channelData = buffer.getWritePointer (channel);

        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {{
            // Process sample
            // channelData[sample] = processSample (channelData[sample]);
        }}
    }}
}}

//==============================================================================
bool {plugin_name}Processor::hasEditor() const
{{
    return true;
}}

juce::AudioProcessorEditor* {plugin_name}Processor::createEditor()
{{
    return new {plugin_name}Editor (*this);
}}

//==============================================================================
void {plugin_name}Processor::getStateInformation (juce::MemoryBlock& destData)
{{
    auto state = parameters.copyState();
    std::unique_ptr<juce::XmlElement> xml (state.createXml());
    copyXmlToBinary (*xml, destData);
}}

void {plugin_name}Processor::setStateInformation (const void* data, int sizeInBytes)
{{
    std::unique_ptr<juce::XmlElement> xmlState (getXmlFromBinary (data, sizeInBytes));

    if (xmlState.get() != nullptr)
        if (xmlState->hasTagName (parameters.state.getType()))
            parameters.replaceState (juce::ValueTree::fromXml (*xmlState));
}}

//==============================================================================
// Plugin instantiation
juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{{
    return new {plugin_name}Processor();
}}
'''

BASIC_EDITOR_HEADER = '''/*
  ==============================================================================

    {plugin_name}Editor.h
    Created: {date}
    Author:  VST Agent

  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include "{plugin_name}Processor.h"

//==============================================================================
/**
*/
class {plugin_name}Editor : public juce::AudioProcessorEditor
{{
public:
    {plugin_name}Editor ({plugin_name}Processor&);
    ~{plugin_name}Editor() override;

    //==============================================================================
    void paint (juce::Graphics&) override;
    void resized() override;

private:
    {plugin_name}Processor& audioProcessor;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR ({plugin_name}Editor)
}};
'''

BASIC_EDITOR_CPP = '''/*
  ==============================================================================

    {plugin_name}Editor.cpp
    Created: {date}
    Author:  VST Agent

  ==============================================================================
*/

#include "{plugin_name}Processor.h"
#include "{plugin_name}Editor.h"

//==============================================================================
{plugin_name}Editor::{plugin_name}Editor ({plugin_name}Processor& p)
    : AudioProcessorEditor (&p), audioProcessor (p)
{{
    setSize (400, 300);
}}

{plugin_name}Editor::~{plugin_name}Editor()
{{
}}

//==============================================================================
void {plugin_name}Editor::paint (juce::Graphics& g)
{{
    g.fillAll (getLookAndFeel().findColour (juce::ResizableWindow::backgroundColourId));

    g.setColour (juce::Colours::white);
    g.setFont (15.0f);
    g.drawFittedText ("{plugin_name}", getLocalBounds(), juce::Justification::centred, 1);
}}

void {plugin_name}Editor::resized()
{{
    // Layout components here
}}
'''
