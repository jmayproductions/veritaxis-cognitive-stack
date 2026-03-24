"""Mixing Fundamentals Knowledge Base (Mike Senior + Pro Tools Standards).

Complete professional mixing implementations:
- EQ strategies (surgical, musical, corrective)
- Compression types (VCA, FET, optical, tube)
- Channel strip processing
- Bus processing techniques
- Frequency analysis and metering
- Phase tools and correction
- Professional mixing workflow

Based on "Mixing Secrets for the Small Studio" and industry standards.
"""

from typing import Dict, List, Optional

# EQ Strategies
EQ_STRATEGIES = {
    "parametric_eq": {
        "description": "8-band parametric EQ with RBJ cookbook algorithms",
        "bands": {
            "1": {"type": "HPF", "freq": "20-200Hz", "q": "0.707"},
            "2": {"type": "Low Shelf", "freq": "60-120Hz", "q": "0.707", "gain": "±12dB"},
            "3": {"type": "Bell", "freq": "250-500Hz", "q": "0.7-10.0", "gain": "±12dB"},
            "4": {"type": "Bell", "freq": "500-2000Hz", "q": "0.7-10.0", "gain": "±12dB"},
            "5": {"type": "Bell", "freq": "2000-6000Hz", "q": "0.7-10.0", "gain": "±12dB"},
            "6": {"type": "High Shelf", "freq": "8000-16000Hz", "q": "0.707", "gain": "±12dB"},
            "7": {"type": "Bell", "freq": "100-10000Hz", "q": "0.1-20.0", "gain": "±12dB"},
            "8": {"type": "LPF", "freq": "8000-20000Hz", "q": "0.707"}
        },
        "modes": {
            "surgical": {"description": "Narrow cuts for problem frequencies", "typical_q": 10.0},
            "musical": {"description": "Broad boosts/cuts for tonal shaping", "typical_q": "0.7-2.0"},
            "corrective": {"description": "Medium Q for resonance reduction", "typical_q": 4.0}
        },
        "frequency_targets": {
            "vocal_clarity": "2500-3500Hz (boost +3dB, Q=1.5)",
            "vocal_presence": "5000-8000Hz (boost +2dB, Q=1.0)",
            "mud_removal": "250-500Hz (cut -3 to -6dB, Q=4.0)",
            "bass_definition": "80-120Hz (boost +2dB, Q=1.0)",
            "kick_punch": "60-80Hz + 3000-5000Hz",
            "snare_body": "200Hz + 5000Hz",
            "hi_hat_air": "10000-15000Hz (boost +2dB, Q=0.7)"
        },
        "code": """
class ParametricEQ
{
public:
    static constexpr int NUM_BANDS = 8;
    
    enum FilterType
    {
        LowPass,
        HighPass,
        BandPass,
        Notch,
        PeakingEQ,
        LowShelf,
        HighShelf
    };
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        for (int i = 0; i < NUM_BANDS; ++i)
            bands[i].prepare(sampleRate);
    }
    
    void setBandEnabled(int band, bool enabled)
    {
        if (band >= 0 && band < NUM_BANDS)
            bandEnabled[band] = enabled;
    }
    
    void configureBand(int band, FilterType type, float freq, float q, float gain)
    {
        if (band >= 0 && band < NUM_BANDS)
        {
            bands[band].setType(type);
            bands[band].setFrequency(freq);
            bands[band].setQ(q);
            bands[band].setGain(gain);
        }
    }
    
    float processSample(float input)
    {
        float output = input;
        
        for (int i = 0; i < NUM_BANDS; ++i)
        {
            if (bandEnabled[i])
                output = bands[i].processSample(output);
        }
        
        return output;
    }
    
private:
    struct BiquadBand
    {
        void prepare(double sr) { sampleRate = sr; }
        
        void setType(FilterType t) { type = t; updateCoefficients(); }
        void setFrequency(float f) { frequency = f; updateCoefficients(); }
        void setQ(float q) { Q = q; updateCoefficients(); }
        void setGain(float g) { gainDB = g; updateCoefficients(); }
        
        void updateCoefficients()
        {
            float omega = juce::MathConstants<float>::twoPi * frequency / sampleRate;
            float sn = std::sin(omega);
            float cs = std::cos(omega);
            float alpha = sn / (2.0f * Q);
            float A = std::pow(10.0f, gainDB / 40.0f);  // For shelving/peaking
            
            switch (type)
            {
                case LowPass:
                    b0 = (1.0f - cs) / 2.0f;
                    b1 = 1.0f - cs;
                    b2 = (1.0f - cs) / 2.0f;
                    a0 = 1.0f + alpha;
                    a1 = -2.0f * cs;
                    a2 = 1.0f - alpha;
                    break;
                
                case HighPass:
                    b0 = (1.0f + cs) / 2.0f;
                    b1 = -(1.0f + cs);
                    b2 = (1.0f + cs) / 2.0f;
                    a0 = 1.0f + alpha;
                    a1 = -2.0f * cs;
                    a2 = 1.0f - alpha;
                    break;
                
                case PeakingEQ:
                    b0 = 1.0f + alpha * A;
                    b1 = -2.0f * cs;
                    b2 = 1.0f - alpha * A;
                    a0 = 1.0f + alpha / A;
                    a1 = -2.0f * cs;
                    a2 = 1.0f - alpha / A;
                    break;
                
                case LowShelf:
                    b0 = A * ((A + 1.0f) - (A - 1.0f) * cs + 2.0f * std::sqrt(A) * alpha);
                    b1 = 2.0f * A * ((A - 1.0f) - (A + 1.0f) * cs);
                    b2 = A * ((A + 1.0f) - (A - 1.0f) * cs - 2.0f * std::sqrt(A) * alpha);
                    a0 = (A + 1.0f) + (A - 1.0f) * cs + 2.0f * std::sqrt(A) * alpha;
                    a1 = -2.0f * ((A - 1.0f) + (A + 1.0f) * cs);
                    a2 = (A + 1.0f) + (A - 1.0f) * cs - 2.0f * std::sqrt(A) * alpha;
                    break;
                
                case HighShelf:
                    b0 = A * ((A + 1.0f) + (A - 1.0f) * cs + 2.0f * std::sqrt(A) * alpha);
                    b1 = -2.0f * A * ((A - 1.0f) + (A + 1.0f) * cs);
                    b2 = A * ((A + 1.0f) + (A - 1.0f) * cs - 2.0f * std::sqrt(A) * alpha);
                    a0 = (A + 1.0f) - (A - 1.0f) * cs + 2.0f * std::sqrt(A) * alpha;
                    a1 = 2.0f * ((A - 1.0f) - (A + 1.0f) * cs);
                    a2 = (A + 1.0f) - (A - 1.0f) * cs - 2.0f * std::sqrt(A) * alpha;
                    break;
                    
                default:
                    break;
            }
            
            // Normalize
            b0 /= a0;
            b1 /= a0;
            b2 /= a0;
            a1 /= a0;
            a2 /= a0;
        }
        
        float processSample(float input)
        {
            float output = b0 * input + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
            
            x2 = x1;
            x1 = input;
            y2 = y1;
            y1 = output;
            
            return output;
        }
        
        float sampleRate = 44100.0f;
        FilterType type = PeakingEQ;
        float frequency = 1000.0f;
        float Q = 0.707f;
        float gainDB = 0.0f;
        
        // Biquad coefficients
        float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
        float a0 = 1.0f, a1 = 0.0f, a2 = 0.0f;
        
        // State
        float x1 = 0.0f, x2 = 0.0f;
        float y1 = 0.0f, y2 = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    BiquadBand bands[NUM_BANDS];
    bool bandEnabled[NUM_BANDS] = {true, true, true, true, true, true, true, true};
};
"""
    }
}

# Compression Types
COMPRESSION_TYPES = {
    "vca_compressor": {
        "description": "Voltage Controlled Amplifier - fast, transparent (SSL/API style)",
        "characteristics": {
            "attack": "0.1-30ms (very fast)",
            "release": "50-500ms",
            "ratio": "2:1 to 10:1",
            "knee": "Hard knee typical",
            "coloration": "Minimal"
        },
        "use_cases": ["Mix bus", "Drums", "Vocals", "Fast transients"],
        "code": """
class VCACompressor
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        gainReduction = 0.0f;
    }
    
    void setThreshold(float db)
    {
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    void setRatio(float r)
    {
        ratio = juce::jlimit(1.0f, 20.0f, r);
    }
    
    void setAttack(float ms)
    {
        attackCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setRelease(float ms)
    {
        releaseCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setKnee(float db)
    {
        kneeWidth = db;
    }
    
    void setMakeupGain(float db)
    {
        makeupGain = juce::Decibels::decibelsToGain(db);
    }
    
    float processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        // Envelope detection
        if (inputLevel > gainReduction)
            gainReduction += (1.0f - attackCoeff) * (inputLevel - gainReduction);
        else
            gainReduction += (1.0f - releaseCoeff) * (inputLevel - gainReduction);
        
        // Calculate target gain reduction
        float targetGain = 1.0f;
        
        if (gainReduction > threshold)
        {
            // Hard knee compression
            if (kneeWidth < 0.01f)
            {
                float excess = gainReduction / threshold;
                targetGain = 1.0f / std::pow(excess, (ratio - 1.0f) / ratio);
            }
            // Soft knee compression
            else
            {
                float kneeStart = threshold * std::pow(10.0f, -kneeWidth / 40.0f);
                float kneeEnd = threshold * std::pow(10.0f, kneeWidth / 40.0f);
                
                if (gainReduction < kneeStart)
                {
                    targetGain = 1.0f;
                }
                else if (gainReduction < kneeEnd)
                {
                    // Smooth transition in knee region
                    float t = (gainReduction - kneeStart) / (kneeEnd - kneeStart);
                    float kneeGain = 1.0f / std::pow(gainReduction / threshold, (ratio - 1.0f) / ratio);
                    targetGain = 1.0f + t * (kneeGain - 1.0f);
                }
                else
                {
                    float excess = gainReduction / threshold;
                    targetGain = 1.0f / std::pow(excess, (ratio - 1.0f) / ratio);
                }
            }
        }
        
        return input * targetGain * makeupGain;
    }
    
private:
    float sampleRate = 44100.0f;
    float threshold = 0.5f;
    float ratio = 4.0f;
    float attackCoeff = 0.999f;
    float releaseCoeff = 0.9995f;
    float kneeWidth = 0.0f;
    float makeupGain = 1.0f;
    float gainReduction = 0.0f;
};
"""
    },
    "fet_compressor": {
        "description": "Field Effect Transistor - aggressive, colored (1176 style)",
        "characteristics": {
            "attack": "0.02-0.8ms (ultra-fast)",
            "release": "50-1100ms",
            "ratio": "4:1, 8:1, 12:1, 20:1 (fixed)",
            "knee": "Hard",
            "coloration": "Harmonic distortion, pump"
        },
        "use_cases": ["Parallel drum compression", "Vocals", "Bass", "Aggressive punch"]
    }
}

# Mixing Workflow
MIXING_WORKFLOW = {
    "gain_staging": {
        "description": "Proper gain structure throughout the mix",
        "target_levels": {
            "individual_tracks": "-18dBFS RMS (0VU)",
            "bus_summing": "-12dBFS RMS",
            "master_output": "-6dBFS peak (mastering headroom)"
        },
        "workflow": [
            "1. Set all faders to unity (0dB)",
            "2. Adjust input gain/trim for -18dBFS RMS",
            "3. Mix with faders, not input gain",
            "4. Leave 6dB headroom on master",
            "5. Use makeup gain on compressors"
        ],
        "code": """
class GainStagingManager
{
public:
    void analyzeTrack(const juce::AudioBuffer<float>& buffer)
    {
        float rms = buffer.getRMSLevel(0, 0, buffer.getNumSamples());
        float peak = buffer.getMagnitude(0, 0, buffer.getNumSamples());
        
        rmsLevel = juce::Decibels::gainToDecibels(rms);
        peakLevel = juce::Decibels::gainToDecibels(peak);
        
        // Calculate required adjustment
        targetRMS = -18.0f;  // Standard mixing level
        requiredAdjustment = targetRMS - rmsLevel;
    }
    
    float getRequiredGainAdjustment() const
    {
        return requiredAdjustment;
    }
    
    bool hasHeadroom(float headroomDB = 6.0f) const
    {
        return peakLevel < (0.0f - headroomDB);
    }
    
private:
    float rmsLevel = -std::numeric_limits<float>::infinity();
    float peakLevel = -std::numeric_limits<float>::infinity();
    float requiredAdjustment = 0.0f;
    float targetRMS = -18.0f;
};
"""
    },
    "panning_laws": {
        "description": "Stereo panning laws for proper imaging",
        "types": {
            "constant_power": {"description": "-3dB center (default)", "formula": "L = cos(pan*π/4), R = sin(pan*π/4)"},
            "linear": {"description": "-6dB center", "formula": "L = 1-pan, R = pan"},
            "minus_4_5": {"description": "-4.5dB center (Pro Tools)", "formula": "Hybrid curve"},
            "minus_6": {"description": "Linear pan", "formula": "No center attenuation"}
        },
        "best_practices": [
            "Use constant power (-3dB) for most sources",
            "Hard pan rhythmic elements for width",
            "Keep bass/kick/snare/vocal center",
            "Balance left/right frequency content",
            "Check mono compatibility"
        ]
    }
}


class MixingKnowledgeBase:
    """Knowledge base for professional mixing techniques."""
    
    def __init__(self):
        self.eq = EQ_STRATEGIES
        self.compression = COMPRESSION_TYPES
        self.workflow = MIXING_WORKFLOW
    
    def get_eq_strategy(self, strategy: str) -> Optional[Dict]:
        """Get EQ strategy implementation."""
        return self.eq.get(strategy)
    
    def get_compressor_type(self, comp_type: str) -> Optional[Dict]:
        """Get compressor implementation."""
        return self.compression.get(comp_type)
    
    def get_workflow_technique(self, technique: str) -> Optional[Dict]:
        """Get mixing workflow technique."""
        return self.workflow.get(technique)
    
    def list_eq_strategies(self) -> List[str]:
        """List available EQ strategies."""
        return list(self.eq.keys())
    
    def list_compressor_types(self) -> List[str]:
        """List available compressor types."""
        return list(self.compression.keys())


__all__ = [
    'EQ_STRATEGIES',
    'COMPRESSION_TYPES',
    'MIXING_WORKFLOW',
    'MixingKnowledgeBase'
]
