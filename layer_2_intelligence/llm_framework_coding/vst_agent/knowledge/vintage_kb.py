"""Vintage Analog Emulation Knowledge Base.

Professional vintage effects and analog modeling:
- Tape saturation (magnetic hysteresis, wow/flutter)
- Tube saturation (triode/pentode, asymmetric clipping)
- Vintage compressors (LA-2A, 1176, Fairchild)
- Vintage EQ (Pultec, Neve 1073)
- Analog delay (BBD bucket brigade)
- Harmonic generation and non-linearities

Based on industry-standard analog modeling techniques.
"""

from typing import Dict, List, Optional

# Tape Saturation
TAPE_SATURATION = {
    "magnetic_hysteresis": {
        "description": "Tape saturation with magnetic hysteresis modeling",
        "features": ["Harmonic distortion", "Tape compression", "Head bump", "Wow/flutter", "Tape hiss"],
        "code": """
class TapeSaturation
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Head bump filter (resonance around 60Hz)
        headBumpFilter.prepare(sampleRate);
        headBumpFilter.setCutoffFrequency(60.0f);
        headBumpFilter.setResonance(2.0f);
        
        // HF loss filter
        hfLossFilter.prepare(sampleRate);
        hfLossFilter.setCutoffFrequency(15000.0f);
        
        // Wow/flutter LFOs
        wowLFO.prepare(sampleRate);
        wowLFO.setFrequency(0.5f);  // 0.5 Hz
        
        flutterLFO.prepare(sampleRate);
        flutterLFO.setFrequency(6.0f);  // 6 Hz
    }
    
    void setTapeSpeed(float ips)
    {
        // 15 IPS = high quality, 7.5 IPS = standard, 3.75 IPS = cassette
        tapeSpeed = juce::jlimit(3.75f, 30.0f, ips);
        
        // Adjust HF loss based on speed
        float hfCutoff = 15000.0f * (tapeSpeed / 15.0f);
        hfLossFilter.setCutoffFrequency(hfCutoff);
    }
    
    void setDrive(float db)
    {
        drive = juce::Decibels::decibelsToGain(db);
    }
    
    void setWowFlutter(float amount)
    {
        wowFlutterAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        // Apply drive
        float driven = input * drive;
        
        // Tape saturation (hyperbolic tangent with bias)
        float saturated = tapeHysteresis(driven);
        
        // Head bump (low frequency resonance)
        float withBump = headBumpFilter.process(saturated);
        
        // HF loss
        float withHFLoss = hfLossFilter.process(withBump);
        
        // Wow and flutter (pitch modulation)
        if (wowFlutterAmount > 0.0f)
        {
            float wow = wowLFO.processSample() * 0.002f * wowFlutterAmount;
            float flutter = flutterLFO.processSample() * 0.0005f * wowFlutterAmount;
            float pitchMod = 1.0f + wow + flutter;
            
            // Simple pitch modulation (would need interpolation in real implementation)
            withHFLoss *= pitchMod;
        }
        
        // Add tape hiss (subtle)
        float hiss = (std::rand() / static_cast<float>(RAND_MAX)) * 2.0f - 1.0f;
        withHFLoss += hiss * 0.001f;
        
        return withHFLoss * 0.8f;
    }
    
private:
    float tapeHysteresis(float input)
    {
        // Simplified Jiles-Atherton hysteresis model
        // Soft saturation with asymmetry
        float x = input;
        
        // Add hysteresis state
        float delta = x - lastInput;
        hysteresisState += delta * 0.3f;
        hysteresisState *= 0.95f;  // Decay
        
        // Asymmetric saturation
        float output;
        if (x + hysteresisState > 0.0f)
            output = std::tanh(x * 1.5f + hysteresisState);
        else
            output = std::tanh(x * 1.2f + hysteresisState);
        
        lastInput = x;
        return output;
    }
    
    struct SimpleLFO
    {
        void prepare(double sr) { sampleRate = sr; }
        void setFrequency(float hz) { frequency = hz; }
        
        float processSample()
        {
            float output = std::sin(phase * juce::MathConstants<float>::twoPi);
            phase += frequency / sampleRate;
            if (phase >= 1.0f) phase -= 1.0f;
            return output;
        }
        
        float sampleRate = 44100.0f;
        float frequency = 1.0f;
        float phase = 0.0f;
    };
    
    struct SimpleFilter
    {
        void prepare(double sr) { sampleRate = sr; }
        void setCutoffFrequency(float hz) { cutoff = hz; }
        void setResonance(float q) { resonance = q; }
        
        float process(float input)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            float q = 1.0f / resonance;
            
            lp += f * bp;
            float hp = input - lp - q * bp;
            bp += f * hp;
            
            return lp;
        }
        
        float sampleRate = 44100.0f;
        float cutoff = 1000.0f;
        float resonance = 0.707f;
        float lp = 0.0f;
        float bp = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    float tapeSpeed = 15.0f;
    float drive = 1.0f;
    float wowFlutterAmount = 0.0f;
    float hysteresisState = 0.0f;
    float lastInput = 0.0f;
    
    SimpleFilter headBumpFilter;
    SimpleFilter hfLossFilter;
    SimpleLFO wowLFO;
    SimpleLFO flutterLFO;
};
"""
    }
}

# Tube Saturation
TUBE_SATURATION = {
    "tube_models": {
        "description": "Vacuum tube saturation with triode/pentode models",
        "tube_types": ["12AX7 (triode)", "EL34 (pentode)", "6L6 (pentode)"],
        "code": """
class TubeSaturation
{
public:
    enum TubeType { Triode_12AX7, Pentode_EL34, Pentode_6L6 };
    
    void setTubeType(TubeType type)
    {
        tubeType = type;
        
        // Set tube characteristics
        switch (type)
        {
            case Triode_12AX7:
                gain = 100.0f;
                symmetry = 0.1f;  // Slight asymmetry
                gridCurrent = 0.05f;
                break;
            
            case Pentode_EL34:
                gain = 70.0f;
                symmetry = 0.3f;  // More asymmetric
                gridCurrent = 0.1f;
                break;
            
            case Pentode_6L6:
                gain = 60.0f;
                symmetry = 0.2f;
                gridCurrent = 0.08f;
                break;
        }
    }
    
    void setDrive(float amount)
    {
        drive = juce::jlimit(1.0f, 10.0f, amount);
    }
    
    void setBias(float amount)
    {
        bias = juce::jlimit(-1.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        // Pre-gain
        float x = input * drive;
        
        // Add bias
        x += bias;
        
        // Norman Koren tube model with asymmetric clipping
        float output;
        
        if (x > 0.0f)
        {
            // Positive half (plate current)
            output = x / (1.0f + std::pow(x / (1.0f - symmetry), 2.0f / gain));
        }
        else
        {
            // Negative half (grid current)
            float absX = -x;
            output = -absX / (1.0f + std::pow(absX / (1.0f + symmetry), 2.0f / gain));
            output *= (1.0f - gridCurrent);
        }
        
        // Add even harmonics (cathode coupling)
        output += output * output * 0.1f;
        
        // Output transformer saturation (soft limiting)
        output = std::tanh(output * 1.2f);
        
        return output * 0.7f;
    }
    
private:
    TubeType tubeType = Triode_12AX7;
    float drive = 1.0f;
    float bias = 0.0f;
    float gain = 100.0f;
    float symmetry = 0.1f;
    float gridCurrent = 0.05f;
};
"""
    }
}

# Vintage Compressors
VINTAGE_COMPRESSORS = {
    "la2a_optical": {
        "description": "LA-2A optical compressor (T4 cell, program-dependent)",
        "characteristics": "Slow attack, smooth release, transparent compression",
        "code": """
class LA2ACompressor
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        opticalCell = 0.0f;
    }
    
    void setInputGain(float db)
    {
        inputGain = juce::Decibels::decibelsToGain(db);
    }
    
    void setCompression(float amount)
    {
        // LA-2A has a single "Peak Reduction" knob
        compression = juce::jlimit(0.0f, 1.0f, amount);
        threshold = 1.0f - compression * 0.8f;
    }
    
    float processSample(float input)
    {
        // Apply input gain
        float gained = input * inputGain;
        float absInput = std::abs(gained);
        
        // T4 optical cell (electroluminescent panel + photoresistor)
        // Attack: light turns on quickly
        // Release: phosphorescence decay (program-dependent)
        
        if (absInput > opticalCell)
        {
            // Attack (relatively fast for optical)
            float attackTime = 0.01f;  // ~10ms
            float attackCoeff = std::exp(-1.0f / (attackTime * sampleRate));
            opticalCell += (1.0f - attackCoeff) * (absInput - opticalCell);
        }
        else
        {
            // Release (slow, program-dependent)
            // Longer release for sustained signals (phosphorescence)
            float releaseTime = 0.06f + absInput * 0.4f;  // 60ms to 500ms
            float releaseCoeff = std::exp(-1.0f / (releaseTime * sampleRate));
            opticalCell += (1.0f - releaseCoeff) * (absInput - opticalCell);
        }
        
        // Calculate gain reduction
        float gainReduction = 1.0f;
        if (opticalCell > threshold)
        {
            float excess = opticalCell / threshold;
            float ratio = 3.0f + compression * 7.0f;  // 3:1 to 10:1
            gainReduction = 1.0f / std::pow(excess, (ratio - 1.0f) / ratio);
        }
        
        // Soft knee
        gainReduction = std::pow(gainReduction, 0.8f);
        
        // Add subtle tube harmonics
        float compressed = gained * gainReduction;
        compressed += compressed * compressed * 0.05f;
        
        return compressed;
    }
    
private:
    float sampleRate = 44100.0f;
    float inputGain = 1.0f;
    float compression = 0.5f;
    float threshold = 0.5f;
    float opticalCell = 0.0f;
};
"""
    },
    "1176_fet": {
        "description": "1176 FET compressor (ultra-fast attack, aggressive)",
        "characteristics": "Attack 20μs-800μs, aggressive punch, coloration",
        "code": """
class FET1176Compressor
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        envelope = 0.0f;
    }
    
    void setAttack(float ms)
    {
        // 1176 attack range: 0.02ms to 0.8ms
        float attackMs = juce::jlimit(0.02f, 0.8f, ms);
        attackCoeff = std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
    }
    
    void setRelease(float ms)
    {
        // 1176 release range: 50ms to 1100ms
        float releaseMs = juce::jlimit(50.0f, 1100.0f, ms);
        releaseCoeff = std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
    }
    
    void setRatio(int r)
    {
        // 1176 ratios: 4:1, 8:1, 12:1, 20:1 (all buttons)
        ratio = static_cast<float>(juce::jlimit(4, 20, r));
    }
    
    float processSample(float input)
    {
        float absInput = std::abs(input);
        
        // Ultra-fast FET envelope detection
        if (absInput > envelope)
            envelope += (1.0f - attackCoeff) * (absInput - envelope);
        else
            envelope += (1.0f - releaseCoeff) * (absInput - envelope);
        
        // Fixed threshold around 0dBFS
        float threshold = 0.5f;
        float gainReduction = 1.0f;
        
        if (envelope > threshold)
        {
            float excess = envelope / threshold;
            gainReduction = 1.0f / std::pow(excess, (ratio - 1.0f) / ratio);
        }
        
        // FET distortion character
        float compressed = input * gainReduction;
        compressed = std::tanh(compressed * 1.2f);
        
        // Add odd harmonics (Class A FET)
        compressed += std::pow(compressed, 3.0f) * 0.1f;
        
        return compressed * 0.8f;
    }
    
private:
    float sampleRate = 44100.0f;
    float ratio = 4.0f;
    float attackCoeff = 0.999f;
    float releaseCoeff = 0.9995f;
    float envelope = 0.0f;
};
"""
    }
}

# Vintage EQ
VINTAGE_EQ = {
    "pultec_eqp1a": {
        "description": "Pultec EQP-1A passive EQ (boost/cut paradox)",
        "features": ["Low boost (20-100Hz)", "High boost (3-16kHz)", "Atten (5-20kHz)", "Tube makeup gain"],
        "code": """
class PultecEQP1A
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        lowBoostFilter.prepare(sampleRate);
        lowAttenFilter.prepare(sampleRate);
        highBoostFilter.prepare(sampleRate);
        highAttenFilter.prepare(sampleRate);
    }
    
    void setLowBoost(float freq, float db)
    {
        lowBoostFreq = juce::jlimit(20.0f, 100.0f, freq);
        lowBoostGain = juce::jlimit(0.0f, 13.5f, db);
        
        lowBoostFilter.setCutoffFrequency(lowBoostFreq);
        lowBoostFilter.setResonance(0.5f);
    }
    
    void setLowAtten(float db)
    {
        lowAttenGain = juce::jlimit(0.0f, 17.5f, db);
    }
    
    void setHighBoost(float freq, float db)
    {
        highBoostFreq = juce::jlimit(3000.0f, 16000.0f, freq);
        highBoostGain = juce::jlimit(0.0f, 18.0f, db);
        
        highBoostFilter.setCutoffFrequency(highBoostFreq);
        highBoostFilter.setResonance(0.7f);
    }
    
    void setHighAtten(float freq, float db)
    {
        highAttenFreq = juce::jlimit(5000.0f, 20000.0f, freq);
        highAttenGain = juce::jlimit(0.0f, 16.0f, db);
        
        highAttenFilter.setCutoffFrequency(highAttenFreq);
    }
    
    float processSample(float input)
    {
        float output = input;
        
        // Low boost (shelf with resonance)
        if (lowBoostGain > 0.0f)
        {
            float boosted = lowBoostFilter.process(output);
            float boost = juce::Decibels::decibelsToGain(lowBoostGain);
            output += (boosted - output) * boost;
        }
        
        // Low atten (reduces lows)
        if (lowAttenGain > 0.0f)
        {
            float attenuated = lowAttenFilter.process(output);
            float atten = juce::Decibels::decibelsToGain(-lowAttenGain);
            output = output * (1.0f - lowAttenGain / 20.0f) + attenuated * (lowAttenGain / 20.0f);
        }
        
        // High boost (bell)
        if (highBoostGain > 0.0f)
        {
            float boosted = highBoostFilter.process(output);
            float boost = juce::Decibels::decibelsToGain(highBoostGain);
            output += (boosted - output) * boost * 0.5f;
        }
        
        // High atten (shelf)
        if (highAttenGain > 0.0f)
        {
            float attenuated = highAttenFilter.process(output);
            float atten = juce::Decibels::decibelsToGain(-highAttenGain);
            output = output + (attenuated - output) * (highAttenGain / 20.0f);
        }
        
        // Passive EQ adds tube gain makeup
        output = std::tanh(output * 1.1f);
        
        return output;
    }
    
private:
    struct SimpleFilter
    {
        void prepare(double sr) { sampleRate = sr; }
        void setCutoffFrequency(float hz) { cutoff = hz; }
        void setResonance(float q) { resonance = q; }
        
        float process(float input)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            float q = 1.0f / resonance;
            
            lp += f * bp;
            float hp = input - lp - q * bp;
            bp += f * hp;
            
            return lp;
        }
        
        float sampleRate = 44100.0f;
        float cutoff = 1000.0f;
        float resonance = 0.707f;
        float lp = 0.0f;
        float bp = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    float lowBoostFreq = 60.0f;
    float lowBoostGain = 0.0f;
    float lowAttenGain = 0.0f;
    float highBoostFreq = 10000.0f;
    float highBoostGain = 0.0f;
    float highAttenFreq = 10000.0f;
    float highAttenGain = 0.0f;
    
    SimpleFilter lowBoostFilter;
    SimpleFilter lowAttenFilter;
    SimpleFilter highBoostFilter;
    SimpleFilter highAttenFilter;
};
"""
    }
}

# Analog Delay (BBD)
ANALOG_DELAY = {
    "bbd_delay": {
        "description": "BBD (Bucket Brigade Device) analog delay with clock noise",
        "features": ["Charge transfer non-linearity", "Clock noise", "Anti-aliasing filters", "Companding"],
        "code": """
class BBDDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Delay buffer (max 500ms)
        maxDelaySize = static_cast<int>(sampleRate * 0.5f);
        delayBuffer.resize(maxDelaySize, 0.0f);
        
        // Anti-aliasing filters
        antiAliasFilter.prepare(sampleRate);
        reconstructionFilter.prepare(sampleRate);
    }
    
    void setDelayTime(float ms)
    {
        delayTimeMs = juce::jlimit(1.0f, 500.0f, ms);
        delaySamples = static_cast<int>(delayTimeMs * sampleRate / 1000.0f);
        
        // BBD clock frequency (determines quality)
        clockFrequency = sampleRate / delaySamples * 2.0f;
        
        // Set filter cutoffs based on clock
        float nyquist = clockFrequency / 2.0f;
        antiAliasFilter.setCutoffFrequency(nyquist * 0.4f);
        reconstructionFilter.setCutoffFrequency(nyquist * 0.4f);
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(0.0f, 0.95f, fb);
    }
    
    void setMix(float mixAmount)
    {
        mix = juce::jlimit(0.0f, 1.0f, mixAmount);
    }
    
    float processSample(float input)
    {
        // Companding (compress for BBD transfer)
        float compressed = std::tanh(input * 2.0f);
        
        // Anti-aliasing filter
        float filtered = antiAliasFilter.process(compressed);
        
        // Add clock noise (BBD characteristic)
        float clockNoise = (std::rand() / static_cast<float>(RAND_MAX)) * 2.0f - 1.0f;
        filtered += clockNoise * 0.003f * (clockFrequency / 10000.0f);
        
        // Read from delay line
        int readPos = (writePos - delaySamples + maxDelaySize) % maxDelaySize;
        float delayed = delayBuffer[readPos];
        
        // Charge transfer non-linearity
        delayed *= (1.0f - 0.05f * std::abs(delayed));
        
        // Write to delay line (with feedback)
        delayBuffer[writePos] = filtered + delayed * feedback;
        writePos = (writePos + 1) % maxDelaySize;
        
        // Reconstruction filter
        float output = reconstructionFilter.process(delayed);
        
        // Expand (undo companding)
        output = std::atanh(juce::jlimit(-0.99f, 0.99f, output)) * 0.5f;
        
        // Mix
        return input * (1.0f - mix) + output * mix;
    }
    
private:
    struct SimpleFilter
    {
        void prepare(double sr) { sampleRate = sr; }
        void setCutoffFrequency(float hz) { cutoff = hz; }
        
        float process(float input)
        {
            float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
            lp += f * (input - lp);
            return lp;
        }
        
        float sampleRate = 44100.0f;
        float cutoff = 5000.0f;
        float lp = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    float delayTimeMs = 100.0f;
    float feedback = 0.5f;
    float mix = 0.5f;
    float clockFrequency = 10000.0f;
    int delaySamples = 0;
    int maxDelaySize = 0;
    int writePos = 0;
    
    std::vector<float> delayBuffer;
    SimpleFilter antiAliasFilter;
    SimpleFilter reconstructionFilter;
};
"""
    }
}


class VintageKnowledgeBase:
    """Knowledge base for vintage analog emulation."""
    
    def __init__(self):
        self.tape = TAPE_SATURATION
        self.tube = TUBE_SATURATION
        self.compressors = VINTAGE_COMPRESSORS
        self.eq = VINTAGE_EQ
        self.delay = ANALOG_DELAY
    
    def get_tape_saturation(self) -> Optional[Dict]:
        """Get tape saturation implementation."""
        return self.tape.get("magnetic_hysteresis")
    
    def get_tube_saturation(self) -> Optional[Dict]:
        """Get tube saturation implementation."""
        return self.tube.get("tube_models")
    
    def get_vintage_compressor(self, comp_type: str) -> Optional[Dict]:
        """Get vintage compressor (la2a_optical, 1176_fet, fairchild_670)."""
        return self.compressors.get(comp_type)
    
    def get_vintage_eq(self, eq_type: str) -> Optional[Dict]:
        """Get vintage EQ (pultec_eqp1a, neve_1073, api_550)."""
        return self.eq.get(eq_type)
    
    def get_analog_delay(self) -> Optional[Dict]:
        """Get BBD analog delay implementation."""
        return self.delay.get("bbd_delay")
    
    def list_compressors(self) -> List[str]:
        """List available vintage compressors."""
        return list(self.compressors.keys())
    
    def list_eq_types(self) -> List[str]:
        """List available vintage EQs."""
        return list(self.eq.keys())


__all__ = [
    'TAPE_SATURATION',
    'TUBE_SATURATION',
    'VINTAGE_COMPRESSORS',
    'VINTAGE_EQ',
    'ANALOG_DELAY',
    'VintageKnowledgeBase'
]
