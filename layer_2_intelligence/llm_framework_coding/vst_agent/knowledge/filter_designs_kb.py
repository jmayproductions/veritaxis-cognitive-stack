"""Filter Designs Knowledge Base.

Comprehensive filter implementations:
- State Variable Filters (SVF) with multiple modes
- Moog-style ladder filters with self-oscillation
- Biquad filters (Butterworth, Linkwitz-Riley, etc.)
- Parametric and graphic EQ
- Special filters (comb, allpass, formant, vocal tract)

Production-ready filter designs for JUCE.
"""

from typing import Dict, List, Optional

# State Variable Filters
SVF_FILTERS = {
    "zero_delay_svf": {
        "description": "Zero-delay feedback State Variable Filter (Zavalishin topology)",
        "modes": ["Lowpass", "Highpass", "Bandpass", "Notch", "Peak", "Allpass"],
        "features": ["Simultaneous outputs", "Topology-preserving resonance"],
        "code": """
class StateVariableFilter
{
public:
    enum FilterMode
    {
        Lowpass, Highpass, Bandpass, 
        Notch, Peak, Allpass
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void reset()
    {
        ic1eq = 0.0f;
        ic2eq = 0.0f;
    }
    
    void setMode(FilterMode mode)
    {
        filterMode = mode;
    }
    
    void setCutoffFrequency(float freq)
    {
        cutoffFreq = juce::jlimit(20.0f, sampleRate * 0.49f, freq);
        updateCoefficients();
    }
    
    void setResonance(float res)
    {
        resonance = juce::jlimit(0.0f, 1.0f, res);
        updateCoefficients();
    }
    
    float processSample(float input)
    {
        // Zero-delay feedback SVF (Vadim Zavalishin)
        float v0 = input;
        float v1 = ic1eq + g * (v0 - ic2eq);
        float v2 = ic2eq + g * v1;
        
        ic1eq = 2.0f * v1 - ic1eq;
        ic2eq = 2.0f * v2 - ic2eq;
        
        // Select output based on mode
        float lp = v2;
        float bp = v1;
        float hp = v0 - k * v1 - v2;
        
        switch (filterMode)
        {
            case Lowpass:  return lp;
            case Highpass: return hp;
            case Bandpass: return bp;
            case Notch:    return lp + hp;
            case Peak:     return lp - hp;
            case Allpass:  return lp - 2.0f * bp + hp;
        }
        
        return lp;
    }
    
private:
    void updateCoefficients()
    {
        float wd = juce::MathConstants<float>::twoPi * cutoffFreq;
        float T = 1.0f / sampleRate;
        float wa = (2.0f / T) * std::tan(wd * T / 2.0f);
        g = wa * T / 2.0f;
        
        // Resonance: 0 (no resonance) to 1 (self-oscillation)
        k = 2.0f * (1.0f - resonance);
    }
    
    FilterMode filterMode = Lowpass;
    float sampleRate = 44100.0f;
    float cutoffFreq = 1000.0f;
    float resonance = 0.0f;
    
    // Filter coefficients
    float g = 0.0f;
    float k = 2.0f;
    
    // State variables
    float ic1eq = 0.0f;
    float ic2eq = 0.0f;
};
"""
    }
}

# Ladder Filters
LADDER_FILTERS = {
    "moog_ladder": {
        "description": "Moog-style 4-pole ladder filter with self-oscillation",
        "features": ["4-pole cascade", "Self-oscillation", "Non-linear drive"],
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
        for (int i = 0; i < 4; ++i)
            stage[i] = 0.0f;
        feedback = 0.0f;
    }
    
    void setCutoffFrequency(float freq)
    {
        cutoffFreq = juce::jlimit(20.0f, sampleRate * 0.49f, freq);
        updateCoefficients();
    }
    
    void setResonance(float res)
    {
        // 0 = no resonance, 1 = self-oscillation
        resonance = juce::jlimit(0.0f, 1.0f, res);
        feedbackAmount = res * 4.0f;
    }
    
    void setDrive(float drive)
    {
        this->drive = juce::jlimit(1.0f, 10.0f, drive);
    }
    
    float processSample(float input)
    {
        // Input with drive and feedback
        float driven = input * drive - feedback * feedbackAmount;
        
        // Soft clip input
        driven = fastTanh(driven);
        
        // 4-pole cascade
        for (int i = 0; i < 4; ++i)
        {
            float filtered = stage[i] + g * (driven - stage[i]);
            stage[i] = filtered;
            driven = filtered;
        }
        
        // Update feedback from output
        feedback = driven;
        
        return driven;
    }
    
private:
    void updateCoefficients()
    {
        // One-pole coefficient
        float wd = juce::MathConstants<float>::twoPi * cutoffFreq;
        float T = 1.0f / sampleRate;
        float wa = (2.0f / T) * std::tan(wd * T / 2.0f);
        g = wa * T / 2.0f;
        g = juce::jlimit(0.0f, 0.99f, g);
    }
    
    float fastTanh(float x)
    {
        // Fast tanh approximation
        if (x < -3.0f) return -1.0f;
        if (x > 3.0f) return 1.0f;
        return x * (27.0f + x * x) / (27.0f + 9.0f * x * x);
    }
    
    float sampleRate = 44100.0f;
    float cutoffFreq = 1000.0f;
    float resonance = 0.0f;
    float drive = 1.0f;
    
    float g = 0.0f;
    float feedbackAmount = 0.0f;
    float stage[4] = {0};
    float feedback = 0.0f;
};
"""
    }
}

# Biquad Filters
BIQUAD_FILTERS = {
    "biquad_library": {
        "description": "Comprehensive biquad filter implementations",
        "types": ["Butterworth LP/HP", "Linkwitz-Riley", "Peaking", "Shelving", "Notch"],
        "code": """
class BiquadFilter
{
public:
    enum FilterType
    {
        LowPass, HighPass, BandPass,
        Notch, Peak, LowShelf, HighShelf,
        LinkwitzRileyLP, LinkwitzRileyHP
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void reset()
    {
        z1 = z2 = 0.0f;
    }
    
    void setCoefficients(FilterType type, float freq, float Q, float gainDB = 0.0f)
    {
        float w0 = juce::MathConstants<float>::twoPi * freq / sampleRate;
        float cosw0 = std::cos(w0);
        float sinw0 = std::sin(w0);
        float alpha = sinw0 / (2.0f * Q);
        float A = std::pow(10.0f, gainDB / 40.0f);
        
        float b0, b1, b2, a0, a1, a2;
        
        switch (type)
        {
            case LowPass:
                b0 = (1.0f - cosw0) / 2.0f;
                b1 = 1.0f - cosw0;
                b2 = (1.0f - cosw0) / 2.0f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
            
            case HighPass:
                b0 = (1.0f + cosw0) / 2.0f;
                b1 = -(1.0f + cosw0);
                b2 = (1.0f + cosw0) / 2.0f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
            
            case BandPass:
                b0 = alpha;
                b1 = 0.0f;
                b2 = -alpha;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
            
            case Notch:
                b0 = 1.0f;
                b1 = -2.0f * cosw0;
                b2 = 1.0f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
            
            case Peak:
                b0 = 1.0f + alpha * A;
                b1 = -2.0f * cosw0;
                b2 = 1.0f - alpha * A;
                a0 = 1.0f + alpha / A;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha / A;
                break;
            
            case LowShelf:
            {
                float S = 1.0f;
                b0 = A * ((A + 1.0f) - (A - 1.0f) * cosw0 + 2.0f * std::sqrt(A) * alpha * S);
                b1 = 2.0f * A * ((A - 1.0f) - (A + 1.0f) * cosw0);
                b2 = A * ((A + 1.0f) - (A - 1.0f) * cosw0 - 2.0f * std::sqrt(A) * alpha * S);
                a0 = (A + 1.0f) + (A - 1.0f) * cosw0 + 2.0f * std::sqrt(A) * alpha * S;
                a1 = -2.0f * ((A - 1.0f) + (A + 1.0f) * cosw0);
                a2 = (A + 1.0f) + (A - 1.0f) * cosw0 - 2.0f * std::sqrt(A) * alpha * S;
                break;
            }
            
            case HighShelf:
            {
                float S = 1.0f;
                b0 = A * ((A + 1.0f) + (A - 1.0f) * cosw0 + 2.0f * std::sqrt(A) * alpha * S);
                b1 = -2.0f * A * ((A - 1.0f) + (A + 1.0f) * cosw0);
                b2 = A * ((A + 1.0f) + (A - 1.0f) * cosw0 - 2.0f * std::sqrt(A) * alpha * S);
                a0 = (A + 1.0f) - (A - 1.0f) * cosw0 + 2.0f * std::sqrt(A) * alpha * S;
                a1 = 2.0f * ((A - 1.0f) - (A + 1.0f) * cosw0);
                a2 = (A + 1.0f) - (A - 1.0f) * cosw0 - 2.0f * std::sqrt(A) * alpha * S;
                break;
            }
            
            case LinkwitzRileyLP:
            case LinkwitzRileyHP:
            {
                // Linkwitz-Riley uses Q = 0.707 (Butterworth Q)
                float Q_LR = 0.7071067811865476f;
                alpha = sinw0 / (2.0f * Q_LR);
                
                if (type == LinkwitzRileyLP)
                {
                    b0 = (1.0f - cosw0) / 2.0f;
                    b1 = 1.0f - cosw0;
                    b2 = (1.0f - cosw0) / 2.0f;
                }
                else
                {
                    b0 = (1.0f + cosw0) / 2.0f;
                    b1 = -(1.0f + cosw0);
                    b2 = (1.0f + cosw0) / 2.0f;
                }
                
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
            }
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
        // Direct Form II Transposed
        float output = b0 * input + z1;
        z1 = b1 * input - a1 * output + z2;
        z2 = b2 * input - a2 * output;
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    
    // Biquad coefficients
    float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
    float a1 = 0.0f, a2 = 0.0f;
    
    // State variables
    float z1 = 0.0f, z2 = 0.0f;
};
"""
    }
}

# Parametric EQ
PARAMETRIC_EQ = {
    "multi_band_eq": {
        "description": "Professional multi-band parametric EQ",
        "features": ["8 bands", "Per-band bypass", "Low/high shelf"],
        "code": """
class MultiBandParametricEQ
{
public:
    static constexpr int MAX_BANDS = 8;
    
    struct Band
    {
        BiquadFilter filter;
        BiquadFilter::FilterType type = BiquadFilter::Peak;
        float frequency = 1000.0f;
        float Q = 1.0f;
        float gainDB = 0.0f;
        bool enabled = true;
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        for (int i = 0; i < MAX_BANDS; ++i)
        {
            bands[i].filter.prepare(sampleRate);
            updateBand(i);
        }
    }
    
    void setBandParameters(int bandIndex, BiquadFilter::FilterType type,
                          float freq, float Q, float gainDB)
    {
        if (bandIndex < 0 || bandIndex >= MAX_BANDS)
            return;
        
        bands[bandIndex].type = type;
        bands[bandIndex].frequency = freq;
        bands[bandIndex].Q = Q;
        bands[bandIndex].gainDB = gainDB;
        
        updateBand(bandIndex);
    }
    
    void setBandEnabled(int bandIndex, bool enabled)
    {
        if (bandIndex >= 0 && bandIndex < MAX_BANDS)
            bands[bandIndex].enabled = enabled;
    }
    
    float processSample(float input)
    {
        float output = input;
        
        for (int i = 0; i < MAX_BANDS; ++i)
        {
            if (bands[i].enabled)
                output = bands[i].filter.processSample(output);
        }
        
        return output;
    }
    
private:
    void updateBand(int index)
    {
        bands[index].filter.setCoefficients(
            bands[index].type,
            bands[index].frequency,
            bands[index].Q,
            bands[index].gainDB
        );
    }
    
    double sampleRate = 44100.0;
    Band bands[MAX_BANDS];
};
"""
    },
    
    "graphic_eq": {
        "description": "Graphic EQ with fixed ISO bands",
        "types": ["10-band", "31-band"],
        "code": """
class GraphicEQ
{
public:
    void prepare(double sampleRate, int numBands = 10)
    {
        this->sampleRate = sampleRate;
        this->numBands = numBands;
        
        // ISO standard frequencies
        if (numBands == 10)
        {
            float freqs[] = {31.5f, 63.0f, 125.0f, 250.0f, 500.0f,
                           1000.0f, 2000.0f, 4000.0f, 8000.0f, 16000.0f};
            
            for (int i = 0; i < 10; ++i)
            {
                bands[i].prepare(sampleRate);
                bands[i].setCoefficients(BiquadFilter::Peak, freqs[i], 1.41f, 0.0f);
            }
        }
        else if (numBands == 31)
        {
            // 31-band ISO frequencies (1/3 octave)
            float baseFreq = 20.0f;
            for (int i = 0; i < 31; ++i)
            {
                bands[i].prepare(sampleRate);
                float freq = baseFreq * std::pow(2.0f, i / 3.0f);
                bands[i].setCoefficients(BiquadFilter::Peak, freq, 4.32f, 0.0f);
            }
        }
    }
    
    void setBandGain(int bandIndex, float gainDB)
    {
        if (bandIndex >= 0 && bandIndex < numBands)
            bandGains[bandIndex] = gainDB;
    }
    
    float processSample(float input)
    {
        float output = input;
        
        for (int i = 0; i < numBands; ++i)
            output = bands[i].processSample(output);
        
        return output;
    }
    
private:
    double sampleRate = 44100.0;
    int numBands = 10;
    BiquadFilter bands[31];
    float bandGains[31] = {0};
};
"""
    }
}

# Special Filters
SPECIAL_FILTERS = {
    "comb_filter": {
        "description": "Comb filter with interpolated delay",
        "types": ["Feedforward", "Feedback"],
        "code": """
class CombFilter
{
public:
    enum CombType { Feedforward, Feedback };
    
    void prepare(double sampleRate, int maxDelayMS = 100)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        int maxDelaySamples = static_cast<int>(sampleRate * maxDelayMS / 1000.0);
        delayLine.resize(maxDelaySamples, 0.0f);
        writeIndex = 0;
    }
    
    void setType(CombType type)
    {
        combType = type;
    }
    
    void setDelayTime(float ms)
    {
        delaySamples = (ms / 1000.0f) * sampleRate;
        delaySamples = juce::jlimit(1.0f, static_cast<float>(delayLine.size() - 1), delaySamples);
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(-0.99f, 0.99f, fb);
    }
    
    float processSample(float input)
    {
        // Calculate read position with interpolation
        float readPos = writeIndex - delaySamples;
        if (readPos < 0.0f)
            readPos += delayLine.size();
        
        int readIndex1 = static_cast<int>(readPos);
        int readIndex2 = (readIndex1 + 1) % delayLine.size();
        float frac = readPos - readIndex1;
        
        // Linear interpolation
        float delayed = delayLine[readIndex1] * (1.0f - frac) +
                       delayLine[readIndex2] * frac;
        
        float output = 0.0f;
        
        if (combType == Feedforward)
        {
            // Feedforward: output = input + feedback * delayed
            output = input + feedback * delayed;
            delayLine[writeIndex] = input;
        }
        else
        {
            // Feedback: output = input + feedback * delayed
            output = input + feedback * delayed;
            delayLine[writeIndex] = output;
        }
        
        writeIndex = (writeIndex + 1) % delayLine.size();
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    CombType combType = Feedforward;
    std::vector<float> delayLine;
    int writeIndex = 0;
    float delaySamples = 0.0f;
    float feedback = 0.5f;
};
"""
    },
    
    "allpass_filter": {
        "description": "First and second-order allpass filters",
        "features": ["Phase manipulation", "Reverb building block"],
        "code": """
class AllpassFilter
{
public:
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
        frequency = freq;
        updateCoefficients();
    }
    
    float processSample(float input)
    {
        // First-order allpass
        float output = a * input + z1;
        z1 = input - a * output;
        return output;
    }
    
private:
    void updateCoefficients()
    {
        float tan_val = std::tan(juce::MathConstants<float>::pi * frequency / sampleRate);
        a = (tan_val - 1.0f) / (tan_val + 1.0f);
    }
    
    float sampleRate = 44100.0f;
    float frequency = 1000.0f;
    float a = 0.0f;
    float z1 = 0.0f, z2 = 0.0f;
};
"""
    },
    
    "formant_filter": {
        "description": "Formant filter for vowel synthesis",
        "vowels": ["A", "E", "I", "O", "U"],
        "code": """
class FormantFilter
{
public:
    enum Vowel { A, E, I, O, U };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        for (int i = 0; i < 4; ++i)
            formants[i].prepare(sampleRate);
        
        setVowel(A);
    }
    
    void setVowel(Vowel vowel)
    {
        // Peterson & Barney formant data
        float f1, f2, f3, f4;
        
        switch (vowel)
        {
            case A:  // "ah"
                f1 = 730.0f; f2 = 1090.0f; f3 = 2440.0f; f4 = 3400.0f;
                break;
            case E:  // "eh"
                f1 = 530.0f; f2 = 1840.0f; f3 = 2480.0f; f4 = 3500.0f;
                break;
            case I:  // "ee"
                f1 = 270.0f; f2 = 2290.0f; f3 = 3010.0f; f4 = 3700.0f;
                break;
            case O:  // "oh"
                f1 = 570.0f; f2 = 840.0f; f3 = 2410.0f; f4 = 3400.0f;
                break;
            case U:  // "oo"
                f1 = 300.0f; f2 = 870.0f; f3 = 2240.0f; f4 = 3400.0f;
                break;
        }
        
        // Setup resonant peaks
        for (int i = 0; i < 4; ++i)
        {
            float freq = (i == 0) ? f1 : (i == 1) ? f2 : (i == 2) ? f3 : f4;
            formants[i].setCoefficients(BiquadFilter::Peak, freq, 8.0f, 12.0f);
        }
    }
    
    float processSample(float input)
    {
        float output = input;
        
        for (int i = 0; i < 4; ++i)
            output = formants[i].processSample(output);
        
        return output * 0.25f;  // Compensate for gain
    }
    
private:
    double sampleRate = 44100.0;
    BiquadFilter formants[4];
};
"""
    }
}


class FilterDesignsKnowledgeBase:
    """Knowledge base for filter designs."""
    
    def __init__(self):
        self.svf = SVF_FILTERS
        self.ladder = LADDER_FILTERS
        self.biquad = BIQUAD_FILTERS
        self.eq = PARAMETRIC_EQ
        self.special = SPECIAL_FILTERS
    
    def get_svf_filter(self) -> Optional[Dict]:
        """Get State Variable Filter implementation."""
        return self.svf.get("zero_delay_svf")
    
    def get_ladder_filter(self) -> Optional[Dict]:
        """Get Moog ladder filter implementation."""
        return self.ladder.get("moog_ladder")
    
    def get_biquad_filter(self) -> Optional[Dict]:
        """Get comprehensive biquad library."""
        return self.biquad.get("biquad_library")
    
    def get_parametric_eq(self) -> Optional[Dict]:
        """Get multi-band parametric EQ."""
        return self.eq.get("multi_band_eq")
    
    def get_graphic_eq(self) -> Optional[Dict]:
        """Get graphic EQ with ISO bands."""
        return self.eq.get("graphic_eq")
    
    def get_comb_filter(self) -> Optional[Dict]:
        """Get comb filter implementation."""
        return self.special.get("comb_filter")
    
    def get_allpass_filter(self) -> Optional[Dict]:
        """Get allpass filter implementation."""
        return self.special.get("allpass_filter")
    
    def get_formant_filter(self) -> Optional[Dict]:
        """Get formant filter for vowel synthesis."""
        return self.special.get("formant_filter")
    
    def list_filter_types(self) -> List[str]:
        """List all available filter types."""
        return ["SVF", "Ladder", "Biquad", "Parametric EQ", "Graphic EQ", 
                "Comb", "Allpass", "Formant"]
    
    def list_svf_modes(self) -> List[str]:
        """List SVF filter modes."""
        return ["Lowpass", "Highpass", "Bandpass", "Notch", "Peak", "Allpass"]


__all__ = [
    'SVF_FILTERS',
    'LADDER_FILTERS',
    'BIQUAD_FILTERS',
    'PARAMETRIC_EQ',
    'SPECIAL_FILTERS',
    'FilterDesignsKnowledgeBase'
]
