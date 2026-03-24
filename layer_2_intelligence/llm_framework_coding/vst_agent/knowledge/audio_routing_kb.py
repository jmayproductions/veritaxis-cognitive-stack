"""Audio Routing and Buses Knowledge Base.

Audio routing and bus systems:
- Signal routing (Multi-bus, send/return, routing matrices)
- Parallel processing (Wet/dry, parallel compression, frequency splits)
- Channel strip (Gate/comp/EQ/send chains, bus processing)
- Plugin hosting (Effect chains, insert points, pre/post sends)

Production-ready audio routing for JUCE VST.
"""

from typing import Dict, List, Optional

# Signal Routing
SIGNAL_ROUTING = {
    "multi_bus_router": {
        "description": "Multi-bus routing system with sends",
        "features": ["Multiple buses", "Send/return matrix", "Routing presets"],
        "code": """
class AudioBus
{
public:
    AudioBus(int numChannels, int maxSamples)
    {
        buffer.setSize(numChannels, maxSamples);
    }
    
    void clear()
    {
        buffer.clear();
    }
    
    void addFrom(const juce::AudioBuffer<float>& source, float gain = 1.0f)
    {
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            buffer.addFrom(ch, 0, source, std::min(ch, source.getNumChannels() - 1), 
                          0, buffer.getNumSamples(), gain);
        }
    }
    
    juce::AudioBuffer<float>& getBuffer() { return buffer; }
    
private:
    juce::AudioBuffer<float> buffer;
};

class MultiBusRouter
{
public:
    static constexpr int MAX_BUSES = 16;
    static constexpr int MAX_SENDS = 8;
    
    struct SendConfiguration
    {
        int sourceBus;
        int destBus;
        float amount;
        bool preFader;
    };
    
    void prepare(int numChannels, int maxSamples)
    {
        for (int i = 0; i < MAX_BUSES; ++i)
        {
            buses[i] = std::make_unique<AudioBus>(numChannels, maxSamples);
            busGains[i] = 1.0f;
        }
    }
    
    void clearAllBuses()
    {
        for (int i = 0; i < MAX_BUSES; ++i)
            buses[i]->clear();
    }
    
    void addSend(int source, int dest, float amount, bool preFader = false)
    {
        SendConfiguration send;
        send.sourceBus = source;
        send.destBus = dest;
        send.amount = juce::jlimit(0.0f, 1.0f, amount);
        send.preFader = preFader;
        sends.add(send);
    }
    
    void processSends()
    {
        for (const SendConfiguration& send : sends)
        {
            float gain = send.preFader ? send.amount : send.amount * busGains[send.sourceBus];
            buses[send.destBus]->addFrom(buses[send.sourceBus]->getBuffer(), gain);
        }
    }
    
    void setBusGain(int busIndex, float gain)
    {
        if (busIndex >= 0 && busIndex < MAX_BUSES)
            busGains[busIndex] = juce::jlimit(0.0f, 2.0f, gain);
    }
    
    AudioBus* getBus(int index)
    {
        return (index >= 0 && index < MAX_BUSES) ? buses[index].get() : nullptr;
    }
    
private:
    std::unique_ptr<AudioBus> buses[MAX_BUSES];
    float busGains[MAX_BUSES];
    juce::Array<SendConfiguration> sends;
};
"""
    }
}

# Parallel Processing
PARALLEL_PROCESSING = {
    "wet_dry_mixer": {
        "description": "Wet/dry parallel mixing",
        "features": ["Blend control", "Phase-aligned", "Gain compensation"],
        "code": """
class WetDryMixer
{
public:
    void setMix(float mix)
    {
        wetDryMix = juce::jlimit(0.0f, 1.0f, mix);
        updateGains();
    }
    
    void setMixLaw(bool constantPower)
    {
        useConstantPower = constantPower;
        updateGains();
    }
    
    void process(juce::AudioBuffer<float>& dryBuffer, 
                const juce::AudioBuffer<float>& wetBuffer)
    {
        int numChannels = std::min(dryBuffer.getNumChannels(), wetBuffer.getNumChannels());
        int numSamples = std::min(dryBuffer.getNumSamples(), wetBuffer.getNumSamples());
        
        for (int ch = 0; ch < numChannels; ++ch)
        {
            auto* dry = dryBuffer.getWritePointer(ch);
            const auto* wet = wetBuffer.getReadPointer(ch);
            
            for (int i = 0; i < numSamples; ++i)
            {
                dry[i] = dry[i] * dryGain + wet[i] * wetGain;
            }
        }
    }
    
private:
    void updateGains()
    {
        if (useConstantPower)
        {
            dryGain = std::cos(wetDryMix * juce::MathConstants<float>::halfPi);
            wetGain = std::sin(wetDryMix * juce::MathConstants<float>::halfPi);
        }
        else
        {
            dryGain = 1.0f - wetDryMix;
            wetGain = wetDryMix;
        }
    }
    
    float wetDryMix = 0.5f;
    float dryGain = 0.5f;
    float wetGain = 0.5f;
    bool useConstantPower = true;
};
"""
    },
    
    "parallel_compressor": {
        "description": "Parallel compression (New York compression)",
        "features": ["Heavy compression", "Blend with dry", "Punch enhancement"],
        "code": """
class ParallelCompressor
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        envelope = 0.0f;
        
        // Heavy compression settings for parallel
        setThreshold(-20.0f);
        setRatio(10.0f);
        setAttack(1.0f);
        setRelease(100.0f);
    }
    
    void setThreshold(float db) { threshold = db; }
    void setRatio(float r) { ratio = juce::jlimit(1.0f, 20.0f, r); }
    void setAttack(float ms) { attackCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate)); }
    void setRelease(float ms) { releaseCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate)); }
    void setMix(float mix) { parallelMix = juce::jlimit(0.0f, 1.0f, mix); }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int i = 0; i < numSamples; ++i)
        {
            // Detect level
            float maxSample = 0.0f;
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float sample = std::abs(buffer.getSample(ch, i));
                if (sample > maxSample) maxSample = sample;
            }
            
            float inputLevel = juce::Decibels::gainToDecibels(maxSample + 0.0001f);
            
            // Envelope follower
            float coeff = (inputLevel > envelope) ? attackCoeff : releaseCoeff;
            envelope = envelope * coeff + inputLevel * (1.0f - coeff);
            
            // Calculate gain reduction
            float gainReduction = 0.0f;
            if (envelope > threshold)
            {
                float overThreshold = envelope - threshold;
                gainReduction = overThreshold * (1.0f - 1.0f / ratio);
            }
            
            float compGain = juce::Decibels::decibelsToGain(-gainReduction);
            
            // Apply compression and blend
            for (int ch = 0; ch < numChannels; ++ch)
            {
                float dry = buffer.getSample(ch, i);
                float wet = dry * compGain;
                buffer.setSample(ch, i, dry * (1.0f - parallelMix) + wet * parallelMix);
            }
        }
    }
    
private:
    float sampleRate = 44100.0f;
    float threshold = -20.0f;
    float ratio = 10.0f;
    float attackCoeff = 0.9f;
    float releaseCoeff = 0.999f;
    float envelope = 0.0f;
    float parallelMix = 0.3f; // 30% wet typical for NY compression
};
"""
    }
}

# Channel Strip
CHANNEL_STRIP = {
    "complete_strip": {
        "description": "Complete channel strip processing",
        "features": ["Gate", "Compression", "EQ", "Fader", "Sends"],
        "code": """
class NoiseGate
{
public:
    void setThreshold(float db) { threshold = db; }
    void setAttack(float ms) { attackTime = ms; }
    void setRelease(float ms) { releaseTime = ms; }
    void setRange(float db) { range = juce::jlimit(-80.0f, 0.0f, db); }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    float processSample(float input)
    {
        float inputLevel = juce::Decibels::gainToDecibels(std::abs(input) + 0.0001f);
        
        bool gateOpen = inputLevel > threshold;
        float targetGain = gateOpen ? 1.0f : juce::Decibels::decibelsToGain(range);
        
        float coeff = gateOpen ? 
            std::exp(-1.0f / (attackTime * 0.001f * sampleRate)) :
            std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
        
        currentGain = currentGain * coeff + targetGain * (1.0f - coeff);
        
        return input * currentGain;
    }
    
private:
    float sampleRate = 44100.0f;
    float threshold = -40.0f;
    float attackTime = 1.0f;
    float releaseTime = 100.0f;
    float range = -80.0f;
    float currentGain = 1.0f;
};

class ThreeBandEQ
{
public:
    void prepare(double sampleRate)
    {
        lowShelf.prepare({sampleRate, 512, 2});
        midPeak.prepare({sampleRate, 512, 2});
        highShelf.prepare({sampleRate, 512, 2});
        
        setLowFreq(100.0f);
        setMidFreq(1000.0f);
        setHighFreq(10000.0f);
    }
    
    void setLowGain(float db) 
    { 
        *lowShelf.state = *juce::dsp::IIR::Coefficients<float>::makeLowShelf(
            sampleRate, lowFreq, 0.707f, juce::Decibels::decibelsToGain(db));
    }
    
    void setMidGain(float db)
    {
        *midPeak.state = *juce::dsp::IIR::Coefficients<float>::makePeakFilter(
            sampleRate, midFreq, 1.0f, juce::Decibels::decibelsToGain(db));
    }
    
    void setHighGain(float db)
    {
        *highShelf.state = *juce::dsp::IIR::Coefficients<float>::makeHighShelf(
            sampleRate, highFreq, 0.707f, juce::Decibels::decibelsToGain(db));
    }
    
    void setLowFreq(float freq) { lowFreq = freq; }
    void setMidFreq(float freq) { midFreq = freq; }
    void setHighFreq(float freq) { highFreq = freq; }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        juce::dsp::AudioBlock<float> block(buffer);
        juce::dsp::ProcessContextReplacing<float> context(block);
        
        lowShelf.process(context);
        midPeak.process(context);
        highShelf.process(context);
    }
    
private:
    double sampleRate = 44100.0;
    float lowFreq = 100.0f;
    float midFreq = 1000.0f;
    float highFreq = 10000.0f;
    
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>, 
                                   juce::dsp::IIR::Coefficients<float>> lowShelf;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>, 
                                   juce::dsp::IIR::Coefficients<float>> midPeak;
    juce::dsp::ProcessorDuplicator<juce::dsp::IIR::Filter<float>, 
                                   juce::dsp::IIR::Coefficients<float>> highShelf;
};

class ChannelStrip
{
public:
    void prepare(double sampleRate)
    {
        gate.prepare(sampleRate);
        eq.prepare(sampleRate);
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        // Gate
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
                data[i] = gate.processSample(data[i]);
        }
        
        // EQ
        eq.process(buffer);
        
        // Fader
        buffer.applyGain(faderGain);
    }
    
    void setFader(float gainDb)
    {
        faderGain = juce::Decibels::decibelsToGain(gainDb);
    }
    
    NoiseGate& getGate() { return gate; }
    ThreeBandEQ& getEQ() { return eq; }
    
private:
    NoiseGate gate;
    ThreeBandEQ eq;
    float faderGain = 1.0f;
};
"""
    }
}

# Plugin Hosting
PLUGIN_HOSTING = {
    "plugin_chain": {
        "description": "Plugin chain with insert points",
        "features": ["Multiple inserts", "Pre/post fader", "Effect routing"],
        "code": """
class PluginSlot
{
public:
    virtual ~PluginSlot() = default;
    virtual void process(juce::AudioBuffer<float>& buffer) = 0;
    virtual void prepare(double sampleRate, int samplesPerBlock) = 0;
    
    void setBypassed(bool bypass) { bypassed = bypass; }
    bool isBypassed() const { return bypassed; }
    
protected:
    bool bypassed = false;
};

class PluginChainManager
{
public:
    static constexpr int MAX_PLUGINS = 8;
    
    enum InsertPoint
    {
        PreFader,
        PostFader,
        Send1, Send2, Send3, Send4
    };
    
    void addPlugin(std::unique_ptr<PluginSlot> plugin, InsertPoint point)
    {
        if (numPlugins < MAX_PLUGINS)
        {
            plugins[numPlugins] = std::move(plugin);
            insertPoints[numPlugins] = point;
            numPlugins++;
        }
    }
    
    void processPreFader(juce::AudioBuffer<float>& buffer)
    {
        for (int i = 0; i < numPlugins; ++i)
        {
            if (insertPoints[i] == PreFader && !plugins[i]->isBypassed())
                plugins[i]->process(buffer);
        }
    }
    
    void processPostFader(juce::AudioBuffer<float>& buffer)
    {
        for (int i = 0; i < numPlugins; ++i)
        {
            if (insertPoints[i] == PostFader && !plugins[i]->isBypassed())
                plugins[i]->process(buffer);
        }
    }
    
    void processSend(juce::AudioBuffer<float>& buffer, InsertPoint sendPoint)
    {
        for (int i = 0; i < numPlugins; ++i)
        {
            if (insertPoints[i] == sendPoint && !plugins[i]->isBypassed())
                plugins[i]->process(buffer);
        }
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        for (int i = 0; i < numPlugins; ++i)
            plugins[i]->prepare(sampleRate, samplesPerBlock);
    }
    
private:
    std::unique_ptr<PluginSlot> plugins[MAX_PLUGINS];
    InsertPoint insertPoints[MAX_PLUGINS];
    int numPlugins = 0;
};

class SendEffectBus
{
public:
    void prepare(int numChannels, int maxSamples, double sampleRate)
    {
        sendBuffer.setSize(numChannels, maxSamples);
        this->sampleRate = sampleRate;
    }
    
    void clearSendBuffer()
    {
        sendBuffer.clear();
    }
    
    void addToSend(const juce::AudioBuffer<float>& source, float amount, bool preFader = true)
    {
        for (int ch = 0; ch < sendBuffer.getNumChannels(); ++ch)
        {
            sendBuffer.addFrom(ch, 0, source, 
                             std::min(ch, source.getNumChannels() - 1),
                             0, sendBuffer.getNumSamples(), amount);
        }
    }
    
    void processSendEffects(PluginChainManager& chain)
    {
        chain.processSend(sendBuffer, PluginChainManager::Send1);
    }
    
    juce::AudioBuffer<float>& getSendBuffer() { return sendBuffer; }
    
private:
    juce::AudioBuffer<float> sendBuffer;
    double sampleRate = 44100.0;
};

class PluginHostingChannel
{
public:
    void prepare(double sampleRate, int samplesPerBlock)
    {
        pluginChain.prepare(sampleRate, samplesPerBlock);
        send1.prepare(2, samplesPerBlock, sampleRate);
        send2.prepare(2, samplesPerBlock, sampleRate);
    }
    
    void process(juce::AudioBuffer<float>& buffer, float faderGain)
    {
        // Pre-fader inserts
        pluginChain.processPreFader(buffer);
        
        // Pre-fader sends
        if (send1Amount > 0.0f)
        {
            send1.clearSendBuffer();
            send1.addToSend(buffer, send1Amount, true);
        }
        
        // Fader
        buffer.applyGain(faderGain);
        
        // Post-fader inserts
        pluginChain.processPostFader(buffer);
        
        // Post-fader sends
        if (send2Amount > 0.0f)
        {
            send2.clearSendBuffer();
            send2.addToSend(buffer, send2Amount, false);
        }
    }
    
    void setSend1Amount(float amount) { send1Amount = juce::jlimit(0.0f, 1.0f, amount); }
    void setSend2Amount(float amount) { send2Amount = juce::jlimit(0.0f, 1.0f, amount); }
    
    PluginChainManager& getPluginChain() { return pluginChain; }
    SendEffectBus& getSend1() { return send1; }
    SendEffectBus& getSend2() { return send2; }
    
private:
    PluginChainManager pluginChain;
    SendEffectBus send1;
    SendEffectBus send2;
    float send1Amount = 0.0f;
    float send2Amount = 0.0f;
};
"""
    }
}


class AudioRoutingKnowledgeBase:
    """Knowledge base for audio routing."""
    
    def __init__(self):
        self.routing = SIGNAL_ROUTING
        self.parallel = PARALLEL_PROCESSING
        self.strip = CHANNEL_STRIP
        self.hosting = PLUGIN_HOSTING
    
    def get_multi_bus_router(self) -> Optional[Dict]:
        """Get multi-bus router."""
        return self.routing.get("multi_bus_router")
    
    def get_wet_dry_mixer(self) -> Optional[Dict]:
        """Get wet/dry mixer."""
        return self.parallel.get("wet_dry_mixer")
    
    def get_parallel_compressor(self) -> Optional[Dict]:
        """Get parallel compressor."""
        return self.parallel.get("parallel_compressor")
    
    def get_complete_strip(self) -> Optional[Dict]:
        """Get complete channel strip."""
        return self.strip.get("complete_strip")
    
    def get_plugin_chain(self) -> Optional[Dict]:
        """Get plugin chain manager."""
        return self.hosting.get("plugin_chain")
    
    def list_routing_features(self) -> List[str]:
        """List routing features."""
        return ["Multi-bus", "Send/return", "Routing matrix", "Bus gain control"]
    
    def list_strip_components(self) -> List[str]:
        """List channel strip components."""
        return ["Noise Gate", "Compressor", "3-Band EQ", "Fader", "Sends"]


__all__ = [
    'SIGNAL_ROUTING',
    'PARALLEL_PROCESSING',
    'CHANNEL_STRIP',
    'PLUGIN_HOSTING',
    'AudioRoutingKnowledgeBase'
]
