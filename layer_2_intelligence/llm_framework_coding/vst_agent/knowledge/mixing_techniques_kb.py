"""
Professional Audio Mixing Techniques Knowledge Base
Contains EQ, compression, spatial processing, and mixing workflow
"""

class MixingTechniquesKnowledgeBase:
    """Knowledge base for professional audio mixing techniques"""
    
    def __init__(self):
        self.knowledge = {
            "eq_techniques": {
                "description": "Equalization strategies for mixing",
                "features": [
                    "Subtractive EQ",
                    "Corrective EQ",
                    "Creative EQ",
                    "M/S equalization",
                    "Filter resonance",
                    "Overtone enhancement",
                    "Masking management",
                    "Context-based EQ"
                ],
                "code": """
// Professional EQ Techniques
class MixingEQ
{
public:
    class MidSideEQ
    {
    public:
        // M/S EQ for surgical frequency separation
        
        void processStereo(float& left, float& right)
        {
            // Encode to M/S
            float mid = (left + right) * 0.5f;
            float side = (left - right) * 0.5f;
            
            // Process mid and side independently
            mid = midEQ.processSample(mid);
            side = sideEQ.processSample(side);
            
            // Decode back to L/R
            left = mid + side;
            right = mid - side;
        }
        
        void setMidEQ(float frequency, float Q, float gainDB)
        {
            midEQ.setCoefficients(BiquadFilter::Peaking, sampleRate, frequency, Q, gainDB);
        }
        
        void setSideEQ(float frequency, float Q, float gainDB)
        {
            sideEQ.setCoefficients(BiquadFilter::Peaking, sampleRate, frequency, Q, gainDB);
        }
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
        }
        
    private:
        BiquadFilter midEQ;
        BiquadFilter sideEQ;
        float sampleRate = 48000.0f;
    };
    
    class ResonantFilter
    {
    public:
        // Filter with resonance bump to focus low-end
        
        void setParameters(float centerFreq, float resonance, float sampleRate)
        {
            // High-pass with resonance at cutoff
            float omega = 2.0f * juce::MathConstants<float>::pi * centerFreq / sampleRate;
            float sinOmega = std::sin(omega);
            float cosOmega = std::cos(omega);
            
            // Higher Q = more resonance (1.0-10.0 typical)
            float Q = resonance;
            float alpha = sinOmega / (2.0f * Q);
            
            // High-pass coefficients with resonance
            float a0 = 1.0f + alpha;
            b0 = ((1.0f + cosOmega) / 2.0f) / a0;
            b1 = (-(1.0f + cosOmega)) / a0;
            b2 = ((1.0f + cosOmega) / 2.0f) / a0;
            a1 = (-2.0f * cosOmega) / a0;
            a2 = (1.0f - alpha) / a0;
        }
        
        float processSample(float input)
        {
            float output = b0 * input + b1 * z1 + b2 * z2 - a1 * y1 - a2 * y2;
            
            z2 = z1;
            z1 = input;
            y2 = y1;
            y1 = output;
            
            return output;
        }
        
    private:
        float b0, b1, b2, a1, a2;
        float z1 = 0.0f, z2 = 0.0f;
        float y1 = 0.0f, y2 = 0.0f;
    };
    
    class OvertoneEnhancer
    {
    public:
        // Add harmonic overtones to bass for small speaker audibility
        
        float processSample(float input)
        {
            // Tube-style saturation adds 2nd harmonic
            float saturated = std::tanh(input * 2.0f) * 0.5f;
            
            // MaxxBass-style: extract fundamental, generate harmonics
            float fundamental = lowPass.processSample(input);
            
            // Generate 2nd and 3rd harmonics
            float harmonic2 = fundamental * fundamental;  // Octave up
            float harmonic3 = fundamental * fundamental * fundamental;  // Octave + fifth
            
            // Mix fundamental with harmonics
            float enhanced = fundamental * 0.7f + harmonic2 * 0.2f + harmonic3 * 0.1f;
            
            return enhanced;
        }
        
    private:
        BiquadFilter lowPass;
    };
    
    class ContextualEQ
    {
    public:
        // EQ with mix-aware frequency scanning
        
        struct FrequencyProblem
        {
            float frequency;
            float magnitude;
            std::string description;
        };
        
        std::vector<FrequencyProblem> detectProblems(const float* spectrum, int spectrumSize,
                                                     float sampleRate)
        {
            std::vector<FrequencyProblem> problems;
            
            // Scan for resonances and buildups
            for (int i = 10; i < spectrumSize - 10; ++i)
            {
                float freq = i * sampleRate / (2.0f * spectrumSize);
                
                // Check if this bin is significantly louder than neighbors
                float avgNeighbors = 0.0f;
                for (int j = -5; j <= 5; ++j)
                {
                    if (j != 0)
                        avgNeighbors += spectrum[i + j];
                }
                avgNeighbors /= 10.0f;
                
                if (spectrum[i] > avgNeighbors * 2.0f)  // 6dB louder
                {
                    FrequencyProblem problem;
                    problem.frequency = freq;
                    problem.magnitude = 20.0f * std::log10(spectrum[i] / avgNeighbors);
                    
                    if (freq < 200.0f)
                        problem.description = "Low-end buildup";
                    else if (freq < 500.0f)
                        problem.description = "Muddy midrange";
                    else if (freq < 2000.0f)
                        problem.description = "Boxiness";
                    else if (freq < 4000.0f)
                        problem.description = "Nasal resonance";
                    else
                        problem.description = "Harsh highs";
                    
                    problems.push_back(problem);
                }
            }
            
            return problems;
        }
    };
};
"""
            },
            
            "compression_techniques": {
                "description": "Dynamic range compression strategies",
                "features": [
                    "Parallel compression",
                    "Sidechain compression",
                    "Multiband compression",
                    "Bus compression",
                    "Transient design",
                    "Look-ahead limiting",
                    "Soft-knee dynamics",
                    "Upward compression"
                ],
                "code": """
// Professional Compression Techniques
class MixingCompression
{
public:
    class ParallelCompressor
    {
    public:
        // Parallel compression preserves dynamics while adding density
        
        float processSample(float input)
        {
            // Heavy compression on parallel path
            float compressed = compressor.processSample(input);
            
            // Mix wet/dry
            return input * (1.0f - wetAmount) + compressed * wetAmount;
        }
        
        void setParameters(float threshold, float ratio, float attackMs, float releaseMs,
                          float wetAmount)
        {
            this->wetAmount = wetAmount;
            compressor.setParameters(threshold, ratio, attackMs, releaseMs, 48000.0f);
        }
        
    private:
        Compressor compressor;
        float wetAmount = 0.5f;
    };
    
    class SidechainCompressor
    {
    public:
        // Compressor with filtered sidechain for frequency-specific triggering
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Sidechain filter (emphasize midrange for vocals)
            sidechainFilter.setCoefficients(BiquadFilter::Peaking, sampleRate,
                                          2000.0f,  // Vocal presence
                                          1.0f,     // Q
                                          6.0f);    // +6dB boost
        }
        
        float processSample(float input, float sidechainInput)
        {
            // Filter sidechain signal
            float filteredSidechain = sidechainFilter.processSample(sidechainInput);
            
            // Detect envelope of filtered sidechain
            float scLevel = std::abs(filteredSidechain);
            
            if (scLevel > envelope)
                envelope = attackCoeff * envelope + (1.0f - attackCoeff) * scLevel;
            else
                envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * scLevel;
            
            // Calculate gain based on sidechain envelope
            float gain = 1.0f;
            if (envelope > threshold)
            {
                float excess = envelope - threshold;
                float gainReduction = excess * (1.0f - 1.0f / ratio);
                gain = (threshold + excess - gainReduction) / envelope;
            }
            
            // Apply gain to input (not sidechain)
            return input * gain;
        }
        
        void setParameters(float threshold, float ratio, float attackMs, float releaseMs)
        {
            this->threshold = threshold;
            this->ratio = ratio;
            attackCoeff = std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
            releaseCoeff = std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
        }
        
    private:
        BiquadFilter sidechainFilter;
        float threshold = 0.5f;
        float ratio = 4.0f;
        float attackCoeff = 0.99f;
        float releaseCoeff = 0.999f;
        float envelope = 0.0f;
        float sampleRate = 48000.0f;
    };
    
    class MultibandCompressor
    {
    public:
        // Separate compression for different frequency bands
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Set crossover frequencies
            lowMidCrossover = 200.0f;
            midHighCrossover = 2000.0f;
            
            // Configure filters
            lowPassLow.setCoefficients(BiquadFilter::LowPass, sampleRate, lowMidCrossover, 0.707f);
            bandPassMid.setCoefficients(BiquadFilter::BandPass, sampleRate,
                                       (lowMidCrossover + midHighCrossover) * 0.5f, 1.0f);
            highPassHigh.setCoefficients(BiquadFilter::HighPass, sampleRate, midHighCrossover, 0.707f);
        }
        
        float processSample(float input)
        {
            // Split into bands
            float lowBand = lowPassLow.processSample(input);
            float midBand = bandPassMid.processSample(input);
            float highBand = highPassHigh.processSample(input);
            
            // Compress each band independently
            lowBand = lowCompressor.processSample(lowBand);
            midBand = midCompressor.processSample(midBand);
            highBand = highCompressor.processSample(highBand);
            
            // Sum bands
            return lowBand + midBand + highBand;
        }
        
        void setBandParameters(int band, float threshold, float ratio,
                              float attackMs, float releaseMs)
        {
            Compressor* comp = nullptr;
            
            switch (band)
            {
                case 0: comp = &lowCompressor; break;
                case 1: comp = &midCompressor; break;
                case 2: comp = &highCompressor; break;
            }
            
            if (comp)
                comp->setParameters(threshold, ratio, attackMs, releaseMs, sampleRate);
        }
        
    private:
        BiquadFilter lowPassLow, bandPassMid, highPassHigh;
        Compressor lowCompressor, midCompressor, highCompressor;
        float lowMidCrossover, midHighCrossover;
        float sampleRate = 48000.0f;
    };
    
    class TransientDesigner
    {
    public:
        // Independent attack/sustain control without level threshold
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            detectWindow = static_cast<int>(0.01f * sampleRate);  // 10ms
        }
        
        float processSample(float input)
        {
            // Detect transients
            float inputLevel = std::abs(input);
            
            // Fast envelope for transient detection
            if (inputLevel > fastEnv)
                fastEnv = 0.01f * inputLevel + 0.99f * fastEnv;
            else
                fastEnv = 0.9f * inputLevel + 0.1f * fastEnv;
            
            // Slow envelope for sustain
            if (inputLevel > slowEnv)
                slowEnv = 0.001f * inputLevel + 0.999f * slowEnv;
            else
                slowEnv = 0.99f * inputLevel + 0.01f * slowEnv;
            
            // Transient = difference between fast and slow envelopes
            float transient = juce::jmax(0.0f, fastEnv - slowEnv);
            float sustain = slowEnv;
            
            // Apply attack and sustain gains
            float attackGain = 1.0f + attackAmount * (transient / (inputLevel + 0.001f));
            float sustainGain = 1.0f + sustainAmount * (sustain / (inputLevel + 0.001f));
            
            return input * attackGain * sustainGain;
        }
        
        void setAttackAmount(float amount)  // -1.0 to 1.0
        {
            attackAmount = amount;
        }
        
        void setSustainAmount(float amount)  // -1.0 to 1.0
        {
            sustainAmount = amount;
        }
        
    private:
        float fastEnv = 0.0f;
        float slowEnv = 0.0f;
        float attackAmount = 0.0f;
        float sustainAmount = 0.0f;
        int detectWindow;
        float sampleRate = 48000.0f;
    };
};
"""
            },
            
            "spatial_processing": {
                "description": "Stereo imaging and spatial effects",
                "features": [
                    "M/S processing",
                    "Stereo width control",
                    "3D panning",
                    "Correlation metering",
                    "Haas effect",
                    "Frequency-dependent width",
                    "Mono bass management",
                    "Reverb positioning"
                ],
                "code": """
// Spatial Processing for Mixing
class SpatialProcessing
{
public:
    class MidSideProcessor
    {
    public:
        // M/S encoding/decoding with width control
        
        void processStereo(float& left, float& right, float widthAmount)
        {
            // Encode to M/S
            float mid = (left + right) * 0.5f;
            float side = (left - right) * 0.5f;
            
            // Adjust width (0.0 = mono, 1.0 = normal, 2.0 = extra wide)
            side *= widthAmount;
            
            // Decode back to L/R
            left = mid + side;
            right = mid - side;
        }
        
        float getCorrelation(const float* leftBuffer, const float* rightBuffer,
                           int numSamples)
        {
            // Calculate stereo correlation (-1 to +1)
            float sumLR = 0.0f;
            float sumL2 = 0.0f;
            float sumR2 = 0.0f;
            
            for (int i = 0; i < numSamples; ++i)
            {
                sumLR += leftBuffer[i] * rightBuffer[i];
                sumL2 += leftBuffer[i] * leftBuffer[i];
                sumR2 += rightBuffer[i] * rightBuffer[i];
            }
            
            float denominator = std::sqrt(sumL2 * sumR2);
            if (denominator < 0.0001f)
                return 0.0f;
            
            return sumLR / denominator;
        }
    };
    
    class ThreeDPanner
    {
    public:
        // Advanced panning with time, level, and filter
        
        void processStereo(float input, float& left, float& right, float panPosition)
        {
            // panPosition: -1.0 (left) to +1.0 (right)
            
            // Calculate time delay (0-1ms)
            float maxDelayMs = 1.0f;
            float delayMs = panPosition * maxDelayMs;
            int delaySamples = static_cast<int>(std::abs(delayMs) * 0.001f * sampleRate);
            
            // Level panning (constant power)
            float angle = (panPosition + 1.0f) * 0.25f * juce::MathConstants<float>::pi;
            float leftGain = std::cos(angle);
            float rightGain = std::sin(angle);
            
            // Apply delay to one channel
            if (panPosition < 0.0f)
            {
                // Pan left: delay right channel
                left = input * leftGain;
                right = delayLine.readDelayed(delaySamples) * rightGain;
                
                // Apply low-pass to delayed side
                right = lowPass.processSample(right);
            }
            else
            {
                // Pan right: delay left channel
                left = delayLine.readDelayed(delaySamples) * leftGain;
                right = input * rightGain;
                
                // Apply low-pass to delayed side
                left = lowPass.processSample(left);
            }
            
            delayLine.writeSample(input);
        }
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            delayLine.setSize(static_cast<int>(0.002f * sampleRate));  // 2ms max
            lowPass.setCoefficients(BiquadFilter::LowPass, sampleRate, 10000.0f, 0.707f);
        }
        
    private:
        SimpleDelayLine delayLine;
        BiquadFilter lowPass;
        float sampleRate = 48000.0f;
    };
    
    class FrequencyDependentWidth
    {
    public:
        // Keep bass mono while widening highs
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Crossover at 120Hz
            crossoverFreq = 120.0f;
            
            lowPass.setCoefficients(BiquadFilter::LowPass, sampleRate, crossoverFreq, 0.707f);
            highPass.setCoefficients(BiquadFilter::HighPass, sampleRate, crossoverFreq, 0.707f);
        }
        
        void processStereo(float& left, float& right, float highWidth)
        {
            // Split into low and high bands
            float lowLeft = lowPass.processSample(left);
            float lowRight = lowPass.processSample(right);
            float highLeft = highPass.processSample(left);
            float highRight = highPass.processSample(right);
            
            // Sum lows to mono
            float lowMono = (lowLeft + lowRight) * 0.5f;
            
            // Widen highs
            float highMid = (highLeft + highRight) * 0.5f;
            float highSide = (highLeft - highRight) * 0.5f * highWidth;
            
            highLeft = highMid + highSide;
            highRight = highMid - highSide;
            
            // Combine
            left = lowMono + highLeft;
            right = lowMono + highRight;
        }
        
    private:
        BiquadFilter lowPass, highPass;
        float crossoverFreq;
        float sampleRate = 48000.0f;
    };
    
    class MonoBassManager
    {
    public:
        // Mono bass with wide ambience for headphone width
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Low-pass for bass extraction
            bassFilter.setCoefficients(BiquadFilter::LowPass, sampleRate, 150.0f, 0.707f);
            
            // Short reverb for ambience
            reverbParams.roomSize = 0.3f;
            reverbParams.damping = 0.7f;
            reverbParams.wetLevel = 0.3f;
            reverbParams.width = 1.0f;
            reverb.setParameters(reverbParams);
        }
        
        void processStereo(float& left, float& right)
        {
            // Extract bass and sum to mono
            float bassLeft = bassFilter.processSample(left);
            float bassRight = bassFilter.processSample(right);
            float bassMono = (bassLeft + bassRight) * 0.5f;
            
            // Add short wide reverb to bass
            float reverbLeft = bassMono;
            float reverbRight = bassMono;
            
            // Process reverb (modifies in place)
            reverb.processStereo(&reverbLeft, &reverbRight, 1);
            
            // Combine mono bass with wide reverb
            left = bassMono * 0.8f + reverbLeft * 0.2f;
            right = bassMono * 0.8f + reverbRight * 0.2f;
        }
        
    private:
        BiquadFilter bassFilter;
        juce::Reverb reverb;
        juce::Reverb::Parameters reverbParams;
        float sampleRate = 48000.0f;
    };
};
"""
            },
            
            "mixing_workflow": {
                "description": "Professional mixing workflow and best practices",
                "features": [
                    "Gain staging",
                    "Mix bus processing",
                    "Frequency masking",
                    "Dynamic automation",
                    "A/B comparison",
                    "Reference matching",
                    "Latency compensation",
                    "Mix loudness metering"
                ],
                "code": """
// Mixing Workflow Tools
class MixingWorkflow
{
public:
    class GainStager
    {
    public:
        // Automatic gain staging for optimal headroom
        
        struct ChannelMetrics
        {
            float peak;
            float rms;
            float crestFactor;
            bool clipping;
        };
        
        ChannelMetrics analyzeBuffer(const float* buffer, int numSamples)
        {
            ChannelMetrics metrics;
            metrics.peak = 0.0f;
            float sumSquares = 0.0f;
            metrics.clipping = false;
            
            for (int i = 0; i < numSamples; ++i)
            {
                float absValue = std::abs(buffer[i]);
                
                if (absValue > metrics.peak)
                    metrics.peak = absValue;
                
                if (absValue >= 1.0f)
                    metrics.clipping = true;
                
                sumSquares += buffer[i] * buffer[i];
            }
            
            metrics.rms = std::sqrt(sumSquares / numSamples);
            metrics.crestFactor = 20.0f * std::log10(metrics.peak / (metrics.rms + 0.0001f));
            
            return metrics;
        }
        
        float suggestGain(const ChannelMetrics& metrics, float targetPeakDB = -6.0f)
        {
            // Suggest gain to achieve target peak level
            float currentPeakDB = 20.0f * std::log10(metrics.peak);
            float gainDB = targetPeakDB - currentPeakDB;
            
            return std::pow(10.0f, gainDB / 20.0f);
        }
    };
    
    class MaskingAnalyzer
    {
    public:
        // Detect frequency masking between tracks
        
        struct MaskingReport
        {
            float frequency;
            float maskingAmount;  // dB
            std::string maskedTrack;
            std::string maskingTrack;
        };
        
        std::vector<MaskingReport> detectMasking(
            const float* spectrum1, const std::string& track1Name,
            const float* spectrum2, const std::string& track2Name,
            int spectrumSize, float sampleRate)
        {
            std::vector<MaskingReport> reports;
            
            // Compare spectra
            for (int i = 10; i < spectrumSize / 2; ++i)
            {
                float freq = i * sampleRate / (2.0f * spectrumSize);
                
                // Check if spectrum2 is significantly louder (masking spectrum1)
                float ratio = spectrum2[i] / (spectrum1[i] + 0.0001f);
                float maskingDB = 20.0f * std::log10(ratio);
                
                if (maskingDB > 10.0f)  // 10dB louder = likely masking
                {
                    MaskingReport report;
                    report.frequency = freq;
                    report.maskingAmount = maskingDB;
                    report.maskedTrack = track1Name;
                    report.maskingTrack = track2Name;
                    
                    reports.push_back(report);
                }
            }
            
            return reports;
        }
    };
    
    class ABComparator
    {
    public:
        // A/B comparison with level matching
        
        void setReferenceLevel(float referenceRMS)
        {
            this->referenceRMS = referenceRMS;
        }
        
        void processForComparison(float* buffer, int numSamples, bool isReference)
        {
            if (isReference)
            {
                // Just pass through
                return;
            }
            
            // Calculate RMS of current mix
            float sumSquares = 0.0f;
            for (int i = 0; i < numSamples; ++i)
            {
                sumSquares += buffer[i] * buffer[i];
            }
            float currentRMS = std::sqrt(sumSquares / numSamples);
            
            // Match level to reference
            float gainMatch = referenceRMS / (currentRMS + 0.0001f);
            
            // Apply gain matching
            for (int i = 0; i < numSamples; ++i)
            {
                buffer[i] *= gainMatch;
            }
        }
        
    private:
        float referenceRMS = 0.0f;
    };
    
    class MixBusProcessor
    {
    public:
        // Subtle bus compression and color
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Gentle bus compression
            compressor.setParameters(
                -18.0f,  // Threshold (dB)
                2.0f,    // Ratio
                10.0f,   // Attack (ms)
                100.0f,  // Release (ms)
                sampleRate
            );
            
            // Gentle high-shelf for air
            airShelf.setCoefficients(BiquadFilter::HighShelf, sampleRate,
                                    10000.0f, 0.707f, 1.0f);  // +1dB
            
            // Subtle saturation
            saturationAmount = 0.1f;
        }
        
        void processStereo(float& left, float& right)
        {
            // Compress
            left = compressor.processSample(left);
            right = compressor.processSample(right);
            
            // Add high-shelf
            left = airShelf.processSample(left);
            right = airShelf.processSample(right);
            
            // Subtle saturation for glue
            left = std::tanh(left * (1.0f + saturationAmount)) / (1.0f + saturationAmount);
            right = std::tanh(right * (1.0f + saturationAmount)) / (1.0f + saturationAmount);
        }
        
    private:
        Compressor compressor;
        BiquadFilter airShelf;
        float saturationAmount;
        float sampleRate = 48000.0f;
    };
    
    class LoudnessMeter
    {
    public:
        // ITU-R BS.1770 loudness metering
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // K-weighting filter (high-shelf + high-pass)
            kWeightShelf.setCoefficients(BiquadFilter::HighShelf, sampleRate,
                                        1500.0f, 0.707f, 4.0f);  // +4dB
            kWeightHP.setCoefficients(BiquadFilter::HighPass, sampleRate,
                                     38.0f, 0.5f);
        }
        
        float getMomentaryLoudness(const float* left, const float* right, int numSamples)
        {
            // Apply K-weighting
            float sumSquares = 0.0f;
            
            for (int i = 0; i < numSamples; ++i)
            {
                float weightedLeft = kWeightHP.processSample(kWeightShelf.processSample(left[i]));
                float weightedRight = kWeightHP.processSample(kWeightShelf.processSample(right[i]));
                
                sumSquares += weightedLeft * weightedLeft + weightedRight * weightedRight;
            }
            
            float meanSquare = sumSquares / (2.0f * numSamples);
            float loudness = -0.691f + 10.0f * std::log10(meanSquare);  // LUFS
            
            return loudness;
        }
        
    private:
        BiquadFilter kWeightShelf, kWeightHP;
        float sampleRate = 48000.0f;
    };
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
