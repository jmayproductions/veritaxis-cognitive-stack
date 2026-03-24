"""Additive Synthesis Knowledge Base.

Advanced additive synthesis:
- 128+ sine partial oscillators
- Harmonic and inharmonic spectra
- Spectral envelope shaping (formants, filters)
- Spectral analysis and resynthesis
- Partial tracking

Production-ready additive engine for JUCE.
"""

from typing import Dict, List, Optional

# Additive Engine
ADDITIVE_ENGINE = {
    "sine_partial_bank": {
        "description": "Bank of sine oscillators for additive synthesis",
        "features": ["128+ partials", "Phase-accurate", "Smooth amplitude control"],
        "code": """
struct SinePartial
{
    float frequency = 0.0f;
    float amplitude = 0.0f;
    float targetAmplitude = 0.0f;
    float phase = 0.0f;
    bool active = false;
    
    void setFrequency(float freq)
    {
        frequency = freq;
    }
    
    void setAmplitude(float amp)
    {
        targetAmplitude = amp;
        if (amp > 0.001f)
            active = true;
    }
    
    float processSample(float sampleRate)
    {
        if (!active) return 0.0f;
        
        // Smooth amplitude changes
        amplitude += (targetAmplitude - amplitude) * 0.001f;
        
        if (amplitude < 0.0001f && targetAmplitude < 0.0001f)
        {
            active = false;
            return 0.0f;
        }
        
        // Generate sine
        float output = std::sin(phase * juce::MathConstants<float>::twoPi) * amplitude;
        
        // Advance phase
        phase += frequency / sampleRate;
        if (phase >= 1.0f) phase -= 1.0f;
        
        return output;
    }
};

class AdditiveEngine
{
public:
    static constexpr int MAX_PARTIALS = 128;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Initialize all partials
        for (auto& partial : partials)
        {
            partial.phase = 0.0f;
            partial.amplitude = 0.0f;
            partial.active = false;
        }
    }
    
    void setPartial(int index, float frequency, float amplitude)
    {
        if (index < 0 || index >= MAX_PARTIALS) return;
        
        partials[index].setFrequency(frequency);
        partials[index].setAmplitude(amplitude);
    }
    
    void setHarmonicAmplitudes(float fundamental, const std::vector<float>& amplitudes)
    {
        for (size_t i = 0; i < amplitudes.size() && i < MAX_PARTIALS; i++)
        {
            float freq = fundamental * (i + 1);  // Harmonic series
            partials[i].setFrequency(freq);
            partials[i].setAmplitude(amplitudes[i]);
        }
    }
    
    void clearPartials()
    {
        for (auto& partial : partials)
        {
            partial.setAmplitude(0.0f);
        }
    }
    
    float processSample()
    {
        float sum = 0.0f;
        int activeCount = 0;
        
        for (auto& partial : partials)
        {
            if (partial.active)
            {
                sum += partial.processSample(sampleRate);
                activeCount++;
            }
        }
        
        // Normalize by number of active partials
        if (activeCount > 0)
            return sum / std::sqrt(static_cast<float>(activeCount));
        
        return 0.0f;
    }
    
    int getActivePartialCount() const
    {
        int count = 0;
        for (const auto& partial : partials)
        {
            if (partial.active) count++;
        }
        return count;
    }
    
private:
    float sampleRate = 44100.0f;
    SinePartial partials[MAX_PARTIALS];
};
"""
    }
}

# Harmonic Series
HARMONIC_SERIES = {
    "spectrum_generator": {
        "description": "Generate harmonic and inharmonic frequency spectra",
        "spectra": ["Harmonic", "Odd harmonics", "Inharmonic", "Stretched", "Compressed"],
        "code": """
class HarmonicSeriesGenerator
{
public:
    enum SpectrumType
    {
        Harmonic,           // 1, 2, 3, 4, 5...
        OddHarmonics,       // 1, 3, 5, 7, 9...
        Inharmonic,         // Bell-like: sqrt ratios
        GoldenRatio,        // 1, 1.618, 2.618, 4.236...
        Stretched,          // Piano-like: f * (1 + B*n^2)
        Compressed,         // f / (1 + B*n^2)
        Fibonacci,          // 1, 1, 2, 3, 5, 8, 13...
        PrimeNumbers        // 2, 3, 5, 7, 11, 13, 17...
    };
    
    static std::vector<float> generateFrequencies(float fundamental, 
                                                   SpectrumType type,
                                                   int numPartials,
                                                   float stretch = 0.0001f)
    {
        std::vector<float> frequencies;
        frequencies.reserve(numPartials);
        
        switch (type)
        {
            case Harmonic:
                for (int n = 1; n <= numPartials; n++)
                    frequencies.push_back(fundamental * n);
                break;
            
            case OddHarmonics:
                for (int n = 1; n <= numPartials; n++)
                    frequencies.push_back(fundamental * (2 * n - 1));
                break;
            
            case Inharmonic:
                // Bell-like: square root ratios
                for (int n = 1; n <= numPartials; n++)
                    frequencies.push_back(fundamental * std::sqrt(static_cast<float>(n)));
                break;
            
            case GoldenRatio:
            {
                float phi = 1.618033988749f;
                float ratio = 1.0f;
                for (int n = 0; n < numPartials; n++)
                {
                    frequencies.push_back(fundamental * ratio);
                    ratio *= phi;
                    if (ratio > 100.0f) ratio = 1.0f;  // Wrap around
                }
                break;
            }
            
            case Stretched:
                // Piano-like inharmonicity
                for (int n = 1; n <= numPartials; n++)
                {
                    float ratio = n * std::sqrt(1.0f + stretch * n * n);
                    frequencies.push_back(fundamental * ratio);
                }
                break;
            
            case Compressed:
                for (int n = 1; n <= numPartials; n++)
                {
                    float ratio = n / std::sqrt(1.0f + stretch * n * n);
                    frequencies.push_back(fundamental * ratio);
                }
                break;
            
            case Fibonacci:
            {
                int fib1 = 1, fib2 = 1;
                frequencies.push_back(fundamental * 1.0f);
                for (int n = 1; n < numPartials; n++)
                {
                    int fibNext = fib1 + fib2;
                    frequencies.push_back(fundamental * fibNext);
                    fib1 = fib2;
                    fib2 = fibNext;
                    if (fibNext > 1000) { fib1 = 1; fib2 = 1; }
                }
                break;
            }
            
            case PrimeNumbers:
            {
                std::vector<int> primes = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53};
                for (int n = 0; n < numPartials && n < primes.size(); n++)
                    frequencies.push_back(fundamental * primes[n]);
                break;
            }
        }
        
        return frequencies;
    }
    
    static std::vector<float> generateAmplitudes(int numPartials, 
                                                  float rolloff = 1.0f)
    {
        std::vector<float> amplitudes;
        amplitudes.reserve(numPartials);
        
        // 1/n rolloff (sawtooth-like)
        for (int n = 1; n <= numPartials; n++)
        {
            float amp = 1.0f / std::pow(static_cast<float>(n), rolloff);
            amplitudes.push_back(amp);
        }
        
        return amplitudes;
    }
};
"""
    }
}

# Spectral Envelopes
SPECTRAL_ENVELOPES = {
    "envelope_shaper": {
        "description": "Spectral envelope shaping for timbre control",
        "shapes": ["Formant peaks", "Band-pass", "Low-pass", "High-pass", "Comb filter"],
        "code": """
class SpectralEnvelopeShaper
{
public:
    enum EnvelopeShape
    {
        Flat,              // No shaping
        Sawtooth,          // 1/n (bright)
        Square,            // Odd harmonics
        Triangle,          // 1/n^2 (soft)
        FormantPeak,       // Vocal formant
        BandPass,          // Center frequency emphasis
        LowPass,           // High frequency rolloff
        HighPass,          // Low frequency rolloff
        Comb,              // Every nth harmonic
        Resonant           // Resonant peak
    };
    
    static std::vector<float> shapeAmplitudes(const std::vector<float>& frequencies,
                                               EnvelopeShape shape,
                                               float centerFreq = 1000.0f,
                                               float bandwidth = 500.0f,
                                               float resonance = 2.0f)
    {
        std::vector<float> amplitudes;
        amplitudes.reserve(frequencies.size());
        
        for (size_t i = 0; i < frequencies.size(); i++)
        {
            float freq = frequencies[i];
            float amp = 1.0f;
            
            switch (shape)
            {
                case Flat:
                    amp = 1.0f;
                    break;
                
                case Sawtooth:
                    amp = 1.0f / (i + 1);
                    break;
                
                case Square:
                    amp = (i % 2 == 0) ? (1.0f / (i + 1)) : 0.0f;
                    break;
                
                case Triangle:
                    amp = 1.0f / ((i + 1) * (i + 1));
                    break;
                
                case FormantPeak:
                {
                    // Gaussian peak around center frequency
                    float distance = std::abs(freq - centerFreq) / bandwidth;
                    amp = std::exp(-distance * distance);
                    break;
                }
                
                case BandPass:
                {
                    float distance = std::abs(freq - centerFreq) / bandwidth;
                    if (distance < 1.0f)
                        amp = std::cos(distance * juce::MathConstants<float>::halfPi);
                    else
                        amp = 0.0f;
                    break;
                }
                
                case LowPass:
                {
                    float cutoff = centerFreq;
                    if (freq > cutoff)
                    {
                        float slope = (freq - cutoff) / cutoff;
                        amp = 1.0f / (1.0f + slope * slope);
                    }
                    break;
                }
                
                case HighPass:
                {
                    float cutoff = centerFreq;
                    if (freq < cutoff)
                    {
                        float slope = (cutoff - freq) / cutoff;
                        amp = 1.0f / (1.0f + slope * slope);
                    }
                    break;
                }
                
                case Comb:
                {
                    int period = static_cast<int>(centerFreq);
                    amp = (i % period == 0) ? 1.0f : 0.1f;
                    break;
                }
                
                case Resonant:
                {
                    // Resonant peak with Q factor
                    float distance = std::abs(freq - centerFreq) / centerFreq;
                    amp = resonance / (1.0f + resonance * distance * distance);
                    break;
                }
            }
            
            amplitudes.push_back(amp);
        }
        
        return amplitudes;
    }
};
"""
    }
}

# Spectral Analysis and Resynthesis
SPECTRAL_ANALYSIS = {
    "resynthesis": {
        "description": "FFT analysis to additive resynthesis with partial tracking",
        "features": ["FFT analysis", "Peak detection", "Partial tracking", "Real-time resynthesis"],
        "code": """
struct TrackedPartial
{
    float frequency;
    float amplitude;
    float phase;
    int binIndex;
};

class SpectralAnalyzer
{
public:
    void prepare(double sampleRate, int fftSize = 2048)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->fftSize = fftSize;
        
        fftData.resize(fftSize * 2, 0.0f);
        window.resize(fftSize);
        
        // Create Hann window
        for (int i = 0; i < fftSize; i++)
        {
            window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * 
                                                 i / (fftSize - 1)));
        }
        
        fft = std::make_unique<juce::dsp::FFT>(static_cast<int>(std::log2(fftSize)));
    }
    
    std::vector<TrackedPartial> analyzeFrame(const float* audioData)
    {
        // Copy and window audio data
        for (int i = 0; i < fftSize; i++)
        {
            fftData[i] = audioData[i] * window[i];
            fftData[i + fftSize] = 0.0f;  // Zero imaginary part
        }
        
        // Perform FFT
        fft->performRealOnlyForwardTransform(fftData.data());
        
        // Find peaks (partials)
        std::vector<TrackedPartial> partials;
        
        for (int bin = 2; bin < fftSize / 2 - 2; bin++)
        {
            float real = fftData[bin * 2];
            float imag = fftData[bin * 2 + 1];
            float magnitude = std::sqrt(real * real + imag * imag);
            
            // Peak detection (local maximum)
            float prevMag = std::sqrt(fftData[(bin - 1) * 2] * fftData[(bin - 1) * 2] +
                                      fftData[(bin - 1) * 2 + 1] * fftData[(bin - 1) * 2 + 1]);
            float nextMag = std::sqrt(fftData[(bin + 1) * 2] * fftData[(bin + 1) * 2] +
                                      fftData[(bin + 1) * 2 + 1] * fftData[(bin + 1) * 2 + 1]);
            
            if (magnitude > prevMag && magnitude > nextMag && magnitude > 0.01f)
            {
                TrackedPartial partial;
                
                // Parabolic interpolation for better frequency estimate
                float alpha = prevMag;
                float beta = magnitude;
                float gamma = nextMag;
                float delta = 0.5f * (alpha - gamma) / (alpha - 2.0f * beta + gamma);
                
                partial.binIndex = bin;
                partial.frequency = (bin + delta) * sampleRate / fftSize;
                partial.amplitude = magnitude / fftSize;
                partial.phase = std::atan2(imag, real);
                
                partials.push_back(partial);
            }
        }
        
        // Sort by amplitude (strongest partials first)
        std::sort(partials.begin(), partials.end(),
                 [](const TrackedPartial& a, const TrackedPartial& b) {
                     return a.amplitude > b.amplitude;
                 });
        
        return partials;
    }
    
private:
    float sampleRate = 44100.0f;
    int fftSize = 2048;
    std::vector<float> fftData;
    std::vector<float> window;
    std::unique_ptr<juce::dsp::FFT> fft;
};

class AdditiveResynthesizer
{
public:
    void prepare(double sampleRate)
    {
        engine.prepare(sampleRate);
        analyzer.prepare(sampleRate, 2048);
    }
    
    void analyzeAndResynthesize(const float* inputAudio, int numSamples)
    {
        // Analyze frame
        auto partials = analyzer.analyzeFrame(inputAudio);
        
        // Update additive engine with tracked partials
        engine.clearPartials();
        
        int maxPartials = std::min(static_cast<int>(partials.size()), 
                                   AdditiveEngine::MAX_PARTIALS);
        
        for (int i = 0; i < maxPartials; i++)
        {
            engine.setPartial(i, partials[i].frequency, partials[i].amplitude);
        }
    }
    
    float processSample()
    {
        return engine.processSample();
    }
    
private:
    AdditiveEngine engine;
    SpectralAnalyzer analyzer;
};
"""
    }
}


class AdditiveSynthesisKnowledgeBase:
    """Knowledge base for additive synthesis."""
    
    def __init__(self):
        self.engine = ADDITIVE_ENGINE
        self.harmonic = HARMONIC_SERIES
        self.envelopes = SPECTRAL_ENVELOPES
        self.analysis = SPECTRAL_ANALYSIS
    
    def get_additive_engine(self) -> Optional[Dict]:
        """Get additive synthesis engine with 128 partials."""
        return self.engine.get("sine_partial_bank")
    
    def get_harmonic_generator(self) -> Optional[Dict]:
        """Get harmonic series spectrum generator."""
        return self.harmonic.get("spectrum_generator")
    
    def get_envelope_shaper(self) -> Optional[Dict]:
        """Get spectral envelope shaping."""
        return self.envelopes.get("envelope_shaper")
    
    def get_resynthesizer(self) -> Optional[Dict]:
        """Get spectral analysis and resynthesis."""
        return self.analysis.get("resynthesis")
    
    def list_spectrum_types(self) -> List[str]:
        """List available spectrum types."""
        return ["Harmonic", "OddHarmonics", "Inharmonic", "GoldenRatio", 
                "Stretched", "Compressed", "Fibonacci", "PrimeNumbers"]
    
    def list_envelope_shapes(self) -> List[str]:
        """List available spectral envelope shapes."""
        return ["Flat", "Sawtooth", "Square", "Triangle", "FormantPeak",
                "BandPass", "LowPass", "HighPass", "Comb", "Resonant"]


__all__ = [
    'ADDITIVE_ENGINE',
    'HARMONIC_SERIES',
    'SPECTRAL_ENVELOPES',
    'SPECTRAL_ANALYSIS',
    'AdditiveSynthesisKnowledgeBase'
]
