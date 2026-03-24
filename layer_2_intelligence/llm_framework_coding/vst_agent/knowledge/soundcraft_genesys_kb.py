"""
Soundcraft Genesys Console Knowledge Base
Contains knowledge about emulating the Soundcraft Genesys analog mixing console
"""

class SoundcraftGenesysKnowledgeBase:
    """Knowledge base for Soundcraft Genesys console emulation"""
    
    def __init__(self):
        self.knowledge = {
            "british_console_eq": {
                "description": "4-band parametric EQ with vintage British character and transformer coloration",
                "features": [
                    "HF band: 1.5kHz-20kHz with bell/shelf and Air band",
                    "HMF band: 400Hz-8kHz with proportional Q",
                    "LMF band: 35Hz-1kHz with constant Q (0.7)",
                    "LF band: 35Hz-450Hz with bell/shelf switching",
                    "±15dB gain range per band",
                    "Inductor-based modeling for vintage warmth",
                    "Harmonic saturation and transformer coloration",
                    "Phase invert and EQ bypass"
                ],
                "code": """
// Soundcraft Genesys British Console EQ
class GenesysBritishEQ
{
public:
    struct EQBand
    {
        float frequency = 1000.0f;
        float gain = 0.0f; // dB
        float q = 0.7f;
        bool bypass = false;
        bool isShelf = false;
    };
    
    // Proportional Q for HMF (narrows on boost, widens on cut)
    float calculateProportionalQ(float gainDb)
    {
        // British console characteristic
        float absGain = std::abs(gainDb);
        
        if (absGain < 0.1f)
            return 0.7f;
        
        // Q ranges from 0.7 to 3.0 based on gain
        if (gainDb > 0.0f)
            return 0.7f + (absGain / 15.0f) * 2.3f; // Narrower on boost
        else
            return 0.7f; // Wider on cut
    }
    
    void processHFBand(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (hfBand.bypass) return;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                if (hfBand.isShelf)
                {
                    // High shelf with Air band option
                    data[i] = hfFilter[ch].processSample(data[i]);
                    
                    if (airBandEnabled)
                    {
                        // Additional presence boost at 16kHz
                        data[i] = airFilter[ch].processSample(data[i]);
                    }
                }
                else
                {
                    // Bell filter
                    data[i] = hfFilter[ch].processSample(data[i]);
                }
            }
        }
    }
    
    void processHMFBand(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (hmfBand.bypass) return;
        
        // Proportional Q
        float q = calculateProportionalQ(hmfBand.gain);
        
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(
            sampleRate, hmfBand.frequency, q,
            juce::Decibels::decibelsToGain(hmfBand.gain)
        );
        
        for (int ch = 0; ch < 2; ++ch)
            *hmfFilter[ch].coefficients = *coeffs;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
                data[i] = hmfFilter[ch].processSample(data[i]);
        }
    }
    
    void processLMFBand(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (lmfBand.bypass) return;
        
        // Constant Q = 0.7 (British console standard)
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(
            sampleRate, lmfBand.frequency, 0.7f,
            juce::Decibels::decibelsToGain(lmfBand.gain)
        );
        
        for (int ch = 0; ch < 2; ++ch)
            *lmfFilter[ch].coefficients = *coeffs;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
                data[i] = lmfFilter[ch].processSample(data[i]);
        }
    }
    
    void processLFBand(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (lfBand.bypass) return;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = lfFilter[ch].processSample(data[i]);
            }
        }
    }
    
    void applyInductorModeling(juce::AudioBuffer<float>& buffer)
    {
        // Vintage inductor-based EQ warmth
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                // Subtle harmonic saturation
                float x = data[i];
                float saturated = std::tanh(x * 1.5f) / 1.5f;
                data[i] = x * 0.95f + saturated * 0.05f; // Blend
            }
        }
    }
    
    void applyTransformerColoration(juce::AudioBuffer<float>& buffer)
    {
        // British console transformer character
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float x = data[i];
                
                // Asymmetric saturation (even-order harmonics)
                float saturated = x + 0.15f * x * x;
                saturated = std::tanh(saturated);
                
                data[i] = x * 0.9f + saturated * 0.1f;
            }
        }
    }
    
    void processEQ(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (eqBypass) return;
        
        // Process all bands
        processLFBand(buffer, sampleRate);
        processLMFBand(buffer, sampleRate);
        processHMFBand(buffer, sampleRate);
        processHFBand(buffer, sampleRate);
        
        // Apply analog modeling
        applyInductorModeling(buffer);
        applyTransformerColoration(buffer);
    }
    
    void setHFBand(float freq, float gain, bool shelf)
    {
        hfBand.frequency = juce::jlimit(1500.0f, 20000.0f, freq);
        hfBand.gain = juce::jlimit(-15.0f, 15.0f, gain);
        hfBand.isShelf = shelf;
    }
    
    void setHMFBand(float freq, float gain)
    {
        hmfBand.frequency = juce::jlimit(400.0f, 8000.0f, freq);
        hmfBand.gain = juce::jlimit(-15.0f, 15.0f, gain);
    }
    
    void setLMFBand(float freq, float gain)
    {
        lmfBand.frequency = juce::jlimit(35.0f, 1000.0f, freq);
        lmfBand.gain = juce::jlimit(-15.0f, 15.0f, gain);
    }
    
    void setLFBand(float freq, float gain, bool shelf)
    {
        lfBand.frequency = juce::jlimit(35.0f, 450.0f, freq);
        lfBand.gain = juce::jlimit(-15.0f, 15.0f, gain);
        lfBand.isShelf = shelf;
    }
    
    void setAirBand(bool enabled) { airBandEnabled = enabled; }
    void setEQBypass(bool bypass) { eqBypass = bypass; }
    
private:
    EQBand hfBand{10000.0f, 0.0f, 0.7f, false, true};
    EQBand hmfBand{2500.0f, 0.0f, 0.7f, false, false};
    EQBand lmfBand{250.0f, 0.0f, 0.7f, false, false};
    EQBand lfBand{100.0f, 0.0f, 0.7f, false, true};
    
    std::array<juce::dsp::IIR::Filter<float>, 2> hfFilter;
    std::array<juce::dsp::IIR::Filter<float>, 2> hmfFilter;
    std::array<juce::dsp::IIR::Filter<float>, 2> lmfFilter;
    std::array<juce::dsp::IIR::Filter<float>, 2> lfFilter;
    std::array<juce::dsp::IIR::Filter<float>, 2> airFilter;
    
    bool airBandEnabled = false;
    bool eqBypass = false;
};
"""
            },
            
            "channel_dynamics": {
                "description": "VCA compressor with console-grade characteristics and gate/expander",
                "features": [
                    "VCA compressor with vintage console sound",
                    "8 discrete ratios: 1.5:1, 2:1, 3:1, 4:1, 6:1, 10:1, 20:1, ∞:1",
                    "Attack: 0.1ms - 100ms",
                    "Release: 50ms - 5s with auto-release",
                    "Soft knee compression",
                    "Sidechain HPF (80Hz, 150Hz)",
                    "Gate/expander with range control",
                    "De-esser mode with frequency selection"
                ],
                "code": """
// Soundcraft Genesys Channel Dynamics
class GenesysDynamics
{
public:
    enum Ratio
    {
        Ratio_1_5_1 = 0,
        Ratio_2_1,
        Ratio_3_1,
        Ratio_4_1,
        Ratio_6_1,
        Ratio_10_1,
        Ratio_20_1,
        Ratio_Inf_1  // Limiter
    };
    
    void processCompressor(float& sample, float sampleRate)
    {
        // Sidechain filtering
        float scSignal = sidechainHPF.processSample(sample);
        
        // Envelope detection (RMS)
        float inputLevel = scSignal * scSignal;
        
        if (inputLevel > rmsEnvelope)
            rmsEnvelope += (inputLevel - rmsEnvelope) * attackCoeff;
        else
        {
            if (autoRelease)
            {
                // Program-dependent release
                float releaseTime = calculateAutoRelease(rmsEnvelope, inputLevel);
                float autoReleaseCoeff = 1.0f - std::exp(-1.0f / (releaseTime * sampleRate / 1000.0f));
                rmsEnvelope += (inputLevel - rmsEnvelope) * autoReleaseCoeff;
            }
            else
            {
                rmsEnvelope += (inputLevel - rmsEnvelope) * releaseCoeff;
            }
        }
        
        float rmsLevel = std::sqrt(rmsEnvelope);
        float envelopeDb = juce::Decibels::gainToDecibels(rmsLevel + 0.0001f);
        
        // Soft knee compression
        float gainReduction = 0.0f;
        
        if (envelopeDb > thresholdDb)
        {
            float overDb = envelopeDb - thresholdDb;
            float ratioValue = getRatioValue();
            
            // Soft knee (4dB width)
            const float kneeWidth = 4.0f;
            
            if (overDb < kneeWidth)
            {
                float kneePos = overDb / kneeWidth;
                gainReduction = overDb * kneePos * (1.0f - 1.0f / ratioValue);
            }
            else
            {
                gainReduction = kneeWidth * (1.0f - 1.0f / ratioValue);
                gainReduction += (overDb - kneeWidth) * (1.0f - 1.0f / ratioValue);
            }
        }
        
        // Apply compression with makeup gain
        float totalGain = -gainReduction + makeupGainDb;
        sample *= juce::Decibels::decibelsToGain(totalGain);
        
        // VCA modeling (adds punch)
        sample = applyVCACharacter(sample, gainReduction);
        
        currentGR = gainReduction;
    }
    
    float calculateAutoRelease(float currentEnv, float targetLevel)
    {
        // Console-style auto-release
        float delta = currentEnv - targetLevel;
        
        if (delta > 0.05f)
            return 50.0f; // Fast release
        else if (delta > 0.01f)
            return 200.0f; // Medium release
        else
            return 1000.0f; // Slow release
    }
    
    float applyVCACharacter(float input, float grDb)
    {
        if (grDb < 1.0f)
            return input;
        
        // VCA adds slight harmonic coloration under compression
        float vcaDrive = 1.0f + (grDb / 20.0f) * 0.3f;
        float driven = std::tanh(input * vcaDrive);
        
        return driven / vcaDrive;
    }
    
    void processGate(float& sample, float sampleRate)
    {
        float inputLevel = std::abs(sample);
        
        if (inputLevel > gateEnvelope)
            gateEnvelope += (inputLevel - gateEnvelope) * gateAttackCoeff;
        else
            gateEnvelope += (inputLevel - gateEnvelope) * gateReleaseCoeff;
        
        float envelopeDb = juce::Decibels::gainToDecibels(gateEnvelope + 0.0001f);
        
        float gain = 1.0f;
        
        if (envelopeDb < gateThresholdDb)
        {
            // Gate attenuation
            float belowDb = gateThresholdDb - envelopeDb;
            float attenuation = juce::jmin(belowDb, gateRangeDb);
            
            gain = juce::Decibels::decibelsToGain(-attenuation);
        }
        
        sample *= gain;
    }
    
    void processDeEsser(float& sample, float sampleRate)
    {
        // De-esser mode: frequency-specific compression
        float deEssSignal = deEssFilter.processSample(sample);
        float deEssLevel = std::abs(deEssSignal);
        
        if (deEssLevel > deEssEnvelope)
            deEssEnvelope += (deEssLevel - deEssEnvelope) * 0.9f;
        else
            deEssEnvelope += (deEssLevel - deEssEnvelope) * 0.001f;
        
        float deEssDb = juce::Decibels::gainToDecibels(deEssEnvelope + 0.0001f);
        
        if (deEssDb > deEssThresholdDb)
        {
            float reduction = (deEssDb - deEssThresholdDb) * 0.7f;
            sample *= juce::Decibels::decibelsToGain(-reduction);
        }
    }
    
    float getRatioValue() const
    {
        switch (currentRatio)
        {
            case Ratio_1_5_1: return 1.5f;
            case Ratio_2_1: return 2.0f;
            case Ratio_3_1: return 3.0f;
            case Ratio_4_1: return 4.0f;
            case Ratio_6_1: return 6.0f;
            case Ratio_10_1: return 10.0f;
            case Ratio_20_1: return 20.0f;
            case Ratio_Inf_1: return 100.0f; // Limiter
            default: return 4.0f;
        }
    }
    
    void setThreshold(float db) { thresholdDb = db; }
    void setRatio(Ratio r) { currentRatio = r; }
    void setAttack(float ms, float sr) { attackCoeff = 1.0f - std::exp(-1.0f / (ms * sr / 1000.0f)); }
    void setRelease(float ms, float sr) { releaseCoeff = 1.0f - std::exp(-1.0f / (ms * sr / 1000.0f)); }
    void setMakeupGain(float db) { makeupGainDb = db; }
    void setAutoRelease(bool enabled) { autoRelease = enabled; }
    void setSidechainHPF(float freq, float sr)
    {
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(sr, freq, 0.707f);
        *sidechainHPF.coefficients = *coeffs;
    }
    
    void setGateThreshold(float db) { gateThresholdDb = db; }
    void setGateRange(float db) { gateRangeDb = db; }
    void setDeEsserFrequency(float freq, float sr)
    {
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(sr, freq, 2.0f, 1.0f);
        *deEssFilter.coefficients = *coeffs;
    }
    void setDeEsserThreshold(float db) { deEssThresholdDb = db; }
    
    float getGainReduction() const { return currentGR; }
    
private:
    float thresholdDb = -10.0f;
    Ratio currentRatio = Ratio_4_1;
    float makeupGainDb = 0.0f;
    bool autoRelease = false;
    
    float attackCoeff = 0.5f;
    float releaseCoeff = 0.001f;
    float rmsEnvelope = 0.0f;
    float currentGR = 0.0f;
    
    juce::dsp::IIR::Filter<float> sidechainHPF;
    
    // Gate
    float gateThresholdDb = -40.0f;
    float gateRangeDb = 60.0f;
    float gateEnvelope = 0.0f;
    float gateAttackCoeff = 0.9f;
    float gateReleaseCoeff = 0.0001f;
    
    // De-esser
    float deEssThresholdDb = -10.0f;
    float deEssEnvelope = 0.0f;
    juce::dsp::IIR::Filter<float> deEssFilter;
};
"""
            },
            
            "routing_matrix": {
                "description": "Flexible routing matrix with aux sends, direct outs, and solo modes",
                "features": [
                    "Insert points (pre/post EQ, pre/post fader)",
                    "Direct outputs with pre/post fader selection",
                    "8 aux sends (pre/post fader, pre/post EQ)",
                    "4 stereo effects returns",
                    "Bus routing to 16 mix buses",
                    "Constant power panning",
                    "PFL and AFL monitoring modes",
                    "Solo-In-Place and Destructive Solo"
                ],
                "code": """
// Soundcraft Genesys Routing Matrix
class GenesysRoutingMatrix
{
public:
    enum InsertPoint
    {
        Insert_PreEQ,
        Insert_PostEQ,
        Insert_PreFader,
        Insert_PostFader
    };
    
    enum AuxSendMode
    {
        AuxSend_PreFader,
        AuxSend_PostFader,
        AuxSend_PreEQ,
        AuxSend_PostEQ
    };
    
    enum SoloMode
    {
        SoloInPlace,     // Solo without affecting other channels
        DestructiveSolo  // Solo mutes other channels
    };
    
    struct RoutingState
    {
        bool insertActive = false;
        InsertPoint insertPoint = Insert_PostEQ;
        
        bool directOutActive = false;
        bool directOutPreFader = false;
        
        std::array<bool, 8> auxSendActive{};
        std::array<AuxSendMode, 8> auxSendMode{};
        std::array<float, 8> auxSendLevel{};
        
        std::array<bool, 16> busRouting{};
        
        float pan = 0.0f; // -1.0 (left) to +1.0 (right)
        float fader = 1.0f;
        
        bool pflActive = false; // Pre-Fader Listen
        bool aflActive = false; // After-Fader Listen
        bool soloActive = false;
    };
    
    void routeChannel(const juce::AudioBuffer<float>& input,
                     juce::AudioBuffer<float>& mainOut,
                     std::array<juce::AudioBuffer<float>, 8>& auxOuts,
                     std::array<juce::AudioBuffer<float>, 16>& busOuts,
                     const RoutingState& state)
    {
        // Apply panning (constant power law)
        float panAngle = (state.pan + 1.0f) * 0.5f * juce::MathConstants<float>::halfPi;
        float leftGain = std::cos(panAngle);
        float rightGain = std::sin(panAngle);
        
        // Main output routing
        for (int i = 0; i < input.getNumSamples(); ++i)
        {
            float mono = (input.getSample(0, i) + 
                         (input.getNumChannels() > 1 ? input.getSample(1, i) : input.getSample(0, i))) * 0.5f;
            
            float left = mono * leftGain * state.fader;
            float right = mono * rightGain * state.fader;
            
            mainOut.addSample(0, i, left);
            mainOut.addSample(1, i, right);
        }
        
        // Aux sends
        for (int aux = 0; aux < 8; ++aux)
        {
            if (state.auxSendActive[aux])
            {
                float sendLevel = state.auxSendLevel[aux];
                
                // Apply aux send mode
                float effectiveFader = 1.0f;
                if (state.auxSendMode[aux] == AuxSend_PostFader)
                    effectiveFader = state.fader;
                
                for (int i = 0; i < input.getNumSamples(); ++i)
                {
                    float sample = input.getSample(0, i) * sendLevel * effectiveFader;
                    auxOuts[aux].addSample(0, i, sample);
                    
                    if (input.getNumChannels() > 1)
                    {
                        sample = input.getSample(1, i) * sendLevel * effectiveFader;
                        auxOuts[aux].addSample(1, i, sample);
                    }
                }
            }
        }
        
        // Bus routing
        for (int bus = 0; bus < 16; ++bus)
        {
            if (state.busRouting[bus])
            {
                for (int i = 0; i < input.getNumSamples(); ++i)
                {
                    float left = input.getSample(0, i) * leftGain * state.fader;
                    busOuts[bus].addSample(0, i, left);
                    
                    if (input.getNumChannels() > 1)
                    {
                        float right = input.getSample(1, i) * rightGain * state.fader;
                        busOuts[bus].addSample(1, i, right);
                    }
                }
            }
        }
    }
    
    void processPFL(const juce::AudioBuffer<float>& input,
                   juce::AudioBuffer<float>& monitorOut,
                   bool pflActive)
    {
        if (pflActive)
        {
            // Pre-fader listen (full level, pre-fader)
            for (int ch = 0; ch < input.getNumChannels(); ++ch)
            {
                monitorOut.addFrom(ch, 0, input, ch, 0, input.getNumSamples(), 1.0f);
            }
        }
    }
    
    void processAFL(const juce::AudioBuffer<float>& input,
                   juce::AudioBuffer<float>& monitorOut,
                   float faderLevel,
                   bool aflActive)
    {
        if (aflActive)
        {
            // After-fader listen (with fader level)
            for (int ch = 0; ch < input.getNumChannels(); ++ch)
            {
                monitorOut.addFrom(ch, 0, input, ch, 0, input.getNumSamples(), faderLevel);
            }
        }
    }
    
    void processSolo(std::vector<bool>& channelMutes,
                    const std::vector<bool>& channelSolos,
                    SoloMode soloMode)
    {
        bool anySolo = false;
        for (bool solo : channelSolos)
        {
            if (solo)
            {
                anySolo = true;
                break;
            }
        }
        
        if (!anySolo)
        {
            // No solo active, unmute all
            std::fill(channelMutes.begin(), channelMutes.end(), false);
            return;
        }
        
        if (soloMode == DestructiveSolo)
        {
            // Mute all channels except soloed
            for (size_t i = 0; i < channelMutes.size(); ++i)
            {
                channelMutes[i] = !channelSolos[i];
            }
        }
        // Solo-In-Place doesn't affect other channels
    }
};
"""
            },
            
            "console_integration": {
                "description": "Complete console integration with summing and master section",
                "features": [
                    "48-channel console configuration",
                    "Mix bus summing with analog coloration",
                    "Stereo bus glue compression",
                    "Input/output transformer modeling",
                    "Headroom management",
                    "Console-wide gain staging",
                    "Master section with monitoring",
                    "Crosstalk and harmonic modeling"
                ],
                "code": """
// Complete Soundcraft Genesys Console
class SoundcraftGenesysConsole
{
public:
    struct ChannelStrip
    {
        GenesysBritishEQ eq;
        GenesysDynamics dynamics;
        GenesysRoutingMatrix::RoutingState routing;
        
        bool mute = false;
        bool phaseInvert = false;
    };
    
    SoundcraftGenesysConsole()
    {
        channels.resize(48); // 48-channel console
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Clear mix buses
        mixBus.clear();
        
        for (int ch = 0; ch < 48; ++ch)
        {
            if (ch >= buffer.getNumChannels())
                break;
            
            auto& channel = channels[ch];
            
            if (channel.mute)
                continue;
            
            // Create channel buffer
            juce::AudioBuffer<float> channelBuf(2, buffer.getNumSamples());
            channelBuf.clear();
            
            // Get input
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float sample = buffer.getSample(ch % buffer.getNumChannels(), i);
                
                if (channel.phaseInvert)
                    sample *= -1.0f;
                
                channelBuf.setSample(0, i, sample);
                channelBuf.setSample(1, i, sample);
            }
            
            // Input transformer
            applyInputTransformer(channelBuf);
            
            // EQ
            channel.eq.processEQ(channelBuf, sampleRate);
            
            // Dynamics
            for (int i = 0; i < channelBuf.getNumSamples(); ++i)
            {
                float left = channelBuf.getSample(0, i);
                float right = channelBuf.getSample(1, i);
                
                channel.dynamics.processCompressor(left, sampleRate);
                channel.dynamics.processCompressor(right, sampleRate);
                
                channelBuf.setSample(0, i, left);
                channelBuf.setSample(1, i, right);
            }
            
            // Route to mix bus
            mixBus.addFrom(0, 0, channelBuf, 0, 0, channelBuf.getNumSamples(), channel.routing.fader);
            mixBus.addFrom(1, 0, channelBuf, 1, 0, channelBuf.getNumSamples(), channel.routing.fader);
        }
        
        // Mix bus processing
        processMixBus(mixBus, sampleRate);
        
        // Output transformer
        applyOutputTransformer(mixBus);
        
        // Copy to output
        buffer.makeCopyOf(mixBus, true);
    }
    
    void applyInputTransformer(juce::AudioBuffer<float>& buffer)
    {
        // Marinair-style input transformer
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float x = data[i];
                
                // Low-frequency boost and HF rolloff
                float saturated = std::tanh(x * 1.2f);
                
                // Even-order harmonics
                saturated += 0.05f * x * x;
                
                data[i] = saturated * 0.9f;
            }
        }
    }
    
    void applyOutputTransformer(juce::AudioBuffer<float>& buffer)
    {
        // Output transformer coloration
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float x = data[i];
                
                // Transformer saturation
                float saturated = std::tanh(x * 1.5f) / 1.5f;
                
                // Warmth
                data[i] = x * 0.95f + saturated * 0.05f;
            }
        }
    }
    
    void processMixBus(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Mix bus summing with analog coloration
        
        // Subtle crosstalk
        if (buffer.getNumChannels() == 2)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float left = buffer.getSample(0, i);
                float right = buffer.getSample(1, i);
                
                // -60dB crosstalk
                buffer.setSample(0, i, left + right * 0.001f);
                buffer.setSample(1, i, right + left * 0.001f);
            }
        }
        
        // Bus glue compression
        if (busCompEnabled)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                auto* data = buffer.getWritePointer(ch);
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                    busCompressor.processCompressor(data[i], sampleRate);
            }
        }
        
        // Harmonic enrichment
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float x = data[i];
                
                // Console summing harmonics
                float harmonics = 0.02f * std::sin(x * 3.0f) + 0.01f * std::sin(x * 5.0f);
                
                data[i] = x + harmonics;
            }
        }
    }
    
    ChannelStrip& getChannel(int index)
    {
        return channels[index % channels.size()];
    }
    
    void setBusCompEnabled(bool enabled)
    {
        busCompEnabled = enabled;
    }
    
private:
    std::vector<ChannelStrip> channels;
    juce::AudioBuffer<float> mixBus{2, 8192};
    GenesysDynamics busCompressor;
    bool busCompEnabled = false;
};
"""
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
