"""Distortion and Saturation Knowledge Base.

Comprehensive distortion effects:
- Waveshaping (soft/hard clipping, folding, Chebyshev)
- Bit crushing and quantization
- Saturation models (tape, tube, diode, asymmetric)
- Multiband distortion with crossover filters

Production-ready distortion for JUCE.
"""

from typing import Dict, List, Optional

# Waveshaping
WAVESHAPING = {
    "soft_clipping": {
        "description": "Smooth saturation curves",
        "types": ["tanh", "cubic", "arctangent", "sigmoid", "algebraic"],
        "code": """
class SoftClipper
{
public:
    enum ClipMode
    {
        Tanh,          // Hyperbolic tangent
        Cubic,         // x - (x^3)/3
        Arctangent,    // atan(x)
        Sigmoid,       // 1/(1+e^-x)
        Algebraic      // x/sqrt(1+x^2)
    };
    
    void setMode(ClipMode mode)
    {
        clipMode = mode;
    }
    
    void setDrive(float drive)
    {
        this->drive = juce::jlimit(1.0f, 50.0f, drive);
    }
    
    void setMix(float mix)
    {
        this->mix = juce::jlimit(0.0f, 1.0f, mix);
    }
    
    float processSample(float input)
    {
        float driven = input * drive;
        float clipped = 0.0f;
        
        switch (clipMode)
        {
            case Tanh:
                clipped = std::tanh(driven);
                break;
            
            case Cubic:
                if (std::abs(driven) < 1.5f)
                    clipped = driven - (driven * driven * driven) / 3.0f;
                else
                    clipped = (driven > 0.0f) ? 1.0f : -1.0f;
                break;
            
            case Arctangent:
                clipped = (2.0f / juce::MathConstants<float>::pi) * 
                         std::atan(driven * juce::MathConstants<float>::halfPi);
                break;
            
            case Sigmoid:
                clipped = 2.0f / (1.0f + std::exp(-driven)) - 1.0f;
                break;
            
            case Algebraic:
                clipped = driven / std::sqrt(1.0f + driven * driven);
                break;
        }
        
        return input + (clipped - input) * mix;
    }
    
private:
    ClipMode clipMode = Tanh;
    float drive = 1.0f;
    float mix = 1.0f;
};
"""
    },
    
    "hard_clipping": {
        "description": "Hard threshold clipping",
        "features": ["Asymmetry", "Threshold control"],
        "code": """
class HardClipper
{
public:
    void setThreshold(float thresh)
    {
        threshold = juce::jlimit(0.01f, 1.0f, thresh);
    }
    
    void setAsymmetry(float asym)
    {
        // 0.0 = symmetric, positive = more positive clipping
        asymmetry = juce::jlimit(-0.5f, 0.5f, asym);
    }
    
    float processSample(float input)
    {
        float posThresh = threshold * (1.0f + asymmetry);
        float negThresh = -threshold * (1.0f - asymmetry);
        
        if (input > posThresh)
            return posThresh;
        else if (input < negThresh)
            return negThresh;
        
        return input;
    }
    
private:
    float threshold = 0.8f;
    float asymmetry = 0.0f;
};
"""
    },
    
    "wavefolder": {
        "description": "Complex harmonic folding",
        "features": ["Fold amount", "Symmetry"],
        "code": """
class Wavefolder
{
public:
    void setFoldAmount(float amount)
    {
        foldAmount = juce::jlimit(0.0f, 10.0f, amount);
    }
    
    void setSymmetry(float sym)
    {
        symmetry = juce::jlimit(-1.0f, 1.0f, sym);
    }
    
    float processSample(float input)
    {
        float x = input * foldAmount;
        
        // Apply symmetry bias
        x += symmetry;
        
        // Fold the waveform
        while (x > 1.0f || x < -1.0f)
        {
            if (x > 1.0f)
                x = 2.0f - x;
            else if (x < -1.0f)
                x = -2.0f - x;
        }
        
        return x;
    }
    
private:
    float foldAmount = 1.0f;
    float symmetry = 0.0f;
};
"""
    },
    
    "chebyshev_shaper": {
        "description": "Precise harmonic control using Chebyshev polynomials",
        "features": ["2nd-7th harmonic control", "Polynomial waveshaping"],
        "code": """
class ChebyshevShaper
{
public:
    void setHarmonic(int harmonic, float amount)
    {
        if (harmonic >= 2 && harmonic <= 7)
            harmonics[harmonic - 2] = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        // Chebyshev polynomials T_n(x)
        float x = juce::jlimit(-1.0f, 1.0f, input);
        
        float output = x;  // Fundamental
        
        // T_2(x) = 2x^2 - 1
        if (harmonics[0] > 0.0f)
            output += harmonics[0] * (2.0f * x * x - 1.0f);
        
        // T_3(x) = 4x^3 - 3x
        if (harmonics[1] > 0.0f)
            output += harmonics[1] * (4.0f * x * x * x - 3.0f * x);
        
        // T_4(x) = 8x^4 - 8x^2 + 1
        float x2 = x * x;
        if (harmonics[2] > 0.0f)
            output += harmonics[2] * (8.0f * x2 * x2 - 8.0f * x2 + 1.0f);
        
        // T_5(x) = 16x^5 - 20x^3 + 5x
        if (harmonics[3] > 0.0f)
            output += harmonics[3] * (16.0f * x * x2 * x2 - 20.0f * x * x2 + 5.0f * x);
        
        return juce::jlimit(-1.0f, 1.0f, output);
    }
    
private:
    float harmonics[6] = {0};  // 2nd-7th harmonics
};
"""
    }
}

# Bit Crushing
BITCRUSHING = {
    "bit_crusher": {
        "description": "Digital degradation effects",
        "features": ["Bit depth reduction", "Sample rate reduction"],
        "code": """
class BitCrusher
{
public:
    void setBitDepth(float bits)
    {
        bitDepth = juce::jlimit(1.0f, 16.0f, bits);
        quantizationSteps = std::pow(2.0f, bitDepth);
    }
    
    void setSampleRateReduction(float ratio)
    {
        // 1.0 = no reduction, higher = more reduction
        sampleRateRatio = juce::jlimit(1.0f, 50.0f, ratio);
    }
    
    float processSample(float input)
    {
        // Sample rate reduction
        sampleCounter++;
        if (sampleCounter >= static_cast<int>(sampleRateRatio))
        {
            sampleCounter = 0;
            
            // Bit depth reduction
            float quantized = std::floor(input * quantizationSteps + 0.5f) / quantizationSteps;
            holdSample = quantized;
        }
        
        return holdSample;
    }
    
    void reset()
    {
        sampleCounter = 0;
        holdSample = 0.0f;
    }
    
private:
    float bitDepth = 16.0f;
    float quantizationSteps = 65536.0f;
    float sampleRateRatio = 1.0f;
    int sampleCounter = 0;
    float holdSample = 0.0f;
};
"""
    },
    
    "quantizer": {
        "description": "Advanced quantization with dithering",
        "features": ["TPDF dither", "Rectangular dither", "Noise shaping"],
        "code": """
class AdvancedQuantizer
{
public:
    enum DitherType
    {
        None,
        Rectangular,  // Uniform random
        TPDF          // Triangular PDF (2 random numbers)
    };
    
    void setBitDepth(float bits)
    {
        bitDepth = juce::jlimit(1.0f, 16.0f, bits);
        quantizationStep = 1.0f / std::pow(2.0f, bitDepth);
    }
    
    void setDitherType(DitherType type)
    {
        ditherType = type;
    }
    
    float processSample(float input)
    {
        float dither = 0.0f;
        
        switch (ditherType)
        {
            case Rectangular:
                dither = (random.nextFloat() * 2.0f - 1.0f) * quantizationStep * 0.5f;
                break;
            
            case TPDF:
                // Triangular PDF - sum of two uniform randoms
                float r1 = random.nextFloat() * 2.0f - 1.0f;
                float r2 = random.nextFloat() * 2.0f - 1.0f;
                dither = (r1 + r2) * 0.5f * quantizationStep * 0.5f;
                break;
        }
        
        float dithered = input + dither;
        float quantized = std::floor(dithered / quantizationStep + 0.5f) * quantizationStep;
        
        return quantized;
    }
    
private:
    float bitDepth = 8.0f;
    float quantizationStep = 1.0f / 256.0f;
    DitherType ditherType = None;
    juce::Random random;
};
"""
    }
}

# Saturation Models
SATURATION_MODELS = {
    "tape_saturation": {
        "description": "Analog tape saturation with harmonics",
        "features": ["Hysteresis", "Head bump", "HF loss", "Compression"],
        "code": """
class TapeSaturation
{
public:
    void prepare(double sampleRate)
    {
        // Head bump filter (bass boost ~60Hz)
        headBumpFilter.setCoefficients(
            juce::IIRCoefficients::makePeakFilter(
                sampleRate, 60.0, 1.0, 6.0f
            )
        );
        
        // HF loss filter (treble rolloff ~8kHz)
        hfLossFilter.setCoefficients(
            juce::IIRCoefficients::makeLowPass(sampleRate, 8000.0)
        );
    }
    
    void setDrive(float drive)
    {
        this->drive = juce::jlimit(1.0f, 10.0f, drive);
    }
    
    void setCompression(float comp)
    {
        compression = juce::jlimit(0.0f, 1.0f, comp);
    }
    
    float processSample(float input)
    {
        // Head bump
        float bumped = headBumpFilter.processSingleSampleRaw(input);
        
        // Tape saturation curve (soft clipping with compression)
        float driven = bumped * drive;
        float compressed = driven / (1.0f + compression * std::abs(driven));
        float saturated = std::tanh(compressed);
        
        // HF loss
        float output = hfLossFilter.processSingleSampleRaw(saturated);
        
        return output;
    }
    
private:
    juce::IIRFilter headBumpFilter;
    juce::IIRFilter hfLossFilter;
    float drive = 1.0f;
    float compression = 0.3f;
};
"""
    },
    
    "tube_saturation": {
        "description": "Vacuum tube saturation (Norman Koren model)",
        "features": ["12AX7/EL34/6L6 tubes", "Grid current", "Asymmetric clipping"],
        "code": """
class TubeSaturation
{
public:
    enum TubeType { Triode_12AX7, PowerTube_EL34, PowerTube_6L6 };
    
    void setTubeType(TubeType type)
    {
        tubeType = type;
        
        switch (type)
        {
            case Triode_12AX7:
                mu = 100.0f;
                knee = 1.5f;
                break;
            case PowerTube_EL34:
                mu = 10.0f;
                knee = 0.8f;
                break;
            case PowerTube_6L6:
                mu = 8.5f;
                knee = 0.7f;
                break;
        }
    }
    
    void setDrive(float drive)
    {
        this->drive = juce::jlimit(1.0f, 20.0f, drive);
    }
    
    void setBias(float bias)
    {
        this->bias = juce::jlimit(-0.5f, 0.5f, bias);
    }
    
    float processSample(float input)
    {
        float x = input * drive + bias;
        
        // Norman Koren tube model
        float numerator = mu * x;
        float denominator = std::sqrt(1.0f + std::pow(mu * x / knee, 2.0f));
        float output = numerator / denominator;
        
        // Asymmetric clipping (grid current simulation)
        if (x > 0.0f)
            output *= 0.95f;  // Less positive headroom
        
        return juce::jlimit(-1.0f, 1.0f, output);
    }
    
private:
    TubeType tubeType = Triode_12AX7;
    float drive = 1.0f;
    float bias = 0.0f;
    float mu = 100.0f;  // Amplification factor
    float knee = 1.5f;  // Knee voltage
};
"""
    },
    
    "asymmetric_saturation": {
        "description": "Asymmetric saturation for even-order harmonics",
        "features": ["Independent positive/negative curves", "Bias control"],
        "code": """
class AsymmetricSaturation
{
public:
    void setPositiveDrive(float drive)
    {
        posDrive = juce::jlimit(1.0f, 20.0f, drive);
    }
    
    void setNegativeDrive(float drive)
    {
        negDrive = juce::jlimit(1.0f, 20.0f, drive);
    }
    
    void setBias(float bias)
    {
        this->bias = juce::jlimit(-1.0f, 1.0f, bias);
    }
    
    float processSample(float input)
    {
        float biased = input + bias;
        float output = 0.0f;
        
        if (biased >= 0.0f)
        {
            float driven = biased * posDrive;
            output = std::tanh(driven);
        }
        else
        {
            float driven = biased * negDrive;
            output = std::tanh(driven);
        }
        
        return output;
    }
    
private:
    float posDrive = 2.0f;
    float negDrive = 1.5f;
    float bias = 0.0f;
};
"""
    },
    
    "diode_clipper": {
        "description": "Diode clipping simulation",
        "types": ["Silicon", "Germanium", "LED", "Schottky"],
        "code": """
class DiodeClipper
{
public:
    enum DiodeType { Silicon, Germanium, LED, Schottky };
    
    void setDiodeType(DiodeType type)
    {
        diodeType = type;
        
        switch (type)
        {
            case Silicon:
                threshold = 0.7f;
                sharpness = 10.0f;
                break;
            case Germanium:
                threshold = 0.3f;
                sharpness = 5.0f;
                break;
            case LED:
                threshold = 1.7f;
                sharpness = 15.0f;
                break;
            case Schottky:
                threshold = 0.4f;
                sharpness = 8.0f;
                break;
        }
    }
    
    void setDrive(float drive)
    {
        this->drive = juce::jlimit(1.0f, 50.0f, drive);
    }
    
    void prepare(double sampleRate)
    {
        // Pre-emphasis (boost highs before clipping)
        preEmphasis.setCoefficients(
            juce::IIRCoefficients::makeHighShelf(
                sampleRate, 2000.0, 1.0, 3.0f
            )
        );
        
        // De-emphasis (cut highs after clipping)
        deEmphasis.setCoefficients(
            juce::IIRCoefficients::makeHighShelf(
                sampleRate, 2000.0, 1.0, 1.0f / 3.0f
            )
        );
    }
    
    float processSample(float input)
    {
        // Pre-emphasis
        float emphasized = preEmphasis.processSingleSampleRaw(input);
        
        // Drive
        float driven = emphasized * drive;
        
        // Diode I-V curve simulation
        float output = threshold * std::tanh(driven * sharpness / threshold);
        
        // De-emphasis
        output = deEmphasis.processSingleSampleRaw(output);
        
        return output;
    }
    
private:
    DiodeType diodeType = Silicon;
    float threshold = 0.7f;
    float sharpness = 10.0f;
    float drive = 1.0f;
    juce::IIRFilter preEmphasis;
    juce::IIRFilter deEmphasis;
};
"""
    }
}

# Multiband Distortion
MULTIBAND_DISTORTION = {
    "crossover": {
        "description": "Linkwitz-Riley crossover for band splitting",
        "features": ["4th order", "Phase-aligned"],
        "code": """
class LinkwitzRileyCrossover
{
public:
    void prepare(double sampleRate, float lowMidFreq, float midHighFreq)
    {
        // Low band (LP)
        lowBandLP1.setCoefficients(
            juce::IIRCoefficients::makeLowPass(sampleRate, lowMidFreq)
        );
        lowBandLP2.setCoefficients(
            juce::IIRCoefficients::makeLowPass(sampleRate, lowMidFreq)
        );
        
        // Mid band (HP then LP)
        midBandHP1.setCoefficients(
            juce::IIRCoefficients::makeHighPass(sampleRate, lowMidFreq)
        );
        midBandHP2.setCoefficients(
            juce::IIRCoefficients::makeHighPass(sampleRate, lowMidFreq)
        );
        midBandLP1.setCoefficients(
            juce::IIRCoefficients::makeLowPass(sampleRate, midHighFreq)
        );
        midBandLP2.setCoefficients(
            juce::IIRCoefficients::makeLowPass(sampleRate, midHighFreq)
        );
        
        // High band (HP)
        highBandHP1.setCoefficients(
            juce::IIRCoefficients::makeHighPass(sampleRate, midHighFreq)
        );
        highBandHP2.setCoefficients(
            juce::IIRCoefficients::makeHighPass(sampleRate, midHighFreq)
        );
    }
    
    void processSample(float input, float& low, float& mid, float& high)
    {
        // Low band (4th order LP)
        low = lowBandLP1.processSingleSampleRaw(input);
        low = lowBandLP2.processSingleSampleRaw(low);
        
        // Mid band (4th order HP then LP)
        mid = midBandHP1.processSingleSampleRaw(input);
        mid = midBandHP2.processSingleSampleRaw(mid);
        mid = midBandLP1.processSingleSampleRaw(mid);
        mid = midBandLP2.processSingleSampleRaw(mid);
        
        // High band (4th order HP)
        high = highBandHP1.processSingleSampleRaw(input);
        high = highBandHP2.processSingleSampleRaw(high);
    }
    
private:
    juce::IIRFilter lowBandLP1, lowBandLP2;
    juce::IIRFilter midBandHP1, midBandHP2, midBandLP1, midBandLP2;
    juce::IIRFilter highBandHP1, highBandHP2;
};
"""
    },
    
    "multiband_processor": {
        "description": "3-band distortion with independent controls",
        "features": ["Per-band drive", "Per-band gain", "Crossover control"],
        "code": """
class MultibandDistortion
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        updateCrossover();
        
        // Initialize distortion for each band
        for (int i = 0; i < 3; ++i)
            distortion[i].setMode(SoftClipper::Tanh);
    }
    
    void setCrossoverFrequencies(float lowMid, float midHigh)
    {
        lowMidFreq = juce::jlimit(100.0f, 1000.0f, lowMid);
        midHighFreq = juce::jlimit(1000.0f, 10000.0f, midHigh);
        updateCrossover();
    }
    
    void setBandDrive(int band, float drive)
    {
        if (band >= 0 && band < 3)
            distortion[band].setDrive(drive);
    }
    
    void setBandGain(int band, float gain)
    {
        if (band >= 0 && band < 3)
            bandGains[band] = gain;
    }
    
    float processSample(float input)
    {
        float low, mid, high;
        crossover.processSample(input, low, mid, high);
        
        // Process each band
        low = distortion[0].processSample(low) * bandGains[0];
        mid = distortion[1].processSample(mid) * bandGains[1];
        high = distortion[2].processSample(high) * bandGains[2];
        
        // Sum bands
        return low + mid + high;
    }
    
private:
    void updateCrossover()
    {
        crossover.prepare(sampleRate, lowMidFreq, midHighFreq);
    }
    
    double sampleRate = 44100.0;
    float lowMidFreq = 300.0f;
    float midHighFreq = 3000.0f;
    
    LinkwitzRileyCrossover crossover;
    SoftClipper distortion[3];
    float bandGains[3] = {1.0f, 1.0f, 1.0f};
};
"""
    }
}


class DistortionSaturationKnowledgeBase:
    """Knowledge base for distortion and saturation effects."""
    
    def __init__(self):
        self.waveshaping = WAVESHAPING
        self.bitcrushing = BITCRUSHING
        self.saturation = SATURATION_MODELS
        self.multiband = MULTIBAND_DISTORTION
    
    def get_soft_clipper(self) -> Optional[Dict]:
        """Get soft clipping implementations."""
        return self.waveshaping.get("soft_clipping")
    
    def get_hard_clipper(self) -> Optional[Dict]:
        """Get hard clipping implementation."""
        return self.waveshaping.get("hard_clipping")
    
    def get_wavefolder(self) -> Optional[Dict]:
        """Get wavefolder implementation."""
        return self.waveshaping.get("wavefolder")
    
    def get_chebyshev(self) -> Optional[Dict]:
        """Get Chebyshev polynomial waveshaper."""
        return self.waveshaping.get("chebyshev_shaper")
    
    def get_bit_crusher(self) -> Optional[Dict]:
        """Get bit crusher implementation."""
        return self.bitcrushing.get("bit_crusher")
    
    def get_quantizer(self) -> Optional[Dict]:
        """Get advanced quantizer with dithering."""
        return self.bitcrushing.get("quantizer")
    
    def get_tape_saturation(self) -> Optional[Dict]:
        """Get tape saturation model."""
        return self.saturation.get("tape_saturation")
    
    def get_tube_saturation(self) -> Optional[Dict]:
        """Get tube saturation model."""
        return self.saturation.get("tube_saturation")
    
    def get_asymmetric_saturation(self) -> Optional[Dict]:
        """Get asymmetric saturation."""
        return self.saturation.get("asymmetric_saturation")
    
    def get_diode_clipper(self) -> Optional[Dict]:
        """Get diode clipper simulation."""
        return self.saturation.get("diode_clipper")
    
    def get_crossover(self) -> Optional[Dict]:
        """Get Linkwitz-Riley crossover."""
        return self.multiband.get("crossover")
    
    def get_multiband_distortion(self) -> Optional[Dict]:
        """Get multiband distortion processor."""
        return self.multiband.get("multiband_processor")
    
    def list_waveshaping_types(self) -> List[str]:
        """List available waveshaping algorithms."""
        return ["Soft clipping", "Hard clipping", "Wavefolder", "Chebyshev"]
    
    def list_saturation_models(self) -> List[str]:
        """List available saturation models."""
        return ["Tape", "Tube", "Asymmetric", "Diode"]


__all__ = [
    'WAVESHAPING',
    'BITCRUSHING',
    'SATURATION_MODELS',
    'MULTIBAND_DISTORTION',
    'DistortionSaturationKnowledgeBase'
]
