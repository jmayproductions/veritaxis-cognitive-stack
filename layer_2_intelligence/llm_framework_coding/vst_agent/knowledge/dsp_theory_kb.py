"""DSP Theory & Algorithm Knowledge Base.

Production-ready DSP implementations based on:
- Digital Signal Processing fundamentals
- Audio engineering theory
- Standard filter designs and transforms
"""

from typing import Dict, List

# Filter Theory & Implementations
FILTER_THEORY = {
    "biquad_cookbook": {
        "description": "RBJ Audio EQ Cookbook - Complete biquad coefficient calculations",
        "reference": "Robert Bristow-Johnson's Audio EQ Cookbook",
        "code": """
class BiquadCoefficients
{
public:
    static void calculateLowpass(float& b0, float& b1, float& b2,
                                 float& a0, float& a1, float& a2,
                                 float frequency, float Q, float sampleRate)
    {
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        
        b0 = (1.0f - cosw0) / 2.0f;
        b1 = 1.0f - cosw0;
        b2 = (1.0f - cosw0) / 2.0f;
        a0 = 1.0f + alpha;
        a1 = -2.0f * cosw0;
        a2 = 1.0f - alpha;
        
        // Normalize
        b0 /= a0;
        b1 /= a0;
        b2 /= a0;
        a1 /= a0;
        a2 /= a0;
        a0 = 1.0f;
    }
    
    static void calculateHighpass(float& b0, float& b1, float& b2,
                                  float& a0, float& a1, float& a2,
                                  float frequency, float Q, float sampleRate)
    {
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        
        b0 = (1.0f + cosw0) / 2.0f;
        b1 = -(1.0f + cosw0);
        b2 = (1.0f + cosw0) / 2.0f;
        a0 = 1.0f + alpha;
        a1 = -2.0f * cosw0;
        a2 = 1.0f - alpha;
        
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 /= a0; a2 /= a0; a0 = 1.0f;
    }
    
    static void calculateBandpass(float& b0, float& b1, float& b2,
                                  float& a0, float& a1, float& a2,
                                  float frequency, float Q, float sampleRate)
    {
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        
        b0 = alpha;
        b1 = 0.0f;
        b2 = -alpha;
        a0 = 1.0f + alpha;
        a1 = -2.0f * cosw0;
        a2 = 1.0f - alpha;
        
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 /= a0; a2 /= a0; a0 = 1.0f;
    }
    
    static void calculateNotch(float& b0, float& b1, float& b2,
                               float& a0, float& a1, float& a2,
                               float frequency, float Q, float sampleRate)
    {
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        
        b0 = 1.0f;
        b1 = -2.0f * cosw0;
        b2 = 1.0f;
        a0 = 1.0f + alpha;
        a1 = -2.0f * cosw0;
        a2 = 1.0f - alpha;
        
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 /= a0; a2 /= a0; a0 = 1.0f;
    }
    
    static void calculatePeakingEQ(float& b0, float& b1, float& b2,
                                   float& a0, float& a1, float& a2,
                                   float frequency, float Q, float gainDB, float sampleRate)
    {
        float A = std::pow(10.0f, gainDB / 40.0f);
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        
        b0 = 1.0f + alpha * A;
        b1 = -2.0f * cosw0;
        b2 = 1.0f - alpha * A;
        a0 = 1.0f + alpha / A;
        a1 = -2.0f * cosw0;
        a2 = 1.0f - alpha / A;
        
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 /= a0; a2 /= a0; a0 = 1.0f;
    }
    
    static void calculateLowShelf(float& b0, float& b1, float& b2,
                                  float& a0, float& a1, float& a2,
                                  float frequency, float Q, float gainDB, float sampleRate)
    {
        float A = std::pow(10.0f, gainDB / 40.0f);
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        float sqrtA = std::sqrt(A);
        
        b0 = A * ((A + 1.0f) - (A - 1.0f) * cosw0 + 2.0f * sqrtA * alpha);
        b1 = 2.0f * A * ((A - 1.0f) - (A + 1.0f) * cosw0);
        b2 = A * ((A + 1.0f) - (A - 1.0f) * cosw0 - 2.0f * sqrtA * alpha);
        a0 = (A + 1.0f) + (A - 1.0f) * cosw0 + 2.0f * sqrtA * alpha;
        a1 = -2.0f * ((A - 1.0f) + (A + 1.0f) * cosw0);
        a2 = (A + 1.0f) + (A - 1.0f) * cosw0 - 2.0f * sqrtA * alpha;
        
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 /= a0; a2 /= a0; a0 = 1.0f;
    }
    
    static void calculateHighShelf(float& b0, float& b1, float& b2,
                                   float& a0, float& a1, float& a2,
                                   float frequency, float Q, float gainDB, float sampleRate)
    {
        float A = std::pow(10.0f, gainDB / 40.0f);
        float w0 = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        float sqrtA = std::sqrt(A);
        
        b0 = A * ((A + 1.0f) + (A - 1.0f) * cosw0 + 2.0f * sqrtA * alpha);
        b1 = -2.0f * A * ((A - 1.0f) + (A + 1.0f) * cosw0);
        b2 = A * ((A + 1.0f) + (A - 1.0f) * cosw0 - 2.0f * sqrtA * alpha);
        a0 = (A + 1.0f) - (A - 1.0f) * cosw0 + 2.0f * sqrtA * alpha;
        a1 = 2.0f * ((A - 1.0f) - (A + 1.0f) * cosw0);
        a2 = (A + 1.0f) - (A - 1.0f) * cosw0 - 2.0f * sqrtA * alpha;
        
        b0 /= a0; b1 /= a0; b2 /= a0;
        a1 /= a0; a2 /= a0; a0 = 1.0f;
    }
};
""",
        "filter_types": [
            "Lowpass", "Highpass", "Bandpass", "Notch",
            "Peaking EQ", "Low Shelf", "High Shelf"
        ]
    },
    "state_variable_filter": {
        "description": "State Variable Filter - Topology-preserving design",
        "advantages": ["Simultaneous LP/HP/BP outputs", "Smooth frequency sweeps", "No instability"],
        "code": """
class StateVariableFilter
{
public:
    enum Output { Lowpass, Highpass, Bandpass, Notch };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void reset()
    {
        z1 = z2 = 0.0f;
    }
    
    void setFrequency(float freq)
    {
        freq = juce::jlimit(20.0f, sampleRate * 0.45f, freq);
        g = std::tan(juce::MathConstants<float>::pi * freq / sampleRate);
    }
    
    void setResonance(float res)
    {
        resonance = juce::jlimit(0.01f, 20.0f, res);
    }
    
    float processSample(float input, Output type = Lowpass)
    {
        // Compute filter state
        float hp = (input - z1 * (g + 1.0f / resonance) - z2) / (1.0f + g / resonance + g * g);
        float bp = hp * g + z1;
        float lp = bp * g + z2;
        
        // Update state
        z1 = bp + bp - z1;
        z2 = lp + lp - z2;
        
        // Return selected output
        switch (type)
        {
            case Lowpass:  return lp;
            case Highpass: return hp;
            case Bandpass: return bp;
            case Notch:    return input - bp;
            default:       return lp;
        }
    }
    
    // Multi-mode processing (all outputs simultaneously)
    void processMulti(float input, float& lp, float& bp, float& hp)
    {
        hp = (input - z1 * (g + 1.0f / resonance) - z2) / (1.0f + g / resonance + g * g);
        bp = hp * g + z1;
        lp = bp * g + z2;
        
        z1 = bp + bp - z1;
        z2 = lp + lp - z2;
    }
    
private:
    float sampleRate = 44100.0f;
    float g = 0.0f;  // Cutoff gain
    float resonance = 0.707f;
    float z1 = 0.0f, z2 = 0.0f;  // State variables
};
""",
        "use_cases": [
            "Synth filters (smooth sweeps)",
            "Multi-mode filter plugins",
            "Self-oscillating filters"
        ]
    },
    "moog_ladder": {
        "description": "Moog ladder filter - Classic analog modeling",
        "characteristics": ["24dB/oct rolloff", "Self-oscillation", "Characteristic warmth"],
        "code": """
class MoogLadderFilter
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void reset()
    {
        stage[0] = stage[1] = stage[2] = stage[3] = 0.0f;
        stageZ1[0] = stageZ1[1] = stageZ1[2] = stageZ1[3] = 0.0f;
    }
    
    void setCutoff(float freq)
    {
        freq = juce::jlimit(20.0f, sampleRate * 0.45f, freq);
        
        // Pre-warp cutoff frequency
        float wc = juce::MathConstants<float>::twoPi * freq / sampleRate;
        float g = 0.9892f * wc - 0.4342f * wc * wc + 0.1381f * wc * wc * wc - 0.0202f * wc * wc * wc * wc;
        
        G = g / (1.0f + g);
    }
    
    void setResonance(float res)
    {
        resonance = juce::jlimit(0.0f, 4.0f, res);
    }
    
    float processSample(float input)
    {
        // Compensate for resonance
        float S = (stage[0] + stage[1] + stage[2] + stage[3]) * 0.25f;
        float feedback = resonance * S;
        
        // Input with feedback
        float u = input - feedback;
        
        // Process 4 stages
        for (int i = 0; i < 4; ++i)
        {
            float v = (u - stageZ1[i]) * G;
            float y = v + stageZ1[i];
            stageZ1[i] = y + v;
            
            stage[i] = y;
            u = y;
        }
        
        return stage[3];
    }
    
private:
    float sampleRate = 44100.0f;
    float G = 0.0f;
    float resonance = 0.0f;
    float stage[4] = {0, 0, 0, 0};
    float stageZ1[4] = {0, 0, 0, 0};
};
"""
    }
}

# Time Domain Processing
TIME_DOMAIN = {
    "delay_line": {
        "description": "Circular buffer delay line with interpolation",
        "code": """
class DelayLine
{
public:
    void prepare(double sampleRate, float maxDelaySeconds = 2.0f)
    {
        int maxSamples = static_cast<int>(std::ceil(sampleRate * maxDelaySeconds));
        buffer.resize(maxSamples, 0.0f);
        writePos = 0;
    }
    
    void setDelay(float delaySamples)
    {
        delayInSamples = juce::jlimit(0.0f, static_cast<float>(buffer.size() - 1), delaySamples);
    }
    
    void write(float sample)
    {
        buffer[writePos] = sample;
        writePos = (writePos + 1) % buffer.size();
    }
    
    float read()
    {
        return readInterpolated(delayInSamples);
    }
    
    float readInterpolated(float delaySamples)
    {
        float readPos = writePos - delaySamples;
        while (readPos < 0.0f)
            readPos += buffer.size();
        
        int index = static_cast<int>(readPos);
        float frac = readPos - index;
        
        int nextIndex = (index + 1) % buffer.size();
        
        // Linear interpolation
        return buffer[index] * (1.0f - frac) + buffer[nextIndex] * frac;
    }
    
    float readCubic(float delaySamples)
    {
        float readPos = writePos - delaySamples;
        while (readPos < 0.0f)
            readPos += buffer.size();
        
        int index = static_cast<int>(readPos);
        float frac = readPos - index;
        
        // Get 4 samples for cubic interpolation
        int im1 = (index - 1 + buffer.size()) % buffer.size();
        int i0 = index;
        int ip1 = (index + 1) % buffer.size();
        int ip2 = (index + 2) % buffer.size();
        
        float ym1 = buffer[im1];
        float y0 = buffer[i0];
        float y1 = buffer[ip1];
        float y2 = buffer[ip2];
        
        // Catmull-Rom cubic interpolation
        float c0 = y0;
        float c1 = 0.5f * (y1 - ym1);
        float c2 = ym1 - 2.5f * y0 + 2.0f * y1 - 0.5f * y2;
        float c3 = 0.5f * (y2 - ym1) + 1.5f * (y0 - y1);
        
        return ((c3 * frac + c2) * frac + c1) * frac + c0;
    }
    
    void clear()
    {
        std::fill(buffer.begin(), buffer.end(), 0.0f);
        writePos = 0;
    }
    
private:
    std::vector<float> buffer;
    int writePos = 0;
    float delayInSamples = 0.0f;
};
""",
        "interpolation_types": {
            "none": "Fastest, aliasing artifacts",
            "linear": "Good balance, most common",
            "cubic": "Best quality, higher CPU"
        }
    },
    "fractional_delay": {
        "description": "Allpass-based fractional delay (Thiran approximation)",
        "use_cases": ["Smooth delay modulation", "Chorus/flanger effects", "Pitch shifting"],
        "code": """
class FractionalDelay
{
public:
    void setDelay(float fractionalDelay)
    {
        // Thiran all-pass approximation for fractional delay
        delay = fractionalDelay;
        
        // Calculate allpass coefficient
        float d = fractionalDelay - std::floor(fractionalDelay);
        a = (1.0f - d) / (1.0f + d);
    }
    
    float processSample(float input)
    {
        float output = -a * input + z1;
        z1 = input + a * output;
        return output;
    }
    
    void reset()
    {
        z1 = 0.0f;
    }
    
private:
    float delay = 0.0f;
    float a = 0.0f;
    float z1 = 0.0f;
};
"""
    }
}

# Dynamics Processing
DYNAMICS = {
    "rms_calculator": {
        "description": "RMS (Root Mean Square) level detection",
        "code": """
class RMSCalculator
{
public:
    void prepare(double sampleRate, float windowMs = 10.0f)
    {
        windowSize = static_cast<int>(sampleRate * windowMs / 1000.0f);
        buffer.resize(windowSize, 0.0f);
        writePos = 0;
        sum = 0.0;
    }
    
    float process(float input)
    {
        // Remove old sample from sum
        sum -= buffer[writePos];
        
        // Add new squared sample
        float squared = input * input;
        buffer[writePos] = squared;
        sum += squared;
        
        // Advance write position
        writePos = (writePos + 1) % windowSize;
        
        // Return RMS
        return std::sqrt(sum / windowSize);
    }
    
    void reset()
    {
        std::fill(buffer.begin(), buffer.end(), 0.0f);
        writePos = 0;
        sum = 0.0;
    }
    
private:
    std::vector<float> buffer;
    int windowSize = 0;
    int writePos = 0;
    double sum = 0.0;
};
""",
        "window_sizes": {
            "fast": "1-5ms (transient detection)",
            "medium": "10-30ms (compressor)",
            "slow": "50-300ms (loudness)"
        }
    },
    "peak_detector": {
        "description": "Peak envelope follower with attack/release",
        "code": """
class PeakDetector
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        setAttackTime(10.0f);
        setReleaseTime(100.0f);
    }
    
    void setAttackTime(float ms)
    {
        attackCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setReleaseTime(float ms)
    {
        releaseCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    float process(float input)
    {
        float inputAbs = std::abs(input);
        
        if (inputAbs > envelope)
        {
            // Attack
            envelope = inputAbs + attackCoeff * (envelope - inputAbs);
        }
        else
        {
            // Release
            envelope = inputAbs + releaseCoeff * (envelope - inputAbs);
        }
        
        return envelope;
    }
    
    float getCurrentLevel() const { return envelope; }
    
    void reset()
    {
        envelope = 0.0f;
    }
    
private:
    float sampleRate = 44100.0f;
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
};
"""
    },
    "envelope_follower": {
        "description": "Ballistics-based envelope detection",
        "code": """
class EnvelopeFollower
{
public:
    enum Mode { RMS, Peak };
    
    void prepare(double sampleRate, Mode detectionMode = RMS)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->mode = detectionMode;
        
        if (mode == RMS)
            rms.prepare(sampleRate, 10.0f);
        else
            peak.prepare(sampleRate);
    }
    
    void setAttackTime(float ms)
    {
        if (mode == Peak)
            peak.setAttackTime(ms);
    }
    
    void setReleaseTime(float ms)
    {
        if (mode == Peak)
            peak.setReleaseTime(ms);
    }
    
    float process(float input)
    {
        if (mode == RMS)
            return rms.process(input);
        else
            return peak.process(input);
    }
    
private:
    float sampleRate = 44100.0f;
    Mode mode = RMS;
    RMSCalculator rms;
    PeakDetector peak;
};
"""
    }
}

# FFT & Spectral Analysis
SPECTRAL_ANALYSIS = {
    "fft_processor": {
        "description": "FFT-based spectrum analyzer with window functions",
        "code": """
class FFTProcessor
{
public:
    FFTProcessor(int fftOrder = 11) // 2048 samples
        : fft(fftOrder),
          fftSize(1 << fftOrder)
    {
        fftData.resize(fftSize * 2, 0.0f);
        window.resize(fftSize);
        generateHannWindow();
    }
    
    void processFrame(const float* input, int numSamples)
    {
        // Copy input with windowing
        for (int i = 0; i < numSamples && i < fftSize; ++i)
        {
            fftData[i] = input[i] * window[i];
            fftData[fftSize + i] = 0.0f; // Clear imaginary part
        }
        
        // Perform FFT
        fft.performFrequencyOnlyForwardTransform(fftData.data());
    }
    
    float getMagnitudeForBin(int bin) const
    {
        if (bin >= 0 && bin < fftSize / 2)
            return fftData[bin];
        return 0.0f;
    }
    
    float getFrequencyForBin(int bin, float sampleRate) const
    {
        return bin * sampleRate / fftSize;
    }
    
    int getFFTSize() const { return fftSize; }
    
private:
    juce::dsp::FFT fft;
    int fftSize;
    std::vector<float> fftData;
    std::vector<float> window;
    
    void generateHannWindow()
    {
        for (int i = 0; i < fftSize; ++i)
        {
            window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * i / (fftSize - 1)));
        }
    }
};
""",
        "fft_sizes": {
            "512": "Low latency, lower resolution",
            "1024": "Good balance",
            "2048": "Standard analysis",
            "4096": "High resolution",
            "8192": "Very high resolution"
        }
    }
}


class DSPTheoryKnowledgeBase:
    """Knowledge base for DSP fundamentals and algorithms."""
    
    def __init__(self):
        self.filters = FILTER_THEORY
        self.time_domain = TIME_DOMAIN
        self.dynamics = DYNAMICS
        self.spectral = SPECTRAL_ANALYSIS
    
    def get_filter_implementation(self, filter_type: str) -> Optional[Dict]:
        """Get filter implementation by type."""
        return self.filters.get(filter_type)
    
    def get_time_domain_algorithm(self, algo_type: str) -> Optional[Dict]:
        """Get time-domain processing algorithm."""
        return self.time_domain.get(algo_type)
    
    def get_dynamics_algorithm(self, algo_type: str) -> Optional[Dict]:
        """Get dynamics processing algorithm."""
        return self.dynamics.get(algo_type)
    
    def get_spectral_algorithm(self, algo_type: str) -> Optional[Dict]:
        """Get spectral analysis algorithm."""
        return self.spectral.get(algo_type)
    
    def list_available_filters(self) -> List[str]:
        """List all available filter types."""
        return list(self.filters.keys())
    
    def list_available_algorithms(self) -> Dict[str, List[str]]:
        """List all available algorithms by category."""
        return {
            "filters": list(self.filters.keys()),
            "time_domain": list(self.time_domain.keys()),
            "dynamics": list(self.dynamics.keys()),
            "spectral": list(self.spectral.keys())
        }
