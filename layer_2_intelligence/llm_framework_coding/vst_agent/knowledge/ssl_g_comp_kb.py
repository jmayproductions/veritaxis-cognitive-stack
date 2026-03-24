"""
SSL G-Series Bus Compressor Knowledge Base
Contains knowledge about emulating the legendary SSL G-series stereo bus compressor
"""

class SSLGCompKnowledgeBase:
    """Knowledge base for SSL G-series bus compressor emulation"""
    
    def __init__(self):
        self.knowledge = {
            "vca_compression": {
                "description": "SSL G-series VCA compression topology with musical auto-release",
                "features": [
                    "Feed-forward VCA design with SSL glue characteristics",
                    "Fixed ratios: 2:1, 4:1, 10:1 (stepped settings)",
                    "6 stepped attack times: 0.1ms, 0.3ms, 1ms, 3ms, 10ms, 30ms",
                    "5 release times: 0.1s, 0.3s, 0.6s, 1.2s, Auto",
                    "Legendary auto-release that adapts to program material",
                    "Soft knee (2-4dB) for smooth, musical compression",
                    "Auto makeup gain compensates for threshold changes",
                    "RMS detection with SSL time constants"
                ],
                "code": """
// SSL G-Series Bus Compressor VCA Circuit
class SSLGCompVCA
{
public:
    enum AttackTime
    {
        Attack_0_1ms = 0,
        Attack_0_3ms,
        Attack_1ms,
        Attack_3ms,
        Attack_10ms,
        Attack_30ms
    };
    
    enum ReleaseTime
    {
        Release_0_1s = 0,
        Release_0_3s,
        Release_0_6s,
        Release_1_2s,
        Release_Auto
    };
    
    enum Ratio
    {
        Ratio_2_1 = 0,
        Ratio_4_1,
        Ratio_10_1
    };
    
    void process(float& leftSample, float& rightSample, float sampleRate)
    {
        // Stereo-linked detection (use max of both channels)
        float inputLevel = std::max(std::abs(leftSample), std::abs(rightSample));
        
        // RMS detection with SSL characteristics
        rmsBuf[rmsPos] = inputLevel * inputLevel;
        rmsPos = (rmsPos + 1) % RMS_WINDOW_SIZE;
        
        float rmsSum = 0.0f;
        for (int i = 0; i < RMS_WINDOW_SIZE; ++i)
            rmsSum += rmsBuf[i];
        
        float rmsLevel = std::sqrt(rmsSum / RMS_WINDOW_SIZE);
        
        // Envelope follower with attack/release
        if (rmsLevel > envelope)
            envelope += (rmsLevel - envelope) * attackCoeff;
        else
        {
            // Auto-release algorithm
            if (currentRelease == Release_Auto)
            {
                // Fast release during sustained compression, slower for peaks
                float releaseCoeff = calculateAutoRelease(envelope, rmsLevel);
                envelope += (rmsLevel - envelope) * releaseCoeff;
            }
            else
            {
                envelope += (rmsLevel - envelope) * releaseCoeff;
            }
        }
        
        // Convert to dB
        float envelopeDb = juce::Decibels::gainToDecibels(envelope + 0.0001f);
        
        // Calculate gain reduction with soft knee
        float gainReduction = 0.0f;
        
        if (envelopeDb > thresholdDb)
        {
            float overDb = envelopeDb - thresholdDb;
            
            // SSL soft knee (2-4dB)
            const float kneeWidth = 3.0f;
            
            if (overDb < kneeWidth)
            {
                // Soft knee region
                float kneePosition = overDb / kneeWidth;
                float ratioValue = getRatioValue();
                gainReduction = overDb * kneePosition * (1.0f - 1.0f / ratioValue);
            }
            else
            {
                // Linear region
                float ratioValue = getRatioValue();
                gainReduction = kneeWidth * (1.0f - 1.0f / ratioValue);
                gainReduction += (overDb - kneeWidth) * (1.0f - 1.0f / ratioValue);
            }
        }
        
        // Apply makeup gain (auto-compensating)
        float totalGain = -gainReduction;
        if (autoMakeup)
        {
            // Compensate approximately half the threshold
            totalGain += std::abs(thresholdDb) * 0.5f;
        }
        totalGain += makeupGainDb;
        
        float gainFactor = juce::Decibels::decibelsToGain(totalGain);
        
        // Apply to both channels (stereo-linked)
        leftSample *= gainFactor;
        rightSample *= gainFactor;
        
        // Store for metering
        currentGainReductionDb = gainReduction;
    }
    
    float calculateAutoRelease(float currentEnv, float targetLevel)
    {
        // SSL auto-release: fast for sustained, slow for transients
        float delta = currentEnv - targetLevel;
        
        if (delta > 0.1f)
        {
            // Fast release during sustained compression
            return 1.0f - std::exp(-1.0f / (100.0f * sampleRate / 1000.0f)); // ~100ms
        }
        else if (delta > 0.01f)
        {
            // Medium release for gentle decay
            return 1.0f - std::exp(-1.0f / (600.0f * sampleRate / 1000.0f)); // ~600ms
        }
        else
        {
            // Slow release for peak recovery
            return 1.0f - std::exp(-1.0f / (1200.0f * sampleRate / 1000.0f)); // ~1200ms
        }
    }
    
    void setThreshold(float db)
    {
        thresholdDb = juce::jlimit(-20.0f, 20.0f, db);
    }
    
    void setRatio(Ratio r)
    {
        currentRatio = r;
    }
    
    float getRatioValue() const
    {
        switch (currentRatio)
        {
            case Ratio_2_1: return 2.0f;
            case Ratio_4_1: return 4.0f;
            case Ratio_10_1: return 10.0f;
            default: return 4.0f;
        }
    }
    
    void setAttack(AttackTime attack, float sampleRate)
    {
        currentAttack = attack;
        
        float attackMs;
        switch (attack)
        {
            case Attack_0_1ms: attackMs = 0.1f; break;
            case Attack_0_3ms: attackMs = 0.3f; break;
            case Attack_1ms: attackMs = 1.0f; break;
            case Attack_3ms: attackMs = 3.0f; break;
            case Attack_10ms: attackMs = 10.0f; break;
            case Attack_30ms: attackMs = 30.0f; break;
            default: attackMs = 3.0f;
        }
        
        attackCoeff = 1.0f - std::exp(-1.0f / (attackMs * sampleRate / 1000.0f));
    }
    
    void setRelease(ReleaseTime release, float sampleRate)
    {
        currentRelease = release;
        
        if (release == Release_Auto)
        {
            // Auto-release is calculated dynamically
            this->sampleRate = sampleRate;
            return;
        }
        
        float releaseMs;
        switch (release)
        {
            case Release_0_1s: releaseMs = 100.0f; break;
            case Release_0_3s: releaseMs = 300.0f; break;
            case Release_0_6s: releaseMs = 600.0f; break;
            case Release_1_2s: releaseMs = 1200.0f; break;
            default: releaseMs = 300.0f;
        }
        
        releaseCoeff = 1.0f - std::exp(-1.0f / (releaseMs * sampleRate / 1000.0f));
    }
    
    void setMakeupGain(float db)
    {
        makeupGainDb = juce::jlimit(0.0f, 15.0f, db);
    }
    
    void setAutoMakeup(bool enabled)
    {
        autoMakeup = enabled;
    }
    
    float getGainReduction() const
    {
        return currentGainReductionDb;
    }
    
private:
    static constexpr int RMS_WINDOW_SIZE = 64;
    
    float thresholdDb = 0.0f;
    Ratio currentRatio = Ratio_4_1;
    AttackTime currentAttack = Attack_3ms;
    ReleaseTime currentRelease = Release_Auto;
    float makeupGainDb = 0.0f;
    bool autoMakeup = true;
    
    float attackCoeff = 0.5f;
    float releaseCoeff = 0.001f;
    float envelope = 0.0f;
    float currentGainReductionDb = 0.0f;
    float sampleRate = 44100.0f;
    
    std::array<float, RMS_WINDOW_SIZE> rmsBuf{};
    int rmsPos = 0;
};
"""
            },
            
            "sidechain_processing": {
                "description": "Sidechain filtering and stereo linking for SSL bus compressor",
                "features": [
                    "Sidechain filter: Off, 50Hz HPF, 100Hz HPF",
                    "Prevents bass frequencies from triggering compression",
                    "External sidechain input support",
                    "Stereo linking vs dual-mono detection",
                    "RMS and peak detection modes",
                    "Sidechain listen/monitoring"
                ],
                "code": """
// SSL G-Comp Sidechain Processing
class SSLGCompSidechain
{
public:
    enum FilterMode
    {
        Filter_Off = 0,
        Filter_50Hz,
        Filter_100Hz
    };
    
    enum DetectionMode
    {
        RMS_Detection,
        Peak_Detection
    };
    
    void processSidechain(float leftIn, float rightIn, 
                         float& leftOut, float& rightOut, 
                         float sampleRate)
    {
        // Apply sidechain filter
        if (filterMode != Filter_Off)
        {
            leftOut = sidechainFilterL.processSample(leftIn);
            rightOut = sidechainFilterR.processSample(rightIn);
        }
        else
        {
            leftOut = leftIn;
            rightOut = rightIn;
        }
        
        // External sidechain input
        if (externalSidechainEnabled && externalL != nullptr && externalR != nullptr)
        {
            leftOut = *externalL;
            rightOut = *externalR;
        }
    }
    
    float detectLevel(float left, float right)
    {
        float level;
        
        if (stereoLinked)
        {
            // Use max of both channels
            level = std::max(std::abs(left), std::abs(right));
        }
        else
        {
            // Dual-mono: average both channels
            level = (std::abs(left) + std::abs(right)) * 0.5f;
        }
        
        // Detection mode
        if (detectionMode == Peak_Detection)
        {
            // Peak detection (faster response)
            return level;
        }
        else
        {
            // RMS detection (smoother)
            return level; // RMS calculated in main VCA
        }
    }
    
    void setFilterMode(FilterMode mode, float sampleRate)
    {
        filterMode = mode;
        
        if (mode == Filter_Off)
            return;
        
        float cutoff = (mode == Filter_50Hz) ? 50.0f : 100.0f;
        
        // 2nd-order Butterworth HPF
        auto coeffs = juce::dsp::IIR::Coefficients<float>::makeHighPass(
            sampleRate, cutoff, 0.707f
        );
        
        *sidechainFilterL.coefficients = *coeffs;
        *sidechainFilterR.coefficients = *coeffs;
    }
    
    void setStereoLinked(bool linked)
    {
        stereoLinked = linked;
    }
    
    void setDetectionMode(DetectionMode mode)
    {
        detectionMode = mode;
    }
    
    void setExternalSidechain(bool enabled, const float* extL, const float* extR)
    {
        externalSidechainEnabled = enabled;
        externalL = extL;
        externalR = extR;
    }
    
    void setSidechainListen(bool listen)
    {
        sidechainListen = listen;
    }
    
    bool isSidechainListening() const
    {
        return sidechainListen;
    }
    
private:
    FilterMode filterMode = Filter_Off;
    DetectionMode detectionMode = RMS_Detection;
    bool stereoLinked = true;
    bool externalSidechainEnabled = false;
    bool sidechainListen = false;
    
    const float* externalL = nullptr;
    const float* externalR = nullptr;
    
    juce::dsp::IIR::Filter<float> sidechainFilterL;
    juce::dsp::IIR::Filter<float> sidechainFilterR;
};
"""
            },
            
            "master_section": {
                "description": "Master controls including mix, output, and metering",
                "features": [
                    "Make-up gain: 0-15dB with auto-compensation",
                    "Mix control for parallel compression (0-100%)",
                    "Output trim: -10dB to +10dB",
                    "Stereo width control (0-200%)",
                    "Phase correlation metering",
                    "SSL-style gain reduction meters",
                    "Peak-hold level metering"
                ],
                "code": """
// SSL G-Comp Master Section
class SSLGCompMaster
{
public:
    void processMix(float& leftSample, float& rightSample,
                   float leftDry, float rightDry)
    {
        // Parallel compression (New York style)
        leftSample = leftDry * (1.0f - mixAmount) + leftSample * mixAmount;
        rightSample = rightDry * (1.0f - mixAmount) + rightSample * mixAmount;
    }
    
    void processStereoWidth(float& leftSample, float& rightSample)
    {
        if (std::abs(stereoWidth - 1.0f) < 0.01f)
            return; // No processing needed
        
        // Mid-side processing
        float mid = (leftSample + rightSample) * 0.5f;
        float side = (leftSample - rightSample) * 0.5f;
        
        // Adjust width
        side *= stereoWidth;
        
        // Convert back to L/R
        leftSample = mid + side;
        rightSample = mid - side;
    }
    
    void processOutputTrim(float& leftSample, float& rightSample)
    {
        float trimGain = juce::Decibels::decibelsToGain(outputTrimDb);
        leftSample *= trimGain;
        rightSample *= trimGain;
    }
    
    void updateMeters(float leftIn, float rightIn, 
                     float leftOut, float rightOut,
                     float gainReductionDb)
    {
        // Input level metering (peak with hold)
        float inputPeak = std::max(std::abs(leftIn), std::abs(rightIn));
        if (inputPeak > inputLevelPeak)
        {
            inputLevelPeak = inputPeak;
            inputPeakHoldCounter = PEAK_HOLD_SAMPLES;
        }
        else if (inputPeakHoldCounter > 0)
        {
            inputPeakHoldCounter--;
        }
        else
        {
            inputLevelPeak *= PEAK_DECAY;
        }
        
        // Output level metering
        float outputPeak = std::max(std::abs(leftOut), std::abs(rightOut));
        if (outputPeak > outputLevelPeak)
        {
            outputLevelPeak = outputPeak;
            outputPeakHoldCounter = PEAK_HOLD_SAMPLES;
        }
        else if (outputPeakHoldCounter > 0)
        {
            outputPeakHoldCounter--;
        }
        else
        {
            outputLevelPeak *= PEAK_DECAY;
        }
        
        // Gain reduction metering (SSL ballistics)
        // Fast attack, slow release
        if (gainReductionDb > grMeter)
        {
            grMeter += (gainReductionDb - grMeter) * 0.9f; // Fast attack
        }
        else
        {
            grMeter += (gainReductionDb - grMeter) * 0.0001f; // Slow release
        }
        
        // Phase correlation
        float phaseProduct = leftOut * rightOut;
        float leftPower = leftOut * leftOut;
        float rightPower = rightOut * rightOut;
        
        float denominator = std::sqrt(leftPower * rightPower) + 0.0001f;
        float instantCorrelation = phaseProduct / denominator;
        
        // Smooth correlation meter
        phaseCorrelation += (instantCorrelation - phaseCorrelation) * 0.01f;
    }
    
    void setMix(float amount)
    {
        mixAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setOutputTrim(float db)
    {
        outputTrimDb = juce::jlimit(-10.0f, 10.0f, db);
    }
    
    void setStereoWidth(float width)
    {
        // 0% = mono, 100% = normal, 200% = enhanced
        stereoWidth = juce::jlimit(0.0f, 2.0f, width);
    }
    
    float getInputLevel() const
    {
        return juce::Decibels::gainToDecibels(inputLevelPeak);
    }
    
    float getOutputLevel() const
    {
        return juce::Decibels::gainToDecibels(outputLevelPeak);
    }
    
    float getGainReductionMeter() const
    {
        return grMeter;
    }
    
    float getPhaseCorrelation() const
    {
        return phaseCorrelation; // -1 to +1
    }
    
private:
    static constexpr int PEAK_HOLD_SAMPLES = 22050; // ~0.5s at 44.1kHz
    static constexpr float PEAK_DECAY = 0.9995f;
    
    float mixAmount = 1.0f;
    float outputTrimDb = 0.0f;
    float stereoWidth = 1.0f;
    
    float inputLevelPeak = 0.0f;
    float outputLevelPeak = 0.0f;
    float grMeter = 0.0f;
    float phaseCorrelation = 1.0f;
    
    int inputPeakHoldCounter = 0;
    int outputPeakHoldCounter = 0;
};
"""
            },
            
            "ssl_glue_characteristics": {
                "description": "Analog modeling for SSL 'glue' effect and harmonic coloration",
                "features": [
                    "VCA non-linearity for subtle harmonic distortion",
                    "Input/output transformer coloration",
                    "Feed-forward topology (standard SSL)",
                    "Analog parameter interaction",
                    "Temperature-dependent drift modeling",
                    "Marinair/Carnhill transformer characteristics"
                ],
                "code": """
// SSL G-Comp Glue and Analog Characteristics
class SSLGlueProcessor
{
public:
    void processGlue(float& sample, float gainReduction)
    {
        // VCA non-linearity (subtle odd-order harmonics under compression)
        if (gainReduction > 1.0f)
        {
            float vcaDrive = 1.0f + (gainReduction / 20.0f) * vcaAmount;
            sample = applyVCANonlinearity(sample * vcaDrive) / vcaDrive;
        }
        
        // Transformer coloration
        sample = processTransformer(sample);
    }
    
    float applyVCANonlinearity(float input)
    {
        // Subtle soft clipping (odd-order harmonics)
        float x = input;
        
        if (std::abs(x) < 0.5f)
        {
            return x;
        }
        else if (std::abs(x) < 1.0f)
        {
            // Soft knee region
            float sign = (x > 0.0f) ? 1.0f : -1.0f;
            float abs_x = std::abs(x);
            return sign * (0.5f + (abs_x - 0.5f) * (2.0f - abs_x));
        }
        else
        {
            // Hard limit
            return (x > 0.0f) ? 1.0f : -1.0f;
        }
    }
    
    float processTransformer(float input)
    {
        // Marinair/Carnhill transformer characteristics
        // LF boost at 60Hz, HF rolloff at 20kHz
        
        float processed = input;
        
        // Apply transformer saturation
        if (transformerAmount > 0.01f)
        {
            // Soft saturation curve
            float drive = 1.0f + transformerAmount * 0.5f;
            processed *= drive;
            
            // Asymmetric saturation (even-order harmonics)
            float shaped = std::tanh(processed * 0.8f);
            shaped += 0.1f * processed * processed * (processed > 0.0f ? 1.0f : -1.0f);
            
            processed = shaped / drive;
        }
        
        // Temperature drift (±0.5dB under heavy compression)
        if (temperatureModeling)
        {
            float drift = 1.0f + (std::sin(driftPhase) * 0.0001f);
            driftPhase += 0.0001f;
            processed *= drift;
        }
        
        return processed;
    }
    
    void setTopology(bool feedForward)
    {
        // Feed-forward: standard SSL (more transparent)
        // Feed-back: more aggressive (less common)
        isFeedForward = feedForward;
    }
    
    void setVCAAmount(float amount)
    {
        vcaAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setTransformerAmount(float amount)
    {
        transformerAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setTemperatureModeling(bool enabled)
    {
        temperatureModeling = enabled;
    }
    
private:
    float vcaAmount = 0.5f;
    float transformerAmount = 0.3f;
    bool isFeedForward = true;
    bool temperatureModeling = true;
    float driftPhase = 0.0f;
};

// Complete SSL G-Series Bus Compressor
class SSLGCompressor
{
public:
    void processBlock(juce::AudioBuffer<float>& buffer, float sampleRate)
    {
        const int numSamples = buffer.getNumSamples();
        auto* leftData = buffer.getWritePointer(0);
        auto* rightData = buffer.getNumChannels() > 1 ? 
                         buffer.getWritePointer(1) : nullptr;
        
        for (int i = 0; i < numSamples; ++i)
        {
            float left = leftData[i];
            float right = rightData ? rightData[i] : left;
            
            // Store dry signal for mix
            float leftDry = left;
            float rightDry = right;
            
            // Sidechain processing
            float scLeft, scRight;
            sidechain.processSidechain(left, right, scLeft, scRight, sampleRate);
            
            // VCA compression
            vca.process(left, right, sampleRate);
            
            // SSL glue characteristics
            float gr = vca.getGainReduction();
            glue.processGlue(left, gr);
            glue.processGlue(right, gr);
            
            // Mix (parallel compression)
            master.processMix(left, right, leftDry, rightDry);
            
            // Stereo width
            master.processStereoWidth(left, right);
            
            // Output trim
            master.processOutputTrim(left, right);
            
            // Update metering
            master.updateMeters(leftDry, rightDry, left, right, gr);
            
            // Write back
            leftData[i] = left;
            if (rightData)
                rightData[i] = right;
        }
    }
    
    // Access to components
    SSLGCompVCA& getVCA() { return vca; }
    SSLGCompSidechain& getSidechain() { return sidechain; }
    SSLGCompMaster& getMaster() { return master; }
    SSLGlueProcessor& getGlue() { return glue; }
    
private:
    SSLGCompVCA vca;
    SSLGCompSidechain sidechain;
    SSLGCompMaster master;
    SSLGlueProcessor glue;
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
