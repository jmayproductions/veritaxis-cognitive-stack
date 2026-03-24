"""
Digital Signal Processing Fundamentals Knowledge Base
Contains sampling theory, filter design, FFT analysis, and audio effects algorithms
"""

class DSPFundamentalsKnowledgeBase:
    """Knowledge base for digital signal processing in VST plugins"""
    
    def __init__(self):
        self.knowledge = {
            "sampling_quantization": {
                "description": "Sampling theory, quantization, and anti-aliasing",
                "features": [
                    "Nyquist theorem",
                    "Anti-aliasing filters",
                    "Quantization noise",
                    "Dithering",
                    "Sample rate conversion",
                    "Oversampling",
                    "DC blocking",
                    "Denormal handling"
                ],
                "code": """
// DSP Sampling and Quantization
class SamplingEngine
{
public:
    // Nyquist frequency = sample_rate / 2
    static float getNyquistFrequency(float sampleRate)
    {
        return sampleRate * 0.5f;
    }
    
    class AntiAliasingFilter
    {
    public:
        // Prevent aliasing for frequencies above Nyquist
        void prepare(double sampleRate)
        {
            this->sampleRate = sampleRate;
            cutoffFrequency = sampleRate * 0.45f;  // Just below Nyquist
            updateCoefficients();
        }
        
        float processSample(float input)
        {
            // 2-pole Butterworth low-pass
            float output = b0 * input + b1 * z1 + b2 * z2 - a1 * y1 - a2 * y2;
            
            // Update state
            z2 = z1;
            z1 = input;
            y2 = y1;
            y1 = output;
            
            return output;
        }
        
    private:
        void updateCoefficients()
        {
            float omega = 2.0f * juce::MathConstants<float>::pi * cutoffFrequency / sampleRate;
            float cosOmega = std::cos(omega);
            float sinOmega = std::sin(omega);
            float alpha = sinOmega / (2.0f * 0.707f);  // Q = 0.707 for Butterworth
            
            float a0 = 1.0f + alpha;
            a1 = (-2.0f * cosOmega) / a0;
            a2 = (1.0f - alpha) / a0;
            
            b0 = ((1.0f - cosOmega) / 2.0f) / a0;
            b1 = (1.0f - cosOmega) / a0;
            b2 = ((1.0f - cosOmega) / 2.0f) / a0;
        }
        
        double sampleRate = 48000.0;
        float cutoffFrequency = 20000.0f;
        float z1 = 0.0f, z2 = 0.0f;  // Input history
        float y1 = 0.0f, y2 = 0.0f;  // Output history
        float b0, b1, b2, a1, a2;    // Coefficients
    };
    
    class Dithering
    {
    public:
        // Add dither to prevent quantization artifacts
        // Standard deviation = 2/3 LSB for optimal performance
        
        float applyDither(float input, int targetBits)
        {
            float lsb = 1.0f / std::pow(2.0f, targetBits);
            float ditherAmount = lsb * (2.0f / 3.0f);
            
            // Triangular probability distribution (TPDF)
            float dither = (random.nextFloat() + random.nextFloat() - 1.0f) * ditherAmount;
            
            return input + dither;
        }
        
        int16_t quantize(float input, int bits)
        {
            // Apply dither before quantization
            float dithered = applyDither(input, bits);
            
            // Quantize to target bit depth
            float maxValue = std::pow(2.0f, bits - 1) - 1.0f;
            float scaled = dithered * maxValue;
            
            return static_cast<int16_t>(std::round(juce::jlimit(-maxValue, maxValue, scaled)));
        }
        
    private:
        juce::Random random;
    };
    
    class DCBlocker
    {
    public:
        // Remove DC offset that can accumulate in recursive filters
        // y[n] = x[n] - x[n-1] + 0.995 * y[n-1]
        
        float processSample(float input)
        {
            float output = input - prevInput + 0.995f * prevOutput;
            
            prevInput = input;
            prevOutput = output;
            
            return output;
        }
        
        void reset()
        {
            prevInput = 0.0f;
            prevOutput = 0.0f;
        }
        
    private:
        float prevInput = 0.0f;
        float prevOutput = 0.0f;
    };
    
    class DenormalHandler
    {
    public:
        // Prevent denormal numbers that cause CPU slowdown
        
        static inline float flushDenormal(float value)
        {
            // Flush very small numbers to zero
            if (std::abs(value) < 1.0e-30f)
                return 0.0f;
            return value;
        }
        
        static inline void flushDenormalBuffer(float* buffer, int numSamples)
        {
            for (int i = 0; i < numSamples; ++i)
            {
                buffer[i] = flushDenormal(buffer[i]);
            }
        }
    };
};
"""
            },
            
            "filter_design": {
                "description": "FIR and IIR filter implementation",
                "features": [
                    "FIR filters (moving average, windowed-sinc)",
                    "IIR filters (single-pole, biquad)",
                    "Butterworth filters",
                    "Chebyshev filters",
                    "State variable filters",
                    "Coefficient calculation",
                    "Filter cascading",
                    "Zero-phase filtering"
                ],
                "code": """
// Digital Filter Design
class FilterDesign
{
public:
    class BiquadFilter
    {
    public:
        enum FilterType
        {
            LowPass,
            HighPass,
            BandPass,
            Notch,
            AllPass,
            LowShelf,
            HighShelf,
            Peaking
        };
        
        void setCoefficients(FilterType type, float sampleRate, float frequency,
                           float Q, float gainDB = 0.0f)
        {
            float omega = 2.0f * juce::MathConstants<float>::pi * frequency / sampleRate;
            float sinOmega = std::sin(omega);
            float cosOmega = std::cos(omega);
            float alpha = sinOmega / (2.0f * Q);
            float A = std::pow(10.0f, gainDB / 40.0f);  // For shelving/peaking
            
            float a0, a1, a2, b0, b1, b2;
            
            switch (type)
            {
                case LowPass:
                    b0 = (1.0f - cosOmega) / 2.0f;
                    b1 = 1.0f - cosOmega;
                    b2 = (1.0f - cosOmega) / 2.0f;
                    a0 = 1.0f + alpha;
                    a1 = -2.0f * cosOmega;
                    a2 = 1.0f - alpha;
                    break;
                
                case HighPass:
                    b0 = (1.0f + cosOmega) / 2.0f;
                    b1 = -(1.0f + cosOmega);
                    b2 = (1.0f + cosOmega) / 2.0f;
                    a0 = 1.0f + alpha;
                    a1 = -2.0f * cosOmega;
                    a2 = 1.0f - alpha;
                    break;
                
                case BandPass:
                    b0 = alpha;
                    b1 = 0.0f;
                    b2 = -alpha;
                    a0 = 1.0f + alpha;
                    a1 = -2.0f * cosOmega;
                    a2 = 1.0f - alpha;
                    break;
                
                case Notch:
                    b0 = 1.0f;
                    b1 = -2.0f * cosOmega;
                    b2 = 1.0f;
                    a0 = 1.0f + alpha;
                    a1 = -2.0f * cosOmega;
                    a2 = 1.0f - alpha;
                    break;
                
                case Peaking:
                    b0 = 1.0f + alpha * A;
                    b1 = -2.0f * cosOmega;
                    b2 = 1.0f - alpha * A;
                    a0 = 1.0f + alpha / A;
                    a1 = -2.0f * cosOmega;
                    a2 = 1.0f - alpha / A;
                    break;
                
                default:
                    b0 = 1.0f; b1 = 0.0f; b2 = 0.0f;
                    a0 = 1.0f; a1 = 0.0f; a2 = 0.0f;
            }
            
            // Normalize by a0
            this->b0 = b0 / a0;
            this->b1 = b1 / a0;
            this->b2 = b2 / a0;
            this->a1 = a1 / a0;
            this->a2 = a2 / a0;
        }
        
        float processSample(float input)
        {
            float output = b0 * input + b1 * z1 + b2 * z2 - a1 * y1 - a2 * y2;
            
            // Update state
            z2 = z1;
            z1 = input;
            y2 = y1;
            y1 = output;
            
            // Flush denormals
            if (std::abs(y1) < 1.0e-30f) y1 = 0.0f;
            if (std::abs(y2) < 1.0e-30f) y2 = 0.0f;
            
            return output;
        }
        
        void reset()
        {
            z1 = z2 = y1 = y2 = 0.0f;
        }
        
    private:
        float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
        float a1 = 0.0f, a2 = 0.0f;
        float z1 = 0.0f, z2 = 0.0f;  // Input history
        float y1 = 0.0f, y2 = 0.0f;  // Output history
    };
    
    class StateVariableFilter
    {
    public:
        // Simultaneous LP, BP, HP outputs
        
        void setCutoff(float frequency, float sampleRate)
        {
            f = 2.0f * std::sin(juce::MathConstants<float>::pi * frequency / sampleRate);
        }
        
        void setResonance(float Q)
        {
            q = 1.0f / Q;
        }
        
        void processSample(float input, float& lowPass, float& bandPass, float& highPass)
        {
            // Process filter
            highPass = input - low - q * band;
            band += f * highPass;
            low += f * band;
            
            // Apply soft saturation for analog character
            band = std::tanh(band * 0.5f) * 2.0f;
            
            lowPass = low;
            bandPass = band;
        }
        
    private:
        float f = 0.1f;   // Frequency coefficient
        float q = 0.5f;   // Resonance
        float low = 0.0f;
        float band = 0.0f;
    };
    
    class FIRFilter
    {
    public:
        // Windowed-sinc FIR filter
        
        void designLowPass(float cutoffFrequency, float sampleRate, int kernelSize)
        {
            coefficients.clear();
            coefficients.resize(kernelSize);
            
            int center = kernelSize / 2;
            float fc = cutoffFrequency / sampleRate;
            
            // Generate sinc function
            for (int i = 0; i < kernelSize; ++i)
            {
                if (i == center)
                {
                    coefficients[i] = 2.0f * juce::MathConstants<float>::pi * fc;
                }
                else
                {
                    float x = i - center;
                    float sinc = std::sin(2.0f * juce::MathConstants<float>::pi * fc * x) / x;
                    
                    // Apply Blackman window
                    float window = 0.42f - 0.5f * std::cos(2.0f * juce::MathConstants<float>::pi * i / kernelSize)
                                        + 0.08f * std::cos(4.0f * juce::MathConstants<float>::pi * i / kernelSize);
                    
                    coefficients[i] = sinc * window;
                }
            }
            
            // Normalize
            float sum = 0.0f;
            for (float coeff : coefficients)
                sum += coeff;
            
            for (float& coeff : coefficients)
                coeff /= sum;
            
            // Initialize delay line
            delayLine.clear();
            delayLine.resize(kernelSize, 0.0f);
            writeIndex = 0;
        }
        
        float processSample(float input)
        {
            // Write input to delay line
            delayLine[writeIndex] = input;
            
            // Convolve with coefficients
            float output = 0.0f;
            int readIndex = writeIndex;
            
            for (size_t i = 0; i < coefficients.size(); ++i)
            {
                output += coefficients[i] * delayLine[readIndex];
                
                readIndex--;
                if (readIndex < 0)
                    readIndex = static_cast<int>(delayLine.size()) - 1;
            }
            
            // Advance write pointer
            writeIndex++;
            if (writeIndex >= static_cast<int>(delayLine.size()))
                writeIndex = 0;
            
            return output;
        }
        
    private:
        std::vector<float> coefficients;
        std::vector<float> delayLine;
        int writeIndex = 0;
    };
};
"""
            },
            
            "fft_analysis": {
                "description": "Fast Fourier Transform for frequency analysis",
                "features": [
                    "FFT computation",
                    "Inverse FFT",
                    "Windowing functions",
                    "Spectral analysis",
                    "Phase vocoder",
                    "Convolution via FFT",
                    "Overlap-add method",
                    "Frequency bin conversion"
                ],
                "code": """
// FFT Analysis and Processing
class FFTAnalysis
{
public:
    class FFTProcessor
    {
    public:
        FFTProcessor(int fftOrder = 11)  // 2^11 = 2048 samples
            : fft(fftOrder),
              fftSize(1 << fftOrder)
        {
            fftData.resize(fftSize * 2);  // Real + imaginary
            window.resize(fftSize);
            
            // Create Hann window
            for (int i = 0; i < fftSize; ++i)
            {
                window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * i / fftSize));
            }
        }
        
        void performFFT(const float* input)
        {
            // Copy input and apply window
            for (int i = 0; i < fftSize; ++i)
            {
                fftData[i] = input[i] * window[i];
                fftData[fftSize + i] = 0.0f;  // Zero imaginary part
            }
            
            // Perform FFT
            fft.performRealOnlyForwardTransform(fftData.data());
        }
        
        void performInverseFFT(float* output)
        {
            // Perform inverse FFT
            fft.performRealOnlyInverseTransform(fftData.data());
            
            // Copy output
            for (int i = 0; i < fftSize; ++i)
            {
                output[i] = fftData[i];
            }
        }
        
        void getMagnitudeSpectrum(float* magnitudes)
        {
            // Calculate magnitude for each bin
            for (int i = 0; i < fftSize / 2; ++i)
            {
                float real = fftData[i];
                float imag = fftData[fftSize - i];
                
                magnitudes[i] = std::sqrt(real * real + imag * imag);
            }
        }
        
        void getPhaseSpectrum(float* phases)
        {
            // Calculate phase for each bin
            for (int i = 0; i < fftSize / 2; ++i)
            {
                float real = fftData[i];
                float imag = fftData[fftSize - i];
                
                phases[i] = std::atan2(imag, real);
            }
        }
        
        float binToFrequency(int bin, float sampleRate)
        {
            return static_cast<float>(bin) * sampleRate / fftSize;
        }
        
        int frequencyToBin(float frequency, float sampleRate)
        {
            return static_cast<int>(frequency * fftSize / sampleRate);
        }
        
        int getFFTSize() const { return fftSize; }
        
    private:
        juce::dsp::FFT fft;
        int fftSize;
        std::vector<float> fftData;
        std::vector<float> window;
    };
    
    class PhaseVocoder
    {
    public:
        // Time-stretch audio without changing pitch
        
        PhaseVocoder(int fftOrder = 11)
            : fftProcessor(fftOrder),
              fftSize(1 << fftOrder),
              hopSize(fftSize / 4)
        {
            prevPhase.resize(fftSize / 2, 0.0f);
            phaseSum.resize(fftSize / 2, 0.0f);
        }
        
        void processFrame(const float* input, float* output, float stretchRatio,
                         float sampleRate)
        {
            // Perform FFT
            fftProcessor.performFFT(input);
            
            // Get magnitude and phase
            std::vector<float> magnitudes(fftSize / 2);
            std::vector<float> phases(fftSize / 2);
            fftProcessor.getMagnitudeSpectrum(magnitudes.data());
            fftProcessor.getPhaseSpectrum(phases.data());
            
            // Process phase for time-stretching
            for (int bin = 0; bin < fftSize / 2; ++bin)
            {
                // Calculate phase difference
                float phaseDiff = phases[bin] - prevPhase[bin];
                prevPhase[bin] = phases[bin];
                
                // Unwrap phase
                phaseDiff = wrapPhase(phaseDiff);
                
                // Calculate true frequency
                float binFrequency = 2.0f * juce::MathConstants<float>::pi * bin / fftSize;
                float trueFrequency = binFrequency + phaseDiff / hopSize;
                
                // Accumulate phase for output
                phaseSum[bin] += trueFrequency * hopSize * stretchRatio;
                
                // Set modified phase
                phases[bin] = phaseSum[bin];
            }
            
            // Reconstruct FFT data with modified phases
            // (Implementation depends on FFT format)
            
            // Perform inverse FFT
            fftProcessor.performInverseFFT(output);
        }
        
    private:
        FFTProcessor fftProcessor;
        int fftSize;
        int hopSize;
        std::vector<float> prevPhase;
        std::vector<float> phaseSum;
        
        float wrapPhase(float phase)
        {
            while (phase > juce::MathConstants<float>::pi)
                phase -= 2.0f * juce::MathConstants<float>::pi;
            while (phase < -juce::MathConstants<float>::pi)
                phase += 2.0f * juce::MathConstants<float>::pi;
            return phase;
        }
    };
    
    class ConvolutionReverb
    {
    public:
        // Convolution using FFT for efficiency
        
        void loadImpulseResponse(const juce::AudioBuffer<float>& ir)
        {
            impulseResponse = ir;
            
            // Create FFT convolver
            int fftOrder = 16;  // 2^16 = 65536 for long IRs
            convolution.reset(new juce::dsp::Convolution());
            
            convolution->loadImpulseResponse(
                impulseResponse,
                impulseResponse.getNumSamples(),
                juce::dsp::Convolution::Stereo::yes,
                juce::dsp::Convolution::Trim::no,
                0  // Original size
            );
        }
        
        void process(juce::AudioBuffer<float>& buffer)
        {
            juce::dsp::AudioBlock<float> block(buffer);
            juce::dsp::ProcessContextReplacing<float> context(block);
            convolution->process(context);
        }
        
    private:
        juce::AudioBuffer<float> impulseResponse;
        std::unique_ptr<juce::dsp::Convolution> convolution;
    };
};
"""
            },
            
            "audio_effects": {
                "description": "DSP algorithms for audio effects",
                "features": [
                    "Delay and echo",
                    "Reverb algorithms",
                    "Compression/limiting",
                    "Distortion/saturation",
                    "Chorus/flanger/phaser",
                    "Pitch shifting",
                    "Dynamic EQ",
                    "Spectral processing"
                ],
                "code": """
// Audio Effects Algorithms
class AudioEffects
{
public:
    class Compressor
    {
    public:
        void setParameters(float threshold, float ratio, float attackMs,
                          float releaseMs, float sampleRate)
        {
            this->threshold = threshold;
            this->ratio = ratio;
            
            // Convert time to coefficient
            attackCoeff = std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
            releaseCoeff = std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
        }
        
        float processSample(float input)
        {
            float inputLevel = std::abs(input);
            
            // Envelope follower
            if (inputLevel > envelope)
                envelope = attackCoeff * envelope + (1.0f - attackCoeff) * inputLevel;
            else
                envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * inputLevel;
            
            // Calculate gain reduction
            float gain = 1.0f;
            
            if (envelope > threshold)
            {
                float excess = envelope - threshold;
                float gainReduction = excess * (1.0f - 1.0f / ratio);
                gain = (threshold + excess - gainReduction) / envelope;
            }
            
            return input * gain;
        }
        
    private:
        float threshold = 0.5f;
        float ratio = 4.0f;
        float attackCoeff = 0.99f;
        float releaseCoeff = 0.999f;
        float envelope = 0.0f;
    };
    
    class SoftClipper
    {
    public:
        // Smooth saturation using tanh
        
        float processSample(float input, float drive)
        {
            // Apply drive
            float driven = input * drive;
            
            // Soft clip using tanh
            float output = std::tanh(driven);
            
            // Compensate for level
            output /= std::tanh(drive);
            
            return output;
        }
    };
    
    class Chorus
    {
    public:
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // 30ms max delay
            int maxDelaySamples = static_cast<int>(0.03f * sampleRate);
            delayBuffer.resize(maxDelaySamples, 0.0f);
            writeIndex = 0;
            
            lfoPhase = 0.0f;
        }
        
        float processSample(float input, float rate, float depth, float mix)
        {
            // Write to delay buffer
            delayBuffer[writeIndex] = input;
            
            // Calculate LFO modulation (0.5-5 Hz typical)
            float lfo = std::sin(2.0f * juce::MathConstants<float>::pi * lfoPhase);
            lfoPhase += rate / sampleRate;
            if (lfoPhase >= 1.0f)
                lfoPhase -= 1.0f;
            
            // Calculate delay time (20-30ms ± depth)
            float baseDelay = 0.025f * sampleRate;  // 25ms
            float modDelay = depth * 0.005f * sampleRate * lfo;  // ±5ms
            float totalDelay = baseDelay + modDelay;
            
            // Read from delay buffer with interpolation
            float readPos = writeIndex - totalDelay;
            if (readPos < 0.0f)
                readPos += delayBuffer.size();
            
            int index1 = static_cast<int>(readPos);
            int index2 = (index1 + 1) % delayBuffer.size();
            float frac = readPos - index1;
            
            float delayed = delayBuffer[index1] + frac * (delayBuffer[index2] - delayBuffer[index1]);
            
            // Advance write pointer
            writeIndex++;
            if (writeIndex >= static_cast<int>(delayBuffer.size()))
                writeIndex = 0;
            
            // Mix dry/wet
            return input * (1.0f - mix) + delayed * mix;
        }
        
    private:
        std::vector<float> delayBuffer;
        int writeIndex = 0;
        float lfoPhase = 0.0f;
        float sampleRate = 48000.0f;
    };
    
    class FeedbackDelay
    {
    public:
        void setDelayTime(float seconds, float sampleRate)
        {
            int delaySamples = static_cast<int>(seconds * sampleRate);
            delayBuffer.resize(delaySamples, 0.0f);
            writeIndex = 0;
        }
        
        float processSample(float input, float feedback, float mix)
        {
            // Read delayed signal
            float delayed = delayBuffer[writeIndex];
            
            // Write input + feedback to delay buffer
            delayBuffer[writeIndex] = input + delayed * feedback;
            
            // Advance write pointer
            writeIndex++;
            if (writeIndex >= static_cast<int>(delayBuffer.size()))
                writeIndex = 0;
            
            // Mix dry/wet
            return input * (1.0f - mix) + delayed * mix;
        }
        
    private:
        std::vector<float> delayBuffer;
        int writeIndex = 0;
    };
    
    class SimplePitchShifter
    {
    public:
        // Pitch shift using two delay lines
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            bufferSize = 4096;
            buffer.resize(bufferSize, 0.0f);
            writePos = 0;
            readPos1 = 0.0f;
            readPos2 = bufferSize / 2.0f;
        }
        
        float processSample(float input, float pitchRatio)
        {
            // Write input
            buffer[writePos] = input;
            
            // Read from two positions with crossfade
            float sample1 = readInterpolated(readPos1);
            float sample2 = readInterpolated(readPos2);
            
            // Crossfade between the two readers
            float crossfade = std::fmod(readPos1 / bufferSize, 1.0f);
            float output = sample1 * (1.0f - crossfade) + sample2 * crossfade;
            
            // Advance pointers
            writePos = (writePos + 1) % bufferSize;
            readPos1 += pitchRatio;
            readPos2 += pitchRatio;
            
            // Wrap read positions
            while (readPos1 >= bufferSize) readPos1 -= bufferSize;
            while (readPos2 >= bufferSize) readPos2 -= bufferSize;
            
            return output;
        }
        
    private:
        float readInterpolated(float position)
        {
            int index = static_cast<int>(position);
            float frac = position - index;
            int nextIndex = (index + 1) % bufferSize;
            
            return buffer[index] + frac * (buffer[nextIndex] - buffer[index]);
        }
        
        std::vector<float> buffer;
        int bufferSize;
        int writePos;
        float readPos1, readPos2;
        float sampleRate;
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
