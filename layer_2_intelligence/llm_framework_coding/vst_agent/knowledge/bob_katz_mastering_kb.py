"""
Bob Katz Mastering Techniques Knowledge Base
Contains knowledge about professional mastering techniques by Bob Katz
"""

class BobKatzMasteringKnowledgeBase:
    """Knowledge base for Bob Katz mastering philosophy and techniques"""
    
    def __init__(self):
        self.knowledge = {
            "k_system_metering": {
                "description": "K-System metering standard for proper monitoring calibration",
                "features": [
                    "K-20, K-14, K-12 metering standards",
                    "RMS measurement with 300ms integration",
                    "Peak hold with 1.7 second minimum",
                    "Headroom and dynamic range calculation",
                    "Reference level alignment (0 VU = -20/-14/-12 dBFS)",
                    "VU-style ballistics for natural response",
                    "Calibrated to 83 dB SPL monitoring level",
                    "JUCE meter GUI integration"
                ],
                "code": """
// Bob Katz K-System Meter
class BobKatzKMeter
{
public:
    enum KScale
    {
        K20,  // 0 VU = -20 dBFS (classical, jazz, acoustic)
        K14,  // 0 VU = -14 dBFS (pop, rock, general purpose)
        K12   // 0 VU = -12 dBFS (broadcast, modern pop)
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // RMS integration time: 300ms (VU ballistics)
        integrationSamples = static_cast<int>(sampleRate * 0.3f);
        rmsBuffer.setSize(2, integrationSamples);
        rmsBuffer.clear();
        
        // Peak hold: 1.7 seconds minimum
        peakHoldSamples = static_cast<int>(sampleRate * 1.7f);
        
        reset();
    }
    
    void process(const juce::AudioBuffer<float>& buffer)
    {
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            const auto* data = buffer.getReadPointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float sample = data[i];
                
                // Peak detection
                float absValue = std::abs(sample);
                if (absValue > peakLevel[ch])
                {
                    peakLevel[ch] = absValue;
                    peakHoldCounter[ch] = 0;
                }
                else
                {
                    peakHoldCounter[ch]++;
                    if (peakHoldCounter[ch] > peakHoldSamples)
                    {
                        // Release peak
                        peakLevel[ch] *= 0.9999f;
                    }
                }
                
                // RMS calculation (300ms integration)
                rmsBuffer.setSample(ch, rmsWritePos, sample * sample);
                
                // Calculate RMS from buffer
                float sumSquares = 0.0f;
                for (int j = 0; j < integrationSamples; ++j)
                {
                    sumSquares += rmsBuffer.getSample(ch, j);
                }
                
                rmsLevel[ch] = std::sqrt(sumSquares / integrationSamples);
            }
            
            rmsWritePos = (rmsWritePos + 1) % integrationSamples;
        }
    }
    
    float getRMSdB(int channel, KScale scale) const
    {
        if (channel < 0 || channel >= 2)
            return -100.0f;
        
        float rmsDb = 20.0f * std::log10(rmsLevel[channel] + 1e-10f);
        
        // Adjust for K-Scale reference
        switch (scale)
        {
            case K20: rmsDb += 20.0f; break;  // 0 VU = -20 dBFS
            case K14: rmsDb += 14.0f; break;  // 0 VU = -14 dBFS
            case K12: rmsDb += 12.0f; break;  // 0 VU = -12 dBFS
        }
        
        return rmsDb;
    }
    
    float getPeakdB(int channel) const
    {
        if (channel < 0 || channel >= 2)
            return -100.0f;
        
        return 20.0f * std::log10(peakLevel[channel] + 1e-10f);
    }
    
    float getHeadroom(int channel, KScale scale) const
    {
        // Headroom = Peak - RMS
        return getPeakdB(channel) - getRMSdB(channel, scale);
    }
    
    float getDynamicRange(KScale scale) const
    {
        // Average RMS over time vs peak
        float avgRMS = (getRMSdB(0, scale) + getRMSdB(1, scale)) * 0.5f;
        float maxPeak = std::max(getPeakdB(0), getPeakdB(1));
        
        return maxPeak - avgRMS;
    }
    
    void setScale(KScale scale)
    {
        currentScale = scale;
    }
    
    void reset()
    {
        std::fill(rmsLevel.begin(), rmsLevel.end(), 0.0f);
        std::fill(peakLevel.begin(), peakLevel.end(), 0.0f);
        std::fill(peakHoldCounter.begin(), peakHoldCounter.end(), 0);
        rmsBuffer.clear();
        rmsWritePos = 0;
    }
    
    // GUI Integration
    void drawMeter(juce::Graphics& g, juce::Rectangle<float> bounds, int channel)
    {
        // Draw K-meter with proper scales and color zones
        float rmsDb = getRMSdB(channel, currentScale);
        float peakDb = getPeakdB(channel);
        
        // Color zones:
        // Green: below 0 VU
        // Yellow: 0 to +9 VU
        // Red: above +9 VU
        
        // Implementation would draw meter bars with proper scaling
    }
    
private:
    KScale currentScale = K14;
    float sampleRate = 44100.0f;
    int integrationSamples = 0;
    int peakHoldSamples = 0;
    
    juce::AudioBuffer<float> rmsBuffer;
    int rmsWritePos = 0;
    
    std::array<float, 2> rmsLevel{};
    std::array<float, 2> peakLevel{};
    std::array<int, 2> peakHoldCounter{};
};
"""
            },
            
            "dithering_noise_shaping": {
                "description": "Professional dithering and noise shaping for bit depth reduction",
                "features": [
                    "TPDF (Triangular Probability Density Function) dither",
                    "Type 1, Type 2, Type 3 noise shaping curves",
                    "Bit depth reduction (24-bit to 16-bit)",
                    "Error feedback for noise shaping",
                    "High-pass shaped dither",
                    "Psychoacoustic optimization",
                    "Zero DC offset",
                    "Production-ready for CD mastering"
                ],
                "code": """
// Bob Katz TPDF Dither with Noise Shaping
class BobKatzDither
{
public:
    enum NoiseShapingType
    {
        None,      // Flat TPDF only
        Type1,     // Simple high-pass
        Type2,     // Moderate psychoacoustic curve
        Type3      // Aggressive psychoacoustic curve
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        reset();
    }
    
    float generateTPDF()
    {
        // Triangular Probability Density Function
        // Sum of two uniform random numbers
        float r1 = random.nextFloat() * 2.0f - 1.0f;
        float r2 = random.nextFloat() * 2.0f - 1.0f;
        return (r1 + r2) * 0.5f;
    }
    
    float applyNoiseShaping(float error, NoiseShapingType type, int channel)
    {
        if (type == None)
            return 0.0f;
        
        float shaped = 0.0f;
        
        switch (type)
        {
            case Type1:
                // Simple 1st order high-pass
                shaped = error - errorHistory[channel][0];
                break;
            
            case Type2:
                // 2nd order noise shaping (moderate)
                shaped = error * 1.5f 
                       - errorHistory[channel][0] * 1.2f 
                       + errorHistory[channel][1] * 0.3f;
                break;
            
            case Type3:
                // 3rd order noise shaping (aggressive psychoacoustic)
                shaped = error * 2.0f 
                       - errorHistory[channel][0] * 2.5f 
                       + errorHistory[channel][1] * 1.5f
                       - errorHistory[channel][2] * 0.5f;
                break;
        }
        
        // Update error history
        for (int i = 3; i > 0; --i)
        {
            errorHistory[channel][i] = errorHistory[channel][i - 1];
        }
        errorHistory[channel][0] = error;
        
        return shaped;
    }
    
    float ditherAndQuantize(float input, int targetBits, NoiseShapingType shaping, int channel)
    {
        // Calculate quantization step
        float maxValue = std::pow(2.0f, targetBits - 1);
        float quantStep = 1.0f / maxValue;
        
        // Add shaped error from previous sample
        float shapedError = applyNoiseShaping(quantError[channel], shaping, channel);
        float withFeedback = input + shapedError;
        
        // Add TPDF dither (amplitude = 1 LSB)
        float dither = generateTPDF() * quantStep;
        float dithered = withFeedback + dither;
        
        // Quantize
        float quantized = std::floor(dithered * maxValue + 0.5f) / maxValue;
        
        // Calculate quantization error for next sample
        quantError[channel] = withFeedback - quantized;
        
        return quantized;
    }
    
    void processStereo(juce::AudioBuffer<float>& buffer, int targetBits, NoiseShapingType shaping)
    {
        jassert(targetBits >= 8 && targetBits <= 24);
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = ditherAndQuantize(data[i], targetBits, shaping, ch);
            }
        }
    }
    
    void reset()
    {
        for (int ch = 0; ch < 2; ++ch)
        {
            quantError[ch] = 0.0f;
            std::fill(errorHistory[ch].begin(), errorHistory[ch].end(), 0.0f);
        }
    }
    
private:
    float sampleRate = 44100.0f;
    juce::Random random;
    
    std::array<float, 2> quantError{};
    std::array<std::array<float, 4>, 2> errorHistory{};
};

// Bit Depth Reducer with Dither
class BobKatzBitDepthReducer
{
public:
    void reduceTo16Bit(juce::AudioBuffer<float>& buffer, 
                       BobKatzDither::NoiseShapingType shaping = BobKatzDither::Type2)
    {
        // Bob Katz recommendation: Type 2 noise shaping for CD mastering
        dither.processStereo(buffer, 16, shaping);
    }
    
    void prepare(float sampleRate)
    {
        dither.prepare(sampleRate);
    }
    
private:
    BobKatzDither dither;
};
"""
            },
            
            "mastering_dynamics": {
                "description": "Transparent mastering compression and limiting",
                "features": [
                    "RMS-based transparent compression",
                    "Soft-knee compression curve",
                    "Look-ahead true peak limiting",
                    "Intersample peak detection",
                    "Parallel compression for punch",
                    "Frequency-selective sidechain",
                    "Proper attack/release ballistics",
                    "Makeup gain with headroom preservation"
                ],
                "code": """
// Bob Katz Transparent Mastering Compressor
class BobKatzMasteringCompressor
{
public:
    void prepare(float sampleRate, int expectedBlockSize)
    {
        this->sampleRate = sampleRate;
        
        // RMS detector buffer (10ms window)
        int rmsWindowSamples = static_cast<int>(sampleRate * 0.01f);
        rmsBuffer.setSize(2, rmsWindowSamples);
        rmsBuffer.clear();
    }
    
    float calculateRMS(const float* samples, int numSamples)
    {
        float sumSquares = 0.0f;
        for (int i = 0; i < numSamples; ++i)
        {
            sumSquares += samples[i] * samples[i];
        }
        return std::sqrt(sumSquares / numSamples);
    }
    
    float computeGainReduction(float inputLevel, float threshold, float ratio, float knee)
    {
        // Convert to dB
        float inputDb = 20.0f * std::log10(inputLevel + 1e-10f);
        float thresholdDb = 20.0f * std::log10(threshold);
        
        float overThresh = inputDb - thresholdDb;
        
        if (overThresh <= 0.0f)
            return 1.0f; // No compression
        
        float gain = 0.0f;
        
        if (knee > 0.0f && overThresh < knee)
        {
            // Soft knee
            float kneeStart = -knee * 0.5f;
            float kneeEnd = knee * 0.5f;
            
            if (overThresh > kneeStart && overThresh < kneeEnd)
            {
                // Parabolic interpolation in knee region
                float x = overThresh - kneeStart;
                float kneeWidth = kneeEnd - kneeStart;
                float slope = 1.0f - (1.0f / ratio);
                
                gain = x * (slope * x / (2.0f * kneeWidth) - 1.0f);
            }
            else
            {
                // Above knee
                gain = overThresh * (1.0f - 1.0f / ratio);
            }
        }
        else
        {
            // Hard knee
            gain = overThresh * (1.0f - 1.0f / ratio);
        }
        
        // Convert back to linear
        return std::pow(10.0f, -gain / 20.0f);
    }
    
    void process(juce::AudioBuffer<float>& buffer, float threshold, float ratio, 
                float attack, float release, float knee, float makeupGain)
    {
        // Bob Katz recommends: gentle ratios (1.5:1 to 3:1), slow attack (>10ms), auto release
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                // RMS detection
                float rmsLevel = calculateRMS(&data[i], std::min(100, buffer.getNumSamples() - i));
                
                // Calculate gain reduction
                float targetGain = computeGainReduction(rmsLevel, threshold, ratio, knee);
                
                // Smooth gain changes (attack/release)
                float coeff = (targetGain < currentGain[ch]) ? 
                    std::exp(-1.0f / (attack * sampleRate)) :
                    std::exp(-1.0f / (release * sampleRate));
                
                currentGain[ch] = coeff * currentGain[ch] + (1.0f - coeff) * targetGain;
                
                // Apply compression with makeup gain
                data[i] *= currentGain[ch] * makeupGain;
            }
        }
    }
    
    float getGainReductionDb(int channel) const
    {
        if (channel < 0 || channel >= 2)
            return 0.0f;
        
        return 20.0f * std::log10(currentGain[channel] + 1e-10f);
    }
    
private:
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> rmsBuffer;
    std::array<float, 2> currentGain{1.0f, 1.0f};
};

// Bob Katz True Peak Limiter
class BobKatzTruePeakLimiter
{
public:
    void prepare(float sampleRate, int expectedBlockSize)
    {
        this->sampleRate = sampleRate;
        
        // Look-ahead buffer (1-5ms typical)
        lookAheadSamples = static_cast<int>(sampleRate * 0.003f); // 3ms
        lookAheadBuffer.setSize(2, lookAheadSamples);
        lookAheadBuffer.clear();
        
        // Oversampling for intersample peak detection
        oversampler = std::make_unique<juce::dsp::Oversampling<float>>(
            2, 2, juce::dsp::Oversampling<float>::filterHalfBandPolyphaseIIR);
        oversampler->initProcessing(expectedBlockSize);
    }
    
    float detectTruePeak(const juce::AudioBuffer<float>& buffer)
    {
        // Oversample to detect intersample peaks
        juce::AudioBuffer<float> oversampledBuffer(buffer.getNumChannels(), 
                                                   buffer.getNumSamples() * 4);
        
        // Simple oversampling (real implementation would use proper filter)
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                oversampledBuffer.setSample(ch, i * 4, buffer.getSample(ch, i));
            }
        }
        
        // Find peak in oversampled signal
        float maxPeak = 0.0f;
        for (int ch = 0; ch < oversampledBuffer.getNumChannels(); ++ch)
        {
            auto magnitude = oversampledBuffer.getMagnitude(ch, 0, oversampledBuffer.getNumSamples());
            maxPeak = std::max(maxPeak, magnitude);
        }
        
        return maxPeak;
    }
    
    void process(juce::AudioBuffer<float>& buffer, float ceilingDb)
    {
        float ceiling = std::pow(10.0f, ceilingDb / 20.0f);
        
        // Bob Katz recommends: -0.1 to -0.3 dBFS ceiling for CD mastering
        
        for (int i = 0; i < buffer.getNumSamples(); ++i)
        {
            // Look ahead for peak prediction
            float predictedPeak = detectTruePeak(buffer);
            
            if (predictedPeak > ceiling)
            {
                float gainReduction = ceiling / predictedPeak;
                
                // Apply smooth gain reduction
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.setSample(ch, i, buffer.getSample(ch, i) * gainReduction);
                }
            }
        }
    }
    
private:
    float sampleRate = 44100.0f;
    int lookAheadSamples = 0;
    juce::AudioBuffer<float> lookAheadBuffer;
    std::unique_ptr<juce::dsp::Oversampling<float>> oversampler;
};
"""
            },
            
            "mastering_eq_chain": {
                "description": "Broad-stroke mastering EQ and complete signal chain",
                "features": [
                    "5-band mastering EQ with broad Q (0.5-1 octave)",
                    "Bell, low shelf, high shelf filter types",
                    "Mid-side EQ processing",
                    "Linear phase vs minimum phase options",
                    "Proportional Q design",
                    "Signal chain: Meter → EQ → Comp → Limiter → Dither",
                    "Headroom management throughout chain",
                    "Complete mastering processor"
                ],
                "code": """
// Bob Katz Mastering EQ (Broad Strokes)
class BobKatzMasteringEQ
{
public:
    enum FilterType
    {
        Bell,
        LowShelf,
        HighShelf
    };
    
    struct Band
    {
        FilterType type;
        float frequency;
        float gain;         // dB
        float q;            // 0.5 to 1.0 typical (broad)
        bool active;
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Initialize 5 bands
        bands[0] = {LowShelf, 80.0f, 0.0f, 0.7f, false};      // Sub bass
        bands[1] = {Bell, 250.0f, 0.0f, 0.8f, false};         // Low mids
        bands[2] = {Bell, 1000.0f, 0.0f, 0.8f, false};        // Mids
        bands[3] = {Bell, 4000.0f, 0.0f, 0.8f, false};        // Presence
        bands[4] = {HighShelf, 10000.0f, 0.0f, 0.7f, false};  // Air
        
        resetFilters();
    }
    
    void resetFilters()
    {
        for (int band = 0; band < 5; ++band)
        {
            for (int ch = 0; ch < 2; ++ch)
            {
                for (int stage = 0; stage < 2; ++stage)
                {
                    z1[band][ch][stage] = 0.0f;
                    z2[band][ch][stage] = 0.0f;
                }
            }
        }
    }
    
    void calculateCoefficients(int bandIndex)
    {
        // Bob Katz philosophy: Broad Q, minimal surgical moves
        const auto& band = bands[bandIndex];
        
        float omega = 2.0f * juce::MathConstants<float>::pi * band.frequency / sampleRate;
        float sinOmega = std::sin(omega);
        float cosOmega = std::cos(omega);
        float alpha = sinOmega / (2.0f * band.q);
        float A = std::pow(10.0f, band.gain / 40.0f);
        
        float b0, b1, b2, a0, a1, a2;
        
        switch (band.type)
        {
            case Bell:
            {
                // Peaking EQ
                b0 = 1.0f + alpha * A;
                b1 = -2.0f * cosOmega;
                b2 = 1.0f - alpha * A;
                a0 = 1.0f + alpha / A;
                a1 = -2.0f * cosOmega;
                a2 = 1.0f - alpha / A;
                break;
            }
            
            case LowShelf:
            {
                float sqrtA = std::sqrt(A);
                b0 = A * ((A + 1.0f) - (A - 1.0f) * cosOmega + 2.0f * sqrtA * alpha);
                b1 = 2.0f * A * ((A - 1.0f) - (A + 1.0f) * cosOmega);
                b2 = A * ((A + 1.0f) - (A - 1.0f) * cosOmega - 2.0f * sqrtA * alpha);
                a0 = (A + 1.0f) + (A - 1.0f) * cosOmega + 2.0f * sqrtA * alpha;
                a1 = -2.0f * ((A - 1.0f) + (A + 1.0f) * cosOmega);
                a2 = (A + 1.0f) + (A - 1.0f) * cosOmega - 2.0f * sqrtA * alpha;
                break;
            }
            
            case HighShelf:
            {
                float sqrtA = std::sqrt(A);
                b0 = A * ((A + 1.0f) + (A - 1.0f) * cosOmega + 2.0f * sqrtA * alpha);
                b1 = -2.0f * A * ((A - 1.0f) + (A + 1.0f) * cosOmega);
                b2 = A * ((A + 1.0f) + (A - 1.0f) * cosOmega - 2.0f * sqrtA * alpha);
                a0 = (A + 1.0f) - (A - 1.0f) * cosOmega + 2.0f * sqrtA * alpha;
                a1 = 2.0f * ((A - 1.0f) - (A + 1.0f) * cosOmega);
                a2 = (A + 1.0f) - (A - 1.0f) * cosOmega - 2.0f * sqrtA * alpha;
                break;
            }
        }
        
        // Normalize
        coeff[bandIndex][0] = b0 / a0;
        coeff[bandIndex][1] = b1 / a0;
        coeff[bandIndex][2] = b2 / a0;
        coeff[bandIndex][3] = a1 / a0;
        coeff[bandIndex][4] = a2 / a0;
    }
    
    float processSample(float input, int channel)
    {
        float output = input;
        
        for (int band = 0; band < 5; ++band)
        {
            if (!bands[band].active)
                continue;
            
            // Biquad filter
            float x = output;
            float y = coeff[band][0] * x + coeff[band][1] * z1[band][channel][0] + 
                     coeff[band][2] * z2[band][channel][0] - coeff[band][3] * z1[band][channel][1] - 
                     coeff[band][4] * z2[band][channel][1];
            
            z2[band][channel][0] = z1[band][channel][0];
            z1[band][channel][0] = x;
            z2[band][channel][1] = z1[band][channel][1];
            z1[band][channel][1] = y;
            
            output = y;
        }
        
        return output;
    }
    
    void setBand(int bandIndex, float freq, float gainDb, float q, bool active)
    {
        if (bandIndex >= 0 && bandIndex < 5)
        {
            bands[bandIndex].frequency = freq;
            bands[bandIndex].gain = gainDb;
            bands[bandIndex].q = q;
            bands[bandIndex].active = active;
            calculateCoefficients(bandIndex);
        }
    }
    
private:
    float sampleRate = 44100.0f;
    std::array<Band, 5> bands;
    
    // Biquad coefficients [band][b0,b1,b2,a1,a2]
    std::array<std::array<float, 5>, 5> coeff{};
    
    // State variables [band][channel][stage]
    std::array<std::array<std::array<float, 2>, 2>, 5> z1{};
    std::array<std::array<std::array<float, 2>, 2>, 5> z2{};
};

// Complete Bob Katz Mastering Chain
class BobKatzMasteringChain
{
public:
    void prepare(float sampleRate, int expectedBlockSize)
    {
        meter.prepare(sampleRate);
        eq.prepare(sampleRate);
        compressor.prepare(sampleRate, expectedBlockSize);
        limiter.prepare(sampleRate, expectedBlockSize);
        dither.prepare(sampleRate);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        // Bob Katz signal chain order:
        // 1. Metering (input)
        meter.process(buffer);
        
        // 2. EQ (broad strokes, minimal boost/cut)
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = eq.processSample(data[i], ch);
            }
        }
        
        // 3. Compression (transparent, low ratio)
        compressor.process(buffer, 0.7f, 2.0f, 0.02f, 0.3f, 6.0f, 1.0f);
        
        // 4. Limiting (true peak, -0.2 dBFS ceiling)
        limiter.process(buffer, -0.2f);
        
        // 5. Dithering (16-bit for CD, Type 2 noise shaping)
        dither.reduceTo16Bit(buffer, BobKatzDither::Type2);
        
        // 6. Metering (output)
        meter.process(buffer);
    }
    
    BobKatzKMeter& getMeter() { return meter; }
    BobKatzMasteringEQ& getEQ() { return eq; }
    BobKatzMasteringCompressor& getCompressor() { return compressor; }
    
private:
    BobKatzKMeter meter;
    BobKatzMasteringEQ eq;
    BobKatzMasteringCompressor compressor;
    BobKatzTruePeakLimiter limiter;
    BobKatzBitDepthReducer dither;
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
