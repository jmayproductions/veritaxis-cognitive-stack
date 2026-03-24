"""Sidechain Techniques Knowledge Base.

Comprehensive sidechain processing:
- Sidechain compression (envelope follower, ducking)
- Sidechain gating (noise gate, rhythmic gate)
- Sidechain filtering (dynamic EQ, spectral ducking)

Production-ready sidechain DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Sidechain Compression
SIDECHAIN_COMPRESSION = {
    "envelope_follower": {
        "description": "Envelope detection for sidechain analysis",
        "modes": ["Peak", "RMS", "True Peak"],
        "code": """
class EnvelopeFollower
{
public:
    enum DetectionMode { Peak, RMS, TruePeak };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        envelope = 0.0f;
        rmsBuffer.clear();
    }
    
    void setAttackTime(float ms)
    {
        attackCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setReleaseTime(float ms)
    {
        releaseCoeff = std::exp(-1.0f / (ms * 0.001f * sampleRate));
    }
    
    void setDetectionMode(DetectionMode mode)
    {
        detectionMode = mode;
    }
    
    float processSample(float input)
    {
        float rectified = std::abs(input);
        
        if (detectionMode == RMS)
        {
            // RMS detection
            rmsBuffer.push_back(rectified * rectified);
            if (rmsBuffer.size() > 64)
                rmsBuffer.erase(rmsBuffer.begin());
            
            float sum = 0.0f;
            for (float val : rmsBuffer)
                sum += val;
            
            rectified = std::sqrt(sum / rmsBuffer.size());
        }
        else if (detectionMode == TruePeak)
        {
            // True peak with 4x oversampling simulation
            rectified = juce::jmax(rectified, std::abs(input * 0.5f + prevSample * 0.5f));
            prevSample = input;
        }
        
        // Ballistics
        if (rectified > envelope)
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * rectified;
        else
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * rectified;
        
        return envelope;
    }
    
private:
    float sampleRate = 44100.0f;
    DetectionMode detectionMode = Peak;
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
    float prevSample = 0.0f;
    std::vector<float> rmsBuffer;
};
"""
    },
    
    "sidechain_compressor": {
        "description": "Full sidechain compressor with threshold, ratio, knee",
        "features": ["Soft knee", "Makeup gain", "Wet/dry mix"],
        "code": """
class SidechainCompressor
{
public:
    void prepare(double sampleRate)
    {
        follower.prepare(sampleRate);
        follower.setAttackTime(5.0f);
        follower.setReleaseTime(50.0f);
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
        kneeDB = juce::jlimit(0.0f, 12.0f, db);
    }
    
    void setAttack(float ms)
    {
        follower.setAttackTime(ms);
    }
    
    void setRelease(float ms)
    {
        follower.setReleaseTime(ms);
    }
    
    void setMakeupGain(float db)
    {
        makeupGain = juce::Decibels::decibelsToGain(db);
    }
    
    void setMix(float mix)
    {
        this->mix = juce::jlimit(0.0f, 1.0f, mix);
    }
    
    float processSample(float input, float sidechainInput)
    {
        // Get sidechain envelope
        float scEnvelope = follower.processSample(sidechainInput);
        
        // Convert to dB
        float scDB = juce::Decibels::gainToDecibels(scEnvelope + 0.00001f);
        
        // Calculate gain reduction
        float gainReductionDB = 0.0f;
        
        if (kneeDB > 0.0f)
        {
            // Soft knee
            float kneeStart = thresholdDB - kneeDB / 2.0f;
            float kneeEnd = thresholdDB + kneeDB / 2.0f;
            
            if (scDB > kneeEnd)
            {
                gainReductionDB = (scDB - thresholdDB) * (1.0f - 1.0f / ratio);
            }
            else if (scDB > kneeStart)
            {
                float t = (scDB - kneeStart) / kneeDB;
                gainReductionDB = t * t * (scDB - thresholdDB) * (1.0f - 1.0f / ratio);
            }
        }
        else
        {
            // Hard knee
            if (scDB > thresholdDB)
                gainReductionDB = (scDB - thresholdDB) * (1.0f - 1.0f / ratio);
        }
        
        float gainReduction = juce::Decibels::decibelsToGain(-gainReductionDB);
        
        // Apply compression
        float compressed = input * gainReduction * makeupGain;
        
        // Mix
        return input + (compressed - input) * mix;
    }
    
private:
    EnvelopeFollower follower;
    float thresholdDB = -20.0f;
    float threshold = 0.1f;
    float ratio = 4.0f;
    float kneeDB = 6.0f;
    float makeupGain = 1.0f;
    float mix = 1.0f;
};
"""
    },
    
    "ducking_effect": {
        "description": "Automatic ducking for voiceovers",
        "features": ["Rapid ducking", "Smooth recovery"],
        "code": """
class DuckingEffect
{
public:
    void prepare(double sampleRate)
    {
        compressor.prepare(sampleRate);
        compressor.setThreshold(-30.0f);
        compressor.setRatio(10.0f);
        compressor.setAttack(1.0f);   // Fast attack
        compressor.setRelease(200.0f); // Slow release
        compressor.setMix(1.0f);
    }
    
    void setDuckAmount(float db)
    {
        // How much to duck the music (negative dB)
        compressor.setThreshold(-30.0f + db);
    }
    
    void setRecoverySpeed(float ms)
    {
        compressor.setRelease(ms);
    }
    
    float processSample(float musicInput, float voiceInput)
    {
        return compressor.processSample(musicInput, voiceInput);
    }
    
private:
    SidechainCompressor compressor;
};
"""
    }
}

# Sidechain Gating
SIDECHAIN_GATE = {
    "sidechain_gate": {
        "description": "Noise gate with sidechain input",
        "modes": ["Gate", "Expander", "Ducking"],
        "code": """
class SidechainGate
{
public:
    enum GateMode { Gate, Expander, Ducking };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        follower.prepare(sampleRate);
        follower.setAttackTime(1.0f);
        follower.setReleaseTime(100.0f);
        gateState = 0.0f;
    }
    
    void setThreshold(float db)
    {
        thresholdDB = db;
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    void setRange(float db)
    {
        rangeDB = juce::jlimit(-80.0f, 0.0f, db);
        rangeGain = juce::Decibels::decibelsToGain(rangeDB);
    }
    
    void setAttack(float ms)
    {
        attackTime = ms;
        follower.setAttackTime(ms);
    }
    
    void setRelease(float ms)
    {
        releaseTime = ms;
        follower.setReleaseTime(ms);
    }
    
    void setHold(float ms)
    {
        holdTime = ms;
        holdSamples = static_cast<int>(ms * 0.001f * sampleRate);
        holdCounter = 0;
    }
    
    void setMode(GateMode mode)
    {
        gateMode = mode;
    }
    
    float processSample(float input, float sidechainInput)
    {
        float scEnvelope = follower.processSample(sidechainInput);
        
        bool gateOpen = false;
        
        if (gateMode == Ducking)
            gateOpen = scEnvelope < threshold; // Inverted
        else
            gateOpen = scEnvelope > threshold;
        
        // Hold logic
        if (gateOpen)
        {
            holdCounter = holdSamples;
        }
        else if (holdCounter > 0)
        {
            gateOpen = true;
            holdCounter--;
        }
        
        // Smooth gate state
        float targetState = gateOpen ? 1.0f : rangeGain;
        
        if (targetState > gateState)
        {
            // Attack
            float attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
            gateState = attackCoeff * gateState + (1.0f - attackCoeff) * targetState;
        }
        else
        {
            // Release
            float releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
            gateState = releaseCoeff * gateState + (1.0f - releaseCoeff) * targetState;
        }
        
        return input * gateState;
    }
    
private:
    float sampleRate = 44100.0f;
    GateMode gateMode = Gate;
    EnvelopeFollower follower;
    
    float thresholdDB = -40.0f;
    float threshold = 0.01f;
    float rangeDB = -80.0f;
    float rangeGain = 0.0001f;
    float attackTime = 1.0f;
    float releaseTime = 100.0f;
    float holdTime = 10.0f;
    
    int holdSamples = 0;
    int holdCounter = 0;
    float gateState = 0.0f;
};
"""
    },
    
    "rhythmic_gate": {
        "description": "Pattern-based rhythmic gating",
        "features": ["16-step sequencer", "Speed control"],
        "code": """
class RhythmicGate
{
public:
    void prepare(double sampleRate, double bpm)
    {
        this->sampleRate = sampleRate;
        this->bpm = bpm;
        updateStepLength();
        currentStep = 0;
        stepPhase = 0.0;
    }
    
    void setPattern(const std::vector<bool>& pattern)
    {
        if (pattern.size() == 16)
            this->pattern = pattern;
    }
    
    void setSpeed(float speed)
    {
        // 1.0 = 16th notes, 0.5 = 8th notes, 2.0 = 32nd notes
        this->speed = speed;
        updateStepLength();
    }
    
    void setBPM(double bpm)
    {
        this->bpm = bpm;
        updateStepLength();
    }
    
    float processSample(float input)
    {
        // Advance step sequencer
        stepPhase += 1.0 / sampleRate;
        
        if (stepPhase >= stepLength)
        {
            stepPhase -= stepLength;
            currentStep = (currentStep + 1) % 16;
        }
        
        // Apply gate
        bool gateOpen = pattern[currentStep];
        float gain = gateOpen ? 1.0f : 0.0f;
        
        return input * gain;
    }
    
private:
    void updateStepLength()
    {
        // 16th note duration at current BPM
        double sixteenthNote = 60.0 / (bpm * 4.0);
        stepLength = sixteenthNote / speed;
    }
    
    double sampleRate = 44100.0;
    double bpm = 120.0;
    float speed = 1.0f;
    double stepLength = 0.125;
    double stepPhase = 0.0;
    int currentStep = 0;
    std::vector<bool> pattern = {true, false, true, false, 
                                 true, false, true, false,
                                 true, false, true, false,
                                 true, false, true, false};
};
"""
    }
}

# Sidechain Filtering
SIDECHAIN_FILTERING = {
    "dynamic_eq": {
        "description": "Multi-band dynamic EQ with sidechain",
        "features": ["Per-band sidechain", "Frequency-selective ducking"],
        "code": """
class SidechainDynamicEQ
{
public:
    struct Band
    {
        BiquadFilter filter;
        EnvelopeFollower follower;
        float frequency = 1000.0f;
        float Q = 1.0f;
        float thresholdDB = -20.0f;
        float ratio = 4.0f;
        bool enabled = true;
    };
    
    static constexpr int MAX_BANDS = 4;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        for (int i = 0; i < MAX_BANDS; ++i)
        {
            bands[i].follower.prepare(sampleRate);
            bands[i].follower.setAttackTime(5.0f);
            bands[i].follower.setReleaseTime(50.0f);
        }
        
        updateFilters();
    }
    
    void setBandParameters(int bandIndex, float freq, float Q, 
                          float threshold, float ratio)
    {
        if (bandIndex < 0 || bandIndex >= MAX_BANDS)
            return;
        
        bands[bandIndex].frequency = freq;
        bands[bandIndex].Q = Q;
        bands[bandIndex].thresholdDB = threshold;
        bands[bandIndex].ratio = ratio;
        
        updateFilters();
    }
    
    void setBandEnabled(int bandIndex, bool enabled)
    {
        if (bandIndex >= 0 && bandIndex < MAX_BANDS)
            bands[bandIndex].enabled = enabled;
    }
    
    float processSample(float input, float sidechainInput)
    {
        float output = input;
        
        for (int i = 0; i < MAX_BANDS; ++i)
        {
            if (!bands[i].enabled)
                continue;
            
            // Filter sidechain
            float scFiltered = bands[i].filter.processSample(sidechainInput);
            
            // Get envelope
            float scEnvelope = bands[i].follower.processSample(scFiltered);
            float scDB = juce::Decibels::gainToDecibels(scEnvelope + 0.00001f);
            
            // Calculate gain reduction
            float gainReductionDB = 0.0f;
            if (scDB > bands[i].thresholdDB)
            {
                gainReductionDB = (scDB - bands[i].thresholdDB) * 
                                 (1.0f - 1.0f / bands[i].ratio);
            }
            
            float gainReduction = juce::Decibels::decibelsToGain(-gainReductionDB);
            
            // Apply to filtered band
            float bandFiltered = bands[i].filter.processSample(output);
            output = output - bandFiltered + (bandFiltered * gainReduction);
        }
        
        return output;
    }
    
private:
    void updateFilters()
    {
        for (int i = 0; i < MAX_BANDS; ++i)
        {
            bands[i].filter.setCoefficients(
                BiquadFilter::Peak,
                bands[i].frequency,
                bands[i].Q,
                0.0f
            );
        }
    }
    
    double sampleRate = 44100.0;
    Band bands[MAX_BANDS];
};
"""
    },
    
    "frequency_dependent_ducker": {
        "description": "Multi-band frequency-dependent ducking",
        "features": ["4-band crossover", "Independent band ducking"],
        "code": """
class FrequencyDependentDucker
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Setup 4-band crossover
        updateCrossover(250.0f, 2000.0f, 8000.0f);
        
        for (int i = 0; i < 4; ++i)
        {
            followers[i].prepare(sampleRate);
            followers[i].setAttackTime(5.0f);
            followers[i].setReleaseTime(100.0f);
        }
    }
    
    void setCrossoverFrequencies(float low, float mid, float high)
    {
        updateCrossover(low, mid, high);
    }
    
    void setBandDuckAmount(int band, float db)
    {
        if (band >= 0 && band < 4)
            bandDuckAmounts[band] = db;
    }
    
    float processSample(float input, float sidechainInput)
    {
        // Split sidechain into 4 bands
        float scBands[4];
        splitIntoBands(sidechainInput, scBands);
        
        // Split input into 4 bands
        float inputBands[4];
        splitIntoBands(input, inputBands);
        
        float output = 0.0f;
        
        for (int i = 0; i < 4; ++i)
        {
            // Get sidechain envelope for this band
            float scEnv = followers[i].processSample(scBands[i]);
            
            // Calculate duck amount
            float duckGain = 1.0f - (scEnv * juce::Decibels::decibelsToGain(bandDuckAmounts[i]));
            duckGain = juce::jlimit(0.0f, 1.0f, duckGain);
            
            // Apply to input band
            output += inputBands[i] * duckGain;
        }
        
        return output;
    }
    
private:
    void updateCrossover(float low, float mid, float high)
    {
        // 4-band Linkwitz-Riley crossover
        lowBandLP.setCoefficients(BiquadFilter::LinkwitzRileyLP, low, 0.707f, 0.0f);
        
        midBandHP.setCoefficients(BiquadFilter::LinkwitzRileyHP, low, 0.707f, 0.0f);
        midBandLP.setCoefficients(BiquadFilter::LinkwitzRileyLP, mid, 0.707f, 0.0f);
        
        highMidBandHP.setCoefficients(BiquadFilter::LinkwitzRileyHP, mid, 0.707f, 0.0f);
        highMidBandLP.setCoefficients(BiquadFilter::LinkwitzRileyLP, high, 0.707f, 0.0f);
        
        highBandHP.setCoefficients(BiquadFilter::LinkwitzRileyHP, high, 0.707f, 0.0f);
    }
    
    void splitIntoBands(float input, float* bands)
    {
        bands[0] = lowBandLP.processSample(input);
        
        float midTemp = midBandHP.processSample(input);
        bands[1] = midBandLP.processSample(midTemp);
        
        float highMidTemp = highMidBandHP.processSample(input);
        bands[2] = highMidBandLP.processSample(highMidTemp);
        
        bands[3] = highBandHP.processSample(input);
    }
    
    double sampleRate = 44100.0;
    BiquadFilter lowBandLP, midBandHP, midBandLP;
    BiquadFilter highMidBandHP, highMidBandLP, highBandHP;
    EnvelopeFollower followers[4];
    float bandDuckAmounts[4] = {-6.0f, -6.0f, -6.0f, -6.0f};
};
"""
    }
}


class SidechainTechniquesKnowledgeBase:
    """Knowledge base for sidechain processing techniques."""
    
    def __init__(self):
        self.compression = SIDECHAIN_COMPRESSION
        self.gating = SIDECHAIN_GATE
        self.filtering = SIDECHAIN_FILTERING
    
    def get_envelope_follower(self) -> Optional[Dict]:
        """Get envelope follower implementation."""
        return self.compression.get("envelope_follower")
    
    def get_sidechain_compressor(self) -> Optional[Dict]:
        """Get sidechain compressor implementation."""
        return self.compression.get("sidechain_compressor")
    
    def get_ducking_effect(self) -> Optional[Dict]:
        """Get automatic ducking implementation."""
        return self.compression.get("ducking_effect")
    
    def get_sidechain_gate(self) -> Optional[Dict]:
        """Get sidechain gate implementation."""
        return self.gating.get("sidechain_gate")
    
    def get_rhythmic_gate(self) -> Optional[Dict]:
        """Get rhythmic gate implementation."""
        return self.gating.get("rhythmic_gate")
    
    def get_dynamic_eq(self) -> Optional[Dict]:
        """Get dynamic EQ with sidechain."""
        return self.filtering.get("dynamic_eq")
    
    def get_frequency_dependent_ducker(self) -> Optional[Dict]:
        """Get multi-band frequency-dependent ducker."""
        return self.filtering.get("frequency_dependent_ducker")
    
    def list_compression_features(self) -> List[str]:
        """List sidechain compression features."""
        return ["Envelope follower", "Soft knee", "Makeup gain", "Ducking"]
    
    def list_gate_modes(self) -> List[str]:
        """List gate modes."""
        return ["Gate", "Expander", "Ducking", "Rhythmic"]


__all__ = [
    'SIDECHAIN_COMPRESSION',
    'SIDECHAIN_GATE',
    'SIDECHAIN_FILTERING',
    'SidechainTechniquesKnowledgeBase'
]
