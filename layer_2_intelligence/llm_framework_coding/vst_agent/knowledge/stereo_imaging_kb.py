"""Stereo Imaging Knowledge Base.

Stereo imaging and spatial processing:
- Stereo width (M/S processing, widening, Haas effect)
- Panning techniques (Pan laws, 3D positioning, HRTF)
- Phase manipulation (Phase rotation, alignment, correlation)
- Spatial effects (Auto-pan, stereo chorus, microshift, pseudo-stereo)

Production-ready stereo imaging DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Stereo Width
STEREO_WIDTH = {
    "ms_processing": {
        "description": "Mid/side encoding and decoding",
        "features": ["M/S encode", "M/S decode", "Perfect reconstruction"],
        "code": """
class MSEncoder
{
public:
    void encode(float left, float right, float& mid, float& side)
    {
        mid = (left + right) * 0.5f;
        side = (left - right) * 0.5f;
    }
};

class MSDecoder
{
public:
    void decode(float mid, float side, float& left, float& right)
    {
        left = mid + side;
        right = mid - side;
    }
};

class StereoWidthControl
{
public:
    void setWidth(float width)
    {
        // 0 = mono, 1 = stereo, >1 = widened
        this->width = juce::jlimit(0.0f, 2.0f, width);
    }
    
    void processSample(float inputL, float inputR, float& outputL, float& outputR)
    {
        float mid, side;
        encoder.encode(inputL, inputR, mid, side);
        
        // Scale side signal
        side *= width;
        
        decoder.decode(mid, side, outputL, outputR);
    }
    
private:
    MSEncoder encoder;
    MSDecoder decoder;
    float width = 1.0f;
};
"""
    },
    
    "haas_effect": {
        "description": "Haas effect stereo widening",
        "features": ["Precedence effect", "5-35ms delay", "Psychoacoustic widening"],
        "code": """
class HaasEffect
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 0.035f); // 35ms
        delayBuffer.setSize(2, maxDelay);
        delayBuffer.clear();
        writePos = 0;
    }
    
    void setDelayTime(float ms)
    {
        delayMs = juce::jlimit(5.0f, 35.0f, ms);
        delaySamples = static_cast<int>(delayMs * 0.001f * sampleRate);
    }
    
    void setAmount(float amount)
    {
        this->amount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void processSample(float inputL, float inputR, float& outputL, float& outputR)
    {
        // Write input
        delayBuffer.setSample(0, writePos, inputL);
        delayBuffer.setSample(1, writePos, inputR);
        
        // Read delayed
        int readPos = (writePos - delaySamples + delayBuffer.getNumSamples()) 
                     % delayBuffer.getNumSamples();
        
        float delayedL = delayBuffer.getSample(0, readPos);
        float delayedR = delayBuffer.getSample(1, readPos);
        
        // Apply haas effect: delay one channel
        outputL = inputL * (1.0f - amount) + delayedR * amount;
        outputR = inputR * (1.0f - amount) + delayedL * amount;
        
        writePos = (writePos + 1) % delayBuffer.getNumSamples();
    }
    
private:
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> delayBuffer;
    int writePos = 0;
    float delayMs = 15.0f;
    int delaySamples = 661;
    float amount = 0.5f;
};
"""
    }
}

# Panning Techniques
PANNING_TECHNIQUES = {
    "stereo_panner": {
        "description": "Stereo panning with multiple pan laws",
        "features": ["Constant power", "Linear", "-4.5dB", "-6dB pan laws"],
        "code": """
class StereoPanner
{
public:
    enum PanLaw
    {
        ConstantPower, // -3dB
        Linear,        // -6dB
        Minus4_5dB,
        Minus6dB
    };
    
    void setPan(float pan)
    {
        // -1 = full left, 0 = center, +1 = full right
        this->pan = juce::jlimit(-1.0f, 1.0f, pan);
        updateGains();
    }
    
    void setPanLaw(PanLaw law)
    {
        panLaw = law;
        updateGains();
    }
    
    void processSample(float input, float& left, float& right)
    {
        left = input * leftGain;
        right = input * rightGain;
    }
    
private:
    void updateGains()
    {
        float angle = (pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
        
        switch (panLaw)
        {
            case ConstantPower:
                leftGain = std::cos(angle);
                rightGain = std::sin(angle);
                break;
            
            case Linear:
                leftGain = (1.0f - pan) * 0.5f;
                rightGain = (1.0f + pan) * 0.5f;
                break;
            
            case Minus4_5dB:
                leftGain = std::sqrt(1.0f - pan * 0.5f);
                rightGain = std::sqrt(1.0f + pan * 0.5f);
                break;
            
            case Minus6dB:
                leftGain = (pan < 0.0f) ? 1.0f : (1.0f - pan);
                rightGain = (pan > 0.0f) ? 1.0f : (1.0f + pan);
                break;
        }
    }
    
    float pan = 0.0f;
    PanLaw panLaw = ConstantPower;
    float leftGain = 0.707f;
    float rightGain = 0.707f;
};
"""
    },
    
    "position_3d": {
        "description": "3D position to stereo panning",
        "features": ["Azimuth/elevation", "Distance attenuation", "VBAP"],
        "code": """
class Position3DPanner
{
public:
    void setPosition(float x, float y, float z)
    {
        this->x = x;
        this->y = y;
        this->z = z;
        updatePanning();
    }
    
    void processSample(float input, float& left, float& right)
    {
        float attenuated = input * distanceGain;
        left = attenuated * leftGain;
        right = attenuated * rightGain;
    }
    
private:
    void updatePanning()
    {
        // Calculate distance
        float distance = std::sqrt(x * x + y * y + z * z);
        distanceGain = 1.0f / (1.0f + distance);
        
        // Calculate azimuth (horizontal angle)
        float azimuth = std::atan2(x, z);
        
        // Normalize to -1 to 1
        float pan = azimuth / juce::MathConstants<float>::pi;
        
        // Constant power panning
        float angle = (pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
        leftGain = std::cos(angle);
        rightGain = std::sin(angle);
    }
    
    float x = 0.0f, y = 0.0f, z = 1.0f;
    float leftGain = 0.707f;
    float rightGain = 0.707f;
    float distanceGain = 1.0f;
};
"""
    }
}

# Phase Manipulation
PHASE_MANIPULATION = {
    "phase_rotation": {
        "description": "Phase rotation using Hilbert transform",
        "features": ["90° phase shift", "All-pass network", "Phase alignment"],
        "code": """
class PhaseRotator
{
public:
    void prepare(double sampleRate)
    {
        // 90-degree phase shift network
        for (int i = 0; i < 6; ++i)
        {
            allpass1[i].setCoefficients(juce::IIRCoefficients::makeAllPass(sampleRate, 
                                       std::pow(10.0, 1.0 + i * 0.5)));
            allpass2[i].setCoefficients(juce::IIRCoefficients::makeAllPass(sampleRate, 
                                       std::pow(10.0, 1.25 + i * 0.5)));
        }
    }
    
    void processSample(float input, float& inPhase, float& quadrature)
    {
        inPhase = input;
        quadrature = input;
        
        // Two all-pass chains for 90-degree phase difference
        for (int i = 0; i < 6; ++i)
        {
            inPhase = allpass1[i].processSingleSampleRaw(inPhase);
            quadrature = allpass2[i].processSingleSampleRaw(quadrature);
        }
    }
    
    float rotate(float input, float angleDegrees)
    {
        float inPhase, quadrature;
        processSample(input, inPhase, quadrature);
        
        float angleRad = angleDegrees * juce::MathConstants<float>::pi / 180.0f;
        return inPhase * std::cos(angleRad) + quadrature * std::sin(angleRad);
    }
    
private:
    juce::IIRFilter allpass1[6];
    juce::IIRFilter allpass2[6];
};
"""
    },
    
    "phase_correlation": {
        "description": "Stereo phase correlation meter",
        "features": ["Correlation -1 to +1", "Phase relationship", "Mono compatibility"],
        "code": """
class PhaseCorrelationMeter
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void processSample(float left, float right)
    {
        sumLL += left * left;
        sumRR += right * right;
        sumLR += left * right;
        
        numSamples++;
        
        // Update every 100ms
        if (numSamples >= sampleRate * 0.1f)
        {
            float denominator = std::sqrt(sumLL * sumRR);
            if (denominator > 0.0001f)
                correlation = sumLR / denominator;
            else
                correlation = 0.0f;
            
            reset();
        }
    }
    
    float getCorrelation() const
    {
        // +1 = mono, 0 = uncorrelated, -1 = out of phase
        return correlation;
    }
    
    void reset()
    {
        sumLL = 0.0f;
        sumRR = 0.0f;
        sumLR = 0.0f;
        numSamples = 0;
    }
    
private:
    float sampleRate = 44100.0f;
    float sumLL = 0.0f;
    float sumRR = 0.0f;
    float sumLR = 0.0f;
    int numSamples = 0;
    float correlation = 0.0f;
};
"""
    }
}

# Spatial Effects
SPATIAL_EFFECTS = {
    "auto_panner": {
        "description": "Automatic stereo panning with LFO",
        "features": ["Multiple waveforms", "Rate control", "Depth control"],
        "code": """
class AutoPanner
{
public:
    enum Waveform { Sine, Triangle, Square, Random };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
    }
    
    void setRate(float hz)
    {
        rate = juce::jlimit(0.01f, 20.0f, hz);
        phaseIncrement = rate / sampleRate;
    }
    
    void setDepth(float depth)
    {
        this->depth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    void setWaveform(Waveform wave)
    {
        waveform = wave;
    }
    
    void processSample(float input, float& left, float& right)
    {
        float lfo = generateLFO();
        float pan = lfo * depth;
        
        // Constant power panning
        float angle = (pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
        left = input * std::cos(angle);
        right = input * std::sin(angle);
        
        phase += phaseIncrement;
        if (phase >= 1.0f) phase -= 1.0f;
    }
    
private:
    float generateLFO()
    {
        switch (waveform)
        {
            case Sine:
                return std::sin(2.0f * juce::MathConstants<float>::pi * phase);
            
            case Triangle:
                return (phase < 0.5f) ? (phase * 4.0f - 1.0f) : (3.0f - phase * 4.0f);
            
            case Square:
                return (phase < 0.5f) ? 1.0f : -1.0f;
            
            case Random:
                if (phase < phaseIncrement)
                    randomValue = random.nextFloat() * 2.0f - 1.0f;
                return randomValue;
        }
        return 0.0f;
    }
    
    float sampleRate = 44100.0f;
    float phase = 0.0f;
    float rate = 1.0f;
    float phaseIncrement = 0.0f;
    float depth = 1.0f;
    Waveform waveform = Sine;
    float randomValue = 0.0f;
    juce::Random random;
};
"""
    },
    
    "microshift": {
        "description": "Microshift stereo effect (Eventide-style)",
        "features": ["Pitch shifting", "±20 cents", "Delay spread"],
        "code": """
class MicroShift
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 0.05f);
        leftDelay.setSize(1, maxDelay);
        rightDelay.setSize(1, maxDelay);
        leftDelay.clear();
        rightDelay.clear();
        
        leftWritePos = 0;
        rightWritePos = 0;
    }
    
    void setDetune(float cents)
    {
        detuneCents = juce::jlimit(-50.0f, 50.0f, cents);
        pitchRatioL = std::pow(2.0f, detuneCents / 1200.0f);
        pitchRatioR = std::pow(2.0f, -detuneCents / 1200.0f);
    }
    
    void setDelay(float ms)
    {
        delayMs = juce::jlimit(0.0f, 50.0f, ms);
    }
    
    void processSample(float inputL, float inputR, float& outputL, float& outputR)
    {
        // Write input
        leftDelay.setSample(0, leftWritePos, inputL);
        rightDelay.setSample(0, rightWritePos, inputR);
        
        // Variable read position for pitch shift
        float baseDelay = delayMs * 0.001f * sampleRate;
        float readPosL = leftWritePos - baseDelay / pitchRatioL;
        float readPosR = rightWritePos - baseDelay / pitchRatioR;
        
        while (readPosL < 0) readPosL += leftDelay.getNumSamples();
        while (readPosR < 0) readPosR += rightDelay.getNumSamples();
        
        // Interpolated read
        outputL = interpolate(leftDelay, readPosL);
        outputR = interpolate(rightDelay, readPosR);
        
        leftWritePos = (leftWritePos + 1) % leftDelay.getNumSamples();
        rightWritePos = (rightWritePos + 1) % rightDelay.getNumSamples();
    }
    
private:
    float interpolate(const juce::AudioBuffer<float>& buffer, float position)
    {
        int pos1 = (int)position;
        int pos2 = (pos1 + 1) % buffer.getNumSamples();
        float frac = position - pos1;
        
        return buffer.getSample(0, pos1) * (1.0f - frac) + 
               buffer.getSample(0, pos2) * frac;
    }
    
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> leftDelay;
    juce::AudioBuffer<float> rightDelay;
    int leftWritePos = 0;
    int rightWritePos = 0;
    
    float detuneCents = 10.0f;
    float delayMs = 20.0f;
    float pitchRatioL = 1.0058f;
    float pitchRatioR = 0.9942f;
};
"""
    },
    
    "pseudo_stereo": {
        "description": "Mono to pseudo-stereo conversion",
        "features": ["All-pass decorrelation", "Frequency-dependent width"],
        "code": """
class PseudoStereo
{
public:
    void prepare(double sampleRate)
    {
        // All-pass filters for decorrelation
        for (int i = 0; i < 4; ++i)
        {
            float freq = 200.0f * std::pow(10.0f, i * 0.5f);
            leftAllpass[i].setCoefficients(juce::IIRCoefficients::makeAllPass(sampleRate, freq));
            rightAllpass[i].setCoefficients(juce::IIRCoefficients::makeAllPass(sampleRate, freq * 1.1f));
        }
    }
    
    void setWidth(float width)
    {
        this->width = juce::jlimit(0.0f, 1.0f, width);
    }
    
    void processSample(float mono, float& left, float& right)
    {
        // Process through different all-pass chains
        left = mono;
        right = mono;
        
        for (int i = 0; i < 4; ++i)
        {
            left = leftAllpass[i].processSingleSampleRaw(left);
            right = rightAllpass[i].processSingleSampleRaw(right);
        }
        
        // Mix with mono for width control
        left = mono * (1.0f - width) + left * width;
        right = mono * (1.0f - width) + right * width;
    }
    
private:
    juce::IIRFilter leftAllpass[4];
    juce::IIRFilter rightAllpass[4];
    float width = 1.0f;
};
"""
    }
}


class StereoImagingKnowledgeBase:
    """Knowledge base for stereo imaging."""
    
    def __init__(self):
        self.width = STEREO_WIDTH
        self.panning = PANNING_TECHNIQUES
        self.phase = PHASE_MANIPULATION
        self.spatial = SPATIAL_EFFECTS
    
    def get_ms_processing(self) -> Optional[Dict]:
        """Get M/S encoding/decoding."""
        return self.width.get("ms_processing")
    
    def get_haas_effect(self) -> Optional[Dict]:
        """Get Haas effect widener."""
        return self.width.get("haas_effect")
    
    def get_stereo_panner(self) -> Optional[Dict]:
        """Get stereo panner with pan laws."""
        return self.panning.get("stereo_panner")
    
    def get_position_3d(self) -> Optional[Dict]:
        """Get 3D position panner."""
        return self.panning.get("position_3d")
    
    def get_phase_rotation(self) -> Optional[Dict]:
        """Get phase rotator."""
        return self.phase.get("phase_rotation")
    
    def get_phase_correlation(self) -> Optional[Dict]:
        """Get phase correlation meter."""
        return self.phase.get("phase_correlation")
    
    def get_auto_panner(self) -> Optional[Dict]:
        """Get auto-panner."""
        return self.spatial.get("auto_panner")
    
    def get_microshift(self) -> Optional[Dict]:
        """Get microshift effect."""
        return self.spatial.get("microshift")
    
    def get_pseudo_stereo(self) -> Optional[Dict]:
        """Get pseudo-stereo converter."""
        return self.spatial.get("pseudo_stereo")
    
    def list_pan_laws(self) -> List[str]:
        """List panning laws."""
        return ["Constant Power", "Linear", "-4.5dB", "-6dB"]


__all__ = [
    'STEREO_WIDTH',
    'PANNING_TECHNIQUES',
    'PHASE_MANIPULATION',
    'SPATIAL_EFFECTS',
    'StereoImagingKnowledgeBase'
]
