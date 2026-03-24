"""
SSL E-Channel Strip Knowledge Base
Contains knowledge about emulating the SSL E-series console channel strip
"""

class SSLEChannelKnowledgeBase:
    """Knowledge base for SSL E-series channel strip emulation"""
    
    def __init__(self):
        self.knowledge = {
            "eq_section": {
                "description": "4-band parametric EQ with Black/Brown knob characteristics",
                "features": [
                    "Black knob EQ with 242 proportional Q curve",
                    "Brown knob EQ with constant Q",
                    "HF band: 1.5kHz-16kHz with bell/shelf switching",
                    "HMF band: 600Hz-7kHz parametric",
                    "LMF band: 200Hz-2.5kHz parametric",
                    "LF band: 50Hz-450Hz with bell/shelf switching",
                    "±15dB gain range per band"
                ],
                "code": """
// SSL E-Series Black Knob EQ (242 Curve)
class SSLBlackEQ
{
public:
    struct Band
    {
        float frequency = 1000.0f;
        float gain = 0.0f; // dB
        float q = 1.0f;
        bool bypass = false;
        bool isShelf = false; // For HF/LF
    };
    
    // Proportional Q (242 curve) - Q increases with gain
    float calculateProportionalQ(float gainDb)
    {
        // SSL 242 curve characteristic
        float absGain = std::abs(gainDb);
        
        if (absGain < 0.1f)
            return 0.5f; // Minimum Q
        
        // Q ranges from 0.5 to 4.0 based on gain
        return 0.5f + (absGain / 15.0f) * 3.5f;
    }
    
    void processHFBand(juce::dsp::IIR::Filter<float>& filter, 
                       const Band& band, float sampleRate)
    {
        if (band.bypass) return;
        
        if (band.isShelf)
        {
            // High shelf
            auto coeffs = juce::dsp::IIR::Coefficients<float>::makeHighShelf(
                sampleRate, band.frequency, 0.707f, 
                juce::Decibels::decibelsToGain(band.gain)
            );
            *filter.coefficients = *coeffs;
        }
        else
        {
            // Bell filter with proportional Q
            float q = calculateProportionalQ(band.gain);
            auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(
                sampleRate, band.frequency, q,
                juce::Decibels::decibelsToGain(band.gain)
            );
            *filter.coefficients = *coeffs;
        }
    }
    
    void processLFBand(juce::dsp::IIR::Filter<float>& filter,
                       const Band& band, float sampleRate)
    {
        if (band.bypass) return;
        
        if (band.isShelf)
        {
            // Low shelf
            auto coeffs = juce::dsp::IIR::Coefficients<float>::makeLowShelf(
                sampleRate, band.frequency, 0.707f,
                juce::Decibels::decibelsToGain(band.gain)
            );
            *filter.coefficients = *coeffs;
        }
        else
        {
            // Bell filter with proportional Q
            float q = calculateProportionalQ(band.gain);
            auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(
                sampleRate, band.frequency, q,
                juce::Decibels::decibelsToGain(band.gain)
            );
            *filter.coefficients = *coeffs;
        }
    }
    
    void processParametricBand(juce::dsp::IIR::Filter<float>& filter,
                               const Band& band, float sampleRate)
    {
        if (band.bypass) return;
        
        float q = calculateProportionalQ(band.gain);
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(
            sampleRate, band.frequency, q,
            juce::Decibels::decibelsToGain(band.gain)
        );
        *filter.coefficients = *coeffs;
    }
    
private:
    Band hfBand{16000.0f, 0.0f, 1.0f, false, true};
    Band hmfBand{3000.0f, 0.0f, 1.0f, false, false};
    Band lmfBand{800.0f, 0.0f, 1.0f, false, false};
    Band lfBand{100.0f, 0.0f, 1.0f, false, true};
};

// SSL E-Series Brown Knob EQ (Constant Q)
class SSLBrownEQ
{
public:
    // Constant Q across all gain settings
    static constexpr float CONSTANT_Q = 1.5f;
    
    void processParametricBand(juce::dsp::IIR::Filter<float>& filter,
                               float frequency, float gainDb, float sampleRate)
    {
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makePeakFilter(
            sampleRate, frequency, CONSTANT_Q,
            juce::Decibels::decibelsToGain(gainDb)
        );
        *filter.coefficients = *coeffs;
    }
};
"""
            },
            
            "dynamics_section": {
                "description": "VCA compressor and expander/gate with SSL bus characteristics",
                "features": [
                    "VCA compressor with soft knee and SSL glue",
                    "Ratios: 2:1, 4:1, 10:1, and limiting",
                    "Auto-release (program-dependent)",
                    "Attack: 0.1ms - 30ms, Release: 100ms - 4s",
                    "Expander/gate with key filtering",
                    "Sidechain 80Hz HPF for bass management"
                ],
                "code": """
// SSL E-Series VCA Compressor
class SSLVCACompressor
{
public:
    void process(float& sample, float sampleRate)
    {
        // Detect input level (RMS with attack/release)
        float inputLevel = std::abs(sample);
        
        if (inputLevel > envelope)
            envelope += (inputLevel - envelope) * attackCoeff;
        else
            envelope += (inputLevel - envelope) * releaseCoeff;
        
        // Convert to dB
        float envelopeDb = juce::Decibels::gainToDecibels(envelope + 0.0001f);
        
        // Calculate gain reduction
        float gainReduction = 0.0f;
        
        if (envelopeDb > thresholdDb)
        {
            float overDb = envelopeDb - thresholdDb;
            
            // Soft knee processing
            if (overDb < kneeWidth)
            {
                float kneePosition = overDb / kneeWidth;
                gainReduction = overDb * kneePosition * (1.0f - 1.0f / ratio);
            }
            else
            {
                gainReduction = overDb * (1.0f - 1.0f / ratio);
            }
        }
        
        // Apply gain reduction
        float gainFactor = juce::Decibels::decibelsToGain(-gainReduction);
        sample *= gainFactor;
        
        // Store gain reduction for metering
        currentGainReduction = gainReduction;
    }
    
    void setThreshold(float db)
    {
        thresholdDb = juce::jlimit(-60.0f, 0.0f, db);
    }
    
    void setRatio(float r)
    {
        // SSL ratios: 2:1, 4:1, 10:1, inf:1 (limiting)
        ratio = juce::jlimit(1.0f, 100.0f, r);
    }
    
    void setAttack(float ms, float sampleRate)
    {
        // SSL range: 0.1ms to 30ms
        attackCoeff = 1.0f - std::exp(-1.0f / (ms * sampleRate / 1000.0f));
    }
    
    void setRelease(float ms, float sampleRate)
    {
        // SSL range: 100ms to 4s
        // Auto-release adjusts based on program material
        if (autoRelease)
        {
            // Fast release for transients, slow for sustained
            float adjustedRelease = ms * (0.5f + envelope * 0.5f);
            releaseCoeff = 1.0f - std::exp(-1.0f / (adjustedRelease * sampleRate / 1000.0f));
        }
        else
        {
            releaseCoeff = 1.0f - std::exp(-1.0f / (ms * sampleRate / 1000.0f));
        }
    }
    
    void setKnee(float width)
    {
        kneeWidth = juce::jlimit(0.0f, 12.0f, width);
    }
    
    void setAutoRelease(bool enabled)
    {
        autoRelease = enabled;
    }
    
    float getGainReduction() const
    {
        return currentGainReduction;
    }
    
private:
    float thresholdDb = -10.0f;
    float ratio = 4.0f;
    float attackCoeff = 0.5f;
    float releaseCoeff = 0.001f;
    float kneeWidth = 6.0f; // SSL soft knee
    float envelope = 0.0f;
    float currentGainReduction = 0.0f;
    bool autoRelease = true;
};

// SSL E-Series Expander/Gate
class SSLExpanderGate
{
public:
    void process(float& sample, float sampleRate)
    {
        // Sidechain filtering (80Hz HPF)
        float scSignal = sidechainHPF.processSample(sample);
        
        // Detect level
        float inputLevel = std::abs(scSignal);
        
        if (inputLevel > envelope)
            envelope += (inputLevel - envelope) * attackCoeff;
        else
            envelope += (inputLevel - envelope) * releaseCoeff;
        
        float envelopeDb = juce::Decibels::gainToDecibels(envelope + 0.0001f);
        
        // Calculate expansion/gating
        float gain = 1.0f;
        
        if (envelopeDb < thresholdDb)
        {
            float belowDb = thresholdDb - envelopeDb;
            float expansionDb = belowDb * (ratio - 1.0f);
            
            // Limit expansion to avoid extreme attenuation
            expansionDb = juce::jmin(expansionDb, rangeDb);
            
            gain = juce::Decibels::decibelsToGain(-expansionDb);
        }
        
        sample *= gain;
    }
    
    void setThreshold(float db)
    {
        thresholdDb = juce::jlimit(-60.0f, 0.0f, db);
    }
    
    void setRatio(float r)
    {
        // Expander: 1:2, 1:4, Gate: 1:inf
        ratio = juce::jlimit(1.0f, 100.0f, r);
    }
    
    void setRange(float db)
    {
        // Maximum attenuation
        rangeDb = juce::jlimit(0.0f, 60.0f, db);
    }
    
private:
    float thresholdDb = -40.0f;
    float ratio = 2.0f;
    float rangeDb = 40.0f;
    float attackCoeff = 0.5f;
    float releaseCoeff = 0.001f;
    float envelope = 0.0f;
    juce::dsp::IIR::Filter<float> sidechainHPF;
};
"""
            },
            
            "filter_section": {
                "description": "High-pass and low-pass filters with 18dB/oct slopes",
                "features": [
                    "HPF: 16Hz-350Hz range, 18dB/oct slope",
                    "LPF: 3kHz-22kHz range, 18dB/oct slope",
                    "Q-boost option for resonance",
                    "Split EQ mode for flexible signal routing",
                    "Pre/post EQ positioning"
                ],
                "code": """
// SSL E-Series High-Pass Filter
class SSLHighPassFilter
{
public:
    void process(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (bypass) return;
        
        // 18dB/oct = 3-pole filter
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = stage1[ch].processSample(data[i]);
                data[i] = stage2[ch].processSample(data[i]);
                data[i] = stage3[ch].processSample(data[i]);
            }
        }
    }
    
    void setCutoff(float frequency, float sampleRate)
    {
        // SSL range: 16Hz - 350Hz
        frequency = juce::jlimit(16.0f, 350.0f, frequency);
        
        float q = qBoosted ? 1.5f : 0.707f; // Q-boost option
        
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(
            sampleRate, frequency, q
        );
        
        for (int ch = 0; ch < 2; ++ch)
        {
            *stage1[ch].coefficients = *coeffs;
            *stage2[ch].coefficients = *coeffs;
            *stage3[ch].coefficients = *coeffs;
        }
    }
    
    void setQBoosted(bool boosted)
    {
        qBoosted = boosted;
    }
    
    void setBypass(bool shouldBypass)
    {
        bypass = shouldBypass;
    }
    
private:
    std::array<juce::dsp::IIR::Filter<float>, 2> stage1;
    std::array<juce::dsp::IIR::Filter<float>, 2> stage2;
    std::array<juce::dsp::IIR::Filter<float>, 2> stage3;
    bool bypass = true;
    bool qBoosted = false;
};

// SSL E-Series Low-Pass Filter
class SSLLowPassFilter
{
public:
    void process(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (bypass) return;
        
        // 18dB/oct = 3-pole filter
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = stage1[ch].processSample(data[i]);
                data[i] = stage2[ch].processSample(data[i]);
                data[i] = stage3[ch].processSample(data[i]);
            }
        }
    }
    
    void setCutoff(float frequency, float sampleRate)
    {
        // SSL range: 3kHz - 22kHz
        frequency = juce::jlimit(3000.0f, 22000.0f, frequency);
        
        float q = qBoosted ? 1.5f : 0.707f;
        
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeLowPass(
            sampleRate, frequency, q
        );
        
        for (int ch = 0; ch < 2; ++ch)
        {
            *stage1[ch].coefficients = *coeffs;
            *stage2[ch].coefficients = *coeffs;
            *stage3[ch].coefficients = *coeffs;
        }
    }
    
    void setQBoosted(bool boosted)
    {
        qBoosted = boosted;
    }
    
    void setBypass(bool shouldBypass)
    {
        bypass = shouldBypass;
    }
    
private:
    std::array<juce::dsp::IIR::Filter<float>, 2> stage1;
    std::array<juce::dsp::IIR::Filter<float>, 2> stage2;
    std::array<juce::dsp::IIR::Filter<float>, 2> stage3;
    bool bypass = true;
    bool qBoosted = false;
};
"""
            },
            
            "channel_strip_integration": {
                "description": "Complete channel strip with signal flow and VCA control",
                "features": [
                    "Signal flow switching (EQ→Dynamics or Dynamics→EQ)",
                    "VCA gain control (-60dB to +10dB)",
                    "Output trim and pan",
                    "Pre/post EQ insert points",
                    "Phase invert",
                    "Stereo and mono processing modes",
                    "Authentic SSL console workflow"
                ],
                "code": """
// SSL E-Series Channel Strip
class SSLEChannel
{
public:
    enum SignalFlow
    {
        EQ_To_Dynamics,
        Dynamics_To_EQ
    };
    
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        // Phase invert
        if (phaseInvert)
        {
            buffer.applyGain(-1.0f);
        }
        
        // High-pass filter (pre-everything)
        hpf.process(buffer, sampleRate);
        
        // Signal flow routing
        if (signalFlow == EQ_To_Dynamics)
        {
            processEQ(buffer, sampleRate);
            processDynamics(buffer, sampleRate);
        }
        else
        {
            processDynamics(buffer, sampleRate);
            processEQ(buffer, sampleRate);
        }
        
        // Low-pass filter (post-processing)
        lpf.process(buffer, sampleRate);
        
        // VCA gain control
        buffer.applyGain(vcaGain);
        
        // Output trim
        buffer.applyGain(juce::Decibels::decibelsToGain(outputTrimDb));
        
        // Pan (if stereo)
        if (buffer.getNumChannels() == 2)
        {
            applyPan(buffer);
        }
    }
    
    void processEQ(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (!eqBypass)
        {
            // Process all EQ bands
            blackEQ.processHFBand(hfFilter, hfBand, sampleRate);
            blackEQ.processParametricBand(hmfFilter, hmfBand, sampleRate);
            blackEQ.processParametricBand(lmfFilter, lmfBand, sampleRate);
            blackEQ.processLFBand(lfFilter, lfBand, sampleRate);
            
            // Apply filters to buffer
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                auto* data = buffer.getWritePointer(ch);
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    data[i] = hfFilter.processSample(data[i]);
                    data[i] = hmfFilter.processSample(data[i]);
                    data[i] = lmfFilter.processSample(data[i]);
                    data[i] = lfFilter.processSample(data[i]);
                }
            }
        }
    }
    
    void processDynamics(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        if (!dynamicsBypass)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                auto* data = buffer.getWritePointer(ch);
                
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    // Expander/gate first
                    if (gateEnabled)
                        expanderGate.process(data[i], sampleRate);
                    
                    // Compressor
                    if (compressorEnabled)
                        compressor.process(data[i], sampleRate);
                }
            }
        }
    }
    
    void applyPan(juce::AudioBuffer<float>& buffer)
    {
        // Constant power panning
        float panAngle = pan * juce::MathConstants<float>::pi / 4.0f;
        float leftGain = std::cos(panAngle);
        float rightGain = std::sin(panAngle);
        
        for (int i = 0; i < buffer.getNumSamples(); ++i)
        {
            float left = buffer.getSample(0, i);
            float right = buffer.getSample(1, i);
            
            buffer.setSample(0, i, left * leftGain);
            buffer.setSample(1, i, right * rightGain);
        }
    }
    
    void setSignalFlow(SignalFlow flow)
    {
        signalFlow = flow;
    }
    
    void setVCAGain(float gain)
    {
        // -60dB to +10dB
        vcaGain = juce::jlimit(0.001f, 3.16f, gain);
    }
    
    void setOutputTrim(float db)
    {
        outputTrimDb = juce::jlimit(-20.0f, 20.0f, db);
    }
    
    void setPan(float panValue)
    {
        // -1.0 (left) to +1.0 (right)
        pan = juce::jlimit(-1.0f, 1.0f, panValue);
    }
    
    void setPhaseInvert(bool invert)
    {
        phaseInvert = invert;
    }
    
private:
    SSLBlackEQ blackEQ;
    SSLVCACompressor compressor;
    SSLExpanderGate expanderGate;
    SSLHighPassFilter hpf;
    SSLLowPassFilter lpf;
    
    juce::dsp::IIR::Filter<float> hfFilter, hmfFilter, lmfFilter, lfFilter;
    SSLBlackEQ::Band hfBand, hmfBand, lmfBand, lfBand;
    
    SignalFlow signalFlow = EQ_To_Dynamics;
    float vcaGain = 1.0f;
    float outputTrimDb = 0.0f;
    float pan = 0.0f;
    bool phaseInvert = false;
    bool eqBypass = false;
    bool dynamicsBypass = false;
    bool compressorEnabled = true;
    bool gateEnabled = false;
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
