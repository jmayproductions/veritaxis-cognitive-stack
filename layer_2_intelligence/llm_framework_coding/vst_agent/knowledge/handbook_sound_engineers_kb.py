"""
Handbook for Sound Engineers Knowledge Base
Contains comprehensive sound engineering principles and practices
"""

class HandbookForSoundEngineersKnowledgeBase:
    """Knowledge base for sound engineering fundamentals and advanced techniques"""
    
    def __init__(self):
        self.knowledge = {
            "microphone_modeling": {
                "description": "Microphone types and characteristics emulation",
                "features": [
                    "Condenser microphone modeling",
                    "Dynamic microphone characteristics",
                    "Ribbon microphone emulation",
                    "Proximity effect simulation",
                    "Polar pattern modeling (cardioid, omni, figure-8)",
                    "Off-axis frequency response",
                    "Self-noise and sensitivity",
                    "Transient response characteristics"
                ],
                "code": """
// Microphone Preamp and Characteristics Emulator
class MicrophoneEmulator
{
public:
    enum MicType
    {
        Condenser,  // Wide frequency response, high sensitivity
        Dynamic,    // Robust, presence peak around 5kHz
        Ribbon      // Smooth, rolled-off highs, figure-8 pattern
    };
    
    enum PolarPattern
    {
        Omni,       // Equal sensitivity in all directions
        Cardioid,   // Front-facing, rejects rear
        Figure8,    // Front and rear, rejects sides
        Hypercardioid // Narrow front pickup, some rear
    };
    
    void setMicrophoneType(MicType type)
    {
        micType = type;
        
        switch (type)
        {
            case Condenser:
                // Flat frequency response, low self-noise
                selfNoiseLevel = -125.0f; // dBu
                sensitivity = 20.0f; // mV/Pa
                maxSPL = 130.0f; // dB SPL
                configureCondenserResponse();
                break;
            
            case Dynamic:
                // Presence peak, robust
                selfNoiseLevel = -110.0f;
                sensitivity = 2.0f;
                maxSPL = 150.0f;
                configureDynamicResponse();
                break;
            
            case Ribbon:
                // Smooth highs, low output
                selfNoiseLevel = -120.0f;
                sensitivity = 1.5f;
                maxSPL = 135.0f;
                configureRibbonResponse();
                break;
        }
    }
    
    void configureCondenserResponse()
    {
        // Condenser: extended frequency response 20Hz-20kHz
        // Very flat response with slight presence boost
        
        // High-pass for low-end rolloff (capacitor coupling)
        hpfFreq = 20.0f;
        
        // Slight presence boost around 10-12kHz
        presencePeakFreq = 11000.0f;
        presencePeakGain = 1.5f; // +3dB
        presencePeakQ = 2.0f;
    }
    
    void configureDynamicResponse()
    {
        // Dynamic: presence peak around 5kHz, rolled-off highs
        
        hpfFreq = 50.0f; // Low-end rolloff
        
        // Presence peak (important for vocal clarity)
        presencePeakFreq = 5000.0f;
        presencePeakGain = 2.0f; // +6dB
        presencePeakQ = 2.5f;
        
        // High frequency rolloff above 15kHz
        lpfFreq = 15000.0f;
    }
    
    void configureRibbonResponse()
    {
        // Ribbon: smooth, rolled-off highs, rich low-mids
        
        hpfFreq = 30.0f;
        
        // Gentle high frequency rolloff (natural characteristic)
        lpfFreq = 12000.0f;
        
        // Slight low-mid warmth
        presencePeakFreq = 300.0f;
        presencePeakGain = 1.2f; // +1.5dB
        presencePeakQ = 1.0f;
    }
    
    float process(float input, float sourceDistance)
    {
        // Apply proximity effect based on distance
        float proximityCorrected = applyProximityEffect(input, sourceDistance);
        
        // Apply frequency response characteristic
        float response = applyFrequencyResponse(proximityCorrected);
        
        // Add self-noise (very subtle)
        float noise = generateSelfNoise();
        response += noise;
        
        // Apply sensitivity and headroom
        float output = response * (sensitivity / 20.0f); // Normalize to typical condenser
        
        // Soft clip if exceeding max SPL
        if (std::abs(output) > maxSPLLinear)
        {
            output = std::tanh(output / maxSPLLinear) * maxSPLLinear;
        }
        
        return output;
    }
    
    float applyProximityEffect(float input, float distance)
    {
        // Proximity effect: bass boost when source is close
        // Occurs with directional microphones (cardioid, figure-8)
        // More pronounced at closer distances
        
        if (polarPattern == Omni)
            return input; // No proximity effect for omni
        
        // Calculate bass boost based on distance
        // Closer = more bass boost (inverse relationship)
        float maxDistance = 1.0f; // meters
        float proximityAmount = 1.0f - juce::jlimit(0.0f, 1.0f, distance / maxDistance);
        
        // Apply low-frequency boost (below 200Hz)
        float bassBoost = 1.0f + proximityAmount * 2.0f; // Up to +6dB
        
        // Simple 1-pole high-pass to extract lows
        float cutoff = 200.0f;
        float RC = 1.0f / (juce::MathConstants<float>::twoPi * cutoff);
        float dt = 1.0f / sampleRate;
        float alpha = dt / (RC + dt);
        
        proximityHPF = alpha * input + (1.0f - alpha) * proximityHPF;
        float lows = input - proximityHPF; // Extract low frequencies
        
        return proximityHPF + lows * bassBoost;
    }
    
    float applyFrequencyResponse(float input)
    {
        // Apply mic-specific frequency response
        float output = input;
        
        // High-pass filter
        output = applyHighPass(output, hpfFreq);
        
        // Presence peak
        output = applyPeakFilter(output, presencePeakFreq, presencePeakGain, presencePeakQ);
        
        // Low-pass filter (if applicable)
        if (lpfFreq > 0.0f)
        {
            output = applyLowPass(output, lpfFreq);
        }
        
        return output;
    }
    
    float applyHighPass(float input, float freq)
    {
        // Simple 1-pole HPF
        float RC = 1.0f / (juce::MathConstants<float>::twoPi * freq);
        float dt = 1.0f / sampleRate;
        float alpha = RC / (RC + dt);
        
        hpfState = alpha * (hpfState + input - hpfPrevInput);
        hpfPrevInput = input;
        
        return hpfState;
    }
    
    float applyLowPass(float input, float freq)
    {
        // Simple 1-pole LPF
        float RC = 1.0f / (juce::MathConstants<float>::twoPi * freq);
        float dt = 1.0f / sampleRate;
        float alpha = dt / (RC + dt);
        
        lpfState = alpha * input + (1.0f - alpha) * lpfState;
        return lpfState;
    }
    
    float applyPeakFilter(float input, float freq, float gain, float q)
    {
        // Simplified peaking filter
        return input * gain; // Placeholder
    }
    
    float generateSelfNoise()
    {
        // Generate very low-level white noise for self-noise
        float noiseLinear = std::pow(10.0f, selfNoiseLevel / 20.0f);
        return (rand() / float(RAND_MAX) * 2.0f - 1.0f) * noiseLinear;
    }
    
    void setPolarPattern(PolarPattern pattern)
    {
        polarPattern = pattern;
    }
    
private:
    MicType micType = Condenser;
    PolarPattern polarPattern = Cardioid;
    
    float sampleRate = 48000.0f;
    float sensitivity = 20.0f; // mV/Pa
    float selfNoiseLevel = -125.0f; // dBu
    float maxSPL = 130.0f; // dB SPL
    float maxSPLLinear = 1.0f;
    
    // Frequency response parameters
    float hpfFreq = 20.0f;
    float lpfFreq = 0.0f;
    float presencePeakFreq = 10000.0f;
    float presencePeakGain = 1.0f;
    float presencePeakQ = 2.0f;
    
    // Filter state
    float proximityHPF = 0.0f;
    float hpfState = 0.0f;
    float hpfPrevInput = 0.0f;
    float lpfState = 0.0f;
};
"""
            },
            
            "preamp_coloration": {
                "description": "Microphone preamp circuit modeling",
                "features": [
                    "Tube preamp warmth",
                    "Solid-state transparency",
                    "Transformer coupling",
                    "Input impedance loading",
                    "Gain staging and headroom",
                    "Phase inversion",
                    "Pad attenuation",
                    "Phantom power modeling"
                ],
                "code": """
// Microphone Preamp Emulation
class MicPreampEmulator
{
public:
    enum PreampType
    {
        CleanSolidState, // API, Grace, SSL
        VintageTube,     // Neve, Universal Audio
        Transformer,     // Lundahl, Jensen iron
        FET             // JFET discrete design
    };
    
    void setPreampType(PreampType type)
    {
        preampType = type;
        
        switch (type)
        {
            case CleanSolidState:
                // Modern solid-state: clean, wide bandwidth
                saturationAmount = 0.05f;
                noiseFloor = -130.0f;
                harmonicContent = 0.001f; // Very low THD
                break;
            
            case VintageTube:
                // Tube warmth and even harmonics
                saturationAmount = 0.3f;
                noiseFloor = -115.0f;
                harmonicContent = 0.01f; // ~1% THD
                break;
            
            case Transformer:
                // Transformer coloration
                saturationAmount = 0.2f;
                noiseFloor = -120.0f;
                harmonicContent = 0.005f;
                break;
            
            case FET:
                // JFET: fast, colorful
                saturationAmount = 0.15f;
                noiseFloor = -125.0f;
                harmonicContent = 0.003f;
                break;
        }
    }
    
    float process(float input, float gainDb)
    {
        // Convert gain from dB to linear
        float gain = std::pow(10.0f, gainDb / 20.0f);
        
        // Apply input gain
        float amplified = input * gain;
        
        // Apply preamp coloration
        float colored = applyPreampCharacter(amplified);
        
        // Add circuit noise (inversely proportional to gain)
        float noise = generateCircuitNoise(gainDb);
        colored += noise;
        
        return colored;
    }
    
    float applyPreampCharacter(float input)
    {
        float output = input;
        
        switch (preampType)
        {
            case CleanSolidState:
                // Very linear, only clips at extremes
                if (std::abs(output) > 0.95f)
                {
                    output = std::tanh(output * 1.5f) * 0.9f;
                }
                break;
            
            case VintageTube:
                // Tube saturation: even harmonics (2nd, 4th)
                output = tubeSaturation(output);
                break;
            
            case Transformer:
                // Transformer saturation: core saturation at high levels
                output = transformerSaturation(output);
                break;
            
            case FET:
                // FET saturation: similar to tube but faster
                output = fetSaturation(output);
                break;
        }
        
        return output;
    }
    
    float tubeSaturation(float input)
    {
        // Tube harmonic generation (even harmonics)
        float output = input;
        
        // 2nd harmonic (warmth)
        output += input * input * 0.1f * saturationAmount;
        
        // Soft clipping
        output = std::tanh(output * (1.0f + saturationAmount));
        
        return output * 0.9f; // Compensate for gain
    }
    
    float transformerSaturation(float input)
    {
        // Transformer core saturation (gradual compression)
        float abs_input = std::abs(input);
        
        if (abs_input > 0.5f)
        {
            // Saturate gradually
            float over = abs_input - 0.5f;
            float compressed = 0.5f + std::tanh(over * 2.0f) * 0.3f;
            return (input > 0.0f ? 1.0f : -1.0f) * compressed;
        }
        
        return input;
    }
    
    float fetSaturation(float input)
    {
        // JFET saturation: odd harmonics
        float output = input;
        
        // 3rd harmonic
        output += std::sin(input * 3.0f) * 0.05f * saturationAmount;
        
        // Asymmetric clipping
        if (input > 0.0f)
        {
            output = std::tanh(output * 1.2f);
        }
        else
        {
            output = std::tanh(output * 1.4f);
        }
        
        return output * 0.85f;
    }
    
    float generateCircuitNoise(float gainDb)
    {
        // Circuit noise (Johnson-Nyquist thermal noise + amplifier noise)
        // More gain = less relative noise
        
        float noiseLinear = std::pow(10.0f, noiseFloor / 20.0f);
        
        // Noise decreases with gain (constant noise floor, higher signal)
        float gainLinear = std::pow(10.0f, gainDb / 20.0f);
        float relativeNoise = noiseLinear / std::max(1.0f, gainLinear * 0.1f);
        
        return (rand() / float(RAND_MAX) * 2.0f - 1.0f) * relativeNoise;
    }
    
    void setInputImpedance(float ohms)
    {
        // Microphone loading effect
        // Lower impedance = darker sound (for ribbons especially)
        inputImpedance = ohms;
    }
    
private:
    PreampType preampType = CleanSolidState;
    float saturationAmount = 0.0f;
    float noiseFloor = -130.0f;
    float harmonicContent = 0.0f;
    float inputImpedance = 1500.0f; // ohms
};
"""
            },
            
            "equalization_theory": {
                "description": "Equalization curves and filter theory",
                "features": [
                    "Parametric EQ with variable Q",
                    "Shelving filters (Baxandall design)",
                    "High-pass and low-pass filters",
                    "Bell filters for surgical cuts/boosts",
                    "Constant-Q vs proportional-Q",
                    "Filter bandwidth calculations",
                    "Phase response modeling",
                    "Group delay compensation"
                ],
                "code": """
// Professional Parametric Equalizer
class ParametricEqualizer
{
public:
    enum FilterType
    {
        Bell,        // Parametric bell (boost/cut)
        LowShelf,    // Baxandall low shelf
        HighShelf,   // Baxandall high shelf
        HighPass,    // High-pass filter
        LowPass,     // Low-pass filter
        Notch,       // Narrow notch filter
        AllPass      // Phase adjustment only
    };
    
    struct Band
    {
        FilterType type;
        float frequency;
        float gain;        // dB
        float q;           // Quality factor
        bool enabled;
        
        // Biquad coefficients
        float b0, b1, b2, a1, a2;
        
        // State variables (stereo)
        float z1L, z2L, z1OutL, z2OutL;
        float z1R, z2R, z1OutR, z2OutR;
    };
    
    void addBand(FilterType type, float freq, float gainDb, float q)
    {
        Band band;
        band.type = type;
        band.frequency = freq;
        band.gain = gainDb;
        band.q = q;
        band.enabled = true;
        
        calculateCoefficients(band);
        
        bands.push_back(band);
    }
    
    void calculateCoefficients(Band& band)
    {
        float omega = juce::MathConstants<float>::twoPi * band.frequency / sampleRate;
        float cosOmega = std::cos(omega);
        float sinOmega = std::sin(omega);
        float alpha = sinOmega / (2.0f * band.q);
        float A = std::pow(10.0f, band.gain / 40.0f); // Square root of linear gain
        
        switch (band.type)
        {
            case Bell:
            {
                // Parametric bell filter
                float norm = 1.0f / (1.0f + alpha / A);
                band.b0 = (1.0f + alpha * A) * norm;
                band.b1 = (-2.0f * cosOmega) * norm;
                band.b2 = (1.0f - alpha * A) * norm;
                band.a1 = band.b1;
                band.a2 = (1.0f - alpha / A) * norm;
                break;
            }
            
            case LowShelf:
            {
                // Baxandall-style low shelf
                float beta = std::sqrt(A) / band.q;
                float norm = 1.0f / ((A + 1.0f) + (A - 1.0f) * cosOmega + beta * sinOmega);
                
                band.b0 = A * ((A + 1.0f) - (A - 1.0f) * cosOmega + beta * sinOmega) * norm;
                band.b1 = 2.0f * A * ((A - 1.0f) - (A + 1.0f) * cosOmega) * norm;
                band.b2 = A * ((A + 1.0f) - (A - 1.0f) * cosOmega - beta * sinOmega) * norm;
                band.a1 = -2.0f * ((A - 1.0f) + (A + 1.0f) * cosOmega) * norm;
                band.a2 = ((A + 1.0f) + (A - 1.0f) * cosOmega - beta * sinOmega) * norm;
                break;
            }
            
            case HighShelf:
            {
                // Baxandall-style high shelf
                float beta = std::sqrt(A) / band.q;
                float norm = 1.0f / ((A + 1.0f) - (A - 1.0f) * cosOmega + beta * sinOmega);
                
                band.b0 = A * ((A + 1.0f) + (A - 1.0f) * cosOmega + beta * sinOmega) * norm;
                band.b1 = -2.0f * A * ((A - 1.0f) + (A + 1.0f) * cosOmega) * norm;
                band.b2 = A * ((A + 1.0f) + (A - 1.0f) * cosOmega - beta * sinOmega) * norm;
                band.a1 = 2.0f * ((A - 1.0f) - (A + 1.0f) * cosOmega) * norm;
                band.a2 = ((A + 1.0f) - (A - 1.0f) * cosOmega - beta * sinOmega) * norm;
                break;
            }
            
            case HighPass:
            {
                // High-pass filter (Butterworth)
                float norm = 1.0f / (1.0f + alpha);
                band.b0 = ((1.0f + cosOmega) / 2.0f) * norm;
                band.b1 = -(1.0f + cosOmega) * norm;
                band.b2 = band.b0;
                band.a1 = (-2.0f * cosOmega) * norm;
                band.a2 = (1.0f - alpha) * norm;
                break;
            }
            
            case LowPass:
            {
                // Low-pass filter (Butterworth)
                float norm = 1.0f / (1.0f + alpha);
                band.b0 = ((1.0f - cosOmega) / 2.0f) * norm;
                band.b1 = (1.0f - cosOmega) * norm;
                band.b2 = band.b0;
                band.a1 = (-2.0f * cosOmega) * norm;
                band.a2 = (1.0f - alpha) * norm;
                break;
            }
            
            case Notch:
            {
                // Notch filter (band reject)
                float norm = 1.0f / (1.0f + alpha);
                band.b0 = 1.0f * norm;
                band.b1 = (-2.0f * cosOmega) * norm;
                band.b2 = 1.0f * norm;
                band.a1 = band.b1;
                band.a2 = (1.0f - alpha) * norm;
                break;
            }
            
            case AllPass:
            {
                // All-pass filter (phase shift only)
                float norm = 1.0f / (1.0f + alpha);
                band.b0 = (1.0f - alpha) * norm;
                band.b1 = (-2.0f * cosOmega) * norm;
                band.b2 = (1.0f + alpha) * norm;
                band.a1 = band.b1;
                band.a2 = band.b0;
                break;
            }
        }
    }
    
    void processStereo(float& left, float& right)
    {
        for (auto& band : bands)
        {
            if (!band.enabled)
                continue;
            
            // Process left channel
            float outL = band.b0 * left + band.b1 * band.z1L + band.b2 * band.z2L
                       - band.a1 * band.z1OutL - band.a2 * band.z2OutL;
            
            band.z2L = band.z1L;
            band.z1L = left;
            band.z2OutL = band.z1OutL;
            band.z1OutL = outL;
            
            // Process right channel
            float outR = band.b0 * right + band.b1 * band.z1R + band.b2 * band.z2R
                       - band.a1 * band.z1OutR - band.a2 * band.z2OutR;
            
            band.z2R = band.z1R;
            band.z1R = right;
            band.z2OutR = band.z1OutR;
            band.z1OutR = outR;
            
            left = outL;
            right = outR;
        }
    }
    
    float calculateBandwidth(float q)
    {
        // Convert Q to bandwidth in octaves
        // BW = 2 * sinh^-1(1/(2Q)) / ln(2)
        return 2.0f * std::asinh(1.0f / (2.0f * q)) / std::log(2.0f);
    }
    
private:
    float sampleRate = 48000.0f;
    std::vector<Band> bands;
};
"""
            },
            
            "dynamics_processing": {
                "description": "Advanced dynamics processing techniques",
                "features": [
                    "Compressor with RMS and peak detection",
                    "Limiter with lookahead",
                    "Gate with hysteresis",
                    "Expander for dynamic range increase",
                    "De-esser for sibilance control",
                    "Multiband dynamics",
                    "Sidechain filtering",
                    "Envelope followers"
                ],
                "code": """
// Professional Dynamics Processor
class DynamicsProcessor
{
public:
    enum DetectionMode
    {
        Peak,        // Instantaneous peak
        RMS,         // RMS (average power)
        TruePeak     // Intersample peak detection
    };
    
    enum ProcessorType
    {
        Compressor,
        Limiter,
        Gate,
        Expander,
        DeEsser
    };
    
    void configure(ProcessorType type, float thresholdDb, float ratio,
                  float attackMs, float releaseMs)
    {
        this->type = type;
        this->threshold = std::pow(10.0f, thresholdDb / 20.0f);
        this->ratio = ratio;
        
        // Convert time constants to coefficients
        attackCoeff = std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
    }
    
    float process(float input, DetectionMode detection)
    {
        // Detect input level
        float level = detectLevel(input, detection);
        
        // Calculate gain reduction
        float gainReduction = calculateGainReduction(level);
        
        // Smooth gain changes (ballistics)
        float smoothed = smoothGainReduction(gainReduction);
        
        // Apply gain reduction
        return input * smoothed;
    }
    
    float detectLevel(float input, DetectionMode detection)
    {
        float level = 0.0f;
        
        switch (detection)
        {
            case Peak:
                // Instantaneous peak
                level = std::abs(input);
                break;
            
            case RMS:
                // RMS detection (300ms window typical)
                float squared = input * input;
                rmsAccumulator = 0.99f * rmsAccumulator + 0.01f * squared;
                level = std::sqrt(rmsAccumulator);
                break;
            
            case TruePeak:
                // True peak with oversampling
                level = std::abs(input); // Simplified
                break;
        }
        
        return level;
    }
    
    float calculateGainReduction(float level)
    {
        float gainReduction = 1.0f;
        
        switch (type)
        {
            case Compressor:
                if (level > threshold)
                {
                    // Standard compression curve
                    float over = level / threshold;
                    float compressed = std::pow(over, 1.0f / ratio);
                    gainReduction = compressed * threshold / level;
                }
                break;
            
            case Limiter:
                if (level > threshold)
                {
                    // Brick-wall limiting (infinite ratio)
                    gainReduction = threshold / level;
                }
                break;
            
            case Gate:
                if (level < threshold)
                {
                    // Gate: reduce level below threshold
                    float range = 60.0f; // dB reduction
                    gainReduction = std::pow(10.0f, -range / 20.0f);
                }
                break;
            
            case Expander:
                if (level < threshold)
                {
                    // Expansion: increase dynamic range
                    float under = threshold / level;
                    float expanded = std::pow(under, ratio - 1.0f);
                    gainReduction = 1.0f / expanded;
                }
                break;
            
            case DeEsser:
                // De-esser works on high frequencies only
                if (level > threshold)
                {
                    float over = level / threshold;
                    float compressed = std::pow(over, 1.0f / 4.0f); // High ratio
                    gainReduction = compressed * threshold / level;
                }
                break;
        }
        
        return gainReduction;
    }
    
    float smoothGainReduction(float targetGain)
    {
        // Attack/release ballistics
        float coeff = (targetGain < envelope) ? attackCoeff : releaseCoeff;
        envelope = coeff * envelope + (1.0f - coeff) * targetGain;
        
        return envelope;
    }
    
    void setLookahead(float ms)
    {
        // Lookahead buffer for limiter
        lookaheadSamples = static_cast<int>(ms * 0.001f * sampleRate);
    }
    
    void setSidechainFilter(float highPassFreq)
    {
        // Filter sidechain to detect specific frequency range
        sidechainHPF = highPassFreq;
    }
    
private:
    ProcessorType type = Compressor;
    DetectionMode detectionMode = RMS;
    
    float sampleRate = 48000.0f;
    float threshold = 0.5f;
    float ratio = 4.0f;
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    
    float envelope = 1.0f;
    float rmsAccumulator = 0.0f;
    
    int lookaheadSamples = 0;
    float sidechainHPF = 0.0f;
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
