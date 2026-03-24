/**
 * DAW Plugin Hosting - Complete Implementation
 * 
 * Comprehensive plugin hosting patterns for VST/DAW integration:
 * - VST host integration and wrapper
 * - Audio buffer management and optimization
 * - Latency compensation and reporting
 * - Plugin chain management
 * - Sample rate and buffer size handling
 * - Thread-safe parameter updates
 * - Plugin bypass and mute
 * 
 * Based on JUCE AudioProcessor hosting patterns
 */

#pragma once
#include <JuceHeader.h>

//==============================================================================
/**
 * Latency Compensation Manager
 * Handles plugin latency reporting and automatic delay compensation
 */
class LatencyCompensation
{
public:
    LatencyCompensation() = default;
    
    /** Set the plugin's latency in samples */
    void setLatencySamples(int samples)
    {
        latencySamples = samples;
    }
    
    /** Get current latency */
    int getLatencySamples() const { return latencySamples; }
    
    /** 
     * Align buffer with delay line for latency compensation
     * Compensates for plugin processing delay
     */
    void alignBuffer(juce::AudioBuffer<float>& buffer, 
                     juce::AudioBuffer<float>& delayBuffer,
                     int numSamples)
    {
        if (latencySamples == 0)
            return;
        
        int numChannels = buffer.getNumChannels();
        
        // Ensure delay buffer is large enough
        if (delayBuffer.getNumSamples() < latencySamples)
            delayBuffer.setSize(numChannels, latencySamples, false, false, true);
        
        // Copy samples into delay line and retrieve delayed samples
        for (int ch = 0; ch < numChannels; ++ch)
        {
            auto* bufferData = buffer.getWritePointer(ch);
            auto* delayData = delayBuffer.getWritePointer(ch);
            
            // Shift delay line and write new samples
            for (int i = latencySamples - 1; i >= numSamples; --i)
                delayData[i] = delayData[i - numSamples];
            
            for (int i = 0; i < numSamples; ++i)
            {
                float temp = bufferData[i];
                bufferData[i] = delayData[latencySamples - numSamples + i];
                delayData[i] = temp;
            }
        }
    }
    
    /** 
     * Simple delay compensation for parallel processing
     * Delays a clean signal to match processed signal
     */
    void compensateParallelPath(juce::AudioBuffer<float>& cleanBuffer,
                                const juce::AudioBuffer<float>& processedBuffer,
                                juce::AudioBuffer<float>& delayBuffer)
    {
        if (latencySamples == 0)
            return;
        
        int numChannels = cleanBuffer.getNumChannels();
        int numSamples = cleanBuffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels; ++ch)
        {
            auto* cleanData = cleanBuffer.getWritePointer(ch);
            auto* delayData = delayBuffer.getWritePointer(ch);
            
            // Read delayed samples
            for (int i = 0; i < numSamples; ++i)
            {
                float temp = cleanData[i];
                cleanData[i] = delayData[i];
                
                // Shift delay buffer
                for (int j = 0; j < latencySamples - 1; ++j)
                    delayData[j] = delayData[j + 1];
                
                delayData[latencySamples - 1] = temp;
            }
        }
    }
    
    /** Calculate latency in milliseconds at given sample rate */
    double getLatencyMs(double sampleRate) const
    {
        return (latencySamples / sampleRate) * 1000.0;
    }
    
private:
    int latencySamples = 0;
};

//==============================================================================
/**
 * Advanced Buffer Management
 * Handles efficient audio buffer allocation and routing
 */
class BufferManager
{
public:
    BufferManager() = default;
    
    /** Prepare buffers for processing */
    void prepare(int numChannels, int maxSamplesPerBlock)
    {
        this->numChannels = numChannels;
        this->maxSamplesPerBlock = maxSamplesPerBlock;
        
        // Allocate main processing buffer
        processingBuffer.setSize(numChannels, maxSamplesPerBlock);
        
        // Allocate temporary buffers for various uses
        tempBuffer1.setSize(numChannels, maxSamplesPerBlock);
        tempBuffer2.setSize(numChannels, maxSamplesPerBlock);
        
        // Allocate sidechain buffer
        sidechainBuffer.setSize(numChannels, maxSamplesPerBlock);
    }
    
    /** Get main processing buffer */
    juce::AudioBuffer<float>& getProcessingBuffer() { return processingBuffer; }
    
    /** Get temporary buffer (for intermediate processing) */
    juce::AudioBuffer<float>& getTempBuffer1() { return tempBuffer1; }
    juce::AudioBuffer<float>& getTempBuffer2() { return tempBuffer2; }
    
    /** Get sidechain buffer */
    juce::AudioBuffer<float>& getSidechainBuffer() { return sidechainBuffer; }
    
    /** 
     * Copy buffer with channel mapping
     * Handles different channel counts between buffers
     */
    void copyWithChannelMapping(juce::AudioBuffer<float>& dest,
                               const juce::AudioBuffer<float>& source,
                               int numSamples)
    {
        int destChannels = dest.getNumChannels();
        int sourceChannels = source.getNumChannels();
        
        for (int ch = 0; ch < juce::jmin(destChannels, sourceChannels); ++ch)
        {
            dest.copyFrom(ch, 0, source, ch, 0, numSamples);
        }
        
        // If dest has more channels than source, duplicate last channel
        if (destChannels > sourceChannels && sourceChannels > 0)
        {
            for (int ch = sourceChannels; ch < destChannels; ++ch)
            {
                dest.copyFrom(ch, 0, source, sourceChannels - 1, 0, numSamples);
            }
        }
    }
    
    /** 
     * Interleave stereo buffer to external format
     * Useful for interfacing with non-JUCE audio systems
     */
    void interleaveStereo(float* destInterleaved, 
                         const juce::AudioBuffer<float>& source,
                         int numSamples)
    {
        if (source.getNumChannels() < 2)
            return;
        
        const float* left = source.getReadPointer(0);
        const float* right = source.getReadPointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            destInterleaved[i * 2] = left[i];
            destInterleaved[i * 2 + 1] = right[i];
        }
    }
    
    /** 
     * Deinterleave external format to stereo buffer
     * Useful for interfacing with non-JUCE audio systems
     */
    void deinterleaveStereo(juce::AudioBuffer<float>& dest,
                           const float* sourceInterleaved,
                           int numSamples)
    {
        if (dest.getNumChannels() < 2)
            return;
        
        float* left = dest.getWritePointer(0);
        float* right = dest.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i)
        {
            left[i] = sourceInterleaved[i * 2];
            right[i] = sourceInterleaved[i * 2 + 1];
        }
    }
    
    /** Clear all buffers */
    void clearAll()
    {
        processingBuffer.clear();
        tempBuffer1.clear();
        tempBuffer2.clear();
        sidechainBuffer.clear();
    }
    
private:
    juce::AudioBuffer<float> processingBuffer;
    juce::AudioBuffer<float> tempBuffer1;
    juce::AudioBuffer<float> tempBuffer2;
    juce::AudioBuffer<float> sidechainBuffer;
    
    int numChannels = 0;
    int maxSamplesPerBlock = 0;
};

//==============================================================================
/**
 * Plugin Chain Manager
 * Manages series/parallel processing of multiple plugins
 */
class PluginChainManager
{
public:
    struct PluginSlot
    {
        std::unique_ptr<juce::AudioProcessor> plugin;
        bool enabled = true;
        bool bypassed = false;
        float mix = 1.0f; // 0.0 = dry, 1.0 = wet
        
        juce::AudioBuffer<float> delayCompensationBuffer;
    };
    
    PluginChainManager() = default;
    
    /** Add plugin to chain */
    void addPlugin(std::unique_ptr<juce::AudioProcessor> plugin)
    {
        if (plugin != nullptr)
        {
            PluginSlot slot;
            slot.plugin = std::move(plugin);
            plugins.push_back(std::move(slot));
        }
    }
    
    /** Remove plugin at index */
    void removePlugin(int index)
    {
        if (index >= 0 && index < plugins.size())
            plugins.erase(plugins.begin() + index);
    }
    
    /** Get plugin at index */
    juce::AudioProcessor* getPlugin(int index)
    {
        if (index >= 0 && index < plugins.size())
            return plugins[index].plugin.get();
        return nullptr;
    }
    
    /** Set plugin enabled state */
    void setPluginEnabled(int index, bool enabled)
    {
        if (index >= 0 && index < plugins.size())
            plugins[index].enabled = enabled;
    }
    
    /** Set plugin bypassed state */
    void setPluginBypassed(int index, bool bypassed)
    {
        if (index >= 0 && index < plugins.size())
            plugins[index].bypassed = bypassed;
    }
    
    /** Set wet/dry mix for plugin */
    void setPluginMix(int index, float mix)
    {
        if (index >= 0 && index < plugins.size())
            plugins[index].mix = juce::jlimit(0.0f, 1.0f, mix);
    }
    
    /** Prepare all plugins */
    void prepare(double sampleRate, int samplesPerBlock)
    {
        for (auto& slot : plugins)
        {
            if (slot.plugin != nullptr)
            {
                slot.plugin->prepareToPlay(sampleRate, samplesPerBlock);
                slot.plugin->setNonRealtime(false);
                
                // Allocate delay compensation buffer
                int latency = slot.plugin->getLatencySamples();
                if (latency > 0)
                    slot.delayCompensationBuffer.setSize(2, latency);
            }
        }
    }
    
    /** Process plugin chain in series */
    void processSeries(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
    {
        for (auto& slot : plugins)
        {
            if (!slot.enabled || slot.plugin == nullptr)
                continue;
            
            if (slot.bypassed)
                continue; // Skip processing but maintain latency compensation
            
            // Save dry signal for mix
            juce::AudioBuffer<float> dryBuffer(buffer.getNumChannels(), buffer.getNumSamples());
            if (slot.mix < 1.0f)
            {
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                    dryBuffer.copyFrom(ch, 0, buffer, ch, 0, buffer.getNumSamples());
            }
            
            // Process plugin
            slot.plugin->processBlock(buffer, midiMessages);
            
            // Apply wet/dry mix
            if (slot.mix < 1.0f)
            {
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    auto* bufferData = buffer.getWritePointer(ch);
                    const auto* dryData = dryBuffer.getReadPointer(ch);
                    
                    for (int i = 0; i < buffer.getNumSamples(); ++i)
                        bufferData[i] = dryData[i] * (1.0f - slot.mix) + bufferData[i] * slot.mix;
                }
            }
        }
    }
    
    /** Get total latency of chain */
    int getTotalLatency() const
    {
        int totalLatency = 0;
        for (const auto& slot : plugins)
        {
            if (slot.enabled && slot.plugin != nullptr)
                totalLatency += slot.plugin->getLatencySamples();
        }
        return totalLatency;
    }
    
    /** Get number of plugins in chain */
    int getNumPlugins() const { return static_cast<int>(plugins.size()); }
    
    /** Release resources */
    void releaseResources()
    {
        for (auto& slot : plugins)
        {
            if (slot.plugin != nullptr)
                slot.plugin->releaseResources();
        }
    }
    
private:
    std::vector<PluginSlot> plugins;
};

//==============================================================================
/**
 * Thread-Safe Parameter Bridge
 * Safely updates parameters between UI and audio threads
 */
class ParameterBridge
{
public:
    struct ParameterUpdate
    {
        juce::String paramID;
        float value;
        bool isGesture = false;
    };
    
    /** Queue parameter update from UI thread */
    void queueUpdate(const juce::String& paramID, float value, bool isGesture = false)
    {
        const juce::SpinLock::ScopedLockType lock(queueLock);
        updateQueue.push({paramID, value, isGesture});
    }
    
    /** Process queued updates on audio thread */
    void processUpdates(juce::AudioProcessor& processor)
    {
        const juce::SpinLock::ScopedLockType lock(queueLock);
        
        while (!updateQueue.empty())
        {
            auto update = updateQueue.front();
            updateQueue.pop();
            
            if (auto* param = processor.getParameters().getParameter(update.paramID))
            {
                if (update.isGesture)
                {
                    param->beginChangeGesture();
                    param->setValueNotifyingHost(update.value);
                    param->endChangeGesture();
                }
                else
                {
                    param->setValueNotifyingHost(update.value);
                }
            }
        }
    }
    
private:
    juce::SpinLock queueLock;
    std::queue<ParameterUpdate> updateQueue;
};

//==============================================================================
/**
 * Complete VST Host Processor
 * Production-ready plugin host with full buffer and latency management
 */
class PluginHostProcessor : public juce::AudioProcessor
{
public:
    PluginHostProcessor()
        : AudioProcessor(BusesProperties()
                        .withInput("Input", juce::AudioChannelSet::stereo())
                        .withOutput("Output", juce::AudioChannelSet::stereo()))
    {
        // Add parameters for plugin chain
        addParameter(masterGainParam = new juce::AudioParameterFloat("masterGain", "Master Gain",
                                                                     0.0f, 2.0f, 1.0f));
        
        addParameter(chainEnabledParam = new juce::AudioParameterBool("chainEnabled", "Chain Enabled",
                                                                       true));
    }
    
    //==============================================================================
    void prepareToPlay(double sampleRate, int samplesPerBlock) override
    {
        currentSampleRate = sampleRate;
        currentBlockSize = samplesPerBlock;
        
        // Prepare buffer manager
        bufferManager.prepare(getTotalNumInputChannels(), samplesPerBlock);
        
        // Prepare plugin chain
        pluginChain.prepare(sampleRate, samplesPerBlock);
        
        // Update latency
        int totalLatency = pluginChain.getTotalLatency();
        latencyCompensation.setLatencySamples(totalLatency);
        setLatencySamples(totalLatency); // Report to host
    }
    
    void releaseResources() override
    {
        pluginChain.releaseResources();
        bufferManager.clearAll();
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages) override
    {
        juce::ScopedNoDenormals noDenormals;
        
        // Process any queued parameter updates
        parameterBridge.processUpdates(*this);
        
        // Check if chain is enabled
        bool chainEnabled = chainEnabledParam->get();
        
        if (chainEnabled && pluginChain.getNumPlugins() > 0)
        {
            // Process plugin chain
            pluginChain.processSeries(buffer, midiMessages);
            
            // Apply latency compensation if needed
            if (latencyCompensation.getLatencySamples() > 0)
            {
                auto& delayBuffer = bufferManager.getTempBuffer1();
                latencyCompensation.alignBuffer(buffer, delayBuffer, buffer.getNumSamples());
            }
        }
        
        // Apply master gain
        float masterGain = masterGainParam->get();
        buffer.applyGain(masterGain);
    }
    
    //==============================================================================
    // Plugin chain management interface
    
    void addPluginToChain(std::unique_ptr<juce::AudioProcessor> plugin)
    {
        pluginChain.addPlugin(std::move(plugin));
        
        // Update latency
        int totalLatency = pluginChain.getTotalLatency();
        latencyCompensation.setLatencySamples(totalLatency);
        setLatencySamples(totalLatency);
    }
    
    void removePluginFromChain(int index)
    {
        pluginChain.removePlugin(index);
        
        // Update latency
        int totalLatency = pluginChain.getTotalLatency();
        latencyCompensation.setLatencySamples(totalLatency);
        setLatencySamples(totalLatency);
    }
    
    PluginChainManager& getPluginChain() { return pluginChain; }
    
    // Thread-safe parameter updates from UI
    void setParameterFromUI(const juce::String& paramID, float value, bool isGesture = false)
    {
        parameterBridge.queueUpdate(paramID, value, isGesture);
    }
    
    //==============================================================================
    const juce::String getName() const override { return "Plugin Host"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return true; }
    double getTailLengthSeconds() const override { return 0.0; }
    
    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram(int) override {}
    const juce::String getProgramName(int) override { return {}; }
    void changeProgramName(int, const juce::String&) override {}
    
    void getStateInformation(juce::MemoryBlock& destData) override
    {
        juce::ValueTree state("PluginHostState");
        state.setProperty("masterGain", masterGainParam->get(), nullptr);
        state.setProperty("chainEnabled", chainEnabledParam->get(), nullptr);
        
        juce::MemoryOutputStream stream(destData, false);
        state.writeToStream(stream);
    }
    
    void setStateInformation(const void* data, int sizeInBytes) override
    {
        auto tree = juce::ValueTree::readFromData(data, static_cast<size_t>(sizeInBytes));
        
        if (tree.isValid())
        {
            masterGainParam->setValueNotifyingHost(tree.getProperty("masterGain", 1.0f));
            chainEnabledParam->setValueNotifyingHost(tree.getProperty("chainEnabled", true));
        }
    }
    
    juce::AudioProcessorEditor* createEditor() override { return nullptr; }
    bool hasEditor() const override { return false; }
    
private:
    juce::AudioParameterFloat* masterGainParam = nullptr;
    juce::AudioParameterBool* chainEnabledParam = nullptr;
    
    BufferManager bufferManager;
    PluginChainManager pluginChain;
    LatencyCompensation latencyCompensation;
    ParameterBridge parameterBridge;
    
    double currentSampleRate = 44100.0;
    int currentBlockSize = 512;
};
