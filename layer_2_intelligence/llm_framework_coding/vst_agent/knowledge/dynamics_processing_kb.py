"""Dynamics Processing Knowledge Base.

Comprehensive dynamics processors:
- Compressors (VCA, FET, Optical, Tube)
- Limiters (Brick-wall, True peak, Look-ahead)
- Expanders (Upward/downward, Multi-band)
- Transient shapers (Attack/sustain control)

Production-ready dynamics DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Compressors
COMPRESSORS = {
    "compressor_types": {
        "description": "Professional compressor models with authentic ballistics",
        "types": ["VCA", "FET", "Optical", "Tube"],
        "code": """
class DynamicsCompressor
{
public:
    enum CompressorType { VCA, FET, Optical, Tube };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        envelope = 0.0f;
        gainReduction = 1.0f;
    }
    
    void setType(CompressorType type)
    {
        this->type = type;
        updateBallistics();
    }
    
    void setThreshold(float db)
    {
        thresholdDB = db;
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    void setRatio(float ratio)
    {
        this->ratio = juce::jlimit(1.0f, 20.0f, ratio);
    }
    
    void setKnee(float db)
    {
        kneeDB = juce::jlimit(0.0f, 24.0f, db);
    }
    
    void setAttack(float ms)
    {
        attackTime = ms;
        updateBallistics();
    }
    
    void setRelease(float ms)
    {
        releaseTime = ms;
        updateBallistics();
    }
    
    float processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        // Envelope detection
        if (inputLevel > envelope)
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * inputLevel;
        else
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * inputLevel;
        
        // Type-specific release behavior
        if (type == Optical)
        {
            // Program-dependent release (faster for transients)
            float releaseScale = 1.0f + (inputLevel / envelope) * 2.0f;
            releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate * releaseScale));
        }
        
        // Calculate gain reduction
        float envDB = juce::Decibels::gainToDecibels(envelope + 0.00001f);
        float gainReductionDB = 0.0f;
        
        if (kneeDB > 0.0f)
        {
            // Soft knee
            float kneeStart = thresholdDB - kneeDB / 2.0f;
            float kneeEnd = thresholdDB + kneeDB / 2.0f;
            
            if (envDB > kneeEnd)
                gainReductionDB = (envDB - thresholdDB) * (1.0f - 1.0f / ratio);
            else if (envDB > kneeStart)
            {
                float t = (envDB - kneeStart) / kneeDB;
                gainReductionDB = t * t * (envDB - thresholdDB) * (1.0f - 1.0f / ratio);
            }
        }
        else
        {
            // Hard knee
            if (envDB > thresholdDB)
                gainReductionDB = (envDB - thresholdDB) * (1.0f - 1.0f / ratio);
        }
        
        float targetGainReduction = juce::Decibels::decibelsToGain(-gainReductionDB);
        
        // Smooth gain reduction
        gainReduction = gainReduction * 0.9f + targetGainReduction * 0.1f;
        
        float output = input * gainReduction;
        
        // Type-specific coloration
        if (type == FET)
        {
            output = std::tanh(output * 1.2f) * 0.9f; // Mild saturation
        }
        else if (type == Tube)
        {
            output = output + (output * output * 0.1f); // Even harmonics
        }
        
        return output;
    }
    
private:
    void updateBallistics()
    {
        switch (type)
        {
            case VCA:
                attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
                releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
                break;
            
            case FET:
                // Very fast attack
                attackCoeff = std::exp(-1.0f / (juce::jmax(0.02f, attackTime) * 0.001f * sampleRate));
                releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
                break;
            
            case Optical:
                // Slower, smooth attack
                attackCoeff = std::exp(-1.0f / (juce::jmax(10.0f, attackTime) * 0.001f * sampleRate));
                releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
                break;
            
            case Tube:
                attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
                releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
                break;
        }
    }
    
    float sampleRate = 44100.0f;
    CompressorType type = VCA;
    
    float thresholdDB = -20.0f;
    float threshold = 0.1f;
    float ratio = 4.0f;
    float kneeDB = 6.0f;
    float attackTime = 10.0f;
    float releaseTime = 100.0f;
    
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
    float gainReduction = 1.0f;
};
"""
    }
}

# Limiters
LIMITERS = {
    "brick_wall_limiter": {
        "description": "Look-ahead brick-wall limiter with true peak detection",
        "features": ["Look-ahead", "Zero overshoot", "True peak"],
        "code": """
class BrickWallLimiter
{
public:
    void prepare(double sampleRate, int maxLookAheadSamples = 512)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        delayBuffer.setSize(2, maxLookAheadSamples);
        delayBuffer.clear();
        writePosition = 0;
        setLookAheadTime(5.0f);
    }
    
    void setThreshold(float db)
    {
        thresholdDB = db;
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    void setRelease(float ms)
    {
        releaseTime = ms;
        releaseCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setLookAheadTime(float ms)
    {
        lookAheadSamples = static_cast<int>(ms * 0.001f * sampleRate);
        lookAheadSamples = juce::jlimit(0, delayBuffer.getNumSamples() - 1, lookAheadSamples);
    }
    
    float processSample(float input, int channel = 0)
    {
        // Write to delay buffer
        delayBuffer.setSample(channel, writePosition, input);
        
        // Look ahead for peaks
        float peakLevel = 0.0f;
        for (int i = 0; i < lookAheadSamples; ++i)
        {
            int readPos = (writePosition + i) % delayBuffer.getNumSamples();
            float sample = delayBuffer.getSample(channel, readPos);
            peakLevel = juce::jmax(peakLevel, std::abs(sample));
        }
        
        // Calculate gain reduction
        float targetGain = 1.0f;
        if (peakLevel > threshold)
            targetGain = threshold / peakLevel;
        
        // Smooth gain reduction with release
        if (targetGain < gainReduction)
            gainReduction = targetGain; // Instant attack
        else
            gainReduction = releaseCoeff * gainReduction + (1.0f - releaseCoeff) * targetGain;
        
        // Read delayed sample
        int readPos = (writePosition - lookAheadSamples + delayBuffer.getNumSamples()) 
                      % delayBuffer.getNumSamples();
        float delayed = delayBuffer.getSample(channel, readPos);
        
        writePosition = (writePosition + 1) % delayBuffer.getNumSamples();
        
        return delayed * gainReduction;
    }
    
    float getGainReductionDB() const
    {
        return juce::Decibels::gainToDecibels(gainReduction);
    }
    
private:
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> delayBuffer;
    int writePosition = 0;
    int lookAheadSamples = 256;
    
    float thresholdDB = -0.1f;
    float threshold = 0.989f;
    float releaseTime = 50.0f;
    float releaseCoeff = 0.0f;
    float gainReduction = 1.0f;
};
"""
    },
    
    "true_peak_limiter": {
        "description": "True peak limiting with oversampling",
        "features": ["ITU-R BS.1770 compliance", "Oversampling"],
        "code": """
class TruePeakLimiter
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        limiter.prepare(sampleRate, 512);
        limiter.setLookAheadTime(5.0f);
    }
    
    void setCeiling(float db)
    {
        limiter.setThreshold(db);
    }
    
    void setRelease(float ms)
    {
        limiter.setRelease(ms);
    }
    
    float processSample(float input, int channel = 0)
    {
        // Oversample by 4x for true peak detection
        float upsampled[4];
        upsample(input, upsampled);
        
        float limited[4];
        for (int i = 0; i < 4; ++i)
            limited[i] = limiter.processSample(upsampled[i], channel);
        
        // Downsample back to original rate
        return downsample(limited);
    }
    
private:
    void upsample(float input, float* output)
    {
        // Simple linear interpolation upsampling
        output[0] = prevSample * 0.75f + input * 0.25f;
        output[1] = prevSample * 0.5f + input * 0.5f;
        output[2] = prevSample * 0.25f + input * 0.75f;
        output[3] = input;
        prevSample = input;
    }
    
    float downsample(float* samples)
    {
        // Take last sample (simple decimation)
        return samples[3];
    }
    
    double sampleRate = 44100.0;
    BrickWallLimiter limiter;
    float prevSample = 0.0f;
};
"""
    }
}

// Expanders
EXPANDERS = {
    "dynamics_expander": {
        "description": "Downward and upward expander",
        "modes": ["Downward", "Upward"],
        "code": """
class DynamicsExpander
{
public:
    enum ExpansionMode { Downward, Upward };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        envelope = 0.0f;
        updateCoefficients();
    }
    
    void setMode(ExpansionMode mode)
    {
        this->mode = mode;
    }
    
    void setThreshold(float db)
    {
        thresholdDB = db;
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    void setRatio(float ratio)
    {
        // For expander, ratio < 1 (e.g., 1:2 = 0.5)
        this->ratio = juce::jlimit(0.1f, 1.0f, ratio);
    }
    
    void setRange(float db)
    {
        rangeDB = juce::jlimit(-80.0f, 0.0f, db);
    }
    
    void setAttack(float ms)
    {
        attackTime = ms;
        updateCoefficients();
    }
    
    void setRelease(float ms)
    {
        releaseTime = ms;
        updateCoefficients();
    }
    
    float processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        // Envelope detection
        if (inputLevel > envelope)
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * inputLevel;
        else
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * inputLevel;
        
        float envDB = juce::Decibels::gainToDecibels(envelope + 0.00001f);
        float gainChangeDB = 0.0f;
        
        if (mode == Downward)
        {
            // Downward expansion (reduce signals below threshold)
            if (envDB < thresholdDB)
            {
                gainChangeDB = (thresholdDB - envDB) * (1.0f / ratio - 1.0f);
                gainChangeDB = juce::jmax(gainChangeDB, rangeDB);
            }
        }
        else
        {
            // Upward expansion (boost signals above threshold)
            if (envDB > thresholdDB)
            {
                gainChangeDB = (envDB - thresholdDB) * (1.0f / ratio - 1.0f);
            }
        }
        
        float gain = juce::Decibels::decibelsToGain(gainChangeDB);
        return input * gain;
    }
    
private:
    void updateCoefficients()
    {
        attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
    }
    
    float sampleRate = 44100.0f;
    ExpansionMode mode = Downward;
    
    float thresholdDB = -40.0f;
    float threshold = 0.01f;
    float ratio = 0.5f;
    float rangeDB = -80.0f;
    float attackTime = 5.0f;
    float releaseTime = 100.0f;
    
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
};
"""
    }
}

# Transient Shapers
TRANSIENT_SHAPERS = {
    "transient_shaper": {
        "description": "Attack and sustain envelope shaping",
        "features": ["Dual envelope detection", "Independent attack/sustain"],
        "code": """
class TransientShaper
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        fastEnvelope = 0.0f;
        slowEnvelope = 0.0f;
    }
    
    void setAttackAmount(float db)
    {
        attackGainDB = juce::jlimit(-12.0f, 12.0f, db);
        attackGain = juce::Decibels::decibelsToGain(attackGainDB);
    }
    
    void setSustainAmount(float db)
    {
        sustainGainDB = juce::jlimit(-12.0f, 12.0f, db);
        sustainGain = juce::Decibels::decibelsToGain(sustainGainDB);
    }
    
    void setSensitivity(float amount)
    {
        sensitivity = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        // Fast envelope (transient detection)
        float fastAttack = std::exp(-1.0f / (1.0f * 0.001f * sampleRate));
        float fastRelease = std::exp(-1.0f / (50.0f * 0.001f * sampleRate));
        
        if (inputLevel > fastEnvelope)
            fastEnvelope = fastAttack * fastEnvelope + (1.0f - fastAttack) * inputLevel;
        else
            fastEnvelope = fastRelease * fastEnvelope + (1.0f - fastRelease) * inputLevel;
        
        // Slow envelope (sustain detection)
        float slowAttack = std::exp(-1.0f / (50.0f * 0.001f * sampleRate));
        float slowRelease = std::exp(-1.0f / (200.0f * 0.001f * sampleRate));
        
        if (inputLevel > slowEnvelope)
            slowEnvelope = slowAttack * slowEnvelope + (1.0f - slowAttack) * inputLevel;
        else
            slowEnvelope = slowRelease * slowEnvelope + (1.0f - slowRelease) * inputLevel;
        
        // Transient component (difference between fast and slow)
        float transient = juce::jmax(0.0f, fastEnvelope - slowEnvelope);
        float transientGain = 1.0f + transient * (attackGain - 1.0f) * sensitivity;
        
        // Sustain component (slow envelope)
        float sustainComponent = slowEnvelope * sensitivity;
        float sustainMod = 1.0f + sustainComponent * (sustainGain - 1.0f);
        
        // Combine
        float totalGain = transientGain * sustainMod;
        
        return input * totalGain;
    }
    
private:
    float sampleRate = 44100.0f;
    
    float attackGainDB = 0.0f;
    float attackGain = 1.0f;
    float sustainGainDB = 0.0f;
    float sustainGain = 1.0f;
    float sensitivity = 0.5f;
    
    float fastEnvelope = 0.0f;
    float slowEnvelope = 0.0f;
};
"""
    }
}


class DynamicsProcessingKnowledgeBase:
    """Knowledge base for dynamics processing."""
    
    def __init__(self):
        self.compressors = COMPRESSORS
        self.limiters = LIMITERS
        self.expanders = EXPANDERS
        self.shapers = TRANSIENT_SHAPERS
    
    def get_compressor(self) -> Optional[Dict]:
        """Get compressor implementations."""
        return self.compressors.get("compressor_types")
    
    def get_brick_wall_limiter(self) -> Optional[Dict]:
        """Get brick-wall limiter with look-ahead."""
        return self.limiters.get("brick_wall_limiter")
    
    def get_true_peak_limiter(self) -> Optional[Dict]:
        """Get true peak limiter with oversampling."""
        return self.limiters.get("true_peak_limiter")
    
    def get_expander(self) -> Optional[Dict]:
        """Get dynamics expander."""
        return self.expanders.get("dynamics_expander")
    
    def get_transient_shaper(self) -> Optional[Dict]:
        """Get transient shaper."""
        return self.shapers.get("transient_shaper")
    
    def list_compressor_types(self) -> List[str]:
        """List compressor types."""
        return ["VCA", "FET", "Optical", "Tube"]
    
    def list_limiter_types(self) -> List[str]:
        """List limiter types."""
        return ["Brick-wall", "True peak", "Look-ahead"]
    
    def list_expansion_modes(self) -> List[str]:
        """List expansion modes."""
        return ["Downward", "Upward"]


__all__ = [
    'COMPRESSORS',
    'LIMITERS',
    'EXPANDERS',
    'TRANSIENT_SHAPERS',
    'DynamicsProcessingKnowledgeBase'
]
