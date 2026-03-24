"""
Microphone Noise Analysis Knowledge Base
Contains microphone noise characteristics and measurement techniques
"""

class MicrophoneNoiseAnalysisKnowledgeBase:
    """Knowledge base for microphone noise measurement and modeling"""
    
    def __init__(self):
        self.knowledge = {
            "noise_measurement": {
                "description": "Microphone noise floor measurement and analysis",
                "features": [
                    "A-weighted noise measurement",
                    "ITU-R 468 weighting",
                    "Equivalent noise level (ENL)",
                    "Signal-to-noise ratio calculation",
                    "Self-noise spectrum analysis",
                    "Dynamic range measurement",
                    "Noise density calculation",
                    "Thermal noise modeling"
                ],
                "code": """
// Microphone Noise Analyzer
class MicrophoneNoiseAnalyzer
{
public:
    enum WeightingCurve
    {
        AWeighted,   // IEC 61672 - general audio
        CWeighted,   // Flat response for high levels
        ITU_R_468    // Broadcasting/professional
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        initializeWeightingFilters();
        resetAccumulators();
    }
    
    void initializeWeightingFilters()
    {
        // A-weighting filter coefficients
        // Approximates human hearing sensitivity curve
        // De-emphasizes low and very high frequencies
        
        float f1 = 20.6f;  // Hz
        float f2 = 107.7f;
        float f3 = 737.9f;
        float f4 = 12194.0f;
        
        // Pre-compute filter parameters
        calculateAWeightingCoefficients();
    }
    
    void calculateAWeightingCoefficients()
    {
        // A-weighting transfer function:
        // H(f) = (12194^2 * f^4) / 
        //        ((f^2 + 20.6^2) * sqrt((f^2 + 107.7^2)(f^2 + 737.9^2)) * (f^2 + 12194^2))
        
        // Implemented as cascade of filters
        // High-pass at 20.6 Hz (2nd order)
        // High-pass at 12.2 kHz (2nd order)
        // Peaking filters at 107.7 Hz and 737.9 Hz
    }
    
    float measureNoiseFloor(const juce::AudioBuffer<float>& buffer, WeightingCurve curve)
    {
        float sumSquared = 0.0f;
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < numSamples; ++i)
            {
                float sample = buffer.getSample(ch, i);
                
                // Apply weighting filter
                float weighted = applyWeighting(sample, curve);
                
                sumSquared += weighted * weighted;
            }
        }
        
        // RMS calculation
        float rms = std::sqrt(sumSquared / (numSamples * buffer.getNumChannels()));
        
        // Convert to dBu (0 dBu = 0.775V RMS)
        float dBu = 20.0f * std::log10(rms / 0.775f);
        
        return dBu;
    }
    
    float applyWeighting(float input, WeightingCurve curve)
    {
        float output = input;
        
        switch (curve)
        {
            case AWeighted:
                output = applyAWeighting(input);
                break;
            
            case CWeighted:
                output = applyCWeighting(input);
                break;
            
            case ITU_R_468:
                output = applyITUR468Weighting(input);
                break;
        }
        
        return output;
    }
    
    float applyAWeighting(float input)
    {
        // Cascade of filters for A-weighting
        // Stage 1: High-pass at 20.6 Hz (removes DC and infrasonic)
        float stage1 = applyHighPass(input, 20.6f, 0);
        
        // Stage 2: High-pass at 20.6 Hz again (2nd order = 12dB/octave)
        float stage2 = applyHighPass(stage1, 20.6f, 1);
        
        // Stage 3: Low-pass at 12.2 kHz
        float stage3 = applyLowPass(stage2, 12194.0f, 0);
        
        // Stage 4: Low-pass at 12.2 kHz again
        float stage4 = applyLowPass(stage3, 12194.0f, 1);
        
        // Stage 5: Peaking compensation at midrange
        float stage5 = applyMidrangeCompensation(stage4);
        
        return stage5;
    }
    
    float applyHighPass(float input, float frequency, int stage)
    {
        // Simple 1-pole high-pass filter
        float omega = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float alpha = 1.0f / (1.0f + std::tan(omega / 2.0f));
        
        float output = alpha * (hpState[stage] + input - hpPrevInput[stage]);
        hpState[stage] = output;
        hpPrevInput[stage] = input;
        
        return output;
    }
    
    float applyLowPass(float input, float frequency, int stage)
    {
        // Simple 1-pole low-pass filter
        float RC = 1.0f / (juce::MathConstants<float>::twoPi * frequency);
        float dt = 1.0f / sampleRate;
        float alpha = dt / (RC + dt);
        
        lpState[stage] = alpha * input + (1.0f - alpha) * lpState[stage];
        return lpState[stage];
    }
    
    float applyMidrangeCompensation(float input)
    {
        // Peaking filters at 107.7 Hz and 737.9 Hz
        // These compensate for the shape of the A-weighting curve
        return input * 1.2f; // Simplified
    }
    
    float applyCWeighting(float input)
    {
        // C-weighting: nearly flat, only rolls off at extremes
        float hp = applyHighPass(input, 31.5f, 0);
        float lp = applyLowPass(hp, 8000.0f, 0);
        return lp;
    }
    
    float applyITUR468Weighting(float input)
    {
        // ITU-R 468 weighting curve
        // Peak around 6.3 kHz (+12 dB)
        // Used for professional broadcasting measurements
        
        // High-pass below 31.5 Hz
        float hp = applyHighPass(input, 31.5f, 0);
        
        // Presence boost at 6.3 kHz
        float boosted = hp * 2.5f; // +8dB approximation
        
        // Roll-off above 12 kHz
        float output = applyLowPass(boosted, 12000.0f, 1);
        
        return output;
    }
    
    float calculateSNR(float signalLevel, float noiseLevel)
    {
        // Signal-to-Noise Ratio in dB
        return signalLevel - noiseLevel;
    }
    
    float calculateDynamicRange(float maxSPL, float noiseFloor)
    {
        // Dynamic range: difference between max SPL and noise floor
        return maxSPL - noiseFloor;
    }
    
    void analyzeNoiseSpectrum(const juce::AudioBuffer<float>& buffer,
                             std::vector<float>& spectrum)
    {
        // FFT-based spectral analysis of noise
        const int fftSize = 2048;
        std::vector<float> fftData(fftSize * 2, 0.0f);
        
        // Copy buffer to FFT input
        for (int i = 0; i < std::min(fftSize, buffer.getNumSamples()); ++i)
        {
            fftData[i * 2] = buffer.getSample(0, i);
        }
        
        // Perform FFT
        // juce::dsp::FFT fft(std::log2(fftSize));
        // fft.performRealOnlyForwardTransform(fftData.data());
        
        // Convert to magnitude spectrum
        spectrum.resize(fftSize / 2);
        for (int i = 0; i < fftSize / 2; ++i)
        {
            float real = fftData[i * 2];
            float imag = fftData[i * 2 + 1];
            spectrum[i] = std::sqrt(real * real + imag * imag);
        }
    }
    
private:
    float sampleRate = 48000.0f;
    
    // Filter states for weighting curves
    std::array<float, 4> hpState{};
    std::array<float, 4> hpPrevInput{};
    std::array<float, 4> lpState{};
    
    void resetAccumulators()
    {
        hpState.fill(0.0f);
        hpPrevInput.fill(0.0f);
        lpState.fill(0.0f);
    }
};
"""
            },
            
            "thermal_noise": {
                "description": "Johnson-Nyquist thermal noise modeling",
                "features": [
                    "Thermal noise voltage calculation",
                    "Resistance-dependent noise",
                    "Bandwidth limiting",
                    "Temperature effects",
                    "Noise power spectral density",
                    "Pink noise generation (1/f)",
                    "White noise generation",
                    "Gaussian noise distribution"
                ],
                "code": """
// Thermal Noise Generator
class ThermalNoiseGenerator
{
public:
    enum NoiseType
    {
        White,   // Constant power spectral density
        Pink,    // 1/f (3 dB/octave rolloff)
        Brown,   // 1/f^2 (6 dB/octave rolloff)
        Thermal  // Johnson-Nyquist thermal noise
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Initialize pink noise filter coefficients (Voss-McCartney)
        initializePinkNoiseFilters();
    }
    
    void initializePinkNoiseFilters()
    {
        // Pink noise requires multiple octave filters
        // Each filter contributes 1 bit of random value
        for (int i = 0; i < 16; ++i)
        {
            pinkNoiseState[i] = 0.0f;
        }
    }
    
    float generateThermalNoise(float resistance, float temperature, float bandwidth)
    {
        // Johnson-Nyquist thermal noise formula:
        // V_rms = sqrt(4 * k * T * R * B)
        // where:
        //   k = Boltzmann constant (1.38e-23 J/K)
        //   T = Temperature (Kelvin)
        //   R = Resistance (Ohms)
        //   B = Bandwidth (Hz)
        
        const float k = 1.38e-23f; // Boltzmann constant
        
        float noiseVoltageRMS = std::sqrt(4.0f * k * temperature * resistance * bandwidth);
        
        // Generate Gaussian-distributed random sample
        float gaussian = generateGaussian();
        
        return gaussian * noiseVoltageRMS;
    }
    
    float generateGaussian()
    {
        // Box-Muller transform for Gaussian distribution
        static bool hasSpare = false;
        static float spare;
        
        if (hasSpare)
        {
            hasSpare = false;
            return spare;
        }
        
        hasSpare = true;
        
        float u, v, s;
        do
        {
            u = (rand() / float(RAND_MAX)) * 2.0f - 1.0f;
            v = (rand() / float(RAND_MAX)) * 2.0f - 1.0f;
            s = u * u + v * v;
        } while (s >= 1.0f || s == 0.0f);
        
        s = std::sqrt(-2.0f * std::log(s) / s);
        spare = v * s;
        
        return u * s;
    }
    
    float generate(NoiseType type, float amplitude = 1.0f)
    {
        float noise = 0.0f;
        
        switch (type)
        {
            case White:
                noise = generateWhiteNoise();
                break;
            
            case Pink:
                noise = generatePinkNoise();
                break;
            
            case Brown:
                noise = generateBrownNoise();
                break;
            
            case Thermal:
                // Typical microphone circuit values
                noise = generateThermalNoise(200.0f, 293.0f, 20000.0f);
                break;
        }
        
        return noise * amplitude;
    }
    
    float generateWhiteNoise()
    {
        // Uniform random between -1 and +1
        return (rand() / float(RAND_MAX)) * 2.0f - 1.0f;
    }
    
    float generatePinkNoise()
    {
        // Voss-McCartney algorithm for pink noise (1/f spectrum)
        // Sum several octave-spaced white noise generators
        
        static int counter = 0;
        counter++;
        
        float sum = 0.0f;
        
        // Update filters based on bit pattern of counter
        for (int i = 0; i < 16; ++i)
        {
            int mask = 1 << i;
            if ((counter & mask) == 0)
            {
                pinkNoiseState[i] = generateWhiteNoise();
            }
            sum += pinkNoiseState[i];
        }
        
        return sum / 16.0f; // Normalize
    }
    
    float generateBrownNoise()
    {
        // Brown noise: integrate white noise
        float white = generateWhiteNoise();
        brownNoiseAccumulator += white * 0.02f;
        
        // Prevent drift
        brownNoiseAccumulator *= 0.9999f;
        
        return brownNoiseAccumulator;
    }
    
    void setNoiseColor(float lowFreqGain, float highFreqGain)
    {
        // Shape noise spectrum with low/high shelf filters
        this->lowFreqGain = lowFreqGain;
        this->highFreqGain = highFreqGain;
    }
    
    float calculateNoisePowerSpectralDensity(float noiseVoltage, float bandwidth)
    {
        // PSD in V^2/Hz
        float noisePower = noiseVoltage * noiseVoltage;
        return noisePower / bandwidth;
    }
    
private:
    float sampleRate = 48000.0f;
    std::array<float, 16> pinkNoiseState{};
    float brownNoiseAccumulator = 0.0f;
    float lowFreqGain = 1.0f;
    float highFreqGain = 1.0f;
};
"""
            },
            
            "preamp_noise": {
                "description": "Preamplifier noise modeling and optimization",
                "features": [
                    "Input-referred noise",
                    "Equivalent input noise (EIN)",
                    "Noise figure calculation",
                    "Gain vs noise tradeoff",
                    "Common-mode rejection ratio (CMRR)",
                    "Power supply rejection ratio (PSRR)",
                    "Op-amp noise models",
                    "Phantom power noise"
                ],
                "code": """
// Preamplifier Noise Model
class PreampNoiseModel
{
public:
    struct NoiseParameters
    {
        float inputNoiseVoltage;    // nV/sqrt(Hz)
        float inputNoiseCurrent;    // pA/sqrt(Hz)
        float cornerFrequency;      // Hz (1/f noise corner)
        float cmrr;                 // dB (Common-Mode Rejection Ratio)
        float psrr;                 // dB (Power Supply Rejection Ratio)
    };
    
    void setPreampParameters(const NoiseParameters& params)
    {
        this->params = params;
    }
    
    float calculateEIN(float sourceImpedance, float gain)
    {
        // Equivalent Input Noise (EIN) in dBu
        // EIN accounts for all noise sources referred to the input
        
        // Thermal noise of source impedance
        float thermalNoise = calculateThermalNoiseVoltage(sourceImpedance, 20000.0f);
        
        // Preamp voltage noise
        float voltageNoise = params.inputNoiseVoltage * std::sqrt(20000.0f); // Over 20kHz BW
        
        // Preamp current noise (voltage drop across source impedance)
        float currentNoise = params.inputNoiseCurrent * 1e-12f * sourceImpedance * 
                            std::sqrt(20000.0f);
        
        // Sum noise sources (uncorrelated, so sum squares)
        float totalNoiseSquared = thermalNoise * thermalNoise +
                                 voltageNoise * voltageNoise +
                                 currentNoise * currentNoise;
        
        float totalNoise = std::sqrt(totalNoiseSquared);
        
        // Convert to dBu (0 dBu = 0.775V)
        float ein = 20.0f * std::log10(totalNoise / 0.775f);
        
        return ein;
    }
    
    float calculateThermalNoiseVoltage(float resistance, float bandwidth)
    {
        // Johnson noise: V = sqrt(4 * k * T * R * B)
        const float k = 1.38e-23f;
        const float T = 293.0f; // 20°C
        
        return std::sqrt(4.0f * k * T * resistance * bandwidth);
    }
    
    float calculateNoiseFigure(float sourceImpedance)
    {
        // Noise Figure: ratio of output SNR to input SNR
        // NF = 1 + (V_n^2 + (I_n * R_s)^2) / (4 * k * T * R_s * B)
        
        float thermalNoise = calculateThermalNoiseVoltage(sourceImpedance, 1.0f); // Per Hz
        float voltageNoise = params.inputNoiseVoltage * 1e-9f; // Convert nV to V
        float currentNoiseVoltage = params.inputNoiseCurrent * 1e-12f * sourceImpedance;
        
        float preampNoiseSquared = voltageNoise * voltageNoise + 
                                  currentNoiseVoltage * currentNoiseVoltage;
        float thermalNoiseSquared = thermalNoise * thermalNoise;
        
        float noiseFigure = 1.0f + (preampNoiseSquared / thermalNoiseSquared);
        
        // Convert to dB
        return 10.0f * std::log10(noiseFigure);
    }
    
    float optimizeSourceImpedance()
    {
        // Find source impedance that minimizes noise figure
        // Optimal R_s = V_n / I_n
        
        float voltageNoise = params.inputNoiseVoltage * 1e-9f;
        float currentNoise = params.inputNoiseCurrent * 1e-12f;
        
        return voltageNoise / currentNoise;
    }
    
    float process(float input, float gain)
    {
        // Add preamp noise to signal
        
        // Generate white noise base
        float white = (rand() / float(RAND_MAX)) * 2.0f - 1.0f;
        
        // Apply 1/f noise below corner frequency
        float noise = white;
        if (currentFrequency < params.cornerFrequency)
        {
            float oneOverF = std::sqrt(params.cornerFrequency / std::max(1.0f, currentFrequency));
            noise *= oneOverF;
        }
        
        // Scale by input noise voltage
        float noiseVoltage = noise * params.inputNoiseVoltage * 1e-9f;
        
        // Apply gain
        float gainLinear = std::pow(10.0f, gain / 20.0f);
        float output = (input + noiseVoltage) * gainLinear;
        
        // Add output-stage noise (much smaller after gain)
        float outputNoise = white * 1e-9f; // 1 nV output noise
        
        return output + outputNoise;
    }
    
    float applyCMRR(float commonMode, float differentialMode)
    {
        // Common-Mode Rejection Ratio
        // Attenuates common-mode signals
        
        float cmrrLinear = std::pow(10.0f, params.cmrr / 20.0f);
        float commonModeRejected = commonMode / cmrrLinear;
        
        return differentialMode + commonModeRejected;
    }
    
    float applyPSRR(float signal, float powerSupplyNoise)
    {
        // Power Supply Rejection Ratio
        // Attenuates power supply noise
        
        float psrrLinear = std::pow(10.0f, params.psrr / 20.0f);
        float psNoiseRejected = powerSupplyNoise / psrrLinear;
        
        return signal + psNoiseRejected;
    }
    
private:
    NoiseParameters params;
    float currentFrequency = 1000.0f;
};
"""
            },
            
            "noise_reduction": {
                "description": "Noise reduction algorithms and techniques",
                "features": [
                    "Spectral subtraction",
                    "Wiener filtering",
                    "Noise gate with hysteresis",
                    "Adaptive noise cancellation",
                    "Noise profiling",
                    "Transient preservation",
                    "Frequency-dependent gating",
                    "Musical noise suppression"
                ],
                "code": """
// Advanced Noise Reduction
class NoiseReduction
{
public:
    enum Algorithm
    {
        SpectralSubtraction,
        WienerFilter,
        AdaptiveGate,
        SpectralGate
    };
    
    void prepare(float sampleRate, int fftSize)
    {
        this->sampleRate = sampleRate;
        this->fftSize = fftSize;
        
        // Initialize noise profile (learned during silence)
        noiseProfile.resize(fftSize / 2, 0.0f);
        noiseProfileLearned = false;
    }
    
    void learnNoiseProfile(const juce::AudioBuffer<float>& noiseBuffer)
    {
        // Analyze noise-only section to build noise profile
        std::vector<float> spectrum;
        analyzeSpectrum(noiseBuffer, spectrum);
        
        // Average multiple frames for robust profile
        for (size_t i = 0; i < noiseProfile.size(); ++i)
        {
            noiseProfile[i] = 0.9f * noiseProfile[i] + 0.1f * spectrum[i];
        }
        
        noiseProfileLearned = true;
    }
    
    void process(juce::AudioBuffer<float>& buffer, Algorithm algorithm, float amount)
    {
        if (!noiseProfileLearned)
        {
            // Learn noise profile from first few frames if not set
            learnNoiseProfile(buffer);
            return;
        }
        
        switch (algorithm)
        {
            case SpectralSubtraction:
                applySpectralSubtraction(buffer, amount);
                break;
            
            case WienerFilter:
                applyWienerFilter(buffer, amount);
                break;
            
            case AdaptiveGate:
                applyAdaptiveGate(buffer, amount);
                break;
            
            case SpectralGate:
                applySpectralGate(buffer, amount);
                break;
        }
    }
    
    void applySpectralSubtraction(juce::AudioBuffer<float>& buffer, float amount)
    {
        // Spectral subtraction: subtract noise spectrum from signal spectrum
        
        std::vector<float> fftData(fftSize * 2, 0.0f);
        
        // Forward FFT
        for (int i = 0; i < std::min(fftSize, buffer.getNumSamples()); ++i)
        {
            fftData[i * 2] = buffer.getSample(0, i);
        }
        
        // Would perform FFT here
        // juce::dsp::FFT fft(std::log2(fftSize));
        // fft.performRealOnlyForwardTransform(fftData.data());
        
        // Subtract noise profile with oversubtraction factor
        float oversubtraction = 1.5f;
        for (int i = 0; i < fftSize / 2; ++i)
        {
            float real = fftData[i * 2];
            float imag = fftData[i * 2 + 1];
            float magnitude = std::sqrt(real * real + imag * imag);
            float phase = std::atan2(imag, real);
            
            // Subtract noise estimate
            float cleanMagnitude = std::max(0.0f, 
                magnitude - oversubtraction * noiseProfile[i] * amount);
            
            // Reconstruct
            fftData[i * 2] = cleanMagnitude * std::cos(phase);
            fftData[i * 2 + 1] = cleanMagnitude * std::sin(phase);
        }
        
        // Inverse FFT
        // fft.performRealOnlyInverseTransform(fftData.data());
        
        // Copy back
        for (int i = 0; i < std::min(fftSize, buffer.getNumSamples()); ++i)
        {
            buffer.setSample(0, i, fftData[i * 2] / fftSize);
        }
    }
    
    void applyWienerFilter(juce::AudioBuffer<float>& buffer, float amount)
    {
        // Wiener filtering: optimal linear filter for noise reduction
        // H(f) = 1 - (N(f) / S(f))
        
        std::vector<float> spectrum;
        analyzeSpectrum(buffer, spectrum);
        
        for (size_t i = 0; i < spectrum.size(); ++i)
        {
            float snr = spectrum[i] / std::max(0.001f, noiseProfile[i]);
            float gain = std::max(0.0f, 1.0f - 1.0f / snr);
            
            // Blend with original based on amount
            gain = 1.0f - (1.0f - gain) * amount;
            
            // Apply gain (would be done in frequency domain)
            // spectrum[i] *= gain;
        }
    }
    
    void applyAdaptiveGate(juce::AudioBuffer<float>& buffer, float amount)
    {
        // Time-domain gating with adaptive threshold
        
        float threshold = calculateAdaptiveThreshold(buffer);
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float sample = buffer.getSample(ch, i);
                float level = std::abs(sample);
                
                if (level < threshold)
                {
                    // Gate: reduce level by amount
                    sample *= (1.0f - amount);
                }
                
                buffer.setSample(ch, i, sample);
            }
        }
    }
    
    void applySpectralGate(juce::AudioBuffer<float>& buffer, float amount)
    {
        // Frequency-dependent gating
        // Each frequency bin is gated independently
        
        std::vector<float> spectrum;
        analyzeSpectrum(buffer, spectrum);
        
        for (size_t i = 0; i < spectrum.size(); ++i)
        {
            float threshold = noiseProfile[i] * 1.5f; // 1.5x noise floor
            
            if (spectrum[i] < threshold)
            {
                // Gate this frequency bin
                spectrum[i] *= (1.0f - amount);
            }
        }
    }
    
    float calculateAdaptiveThreshold(const juce::AudioBuffer<float>& buffer)
    {
        // Calculate adaptive threshold based on recent noise floor
        float rms = buffer.getRMSLevel(0, 0, buffer.getNumSamples());
        return rms * 0.5f; // Threshold at 50% of RMS
    }
    
    void analyzeSpectrum(const juce::AudioBuffer<float>& buffer,
                        std::vector<float>& spectrum)
    {
        spectrum.resize(fftSize / 2);
        
        // FFT analysis
        std::vector<float> fftData(fftSize * 2, 0.0f);
        
        for (int i = 0; i < std::min(fftSize, buffer.getNumSamples()); ++i)
        {
            fftData[i * 2] = buffer.getSample(0, i);
        }
        
        // Would perform FFT and extract magnitudes
        for (int i = 0; i < fftSize / 2; ++i)
        {
            float real = fftData[i * 2];
            float imag = fftData[i * 2 + 1];
            spectrum[i] = std::sqrt(real * real + imag * imag);
        }
    }
    
private:
    float sampleRate = 48000.0f;
    int fftSize = 2048;
    std::vector<float> noiseProfile;
    bool noiseProfileLearned = false;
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
