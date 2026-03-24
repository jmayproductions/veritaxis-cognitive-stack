/*
  ==============================================================================

    SimpleSynthProcessor.cpp
    Created: 2026-01-10
    Author:  VST Agent

  ==============================================================================
*/

#include "SimpleSynthProcessor.h"
#include "SimpleSynthEditor.h"

//==============================================================================
SimpleSynthProcessor::SimpleSynthProcessor()
     : AudioProcessor (BusesProperties()
                     #if ! JucePlugin_IsMidiEffect
                      #if ! JucePlugin_IsSynth
                       .withInput  ("Input",  juce::AudioChannelSet::stereo(), true)
                      #endif
                       .withOutput ("Output", juce::AudioChannelSet::stereo(), true)
                     #endif
                       ),
       parameters (*this, nullptr, juce::Identifier("simplesynth"),
                   createParameterLayout())
{
    // Enable denormal protection
    juce::FloatVectorOperations::disableDenormalisedNumberSupport();
}

SimpleSynthProcessor::~SimpleSynthProcessor()
{
}

//==============================================================================
juce::AudioProcessorValueTreeState::ParameterLayout SimpleSynthProcessor::createParameterLayout()
{
    juce::AudioProcessorValueTreeState::ParameterLayout layout;

    layout.add(std::make_unique<juce::AudioParameterFloat>("attack", "attack", 0.0f, 1.0f, 0.01));
    layout.add(std::make_unique<juce::AudioParameterFloat>("decay", "decay", 0.0f, 1.0f, 0.1));
    layout.add(std::make_unique<juce::AudioParameterFloat>("sustain", "sustain", 0.0f, 1.0f, 0.7));
    layout.add(std::make_unique<juce::AudioParameterFloat>("release", "release", 0.0f, 1.0f, 0.5));
    layout.add(std::make_unique<juce::AudioParameterFloat>("cutoff", "cutoff", 0.0f, 1.0f, 1000.0));
    layout.add(std::make_unique<juce::AudioParameterFloat>("resonance", "resonance", 0.0f, 1.0f, 1.0));
    // Example:
    // layout.add (std::make_unique<juce::AudioParameterFloat> (
    //     "gain",
    //     "Gain",
    //     juce::NormalisableRange<float> (0.0f, 1.0f),
    //     0.5f));

    return layout;
}

//==============================================================================
const juce::String SimpleSynthProcessor::getName() const
{
    return JucePlugin_Name;
}

bool SimpleSynthProcessor::acceptsMidi() const
{
   #if JucePlugin_WantsMidiInput
    return true;
   #else
    return false;
   #endif
}

bool SimpleSynthProcessor::producesMidi() const
{
   #if JucePlugin_ProducesMidiOutput
    return true;
   #else
    return false;
   #endif
}

bool SimpleSynthProcessor::isMidiEffect() const
{
   #if JucePlugin_IsMidiEffect
    return true;
   #else
    return false;
   #endif
}

double SimpleSynthProcessor::getTailLengthSeconds() const
{
    return 0.0;
}

int SimpleSynthProcessor::getNumPrograms()
{
    return 1;
}

int SimpleSynthProcessor::getCurrentProgram()
{
    return 0;
}

void SimpleSynthProcessor::setCurrentProgram (int index)
{
}

const juce::String SimpleSynthProcessor::getProgramName (int index)
{
    return {};
}

void SimpleSynthProcessor::changeProgramName (int index, const juce::String& newName)
{
}

//==============================================================================
void SimpleSynthProcessor::prepareToPlay (double sampleRate, int samplesPerBlock)
{
    // Initialize DSP here
    // - Reset state
    // - Allocate buffers
    // - Configure sample rate dependent parameters
}

void SimpleSynthProcessor::releaseResources()
{
    // Release any pre-allocated resources
}

#ifndef JucePlugin_PreferredChannelConfigurations
bool SimpleSynthProcessor::isBusesLayoutSupported (const BusesLayout& layouts) const
{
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
}
#endif

void SimpleSynthProcessor::processBlock (juce::AudioBuffer<float>& buffer,
                                            juce::MidiBuffer& midiMessages)
{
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
    {
        auto* channelData = buffer.getWritePointer (channel);

        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
    juce::ScopedNoDenormals noDenormals;
    auto totalNumInputChannels  = getTotalNumInputChannels();
    auto totalNumOutputChannels = getTotalNumOutputChannels();

    for (auto i = totalNumInputChannels; i < totalNumOutputChannels; ++i)
        buffer.clear (i, 0, buffer.getNumSamples());

    // Process audio here

        }
    }
}

//==============================================================================
bool SimpleSynthProcessor::hasEditor() const
{
    return true;
}

juce::AudioProcessorEditor* SimpleSynthProcessor::createEditor()
{
    return new SimpleSynthEditor (*this);
}

//==============================================================================
void SimpleSynthProcessor::getStateInformation (juce::MemoryBlock& destData)
{
    auto state = parameters.copyState();
    std::unique_ptr<juce::XmlElement> xml (state.createXml());
    copyXmlToBinary (*xml, destData);
}

void SimpleSynthProcessor::setStateInformation (const void* data, int sizeInBytes)
{
    std::unique_ptr<juce::XmlElement> xmlState (getXmlFromBinary (data, sizeInBytes));

    if (xmlState.get() != nullptr)
        if (xmlState->hasTagName (parameters.state.getType()))
            parameters.replaceState (juce::ValueTree::fromXml (*xmlState));
}

//==============================================================================
// Plugin instantiation
juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{
    return new SimpleSynthProcessor();
}
